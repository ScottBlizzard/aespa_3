from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np

from component_sticky_reader import (
    empirical_ridge_reader_risk,
    reader_component_geometry,
)
from finite_attainability import ridge_risk_closed_form


@dataclass(frozen=True)
class AppendOnlyPointDebt:
    current_allocation: tuple[float, ...]
    target_allocation: tuple[float, ...]
    retained_weight: float
    new_to_retained_ratio: float
    residual_allocation: tuple[float, ...]


@dataclass(frozen=True)
class DeterministicTransitionAudit:
    direction: str
    retained_records: int
    target_boundary: float
    retained_weight: float
    debt_per_retained_record: float
    exact_real_additions: float
    predicted_minimum_additions: int
    previous_additions: int
    previous_first_action_fraction: float
    entry_first_action_fraction: float
    previous_reader_risk: float
    entry_reader_risk: float
    previous_in_selected_component: bool
    entry_in_selected_component: bool
    previous_reader_safe: bool
    entry_reader_safe: bool


@dataclass(frozen=True)
class NoisyTransitionSummary:
    direction: str
    retained_records: int
    repeats: int
    seed: int
    correction_noise_scale: float
    risk_threshold: float
    target_boundary: float
    structural_minimum_additions: int
    addition_cap: int
    released_count: int
    cap_hit_count: int
    release_alignment_violation_count: int
    release_risk_violation_count: int
    structural_lower_bound_count: int
    minimum_additions: int
    maximum_additions: int
    mean_additions: float
    addition_standard_error: float
    relative_monte_carlo_standard_error: float
    mean_reader_only_excess: float
    relative_reader_only_excess: float
    mean_release_first_action_fraction: float
    mean_release_reader_risk: float
    maximum_release_reader_risk: float


_DIRECTIONS = {"mid_to_left", "mid_to_right"}
_ROOT_TWO = math.sqrt(2.0)
_FIRST_TARGET = -1.0 / _ROOT_TWO
_SECOND_TARGET = 1.0 / _ROOT_TWO


def append_only_point_debt(
    current_allocation: Sequence[float],
    target_allocation: Sequence[float],
) -> AppendOnlyPointDebt:
    """Exact append-only cost for reaching one target allocation.

    The retained weight is the largest beta such that
    ``target = beta * current + (1-beta) * residual`` for a residual
    allocation in the simplex. The required new-to-retained ratio is
    ``1 / beta - 1``.
    """

    current = _simplex_vector(current_allocation, "current_allocation")
    target = _simplex_vector(target_allocation, "target_allocation")
    positive = current > 0.0
    retained_weight = float(np.min(target[positive] / current[positive]))
    retained_weight = min(1.0, max(0.0, retained_weight))

    if retained_weight == 0.0:
        ratio = math.inf
        residual = target.copy()
    elif math.isclose(retained_weight, 1.0, rel_tol=0.0, abs_tol=1e-12):
        retained_weight = 1.0
        ratio = 0.0
        # No new records are needed, so the residual allocation is arbitrary.
        residual = target.copy()
    else:
        ratio = 1.0 / retained_weight - 1.0
        residual = (target - retained_weight * current) / (
            1.0 - retained_weight
        )
        residual[np.abs(residual) < 1e-12] = 0.0
        if np.any(residual < -1e-10):
            raise RuntimeError("computed residual leaves the simplex")
        residual = np.maximum(residual, 0.0)
        residual /= np.sum(residual)

    return AppendOnlyPointDebt(
        current_allocation=tuple(float(value) for value in current),
        target_allocation=tuple(float(value) for value in target),
        retained_weight=float(retained_weight),
        new_to_retained_ratio=float(ratio),
        residual_allocation=tuple(float(value) for value in residual),
    )


def append_only_binary_interval_debt(
    current_first_action_fraction: float,
    component_left: float,
    component_right: float,
) -> AppendOnlyPointDebt:
    """Minimum append-only debt to a closed binary-allocation interval."""

    q = float(current_first_action_fraction)
    left = float(component_left)
    right = float(component_right)
    if not 0.0 <= q <= 1.0:
        raise ValueError("current_first_action_fraction must lie in [0, 1]")
    if not 0.0 <= left <= right <= 1.0:
        raise ValueError("component endpoints must lie in [0, 1]")
    target = min(max(q, left), right)
    return append_only_point_debt((q, 1.0 - q), (target, 1.0 - target))


def ridge_midpoint_transition_debt(
    direction: str,
    risk_threshold: float = 0.1,
) -> AppendOnlyPointDebt:
    geometry = reader_component_geometry(risk_threshold)
    if direction == "mid_to_right":
        interval = (geometry.right_component_left, 1.0)
    elif direction == "mid_to_left":
        interval = (0.0, geometry.left_component_right)
    else:
        raise ValueError(f"unknown direction: {direction}")
    return append_only_binary_interval_debt(0.5, *interval)


