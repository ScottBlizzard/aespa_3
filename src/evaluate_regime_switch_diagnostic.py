from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence

import numpy as np

from evaluate_acst_budget import GatedRidgeProbe
from evaluate_fig1 import parse_seeds
from evaluate_pooled_transformer import (
    build_observational_training_set,
    direct_rollout_feature,
    evaluate_direct,
    evaluate_oracle,
    evaluate_probe,
    evaluate_ridge,
    parse_traps,
    train_pooled_transformer,
)
from evaluate_representation_probe import RidgeProbe, resolve_device
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from metrics import evaluate_predictions


REGIME_TRAP = "regime_switch"
BASE_TRAPS = tuple(trap for trap in TRAP_NAMES if trap != REGIME_TRAP)

NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
    "true_effect",
    "pred_effect",
    "abs_true_effect",
    "abs_pred_effect",
    "sign_flip",
    "missed_large_effect",
    "wrong_sign_large_effect",
    "magnitude_failure",
]


@dataclass
class ProbeExample:
    seed: int
    feature: np.ndarray
    true_delta: np.ndarray
    direct_metrics: Dict[str, float]
    acst_score: float
    effect_score: float


def parse_budgets(spec: str) -> List[int]:
    return [int(x.strip()) for x in spec.split(",") if x.strip()]


def parse_strategies(spec: str) -> List[str]:
    return [x.strip() for x in spec.split(",") if x.strip()]


def effect_band(value: float, threshold: float) -> str:
    av = abs(float(value))
    if av < threshold:
        return "below_threshold"
    if av < 2.0 * threshold:
        return "near_threshold"
    if av < 5.0 * threshold:
        return "moderate"
    return "large"


def failure_type(row: Dict[str, object], threshold: float) -> str:
    true_effect = float(row["true_effect"])
    pred_effect = float(row["pred_effect"])
    true_large = abs(true_effect) >= threshold
    pred_large = abs(pred_effect) >= threshold
    if pred_large and not true_large:
        return "false_positive"
    if true_large and not pred_large:
        return "missed_large_effect"
    if true_large and pred_large and np.sign(true_effect) != np.sign(pred_effect):
        return "wrong_sign_large_effect"
    if true_large and abs(pred_effect - true_effect) > max(threshold, abs(true_effect) * 0.75):
        return "magnitude_failure"
    return "ok"


def enrich_row(
    row: Dict[str, object],
    *,
    condition: str,
    selection: str,
    budget: int,
    repeat: int,
    n_regime_probe_labels: int,
    train_regime_observed: bool,
    effect_threshold: float,
) -> Dict[str, object]:
    true_effect = float(row["true_effect"])
    pred_effect = float(row["pred_effect"])
    kind = failure_type(row, effect_threshold)
    out = dict(row)
    out.update(
        {
            "condition": condition,
            "selection": selection,
            "budget": int(budget),
            "repeat": int(repeat),
            "n_regime_probe_labels": int(n_regime_probe_labels),
            "train_regime_observed": float(train_regime_observed),
            "intervention_scale": float(row.get("intervention_scale", 1.0)),
            "abs_true_effect": abs(true_effect),
            "abs_pred_effect": abs(pred_effect),
            "true_effect_band": effect_band(true_effect, effect_threshold),
            "pred_effect_band": effect_band(pred_effect, effect_threshold),
            "failure_type": kind,
            "sign_flip": float(kind == "wrong_sign_large_effect"),
            "missed_large_effect": float(kind == "missed_large_effect"),
            "wrong_sign_large_effect": float(kind == "wrong_sign_large_effect"),
            "magnitude_failure": float(kind == "magnitude_failure"),
        }
    )
    return out


def add_instance_metadata(row: Dict[str, object], instance: TrapInstance) -> Dict[str, object]:
    out = dict(row)
    out["intervention_scale"] = float(instance.metadata.get("intervention_scale", 1.0))
    out["true_effect_type"] = float(instance.metadata.get("true_effect_type", 0.0))
    return out


