from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from active_search_ens import ens_order
from dual_score_witness_search import (
    DualScoreWitnessSelection,
    dual_score_witness_order,
    information_certificate,
)
from honest_affine_completion import (
    AffineDesign,
    AffineFeatureMap,
    exact_shared_affine_d_design,
    fit_affine_feature_map,
    fit_affine_ridge,
    predict_affine_ridge,
)
from interfere_n53_data import CLAIM_THRESHOLD, false_claim
from prefix_extendible_group_search import quota_bounds
from uncertainty_coverage_herding import adaptive_uncertainty_coverage_order


BUDGETS = (20, 40, 60, 80)
DIWS_MODES = {
    "diws": "dual",
    "diws_frozen_only": "frozen",
    "diws_current_only": "current",
}
ADAPTIVE_REPLAY = set(DIWS_MODES)


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_jsonable(item) for item in value]
    return value


def _certificate_dict(certificate) -> dict[str, Any]:
    return {
        "determinant": certificate.determinant,
        "d_efficiency": certificate.d_efficiency,
        "max_ridge_leverage": certificate.max_ridge_leverage,
        "g_risk_ratio": certificate.g_risk_ratio,
        "group_counts": dict(certificate.group_counts),
        "passed": certificate.passed,
    }


def _metrics(
    predicted_effect: np.ndarray,
    arrays: Mapping[str, np.ndarray],
) -> dict[str, float]:
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    truth = np.asarray(arrays["test_true_effect"], dtype=np.float64)
    test_groups = np.asarray(arrays["test_generators"])
    false = np.asarray(
        [
            false_claim(float(target), float(value), CLAIM_THRESHOLD)
            for target, value in zip(truth, prediction)
        ],
        dtype=float,
    )
    corrected = np.asarray(arrays["test_z_pred"], dtype=np.float64) + (
        prediction - np.asarray(arrays["test_z_pred"]).mean(axis=1)
    )[:, None]
    metrics = {
        "false_claim_rate": float(false.mean()),
        "worst_group_false_claim_rate": float(
            max(false[test_groups == group].mean() for group in np.unique(test_groups))
        ),
        "mean_absolute_effect_error": float(np.mean(np.abs(prediction - truth))),
        "shifted_trajectory_rmse": float(
            np.sqrt(
                np.mean(
                    (corrected - np.asarray(arrays["test_z_true"], dtype=np.float64))
                    ** 2
                )
            )
        ),
    }
    if not all(np.isfinite(value) for value in metrics.values()):
        raise RuntimeError("nonfinite N59B correction metric")
    return metrics


def _ridge_prediction(
    feature_map: AffineFeatureMap,
    arrays: Mapping[str, np.ndarray],
    selected: Sequence[int],
) -> np.ndarray:
    model = fit_affine_ridge(
        feature_map,
        arrays["pool_predicted_effect"],
        arrays["pool_generators"],
        arrays["pool_true_effect"],
        selected,
        alpha=1.0,
    )
    return predict_affine_ridge(
        model,
        feature_map,
        arrays["test_predicted_effect"],
        arrays["test_generators"],
    )


def _w_ridge_prediction(
    feature_map: AffineFeatureMap,
    arrays: Mapping[str, np.ndarray],
    selected_order: Sequence[int],
) -> np.ndarray:
    pool_features = feature_map.transform(
        arrays["pool_predicted_effect"], arrays["pool_generators"]
    )
    test_features = feature_map.transform(
        arrays["test_predicted_effect"], arrays["test_generators"]
    )
    indices = np.asarray(tuple(int(index) for index in selected_order), dtype=int)
    matrix = pool_features[indices]
    response = np.asarray(arrays["pool_true_effect"], dtype=np.float64)[indices]
    initial = np.linalg.solve(
        matrix.T @ matrix + np.eye(matrix.shape[1]), matrix.T @ response
    )
    residual_operator = np.eye(matrix.shape[1], dtype=np.float64)
    columns = []
    for row in matrix:
        column = residual_operator @ row / (1.0 + float(row @ row))
        columns.append(column)
        residual_operator = residual_operator - np.outer(column, row)
    whitening = np.column_stack(columns)
    coefficient = initial + whitening @ (response - matrix @ initial)
    prediction = test_features @ coefficient
    if not np.all(np.isfinite(prediction)):
        raise RuntimeError("nonfinite W-Ridge diagnostic")
    return prediction


