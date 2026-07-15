from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from active_search_ens import ens_order
from honest_affine_completion import (
    HonestAnchorPlan,
    choose_precision_relative_anchor,
    fit_affine_ridge,
    honest_anchor_ens_order,
    predict_affine_ridge,
)
from interfere_n53_data import CLAIM_THRESHOLD, false_claim
from prefix_extendible_group_search import exact_group_kcenter, quota_bounds
from uncertainty_coverage_herding import adaptive_uncertainty_coverage_order


BUDGETS = (20, 40, 60, 80)
EFFICIENCY = 0.8
HISTORICAL_BUDGETS = {20, 40}
ADAPTIVE_STRATEGIES = {
    "honest_affine_ens",
    "ens",
    "failure_mass_herding",
}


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


def _main_results(run_dir: Path, reader: str) -> list[Path]:
    pattern = re.compile(rf"^n53_u\d+_{re.escape(reader)}_s\d+\.json$")
    return sorted(
        path
        for path in (run_dir / "results").glob("*.json")
        if pattern.match(path.name)
    )


def _n55_selections(
    n55_run: Path, reader: str, outer_unit: int, model_seed: int
) -> dict[int, tuple[int, ...]]:
    path = n55_run / "results" / f"n55_u{outer_unit}_{reader}_s{model_seed}.json"
    if not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    selections = payload["runs"][0]["selections"]
    return {
        int(row["budget"]): tuple(int(index) for index in row["selected_indices"])
        for row in selections
        if int(row["budget"]) in HISTORICAL_BUDGETS
    }


def _n53_cp_selections(payload: Mapping[str, Any]) -> dict[int, tuple[int, ...]]:
    return {
        int(row["budget"]): tuple(int(index) for index in row["selected_indices"])
        for row in payload["selections"]
        if str(row["strategy"]) == "cp_ens"
        and int(row["repeat"]) == 0
        and int(row["budget"]) in HISTORICAL_BUDGETS
    }


def _metrics(
    predicted_effect: np.ndarray,
    test_z_pred: np.ndarray,
    test_z_true: np.ndarray,
    test_groups: np.ndarray,
) -> dict[str, float]:
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    truth = np.asarray(test_z_true, dtype=np.float64).mean(axis=1)
    false = np.asarray(
        [
            false_claim(float(target), float(value), CLAIM_THRESHOLD)
            for target, value in zip(truth, prediction)
        ],
        dtype=float,
    )
    corrected = np.asarray(test_z_pred, dtype=np.float64) + (
        prediction - np.asarray(test_z_pred).mean(axis=1)
    )[:, None]
    return {
        "false_claim_rate": float(false.mean()),
        "worst_group_false_claim_rate": float(
            max(
                false[test_groups == group].mean()
                for group in np.unique(test_groups)
            )
        ),
        "mean_absolute_effect_error": float(np.mean(np.abs(prediction - truth))),
        "shifted_trajectory_rmse": float(
            np.sqrt(np.mean((corrected - np.asarray(test_z_true)) ** 2))
        ),
    }


def _group_violations(
    selected: Sequence[int], groups: np.ndarray, budget: int
) -> tuple[dict[str, int], int]:
    lower, upper = quota_bounds(groups, int(budget))
    counts = Counter(groups[list(selected)].tolist())
    violations = sum(
        not int(lower[group]) <= counts[group] <= int(upper[group]) for group in lower
    )
    return {str(group): int(counts[group]) for group in lower}, int(violations)


def _fit_prediction(
    plan: HonestAnchorPlan,
    arrays: Mapping[str, np.ndarray],
    training_indices: Sequence[int],
) -> np.ndarray:
    model = fit_affine_ridge(
        plan.feature_map,
        arrays["pool_predicted_effect"],
        arrays["pool_generators"],
        arrays["pool_true_effect"],
        training_indices,
        alpha=1.0,
    )
    prediction = predict_affine_ridge(
        model,
        plan.feature_map,
        arrays["test_predicted_effect"],
        arrays["test_generators"],
    )
    if not np.all(np.isfinite(prediction)):
        raise RuntimeError("shared-affine correction produced nonfinite predictions")
    return prediction


