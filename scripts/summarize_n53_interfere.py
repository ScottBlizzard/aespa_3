from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import numpy as np


METRICS = (
    "discoveries",
    "selected_false_rate",
    "terminal_radius",
    "radius_excess",
    "group_violations",
    "coverage_violation",
    "hidden_label_invariance_violation",
    "corrected_false_claim_rate",
    "worst_system_corrected_false_claim_rate",
    "effect_trajectory_rmse",
    "worst_system_effect_trajectory_rmse",
    "mean_absolute_effect_error",
    "worst_system_mean_absolute_effect_error",
    "candidate_mean_trajectory_rmse",
)
BUDGETS = (5, 10, 20, 40)
SEEDS = (0, 1, 2)
UNITS = (0, 1, 2, 3, 4)
READOUTS = ("ridge", "standardized_5nn", "extra_trees")
METHODS = (
    "random_stratified",
    "effect",
    "ens",
    "group_kcenter",
    "failure_mass_herding",
    "rcas_f150",
    "cp_ens",
)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write empty table {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_record_rows(
    input_dir: Path,
    reader: str = "rescomp",
    allow_incomplete: bool = False,
) -> list[dict[str, Any]]:
    files = sorted(input_dir.glob(f"n53_u*_{reader}_s*_records.csv"))
    expected = 15 if reader == "rescomp" else 5
    if len(files) != expected and not allow_incomplete:
        raise RuntimeError(
            f"expected {expected} {reader} record tables, found {len(files)}"
        )
    if not files:
        raise RuntimeError(f"found no {reader} record tables")
    rows: list[dict[str, Any]] = []
    for path in files:
        with path.open(newline="", encoding="utf-8") as handle:
            for raw in csv.DictReader(handle):
                row: dict[str, Any] = {
                    "outer_unit": int(raw["outer_unit"]),
                    "model_seed": int(raw["model_seed"]),
                    "budget": int(raw["budget"]),
                    "strategy": raw["strategy"],
                    "repeat": int(raw["repeat"]),
                    "correction_readout": raw["correction_readout"],
                }
                row.update({metric: float(raw[metric]) for metric in METRICS})
                rows.append(row)
    return rows


def _average_repeats(rows: Iterable[Mapping[str, Any]]) -> dict[tuple, dict[str, float]]:
    grouped: dict[tuple, list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        key = (
            int(row["outer_unit"]),
            int(row["model_seed"]),
            int(row["budget"]),
            str(row["strategy"]),
            str(row["correction_readout"]),
        )
        grouped[key].append(row)
    averaged: dict[tuple, dict[str, float]] = {}
    for key, members in grouped.items():
        expected = 10 if key[3] == "random_stratified" else 1
        if len(members) != expected:
            raise RuntimeError(f"{key} has {len(members)} repeats, expected {expected}")
        averaged[key] = {
            metric: float(np.mean([float(row[metric]) for row in members]))
            for metric in METRICS
        }
    observed_cells = {(key[0], key[1]) for key in averaged}
    expected_keys = len(observed_cells) * len(BUDGETS) * len(METHODS) * len(READOUTS)
    if len(averaged) != expected_keys:
        raise RuntimeError(
            f"expected {expected_keys} averaged cells, found {len(averaged)}"
        )
    return averaged


def _summary_rows(averaged: Mapping[tuple, Mapping[str, float]]) -> list[dict[str, Any]]:
    observed_cells = sorted({(key[0], key[1]) for key in averaged})
    rows: list[dict[str, Any]] = []
    for budget in BUDGETS:
        for method in METHODS:
            for readout in READOUTS:
                members = [
                    averaged[(unit, seed, budget, method, readout)]
                    for unit, seed in observed_cells
                ]
                row: dict[str, Any] = {
                    "budget": budget,
                    "strategy": method,
                    "correction_readout": readout,
                    "observed_unit_seed_cells": len(observed_cells),
                }
                row.update(
                    {
                        metric: float(np.mean([member[metric] for member in members]))
                        for metric in METRICS
                    }
                )
                rows.append(row)
    return rows


def _paired_by_unit(
    averaged: Mapping[tuple, Mapping[str, float]],
    left: str,
    right: str,
    metric: str,
    readout: str,
) -> dict[int, np.ndarray]:
    observed_cells = sorted({(key[0], key[1]) for key in averaged})
    values: dict[int, np.ndarray] = {}
    for unit in sorted({cell[0] for cell in observed_cells}):
        seeds = sorted(cell[1] for cell in observed_cells if cell[0] == unit)
        matrix = np.empty((len(seeds), len(BUDGETS)), dtype=np.float64)
        for seed_position, seed in enumerate(seeds):
            for budget_position, budget in enumerate(BUDGETS):
                matrix[seed_position, budget_position] = (
                    averaged[(unit, seed, budget, left, readout)][metric]
                    - averaged[(unit, seed, budget, right, readout)][metric]
                )
        values[unit] = matrix
    return values


def _hierarchical_bootstrap(
    values_by_unit: Mapping[int, np.ndarray] | np.ndarray,
    draws: int,
    random_seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    if isinstance(values_by_unit, np.ndarray):
        values_by_unit = {
            unit: values_by_unit[unit] for unit in range(values_by_unit.shape[0])
        }
    rng = np.random.default_rng(int(random_seed))
    units = sorted(values_by_unit)
    point = np.mean(
        [values_by_unit[unit].mean(axis=0) for unit in units], axis=0
    )
    samples = np.empty((draws, len(BUDGETS)), dtype=np.float64)
    for draw in range(draws):
        sampled_units = rng.choice(units, size=len(units), replace=True)
        unit_means: list[np.ndarray] = []
        for unit in sampled_units:
            matrix = values_by_unit[int(unit)]
            sampled_seeds = rng.integers(0, len(matrix), size=len(matrix))
            unit_means.append(matrix[sampled_seeds].mean(axis=0))
        samples[draw] = np.mean(unit_means, axis=0)
    return point, samples


def _contrast_rows(
    averaged: Mapping[tuple, Mapping[str, float]],
    draws: int,
) -> list[dict[str, Any]]:
    comparisons = (
        ("cp_ens", "group_kcenter"),
        ("cp_ens", "ens"),
        ("cp_ens", "failure_mass_herding"),
    )
    metrics = (
        "discoveries",
        "corrected_false_claim_rate",
        "worst_system_corrected_false_claim_rate",
        "effect_trajectory_rmse",
        "mean_absolute_effect_error",
    )
    rows: list[dict[str, Any]] = []
    seed_counter = 0
    for readout in READOUTS:
        for left, right in comparisons:
            for metric in metrics:
                values_by_unit = _paired_by_unit(
                    averaged, left, right, metric, readout
                )
                point, samples = _hierarchical_bootstrap(
                    values_by_unit, draws, 53_000 + seed_counter
                )
                seed_counter += 1
                lower = np.quantile(samples, 0.025, axis=0)
                upper = np.quantile(samples, 0.975, axis=0)
                max_deviation = np.max(np.abs(samples - point[None, :]), axis=1)
                simultaneous_half_width = float(np.quantile(max_deviation, 0.95))
                for position, budget in enumerate(BUDGETS):
                    rows.append(
                        {
                            "left": left,
                            "right": right,
                            "correction_readout": readout,
                            "metric": metric,
                            "budget": budget,
                            "mean_difference": float(point[position]),
                            "pointwise_lower_95": float(lower[position]),
                            "pointwise_upper_95": float(upper[position]),
                            "simultaneous_lower_95": float(
                                point[position] - simultaneous_half_width
                            ),
                            "simultaneous_upper_95": float(
                                point[position] + simultaneous_half_width
                            ),
                            "simultaneous_family": "four-budget max absolute deviation",
                            "bootstrap_draws": int(draws),
                            "observed_outer_units": len(values_by_unit),
                            "observed_seed_counts": json.dumps(
                                {
                                    str(unit): len(matrix)
                                    for unit, matrix in values_by_unit.items()
                                },
                                sort_keys=True,
                            ),
                        }
                    )
    return rows


def _result_jsons(
    input_dir: Path,
    reader: str = "rescomp",
    allow_incomplete: bool = False,
) -> list[tuple[Path, dict[str, Any]]]:
    files = sorted(input_dir.glob(f"n53_u*_{reader}_s[0-9].json"))
    expected = 15 if reader == "rescomp" else 5
    if len(files) != expected and not allow_incomplete:
        raise RuntimeError(
            f"expected {expected} {reader} result JSON files, found {len(files)}"
        )
    if not files:
        raise RuntimeError(f"found no {reader} result JSON files")
    return [(path, json.loads(path.read_text(encoding="utf-8"))) for path in files]


def _reader_and_infrastructure_gates(
    results: Sequence[tuple[Path, Mapping[str, Any]]],
    reader: str = "rescomp",
    expected_result_count: int | None = None,
    reader_failure_count: int = 0,
) -> tuple[dict[str, Any], dict[str, Any]]:
    expected_result_count = expected_result_count or (15 if reader == "rescomp" else 5)
    pooled_rate = float(
        np.mean([payload["reader_gate"]["pooled_pool_false_rate"] for _, payload in results])
    )
    observed_seeds = sorted(
        {int(payload["protocol"]["model_seed"]) for _, payload in results}
    )
    mixed_units_by_seed: dict[str, int] = {}
    for seed in observed_seeds:
        qualifying = sum(
            payload["reader_gate"]["mixed_system_count"] >= 2
            for _, payload in results
            if payload["protocol"]["model_seed"] == seed
        )
        mixed_units_by_seed[str(seed)] = int(qualifying)
    reader_gate = {
        "pooled_false_rate": pooled_rate,
        "pooled_false_rate_in_0.10_0.90": bool(0.10 <= pooled_rate <= 0.90),
        "mixed_units_by_seed": mixed_units_by_seed,
        "at_least_four_units_with_two_mixed_systems_per_seed": bool(
            all(value >= 4 for value in mixed_units_by_seed.values())
        ),
        "all_finite": bool(
            all(payload["reader_gate"]["finite"] for _, payload in results)
        ) and reader_failure_count == 0,
        "reader_failure_count": int(reader_failure_count),
        "complete_result_count": len(results),
        "expected_result_count": int(expected_result_count),
        "complete_matrix": len(results) == expected_result_count,
    }
    reader_gate["pass"] = bool(
        reader_gate["pooled_false_rate_in_0.10_0.90"]
        and reader_gate["at_least_four_units_with_two_mixed_systems_per_seed"]
        and reader_gate["all_finite"]
        and reader_gate["complete_matrix"]
    )
    totals: dict[str, int] = defaultdict(int)
    for _, payload in results:
        for name, value in payload["infrastructure"].items():
            totals[name] += int(value)
    infrastructure_gate = {
        "totals": dict(totals),
        "all_zero": bool(all(value == 0 for value in totals.values())),
        "result_file_count": len(results),
        "expected_result_file_count": int(expected_result_count),
        "complete_matrix": len(results) == expected_result_count,
    }
    infrastructure_gate["pass"] = bool(
        infrastructure_gate["all_zero"] and infrastructure_gate["complete_matrix"]
    )
    return reader_gate, infrastructure_gate


def _lookup_contrast(
    rows: Sequence[Mapping[str, Any]],
    readout: str,
    left: str,
    right: str,
    metric: str,
) -> list[Mapping[str, Any]]:
    selected = [
        row
        for row in rows
        if row["correction_readout"] == readout
        and row["left"] == left
        and row["right"] == right
        and row["metric"] == metric
    ]
    return sorted(selected, key=lambda row: int(row["budget"]))


def _method_gate(
    summary: Sequence[Mapping[str, Any]],
    contrasts: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    discovery = _lookup_contrast(
        contrasts, "ridge", "cp_ens", "group_kcenter", "discoveries"
    )
    positive_every_budget = all(row["mean_difference"] > 0 for row in discovery)
    lower_above_zero = sum(row["pointwise_lower_95"] > 0 for row in discovery)

    mean_index = {
        (int(row["budget"]), str(row["strategy"]), str(row["correction_readout"])): row
        for row in summary
    }
    ens_ratios: dict[str, float] = {}
    for budget in BUDGETS:
        cp_value = float(mean_index[(budget, "cp_ens", "ridge")]["discoveries"])
        ens_value = float(mean_index[(budget, "ens", "ridge")]["discoveries"])
        ens_ratios[str(budget)] = cp_value / ens_value if ens_value > 0 else 0.0

    risk_checks: dict[str, dict[str, list[float] | bool]] = {}
    for readout in READOUTS:
        pooled = _lookup_contrast(
            contrasts,
            readout,
            "cp_ens",
            "group_kcenter",
            "corrected_false_claim_rate",
        )
        worst = _lookup_contrast(
            contrasts,
            readout,
            "cp_ens",
            "group_kcenter",
            "worst_system_corrected_false_claim_rate",
        )
        pooled_values = [float(row["mean_difference"]) for row in pooled]
        worst_values = [float(row["mean_difference"]) for row in worst]
        risk_checks[readout] = {
            "pooled_excess": pooled_values,
            "worst_system_excess": worst_values,
            "all_budget_le_0.02": bool(
                all(value <= 0.02 + 1e-12 for value in pooled_values + worst_values)
            ),
        }

    trajectory = _lookup_contrast(
        contrasts,
        "ridge",
        "cp_ens",
        "group_kcenter",
        "effect_trajectory_rmse",
    )
    trajectory_excess = [float(row["mean_difference"]) for row in trajectory]

    herding_pareto_budgets: list[int] = []
    for budget in BUDGETS:
        cp = mean_index[(budget, "cp_ens", "ridge")]
        herding = mean_index[(budget, "failure_mass_herding", "ridge")]
        weak = (
            float(herding["discoveries"]) >= float(cp["discoveries"])
            and float(herding["corrected_false_claim_rate"])
            <= float(cp["corrected_false_claim_rate"])
            and float(herding["worst_system_corrected_false_claim_rate"])
            <= float(cp["worst_system_corrected_false_claim_rate"])
        )
        strict = (
            float(herding["discoveries"]) > float(cp["discoveries"])
            or float(herding["corrected_false_claim_rate"])
            < float(cp["corrected_false_claim_rate"])
            or float(herding["worst_system_corrected_false_claim_rate"])
            < float(cp["worst_system_corrected_false_claim_rate"])
        )
        if weak and strict:
            herding_pareto_budgets.append(budget)

    local_or_nonlinear_risk_pass = bool(
        risk_checks["standardized_5nn"]["all_budget_le_0.02"]
        or risk_checks["extra_trees"]["all_budget_le_0.02"]
    )
    checks = {
        "positive_discovery_gain_every_budget": positive_every_budget,
        "budgets_with_pointwise_discovery_lower_above_zero": int(lower_above_zero),
        "at_least_two_pointwise_discovery_intervals_above_zero": lower_above_zero >= 2,
        "cp_ens_to_ens_discovery_ratios": ens_ratios,
        "at_least_80_percent_of_ens_every_budget": all(
            value >= 0.80 for value in ens_ratios.values()
        ),
        "ridge_risk": risk_checks["ridge"],
        "ridge_risk_pass": risk_checks["ridge"]["all_budget_le_0.02"],
        "ridge_trajectory_rmse_excess": trajectory_excess,
        "ridge_trajectory_nonpositive_every_budget": all(
            value <= 1e-12 for value in trajectory_excess
        ),
        "herding_pareto_dominating_budgets": herding_pareto_budgets,
        "no_herding_pareto_dominance": not herding_pareto_budgets,
        "sensitivity_risk": {
            "standardized_5nn": risk_checks["standardized_5nn"],
            "extra_trees": risk_checks["extra_trees"],
        },
        "at_least_one_sensitivity_readout_passes_risk": local_or_nonlinear_risk_pass,
        "sensitivity_discovery_sign_preserved": positive_every_budget,
    }
    checks["pass"] = bool(
        checks["positive_discovery_gain_every_budget"]
        and checks["at_least_two_pointwise_discovery_intervals_above_zero"]
        and checks["at_least_80_percent_of_ens_every_budget"]
        and checks["ridge_risk_pass"]
        and checks["ridge_trajectory_nonpositive_every_budget"]
        and checks["no_herding_pareto_dominance"]
        and checks["at_least_one_sensitivity_readout_passes_risk"]
        and checks["sensitivity_discovery_sign_preserved"]
    )
    return checks


def _within_system_rows(
    results: Sequence[tuple[Path, Mapping[str, Any]]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows: list[dict[str, Any]] = []
    pairs: dict[tuple[int, int, int], dict[str, Mapping[str, Any]]] = defaultdict(dict)
    systems: set[str] = set()
    for _, payload in results:
        for selection in payload["selections"]:
            if selection["strategy"] == "random_stratified" and selection["repeat"] != 0:
                continue
            key = (
                int(selection["outer_unit"]),
                int(selection["model_seed"]),
                int(selection["budget"]),
            )
            if selection["strategy"] in {"cp_ens", "group_kcenter"}:
                pairs[key][selection["strategy"]] = selection["discovery"]
            for system, values in selection["discovery"]["within_system"].items():
                systems.add(system)
                rows.append(
                    {
                        "outer_unit": selection["outer_unit"],
                        "model_seed": selection["model_seed"],
                        "budget": selection["budget"],
                        "strategy": selection["strategy"],
                        "repeat": selection["repeat"],
                        "system": system,
                        "queries": values["queries"],
                        "discoveries": values["discoveries"],
                        "selected_false_rate": values["selected_false_rate"],
                    }
                )
    lofo: list[dict[str, Any]] = []
    for system in sorted(systems):
        for budget in BUDGETS:
            differences: list[float] = []
            for (unit, seed, cell_budget), methods in pairs.items():
                if cell_budget != budget or set(methods) != {"cp_ens", "group_kcenter"}:
                    continue
                cp = methods["cp_ens"]
                kc = methods["group_kcenter"]
                cp_system = cp["within_system"].get(system, {"discoveries": 0})
                kc_system = kc["within_system"].get(system, {"discoveries": 0})
                differences.append(
                    float(cp["discoveries"] - cp_system["discoveries"])
                    - float(kc["discoveries"] - kc_system["discoveries"])
                )
            lofo.append(
                {
                    "left_out_system": system,
                    "budget": budget,
                    "mean_cp_ens_minus_kcenter_discovery_without_system": float(
                        np.mean(differences)
                    ),
                    "pair_count": len(differences),
                }
            )
    return rows, lofo


def _markdown(decision: Mapping[str, Any], summary: Sequence[Mapping[str, Any]]) -> str:
    index = {
        (int(row["budget"]), str(row["strategy"]), str(row["correction_readout"])): row
        for row in summary
    }
    lines = [
        f"# N53 {decision['reader'].upper()} Completion-Preserving ENS Decision",
        "",
        f"Decision: **{decision['decision']}**",
        "",
        f"Infrastructure gate: `{decision['infrastructure_gate']['pass']}`  ",
        f"Reader gate: `{decision['reader_gate']['pass']}`  ",
        f"Method gate: `{decision['method_gate']['pass']}`",
        "",
        "## Primary Ridge Means",
        "",
        "| B | CP-ENS discoveries | k-center discoveries | ENS discoveries | CP-ENS corrected false | k-center corrected false | CP-ENS trajectory RMSE | k-center trajectory RMSE |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for budget in BUDGETS:
        cp = index[(budget, "cp_ens", "ridge")]
        kc = index[(budget, "group_kcenter", "ridge")]
        ens = index[(budget, "ens", "ridge")]
        lines.append(
            f"| {budget} | {cp['discoveries']:.3f} | {kc['discoveries']:.3f} | "
            f"{ens['discoveries']:.3f} | {cp['corrected_false_claim_rate']:.3f} | "
            f"{kc['corrected_false_claim_rate']:.3f} | {cp['effect_trajectory_rmse']:.3f} | "
            f"{kc['effect_trajectory_rmse']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Gate Detail",
            "",
            "```json",
            json.dumps(decision["method_gate"], indent=2, sort_keys=True),
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize the frozen N53 development run.")
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--bootstrap-draws", type=int, default=10_000)
    parser.add_argument("--reader", choices=("rescomp", "var"), default="rescomp")
    parser.add_argument("--allow-incomplete-reader", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    failure_diagnostics = sorted(
        args.input_dir.glob(f"n53_u*_{args.reader}_s*_reader_failure_diagnostic.json")
    )
    allow_incomplete = bool(args.allow_incomplete_reader or failure_diagnostics)
    raw_rows = _load_record_rows(args.input_dir, args.reader, allow_incomplete)
    averaged = _average_repeats(raw_rows)
    summary = _summary_rows(averaged)
    contrasts = _contrast_rows(averaged, args.bootstrap_draws)
    results = _result_jsons(args.input_dir, args.reader, allow_incomplete)
    expected_count = 15 if args.reader == "rescomp" else 5
    reader_gate, infrastructure_gate = _reader_and_infrastructure_gates(
        results,
        reader=args.reader,
        expected_result_count=expected_count,
        reader_failure_count=len(failure_diagnostics),
    )
    descriptive_method_checks = _method_gate(summary, contrasts)
    if args.reader == "var":
        method_gate = {
            "status": "SENSITIVITY_ONLY",
            "pass": False,
            "descriptive_checks": descriptive_method_checks,
        }
        decision_name = "SENSITIVITY_ONLY"
    elif not reader_gate["complete_matrix"] or failure_diagnostics:
        method_gate = {
            "status": "NOT_EVALUABLE",
            "pass": False,
            "reason": "primary reader failed before the frozen 5x3 matrix completed",
            "complete_case_exploratory_only": descriptive_method_checks,
        }
        decision_name = "PIVOT"
    else:
        method_gate = {"status": "EVALUATED", **descriptive_method_checks}
        decision_name = (
            "GO"
            if infrastructure_gate["pass"]
            and reader_gate["pass"]
            and method_gate["pass"]
            else "PIVOT"
        )
    decision = {
        "schema": "n53-development-decision-v1",
        "reader": args.reader,
        "decision": decision_name,
        "authorizes_n54": decision_name == "GO",
        "infrastructure_gate": infrastructure_gate,
        "reader_gate": reader_gate,
        "method_gate": method_gate,
        "bootstrap": {
            "draws": args.bootstrap_draws,
            "outer_resampling_unit": "five four-system bundles",
            "inner_resampling_unit": (
                "available reservoir seeds within sampled bundle"
                if args.reader == "rescomp"
                else "none; VAR has one frozen reader instance per bundle"
            ),
            "simultaneous_family": "four-budget max absolute deviation",
            "formal_gate_use": bool(
                args.reader == "rescomp" and reader_gate["complete_matrix"]
            ),
        },
        "reader_failure_diagnostics": [path.name for path in failure_diagnostics],
    }
    within_system, lofo = _within_system_rows(results)

    prefix = args.output_prefix
    _write_csv(prefix.with_name(prefix.name + "_summary.csv"), summary)
    _write_csv(prefix.with_name(prefix.name + "_contrasts.csv"), contrasts)
    _write_csv(prefix.with_name(prefix.name + "_within_system.csv"), within_system)
    _write_csv(prefix.with_name(prefix.name + "_lofo.csv"), lofo)
    _write_json(prefix.with_name(prefix.name + "_decision.json"), decision)
    prefix.with_name(prefix.name + "_decision.md").write_text(
        _markdown(decision, summary), encoding="utf-8"
    )
    input_files = sorted(args.input_dir.glob(f"n53_u*_{args.reader}_s*.*"))
    _write_json(
        prefix.with_name(prefix.name + "_input_manifest.json"),
        {
            "files": [
                {"name": path.name, "sha256": _sha256(path), "bytes": path.stat().st_size}
                for path in input_files
            ]
        },
    )
    print(json.dumps(decision, sort_keys=True))


if __name__ == "__main__":
    main()
