from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Dict, Iterable, List, Sequence

import numpy as np

from evaluate_acst_budget import (
    CachedExample,
    cache_examples,
    make_probe,
    parse_budgets,
    row_from_metrics,
    write_csv,
)
from evaluate_representation_probe import (
    build_observational_training_set,
    parse_seeds,
    resolve_device,
    train_tcn,
)
from fi_bench import TRAP_NAMES
from metrics import evaluate_predictions


DEFAULT_STRATEGIES = (
    "oracle_false_severity",
    "oracle_false_random",
    "oracle_false_diverse",
    "oracle_false_stratified",
    "oracle_false_composition_matched",
    "random_population",
    "stratified_population",
)

STOCHASTIC_STRATEGIES = {
    "oracle_false_random",
    "oracle_false_diverse",
    "oracle_false_stratified",
    "oracle_false_composition_matched",
    "random_population",
    "stratified_population",
}


def validate_disjoint_sets(named_sets: Dict[str, Sequence[int]]) -> None:
    names = list(named_sets)
    for left_index, left_name in enumerate(names):
        left = set(named_sets[left_name])
        for right_name in names[left_index + 1 :]:
            overlap = sorted(left.intersection(named_sets[right_name]))
            if overlap:
                preview = ",".join(str(value) for value in overlap[:8])
                raise ValueError(
                    f"{left_name} and {right_name} seeds overlap ({preview}). "
                    "N28 requires disjoint train, pool, and test sets."
                )


def false_mask(pool: Sequence[CachedExample]) -> np.ndarray:
    return np.asarray(
        [bool(example.direct_metrics["false_intervention_claim"]) for example in pool],
        dtype=bool,
    )


def standardized_features(pool: Sequence[CachedExample]) -> np.ndarray:
    features = np.asarray([example.feature for example in pool], dtype=np.float32)
    return (features - features.mean(axis=0, keepdims=True)) / (
        features.std(axis=0, keepdims=True) + 1e-6
    )


def shuffled_round_robin(
    groups: Dict[str, Sequence[int]], rng: np.random.Generator
) -> List[int]:
    queues: Dict[str, List[int]] = {}
    for key, values in groups.items():
        values_array = np.asarray(list(values), dtype=int)
        queues[key] = [int(value) for value in rng.permutation(values_array)]

    keys = list(queues)
    rng.shuffle(keys)
    output: List[int] = []
    while keys:
        next_keys: List[str] = []
        for key in keys:
            queue = queues[key]
            if queue:
                output.append(queue.pop())
            if queue:
                next_keys.append(key)
        keys = next_keys
        if keys:
            rng.shuffle(keys)
    return output


def grouped_indices(
    pool: Sequence[CachedExample], indices: Iterable[int]
) -> Dict[str, List[int]]:
    groups: Dict[str, List[int]] = defaultdict(list)
    for idx in indices:
        groups[pool[int(idx)].instance.trap].append(int(idx))
    return dict(groups)


def kcenter_order(
    candidate_indices: Sequence[int],
    features: np.ndarray,
    rng: np.random.Generator,
) -> List[int]:
    candidates = np.asarray(candidate_indices, dtype=int)
    if len(candidates) == 0:
        return []

    selected = [int(rng.choice(candidates))]
    remaining = np.ones(len(candidates), dtype=bool)
    remaining[np.where(candidates == selected[0])[0][0]] = False
    min_distance = np.linalg.norm(features[candidates] - features[selected[0]], axis=1)

    while remaining.any():
        scores = min_distance.copy()
        scores[~remaining] = -np.inf
        local_index = int(np.argmax(scores))
        selected.append(int(candidates[local_index]))
        remaining[local_index] = False
        min_distance = np.minimum(
            min_distance,
            np.linalg.norm(features[candidates] - features[candidates[local_index]], axis=1),
        )
    return selected


def severity_order(pool: Sequence[CachedExample]) -> List[int]:
    false = false_mask(pool)
    effect_error = np.asarray(
        [float(example.direct_metrics["effect_error"]) for example in pool],
        dtype=np.float32,
    )
    positives = np.flatnonzero(false)
    negatives = np.flatnonzero(~false)
    positive_order = positives[np.argsort(-effect_error[positives])]
    negative_order = negatives[np.argsort(-effect_error[negatives])]
    return [int(idx) for idx in np.concatenate([positive_order, negative_order])]


