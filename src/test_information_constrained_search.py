from __future__ import annotations

import unittest

import numpy as np

from information_constrained_search import (
    aoptimal_order,
    candidate_information_risks,
    information_constrained_order,
    information_risk,
    updated_inverse,
)


class InformationConstrainedSearchTests(unittest.TestCase):
    def test_sherman_morrison_candidate_risk_matches_direct_update(self) -> None:
        inverse = np.eye(3) / 2.0
        covariance = np.asarray([[2.0, 0.2, 0.0], [0.2, 1.0, 0.1], [0.0, 0.1, 1.5]])
        candidates = np.asarray([[1.0, 0.0, 1.0], [0.0, 2.0, 1.0]])
        risks = candidate_information_risks(inverse, covariance, candidates)
        expected = np.asarray(
            [information_risk(updated_inverse(inverse, row), covariance) for row in candidates]
        )
        np.testing.assert_allclose(risks, expected)

    def test_aoptimal_order_is_a_permutation_with_decreasing_risk(self) -> None:
        development = np.asarray([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
        pool = np.asarray([[1.0, 0.0], [0.0, 1.0], [1.0, -1.0], [2.0, 1.0]])
        order, risks = aoptimal_order(development, pool, ridge=1.0)
        self.assertEqual(set(order), set(range(len(pool))))
        self.assertTrue(np.all(np.diff(risks) <= 1e-12))

    def test_first_icas_query_ignores_unqueried_pool_labels(self) -> None:
        dev_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
        dev_labels = np.asarray([0, 0, 1, 1])
        dev_information = np.asarray(
            [[-1.0, 1.0], [-0.5, 1.0], [0.5, 1.0], [1.0, 1.0]]
        )
        pool_search = np.asarray([[-1.5], [0.1], [1.5]])
        pool_information = np.asarray([[-0.8, 1.0], [0.0, 1.0], [0.8, 1.0]])
        common = dict(
            development_search_features=dev_search,
            development_failure_labels=dev_labels,
            development_information=dev_information,
            pool_search_features=pool_search,
            pool_information=pool_information,
            budget=1,
            certificate_factor=1.5,
            information_ridge=1.0,
            ens_neighbors=2,
        )
        first = information_constrained_order(
            pool_failure_labels=np.asarray([0, 0, 0]), **common
        )
        second = information_constrained_order(
            pool_failure_labels=np.asarray([1, 1, 1]), **common
        )
        self.assertEqual(first.order[0], second.order[0])


if __name__ == "__main__":
    unittest.main()
