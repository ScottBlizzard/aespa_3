from __future__ import annotations

import numpy as np

from reuse_price_frontier import (
    finite_condition_class_from_predictions,
    minimize_condition_number,
    solve_subset_milp,
    uniform_score_regret_bound,
    validate_selection,
)


def _toy_class():
    candidate = np.asarray(
        [
            [0.0, 0.0, 0.0, 0.0],
            [10.0, 10.0, 1.0, 1.0],
        ]
    )
    return finite_condition_class_from_predictions(candidate, candidate, base=0.05)


def test_condition_class_normalizes_function_differences() -> None:
    condition_class = _toy_class()
    assert condition_class.hypothesis_count == 2
    assert condition_class.difference_count == 1
    assert np.isclose(condition_class.candidate_squared.mean(), 1.0)
    assert condition_class.condition_number((0, 1)) < condition_class.condition_number(
        (2, 3)
    )


def test_condition_optimum_selects_informative_candidates() -> None:
    condition_class = _toy_class()
    groups = np.asarray(["g"] * 4)
    optimum = minimize_condition_number(
        condition_class, 2, groups, {"g": 0}, {"g": 4}
    )
    assert optimum.selection.indices == (0, 1)
    assert optimum.lower_bound <= optimum.selection.condition_number
    assert optimum.selection.condition_number <= optimum.upper_bound + 1e-8


def test_support_constraint_exposes_a_reuse_price() -> None:
    condition_class = _toy_class()
    groups = np.asarray(["g"] * 4)
    lower = {"g": 0}
    upper = {"g": 4}
    failures = np.asarray([0.0, 0.0, 1.0, 1.0])
    unconstrained = solve_subset_milp(failures, 2, groups, lower, upper)
    supported = solve_subset_milp(
        failures,
        2,
        groups,
        lower,
        upper,
        condition_class=condition_class,
        max_condition=1.1,
    )
    assert unconstrained is not None and supported is not None
    assert unconstrained.indices == (2, 3)
    assert supported.indices == (0, 1)
    assert unconstrained.objective - supported.objective == 2.0
    validate_selection(
        supported.indices,
        2,
        groups,
        lower,
        upper,
        condition_class=condition_class,
        max_condition=1.1,
    )


def test_group_quotas_are_respected() -> None:
    objective = np.asarray([4.0, 3.0, 2.0, 1.0])
    groups = np.asarray(["a", "a", "b", "b"])
    selected = solve_subset_milp(
        objective, 2, groups, {"a": 1, "b": 1}, {"a": 1, "b": 1}
    )
    assert selected is not None
    assert selected.indices == (0, 2)


def test_uniform_score_regret_bound() -> None:
    assert uniform_score_regret_bound(20, 0.1) == 4.0
