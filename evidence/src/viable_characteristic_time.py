from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal


InformationMetric = Literal["kl", "chernoff"]


@dataclass(frozen=True)
class ViableRate:
    high_fraction: float
    low_fraction: float
    completion_fraction: float
    contamination_radius: float
    population_reader_risk: float
    information_rate: float
    ordinary_information_rate: float
    characteristic_time_inflation: float


@dataclass(frozen=True)
class IntegerAllocation:
    budget: int
    high_queries: int
    low_queries: int
    completions: int
    contamination_radius: float
    concentration_radius: float
    certified_reader_risk: float
    information_rate: float


@dataclass(frozen=True)
class ExactPerformance:
    identification_success: float
    joint_identification_and_reader_success: float
    reader_success_given_correct_identification: float
    expected_reader_risk_given_correct_identification: float
    discovery_fraction: float


def binary_symmetric_kl(error: float) -> float:
    _validate_error(error)
    return (1.0 - 2.0 * error) * math.log((1.0 - error) / error)


def binary_symmetric_chernoff(error: float) -> float:
    _validate_error(error)
    return -math.log(2.0 * math.sqrt(error * (1.0 - error)))


def channel_information(error: float, metric: InformationMetric) -> float:
    if metric == "kl":
        return binary_symmetric_kl(error)
    if metric == "chernoff":
        return binary_symmetric_chernoff(error)
    raise ValueError(f"unknown information metric: {metric}")


def high_contamination(error: float) -> float:
    """Asymptotic target shortfall from a high channel with reader label -X."""

    _validate_error(error)
    return 2.0 * (1.0 - error)


def low_contamination(error: float) -> float:
    """Asymptotic target shortfall from a low channel with reader label X."""

    _validate_error(error)
    return 2.0 * error


def viable_information_rate(
    high_error: float,
    low_error: float,
    risk_threshold: float,
    *,
    metric: InformationMetric = "chernoff",
) -> ViableRate:
    """Solve the two-channel viability-restricted information LP exactly.

    Fractions q_h and q_l are spent on informative high and low channels. The
    remaining fraction is spent on reader-aligned completions. On the correct
    identification event, the intercept reader's asymptotic target shortfall is

        2(1-delta_h) q_h + 2 delta_l q_l.

    The LP maximizes information per total label subject to the squared
    shortfall being no greater than the reader-risk threshold.
    """

    _validate_problem(high_error, low_error, risk_threshold)
    radius = math.sqrt(risk_threshold)
    high_cost = high_contamination(high_error)
    low_cost = low_contamination(low_error)
    high_info = channel_information(high_error, metric)
    low_info = channel_information(low_error, metric)

    candidates = {(0.0, 0.0)}
    candidates.add((min(1.0, radius / high_cost), 0.0))
    candidates.add((0.0, min(1.0, radius / low_cost)))
    if high_cost <= radius + 1e-12:
        candidates.add((1.0, 0.0))
    if low_cost <= radius + 1e-12:
        candidates.add((0.0, 1.0))
    if abs(high_cost - low_cost) > 1e-12:
        high_fraction = (radius - low_cost) / (high_cost - low_cost)
        low_fraction = 1.0 - high_fraction
        if _is_feasible(
            high_fraction,
            low_fraction,
            high_cost,
            low_cost,
            radius,
        ):
            candidates.add((high_fraction, low_fraction))

    feasible = [
        (high_fraction, low_fraction)
        for high_fraction, low_fraction in candidates
        if _is_feasible(
            high_fraction,
            low_fraction,
            high_cost,
            low_cost,
            radius,
        )
    ]
    high_fraction, low_fraction = max(
        feasible,
        key=lambda fractions: (
            high_info * fractions[0] + low_info * fractions[1],
            fractions[0] + fractions[1],
            fractions[0],
        ),
    )
    information_rate = high_info * high_fraction + low_info * low_fraction
    ordinary_rate = max(high_info, low_info)
    contamination = high_cost * high_fraction + low_cost * low_fraction
    return ViableRate(
        high_fraction=high_fraction,
        low_fraction=low_fraction,
        completion_fraction=1.0 - high_fraction - low_fraction,
        contamination_radius=contamination,
        population_reader_risk=contamination**2,
        information_rate=information_rate,
        ordinary_information_rate=ordinary_rate,
        characteristic_time_inflation=ordinary_rate / information_rate,
    )


def finite_certified_allocation(
    budget: int,
    high_error: float,
    low_error: float,
    risk_threshold: float,
    *,
    reader_failure_probability: float = 0.05,
    metric: InformationMetric = "chernoff",
) -> IntegerAllocation:
    """Maximize information under a finite-sample Hoeffding reader certificate."""

    _validate_problem(high_error, low_error, risk_threshold)
    if budget < 1:
        raise ValueError("budget must be positive")
    if not 0.0 < reader_failure_probability < 1.0:
        raise ValueError("reader_failure_probability must lie in (0, 1)")
    radius = math.sqrt(risk_threshold)
    high_cost = high_contamination(high_error)
    low_cost = low_contamination(low_error)
    high_info = channel_information(high_error, metric)
    low_info = channel_information(low_error, metric)

    best: tuple[tuple[float, int, int], IntegerAllocation] | None = None
    for high_queries in range(budget + 1):
        for low_queries in range(budget - high_queries + 1):
            informative = high_queries + low_queries
            contamination = (
                high_cost * high_queries + low_cost * low_queries
            ) / budget
            concentration = (
                0.0
                if informative == 0
                else math.sqrt(
                    2.0
                    * informative
                    * math.log(2.0 / reader_failure_probability)
                )
                / budget
            )
            if contamination + concentration > radius + 1e-12:
                continue
            information_rate = (
                high_info * high_queries + low_info * low_queries
            ) / budget
            allocation = IntegerAllocation(
                budget=budget,
                high_queries=high_queries,
                low_queries=low_queries,
                completions=budget - informative,
                contamination_radius=contamination,
                concentration_radius=concentration,
                certified_reader_risk=(contamination + concentration) ** 2,
                information_rate=information_rate,
            )
            score = (information_rate, informative, high_queries)
            if best is None or score > best[0]:
                best = (score, allocation)
    if best is None:
        raise RuntimeError("no finite certified allocation exists")
    return best[1]


