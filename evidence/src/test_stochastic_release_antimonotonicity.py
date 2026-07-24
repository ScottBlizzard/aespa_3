from __future__ import annotations

import math
import unittest

from stochastic_release_antimonotonicity import (
    build_reversal_instance,
    exact_before_expected_additions,
    exact_sprt_error,
    minimum_denominator_for_strict_reversal,
    mixed_ledger_alignment_lower_bound,
    reader_is_safe,
    reader_risk,
    reader_threshold,
    simulate_release_policy,
    symmetric_diagnostic_constants,
)


class StochasticReleaseAntimonotonicityTests(unittest.TestCase):
    def test_frozen_exact_values(self) -> None:
        instance = build_reversal_instance(0.05, 2, 6)
        self.assertTrue(
            math.isclose(
                instance.exact_error_probability,
                1.0 / 362.0,
                rel_tol=0.0,
                abs_tol=1e-15,
            )
        )
        self.assertTrue(
            math.isclose(
                instance.exact_before_expected_additions,
                1.2099447513812155,
                rel_tol=0.0,
                abs_tol=1e-14,
            )
        )
        self.assertEqual(instance.after_alignment_lower_bound, 4)
        self.assertGreater(instance.strict_expected_gap, 2.79)
        self.assertGreater(instance.post_pre_lower_ratio, 3.30)
        self.assertTrue(
            math.isclose(
                instance.reader_threshold,
                25.0 / 1296.0,
                rel_tol=0.0,
                abs_tol=1e-15,
            )
        )

    def test_actions_have_identical_positive_information(self) -> None:
        log_step, information = symmetric_diagnostic_constants(0.05)
        self.assertTrue(math.isclose(log_step, math.log(19.0)))
        self.assertTrue(math.isclose(information, 0.9 * math.log(19.0)))
        self.assertGreater(information, 0.0)

    def test_safe_set_is_exact_for_frozen_reader(self) -> None:
        threshold = reader_threshold(6)
        for value in (0.0, 1.0 / 6.0, 5.0 / 6.0, 1.0):
            self.assertTrue(reader_is_safe(value, 6))
            self.assertLessEqual(reader_risk(value), threshold + 1e-15)
        for value in (0.2, 0.5, 0.8):
            self.assertFalse(reader_is_safe(value, 6))
            self.assertGreater(reader_risk(value), threshold)

    def test_mixed_ledger_needs_exact_alignment_mass(self) -> None:
        for denominator in (3, 4, 6, 10, 100):
            lower = mixed_ledger_alignment_lower_bound(denominator)
            self.assertEqual(lower, denominator - 2)
            for additions in range(lower):
                smallest = 1.0 / (2.0 + additions)
                largest = (1.0 + additions) / (2.0 + additions)
                self.assertFalse(reader_is_safe(smallest, denominator))
                self.assertFalse(reader_is_safe(largest, denominator))
            self.assertTrue(
                reader_is_safe(1.0 / denominator, denominator)
            )
            self.assertTrue(
                reader_is_safe(1.0 - 1.0 / denominator, denominator)
            )

    def test_minimum_denominator_gives_strict_family_reversal(self) -> None:
        for epsilon in (0.05, 0.10, 0.20):
            for boundary in (2, 3, 5):
                denominator = minimum_denominator_for_strict_reversal(
                    epsilon, boundary
                )
                instance = build_reversal_instance(
                    epsilon, boundary, denominator
                )
                self.assertGreater(instance.strict_expected_gap, 0.0)
                if denominator > 3:
                    with self.assertRaises(ValueError):
                        build_reversal_instance(
                            epsilon, boundary, denominator - 1
                        )

    def test_small_seeded_simulation_matches_direction(self) -> None:
        instance = build_reversal_instance(0.05, 2, 6)
        before = simulate_release_policy(
            instance, 20_000, 123, 1, "before"
        )
        after = simulate_release_policy(
            instance, 20_000, 456, 1, "after"
        )
        self.assertLess(
            abs(
                before.mean_additions
                - instance.exact_before_expected_additions
            ),
            0.04,
        )
        self.assertEqual(before.unsafe_release_count, 0)
        self.assertEqual(after.unsafe_release_count, 0)
        self.assertGreaterEqual(
            after.minimum_additions,
            instance.after_alignment_lower_bound,
        )

    def test_invalid_inputs_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            symmetric_diagnostic_constants(0.0)
        with self.assertRaises(ValueError):
            exact_sprt_error(0.05, 1)
        with self.assertRaises(ValueError):
            reader_threshold(2)
        with self.assertRaises(ValueError):
            build_reversal_instance(0.05, 2, 3)


if __name__ == "__main__":
    unittest.main()

