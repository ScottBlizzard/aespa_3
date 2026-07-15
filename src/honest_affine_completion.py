from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import product
from math import prod
from typing import Any, Hashable, Mapping, Sequence

import numpy as np

from active_search_ens import ens_candidate_scores
from prefix_extendible_group_search import quota_bounds


@dataclass(frozen=True)
class AffineFeatureMap:
    levels: tuple[Hashable, ...]
    center: float
    scale: float

    @property
    def dimension(self) -> int:
        return len(self.levels) + 1

    def transform(
        self, predicted_effect: np.ndarray, groups: Sequence[Hashable]
    ) -> np.ndarray:
        prediction = np.asarray(predicted_effect, dtype=np.float64)
        group_values = np.asarray(groups, dtype=object)
        if prediction.shape != (len(group_values),):
            raise ValueError("predicted effects and groups have incompatible shapes")
        unknown = set(group_values.tolist()) - set(self.levels)
        if unknown:
            raise ValueError(f"unknown deployment groups: {sorted(map(str, unknown))}")
        indicators = np.column_stack(
            [group_values == level for level in self.levels]
        ).astype(np.float64)
        standardized = (prediction - self.center) / self.scale
        return np.column_stack([indicators, standardized])


@dataclass(frozen=True)
class AffineDesign:
    indices: tuple[int, ...]
    size: int
    group_counts: tuple[tuple[Hashable, int], ...]
    within_group_sse: float
    determinant: float
    max_ridge_leverage: float


@dataclass(frozen=True)
class HonestAnchorPlan:
    anchor: AffineDesign
    full_design: AffineDesign
    efficiency: float
    risk_ratio: float
    feature_map: AffineFeatureMap


@dataclass(frozen=True)
class HonestAffineSelection:
    order: tuple[int, ...]
    anchor: tuple[int, ...]
    adaptive: tuple[int, ...]
    lower: tuple[tuple[Hashable, int], ...]
    upper: tuple[tuple[Hashable, int], ...]
    prefix_completion_verified: tuple[bool, ...]


def fit_affine_feature_map(
    predicted_effect: np.ndarray, groups: Sequence[Hashable]
) -> AffineFeatureMap:
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    group_values = np.asarray(groups, dtype=object)
    if prediction.shape != (len(group_values),) or not len(prediction):
        raise ValueError("predicted effects and groups must be nonempty and aligned")
    if not np.all(np.isfinite(prediction)):
        raise ValueError("predicted effects must be finite")
    levels = tuple(dict.fromkeys(group_values.tolist()))
    center = float(np.mean(prediction))
    scale = float(np.std(prediction))
    if scale <= 1e-12:
        scale = 1.0
    return AffineFeatureMap(levels=levels, center=center, scale=scale)


def _tail_optimal_indices(
    values: np.ndarray, candidate_indices: Sequence[int], count: int
) -> tuple[tuple[int, ...], float]:
    candidates = np.asarray(tuple(int(index) for index in candidate_indices), dtype=int)
    count = int(count)
    if count < 1 or count > len(candidates):
        raise ValueError("tail design count must be within the candidate count")
    order = candidates[np.argsort(values[candidates], kind="stable")]
    best_indices: tuple[int, ...] | None = None
    best_sse = -np.inf
    for lower_count in range(count + 1):
        upper_count = count - lower_count
        lower = order[:lower_count]
        upper = order[len(order) - upper_count :] if upper_count else np.empty(0, int)
        combined = tuple(sorted(set(lower.tolist() + upper.tolist())))
        if len(combined) != count:
            continue
        selected_values = values[np.asarray(combined, dtype=int)]
        sse = float(np.sum((selected_values - selected_values.mean()) ** 2))
        if sse > best_sse + 1e-12 or (
            abs(sse - best_sse) <= 1e-12
            and (best_indices is None or combined < best_indices)
        ):
            best_indices = combined
            best_sse = sse
    if best_indices is None:
        raise RuntimeError("failed to construct a tail design")
    return best_indices, best_sse


