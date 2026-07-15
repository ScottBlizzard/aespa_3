from __future__ import annotations

import numpy as np

from scripts.diagnose_n60d_reuse_price import (
    _feature_matrix,
    _unit_weighted_rows,
    pairwise_condition_mae_concordance,
)


def test_feature_matrix_uses_fixed_group_levels() -> None:
    coverage = np.asarray([[1.0, 2.0], [3.0, 4.0]])
    result = _feature_matrix(
        coverage,
        np.asarray([2.0, 4.0]),
        np.asarray(["b", "a"]),
        ("a", "b"),
        3.0,
        1.0,
    )
    assert result.shape == (2, 5)
    assert np.allclose(result[:, 2], [-1.0, 1.0])
    assert np.allclose(result[:, 3:], [[0.0, 1.0], [1.0, 0.0]])


def test_pairwise_concordance_skips_ties() -> None:
    rows = [
        {"f_condition": 1.0, "mean_absolute_effect_error": 1.0},
        {"f_condition": 2.0, "mean_absolute_effect_error": 2.0},
        {"f_condition": 3.0, "mean_absolute_effect_error": 1.5},
        {"f_condition": 3.0, "mean_absolute_effect_error": 4.0},
    ]
    concordant, comparable = pairwise_condition_mae_concordance(rows)
    assert comparable == 5
    assert concordant == 4


def test_unit_weighting_collapses_nested_seeds_first() -> None:
    rows = [
        {"reader": "r", "budget": 20, "outer_unit": 0, "value": 1.0},
        {"reader": "r", "budget": 20, "outer_unit": 0, "value": 3.0},
        {"reader": "r", "budget": 20, "outer_unit": 1, "value": 10.0},
    ]
    summary = _unit_weighted_rows(rows, ("reader", "budget"), ("value",))
    assert len(summary) == 1
    assert summary[0]["value"] == 6.0
    assert summary[0]["outer_units"] == 2
