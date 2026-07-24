from __future__ import annotations

import math
import unittest

from append_only_transition_debt import (
    append_only_binary_interval_debt,
    append_only_point_debt,
    deterministic_ridge_transition_audit,
    ridge_midpoint_transition_debt,
    simulate_noisy_ridge_transition,
)


class AppendOnlyTransitionDebtTests(unittest.TestCase):
    def test_point_debt_reconstructs_target_with_residual_mixture(self) -> None:
        debt = append_only_point_debt((0.5, 0.5), (0.8, 0.2))
        beta = debt.retained_weight
        reconstructed = tuple(
            beta * old + (1.0 - beta) * residual
            for old, residual in zip(
                debt.current_allocation,
                debt.residual_allocation,
                strict=True,
            )
        )
        self.assertAlmostEqual(reconstructed[0], 0.8, places=12)
        self.assertAlmostEqual(reconstructed[1], 0.2, places=12)
        self.assertAlmostEqual(debt.new_to_retained_ratio, 1.5, places=12)
        self.assertEqual(debt.residual_allocation, (1.0, 0.0))

    def test_interval_containing_current_allocation_has_zero_debt(self) -> None:
        debt = append_only_binary_interval_debt(0.4, 0.2, 0.6)
        self.assertEqual(debt.retained_weight, 1.0)
        self.assertEqual(debt.new_to_retained_ratio, 0.0)

    def test_support_removal_has_infinite_append_only_debt(self) -> None:
        debt = append_only_point_debt((0.5, 0.5), (1.0, 0.0))
        self.assertEqual(debt.retained_weight, 0.0)
        self.assertTrue(math.isinf(debt.new_to_retained_ratio))

    def test_ridge_midpoint_debt_uses_endpoint_residuals(self) -> None:
        right = ridge_midpoint_transition_debt("mid_to_right")
        left = ridge_midpoint_transition_debt("mid_to_left")
        self.assertGreater(right.new_to_retained_ratio, 15.0)
        self.assertGreater(left.new_to_retained_ratio, 30.0)
        self.assertEqual(right.residual_allocation, (1.0, 0.0))
        self.assertEqual(left.residual_allocation, (0.0, 1.0))
        self.assertTrue(
            1.85
            <= left.new_to_retained_ratio / right.new_to_retained_ratio
            <= 1.95
        )

    def test_predicted_integer_is_first_safe_component_entry(self) -> None:
        for retained in (20, 50, 100):
            for direction in ("mid_to_right", "mid_to_left"):
                with self.subTest(retained=retained, direction=direction):
                    row = deterministic_ridge_transition_audit(
                        direction,
                        retained,
                    )
                    self.assertFalse(row.previous_in_selected_component)
                    self.assertTrue(row.entry_in_selected_component)
                    self.assertFalse(row.previous_reader_safe)
                    self.assertTrue(row.entry_reader_safe)

    def test_noisy_release_respects_alignment_and_structural_bound(self) -> None:
        row = simulate_noisy_ridge_transition(
            "mid_to_right",
            20,
            200,
            72_000,
        )
        self.assertEqual(row.cap_hit_count, 0)
        self.assertEqual(row.released_count, row.repeats)
        self.assertEqual(row.release_alignment_violation_count, 0)
        self.assertEqual(row.release_risk_violation_count, 0)
        self.assertEqual(row.structural_lower_bound_count, row.repeats)
        self.assertGreaterEqual(
            row.minimum_additions,
            row.structural_minimum_additions,
        )


if __name__ == "__main__":
    unittest.main()