def composition_matched_order(
    pool: Sequence[CachedExample], rng: np.random.Generator
) -> List[int]:
    """Match the severity oracle's trap sequence while randomizing within traps."""
    reference = severity_order(pool)
    false = false_mask(pool)
    positive_groups = grouped_indices(pool, np.flatnonzero(false))
    negative_groups = grouped_indices(pool, np.flatnonzero(~false))
    for groups in (positive_groups, negative_groups):
        for trap, values in groups.items():
            groups[trap] = [int(value) for value in rng.permutation(values)]

    output: List[int] = []
    for reference_idx in reference:
        trap = pool[reference_idx].instance.trap
        groups = positive_groups if false[reference_idx] else negative_groups
        output.append(groups[trap].pop())
    return output


def selection_order(
    pool: Sequence[CachedExample],
    strategy: str,
    rng: np.random.Generator,
) -> List[int]:
    false = false_mask(pool)
    positives = np.flatnonzero(false)
    negatives = np.flatnonzero(~false)
    all_indices = np.arange(len(pool), dtype=int)

    if strategy == "oracle_false_severity":
        return severity_order(pool)
    if strategy == "oracle_false_random":
        return [
            int(idx)
            for idx in np.concatenate(
                [rng.permutation(positives), rng.permutation(negatives)]
            )
        ]
    if strategy == "oracle_false_diverse":
        features = standardized_features(pool)
        return kcenter_order(positives, features, rng) + kcenter_order(
            negatives, features, rng
        )
    if strategy == "oracle_false_stratified":
        return shuffled_round_robin(grouped_indices(pool, positives), rng) + shuffled_round_robin(
            grouped_indices(pool, negatives), rng
        )
    if strategy == "oracle_false_composition_matched":
        return composition_matched_order(pool, rng)
    if strategy == "random_population":
        return [int(idx) for idx in rng.permutation(all_indices)]
    if strategy == "stratified_population":
        return shuffled_round_robin(grouped_indices(pool, all_indices), rng)
    raise ValueError(f"Unknown N28 strategy {strategy!r}")


def normalized_entropy(counts: Counter[str]) -> float:
    if len(counts) <= 1:
        return 0.0
    values = np.asarray(list(counts.values()), dtype=np.float64)
    probabilities = values / values.sum()
    return float(-(probabilities * np.log(probabilities)).sum() / np.log(len(counts)))


def summarize_selection(
    pool: Sequence[CachedExample],
    selected: Sequence[int],
    strategy: str,
    budget: int,
    repeat: int,
    repair_rows: Sequence[Dict[str, object]],
) -> Dict[str, object]:
    examples = [pool[int(idx)] for idx in selected]
    false_values = [float(example.direct_metrics["false_intervention_claim"]) for example in examples]
    trap_counts = Counter(example.instance.trap for example in examples)
    false_trap_counts = Counter(
        example.instance.trap
        for example in examples
        if bool(example.direct_metrics["false_intervention_claim"])
    )
    return {
        "strategy": strategy,
        "budget": budget,
        "repeat": repeat,
        "discoveries": int(sum(false_values)),
        "selected_false_rate": float(mean(false_values)),
        "distinct_traps": len(trap_counts),
        "trap_entropy": normalized_entropy(trap_counts),
        "false_trap_entropy": normalized_entropy(false_trap_counts),
        "selected_effect_error_mean": float(
            mean(float(example.direct_metrics["effect_error"]) for example in examples)
        ),
        "selected_abs_true_effect_mean": float(
            mean(abs(float(example.direct_metrics["true_effect"])) for example in examples)
        ),
        "repair_false_claim_rate": float(
            mean(float(row["false_intervention_claim"]) for row in repair_rows)
        ),
        "repair_intervention_error": float(
            mean(float(row["intervention_error"]) for row in repair_rows)
        ),
        "repair_effect_error": float(mean(float(row["effect_error"]) for row in repair_rows)),
        "trap_counts": json.dumps(dict(sorted(trap_counts.items())), sort_keys=True),
        "false_trap_counts": json.dumps(
            dict(sorted(false_trap_counts.items())), sort_keys=True
        ),
    }


