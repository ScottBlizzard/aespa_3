from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np

import component_sticky_reader as ridge_witness


@dataclass(frozen=True)
class IntervalComponent:
    name: str
    lower: float
    upper: float

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("component name must be nonempty")
        if not 0.0 <= self.lower <= self.upper <= 1.0:
            raise ValueError("component must be a closed subinterval of [0, 1]")

    def contains(self, first_action_fraction: float, tolerance: float = 1e-12) -> bool:
        return (
            self.lower - tolerance
            <= first_action_fraction
            <= self.upper + tolerance
        )


@dataclass(frozen=True)
class CompletionPlan:
    component: str
    target_first_action_fraction: float
    terminal_records: float
    added_records: float
    retention_terminal_records: float
    information_terminal_records: float
    binding_constraint: str


@dataclass(frozen=True)
class CandidateCompletionSummary:
    component: str
    log_boundary: float
    repeats: int
    seed: int
    target_first_action_fraction: float
    predicted_additions: float
    maximum_additions: int
    released_count: int
    cap_hit_count: int
    alignment_violation_count: int
    release_risk_violation_count: int
    mean_additions: float
    addition_standard_error: float
    relative_monte_carlo_standard_error: float
    relative_plan_gap: float
    minimum_additions: int
    maximum_additions_observed: int
    mean_release_first_action_fraction: float
    mean_release_reader_risk: float
    maximum_release_reader_risk: float
    mean_true_log_likelihood_overshoot: float


def per_record_information(
    first_action_fraction: float,
    action_information: Sequence[float],
) -> float:
    _validate_probability(first_action_fraction, "first_action_fraction")
    if len(action_information) != 2:
        raise ValueError("exactly two action-information values are required")
    first, second = (float(value) for value in action_information)
    if not math.isfinite(first) or not math.isfinite(second):
        raise ValueError("action information must be finite")
    if first <= 0.0 or second <= 0.0:
        raise ValueError("action information must be positive")
    return first_action_fraction * first + (1.0 - first_action_fraction) * second


def retention_terminal_records(
    retained_records: int | float,
    retained_first_action_fraction: float,
    target_first_action_fraction: float,
) -> float:
    retained = float(retained_records)
    if not math.isfinite(retained) or retained <= 0.0:
        raise ValueError("retained_records must be positive and finite")
    _validate_probability(
        retained_first_action_fraction, "retained_first_action_fraction"
    )
    _validate_probability(
        target_first_action_fraction, "target_first_action_fraction"
    )

    ratios = [1.0]
    if retained_first_action_fraction > 0.0:
        if target_first_action_fraction == 0.0:
            return math.inf
        ratios.append(
            retained_first_action_fraction / target_first_action_fraction
        )
    if retained_first_action_fraction < 1.0:
        if target_first_action_fraction == 1.0:
            return math.inf
        ratios.append(
            (1.0 - retained_first_action_fraction)
            / (1.0 - target_first_action_fraction)
        )
    return retained * max(ratios)


def point_completion_plan(
    retained_records: int | float,
    retained_first_action_fraction: float,
    target_first_action_fraction: float,
    log_boundary: float,
    action_information: Sequence[float],
    component: str = "point",
) -> CompletionPlan:
    if not math.isfinite(log_boundary) or log_boundary <= 0.0:
        raise ValueError("log_boundary must be positive and finite")
    retention_total = retention_terminal_records(
        retained_records,
        retained_first_action_fraction,
        target_first_action_fraction,
    )
    information_total = log_boundary / per_record_information(
        target_first_action_fraction,
        action_information,
    )
    terminal = max(retention_total, information_total)
    if math.isclose(retention_total, information_total, rel_tol=1e-10, abs_tol=1e-10):
        binding = "both"
    elif retention_total > information_total:
        binding = "retention"
    else:
        binding = "information"
    return CompletionPlan(
        component=component,
        target_first_action_fraction=float(target_first_action_fraction),
        terminal_records=float(terminal),
        added_records=float(terminal - float(retained_records)),
        retention_terminal_records=float(retention_total),
        information_terminal_records=float(information_total),
        binding_constraint=binding,
    )


