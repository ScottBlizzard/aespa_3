from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np

from active_search_ens import ens_candidate_scores, knn_probability_state


@dataclass
class RiskConstrainedTrajectory:
    order: list[int]
    streams: list[str]
    proxy_risks: list[float]
    feasible_counts: list[int]


def standardize_from_reference(
    reference: np.ndarray, *arrays: np.ndarray
) -> tuple[np.ndarray, ...]:
    reference = np.asarray(reference, dtype=np.float64)
    mean = reference.mean(axis=0, keepdims=True)
    scale = reference.std(axis=0, keepdims=True) + 1e-8
    return tuple((np.asarray(array, dtype=np.float64) - mean) / scale for array in arrays)


def split_by_seed(examples: Sequence[object]) -> tuple[list[int], list[int]]:
    """Split every mechanism across surrogate-fit and risk-reference seeds."""
    seeds = sorted({int(example.instance.seed) for example in examples})
    if len(seeds) < 2:
        raise ValueError("RCAA requires at least two development seeds")
    midpoint = len(seeds) // 2
    fit_seeds = set(seeds[:midpoint])
    fit = [index for index, example in enumerate(examples) if example.instance.seed in fit_seeds]
    risk = [index for index, example in enumerate(examples) if example.instance.seed not in fit_seeds]
    if not fit or not risk:
        raise ValueError("development split produced an empty partition")
    return fit, risk


def inverse_distance_knn_mean(
    train_x: np.ndarray,
    train_y: np.ndarray,
    query_x: np.ndarray,
    neighbors: int,
) -> np.ndarray:
    train_x = np.asarray(train_x, dtype=np.float64)
    train_y = np.asarray(train_y, dtype=np.float64)
    query_x = np.asarray(query_x, dtype=np.float64)
    count = min(max(int(neighbors), 1), len(train_x))
    distances = np.linalg.norm(query_x[:, None, :] - train_x[None, :, :], axis=2)
    nearest = np.argpartition(distances, count - 1, axis=1)[:, :count]
    local_distances = np.take_along_axis(distances, nearest, axis=1)
    weights = 1.0 / np.maximum(local_distances, 1e-6)
    local_y = train_y[nearest]
    if train_y.ndim == 1:
        return (weights * local_y).sum(axis=1) / weights.sum(axis=1)
    return (weights[..., None] * local_y).sum(axis=1) / weights.sum(axis=1)[:, None]


def ridge_effect_predictions(
    train_x: np.ndarray,
    train_y: np.ndarray,
    query_x: np.ndarray,
    ridge: float,
) -> np.ndarray:
    train_x = np.asarray(train_x, dtype=np.float64)
    train_y = np.asarray(train_y, dtype=np.float64)
    query_x = np.asarray(query_x, dtype=np.float64)
    if train_x.ndim != 2 or train_y.shape != (len(train_x),):
        raise ValueError("effect readout inputs have incompatible shapes")
    if ridge <= 0:
        raise ValueError("ridge must be positive")
    x_aug = np.column_stack([train_x, np.ones(len(train_x))])
    query_aug = np.column_stack([query_x, np.ones(len(query_x))])
    regularizer = ridge * np.eye(x_aug.shape[1])
    regularizer[-1, -1] = 0.0
    coefficients = np.linalg.solve(x_aug.T @ x_aug + regularizer, x_aug.T @ train_y)
    return query_aug @ coefficients


def ridge_outcome_predictions(
    train_x: np.ndarray,
    train_y: np.ndarray,
    query_x: np.ndarray,
    ridge: float,
) -> np.ndarray:
    train_y = np.asarray(train_y, dtype=np.float64)
    if train_y.ndim != 2 or train_y.shape[0] != len(train_x):
        raise ValueError("trajectory readout targets must have shape (n, horizon)")
    train_x = np.asarray(train_x, dtype=np.float64)
    query_x = np.asarray(query_x, dtype=np.float64)
    x_aug = np.column_stack([train_x, np.ones(len(train_x))])
    query_aug = np.column_stack([query_x, np.ones(len(query_x))])
    regularizer = ridge * np.eye(x_aug.shape[1])
    regularizer[-1, -1] = 0.0
    coefficients = np.linalg.solve(x_aug.T @ x_aug + regularizer, x_aug.T @ train_y)
    return query_aug @ coefficients


