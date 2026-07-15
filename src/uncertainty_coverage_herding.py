from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from active_search_ens import knn_probability_state


@dataclass
class HerdingTrajectory:
    order: list[int]
    temperature: float
    length_scale: float
    marginal_gains: list[float]


@dataclass
class AdaptiveHerdingTrajectory:
    order: list[int]
    temperatures: list[float]
    length_scales: list[float]
    marginal_gains: list[float]


def tempered_probability(probability: np.ndarray, temperature: float) -> np.ndarray:
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    probability = np.clip(np.asarray(probability, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    logit = np.log(probability) - np.log1p(-probability)
    return 1.0 / (1.0 + np.exp(-logit / temperature))


def leave_one_out_knn_probability(
    features: np.ndarray,
    labels: np.ndarray,
    neighbors: int,
    prior: float,
) -> np.ndarray:
    features = np.asarray(features, dtype=np.float64)
    labels = np.asarray(labels, dtype=int)
    if len(features) < 2:
        raise ValueError("temperature calibration requires at least two examples")
    count = min(max(int(neighbors), 1), len(features) - 1)
    distances = np.linalg.norm(
        features[:, None, :] - features[None, :, :], axis=2
    )
    np.fill_diagonal(distances, np.inf)
    nearest = np.argpartition(distances, count - 1, axis=1)[:, :count]
    positive = labels[nearest].sum(axis=1).astype(np.float64)
    return (positive + prior) / (count + 2.0 * prior)


def select_temperature(
    probabilities: np.ndarray,
    labels: np.ndarray,
    candidates: Sequence[float],
) -> float:
    labels = np.asarray(labels, dtype=np.float64)
    choices = [float(value) for value in candidates]
    if not choices:
        raise ValueError("at least one temperature candidate is required")
    losses = []
    for temperature in choices:
        calibrated = np.clip(
            tempered_probability(probabilities, temperature), 1e-8, 1.0 - 1e-8
        )
        confidence = np.maximum(calibrated, 1.0 - calibrated)
        correct = ((calibrated >= 0.5) == labels).astype(np.float64)
        edges = np.linspace(0.5, 1.0, 11)
        error = 0.0
        for index in range(len(edges) - 1):
            lower, upper = edges[index], edges[index + 1]
            member = (confidence >= lower) & (
                confidence <= upper if index == len(edges) - 2 else confidence < upper
            )
            if member.any():
                error += float(member.mean()) * abs(
                    float(correct[member].mean()) - float(confidence[member].mean())
                )
        losses.append(error)
    return choices[int(np.argmin(losses))]


def minimum_nonzero_distance(features: np.ndarray) -> float:
    features = np.asarray(features, dtype=np.float64)
    distances = np.linalg.norm(
        features[:, None, :] - features[None, :, :], axis=2
    )
    positive = distances[distances > 1e-12]
    if not len(positive):
        return 1.0
    return max(float(positive.min()), 1e-6)


def uncertainty_weights(probability: np.ndarray, mode: str) -> np.ndarray:
    if mode == "uncertainty":
        # Binary margin uncertainty, rescaled to [0, 1].
        return 1.0 - np.abs(2.0 * probability - 1.0)
    if mode == "failure_mass":
        return probability
    raise ValueError(f"Unknown herding mode {mode!r}")


def greedy_coverage_order(
    labeled_coverage: np.ndarray,
    pool_coverage: np.ndarray,
    weights: np.ndarray,
) -> tuple[list[int], float, list[float]]:
    length_scale = minimum_nonzero_distance(labeled_coverage)
    labeled_sq = np.sum(
        (pool_coverage[:, None, :] - labeled_coverage[None, :, :]) ** 2,
        axis=2,
    )
    current_coverage = np.exp(-labeled_sq / (length_scale**2)).max(axis=1)
    pairwise_sq = np.sum(
        (pool_coverage[:, None, :] - pool_coverage[None, :, :]) ** 2,
        axis=2,
    )
    similarity = np.exp(-pairwise_sq / (length_scale**2))

    remaining = np.ones(len(pool_coverage), dtype=bool)
    order: list[int] = []
    gains: list[float] = []
    for _step in range(len(pool_coverage)):
        marginal = np.maximum(similarity - current_coverage[:, None], 0.0)
        scores = weights @ marginal
        scores[~remaining] = -np.inf
        chosen = int(np.argmax(scores))
        order.append(chosen)
        gains.append(float(scores[chosen]))
        remaining[chosen] = False
        current_coverage = np.maximum(current_coverage, similarity[:, chosen])
    return order, length_scale, gains


def uncertainty_coverage_order(
    development_search_features: np.ndarray,
    development_failure_labels: np.ndarray,
    development_coverage_features: np.ndarray,
    pool_search_features: np.ndarray,
    pool_coverage_features: np.ndarray,
    mode: str,
    neighbors: int = 25,
    prior: float = 1.0,
    temperatures: Sequence[float] = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0),
) -> HerdingTrajectory:
    """Adapt uncertainty coverage to an intervention-failure audit pool.

    `uncertainty` uses 4p(1-p), matching uncertainty-weighted coverage.
    `failure_mass` uses p and is the rare-target adaptation. Pool outcomes are
    intentionally absent from the interface, so the complete order is label-free.
    """
    uncertainty_weights(np.asarray([0.5]), mode)
    dev_search = np.asarray(development_search_features, dtype=np.float64)
    pool_search = np.asarray(pool_search_features, dtype=np.float64)
    search_mean = dev_search.mean(axis=0, keepdims=True)
    search_scale = dev_search.std(axis=0, keepdims=True) + 1e-8
    dev_search = (dev_search - search_mean) / search_scale
    pool_search = (pool_search - search_mean) / search_scale
    labels = np.asarray(development_failure_labels, dtype=int)

    loo_probability = leave_one_out_knn_probability(
        dev_search, labels, neighbors, prior
    )
    temperature = select_temperature(loo_probability, labels, temperatures)
    pool_probability = knn_probability_state(
        dev_search,
        labels,
        pool_search,
        neighbors,
        prior,
    )[0]
    pool_probability = tempered_probability(pool_probability, temperature)
    weights = uncertainty_weights(pool_probability, mode)

    dev_coverage = np.asarray(development_coverage_features, dtype=np.float64)
    pool_coverage = np.asarray(pool_coverage_features, dtype=np.float64)
    coverage_mean = dev_coverage.mean(axis=0, keepdims=True)
    coverage_scale = dev_coverage.std(axis=0, keepdims=True) + 1e-8
    dev_coverage = (dev_coverage - coverage_mean) / coverage_scale
    pool_coverage = (pool_coverage - coverage_mean) / coverage_scale
    order, length_scale, gains = greedy_coverage_order(
        dev_coverage, pool_coverage, weights
    )
    return HerdingTrajectory(order, temperature, length_scale, gains)


def adaptive_uncertainty_coverage_order(
    development_search_features: np.ndarray,
    development_failure_labels: np.ndarray,
    development_coverage_features: np.ndarray,
    pool_search_features: np.ndarray,
    pool_failure_labels: np.ndarray,
    pool_coverage_features: np.ndarray,
    budget: int,
    mode: str,
    neighbors: int = 25,
    prior: float = 1.0,
    temperatures: Sequence[float] = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0),
) -> AdaptiveHerdingTrajectory:
    """Sequential UHerding adaptation that reveals only queried outcomes."""
    uncertainty_weights(np.asarray([0.5]), mode)
    dev_search = np.asarray(development_search_features, dtype=np.float64)
    pool_search = np.asarray(pool_search_features, dtype=np.float64)
    pool_labels = np.asarray(pool_failure_labels, dtype=int)
    dev_coverage = np.asarray(development_coverage_features, dtype=np.float64)
    pool_coverage = np.asarray(pool_coverage_features, dtype=np.float64)
    if not 0 < budget <= len(pool_search):
        raise ValueError("budget must be between one and the pool size")

    search_mean = dev_search.mean(axis=0, keepdims=True)
    search_scale = dev_search.std(axis=0, keepdims=True) + 1e-8
    dev_search = (dev_search - search_mean) / search_scale
    pool_search = (pool_search - search_mean) / search_scale
    coverage_mean = dev_coverage.mean(axis=0, keepdims=True)
    coverage_scale = dev_coverage.std(axis=0, keepdims=True) + 1e-8
    dev_coverage = (dev_coverage - coverage_mean) / coverage_scale
    pool_coverage = (pool_coverage - coverage_mean) / coverage_scale

    labeled_search = dev_search.copy()
    labeled_labels = np.asarray(development_failure_labels, dtype=int).copy()
    pool_norm = np.sum(pool_coverage**2, axis=1)
    pool_pairwise_sq = np.maximum(
        pool_norm[:, None]
        + pool_norm[None, :]
        - 2.0 * (pool_coverage @ pool_coverage.T),
        0.0,
    )
    dev_norm = np.sum(dev_coverage**2, axis=1)
    pool_dev_sq = np.maximum(
        pool_norm[:, None]
        + dev_norm[None, :]
        - 2.0 * (pool_coverage @ dev_coverage.T),
        0.0,
    )
    nearest_labeled_sq = pool_dev_sq.min(axis=1)
    length_scale = minimum_nonzero_distance(dev_coverage)
    remaining = list(range(len(pool_search)))
    order: list[int] = []
    selected_temperatures: list[float] = []
    selected_scales: list[float] = []
    selected_gains: list[float] = []
    for _step in range(budget):
        loo_probability = leave_one_out_knn_probability(
            labeled_search, labeled_labels, neighbors, prior
        )
        temperature = select_temperature(
            loo_probability, labeled_labels, temperatures
        )
        remaining_search = pool_search[remaining]
        probability = knn_probability_state(
            labeled_search,
            labeled_labels,
            remaining_search,
            neighbors,
            prior,
        )[0]
        probability = tempered_probability(probability, temperature)
        weights = uncertainty_weights(probability, mode)
        remaining_array = np.asarray(remaining, dtype=int)
        current_coverage = np.exp(
            -nearest_labeled_sq[remaining_array] / (length_scale**2)
        )
        similarity = np.exp(
            -pool_pairwise_sq[np.ix_(remaining_array, remaining_array)]
            / (length_scale**2)
        )
        marginal = np.maximum(similarity - current_coverage[:, None], 0.0)
        scores = weights @ marginal
        local_index = int(np.argmax(scores))
        gain = float(scores[local_index])
        global_index = remaining.pop(local_index)
        order.append(global_index)
        selected_temperatures.append(temperature)
        selected_scales.append(length_scale)
        selected_gains.append(gain)
        labeled_search = np.vstack([labeled_search, pool_search[global_index]])
        labeled_labels = np.append(labeled_labels, pool_labels[global_index])
        nearest_labeled_sq = np.minimum(
            nearest_labeled_sq, pool_pairwise_sq[:, global_index]
        )
        new_distances = [
            value
            for value in pool_dev_sq[global_index]
            if value > 1e-12
        ]
        new_distances.extend(
            pool_pairwise_sq[global_index, selected]
            for selected in order[:-1]
            if pool_pairwise_sq[global_index, selected] > 1e-12
        )
        if new_distances:
            length_scale = min(
                length_scale, float(np.sqrt(min(new_distances)))
            )
    return AdaptiveHerdingTrajectory(
        order,
        selected_temperatures,
        selected_scales,
        selected_gains,
    )