def build_probe_examples(
    model,
    trap: str,
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
    feature_traps: Sequence[str],
    include_trap_features: bool,
) -> List[ProbeExample]:
    examples: List[ProbeExample] = []
    for seed in seeds:
        instance = generate_instance(trap, seed, train_length, horizon, noise_scale, intervention_scale)
        feature, forecast_obs, forecast_do = direct_rollout_feature(
            model,
            instance,
            horizon,
            feature_traps,
            include_trap_features,
        )
        outcome = instance.intervention.outcome
        true_delta = instance.do_future[:, outcome] - instance.observed_future[:, outcome]
        direct_metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
        effect_score = abs(float(direct_metrics["pred_effect"]))
        acst_score = effect_score / (float(direct_metrics["forecast_error"]) + 0.05)
        examples.append(
            ProbeExample(
                seed=seed,
                feature=feature.astype(np.float32),
                true_delta=true_delta.astype(np.float32),
                direct_metrics=direct_metrics,
                acst_score=acst_score,
                effect_score=effect_score,
            )
        )
    return examples


def select_examples(
    examples: Sequence[ProbeExample],
    budget: int,
    strategy: str,
    repeat: int,
    seed: int,
) -> List[ProbeExample]:
    if budget <= 0:
        return []
    budget = min(int(budget), len(examples))
    if strategy == "acst":
        return sorted(examples, key=lambda item: item.acst_score, reverse=True)[:budget]
    if strategy == "effect":
        return sorted(examples, key=lambda item: item.effect_score, reverse=True)[:budget]
    if strategy == "random":
        rng = np.random.default_rng(seed + 10_000 * repeat + budget)
        indices = rng.choice(len(examples), size=budget, replace=False)
        return [examples[int(i)] for i in indices]
    raise ValueError(f"Unknown selection strategy: {strategy}")


def fit_probes(
    base_x: np.ndarray,
    base_y: np.ndarray,
    selected: Sequence[ProbeExample],
    probe_ridge: float,
    gated_ridge: float,
    effect_threshold: float,
    gate_threshold: float,
):
    if selected:
        extra_x = np.asarray([item.feature for item in selected], dtype=np.float32)
        extra_y = np.asarray([item.true_delta for item in selected], dtype=np.float32)
        probe_x = np.concatenate([base_x, extra_x], axis=0)
        probe_y = np.concatenate([base_y, extra_y], axis=0)
    else:
        probe_x = base_x
        probe_y = base_y
    ridge_probe = RidgeProbe(ridge=probe_ridge).fit(probe_x, probe_y)
    gated_probe = GatedRidgeProbe(
        ridge=gated_ridge,
        effect_threshold=effect_threshold,
        gate_threshold=gate_threshold,
        gate_mode="soft",
    ).fit(probe_x, probe_y)
    return ridge_probe, gated_probe, int(len(probe_x))


def evaluate_condition(
    model,
    ridge_probe,
    gated_probe,
    *,
    test_seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
    feature_traps: Sequence[str],
    include_trap_features: bool,
    condition: str,
    selection: str,
    budget: int,
    repeat: int,
    n_regime_probe_labels: int,
    train_regime_observed: bool,
    effect_threshold: float,
    include_direct: bool,
    include_ridge_var: bool,
    include_oracle: bool,
) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for seed in test_seeds:
        instance = generate_instance(
            REGIME_TRAP,
            seed,
            train_length,
            horizon,
            noise_scale,
            intervention_scale,
        )
        if include_direct:
            rows.append(
                enrich_row(
                    add_instance_metadata(evaluate_direct(instance, model), instance),
                    condition=condition,
                    selection=selection,
                    budget=budget,
                    repeat=repeat,
                    n_regime_probe_labels=n_regime_probe_labels,
                    train_regime_observed=train_regime_observed,
                    effect_threshold=effect_threshold,
                )
            )
        rows.append(
            enrich_row(
                add_instance_metadata(
                    evaluate_probe(
                        instance,
                        model,
                        ridge_probe,
                        "pooled_transformer_probe_ridge",
                        feature_traps,
                        include_trap_features,
                    ),
                    instance,
                ),
                condition=condition,
                selection=selection,
                budget=budget,
                repeat=repeat,
                n_regime_probe_labels=n_regime_probe_labels,
                train_regime_observed=train_regime_observed,
                effect_threshold=effect_threshold,
            )
        )
        rows.append(
            enrich_row(
                add_instance_metadata(
                    evaluate_probe(
                        instance,
                        model,
                        gated_probe,
                        "pooled_transformer_probe_gated",
                        feature_traps,
                        include_trap_features,
                    ),
                    instance,
                ),
                condition=condition,
                selection=selection,
                budget=budget,
                repeat=repeat,
                n_regime_probe_labels=n_regime_probe_labels,
                train_regime_observed=train_regime_observed,
                effect_threshold=effect_threshold,
            )
        )
        if include_ridge_var:
            rows.append(
                enrich_row(
                    add_instance_metadata(evaluate_ridge(instance), instance),
                    condition=condition,
                    selection=selection,
                    budget=budget,
                    repeat=repeat,
                    n_regime_probe_labels=n_regime_probe_labels,
                    train_regime_observed=train_regime_observed,
                    effect_threshold=effect_threshold,
                )
            )
        if include_oracle:
            rows.append(
                enrich_row(
                    add_instance_metadata(evaluate_oracle(instance), instance),
                    condition=condition,
                    selection=selection,
                    budget=budget,
                    repeat=repeat,
                    n_regime_probe_labels=n_regime_probe_labels,
                    train_regime_observed=train_regime_observed,
                    effect_threshold=effect_threshold,
                )
            )
    return rows


