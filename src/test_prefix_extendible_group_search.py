from __future__ import annotations

import importlib.util

import numpy as np
import pytest

from prefix_extendible_group_search import (
    CompletionResult,
    completion_preserving_ens_order,
    coverage_matrix,
    exact_group_kcenter,
    quota_bounds,
    solve_completion_bruteforce,
    solve_completion_cp_sat,
    validate_witness,
)


def test_completion_rejects_one_step_radius_trap() -> None:
    references = np.asarray([[0.0], [10.0], [20.0]])
    candidates = np.asarray([[0.0], [10.0], [11.0], [20.0]])
    matrix = coverage_matrix(references, candidates, radius=0.0)
    groups = np.asarray(["a", "a", "b", "b"], dtype=object)
    lower = {"a": 1, "b": 1}
    upper = {"a": 2, "b": 2}

    feasible = solve_completion_bruteforce(
        matrix, groups, 3, lower, upper, required_prefix=[0]
    )
    blocked = solve_completion_bruteforce(
        matrix, groups, 3, lower, upper, required_prefix=[2]
    )
    assert feasible.status == "OPTIMAL"
    assert feasible.witness == (0, 1, 3)
    assert blocked.status == "INFEASIBLE"


def test_exact_group_kcenter_matches_known_radius() -> None:
    features = np.asarray([[0.0], [1.0], [9.0], [10.0]])
    groups = np.asarray(["left", "left", "right", "right"], dtype=object)
    lower = {"left": 1, "right": 1}
    upper = {"left": 1, "right": 1}
    result = exact_group_kcenter(
        features,
        groups,
        2,
        lower,
        upper,
        backend="bruteforce",
    )
    assert result.status == "OPTIMAL"
    assert result.radius == pytest.approx(1.0)
    assert result.witness is not None
    assert validate_witness(
        result.witness,
        coverage_matrix(features, features, result.radius),
        groups,
        2,
        lower,
        upper,
    )


def _toy_trajectory(pool_labels: np.ndarray, timeout_nonwitness: bool = False):
    development_features = np.asarray(
        [[-2.0], [-1.0], [1.0], [2.0]], dtype=np.float64
    )
    development_labels = np.asarray([0, 0, 1, 1], dtype=int)
    pool_features = np.asarray(
        [[-3.0], [-0.5], [0.5], [3.0], [4.0], [5.0]], dtype=np.float64
    )
    groups = np.asarray(["a", "a", "a", "b", "b", "b"], dtype=object)
    lower, upper = quota_bounds(groups, 4)
    # Candidate 0 covers references 0/1, candidate 2 covers 2, candidate 3
    # covers 3/4, and candidate 5 covers 5.
    matrix = np.asarray(
        [
            [1, 0, 0, 0, 0, 0],
            [1, 1, 0, 0, 0, 0],
            [0, 0, 1, 0, 0, 0],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 0, 1],
        ],
        dtype=bool,
    )
    initial_witness = (0, 2, 3, 5)

    solver = None
    if timeout_nonwitness:
        witness_set = set(initial_witness)

        def solver(prefix):
            if set(prefix).issubset(witness_set):
                return CompletionResult(
                    "FEASIBLE", initial_witness, True, 0.0, backend="test"
                )
            return CompletionResult("UNKNOWN", None, False, 0.0, backend="test")

    trajectory = completion_preserving_ens_order(
        development_features,
        development_labels,
        pool_features,
        pool_labels,
        matrix,
        groups,
        4,
        lower,
        upper,
        initial_witness,
        neighbors=2,
        backend="bruteforce",
        completion_solver=solver,
    )
    return trajectory, matrix, groups, lower, upper


def test_every_accepted_prefix_has_verified_completion() -> None:
    trajectory, matrix, groups, lower, upper = _toy_trajectory(
        np.asarray([0, 1, 0, 1, 1, 0], dtype=int)
    )
    prefix: list[int] = []
    for step in trajectory.steps:
        prefix.append(step.candidate)
        assert set(prefix).issubset(step.witness)
        assert validate_witness(
            step.witness, matrix, groups, 4, lower, upper, prefix
        )
    assert set(trajectory.order) == set(trajectory.final_witness)


def test_unknown_nonwitness_candidates_cannot_break_completion() -> None:
    trajectory, matrix, groups, lower, upper = _toy_trajectory(
        np.asarray([1, 1, 1, 1, 1, 1], dtype=int),
        timeout_nonwitness=True,
    )
    assert set(trajectory.order) == {0, 2, 3, 5}
    assert validate_witness(
        trajectory.final_witness, matrix, groups, 4, lower, upper
    )


def test_unqueried_labels_do_not_change_first_query() -> None:
    labels = np.asarray([0, 1, 0, 1, 1, 0], dtype=int)
    first = _toy_trajectory(labels)[0].order[0]
    changed = 1 - labels
    changed[first] = labels[first]
    second = _toy_trajectory(changed)[0].order[0]
    assert first == second


def test_labels_never_queried_by_a_trajectory_do_not_change_it() -> None:
    labels = np.asarray([0, 1, 0, 1, 1, 0], dtype=int)
    first = _toy_trajectory(labels)[0]
    changed = labels.copy()
    unqueried = sorted(set(range(len(labels))) - set(first.order))
    changed[unqueried] = 1 - changed[unqueried]
    second = _toy_trajectory(changed)[0]
    assert second.order == first.order


