from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


BUDGETS = (20, 40, 60, 80)
PRIMARY = ("diws", "affine_ridge")
METRICS = (
    "selected_size",
    "correction_label_count",
    "discoveries",
    "exchange_count",
    "d_efficiency",
    "g_risk_ratio",
    "group_violations",
    "hidden_label_invariance_violation",
    "false_claim_rate",
    "worst_group_false_claim_rate",
    "mean_absolute_effect_error",
    "shifted_trajectory_rmse",
)
CONTRAST_METRICS = (
    "discoveries",
    "false_claim_rate",
    "worst_group_false_claim_rate",
    "mean_absolute_effect_error",
    "shifted_trajectory_rmse",
)
COMPARATORS = (
    ("static_affine_d", "affine_ridge", "static_affine_d"),
    ("ens", "affine_ridge", "ens"),
    ("group_kcenter", "affine_ridge", "group_kcenter"),
    ("failure_mass_herding", "affine_ridge", "failure_mass_herding"),
    ("n58_honest_affine_ens", "affine_ridge", "n58_honest_affine_ens"),
    ("diws_frozen_only", "affine_ridge", "diws_frozen_only"),
    ("diws_current_only", "affine_ridge", "diws_current_only"),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write empty table {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _load(input_dir: Path) -> tuple[list[dict[str, Any]], list[Path], dict[str, int]]:
    files = sorted(input_dir.glob("n59b_u*_*.json"))
    if len(files) != 19:
        raise RuntimeError(f"expected 19 N59B cell files, found {len(files)}")
    rows: list[dict[str, Any]] = []
    infrastructure: defaultdict[str, int] = defaultdict(int)
    for path in files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("n54_reserve_opened") is not False:
            raise RuntimeError(f"{path.name} opened N54")
        for name, value in payload["infrastructure"].items():
            infrastructure[str(name)] += int(value)
        for raw in payload["rows"]:
            row: dict[str, Any] = {
                "reader": str(raw["reader"]),
                "outer_unit": int(raw["outer_unit"]),
                "model_seed": int(raw["model_seed"]),
                "budget": int(raw["budget"]),
                "strategy": str(raw["strategy"]),
                "readout": str(raw["readout"]),
            }
            for metric in METRICS:
                value = raw.get(metric)
                row[metric] = float(value) if value is not None else float("nan")
            rows.append(row)
    return rows, files, dict(infrastructure)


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
            raise RuntimeError(f"duplicate N59B row {key}")
        indexed[key] = row
    return indexed


def _summary_rows(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    grouped: defaultdict[tuple, list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[
            (
                str(row["reader"]),
                int(row["budget"]),
                str(row["strategy"]),
                str(row["readout"]),
            )
        ].append(row)
    output: list[dict[str, Any]] = []
    for (reader, budget, strategy, readout), members in sorted(grouped.items()):
        record: dict[str, Any] = {
            "reader": reader,
            "budget": budget,
            "strategy": strategy,
            "readout": readout,
            "observed_cell_count": len(members),
        }
        for metric in METRICS:
            values = np.asarray([member[metric] for member in members], dtype=float)
            finite = values[np.isfinite(values)]
            record[metric] = float(np.mean(finite)) if len(finite) else float("nan")
        output.append(record)
    return output


def _paired_by_unit(
    indexed: Mapping[tuple, Mapping[str, Any]],
    reader: str,
    right_strategy: str,
    right_readout: str,
    metric: str,
) -> dict[int, np.ndarray]:
    cells = sorted({(key[1], key[2]) for key in indexed if key[0] == reader})
    output: dict[int, np.ndarray] = {}
    for unit in sorted({cell[0] for cell in cells}):
        seeds = sorted(seed for observed_unit, seed in cells if observed_unit == unit)
        matrix = np.empty((len(seeds), len(BUDGETS)), dtype=np.float64)
        for seed_position, seed in enumerate(seeds):
            for budget_position, budget in enumerate(BUDGETS):
                left = indexed[(reader, unit, seed, budget, PRIMARY[0], PRIMARY[1])]
                right = indexed[
                    (reader, unit, seed, budget, right_strategy, right_readout)
                ]
                matrix[seed_position, budget_position] = float(left[metric]) - float(
                    right[metric]
                )
        output[unit] = matrix
    return output


def _hierarchical_bootstrap(
    values_by_unit: Mapping[int, np.ndarray], draws: int, random_seed: int
) -> tuple[np.ndarray, np.ndarray]:
    units = sorted(values_by_unit)
    point = np.mean(
        [values_by_unit[unit].mean(axis=0) for unit in units], axis=0
    )
    rng = np.random.default_rng(int(random_seed))
    sampled_unit_positions = rng.integers(0, len(units), size=(draws, len(units)))
    samples = np.zeros((draws, len(BUDGETS)), dtype=np.float64)
    for outer_position in range(len(units)):
        sampled_at_position = sampled_unit_positions[:, outer_position]
        for unit_position, unit in enumerate(units):
            draw_indices = np.flatnonzero(sampled_at_position == unit_position)
            if not len(draw_indices):
                continue
            matrix = values_by_unit[unit]
            sampled_seeds = rng.integers(
                0, len(matrix), size=(len(draw_indices), len(matrix))
            )
            samples[draw_indices] += matrix[sampled_seeds].mean(axis=1)
    samples /= len(units)
    return point, samples


def _contrast_rows(
    indexed: Mapping[tuple, Mapping[str, Any]], draws: int
) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    offset = 0
    for reader in ("rescomp", "var"):
        for right_strategy, right_readout, label in COMPARATORS:
            for metric in CONTRAST_METRICS:
                values = _paired_by_unit(
                    indexed, reader, right_strategy, right_readout, metric
                )
                point, samples = _hierarchical_bootstrap(
                    values, draws, 59_000 + offset
                )
                offset += 1
                lower = np.quantile(samples, 0.025, axis=0)
                upper = np.quantile(samples, 0.975, axis=0)
                max_deviation = np.max(np.abs(samples - point[None, :]), axis=1)
                simultaneous_half_width = float(np.quantile(max_deviation, 0.95))
                for position, budget in enumerate(BUDGETS):
                    output.append(
                        {
                            "reader": reader,
                            "left": "diws_affine_ridge",
                            "right": label,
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


def _lookup(
    contrasts: Sequence[Mapping[str, Any]], reader: str, right: str, metric: str
) -> list[Mapping[str, Any]]:
    return sorted(
        (
            row
            for row in contrasts
            if row["reader"] == reader
            and row["right"] == right
            and row["metric"] == metric
        ),
        key=lambda row: int(row["budget"]),
    )


def _reader_gate(
    reader: str,
    summary: Sequence[Mapping[str, Any]],
    contrasts: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    index = {
        (int(row["budget"]), str(row["strategy"]), str(row["readout"])): row
        for row in summary
        if row["reader"] == reader
    }
    discovery = _lookup(contrasts, reader, "static_affine_d", "discoveries")
    discovery_values = [float(row["mean_difference"]) for row in discovery]
    discovery_lower = [float(row["pointwise_lower_95"]) for row in discovery]
    ens_ratios = {}
    for budget in BUDGETS:
        proposed = float(index[(budget, *PRIMARY)]["discoveries"])
        ens = float(index[(budget, "ens", "affine_ridge")]["discoveries"])
        ens_ratios[str(budget)] = proposed / ens if ens > 0 else 0.0

    static_checks = {}
    for metric in (
        "false_claim_rate",
        "worst_group_false_claim_rate",
        "mean_absolute_effect_error",
    ):
        values = [
            float(row["mean_difference"])
            for row in _lookup(contrasts, reader, "static_affine_d", metric)
        ]
        threshold = 0.0 if metric == "mean_absolute_effect_error" else 0.02
        static_checks[metric] = {
            "proposed_minus_static": values,
            "threshold": threshold,
            "pass": all(value <= threshold + 1e-12 for value in values),
        }

    pareto = []
    for budget in BUDGETS:
        proposed = index[(budget, *PRIMARY)]
        for strategy, readout, label in COMPARATORS:
            comparator = index[(budget, strategy, readout)]
            weak = (
                float(comparator["discoveries"]) >= float(proposed["discoveries"])
                and float(comparator["false_claim_rate"])
                <= float(proposed["false_claim_rate"])
                and float(comparator["worst_group_false_claim_rate"])
                <= float(proposed["worst_group_false_claim_rate"])
                and float(comparator["mean_absolute_effect_error"])
                <= float(proposed["mean_absolute_effect_error"])
            )
            strict = (
                float(comparator["discoveries"]) > float(proposed["discoveries"])
                or float(comparator["false_claim_rate"])
                < float(proposed["false_claim_rate"])
                or float(comparator["worst_group_false_claim_rate"])
                < float(proposed["worst_group_false_claim_rate"])
                or float(comparator["mean_absolute_effect_error"])
                < float(proposed["mean_absolute_effect_error"])
            )
            if weak and strict:
                pareto.append({"budget": budget, "baseline": label})

    gate = {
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
        "candidate_to_ens_discovery_ratio": ens_ratios,
        "at_least_80_percent_of_ens_every_budget": all(
            value >= 0.8 for value in ens_ratios.values()
        ),
        "static_comparison": static_checks,
        "pooled_false_risk_pass": static_checks["false_claim_rate"]["pass"],
        "worst_group_false_risk_pass": static_checks[
            "worst_group_false_claim_rate"
        ]["pass"],
        "effect_mae_pass": static_checks["mean_absolute_effect_error"]["pass"],
        "pareto_dominating_baselines": pareto,
        "no_observed_pareto_dominance": not pareto,
    }
    gate["pass"] = bool(
        gate["positive_discovery_gain_every_budget"]
        and gate["at_least_two_pointwise_discovery_intervals_above_zero"]
        and gate["at_least_80_percent_of_ens_every_budget"]
        and gate["pooled_false_risk_pass"]
        and gate["worst_group_false_risk_pass"]
        and gate["effect_mae_pass"]
        and gate["no_observed_pareto_dominance"]
    )
    return gate


def _markdown(decision: Mapping[str, Any], summary: Sequence[Mapping[str, Any]]) -> str:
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
        "# N59B DIWS Retrospective Decision",
        "",
        "This is a viewed-N53 falsification replay. It cannot establish a successful method claim.",
        "",
        f"Recommendation: `{decision['recommendation']}`",
        "",
        "## Primary Means",
        "",
        "| Reader | B | DIWS discoveries | Static | ENS | False risk | Worst risk | Effect MAE | Exchanges | D-eff | G-ratio |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for reader in ("rescomp", "var"):
        for budget in BUDGETS:
            primary = index[(reader, budget, *PRIMARY)]
            static = index[(reader, budget, "static_affine_d", "affine_ridge")]
            ens = index[(reader, budget, "ens", "affine_ridge")]
            lines.append(
                "| {reader} | {budget} | {discoveries:.2f} | {static:.2f} | "
                "{ens:.2f} | {false:.3f} | {worst:.3f} | {mae:.3f} | "
                "{exchanges:.2f} | {deff:.3f} | {grisk:.3f} |".format(
                    reader=reader,
                    budget=budget,
                    discoveries=primary["discoveries"],
                    static=static["discoveries"],
                    ens=ens["discoveries"],
                    false=primary["false_claim_rate"],
                    worst=primary["worst_group_false_claim_rate"],
                    mae=primary["mean_absolute_effect_error"],
                    exchanges=primary["exchange_count"],
                    deff=primary["d_efficiency"],
                    grisk=primary["g_risk_ratio"],
                )
            )
    lines.extend(["", "## Gates", ""])
    for reader, gate in decision["reader_gates"].items():
        lines.append(
            f"- `{reader}`: pass={gate['pass']}; discovery={gate['discovery_gain_over_static']}; "
            f"risk={gate['pooled_false_risk_pass']}/{gate['worst_group_false_risk_pass']}; "
            f"MAE={gate['effect_mae_pass']}; Pareto={gate['no_observed_pareto_dominance']}."
        )
    lines.extend(
        [
            "",
            "The old N54 reserve remains sealed. W-Ridge diagnostics cannot alter this decision.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--bootstrap-draws", type=int, default=10_000)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rows, files, infrastructure_totals = _load(args.input_dir)
    indexed = _index(rows)
    summary = _summary_rows(rows)
    contrasts = _contrast_rows(indexed, int(args.bootstrap_draws))
    infrastructure = {
        "totals": infrastructure_totals,
        "pass": all(value == 0 for value in infrastructure_totals.values()),
    }
    reader_gates = {
        reader: _reader_gate(reader, summary, contrasts)
        for reader in ("rescomp", "var")
    }
    viability = bool(
        infrastructure["pass"] and all(gate["pass"] for gate in reader_gates.values())
    )
    decision = {
        "schema": "n59b-retrospective-decision-v1",
        "status": "VIEWED_N53_RETROSPECTIVE_ONLY",
        "recommendation": (
            "WRITE_FRESH_DEVELOPMENT_PREREGISTRATION"
            if viability
            else "PIVOT_NO_FRESH_DATA"
        ),
        "retrospective_viability_pass": viability,
        "infrastructure_gate": infrastructure,
        "reader_gates": reader_gates,
        "formal_development_gate": {
            "pass": False,
            "status": "NOT_EVALUABLE",
            "reasons": [
                "DIWS was designed from viewed N58/N59A outcomes",
                "the shared-affine representation was selected from viewed N56B sensitivities",
                "ResComp remains 14/15 after the recorded numerical failure",
            ],
        },
        "authorizes_old_n54_reserve": False,
        "authorizes_fresh_confirmation": False,
        "w_ridge_can_rescue_primary": False,
        "bootstrap": {
            "draws": int(args.bootstrap_draws),
            "outer_unit": "four-system bundle",
            "inner_unit": "available reader seed",
            "simultaneous_family": "four-budget max absolute deviation",
        },
    }
    prefix = args.output_prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    _write_csv(prefix.with_name(prefix.name + "_summary.csv"), summary)
    _write_csv(prefix.with_name(prefix.name + "_contrasts.csv"), contrasts)
    prefix.with_name(prefix.name + "_decision.json").write_text(
        json.dumps(decision, indent=2, sort_keys=True), encoding="utf-8"
    )
    prefix.with_name(prefix.name + "_decision.md").write_text(
        _markdown(decision, summary), encoding="utf-8"
    )
    prefix.with_name(prefix.name + "_input_manifest.json").write_text(
        json.dumps(
            {
                "schema": "n59b-input-manifest-v1",
                "files": [
                    {
                        "name": path.name,
                        "bytes": path.stat().st_size,
                        "sha256": _sha256(path),
                    }
                    for path in files
                ],
            },
            indent=2,
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    print(json.dumps(decision, sort_keys=True))


if __name__ == "__main__":
    main()
