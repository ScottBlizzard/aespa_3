from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from reader_induced_viability import nonconvex_ridge_mixture_risk


STATIONARY_CUBIC = (96_000.0, 260_800.0, -356_800.0, 121.0)


@dataclass(frozen=True)
class RidgeFiniteAttainabilityWitness:
    isolated_fraction: float
    risk_threshold: float
    attainable_component_left: float
    right_component_minimizer: float
    low_information: float
    high_information: float
    population_viable_information: float
    finitely_attainable_information: float
    characteristic_time_inflation: float
    stationary_residual: float
    isolated_point_is_irrational: bool
    modulo_17_roots: tuple[int, ...]


@dataclass(frozen=True)
class BlockSprtSummary:
    log_boundary: float
    repeats: int
    seed: int
    block_size: int
    first_action_count: int
    first_action_fraction: float
    terminal_reader_risk: float
    risk_threshold: float
    terminal_reader_safe: bool
    block_information: float
    information_per_query: float
    mean_queries: float
    query_standard_error: float
    normalized_mean_queries: float
    asymptotic_normalized_queries: float
    relative_rate_error: float
    identification_error_count: int
    identification_error_rate: float
    ville_error_bound: float
    maximum_blocks_observed: int


def symmetric_bernoulli_information(error_probability: float) -> float:
    """KL between Bernoulli(error) and Bernoulli(1-error)."""

    if not 0.0 < error_probability < 0.5:
        raise ValueError("error_probability must lie in (0, 0.5)")
    return (1.0 - 2.0 * error_probability) * math.log(
        (1.0 - error_probability) / error_probability
    )


def ridge_risk_closed_form(first_action_fraction: float) -> float:
    """Closed form for the bounded two-action ridge witness risk."""

    q = float(first_action_fraction)
    if not 0.0 <= q <= 1.0:
        raise ValueError("first_action_fraction must lie in [0, 1]")
    numerator = 100.0 * (
        40_000.0 * q**4
        - 80_000.0 * q**3
        + 39_865.0 * q**2
        + 138.0 * q
        + 5.0
    )
    denominator = (1_600.0 * q**2 - 1_660.0 * q - 101.0) ** 2
    return numerator / denominator


def stationary_cubic(first_action_fraction: float) -> float:
    q = float(first_action_fraction)
    a, b, c, d = STATIONARY_CUBIC
    return ((a * q + b) * q + c) * q + d


def stationary_cubic_modulo_roots(modulus: int = 17) -> tuple[int, ...]:
    """Roots of the integer stationary cubic modulo a prime modulus."""

    if modulus < 2:
        raise ValueError("modulus must be at least two")
    integer_coefficients = (96_000, 260_800, -356_800, 121)
    roots = []
    for value in range(modulus):
        evaluation = 0
        for coefficient in integer_coefficients:
            evaluation = (evaluation * value + coefficient) % modulus
        if evaluation == 0:
            roots.append(value)
    return tuple(roots)


def ridge_finite_attainability_witness(
    low_channel_error: float = 0.20,
    high_channel_error: float = 0.05,
) -> RidgeFiniteAttainabilityWitness:
    """Population-safe information can exceed finite-terminal information.

    The risk threshold is the value at the left local minimizer of the existing
    bounded ridge witness. That minimizer is an isolated viable allocation and
    is irrational. Finite action counts therefore cannot realize it exactly.
    """

    roots = sorted(
        root.real
        for root in np.roots(STATIONARY_CUBIC)
        if abs(root.imag) <= 1e-9 and 0.0 < root.real < 1.0
    )
    if len(roots) != 2:
        raise RuntimeError("expected two cubic roots in (0, 1)")
    isolated_fraction, right_minimizer = roots
    middle_stationary = 11.0 / 25.0

    risk_threshold = ridge_risk_closed_form(isolated_fraction)
    component_left = _bisect_root(
        lambda value: ridge_risk_closed_form(value) - risk_threshold,
        middle_stationary,
        right_minimizer,
    )

    low_information = symmetric_bernoulli_information(low_channel_error)
    high_information = symmetric_bernoulli_information(high_channel_error)
    if high_information <= low_information:
        raise ValueError("high channel must carry more information")

    population_information = _linear_information(
        isolated_fraction,
        low_information,
        high_information,
    )
    attainable_information = _linear_information(
        component_left,
        low_information,
        high_information,
    )
    modulo_roots = stationary_cubic_modulo_roots(17)
    return RidgeFiniteAttainabilityWitness(
        isolated_fraction=float(isolated_fraction),
        risk_threshold=float(risk_threshold),
        attainable_component_left=float(component_left),
        right_component_minimizer=float(right_minimizer),
        low_information=float(low_information),
        high_information=float(high_information),
        population_viable_information=float(population_information),
        finitely_attainable_information=float(attainable_information),
        characteristic_time_inflation=float(
            population_information / attainable_information
        ),
        stationary_residual=float(abs(stationary_cubic(isolated_fraction))),
        isolated_point_is_irrational=(len(modulo_roots) == 0),
        modulo_17_roots=modulo_roots,
    )


