from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from correction_certified_search import (
    build_partition_support,
    fit_effect_partition,
    partition_median_predict,
    select_completion_preserving_partition_ens,
)
from interfere_n53_data import CLAIM_THRESHOLD, false_claim


BUDGET_CONFIG = {
    5: {"estimators": 2, "max_depth": 2, "min_samples_leaf": 10},
    10: {"estimators": 8, "max_depth": 4, "min_samples_leaf": 10},
    20: {"estimators": 16, "max_depth": 4, "min_samples_leaf": 10},
    40: {"estimators": 16, "max_depth": 4, "min_samples_leaf": 10},
}
REPLAY_STRATEGIES = (
    "group_kcenter",
    "cp_ens",
    "ens",
    "failure_mass_herding",
)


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


def _metrics(
    predicted_effect: np.ndarray,
    test_z_pred: np.ndarray,
    test_z_true: np.ndarray,
    test_generators: np.ndarray,
) -> dict[str, float]:
    truth = np.asarray(test_z_true).mean(axis=1)
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    false = np.asarray(
        [
            false_claim(float(target), float(value), CLAIM_THRESHOLD)
            for target, value in zip(truth, prediction)
        ],
        dtype=float,
    )
    corrected = np.asarray(test_z_pred) + (
        prediction - np.asarray(test_z_pred).mean(axis=1)
    )[:, None]
    return {
        "false_claim_rate": float(false.mean()),
        "worst_system_false_claim_rate": float(
            max(
                false[test_generators == generator].mean()
                for generator in np.unique(test_generators)
            )
        ),
        "mean_absolute_effect_error": float(np.mean(np.abs(prediction - truth))),
        "shifted_trajectory_rmse": float(
            np.sqrt(np.mean((corrected - np.asarray(test_z_true)) ** 2))
        ),
    }


def _extra_trees_effects(
    pool_features: np.ndarray,
    pool_effects: np.ndarray,
    test_features: np.ndarray,
    selected: Sequence[int],
) -> np.ndarray:
    from sklearn.ensemble import ExtraTreesRegressor

    indices = np.asarray(selected, dtype=int)
    model = ExtraTreesRegressor(
        n_estimators=64,
        min_samples_leaf=1,
        max_features=1.0,
        random_state=0,
        n_jobs=1,
    ).fit(pool_features[indices], pool_effects[indices])
    return np.asarray(model.predict(test_features), dtype=np.float64)


def _selection_telemetry(selection: Any) -> dict[str, Any]:
    steps = selection.trajectory.steps
    statuses = Counter(
        status
        for step in steps
        for status, count in step.status_counts
        for _ in range(count)
    )
    return {
        "initial_status": selection.initial_completion.status,
        "initial_witness": selection.initial_completion.witness,
        "support_row_count": int(len(selection.support.coverage)),
        "solver_calls": int(sum(step.solver_calls for step in steps)),
        "solver_status_counts": dict(statuses),
        "solver_wall_time": float(sum(step.solver_wall_time for step in steps)),
        "solver_branches": int(sum(step.solver_branches for step in steps)),
        "solver_conflicts": int(sum(step.solver_conflicts for step in steps)),
    }


