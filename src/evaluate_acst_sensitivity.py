from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np

from evaluate_acst_budget import (
    CachedExample,
    aggregate,
    cache_examples,
    direct_rows,
    evaluate_probe_on_cache,
    exposure_rows,
    make_probe,
    parse_budgets,
    parse_seeds,
    select_contrast_indices,
    select_diverse_indices,
    write_csv,
    write_markdown,
)
from evaluate_representation_probe import build_observational_training_set, resolve_device, train_tcn
from fi_bench import TRAP_NAMES


def parse_floats(spec: str) -> List[float]:
    return [float(x) for x in spec.split(",") if x.strip()]


def refresh_acst_scores(pool: Sequence[CachedExample], epsilon: float) -> None:
    for example in pool:
        predicted_effect = float(example.scores["effect_claim"])
        forecast_error = float(example.scores["forecast_error"])
        repr_shift = float(np.linalg.norm(example.feature))
        example.scores["acst"] = predicted_effect / (forecast_error + epsilon)
        example.scores["acst_shift"] = example.scores["acst"] + 0.01 * repr_shift


def select_indices_for_condition(
    pool: Sequence[CachedExample],
    strategy: str,
    budget: int,
    rng: np.random.Generator,
    diverse_risk_weight: float,
) -> np.ndarray:
    budget = min(budget, len(pool))
    if strategy == "random":
        return rng.permutation(len(pool))[:budget]
    if strategy == "acst_contrast":
        return select_contrast_indices(pool, budget)
    if strategy == "acst_diverse":
        return select_diverse_indices(pool, budget, score_name="acst", risk_weight=diverse_risk_weight)
    if strategy == "acst_frontier":
        from evaluate_acst_budget import select_frontier_indices

        return select_frontier_indices(pool, budget)
    scores = np.asarray([example.scores[strategy] for example in pool])
    return np.argsort(-scores)[:budget]


def annotate_condition(
    rows: Sequence[Dict[str, object]],
    epsilon: float,
    diverse_risk_weight: float,
) -> List[Dict[str, object]]:
    return [
        {
            "acst_epsilon": epsilon,
            "diverse_risk_weight": diverse_risk_weight,
            **row,
        }
        for row in rows
    ]