def test_changing_a_future_queried_label_preserves_the_prior_prefix() -> None:
    labels = np.asarray([0, 1, 0, 1, 1, 0], dtype=int)
    first = _toy_trajectory(labels)[0]
    changed_position = 2
    changed = labels.copy()
    changed[first.order[changed_position]] = 1 - changed[first.order[changed_position]]
    second = _toy_trajectory(changed)[0]
    assert second.order[: changed_position + 1] == first.order[: changed_position + 1]


@pytest.mark.skipif(
    importlib.util.find_spec("ortools") is None, reason="ortools is not installed"
)
def test_cp_sat_matches_bruteforce() -> None:
    matrix = np.asarray(
        [
            [1, 1, 0, 0, 0, 0],
            [0, 1, 1, 0, 0, 0],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 1, 1],
        ],
        dtype=bool,
    )
    groups = np.asarray(["a", "a", "a", "b", "b", "b"], dtype=object)
    lower = {"a": 1, "b": 1}
    upper = {"a": 2, "b": 2}
    brute = solve_completion_bruteforce(matrix, groups, 3, lower, upper, [0])
    cp_sat = solve_completion_cp_sat(
        matrix, groups, 3, lower, upper, [0], time_limit=5.0
    )
    assert brute.status == "OPTIMAL"
    assert cp_sat.status in {"OPTIMAL", "FEASIBLE"}
    assert cp_sat.witness is not None
    assert validate_witness(
        cp_sat.witness, matrix, groups, 3, lower, upper, [0]
    )


@pytest.mark.skipif(
    importlib.util.find_spec("ortools") is None, reason="ortools is not installed"
)
def test_cp_sat_matches_bruteforce_on_random_instances() -> None:
    rng = np.random.default_rng(5301)
    for _ in range(80):
        candidate_count = int(rng.integers(6, 10))
        reference_count = int(rng.integers(2, 8))
        budget = int(rng.integers(2, min(5, candidate_count)))
        groups = np.asarray(
            ["a" if index < candidate_count // 2 else "b" for index in range(candidate_count)],
            dtype=object,
        )
        lower = {"a": 0, "b": 0}
        upper = {
            "a": min(budget, int(np.sum(groups == "a"))),
            "b": min(budget, int(np.sum(groups == "b"))),
        }
        matrix = rng.random((reference_count, candidate_count)) < 0.38
        prefix_size = int(rng.integers(0, min(3, budget + 1)))
        prefix = tuple(
            sorted(rng.choice(candidate_count, size=prefix_size, replace=False).tolist())
        )

        brute = solve_completion_bruteforce(
            matrix, groups, budget, lower, upper, prefix
        )
        cp_sat = solve_completion_cp_sat(
            matrix, groups, budget, lower, upper, prefix, time_limit=5.0
        )
        assert (brute.status == "OPTIMAL") == (
            cp_sat.status in {"OPTIMAL", "FEASIBLE"}
        )
        if cp_sat.witness is not None:
            assert validate_witness(
                cp_sat.witness,
                matrix,
                groups,
                budget,
                lower,
                upper,
                prefix,
            )


@pytest.mark.skipif(
    importlib.util.find_spec("ortools") is None, reason="ortools is not installed"
)
def test_cp_sat_kcenter_matches_bruteforce_on_random_instances() -> None:
    rng = np.random.default_rng(5302)
    for _ in range(30):
        candidate_count = int(rng.integers(5, 9))
        features = rng.normal(size=(candidate_count, 3))
        groups = np.asarray(
            ["a" if index < candidate_count // 2 else "b" for index in range(candidate_count)],
            dtype=object,
        )
        budget = min(3, candidate_count - 1)
        lower = {"a": 1, "b": 1}
        upper = {"a": budget - 1, "b": budget - 1}
        brute = exact_group_kcenter(
            features, groups, budget, lower, upper, backend="bruteforce"
        )
        cp_sat = exact_group_kcenter(
            features,
            groups,
            budget,
            lower,
            upper,
            backend="cp_sat",
            time_limit=5.0,
        )
        assert brute.status == "OPTIMAL"
        assert cp_sat.status == "OPTIMAL"
        assert cp_sat.radius == pytest.approx(brute.radius, abs=1e-12)
        assert cp_sat.witness is not None
        assert validate_witness(
            cp_sat.witness,
            coverage_matrix(features, features, cp_sat.radius),
            groups,
            budget,
            lower,
            upper,
        )


@pytest.mark.skipif(
    importlib.util.find_spec("ortools") is None, reason="ortools is not installed"
)
def test_cp_sat_witness_is_repeatable() -> None:
    matrix = np.asarray(
        [
            [1, 1, 0, 0, 0, 0],
            [0, 1, 1, 0, 0, 0],
            [0, 0, 0, 1, 1, 0],
            [0, 0, 0, 0, 1, 1],
        ],
        dtype=bool,
    )
    groups = np.asarray(["a", "a", "a", "b", "b", "b"], dtype=object)
    lower = {"a": 1, "b": 1}
    upper = {"a": 2, "b": 2}
    witnesses = {
        solve_completion_cp_sat(
            matrix, groups, 3, lower, upper, time_limit=5.0
        ).witness
        for _ in range(5)
    }
    assert len(witnesses) == 1