def deterministic_ridge_transition_audit(
    direction: str,
    retained_records: int,
    risk_threshold: float = 0.1,
) -> DeterministicTransitionAudit:
    _validate_transition_inputs(direction, retained_records)
    geometry = reader_component_geometry(risk_threshold)
    debt = ridge_midpoint_transition_debt(direction, risk_threshold)
    exact_additions = retained_records * debt.new_to_retained_ratio
    minimum_additions = _stable_ceiling(exact_additions)
    previous_additions = minimum_additions - 1

    previous_fraction = _transition_fraction(
        direction,
        retained_records,
        previous_additions,
    )
    entry_fraction = _transition_fraction(
        direction,
        retained_records,
        minimum_additions,
    )
    target_boundary = (
        geometry.right_component_left
        if direction == "mid_to_right"
        else geometry.left_component_right
    )

    return DeterministicTransitionAudit(
        direction=direction,
        retained_records=int(retained_records),
        target_boundary=float(target_boundary),
        retained_weight=float(debt.retained_weight),
        debt_per_retained_record=float(debt.new_to_retained_ratio),
        exact_real_additions=float(exact_additions),
        predicted_minimum_additions=int(minimum_additions),
        previous_additions=int(previous_additions),
        previous_first_action_fraction=float(previous_fraction),
        entry_first_action_fraction=float(entry_fraction),
        previous_reader_risk=float(ridge_risk_closed_form(previous_fraction)),
        entry_reader_risk=float(ridge_risk_closed_form(entry_fraction)),
        previous_in_selected_component=_in_selected_component(
            direction,
            previous_fraction,
            geometry.left_component_right,
            geometry.right_component_left,
        ),
        entry_in_selected_component=_in_selected_component(
            direction,
            entry_fraction,
            geometry.left_component_right,
            geometry.right_component_left,
        ),
        previous_reader_safe=(
            ridge_risk_closed_form(previous_fraction) <= risk_threshold
        ),
        entry_reader_safe=(
            ridge_risk_closed_form(entry_fraction) <= risk_threshold
        ),
    )


