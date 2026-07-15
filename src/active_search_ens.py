from __future__ import annotations

from typing import Sequence

import numpy as np


def fit_binary_posterior(features: np.ndarray, labels: np.ndarray, random_state: int = 0):
    try:
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("ENS requires scikit-learn") from exc

    features = np.asarray(features, dtype=np.float64)
    labels = np.asarray(labels, dtype=int)
    if features.ndim != 2 or labels.shape != (len(features),):
        raise ValueError("features and labels have incompatible shapes")
    if len(np.unique(labels)) < 2:
        raise ValueError("binary posterior requires both label classes")
    model = make_pipeline(
        StandardScaler(),
        LogisticRegression(
            C=1.0,
            class_weight="balanced",
            max_iter=2000,
            random_state=random_state,
        ),
    )
    model.fit(features, labels)
    return model


def largest_probability_sum(probabilities: np.ndarray, count: int) -> float:
    probabilities = np.asarray(probabilities, dtype=np.float64)
    if count <= 0 or not len(probabilities):
        return 0.0
    count = min(count, len(probabilities))
    if count == len(probabilities):
        return float(probabilities.sum())
    threshold = len(probabilities) - count
    return float(np.partition(probabilities, threshold)[threshold:].sum())


def knn_probability_state(
    labeled_features: np.ndarray,
    labeled_labels: np.ndarray,
    query_features: np.ndarray,
    neighbors: int,
    prior: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, int]:
    if neighbors < 1:
        raise ValueError("neighbors must be positive")
    if prior <= 0:
        raise ValueError("prior must be positive")
    count = min(neighbors, len(labeled_features))
    if count < 1:
        raise ValueError("at least one labeled point is required")
    distances = np.linalg.norm(
        query_features[:, None, :] - labeled_features[None, :, :], axis=2
    )
    nearest = np.argpartition(distances, count - 1, axis=1)[:, :count]
    nearest_distances = np.take_along_axis(distances, nearest, axis=1)
    boundary_position = np.argmax(nearest_distances, axis=1)
    boundary_index = nearest[np.arange(len(query_features)), boundary_position]
    positive_count = labeled_labels[nearest].sum(axis=1).astype(np.float64)
    probability = (positive_count + prior) / (count + 2.0 * prior)
    boundary_distance = distances[np.arange(len(query_features)), boundary_index]
    boundary_label = labeled_labels[boundary_index].astype(np.float64)
    return probability, positive_count, boundary_distance, boundary_label, count


def ens_candidate_scores(
    labeled_features: np.ndarray,
    labeled_labels: np.ndarray,
    pool_features: np.ndarray,
    remaining_indices: Sequence[int],
    remaining_budget: int,
    candidate_limit: int = 0,
    neighbors: int = 25,
    prior: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Equation (7) of Jiang et al. (2017) under a smoothed k-NN posterior.

    A positive candidate limit is an explicitly reported computational screen
    by current posterior. Zero evaluates every remaining candidate.
    """
    remaining = np.asarray(remaining_indices, dtype=int)
    if remaining_budget < 1:
        raise ValueError("remaining_budget must be positive")
    current_probability, positive_count, boundary_distance, boundary_label, count = (
        knn_probability_state(
            labeled_features,
            labeled_labels,
            pool_features[remaining],
            neighbors,
            prior,
        )
    )

    if candidate_limit > 0 and len(remaining) > candidate_limit:
        screen = np.argsort(-current_probability, kind="stable")[:candidate_limit]
    else:
        screen = np.arange(len(remaining), dtype=int)
    candidates = remaining[screen]
    scores = np.full(len(candidates), -np.inf, dtype=np.float64)

    future_count = remaining_budget - 1
    for position, candidate in enumerate(candidates):
        candidate_position = int(screen[position])
        probability = float(current_probability[candidate_position])
        future_mask = np.arange(len(remaining)) != candidate_position
        future_features = pool_features[remaining[future_mask]]
        if count < neighbors:
            enters_neighborhood = np.ones(len(future_features), dtype=bool)
            denominator = count + 1 + 2.0 * prior
            replaced_label = np.zeros(len(future_features), dtype=np.float64)
        else:
            candidate_distance = np.linalg.norm(
                future_features - pool_features[candidate], axis=1
            )
            enters_neighborhood = candidate_distance < boundary_distance[future_mask]
            denominator = count + 2.0 * prior
            replaced_label = boundary_label[future_mask]
        future_positive = positive_count[future_mask]
        conditioned_zero = (
            future_positive - enters_neighborhood * replaced_label + prior
        ) / denominator
        conditioned_one = (
            future_positive
            + enters_neighborhood * (1.0 - replaced_label)
            + prior
        ) / denominator
        future_utility = (
            largest_probability_sum(conditioned_zero, future_count),
            largest_probability_sum(conditioned_one, future_count),
        )
        scores[position] = (
            probability
            + (1.0 - probability) * future_utility[0]
            + probability * future_utility[1]
        )
    return candidates, scores


def ens_order(
    development_features: np.ndarray,
    development_labels: np.ndarray,
    pool_features: np.ndarray,
    pool_labels: np.ndarray,
    budget: int,
    candidate_limit: int = 0,
    neighbors: int = 25,
    prior: float = 1.0,
) -> list[int]:
    """Return a budget-aware ENS prefix followed by a deterministic greedy tail."""
    pool_features = np.asarray(pool_features, dtype=np.float64)
    pool_labels = np.asarray(pool_labels, dtype=int)
    if pool_labels.shape != (len(pool_features),):
        raise ValueError("pool features and labels have incompatible shapes")
    budget = min(int(budget), len(pool_features))
    if budget < 1:
        raise ValueError("budget must be positive")

    development_features = np.asarray(development_features, dtype=np.float64)
    mean = development_features.mean(axis=0, keepdims=True)
    scale = development_features.std(axis=0, keepdims=True) + 1e-8
    labeled_features = ((development_features - mean) / scale).copy()
    pool_features = (pool_features - mean) / scale
    labeled_labels = np.asarray(development_labels, dtype=int).copy()
    remaining = list(range(len(pool_features)))
    selected: list[int] = []
    for step in range(budget):
        candidates, scores = ens_candidate_scores(
            labeled_features,
            labeled_labels,
            pool_features,
            remaining,
            budget - step,
            candidate_limit,
            neighbors,
            prior,
        )
        chosen = int(candidates[int(np.argmax(scores))])
        selected.append(chosen)
        remaining.remove(chosen)
        labeled_features = np.vstack([labeled_features, pool_features[chosen]])
        labeled_labels = np.append(labeled_labels, pool_labels[chosen])

    if remaining:
        tail_probability = knn_probability_state(
            labeled_features,
            labeled_labels,
            pool_features[remaining],
            neighbors,
            prior,
        )[0]
        selected.extend(
            int(remaining[index])
            for index in np.argsort(-tail_probability, kind="stable")
        )
    return selected