def _n58_payload(
    n58_run: Path, reader: str, outer_unit: int, model_seed: int
) -> Mapping[str, Any]:
    path = n58_run / "results" / f"n58_u{outer_unit}_{reader}_s{model_seed}.json"
    if not path.exists():
        raise RuntimeError(f"missing immutable N58 selection file {path.name}")
    return json.loads(path.read_text(encoding="utf-8"))


def _n58_selections(
    payload: Mapping[str, Any],
) -> dict[tuple[int, str], tuple[int, ...]]:
    return {
        (int(row["budget"]), str(row["strategy"])): tuple(
            int(index) for index in row["selected_indices"]
        )
        for row in payload["selections"]
        if row["strategy"]
        in {
            "honest_affine_ens",
            "ens",
            "group_kcenter",
            "failure_mass_herding",
        }
    }


def _validate_n58_inherited_checks(payload: Mapping[str, Any]) -> None:
    required = {
        (budget, strategy)
        for budget in BUDGETS
        for strategy in (
            "honest_affine_ens",
            "ens",
            "group_kcenter",
            "failure_mass_herding",
        )
    }
    observed = set()
    for row in payload["selections"]:
        key = (int(row["budget"]), str(row["strategy"]))
        if key not in required:
            continue
        observed.add(key)
        if int(row["hidden_label_invariance_violation"]) != 0:
            raise RuntimeError(f"inherited N58 hidden-label check failed for {key}")
        if int(row["group_violations"]) != 0 and row["strategy"] in {
            "honest_affine_ens",
            "group_kcenter",
        }:
            raise RuntimeError(f"inherited N58 group check failed for {key}")
    if observed != required:
        raise RuntimeError("inherited N58 baseline/check matrix is incomplete")


def _full_design(
    arrays: Mapping[str, np.ndarray], budget: int
) -> tuple[AffineFeatureMap, AffineDesign, np.ndarray, np.ndarray]:
    feature_map = fit_affine_feature_map(
        arrays["pool_predicted_effect"], arrays["pool_generators"]
    )
    reference_prediction = np.concatenate(
        [arrays["pool_predicted_effect"], arrays["test_predicted_effect"]]
    )
    reference_groups = np.concatenate(
        [arrays["pool_generators"], arrays["test_generators"]]
    )
    lower, upper = quota_bounds(arrays["pool_generators"], int(budget))
    design = exact_shared_affine_d_design(
        arrays["pool_predicted_effect"],
        arrays["pool_generators"],
        int(budget),
        lower,
        upper,
        feature_map,
        reference_prediction,
        reference_groups,
        ridge_lambda=1.0,
    )
    pool_features = feature_map.transform(
        arrays["pool_predicted_effect"], arrays["pool_generators"]
    )
    reference_features = feature_map.transform(reference_prediction, reference_groups)
    return feature_map, design, pool_features, reference_features


def _run_diws(
    arrays: Mapping[str, np.ndarray],
    design: AffineDesign,
    pool_features: np.ndarray,
    reference_features: np.ndarray,
    budget: int,
    mode: str,
    pool_labels: np.ndarray | None = None,
) -> DualScoreWitnessSelection:
    return dual_score_witness_order(
        arrays["development_search"],
        arrays["development_labels"],
        arrays["pool_search"],
        arrays["pool_labels"] if pool_labels is None else pool_labels,
        pool_features,
        reference_features,
        arrays["pool_generators"],
        design.indices,
        int(budget),
        minimum_d_efficiency=0.8,
        maximum_g_risk_ratio=1.25,
        ridge_lambda=1.0,
        neighbors=25,
        prior=1.0,
        dominance_mode=mode,
    )


