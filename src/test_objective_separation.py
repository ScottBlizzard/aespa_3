from __future__ import annotations

import unittest

from objective_separation import enumerate_discovery_optima, finite_separation_pool, lookup_risk


class ObjectiveSeparationTests(unittest.TestCase):
    def test_every_discovery_optimum_has_arbitrarily_large_gap(self) -> None:
        for budget in (1, 2, 4, 7):
            scale = 13.0
            optima = enumerate_discovery_optima(budget, scale)
            representative = finite_separation_pool(budget, scale)[budget:]
            self.assertEqual(len(optima), 1)
            self.assertEqual(lookup_risk(representative, budget, scale), 0.0)
            for optimum in optima:
                self.assertEqual(lookup_risk(optimum, budget, scale), scale**2)

    def test_invalid_construction_arguments_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            finite_separation_pool(0, 1.0)
        with self.assertRaises(ValueError):
            finite_separation_pool(1, 0.0)


if __name__ == "__main__":
    unittest.main()
