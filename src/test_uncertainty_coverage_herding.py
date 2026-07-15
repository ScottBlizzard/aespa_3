from __future__ import annotations

import unittest

import numpy as np

from uncertainty_coverage_herding import (
    adaptive_uncertainty_coverage_order,
    select_temperature,
    tempered_probability,
    uncertainty_coverage_order,
)


class UncertaintyCoverageHerdingTests(unittest.TestCase):
    def test_temperature_one_is_identity(self) -> None:
        probability = np.asarray([0.1, 0.5, 0.9])
        np.testing.assert_allclose(
            tempered_probability(probability, 1.0), probability, atol=1e-6
        )

    def test_temperature_selection_prefers_calibrated_choice(self) -> None:
        probability = np.asarray([0.01, 0.99, 0.01, 0.99])
        labels = np.asarray([0, 1, 0, 1])
        choice = select_temperature(probability, labels, (0.5, 1.0, 4.0))
        self.assertEqual(choice, 0.5)

    def test_order_is_complete_and_uses_no_pool_labels(self) -> None:
        dev_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
        dev_labels = np.asarray([0, 0, 1, 1])
        dev_coverage = np.column_stack([dev_search[:, 0], dev_search[:, 0] ** 2])
        pool_search = np.asarray([[-1.5], [-0.2], [0.4], [1.2], [2.4]])
        pool_coverage = np.column_stack([pool_search[:, 0], pool_search[:, 0] ** 2])
        result = uncertainty_coverage_order(
            dev_search,
            dev_labels,
            dev_coverage,
            pool_search,
            pool_coverage,
            mode="failure_mass",
            neighbors=2,
        )
        self.assertEqual(set(result.order), set(range(len(pool_search))))
        self.assertEqual(len(result.marginal_gains), len(pool_search))

    def test_initial_labeled_coverage_is_not_queried_again(self) -> None:
        dev_search = np.asarray([[-1.0], [1.0]])
        dev_labels = np.asarray([0, 1])
        dev_coverage = np.asarray([[0.0], [0.1]])
        pool_search = np.asarray([[-1.0], [1.0]])
        pool_coverage = np.asarray([[0.0], [3.0]])
        result = uncertainty_coverage_order(
            dev_search,
            dev_labels,
            dev_coverage,
            pool_search,
            pool_coverage,
            mode="uncertainty",
            neighbors=1,
            temperatures=(16.0,),
        )
        self.assertEqual(result.order[0], 1)

    def test_adaptive_prefix_ignores_unqueried_labels(self) -> None:
        dev_search = np.asarray([[-2.0], [-1.0], [1.0], [2.0]])
        dev_labels = np.asarray([0, 0, 1, 1])
        dev_coverage = np.column_stack([dev_search[:, 0], dev_search[:, 0] ** 2])
        pool_search = np.asarray([[-1.5], [-0.2], [0.4], [1.2], [2.4]])
        pool_coverage = np.column_stack([pool_search[:, 0], pool_search[:, 0] ** 2])
        labels = np.asarray([0, 1, 0, 1, 1])
        first = adaptive_uncertainty_coverage_order(
            dev_search,
            dev_labels,
            dev_coverage,
            pool_search,
            labels,
            pool_coverage,
            budget=3,
            mode="failure_mass",
            neighbors=2,
        )
        for prefix in (1, 2, 3):
            changed = labels.copy()
            unqueried = set(range(len(labels))).difference(first.order[:prefix])
            for index in unqueried:
                changed[index] = 1 - changed[index]
            second = adaptive_uncertainty_coverage_order(
                dev_search,
                dev_labels,
                dev_coverage,
                pool_search,
                changed,
                pool_coverage,
                budget=prefix,
                mode="failure_mass",
                neighbors=2,
            )
            self.assertEqual(first.order[:prefix], second.order)


if __name__ == "__main__":
    unittest.main()
