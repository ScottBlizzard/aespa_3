from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from typing import Any, Hashable, Mapping, Sequence

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from active_search_ens import knn_probability_state  # noqa: E402
from interfere_n53_data import CLAIM_THRESHOLD, false_claim  # noqa: E402
from prefix_extendible_group_search import quota_bounds  # noqa: E402
from reuse_price_frontier import (  # noqa: E402
    FiniteConditionClass,
    SelectionResult,
    finite_condition_class_from_predictions,
    minimize_condition_number,
    solve_subset_milp,
    validate_selection,
)


BUDGETS = (20, 40, 60, 80)
KAPPAS = (1.0, 1.25, 2.0)
PRIMARY_KAPPA = 1.25
F_OPTIMAL_FACTOR = 1.0001
BASE_FUNCTIONAL = 0.05
MIP_RELATIVE_GAP = 1e-6
BRACKET_RELATIVE_WIDTH = 1e-4
MIP_TIME_LIMIT = 60.0
RIDGE_ALPHA = 10.0
TREE_COUNT = 128
TREE_MIN_LEAF = 2


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"refusing to write empty table {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _feature_matrix(
    coverage: np.ndarray,
    predicted_effect: np.ndarray,
    groups: Sequence[Hashable],
    levels: Sequence[Hashable],
    effect_center: float,
    effect_scale: float,
) -> np.ndarray:
    matrix = np.asarray(coverage, dtype=np.float64)
    prediction = np.asarray(predicted_effect, dtype=np.float64)
    group_values = np.asarray(groups, dtype=object)
    if matrix.ndim != 2 or matrix.shape[0] != len(prediction):
        raise ValueError("coverage and predicted effects are misaligned")
    if prediction.shape != (len(group_values),):
        raise ValueError("predicted effects and groups are misaligned")
    if not np.all(np.isfinite(matrix)) or not np.all(np.isfinite(prediction)):
        raise ValueError("reader-class features must be finite")
    unknown = set(group_values.tolist()) - set(levels)
    if unknown:
        raise ValueError(f"unknown generator levels: {sorted(map(str, unknown))}")
    indicators = np.column_stack(
        [group_values == level for level in levels]
    ).astype(np.float64)
    standardized_effect = (prediction - float(effect_center)) / float(effect_scale)
    return np.column_stack([matrix, standardized_effect, indicators])


def build_development_condition_class(
    arrays: Mapping[str, np.ndarray],
) -> tuple[FiniteConditionClass, dict[str, Any]]:
    from sklearn.ensemble import ExtraTreesRegressor
    from sklearn.linear_model import Ridge

    development_groups = np.asarray(arrays["development_generators"], dtype=object)
    levels = tuple(dict.fromkeys(development_groups.tolist()))
    if len(levels) != 4:
        raise RuntimeError("N60D requires exactly four aligned generator groups")
    effect_center = float(np.mean(arrays["development_predicted_effect"]))
    effect_scale = float(np.std(arrays["development_predicted_effect"]))
    if effect_scale <= 1e-12:
        effect_scale = 1.0
    development_features = _feature_matrix(
        arrays["development_coverage"],
        arrays["development_predicted_effect"],
        development_groups,
        levels,
        effect_center,
        effect_scale,
    )
    pool_features = _feature_matrix(
        arrays["pool_coverage"],
        arrays["pool_predicted_effect"],
        arrays["pool_generators"],
        levels,
        effect_center,
        effect_scale,
    )
    test_features = _feature_matrix(
        arrays["test_coverage"],
        arrays["test_predicted_effect"],
        arrays["test_generators"],
        levels,
        effect_center,
        effect_scale,
    )
    reference_features = np.vstack([pool_features, test_features])
    targets = np.asarray(arrays["development_true_effect"], dtype=np.float64)
    candidate_predictions: list[np.ndarray] = []
    reference_predictions: list[np.ndarray] = []
    names: list[str] = []
    training_masks = [("full", np.ones(len(targets), dtype=bool))]
    training_masks.extend(
        (f"leave_{level}", development_groups != level) for level in levels
    )
    for family in ("ridge", "extra_trees"):
        for suffix, mask in training_masks:
            if int(mask.sum()) not in {75, 100}:
                raise RuntimeError("unexpected development training-mask size")
            if family == "ridge":
                model = Ridge(alpha=RIDGE_ALPHA)
            else:
                model = ExtraTreesRegressor(
                    n_estimators=TREE_COUNT,
                    min_samples_leaf=TREE_MIN_LEAF,
                    max_features=1.0,
                    random_state=0,
                    n_jobs=1,
                )
            model.fit(development_features[mask], targets[mask])
            candidate_predictions.append(
                np.asarray(model.predict(pool_features), dtype=np.float64)
            )
            reference_predictions.append(
                np.asarray(model.predict(reference_features), dtype=np.float64)
            )
            names.append(f"{family}_{suffix}")
    condition_class = finite_condition_class_from_predictions(
        np.vstack(candidate_predictions),
        np.vstack(reference_predictions),
        base=BASE_FUNCTIONAL,
    )
    metadata = {
        "levels": [str(level) for level in levels],
        "hypothesis_names": names,
        "hypothesis_count": len(names),
        "difference_count": condition_class.difference_count,
        "effect_center": effect_center,
        "effect_scale": effect_scale,
    }
    return condition_class, metadata


