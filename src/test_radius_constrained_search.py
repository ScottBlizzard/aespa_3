from __future__ import annotations

import copy
import unittest

import numpy as np

from radius_constrained_search import (
    candidate_covering_risks,
    radius_constrained_order,
    radius_support_order,
    squared_distances,
    standardize_coverage,
)


class RadiusConstrainedSearchTests(unittest.TestCase):
    def test_candidate_risks_match_direct_radius_updates(self) -> None:
        development = np.asarray([[0.0], [1.0], [2.0]])
        pool = np.asarray([[-1.0], [0.5], [3.0]])
        distances = squared_distances(development, pool)
        nearest = distances[:, 1]
        risks = candidate_covering_risks(nearest, distances)
        expected = np.asarray(
            [np.minimum(nearest, distances[:, index]).max() for index in range(3)]
        )
        np.testing.assert_allclose(risks, expected)

    def test_radius_support_is_complete_and_nonincreasing(self) -> None:
        development = np.asarray([[0.0], [1.0], [2.0], [3.0]])
        pool = np.asarray([[-1.0], [0.5], [1.5], [4.0]])
        order, risks = radius_support_order(development, pool)
        self.assertEqual(set(order), set(range(len(pool))))
        self.assertTrue(np.all(np.diff(risks) <= 1e-12))

    def test_rcas_prefix_respects_radius_factor(self) -> None:
        dev_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
        dev_labels = np.asarray([0, 0, 1, 1])
        dev_coverage = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
        pool_search = np.asarray([[-1.5], [-0.2], [0.4], [1.2], [2.4]])
        pool_labels = np.asarray([0, 1, 0, 1, 1])
        pool_coverage = pool_search.copy()
        result = radius_constrained_order(
            dev_search,
            dev_labels,
            dev_coverage,
            pool_search,
            pool_labels,
            pool_coverage,
            budget=3,
            certificate_factor=1.5,
            ens_neighbors=2,
        )
        _order, support_risks = radius_support_order(dev_coverage, pool_coverage)
        for index, (risk, stream) in enumerate(
            zip(result.covering_risks, result.streams)
        ):
            if stream != "certificate_fallback":
                self.assertLessEqual(risk, 1.5 * support_risks[index] + 1e-12)

    def test_rcas_prefix_ignores_unqueried_pool_labels(self) -> None:
        dev_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
        dev_labels = np.asarray([0, 0, 1, 1])
        dev_coverage = np.column_stack([dev_search[:, 0], dev_search[:, 0] ** 2])
        pool_search = np.asarray([[-1.5], [-0.2], [0.4], [1.2], [2.4]])
        pool_coverage = np.column_stack([pool_search[:, 0], pool_search[:, 0] ** 2])
        labels = np.asarray([0, 1, 0, 1, 1])
        first = radius_constrained_order(
            dev_search,
            dev_labels,
            dev_coverage,
            pool_search,
            labels,
            pool_coverage,
            budget=3,
            ens_neighbors=2,
        )
        for prefix in (1, 2, 3):
            changed = copy.deepcopy(labels)
            for index in set(range(len(labels))).difference(first.order[:prefix]):
                changed[index] = 1 - changed[index]
            second = radius_constrained_order(
                dev_search,
                dev_labels,
                dev_coverage,
                pool_search,
                changed,
                pool_coverage,
                budget=prefix,
                ens_neighbors=2,
            )
            self.assertEqual(first.order[:prefix], second.order[:prefix])

    def test_standardization_uses_development_statistics(self) -> None:
        development = np.asarray([[0.0], [2.0]])
        pool = np.asarray([[4.0]])
        dev_z, pool_z = standardize_coverage(development, pool)
        np.testing.assert_allclose(dev_z[:, 0], [-1.0, 1.0])
        np.testing.assert_allclose(pool_z[:, 0], [3.0])


if __name__ == "__main__":
    unittest.main()
