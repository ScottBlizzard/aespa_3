from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Any, Hashable, Sequence

import numpy as np

from active_search_ens import ens_candidate_scores, knn_probability_state
from honest_affine_completion import max_ridge_leverage, shared_affine_determinant


EPSILON = 1e-12


@dataclass(frozen=True)
class InformationCertificate:
    determinant: float
    d_efficiency: float
    max_ridge_leverage: float
    g_risk_ratio: float
    group_counts: tuple[tuple[Hashable, int], ...]
    passed: bool


@dataclass(frozen=True)
class WitnessExchange:
    incoming: int
    outgoing: int
    frozen_gain: float
    current_gain: float
    certificate: InformationCertificate


@dataclass(frozen=True)
class ExchangeSearch:
    exchange: WitnessExchange | None
    dominance_pair_count: int
    certified_pair_count: int


@dataclass(frozen=True)
class WitnessStep:
    step: int
    chosen: int
    exchange: WitnessExchange | None
    dominance_pair_count: int
    certified_pair_count: int
    witness: tuple[int, ...]
    prefix_completion_verified: bool


@dataclass(frozen=True)
class DualScoreWitnessSelection:
    order: tuple[int, ...]
    initial_witness: tuple[int, ...]
    final_witness: tuple[int, ...]
    initial_certificate: InformationCertificate
    final_certificate: InformationCertificate
    frozen_probability: tuple[float, ...]
    steps: tuple[WitnessStep, ...]


def information_certificate(
    design_features: np.ndarray,
    reference_features: np.ndarray,
    groups: Sequence[Hashable],
    indices: Sequence[int],
    *,
    baseline_determinant: float,
    baseline_max_ridge_leverage: float,
    minimum_d_efficiency: float = 0.8,
    maximum_g_risk_ratio: float = 1.25,
    ridge_lambda: float = 1.0,
) -> InformationCertificate:
    features = np.asarray(design_features, dtype=np.float64)
    references = np.asarray(reference_features, dtype=np.float64)
    group_values = np.asarray(groups, dtype=object)
    selected = tuple(sorted(int(index) for index in indices))
    if features.ndim != 2 or features.shape[0] != len(group_values):
        raise ValueError("design features and groups are incompatible")
    if references.ndim != 2 or references.shape[1] != features.shape[1]:
        raise ValueError("reference features have the wrong dimension")
    if len(set(selected)) != len(selected) or not selected:
        raise ValueError("certificate indices must be nonempty and unique")
    if baseline_determinant <= 0 or baseline_max_ridge_leverage <= 0:
        raise ValueError("baseline information values must be positive")
    if not 0 < minimum_d_efficiency <= 1:
        raise ValueError("minimum D-efficiency must lie in (0, 1]")
    if maximum_g_risk_ratio < 1:
        raise ValueError("maximum G-risk ratio must be at least one")

    selected_matrix = features[np.asarray(selected, dtype=int)]
    determinant, _ = shared_affine_determinant(features, group_values, selected)
    full_rank = int(np.linalg.matrix_rank(selected_matrix)) == features.shape[1]
    if determinant <= 0 or not full_rank:
        d_efficiency = 0.0
        leverage = float("inf")
        g_ratio = float("inf")
    else:
        d_efficiency = float(
            (determinant / float(baseline_determinant)) ** (1.0 / features.shape[1])
        )
        leverage = max_ridge_leverage(selected_matrix, references, ridge_lambda)
        g_ratio = float(leverage / float(baseline_max_ridge_leverage))
    counts = Counter(group_values[np.asarray(selected, dtype=int)].tolist())
    group_counts = tuple(sorted(counts.items(), key=lambda item: str(item[0])))
    passed = bool(
        full_rank
        and d_efficiency + EPSILON >= float(minimum_d_efficiency)
        and g_ratio <= float(maximum_g_risk_ratio) + EPSILON
    )
    return InformationCertificate(
        determinant=float(determinant),
        d_efficiency=d_efficiency,
        max_ridge_leverage=float(leverage),
        g_risk_ratio=g_ratio,
        group_counts=group_counts,
        passed=passed,
    )


