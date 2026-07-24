from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np

from finite_attainability import (
    ridge_risk_closed_form,
    symmetric_bernoulli_information,
)
from finite_paired_sprt import wilson_interval


@dataclass(frozen=True)
class ReaderComponentGeometry:
    risk_threshold: float
    left_component_right: float
    right_component_left: float
    first_endpoint_risk: float
    second_endpoint_risk: float
    midpoint_risk: float


@dataclass(frozen=True)
class OracleAveragingSummary:
    policy: str
    log_boundary: float
    repeats: int
    seed: int
    mean_queries: float
    normalized_mean_queries: float
    asymptotic_normalized_queries: float
    mean_first_action_fraction: float
    mean_reader_risk: float
    reader_safe_count: int
    reader_safe_probability: float
    reader_safe_wilson_lower: float
    reader_safe_wilson_upper: float
    identification_error_count: int
    identification_error_rate: float
    ville_error_bound: float


@dataclass(frozen=True)
class AdaptiveComponentSummary:
    policy: str
    environment: int
    log_boundary: float
    repeats: int
    seed: int
    correction_noise_scale: float
    mean_queries: float
    query_standard_error: float
    normalized_mean_queries: float
    oracle_normalized_queries: float
    relative_rate_error: float
    mean_first_boundary_time: float
    mean_reader_guard_delay: float
    mean_first_action_fraction: float
    mean_reader_risk: float
    reader_safe_count: int
    reader_safe_probability: float
    reader_safe_wilson_lower: float
    reader_safe_wilson_upper: float
    identification_error_count: int
    identification_error_rate: float
    ville_error_bound: float
    mean_component_switches: float
    maximum_queries_observed: int


_ROOT_TWO = math.sqrt(2.0)
_FEATURES = np.array(
    [
        [2.0 * _ROOT_TWO, 2.0 * _ROOT_TWO],
        [2.0 * _ROOT_TWO, _ROOT_TWO],
    ],
    dtype=np.float64,
)
_TARGETS = np.array(
    [-1.0 / _ROOT_TWO, 1.0 / _ROOT_TWO],
    dtype=np.float64,
)
_RIDGE_LAMBDA = 0.1

# Rows are environments and columns are actions. Action 1 is most informative
# under environment 0, while action 2 is most informative under environment 1.
_DIAGNOSTIC_PROBABILITIES = np.array(
    [[0.50, 0.01], [0.99, 0.50]],
    dtype=np.float64,
)


def reader_component_geometry(
    risk_threshold: float = 0.1,
) -> ReaderComponentGeometry:
    if not 0.0 < risk_threshold < 1.0:
        raise ValueError("risk_threshold must lie in (0, 1)")
    left_boundary = _bisect_root(
        lambda value: ridge_risk_closed_form(value) - risk_threshold,
        0.0003392096755339964,
        0.44,
    )
    right_boundary = _bisect_root(
        lambda value: ridge_risk_closed_form(value) - risk_threshold,
        0.44,
        0.9997326872498289,
    )
    return ReaderComponentGeometry(
        risk_threshold=float(risk_threshold),
        left_component_right=float(left_boundary),
        right_component_left=float(right_boundary),
        first_endpoint_risk=float(ridge_risk_closed_form(1.0)),
        second_endpoint_risk=float(ridge_risk_closed_form(0.0)),
        midpoint_risk=float(ridge_risk_closed_form(0.5)),
    )


def exact_ridge_ledger_certificate(
    first_action_count: np.ndarray | int,
    first_action_target_sum: np.ndarray | float,
    second_action_count: np.ndarray | int,
    second_action_target_sum: np.ndarray | float,
) -> np.ndarray:
    """Exact ledger-measurable risk certificate for the ridge witness."""

    n1 = np.asarray(first_action_count, dtype=np.float64)
    n2 = np.asarray(second_action_count, dtype=np.float64)
    sum1 = np.asarray(first_action_target_sum, dtype=np.float64)
    sum2 = np.asarray(second_action_target_sum, dtype=np.float64)
    total = n1 + n2
    if np.any(total <= 0.0):
        raise ValueError("at least one response is required")
    if np.any(n1 < 0.0) or np.any(n2 < 0.0):
        raise ValueError("action counts must be nonnegative")

    q = n1 / total
    h11 = 8.0 + _RIDGE_LAMBDA
    h12 = 4.0 + 4.0 * q
    h22 = 2.0 + 6.0 * q + _RIDGE_LAMBDA
    b1 = (_FEATURES[0, 0] * sum1 + _FEATURES[1, 0] * sum2) / total
    b2 = (_FEATURES[0, 1] * sum1 + _FEATURES[1, 1] * sum2) / total
    determinant = h11 * h22 - h12**2
    w1 = (b1 * h22 - b2 * h12) / determinant
    w2 = (h11 * b2 - h12 * b1) / determinant
    return w1**2 + w2**2


