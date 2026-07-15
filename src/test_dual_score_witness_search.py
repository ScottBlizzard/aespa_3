from __future__ import annotations

import numpy as np

from dual_score_witness_search import (
    best_dominance_exchange,
    dual_score_witness_order,
    information_certificate,
)


def _toy_design():
    groups = np.asarray(["a", "a", "a", "b", "b", "b"])
    z = np.asarray([-1.5, -0.5, 1.5, -1.2, 0.2, 1.4])
    features = np.column_stack(
        [groups == "a", groups == "b", z]
    ).astype(np.float64)
    reference = features.copy()
    witness = (0, 2, 3, 5)
    baseline_det = float(np.linalg.det(features[list(witness)].T @ features[list(witness)]))
    from honest_affine_completion import max_ridge_leverage

    baseline_g = max_ridge_leverage(features[list(witness)], reference, 1.0)
    return groups, features, reference, witness, baseline_det, baseline_g


def test_dominated_candidate_cannot_replace_witness() -> None:
    groups, features, reference, witness, determinant, leverage = _toy_design()
    frozen = np.asarray([0.8, 0.1, 0.7, 0.8, 0.1, 0.7])
    current = frozen.copy()
    result = best_dominance_exchange(
        witness,
        [],
        frozen,
        current,
        features,
        reference,
        groups,
        baseline_determinant=determinant,
        baseline_max_ridge_leverage=leverage,
        minimum_d_efficiency=0.5,
        maximum_g_risk_ratio=2.0,
    )
    assert result.exchange is None
    assert result.dominance_pair_count == 0


def test_same_group_dominance_exchange_retains_certificate() -> None:
    groups, features, reference, witness, determinant, leverage = _toy_design()
    frozen = np.asarray([0.2, 0.9, 0.4, 0.8, 0.1, 0.7])
    current = np.asarray([0.3, 0.8, 0.4, 0.8, 0.1, 0.7])
    result = best_dominance_exchange(
        witness,
        [],
        frozen,
        current,
        features,
        reference,
        groups,
        baseline_determinant=determinant,
        baseline_max_ridge_leverage=leverage,
        minimum_d_efficiency=0.3,
        maximum_g_risk_ratio=3.0,
    )
    assert result.exchange is not None
    assert result.exchange.incoming == 1
    assert result.exchange.outgoing in {0, 2}
    assert result.exchange.certificate.passed
    assert groups[result.exchange.incoming] == groups[result.exchange.outgoing]
    replacement = tuple(
        sorted(
            (set(witness) - {result.exchange.outgoing})
            | {result.exchange.incoming}
        )
    )
    exact = information_certificate(
        features,
        reference,
        groups,
        replacement,
        baseline_determinant=determinant,
        baseline_max_ridge_leverage=leverage,
        minimum_d_efficiency=0.3,
        maximum_g_risk_ratio=3.0,
    )
    assert np.isclose(result.exchange.certificate.determinant, exact.determinant)
    assert np.isclose(result.exchange.certificate.d_efficiency, exact.d_efficiency)
    assert np.isclose(
        result.exchange.certificate.max_ridge_leverage,
        exact.max_ridge_leverage,
    )


def test_information_certificate_rejects_rank_loss() -> None:
    groups, features, reference, witness, determinant, leverage = _toy_design()
    certificate = information_certificate(
        features,
        reference,
        groups,
        [0, 1, 2],
        baseline_determinant=determinant,
        baseline_max_ridge_leverage=leverage,
        minimum_d_efficiency=0.8,
        maximum_g_risk_ratio=1.25,
    )
    assert not certificate.passed


def test_hidden_unqueried_labels_do_not_change_order() -> None:
    groups, features, reference, witness, _, _ = _toy_design()
    development_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
    development_labels = np.asarray([0, 0, 1, 1])
    pool_search = np.asarray([[-1.8], [-0.8], [1.8], [-1.4], [0.1], [1.5]])
    labels = np.asarray([0, 0, 1, 0, 1, 1])
    first = dual_score_witness_order(
        development_search,
        development_labels,
        pool_search,
        labels,
        features,
        reference,
        groups,
        witness,
        4,
        minimum_d_efficiency=0.3,
        maximum_g_risk_ratio=3.0,
        neighbors=3,
    )
    changed = labels.copy()
    unqueried = np.setdiff1d(np.arange(len(labels)), np.asarray(first.order))
    changed[unqueried] = 1 - changed[unqueried]
    second = dual_score_witness_order(
        development_search,
        development_labels,
        pool_search,
        changed,
        features,
        reference,
        groups,
        witness,
        4,
        minimum_d_efficiency=0.3,
        maximum_g_risk_ratio=3.0,
        neighbors=3,
    )
    assert first.order == second.order
    assert set(first.order) == set(first.final_witness)
    assert all(step.prefix_completion_verified for step in first.steps)
    assert first.final_certificate.passed


def test_declared_dominance_ablation_modes_are_valid() -> None:
    groups, features, reference, witness, _, _ = _toy_design()
    development_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
    development_labels = np.asarray([0, 0, 1, 1])
    pool_search = np.asarray([[-1.8], [-0.8], [1.8], [-1.4], [0.1], [1.5]])
    labels = np.asarray([0, 0, 1, 0, 1, 1])
    for mode in ("dual", "frozen", "current"):
        result = dual_score_witness_order(
            development_search,
            development_labels,
            pool_search,
            labels,
            features,
            reference,
            groups,
            witness,
            4,
            minimum_d_efficiency=0.3,
            maximum_g_risk_ratio=3.0,
            neighbors=3,
            dominance_mode=mode,
        )
        assert len(result.order) == 4
        assert result.final_certificate.passed