def false_claim_rate(
    true_effect: np.ndarray,
    predicted_effect: np.ndarray,
    threshold: float = 0.20,
) -> float:
    true_effect = np.asarray(true_effect, dtype=np.float64)
    predicted_effect = np.asarray(predicted_effect, dtype=np.float64)
    if true_effect.shape != predicted_effect.shape:
        raise ValueError("true and predicted effects must have the same shape")
    true_large = np.abs(true_effect) >= threshold
    predicted_large = np.abs(predicted_effect) >= threshold
    commission = predicted_large & ~true_large
    wrong_sign = predicted_large & true_large & (
        np.sign(predicted_effect) != np.sign(true_effect)
    )
    inaccurate = true_large & (
        np.abs(predicted_effect - true_effect)
        > np.maximum(threshold, np.abs(true_effect) * 0.75)
    )
    return float(np.mean(commission | wrong_sign | inaccurate))


def worst_group_outcome_risk(
    true_outcomes: np.ndarray,
    predicted_outcomes: np.ndarray,
    threshold: float = 0.20,
) -> float:
    """Mixture-robust risk over null and active intervention outcomes."""
    true_outcomes = np.asarray(true_outcomes, dtype=np.float64)
    predicted_outcomes = np.asarray(predicted_outcomes, dtype=np.float64)
    if true_outcomes.shape != predicted_outcomes.shape or true_outcomes.ndim != 2:
        raise ValueError("outcome arrays must share shape (n, horizon)")
    true_effect = true_outcomes.mean(axis=1)
    predicted_effect = predicted_outcomes.mean(axis=1)
    active = np.abs(true_effect) >= threshold
    null = ~active
    null_commission = (
        float(np.mean(np.abs(predicted_effect[null]) >= threshold)) if np.any(null) else 0.0
    )
    if np.any(active):
        active_false = false_claim_rate(true_effect[active], predicted_effect[active], threshold)
        trajectory_rmse = np.sqrt(
            np.mean(
                (predicted_outcomes[active] - true_outcomes[active]) ** 2,
                axis=1,
            )
        )
        trajectory_scale = np.sqrt(np.mean(true_outcomes[active] ** 2, axis=1)) + threshold
        active_normalized_rmse = float(np.mean(trajectory_rmse / trajectory_scale))
    else:
        active_false = 0.0
        active_normalized_rmse = 0.0
    return max(null_commission, active_false, min(active_normalized_rmse, 1.0))


def candidate_proxy_risks(
    selected_x: np.ndarray,
    selected_effects: np.ndarray,
    candidate_x: np.ndarray,
    fantasy_effects: np.ndarray,
    risk_x: np.ndarray,
    risk_effects: np.ndarray,
    ridge: float,
) -> np.ndarray:
    risks = np.empty(len(candidate_x), dtype=np.float64)
    for position, (features, fantasy) in enumerate(zip(candidate_x, fantasy_effects)):
        if len(selected_x):
            train_x = np.vstack([selected_x, features])
            train_y = np.append(selected_effects, fantasy)
        else:
            train_x = features[None, :]
            train_y = np.asarray([fantasy], dtype=np.float64)
        prediction = ridge_effect_predictions(train_x, train_y, risk_x, ridge)
        risks[position] = false_claim_rate(risk_effects, prediction)
    return risks


