from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from active_search_ens import ens_candidate_scores, knn_probability_state


@dataclass
class InformationConstrainedTrajectory:
    order: list[int]
    streams: list[str]
    information_risks: list[float]
    feasible_counts: list[int]


def pca_information_features(
    development_features: np.ndarray,
    pool_features: np.ndarray,
    development_descriptors: np.ndarray,
    pool_descriptors: np.ndarray,
    components: int,
) -> tuple[np.ndarray, np.ndarray]:
    development_features = np.asarray(development_features, dtype=np.float64)
    pool_features = np.asarray(pool_features, dtype=np.float64)
    mean = development_features.mean(axis=0, keepdims=True)
    scale = development_features.std(axis=0, keepdims=True) + 1e-8
    dev_z = (development_features - mean) / scale
    pool_z = (pool_features - mean) / scale
    _, _, right = np.linalg.svd(dev_z, full_matrices=False)
    count = min(max(int(components), 1), len(right))
    dev_pca = dev_z @ right[:count].T
    pool_pca = pool_z @ right[:count].T

    descriptors = np.asarray(development_descriptors, dtype=np.float64)
    descriptor_mean = descriptors.mean(axis=0, keepdims=True)
    descriptor_scale = descriptors.std(axis=0, keepdims=True) + 1e-8
    dev_desc = (descriptors - descriptor_mean) / descriptor_scale
    pool_desc = (
        np.asarray(pool_descriptors, dtype=np.float64) - descriptor_mean
    ) / descriptor_scale
    dev_information = np.column_stack([dev_pca, dev_desc, np.ones(len(dev_pca))])
    pool_information = np.column_stack([pool_pca, pool_desc, np.ones(len(pool_pca))])
    return dev_information, pool_information


def information_risk(
    inverse_design: np.ndarray, deployment_covariance: np.ndarray
) -> float:
    return float(np.trace(deployment_covariance @ inverse_design))


def updated_inverse(inverse_design: np.ndarray, features: np.ndarray) -> np.ndarray:
    features = np.asarray(features, dtype=np.float64)
    projected = inverse_design @ features
    denominator = 1.0 + float(features @ projected)
    return inverse_design - np.outer(projected, projected) / denominator


def candidate_information_risks(
    inverse_design: np.ndarray,
    deployment_covariance: np.ndarray,
    candidate_features: np.ndarray,
) -> np.ndarray:
    candidate_features = np.asarray(candidate_features, dtype=np.float64)
    projected = candidate_features @ inverse_design
    denominator = 1.0 + np.einsum("nd,nd->n", projected, candidate_features)
    middle = inverse_design @ deployment_covariance @ inverse_design
    reduction = np.einsum("ni,ij,nj->n", candidate_features, middle, candidate_features)
    return information_risk(inverse_design, deployment_covariance) - reduction / denominator


def aoptimal_order(
    development_information: np.ndarray,
    pool_information: np.ndarray,
    ridge: float,
) -> tuple[list[int], list[float]]:
    if ridge <= 0:
        raise ValueError("information ridge must be positive")
    deployment_covariance = (
        development_information.T @ development_information / len(development_information)
    )
    inverse_design = np.eye(pool_information.shape[1], dtype=np.float64) / ridge
    remaining = list(range(len(pool_information)))
    order: list[int] = []
    risks: list[float] = []
    while remaining:
        candidate_risks = candidate_information_risks(
            inverse_design,
            deployment_covariance,
            pool_information[remaining],
        )
        position = int(np.argmin(candidate_risks))
        chosen = int(remaining.pop(position))
        inverse_design = updated_inverse(inverse_design, pool_information[chosen])
        order.append(chosen)
        risks.append(float(candidate_risks[position]))
    return order, risks


def information_constrained_order(
    development_search_features: np.ndarray,
    development_failure_labels: np.ndarray,
    development_information: np.ndarray,
    pool_search_features: np.ndarray,
    pool_failure_labels: np.ndarray,
    pool_information: np.ndarray,
    budget: int,
    certificate_factor: float,
    information_ridge: float,
    ens_neighbors: int = 25,
    ens_prior: float = 1.0,
) -> InformationConstrainedTrajectory:
    if certificate_factor < 1.0:
        raise ValueError("certificate_factor must be at least one")
    budget = min(max(int(budget), 0), len(pool_information))
    dev_search = np.asarray(development_search_features, dtype=np.float64)
    pool_search = np.asarray(pool_search_features, dtype=np.float64)
    mean = dev_search.mean(axis=0, keepdims=True)
    scale = dev_search.std(axis=0, keepdims=True) + 1e-8
    dev_search = (dev_search - mean) / scale
    pool_search = (pool_search - mean) / scale
    labeled_search = dev_search.copy()
    labeled_failure = np.asarray(development_failure_labels, dtype=int).copy()
    pool_failure_labels = np.asarray(pool_failure_labels, dtype=int)

    _, aoptimal_risks = aoptimal_order(
        development_information,
        pool_information,
        information_ridge,
    )
    deployment_covariance = (
        development_information.T @ development_information / len(development_information)
    )
    inverse_design = np.eye(pool_information.shape[1], dtype=np.float64) / information_ridge
    remaining = list(range(len(pool_information)))
    selected: list[int] = []
    streams: list[str] = []
    risks: list[float] = []
    feasible_counts: list[int] = []

    for step in range(budget):
        candidates, search_scores = ens_candidate_scores(
            labeled_search,
            labeled_failure,
            pool_search,
            remaining,
            budget - step,
            candidate_limit=0,
            neighbors=ens_neighbors,
            prior=ens_prior,
        )
        candidate_risks = candidate_information_risks(
            inverse_design,
            deployment_covariance,
            pool_information[candidates],
        )
        threshold = certificate_factor * aoptimal_risks[step]
        feasible = candidate_risks <= threshold + 1e-12
        if np.any(feasible):
            positions = np.flatnonzero(feasible)
            chosen_position = int(positions[int(np.argmax(search_scores[positions]))])
            stream = "search" if chosen_position == int(np.argmax(search_scores)) else "certificate"
        else:
            chosen_position = int(np.argmin(candidate_risks))
            stream = "certificate_fallback"
        chosen = int(candidates[chosen_position])
        selected.append(chosen)
        streams.append(stream)
        risks.append(float(candidate_risks[chosen_position]))
        feasible_counts.append(int(feasible.sum()))
        inverse_design = updated_inverse(inverse_design, pool_information[chosen])
        remaining.remove(chosen)
        labeled_search = np.vstack([labeled_search, pool_search[chosen]])
        labeled_failure = np.append(labeled_failure, pool_failure_labels[chosen])

    if remaining:
        probability = knn_probability_state(
            labeled_search,
            labeled_failure,
            pool_search[remaining],
            ens_neighbors,
            ens_prior,
        )[0]
        selected.extend(int(remaining[position]) for position in np.argsort(-probability))
        streams.extend(["tail"] * len(remaining))
    return InformationConstrainedTrajectory(selected, streams, risks, feasible_counts)