def write_sensitivity_markdown(payload: Dict[str, object], path: Path) -> None:
    config = payload["config"]
    lines = [
        f"# ACST Sensitivity Report: {payload['run_id']}",
        "",
        "## Configuration",
        "",
        f"- epsilon values: {config['epsilon_values']}",
        f"- diverse risk weights: {config['diverse_risk_weights']}",
        f"- strategies: {config['strategies']}",
        f"- budgets: {config['budgets']}",
        f"- probe: {config['probe_type']} / {config['gate_mode']}",
        f"- train/pool/test seeds: {config['train_seeds']} / {config['pool_seeds']} / {config['test_seeds']}",
        f"- final next-step MSE: {payload['training']['final_next_step_mse']:.6f}",
        "",
        "## Exposure Summary",
        "",
        "| Eps | RiskW | Strategy | Budget | Selected false | Selected gap |",
        "|---:|---:|---|---:|---:|---:|",
    ]
    exposure_rows = [
        row
        for row in payload["exposure_curve"]
        if int(row["budget"]) in {5, 10, 20, 40}
        and str(row["strategy"]) in {"random", "acst", "acst_diverse", "acst_contrast"}
    ]
    for row in sorted(
        exposure_rows,
        key=lambda r: (
            float(r["acst_epsilon"]),
            float(r["diverse_risk_weight"]),
            str(r["strategy"]),
            int(r["budget"]),
        ),
    ):
        lines.append(
            "| {acst_epsilon:.3g} | {diverse_risk_weight:.2f} | {strategy} | {budget} | "
            "{false_intervention_claim_mean:.3f} | {gap_ratio_mean:.3f} |".format(**row)
        )

    lines.extend(
        [
            "",
            "## Repair Summary",
            "",
            "| Eps | RiskW | Strategy | Budget | False | Do error |",
            "|---:|---:|---|---:|---:|---:|",
        ]
    )
    repair_rows = [
        row
        for row in payload["curve"]
        if int(row["budget"]) in {20, 40, 80, 160}
        and str(row["strategy"]) in {"random", "acst", "acst_diverse", "acst_contrast"}
    ]
    for row in sorted(
        repair_rows,
        key=lambda r: (
            float(r["acst_epsilon"]),
            float(r["diverse_risk_weight"]),
            str(r["strategy"]),
            int(r["budget"]),
        ),
    ):
        lines.append(
            "| {acst_epsilon:.3g} | {diverse_risk_weight:.2f} | {strategy} | {budget} | "
            "{false_intervention_claim_mean:.3f} | {intervention_error_mean:.3f} |".format(**row)
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="acst_sensitivity_local")
    parser.add_argument("--train-seeds", default="0:80")
    parser.add_argument("--pool-seeds", default="0:80")
    parser.add_argument("--test-seeds", default="80:120")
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
    parser.add_argument("--budgets", default="0,5,10,20,40,80,160")
    parser.add_argument("--strategies", default="random,acst,acst_diverse,acst_contrast")
    parser.add_argument("--epsilon-values", default="0.01,0.05,0.10,0.20")
    parser.add_argument("--diverse-risk-weights", default="0.35,0.55,0.75")
    parser.add_argument("--random-repeats", type=int, default=3)
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = [x.strip() for x in args.traps.split(",") if x.strip()]
    train_seeds = parse_seeds(args.train_seeds)
    pool_seeds = parse_seeds(args.pool_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    budgets = parse_budgets(args.budgets)
    strategies = [x.strip() for x in args.strategies.split(",") if x.strip()]
    epsilon_values = parse_floats(args.epsilon_values)
    diverse_risk_weights = parse_floats(args.diverse_risk_weights)
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps, train_seeds, args.train_length, args.horizon, args.noise_scale, args.lag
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
        args.include_trap_features,
    )
    test_cache = cache_examples(
        tcn,
        traps,
        test_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.include_trap_features,
    )
    pool_x = np.asarray([example.feature for example in pool_cache], dtype=np.float32)
    pool_y = np.asarray([example.true_delta for example in pool_cache], dtype=np.float32)

    rows: List[Dict[str, object]] = []
    exposure: List[Dict[str, object]] = []
    for epsilon in epsilon_values:
        refresh_acst_scores(pool_cache, epsilon)
        for diverse_risk_weight in diverse_risk_weights:
            for strategy in strategies:
                repeats = args.random_repeats if strategy == "random" else 1
                for repeat in range(repeats):
                    rng = np.random.default_rng(args.seed + 1009 * repeat)
                    for budget in budgets:
                        if budget == 0:
                            rows.extend(annotate_condition(direct_rows(test_cache, strategy, repeat), epsilon, diverse_risk_weight))
                            continue
                        selected = select_indices_for_condition(
                            pool_cache,
                            strategy,
                            budget,
                            rng,
                            diverse_risk_weight,
                        )
                        exposure.extend(
                            annotate_condition(
                                exposure_rows(pool_cache, selected, strategy, budget, repeat),
                                epsilon,
                                diverse_risk_weight,
                            )
                        )
                        probe, model_name = make_probe(
                            args.probe_type,
                            args.probe_ridge,
                            args.gate_threshold,
                            args.gate_mode,
                        )
                        probe.fit(pool_x[selected], pool_y[selected])
                        rows.extend(
                            annotate_condition(
                                evaluate_probe_on_cache(probe, test_cache, strategy, budget, repeat, model_name),
                                epsilon,
                                diverse_risk_weight,
                            )
                        )

    curve = aggregate(rows, ["acst_epsilon", "diverse_risk_weight", "strategy", "budget"])
    curve_by_trap = aggregate(rows, ["acst_epsilon", "diverse_risk_weight", "strategy", "budget", "trap"])
    exposure_curve = aggregate(exposure, ["acst_epsilon", "diverse_risk_weight", "strategy", "budget"])
    exposure_by_trap = aggregate(exposure, ["acst_epsilon", "diverse_risk_weight", "strategy", "budget", "trap"])

    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "pool_seeds": pool_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "lag": args.lag,
            "hidden": args.hidden,
            "levels": args.levels,
            "dropout": args.dropout,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "lr": args.lr,
            "weight_decay": args.weight_decay,
            "probe_ridge": args.probe_ridge,
            "probe_type": args.probe_type,
            "gate_threshold": args.gate_threshold,
            "gate_mode": args.gate_mode,
            "budgets": budgets,
            "strategies": strategies,
            "epsilon_values": epsilon_values,
            "diverse_risk_weights": diverse_risk_weights,
            "random_repeats": args.random_repeats,
            "include_trap_features": args.include_trap_features,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "losses": train_losses,
            "pool_examples": int(len(pool_cache)),
            "test_examples": int(len(test_cache)),
            "probe_feature_dim": int(pool_x.shape[1]),
        },
        "curve": curve,
        "curve_by_trap": curve_by_trap,
        "exposure_curve": exposure_curve,
        "exposure_by_trap": exposure_by_trap,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    curve_path = asset_dir / f"table_{args.run_id}_curve.csv"
    trap_path = asset_dir / f"table_{args.run_id}_curve_by_trap.csv"
    exposure_path = asset_dir / f"table_{args.run_id}_exposure_curve.csv"
    exposure_trap_path = asset_dir / f"table_{args.run_id}_exposure_by_trap.csv"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_sensitivity_markdown(payload, md_path)
    fields = [
        "acst_epsilon",
        "diverse_risk_weight",
        "strategy",
        "budget",
        "n",
        "forecast_error_mean",
        "intervention_error_mean",
        "effect_error_mean",
        "false_intervention_claim_mean",
        "forecast_intervention_gap_raw_mean",
        "gap_ratio_mean",
    ]
    trap_fields = fields[:4] + ["trap"] + fields[4:]
    write_csv(curve, curve_path, fields)
    write_csv(curve_by_trap, trap_path, trap_fields)
    write_csv(exposure_curve, exposure_path, fields)
    write_csv(exposure_by_trap, exposure_trap_path, trap_fields)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {curve_path}")
    print(f"Wrote {trap_path}")
    print(f"Wrote {exposure_path}")
    print(f"Wrote {exposure_trap_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")


if __name__ == "__main__":
    main()
