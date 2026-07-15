from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from dataclasses import asdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

from active_search_ens import ens_order
from correction_readouts import ExtraTreesProbe, RidgeProbe, StandardizedKNNProbe
from interfere_n53_data import (
    CLAIM_THRESHOLD,
    OUTER_UNITS,
    false_claim,
    load_unit_cache,
    prepare_unit_cache,
)
from prefix_extendible_group_search import (
    KCenterResult,
    completion_preserving_ens_order,
    coverage_matrix,
    exact_group_kcenter,
    quota_bounds,
    validate_witness,
)
from radius_constrained_search import radius_constrained_order
from uncertainty_coverage_herding import adaptive_uncertainty_coverage_order


STRATEGIES = (
    "random_stratified",
    "effect",
    "ens",
    "group_kcenter",
    "failure_mass_herding",
    "rcas_f150",
    "cp_ens",
)
READOUTS = ("ridge", "standardized_5nn", "extra_trees")
ADAPTIVE_STRATEGIES = frozenset(
    {"ens", "failure_mass_herding", "rcas_f150", "cp_ens"}
)


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, Mapping):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


def _atomic_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(_jsonable(payload), indent=2, sort_keys=True), encoding="utf-8"
    )
    temporary.replace(path)


def _cache_path(cache_dir: Path, outer_unit: int, reader: str, seed: int) -> Path:
    return cache_dir / f"n53_u{outer_unit}_{reader}_s{seed}.npz"


def _result_stem(outer_unit: int, reader: str, seed: int) -> str:
    return f"n53_u{outer_unit}_{reader}_s{seed}"


def _stratified_random_order(
    groups: np.ndarray,
    budget: int,
    random_seed: int,
) -> list[int]:
    rng = np.random.default_rng(int(random_seed))
    labels = sorted(np.unique(groups).tolist())
    base, remainder = divmod(int(budget), len(labels))
    extra_groups = set(rng.permutation(labels)[:remainder].tolist())
    selected: list[int] = []
    for label in labels:
        members = np.flatnonzero(groups == label)
        count = base + int(label in extra_groups)
        selected.extend(
            int(index) for index in rng.choice(members, size=count, replace=False)
        )
    return [int(index) for index in rng.permutation(selected)]


def _terminal_radius(features: np.ndarray, selected: Sequence[int]) -> float:
    values = np.asarray(features, dtype=np.float64)
    chosen = values[np.asarray(selected, dtype=int)]
    squared = (
        np.sum(values**2, axis=1)[:, None]
        + np.sum(chosen**2, axis=1)[None, :]
        - 2.0 * values @ chosen.T
    )
    return float(np.sqrt(np.maximum(squared, 0.0).min(axis=1)).max())


def _group_diagnostics(
    groups: np.ndarray,
    selected: Sequence[int],
    lower: Mapping[Any, int],
    upper: Mapping[Any, int],
) -> tuple[dict[str, int], int]:
    counts = Counter(groups[np.asarray(selected, dtype=int)].tolist())
    serialized = {str(label): int(counts[label]) for label in lower}
    violations = sum(
        not (int(lower[label]) <= counts[label] <= int(upper[label]))
        for label in lower
    )
    return serialized, int(violations)


def _kcenter_telemetry(result: KCenterResult) -> dict[str, Any]:
    return {
        "status": result.status,
        "radius": result.radius,
        "witness": result.witness,
        "solver_calls": len(result.solver_results),
        "status_counts": dict(Counter(row.status for row in result.solver_results)),
        "wall_time": float(sum(row.wall_time for row in result.solver_results)),
        "branches": int(sum(row.branches for row in result.solver_results)),
        "conflicts": int(sum(row.conflicts for row in result.solver_results)),
    }