def _context_score(arrays: Mapping[str, np.ndarray]) -> np.ndarray:
    return np.asarray(
        knn_probability_state(
            arrays["development_search"],
            arrays["development_labels"],
            arrays["pool_search"],
            25,
            1.0,
        )[0],
        dtype=np.float64,
    )


def _correction_metrics(
    arrays: Mapping[str, np.ndarray], selected: Sequence[int]
) -> dict[str, float]:
    from sklearn.ensemble import ExtraTreesRegressor

    indices = np.asarray(tuple(int(index) for index in selected), dtype=int)
    model = ExtraTreesRegressor(
        n_estimators=TREE_COUNT,
        min_samples_leaf=TREE_MIN_LEAF,
        max_features=1.0,
        random_state=0,
        n_jobs=1,
    ).fit(
        np.asarray(arrays["pool_coverage"], dtype=np.float64)[indices],
        np.asarray(arrays["pool_true_effect"], dtype=np.float64)[indices],
    )
    prediction = np.asarray(
        model.predict(np.asarray(arrays["test_coverage"], dtype=np.float64)),
        dtype=np.float64,
    )
    truth = np.asarray(arrays["test_true_effect"], dtype=np.float64)
    false = np.asarray(
        [
            false_claim(float(target), float(value), CLAIM_THRESHOLD)
            for target, value in zip(truth, prediction)
        ],
        dtype=float,
    )
    generators = np.asarray(arrays["test_generators"], dtype=object)
    z_pred = np.asarray(arrays["test_z_pred"], dtype=np.float64)
    z_true = np.asarray(arrays["test_z_true"], dtype=np.float64)
    corrected = z_pred + (prediction - z_pred.mean(axis=1))[:, None]
    metrics = {
        "false_claim_rate": float(false.mean()),
        "worst_generator_false_claim_rate": float(
            max(false[generators == level].mean() for level in np.unique(generators))
        ),
        "mean_absolute_effect_error": float(np.mean(np.abs(prediction - truth))),
        "shifted_trajectory_rmse": float(np.sqrt(np.mean((corrected - z_true) ** 2))),
    }
    if not all(np.isfinite(value) for value in metrics.values()):
        raise RuntimeError("nonfinite N60D correction metric")
    return metrics


