from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from active_search_ens import ens_candidate_scores, knn_probability_state


@dataclass
class RadiusConstrainedTrajectory:
    order: list[int]
    streams: list[str]
    covering_risks: list[float]
    feasible_counts: list[int]


def standardize_coverage(
    development_features: np.ndarray, pool_features: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    development = np.asarray(development_features, dtype=np.float64)
    pool = np.asarray(pool_features, dtype=np.float64)
    mean = development.mean(axis=0, keepdims=True)
    scale = development.std(axis=0, keepdims=True) + 1e-8
    return (development - mean) / scale, (pool - mean) / scale


def squared_distances(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    left = np.asarray(left, dtype=np.float64)
    right = np.asarray(right, dtype=np.float64)
    distances = (
        np.sum(left**2, axis=1)[:, None]
        + np.sum(right**2, axis=1)[None, :]
        - 2.0 * (left @ right.T)
    )
    return np.maximum(distances, 0.0)


def candidate_covering_risks(
    nearest_selected_sq: np.ndarray,
    development_pool_sq: np.ndarray,
    candidates: np.ndarray | list[int] | None = None,
) -> np.ndarray:
    nearest = np.asarray(nearest_selected_sq, dtype=np.float64)
    distances = np.asarray(development_pool_sq, dtype=np.float64)
    if candidates is not None:
        distances = distances[:, np.asarray(candidates, dtype=int)]
    return np.minimum(nearest[:, None], distances).max(axis=0)


def radius_support_order(
    development_features: np.ndarray, pool_features: np.ndarray
) -> tuple[list[int], list[float]]:
    development, pool = standardize_coverage(
        development_features, pool_features
    )
    distances = squared_distances(development, pool)
    nearest = np.full(len(development), np.inf, dtype=np.float64)
    remaining = list(range(len(pool)))
    order: list[int] = []
    risks: list[float] = []
    while remaining:
        candidate_risks = candidate_covering_risks(
            nearest, distances, remaining
        )
        position = int(np.argmin(candidate_risks))
        chosen = int(remaining.pop(position))
        nearest = np.minimum(nearest, distances[:, chosen])
        order.append(chosen)
        risks.append(float(candidate_risks[position]))
    return order, risks


def radius_constrained_order(
    development_search_features: np.ndarray,
    development_failure_labels: np.ndarray,
    development_coverage_features: np.ndarray,
    pool_search_features: np.ndarray,
    pool_failure_labels: np.ndarray,
    pool_coverage_features: np.ndarray,
    budget: int,
    certificate_factor: float = 1.5,
    ens_neighbors: int = 25,
    ens_prior: float = 1.0,
) -> RadiusConstrainedTrajectory:
    if certificate_factor < 1.0:
        raise ValueError("certificate_factor must be at least one")
    pool_search = np.asarray(pool_search_features, dtype=np.float64)
    pool_labels = np.asarray(pool_failure_labels, dtype=int)
    if pool_labels.shape != (len(pool_search),):
        raise ValueError("pool features and labels have incompatible shapes")
    budget = min(int(budget), len(pool_search))
    if budget < 1:
        raise ValueError("budget must be positive")

    dev_coverage, pool_coverage = standardize_coverage(
        development_coverage_features, pool_coverage_features
    )
    distances = squared_distances(dev_coverage, pool_coverage)
    _support_order, support_risks = radius_support_order(
        development_coverage_features, pool_coverage_features
    )
    nearest = np.full(len(dev_coverage), np.inf, dtype=np.float64)

    dev_search = np.asarray(development_search_features, dtype=np.float64)
    search_mean = dev_search.mean(axis=0, keepdims=True)
    search_scale = dev_search.std(axis=0, keepdims=True) + 1e-8
    labeled_search = (dev_search - search_mean) / search_scale
    pool_search = (pool_search - search_mean) / search_scale
    labeled_labels = np.asarray(development_failure_labels, dtype=int).copy()

    remaining = list(range(len(pool_search)))
    selected: list[int] = []
    streams: list[str] = []
    risks: list[float] = []
    feasible_counts: list[int] = []
    for step in range(budget):
        candidates, search_scores = ens_candidate_scores(
            labeled_search,
            labeled_labels,
            pool_search,
            remaining,
            budget - step,
            candidate_limit=0,
            neighbors=ens_neighbors,
            prior=ens_prior,
        )
        candidate_risks = candidate_covering_risks(
            nearest, distances, candidates
        )
        threshold = certificate_factor * support_risks[step]
        feasible = candidate_risks <= threshold + 1e-12
        if np.any(feasible):
            positions = np.flatnonzero(feasible)
            chosen_position = int(
                positions[int(np.argmax(search_scores[positions]))]
            )
            stream = (
                "search"
                if chosen_position == int(np.argmax(search_scores))
                else "certificate"
            )
        else:
            chosen_position = int(np.argmin(candidate_risks))
            stream = "certificate_fallback"
        chosen = int(candidates[chosen_position])
        selected.append(chosen)
        streams.append(stream)
        risks.append(float(candidate_risks[chosen_position]))
        feasible_counts.append(int(feasible.sum()))
        nearest = np.minimum(nearest, distances[:, chosen])
        remaining.remove(chosen)
        labeled_search = np.vstack([labeled_search, pool_search[chosen]])
        labeled_labels = np.append(labeled_labels, pool_labels[chosen])

    if remaining:
        probability = knn_probability_state(
            labeled_search,
            labeled_labels,
            pool_search[remaining],
            ens_neighbors,
            ens_prior,
        )[0]
        selected.extend(
            int(remaining[position])
            for position in np.argsort(-probability, kind="stable")
        )
        streams.extend(["tail"] * len(remaining))
    return RadiusConstrainedTrajectory(
        selected, streams, risks, feasible_counts
    )
