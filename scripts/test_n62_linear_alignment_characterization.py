from __future__ import annotations

from itertools import combinations

import numpy as np
import pytest
from sklearn.linear_model import Ridge

from src.linear_alignment import (
    coordinatewise_information_dominates,
    diagonal_ridge_deployment_risk,
    recovered_direction_gap,
    ridge_deployment_risk,
)


@pytest.mark.parametrize("dimension", [1, 3, 7])
@pytest.mark.parametrize("ridge", [0.05, 0.5, 5.0])
def test_general_closed_form_matches_sklearn(dimension: int, ridge: float) -> None:
    rng = np.random.default_rng(1200 + dimension)
    features = rng.normal(size=(dimension + 4, dimension))
    target = rng.normal(size=dimension)
    deployment_features = rng.normal(size=(31, dimension))
    covariance = deployment_features.T @ deployment_features / len(deployment_features)

    fitted = Ridge(alpha=ridge, fit_intercept=False, solver="svd").fit(
        features, features @ target
    )
    empirical = float(
        np.mean((deployment_features @ fitted.coef_ - deployment_features @ target) ** 2)
    )
    closed = ridge_deployment_risk(
        features.T @ features, covariance, target, ridge
    )
    assert np.isclose(closed, empirical, rtol=1e-9, atol=1e-11)


def test_zero_ridge_singular_formula_matches_minimum_norm_fit() -> None:
    features = np.array([[1.0, 0.0, 0.0], [2.0, 0.0, 0.0]])
    target = np.array([2.0, -3.0, 4.0])
    covariance = np.array(
        [[1.0, 0.2, 0.0], [0.2, 2.0, 0.3], [0.0, 0.3, 1.5]]
    )
    coefficient = np.linalg.pinv(features) @ (features @ target)
    error = coefficient - target
    expected = float(error @ covariance @ error)
    actual = ridge_deployment_risk(
        features.T @ features, covariance, target, ridge=0.0
    )
    assert np.isclose(actual, expected)


@pytest.mark.parametrize("ridge", [0.0, 0.1, 1.0, 20.0])
def test_diagonal_formula_matches_general_formula(ridge: float) -> None:
    information = np.array([0.0, 0.25, 2.0, 7.0])
    deployment = np.array([0.5, 1.5, 0.0, 3.0])
    target = np.array([2.0, -1.0, 8.0, 0.5])
    diagonal = diagonal_ridge_deployment_risk(
        information, deployment, target, ridge
    )
    general = ridge_deployment_risk(
        np.diag(information), np.diag(deployment), target, ridge
    )
    assert np.isclose(diagonal, general)


@pytest.mark.parametrize("ridge", [0.0, 0.2, 3.0])
def test_coordinatewise_dominance_implies_no_larger_risk(ridge: float) -> None:
    baseline = np.array([0.0, 1.0, 2.0, 5.0])
    candidate = np.array([0.5, 1.0, 4.0, 3.0])
    deployment = np.array([1.0, 2.0, 0.5, 0.0])
    target = np.array([2.0, -1.0, 3.0, 10.0])
    assert coordinatewise_information_dominates(
        candidate, baseline, deployment, target
    )
    assert diagonal_ridge_deployment_risk(
        candidate, deployment, target, ridge
    ) <= diagonal_ridge_deployment_risk(
        baseline, deployment, target, ridge
    ) + 1e-12


def test_irrelevant_directions_do_not_affect_dominance_or_risk() -> None:
    candidate = np.array([2.0, 0.0, 0.0])
    baseline = np.array([1.0, 1000.0, 1000.0])
    deployment = np.array([1.0, 0.0, 3.0])
    target = np.array([1.0, 9.0, 0.0])
    assert coordinatewise_information_dominates(
        candidate, baseline, deployment, target
    )
    assert diagonal_ridge_deployment_risk(
        candidate, deployment, target, 1.0
    ) < diagonal_ridge_deployment_risk(
        baseline, deployment, target, 1.0
    )


def test_failure_information_comonotonicity_makes_discovery_set_optimal() -> None:
    budget = 3
    false_information = np.array(
        [[7.0, 6.0], [6.5, 5.5], [6.0, 5.0]]
    )
    valid_information = np.array(
        [[4.0, 3.0], [3.0, 4.0], [2.0, 2.0], [1.0, 3.5]]
    )
    candidate_information = np.vstack([false_information, valid_information])
    failure_set = tuple(range(budget))
    failure_spectrum = candidate_information[list(failure_set)].sum(axis=0)
    deployment = np.array([1.0, 2.0])
    target = np.array([1.5, -0.5])

    all_sets = list(combinations(range(len(candidate_information)), budget))
    discovery = [sum(index < budget for index in selection) for selection in all_sets]
    assert [selection for selection, value in zip(all_sets, discovery) if value == budget] == [
        failure_set
    ]
    risks = []
    for selection in all_sets:
        spectrum = candidate_information[list(selection)].sum(axis=0)
        assert coordinatewise_information_dominates(
            failure_spectrum, spectrum, deployment, target
        )
        risks.append(diagonal_ridge_deployment_risk(spectrum, deployment, target, 0.7))
    assert risks[all_sets.index(failure_set)] == min(risks)


@pytest.mark.parametrize("ridge", [0.0, 0.1, 1.0, 10.0])
def test_missing_direction_gap_is_exact(ridge: float) -> None:
    failure = np.array([4.0, 0.0, 2.0])
    representative = np.array([4.0, 3.0, 2.0])
    deployment = np.array([1.0, 2.5, 0.5])
    target = np.array([0.5, -2.0, 1.0])
    observed = diagonal_ridge_deployment_risk(
        failure, deployment, target, ridge
    ) - diagonal_ridge_deployment_risk(
        representative, deployment, target, ridge
    )
    expected = recovered_direction_gap(2.5, -2.0, 3.0, ridge)
    assert np.isclose(observed, expected)


@pytest.mark.parametrize("budget", [1, 4, 9])
@pytest.mark.parametrize("ridge", [0.0, 0.25, 2.0])
def test_n61_no_intercept_gap_is_a_corollary(budget: int, ridge: float) -> None:
    magnitude = 6.0
    failure = np.zeros(budget)
    representative = np.ones(budget)
    deployment = np.full(budget, 1.0 / budget)
    target = np.full(budget, magnitude)
    observed = diagonal_ridge_deployment_risk(
        failure, deployment, target, ridge
    ) - diagonal_ridge_deployment_risk(
        representative, deployment, target, ridge
    )
    expected = magnitude**2 * (1.0 + 2.0 * ridge) / (1.0 + ridge) ** 2
    assert np.isclose(observed, expected)


def test_zero_mass_and_zero_target_have_zero_gap() -> None:
    assert recovered_direction_gap(0.0, 9.0, 3.0, 1.0) == 0.0
    assert recovered_direction_gap(2.0, 0.0, 3.0, 1.0) == 0.0
    assert recovered_direction_gap(2.0, 9.0, 0.0, 1.0) == 0.0


@pytest.mark.parametrize(
    "arguments",
    [
        (np.array([-1.0]), np.array([1.0]), np.array([1.0]), 1.0),
        (np.array([1.0]), np.array([-1.0]), np.array([1.0]), 1.0),
        (np.array([1.0]), np.array([1.0]), np.array([1.0, 2.0]), 1.0),
        (np.array([1.0]), np.array([1.0]), np.array([1.0]), -1.0),
    ],
)
def test_diagonal_formula_rejects_invalid_inputs(arguments: tuple[np.ndarray, ...]) -> None:
    with pytest.raises(ValueError):
        diagonal_ridge_deployment_risk(*arguments)