def _run_policy(
    strategy: str,
    budget: int,
    development_search: np.ndarray,
    development_labels: np.ndarray,
    development_coverage: np.ndarray,
    pool_search: np.ndarray,
    pool_labels: np.ndarray,
    pool_coverage: np.ndarray,
    pool_predicted_effect: np.ndarray,
    groups: np.ndarray,
    lower: Mapping[Any, int],
    upper: Mapping[Any, int],
    kcenter: KCenterResult,
    random_seed: int,
) -> tuple[list[int], dict[str, Any]]:
    if kcenter.radius is None or kcenter.witness is None:
        raise RuntimeError("exact group k-center did not return a witness")
    if strategy == "random_stratified":
        return _stratified_random_order(groups, budget, random_seed), {
            "random_seed": int(random_seed)
        }
    if strategy == "effect":
        order = np.argsort(-np.abs(pool_predicted_effect), kind="stable")[:budget]
        return [int(index) for index in order], {}
    if strategy == "ens":
        order = ens_order(
            development_search,
            development_labels,
            pool_search,
            pool_labels,
            budget,
            candidate_limit=0,
            neighbors=25,
            prior=1.0,
        )
        return [int(index) for index in order[:budget]], {}
    if strategy == "group_kcenter":
        return [int(index) for index in kcenter.witness], {
            "exact_kcenter": _kcenter_telemetry(kcenter)
        }
    if strategy == "failure_mass_herding":
        trajectory = adaptive_uncertainty_coverage_order(
            development_search,
            development_labels,
            development_coverage,
            pool_search,
            pool_labels,
            pool_coverage,
            budget,
            mode="failure_mass",
            neighbors=25,
            prior=1.0,
        )
        return [int(index) for index in trajectory.order], {
            "temperatures": trajectory.temperatures,
            "length_scales": trajectory.length_scales,
            "marginal_gains": trajectory.marginal_gains,
        }
    if strategy == "rcas_f150":
        trajectory = radius_constrained_order(
            development_search,
            development_labels,
            development_coverage,
            pool_search,
            pool_labels,
            pool_coverage,
            budget,
            certificate_factor=1.5,
            ens_neighbors=25,
            ens_prior=1.0,
        )
        return [int(index) for index in trajectory.order[:budget]], {
            "streams": trajectory.streams[:budget],
            "covering_risks": trajectory.covering_risks,
            "feasible_counts": trajectory.feasible_counts,
        }
    if strategy == "cp_ens":
        matrix = coverage_matrix(pool_coverage, pool_coverage, kcenter.radius)
        trajectory = completion_preserving_ens_order(
            development_search,
            development_labels,
            pool_search,
            pool_labels,
            matrix,
            groups,
            budget,
            lower,
            upper,
            kcenter.witness,
            neighbors=25,
            prior=1.0,
            backend="cp_sat",
            time_limit=2.0,
            random_seed=0,
        )
        prefix: list[int] = []
        violations = 0
        for step in trajectory.steps:
            prefix.append(step.candidate)
            violations += int(
                not validate_witness(
                    step.witness,
                    matrix,
                    groups,
                    budget,
                    lower,
                    upper,
                    prefix,
                )
            )
        details = {
            "initial_witness": trajectory.initial_witness,
            "final_witness": trajectory.final_witness,
            "prefix_completion_violations": int(violations),
            "steps": [asdict(step) for step in trajectory.steps],
            "solver_calls": int(sum(step.solver_calls for step in trajectory.steps)),
            "solver_wall_time": float(
                sum(step.solver_wall_time for step in trajectory.steps)
            ),
            "solver_branches": int(
                sum(step.solver_branches for step in trajectory.steps)
            ),
            "solver_conflicts": int(
                sum(step.solver_conflicts for step in trajectory.steps)
            ),
            "status_counts": dict(
                sum(
                    (Counter(dict(step.status_counts)) for step in trajectory.steps),
                    Counter(),
                )
            ),
            "witness_reuse_steps": int(
                sum(step.source == "witness_reuse" for step in trajectory.steps)
            ),
        }
        return [int(index) for index in trajectory.order], details
    raise ValueError(f"unknown N53 strategy: {strategy}")


def _hidden_label_check(
    baseline_order: Sequence[int],
    strategy: str,
    run_again,
    pool_labels: np.ndarray,
) -> int:
    if strategy not in ADAPTIVE_STRATEGIES:
        return 0
    changed = np.asarray(pool_labels, dtype=int).copy()
    unqueried = sorted(set(range(len(changed))) - set(int(i) for i in baseline_order))
    changed[unqueried] = 1 - changed[unqueried]
    repeated_order, _ = run_again(changed)
    return int(tuple(repeated_order) != tuple(baseline_order))