def simulate_noisy_ridge_transition(
    direction: str,
    retained_records: int,
    repeats: int,
    seed: int,
    *,
    correction_noise_scale: float = 0.1,
    risk_threshold: float = 0.1,
    addition_cap: int | None = None,
) -> NoisyTransitionSummary:
    """Append one endpoint action until component alignment and reader safety."""

    _validate_transition_inputs(direction, retained_records)
    if repeats < 2:
        raise ValueError("repeats must be at least two")
    if correction_noise_scale < 0.0:
        raise ValueError("correction_noise_scale must be nonnegative")

    geometry = reader_component_geometry(risk_threshold)
    exact = deterministic_ridge_transition_audit(
        direction,
        retained_records,
        risk_threshold,
    )
    structural_minimum = exact.predicted_minimum_additions
    locked_cap = int(math.ceil(2.0 * structural_minimum + 500.0))
    if addition_cap is None:
        addition_cap = locked_cap
    if addition_cap < structural_minimum:
        raise ValueError("addition_cap cannot precede structural entry")

    rng = np.random.default_rng(seed)
    half = retained_records // 2
    first_counts = np.full(repeats, half, dtype=np.int64)
    second_counts = np.full(repeats, half, dtype=np.int64)
    first_sums = np.full(repeats, half * _FIRST_TARGET, dtype=np.float64)
    second_sums = np.full(repeats, half * _SECOND_TARGET, dtype=np.float64)
    first_sums += _rademacher_sums(
        rng,
        repeats,
        half,
        correction_noise_scale,
    )
    second_sums += _rademacher_sums(
        rng,
        repeats,
        half,
        correction_noise_scale,
    )

    additions = np.zeros(repeats, dtype=np.int64)
    release_fractions = np.full(repeats, np.nan, dtype=np.float64)
    release_risks = np.full(repeats, np.nan, dtype=np.float64)
    released = np.zeros(repeats, dtype=bool)

    for _ in range(addition_cap):
        active_indices = np.flatnonzero(~released)
        if active_indices.size == 0:
            break
        noise = correction_noise_scale * np.where(
            rng.random(active_indices.size) < 0.5,
            -1.0,
            1.0,
        )
        if direction == "mid_to_right":
            first_counts[active_indices] += 1
            first_sums[active_indices] += _FIRST_TARGET + noise
        else:
            second_counts[active_indices] += 1
            second_sums[active_indices] += _SECOND_TARGET + noise
        additions[active_indices] += 1

        # Component alignment is structural, so risk evaluation before its
        # first possible entry cannot trigger release.
        candidates = active_indices[
            additions[active_indices] >= structural_minimum
        ]
        if candidates.size == 0:
            continue
        totals = first_counts[candidates] + second_counts[candidates]
        fractions = first_counts[candidates] / totals
        aligned = _component_mask(
            direction,
            fractions,
            geometry.left_component_right,
            geometry.right_component_left,
        )
        risks = empirical_ridge_reader_risk(
            first_counts[candidates],
            first_sums[candidates],
            second_counts[candidates],
            second_sums[candidates],
        )
        done = aligned & (risks <= risk_threshold)
        done_indices = candidates[done]
        released[done_indices] = True
        release_fractions[done_indices] = fractions[done]
        release_risks[done_indices] = risks[done]

    cap_hit_count = int(np.count_nonzero(~released))
    if cap_hit_count:
        capped = np.flatnonzero(~released)
        totals = first_counts[capped] + second_counts[capped]
        release_fractions[capped] = first_counts[capped] / totals
        release_risks[capped] = empirical_ridge_reader_risk(
            first_counts[capped],
            first_sums[capped],
            second_counts[capped],
            second_sums[capped],
        )

    aligned_at_termination = _component_mask(
        direction,
        release_fractions,
        geometry.left_component_right,
        geometry.right_component_left,
    )
    release_alignment_violations = int(
        np.count_nonzero(released & ~aligned_at_termination)
    )
    release_risk_violations = int(
        np.count_nonzero(released & (release_risks > risk_threshold))
    )
    standard_error = float(np.std(additions, ddof=1) / math.sqrt(repeats))
    mean_additions = float(np.mean(additions))
    mean_excess = mean_additions - structural_minimum

    return NoisyTransitionSummary(
        direction=direction,
        retained_records=int(retained_records),
        repeats=int(repeats),
        seed=int(seed),
        correction_noise_scale=float(correction_noise_scale),
        risk_threshold=float(risk_threshold),
        target_boundary=float(exact.target_boundary),
        structural_minimum_additions=int(structural_minimum),
        addition_cap=int(addition_cap),
        released_count=int(np.count_nonzero(released)),
        cap_hit_count=cap_hit_count,
        release_alignment_violation_count=release_alignment_violations,
        release_risk_violation_count=release_risk_violations,
        structural_lower_bound_count=int(
            np.count_nonzero(additions >= structural_minimum)
        ),
        minimum_additions=int(np.min(additions)),
        maximum_additions=int(np.max(additions)),
        mean_additions=mean_additions,
        addition_standard_error=standard_error,
        relative_monte_carlo_standard_error=float(
            standard_error / mean_additions
        ),
        mean_reader_only_excess=float(mean_excess),
        relative_reader_only_excess=float(
            mean_excess / structural_minimum
        ),
        mean_release_first_action_fraction=float(
            np.mean(release_fractions)
        ),
        mean_release_reader_risk=float(np.mean(release_risks)),
        maximum_release_reader_risk=float(np.max(release_risks)),
    )


def _simplex_vector(values: Sequence[float], name: str) -> np.ndarray:
    vector = np.asarray(tuple(values), dtype=np.float64)
    if vector.ndim != 1 or vector.size < 2:
        raise ValueError(f"{name} must be a one-dimensional allocation")
    if not np.all(np.isfinite(vector)) or np.any(vector < 0.0):
        raise ValueError(f"{name} must be finite and nonnegative")
    if not math.isclose(float(np.sum(vector)), 1.0, abs_tol=1e-12):
        raise ValueError(f"{name} must sum to one")
    return vector


def _validate_transition_inputs(direction: str, retained_records: int) -> None:
    if direction not in _DIRECTIONS:
        raise ValueError(f"unknown direction: {direction}")
    if retained_records < 2 or retained_records % 2:
        raise ValueError("retained_records must be a positive even integer")


def _stable_ceiling(value: float) -> int:
    nearest = round(value)
    if math.isclose(value, nearest, rel_tol=0.0, abs_tol=1e-10):
        return int(nearest)
    return int(math.ceil(value))


def _transition_fraction(
    direction: str,
    retained_records: int,
    additions: int,
) -> float:
    first_count = retained_records // 2
    if direction == "mid_to_right":
        first_count += additions
    return first_count / (retained_records + additions)


def _in_selected_component(
    direction: str,
    fraction: float,
    left_boundary: float,
    right_boundary: float,
) -> bool:
    if direction == "mid_to_right":
        return bool(fraction >= right_boundary)
    return bool(fraction <= left_boundary)


def _component_mask(
    direction: str,
    fractions: np.ndarray,
    left_boundary: float,
    right_boundary: float,
) -> np.ndarray:
    if direction == "mid_to_right":
        return fractions >= right_boundary
    return fractions <= left_boundary


def _rademacher_sums(
    rng: np.random.Generator,
    repeats: int,
    count: int,
    scale: float,
) -> np.ndarray:
    positive = rng.binomial(count, 0.5, size=repeats)
    return scale * (2.0 * positive - count)