def _same_group_swap_certificate(
    current_gram: np.ndarray,
    current_ridge_inverse: np.ndarray,
    outgoing_feature: np.ndarray,
    incoming_feature: np.ndarray,
    reference_features: np.ndarray,
    group_counts: tuple[tuple[Hashable, int], ...],
    *,
    baseline_determinant: float,
    baseline_max_ridge_leverage: float,
    minimum_d_efficiency: float,
    maximum_g_risk_ratio: float,
    ridge_lambda: float,
) -> InformationCertificate:
    outgoing = np.asarray(outgoing_feature, dtype=np.float64)
    incoming = np.asarray(incoming_feature, dtype=np.float64)
    gram = (
        np.asarray(current_gram, dtype=np.float64)
        - np.outer(outgoing, outgoing)
        + np.outer(incoming, incoming)
    )
    sign, log_determinant = np.linalg.slogdet(gram)
    if sign <= 0:
        return InformationCertificate(
            determinant=0.0,
            d_efficiency=0.0,
            max_ridge_leverage=float("inf"),
            g_risk_ratio=float("inf"),
            group_counts=group_counts,
            passed=False,
        )
    determinant = float(np.exp(log_determinant))
    d_efficiency = float(
        (determinant / float(baseline_determinant)) ** (1.0 / gram.shape[0])
    )
    if d_efficiency + EPSILON < float(minimum_d_efficiency):
        return InformationCertificate(
            determinant=determinant,
            d_efficiency=d_efficiency,
            max_ridge_leverage=float("inf"),
            g_risk_ratio=float("inf"),
            group_counts=group_counts,
            passed=False,
        )

    inverse = np.asarray(current_ridge_inverse, dtype=np.float64)
    removal_direction = inverse @ outgoing
    removal_denominator = float(1.0 - outgoing @ removal_direction)
    if removal_denominator > 1e-10:
        removed_inverse = inverse + np.outer(
            removal_direction, removal_direction
        ) / removal_denominator
        addition_direction = removed_inverse @ incoming
        updated_inverse = removed_inverse - np.outer(
            addition_direction, addition_direction
        ) / float(1.0 + incoming @ addition_direction)
    else:
        updated_inverse = np.linalg.inv(
            float(ridge_lambda) * np.eye(gram.shape[0]) + gram
        )
    solved = np.asarray(reference_features, dtype=np.float64) @ updated_inverse
    leverage = float(
        np.max(
            np.einsum(
                "ij,ij->i",
                np.asarray(reference_features, dtype=np.float64),
                solved,
            )
        )
    )
    g_ratio = float(leverage / float(baseline_max_ridge_leverage))
    return InformationCertificate(
        determinant=determinant,
        d_efficiency=d_efficiency,
        max_ridge_leverage=leverage,
        g_risk_ratio=g_ratio,
        group_counts=group_counts,
        passed=bool(g_ratio <= float(maximum_g_risk_ratio) + EPSILON),
    )


def best_dominance_exchange(
    witness: Sequence[int],
    selected_prefix: Sequence[int],
    frozen_probability: np.ndarray,
    current_probability: np.ndarray,
    design_features: np.ndarray,
    reference_features: np.ndarray,
    groups: Sequence[Hashable],
    *,
    baseline_determinant: float,
    baseline_max_ridge_leverage: float,
    minimum_d_efficiency: float = 0.8,
    maximum_g_risk_ratio: float = 1.25,
    ridge_lambda: float = 1.0,
) -> ExchangeSearch:
    witness_set = set(int(index) for index in witness)
    selected_set = set(int(index) for index in selected_prefix)
    if len(witness_set) != len(tuple(witness)):
        raise ValueError("witness must contain unique indices")
    if not selected_set.issubset(witness_set):
        raise ValueError("selected prefix must be contained in the witness")
    frozen = np.asarray(frozen_probability, dtype=np.float64)
    current = np.asarray(current_probability, dtype=np.float64)
    group_values = np.asarray(groups, dtype=object)
    if frozen.shape != current.shape or frozen.shape != (len(group_values),):
        raise ValueError("score vectors must align with groups")

    outgoing_indices = sorted(witness_set - selected_set)
    incoming_indices = sorted(set(range(len(group_values))) - witness_set)
    witness_indices = np.asarray(sorted(witness_set), dtype=int)
    witness_matrix = np.asarray(design_features, dtype=np.float64)[witness_indices]
    current_gram = witness_matrix.T @ witness_matrix
    current_ridge_inverse = np.linalg.inv(
        float(ridge_lambda) * np.eye(current_gram.shape[0]) + current_gram
    )
    counts = Counter(group_values[witness_indices].tolist())
    group_counts = tuple(sorted(counts.items(), key=lambda item: str(item[0])))
    best: WitnessExchange | None = None
    best_key: tuple[float, ...] | None = None
    dominance_count = 0
    certified_count = 0
    for outgoing in outgoing_indices:
        for incoming in incoming_indices:
            if group_values[incoming] != group_values[outgoing]:
                continue
            frozen_gain = float(frozen[incoming] - frozen[outgoing])
            current_gain = float(current[incoming] - current[outgoing])
            if frozen_gain < -EPSILON or current_gain < -EPSILON:
                continue
            if max(frozen_gain, current_gain) <= EPSILON:
                continue
            dominance_count += 1
            certificate = _same_group_swap_certificate(
                current_gram,
                current_ridge_inverse,
                np.asarray(design_features, dtype=np.float64)[outgoing],
                np.asarray(design_features, dtype=np.float64)[incoming],
                reference_features,
                group_counts,
                baseline_determinant=baseline_determinant,
                baseline_max_ridge_leverage=baseline_max_ridge_leverage,
                minimum_d_efficiency=minimum_d_efficiency,
                maximum_g_risk_ratio=maximum_g_risk_ratio,
                ridge_lambda=ridge_lambda,
            )
            if not certificate.passed:
                continue
            certified_count += 1
            key = (
                min(frozen_gain, current_gain),
                frozen_gain + current_gain,
                frozen_gain,
                current_gain,
                -float(incoming),
                -float(outgoing),
            )
            if best_key is None or key > best_key:
                best_key = key
                best = WitnessExchange(
                    incoming=incoming,
                    outgoing=outgoing,
                    frozen_gain=frozen_gain,
                    current_gain=current_gain,
                    certificate=certificate,
                )
    return ExchangeSearch(
        exchange=best,
        dominance_pair_count=dominance_count,
        certified_pair_count=certified_count,
    )