def _make_probe(name: str):
    if name == "ridge":
        return RidgeProbe(ridge=10.0)
    if name == "standardized_5nn":
        return StandardizedKNNProbe(neighbors=5, standardize=True)
    if name == "extra_trees":
        return ExtraTreesProbe(
            estimators=128,
            min_samples_leaf=2,
            random_state=0,
        )
    raise ValueError(f"unknown correction readout: {name}")


def _correction_metrics(
    selected: Sequence[int],
    readout: str,
    pool_features: np.ndarray,
    pool_residual: np.ndarray,
    test_features: np.ndarray,
    test_z_pred: np.ndarray,
    test_z_true: np.ndarray,
    test_generators: np.ndarray,
) -> dict[str, float]:
    selected_array = np.asarray(selected, dtype=int)
    probe = _make_probe(readout).fit(
        pool_features[selected_array], pool_residual[selected_array]
    )
    predicted_residual = np.asarray(probe.predict(test_features), dtype=np.float64)
    corrected = np.asarray(test_z_pred, dtype=np.float64) + predicted_residual
    true_effect = np.mean(test_z_true, axis=1)
    corrected_effect = np.mean(corrected, axis=1)
    corrected_false = np.asarray(
        [
            false_claim(float(truth), float(prediction), CLAIM_THRESHOLD)
            for truth, prediction in zip(true_effect, corrected_effect)
        ],
        dtype=float,
    )
    trajectory_error = np.sqrt(np.mean((corrected - test_z_true) ** 2, axis=1))
    effect_error = np.abs(corrected_effect - true_effect)
    system_false: list[float] = []
    system_trajectory: list[float] = []
    system_effect: list[float] = []
    for generator in np.unique(test_generators):
        members = test_generators == generator
        system_false.append(float(np.mean(corrected_false[members])))
        system_trajectory.append(
            float(np.sqrt(np.mean((corrected[members] - test_z_true[members]) ** 2)))
        )
        system_effect.append(float(np.mean(effect_error[members])))
    return {
        "corrected_false_claim_rate": float(np.mean(corrected_false)),
        "worst_system_corrected_false_claim_rate": float(max(system_false)),
        "effect_trajectory_rmse": float(
            np.sqrt(np.mean((corrected - test_z_true) ** 2))
        ),
        "worst_system_effect_trajectory_rmse": float(max(system_trajectory)),
        "mean_absolute_effect_error": float(np.mean(effect_error)),
        "worst_system_mean_absolute_effect_error": float(max(system_effect)),
        "candidate_mean_trajectory_rmse": float(np.mean(trajectory_error)),
    }


def _discovery_metrics(
    selected: Sequence[int],
    labels: np.ndarray,
    generators: np.ndarray,
) -> dict[str, Any]:
    selected_array = np.asarray(selected, dtype=int)
    selected_labels = labels[selected_array]
    by_system: dict[str, dict[str, float | int]] = {}
    for generator in np.unique(generators):
        members = [
            int(index)
            for index in selected_array
            if generators[int(index)] == generator
        ]
        discoveries = int(labels[members].sum()) if members else 0
        by_system[str(generator)] = {
            "queries": len(members),
            "discoveries": discoveries,
            "selected_false_rate": float(discoveries / len(members)) if members else 0.0,
        }
    return {
        "discoveries": int(selected_labels.sum()),
        "selected_false_rate": float(np.mean(selected_labels)),
        "within_system": by_system,
    }


def _reader_gate(arrays: Mapping[str, np.ndarray]) -> dict[str, Any]:
    labels = arrays["pool_labels"]
    generators = arrays["pool_generators"]
    mixed = []
    rates: dict[str, float] = {}
    for generator in np.unique(generators):
        values = labels[generators == generator]
        rates[str(generator)] = float(np.mean(values))
        if len(np.unique(values)) == 2:
            mixed.append(str(generator))
    finite = all(
        np.isfinite(value).all()
        for name, value in arrays.items()
        if value.dtype.kind in "fiu" and name not in {"pool_labels"}
    )
    pooled_rate = float(np.mean(labels))
    return {
        "pooled_pool_false_rate": pooled_rate,
        "system_pool_false_rates": rates,
        "mixed_systems": mixed,
        "mixed_system_count": len(mixed),
        "finite": bool(finite),
        "rate_in_range": bool(0.10 <= pooled_rate <= 0.90),
    }


