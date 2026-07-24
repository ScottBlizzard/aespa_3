from __future__ import annotations

import unittest

import numpy as np

from finite_attainability import (
    attainable_block_counts,
    nearest_rational_to_isolated,
    ridge_finite_attainability_witness,
    ridge_risk_closed_form,
    simulate_attainable_block_sprt,
    stationary_cubic,
    stationary_cubic_modulo_roots,
)
from reader_induced_viability import nonconvex_ridge_mixture_risk


class FiniteAttainabilityTests(unittest.TestCase):
    def test_closed_form_matches_ridge_solver(self) -> None:
        for fraction in np.linspace(0.0, 1.0, 21):
            self.assertAlmostEqual(
                ridge_risk_closed_form(float(fraction)),
                nonconvex_ridge_mixture_risk(float(fraction)),
                places=12,
            )

    def test_isolated_minimizer_is_irrational_and_stationary(self) -> None:
        witness = ridge_finite_attainability_witness()
        self.assertLess(witness.stationary_residual, 1e-7)
        self.assertEqual(stationary_cubic_modulo_roots(17), ())
        self.assertTrue(witness.isolated_point_is_irrational)
        epsilon = 1e-5
        center = ridge_risk_closed_form(witness.isolated_fraction)
        self.assertGreater(
            ridge_risk_closed_form(witness.isolated_fraction - epsilon),
            center,
        )
        self.assertGreater(
            ridge_risk_closed_form(witness.isolated_fraction + epsilon),
            center,
        )
        self.assertAlmostEqual(
            stationary_cubic(witness.isolated_fraction),
            0.0,
            places=7,
        )

    def test_viable_set_has_isolated_point_and_right_component(self) -> None:
        witness = ridge_finite_attainability_witness()
        left = witness.attainable_component_left
        rho = witness.risk_threshold
        self.assertAlmostEqual(ridge_risk_closed_form(left), rho, places=12)
        self.assertGreater(ridge_risk_closed_form(0.44), rho)
        self.assertLess(ridge_risk_closed_form(0.99), rho)
        self.assertLess(ridge_risk_closed_form(1.0), rho)

    def test_finitely_attainable_information_has_strict_gap(self) -> None:
        witness = ridge_finite_attainability_witness()
        self.assertGreater(
            witness.population_viable_information,
            witness.finitely_attainable_information,
        )
        self.assertGreater(witness.characteristic_time_inflation, 3.09)
        self.assertLess(witness.characteristic_time_inflation, 3.11)

    def test_nearest_finite_grids_cannot_use_isolated_point(self) -> None:
        witness = ridge_finite_attainability_witness()
        for denominator in (100, 1_000, 10_000, 100_000):
            _, fraction, risk = nearest_rational_to_isolated(
                denominator,
                witness.isolated_fraction,
            )
            self.assertNotEqual(fraction, witness.isolated_fraction)
            self.assertGreater(risk, witness.risk_threshold)

    def test_safe_block_allocations_approach_right_component(self) -> None:
        witness = ridge_finite_attainability_witness()
        for boundary in (10_000.0, 100_000.0, 1_000_000.0):
            block_size, count, fraction = attainable_block_counts(
                boundary,
                witness.attainable_component_left,
            )
            self.assertEqual(fraction, count / block_size)
            self.assertGreaterEqual(
                fraction,
                witness.attainable_component_left,
            )
            self.assertLessEqual(
                ridge_risk_closed_form(fraction),
                witness.risk_threshold + 1e-12,
            )
        _, _, large_fraction = attainable_block_counts(
            100_000_000.0,
            witness.attainable_component_left,
        )
        self.assertLess(
            abs(large_fraction - witness.attainable_component_left),
            1e-4,
        )

    def test_block_sprt_stops_only_at_reader_safe_checkpoints(self) -> None:
        summary = simulate_attainable_block_sprt(
            1_000.0,
            200,
            68_001,
        )
        self.assertTrue(summary.terminal_reader_safe)
        self.assertGreaterEqual(summary.maximum_blocks_observed, 1)
        self.assertLess(summary.relative_rate_error, 0.25)


if __name__ == "__main__":
    unittest.main()