def aggregate(rows: Sequence[Dict[str, object]], group_keys: Sequence[str]) -> List[Dict[str, object]]:
    grouped: Dict[tuple, List[Dict[str, object]]] = {}
    for row in rows:
        grouped.setdefault(tuple(row[key] for key in group_keys), []).append(row)
    out_rows: List[Dict[str, object]] = []
    for key, items in sorted(grouped.items()):
        out: Dict[str, object] = {name: value for name, value in zip(group_keys, key)}
        out["n"] = len(items)
        for metric in NUMERIC_KEYS:
            values = [float(item[metric]) for item in items if metric in item]
            if values:
                out[f"{metric}_mean"] = float(mean(values))
        out_rows.append(out)
    return out_rows


def aggregate_failures(rows: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    keys = ["condition", "selection", "budget", "model", "failure_type"]
    grouped: Dict[tuple, List[Dict[str, object]]] = {}
    for row in rows:
        grouped.setdefault(tuple(row[key] for key in keys), []).append(row)
    out_rows: List[Dict[str, object]] = []
    for key, items in sorted(grouped.items()):
        out = {name: value for name, value in zip(keys, key)}
        out["n"] = len(items)
        out["share"] = float(len(items) / max(1, len([r for r in rows if all(r[k] == out[k] for k in keys[:-1])])))
        out_rows.append(out)
    return out_rows


def write_csv(rows: Sequence[Dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames: List[str] = []
    for row in rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        f"# Regime-Switch Repair Diagnostic: {payload['run_id']}",
        "",
        "## Configuration",
        "",
        f"- budgets: {payload['config']['budgets']}",
        f"- selection strategies: {payload['config']['selection_strategies']}",
        f"- random repeats: {payload['config']['random_repeats']}",
        f"- test seeds: {payload['config']['test_seeds']}",
        f"- final LOTO next-step MSE: {payload['training']['loto_final_next_step_mse']:.6f}",
    ]
    if payload["training"].get("in_family_final_next_step_mse") is not None:
        lines.append(f"- final in-family next-step MSE: {payload['training']['in_family_final_next_step_mse']:.6f}")
    lines.extend(
        [
            "",
            "## Summary",
            "",
            "| Condition | Selection | Budget | Model | N | DoErr | EffectErr | False | PredEffect | FailureMode |",
            "|---|---|---:|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    failure_rows = payload["summary_by_failure"]
    dominant: Dict[tuple, str] = {}
    for row in failure_rows:
        key = (row["condition"], row["selection"], row["budget"], row["model"])
        current = dominant.get(key)
        if current is None or float(row["share"]) > float(current.split(":", 1)[0]):
            dominant[key] = f"{row['share']}:{row['failure_type']}"
    for row in payload["summary"]:
        key = (row["condition"], row["selection"], row["budget"], row["model"])
        failure = dominant.get(key, "0:unknown").split(":", 1)[1]
        lines.append(
            "| {condition} | {selection} | {budget} | {model} | {n} | "
            "{intervention_error_mean:.4f} | {effect_error_mean:.4f} | "
            "{false_intervention_claim_mean:.3f} | {pred_effect_mean:.4f} | {failure} |".format(
                failure=failure,
                **row,
            )
        )
    lines.extend(
        [
            "",
            "## Interpretation Stub",
            "",
            "Use this run to decide whether the held-out regime-switch failure is repaired by a small number of mechanism labels or whether explicit family coverage remains necessary.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def train_model_for_traps(args, traps: Sequence[str], seeds: Sequence[int], device: str):
    x_train, y_train = build_observational_training_set(
        traps,
        seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
        args.train_intervention_scale,
    )
    model, losses = train_pooled_transformer(
        x=x_train,
        y=y_train,
        dim=y_train.shape[1],
        lag=args.lag,
        d_model=args.d_model,
        nhead=args.nhead,
        layers=args.layers,
        ff_mult=args.ff_mult,
        dropout=args.dropout,
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        seed=args.seed,
        device=device,
    )
    return model, losses, int(len(x_train))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="regime_switch_diagnostic_local")
    parser.add_argument("--train-seeds", default="0:160")
    parser.add_argument("--base-probe-seeds", default="0:160")
    parser.add_argument("--regime-probe-seeds", default="0:160")
    parser.add_argument("--test-seeds", default="160:220")
    parser.add_argument("--budgets", default="0,5,10,20,40,80")
    parser.add_argument("--selection-strategies", default="random,acst,effect")
    parser.add_argument("--random-repeats", type=int, default=3)
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--train-intervention-scale", type=float, default=1.0)
    parser.add_argument("--probe-intervention-scale", type=float, default=1.0)
    parser.add_argument("--test-intervention-scale", type=float, default=1.0)
    parser.add_argument("--lag", type=int, default=24)
    parser.add_argument("--d-model", type=int, default=128)
    parser.add_argument("--nhead", type=int, default=4)
    parser.add_argument("--layers", type=int, default=4)
    parser.add_argument("--ff-mult", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=35)
    parser.add_argument("--batch-size", type=int, default=1024)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=1e-2)
    parser.add_argument("--gated-ridge", type=float, default=10.0)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--skip-in-family", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    train_seeds = parse_seeds(args.train_seeds)
    base_probe_seeds = parse_seeds(args.base_probe_seeds)
    regime_probe_seeds = parse_seeds(args.regime_probe_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    budgets = parse_budgets(args.budgets)
    selection_strategies = parse_strategies(args.selection_strategies)
    feature_traps = parse_traps(",".join(TRAP_NAMES))
    device = resolve_device(args.device)

    loto_model, loto_losses, loto_windows = train_model_for_traps(args, BASE_TRAPS, train_seeds, device)
    base_x, base_y = [], []
    for trap in BASE_TRAPS:
        examples = build_probe_examples(
            loto_model,
            trap,
            base_probe_seeds,
            args.train_length,
            args.horizon,
            args.noise_scale,
            args.probe_intervention_scale,
            feature_traps,
            args.include_trap_features,
        )
        base_x.extend(item.feature for item in examples)
        base_y.extend(item.true_delta for item in examples)
    base_x_arr = np.asarray(base_x, dtype=np.float32)
    base_y_arr = np.asarray(base_y, dtype=np.float32)

    regime_pool = build_probe_examples(
        loto_model,
        REGIME_TRAP,
        regime_probe_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.probe_intervention_scale,
        feature_traps,
        args.include_trap_features,
    )

    rows: List[Dict[str, object]] = []
    for budget in budgets:
        active_strategies = ["none"] if budget == 0 else selection_strategies
        for selection in active_strategies:
            repeats = args.random_repeats if selection == "random" and budget > 0 else 1
            for repeat in range(repeats):
                selected = select_examples(regime_pool, budget, selection if selection != "none" else "random", repeat, args.seed)
                ridge_probe, gated_probe, n_probe = fit_probes(
                    base_x_arr,
                    base_y_arr,
                    selected,
                    args.probe_ridge,
                    args.gated_ridge,
                    args.effect_threshold,
                    args.gate_threshold,
                )
                rows.extend(
                    evaluate_condition(
                        loto_model,
                        ridge_probe,
                        gated_probe,
                        test_seeds=test_seeds,
                        train_length=args.train_length,
                        horizon=args.horizon,
                        noise_scale=args.noise_scale,
                        intervention_scale=args.test_intervention_scale,
                        feature_traps=feature_traps,
                        include_trap_features=args.include_trap_features,
                        condition="loto_plus_regime_labels" if budget > 0 else "loto_no_regime_labels",
                        selection=selection,
                        budget=budget,
                        repeat=repeat,
                        n_regime_probe_labels=len(selected),
                        train_regime_observed=False,
                        effect_threshold=args.effect_threshold,
                        include_direct=(budget == 0 and selection == "none" and repeat == 0),
                        include_ridge_var=(budget == 0 and selection == "none" and repeat == 0),
                        include_oracle=(budget == 0 and selection == "none" and repeat == 0),
                    )
                )

    in_family_losses = None
    in_family_windows = None
    if not args.skip_in_family:
        in_model, in_family_losses, in_family_windows = train_model_for_traps(args, TRAP_NAMES, train_seeds, device)
        in_x, in_y = [], []
        for trap in TRAP_NAMES:
            examples = build_probe_examples(
                in_model,
                trap,
                base_probe_seeds,
                args.train_length,
                args.horizon,
                args.noise_scale,
                args.probe_intervention_scale,
                feature_traps,
                args.include_trap_features,
            )
            in_x.extend(item.feature for item in examples)
            in_y.extend(item.true_delta for item in examples)
        in_ridge, in_gated, n_probe = fit_probes(
            np.asarray(in_x, dtype=np.float32),
            np.asarray(in_y, dtype=np.float32),
            [],
            args.probe_ridge,
            args.gated_ridge,
            args.effect_threshold,
            args.gate_threshold,
        )
        rows.extend(
            evaluate_condition(
                in_model,
                in_ridge,
                in_gated,
                test_seeds=test_seeds,
                train_length=args.train_length,
                horizon=args.horizon,
                noise_scale=args.noise_scale,
                intervention_scale=args.test_intervention_scale,
                feature_traps=feature_traps,
                include_trap_features=args.include_trap_features,
                condition="in_family_full",
                selection="full_family",
                budget=len(base_probe_seeds),
                repeat=0,
                n_regime_probe_labels=len(base_probe_seeds),
                train_regime_observed=True,
                effect_threshold=args.effect_threshold,
                include_direct=True,
                include_ridge_var=False,
                include_oracle=False,
            )
        )

    summary = aggregate(rows, ["condition", "selection", "budget", "model"])
    summary_by_failure = aggregate_failures(rows)
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "base_probe_seeds": base_probe_seeds,
            "regime_probe_seeds": regime_probe_seeds,
            "test_seeds": test_seeds,
            "base_traps": list(BASE_TRAPS),
            "regime_trap": REGIME_TRAP,
            "feature_traps": feature_traps,
            "budgets": budgets,
            "selection_strategies": selection_strategies,
            "random_repeats": args.random_repeats,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "train_intervention_scale": args.train_intervention_scale,
            "probe_intervention_scale": args.probe_intervention_scale,
            "test_intervention_scale": args.test_intervention_scale,
            "lag": args.lag,
            "d_model": args.d_model,
            "nhead": args.nhead,
            "layers": args.layers,
            "ff_mult": args.ff_mult,
            "dropout": args.dropout,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "lr": args.lr,
            "weight_decay": args.weight_decay,
            "probe_ridge": args.probe_ridge,
            "gated_ridge": args.gated_ridge,
            "gate_threshold": args.gate_threshold,
            "effect_threshold": args.effect_threshold,
            "include_trap_features": args.include_trap_features,
            "skip_in_family": args.skip_in_family,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "loto_n_windows": loto_windows,
            "loto_final_next_step_mse": float(loto_losses[-1]) if loto_losses else None,
            "loto_losses": loto_losses,
            "loto_base_probe_examples": int(len(base_x_arr)),
            "regime_probe_pool_examples": int(len(regime_pool)),
            "in_family_n_windows": in_family_windows,
            "in_family_final_next_step_mse": float(in_family_losses[-1]) if in_family_losses else None,
            "in_family_losses": in_family_losses,
        },
        "rows": rows,
        "summary": summary,
        "summary_by_failure": summary_by_failure,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(rows, asset_dir / f"table_{args.run_id}_rows.csv")
    write_csv(summary, asset_dir / f"table_{args.run_id}_summary.csv")
    write_csv(summary_by_failure, asset_dir / f"table_{args.run_id}_failure_types.csv")
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {asset_dir / f'table_{args.run_id}_summary.csv'}")
    print(f"Final LOTO next-step MSE: {payload['training']['loto_final_next_step_mse']:.6f}")
    if payload["training"]["in_family_final_next_step_mse"] is not None:
        print(f"Final in-family next-step MSE: {payload['training']['in_family_final_next_step_mse']:.6f}")


if __name__ == "__main__":
    main()
