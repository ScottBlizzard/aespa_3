from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from honest_affine_completion import fit_affine_feature_map  # noqa: E402
from interfere_n53_data import CLAIM_THRESHOLD, false_claim  # noqa: E402


BUDGETS = (20, 40, 60, 80)
STRATEGIES = ("honest_affine_ens", "static_affine_d")
ALL_SELECTED_READOUTS = (
    "all_selected_ridge",
    "all_selected_ols",
    "w_ridge",
    "w_ols",
)
RISK_TOLERANCE = 0.02


@dataclass(frozen=True)
class LinearFit:
    coefficient: np.ndarray
    rank: int
    condition_number: float
    residual_operator_fro: float
    trace_wwt: float


def _ridge_coefficient(
    features: np.ndarray, targets: np.ndarray, alpha: float = 1.0
) -> np.ndarray:
    matrix = np.asarray(features, dtype=np.float64)
    response = np.asarray(targets, dtype=np.float64)
    information = matrix.T @ matrix + float(alpha) * np.eye(matrix.shape[1])
    return np.linalg.solve(information, matrix.T @ response)


def _ols_coefficient(features: np.ndarray, targets: np.ndarray) -> np.ndarray:
    coefficient, _, _, _ = np.linalg.lstsq(
        np.asarray(features, dtype=np.float64),
        np.asarray(targets, dtype=np.float64),
        rcond=None,
    )
    return coefficient


def fit_linear_reader(
    features: np.ndarray,
    targets: np.ndarray,
    *,
    base: str,
    decorrelate: bool,
    ridge_alpha: float = 1.0,
    decorrelation_lambda: float = 1.0,
) -> LinearFit:
    matrix = np.asarray(features, dtype=np.float64)
    response = np.asarray(targets, dtype=np.float64)
    if matrix.ndim != 2 or response.shape != (len(matrix),):
        raise ValueError("features and targets must be aligned")
    if not len(matrix) or not np.all(np.isfinite(matrix)) or not np.all(
        np.isfinite(response)
    ):
        raise ValueError("reader inputs must be nonempty and finite")
    if base not in {"ridge", "ols"}:
        raise ValueError("base must be 'ridge' or 'ols'")
    if ridge_alpha <= 0 or decorrelation_lambda <= 0:
        raise ValueError("regularization constants must be positive")

    rank = int(np.linalg.matrix_rank(matrix))
    condition_number = float(np.linalg.cond(matrix))
    if base == "ridge":
        initial = _ridge_coefficient(matrix, response, ridge_alpha)
    else:
        initial = _ols_coefficient(matrix, response)

    dimension = matrix.shape[1]
    if not decorrelate:
        return LinearFit(
            coefficient=initial,
            rank=rank,
            condition_number=condition_number,
            residual_operator_fro=float("nan"),
            trace_wwt=float("nan"),
        )

    residual_operator = np.eye(dimension, dtype=np.float64)
    columns: list[np.ndarray] = []
    for row in matrix:
        column = residual_operator @ row / (
            float(decorrelation_lambda) + float(row @ row)
        )
        columns.append(column)
        residual_operator = residual_operator - np.outer(column, row)
    whitening = np.column_stack(columns)
    coefficient = initial + whitening @ (response - matrix @ initial)
    return LinearFit(
        coefficient=coefficient,
        rank=rank,
        condition_number=condition_number,
        residual_operator_fro=float(np.linalg.norm(residual_operator, ord="fro")),
        trace_wwt=float(np.sum(np.square(whitening))),
    )