def _group_record(
    selected: Sequence[int], groups: np.ndarray, budget: int
) -> tuple[dict[str, int], int]:
    lower, upper = quota_bounds(groups, int(budget))
    counts = Counter(np.asarray(groups)[list(selected)].tolist())
    violations = sum(
        not int(lower[group]) <= counts[group] <= int(upper[group]) for group in lower
    )
    return {str(group): int(counts[group]) for group in lower}, int(violations)


def _diws_integrity(
    selection: DualScoreWitnessSelection,
    pool_features: np.ndarray,
    reference_features: np.ndarray,
    groups: np.ndarray,
) -> Counter:
    failures = Counter()
    baseline = selection.initial_certificate
    initial_counts = dict(baseline.group_counts)
    prefix: list[int] = []
    for step in selection.steps:
        prefix.append(step.chosen)
        recomputed = information_certificate(
            pool_features,
            reference_features,
            groups,
            step.witness,
            baseline_determinant=baseline.determinant,
            baseline_max_ridge_leverage=baseline.max_ridge_leverage,
            minimum_d_efficiency=0.8,
            maximum_g_risk_ratio=1.25,
            ridge_lambda=1.0,
        )
        failures["prefix_witness_violations"] += int(
            not set(prefix).issubset(step.witness)
            or not step.prefix_completion_verified
        )
        failures["d_efficiency_violations"] += int(
            recomputed.d_efficiency + 1e-12 < 0.8
        )
        failures["g_risk_violations"] += int(recomputed.g_risk_ratio > 1.25 + 1e-12)
        failures["static_group_count_violations"] += int(
            dict(recomputed.group_counts) != initial_counts
        )
        if step.exchange is not None:
            accepted = step.exchange.certificate
            failures["exchange_recheck_violations"] += int(
                not recomputed.passed
                or not np.isclose(
                    recomputed.determinant, accepted.determinant, rtol=1e-9, atol=1e-9
                )
                or not np.isclose(
                    recomputed.max_ridge_leverage,
                    accepted.max_ridge_leverage,
                    rtol=1e-9,
                    atol=1e-9,
                )
            )
    failures["terminal_witness_violations"] += int(
        set(selection.order) != set(selection.final_witness)
        or not selection.final_certificate.passed
    )
    return failures


def _compact_diws(
    strategy: str, budget: int, selection: DualScoreWitnessSelection
) -> dict[str, Any]:
    steps = []
    for step in selection.steps:
        exchange = None
        if step.exchange is not None:
            exchange = {
                "incoming": step.exchange.incoming,
                "outgoing": step.exchange.outgoing,
                "frozen_gain": step.exchange.frozen_gain,
                "current_gain": step.exchange.current_gain,
                "certificate": _certificate_dict(step.exchange.certificate),
            }
        steps.append(
            {
                "step": step.step,
                "chosen": step.chosen,
                "exchange": exchange,
                "dominance_pair_count": step.dominance_pair_count,
                "certified_pair_count": step.certified_pair_count,
                "prefix_completion_verified": step.prefix_completion_verified,
            }
        )
    return {
        "strategy": strategy,
        "budget": budget,
        "selected_indices": selection.order,
        "initial_witness": selection.initial_witness,
        "final_witness": selection.final_witness,
        "initial_certificate": _certificate_dict(selection.initial_certificate),
        "final_certificate": _certificate_dict(selection.final_certificate),
        "exchange_count": sum(step.exchange is not None for step in selection.steps),
        "steps": steps,
    }


