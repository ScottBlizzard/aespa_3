from __future__ import annotations

import unittest

import numpy as np

from component_sticky_reader import (
    diagnostic_information,
    empirical_ridge_reader_risk,
    exact_ridge_ledger_certificate,
    reader_component_geometry,
    simulate_adaptive_component_sprt,
    simulate_oracle_averaging_policies,
)
from finite_attainability import ridge_risk_closed_form


class ComponentStickyReaderTests(unittest.TestCase):
    def test_ridge_viable_set_has_two_separated_components(self) -> None:
        geometry = reader_component_geometry()
        self.assertLess(geometry.left_component_right, 0.02)
        self.assertGreater(geometry.right_component_left, 0.97)
        self.assertLess(geometry.first_endpoint_risk, 0.1)
        self.assertLess(geometry.second_endpoint_risk, 0.1)
        self.assertGreater(geometry.midpoint_risk, 0.9)

    def test_empirical_sufficient_statistics_recover_population_curve(self) -> None:
        root_two = np.sqrt(2.0)
        for total, first_count in ((100, 0), (100, 25), (100, 50), (100, 100)):
            second_count = total - first_count
            risk = empirical_ridge_reader_risk(
                first_count,
                first_count * (-1.0 / root_two),
                second_count,
                second_count * (1.0 / root_two),
            )
            self.assertAlmostEqual(
                float(risk),
                ridge_risk_closed_form(first_count / total),
                places=12,
            )

    def test_exact_certificate_uses_only_retained_ledger_statistics(self) -> None:
        first_count = np.array([2, 3], dtype=np.int64)
        second_count = np.array([4, 5], dtype=np.int64)
        first_sum = np.array([-1.2, -1.7])
        second_sum = np.array([2.6, 3.1])
        certificate = exact_ridge_ledger_certificate(
            first_count,
            first_sum,
            second_count,
            second_sum,
        )
        legacy = empirical_ridge_reader_risk(
            first_count,
            first_sum,
            second_count,
            second_sum,
        )
        np.testing.assert_allclose(certificate, legacy, rtol=0.0, atol=0.0)
        self.assertTrue(np.all(np.isfinite(certificate)))
        self.assertTrue(np.all(certificate >= 0.0))

    def test_environment_specific_information_prefers_opposite_components(self) -> None:
        self.assertGreater(
            diagnostic_information(0, 0),
            diagnostic_information(0, 1),
        )
        self.assertGreater(
            diagnostic_information(1, 1),
            diagnostic_information(1, 0),
        )

    def test_oracle_averaging_is_unsafe_while_sticky_components_are_safe(self) -> None:
        summaries = {
            row.policy: row
            for row in simulate_oracle_averaging_policies(
                100.0,
                500,
                69_001,
            )
        }
        self.assertEqual(
            summaries["alternating_oracle"].reader_safe_count,
            0,
        )
        self.assertEqual(summaries["sticky_left"].reader_safe_count, 500)
        self.assertEqual(summaries["sticky_right"].reader_safe_count, 500)
        self.assertAlmostEqual(
            summaries["sticky_left"].normalized_mean_queries,
            summaries["alternating_oracle"].normalized_mean_queries,
        )

    def test_phase_balanced_alternation_removes_odd_boundary_bias(self) -> None:
        summaries = {
            row.policy: row
            for row in simulate_oracle_averaging_policies(
                30.0,
                2_000,
                70_001,
                ("alternating_oracle", "phase_balanced_oracle"),
            )
        }
        self.assertGreater(
            summaries["alternating_oracle"].mean_first_action_fraction,
            0.53,
        )
        self.assertTrue(
            0.49
            <= summaries["phase_balanced_oracle"].mean_first_action_fraction
            <= 0.51
        )
        self.assertEqual(
            summaries["phase_balanced_oracle"].reader_safe_count,
            0,
        )

    def test_joint_guard_never_releases_an_unsafe_reader(self) -> None:
        joint = simulate_adaptive_component_sprt(
            "component_joint",
            1,
            30.0,
            500,
            69_101,
        )
        self.assertEqual(joint.reader_safe_count, 500)
        self.assertGreaterEqual(joint.mean_reader_guard_delay, 0.0)

    def test_adaptive_component_policy_approaches_oracle_rate(self) -> None:
        result = simulate_adaptive_component_sprt(
            "component_joint",
            0,
            300.0,
            500,
            69_102,
        )
        self.assertTrue(result.reader_safe_probability == 1.0)
        self.assertLess(result.relative_rate_error, 0.15)


if __name__ == "__main__":
    unittest.main()