def evaluate_unit(
    arrays: Mapping[str, np.ndarray],
    outer_unit: int,
    reader: str,
    model_seed: int,
    budgets: Sequence[int],
    random_repeats: int,
) -> dict[str, Any]:
    development_search = arrays["development_search"]
    development_labels = arrays["development_labels"]
    development_coverage = arrays["development_coverage"]
    pool_search = arrays["pool_search"]
    pool_labels = arrays["pool_labels"]
    pool_coverage = arrays["pool_coverage"]
    pool_groups = arrays["pool_groups"]
    pool_generators = arrays["pool_generators"]
    pool_predicted_effect = arrays["pool_predicted_effect"]
    test_generators = arrays["test_generators"]

    records: list[dict[str, Any]] = []
    selections: list[dict[str, Any]] = []
    infrastructure = {
        "exact_kcenter_unknown": 0,
        "prefix_completion_violations": 0,
        "hidden_label_invariance_violations": 0,
        "terminal_cp_ens_violations": 0,
    }
    for budget in budgets:
        lower, upper = quota_bounds(pool_groups, int(budget))
        kcenter = exact_group_kcenter(
            pool_coverage,
            pool_groups,
            int(budget),
            lower,
            upper,
            reference_features=pool_coverage,
            backend="cp_sat",
            time_limit=10.0,
            random_seed=0,
        )
        if kcenter.status != "OPTIMAL" or kcenter.radius is None or kcenter.witness is None:
            infrastructure["exact_kcenter_unknown"] += 1
            raise RuntimeError(
                f"exact k-center failed for unit={outer_unit}, seed={model_seed}, B={budget}: "
                f"{kcenter.status}"
            )
        repetitions = {
            strategy: (range(random_repeats) if strategy == "random_stratified" else range(1))
            for strategy in STRATEGIES
        }
        for strategy in STRATEGIES:
            for repeat in repetitions[strategy]:
                random_seed = (
                    5_300_000
                    + int(outer_unit) * 100_000
                    + int(model_seed) * 10_000
                    + int(budget) * 100
                    + int(repeat)
                )

                def run_again(labels: np.ndarray):
                    return _run_policy(
                        strategy,
                        int(budget),
                        development_search,
                        development_labels,
                        development_coverage,
                        pool_search,
                        labels,
                        pool_coverage,
                        pool_predicted_effect,
                        pool_groups,
                        lower,
                        upper,
                        kcenter,
                        random_seed,
                    )

                selected, details = run_again(pool_labels)
                if len(selected) != int(budget) or len(set(selected)) != len(selected):
                    raise RuntimeError(
                        f"invalid selection size for {strategy}, B={budget}, repeat={repeat}"
                    )
                invariance_violation = _hidden_label_check(
                    selected, strategy, run_again, pool_labels
                )
                infrastructure["hidden_label_invariance_violations"] += (
                    invariance_violation
                )
                radius = _terminal_radius(pool_coverage, selected)
                group_counts, group_violations = _group_diagnostics(
                    pool_groups, selected, lower, upper
                )
                coverage_violation = int(radius > float(kcenter.radius) + 1e-10)
                if strategy == "cp_ens":
                    prefix_violations = int(
                        details.get("prefix_completion_violations", 0)
                    )
                    infrastructure["prefix_completion_violations"] += prefix_violations
                    infrastructure["terminal_cp_ens_violations"] += int(
                        coverage_violation or group_violations
                    )
                discovery = _discovery_metrics(
                    selected, pool_labels, pool_generators
                )
                selection_record = {
                    "outer_unit": int(outer_unit),
                    "reader": reader,
                    "model_seed": int(model_seed),
                    "budget": int(budget),
                    "strategy": strategy,
                    "repeat": int(repeat),
                    "selected_indices": selected,
                    "selected_keys": arrays["pool_keys"][selected].tolist(),
                    "selected_generators": pool_generators[selected].tolist(),
                    "rho_b": float(kcenter.radius),
                    "terminal_radius": radius,
                    "radius_excess": float(radius - kcenter.radius),
                    "group_counts": group_counts,
                    "group_lower": lower,
                    "group_upper": upper,
                    "group_violations": group_violations,
                    "coverage_violation": coverage_violation,
                    "hidden_label_invariance_violation": invariance_violation,
                    "discovery": discovery,
                    "details": details,
                }
                selections.append(selection_record)
                for readout in READOUTS:
                    correction = _correction_metrics(
                        selected,
                        readout,
                        pool_coverage,
                        arrays["pool_residual"],
                        arrays["test_coverage"],
                        arrays["test_z_pred"],
                        arrays["test_z_true"],
                        test_generators,
                    )
                    records.append(
                        {
                            "outer_unit": int(outer_unit),
                            "reader": reader,
                            "model_seed": int(model_seed),
                            "budget": int(budget),
                            "strategy": strategy,
                            "repeat": int(repeat),
                            "correction_readout": readout,
                            "discoveries": discovery["discoveries"],
                            "selected_false_rate": discovery["selected_false_rate"],
                            "rho_b": float(kcenter.radius),
                            "terminal_radius": radius,
                            "radius_excess": float(radius - kcenter.radius),
                            "group_violations": group_violations,
                            "coverage_violation": coverage_violation,
                            "hidden_label_invariance_violation": invariance_violation,
                            **correction,
                        }
                    )
    return {
        "protocol": {
            "outer_unit": int(outer_unit),
            "reader": reader,
            "model_seed": int(model_seed),
            "budgets": [int(value) for value in budgets],
            "random_repeats": int(random_repeats),
            "strategies": list(STRATEGIES),
            "correction_readouts": list(READOUTS),
            "ens_neighbors": 25,
            "ens_prior": 1.0,
            "rcas_factor": 1.5,
            "cp_sat_radius_limit_seconds": 10.0,
            "cp_sat_completion_limit_seconds": 2.0,
            "n54_reserve_opened": False,
        },
        "reader_gate": _reader_gate(arrays),
        "infrastructure": infrastructure,
        "records": records,
        "selections": selections,
    }


