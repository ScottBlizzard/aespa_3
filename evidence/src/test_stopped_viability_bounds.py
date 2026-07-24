from __future__ import annotations

import math
import unittest

from stopped_viability_bounds import (
    canonical_proof_schedule,
    low_likelihood_probability_bound,
    stopped_expected_budget_lower_bound,
    sprt_expected_time_sandwich,
    time_uniform_azuma_tail,
)
from viable_characteristic_time import viable_information_rate


class StoppedViabilityBoundsTests(unittest.TestCase):
    def test_change_of_measure_floor_decays_at_delta_power(self) -> None:
        log_inverse_error = math.log(10.0**8)
        bound = low_likelihood_probability_bound(log_inverse_error, 0.25)
        self.assertAlmostEqual(bound, 0.01)

    def test_time_uniform_tail_decreases_with_start_time(self) -> None:
        early = time_uniform_azuma_tail(0.5, 100, 2.0)
        late = time_uniform_azuma_tail(0.5, 1000, 2.0)
        self.assertLess(late, early)

    def test_canonical_schedule_has_required_asymptotics(self) -> None:
        log_confidence = 10.0**20
        likelihood_slack, martingale_slack, start = canonical_proof_schedule(
            log_confidence
        )
        self.assertLess(likelihood_slack, 0.02)
        self.assertEqual(likelihood_slack, martingale_slack)
        self.assertLess(start / log_confidence, 1e-3)
        self.assertGreater(martingale_slack**2 * start, 1e6)

    def test_finite_audit_approaches_characteristic_lower_bound(self) -> None:
        log_confidence = 10.0**20
        likelihood_slack, martingale_slack, start = canonical_proof_schedule(
            log_confidence
        )
        result = stopped_expected_budget_lower_bound(
            log_confidence,
            safety_failure_probability=likelihood_slack,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.10,
            likelihood_slack=likelihood_slack,
            martingale_slack=martingale_slack,
            uniform_control_start=start,
        )
        limiting_rate = viable_information_rate(
            0.05, 0.20, 0.10, metric="kl"
        ).information_rate
        limiting_lower_bound = log_confidence / limiting_rate
        self.assertGreater(result.event_probability_lower_bound, 0.98)
        self.assertGreater(
            result.expected_budget_lower_bound / limiting_lower_bound,
            0.97,
        )
        self.assertLess(
            result.expected_budget_lower_bound,
            limiting_lower_bound,
        )

    def test_uniform_control_must_start_before_likelihood_floor(self) -> None:
        with self.assertRaises(ValueError):
            stopped_expected_budget_lower_bound(
                100.0,
                safety_failure_probability=0.01,
                high_error=0.05,
                low_error=0.20,
                risk_threshold=0.10,
                likelihood_slack=0.1,
                martingale_slack=0.1,
                uniform_control_start=100,
            )

    def test_matching_sprt_mean_sandwich_converges_without_ui_assumption(self) -> None:
        result = sprt_expected_time_sandwich(
            1e8,
            information_drift=0.95,
            max_log_increment=3.0,
            informative_fraction=0.8,
        )
        self.assertLessEqual(
            result.total_time_lower_bound,
            result.limiting_total_time,
        )
        self.assertGreaterEqual(
            result.total_time_upper_bound,
            result.limiting_total_time,
        )
        self.assertLess(
            result.total_time_upper_bound / result.limiting_total_time - 1.0,
            1e-6,
        )
        self.assertAlmostEqual(result.diagonal_reader_slack, 0.01)
        self.assertEqual(result.reader_concentration_exponent_scale, 1e4)


if __name__ == "__main__":
    unittest.main()
