from __future__ import annotations

import math
import unittest

from component_sticky_reader import (
    diagnostic_information,
    reader_component_geometry,
    ridge_risk_closed_form,
)
from ledger_release_completion import (
    IntervalComponent,
    choose_completion_plan,
    dense_interval_completion_plan,
    find_component_crossover,
    interval_completion_plan,
    next_tracking_action,
    point_completion_plan,
    retention_terminal_records,
    simulate_ridge_candidate_completion,
)


class LedgerReleaseCompletionTests(unittest.TestCase):
    def setUp(self) -> None:
        geometry = reader_component_geometry(0.1)
        self.left = IntervalComponent(
            "left", 0.0, geometry.left_component_right
        )
        self.right = IntervalComponent(
            "right", geometry.right_component_left, 1.0
        )
        self.information = (
            diagnostic_information(1, 0),
            diagnostic_information(1, 1),
        )

    def test_retention_total_is_exact_append_only_feasibility(self) -> None:
        total = retention_terminal_records(100, 0.95, 0.5)
        self.assertAlmostEqual(total, 190.0, places=12)
        self.assertGreaterEqual(total * 0.5, 95.0)
        self.assertGreaterEqual(total * 0.5, 5.0)
        self.assertTrue(math.isinf(retention_terminal_records(100, 0.95, 0.0)))

    def test_point_plan_takes_joint_retention_information_maximum(self) -> None:
        plan = point_completion_plan(
            100,
            0.95,
            self.right.lower,
            100.0,
            self.information,
            component="right",
        )
        self.assertEqual(plan.binding_constraint, "retention")
        self.assertAlmostEqual(
            plan.terminal_records,
            100 * 0.05 / (1.0 - self.right.lower),
            places=10,
        )

    def test_analytic_interval_plans_match_dense_grid(self) -> None:
        for boundary in (100.0, 1000.0, 4000.0, 4500.0, 12_000.0):
            for component in (self.left, self.right):
                analytic = interval_completion_plan(
                    100, 0.95, component, boundary, self.information
                )
                dense = dense_interval_completion_plan(
                    100,
                    0.95,
                    component,
                    boundary,
                    self.information,
                    grid_size=300_001,
                )
                relative_error = abs(
                    analytic.terminal_records - dense.terminal_records
                ) / analytic.terminal_records
                self.assertLessEqual(relative_error, 2e-5)

    def test_frozen_ridge_witness_has_boundary_dependent_reversal(self) -> None:
        crossover = find_component_crossover(
            100,
            0.95,
            self.left,
            self.right,
            self.information,
            4000.0,
            4500.0,
        )
        self.assertAlmostEqual(crossover, 4211.960818442361, places=8)
        low = choose_completion_plan(
            [
                interval_completion_plan(
                    100, 0.95, component, 100.0, self.information
                )
                for component in (self.left, self.right)
            ]
        )
        high = choose_completion_plan(
            [
                interval_completion_plan(
                    100, 0.95, component, 12_000.0, self.information
                )
                for component in (self.left, self.right)
            ]
        )
        self.assertEqual(low.component, "right")
        self.assertEqual(high.component, "left")

    def test_information_only_and_debt_only_fail_on_opposite_sides(self) -> None:
        low_left = interval_completion_plan(
            100, 0.95, self.left, 100.0, self.information
        )
        low_right = interval_completion_plan(
            100, 0.95, self.right, 100.0, self.information
        )
        self.assertGreater(low_left.added_records / low_right.added_records, 50.0)
        high_left = interval_completion_plan(
            100, 0.95, self.left, 12_000.0, self.information
        )
        high_right = interval_completion_plan(
            100, 0.95, self.right, 12_000.0, self.information
        )
        self.assertGreater(high_right.added_records / high_left.added_records, 2.0)

    def test_deficit_tracking_converges_to_cached_target(self) -> None:
        first = 95
        second = 5
        target = self.right.lower
        for _ in range(10_000):
            action = next_tracking_action(first, second, target)
            if action == 0:
                first += 1
            else:
                second += 1
        self.assertLessEqual(abs(first / (first + second) - target), 1.0 / 10_100)

    def test_small_candidate_completion_is_reproducible_and_guarded(self) -> None:
        plan = interval_completion_plan(
            20, 0.95, self.right, 20.0, self.information
        )
        first = simulate_ridge_candidate_completion(
            plan,
            self.right,
            log_boundary=20.0,
            repeats=80,
            seed=74001,
            maximum_additions=1000,
            retained_first_action_count=19,
            retained_second_action_count=1,
        )
        second = simulate_ridge_candidate_completion(
            plan,
            self.right,
            log_boundary=20.0,
            repeats=80,
            seed=74001,
            maximum_additions=1000,
            retained_first_action_count=19,
            retained_second_action_count=1,
        )
        self.assertEqual(first, second)
        self.assertEqual(first.released_count, 80)
        self.assertEqual(first.cap_hit_count, 0)
        self.assertEqual(first.alignment_violation_count, 0)
        self.assertEqual(first.release_risk_violation_count, 0)
        self.assertLessEqual(first.maximum_release_reader_risk, 0.1)
        self.assertLessEqual(
            ridge_risk_closed_form(first.mean_release_first_action_fraction),
            0.1 + 1e-3,
        )


if __name__ == "__main__":
    unittest.main()
