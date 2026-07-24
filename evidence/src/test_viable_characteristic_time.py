from __future__ import annotations

import math
import unittest

from viable_characteristic_time import (
    allocation_from_counts,
    binary_symmetric_chernoff,
    binary_symmetric_kl,
    exact_fixed_budget_performance,
    finite_certified_allocation,
    viable_information_rate,
)


class ViableCharacteristicTimeTests(unittest.TestCase):
    def test_high_channel_has_more_ordinary_information(self) -> None:
        self.assertGreater(binary_symmetric_kl(0.05), binary_symmetric_kl(0.20))
        self.assertGreater(
            binary_symmetric_chernoff(0.05),
            binary_symmetric_chernoff(0.20),
        )

    def test_viable_rate_is_positive_and_strictly_smaller(self) -> None:
        result = viable_information_rate(0.05, 0.20, 0.10, metric="kl")
        self.assertAlmostEqual(result.high_fraction, 0.0)
        self.assertAlmostEqual(result.low_fraction, math.sqrt(0.10) / 0.40)
        self.assertGreater(result.completion_fraction, 0.0)
        self.assertGreater(result.information_rate, 0.0)
        self.assertLess(result.information_rate, result.ordinary_information_rate)
        self.assertGreater(result.characteristic_time_inflation, 1.0)
        self.assertLessEqual(result.population_reader_risk, 0.10 + 1e-12)

    def test_finite_certificate_respects_locked_risk(self) -> None:
        result = finite_certified_allocation(
            160,
            0.05,
            0.20,
            0.10,
            reader_failure_probability=0.05,
        )
        self.assertLessEqual(result.certified_reader_risk, 0.10 + 1e-12)
        self.assertGreater(result.high_queries + result.low_queries, 0)
        self.assertGreater(result.completions, 0)

    def test_exact_enumeration_is_symmetric_probability(self) -> None:
        allocation = allocation_from_counts(20, 0, 10, 0.05, 0.20)
        result = exact_fixed_budget_performance(
            allocation, 0.05, 0.20, 0.10
        )
        self.assertGreaterEqual(result.identification_success, 0.5)
        self.assertLessEqual(
            result.joint_identification_and_reader_success,
            result.identification_success,
        )
        self.assertGreaterEqual(result.reader_success_given_correct_identification, 0.0)
        self.assertLessEqual(result.reader_success_given_correct_identification, 1.0)

    def test_high_only_identifies_but_breaks_reader(self) -> None:
        allocation = allocation_from_counts(40, 40, 0, 0.05, 0.20)
        result = exact_fixed_budget_performance(
            allocation, 0.05, 0.20, 0.10
        )
        self.assertGreater(result.identification_success, 0.999)
        self.assertLess(result.joint_identification_and_reader_success, 0.01)


if __name__ == "__main__":
    unittest.main()
