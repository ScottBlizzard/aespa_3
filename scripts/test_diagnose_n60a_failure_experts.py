from __future__ import annotations

import numpy as np

from scripts.diagnose_n60a_failure_experts import (
    _metrics,
    choose_guard_expert,
    group_tail_score,
    leave_one_out_knn_probability,
    quota_top_indices,
)


def test_tail_score_is_symmetric_with_tied_average_ranks() -> None:
    values = np.asarray([-2.0, -1.0, 0.0, 1.0, 2.0, 5.0, 5.0])
    groups = np.asarray(["a", "a", "a", "a", "a", "b", "b"])
    scores = group_tail_score(values, groups)
    assert np.allclose(scores[:5], [1.0, 0.5, 0.0, 0.5, 1.0])
    assert np.allclose(scores[5:], [0.0, 0.0])


def test_leave_one_out_score_ignores_own_label() -> None:
    features = np.arange(12, dtype=float)[:, None]
    labels = np.asarray([0, 1] * 6)
    baseline = leave_one_out_knn_probability(features, labels, neighbors=3)
    for index in range(len(labels)):
        changed = labels.copy()
        changed[index] = 1 - changed[index]
        repeated = leave_one_out_knn_probability(features, changed, neighbors=3)
        assert baseline[index] == repeated[index]


def test_quota_top_indices_respects_exact_counts() -> None:
    scores = np.asarray([0.1, 0.9, 0.8, 0.2, 0.7, 0.6])
    groups = np.asarray(["a", "a", "a", "b", "b", "b"])
    selected = quota_top_indices(scores, groups, {"a": 2, "b": 1})
    assert selected == (1, 2, 4)


def test_guard_tie_defaults_to_context() -> None:
    assert choose_guard_expert(0.7, 0.7) == "context"
    assert choose_guard_expert(0.7, 0.7001) == "tail"


def test_single_class_metrics_mark_ranking_unidentifiable() -> None:
    positive_ap, positive_auc = _metrics(np.ones(5), np.arange(5))
    negative_ap, negative_auc = _metrics(np.zeros(5), np.arange(5))
    assert positive_ap == 1.0
    assert negative_ap == 0.0
    assert positive_auc is None
    assert negative_auc is None