def evaluate_run(
    run_dir: Path,
    reader: str,
    outer_unit_filter: int | None = None,
    model_seed_filter: int | None = None,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    infrastructure = Counter()
    result_paths = _main_results(run_dir, reader)
    for result_path in result_paths:
        historical = json.loads(result_path.read_text(encoding="utf-8"))
        protocol = historical["protocol"]
        outer_unit = int(protocol["outer_unit"])
        model_seed = int(protocol["model_seed"])
        if outer_unit_filter is not None and outer_unit != outer_unit_filter:
            continue
        if model_seed_filter is not None and model_seed != model_seed_filter:
            continue
        cache_path = (
            run_dir / "cache" / f"n53_u{outer_unit}_{reader}_s{model_seed}.npz"
        )
        with np.load(cache_path, allow_pickle=False) as arrays:
            historical_selections = {
                (str(row["strategy"]), int(row["budget"])): tuple(
                    int(index) for index in row["selected_indices"]
                )
                for row in historical["selections"]
                if int(row["repeat"]) == 0
            }
            for budget, config in BUDGET_CONFIG.items():
                print(
                    f"n55 reader={reader} outer_unit={outer_unit} "
                    f"model_seed={model_seed} budget={budget}",
                    flush=True,
                )
                partition = fit_effect_partition(
                    arrays["development_coverage"],
                    arrays["development_true_effect"],
                    **config,
                    random_state=0,
                )
                support = build_partition_support(
                    partition,
                    arrays["pool_coverage"],
                    arrays["test_coverage"],
                )
                selection = select_completion_preserving_partition_ens(
                    arrays["development_search"],
                    arrays["development_labels"],
                    arrays["pool_search"],
                    arrays["pool_labels"],
                    arrays["pool_groups"],
                    support,
                    budget,
                    backend="cp_sat",
                    random_seed=0,
                )
                proposed = tuple(int(index) for index in selection.order)
                changed = arrays["pool_labels"].copy()
                unqueried = np.setdiff1d(np.arange(len(changed)), proposed)
                changed[unqueried] = 1 - changed[unqueried]
                repeated = select_completion_preserving_partition_ens(
                    arrays["development_search"],
                    arrays["development_labels"],
                    arrays["pool_search"],
                    changed,
                    arrays["pool_groups"],
                    support,
                    budget,
                    backend="cp_sat",
                    random_seed=0,
                )
                hidden_violation = int(tuple(repeated.order) != proposed)
                infrastructure["hidden_label_invariance_violations"] += hidden_violation

                candidates: dict[str, tuple[int, ...]] = {
                    strategy: historical_selections[(strategy, budget)]
                    for strategy in REPLAY_STRATEGIES
                }
                candidates["partition_static"] = tuple(
                    int(index) for index in selection.initial_completion.witness or ()
                )
                candidates["partition_cp_ens"] = proposed
                for strategy, selected in candidates.items():
                    covered = support.coverage[:, np.asarray(selected, dtype=int)].any(
                        axis=1
                    )
                    partition_prediction, unsupported = partition_median_predict(
                        support, selected, arrays["pool_true_effect"]
                    )
                    tree_prediction = _extra_trees_effects(
                        arrays["pool_coverage"],
                        arrays["pool_true_effect"],
                        arrays["test_coverage"],
                        selected,
                    )
                    discoveries = int(
                        arrays["pool_labels"][np.asarray(selected, dtype=int)].sum()
                    )
                    base = {
                        "reader": reader,
                        "outer_unit": outer_unit,
                        "model_seed": model_seed,
                        "budget": budget,
                        "strategy": strategy,
                        "discoveries": discoveries,
                        "support_violations": int(np.sum(~covered)),
                        "partition_unsupported_rows": unsupported,
                        "hidden_label_invariance_violation": (
                            hidden_violation if strategy == "partition_cp_ens" else 0
                        ),
                    }
                    rows.append(
                        {
                            **base,
                            "readout": "partition_median",
                            **_metrics(
                                partition_prediction,
                                arrays["test_z_pred"],
                                arrays["test_z_true"],
                                arrays["test_generators"],
                            ),
                        }
                    )
                    rows.append(
                        {
                            **base,
                            "readout": "scalar_extra_trees",
                            **_metrics(
                                tree_prediction,
                                arrays["test_z_pred"],
                                arrays["test_z_true"],
                                arrays["test_generators"],
                            ),
                        }
                    )
                selections.append(
                    {
                        "reader": reader,
                        "outer_unit": outer_unit,
                        "model_seed": model_seed,
                        "budget": budget,
                        "selected_indices": proposed,
                        "selected_keys": arrays["pool_keys"][list(proposed)],
                        "partition_config": config,
                        "hidden_label_invariance_violation": hidden_violation,
                        **_selection_telemetry(selection),
                    }
                )
    return {
        "reader": reader,
        "run_dir": str(run_dir),
        "cell_count": len(
            {
                (row["outer_unit"], row["model_seed"])
                for row in rows
            }
        ),
        "rows": rows,
        "selections": selections,
        "infrastructure": dict(infrastructure),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescomp-run", type=Path, required=True)
    parser.add_argument("--var-run", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reader", choices=("both", "rescomp", "var"), default="both")
    parser.add_argument("--outer-unit", type=int)
    parser.add_argument("--model-seed", type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    requested: list[tuple[Path, str]] = []
    if args.reader in {"both", "rescomp"}:
        requested.append((args.rescomp_run, "rescomp"))
    if args.reader in {"both", "var"}:
        requested.append((args.var_run, "var"))
    runs = [
        evaluate_run(
            run_dir,
            reader,
            outer_unit_filter=args.outer_unit,
            model_seed_filter=args.model_seed,
        )
        for run_dir, reader in requested
    ]
    if not any(run["cell_count"] for run in runs):
        raise RuntimeError("requested N55 replay cell does not exist")
    payload = {
        "schema": "n55-partition-completion-development-v1",
        "status": "RETROSPECTIVE_N53_DEVELOPMENT_ONLY",
        "n54_reserve_opened": False,
        "budget_config": BUDGET_CONFIG,
        "runs": runs,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(_jsonable(payload), indent=2, sort_keys=True), encoding="utf-8"
    )
    print(json.dumps(_jsonable(payload), sort_keys=True))


if __name__ == "__main__":
    main()
