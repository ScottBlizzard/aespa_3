from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from stopped_viability_bounds import (
    log_likelihood_increment,
    sprt_expected_time_sandwich,
)
from viable_characteristic_time import (
    binary_symmetric_kl,
    high_contamination,
    low_contamination,
)


@dataclass(frozen=True)
class PairedSprtSummary:
    policy: str
    target_error: float
    repeats: int
    high_fraction: float
    population_reader_risk: float
    information_drift: float
    observed_identification_error: float
    identification_error_standard_error: float
    mean_queries: float
    query_standard_error: float
    median_queries: float
    normalized_mean_queries: float
    wald_mean_lower: float
    wald_mean_upper: float
    asymptotic_mean_queries: float
    mean_within_wald_audit: bool
    reader_success_probability: float
    mean_reader_risk: float
    reader_risk_standard_error: float


@dataclass(frozen=True)
class LogBoundaryPairedSprtSummary:
    policy: str
    log_boundary: float
    repeats: int
    high_fraction: float
    population_reader_risk: float
    information_drift: float
    observed_identification_error: float
    identification_error_count: int
    identification_error_standard_error: float
    mean_queries: float
    query_standard_error: float
    median_queries: float
    normalized_mean_queries: float
    normalized_query_standard_error: float
    wald_mean_lower: float
    wald_mean_upper: float
    wald_normalized_lower: float
    wald_normalized_upper: float
    asymptotic_mean_queries: float
    asymptotic_normalized_queries: float
    mean_within_wald_audit: bool
    reader_success_count: int
    reader_success_probability: float
    reader_success_wilson_lower: float
    reader_success_wilson_upper: float
    mean_reader_risk: float
    reader_risk_standard_error: float


def paired_population_reader_risk(
    high_fraction: float,
    high_error: float,
    low_error: float,
) -> float:
    _validate_mixture(high_fraction, high_error, low_error)
    contamination = (
        high_fraction * high_contamination(high_error)
        + (1.0 - high_fraction) * low_contamination(low_error)
    )
    return contamination**2


def paired_information_drift(
    high_fraction: float,
    high_error: float,
    low_error: float,
) -> float:
    _validate_mixture(high_fraction, high_error, low_error)
    return (
        high_fraction * binary_symmetric_kl(high_error)
        + (1.0 - high_fraction) * binary_symmetric_kl(low_error)
    )


def simulate_paired_sprt(
    policy: str,
    target_error: float,
    repeats: int,
    high_fraction: float,
    high_error: float,
    low_error: float,
    risk_threshold: float,
    *,
    seed: int,
) -> PairedSprtSummary:
    """Simulate the no-completion paired-trajectory randomized SPRT."""

    if not 0.0 < target_error < 0.5:
        raise ValueError("target_error must lie in (0, 1/2)")
    boundary = math.log(1.0 / target_error)
    direct = simulate_paired_sprt_at_log_boundary(
        policy,
        boundary,
        repeats,
        high_fraction,
        high_error,
        low_error,
        risk_threshold,
        seed=seed,
    )
    return PairedSprtSummary(
        policy=direct.policy,
        target_error=target_error,
        repeats=direct.repeats,
        high_fraction=direct.high_fraction,
        population_reader_risk=direct.population_reader_risk,
        information_drift=direct.information_drift,
        observed_identification_error=direct.observed_identification_error,
        identification_error_standard_error=(
            direct.identification_error_standard_error
        ),
        mean_queries=direct.mean_queries,
        query_standard_error=direct.query_standard_error,
        median_queries=direct.median_queries,
        normalized_mean_queries=direct.normalized_mean_queries,
        wald_mean_lower=direct.wald_mean_lower,
        wald_mean_upper=direct.wald_mean_upper,
        asymptotic_mean_queries=direct.asymptotic_mean_queries,
        mean_within_wald_audit=direct.mean_within_wald_audit,
        reader_success_probability=direct.reader_success_probability,
        mean_reader_risk=direct.mean_reader_risk,
        reader_risk_standard_error=direct.reader_risk_standard_error,
    )


