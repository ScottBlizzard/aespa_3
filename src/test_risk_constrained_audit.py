from __future__ import annotations

import unittest

import numpy as np

from risk_constrained_audit import (
    false_claim_rate,
    inverse_distance_knn_mean,
    risk_constrained_order,
    select_risk_constrained_candidate,
    worst_group_outcome_risk,
)


class RiskConstrainedAuditTests(unittest.TestCase):
    def test_constraint_selects_best_search_value_inside_risk_set(self) -> None:
        chosen, feasible, risk = select_risk_constrained_candidate(
            np.asarray([4, 7, 9]),
            np.asarray([0.2, 0.9, 0.7]),
            np.asarray([0.10, 0.30, 0.14]),
            risk_slack=0.05,
        )
        self.assertEqual(chosen, 9)
        self.assertEqual(feasible, 2)
        self.assertAlmostEqual(risk, 0.14)

    def test_false_claim_rate_matches_metric_definition(self) -> None:
        true = np.asarray([0.0, 1.0, -1.0, 1.0])
        predicted = np.asarray([0.4, 0.9, 0.8, 0.0])
        self.assertAlmostEqual(false_claim_rate(true, predicted), 0.75)

    def test_worst_group_risk_rejects_constant_zero_repair(self) -> None:
        true = np.asarray([[0.0, 0.0], [0.0, 0.0], [1.0, 1.0], [-1.0, -1.0]])
        predicted = np.zeros_like(true)
        self.assertAlmostEqual(worst_group_outcome_risk(true, predicted), 1.0)

    def test_knn_fantasy_supports_trajectory_targets(self) -> None:
        prediction = inverse_distance_knn_mean(
            np.asarray([[0.0], [2.0]]),
            np.asarray([[0.0, 0.0], [2.0, 4.0]]),
            np.asarray([[1.0]]),
            neighbors=2,
        )
        np.testing.assert_allclose(prediction, np.asarray([[1.0, 2.0]]))

    def test_first_query_does_not_read_unqueried_pool_outcomes(self) -> None:
        dev_search = np.asarray(
            [[-2.0], [-1.0], [1.0], [2.0]], dtype=np.float64
        )
        dev_repair = np.column_stack([dev_search[:, 0], dev_search[:, 0] ** 2])
        dev_labels = np.asarray([0, 0, 1, 1])
        dev_effects = np.asarray([0.0, 0.1, 0.8, 1.0])
        pool_search = np.asarray([[-1.5], [0.2], [1.5]])
        pool_repair = np.column_stack([pool_search[:, 0], pool_search[:, 0] ** 2])

        common = dict(
            development_search_features=dev_search,
            development_repair_features=dev_repair,
            development_failure_labels=dev_labels,
            development_effects=dev_effects,
            development_fit_indices=[0, 2],
            development_risk_indices=[1, 3],
            pool_search_features=pool_search,
            pool_repair_features=pool_repair,
            budget=1,
            risk_slack=0.10,
            ens_neighbors=2,
            effect_neighbors=2,
        )
        first = risk_constrained_order(
            pool_failure_labels=np.asarray([0, 0, 0]),
            pool_effects=np.asarray([-50.0, 30.0, 10.0]),
            **common,
        )
        second = risk_constrained_order(
            pool_failure_labels=np.asarray([1, 1, 1]),
            pool_effects=np.asarray([500.0, -300.0, -100.0]),
            **common,
        )
        self.assertEqual(first.order[0], second.order[0])


if __name__ == "__main__":
    unittest.main()