def candidate_worst_group_risks(
    selected_x: np.ndarray,
    selected_outcomes: np.ndarray,
    candidate_x: np.ndarray,
    fantasy_outcomes: np.ndarray,
    risk_x: np.ndarray,
    risk_outcomes: np.ndarray,
    ridge: float,
) -> np.ndarray:
    risks = np.empty(len(candidate_x), dtype=np.float64)
    for position, (features, fantasy) in enumerate(zip(candidate_x, fantasy_outcomes)):
        if len(selected_x):
            train_x = np.vstack([selected_x, features])
            train_y = np.vstack([selected_outcomes, fantasy])
        else:
            train_x = features[None, :]
            train_y = fantasy[None, :]
        prediction = ridge_outcome_predictions(train_x, train_y, risk_x, ridge)
        risks[position] = worst_group_outcome_risk(risk_outcomes, prediction)
    return risks


def select_risk_constrained_candidate(
    candidate_indices: np.ndarray,
    search_scores: np.ndarray,
    proxy_risks: np.ndarray,
    risk_slack: float,
    repair_only: bool = False,
) -> tuple[int, int, float]:
    candidate_indices = np.asarray(candidate_indices, dtype=int)
    search_scores = np.asarray(search_scores, dtype=np.float64)
    proxy_risks = np.asarray(proxy_risks, dtype=np.float64)
    if not (
        candidate_indices.shape == search_scores.shape == proxy_risks.shape
        and len(candidate_indices)
    ):
        raise ValueError("candidate arrays must be nonempty and aligned")
    if risk_slack < 0:
        raise ValueError("risk_slack must be nonnegative")
    best_risk = float(proxy_risks.min())
    feasible = proxy_risks <= best_risk + risk_slack + 1e-12
    feasible_positions = np.flatnonzero(feasible)
    if repair_only:
        local_risk = proxy_risks[feasible_positions]
        chosen_position = int(feasible_positions[int(np.argmin(local_risk))])
    else:
        local_search = search_scores[feasible_positions]
        chosen_position = int(feasible_positions[int(np.argmax(local_search))])
    return (
        int(candidate_indices[chosen_position]),
        int(feasible.sum()),
        float(proxy_risks[chosen_position]),
    )