def _write_records_csv(path: Path, records: Sequence[Mapping[str, Any]]) -> None:
    if not records:
        raise ValueError("cannot write an empty N53 record table")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    temporary.replace(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run N53 completion-preserving active audit development."
    )
    parser.add_argument("--outer-unit", type=int, required=True, choices=range(len(OUTER_UNITS)))
    parser.add_argument("--reader", choices=("rescomp", "var"), default="rescomp")
    parser.add_argument("--model-seed", type=int, default=0)
    parser.add_argument("--cache-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--budgets", nargs="+", type=int, default=[5, 10, 20, 40])
    parser.add_argument("--random-repeats", type=int, default=10)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--evaluate-only", action="store_true")
    parser.add_argument("--force-cache", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.prepare_only and args.evaluate_only:
        raise ValueError("--prepare-only and --evaluate-only are mutually exclusive")
    if args.reader == "rescomp" and args.model_seed not in {0, 1, 2}:
        raise ValueError("the frozen ResComp seeds are 0, 1, and 2")
    if any(value not in {5, 10, 20, 40} for value in args.budgets):
        raise ValueError("the frozen N53 budgets are 5, 10, 20, and 40")
    cache_path = _cache_path(
        args.cache_dir, args.outer_unit, args.reader, args.model_seed
    )
    if not args.evaluate_only and (args.force_cache or not cache_path.exists()):
        prepare_unit_cache(
            args.outer_unit,
            args.reader,
            args.model_seed,
            cache_path,
        )
    if args.prepare_only:
        print(json.dumps({"cache": str(cache_path), "status": "prepared"}))
        return
    arrays = load_unit_cache(cache_path)
    result = evaluate_unit(
        arrays,
        args.outer_unit,
        args.reader,
        args.model_seed,
        args.budgets,
        args.random_repeats,
    )
    stem = _result_stem(args.outer_unit, args.reader, args.model_seed)
    json_path = args.output_dir / f"{stem}.json"
    csv_path = args.output_dir / f"{stem}_records.csv"
    _atomic_json(json_path, result)
    _write_records_csv(csv_path, result["records"])
    output_digest = hashlib.sha256(json_path.read_bytes()).hexdigest()
    print(
        json.dumps(
            {
                "status": "complete",
                "json": str(json_path),
                "records": str(csv_path),
                "json_sha256": output_digest,
                "reader_gate": result["reader_gate"],
                "infrastructure": result["infrastructure"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