def interval_completion_plan(
    retained_records: int | float,
    retained_first_action_fraction: float,
    component: IntervalComponent,
    log_boundary: float,
    action_information: Sequence[float],
) -> CompletionPlan:
    retained = float(retained_records)
    q = float(retained_first_action_fraction)
    if retained <= 0.0 or not math.isfinite(retained):
        raise ValueError("retained_records must be positive and finite")
    _validate_probability(q, "retained_first_action_fraction")
    if log_boundary <= 0.0 or not math.isfinite(log_boundary):
        raise ValueError("log_boundary must be positive and finite")
    if len(action_information) != 2:
        raise ValueError("exactly two action-information values are required")
    first_information, second_information = (
        float(value) for value in action_information
    )
    per_record_information(0.5, action_information)

    candidates = {float(component.lower), float(component.upper)}
    if component.contains(q):
        candidates.add(q)

    slope = first_information - second_information
    left_denominator = log_boundary - retained * q * slope
    if q > 0.0 and not math.isclose(left_denominator, 0.0, abs_tol=1e-15):
        left_intersection = retained * q * second_information / left_denominator
        if component.contains(left_intersection) and left_intersection <= q:
            candidates.add(float(left_intersection))

    right_denominator = log_boundary + retained * (1.0 - q) * slope
    if q < 1.0 and not math.isclose(right_denominator, 0.0, abs_tol=1e-15):
        right_intersection = (
            log_boundary - retained * (1.0 - q) * second_information
        ) / right_denominator
        if component.contains(right_intersection) and right_intersection >= q:
            candidates.add(float(right_intersection))

    plans = [
        point_completion_plan(
            retained,
            q,
            target,
            log_boundary,
            action_information,
            component=component.name,
        )
        for target in candidates
    ]
    return min(
        plans,
        key=lambda plan: (
            plan.terminal_records,
            plan.target_first_action_fraction,
        ),
    )


def choose_completion_plan(plans: Sequence[CompletionPlan]) -> CompletionPlan:
    if not plans:
        raise ValueError("at least one component plan is required")
    return min(
        plans,
        key=lambda plan: (
            plan.terminal_records,
            plan.component,
            plan.target_first_action_fraction,
        ),
    )


def dense_interval_completion_plan(
    retained_records: int | float,
    retained_first_action_fraction: float,
    component: IntervalComponent,
    log_boundary: float,
    action_information: Sequence[float],
    grid_size: int = 200_001,
) -> CompletionPlan:
    if grid_size < 3:
        raise ValueError("grid_size must be at least three")
    targets = np.linspace(component.lower, component.upper, grid_size)
    information = (
        targets * float(action_information[0])
        + (1.0 - targets) * float(action_information[1])
    )
    retained = float(retained_records)
    q = float(retained_first_action_fraction)
    with np.errstate(divide="ignore", invalid="ignore"):
        first_ratios = np.where(q > 0.0, q / targets, 0.0)
        second_ratios = np.where(q < 1.0, (1.0 - q) / (1.0 - targets), 0.0)
    retention = retained * np.maximum.reduce(
        [np.ones_like(targets), first_ratios, second_ratios]
    )
    evidence = float(log_boundary) / information
    totals = np.maximum(retention, evidence)
    index = int(np.argmin(totals))
    return point_completion_plan(
        retained,
        q,
        float(targets[index]),
        log_boundary,
        action_information,
        component=component.name,
    )


def find_component_crossover(
    retained_records: int | float,
    retained_first_action_fraction: float,
    first_component: IntervalComponent,
    second_component: IntervalComponent,
    action_information: Sequence[float],
    lower_boundary: float,
    upper_boundary: float,
    iterations: int = 100,
) -> float:
    if not 0.0 < lower_boundary < upper_boundary:
        raise ValueError("crossover bracket must be positive and ordered")

    def difference(boundary: float) -> float:
        first = interval_completion_plan(
            retained_records,
            retained_first_action_fraction,
            first_component,
            boundary,
            action_information,
        )
        second = interval_completion_plan(
            retained_records,
            retained_first_action_fraction,
            second_component,
            boundary,
            action_information,
        )
        return first.terminal_records - second.terminal_records

    left = float(lower_boundary)
    right = float(upper_boundary)
    left_value = difference(left)
    right_value = difference(right)
    if left_value == 0.0:
        return left
    if right_value == 0.0:
        return right
    if left_value * right_value > 0.0:
        raise ValueError("crossover is not bracketed")
    for _ in range(iterations):
        midpoint = 0.5 * (left + right)
        midpoint_value = difference(midpoint)
        if midpoint_value == 0.0:
            return midpoint
        if left_value * midpoint_value <= 0.0:
            right = midpoint
        else:
            left = midpoint
            left_value = midpoint_value
    return 0.5 * (left + right)