def selection_swap_record(
    candidate: Sequence[int],
    static: Sequence[int],
    labels: np.ndarray,
    predicted_effect: np.ndarray,
    groups: np.ndarray,
    leverage: np.ndarray,
) -> dict[str, Any]:
    candidate_set = set(int(index) for index in candidate)
    static_set = set(int(index) for index in static)
    if len(candidate_set) != len(candidate) or len(static_set) != len(static):
        raise ValueError("selections must contain unique indices")
    if len(candidate_set) != len(static_set):
        raise ValueError("swap decomposition requires equal-size selections")
    candidate_only = tuple(sorted(candidate_set - static_set))
    static_only = tuple(sorted(static_set - candidate_set))
    if len(candidate_only) != len(static_only):
        raise RuntimeError("set differences must have equal cardinality")

    outcomes = np.asarray(labels, dtype=int)
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    group_values = np.asarray(groups)
    leverage_values = np.asarray(leverage, dtype=np.float64)

    def _side(indices: tuple[int, ...], prefix: str) -> dict[str, Any]:
        if not indices:
            return {
                f"{prefix}_count": 0,
                f"{prefix}_discoveries": 0,
                f"{prefix}_failure_rate": float("nan"),
                f"{prefix}_mean_abs_predicted_effect": float("nan"),
                f"{prefix}_mean_static_leverage": float("nan"),
                f"{prefix}_max_static_leverage": float("nan"),
                f"{prefix}_group_counts": "{}",
            }
        selected = np.asarray(indices, dtype=int)
        counts = Counter(str(value) for value in group_values[selected].tolist())
        return {
            f"{prefix}_count": len(indices),
            f"{prefix}_discoveries": int(outcomes[selected].sum()),
            f"{prefix}_failure_rate": float(outcomes[selected].mean()),
            f"{prefix}_mean_abs_predicted_effect": float(
                np.mean(np.abs(prediction[selected]))
            ),
            f"{prefix}_mean_static_leverage": float(
                np.mean(leverage_values[selected])
            ),
            f"{prefix}_max_static_leverage": float(
                np.max(leverage_values[selected])
            ),
            f"{prefix}_group_counts": json.dumps(
                dict(sorted(counts.items())), sort_keys=True
            ),
        }

    record = {
        "overlap_count": len(candidate_set & static_set),
        **_side(candidate_only, "candidate_only"),
        **_side(static_only, "static_only"),
    }
    record["candidate_minus_static_discoveries"] = int(
        record["candidate_only_discoveries"] - record["static_only_discoveries"]
    )
    record["candidate_minus_static_failure_rate"] = float(
        record["candidate_only_failure_rate"] - record["static_only_failure_rate"]
    )
    return record


