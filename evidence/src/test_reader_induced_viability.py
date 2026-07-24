from __future__ import annotations

import unittest

import numpy as np

from reader_induced_viability import (
    adaptive_reader_certificate,
    endogenous_viability_separation,
    nonconvex_ridge_viability_witness,
    nonconvex_ridge_mixture_risk,
    parameter_deviation_from_gradient,
    quadratic_deployment_excess_risk,
    ridge_population_parameter,
    ridge_reader_risk,
    ridge_weight_directional_derivative,
)


class ReaderInducedViabilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.grams = np.array(
            [
                [[2.0, 0.2], [0.2, 1.0]],
                [[1.0, 0.1], [0.1, 3.0]],
                [[1.5, 0.0], [0.0, 2.0]],
            ]
        )
        self.crosses = np.array(
            [[1.0, -0.5], [-0.25, 1.5], [0.75, 0.25]]
        )
        self.weights = np.array([0.2, 0.5, 0.3])

    def test_population_parameter_solves_weighted_normal_equation(self) -> None:
        parameter = ridge_population_parameter(
            self.weights, self.grams, self.crosses, 0.7
        )
        hessian = np.tensordot(self.weights, self.grams, axes=(0, 0))
        hessian += 0.7 * np.eye(2)
        right_hand_side = self.weights @ self.crosses
        np.testing.assert_allclose(hessian @ parameter, right_hand_side)

    def test_implicit_derivative_matches_finite_difference(self) -> None:
        direction = np.array([0.3, -0.2, -0.1])
        derivative = ridge_weight_directional_derivative(
            self.weights,
            direction,
            self.grams,
            self.crosses,
            0.7,
        )
        step = 1e-6
        plus = ridge_population_parameter(
            self.weights + step * direction,
            self.grams,
            self.crosses,
            0.7,
        )
        minus = ridge_population_parameter(
            self.weights - step * direction,
            self.grams,
            self.crosses,
            0.7,
        )
        np.testing.assert_allclose(
            derivative,
            (plus - minus) / (2.0 * step),
            rtol=1e-6,
            atol=1e-8,
        )

    def test_reader_risk_is_quadratic_excess(self) -> None:
        parameter = ridge_population_parameter(
            self.weights, self.grams, self.crosses, 0.7
        )
        covariance = np.array([[1.0, 0.2], [0.2, 2.0]])
        target = np.array([0.1, -0.2])
        direct = quadratic_deployment_excess_risk(
            parameter, target, covariance
        )
        wrapped = ridge_reader_risk(
            self.weights,
            self.grams,
            self.crosses,
            0.7,
            target,
            covariance,
        )
        self.assertAlmostEqual(direct, wrapped)

    def test_same_diagnostic_information_can_induce_different_viability(self) -> None:
        result = endogenous_viability_separation(1.0)
        self.assertEqual(result.neutral_endpoint_risks, (0.0, 0.0))
        self.assertEqual(result.neutral_midpoint_risk, 0.0)
        self.assertEqual(result.coupled_endpoint_risks, (0.25, 0.25))
        self.assertEqual(result.coupled_midpoint_risk, 0.0)
        self.assertTrue(result.diagnostic_information_identical)
        self.assertFalse(result.action_only_constraint_can_represent_both)

    def test_reader_induced_viable_set_can_be_nonconvex(self) -> None:
        result = nonconvex_ridge_viability_witness()
        self.assertTrue(result.first_endpoint_viable)
        self.assertTrue(result.second_endpoint_viable)
        self.assertFalse(result.midpoint_viable)
        self.assertAlmostEqual(result.first_endpoint_risk, 800.0 / 25921.0)
        self.assertAlmostEqual(result.second_endpoint_risk, 500.0 / 10201.0)
        self.assertAlmostEqual(result.midpoint_risk, 28225.0 / 31329.0)
        self.assertFalse(result.convex_constraint_representation_possible)
        self.assertAlmostEqual(
            nonconvex_ridge_mixture_risk(1.0),
            result.first_endpoint_risk,
        )
        self.assertAlmostEqual(
            nonconvex_ridge_mixture_risk(0.0),
            result.second_endpoint_risk,
        )
        self.assertAlmostEqual(
            nonconvex_ridge_mixture_risk(0.5),
            result.midpoint_risk,
        )

    def test_strong_convexity_turns_gradient_control_into_parameter_control(self) -> None:
        self.assertAlmostEqual(parameter_deviation_from_gradient(0.3, 2.0), 0.15)

    def test_adaptive_reader_certificate_shrinks_with_budget(self) -> None:
        small = adaptive_reader_certificate(
            dimension=4,
            budget=1000,
            parameter_radius=2.0,
            gradient_coordinate_bound=1.0,
            gradient_lipschitz=1.5,
            strong_convexity=2.0,
            deployment_risk_lipschitz=3.0,
            failure_probability=0.05,
        )
        large = adaptive_reader_certificate(
            dimension=4,
            budget=100000,
            parameter_radius=2.0,
            gradient_coordinate_bound=1.0,
            gradient_lipschitz=1.5,
            strong_convexity=2.0,
            deployment_risk_lipschitz=3.0,
            failure_probability=0.05,
        )
        self.assertLess(
            large.uniform_gradient_deviation_bound,
            small.uniform_gradient_deviation_bound,
        )
        self.assertLess(
            large.parameter_deviation_bound,
            small.parameter_deviation_bound,
        )
        self.assertAlmostEqual(
            small.deployment_risk_deviation_bound,
            3.0 * small.parameter_deviation_bound,
        )

    def test_adaptive_certificate_is_uniform_over_random_final_mixture(self) -> None:
        result = adaptive_reader_certificate(
            dimension=2,
            budget=10000,
            parameter_radius=1.0,
            gradient_coordinate_bound=0.5,
            gradient_lipschitz=1.0,
            strong_convexity=1.0,
            deployment_risk_lipschitz=1.0,
            failure_probability=0.01,
            net_radius=0.01,
        )
        self.assertGreater(result.log_net_cardinality_upper, 0.0)
        self.assertGreater(result.uniform_gradient_deviation_bound, 0.0)
        self.assertEqual(
            result.parameter_deviation_bound,
            result.deployment_risk_deviation_bound,
        )


if __name__ == "__main__":
    unittest.main()
