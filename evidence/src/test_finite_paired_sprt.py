from __future__ import annotations

import math
import unittest

from finite_paired_sprt import (
    paired_information_drift,
    paired_population_reader_risk,
    simulate_paired_sprt,
    simulate_paired_sprt_at_log_boundary,
    wilson_interval,
)


class FinitePairedSprtTests(unittest.TestCase):
    def test_population_risk_matches_natural_tax_geometry(self) -> None:
        self.assertAlmostEqual(
            paired_population_reader_risk(1.0 / 15.0, 0.05, 0.20),
            0.25,
        )
        self.assertAlmostEqual(
            paired_population_reader_risk(0.0, 0.05, 0.20),
            0.16,
        )
        self.assertGreater(
            paired_population_reader_risk(1.0, 0.05, 0.20),
            3.0,
        )

    def test_information_drift_increases_with_high_fraction(self) -> None:
        low = paired_information_drift(0.0, 0.05, 0.20)
        mixed = paired_information_drift(0.05, 0.05, 0.20)
        high = paired_information_drift(1.0, 0.05, 0.20)
        self.assertLess(low, mixed)
        self.assertLess(mixed, high)

    def test_simulation_is_reproducible_and_respects_wald_audit(self) -> None:
        first = simulate_paired_sprt(
            "viable_interior",
            target_error=0.01,
            repeats=2000,
            high_fraction=0.05,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.25,
            seed=65001,
        )
        second = simulate_paired_sprt(
            "viable_interior",
            target_error=0.01,
            repeats=2000,
            high_fraction=0.05,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.25,
            seed=65001,
        )
        self.assertEqual(first, second)
        self.assertTrue(first.mean_within_wald_audit)
        self.assertLess(first.observed_identification_error, 0.03)
        self.assertLess(first.population_reader_risk, 0.25)

    def test_direct_log_boundary_matches_target_error_interface(self) -> None:
        target_error = 0.01
        legacy = simulate_paired_sprt(
            "viable_interior",
            target_error=target_error,
            repeats=1000,
            high_fraction=0.05,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.25,
            seed=67000,
        )
        direct = simulate_paired_sprt_at_log_boundary(
            "viable_interior",
            log_boundary=math.log(1.0 / target_error),
            repeats=1000,
            high_fraction=0.05,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.25,
            seed=67000,
        )
        self.assertEqual(legacy.mean_queries, direct.mean_queries)
        self.assertEqual(
            legacy.reader_success_probability,
            direct.reader_success_probability,
        )
        self.assertTrue(direct.mean_within_wald_audit)

    def test_large_log_boundary_does_not_require_representable_error(self) -> None:
        result = simulate_paired_sprt_at_log_boundary(
            "low_only",
            log_boundary=1000.0,
            repeats=20,
            high_fraction=0.0,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.25,
            seed=67001,
        )
        self.assertEqual(result.log_boundary, 1000.0)
        self.assertTrue(result.mean_within_wald_audit)
        self.assertGreater(result.reader_success_wilson_lower, 0.8)

    def test_wilson_interval_handles_boundary_counts(self) -> None:
        zero = wilson_interval(0, 100)
        all_success = wilson_interval(100, 100)
        self.assertEqual(zero[0], 0.0)
        self.assertEqual(all_success[1], 1.0)
        self.assertLess(zero[1], 0.05)
        self.assertGreater(all_success[0], 0.95)


if __name__ == "__main__":
    unittest.main()
