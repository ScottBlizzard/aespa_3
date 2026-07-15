from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

import numpy as np

from prefix_extendible_group_search import (
    CompletionPreservingTrajectory,
    CompletionResult,
    completion_preserving_ens_order,
    quota_bounds,
    solve_completion,
)


@dataclass(frozen=True)
class PartitionSupport:
    coverage: np.ndarray
    reference_rows: np.ndarray
    row_metadata: tuple[Mapping[str, int], ...]
    tree_count: int


@dataclass(frozen=True)
class PartitionSelection:
    order: tuple[int, ...]
    initial_completion: CompletionResult
    trajectory: CompletionPreservingTrajectory
    support: PartitionSupport


def fit_effect_partition(
    development_features: np.ndarray,
    development_effects: np.ndarray,
    *,
    estimators: int,
    max_depth: int,
    min_samples_leaf: int,
    random_state: int = 0,
):
    """Fit only the frozen partition structure used by the correction reader."""
    from sklearn.ensemble import ExtraTreesRegressor

    features = np.asarray(development_features, dtype=np.float64)
    effects = np.asarray(development_effects, dtype=np.float64)
    if features.ndim != 2 or effects.shape != (len(features),):
        raise ValueError("development features/effects have incompatible shapes")
    if estimators < 1 or max_depth < 1 or min_samples_leaf < 1:
        raise ValueError("partition parameters must be positive")
    return ExtraTreesRegressor(
        n_estimators=int(estimators),
        max_depth=int(max_depth),
        min_samples_leaf=int(min_samples_leaf),
        max_features=1.0,
        random_state=int(random_state),
        n_jobs=1,
    ).fit(features, effects)


def _parent_nodes(tree: Any) -> np.ndarray:
    parent = np.full(tree.node_count, -1, dtype=int)
    for node, child in enumerate(tree.children_left):
        if child >= 0:
            parent[int(child)] = int(node)
    for node, child in enumerate(tree.children_right):
        if child >= 0:
            parent[int(child)] = int(node)
    return parent


def build_partition_support(
    partition: Any,
    pool_features: np.ndarray,
    reference_features: np.ndarray,
) -> PartitionSupport:
    """Map every tree/reference pair to its deepest pool-supported cell."""
    pool = np.asarray(pool_features, dtype=np.float64)
    reference = np.asarray(reference_features, dtype=np.float64)
    if pool.ndim != 2 or reference.ndim != 2 or pool.shape[1] != reference.shape[1]:
        raise ValueError("pool and reference features must share a 2D feature space")
    if not len(pool) or not len(reference):
        raise ValueError("pool and reference sets must be nonempty")

    unique_rows: list[np.ndarray] = []
    metadata: list[dict[str, int]] = []
    row_lookup: dict[bytes, int] = {}
    reference_rows = np.empty((len(reference), len(partition.estimators_)), dtype=int)

    for tree_index, estimator in enumerate(partition.estimators_):
        tree = estimator.tree_
        parent = _parent_nodes(tree)
        pool_path = estimator.decision_path(pool).toarray().astype(bool)
        reference_leaves = estimator.apply(reference).astype(int)
        for reference_index, leaf in enumerate(reference_leaves):
            node = int(leaf)
            members = pool_path[:, node]
            while not np.any(members):
                node = int(parent[node])
                if node < 0:
                    raise RuntimeError("tree root has no pool support")
                members = pool_path[:, node]
            key = np.ascontiguousarray(members, dtype=np.uint8).tobytes()
            row_index = row_lookup.get(key)
            if row_index is None:
                row_index = len(unique_rows)
                row_lookup[key] = row_index
                unique_rows.append(np.asarray(members, dtype=bool))
                metadata.append(
                    {
                        "tree_index": int(tree_index),
                        "node_index": int(node),
                        "reference_count": 0,
                        "candidate_count": int(np.sum(members)),
                    }
                )
            metadata[row_index]["reference_count"] += 1
            reference_rows[reference_index, tree_index] = int(row_index)

    coverage = np.stack(unique_rows)
    if not np.all(coverage.any(axis=1)):
        raise RuntimeError("partition support contains an empty candidate cell")
    return PartitionSupport(
        coverage=coverage,
        reference_rows=reference_rows,
        row_metadata=tuple(dict(row) for row in metadata),
        tree_count=len(partition.estimators_),
    )


def partition_median_predict(
    support: PartitionSupport,
    selected_indices: Sequence[int],
    selected_effect_source: np.ndarray,
) -> tuple[np.ndarray, int]:
    """Predict scalar effects from queried medians in fixed support cells."""
    effects = np.asarray(selected_effect_source, dtype=np.float64)
    selected = np.asarray(tuple(int(index) for index in selected_indices), dtype=int)
    if effects.shape != (support.coverage.shape[1],):
        raise ValueError("effect source must have one value per pool candidate")
    if not len(selected) or len(np.unique(selected)) != len(selected):
        raise ValueError("selected indices must be nonempty and unique")
    global_median = float(np.median(effects[selected]))
    row_values = np.full(len(support.coverage), global_median, dtype=np.float64)
    unsupported = 0
    for row_index, row in enumerate(support.coverage):
        members = selected[row[selected]]
        if len(members):
            row_values[row_index] = float(np.median(effects[members]))
        else:
            unsupported += 1
    tree_predictions = row_values[support.reference_rows]
    return np.median(tree_predictions, axis=1), int(unsupported)


def select_completion_preserving_partition_ens(
    development_search_features: np.ndarray,
    development_failure_labels: np.ndarray,
    pool_search_features: np.ndarray,
    pool_failure_labels: np.ndarray,
    pool_groups: np.ndarray,
    support: PartitionSupport,
    budget: int,
    *,
    neighbors: int = 25,
    prior: float = 1.0,
    backend: str = "cp_sat",
    initial_time_limit: float = 10.0,
    completion_time_limit: float = 2.0,
    random_seed: int = 0,
) -> PartitionSelection:
    lower, upper = quota_bounds(pool_groups, int(budget))
    initial = solve_completion(
        support.coverage,
        pool_groups,
        int(budget),
        lower,
        upper,
        backend=backend,
        time_limit=float(initial_time_limit),
        random_seed=int(random_seed),
    )
    if not initial.verified or initial.witness is None:
        raise RuntimeError(
            f"no verified initial partition completion: {initial.status}"
        )
    trajectory = completion_preserving_ens_order(
        development_search_features,
        development_failure_labels,
        pool_search_features,
        pool_failure_labels,
        support.coverage,
        pool_groups,
        int(budget),
        lower,
        upper,
        initial.witness,
        neighbors=int(neighbors),
        prior=float(prior),
        backend=backend,
        time_limit=float(completion_time_limit),
        random_seed=int(random_seed),
    )
    return PartitionSelection(
        order=trajectory.order,
        initial_completion=initial,
        trajectory=trajectory,
        support=support,
    )