def _count_vectors(
    levels: Sequence[Hashable],
    total: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
) -> list[tuple[int, ...]]:
    ranges = [range(int(lower[level]), int(upper[level]) + 1) for level in levels]
    return [counts for counts in product(*ranges) if sum(counts) == int(total)]


def shared_affine_determinant(
    features: np.ndarray, groups: Sequence[Hashable], indices: Sequence[int]
) -> tuple[float, float]:
    matrix = np.asarray(features, dtype=np.float64)
    selected = np.asarray(tuple(int(index) for index in indices), dtype=int)
    group_values = np.asarray(groups, dtype=object)
    if matrix.ndim != 2 or matrix.shape[0] != len(group_values):
        raise ValueError("features and groups are incompatible")
    if not len(selected):
        raise ValueError("design must be nonempty")
    z = matrix[:, -1]
    counts = Counter(group_values[selected].tolist())
    sse = 0.0
    for level, count in counts.items():
        members = selected[group_values[selected] == level]
        values = z[members]
        sse += float(np.sum((values - values.mean()) ** 2))
        if count < 1:
            raise RuntimeError("invalid group count")
    determinant = float(prod(counts.values()) * sse)
    return determinant, float(sse)


def max_ridge_leverage(
    design_features: np.ndarray,
    reference_features: np.ndarray,
    ridge_lambda: float = 1.0,
) -> float:
    design = np.asarray(design_features, dtype=np.float64)
    reference = np.asarray(reference_features, dtype=np.float64)
    if design.ndim != 2 or reference.ndim != 2 or design.shape[1] != reference.shape[1]:
        raise ValueError("design and reference features must share a feature dimension")
    if ridge_lambda <= 0:
        raise ValueError("ridge lambda must be positive")
    information = float(ridge_lambda) * np.eye(design.shape[1]) + design.T @ design
    solved = np.linalg.solve(information, reference.T).T
    leverage = np.einsum("ij,ij->i", reference, solved)
    return float(np.max(leverage))


def exact_shared_affine_d_design(
    predicted_effect: np.ndarray,
    groups: Sequence[Hashable],
    size: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
    feature_map: AffineFeatureMap,
    reference_predicted_effect: np.ndarray,
    reference_groups: Sequence[Hashable],
    ridge_lambda: float = 1.0,
) -> AffineDesign:
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    group_values = np.asarray(groups, dtype=object)
    features = feature_map.transform(prediction, group_values)
    references = feature_map.transform(reference_predicted_effect, reference_groups)
    levels = feature_map.levels
    if set(lower) != set(levels) or set(upper) != set(levels):
        raise ValueError("design bounds must cover feature-map groups")
    count_vectors = _count_vectors(levels, int(size), lower, upper)
    if not count_vectors:
        raise RuntimeError(f"no feasible group counts for design size {size}")

    group_candidates = {
        level: np.flatnonzero(group_values == level) for level in levels
    }
    tail_cache: dict[tuple[Hashable, int], tuple[tuple[int, ...], float]] = {}
    for level in levels:
        for count in range(int(lower[level]), int(upper[level]) + 1):
            if 1 <= count <= len(group_candidates[level]):
                tail_cache[(level, count)] = _tail_optimal_indices(
                    features[:, -1], group_candidates[level], count
                )

    best_indices: tuple[int, ...] | None = None
    best_counts: tuple[int, ...] | None = None
    best_determinant = -np.inf
    best_sse = -np.inf
    for counts in count_vectors:
        if any((level, count) not in tail_cache for level, count in zip(levels, counts)):
            continue
        pieces = [tail_cache[(level, count)] for level, count in zip(levels, counts)]
        indices = tuple(sorted(index for piece, _ in pieces for index in piece))
        total_sse = float(sum(sse for _, sse in pieces))
        determinant = float(prod(counts) * total_sse)
        if determinant > best_determinant + 1e-12 or (
            abs(determinant - best_determinant) <= 1e-12
            and (best_indices is None or indices < best_indices)
        ):
            best_indices = indices
            best_counts = counts
            best_determinant = determinant
            best_sse = total_sse
    if best_indices is None or best_counts is None or best_determinant <= 0:
        raise RuntimeError("no full-rank shared-affine design exists")
    leverage = max_ridge_leverage(
        features[np.asarray(best_indices, dtype=int)], references, ridge_lambda
    )
    return AffineDesign(
        indices=best_indices,
        size=int(size),
        group_counts=tuple(zip(levels, best_counts)),
        within_group_sse=best_sse,
        determinant=best_determinant,
        max_ridge_leverage=leverage,
    )