def _selection_methods(
    arrays: Mapping[str, np.ndarray],
    n58: Mapping[tuple[int, str], tuple[int, ...]],
    budget: int,
    design: AffineDesign,
    pool_features: np.ndarray,
    reference_features: np.ndarray,
) -> tuple[dict[str, tuple[int, ...]], dict[str, DualScoreWitnessSelection]]:
    diws = {
        strategy: _run_diws(
            arrays,
            design,
            pool_features,
            reference_features,
            budget,
            mode,
        )
        for strategy, mode in DIWS_MODES.items()
    }
    methods = {
        **{strategy: result.order for strategy, result in diws.items()},
        "static_affine_d": design.indices,
        "ens": n58[(int(budget), "ens")],
        "group_kcenter": n58[(int(budget), "group_kcenter")],
        "failure_mass_herding": n58[(int(budget), "failure_mass_herding")],
        "n58_honest_affine_ens": n58[(int(budget), "honest_affine_ens")],
    }
    return methods, diws


def _hidden_label_violation(
    strategy: str,
    selected: Sequence[int],
    arrays: Mapping[str, np.ndarray],
    budget: int,
    design: AffineDesign,
    pool_features: np.ndarray,
    reference_features: np.ndarray,
) -> int:
    if strategy not in ADAPTIVE_REPLAY:
        return 0
    changed = np.asarray(arrays["pool_labels"], dtype=int).copy()
    unqueried = np.setdiff1d(np.arange(len(changed)), np.asarray(selected, dtype=int))
    changed[unqueried] = 1 - changed[unqueried]
    if strategy in DIWS_MODES:
        repeated = _run_diws(
            arrays,
            design,
            pool_features,
            reference_features,
            budget,
            DIWS_MODES[strategy],
            changed,
        ).order
    elif strategy == "ens":
        repeated = ens_order(
            arrays["development_search"],
            arrays["development_labels"],
            arrays["pool_search"],
            changed,
            int(budget),
            candidate_limit=0,
            neighbors=25,
            prior=1.0,
        )[:budget]
    else:
        repeated = adaptive_uncertainty_coverage_order(
            arrays["development_search"],
            arrays["development_labels"],
            arrays["development_coverage"],
            arrays["pool_search"],
            changed,
            arrays["pool_coverage"],
            int(budget),
            mode="failure_mass",
            neighbors=25,
            prior=1.0,
        ).order
    return int(tuple(int(index) for index in repeated) != tuple(selected))


