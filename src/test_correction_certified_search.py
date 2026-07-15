from __future__ import annotations

import numpy as np

from correction_certified_search import (
    build_partition_support,
    fit_effect_partition,
    partition_median_predict,
)


def _toy_data() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    development = np.asarray(
        [[-3.0], [-2.0], [-1.0], [1.0], [2.0], [3.0]], dtype=float
    )
    effects = np.asarray([-3.0, -2.0, -1.0, 1.0, 2.0, 3.0])
    pool = np.asarray([[-2.5], [-0.5], [0.5], [2.5]], dtype=float)
    return development, effects, pool


def test_partition_support_has_no_empty_candidate_rows() -> None:
    development, effects, pool = _toy_data()
    partition = fit_effect_partition(
        development,
        effects,
        estimators=4,
        max_depth=2,
        min_samples_leaf=1,
    )
    support = build_partition_support(partition, pool, development)
    assert support.coverage.shape[1] == len(pool)
    assert np.all(support.coverage.any(axis=1))
    assert support.reference_rows.shape == (len(development), 4)


def test_partition_prediction_uses_only_selected_effect_values() -> None:
    development, effects, pool = _toy_data()
    partition = fit_effect_partition(
        development,
        effects,
        estimators=2,
        max_depth=1,
        min_samples_leaf=1,
    )
    support = build_partition_support(partition, pool, pool)
    pool_effects = np.asarray([-4.0, -1.0, 1.0, 4.0])
    prediction, unsupported = partition_median_predict(
        support, [0, 1, 2, 3], pool_effects
    )
    changed = pool_effects.copy()
    changed[3] = 400.0
    repeated, _ = partition_median_predict(support, [0, 1, 2], changed)
    baseline, _ = partition_median_predict(support, [0, 1, 2], pool_effects)
    assert unsupported == 0
    assert np.all(np.isfinite(prediction))
    assert np.array_equal(repeated, baseline)
