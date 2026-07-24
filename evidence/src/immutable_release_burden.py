from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

from component_sticky_reader import reader_component_geometry
from finite_attainability import symmetric_bernoulli_information


@dataclass(frozen=True)
class IntegerCompletionPlan:
    added_first_action: int
    added_second_action: int
    total_additions: int
    terminal_first_action_count: int
    terminal_second_action_count: int
    terminal_first_action_fraction: float
    terminal_information: float
    terminal_component: str


@dataclass(frozen=True)
class AntimonotonicityWitness:
    baseline_required_additions: int
    prescribed_increase: int
    left_component_right: float
    right_component_left: float
    evidence_boundary: float
    before_plan: IntegerCompletionPlan
    after_plan: IntegerCompletionPlan
    split_use_after_additions: int


def minimum_integer_completion(
    retained_counts: Sequence[int],
    action_information: Sequence[float],
    evidence_boundary: float,
    left_component_right: float,
    right_component_left: float,
    maximum_additions: int,
    tolerance: float = 1e-12,
) -> IntegerCompletionPlan:
    """Find the exact two-action integer completion by increasing total mass."""

    first_count, second_count = _validate_counts(retained_counts)
    first_information, second_information = _validate_information(
        action_information
    )
    if not math.isfinite(evidence_boundary) or evidence_boundary < 0.0:
        raise ValueError("evidence_boundary must be finite and nonnegative")
    if not 0.0 <= left_component_right < right_component_left <= 1.0:
        raise ValueError("components must be ordered disjoint intervals")
    if maximum_additions < 0:
        raise ValueError("maximum_additions must be nonnegative")

    for total_additions in range(maximum_additions + 1):
        for added_first in range(total_additions + 1):
            added_second = total_additions - added_first
            terminal_first = first_count + added_first
            terminal_second = second_count + added_second
            terminal_total = terminal_first + terminal_second
            fraction = terminal_first / terminal_total
            information = (
                terminal_first * first_information
                + terminal_second * second_information
            )
            component = terminal_component(
                fraction,
                left_component_right,
                right_component_left,
                tolerance=tolerance,
            )
            if information + tolerance >= evidence_boundary and component:
                return IntegerCompletionPlan(
                    added_first_action=added_first,
                    added_second_action=added_second,
                    total_additions=total_additions,
                    terminal_first_action_count=terminal_first,
                    terminal_second_action_count=terminal_second,
                    terminal_first_action_fraction=float(fraction),
                    terminal_information=float(information),
                    terminal_component=component,
                )
    raise RuntimeError("no integer completion found below maximum_additions")


def free_disposal_completion(
    retained_counts: Sequence[int],
    action_information: Sequence[float],
    evidence_boundary: float,
    tolerance: float = 1e-12,
) -> int:
    """Minimum future records when the terminal reader imposes no restriction."""

    first_count, second_count = _validate_counts(retained_counts)
    first_information, second_information = _validate_information(
        action_information
    )
    if not math.isfinite(evidence_boundary) or evidence_boundary < 0.0:
        raise ValueError("evidence_boundary must be finite and nonnegative")
    retained_information = (
        first_count * first_information + second_count * second_information
    )
    shortfall = evidence_boundary - retained_information
    if shortfall <= tolerance:
        return 0
    best_information = max(first_information, second_information)
    return max(0, math.ceil((shortfall - tolerance) / best_information))


def terminal_component(
    first_action_fraction: float,
    left_component_right: float,
    right_component_left: float,
    tolerance: float = 1e-12,
) -> str:
    if first_action_fraction <= left_component_right + tolerance:
        return "left"
    if first_action_fraction >= right_component_left - tolerance:
        return "right"
    return ""


def general_antimonotonicity_witness(
    baseline_required_additions: int,
    prescribed_increase: int,
) -> AntimonotonicityWitness:
    if baseline_required_additions < 1:
        raise ValueError("baseline_required_additions must be positive")
    if prescribed_increase < 1:
        raise ValueError("prescribed_increase must be positive")

    denominator = (
        baseline_required_additions + prescribed_increase + 2
    )
    left = 1.0 / denominator
    right = 1.0 - left
    boundary = float(1 + baseline_required_additions)
    information = (1.0, 1.0)
    cap = baseline_required_additions + prescribed_increase
    before = minimum_integer_completion(
        (0, 1), information, boundary, left, right, cap
    )
    after = minimum_integer_completion(
        (1, 1), information, boundary, left, right, cap
    )
    split_after = free_disposal_completion((1, 1), information, boundary)
    return AntimonotonicityWitness(
        baseline_required_additions=baseline_required_additions,
        prescribed_increase=prescribed_increase,
        left_component_right=left,
        right_component_left=right,
        evidence_boundary=boundary,
        before_plan=before,
        after_plan=after,
        split_use_after_additions=split_after,
    )


def frozen_ridge_one_record_witness() -> AntimonotonicityWitness:
    geometry = reader_component_geometry(0.1)
    information = symmetric_bernoulli_information(0.05)
    boundary = 2.0 * information
    before = minimum_integer_completion(
        (0, 1),
        (information, information),
        boundary,
        geometry.left_component_right,
        geometry.right_component_left,
        maximum_additions=100,
    )
    after = minimum_integer_completion(
        (1, 1),
        (information, information),
        boundary,
        geometry.left_component_right,
        geometry.right_component_left,
        maximum_additions=100,
    )
    split_after = free_disposal_completion(
        (1, 1), (information, information), boundary
    )
    return AntimonotonicityWitness(
        baseline_required_additions=before.total_additions,
        prescribed_increase=after.total_additions - before.total_additions,
        left_component_right=geometry.left_component_right,
        right_component_left=geometry.right_component_left,
        evidence_boundary=boundary,
        before_plan=before,
        after_plan=after,
        split_use_after_additions=split_after,
    )


def strongly_convex_reader_minimizer(first_action_fraction: float) -> float:
    if not 0.0 <= first_action_fraction <= 1.0:
        raise ValueError("first_action_fraction must lie in [0, 1]")
    return float(first_action_fraction)


def strongly_convex_reader_hessian() -> float:
    return 1.0


def polynomial_deployment_risk(reader_value: float) -> float:
    if not 0.0 <= reader_value <= 1.0:
        raise ValueError("reader_value must lie in [0, 1]")
    return float(reader_value**2 * (1.0 - reader_value) ** 2)


def general_reader_threshold(
    baseline_required_additions: int,
    prescribed_increase: int,
) -> float:
    denominator = baseline_required_additions + prescribed_increase + 2
    boundary_fraction = 1.0 / denominator
    return polynomial_deployment_risk(boundary_fraction)


def _validate_counts(retained_counts: Sequence[int]) -> tuple[int, int]:
    if len(retained_counts) != 2:
        raise ValueError("exactly two retained action counts are required")
    first_count, second_count = (int(value) for value in retained_counts)
    if first_count < 0 or second_count < 0:
        raise ValueError("retained counts must be nonnegative")
    if first_count + second_count <= 0:
        raise ValueError("at least one retained record is required")
    return first_count, second_count


def _validate_information(
    action_information: Sequence[float],
) -> tuple[float, float]:
    if len(action_information) != 2:
        raise ValueError("exactly two action-information values are required")
    first_information, second_information = (
        float(value) for value in action_information
    )
    if (
        not math.isfinite(first_information)
        or not math.isfinite(second_information)
        or first_information <= 0.0
        or second_information <= 0.0
    ):
        raise ValueError("action information must be positive and finite")
    return first_information, second_information