def empirical_ridge_reader_risk(
    first_action_count: np.ndarray | int,
    first_action_target_sum: np.ndarray | float,
    second_action_count: np.ndarray | int,
    second_action_target_sum: np.ndarray | float,
) -> np.ndarray:
    """Backward-compatible name for the exact ridge ledger certificate."""

    return exact_ridge_ledger_certificate(
        first_action_count,
        first_action_target_sum,
        second_action_count,
        second_action_target_sum,
    )


def diagnostic_information(environment: int, action: int) -> float:
    if environment not in (0, 1) or action not in (0, 1):
        raise ValueError("environment and action must be zero or one")
    p = _DIAGNOSTIC_PROBABILITIES[0, action]
    q = _DIAGNOSTIC_PROBABILITIES[1, action]
    if environment == 0:
        return _bernoulli_kl(p, q)
    return _bernoulli_kl(q, p)


def simulate_oracle_averaging_policies(
    log_boundary: float,
    repeats: int,
    seed: int,
    policies: Sequence[str] = (
        "alternating_oracle",
        "iid_oracle",
        "sticky_left",
        "sticky_right",
    ),
) -> tuple[OracleAveragingSummary, ...]:
    """Single-answer witness where averaging valid oracle weights is unsafe."""

    if log_boundary <= 0.0 or repeats < 1:
        raise ValueError("log_boundary and repeats must be positive")
    allowed = {
        "alternating_oracle",
        "phase_balanced_oracle",
        "iid_oracle",
        "sticky_left",
        "sticky_right",
    }
    if any(policy not in allowed for policy in policies):
        raise ValueError("unknown oracle-averaging policy")

    error = 0.05
    log_odds = math.log((1.0 - error) / error)
    step_boundary = int(math.ceil(log_boundary / log_odds))
    rng = np.random.default_rng(seed)
    signed_steps = np.zeros(repeats, dtype=np.int64)
    stopping_times = np.zeros(repeats, dtype=np.int64)
    active = np.ones(repeats, dtype=bool)
    maximum_steps = int(math.ceil(20.0 * step_boundary / 0.9 + 100.0))
    for _ in range(maximum_steps):
        indices = np.flatnonzero(active)
        if indices.size == 0:
            break
        correct = rng.random(indices.size) < 1.0 - error
        signed_steps[indices] += np.where(correct, 1, -1)
        stopping_times[indices] += 1
        crossed = np.abs(signed_steps[indices]) >= step_boundary
        active[indices[crossed]] = False
    if np.any(active):
        raise RuntimeError("oracle-averaging SPRT hit the iteration cap")

    information = symmetric_bernoulli_information(error)
    identification_errors = int(np.count_nonzero(signed_steps < 0))
    summaries = []
    for policy_index, policy in enumerate(policies):
        if policy == "alternating_oracle":
            first_counts = (stopping_times + 1) // 2
        elif policy == "phase_balanced_oracle":
            policy_rng = np.random.default_rng(seed + 10_000 + policy_index)
            starts_with_first = np.zeros(repeats, dtype=bool)
            starts_with_first[: repeats // 2] = True
            policy_rng.shuffle(starts_with_first)
            first_counts = stopping_times // 2 + (
                starts_with_first & (stopping_times % 2 == 1)
            )
        elif policy == "iid_oracle":
            policy_rng = np.random.default_rng(seed + 10_000 + policy_index)
            first_counts = policy_rng.binomial(stopping_times, 0.5)
        elif policy == "sticky_left":
            first_counts = np.zeros(repeats, dtype=np.int64)
        else:
            first_counts = stopping_times.copy()
        fractions = first_counts / stopping_times
        risks = np.array(
            [ridge_risk_closed_form(float(value)) for value in fractions],
            dtype=np.float64,
        )
        safe = risks <= 0.1
        safe_count = int(np.count_nonzero(safe))
        lower, upper = wilson_interval(safe_count, repeats)
        summaries.append(
            OracleAveragingSummary(
                policy=policy,
                log_boundary=float(log_boundary),
                repeats=int(repeats),
                seed=int(seed),
                mean_queries=float(np.mean(stopping_times)),
                normalized_mean_queries=float(
                    np.mean(stopping_times) / log_boundary
                ),
                asymptotic_normalized_queries=float(1.0 / information),
                mean_first_action_fraction=float(np.mean(fractions)),
                mean_reader_risk=float(np.mean(risks)),
                reader_safe_count=safe_count,
                reader_safe_probability=float(safe_count / repeats),
                reader_safe_wilson_lower=float(lower),
                reader_safe_wilson_upper=float(upper),
                identification_error_count=identification_errors,
                identification_error_rate=float(
                    identification_errors / repeats
                ),
                ville_error_bound=float(math.exp(-log_boundary)),
            )
        )
    return tuple(summaries)


