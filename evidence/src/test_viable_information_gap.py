from __future__ import annotations

import math
import unittest

from viable_information_gap import (
    binary_symmetric_kl,
    feasible_channel_gap,
    noisy_viability_gap,
    zero_label_diagnostic_risk,
    zero_label_forced_budget,
)


class ViableInformationGapTests(unittest.TestCase):
    def test_binary_kl_is_finite_positive_and_symmetric(self) -> None:
        for error in (0.2, 0.1, 0.05, 0.01):
            value = binary_symmetric_kl(error)
            direct = (1.0 - error) * math.log((1.0 - error) / error)
            direct += error * math.log(error / (1.0 - error))
            self.assertAlmostEqual(value, direct)
            self.assertGreater(value, 0.0)
            self.assertTrue(math.isfinite(value))

    def test_budget_two_has_positive_unconstrained_but_zero_viable_information(self) -> None:
        result = noisy_viability_gap(
            identification_error=0.05,
            risk_threshold=0.2,
        )
        self.assertGreater(result.unconstrained_one_query_kl, 0.0)
        self.assertEqual(result.viable_information_at_budget_two, 0.0)
        self.assertAlmostEqual(result.split_success_at_budget_two, 0.95)
        self.assertEqual(result.forced_success_at_budget_two, 0.0)

    def test_third_query_restores_forced_completion(self) -> None:
        result = noisy_viability_gap(
            identification_error=0.05,
            risk_threshold=0.2,
        )
        self.assertEqual(result.forced_min_budget, 3)
        self.assertEqual(result.additive_budget_tax, 1)
        self.assertAlmostEqual(result.forced_success_at_budget_three, 0.95)

    def test_forced_budget_matches_inverse_risk_law(self) -> None:
        for threshold, expected in ((0.2, 3), (0.1, 4), (0.04, 5), (0.01, 10)):
            self.assertEqual(zero_label_forced_budget(threshold), expected)
            self.assertLessEqual(
                zero_label_diagnostic_risk(expected), threshold + 1e-12
            )
            self.assertGreater(
                zero_label_diagnostic_risk(expected - 1), threshold - 1e-12
            )

    def test_feasible_instance_has_strict_positive_information_gap(self) -> None:
        result = feasible_channel_gap(
            high_information_error=0.05,
            low_information_error=0.2,
            risk_threshold=0.5,
        )
        self.assertGreater(
            result.unconstrained_information, result.viable_information
        )
        self.assertGreater(result.viable_information, 0.0)
        self.assertAlmostEqual(result.low_channel_success_at_budget_two, 0.8)
        self.assertLess(
            result.high_channel_success_at_budget_two,
            result.target_confidence,
        )
        self.assertGreaterEqual(
            result.high_channel_success_at_budget_three,
            result.target_confidence,
        )

    def test_information_gap_grows_with_more_toxic_channel_information(self) -> None:
        moderate = feasible_channel_gap(0.1, 0.2, 0.5)
        strong = feasible_channel_gap(0.01, 0.2, 0.5)
        self.assertGreater(strong.information_ratio, moderate.information_ratio)

    def test_invalid_parameters_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            binary_symmetric_kl(0.0)
        with self.assertRaises(ValueError):
            noisy_viability_gap(0.1, 0.25)
        with self.assertRaises(ValueError):
            feasible_channel_gap(0.2, 0.1, 0.5)


if __name__ == "__main__":
    unittest.main()