def _selection_methods(
    arrays: Mapping[str, np.ndarray],
    budget: int,
    plan: HonestAnchorPlan,
    historical_cp: Mapping[int, tuple[int, ...]],
    historical_n55: Mapping[int, tuple[int, ...]],
) -> tuple[dict[str, tuple[int, ...]], dict[str, Any]]:
    development_search = arrays["development_search"]
    development_labels = arrays["development_labels"]
    pool_search = arrays["pool_search"]
    pool_labels = arrays["pool_labels"]
    groups = arrays["pool_generators"]

    honest = honest_anchor_ens_order(
        development_search,
        development_labels,
        pool_search,
        pool_labels,
        groups,
        plan.anchor.indices,
        budget,
        neighbors=25,
        prior=1.0,
    )
    unconstrained = tuple(
        int(index)
        for index in ens_order(
            development_search,
            development_labels,
            pool_search,
            pool_labels,
            budget,
            candidate_limit=0,
            neighbors=25,
            prior=1.0,
        )[:budget]
    )
    lower, upper = quota_bounds(groups, int(budget))
    kcenter = exact_group_kcenter(
        arrays["pool_coverage"],
        groups,
        int(budget),
        lower,
        upper,
        reference_features=arrays["pool_coverage"],
        backend="cp_sat",
        time_limit=30.0,
        random_seed=0,
    )
    if kcenter.status != "OPTIMAL" or kcenter.witness is None:
        raise RuntimeError(f"N58 exact group k-center failed: {kcenter.status}")
    herding = adaptive_uncertainty_coverage_order(
        development_search,
        development_labels,
        arrays["development_coverage"],
        pool_search,
        pool_labels,
        arrays["pool_coverage"],
        int(budget),
        mode="failure_mass",
        neighbors=25,
        prior=1.0,
    )
    methods: dict[str, tuple[int, ...]] = {
        "honest_affine_ens": tuple(int(index) for index in honest.order),
        "static_affine_d": tuple(int(index) for index in plan.full_design.indices),
        "ens": unconstrained,
        "group_kcenter": tuple(int(index) for index in kcenter.witness),
        "failure_mass_herding": tuple(int(index) for index in herding.order),
    }
    if budget in historical_cp:
        methods["historical_cp_ens"] = historical_cp[budget]
    if budget in historical_n55:
        methods["historical_partition_cp_ens"] = historical_n55[budget]
    details = {
        "honest": honest,
        "kcenter_status": kcenter.status,
        "kcenter_radius": kcenter.radius,
    }
    return methods, details


def _hidden_label_check(
    arrays: Mapping[str, np.ndarray],
    budget: int,
    plan: HonestAnchorPlan,
    strategy: str,
    selected: Sequence[int],
) -> int:
    if strategy not in ADAPTIVE_STRATEGIES:
        return 0
    changed = np.asarray(arrays["pool_labels"], dtype=int).copy()
    unqueried = np.setdiff1d(np.arange(len(changed)), np.asarray(selected, dtype=int))
    changed[unqueried] = 1 - changed[unqueried]
    if strategy == "honest_affine_ens":
        repeated = honest_anchor_ens_order(
            arrays["development_search"],
            arrays["development_labels"],
            arrays["pool_search"],
            changed,
            arrays["pool_generators"],
            plan.anchor.indices,
            budget,
            neighbors=25,
            prior=1.0,
        ).order
    elif strategy == "ens":
        repeated = ens_order(
            arrays["development_search"],
            arrays["development_labels"],
            arrays["pool_search"],
            changed,
            budget,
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
            budget,
            mode="failure_mass",
            neighbors=25,
            prior=1.0,
        ).order
    return int(tuple(int(index) for index in repeated) != tuple(selected))