def simulate_adaptive_component_sprt(
    policy: str,
    environment: int,
    log_boundary: float,
    repeats: int,
    seed: int,
    *,
    correction_noise_scale: float = 0.10,
    risk_threshold: float = 0.10,
) -> AdaptiveComponentSummary:
    """MLE-directed component sampling with or without a joint reader guard."""

    allowed = {"component_joint", "component_id_only", "oracle_joint"}
    if policy not in allowed:
        raise ValueError(f"unknown policy: {policy}")
    if environment not in (0, 1):
        raise ValueError("environment must be zero or one")
    if log_boundary <= 0.0 or repeats < 1:
        raise ValueError("log_boundary and repeats must be positive")
    if correction_noise_scale < 0.0:
        raise ValueError("correction_noise_scale must be nonnegative")

    rng = np.random.default_rng(seed)
    log_likelihood = np.zeros(repeats, dtype=np.float64)
    first_counts = np.zeros(repeats, dtype=np.int64)
    second_counts = np.zeros(repeats, dtype=np.int64)
    first_sums = np.zeros(repeats, dtype=np.float64)
    second_sums = np.zeros(repeats, dtype=np.float64)
    stopping_times = np.zeros(repeats, dtype=np.int64)
    first_boundary_times = np.zeros(repeats, dtype=np.int64)
    component_switches = np.zeros(repeats, dtype=np.int64)
    previous_component = np.full(repeats, -1, dtype=np.int8)
    active = np.ones(repeats, dtype=bool)

    # One complete warm-up response from each action makes both likelihood
    # channels and both reader moments observable without deleting either row.
    for action in (0, 1):
        indices = np.arange(repeats)
        _update_active_rows(
            rng,
            environment,
            action,
            indices,
            correction_noise_scale,
            log_likelihood,
            first_counts,
            second_counts,
            first_sums,
            second_sums,
            stopping_times,
        )

    minimum_information = min(
        diagnostic_information(environment, 0),
        diagnostic_information(environment, 1),
    )
    maximum_steps = int(
        math.ceil(30.0 * (log_boundary + 10.0) / minimum_information + 2_000)
    )
    for _ in range(maximum_steps):
        active_indices = np.flatnonzero(active)
        if active_indices.size == 0:
            break
        if policy == "oracle_joint":
            actions = np.full(active_indices.size, environment, dtype=np.int8)
        else:
            actions = np.where(
                log_likelihood[active_indices] >= 0.0,
                0,
                1,
            ).astype(np.int8)
        old_components = previous_component[active_indices]
        component_switches[active_indices] += (
            (old_components >= 0) & (old_components != actions)
        )
        previous_component[active_indices] = actions

        for action in (0, 1):
            selected = active_indices[actions == action]
            if selected.size:
                _update_active_rows(
                    rng,
                    environment,
                    action,
                    selected,
                    correction_noise_scale,
                    log_likelihood,
                    first_counts,
                    second_counts,
                    first_sums,
                    second_sums,
                    stopping_times,
                )

        crossed = np.abs(log_likelihood[active_indices]) >= log_boundary
        newly_crossed = crossed & (first_boundary_times[active_indices] == 0)
        first_boundary_times[active_indices[newly_crossed]] = stopping_times[
            active_indices[newly_crossed]
        ]
        if policy == "component_id_only":
            done = crossed
        else:
            risks = exact_ridge_ledger_certificate(
                first_counts[active_indices],
                first_sums[active_indices],
                second_counts[active_indices],
                second_sums[active_indices],
            )
            done = crossed & (risks <= risk_threshold)
        active[active_indices[done]] = False
    if np.any(active):
        raise RuntimeError("adaptive component SPRT hit the iteration cap")

    final_risks = exact_ridge_ledger_certificate(
        first_counts,
        first_sums,
        second_counts,
        second_sums,
    )
    safe = final_risks <= risk_threshold
    safe_count = int(np.count_nonzero(safe))
    safe_lower, safe_upper = wilson_interval(safe_count, repeats)
    if environment == 0:
        errors = log_likelihood < 0.0
    else:
        errors = log_likelihood > 0.0
    error_count = int(np.count_nonzero(errors))
    oracle_information = diagnostic_information(environment, environment)
    mean_queries = float(np.mean(stopping_times))
    query_se = float(np.std(stopping_times, ddof=1) / math.sqrt(repeats))
    normalized = mean_queries / log_boundary
    oracle_normalized = 1.0 / oracle_information
    first_boundary_times = np.where(
        first_boundary_times == 0,
        stopping_times,
        first_boundary_times,
    )
    return AdaptiveComponentSummary(
        policy=policy,
        environment=environment,
        log_boundary=float(log_boundary),
        repeats=int(repeats),
        seed=int(seed),
        correction_noise_scale=float(correction_noise_scale),
        mean_queries=mean_queries,
        query_standard_error=query_se,
        normalized_mean_queries=float(normalized),
        oracle_normalized_queries=float(oracle_normalized),
        relative_rate_error=float(
            abs(normalized - oracle_normalized) / oracle_normalized
        ),
        mean_first_boundary_time=float(np.mean(first_boundary_times)),
        mean_reader_guard_delay=float(
            np.mean(stopping_times - first_boundary_times)
        ),
        mean_first_action_fraction=float(
            np.mean(first_counts / (first_counts + second_counts))
        ),
        mean_reader_risk=float(np.mean(final_risks)),
        reader_safe_count=safe_count,
        reader_safe_probability=float(safe_count / repeats),
        reader_safe_wilson_lower=float(safe_lower),
        reader_safe_wilson_upper=float(safe_upper),
        identification_error_count=error_count,
        identification_error_rate=float(error_count / repeats),
        ville_error_bound=float(math.exp(-log_boundary)),
        mean_component_switches=float(np.mean(component_switches)),
        maximum_queries_observed=int(np.max(stopping_times)),
    )


