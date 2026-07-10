from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np

from evaluate_acst_budget import GatedRidgeProbe
from evaluate_fig1 import parse_seeds
from evaluate_pooled_transformer import (
    direct_rollout_feature,
    parse_traps,
    train_pooled_transformer,
)
from evaluate_representation_probe import RidgeProbe, make_lagged_windows, resolve_device
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from forecasters import OracleSCMForecaster, RidgeVARForecaster
from metrics import evaluate_predictions


NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
]


def parse_ints(spec: str) -> List[int]:
    return [int(x) for x in spec.split(",") if x.strip()]


def _standardize_pair(obs_extra: np.ndarray, do_extra: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    mean = obs_extra.mean(axis=0, keepdims=True)
    std = obs_extra.std(axis=0, keepdims=True) + 1e-8
    return (obs_extra - mean) / std, (do_extra - mean) / std


def augment_instance(instance: TrapInstance, target_dim: int) -> TrapInstance:
    base_dim = instance.observed.shape[1]
    if target_dim < base_dim:
        raise ValueError(f"target_dim={target_dim} is smaller than base_dim={base_dim}.")
    if target_dim == base_dim:
        return instance

    n = len(instance.observed)
    rng = np.random.default_rng(instance.seed + 700_000 + 97 * target_dim)
    obs_extras = []
    do_extras = []
    names = []
    target = instance.intervention.target
    outcome = instance.intervention.outcome
    t = np.arange(n)

    for extra_idx in range(target_dim - base_dim):
        noise = rng.normal(0, 0.08, n)
        if extra_idx % 4 == 0:
            obs = np.zeros(n)
            do = np.zeros(n)
            eps = rng.normal(0, 0.10, n)
            for i in range(1, n):
                obs[i] = 0.82 * obs[i - 1] + eps[i]
                do[i] = obs[i]
            name = f"D_ar_noise_{extra_idx}"
        elif extra_idx % 4 == 1:
            obs = 0.70 * instance.observed[:, outcome] + 0.20 * np.roll(instance.observed[:, target], 1) + noise
            do = 0.70 * instance.do_series[:, outcome] + 0.20 * np.roll(instance.do_series[:, target], 1) + noise
            obs[0] = obs[1]
            do[0] = do[1]
            name = f"D_outcome_proxy_{extra_idx}"
        elif extra_idx % 4 == 2:
            obs = (
                0.45 * instance.observed[:, target]
                - 0.35 * instance.observed[:, outcome]
                + 0.15 * np.roll(instance.observed[:, outcome], 2)
                + noise
            )
            do = (
                0.45 * instance.do_series[:, target]
                - 0.35 * instance.do_series[:, outcome]
                + 0.15 * np.roll(instance.do_series[:, outcome], 2)
                + noise
            )
            obs[:2] = obs[2]
            do[:2] = do[2]
            name = f"D_mixed_proxy_{extra_idx}"
        else:
            season = np.sin(t * 2 * np.pi / (11 + extra_idx)) + 0.3 * np.cos(t * 2 * np.pi / (17 + extra_idx))
            obs = season + noise
            do = season + noise
            name = f"D_seasonal_{extra_idx}"
        obs_extras.append(obs)
        do_extras.append(do)
        names.append(name)

    obs_extra = np.column_stack(obs_extras)
    do_extra = np.column_stack(do_extras)
    obs_extra, do_extra = _standardize_pair(obs_extra, do_extra)
    metadata = dict(instance.metadata)
    metadata["augmented_dim"] = float(target_dim)
    metadata["base_dim"] = float(base_dim)
    return TrapInstance(
        trap=instance.trap,
        seed=instance.seed,
        observed=np.column_stack([instance.observed, obs_extra]),
        do_series=np.column_stack([instance.do_series, do_extra]),
        intervention=instance.intervention,
        horizon=instance.horizon,
        variable_names=list(instance.variable_names) + names,
        metadata=metadata,
    )


def generate_augmented_instance(
    trap: str,
    seed: int,
    train_length: int,
    horizon: int,
    noise_scale: float,
    target_dim: int,
    intervention_scale: float,
) -> TrapInstance:
    instance = generate_instance(trap, seed, train_length, horizon, noise_scale, intervention_scale)
    return augment_instance(instance, target_dim)


def build_training_set(
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    lag: int,
    target_dim: int,
    intervention_scale: float,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for trap in traps:
        for seed in seeds:
            instance = generate_augmented_instance(
                trap,
                seed,
                train_length,
                horizon,
                noise_scale,
                target_dim,
                intervention_scale,
            )
            x, y = make_lagged_windows(instance.context, lag)
            xs.append(x)
            ys.append(y)
    return np.concatenate(xs, axis=0), np.concatenate(ys, axis=0)


def build_probe_set(
    model,
    traps: Sequence[str],
    seeds: Sequence[int],
    train_length: int,
    horizon: int,
    noise_scale: float,
    target_dim: int,
    intervention_scale: float,
    include_trap_features: bool,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for trap in traps:
        for seed in seeds:
            instance = generate_augmented_instance(
                trap,
                seed,
                train_length,
                horizon,
                noise_scale,
                target_dim,
                intervention_scale,
            )
            feature, _forecast_obs, _forecast_do = direct_rollout_feature(
                model,
                instance,
                horizon,
                traps,
                include_trap_features,
            )
            outcome = instance.intervention.outcome
            true_delta = instance.do_future[:, outcome] - instance.observed_future[:, outcome]
            xs.append(feature)
            ys.append(true_delta.astype(np.float32))
    return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32)


def evaluate_direct(instance: TrapInstance, model, target_dim: int) -> Dict[str, object]:
    forecast_obs = model.forecast(instance.context, instance.horizon)
    forecast_do = model.forecast(instance.do_context, instance.horizon)
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "target_dim": target_dim,
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "pooled_transformer_direct",
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_gated(instance: TrapInstance, model, probe: GatedRidgeProbe, traps: Sequence[str], include_trap_features: bool, target_dim: int) -> Dict[str, object]:
    feature, forecast_obs, _forecast_do_direct = direct_rollout_feature(
        model,
        instance,
        instance.horizon,
        traps,
        include_trap_features,
    )
    pred_delta = probe.predict(feature[None, :])[0]
    forecast_do = forecast_obs.copy()
    outcome = instance.intervention.outcome
    forecast_do[:, outcome] = forecast_obs[:, outcome] + pred_delta
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "target_dim": target_dim,
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "pooled_transformer_probe_gated",
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_ridge(instance: TrapInstance, target_dim: int) -> Dict[str, object]:
    model = RidgeVARForecaster(lag=12, name="ridge_var_lag12")
    model.fit(instance.context)
    forecast_obs = model.forecast(instance.context, instance.horizon)
    forecast_do = model.forecast(instance.do_context, instance.horizon)
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "target_dim": target_dim,
        "trap": instance.trap,
        "seed": instance.seed,
        "model": model.name,
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def evaluate_oracle(instance: TrapInstance, target_dim: int) -> Dict[str, object]:
    model = OracleSCMForecaster(instance.observed_future, instance.do_future)
    metrics = evaluate_predictions(instance, model.forecast_observed(instance.horizon), model.forecast_do(instance.horizon))
    return {
        "target_dim": target_dim,
        "trap": instance.trap,
        "seed": instance.seed,
        "model": "oracle_scm",
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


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


def make_plot(curve: Sequence[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    models = ["pooled_transformer_direct", "pooled_transformer_probe_gated", "ridge_var_lag12"]
    dims = sorted({int(row["target_dim"]) for row in curve})
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6))
    for model in models:
        items = [row for row in curve if row["model"] == model]
        items = sorted(items, key=lambda x: int(x["target_dim"]))
        axes[0].plot(
            [int(row["target_dim"]) for row in items],
            [float(row["intervention_error_mean"]) for row in items],
            marker="o",
            linewidth=2,
            label=model,
        )
        axes[1].plot(
            [int(row["target_dim"]) for row in items],
            [float(row["false_intervention_claim_mean"]) for row in items],
            marker="o",
            linewidth=2,
            label=model,
        )
    axes[0].set_xlabel("Observed dimension")
    axes[0].set_ylabel("Counterfactual trajectory error")
    axes[1].set_xlabel("Observed dimension")
    axes[1].set_ylabel("False intervention claim rate")
    for ax in axes:
        ax.set_xticks(dims)
        ax.grid(alpha=0.18)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Dimension-augmented FI-Bench stress test", y=0.98)
    fig.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# Dimension-Augmented FI-Bench Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{len(payload['rows'])}`",
        "",
        "## By Dimension And Model",
        "",
        "| Dim | Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in payload["by_dim_model"]:
        lines.append(
            "| {target_dim} | {model} | {n} | {forecast_error_mean:.4f} | "
            "{intervention_error_mean:.4f} | {effect_error_mean:.4f} | "
            "{false_intervention_claim_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="dimension_augmented_local")
    parser.add_argument("--target-dims", default="8,12")
    parser.add_argument("--train-seeds", default="0:160")
    parser.add_argument("--probe-seeds", default="0:160")
    parser.add_argument("--test-seeds", default="160:220")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--intervention-scale", type=float, default=1.0)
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
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--include-ridge", action="store_true")
    parser.add_argument("--include-oracle", action="store_true")
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    target_dims = parse_ints(args.target_dims)
    traps = parse_traps(args.traps)
    train_seeds = parse_seeds(args.train_seeds)
    probe_seeds = parse_seeds(args.probe_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    device = resolve_device(args.device)

    rows: List[Dict[str, object]] = []
    training: Dict[str, object] = {}
    for target_dim in target_dims:
        x_train, y_train = build_training_set(
            traps,
            train_seeds,
            args.train_length,
            args.horizon,
            args.noise_scale,
            args.lag,
            target_dim,
            args.intervention_scale,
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
        probe_x, probe_y = build_probe_set(
            model,
            traps,
            probe_seeds,
            args.train_length,
            args.horizon,
            args.noise_scale,
            target_dim,
            args.intervention_scale,
            args.include_trap_features,
        )
        gated_probe = GatedRidgeProbe(
            ridge=args.probe_ridge,
            effect_threshold=args.effect_threshold,
            gate_threshold=args.gate_threshold,
            gate_mode="soft",
        ).fit(probe_x, probe_y)
        training[str(target_dim)] = {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "probe_examples": int(len(probe_x)),
            "probe_feature_dim": int(probe_x.shape[1]),
        }
        for trap in traps:
            for seed in test_seeds:
                instance = generate_augmented_instance(
                    trap,
                    seed,
                    args.train_length,
                    args.horizon,
                    args.noise_scale,
                    target_dim,
                    args.intervention_scale,
                )
                rows.append(evaluate_direct(instance, model, target_dim))
                rows.append(evaluate_gated(instance, model, gated_probe, traps, args.include_trap_features, target_dim))
                if args.include_ridge:
                    rows.append(evaluate_ridge(instance, target_dim))
                if args.include_oracle:
                    rows.append(evaluate_oracle(instance, target_dim))

    by_dim_model = aggregate(rows, ["target_dim", "model"])
    by_dim_trap_model = aggregate(rows, ["target_dim", "trap", "model"])
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "target_dims": target_dims,
            "train_seeds": train_seeds,
            "probe_seeds": probe_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "intervention_scale": args.intervention_scale,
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
            "gate_threshold": args.gate_threshold,
            "effect_threshold": args.effect_threshold,
            "include_ridge": args.include_ridge,
            "include_oracle": args.include_oracle,
            "include_trap_features": args.include_trap_features,
            "device": device,
            "seed": args.seed,
        },
        "training": training,
        "rows": rows,
        "by_dim_model": by_dim_model,
        "by_dim_trap_model": by_dim_trap_model,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    dim_path = asset_dir / f"table_{args.run_id}_by_dim_model.csv"
    trap_path = asset_dir / f"table_{args.run_id}_by_dim_trap_model.csv"
    fig_path = asset_dir / f"figure_{args.run_id}_by_dim.png"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    fields = ["target_dim", "model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS]
    write_csv(by_dim_model, dim_path, fields)
    write_csv(by_dim_trap_model, trap_path, ["target_dim", "trap", "model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS])
    make_plot(by_dim_model, fig_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {dim_path}")
    print(f"Wrote {trap_path}")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