def _effect_metrics(
    prediction: np.ndarray,
    arrays: Mapping[str, np.ndarray],
) -> dict[str, float]:
    predicted = np.asarray(prediction, dtype=np.float64)
    truth = np.asarray(arrays["test_true_effect"], dtype=np.float64)
    groups = np.asarray(arrays["test_generators"])
    false = np.asarray(
        [
            false_claim(float(target), float(value), CLAIM_THRESHOLD)
            for target, value in zip(truth, predicted)
        ],
        dtype=float,
    )
    corrected = np.asarray(arrays["test_z_pred"], dtype=np.float64) + (
        predicted - np.asarray(arrays["test_z_pred"]).mean(axis=1)
    )[:, None]
    return {
        "false_claim_rate": float(false.mean()),
        "worst_group_false_claim_rate": float(
            max(false[groups == group].mean() for group in np.unique(groups))
        ),
        "mean_absolute_effect_error": float(np.mean(np.abs(predicted - truth))),
        "shifted_trajectory_rmse": float(
            np.sqrt(
                np.mean(
                    (corrected - np.asarray(arrays["test_z_true"], dtype=np.float64))
                    ** 2
                )
            )
        ),
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write empty table {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _selection_maps(payload: Mapping[str, Any]) -> tuple[dict[tuple[int, str], tuple[int, ...]], dict[int, tuple[int, ...]]]:
    selections: dict[tuple[int, str], tuple[int, ...]] = {}
    anchors: dict[int, tuple[int, ...]] = {}
    for row in payload["selections"]:
        budget = int(row["budget"])
        strategy = str(row["strategy"])
        if strategy == "_design_telemetry":
            anchors[budget] = tuple(int(index) for index in row["anchor_indices"])
        elif strategy in STRATEGIES:
            selections[(budget, strategy)] = tuple(
                int(index) for index in row["selected_indices"]
            )
    return selections, anchors


def _readout_spec(readout: str) -> tuple[str, bool]:
    if readout == "all_selected_ridge":
        return "ridge", False
    if readout == "all_selected_ols":
        return "ols", False
    if readout == "w_ridge":
        return "ridge", True
    if readout == "w_ols":
        return "ols", True
    raise ValueError(f"unknown readout {readout!r}")


def _evaluate_cell(
    payload: Mapping[str, Any], arrays: Mapping[str, np.ndarray]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    reader = str(payload["protocol"]["reader"])
    outer_unit = int(payload["protocol"]["outer_unit"])
    model_seed = int(payload["protocol"]["model_seed"])
    selections, anchors = _selection_maps(payload)
    feature_map = fit_affine_feature_map(
        arrays["pool_predicted_effect"], arrays["pool_generators"]
    )
    pool_features = feature_map.transform(
        arrays["pool_predicted_effect"], arrays["pool_generators"]
    )
    test_features = feature_map.transform(
        arrays["test_predicted_effect"], arrays["test_generators"]
    )
    targets = np.asarray(arrays["pool_true_effect"], dtype=np.float64)

    reader_rows: list[dict[str, Any]] = []
    swap_rows: list[dict[str, Any]] = []
    for budget in BUDGETS:
        for strategy in STRATEGIES:
            selected = selections[(budget, strategy)]
            readouts = list(ALL_SELECTED_READOUTS)
            if strategy == "honest_affine_ens":
                readouts.insert(0, "anchor_ridge")
            for readout in readouts:
                training = anchors[budget] if readout == "anchor_ridge" else selected
                if readout == "anchor_ridge":
                    base, decorrelate = "ridge", False
                else:
                    base, decorrelate = _readout_spec(readout)
                indices = np.asarray(training, dtype=int)
                fit = fit_linear_reader(
                    pool_features[indices],
                    targets[indices],
                    base=base,
                    decorrelate=decorrelate,
                    ridge_alpha=1.0,
                    decorrelation_lambda=1.0,
                )
                prediction = test_features @ fit.coefficient
                if not np.all(np.isfinite(prediction)):
                    raise RuntimeError("nonfinite N59A correction prediction")
                reader_rows.append(
                    {
                        "reader": reader,
                        "outer_unit": outer_unit,
                        "model_seed": model_seed,
                        "budget": budget,
                        "strategy": strategy,
                        "readout": readout,
                        "training_size": len(training),
                        "rank": fit.rank,
                        "condition_number": fit.condition_number,
                        "residual_operator_fro": fit.residual_operator_fro,
                        "trace_wwt": fit.trace_wwt,
                        **_effect_metrics(prediction, arrays),
                    }
                )

        candidate = selections[(budget, "honest_affine_ens")]
        static = selections[(budget, "static_affine_d")]
        static_matrix = pool_features[np.asarray(static, dtype=int)]
        information = np.eye(pool_features.shape[1]) + static_matrix.T @ static_matrix
        solved = np.linalg.solve(information, pool_features.T).T
        leverage = np.einsum("ij,ij->i", pool_features, solved)
        swap_rows.append(
            {
                "reader": reader,
                "outer_unit": outer_unit,
                "model_seed": model_seed,
                "budget": budget,
                **selection_swap_record(
                    candidate,
                    static,
                    arrays["pool_labels"],
                    arrays["pool_predicted_effect"],
                    arrays["pool_generators"],
                    leverage,
                ),
            }
        )
    return reader_rows, swap_rows


def _mean_summary(
    rows: Sequence[Mapping[str, Any]], keys: Sequence[str], metrics: Sequence[str]
) -> list[dict[str, Any]]:
    grouped: dict[tuple[Any, ...], list[Mapping[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[tuple(row[key] for key in keys)].append(row)
    output: list[dict[str, Any]] = []
    for group_key in sorted(grouped, key=lambda value: tuple(map(str, value))):
        members = grouped[group_key]
        record = {key: value for key, value in zip(keys, group_key)}
        record["cell_count"] = len(members)
        for metric in metrics:
            values = np.asarray([float(row[metric]) for row in members], dtype=float)
            finite = values[np.isfinite(values)]
            record[metric] = float(np.mean(finite)) if len(finite) else float("nan")
        output.append(record)
    return output


def _correction_diagnosis(summary: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    indexed = {
        (str(row["reader"]), int(row["budget"]), str(row["strategy"]), str(row["readout"])): row
        for row in summary
    }
    diagnosis: dict[str, Any] = {}
    for readout in ALL_SELECTED_READOUTS:
        cells: list[dict[str, Any]] = []
        passes = True
        for reader in ("rescomp", "var"):
            for budget in BUDGETS:
                candidate = indexed[(reader, budget, "honest_affine_ens", readout)]
                static = indexed[(reader, budget, "static_affine_d", readout)]
                differences = {
                    metric: float(candidate[metric]) - float(static[metric])
                    for metric in (
                        "false_claim_rate",
                        "worst_group_false_claim_rate",
                        "mean_absolute_effect_error",
                    )
                }
                cell_pass = bool(
                    differences["false_claim_rate"] <= RISK_TOLERANCE
                    and differences["worst_group_false_claim_rate"]
                    <= RISK_TOLERANCE
                    and differences["mean_absolute_effect_error"] <= 0.0
                )
                passes = passes and cell_pass
                cells.append(
                    {
                        "reader": reader,
                        "budget": budget,
                        **differences,
                        "pass": cell_pass,
                    }
                )
        diagnosis[readout] = {"all_reader_budget_pass": bool(passes), "cells": cells}
    diagnosis["w_uniquely_actionable"] = bool(
        (
            diagnosis["w_ridge"]["all_reader_budget_pass"]
            or diagnosis["w_ols"]["all_reader_budget_pass"]
        )
        and not diagnosis["all_selected_ridge"]["all_reader_budget_pass"]
        and not diagnosis["all_selected_ols"]["all_reader_budget_pass"]
    )
    return diagnosis


def _markdown(
    correction: Mapping[str, Any],
    reader_summary: Sequence[Mapping[str, Any]],
    swap_summary: Sequence[Mapping[str, Any]],
    recommendation: str,
) -> str:
    indexed = {
        (str(row["reader"]), int(row["budget"]), str(row["strategy"]), str(row["readout"])): row
        for row in reader_summary
    }
    lines = [
        "# N59A Estimation--Selection Failure Decomposition",
        "",
        "Status: viewed-N53 diagnosis only; no fresh data authorized.",
        "",
        "## Candidate Minus Static Effect MAE",
        "",
        "| Reader | Readout | B20 | B40 | B60 | B80 | All gates |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for reader in ("rescomp", "var"):
        for readout in ALL_SELECTED_READOUTS:
            differences = []
            for budget in BUDGETS:
                candidate = indexed[(reader, budget, "honest_affine_ens", readout)]
                static = indexed[(reader, budget, "static_affine_d", readout)]
                differences.append(
                    float(candidate["mean_absolute_effect_error"])
                    - float(static["mean_absolute_effect_error"])
                )
            all_pass = correction[readout]["all_reader_budget_pass"]
            lines.append(
                f"| {reader} | {readout} | "
                + " | ".join(f"{value:+.3f}" for value in differences)
                + f" | {all_pass} |"
            )
    lines.extend(
        [
            "",
            "## Selection Swaps",
            "",
            "| Reader | B | Swaps | Candidate-only failure rate | Static-only failure rate | Discovery difference |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in swap_summary:
        lines.append(
            "| {reader} | {budget} | {candidate_only_count:.2f} | "
            "{candidate_only_failure_rate:.3f} | {static_only_failure_rate:.3f} | "
            "{candidate_minus_static_discoveries:+.3f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            f"`{recommendation}`",
            "",
            "N59A is diagnostic. No row rescues N58 or opens the old N54 reserve.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescomp-run", type=Path, required=True)
    parser.add_argument("--var-run", type=Path, required=True)
    parser.add_argument("--n58-run", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    files = sorted((args.n58_run / "results").glob("n58_u*_*.json"))
    if len(files) != 19:
        raise RuntimeError(f"expected 19 N58 cells, found {len(files)}")
    reader_rows: list[dict[str, Any]] = []
    swap_rows: list[dict[str, Any]] = []
    inputs: list[dict[str, Any]] = []
    for path in files:
        payload = json.loads(path.read_text(encoding="utf-8"))
        reader = str(payload["protocol"]["reader"])
        run = args.rescomp_run if reader == "rescomp" else args.var_run
        cache = run / "cache" / str(payload["input"]["cache"])
        with np.load(cache, allow_pickle=False) as loaded:
            arrays = {name: loaded[name] for name in loaded.files}
        current_readers, current_swaps = _evaluate_cell(payload, arrays)
        reader_rows.extend(current_readers)
        swap_rows.extend(current_swaps)
        inputs.append(
            {
                "selection_file": path.name,
                "selection_sha256": _sha256(path),
                "cache_file": cache.name,
                "cache_sha256": _sha256(cache),
            }
        )

    reader_metrics = (
        "training_size",
        "rank",
        "condition_number",
        "residual_operator_fro",
        "trace_wwt",
        "false_claim_rate",
        "worst_group_false_claim_rate",
        "mean_absolute_effect_error",
        "shifted_trajectory_rmse",
    )
    reader_summary = _mean_summary(
        reader_rows,
        ("reader", "budget", "strategy", "readout"),
        reader_metrics,
    )
    swap_metrics = tuple(
        key
        for key in swap_rows[0]
        if key not in {"reader", "outer_unit", "model_seed", "budget"}
        and not key.endswith("group_counts")
    )
    swap_summary = _mean_summary(
        swap_rows,
        ("reader", "budget"),
        swap_metrics,
    )
    correction = _correction_diagnosis(reader_summary)
    var_swaps = [row for row in swap_summary if row["reader"] == "var"]
    static_alignment_failure = bool(
        all(float(row["candidate_minus_static_discoveries"]) < 0 for row in var_swaps)
    )
    ridge_or_ols_pass = bool(
        correction["all_selected_ridge"]["all_reader_budget_pass"]
        or correction["all_selected_ols"]["all_reader_budget_pass"]
    )
    if static_alignment_failure and correction["w_uniquely_actionable"]:
        recommendation = "N59B_JOINT_INFORMATION_COMPLETION_AND_W_BASELINE"
    elif static_alignment_failure and ridge_or_ols_pass:
        recommendation = "N59B_INFORMATION_COMPLETION_WITH_W_AS_BASELINE"
    elif static_alignment_failure:
        recommendation = "PIVOT_BOTH_ESTIMATOR_AND_SELECTOR"
    elif correction["w_uniquely_actionable"]:
        recommendation = "PIVOT_ESTIMATOR_WITH_W_BASELINE"
    else:
        recommendation = "PIVOT_REPRESENTATION_OR_COMPOSITION"

    decision = {
        "schema": "n59a-failure-decomposition-v1",
        "status": "VIEWED_N53_DIAGNOSTIC_ONLY",
        "fresh_data_authorized": False,
        "old_n54_reserve_authorized": False,
        "correction_diagnosis": correction,
        "static_design_discovery_alignment_failure_on_var": static_alignment_failure,
        "recommendation": recommendation,
        "inputs": inputs,
    }
    prefix = args.output_prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    _write_csv(prefix.with_name(prefix.name + "_readers.csv"), reader_summary)
    _write_csv(prefix.with_name(prefix.name + "_swaps.csv"), swap_rows)
    prefix.with_suffix(".json").write_text(
        json.dumps(decision, indent=2, sort_keys=True), encoding="utf-8"
    )
    prefix.with_suffix(".md").write_text(
        _markdown(correction, reader_summary, swap_summary, recommendation),
        encoding="utf-8",
    )
    print(json.dumps({"recommendation": recommendation, "rows": len(reader_rows), "swaps": len(swap_rows)}, sort_keys=True))


if __name__ == "__main__":
    main()