def next_tracking_action(
    first_action_count: int,
    second_action_count: int,
    target_first_action_fraction: float,
) -> int:
    if first_action_count < 0 or second_action_count < 0:
        raise ValueError("action counts must be nonnegative")
    _validate_probability(
        target_first_action_fraction, "target_first_action_fraction"
    )
    next_total = first_action_count + second_action_count + 1
    first_deficit = (
        next_total * target_first_action_fraction - first_action_count
    )
    second_deficit = (
        next_total * (1.0 - target_first_action_fraction) - second_action_count
    )
    return 0 if first_deficit >= second_deficit else 1


def simulate_ridge_candidate_completion(
    plan: CompletionPlan,
    component: IntervalComponent,
    log_boundary: float,
    repeats: int,
    seed: int,
    maximum_additions: int,
    retained_first_action_count: int = 95,
    retained_second_action_count: int = 5,
    environment: int = 1,
    risk_threshold: float = 0.1,
    correction_noise_scale: float = 0.1,
) -> CandidateCompletionSummary:
    if plan.component != component.name:
        raise ValueError("plan and component names differ")
    if environment not in (0, 1):
        raise ValueError("environment must be zero or one")
    if repeats < 2 or maximum_additions < 1:
        raise ValueError("repeats and maximum_additions must be positive")
    if retained_first_action_count < 0 or retained_second_action_count < 0:
        raise ValueError("retained action counts must be nonnegative")
    if retained_first_action_count + retained_second_action_count <= 0:
        raise ValueError("at least one retained record is required")
    if correction_noise_scale < 0.0:
        raise ValueError("correction_noise_scale must be nonnegative")

    rng = np.random.default_rng(seed)
    probabilities = ridge_witness._DIAGNOSTIC_PROBABILITIES
    targets = ridge_witness._TARGETS

    first_counts = np.full(repeats, retained_first_action_count, dtype=np.int64)
    second_counts = np.full(repeats, retained_second_action_count, dtype=np.int64)
    first_sums = _initial_target_sums(
        rng,
        repeats,
        retained_first_action_count,
        float(targets[0]),
        correction_noise_scale,
    )
    second_sums = _initial_target_sums(
        rng,
        repeats,
        retained_second_action_count,
        float(targets[1]),
        correction_noise_scale,
    )
    true_log_likelihood = np.zeros(repeats, dtype=np.float64)
    for action, count in (
        (0, retained_first_action_count),
        (1, retained_second_action_count),
    ):
        true_log_likelihood += _initial_log_likelihood(
            rng,
            repeats,
            count,
            float(probabilities[environment, action]),
            float(probabilities[1 - environment, action]),
        )

    additions = np.zeros(repeats, dtype=np.int64)
    active = np.ones(repeats, dtype=bool)
    release_risks = np.full(repeats, np.nan, dtype=np.float64)
    release_fractions = np.full(repeats, np.nan, dtype=np.float64)
    release_overshoots = np.full(repeats, np.nan, dtype=np.float64)

    retained_fraction = retained_first_action_count / (
        retained_first_action_count + retained_second_action_count
    )
    if component.upper < retained_fraction:
        inward_action = 1
    elif component.lower > retained_fraction:
        inward_action = 0
    else:
        raise ValueError("ridge completion simulation expects a disjoint target component")
    certificate_repair = np.zeros(repeats, dtype=bool)
    for _ in range(maximum_additions):
        active_indices = np.flatnonzero(active)
        if active_indices.size == 0:
            break
        next_totals = (
            first_counts[active_indices] + second_counts[active_indices] + 1
        )
        first_deficits = (
            next_totals * plan.target_first_action_fraction
            - first_counts[active_indices]
        )
        second_deficits = (
            next_totals * (1.0 - plan.target_first_action_fraction)
            - second_counts[active_indices]
        )
        actions = np.where(first_deficits >= second_deficits, 0, 1).astype(np.int8)
        actions[certificate_repair[active_indices]] = inward_action

        for action in (0, 1):
            selected = active_indices[actions == action]
            if selected.size == 0:
                continue
            probability_true = float(probabilities[environment, action])
            probability_other = float(probabilities[1 - environment, action])
            observations = rng.random(selected.size) < probability_true
            true_log_likelihood[selected] += np.where(
                observations,
                math.log(probability_true / probability_other),
                math.log((1.0 - probability_true) / (1.0 - probability_other)),
            )
            signs = np.where(rng.random(selected.size) < 0.5, -1.0, 1.0)
            correction_targets = (
                float(targets[action]) + correction_noise_scale * signs
            )
            if action == 0:
                first_counts[selected] += 1
                first_sums[selected] += correction_targets
            else:
                second_counts[selected] += 1
                second_sums[selected] += correction_targets
            additions[selected] += 1

        totals = first_counts[active_indices] + second_counts[active_indices]
        allocations = first_counts[active_indices] / totals
        aligned = (
            (allocations >= component.lower - 1e-12)
            & (allocations <= component.upper + 1e-12)
        )
        crossed = true_log_likelihood[active_indices] >= log_boundary
        candidate_indices = active_indices[aligned & crossed]
        if candidate_indices.size == 0:
            continue
        risks = ridge_witness.exact_ridge_ledger_certificate(
            first_counts[candidate_indices],
            first_sums[candidate_indices],
            second_counts[candidate_indices],
            second_sums[candidate_indices],
        )
        safe = risks <= risk_threshold
        released = candidate_indices[safe]
        certificate_repair[candidate_indices[~safe]] = True
        if released.size:
            release_risks[released] = risks[safe]
            release_fractions[released] = first_counts[released] / (
                first_counts[released] + second_counts[released]
            )
            release_overshoots[released] = (
                true_log_likelihood[released] - log_boundary
            )
            active[released] = False

    cap_hit_count = int(np.count_nonzero(active))
    released_mask = ~active
    released_count = int(np.count_nonzero(released_mask))
    if released_count:
        released_additions = additions[released_mask]
        mean_additions = float(np.mean(released_additions))
        standard_error = float(
            np.std(released_additions, ddof=1) / math.sqrt(released_count)
        )
        mean_fraction = float(np.mean(release_fractions[released_mask]))
        mean_risk = float(np.mean(release_risks[released_mask]))
        maximum_risk = float(np.max(release_risks[released_mask]))
        mean_overshoot = float(np.mean(release_overshoots[released_mask]))
        minimum_additions = int(np.min(released_additions))
        maximum_observed = int(np.max(released_additions))
    else:
        mean_additions = math.nan
        standard_error = math.nan
        mean_fraction = math.nan
        mean_risk = math.nan
        maximum_risk = math.nan
        mean_overshoot = math.nan
        minimum_additions = 0
        maximum_observed = 0

    alignment_violations = int(
        np.count_nonzero(
            released_mask
            & (
                (release_fractions < component.lower - 1e-12)
                | (release_fractions > component.upper + 1e-12)
            )
        )
    )
    risk_violations = int(
        np.count_nonzero(released_mask & (release_risks > risk_threshold + 1e-12))
    )
    relative_mcse = (
        standard_error / mean_additions if mean_additions > 0.0 else 0.0
    )
    relative_plan_gap = (
        (mean_additions - plan.added_records) / plan.added_records
        if plan.added_records > 0.0
        else 0.0
    )
    return CandidateCompletionSummary(
        component=component.name,
        log_boundary=float(log_boundary),
        repeats=int(repeats),
        seed=int(seed),
        target_first_action_fraction=float(plan.target_first_action_fraction),
        predicted_additions=float(plan.added_records),
        maximum_additions=int(maximum_additions),
        released_count=released_count,
        cap_hit_count=cap_hit_count,
        alignment_violation_count=alignment_violations,
        release_risk_violation_count=risk_violations,
        mean_additions=mean_additions,
        addition_standard_error=standard_error,
        relative_monte_carlo_standard_error=float(relative_mcse),
        relative_plan_gap=float(relative_plan_gap),
        minimum_additions=minimum_additions,
        maximum_additions_observed=maximum_observed,
        mean_release_first_action_fraction=mean_fraction,
        mean_release_reader_risk=mean_risk,
        maximum_release_reader_risk=maximum_risk,
        mean_true_log_likelihood_overshoot=mean_overshoot,
    )


def _initial_target_sums(
    rng: np.random.Generator,
    repeats: int,
    count: int,
    target: float,
    noise_scale: float,
) -> np.ndarray:
    if count == 0:
        return np.zeros(repeats, dtype=np.float64)
    positive = rng.binomial(count, 0.5, size=repeats)
    signed_sum = 2 * positive - count
    return count * target + noise_scale * signed_sum


def _initial_log_likelihood(
    rng: np.random.Generator,
    repeats: int,
    count: int,
    probability_true: float,
    probability_other: float,
) -> np.ndarray:
    if count == 0:
        return np.zeros(repeats, dtype=np.float64)
    ones = rng.binomial(count, probability_true, size=repeats)
    zeros = count - ones
    return (
        ones * math.log(probability_true / probability_other)
        + zeros
        * math.log((1.0 - probability_true) / (1.0 - probability_other))
    )


def _validate_probability(value: float, label: str) -> None:
    if not math.isfinite(float(value)) or not 0.0 <= float(value) <= 1.0:
        raise ValueError(f"{label} must lie in [0, 1]")
