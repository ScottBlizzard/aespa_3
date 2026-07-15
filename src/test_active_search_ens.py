from __future__ import annotations

import unittest

import numpy as np

from active_search_ens import (
    ens_candidate_scores,
    ens_order,
    knn_probability_state,
    largest_probability_sum,
)


class EfficientNonmyopicSearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.dev_x = np.asarray(
            [[-2.0, 0.0], [-1.5, 0.1], [-1.0, -0.1], [1.0, 0.0], [1.5, 0.1], [2.0, -0.1]]
        )
        self.dev_y = np.asarray([0, 0, 0, 1, 1, 1])
        self.pool_x = np.asarray(
            [[-0.8, 0.0], [0.8, 0.0], [1.2, 0.2], [-1.2, -0.2]], dtype=float
        )
        self.pool_y = np.asarray([0, 1, 1, 0])

    def test_largest_probability_sum(self) -> None:
        values = np.asarray([0.1, 0.9, 0.4, 0.6])
        self.assertAlmostEqual(largest_probability_sum(values, 2), 1.5)
        self.assertEqual(largest_probability_sum(values, 0), 0.0)

    def test_scores_are_finite_for_every_candidate(self) -> None:
        candidates, scores = ens_candidate_scores(
            self.dev_x,
            self.dev_y,
            self.pool_x,
            range(4),
            remaining_budget=3,
            neighbors=3,
        )
        np.testing.assert_array_equal(candidates, np.arange(4))
        self.assertTrue(np.all(np.isfinite(scores)))

    def test_order_is_a_permutation_with_nested_prefix_for_one_horizon(self) -> None:
        order = ens_order(
            self.dev_x, self.dev_y, self.pool_x, self.pool_y, budget=3, neighbors=3
        )
        self.assertEqual(set(order), set(range(4)))
        self.assertEqual(len(order), 4)
        self.assertEqual(order[:2], order[:3][:2])

    def test_candidate_screen_is_explicit_and_bounded(self) -> None:
        candidates, _ = ens_candidate_scores(
            self.dev_x,
            self.dev_y,
            self.pool_x,
            range(4),
            remaining_budget=2,
            candidate_limit=2,
            neighbors=3,
        )
        self.assertEqual(len(candidates), 2)

    def test_knn_conditioning_state_is_beta_smoothed(self) -> None:
        probability, positives, _, _, count = knn_probability_state(
            self.dev_x, self.dev_y, self.pool_x[:1], neighbors=3, prior=1.0
        )
        self.assertEqual(count, 3)
        self.assertEqual(probability[0], (positives[0] + 1.0) / 5.0)


if __name__ == "__main__":
    unittest.main()