def choose_precision_relative_anchor(
    predicted_effect: np.ndarray,
    groups: Sequence[Hashable],
    reference_predicted_effect: np.ndarray,
    reference_groups: Sequence[Hashable],
    budget: int,
    *,
    efficiency: float = 0.8,
    ridge_lambda: float = 1.0,
) -> HonestAnchorPlan:
    if not 0 < efficiency <= 1:
        raise ValueError("efficiency must lie in (0, 1]")
    group_values = np.asarray(groups, dtype=object)
    feature_map = fit_affine_feature_map(predicted_effect, group_values)
    lower, upper = quota_bounds(group_values, int(budget))
    full = exact_shared_affine_d_design(
        predicted_effect,
        group_values,
        int(budget),
        lower,
        upper,
        feature_map,
        reference_predicted_effect,
        reference_groups,
        ridge_lambda,
    )
    anchor_lower = {level: 1 for level in feature_map.levels}
    threshold = full.max_ridge_leverage / float(efficiency)
    for size in range(feature_map.dimension, int(budget)):
        if sum(anchor_lower.values()) > size or sum(upper.values()) < size:
            continue
        try:
            anchor = exact_shared_affine_d_design(
                predicted_effect,
                group_values,
                size,
                anchor_lower,
                upper,
                feature_map,
                reference_predicted_effect,
                reference_groups,
                ridge_lambda,
            )
        except RuntimeError:
            continue
        if anchor.max_ridge_leverage <= threshold + 1e-12:
            return HonestAnchorPlan(
                anchor=anchor,
                full_design=full,
                efficiency=float(efficiency),
                risk_ratio=float(
                    anchor.max_ridge_leverage / full.max_ridge_leverage
                ),
                feature_map=feature_map,
            )
    raise RuntimeError(
        f"no precision-relative anchor leaves adaptive slack at budget {budget}"
    )


def quota_completion_exists(
    prefix: Sequence[int],
    remaining_indices: Sequence[int],
    groups: Sequence[Hashable],
    budget: int,
    lower: Mapping[Hashable, int],
    upper: Mapping[Hashable, int],
) -> bool:
    selected = tuple(int(index) for index in prefix)
    remaining = tuple(int(index) for index in remaining_indices)
    group_values = np.asarray(groups, dtype=object)
    if len(set(selected)) != len(selected) or len(selected) > int(budget):
        return False
    if set(selected) & set(remaining):
        return False
    levels = tuple(lower)
    counts = Counter(group_values[list(selected)].tolist())
    if any(counts[level] > int(upper[level]) for level in levels):
        return False
    slots = int(budget) - len(selected)
    available = Counter(group_values[list(remaining)].tolist())
    required = sum(max(0, int(lower[level]) - counts[level]) for level in levels)
    capacity = sum(
        min(available[level], int(upper[level]) - counts[level]) for level in levels
    )
    return bool(required <= slots <= capacity)