def evaluate_cell(
    arrays: Mapping[str, np.ndarray],
    historical: Mapping[str, Any],
    historical_n55: Mapping[int, tuple[int, ...]],
    reader: str,
    outer_unit: int,
    model_seed: int,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    infrastructure = Counter()
    historical_cp = _n53_cp_selections(historical)
    reference_prediction = np.concatenate(
        [arrays["pool_predicted_effect"], arrays["test_predicted_effect"]]
    )
    reference_groups = np.concatenate(
        [arrays["pool_generators"], arrays["test_generators"]]
    )

    for budget in BUDGETS:
        print(
            f"n58 reader={reader} outer_unit={outer_unit} seed={model_seed} B={budget}",
            flush=True,
        )
        plan = choose_precision_relative_anchor(
            arrays["pool_predicted_effect"],
            arrays["pool_generators"],
            reference_prediction,
            reference_groups,
            budget,
            efficiency=EFFICIENCY,
            ridge_lambda=1.0,
        )
        methods, details = _selection_methods(
            arrays, budget, plan, historical_cp, historical_n55
        )
        for strategy, selected in methods.items():
            if len(selected) != budget or len(set(selected)) != budget:
                raise RuntimeError(f"invalid {strategy} selection at B={budget}")
            hidden_violation = _hidden_label_check(
                arrays, budget, plan, strategy, selected
            )
            infrastructure["hidden_label_invariance_violations"] += hidden_violation
            group_counts, group_violations = _group_violations(
                selected, arrays["pool_generators"], budget
            )
            if strategy in {"honest_affine_ens", "static_affine_d", "group_kcenter"}:
                infrastructure["certified_group_violations"] += group_violations
            discoveries = int(
                arrays["pool_labels"][np.asarray(selected, dtype=int)].sum()
            )
            readouts: list[tuple[str, Sequence[int]]]
            if strategy == "honest_affine_ens":
                readouts = [
                    ("anchor_only", plan.anchor.indices),
                    ("all_selected_biased_ablation", selected),
                ]
            else:
                readouts = [("all_selected", selected)]
            for readout, training_indices in readouts:
                prediction = _fit_prediction(plan, arrays, training_indices)
                metrics = _metrics(
                    prediction,
                    arrays["test_z_pred"],
                    arrays["test_z_true"],
                    arrays["test_generators"],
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
                        "correction_label_count": len(training_indices),
                        "anchor_size": plan.anchor.size,
                        "adaptive_slots": budget - plan.anchor.size,
                        "discoveries": discoveries,
                        "group_violations": group_violations,
                        "hidden_label_invariance_violation": hidden_violation,
                        **metrics,
                    }
                )
            selections.append(
                {
                    "reader": reader,
                    "outer_unit": outer_unit,
                    "model_seed": model_seed,
                    "budget": budget,
                    "strategy": strategy,
                    "selected_indices": selected,
                    "selected_keys": arrays["pool_keys"][list(selected)],
                    "group_counts": group_counts,
                    "group_violations": group_violations,
                    "hidden_label_invariance_violation": hidden_violation,
                }
            )

        anchor_prediction = _fit_prediction(plan, arrays, plan.anchor.indices)
        changed_effect = np.asarray(arrays["pool_true_effect"], dtype=float).copy()
        non_anchor = np.setdiff1d(
            np.arange(len(changed_effect)), np.asarray(plan.anchor.indices, dtype=int)
        )
        changed_effect[non_anchor] += 1_000_000.0
        changed_arrays = dict(arrays)
        changed_arrays["pool_true_effect"] = changed_effect
        repeated_anchor_prediction = _fit_prediction(
            plan, changed_arrays, plan.anchor.indices
        )
        anchor_outcome_violation = int(
            not np.allclose(anchor_prediction, repeated_anchor_prediction)
        )
        infrastructure["anchor_nonmember_outcome_violations"] += anchor_outcome_violation
        honest = details["honest"]
        prefix_violations = int(
            sum(not value for value in honest.prefix_completion_verified)
        )
        infrastructure["prefix_completion_violations"] += prefix_violations
        selections.append(
            {
                "reader": reader,
                "outer_unit": outer_unit,
                "model_seed": model_seed,
                "budget": budget,
                "strategy": "_design_telemetry",
                "anchor_indices": plan.anchor.indices,
                "anchor_keys": arrays["pool_keys"][list(plan.anchor.indices)],
                "anchor_size": plan.anchor.size,
                "adaptive_slots": budget - plan.anchor.size,
                "anchor_group_counts": dict(plan.anchor.group_counts),
                "full_design_indices": plan.full_design.indices,
                "full_design_group_counts": dict(plan.full_design.group_counts),
                "anchor_determinant": plan.anchor.determinant,
                "full_determinant": plan.full_design.determinant,
                "anchor_max_ridge_leverage": plan.anchor.max_ridge_leverage,
                "full_max_ridge_leverage": plan.full_design.max_ridge_leverage,
                "risk_ratio": plan.risk_ratio,
                "efficiency": plan.efficiency,
                "prefix_completion_violations": prefix_violations,
                "anchor_nonmember_outcome_violation": anchor_outcome_violation,
            }
        )
    return {
        "schema": "n58-honest-affine-cell-v1",
        "status": "VIEWED_N53_RETROSPECTIVE_ONLY",
        "n54_reserve_opened": False,
        "protocol": {
            "reader": reader,
            "outer_unit": outer_unit,
            "model_seed": model_seed,
            "budgets": BUDGETS,
            "efficiency": EFFICIENCY,
            "ridge_alpha": 1.0,
            "primary_strategy": "honest_affine_ens",
            "primary_readout": "anchor_only",
        },
        "infrastructure": dict(infrastructure),
        "rows": rows,
        "selections": selections,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescomp-run", type=Path, required=True)
    parser.add_argument("--var-run", type=Path, required=True)
    parser.add_argument("--n55-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reader", choices=("rescomp", "var"), required=True)
    parser.add_argument("--outer-unit", type=int, required=True)
    parser.add_argument("--model-seed", type=int, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_dir = args.rescomp_run if args.reader == "rescomp" else args.var_run
    match: tuple[Path, Mapping[str, Any]] | None = None
    for result_path in _main_results(run_dir, args.reader):
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        if (
            int(payload["protocol"]["outer_unit"]) == args.outer_unit
            and int(payload["protocol"]["model_seed"]) == args.model_seed
        ):
            match = (result_path, payload)
            break
    if match is None:
        raise RuntimeError("requested N58 replay cell does not exist")
    result_path, historical = match
    cache_path = (
        run_dir
        / "cache"
        / f"n53_u{args.outer_unit}_{args.reader}_s{args.model_seed}.npz"
    )
    historical_n55 = _n55_selections(
        args.n55_run, args.reader, args.outer_unit, args.model_seed
    )
    with np.load(cache_path, allow_pickle=False) as loaded:
        arrays = {name: loaded[name] for name in loaded.files}
    payload = evaluate_cell(
        arrays,
        historical,
        historical_n55,
        args.reader,
        args.outer_unit,
        args.model_seed,
    )
    payload["input"] = {
        "historical_result": result_path.name,
        "cache": cache_path.name,
        "n55_historical_budgets": sorted(historical_n55),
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
                "infrastructure": payload["infrastructure"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