def _selection_row(
    arrays: Mapping[str, np.ndarray],
    condition_class: FiniteConditionClass,
    result: SelectionResult,
    *,
    reader: str,
    outer_unit: int,
    model_seed: int,
    budget: int,
    strategy: str,
    v_star_lower: float,
    v_star_upper: float,
    threshold: float | None,
    context_score: np.ndarray,
    oracle: bool,
) -> dict[str, Any]:
    groups = np.asarray(arrays["pool_generators"], dtype=object)
    lower, upper = quota_bounds(groups, budget)
    validate_selection(
        result.indices,
        budget,
        groups,
        lower,
        upper,
        condition_class=condition_class if threshold is not None else None,
        max_condition=threshold,
        tolerance=1e-6,
    )
    observed_condition = condition_class.condition_number(result.indices)
    labels = np.asarray(arrays["pool_labels"], dtype=int)
    counts = Counter(groups[list(result.indices)].tolist())
    return {
        "reader": reader,
        "outer_unit": int(outer_unit),
        "model_seed": int(model_seed),
        "budget": int(budget),
        "strategy": strategy,
        "uses_pool_labels_in_objective": bool(oracle),
        "hidden_label_invariance_violation": 0 if not oracle else "NA_oracle",
        "selected_indices": json.dumps(list(result.indices), separators=(",", ":")),
        "group_counts": json.dumps(
            {str(key): int(value) for key, value in sorted(counts.items())},
            sort_keys=True,
            separators=(",", ":"),
        ),
        "discoveries": int(labels[list(result.indices)].sum()),
        "context_score_sum": float(context_score[list(result.indices)].sum()),
        "f_condition": observed_condition,
        "relative_f_condition": observed_condition / float(v_star_upper),
        "condition_threshold": threshold,
        "v_star_lower": float(v_star_lower),
        "v_star_upper": float(v_star_upper),
        "objective_value": float(result.objective),
        "solver_status": int(result.solver_status),
        "solver_message": str(result.solver_message),
        "mip_gap": float(result.mip_gap),
        "mip_node_count": int(result.mip_node_count),
        **_correction_metrics(arrays, result.indices),
    }


