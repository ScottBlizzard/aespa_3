from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

from evaluate_epicf_external import (
    AGE_COLS,
    MODEL_STATES,
    MOBILITY_COLS,
    SEIR_STATES,
    EpiCFInstance,
)
from evaluate_representation_probe import make_lagged_windows
from fi_bench import Intervention


FACTUAL_SCENARIO = "F-F"
COUNTERFACTUAL_SCENARIOS = ("CF-F", "F-CF", "CF-CF")
OUTCOME_INDEX = 0


def multi_variable_names() -> List[str]:
    return (
        [
            "sim_cases_per100k_log1p",
            "school_treatment",
            "occupation_treatment",
            "population_log1p",
        ]
        + [f"age_{name}" for name in AGE_COLS]
        + [
            f"mobility_{name.replace('_percent_change_from_baseline', '')}"
            for name in MOBILITY_COLS
        ]
        + [f"seir_{state}" for state in MODEL_STATES]
    )


def load_epicf_multi(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype={"county": str})
    frame = frame.drop_duplicates(["county", "day"], keep="first").copy()
    frame["county"] = frame["county"].str.zfill(5)
    frame = frame.sort_values(["county", "day"]).reset_index(drop=True)
    expected = {
        "county",
        "day",
        "population_size",
        "ground_truth",
        "school_treatment",
        "occ_treatment",
        *AGE_COLS,
        *MOBILITY_COLS,
        FACTUAL_SCENARIO,
        *COUNTERFACTUAL_SCENARIOS,
    }
    expected.update(
        f"{state}_{scenario}"
        for state in SEIR_STATES
        for scenario in (FACTUAL_SCENARIO, *COUNTERFACTUAL_SCENARIOS)
    )
    missing = sorted(expected.difference(frame.columns))
    if missing:
        raise ValueError(f"EpiCF multi-policy file is missing columns: {missing}")
    return frame


def scenario_indicators(scenario: str) -> Tuple[float, float]:
    if scenario not in {FACTUAL_SCENARIO, *COUNTERFACTUAL_SCENARIOS}:
        raise ValueError(f"Unknown EpiCF multi-policy scenario {scenario!r}")
    school, occupation = scenario.split("-")
    return float(school == "CF"), float(occupation == "CF")


def raw_multi_arrays(group: pd.DataFrame, scenario: str) -> np.ndarray:
    group = group.sort_values("day")
    population = group["population_size"].to_numpy(dtype=np.float64)
    per100k = 100_000.0 / population
    school_cf, occupation_cf = scenario_indicators(scenario)
    school = group["school_treatment"].to_numpy(dtype=np.float64)
    occupation = group["occ_treatment"].to_numpy(dtype=np.float64)
    if school_cf:
        school = 1.0 - school
    if occupation_cf:
        occupation = 1.0 - occupation
    pieces = [
        np.log1p(group[scenario].to_numpy(dtype=np.float64) * per100k),
        school,
        occupation,
        np.log1p(population),
    ]
    pieces.extend(group[column].to_numpy(dtype=np.float64) / 100.0 for column in AGE_COLS)
    pieces.extend(
        group[column].to_numpy(dtype=np.float64) / 100.0 for column in MOBILITY_COLS
    )
    pieces.extend(
        group[f"{state}_{scenario}"].to_numpy(dtype=np.float64)
        for state in MODEL_STATES
    )
    return np.column_stack(pieces).astype(np.float32)


def fit_multi_normalizer(
    frame: pd.DataFrame, counties: Sequence[str]
) -> Tuple[np.ndarray, np.ndarray]:
    stacked = np.vstack(
        [
            raw_multi_arrays(frame[frame["county"] == county], FACTUAL_SCENARIO)
            for county in counties
        ]
    )
    mean = stacked.mean(axis=0)
    std = stacked.std(axis=0) + 1e-8
    return mean.astype(np.float32), std.astype(np.float32)


def normalize_multi(
    array: np.ndarray, mean: np.ndarray, std: np.ndarray
) -> np.ndarray:
    return ((array - mean[None, :]) / std[None, :]).astype(np.float32)


def build_multi_county_arrays(
    frame: pd.DataFrame,
    counties: Sequence[str],
    mean: np.ndarray,
    std: np.ndarray,
) -> Dict[str, Dict[str, np.ndarray]]:
    output: Dict[str, Dict[str, np.ndarray]] = {}
    for county in counties:
        group = frame[frame["county"] == county]
        output[county] = {
            scenario: normalize_multi(raw_multi_arrays(group, scenario), mean, std)
            for scenario in (FACTUAL_SCENARIO, *COUNTERFACTUAL_SCENARIOS)
        }
    return output


def build_multi_training_windows(
    arrays: Dict[str, Dict[str, np.ndarray]], lag: int
) -> Tuple[np.ndarray, np.ndarray]:
    windows = [
        make_lagged_windows(scenarios[FACTUAL_SCENARIO], lag)
        for scenarios in arrays.values()
    ]
    return (
        np.concatenate([item[0] for item in windows], axis=0),
        np.concatenate([item[1] for item in windows], axis=0),
    )


def make_multi_instances(
    arrays: Dict[str, Dict[str, np.ndarray]],
    anchors: Sequence[int],
    horizon: int,
) -> List[EpiCFInstance]:
    names = multi_variable_names()
    school_index = names.index("school_treatment")
    occupation_index = names.index("occupation_treatment")
    county_order = {county: index for index, county in enumerate(sorted(arrays))}
    instances: List[EpiCFInstance] = []
    for county, scenarios in arrays.items():
        observed = scenarios[FACTUAL_SCENARIO]
        for scenario_index, scenario in enumerate(COUNTERFACTUAL_SCENARIOS):
            do_series = scenarios[scenario]
            school_cf, occupation_cf = scenario_indicators(scenario)
            if school_cf and occupation_cf:
                target = school_index
                intervention_value = 2.0
            elif school_cf:
                target = school_index
                intervention_value = 1.0
            else:
                target = occupation_index
                intervention_value = 1.0
            for anchor in anchors:
                if anchor + horizon >= len(observed):
                    continue
                seed = county_order[county] * 100_000 + scenario_index * 10_000 + anchor
                instances.append(
                    EpiCFInstance(
                        trap=f"epicf_multi_{scenario.lower().replace('-', '_')}",
                        seed=seed,
                        county=county,
                        anchor_day=anchor,
                        observed=observed,
                        do_series=do_series,
                        intervention=Intervention(
                            target=target,
                            outcome=OUTCOME_INDEX,
                            value=intervention_value,
                            time_index=anchor,
                            description=f"EpiCF multi-policy scenario {scenario}",
                        ),
                        horizon=horizon,
                        variable_names=names,
                        metadata={
                            "external_case": 1.0,
                            "school_counterfactual": school_cf,
                            "occupation_counterfactual": occupation_cf,
                            "multi_policy": 1.0,
                        },
                    )
                )
    return instances
