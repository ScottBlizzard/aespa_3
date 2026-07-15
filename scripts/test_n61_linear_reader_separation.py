from __future__ import annotations

from itertools import combinations

import numpy as np
import pytest


def discovery_utility(selection: tuple[int, ...], budget: int) -> int:
    return sum(index < budget for index in selection)


def intercept_risks(budget: int, magnitude: float, ridge: float) -> tuple[float, float]:
    from sklearn.linear_model import Ridge

    failure = Ridge(alpha=ridge, fit_intercept=True, solver="svd").fit(
        np.zeros((budget, budget)), np.zeros(budget)
    )
    representative = Ridge(alpha=ridge, fit_intercept=True, solver="svd").fit(
        np.eye(budget), np.full(budget, magnitude)
    )
    deployment = np.eye(budget)
    failure_prediction = failure.predict(deployment)
    representative_prediction = representative.predict(deployment)
    truth = np.full(budget, magnitude)
    return (
        float(np.mean((failure_prediction - truth) ** 2)),
        float(np.mean((representative_prediction - truth) ** 2)),
    )


def no_intercept_risks(
    budget: int, magnitude: float, ridge: float
) -> tuple[float, float]:
    from sklearn.linear_model import Ridge

    failure = Ridge(alpha=ridge, fit_intercept=False, solver="svd").fit(
        np.zeros((budget, budget)), np.zeros(budget)
    )
    representative = Ridge(alpha=ridge, fit_intercept=False, solver="svd").fit(
        np.eye(budget), np.full(budget, magnitude)
    )
    deployment = np.eye(budget)
    failure_coefficient = failure.predict(deployment)
    representative_coefficient = representative.predict(deployment)
    truth = np.full(budget, magnitude)
    return (
        float(np.mean((failure_coefficient - truth) ** 2)),
        float(np.mean((representative_coefficient - truth) ** 2)),
    )


@pytest.mark.parametrize("budget", [1, 2, 5])
def test_discovery_optimum_is_unique(budget: int) -> None:
    sets = list(combinations(range(2 * budget), budget))
    utilities = [discovery_utility(selection, budget) for selection in sets]
    optimum = max(utilities)
    maximizers = [selection for selection, value in zip(sets, utilities) if value == optimum]
    assert optimum == budget
    assert maximizers == [tuple(range(budget))]


@pytest.mark.parametrize("budget", [1, 3, 8])
@pytest.mark.parametrize("ridge", [0.0, 0.1, 1.0, 10.0])
def test_intercept_ridge_gap_is_exact(
    budget: int, ridge: float
) -> None:
    failure, representative = intercept_risks(budget, 7.0, ridge)
    assert failure == 49.0
    assert representative == 0.0


@pytest.mark.parametrize("ridge", [0.0, 0.1, 1.0, 10.0])
def test_no_intercept_ridge_matches_closed_form(ridge: float) -> None:
    magnitude = 5.0
    failure, representative = no_intercept_risks(4, magnitude, ridge)
    expected_representative = magnitude**2 * (ridge / (1.0 + ridge)) ** 2
    expected_gap = magnitude**2 * (1.0 + 2.0 * ridge) / (1.0 + ridge) ** 2
    assert np.isclose(representative, expected_representative)
    assert np.isclose(failure - representative, expected_gap)


@pytest.mark.parametrize("ridge", [0.0, 0.25, 2.0, 20.0])
def test_no_intercept_magnitude_exceeds_any_requested_gap(ridge: float) -> None:
    requested_gap = 123.0
    threshold = np.sqrt(
        requested_gap * (1.0 + ridge) ** 2 / (1.0 + 2.0 * ridge)
    )
    failure, representative = no_intercept_risks(6, threshold * 1.01, ridge)
    assert failure - representative > requested_gap