def exact_fixed_budget_performance(
    allocation: IntegerAllocation,
    high_error: float,
    low_error: float,
    risk_threshold: float,
) -> ExactPerformance:
    """Enumerate the exact joint success probability of test then complete.

    The calculation uses the positive environment; symmetry gives the same
    value in the negative environment. Ties in the likelihood ratio are broken
    uniformly. Completion items are chosen only after the likelihood-ratio
    decision and have correction label equal to that decision.
    """

    _validate_problem(high_error, low_error, risk_threshold)
    budget = allocation.budget
    if (
        allocation.high_queries < 0
        or allocation.low_queries < 0
        or allocation.completions < 0
        or allocation.high_queries
        + allocation.low_queries
        + allocation.completions
        != budget
    ):
        raise ValueError("allocation counts must be nonnegative and sum to budget")

    high_log_odds = math.log((1.0 - high_error) / high_error)
    low_log_odds = math.log((1.0 - low_error) / low_error)
    identification_success = 0.0
    joint_success = 0.0
    correct_weighted_risk = 0.0
    for high_correct in range(allocation.high_queries + 1):
        high_probability = _binomial_probability(
            allocation.high_queries, high_correct, 1.0 - high_error
        )
        high_sum = 2 * high_correct - allocation.high_queries
        for low_correct in range(allocation.low_queries + 1):
            probability = high_probability * _binomial_probability(
                allocation.low_queries, low_correct, 1.0 - low_error
            )
            low_sum = 2 * low_correct - allocation.low_queries
            log_likelihood_ratio = (
                high_sum * high_log_odds + low_sum * low_log_odds
            )
            if log_likelihood_ratio > 1e-12:
                correct_decision_weight = 1.0
            elif log_likelihood_ratio < -1e-12:
                correct_decision_weight = 0.0
            else:
                correct_decision_weight = 0.5

            # High-channel correction labels are -X; low-channel labels are X.
            correction_sum = (
                -high_sum + low_sum + allocation.completions
            )
            reader_prediction = correction_sum / budget
            reader_risk = (reader_prediction - 1.0) ** 2
            weighted_correct = probability * correct_decision_weight
            identification_success += weighted_correct
            correct_weighted_risk += weighted_correct * reader_risk
            if reader_risk <= risk_threshold + 1e-12:
                joint_success += weighted_correct

    conditional_reader_success = (
        0.0
        if identification_success == 0.0
        else joint_success / identification_success
    )
    conditional_risk = (
        math.inf
        if identification_success == 0.0
        else correct_weighted_risk / identification_success
    )
    return ExactPerformance(
        identification_success=identification_success,
        joint_identification_and_reader_success=joint_success,
        reader_success_given_correct_identification=conditional_reader_success,
        expected_reader_risk_given_correct_identification=conditional_risk,
        discovery_fraction=(
            allocation.high_queries + allocation.low_queries
        )
        / budget,
    )


def allocation_from_counts(
    budget: int,
    high_queries: int,
    low_queries: int,
    high_error: float,
    low_error: float,
    *,
    metric: InformationMetric = "chernoff",
) -> IntegerAllocation:
    if budget < 1 or high_queries < 0 or low_queries < 0:
        raise ValueError("invalid allocation counts")
    if high_queries + low_queries > budget:
        raise ValueError("informative query count exceeds budget")
    high_cost = high_contamination(high_error)
    low_cost = low_contamination(low_error)
    contamination = (
        high_cost * high_queries + low_cost * low_queries
    ) / budget
    information = (
        channel_information(high_error, metric) * high_queries
        + channel_information(low_error, metric) * low_queries
    ) / budget
    return IntegerAllocation(
        budget=budget,
        high_queries=high_queries,
        low_queries=low_queries,
        completions=budget - high_queries - low_queries,
        contamination_radius=contamination,
        concentration_radius=0.0,
        certified_reader_risk=contamination**2,
        information_rate=information,
    )


def _is_feasible(
    high_fraction: float,
    low_fraction: float,
    high_cost: float,
    low_cost: float,
    radius: float,
) -> bool:
    return (
        high_fraction >= -1e-12
        and low_fraction >= -1e-12
        and high_fraction + low_fraction <= 1.0 + 1e-12
        and high_cost * high_fraction + low_cost * low_fraction
        <= radius + 1e-12
    )


def _binomial_probability(n: int, k: int, success_probability: float) -> float:
    return (
        math.comb(n, k)
        * success_probability**k
        * (1.0 - success_probability) ** (n - k)
    )


def _validate_problem(
    high_error: float, low_error: float, risk_threshold: float
) -> None:
    _validate_error(high_error)
    _validate_error(low_error)
    if high_error >= low_error:
        raise ValueError("high_error must be smaller than low_error")
    if not 0.0 < risk_threshold < 4.0:
        raise ValueError("risk_threshold must lie in (0, 4)")


def _validate_error(error: float) -> None:
    if not 0.0 < error < 0.5:
        raise ValueError("channel error must lie in (0, 1/2)")