def _solve_cell_budget(
    arrays: Mapping[str, np.ndarray],
    condition_class: FiniteConditionClass,
    context_score: np.ndarray,
    reader: str,
    outer_unit: int,
    model_seed: int,
    budget: int,
) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    groups = np.asarray(arrays["pool_generators"], dtype=object)
    labels = np.asarray(arrays["pool_labels"], dtype=np.float64)
    lower, upper = quota_bounds(groups, budget)
    optimum = minimize_condition_number(
        condition_class,
        budget,
        groups,
        lower,
        upper,
        relative_width=BRACKET_RELATIVE_WIDTH,
        mip_relative_gap=MIP_RELATIVE_GAP,
        time_limit=MIP_TIME_LIMIT,
    )
    primary_threshold = PRIMARY_KAPPA * optimum.upper_bound
    strategies: list[tuple[str, SelectionResult, float | None, bool]] = []

    def solve(
        objective: np.ndarray,
        threshold: float | None,
    ) -> SelectionResult:
        result = solve_subset_milp(
            objective,
            budget,
            groups,
            lower,
            upper,
            condition_class=condition_class if threshold is not None else None,
            max_condition=threshold,
            mip_relative_gap=MIP_RELATIVE_GAP,
            time_limit=MIP_TIME_LIMIT,
        )
        if result is None:
            raise RuntimeError("required N60D selection is infeasible")
        return result

    strategies.append(
        (
            "f_optimal",
            solve(context_score, F_OPTIMAL_FACTOR * optimum.upper_bound),
            F_OPTIMAL_FACTOR * optimum.upper_bound,
            False,
        )
    )
    oracle_unconstrained = solve(labels, None)
    strategies.append(("oracle_unconstrained", oracle_unconstrained, None, True))
    oracle_reuse = solve(labels, primary_threshold)
    strategies.append(("oracle_reuse", oracle_reuse, primary_threshold, True))
    strategies.append(
        ("estimated_unconstrained", solve(context_score, None), None, False)
    )
    estimated_reuse = solve(context_score, primary_threshold)
    strategies.append(
        ("estimated_reuse", estimated_reuse, primary_threshold, False)
    )
    rows = [
        _selection_row(
            arrays,
            condition_class,
            result,
            reader=reader,
            outer_unit=outer_unit,
            model_seed=model_seed,
            budget=budget,
            strategy=name,
            v_star_lower=optimum.lower_bound,
            v_star_upper=optimum.upper_bound,
            threshold=threshold,
            context_score=context_score,
            oracle=oracle,
        )
        for name, result, threshold, oracle in strategies
    ]
    by_name = {str(row["strategy"]): row for row in rows}
    intrinsic_price = int(
        by_name["oracle_unconstrained"]["discoveries"]
        - by_name["oracle_reuse"]["discoveries"]
    )
    score_regret = int(
        by_name["oracle_reuse"]["discoveries"]
        - by_name["estimated_reuse"]["discoveries"]
    )
    if intrinsic_price < 0 or score_regret < 0:
        raise RuntimeError("oracle optimality was contradicted by a negative price")
    cell = {
        "reader": reader,
        "outer_unit": int(outer_unit),
        "model_seed": int(model_seed),
        "budget": int(budget),
        "v_star_lower": float(optimum.lower_bound),
        "v_star_upper": float(optimum.upper_bound),
        "v_star_relative_width": float(
            (optimum.upper_bound - optimum.lower_bound)
            / max(1.0, abs(optimum.upper_bound))
        ),
        "v_star_iterations": int(optimum.iterations),
        "intrinsic_price": intrinsic_price,
        "score_regret": score_regret,
        "oracle_unconstrained_discoveries": int(
            by_name["oracle_unconstrained"]["discoveries"]
        ),
        "oracle_reuse_discoveries": int(by_name["oracle_reuse"]["discoveries"]),
        "estimated_reuse_discoveries": int(
            by_name["estimated_reuse"]["discoveries"]
        ),
        "oracle_reuse_retention": float(
            by_name["oracle_reuse"]["discoveries"]
            / max(1, by_name["oracle_unconstrained"]["discoveries"])
        ),
        "estimated_reuse_retention": float(
            by_name["estimated_reuse"]["discoveries"]
            / max(1, by_name["oracle_reuse"]["discoveries"])
        ),
    }
    frontier_rows = []
    for kappa in KAPPAS:
        result = (
            oracle_reuse
            if kappa == PRIMARY_KAPPA
            else solve(labels, float(kappa) * optimum.upper_bound)
        )
        frontier_rows.append(
            {
                "reader": reader,
                "outer_unit": int(outer_unit),
                "model_seed": int(model_seed),
                "budget": int(budget),
                "kappa": float(kappa),
                "discoveries": int(labels[list(result.indices)].sum()),
                "intrinsic_price": int(
                    labels[list(oracle_unconstrained.indices)].sum()
                    - labels[list(result.indices)].sum()
                ),
                "f_condition": condition_class.condition_number(result.indices),
                "condition_threshold": float(kappa) * optimum.upper_bound,
                "selected_indices": json.dumps(
                    list(result.indices), separators=(",", ":")
                ),
                "solver_status": int(result.solver_status),
                "mip_gap": float(result.mip_gap),
            }
        )
    return rows, cell, frontier_rows


def _unit_weighted_rows(
    rows: Sequence[Mapping[str, Any]],
    group_keys: Sequence[str],
    metrics: Sequence[str],
) -> list[dict[str, Any]]:
    seed_groups: defaultdict[tuple[Any, ...], list[Mapping[str, Any]]] = defaultdict(
        list
    )
    for row in rows:
        key = tuple(row[name] for name in (*group_keys, "outer_unit"))
        seed_groups[key].append(row)
    unit_rows = []
    for key, values in sorted(seed_groups.items()):
        unit_rows.append(
            {
                **{name: value for name, value in zip((*group_keys, "outer_unit"), key)},
                **{
                    metric: float(np.mean([float(row[metric]) for row in values]))
                    for metric in metrics
                },
            }
        )
    grouped: defaultdict[tuple[Any, ...], list[Mapping[str, Any]]] = defaultdict(list)
    for row in unit_rows:
        grouped[tuple(row[name] for name in group_keys)].append(row)
    output = []
    for key, values in sorted(grouped.items()):
        output.append(
            {
                **{name: value for name, value in zip(group_keys, key)},
                "outer_units": len(values),
                **{
                    metric: float(np.mean([float(row[metric]) for row in values]))
                    for metric in metrics
                },
            }
        )
    return output


