from __future__ import annotations

import numpy as np

from scripts.diagnose_n59a_estimation_selection import (
    fit_linear_reader,
    selection_swap_record,
)


def test_w_telemetry_does_not_depend_on_outcomes() -> None:
    features = np.asarray(
        [
            [1.0, 0.0, -1.0],
            [0.0, 1.0, 0.5],
            [1.0, 0.0, 1.0],
            [0.0, 1.0, -0.5],
        ]
    )
    first = fit_linear_reader(
        features,
        np.asarray([0.0, 1.0, 2.0, 3.0]),
        base="ridge",
        decorrelate=True,
    )
    second = fit_linear_reader(
        features,
        np.asarray([30.0, -4.0, 7.0, 11.0]),
        base="ridge",
        decorrelate=True,
    )
    assert first.residual_operator_fro == second.residual_operator_fro
    assert first.trace_wwt == second.trace_wwt
    assert not np.allclose(first.coefficient, second.coefficient)


def test_w_fit_is_finite_for_full_rank_design() -> None:
    features = np.asarray(
        [
            [1.0, 0.0, -1.0],
            [0.0, 1.0, -0.2],
            [1.0, 0.0, 0.8],
            [0.0, 1.0, 1.2],
        ]
    )
    fit = fit_linear_reader(
        features,
        np.asarray([1.0, -1.0, 2.0, 0.5]),
        base="ols",
        decorrelate=True,
    )
    assert fit.rank == 3
    assert np.all(np.isfinite(fit.coefficient))
    assert 0.0 <= fit.residual_operator_fro < np.sqrt(3.0)
    assert fit.trace_wwt > 0.0


def test_swap_decomposition_preserves_discovery_difference() -> None:
    record = selection_swap_record(
        candidate=[0, 1, 2],
        static=[1, 2, 3],
        labels=np.asarray([1, 0, 1, 0]),
        predicted_effect=np.asarray([4.0, 1.0, -2.0, 0.5]),
        groups=np.asarray(["a", "a", "b", "b"]),
        leverage=np.asarray([0.8, 0.2, 0.4, 0.1]),
    )
    assert record["overlap_count"] == 2
    assert record["candidate_only_count"] == record["static_only_count"] == 1
    assert record["candidate_minus_static_discoveries"] == 1
    assert record["candidate_minus_static_failure_rate"] == 1.0