def risk_constrained_order(
    development_search_features: np.ndarray,
    development_repair_features: np.ndarray,
    development_failure_labels: np.ndarray,
    development_effects: np.ndarray,
    development_fit_indices: Sequence[int],
    development_risk_indices: Sequence[int],
    pool_search_features: np.ndarray,
    pool_repair_features: np.ndarray,
    pool_failure_labels: np.ndarray,
    pool_effects: np.ndarray,
    budget: int,
    risk_slack: float,
    ens_neighbors: int = 25,
    ens_prior: float = 1.0,
    effect_neighbors: int = 15,
    effect_ridge: float = 1.0,
    repair_only: bool = False,
    development_outcomes: np.ndarray | None = None,
    pool_outcomes: np.ndarray | None = None,
    risk_mode: str = "mean_false",
) -> RiskConstrainedTrajectory:
    """Constrained nonmyopic search with queried-only pool-label updates.

    Pool labels and effects are revealed only after an index has been selected.
    Candidate effects are replaced by k-NN fantasies fitted on development data
    and effects from previously selected pool points.
    """
    development_search_features = np.asarray(development_search_features, dtype=np.float64)
    development_repair_features = np.asarray(development_repair_features, dtype=np.float64)
    development_failure_labels = np.asarray(development_failure_labels, dtype=int)
    development_effects = np.asarray(development_effects, dtype=np.float64)
    pool_search_features = np.asarray(pool_search_features, dtype=np.float64)
    pool_repair_features = np.asarray(pool_repair_features, dtype=np.float64)
    pool_failure_labels = np.asarray(pool_failure_labels, dtype=int)
    pool_effects = np.asarray(pool_effects, dtype=np.float64)
    if risk_mode not in {"mean_false", "worst_group"}:
        raise ValueError(f"Unknown RCAA risk mode: {risk_mode}")
    if risk_mode == "worst_group":
        if development_outcomes is None or pool_outcomes is None:
            raise ValueError("worst-group risk requires development and pool outcomes")
        development_targets = np.asarray(development_outcomes, dtype=np.float64)
        pool_targets = np.asarray(pool_outcomes, dtype=np.float64)
    else:
        development_targets = development_effects
        pool_targets = pool_effects
    budget = min(max(int(budget), 0), len(pool_search_features))
    fit_indices = np.asarray(development_fit_indices, dtype=int)
    risk_indices = np.asarray(development_risk_indices, dtype=int)

    dev_search_z, pool_search_z = standardize_from_reference(
        development_search_features,
        development_search_features,
        pool_search_features,
    )
    dev_repair_z, pool_repair_z = standardize_from_reference(
        development_repair_features,
        development_repair_features,
        pool_repair_features,
    )
    labeled_search_x = dev_search_z.copy()
    labeled_failure = development_failure_labels.copy()
    effect_fit_x = dev_repair_z[fit_indices].copy()
    effect_fit_y = development_targets[fit_indices].copy()
    risk_x = dev_repair_z[risk_indices]
    risk_target = development_targets[risk_indices]

    remaining = list(range(len(pool_search_features)))
    selected: list[int] = []
    streams: list[str] = []
    proxy_risks: list[float] = []
    feasible_counts: list[int] = []
    selected_repair_x: list[np.ndarray] = []
    selected_targets: list[np.ndarray | float] = []

    for step in range(budget):
        candidates, search_scores = ens_candidate_scores(
            labeled_search_x,
            labeled_failure,
            pool_search_z,
            remaining,
            budget - step,
            candidate_limit=0,
            neighbors=ens_neighbors,
            prior=ens_prior,
        )
        effect_train_x = effect_fit_x
        effect_train_y = effect_fit_y
        if selected_repair_x:
            effect_train_x = np.vstack([effect_train_x, selected_repair_x])
            if risk_mode == "worst_group":
                effect_train_y = np.vstack([effect_train_y, selected_targets])
            else:
                effect_train_y = np.append(effect_train_y, selected_targets)
        fantasies = inverse_distance_knn_mean(
            effect_train_x,
            effect_train_y,
            pool_repair_z[candidates],
            effect_neighbors,
        )
        selected_x = (
            np.asarray(selected_repair_x, dtype=np.float64)
            if selected_repair_x
            else np.empty((0, pool_repair_z.shape[1]), dtype=np.float64)
        )
        if risk_mode == "worst_group":
            selected_y = (
                np.asarray(selected_targets, dtype=np.float64)
                if selected_targets
                else np.empty((0, development_targets.shape[1]), dtype=np.float64)
            )
            risks = candidate_worst_group_risks(
                selected_x,
                selected_y,
                pool_repair_z[candidates],
                fantasies,
                risk_x,
                risk_target,
                effect_ridge,
            )
        else:
            risks = candidate_proxy_risks(
                selected_x,
                np.asarray(selected_targets, dtype=np.float64),
                pool_repair_z[candidates],
                fantasies,
                risk_x,
                risk_target,
                effect_ridge,
            )
        chosen, feasible_count, chosen_risk = select_risk_constrained_candidate(
            candidates,
            search_scores,
            risks,
            risk_slack,
            repair_only=repair_only,
        )
        search_top = int(candidates[int(np.argmax(search_scores))])
        streams.append("search" if chosen == search_top else "repair")
        selected.append(chosen)
        proxy_risks.append(chosen_risk)
        feasible_counts.append(feasible_count)
        remaining.remove(chosen)

        # This is the only point at which the selected pool outcome is revealed.
        labeled_search_x = np.vstack([labeled_search_x, pool_search_z[chosen]])
        labeled_failure = np.append(labeled_failure, pool_failure_labels[chosen])
        selected_repair_x.append(pool_repair_z[chosen])
        selected_targets.append(pool_targets[chosen].copy())

    if remaining:
        probability = knn_probability_state(
            labeled_search_x,
            labeled_failure,
            pool_search_z[remaining],
            ens_neighbors,
            ens_prior,
        )[0]
        selected.extend(int(remaining[position]) for position in np.argsort(-probability))
        streams.extend(["tail"] * len(remaining))
    return RiskConstrainedTrajectory(selected, streams, proxy_risks, feasible_counts)