def honest_anchor_ens_order(
    development_features: np.ndarray,
    development_labels: np.ndarray,
    pool_features: np.ndarray,
    pool_labels: np.ndarray,
    groups: Sequence[Hashable],
    anchor: Sequence[int],
    budget: int,
    *,
    neighbors: int = 25,
    prior: float = 1.0,
) -> HonestAffineSelection:
    development = np.asarray(development_features, dtype=np.float64)
    development_y = np.asarray(development_labels, dtype=int)
    pool = np.asarray(pool_features, dtype=np.float64)
    pool_y = np.asarray(pool_labels, dtype=int)
    group_values = np.asarray(groups, dtype=object)
    anchor_indices = tuple(int(index) for index in anchor)
    if development_y.shape != (len(development),) or pool_y.shape != (len(pool),):
        raise ValueError("search features and labels have incompatible shapes")
    if group_values.shape != (len(pool),):
        raise ValueError("groups must align with pool candidates")
    if len(set(anchor_indices)) != len(anchor_indices) or not anchor_indices:
        raise ValueError("anchor must be nonempty and unique")
    if len(anchor_indices) >= int(budget):
        raise ValueError("anchor must leave at least one adaptive slot")

    lower, upper = quota_bounds(group_values, int(budget))
    remaining = [index for index in range(len(pool)) if index not in set(anchor_indices)]
    if not quota_completion_exists(
        anchor_indices, remaining, group_values, budget, lower, upper
    ):
        raise RuntimeError("anchor has no terminal group completion")

    mean = development.mean(axis=0, keepdims=True)
    scale = development.std(axis=0, keepdims=True) + 1e-8
    labeled_features = ((development - mean) / scale).copy()
    standardized_pool = (pool - mean) / scale
    labeled_labels = development_y.copy()
    labeled_features = np.vstack(
        [labeled_features, standardized_pool[list(anchor_indices)]]
    )
    labeled_labels = np.concatenate([labeled_labels, pool_y[list(anchor_indices)]])
    selected = list(anchor_indices)
    prefix_verified = [True]

    while len(selected) < int(budget):
        feasible: list[int] = []
        for candidate in remaining:
            tail = [index for index in remaining if index != candidate]
            if quota_completion_exists(
                [*selected, candidate], tail, group_values, budget, lower, upper
            ):
                feasible.append(candidate)
        if not feasible:
            raise RuntimeError("no completion-preserving adaptive candidate")
        candidates, scores = ens_candidate_scores(
            labeled_features,
            labeled_labels,
            standardized_pool,
            feasible,
            int(budget) - len(selected),
            candidate_limit=0,
            neighbors=int(neighbors),
            prior=float(prior),
        )
        chosen = int(candidates[int(np.argmax(scores))])
        selected.append(chosen)
        remaining.remove(chosen)
        labeled_features = np.vstack([labeled_features, standardized_pool[chosen]])
        labeled_labels = np.append(labeled_labels, pool_y[chosen])
        prefix_verified.append(
            quota_completion_exists(
                selected, remaining, group_values, budget, lower, upper
            )
        )

    counts = Counter(group_values[selected].tolist())
    terminal_valid = all(
        int(lower[level]) <= counts[level] <= int(upper[level]) for level in lower
    )
    if not terminal_valid or not all(prefix_verified):
        raise RuntimeError("honest affine selection violated a group certificate")
    return HonestAffineSelection(
        order=tuple(selected),
        anchor=anchor_indices,
        adaptive=tuple(selected[len(anchor_indices) :]),
        lower=tuple(lower.items()),
        upper=tuple(upper.items()),
        prefix_completion_verified=tuple(prefix_verified),
    )


def fit_affine_ridge(
    feature_map: AffineFeatureMap,
    predicted_effect: np.ndarray,
    groups: Sequence[Hashable],
    true_effect: np.ndarray,
    selected_indices: Sequence[int],
    *,
    alpha: float = 1.0,
) -> Any:
    from sklearn.linear_model import Ridge

    features = feature_map.transform(predicted_effect, groups)
    targets = np.asarray(true_effect, dtype=np.float64)
    selected = np.asarray(tuple(int(index) for index in selected_indices), dtype=int)
    if targets.shape != (len(features),):
        raise ValueError("true effects must align with affine features")
    if not len(selected) or len(np.unique(selected)) != len(selected):
        raise ValueError("selected indices must be nonempty and unique")
    return Ridge(alpha=float(alpha), fit_intercept=False).fit(
        features[selected], targets[selected]
    )


def predict_affine_ridge(
    model: Any,
    feature_map: AffineFeatureMap,
    predicted_effect: np.ndarray,
    groups: Sequence[Hashable],
) -> np.ndarray:
    return np.asarray(
        model.predict(feature_map.transform(predicted_effect, groups)),
        dtype=np.float64,
    )
