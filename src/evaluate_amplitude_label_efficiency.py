from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np

from evaluate_acst_budget import GatedRidgeProbe, select_indices
from evaluate_fig1 import parse_seeds
from evaluate_pooled_transformer import (
    build_observational_training_set,
    direct_rollout_feature,
    parse_traps,
    train_pooled_transformer,
)
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from metrics import evaluate_predictions


NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
]


@dataclass
class CachedExample:
    instance: TrapInstance
    feature: np.ndarray
    true_delta: np.ndarray
    forecast_obs: np.ndarray
    forecast_do_direct: np.ndarray
    direct_metrics: Dict[str, float]
    scores: Dict[str, float]


def parse_floats(spec: str) -> List[float]:
    return [float(x) for x in spec.split(",") if x.strip()]


def parse_budgets(spec: str) -> List[int]:
    return [int(x) for x in spec.split(",") if x.strip()]


def resolve_device(spec: str) -> str:
    try:
        import torch
    except Exception as exc:  # pragma: no cover - dependency guard
        raise RuntimeError("PyTorch is required for this experiment.") from exc
    if spec == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if spec == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("Requested CUDA, but torch.cuda.is_available() is false.")
    return spec


def cache_examples(
    model,
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    intervention_scale: float,
    feature_traps: Sequence[str],
    include_trap_features: bool,
) -> List[CachedExample]:
    cached: List[CachedExample] = []
    for trap in traps:
        for seed in seeds:
            instance = generate_instance(
                trap,
                seed,
                train_length,
                horizon,
                noise_scale,
                intervention_scale,
            )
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
            predicted_effect = abs(float(direct_metrics["pred_effect"]))
            forecast_error = float(direct_metrics["forecast_error"])
            repr_shift = float(np.linalg.norm(feature))
            scores = {
                "random": 0.0,
                "forecast_error": forecast_error,
                "effect_claim": predicted_effect,
                "acst": predicted_effect / (forecast_error + 0.05),
                "acst_shift": predicted_effect / (forecast_error + 0.05) + 0.01 * repr_shift,
            }
            cached.append(
                CachedExample(
                    instance=instance,
                    feature=feature,
                    true_delta=true_delta.astype(np.float32),
                    forecast_obs=forecast_obs,
                    forecast_do_direct=forecast_do,
                    direct_metrics=direct_metrics,
                    scores=scores,
                )
            )
    return cached


def fit_gated_probe(
    x: np.ndarray,
    y: np.ndarray,
    ridge: float,
    effect_threshold: float,
    gate_threshold: float,
    gate_mode: str,
) -> GatedRidgeProbe:
    probe = GatedRidgeProbe(
        ridge=ridge,
        effect_threshold=effect_threshold,
        gate_threshold=gate_threshold,
        gate_mode=gate_mode,
    )
    return probe.fit(x, y)


