from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


BUDGETS = (5, 10, 20, 40)
STRATEGIES = (
    "group_kcenter",
    "cp_ens",
    "ens",
    "failure_mass_herding",
    "partition_static",
    "partition_cp_ens",
)
READOUTS = ("partition_median", "scalar_extra_trees")
METRICS = (
    "discoveries",
    "false_claim_rate",
    "worst_system_false_claim_rate",
    "mean_absolute_effect_error",
    "shifted_trajectory_rmse",
    "support_violations",
    "partition_unsupported_rows",
    "hidden_label_invariance_violation",
)
CONTRAST_METRICS = (
    "discoveries",
    "false_claim_rate",
    "worst_system_false_claim_rate",
    "mean_absolute_effect_error",
    "shifted_trajectory_rmse",
)
COMPARATORS = (
    "partition_static",
    "group_kcenter",
    "ens",
    "failure_mass_herding",
    "cp_ens",
)
PRIMARY_READOUT = "partition_median"
PROPOSED = "partition_cp_ens"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write empty table {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _load(input_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[Path]]:
    files = sorted(input_dir.glob("n55_u*_*.json"))
    if len(files) != 19:
        raise RuntimeError(f"expected 19 N55 cell files, found {len(files)}")
    rows: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    for path in files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("n54_reserve_opened") is not False:
            raise RuntimeError(f"{path.name} opened the N54 reserve")
        runs = payload.get("runs", [])
        if len(runs) != 1:
            raise RuntimeError(f"{path.name} contains {len(runs)} runs")
        run = runs[0]
        for raw in run["rows"]:
            row = {
                "reader": str(raw["reader"]),
                "outer_unit": int(raw["outer_unit"]),
                "model_seed": int(raw["model_seed"]),
                "budget": int(raw["budget"]),
                "strategy": str(raw["strategy"]),
                "readout": str(raw["readout"]),
            }
            row.update({metric: float(raw[metric]) for metric in METRICS})
            rows.append(row)
        for raw in run["selections"]:
            selections.append(
                {
                    "reader": str(raw["reader"]),
                    "outer_unit": int(raw["outer_unit"]),
                    "model_seed": int(raw["model_seed"]),
                    "budget": int(raw["budget"]),
                    "selected_size": len(raw["selected_indices"]),
                    "selected_unique": len(set(raw["selected_indices"])),
                    "initial_status": str(raw["initial_status"]),
                    "support_row_count": int(raw["support_row_count"]),
                    "solver_unknown_count": int(
                        raw.get("solver_status_counts", {}).get("UNKNOWN", 0)
                    ),
                    "hidden_label_invariance_violation": int(
                        raw["hidden_label_invariance_violation"]
                    ),
                }
            )
    return rows, selections, files


def _index(rows: Sequence[Mapping[str, Any]]) -> dict[tuple, Mapping[str, Any]]:
    indexed: dict[tuple, Mapping[str, Any]] = {}
    for row in rows:
        key = (
            str(row["reader"]),
            int(row["outer_unit"]),
            int(row["model_seed"]),
            int(row["budget"]),
            str(row["strategy"]),
            str(row["readout"]),
        )
        if key in indexed:
            raise RuntimeError(f"duplicate result row {key}")
        indexed[key] = row
    for reader in ("rescomp", "var"):
        cells = sorted(
            {
                (int(row["outer_unit"]), int(row["model_seed"]))
                for row in rows
                if row["reader"] == reader
            }
        )
        expected = len(cells) * len(BUDGETS) * len(STRATEGIES) * len(READOUTS)
        observed = sum(key[0] == reader for key in indexed)
        if observed != expected:
            raise RuntimeError(f"{reader} grid has {observed} rows, expected {expected}")
    return indexed


def _summary_rows(
    indexed: Mapping[tuple, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for reader in ("rescomp", "var"):
        cells = sorted({(key[1], key[2]) for key in indexed if key[0] == reader})
        for budget in BUDGETS:
            for strategy in STRATEGIES:
                for readout in READOUTS:
                    members = [
                        indexed[(reader, unit, seed, budget, strategy, readout)]
                        for unit, seed in cells
                    ]
                    row: dict[str, Any] = {
                        "reader": reader,
                        "budget": budget,
                        "strategy": strategy,
                        "readout": readout,
                        "observed_cell_count": len(cells),
                    }
                    row.update(
                        {
                            metric: float(
                                np.mean([float(member[metric]) for member in members])
                            )
                            for metric in METRICS
                        }
                    )
                    output.append(row)
    return output


def _paired_by_unit(
    indexed: Mapping[tuple, Mapping[str, Any]],
    reader: str,
    left: str,
    right: str,
    readout: str,
    metric: str,
) -> dict[int, np.ndarray]:
    cells = sorted({(key[1], key[2]) for key in indexed if key[0] == reader})
    values: dict[int, np.ndarray] = {}
    for unit in sorted({cell[0] for cell in cells}):
        seeds = sorted(seed for observed_unit, seed in cells if observed_unit == unit)
        matrix = np.empty((len(seeds), len(BUDGETS)), dtype=np.float64)
        for seed_position, seed in enumerate(seeds):
            for budget_position, budget in enumerate(BUDGETS):
                matrix[seed_position, budget_position] = float(
                    indexed[(reader, unit, seed, budget, left, readout)][metric]
                ) - float(indexed[(reader, unit, seed, budget, right, readout)][metric])
        values[unit] = matrix
    return values


def _hierarchical_bootstrap(
    values_by_unit: Mapping[int, np.ndarray], draws: int, random_seed: int
) -> tuple[np.ndarray, np.ndarray]:
    units = sorted(values_by_unit)
    if not units:
        raise ValueError("bootstrap requires at least one outer unit")
    point = np.mean(
        [values_by_unit[unit].mean(axis=0) for unit in units], axis=0
    )
    rng = np.random.default_rng(int(random_seed))
    sampled_unit_positions = rng.integers(
        0, len(units), size=(draws, len(units))
    )
    samples = np.zeros((draws, len(BUDGETS)), dtype=np.float64)
    for outer_position in range(len(units)):
        sampled_at_position = sampled_unit_positions[:, outer_position]
        for unit_position, unit in enumerate(units):
            draw_indices = np.flatnonzero(sampled_at_position == unit_position)
            if not len(draw_indices):
                continue
            matrix = values_by_unit[unit]
            sampled_seed_positions = rng.integers(
                0, len(matrix), size=(len(draw_indices), len(matrix))
            )
            samples[draw_indices] += matrix[sampled_seed_positions].mean(axis=1)
    samples /= len(units)
    return point, samples


def _contrast_rows(
    indexed: Mapping[tuple, Mapping[str, Any]], draws: int
) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    random_offset = 0
    for reader in ("rescomp", "var"):
        for readout in READOUTS:
            for right in COMPARATORS:
                for metric in CONTRAST_METRICS:
                    values = _paired_by_unit(
                        indexed, reader, PROPOSED, right, readout, metric
                    )
                    point, samples = _hierarchical_bootstrap(
                        values, draws, 55_000 + random_offset
                    )
                    random_offset += 1
                    lower = np.quantile(samples, 0.025, axis=0)
                    upper = np.quantile(samples, 0.975, axis=0)
                    max_deviation = np.max(np.abs(samples - point[None, :]), axis=1)
                    simultaneous_half_width = float(np.quantile(max_deviation, 0.95))
                    for position, budget in enumerate(BUDGETS):
                        output.append(
                            {
                                "reader": reader,
                                "left": PROPOSED,
                                "right": right,
                                "readout": readout,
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
                                "bootstrap_draws": int(draws),
                                "outer_unit_count": len(values),
                                "seed_counts": json.dumps(
                                    {
                                        str(unit): len(matrix)
                                        for unit, matrix in values.items()
                                    },
                                    sort_keys=True,
                                ),
                            }
                        )
    return output


def _contrast_lookup(
    rows: Sequence[Mapping[str, Any]],
    reader: str,
    right: str,
    metric: str,
    readout: str = PRIMARY_READOUT,
) -> list[Mapping[str, Any]]:
    return sorted(
        (
            row
            for row in rows
            if row["reader"] == reader
            and row["left"] == PROPOSED
            and row["right"] == right
            and row["metric"] == metric
            and row["readout"] == readout
        ),
        key=lambda row: int(row["budget"]),
    )


def _reader_gate(
    reader: str,
    summary: Sequence[Mapping[str, Any]],
    contrasts: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    summary_index = {
        (int(row["budget"]), str(row["strategy"]), str(row["readout"])): row
        for row in summary
        if row["reader"] == reader
    }
    discovery = _contrast_lookup(contrasts, reader, "partition_static", "discoveries")
    discovery_values = [float(row["mean_difference"]) for row in discovery]
    discovery_lower = [float(row["pointwise_lower_95"]) for row in discovery]

    ratios: dict[str, float] = {}
    for budget in BUDGETS:
        proposed = float(
            summary_index[(budget, PROPOSED, PRIMARY_READOUT)]["discoveries"]
        )
        ens = float(summary_index[(budget, "ens", PRIMARY_READOUT)]["discoveries"])
        ratios[str(budget)] = proposed / ens if ens > 0 else 0.0

    risk_checks: dict[str, Any] = {}
    for metric in (
        "false_claim_rate",
        "worst_system_false_claim_rate",
        "mean_absolute_effect_error",
    ):
        rows = _contrast_lookup(contrasts, reader, "partition_static", metric)
        values = [float(row["mean_difference"]) for row in rows]
        threshold = 0.02 if metric != "mean_absolute_effect_error" else 0.0
        risk_checks[metric] = {
            "proposed_minus_static": values,
            "threshold": threshold,
            "all_budgets_pass": bool(
                all(value <= threshold + 1e-12 for value in values)
            ),
        }

    pareto_dominance: list[dict[str, Any]] = []
    for budget in BUDGETS:
        proposed = summary_index[(budget, PROPOSED, PRIMARY_READOUT)]
        for baseline in (
            "partition_static",
            "group_kcenter",
            "failure_mass_herding",
            "cp_ens",
        ):
            comparator = summary_index[(budget, baseline, PRIMARY_READOUT)]
            weak = (
                float(comparator["discoveries"]) >= float(proposed["discoveries"])
                and float(comparator["false_claim_rate"])
                <= float(proposed["false_claim_rate"])
                and float(comparator["worst_system_false_claim_rate"])
                <= float(proposed["worst_system_false_claim_rate"])
                and float(comparator["mean_absolute_effect_error"])
                <= float(proposed["mean_absolute_effect_error"])
            )
            strict = (
                float(comparator["discoveries"]) > float(proposed["discoveries"])
                or float(comparator["false_claim_rate"])
                < float(proposed["false_claim_rate"])
                or float(comparator["worst_system_false_claim_rate"])
                < float(proposed["worst_system_false_claim_rate"])
                or float(comparator["mean_absolute_effect_error"])
                < float(proposed["mean_absolute_effect_error"])
            )
            if weak and strict:
                pareto_dominance.append({"budget": budget, "baseline": baseline})

    checks: dict[str, Any] = {
        "discovery_gain_over_static": discovery_values,
        "positive_discovery_gain_every_budget": all(
            value > 0 for value in discovery_values
        ),
        "pointwise_discovery_lower_95": discovery_lower,
        "budgets_with_pointwise_discovery_lower_above_zero": sum(
            value > 0 for value in discovery_lower
        ),
        "at_least_two_pointwise_discovery_intervals_above_zero": sum(
            value > 0 for value in discovery_lower
        )
        >= 2,
        "proposed_to_ens_discovery_ratio": ratios,
        "at_least_80_percent_of_ens_every_budget": all(
            value >= 0.80 for value in ratios.values()
        ),
        "static_comparison": risk_checks,
        "pooled_false_risk_excess_pass": risk_checks["false_claim_rate"][
            "all_budgets_pass"
        ],
        "worst_false_risk_excess_pass": risk_checks[
            "worst_system_false_claim_rate"
        ]["all_budgets_pass"],
        "effect_mae_excess_pass": risk_checks["mean_absolute_effect_error"][
            "all_budgets_pass"
        ],
        "pareto_dominating_baselines": pareto_dominance,
        "no_observed_pareto_dominance": not pareto_dominance,
    }
    checks["pass"] = bool(
        checks["positive_discovery_gain_every_budget"]
        and checks["at_least_two_pointwise_discovery_intervals_above_zero"]
        and checks["at_least_80_percent_of_ens_every_budget"]
        and checks["pooled_false_risk_excess_pass"]
        and checks["worst_false_risk_excess_pass"]
        and checks["effect_mae_excess_pass"]
        and checks["no_observed_pareto_dominance"]
    )
    return checks


def _infrastructure_gate(
    rows: Sequence[Mapping[str, Any]], selections: Sequence[Mapping[str, Any]]
) -> dict[str, Any]:
    proposed_rows = [row for row in rows if row["strategy"] == PROPOSED]
    totals = {
        "proposed_support_violations": int(
            sum(row["support_violations"] for row in proposed_rows)
        ),
        "proposed_reader_fallbacks": int(
            sum(row["partition_unsupported_rows"] for row in proposed_rows)
        ),
        "hidden_label_invariance_violations": int(
            sum(row["hidden_label_invariance_violation"] for row in proposed_rows)
        ),
        "solver_unknown_states": int(
            sum(row["solver_unknown_count"] for row in selections)
        ),
        "invalid_selection_sizes": int(
            sum(
                row["selected_size"] != row["budget"]
                or row["selected_unique"] != row["budget"]
                for row in selections
            )
        ),
        "unverified_initial_completions": int(
            sum(row["initial_status"] not in {"OPTIMAL", "FEASIBLE"} for row in selections)
        ),
    }
    return {"totals": totals, "pass": all(value == 0 for value in totals.values())}


def _markdown(
    decision: Mapping[str, Any], summary: Sequence[Mapping[str, Any]]
) -> str:
    index = {
        (
            str(row["reader"]),
            int(row["budget"]),
            str(row["strategy"]),
            str(row["readout"]),
        ): row
        for row in summary
    }
    lines = [
        "# N55 Partition-Completion Replay Decision",
        "",
        f"Recommendation: **{decision['recommendation']}**",
        "",
        "This is a retrospective N53 development replay, not a prospective N55 result.",
        "The old N54 reserve remained sealed.",
        "",
    ]
    for reader in ("rescomp", "var"):
        lines.extend(
            [
                f"## {reader.upper()}",
                "",
                "| B | Method | Discoveries | False risk | Worst-system risk | Effect MAE | Support gaps |",
                "|---:|---|---:|---:|---:|---:|---:|",
            ]
        )
        for budget in BUDGETS:
            for strategy in (
                PROPOSED,
                "partition_static",
                "group_kcenter",
                "ens",
                "failure_mass_herding",
            ):
                row = index[(reader, budget, strategy, PRIMARY_READOUT)]
                lines.append(
                    f"| {budget} | {strategy} | {row['discoveries']:.3f} | "
                    f"{row['false_claim_rate']:.3f} | "
                    f"{row['worst_system_false_claim_rate']:.3f} | "
                    f"{row['mean_absolute_effect_error']:.3f} | "
                    f"{row['support_violations']:.3f} |"
                )
        lines.extend(
            [
                "",
                "Gate:",
                "",
                "```json",
                json.dumps(decision["reader_viability_gates"][reader], indent=2, sort_keys=True),
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "## Formal Status",
            "",
            "The formal development gate is not evaluable: ResComp has 14/15 cells after the "
            "pre-existing numerical reader failure, the replay reused N53 outcomes, and the "
            "current static comparator is a feasible completion rather than an optimized "
            "closest-work design baseline.",
            "",
            "No prospective family or sealed reserve is authorized by this replay.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize the frozen N55 retrospective replay.")
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--bootstrap-draws", type=int, default=10_000)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    rows, selections, files = _load(args.input_dir)
    indexed = _index(rows)
    summary = _summary_rows(indexed)
    contrasts = _contrast_rows(indexed, int(args.bootstrap_draws))
    infrastructure = _infrastructure_gate(rows, selections)
    reader_gates = {
        reader: _reader_gate(reader, summary, contrasts)
        for reader in ("rescomp", "var")
    }
    viability_pass = bool(
        infrastructure["pass"] and all(gate["pass"] for gate in reader_gates.values())
    )
    recommendation = (
        "PROCEED_TO_STRONG_BASELINE_AND_FRESH_PROTOCOL"
        if viability_pass
        else "PIVOT_BEFORE_FRESH_DATA"
    )
    decision = {
        "schema": "n55-partition-replay-decision-v1",
        "status": "RETROSPECTIVE_DIAGNOSTIC_ONLY",
        "recommendation": recommendation,
        "retrospective_viability_pass": viability_pass,
        "infrastructure_gate": infrastructure,
        "reader_viability_gates": reader_gates,
        "formal_development_gate": {
            "pass": False,
            "status": "NOT_EVALUABLE",
            "reasons": [
                "reuses N53 development outcomes",
                "ResComp matrix is 14/15 after the recorded numerical reader failure",
                "VAR is a sensitivity reader rather than an independent prospective family",
                "optimized closest-work static correction-design baseline is not yet present",
            ],
        },
        "authorizes_fresh_confirmation": False,
        "authorizes_old_n54_reserve": False,
        "input_cell_counts": {"rescomp": 14, "var": 5},
        "primary_readout": PRIMARY_READOUT,
        "sensitivity_readout": "scalar_extra_trees",
        "bootstrap": {
            "draws": int(args.bootstrap_draws),
            "outer_resampling_unit": "four-system bundle",
            "inner_resampling_unit": "available reader seeds within bundle",
            "intervals": "pointwise percentile and four-budget max-deviation simultaneous",
        },
    }
    prefix = args.output_prefix
    _write_csv(prefix.with_name(prefix.name + "_summary.csv"), summary)
    _write_csv(prefix.with_name(prefix.name + "_contrasts.csv"), contrasts)
    _write_json(prefix.with_name(prefix.name + "_decision.json"), decision)
    prefix.with_name(prefix.name + "_decision.md").write_text(
        _markdown(decision, summary), encoding="utf-8"
    )
    _write_json(
        prefix.with_name(prefix.name + "_input_manifest.json"),
        {
            "schema": "n55-replay-input-manifest-v1",
            "files": [
                {
                    "name": path.name,
                    "bytes": path.stat().st_size,
                    "sha256": _sha256(path),
                }
                for path in files
            ],
        },
    )
    print(json.dumps(decision, sort_keys=True))


if __name__ == "__main__":
    main()
