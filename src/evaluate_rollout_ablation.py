from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence

import numpy as np

from evaluate_fig1 import parse_seeds
from evaluate_pooled_transformer import (
    build_observational_training_set,
    parse_traps,
    train_pooled_transformer,
)
from evaluate_representation_probe import last_window, resolve_device
from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from metrics import evaluate_predictions


NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
    "true_effect",
    "pred_effect",
]


def parse_floats(spec: str) -> List[float]:
    return [float(x.strip()) for x in spec.split(",") if x.strip()]


def edited_context(instance: TrapInstance, edit_alpha: float) -> np.ndarray:
    ctx = instance.context.copy()
    observed_value = float(ctx[-1, instance.intervention.target])
    target_value = float(instance.intervention.value)
    ctx[-1, instance.intervention.target] = observed_value + edit_alpha * (target_value - observed_value)
    return ctx


def forecast_with_persistent_target(model, context: np.ndarray, horizon: int, target: int, value: float) -> np.ndarray:
    model.model.eval()
    torch = model.torch
    history = np.asarray(context, dtype=np.float32).copy()
    preds = []
    with torch.no_grad():
        for _ in range(horizon):
            window = last_window(history, model.lag).astype(np.float32)
            x = torch.as_tensor(window[None, :, :], device=model.device)
            pred = model.model(x).detach().cpu().numpy()[0]
            pred[target] = value
            preds.append(pred.copy())
            history = np.vstack([history, pred])
    return np.asarray(preds)


def evaluate_variant(instance: TrapInstance, model, variant: str, edit_alpha: float) -> Dict[str, object]:
    forecast_obs = model.forecast(instance.context, instance.horizon)
    if variant == "no_edit":
        forecast_do = model.forecast(instance.context, instance.horizon)
    elif variant == "final_edit":
        forecast_do = model.forecast(edited_context(instance, edit_alpha), instance.horizon)
    elif variant == "persistent_edit":
        forecast_do = forecast_with_persistent_target(
            model,
            edited_context(instance, edit_alpha),
            instance.horizon,
            instance.intervention.target,
            float(instance.intervention.value),
        )
    else:
        raise ValueError(f"Unknown variant: {variant}")
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": f"pooled_transformer_{variant}",
        "rollout_variant": variant,
        "edit_alpha": float(edit_alpha),
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def aggregate(rows: Sequence[Dict[str, object]], keys: Sequence[str]) -> List[Dict[str, object]]:
    grouped: Dict[tuple, List[Dict[str, object]]] = {}
    for row in rows:
        grouped.setdefault(tuple(row[key] for key in keys), []).append(row)
    out_rows: List[Dict[str, object]] = []
    for key, items in sorted(grouped.items()):
        out = {name: value for name, value in zip(keys, key)}
        out["n"] = len(items)
        for metric in NUMERIC_KEYS:
            out[f"{metric}_mean"] = float(mean(float(item[metric]) for item in items))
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
        f"# Edited-Context Rollout Ablation: {payload['run_id']}",
        "",
        "## Configuration",
        "",
        f"- edit alphas: {payload['config']['edit_alphas']}",
        f"- variants: {payload['config']['variants']}",
        f"- train/test seeds: {payload['config']['train_seeds']} / {payload['config']['test_seeds']}",
        f"- final next-step MSE: {payload['training']['final_next_step_mse']:.6f}",
        "",
        "## Summary",
        "",
        "| Variant | Alpha | N | Forecast | Do | Effect | False |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["summary"]:
        lines.append(
            "| {rollout_variant} | {edit_alpha:.2f} | {n} | {forecast_error_mean:.3f} | "
            "{intervention_error_mean:.3f} | {effect_error_mean:.3f} | "
            "{false_intervention_claim_mean:.3f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Interpretation Stub",
            "",
            "Use this ablation to test whether the forecast-intervention gap is specific to one edited-context interface.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="rollout_ablation_local")
    parser.add_argument("--train-seeds", default="0:120")
    parser.add_argument("--test-seeds", default="120:180")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--intervention-scale", type=float, default=1.0)
    parser.add_argument("--edit-alphas", default="0,0.25,0.5,0.75,1.0")
    parser.add_argument("--variants", default="no_edit,final_edit,persistent_edit")
    parser.add_argument("--lag", type=int, default=24)
    parser.add_argument("--d-model", type=int, default=128)
    parser.add_argument("--nhead", type=int, default=4)
    parser.add_argument("--layers", type=int, default=4)
    parser.add_argument("--ff-mult", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=768)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = parse_traps(args.traps)
    train_seeds = parse_seeds(args.train_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    edit_alphas = parse_floats(args.edit_alphas)
    variants = [x.strip() for x in args.variants.split(",") if x.strip()]
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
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

    rows: List[Dict[str, object]] = []
    for trap in traps:
        for seed in test_seeds:
            instance = generate_instance(
                trap,
                seed,
                args.train_length,
                args.horizon,
                args.noise_scale,
                args.intervention_scale,
            )
            for variant in variants:
                alphas = [0.0] if variant == "no_edit" else edit_alphas
                for alpha in alphas:
                    rows.append(evaluate_variant(instance, model, variant, alpha))

    summary = aggregate(rows, ["rollout_variant", "edit_alpha"])
    summary_by_trap = aggregate(rows, ["rollout_variant", "edit_alpha", "trap"])
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "intervention_scale": args.intervention_scale,
            "edit_alphas": edit_alphas,
            "variants": variants,
            "lag": args.lag,
            "d_model": args.d_model,
            "nhead": args.nhead,
            "layers": args.layers,
            "ff_mult": args.ff_mult,
            "dropout": args.dropout,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
        },
        "rows": rows,
        "summary": summary,
        "summary_by_trap": summary_by_trap,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(summary, asset_dir / f"table_{args.run_id}_summary.csv")
    write_csv(summary_by_trap, asset_dir / f"table_{args.run_id}_summary_by_trap.csv")
    write_csv(rows, asset_dir / f"table_{args.run_id}_rows.csv")
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")


if __name__ == "__main__":
    main()
