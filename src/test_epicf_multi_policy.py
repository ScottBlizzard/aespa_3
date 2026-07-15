from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from epicf_multi_policy import (
    COUNTERFACTUAL_SCENARIOS,
    FACTUAL_SCENARIO,
    build_multi_county_arrays,
    fit_multi_normalizer,
    make_multi_instances,
    multi_variable_names,
    raw_multi_arrays,
    scenario_indicators,
)
from evaluate_epicf_external import AGE_COLS, MOBILITY_COLS, SEIR_STATES


def frame() -> pd.DataFrame:
    rows = []
    for day in range(12):
        row = {
            "county": "00001",
            "day": day,
            "population_size": 100_000,
            "ground_truth": day + 1,
            "school_treatment": day % 2,
            "occ_treatment": (day + 1) % 2,
        }
        for index, scenario in enumerate((FACTUAL_SCENARIO, *COUNTERFACTUAL_SCENARIOS)):
            row[scenario] = float(day + index + 1)
            for state_index, state in enumerate(SEIR_STATES):
                row[f"{state}_{scenario}"] = float(day + index + state_index) / 100.0
        for column in AGE_COLS:
            row[column] = 10.0
        for column in MOBILITY_COLS:
            row[column] = 2.0
        rows.append(row)
    return pd.DataFrame(rows)


class EpiCFMultiPolicyTests(unittest.TestCase):
    def test_scenario_indicators_cover_three_counterfactual_actions(self) -> None:
        self.assertEqual(scenario_indicators("CF-F"), (1.0, 0.0))
        self.assertEqual(scenario_indicators("F-CF"), (0.0, 1.0))
        self.assertEqual(scenario_indicators("CF-CF"), (1.0, 1.0))

    def test_raw_array_has_declared_feature_dimension(self) -> None:
        source = frame()
        factual = raw_multi_arrays(source, "F-F")
        school_cf = raw_multi_arrays(source, "CF-F")
        occupation_cf = raw_multi_arrays(source, "F-CF")
        combined = raw_multi_arrays(source, "CF-CF")
        self.assertEqual(combined.shape, (12, len(multi_variable_names())))
        names = multi_variable_names()
        school_index = names.index("school_treatment")
        occupation_index = names.index("occupation_treatment")
        np.testing.assert_array_equal(
            school_cf[:, school_index], 1.0 - factual[:, school_index]
        )
        np.testing.assert_array_equal(
            school_cf[:, occupation_index], factual[:, occupation_index]
        )
        np.testing.assert_array_equal(
            occupation_cf[:, school_index], factual[:, school_index]
        )
        np.testing.assert_array_equal(
            occupation_cf[:, occupation_index], 1.0 - factual[:, occupation_index]
        )
        np.testing.assert_array_equal(
            combined[:, school_index], 1.0 - factual[:, school_index]
        )
        np.testing.assert_array_equal(
            combined[:, occupation_index], 1.0 - factual[:, occupation_index]
        )

    def test_each_anchor_yields_three_policy_queries(self) -> None:
        data = frame()
        mean, std = fit_multi_normalizer(data, ["00001"])
        arrays = build_multi_county_arrays(data, ["00001"], mean, std)
        instances = make_multi_instances(arrays, anchors=[4], horizon=3)
        self.assertEqual(len(instances), 3)
        self.assertEqual(
            {instance.trap for instance in instances},
            {
                "epicf_multi_cf_f",
                "epicf_multi_f_cf",
                "epicf_multi_cf_cf",
            },
        )
        combined = next(
            instance for instance in instances if instance.trap == "epicf_multi_cf_cf"
        )
        self.assertGreaterEqual(combined.intervention.target, 0)
        self.assertEqual(combined.intervention.value, 2.0)


if __name__ == "__main__":
    unittest.main()
