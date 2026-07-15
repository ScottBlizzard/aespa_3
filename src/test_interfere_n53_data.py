from __future__ import annotations

import importlib.util

import numpy as np
import pytest

from correction_readouts import RidgeProbe
from evaluate_interfere_active_audit import (
    _group_diagnostics,
    _stratified_random_order,
    _terminal_radius,
)
from interfere_n53_data import (
    RESCOMP_GRID,
    _generate,
    candidate_arrays,
    factual_cv_rmse,
    false_claim,
    select_reader_choice,
)
from prefix_extendible_group_search import quota_bounds


def test_false_claim_rule_covers_threshold_sign_and_large_error() -> None:
    assert false_claim(0.05, 0.30)
    assert false_claim(0.30, -0.30)
    assert false_claim(1.00, 0.10)
    assert not false_claim(0.30, 0.28)
    assert not false_claim(0.05, 0.10)


@pytest.mark.parametrize("budget", [5, 10, 20, 40])
def test_stratified_random_order_satisfies_frozen_quotas(budget: int) -> None:
    groups = np.repeat(np.arange(4), 25)
    lower, upper = quota_bounds(groups, budget)
    order = _stratified_random_order(groups, budget, random_seed=5300 + budget)
    counts, violations = _group_diagnostics(groups, order, lower, upper)
    assert len(order) == budget
    assert len(set(order)) == budget
    assert violations == 0
    assert sum(counts.values()) == budget


def test_terminal_radius_matches_known_cover() -> None:
    features = np.asarray([[0.0], [1.0], [9.0], [10.0]])
    assert _terminal_radius(features, [0, 3]) == pytest.approx(1.0)


def test_ridge_probe_supports_multioutput_residuals() -> None:
    x = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
    y = np.column_stack([2.0 * x[:, 0] + 1.0, -x[:, 0] + 0.5])
    prediction = RidgeProbe(ridge=0.0).fit(x, y).predict(x)
    assert prediction.shape == y.shape
    assert np.allclose(prediction, y, atol=1e-8)


def test_n53_generation_rejects_reserved_burn_before_instantiation() -> None:
    class MustNotInstantiate:
        def __init__(self):
            raise AssertionError("the reserve guard ran too late")

    with pytest.raises(RuntimeError, match="N54 reserve"):
        _generate(MustNotInstantiate, 6000)


@pytest.mark.skipif(
    importlib.util.find_spec("interfere") is None,
    reason="Interfere is installed only in the locked server environment",
)
def test_real_interfere_candidate_end_to_end() -> None:
    from interfere_experiments import data_generators

    _generator, first_data = _generate(data_generators.Lorenz1, 100)
    assert np.isfinite(
        factual_cv_rmse(first_data, "rescomp", 0, RESCOMP_GRID[0])
    )
    choice = select_reader_choice(data_generators.Lorenz1, "rescomp", 0)
    assert dict(choice.parameters) in RESCOMP_GRID
    row = candidate_arrays(
        data_generators.Lorenz1,
        group_index=0,
        split="development",
        anchor_index=0,
        burn_in=100,
        reader_choice=choice,
    )
    assert row.search_features.shape == (12,)
    assert row.coverage_features.shape == (20,)
    assert row.z_pred.shape == (40,)
    assert row.residual.shape == (40,)
    assert row.false_claim in {0, 1}
    assert np.isfinite(row.coverage_features).all()
