from __future__ import annotations

import math
import unittest

from immutable_release_burden import (
    free_disposal_completion,
    frozen_ridge_one_record_witness,
    general_antimonotonicity_witness,
    general_reader_threshold,
    polynomial_deployment_risk,
    strongly_convex_reader_hessian,
    strongly_convex_reader_minimizer,
    terminal_component,
)


class ImmutableReleaseBurdenTests(unittest.TestCase):
    def test_general_family_has_exact_prescribed_increase(self) -> None:
        for required in (1, 2, 5):
            for increase in (1, 10, 100, 1000):
                witness = general_antimonotonicity_witness(required, increase)
                self.assertEqual(witness.before_plan.total_additions, required)
                self.assertEqual(
                    witness.after_plan.total_additions, required + increase
                )
                self.assertEqual(
                    witness.after_plan.total_additions
                    - witness.before_plan.total_additions,
                    increase,
                )
                self.assertEqual(
                    witness.split_use_after_additions, required - 1
                )

    def test_general_reader_is_uniformly_strongly_convex(self) -> None:
        self.assertEqual(strongly_convex_reader_hessian(), 1.0)
        for fraction in (0.0, 0.1, 0.5, 0.9, 1.0):
            self.assertEqual(
                strongly_convex_reader_minimizer(fraction), fraction
            )

    def test_general_reader_safe_set_has_locked_components(self) -> None:
        required = 2
        increase = 10
        witness = general_antimonotonicity_witness(required, increase)
        threshold = general_reader_threshold(required, increase)
        left = witness.left_component_right
        right = witness.right_component_left
        self.assertLessEqual(polynomial_deployment_risk(left), threshold + 1e-15)
        self.assertLessEqual(polynomial_deployment_risk(right), threshold + 1e-15)
        self.assertGreater(polynomial_deployment_risk(0.5), threshold)
        self.assertEqual(terminal_component(left, left, right), "left")
        self.assertEqual(terminal_component(right, left, right), "right")
        self.assertEqual(terminal_component(0.5, left, right), "")

    def test_free_disposal_is_nonincreasing_after_added_record(self) -> None:
        information = (0.7, 1.3)
        for first in range(4):
            for second in range(1, 5):
                for boundary in (1.0, 3.0, 8.0, 15.0):
                    before = free_disposal_completion(
                        (first, second), information, boundary
                    )
                    after_first = free_disposal_completion(
                        (first + 1, second), information, boundary
                    )
                    after_second = free_disposal_completion(
                        (first, second + 1), information, boundary
                    )
                    self.assertLessEqual(after_first, before)
                    self.assertLessEqual(after_second, before)

    def test_every_general_plan_is_safe_and_meets_evidence(self) -> None:
        witness = general_antimonotonicity_witness(5, 100)
        for plan in (witness.before_plan, witness.after_plan):
            self.assertGreaterEqual(
                plan.terminal_information, witness.evidence_boundary
            )
            component = terminal_component(
                plan.terminal_first_action_fraction,
                witness.left_component_right,
                witness.right_component_left,
            )
            self.assertEqual(component, plan.terminal_component)

    def test_frozen_ridge_record_changes_remaining_cost_from_one_to_34(self) -> None:
        witness = frozen_ridge_one_record_witness()
        self.assertEqual(witness.before_plan.total_additions, 1)
        self.assertEqual(witness.after_plan.total_additions, 34)
        self.assertEqual(witness.prescribed_increase, 33)
        self.assertEqual(witness.split_use_after_additions, 0)
        self.assertEqual(witness.before_plan.terminal_component, "left")
        self.assertEqual(witness.after_plan.terminal_component, "right")
        self.assertEqual(witness.after_plan.added_first_action, 34)
        self.assertEqual(witness.after_plan.added_second_action, 0)

    def test_frozen_ridge_terminal_fractions_cross_exact_boundaries(self) -> None:
        witness = frozen_ridge_one_record_witness()
        self.assertTrue(
            math.isclose(
                witness.before_plan.terminal_first_action_fraction,
                0.0,
                abs_tol=0.0,
            )
        )
        self.assertGreaterEqual(
            witness.after_plan.terminal_first_action_fraction,
            witness.right_component_left,
        )
        self.assertEqual(
            witness.after_plan.terminal_first_action_fraction, 35.0 / 36.0
        )


if __name__ == "__main__":
    unittest.main()