def evaluate_probe_on_cache_batched(
    probe,
    test_cache: Sequence[CachedExample],
    strategy: str,
    budget: int,
    repeat: int,
    model: str,
) -> List[Dict[str, object]]:
    features = np.asarray([example.feature for example in test_cache], dtype=np.float32)
    predicted_deltas = probe.predict(features)
    rows: List[Dict[str, object]] = []
    for example, predicted_delta in zip(test_cache, predicted_deltas):
        forecast_do = example.forecast_obs.copy()
        outcome = example.instance.intervention.outcome
        forecast_do[:, outcome] = example.forecast_obs[:, outcome] + predicted_delta
        metrics = evaluate_predictions(example.instance, example.forecast_obs, forecast_do)
        rows.append(row_from_metrics(example, metrics, strategy, budget, repeat, model))
    return rows


def selection_detail_rows(
    pool: Sequence[CachedExample],
    selected: Sequence[int],
    strategy: str,
    budget: int,
    repeat: int,
) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for rank, idx in enumerate(selected, start=1):
        example = pool[int(idx)]
        rows.append(
            {
                "strategy": strategy,
                "budget": budget,
                "repeat": repeat,
                "rank": rank,
                "pool_index": int(idx),
                "trap": example.instance.trap,
                "seed": example.instance.seed,
                "false_intervention_claim": float(
                    example.direct_metrics["false_intervention_claim"]
                ),
                "effect_error": float(example.direct_metrics["effect_error"]),
                "true_effect": float(example.direct_metrics["true_effect"]),
                "pred_effect": float(example.direct_metrics["pred_effect"]),
            }
        )
    return rows


