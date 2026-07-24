from __future__ import annotations

import math
from dataclasses import dataclass

from viable_characteristic_time import viable_information_rate


@dataclass(frozen=True)
class StoppedLowerBound:
    log_inverse_error: float
    likelihood_floor: float
    minimum_time_for_uniform_control: int
    enlarged_contamination_radius: float
    enlarged_viable_information_rate: float
    likelihood_martingale_tail: float
    reader_martingale_tail: float
    event_probability_lower_bound: float
    pathwise_budget_lower_bound: float
    expected_budget_lower_bound: float


@dataclass(frozen=True)
class SprtExpectedTimeSandwich:
    log_inverse_error: float
    error_probability_upper_bound: float
    identification_time_lower_bound: float
    identification_time_upper_bound: float
    total_time_lower_bound: float
    total_time_upper_bound: float
    limiting_total_time: float
    diagonal_reader_slack: float
    reader_concentration_exponent_scale: float


def log_likelihood_increment(error: float) -> float:
    """Absolute log-likelihood increment of a binary symmetric channel."""

    if not 0.0 < error < 0.5:
        raise ValueError("error must lie in (0, 1/2)")
    return math.log((1.0 - error) / error)


def low_likelihood_probability_bound(
    log_inverse_error: float,
    likelihood_slack: float,
) -> float:
    """Change-of-measure bound for a correct but low-evidence declaration.

    If both hypotheses have decision error at most exp(-L), then

        P_theta(declare theta and L_tau < (1-gamma)L) <= exp(-gamma L).
    """

    _validate_log_and_slack(log_inverse_error, likelihood_slack)
    return math.exp(-likelihood_slack * log_inverse_error)


def time_uniform_azuma_tail(
    deviation_per_step: float,
    start_time: int,
    increment_bound: float,
) -> float:
    """Union-Azuma bound for any linear deviation after ``start_time``.

    For a martingale with centered increments bounded in absolute value by
    ``increment_bound``, this upper-bounds

        P(exists n >= start_time: |M_n| >= deviation_per_step * n).

    The geometric-series form is intentionally explicit so the appendix proof
    can be checked against executable arithmetic.
    """

    if deviation_per_step <= 0.0:
        raise ValueError("deviation_per_step must be positive")
    if start_time < 1:
        raise ValueError("start_time must be positive")
    if increment_bound <= 0.0:
        raise ValueError("increment_bound must be positive")
    rate = deviation_per_step**2 / (2.0 * increment_bound**2)
    numerator = 2.0 * math.exp(-rate * start_time)
    denominator = -math.expm1(-rate)
    return min(1.0, numerator / denominator)


def canonical_proof_schedule(log_inverse_error: float) -> tuple[float, float, int]:
    """Return vanishing slacks used by the no-regularity asymptotic proof."""

    if log_inverse_error <= 1.0:
        raise ValueError("log_inverse_error must exceed one")
    slack = log_inverse_error ** (-1.0 / 8.0)
    start_time = math.ceil(log_inverse_error ** (3.0 / 4.0))
    return slack, slack, start_time


def sprt_expected_time_sandwich(
    log_inverse_error: float,
    information_drift: float,
    max_log_increment: float,
    *,
    informative_fraction: float = 1.0,
) -> SprtExpectedTimeSandwich:
    """Finite Wald-overshoot sandwich for the matching randomized SPRT."""

    if log_inverse_error <= 0.0:
        raise ValueError("log_inverse_error must be positive")
    if information_drift <= 0.0:
        raise ValueError("information_drift must be positive")
    if max_log_increment <= 0.0:
        raise ValueError("max_log_increment must be positive")
    if not 0.0 < informative_fraction <= 1.0:
        raise ValueError("informative_fraction must lie in (0, 1]")
    error = math.exp(-log_inverse_error)
    identification_lower = max(
        0.0,
        (
            log_inverse_error * (1.0 - 2.0 * error)
            - max_log_increment * error
        )
        / information_drift,
    )
    identification_upper = (
        log_inverse_error + max_log_increment
    ) / information_drift
    total_lower = identification_lower / informative_fraction
    total_upper = identification_upper / informative_fraction + 1.0
    limiting_total = (
        log_inverse_error / information_drift / informative_fraction
    )
    diagonal_slack = log_inverse_error ** (-1.0 / 4.0)
    return SprtExpectedTimeSandwich(
        log_inverse_error=log_inverse_error,
        error_probability_upper_bound=error,
        identification_time_lower_bound=identification_lower,
        identification_time_upper_bound=identification_upper,
        total_time_lower_bound=total_lower,
        total_time_upper_bound=total_upper,
        limiting_total_time=limiting_total,
        diagonal_reader_slack=diagonal_slack,
        reader_concentration_exponent_scale=(
            diagonal_slack**2 * log_inverse_error
        ),
    )