def row_from_metrics(
    example: CachedExample,
    metrics: Dict[str, float],
    test_intervention_scale: float,
    strategy: str,
    budget: int,
    repeat: int,
    model: str,
) -> Dict[str, object]:
    instance = example.instance
    return {
        "test_intervention_scale": float(test_intervention_scale),
        "strategy": strategy,
        "budget": budget,
        "repeat": repeat,
        "model": model,
        "trap": instance.trap,
        "seed": instance.seed,
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_probe_on_cache(
    probe: GatedRidgeProbe,
    test_cache: Sequence[CachedExample],
    test_intervention_scale: float,
    strategy: str,
    budget: int,
    repeat: int,
    model: str,
) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for example in test_cache:
        pred_delta = probe.predict(example.feature[None, :])[0]
        forecast_do = example.forecast_obs.copy()
        outcome = example.instance.intervention.outcome
        forecast_do[:, outcome] = example.forecast_obs[:, outcome] + pred_delta
        metrics = evaluate_predictions(example.instance, example.forecast_obs, forecast_do)
        rows.append(
            row_from_metrics(
                example,
                metrics,
                test_intervention_scale,
                strategy,
                budget,
                repeat,
                model,
            )
        )
    return rows


def direct_rows(
    test_cache: Sequence[CachedExample],
    test_intervention_scale: float,
) -> List[Dict[str, object]]:
    return [
        row_from_metrics(
            example,
            example.direct_metrics,
            test_intervention_scale,
            "direct",
            0,
            0,
            "pooled_transformer_direct",
        )
        for example in test_cache
    ]


def exposure_rows(
    pool: Sequence[CachedExample],
    selected: Sequence[int],
    test_intervention_scale: float,
    strategy: str,
    budget: int,
    repeat: int,
) -> List[Dict[str, object]]:
    return [
        row_from_metrics(
            pool[int(idx)],
            pool[int(idx)].direct_metrics,
            test_intervention_scale,
            strategy,
            budget,
            repeat,
            "selected_target_label",
        )
        for idx in selected
    ]


def aggregate(rows: Sequence[Dict[str, object]], keys: Sequence[str]) -> List[Dict[str, object]]:
    groups: Dict[Tuple[object, ...], List[Dict[str, object]]] = {}
    for row in rows:
        groups.setdefault(tuple(row[key] for key in keys), []).append(row)

    out = []
    for group_key, items in sorted(groups.items()):
        record = {key: value for key, value in zip(keys, group_key)}
        record["n"] = len(items)
        for key in NUMERIC_KEYS:
            record[f"{key}_mean"] = float(mean(float(item[key]) for item in items))
        out.append(record)
    return out


def write_csv(rows: Sequence[Dict[str, object]], path: Path, fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def make_curve_plot(curve: Sequence[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    scales = sorted({float(row["test_intervention_scale"]) for row in curve})
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8), sharex=False)
    for scale in scales:
        scale_rows = [
            row
            for row in curve
            if float(row["test_intervention_scale"]) == scale
            and str(row["model"]) == "pooled_transformer_gated_amp_adapt"
        ]
        for strategy in sorted({str(row["strategy"]) for row in scale_rows}):
            items = sorted(
                [row for row in scale_rows if str(row["strategy"]) == strategy],
                key=lambda x: int(x["budget"]),
            )
            budgets = [int(row["budget"]) for row in items]
            false_rates = [float(row["false_intervention_claim_mean"]) for row in items]
            do_errors = [float(row["intervention_error_mean"]) for row in items]
            label = f"{strategy} / scale {scale:g}"
            axes[0].plot(budgets, false_rates, marker="o", linewidth=2, label=label)
            axes[1].plot(budgets, do_errors, marker="o", linewidth=2, label=label)
    axes[0].set_xlabel("Target-amplitude intervention labels")
    axes[0].set_ylabel("False intervention claim rate")
    axes[1].set_xlabel("Target-amplitude intervention labels")
    axes[1].set_ylabel("Counterfactual trajectory error")
    for ax in axes:
        ax.grid(alpha=0.18)
    axes[0].set_title("Calibration recovery")
    axes[1].set_title("Trajectory recovery")
    axes[0].legend(frameon=False, fontsize=7, ncol=1)
    fig.suptitle("Intervention-label efficiency under amplitude shift", y=0.98)
    fig.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    curve = payload["curve"]
    lines = [
        "# Amplitude Label Efficiency Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{len(payload['rows'])}`",
        f"Exposure rows: `{len(payload['exposure_rows'])}`",
        "",
        "## Curve",
        "",
        "| Scale | Strategy | Budget | Model | N | InterventionError | EffectError | FalseClaimRate |",
        "|---:|---|---:|---|---:|---:|---:|---:|",
    ]
    for row in sorted(
        curve,
        key=lambda x: (
            float(x["test_intervention_scale"]),
            str(x["strategy"]),
            int(x["budget"]),
            str(x["model"]),
        ),
    ):
        lines.append(
            "| {test_intervention_scale:g} | {strategy} | {budget} | {model} | {n} | "
            "{intervention_error_mean:.4f} | {effect_error_mean:.4f} | "
            "{false_intervention_claim_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="amplitude_label_efficiency_local")
    parser.add_argument("--train-seeds", default="0:160")
    parser.add_argument("--base-probe-seeds", default="0:160")
    parser.add_argument("--target-pool-seeds", default="0:160")
    parser.add_argument("--test-seeds", default="160:220")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--base-intervention-scale", type=float, default=1.0)
    parser.add_argument("--target-intervention-scales", default="1.5,2.0")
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
    parser.add_argument("--probe-ridge", type=float, default=10.0)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--gate-mode", choices=["soft", "hard"], default="soft")
    parser.add_argument("--budgets", default="5,10,20,40,80,160,320")
    parser.add_argument("--strategies", default="random,acst,acst_diverse,acst_contrast")
    parser.add_argument("--random-repeats", type=int, default=3)
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = parse_traps(args.traps)
    train_seeds = parse_seeds(args.train_seeds)
    base_probe_seeds = parse_seeds(args.base_probe_seeds)
    target_pool_seeds = parse_seeds(args.target_pool_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    target_scales = parse_floats(args.target_intervention_scales)
    budgets = parse_budgets(args.budgets)
    strategies = [x.strip() for x in args.strategies.split(",") if x.strip()]
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
        args.base_intervention_scale,
    )
    model, train_losses = train_pooled_transformer(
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

    base_cache = cache_examples(
        model,
        traps,
        base_probe_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.base_intervention_scale,
        traps,
        args.include_trap_features,
    )
    base_x = np.asarray([example.feature for example in base_cache], dtype=np.float32)
    base_y = np.asarray([example.true_delta for example in base_cache], dtype=np.float32)
    base_probe = fit_gated_probe(
        base_x,
        base_y,
        ridge=args.probe_ridge,
        effect_threshold=args.effect_threshold,
        gate_threshold=args.gate_threshold,
        gate_mode=args.gate_mode,
    )

    rows: List[Dict[str, object]] = []
    exposure: List[Dict[str, object]] = []
    for scale in target_scales:
        pool_cache = cache_examples(
            model,
            traps,
            target_pool_seeds,
            args.train_length,
            args.horizon,
            args.noise_scale,
            scale,
            traps,
            args.include_trap_features,
        )
        test_cache = cache_examples(
            model,
            traps,
            test_seeds,
            args.train_length,
            args.horizon,
            args.noise_scale,
            scale,
            traps,
            args.include_trap_features,
        )
        pool_x = np.asarray([example.feature for example in pool_cache], dtype=np.float32)
        pool_y = np.asarray([example.true_delta for example in pool_cache], dtype=np.float32)
        rows.extend(direct_rows(test_cache, scale))
        rows.extend(
            evaluate_probe_on_cache(
                base_probe,
                test_cache,
                scale,
                "base_scale1",
                0,
                0,
                "pooled_transformer_gated_base_scale1",
            )
        )
        for strategy in strategies:
            repeats = args.random_repeats if strategy == "random" else 1
            for repeat in range(repeats):
                rng = np.random.default_rng(args.seed + 1009 * repeat + int(scale * 1000))
                for budget in budgets:
                    selected = select_indices(pool_cache, strategy, budget, rng)
                    exposure.extend(exposure_rows(pool_cache, selected, scale, strategy, budget, repeat))
                    adapt_x = np.concatenate([base_x, pool_x[selected]], axis=0)
                    adapt_y = np.concatenate([base_y, pool_y[selected]], axis=0)
                    adapted_probe = fit_gated_probe(
                        adapt_x,
                        adapt_y,
                        ridge=args.probe_ridge,
                        effect_threshold=args.effect_threshold,
                        gate_threshold=args.gate_threshold,
                        gate_mode=args.gate_mode,
                    )
                    rows.extend(
                        evaluate_probe_on_cache(
                            adapted_probe,
                            test_cache,
                            scale,
                            strategy,
                            budget,
                            repeat,
                            "pooled_transformer_gated_amp_adapt",
                        )
                    )

    curve = aggregate(rows, ["test_intervention_scale", "strategy", "budget", "model"])
    curve_by_trap = aggregate(rows, ["test_intervention_scale", "strategy", "budget", "model", "trap"])
    exposure_curve = aggregate(exposure, ["test_intervention_scale", "strategy", "budget"])
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "base_probe_seeds": base_probe_seeds,
            "target_pool_seeds": target_pool_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "target_intervention_scales": target_scales,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "base_intervention_scale": args.base_intervention_scale,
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
            "effect_threshold": args.effect_threshold,
            "gate_threshold": args.gate_threshold,
            "gate_mode": args.gate_mode,
            "budgets": budgets,
            "strategies": strategies,
            "random_repeats": args.random_repeats,
            "include_trap_features": args.include_trap_features,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "losses": train_losses,
            "base_probe_examples": int(len(base_cache)),
            "probe_feature_dim": int(base_x.shape[1]),
        },
        "rows": rows,
        "exposure_rows": exposure,
        "curve": curve,
        "curve_by_trap": curve_by_trap,
        "exposure_curve": exposure_curve,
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
    fig_path = asset_dir / f"figure_{args.run_id}_curve.png"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    curve_fields = [
        "test_intervention_scale",
        "strategy",
        "budget",
        "model",
        "n",
        "forecast_error_mean",
        "intervention_error_mean",
        "effect_error_mean",
        "false_intervention_claim_mean",
        "forecast_intervention_gap_raw_mean",
        "gap_ratio_mean",
    ]
    write_csv(curve, curve_path, curve_fields)
    write_csv(
        curve_by_trap,
        trap_path,
        curve_fields[:4] + ["trap"] + curve_fields[4:],
    )
    write_csv(
        exposure_curve,
        exposure_path,
        [
            "test_intervention_scale",
            "strategy",
            "budget",
            "n",
            "forecast_error_mean",
            "intervention_error_mean",
            "effect_error_mean",
            "false_intervention_claim_mean",
            "forecast_intervention_gap_raw_mean",
            "gap_ratio_mean",
        ],
    )
    make_curve_plot(curve, fig_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {curve_path}")
    print(f"Wrote {trap_path}")
    print(f"Wrote {exposure_path}")
    print(f"Wrote {fig_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")


if __name__ == "__main__":
    main()