def distribution_summary(records: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    groups: Dict[tuple, List[Dict[str, object]]] = defaultdict(list)
    for record in records:
        groups[(record["strategy"], record["budget"])].append(record)

    metrics = [
        "discoveries",
        "selected_false_rate",
        "distinct_traps",
        "trap_entropy",
        "false_trap_entropy",
        "selected_effect_error_mean",
        "selected_abs_true_effect_mean",
        "repair_false_claim_rate",
        "repair_intervention_error",
        "repair_effect_error",
    ]
    output: List[Dict[str, object]] = []
    for (strategy, budget), items in sorted(groups.items()):
        row: Dict[str, object] = {
            "strategy": strategy,
            "budget": budget,
            "repeats": len(items),
        }
        for metric in metrics:
            values = np.asarray([float(item[metric]) for item in items], dtype=np.float64)
            row[f"{metric}_mean"] = float(values.mean())
            row[f"{metric}_std"] = float(values.std(ddof=1)) if len(values) > 1 else 0.0
            row[f"{metric}_p05"] = float(np.quantile(values, 0.05))
            row[f"{metric}_p50"] = float(np.quantile(values, 0.50))
            row[f"{metric}_p95"] = float(np.quantile(values, 0.95))
        output.append(row)
    return output


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# N28 Discovery--Repair Oracle Diagnostics",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Pool false claims: `{payload['training']['pool_false_claims']}` / "
        f"`{payload['training']['pool_examples']}`",
        "",
        "All oracle-false strategies are discovery-optimal while the budget does "
        "not exceed the number of false claims in the pool. Their repair-risk "
        "distribution tests whether the N27 result survives tie-breaking.",
        "",
        "| Strategy | B | Repeats | Discoveries | TrapEntropy | SelectedEffectError | RepairFalse | RepairDoError |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["distribution"]:
        lines.append(
            "| {strategy} | {budget} | {repeats} | {discoveries_mean:.2f} | "
            "{trap_entropy_mean:.3f} | {selected_effect_error_mean_mean:.3f} | "
            "{repair_false_claim_rate_mean:.3f} | "
            "{repair_intervention_error_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="discovery_repair_oracles_local")
    parser.add_argument("--train-seeds", default="0:40")
    parser.add_argument("--pool-seeds", default="80:120")
    parser.add_argument("--test-seeds", default="160:200")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--lag", type=int, default=24)
    parser.add_argument("--hidden", type=int, default=96)
    parser.add_argument("--levels", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=35)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=10.0)
    parser.add_argument("--probe-type", choices=["ridge", "gated"], default="gated")
    parser.add_argument("--gate-threshold", type=float, default=0.50)
    parser.add_argument("--gate-mode", choices=["soft", "hard"], default="soft")
    parser.add_argument("--budgets", default="5,10,20,40,80")
    parser.add_argument("--strategies", default=",".join(DEFAULT_STRATEGIES))
    parser.add_argument("--repeats", type=int, default=20)
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    train_seeds = parse_seeds(args.train_seeds)
    pool_seeds = parse_seeds(args.pool_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    validate_disjoint_sets(
        {"train": train_seeds, "pool": pool_seeds, "test": test_seeds}
    )
    traps = [value.strip() for value in args.traps.split(",") if value.strip()]
    budgets = sorted(parse_budgets(args.budgets))
    strategies = [value.strip() for value in args.strategies.split(",") if value.strip()]
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
    )
    tcn, train_losses = train_tcn(
        x=x_train,
        y=y_train,
        dim=y_train.shape[1],
        lag=args.lag,
        hidden=args.hidden,
        levels=args.levels,
        dropout=args.dropout,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        seed=args.seed,
        device=device,
    )
    pool_cache = cache_examples(
        tcn,
        traps,
        pool_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        include_trap_features=False,
    )
    test_cache = cache_examples(
        tcn,
        traps,
        test_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        include_trap_features=False,
    )
    pool_x = np.asarray([example.feature for example in pool_cache], dtype=np.float32)
    pool_y = np.asarray([example.true_delta for example in pool_cache], dtype=np.float32)

    records: List[Dict[str, object]] = []
    details: List[Dict[str, object]] = []
    for strategy in strategies:
        strategy_repeats = args.repeats if strategy in STOCHASTIC_STRATEGIES else 1
        for repeat in range(strategy_repeats):
            rng = np.random.default_rng(args.seed + 1009 * repeat + 7919 * strategies.index(strategy))
            order = selection_order(pool_cache, strategy, rng)
            if len(set(order)) != len(pool_cache):
                raise RuntimeError(f"{strategy} did not produce a permutation of the pool")
            for budget in budgets:
                selected = order[: min(budget, len(order))]
                probe, model_name = make_probe(
                    args.probe_type,
                    args.probe_ridge,
                    args.gate_threshold,
                    args.gate_mode,
                )
                probe.fit(pool_x[selected], pool_y[selected])
                repair_rows = evaluate_probe_on_cache_batched(
                    probe,
                    test_cache,
                    strategy,
                    budget,
                    repeat,
                    model_name,
                )
                records.append(
                    summarize_selection(
                        pool_cache,
                        selected,
                        strategy,
                        budget,
                        repeat,
                        repair_rows,
                    )
                )
                details.extend(
                    selection_detail_rows(
                        pool_cache, selected, strategy, budget, repeat
                    )
                )

    distribution = distribution_summary(records)
    pool_false_claims = int(false_mask(pool_cache).sum())
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "pool_seeds": pool_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "budgets": budgets,
            "strategies": strategies,
            "repeats": args.repeats,
            "probe_type": args.probe_type,
            "probe_ridge": args.probe_ridge,
            "gate_threshold": args.gate_threshold,
            "gate_mode": args.gate_mode,
            "seed": args.seed,
            "device": device,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "pool_examples": len(pool_cache),
            "pool_false_claims": pool_false_claims,
            "test_examples": len(test_cache),
            "feature_dim": int(pool_x.shape[1]),
        },
        "records": records,
        "selection_details": details,
        "distribution": distribution,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    records_path = asset_dir / f"table_{args.run_id}_records.csv"
    details_path = asset_dir / f"table_{args.run_id}_selections.csv"
    distribution_path = asset_dir / f"table_{args.run_id}_distribution.csv"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(records, records_path, list(records[0]))
    write_csv(details, details_path, list(details[0]))
    write_csv(distribution, distribution_path, list(distribution[0]))
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {records_path}")
    print(f"Wrote {details_path}")
    print(f"Wrote {distribution_path}")
    print(f"Pool false claims: {pool_false_claims}/{len(pool_cache)}")


if __name__ == "__main__":
    main()