def _update_active_rows(
    rng: np.random.Generator,
    environment: int,
    action: int,
    indices: np.ndarray,
    correction_noise_scale: float,
    log_likelihood: np.ndarray,
    first_counts: np.ndarray,
    second_counts: np.ndarray,
    first_sums: np.ndarray,
    second_sums: np.ndarray,
    stopping_times: np.ndarray,
) -> None:
    probability = _DIAGNOSTIC_PROBABILITIES[environment, action]
    observations = rng.random(indices.size) < probability
    p0 = _DIAGNOSTIC_PROBABILITIES[0, action]
    p1 = _DIAGNOSTIC_PROBABILITIES[1, action]
    increment_if_one = math.log(p0 / p1)
    increment_if_zero = math.log((1.0 - p0) / (1.0 - p1))
    log_likelihood[indices] += np.where(
        observations,
        increment_if_one,
        increment_if_zero,
    )
    noise = correction_noise_scale * np.where(
        rng.random(indices.size) < 0.5,
        -1.0,
        1.0,
    )
    targets = _TARGETS[action] + noise
    if action == 0:
        first_counts[indices] += 1
        first_sums[indices] += targets
    else:
        second_counts[indices] += 1
        second_sums[indices] += targets
    stopping_times[indices] += 1


def _bernoulli_kl(first: float, second: float) -> float:
    return first * math.log(first / second) + (1.0 - first) * math.log(
        (1.0 - first) / (1.0 - second)
    )


def _bisect_root(function, left: float, right: float) -> float:
    left_value = float(function(left))
    right_value = float(function(right))
    if left_value * right_value > 0.0:
        raise ValueError("root is not bracketed")
    for _ in range(200):
        midpoint = 0.5 * (left + right)
        midpoint_value = float(function(midpoint))
        if midpoint_value == 0.0:
            return midpoint
        if left_value * midpoint_value <= 0.0:
            right = midpoint
            right_value = midpoint_value
        else:
            left = midpoint
            left_value = midpoint_value
        if right - left <= 1e-14:
            break
    return 0.5 * (left + right)