def stopped_expected_budget_lower_bound(
    log_inverse_error: float,
    safety_failure_probability: float,
    high_error: float,
    low_error: float,
    risk_threshold: float,
    *,
    likelihood_slack: float,
    martingale_slack: float,
    uniform_control_start: int,
) -> StoppedLowerBound:
    """Audit the finite inequality behind Theorem N65.8.

    The bound applies to any almost-surely finite, nonanticipating forced-reuse
    policy in the two-channel family. It does not assume convergence or uniform
    integrability of action fractions. Reader safety is required with failure
    probability ``safety_failure_probability`` under the named environment.
    """

    _validate_log_and_slack(log_inverse_error, likelihood_slack)
    if martingale_slack <= 0.0:
        raise ValueError("martingale_slack must be positive")
    if uniform_control_start < 1:
        raise ValueError("uniform_control_start must be positive")
    if not 0.0 <= safety_failure_probability < 1.0:
        raise ValueError("safety_failure_probability must lie in [0, 1)")
    if risk_threshold < 0.0:
        raise ValueError("risk_threshold must be nonnegative")

    high_log_increment = log_likelihood_increment(high_error)
    low_log_increment = log_likelihood_increment(low_error)
    max_log_increment = max(high_log_increment, low_log_increment)
    likelihood_floor = (1.0 - likelihood_slack) * log_inverse_error
    if likelihood_floor / max_log_increment <= uniform_control_start:
        raise ValueError(
            "uniform_control_start must precede the deterministic likelihood time"
        )

    enlarged_radius = math.sqrt(risk_threshold) + martingale_slack
    enlarged_rate = viable_information_rate(
        high_error,
        low_error,
        enlarged_radius**2,
        metric="kl",
    ).information_rate

    # Reader increments lie in [0, 2]. A centered log-likelihood increment is
    # bounded by twice the largest absolute raw increment.
    reader_tail = time_uniform_azuma_tail(
        martingale_slack,
        uniform_control_start,
        2.0,
    )
    likelihood_tail = time_uniform_azuma_tail(
        martingale_slack,
        uniform_control_start,
        2.0 * max_log_increment,
    )
    identification_error = math.exp(-log_inverse_error)
    low_likelihood_tail = low_likelihood_probability_bound(
        log_inverse_error,
        likelihood_slack,
    )
    event_probability = max(
        0.0,
        1.0
        - identification_error
        - safety_failure_probability
        - low_likelihood_tail
        - reader_tail
        - likelihood_tail,
    )
    pathwise_budget = likelihood_floor / (
        enlarged_rate + martingale_slack
    )
    return StoppedLowerBound(
        log_inverse_error=log_inverse_error,
        likelihood_floor=likelihood_floor,
        minimum_time_for_uniform_control=uniform_control_start,
        enlarged_contamination_radius=enlarged_radius,
        enlarged_viable_information_rate=enlarged_rate,
        likelihood_martingale_tail=likelihood_tail,
        reader_martingale_tail=reader_tail,
        event_probability_lower_bound=event_probability,
        pathwise_budget_lower_bound=pathwise_budget,
        expected_budget_lower_bound=event_probability * pathwise_budget,
    )


def _validate_log_and_slack(
    log_inverse_error: float,
    likelihood_slack: float,
) -> None:
    if log_inverse_error <= 0.0:
        raise ValueError("log_inverse_error must be positive")
    if not 0.0 < likelihood_slack < 1.0:
        raise ValueError("likelihood_slack must lie in (0, 1)")