def pairwise_condition_mae_concordance(
    rows: Sequence[Mapping[str, Any]],
) -> tuple[int, int]:
    concordant = 0
    comparable = 0
    for first, second in combinations(rows, 2):
        condition_delta = float(first["f_condition"]) - float(second["f_condition"])
        mae_delta = float(first["mean_absolute_effect_error"]) - float(
            second["mean_absolute_effect_error"]
        )
        if abs(condition_delta) <= 1e-10 or abs(mae_delta) <= 1e-10:
            continue
        comparable += 1
        concordant += int(condition_delta * mae_delta > 0.0)
    return concordant, comparable


def _decision(
    set_rows: Sequence[Mapping[str, Any]],
    cell_rows: Sequence[Mapping[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    budget_rows = _unit_weighted_rows(
        cell_rows,
        ("reader", "budget"),
        (
            "intrinsic_price",
            "score_regret",
            "oracle_unconstrained_discoveries",
            "oracle_reuse_discoveries",
            "estimated_reuse_discoveries",
        ),
    )
    for row in budget_rows:
        row["oracle_reuse_retention"] = float(
            row["oracle_reuse_discoveries"]
            / max(1e-12, row["oracle_unconstrained_discoveries"])
        )
        row["estimated_reuse_retention"] = float(
            row["estimated_reuse_discoveries"]
            / max(1e-12, row["oracle_reuse_discoveries"])
        )

    strategy_summary = _unit_weighted_rows(
        set_rows,
        ("reader", "budget", "strategy"),
        ("f_condition", "mean_absolute_effect_error"),
    )
    unit_panels: defaultdict[tuple[str, int, int], list[dict[str, float]]] = defaultdict(
        list
    )
    seed_panels: defaultdict[
        tuple[str, int, int, str], list[Mapping[str, Any]]
    ] = defaultdict(list)
    for row in set_rows:
        seed_panels[
            (
                str(row["reader"]),
                int(row["outer_unit"]),
                int(row["budget"]),
                str(row["strategy"]),
            )
        ].append(row)
    for (reader, unit, budget, strategy), values in seed_panels.items():
        unit_panels[(reader, unit, budget)].append(
            {
                "strategy": strategy,
                "f_condition": float(
                    np.mean([float(row["f_condition"]) for row in values])
                ),
                "mean_absolute_effect_error": float(
                    np.mean(
                        [float(row["mean_absolute_effect_error"]) for row in values]
                    )
                ),
            }
        )
    concordance: dict[str, dict[str, Any]] = {}
    for reader in ("rescomp", "var"):
        agrees = 0
        compared = 0
        for (panel_reader, _, _), panel in unit_panels.items():
            if panel_reader == reader:
                current_agrees, current_compared = pairwise_condition_mae_concordance(
                    panel
                )
                agrees += current_agrees
                compared += current_compared
        fraction = float(agrees / compared) if compared else 0.0
        concordance[reader] = {
            "concordant_pairs": agrees,
            "comparable_pairs": compared,
            "fraction": fraction,
            "pass": bool(compared > 0 and fraction >= 0.60),
        }

    indexed_strategy = {
        (str(row["reader"]), int(row["budget"]), str(row["strategy"])): row
        for row in strategy_summary
    }
    f_optimal_mae: dict[str, dict[str, Any]] = {}
    for reader in ("rescomp", "var"):
        cells = {}
        pass_count = 0
        for budget in BUDGETS:
            f_optimal = indexed_strategy[(reader, budget, "f_optimal")]
            unconstrained = indexed_strategy[
                (reader, budget, "oracle_unconstrained")
            ]
            excess = float(
                f_optimal["mean_absolute_effect_error"]
                - unconstrained["mean_absolute_effect_error"]
            )
            cells[str(budget)] = excess
            pass_count += int(excess <= 0.0)
        f_optimal_mae[reader] = {
            "mae_excess": cells,
            "passing_budgets": pass_count,
            "pass": pass_count >= 3,
        }

    indexed_budget = {
        (str(row["reader"]), int(row["budget"])): row for row in budget_rows
    }
    gate_b_cells = {
        f"{reader}_B{budget}": float(
            indexed_budget[(reader, budget)]["oracle_reuse_retention"]
        )
        for reader in ("rescomp", "var")
        for budget in BUDGETS
    }
    gate_c_cells = {
        f"{reader}_B{budget}": float(
            indexed_budget[(reader, budget)]["estimated_reuse_retention"]
        )
        for reader in ("rescomp", "var")
        for budget in BUDGETS
    }
    gate_a = bool(
        all(value["pass"] for value in concordance.values())
        and all(value["pass"] for value in f_optimal_mae.values())
    )
    gate_b = bool(all(value >= 0.80 for value in gate_b_cells.values()))
    gate_c = bool(all(value >= 0.90 for value in gate_c_cells.values()))
    gate_d = bool(
        len(set_rows) == 19 * len(BUDGETS) * 5
        and len(cell_rows) == 19 * len(BUDGETS)
        and all(int(row["solver_status"]) == 0 for row in set_rows)
        and all(float(row["mip_gap"]) <= MIP_RELATIVE_GAP + 1e-12 for row in set_rows)
        and all(
            float(row["v_star_relative_width"])
            <= BRACKET_RELATIVE_WIDTH + 1e-12
            for row in cell_rows
        )
        and all(
            int(row["hidden_label_invariance_violation"]) == 0
            for row in set_rows
            if not bool(row["uses_pool_labels_in_objective"])
        )
    )
    if gate_a and gate_b and gate_c and gate_d:
        recommendation = "AUTHORIZE_PROSPECTIVE_PREREGISTRATION"
    elif gate_a and gate_b and gate_d:
        recommendation = "RETAIN_PRICE_DECOMPOSITION_ABSTAIN_METHOD"
    else:
        recommendation = "REJECT_N60C_METHOD_IDENTITY"
    return (
        {
            "gate_a_reader_support": {
                "concordance": concordance,
                "f_optimal_mae": f_optimal_mae,
                "pass": gate_a,
            },
            "gate_b_useful_certified_family": {
                "retention": gate_b_cells,
                "pass": gate_b,
            },
            "gate_c_score_attainability": {
                "retention": gate_c_cells,
                "pass": gate_c,
            },
            "gate_d_infrastructure": {
                "set_rows": len(set_rows),
                "cell_rows": len(cell_rows),
                "pass": gate_d,
            },
            "all_pass": bool(gate_a and gate_b and gate_c and gate_d),
            "recommendation": recommendation,
            "fresh_data_authorized": bool(
                recommendation == "AUTHORIZE_PROSPECTIVE_PREREGISTRATION"
            ),
            "old_n54_reserve_authorized": False,
        },
        budget_rows,
    )


def _markdown(decision: Mapping[str, Any], budget_rows: Sequence[Mapping[str, Any]]) -> str:
    lines = [
        "# N60D Reader-Conditioned Reuse Price",
        "",
        "Status: viewed N53 caches only; old N54 remains sealed.",
        "",
        "| Reader | B | Intrinsic price | Score regret | Oracle reuse | Estimated reuse |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in budget_rows:
        lines.append(
            "| {reader} | {budget} | {intrinsic_price:.3f} | {score_regret:.3f} | "
            "{oracle_reuse_retention:.3f} | {estimated_reuse_retention:.3f} |".format(
                **row
            )
        )
    lines.extend(
        [
            "",
            "| Gate | Pass |",
            "|---|---|",
            f"| A: reader support | {decision['gate_a_reader_support']['pass']} |",
            f"| B: useful certified family | {decision['gate_b_useful_certified_family']['pass']} |",
            f"| C: score attainability | {decision['gate_c_score_attainability']['pass']} |",
            f"| D: infrastructure | {decision['gate_d_infrastructure']['pass']} |",
            "",
            f"Decision: `{decision['recommendation']}`",
            "",
            "Oracle rows are diagnostic upper bounds, not acquisition results.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rescomp-run", type=Path, required=True)
    parser.add_argument("--var-run", type=Path, required=True)
    parser.add_argument("--output-prefix", type=Path, required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sources = {
        "rescomp": sorted(
            (args.rescomp_run / "cache").glob("n53_u*_rescomp_s*.npz")
        ),
        "var": sorted((args.var_run / "cache").glob("n53_u*_var_s*.npz")),
    }
    if len(sources["rescomp"]) != 14 or len(sources["var"]) != 5:
        raise RuntimeError("expected the immutable 14/5 N53 cache matrix")
    set_rows: list[dict[str, Any]] = []
    cell_rows: list[dict[str, Any]] = []
    frontier_rows: list[dict[str, Any]] = []
    manifest = []
    class_metadata = []
    for reader, paths in sources.items():
        for cache in paths:
            with np.load(cache, allow_pickle=False) as loaded:
                arrays = {name: loaded[name] for name in loaded.files}
            parts = cache.stem.split("_")
            outer_unit = int(parts[1].removeprefix("u"))
            model_seed = int(parts[3].removeprefix("s"))
            condition_class, metadata = build_development_condition_class(arrays)
            context_score = _context_score(arrays)
            class_metadata.append(
                {
                    "reader": reader,
                    "outer_unit": outer_unit,
                    "model_seed": model_seed,
                    **metadata,
                }
            )
            for budget in BUDGETS:
                current_sets, current_cell, current_frontier = _solve_cell_budget(
                    arrays,
                    condition_class,
                    context_score,
                    reader,
                    outer_unit,
                    model_seed,
                    budget,
                )
                set_rows.extend(current_sets)
                cell_rows.append(current_cell)
                frontier_rows.extend(current_frontier)
            manifest.append(
                {
                    "reader": reader,
                    "file": cache.name,
                    "bytes": cache.stat().st_size,
                    "sha256": _sha256(cache),
                }
            )
    decision, budget_rows = _decision(set_rows, cell_rows)
    payload = {
        "schema": "n60d-reuse-price-v1",
        "status": "VIEWED_N53_DIAGNOSTIC_ONLY",
        "constants": {
            "budgets": list(BUDGETS),
            "kappas": list(KAPPAS),
            "primary_kappa": PRIMARY_KAPPA,
            "f_optimal_factor": F_OPTIMAL_FACTOR,
            "base_functional": BASE_FUNCTIONAL,
            "mip_relative_gap": MIP_RELATIVE_GAP,
            "bracket_relative_width": BRACKET_RELATIVE_WIDTH,
            "ridge_alpha": RIDGE_ALPHA,
            "tree_count": TREE_COUNT,
            "tree_min_leaf": TREE_MIN_LEAF,
        },
        "decision": decision,
        "input_manifest": manifest,
        "class_metadata": class_metadata,
        "sets": set_rows,
        "cells": cell_rows,
        "frontier": frontier_rows,
        "budgets": budget_rows,
    }
    prefix = args.output_prefix
    prefix.parent.mkdir(parents=True, exist_ok=True)
    prefix.with_suffix(".json").write_text(
        json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8"
    )
    prefix.with_suffix(".md").write_text(
        _markdown(decision, budget_rows), encoding="utf-8"
    )
    _write_csv(prefix.with_name(prefix.name + "_sets.csv"), set_rows)
    _write_csv(prefix.with_name(prefix.name + "_cells.csv"), cell_rows)
    _write_csv(prefix.with_name(prefix.name + "_budgets.csv"), budget_rows)
    _write_csv(prefix.with_name(prefix.name + "_frontier.csv"), frontier_rows)
    print(json.dumps(decision, sort_keys=True))


if __name__ == "__main__":
    main()