def evaluate_cell(
    arrays: Mapping[str, np.ndarray],
    n58_payload: Mapping[str, Any],
    reader: str,
    outer_unit: int,
    model_seed: int,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    infrastructure = Counter()
    _validate_n58_inherited_checks(n58_payload)
    n58 = _n58_selections(n58_payload)
    for budget in BUDGETS:
        print(
            f"n59b reader={reader} outer_unit={outer_unit} seed={model_seed} B={budget}",
            flush=True,
        )
        feature_map, design, pool_features, reference_features = _full_design(
            arrays, budget
        )
        methods, diws_results = _selection_methods(
            arrays, n58, budget, design, pool_features, reference_features
        )
        static_counts, _ = _group_record(
            design.indices, arrays["pool_generators"], budget
        )
        for strategy, selected in methods.items():
            if len(selected) != budget or len(set(selected)) != budget:
                raise RuntimeError(f"invalid N59B {strategy} selection at B={budget}")
            hidden = _hidden_label_violation(
                strategy,
                selected,
                arrays,
                budget,
                design,
                pool_features,
                reference_features,
            )
            infrastructure["hidden_label_invariance_violations"] += hidden
            group_counts, group_violations = _group_record(
                selected, arrays["pool_generators"], budget
            )
            if strategy in set(DIWS_MODES) | {"static_affine_d", "group_kcenter"}:
                infrastructure["certified_group_violations"] += group_violations
            exchange_count = 0
            d_efficiency = None
            g_risk_ratio = None
            if strategy in DIWS_MODES:
                result = diws_results[strategy]
                checks = _diws_integrity(
                    result,
                    pool_features,
                    reference_features,
                    arrays["pool_generators"],
                )
                infrastructure.update(checks)
                exchange_count = sum(step.exchange is not None for step in result.steps)
                d_efficiency = result.final_certificate.d_efficiency
                g_risk_ratio = result.final_certificate.g_risk_ratio
                infrastructure["static_group_count_violations"] += int(
                    group_counts != static_counts
                )
                record = _compact_diws(strategy, budget, result)
            else:
                record = {
                    "strategy": strategy,
                    "budget": budget,
                    "selected_indices": selected,
                }
            discoveries = int(
                np.asarray(arrays["pool_labels"], dtype=int)[list(selected)].sum()
            )
            readouts = ["affine_ridge"]
            if strategy in {"diws", "static_affine_d"}:
                readouts.append("w_ridge_diagnostic")
            for readout in readouts:
                prediction = (
                    _ridge_prediction(feature_map, arrays, selected)
                    if readout == "affine_ridge"
                    else _w_ridge_prediction(feature_map, arrays, selected)
                )
                rows.append(
                    {
                        "reader": reader,
                        "outer_unit": outer_unit,
                        "model_seed": model_seed,
                        "budget": budget,
                        "strategy": strategy,
                        "readout": readout,
                        "selected_size": len(selected),
                        "correction_label_count": len(selected),
                        "discoveries": discoveries,
                        "exchange_count": exchange_count,
                        "d_efficiency": d_efficiency,
                        "g_risk_ratio": g_risk_ratio,
                        "group_violations": group_violations,
                        "hidden_label_invariance_violation": hidden,
                        **_metrics(prediction, arrays),
                    }
                )
            record.update(
                {
                    "reader": reader,
                    "outer_unit": outer_unit,
                    "model_seed": model_seed,
                    "selected_keys": arrays["pool_keys"][list(selected)],
                    "group_counts": group_counts,
                    "group_violations": group_violations,
                    "hidden_label_invariance_violation": hidden,
                }
            )
            selections.append(record)
    return {
        "schema": "n59b-diws-cell-v1",
        "status": "VIEWED_N53_RETROSPECTIVE_ONLY",
        "n54_reserve_opened": False,
        "protocol": {
            "reader": reader,
            "outer_unit": outer_unit,
            "model_seed": model_seed,
            "budgets": BUDGETS,
            "primary_strategy": "diws",
            "primary_readout": "affine_ridge",
            "minimum_d_efficiency": 0.8,
            "maximum_g_risk_ratio": 1.25,
            "ridge_alpha": 1.0,
            "neighbors": 25,
            "prior": 1.0,
        },
        "infrastructure": dict(infrastructure),
        "rows": rows,
        "selections": selections,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescomp-run", type=Path, required=True)
    parser.add_argument("--var-run", type=Path, required=True)
    parser.add_argument("--n58-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reader", choices=("rescomp", "var"), required=True)
    parser.add_argument("--outer-unit", type=int, required=True)
    parser.add_argument("--model-seed", type=int, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run = args.rescomp_run if args.reader == "rescomp" else args.var_run
    cache = (
        run
        / "cache"
        / f"n53_u{args.outer_unit}_{args.reader}_s{args.model_seed}.npz"
    )
    if not cache.exists():
        raise RuntimeError(f"requested N53 cache does not exist: {cache.name}")
    with np.load(cache, allow_pickle=False) as loaded:
        arrays = {name: loaded[name] for name in loaded.files}
    n58 = _n58_payload(
        args.n58_run, args.reader, args.outer_unit, args.model_seed
    )
    payload = evaluate_cell(
        arrays, n58, args.reader, args.outer_unit, args.model_seed
    )
    payload["input"] = {
        "cache": cache.name,
        "n58_selection": f"n58_u{args.outer_unit}_{args.reader}_s{args.model_seed}.json",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(_jsonable(payload), indent=2, sort_keys=True), encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "output": str(args.output),
                "rows": len(payload["rows"]),
                "selections": len(payload["selections"]),
                "infrastructure": payload["infrastructure"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
