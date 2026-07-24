from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class NoisyViabilityGap:
    identification_error: float
    risk_threshold: float
    unconstrained_one_query_kl: float
    viable_information_at_budget_two: float
    split_success_at_budget_two: float
    forced_success_at_budget_two: float
    forced_success_at_budget_three: float
    split_min_budget: int
    forced_min_budget: int
    additive_budget_tax: int


@dataclass(frozen=True)
class FeasibleChannelGap:
    high_information_error: float
    low_information_error: float
    risk_threshold: float
    target_confidence: float
    unconstrained_information: float
    viable_information: float
    information_ratio: float
    high_channel_success_at_budget_two: float
    low_channel_success_at_budget_two: float
    high_channel_success_at_budget_three: float


def binary_symmetric_kl(identification_error: float) -> float:
    """KL(Bernoulli(1-delta) || Bernoulli(delta))."""

    _validate_error(identification_error)
    delta = identification_error
    return (1.0 - 2.0 * delta) * math.log((1.0 - delta) / delta)


def zero_label_diagnostic_risk(total_budget: int) -> float:
    """Best forced-reader risk with one zero label and B-1 target labels."""

    if total_budget < 1:
        raise ValueError("total_budget must be positive")
    return 1.0 / (total_budget**2)


def zero_label_forced_budget(risk_threshold: float) -> int:
    if not 0.0 < risk_threshold < 1.0:
        raise ValueError("risk_threshold must lie in (0, 1)")
    return max(2, math.ceil(1.0 / math.sqrt(risk_threshold) - 1e-12))


def noisy_viability_gap(
    identification_error: float,
    risk_threshold: float,
) -> NoisyViabilityGap:
    """Return the exact finite-KL split/forced gap for the noisy witness.

    A diagnostic query returns a noisy sign X with P(X=theta)=1-delta and a
    correction label zero. It is the only discovery. Completion labels are
    either +1 or -1. Split use trains on completions only; forced reuse trains
    on the zero diagnostic label and every completion.
    """

    _validate_error(identification_error)
    if not 0.0 < risk_threshold < 0.25:
        raise ValueError("the budget-two gap assumes 0 < risk_threshold < 1/4")
    forced_budget = zero_label_forced_budget(risk_threshold)
    confidence = 1.0 - identification_error
    forced_two_success = (
        confidence if zero_label_diagnostic_risk(2) <= risk_threshold else 0.0
    )
    forced_three_success = (
        confidence if zero_label_diagnostic_risk(3) <= risk_threshold else 0.0
    )
    return NoisyViabilityGap(
        identification_error=identification_error,
        risk_threshold=risk_threshold,
        unconstrained_one_query_kl=binary_symmetric_kl(identification_error),
        viable_information_at_budget_two=0.0,
        split_success_at_budget_two=confidence,
        forced_success_at_budget_two=forced_two_success,
        forced_success_at_budget_three=forced_three_success,
        split_min_budget=2,
        forced_min_budget=forced_budget,
        additive_budget_tax=forced_budget - 2,
    )


def feasible_channel_gap(
    high_information_error: float,
    low_information_error: float,
    risk_threshold: float,
) -> FeasibleChannelGap:
    """Strict positive viable-information gap on a feasible B=2 instance.

    The high-information channel has correction label -X; the low-information
    channel has correction label X. A second query chooses a completion label
    after observing X. For risk below one, high information cannot reach the
    confidence attained by the aligned low-information channel at budget two.
    """

    _validate_error(high_information_error)
    _validate_error(low_information_error)
    if high_information_error >= low_information_error:
        raise ValueError(
            "high_information_error must be smaller than low_information_error"
        )
    if not 4.0 / 9.0 <= risk_threshold < 1.0:
        raise ValueError(
            "the B2/B3 witness assumes 4/9 <= risk_threshold < 1"
        )
    high_kl = binary_symmetric_kl(high_information_error)
    low_kl = binary_symmetric_kl(low_information_error)
    target_confidence = 1.0 - low_information_error
    return FeasibleChannelGap(
        high_information_error=high_information_error,
        low_information_error=low_information_error,
        risk_threshold=risk_threshold,
        target_confidence=target_confidence,
        unconstrained_information=high_kl,
        viable_information=low_kl,
        information_ratio=high_kl / low_kl,
        high_channel_success_at_budget_two=high_information_error,
        low_channel_success_at_budget_two=target_confidence,
        high_channel_success_at_budget_three=1.0 - high_information_error,
    )


def _validate_error(identification_error: float) -> None:
    if not 0.0 < identification_error < 0.5:
        raise ValueError("identification_error must lie in (0, 1/2)")