def nearest_rational_to_isolated(
    denominator: int,
    isolated_fraction: float,
) -> tuple[int, float, float]:
    """Nearest denominator-grid allocation and its reader risk."""

    if denominator < 1:
        raise ValueError("denominator must be positive")
    numerator = int(math.floor(denominator * isolated_fraction + 0.5))
    fraction = numerator / denominator
    return numerator, fraction, ridge_risk_closed_form(fraction)


def attainable_block_counts(
    log_boundary: float,
    component_left: float,
) -> tuple[int, int, float]:
    """A safe rational allocation approaching the component boundary."""

    if log_boundary <= 0.0:
        raise ValueError("log_boundary must be positive")
    if not 0.0 <= component_left <= 1.0:
        raise ValueError("component_left must lie in [0, 1]")
    block_size = int(math.ceil(math.sqrt(log_boundary)))
    first_action_count = int(math.ceil(block_size * component_left))
    first_action_count = min(first_action_count, block_size)
    return (
        block_size,
        first_action_count,
        first_action_count / block_size,
    )


def simulate_attainable_block_sprt(
    log_boundary: float,
    repeats: int,
    seed: int,
    *,
    low_channel_error: float = 0.20,
    high_channel_error: float = 0.05,
) -> BlockSprtSummary:
    """Simulate a two-sided SPRT observed only at safe block checkpoints."""

    if repeats < 1:
        raise ValueError("repeats must be positive")
    witness = ridge_finite_attainability_witness(
        low_channel_error,
        high_channel_error,
    )
    block_size, first_count, first_fraction = attainable_block_counts(
        log_boundary,
        witness.attainable_component_left,
    )
    second_count = block_size - first_count
    first_log_odds = math.log(
        (1.0 - low_channel_error) / low_channel_error
    )
    second_log_odds = math.log(
        (1.0 - high_channel_error) / high_channel_error
    )
    information_per_query = _linear_information(
        first_fraction,
        witness.low_information,
        witness.high_information,
    )
    block_information = block_size * information_per_query

    rng = np.random.default_rng(seed)
    signed_log_likelihood = np.zeros(repeats, dtype=np.float64)
    blocks = np.zeros(repeats, dtype=np.int64)
    active = np.ones(repeats, dtype=bool)
    maximum_blocks = int(
        math.ceil(20.0 * log_boundary / block_information + 100.0)
    )
    for _ in range(maximum_blocks):
        active_indices = np.flatnonzero(active)
        if active_indices.size == 0:
            break
        first_correct = rng.binomial(
            first_count,
            1.0 - low_channel_error,
            size=active_indices.size,
        )
        second_correct = rng.binomial(
            second_count,
            1.0 - high_channel_error,
            size=active_indices.size,
        )
        increments = (
            (2.0 * first_correct - first_count) * first_log_odds
            + (2.0 * second_correct - second_count) * second_log_odds
        )
        signed_log_likelihood[active_indices] += increments
        blocks[active_indices] += 1
        crossed = (
            np.abs(signed_log_likelihood[active_indices]) >= log_boundary
        )
        active[active_indices[crossed]] = False
    if np.any(active):
        raise RuntimeError("block SPRT hit the deterministic iteration cap")

    queries = blocks.astype(np.float64) * block_size
    mean_queries = float(np.mean(queries))
    query_standard_error = float(np.std(queries, ddof=1) / math.sqrt(repeats))
    normalized = mean_queries / log_boundary
    asymptotic = 1.0 / information_per_query
    error_count = int(np.count_nonzero(signed_log_likelihood < 0.0))
    terminal_risk = ridge_risk_closed_form(first_fraction)
    return BlockSprtSummary(
        log_boundary=float(log_boundary),
        repeats=int(repeats),
        seed=int(seed),
        block_size=block_size,
        first_action_count=first_count,
        first_action_fraction=float(first_fraction),
        terminal_reader_risk=float(terminal_risk),
        risk_threshold=witness.risk_threshold,
        terminal_reader_safe=(
            terminal_risk <= witness.risk_threshold + 1e-12
        ),
        block_information=float(block_information),
        information_per_query=float(information_per_query),
        mean_queries=mean_queries,
        query_standard_error=query_standard_error,
        normalized_mean_queries=float(normalized),
        asymptotic_normalized_queries=float(asymptotic),
        relative_rate_error=float(abs(normalized - asymptotic) / asymptotic),
        identification_error_count=error_count,
        identification_error_rate=float(error_count / repeats),
        ville_error_bound=float(math.exp(-log_boundary)),
        maximum_blocks_observed=int(np.max(blocks)),
    )


def _linear_information(
    first_action_fraction: float,
    first_information: float,
    second_information: float,
) -> float:
    return (
        first_action_fraction * first_information
        + (1.0 - first_action_fraction) * second_information
    )


def _bisect_root(function, left: float, right: float) -> float:
    left_value = float(function(left))
    right_value = float(function(right))
    if left_value == 0.0:
        return float(left)
    if right_value == 0.0:
        return float(right)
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