def simulate_paired_sprt_at_log_boundary(
    policy: str,
    log_boundary: float,
    repeats: int,
    high_fraction: float,
    high_error: float,
    low_error: float,
    risk_threshold: float,
    *,
    seed: int,
) -> LogBoundaryPairedSprtSummary:
    """Simulate directly at a log boundary without exponentiating a target."""

    _validate_mixture(high_fraction, high_error, low_error)
    if not math.isfinite(log_boundary) or log_boundary <= 0.0:
        raise ValueError("log_boundary must be finite and positive")
    if repeats < 2:
        raise ValueError("repeats must be at least two")
    if risk_threshold < 0.0:
        raise ValueError("risk_threshold must be nonnegative")

    rng = np.random.default_rng(seed)
    environment = np.ones(repeats, dtype=np.float64)
    environment[repeats // 2 :] = -1.0
    rng.shuffle(environment)
    active = np.ones(repeats, dtype=bool)
    likelihood = np.zeros(repeats, dtype=np.float64)
    correction_sum = np.zeros(repeats, dtype=np.float64)
    query_count = np.zeros(repeats, dtype=np.int64)
    high_log = log_likelihood_increment(high_error)
    low_log = log_likelihood_increment(low_error)
    information_drift = paired_information_drift(
        high_fraction, high_error, low_error
    )
    supported_logs = []
    if high_fraction > 0.0:
        supported_logs.append(high_log)
    if high_fraction < 1.0:
        supported_logs.append(low_log)
    max_log = max(supported_logs)
    max_iterations = max(
        1_000_000,
        math.ceil(20.0 * (log_boundary + max_log) / information_drift),
    )

    iteration = 0
    while np.any(active):
        indices = np.flatnonzero(active)
        choose_high = rng.random(indices.size) < high_fraction
        channel_error = np.where(choose_high, high_error, low_error)
        diagnostic_correct = rng.random(indices.size) >= channel_error
        diagnostic = np.where(
            diagnostic_correct,
            environment[indices],
            -environment[indices],
        )
        log_increment = np.where(choose_high, high_log, low_log)
        effect_sign = np.where(choose_high, -1.0, 1.0)
        likelihood[indices] += diagnostic * log_increment
        correction_sum[indices] += effect_sign * diagnostic
        query_count[indices] += 1
        active[indices[np.abs(likelihood[indices]) >= log_boundary]] = False
        iteration += 1
        if iteration > max_iterations:
            raise RuntimeError("SPRT simulation exceeded the safety iteration limit")

    declaration = np.where(likelihood >= 0.0, 1.0, -1.0)
    identification_success = declaration == environment
    reader_parameter = correction_sum / query_count
    reader_risk = (reader_parameter - environment) ** 2
    reader_success = reader_risk <= risk_threshold

    error_count = int((~identification_success).sum())
    observed_error = error_count / repeats
    error_se = math.sqrt(
        max(observed_error * (1.0 - observed_error), 0.0) / repeats
    )
    mean_queries = float(query_count.mean())
    query_se = float(query_count.std(ddof=1) / math.sqrt(repeats))
    sandwich = sprt_expected_time_sandwich(
        log_boundary,
        information_drift,
        max_log,
    )
    tolerance = 5.0 * query_se + 1e-12
    reader_success_count = int(reader_success.sum())
    wilson_lower, wilson_upper = wilson_interval(
        reader_success_count,
        repeats,
    )
    return LogBoundaryPairedSprtSummary(
        policy=policy,
        log_boundary=log_boundary,
        repeats=repeats,
        high_fraction=high_fraction,
        population_reader_risk=paired_population_reader_risk(
            high_fraction, high_error, low_error
        ),
        information_drift=information_drift,
        observed_identification_error=observed_error,
        identification_error_count=error_count,
        identification_error_standard_error=error_se,
        mean_queries=mean_queries,
        query_standard_error=query_se,
        median_queries=float(np.median(query_count)),
        normalized_mean_queries=mean_queries / log_boundary,
        normalized_query_standard_error=query_se / log_boundary,
        wald_mean_lower=sandwich.identification_time_lower_bound,
        wald_mean_upper=sandwich.identification_time_upper_bound,
        wald_normalized_lower=(
            sandwich.identification_time_lower_bound / log_boundary
        ),
        wald_normalized_upper=(
            sandwich.identification_time_upper_bound / log_boundary
        ),
        asymptotic_mean_queries=sandwich.limiting_total_time,
        asymptotic_normalized_queries=(1.0 / information_drift),
        mean_within_wald_audit=(
            sandwich.identification_time_lower_bound - tolerance
            <= mean_queries
            <= sandwich.identification_time_upper_bound + tolerance
        ),
        reader_success_count=reader_success_count,
        reader_success_probability=reader_success_count / repeats,
        reader_success_wilson_lower=wilson_lower,
        reader_success_wilson_upper=wilson_upper,
        mean_reader_risk=float(reader_risk.mean()),
        reader_risk_standard_error=float(
            reader_risk.std(ddof=1) / math.sqrt(repeats)
        ),
    )


def wilson_interval(
    successes: int,
    trials: int,
    *,
    z: float = 1.959963984540054,
) -> tuple[float, float]:
    """Return a two-sided Wilson score interval for a binomial proportion."""

    if trials < 1:
        raise ValueError("trials must be positive")
    if not 0 <= successes <= trials:
        raise ValueError("successes must lie in [0, trials]")
    if not math.isfinite(z) or z <= 0.0:
        raise ValueError("z must be finite and positive")
    proportion = successes / trials
    z_squared = z**2
    denominator = 1.0 + z_squared / trials
    center = (proportion + z_squared / (2.0 * trials)) / denominator
    radius = (
        z
        * math.sqrt(
            proportion * (1.0 - proportion) / trials
            + z_squared / (4.0 * trials**2)
        )
        / denominator
    )
    lower = 0.0 if successes == 0 else max(0.0, center - radius)
    upper = 1.0 if successes == trials else min(1.0, center + radius)
    return lower, upper


def _validate_mixture(
    high_fraction: float,
    high_error: float,
    low_error: float,
) -> None:
    if not 0.0 <= high_fraction <= 1.0:
        raise ValueError("high_fraction must lie in [0, 1]")
    if not 0.0 < high_error < low_error < 0.5:
        raise ValueError("errors must satisfy 0 < high_error < low_error < 1/2")