def _standardize_search(
    development_features: np.ndarray, pool_features: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    development = np.asarray(development_features, dtype=np.float64)
    pool = np.asarray(pool_features, dtype=np.float64)
    if development.ndim != 2 or pool.ndim != 2 or development.shape[1] != pool.shape[1]:
        raise ValueError("development and pool search features are incompatible")
    center = development.mean(axis=0, keepdims=True)
    scale = development.std(axis=0, keepdims=True) + 1e-8
    return (development - center) / scale, (pool - center) / scale


def frozen_failure_probability(
    development_features: np.ndarray,
    development_labels: np.ndarray,
    pool_features: np.ndarray,
    *,
    neighbors: int = 25,
    prior: float = 1.0,
) -> np.ndarray:
    development, pool = _standardize_search(development_features, pool_features)
    return knn_probability_state(
        development,
        np.asarray(development_labels, dtype=int),
        pool,
        neighbors,
        prior,
    )[0]


def dual_score_witness_order(
    development_search: np.ndarray,
    development_labels: np.ndarray,
    pool_search: np.ndarray,
    pool_labels: np.ndarray,
    design_features: np.ndarray,
    reference_features: np.ndarray,
    groups: Sequence[Hashable],
    initial_witness: Sequence[int],
    budget: int,
    *,
    minimum_d_efficiency: float = 0.8,
    maximum_g_risk_ratio: float = 1.25,
    ridge_lambda: float = 1.0,
    neighbors: int = 25,
    prior: float = 1.0,
    dominance_mode: str = "dual",
) -> DualScoreWitnessSelection:
    pool_y = np.asarray(pool_labels, dtype=int)
    group_values = np.asarray(groups, dtype=object)
    witness = set(int(index) for index in initial_witness)
    if len(witness) != int(budget):
        raise ValueError("initial witness size must equal the query budget")
    if pool_y.shape != (len(group_values),):
        raise ValueError("pool labels and groups are incompatible")
    if dominance_mode not in {"dual", "frozen", "current"}:
        raise ValueError("dominance_mode must be dual, frozen, or current")
    development, pool = _standardize_search(development_search, pool_search)
    labels = np.asarray(development_labels, dtype=int).copy()
    if labels.shape != (len(development),):
        raise ValueError("development labels are incompatible")

    design = np.asarray(design_features, dtype=np.float64)
    references = np.asarray(reference_features, dtype=np.float64)
    initial_indices = tuple(sorted(witness))
    baseline_determinant, _ = shared_affine_determinant(
        design, group_values, initial_indices
    )
    baseline_leverage = max_ridge_leverage(
        design[np.asarray(initial_indices, dtype=int)], references, ridge_lambda
    )
    initial_certificate = information_certificate(
        design,
        references,
        group_values,
        initial_indices,
        baseline_determinant=baseline_determinant,
        baseline_max_ridge_leverage=baseline_leverage,
        minimum_d_efficiency=minimum_d_efficiency,
        maximum_g_risk_ratio=maximum_g_risk_ratio,
        ridge_lambda=ridge_lambda,
    )
    if not initial_certificate.passed:
        raise RuntimeError("initial static witness failed its own certificate")

    frozen_probability = knn_probability_state(
        development, labels, pool, neighbors, prior
    )[0]
    labeled_features = development.copy()
    labeled_labels = labels.copy()
    selected: list[int] = []
    steps: list[WitnessStep] = []
    for step in range(int(budget)):
        current_probability = knn_probability_state(
            labeled_features, labeled_labels, pool, neighbors, prior
        )[0]
        if dominance_mode == "dual":
            exchange_frozen = frozen_probability
            exchange_current = current_probability
        elif dominance_mode == "frozen":
            exchange_frozen = frozen_probability
            exchange_current = frozen_probability
        else:
            exchange_frozen = current_probability
            exchange_current = current_probability
        exchange_search = best_dominance_exchange(
            tuple(sorted(witness)),
            selected,
            exchange_frozen,
            exchange_current,
            design,
            references,
            group_values,
            baseline_determinant=baseline_determinant,
            baseline_max_ridge_leverage=baseline_leverage,
            minimum_d_efficiency=minimum_d_efficiency,
            maximum_g_risk_ratio=maximum_g_risk_ratio,
            ridge_lambda=ridge_lambda,
        )
        exchange = exchange_search.exchange
        if exchange is not None:
            witness.remove(exchange.outgoing)
            witness.add(exchange.incoming)

        unqueried = [index for index in range(len(pool)) if index not in set(selected)]
        candidates, ens_scores = ens_candidate_scores(
            labeled_features,
            labeled_labels,
            pool,
            unqueried,
            int(budget) - step,
            candidate_limit=0,
            neighbors=neighbors,
            prior=prior,
        )
        score_by_index = np.full(len(pool), -np.inf, dtype=np.float64)
        score_by_index[candidates] = ens_scores
        witness_unqueried = sorted(witness - set(selected))
        if not witness_unqueried:
            raise RuntimeError("terminal witness has no unqueried completion point")
        chosen = max(
            witness_unqueried,
            key=lambda index: (float(score_by_index[index]), -int(index)),
        )
        selected.append(int(chosen))
        labeled_features = np.vstack([labeled_features, pool[chosen]])
        labeled_labels = np.append(labeled_labels, pool_y[chosen])
        current_certificate = information_certificate(
            design,
            references,
            group_values,
            tuple(sorted(witness)),
            baseline_determinant=baseline_determinant,
            baseline_max_ridge_leverage=baseline_leverage,
            minimum_d_efficiency=minimum_d_efficiency,
            maximum_g_risk_ratio=maximum_g_risk_ratio,
            ridge_lambda=ridge_lambda,
        )
        prefix_verified = bool(
            set(selected).issubset(witness) and current_certificate.passed
        )
        if not prefix_verified:
            raise RuntimeError("DIWS lost its terminal information witness")
        steps.append(
            WitnessStep(
                step=step,
                chosen=int(chosen),
                exchange=exchange,
                dominance_pair_count=exchange_search.dominance_pair_count,
                certified_pair_count=exchange_search.certified_pair_count,
                witness=tuple(sorted(witness)),
                prefix_completion_verified=prefix_verified,
            )
        )

    final_witness = tuple(sorted(witness))
    if set(selected) != witness:
        raise RuntimeError("terminal queried set differs from its DIWS witness")
    final_certificate = information_certificate(
        design,
        references,
        group_values,
        final_witness,
        baseline_determinant=baseline_determinant,
        baseline_max_ridge_leverage=baseline_leverage,
        minimum_d_efficiency=minimum_d_efficiency,
        maximum_g_risk_ratio=maximum_g_risk_ratio,
        ridge_lambda=ridge_lambda,
    )
    return DualScoreWitnessSelection(
        order=tuple(selected),
        initial_witness=initial_indices,
        final_witness=final_witness,
        initial_certificate=initial_certificate,
        final_certificate=final_certificate,
        frozen_probability=tuple(float(value) for value in frozen_probability),
        steps=tuple(steps),
    )
