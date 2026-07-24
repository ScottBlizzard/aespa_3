from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np


@dataclass(frozen=True)
class SequentialReversalInstance:
    epsilon: float
    boundary_steps: int
    component_denominator: int
    log_likelihood_step: float
    per_record_information: float
    exact_error_probability: float
    exact_before_expected_additions: float
    after_alignment_lower_bound: int
    strict_expected_gap: float
    post_pre_lower_ratio: float
    reader_threshold: float


@dataclass(frozen=True)
class SimulationSummary:
    environment: int
    ledger: str
    paths: int
    mean_additions: float
    standard_error: float
    wrong_release_rate: float
    minimum_additions: int
    maximum_additions: int
    unsafe_release_count: int


def symmetric_diagnostic_constants(epsilon: float) -> tuple[float, float]:
    epsilon = float(epsilon)
    if not 0.0 < epsilon < 0.5:
        raise ValueError("epsilon must lie in (0, 0.5)")
    log_likelihood_step = math.log((1.0 - epsilon) / epsilon)
    information = (1.0 - 2.0 * epsilon) * log_likelihood_step
    return float(log_likelihood_step), float(information)


def exact_sprt_error(epsilon: float, boundary_steps: int) -> float:
    _validate_boundary_steps(boundary_steps)
    odds = float(epsilon) / (1.0 - float(epsilon))
    odds_power = odds**boundary_steps
    return float(odds_power / (1.0 + odds_power))


def exact_before_expected_additions(
    epsilon: float,
    boundary_steps: int,
) -> float:
    """Expected online additions after one retained sample.

    The total stopping time is the gambler's-ruin hitting time from lattice
    state zero to either +/-boundary_steps. The retained sample is the first
    random-walk increment and cannot stop the process when boundary_steps >= 2.
    """

    _validate_boundary_steps(boundary_steps)
    epsilon = float(epsilon)
    symmetric_diagnostic_constants(epsilon)
    drift = 1.0 - 2.0 * epsilon
    odds = epsilon / (1.0 - epsilon)
    odds_power = odds**boundary_steps
    expected_total = (
        boundary_steps
        / drift
        * (1.0 - odds_power)
        / (1.0 + odds_power)
    )
    return float(expected_total - 1.0)


def reader_threshold(component_denominator: int) -> float:
    denominator = _validate_component_denominator(component_denominator)
    boundary = 1.0 / denominator
    return float(boundary**2 * (1.0 - boundary) ** 2)


def reader_risk(first_action_fraction: float) -> float:
    fraction = float(first_action_fraction)
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("first_action_fraction must lie in [0, 1]")
    return float(fraction**2 * (1.0 - fraction) ** 2)


def reader_is_safe(
    first_action_fraction: float,
    component_denominator: int,
    tolerance: float = 1e-12,
) -> bool:
    denominator = _validate_component_denominator(component_denominator)
    fraction = float(first_action_fraction)
    if not 0.0 <= fraction <= 1.0:
        raise ValueError("first_action_fraction must lie in [0, 1]")
    boundary = 1.0 / denominator
    return bool(
        fraction <= boundary + tolerance
        or fraction >= 1.0 - boundary - tolerance
    )


def mixed_ledger_alignment_lower_bound(component_denominator: int) -> int:
    denominator = _validate_component_denominator(component_denominator)
    return denominator - 2


def minimum_denominator_for_strict_reversal(
    epsilon: float,
    boundary_steps: int,
) -> int:
    before = exact_before_expected_additions(epsilon, boundary_steps)
    return max(3, math.floor(before + 2.0) + 1)


def build_reversal_instance(
    epsilon: float,
    boundary_steps: int,
    component_denominator: int,
) -> SequentialReversalInstance:
    log_step, information = symmetric_diagnostic_constants(epsilon)
    exact_error = exact_sprt_error(epsilon, boundary_steps)
    before = exact_before_expected_additions(epsilon, boundary_steps)
    after_lower = mixed_ledger_alignment_lower_bound(
        component_denominator
    )
    gap = after_lower - before
    if gap <= 0.0:
        raise ValueError(
            "component_denominator does not yield a strict reversal"
        )
    return SequentialReversalInstance(
        epsilon=float(epsilon),
        boundary_steps=int(boundary_steps),
        component_denominator=int(component_denominator),
        log_likelihood_step=log_step,
        per_record_information=information,
        exact_error_probability=exact_error,
        exact_before_expected_additions=before,
        after_alignment_lower_bound=after_lower,
        strict_expected_gap=float(gap),
        post_pre_lower_ratio=float(after_lower / before),
        reader_threshold=reader_threshold(component_denominator),
    )


def simulate_release_policy(
    instance: SequentialReversalInstance,
    paths: int,
    seed: int,
    environment: int,
    ledger: str,
) -> SimulationSummary:
    if paths <= 0:
        raise ValueError("paths must be positive")
    if environment not in (-1, 1):
        raise ValueError("environment must be -1 or +1")
    if ledger not in {"before", "after"}:
        raise ValueError("ledger must be 'before' or 'after'")

    rng = np.random.default_rng(seed)
    probability_correct_sign = 1.0 - instance.epsilon
    retained_records = 1 if ledger == "before" else 2
    score = _draw_true_relative_steps(
        rng, paths * retained_records, probability_correct_sign
    ).reshape(paths, retained_records).sum(axis=1)
    additions = np.zeros(paths, dtype=np.int64)
    alive = np.ones(paths, dtype=bool)
    alignment = (
        0
        if ledger == "before"
        else instance.after_alignment_lower_bound
    )

    while np.any(alive):
        active_indices = np.flatnonzero(alive)
        score[active_indices] += _draw_true_relative_steps(
            rng, active_indices.size, probability_correct_sign
        )
        additions[active_indices] += 1
        boundary_crossed = (
            np.abs(score[active_indices]) >= instance.boundary_steps
        )
        aligned = additions[active_indices] >= alignment
        finished = boundary_crossed & aligned
        alive[active_indices[finished]] = False

    wrong = score <= -instance.boundary_steps
    if ledger == "before":
        fractions = np.zeros(paths, dtype=float)
    else:
        first_counts = 1 + additions
        total_counts = 2 + additions
        fractions = first_counts / total_counts
    safe = np.fromiter(
        (
            reader_is_safe(value, instance.component_denominator)
            for value in fractions
        ),
        dtype=bool,
        count=paths,
    )
    standard_error = float(
        np.std(additions.astype(float), ddof=1) / math.sqrt(paths)
    )
    return SimulationSummary(
        environment=environment,
        ledger=ledger,
        paths=int(paths),
        mean_additions=float(np.mean(additions)),
        standard_error=standard_error,
        wrong_release_rate=float(np.mean(wrong)),
        minimum_additions=int(np.min(additions)),
        maximum_additions=int(np.max(additions)),
        unsafe_release_count=int(np.count_nonzero(~safe)),
    )


def _draw_true_relative_steps(
    rng: np.random.Generator,
    size: int,
    probability_correct_sign: float,
) -> np.ndarray:
    return np.where(
        rng.random(size) < probability_correct_sign,
        1,
        -1,
    ).astype(np.int64)


def _validate_boundary_steps(boundary_steps: int) -> int:
    boundary_steps = int(boundary_steps)
    if boundary_steps < 2:
        raise ValueError("boundary_steps must be at least two")
    return boundary_steps


def _validate_component_denominator(component_denominator: int) -> int:
    denominator = int(component_denominator)
    if denominator < 3:
        raise ValueError("component_denominator must be at least three")
    return denominator

