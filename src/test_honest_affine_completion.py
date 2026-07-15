from __future__ import annotations

import itertools

import numpy as np

from honest_affine_completion import (
    _tail_optimal_indices,
    choose_precision_relative_anchor,
    exact_shared_affine_d_design,
    fit_affine_feature_map,
    fit_affine_ridge,
    honest_anchor_ens_order,
    predict_affine_ridge,
    quota_completion_exists,
    shared_affine_determinant,
)
from prefix_extendible_group_search import quota_bounds


def test_tail_design_matches_brute_force() -> None:
    rng = np.random.default_rng(57)
    for count in range(1, 6):
        values = np.sort(rng.normal(size=7))
        chosen, observed = _tail_optimal_indices(values, range(len(values)), count)
        brute = max(
            float(np.sum((values[list(indices)] - values[list(indices)].mean()) ** 2))
            for indices in itertools.combinations(range(len(values)), count)
        )
        assert len(chosen) == count
        assert np.isclose(observed, brute)


def test_determinant_decomposition_matches_gram() -> None:
    prediction = np.array([-3.0, -1.0, 1.0, 4.0, -2.0, 0.0, 2.0, 5.0])
    groups = np.array(["a"] * 4 + ["b"] * 4)
    feature_map = fit_affine_feature_map(prediction, groups)
    features = feature_map.transform(prediction, groups)
    selected = (0, 2, 3, 4, 6, 7)
    formula, _ = shared_affine_determinant(features, groups, selected)
    direct = float(np.linalg.det(features[list(selected)].T @ features[list(selected)]))
    assert np.isclose(formula, direct)


def test_exact_design_matches_small_brute_force() -> None:
    prediction = np.array([-2.0, -0.2, 1.4, -1.5, 0.1, 2.0])
    groups = np.array(["a"] * 3 + ["b"] * 3)
    feature_map = fit_affine_feature_map(prediction, groups)
    lower = {"a": 1, "b": 1}
    upper = {"a": 3, "b": 3}
    design = exact_shared_affine_d_design(
        prediction,
        groups,
        4,
        lower,
        upper,
        feature_map,
        prediction,
        groups,
    )
    features = feature_map.transform(prediction, groups)
    brute: list[tuple[float, tuple[int, ...]]] = []
    for indices in itertools.combinations(range(len(prediction)), 4):
        counts = {group: int(np.sum(groups[list(indices)] == group)) for group in lower}
        if all(lower[group] <= counts[group] <= upper[group] for group in lower):
            determinant = float(
                np.linalg.det(features[list(indices)].T @ features[list(indices)])
            )
            brute.append((determinant, indices))
    best_value = max(value for value, _ in brute)
    assert np.isclose(design.determinant, best_value)


def _search_fixture() -> tuple[np.ndarray, ...]:
    rng = np.random.default_rng(8)
    development = rng.normal(size=(40, 3))
    development_labels = np.array([0, 1] * 20)
    pool = rng.normal(size=(24, 3))
    pool_labels = (pool[:, 0] + 0.3 * pool[:, 1] > 0).astype(int)
    groups = np.repeat(np.array(["a", "b", "c", "d"]), 6)
    prediction = np.linspace(-3.0, 3.0, len(pool)) + 0.1 * rng.normal(size=len(pool))
    return development, development_labels, pool, pool_labels, groups, prediction


def test_anchor_and_selection_ignore_unqueried_labels() -> None:
    development, development_y, pool, pool_y, groups, prediction = _search_fixture()
    plan = choose_precision_relative_anchor(
        prediction,
        groups,
        prediction,
        groups,
        budget=12,
        efficiency=0.5,
    )
    first = honest_anchor_ens_order(
        development,
        development_y,
        pool,
        pool_y,
        groups,
        plan.anchor.indices,
        budget=12,
        neighbors=8,
    )
    changed = pool_y.copy()
    unqueried = np.setdiff1d(np.arange(len(pool_y)), np.asarray(first.order))
    changed[unqueried] = 1 - changed[unqueried]
    repeated = honest_anchor_ens_order(
        development,
        development_y,
        pool,
        changed,
        groups,
        plan.anchor.indices,
        budget=12,
        neighbors=8,
    )
    assert repeated.order == first.order
    assert all(first.prefix_completion_verified)


def test_every_anchor_prefix_has_quota_completion() -> None:
    _, _, _, _, groups, prediction = _search_fixture()
    plan = choose_precision_relative_anchor(
        prediction,
        groups,
        prediction,
        groups,
        budget=12,
        efficiency=0.5,
    )
    lower, upper = quota_bounds(groups, 12)
    selected = list(plan.anchor.indices)
    remaining = [index for index in range(len(groups)) if index not in selected]
    assert quota_completion_exists(selected, remaining, groups, 12, lower, upper)


def test_correction_uses_only_declared_indices() -> None:
    _, _, _, _, groups, prediction = _search_fixture()
    feature_map = fit_affine_feature_map(prediction, groups)
    truth = 0.7 * prediction + np.repeat([1.0, -1.0, 0.5, -0.5], 6)
    selected = np.array([0, 5, 6, 11, 12, 17, 18, 23])
    model = fit_affine_ridge(feature_map, prediction, groups, truth, selected)
    before = predict_affine_ridge(model, feature_map, prediction, groups)
    changed = truth.copy()
    changed[np.setdiff1d(np.arange(len(truth)), selected)] += 1000.0
    repeated = fit_affine_ridge(feature_map, prediction, groups, changed, selected)
    after = predict_affine_ridge(repeated, feature_map, prediction, groups)
    assert np.allclose(before, after)
