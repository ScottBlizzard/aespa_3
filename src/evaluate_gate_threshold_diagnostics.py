from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence

import numpy as np

from evaluate_acst_budget import GatedRidgeProbe
from evaluate_fig1 import parse_seeds
from evaluate_pooled_transformer import (
    build_observational_training_set,
    build_probe_set,
    direct_rollout_feature,
    evaluate_direct,
    evaluate_probe,
    parse_traps,
    train_pooled_transformer,
)
from evaluate_representation_probe import RidgeProbe, resolve_device
from fi_bench import TRAP_NAMES, generate_instance
from metrics import false_intervention_claim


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
        if "false_at_threshold" in items[0]:
            out["false_at_threshold_mean"] = float(mean(float(item["false_at_threshold"]) for item in items))
        if "gate_prob" in items[0]:
            out["gate_prob_mean"] = float(mean(float(item["gate_prob"]) for item in items))
        returnable = out
        out_rows.append(returnable)
    return out_rows


def safe_div(numerator: float, denominator: float) -> float:
    return float(numerator / denominator) if denominator else 0.0


def gate_metric_rows(gate_rows: Sequence[Dict[str, object]], thresholds: Sequence[float]) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    labels = np.asarray([int(row["true_nonzero"]) for row in gate_rows], dtype=int)
    probs = np.asarray([float(row["gate_prob"]) for row in gate_rows], dtype=float)
    abs_true = np.asarray([float(row["abs_true_effect"]) for row in gate_rows], dtype=float)

    for threshold in thresholds:
        pred = (probs >= threshold).astype(int)
        tp = int(np.sum((pred == 1) & (labels == 1)))
        fp = int(np.sum((pred == 1) & (labels == 0)))
        tn = int(np.sum((pred == 0) & (labels == 0)))
        fn = int(np.sum((pred == 0) & (labels == 1)))
        precision = safe_div(tp, tp + fp)
        recall = safe_div(tp, tp + fn)
        f1 = safe_div(2.0 * precision * recall, precision + recall)
        accepted = pred == 1
        rejected = pred == 0
        rows.append(
            {
                "gate_threshold": float(threshold),
                "n": int(len(gate_rows)),
                "tp": tp,
                "fp": fp,
                "tn": tn,
                "fn": fn,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "accepted_share": float(np.mean(accepted)) if len(pred) else 0.0,
                "accepted_abs_true_effect_mean": float(np.mean(abs_true[accepted])) if np.any(accepted) else 0.0,
                "rejected_abs_true_effect_mean": float(np.mean(abs_true[rejected])) if np.any(rejected) else 0.0,
            }
        )
    return rows


def gate_auc_metrics(gate_rows: Sequence[Dict[str, object]]) -> Dict[str, object]:
    labels = np.asarray([int(row["true_nonzero"]) for row in gate_rows], dtype=int)
    probs = np.asarray([float(row["gate_prob"]) for row in gate_rows], dtype=float)
    out: Dict[str, object] = {
        "n": int(len(gate_rows)),
        "positive_rate": float(np.mean(labels)) if len(labels) else 0.0,
    }
    if len(np.unique(labels)) < 2:
        out["roc_auc"] = None
        out["average_precision"] = None
        return out
    try:
        from sklearn.metrics import average_precision_score, roc_auc_score
    except Exception:
        out["roc_auc"] = None
        out["average_precision"] = None
        out["sklearn_available"] = False
        return out
    out["sklearn_available"] = True
    out["roc_auc"] = float(roc_auc_score(labels, probs))
    out["average_precision"] = float(average_precision_score(labels, probs))
    return out


def threshold_rows(model_rows: Sequence[Dict[str, object]], thresholds: Sequence[float]) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for row in model_rows:
        for threshold in thresholds:
            out = dict(row)
            out["false_threshold"] = float(threshold)
            out["false_at_threshold"] = float(
                false_intervention_claim(
                    float(row["true_effect"]),
                    float(row["pred_effect"]),
                    threshold=float(threshold),
                )
            )
            rows.append(out)
    return rows


def effect_distribution_rows(gate_rows: Sequence[Dict[str, object]], threshold: float) -> List[Dict[str, object]]:
    groups: Dict[str, List[Dict[str, object]]] = {"accepted": [], "rejected": []}
    for row in gate_rows:
        groups["accepted" if float(row["gate_prob"]) >= threshold else "rejected"].append(row)

    out: List[Dict[str, object]] = []
    for group, items in groups.items():
        if not items:
            out.append(
                {
                    "gate_decision": group,
                    "n": 0,
                    "abs_true_effect_mean": 0.0,
                    "abs_pred_effect_direct_mean": 0.0,
                    "gate_prob_mean": 0.0,
                    "true_nonzero_share": 0.0,
                }
            )
            continue
        out.append(
            {
                "gate_decision": group,
                "n": len(items),
                "abs_true_effect_mean": float(mean(float(item["abs_true_effect"]) for item in items)),
                "abs_pred_effect_direct_mean": float(
                    mean(float(item["abs_pred_effect_direct"]) for item in items)
                ),
                "gate_prob_mean": float(mean(float(item["gate_prob"]) for item in items)),
                "true_nonzero_share": float(mean(float(item["true_nonzero"]) for item in items)),
            }
        )
    return out


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        f"# Gate and Threshold Diagnostic: {payload['run_id']}",
        "",
        "## Configuration",
        "",
        f"- false thresholds: {payload['config']['false_thresholds']}",
        f"- gate thresholds: {payload['config']['gate_thresholds']}",
        f"- train/probe/test seeds: {payload['config']['train_seeds']} / {payload['config']['probe_seeds']} / {payload['config']['test_seeds']}",
        f"- final next-step MSE: {payload['training']['final_next_step_mse']:.6f}",
        f"- probe examples: {payload['training']['probe_examples']}",
        "",
        "## Gate Probability Metrics",
        "",
    ]
    gate_metrics = payload["gate_metrics"]
    lines.append(
        "- ROC-AUC: `{}`; average precision: `{}`; positive rate: `{:.3f}`.".format(
            "NA" if gate_metrics.get("roc_auc") is None else f"{gate_metrics['roc_auc']:.3f}",
            "NA"
            if gate_metrics.get("average_precision") is None
            else f"{gate_metrics['average_precision']:.3f}",
            float(gate_metrics["positive_rate"]),
        )
    )
    lines.extend(
        [
            "",
            "## False-Claim Threshold Sensitivity",
            "",
            "| Threshold | Model | N | False rate | Do error | Effect error |",
            "|---:|---|---:|---:|---:|---:|",
        ]
    )
    for row in payload["false_threshold_summary"]:
        lines.append(
            "| {false_threshold:.2f} | {model} | {n} | {false_at_threshold_mean:.3f} | "
            "{intervention_error_mean:.3f} | {effect_error_mean:.3f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Gate Threshold Sweep",
            "",
            "| Gate threshold | TP | FP | TN | FN | Precision | Recall | F1 | Accepted |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in payload["gate_threshold_summary"]:
        lines.append(
            "| {gate_threshold:.2f} | {tp} | {fp} | {tn} | {fn} | {precision:.3f} | "
            "{recall:.3f} | {f1:.3f} | {accepted_share:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_gate_plot(gate_rows: Sequence[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    probs = np.asarray([float(row["gate_prob"]) for row in gate_rows], dtype=float)
    labels = np.asarray([int(row["true_nonzero"]) for row in gate_rows], dtype=int)
    fig, ax = plt.subplots(figsize=(5.8, 3.4))
    ax.hist(probs[labels == 0], bins=18, alpha=0.75, label="true zero effect", color="#777777")
    ax.hist(probs[labels == 1], bins=18, alpha=0.75, label="true nonzero effect", color="#2F7F73")
    ax.set_xlabel("Gate probability")
    ax.set_ylabel("Examples")
    ax.set_title("Gate separates zero and nonzero effects")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.18)
    ax.legend(frameon=False)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(out_path, dpi=240)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="gate_threshold_diagnostics_local")
    parser.add_argument("--train-seeds", default="0:120")
    parser.add_argument("--probe-seeds", default="0:120")
    parser.add_argument("--test-seeds", default="120:180")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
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
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=768)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=1e-2)
    parser.add_argument("--gated-ridge", type=float, default=10.0)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--false-thresholds", default="0.10,0.15,0.20,0.30,0.50")
    parser.add_argument("--gate-thresholds", default="0.25,0.50,0.75")
    parser.add_argument("--include-trap-features", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    traps = parse_traps(args.traps)
    train_seeds = parse_seeds(args.train_seeds)
    probe_seeds = parse_seeds(args.probe_seeds)
    test_seeds = parse_seeds(args.test_seeds)
    false_thresholds = parse_floats(args.false_thresholds)
    gate_thresholds = parse_floats(args.gate_thresholds)
    device = resolve_device(args.device)

    x_train, y_train = build_observational_training_set(
        traps,
        train_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.lag,
        args.train_intervention_scale,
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
        traps,
        probe_seeds,
        args.train_length,
        args.horizon,
        args.noise_scale,
        args.probe_intervention_scale,
        args.include_trap_features,
    )
    ridge_probe = RidgeProbe(ridge=args.probe_ridge).fit(probe_x, probe_y)
    gated_probe = GatedRidgeProbe(
        ridge=args.gated_ridge,
        effect_threshold=args.effect_threshold,
        gate_threshold=args.gate_threshold,
        gate_mode="soft",
    ).fit(probe_x, probe_y)

    model_rows: List[Dict[str, object]] = []
    gate_rows: List[Dict[str, object]] = []
    for trap in traps:
        for seed in test_seeds:
            instance = generate_instance(
                trap,
                seed,
                args.train_length,
                args.horizon,
                args.noise_scale,
                args.test_intervention_scale,
            )
            direct = evaluate_direct(instance, model)
            ridge = evaluate_probe(
                instance,
                model,
                ridge_probe,
                "pooled_transformer_probe_ridge",
                traps,
                args.include_trap_features,
            )
            gated = evaluate_probe(
                instance,
                model,
                gated_probe,
                "pooled_transformer_probe_gated",
                traps,
                args.include_trap_features,
            )
            model_rows.extend([direct, ridge, gated])

            feature, _forecast_obs, _forecast_do = direct_rollout_feature(
                model,
                instance,
                args.horizon,
                traps,
                args.include_trap_features,
            )
            gate_prob = float(gated_probe.predict_gate_proba(feature[None, :])[0])
            gate_rows.append(
                {
                    "trap": trap,
                    "seed": seed,
                    "target": instance.intervention.target,
                    "outcome": instance.intervention.outcome,
                    "true_effect": float(direct["true_effect"]),
                    "abs_true_effect": abs(float(direct["true_effect"])),
                    "pred_effect_direct": float(direct["pred_effect"]),
                    "abs_pred_effect_direct": abs(float(direct["pred_effect"])),
                    "pred_effect_gated": float(gated["pred_effect"]),
                    "abs_pred_effect_gated": abs(float(gated["pred_effect"])),
                    "true_nonzero": float(abs(float(direct["true_effect"])) >= args.effect_threshold),
                    "gate_prob": gate_prob,
                    "gate_accept_default": float(gate_prob >= args.gate_threshold),
                }
            )

    false_rows = threshold_rows(model_rows, false_thresholds)
    false_threshold_summary = aggregate(false_rows, ["false_threshold", "model"])
    false_threshold_by_trap = aggregate(false_rows, ["false_threshold", "trap", "model"])
    gate_threshold_summary = gate_metric_rows(gate_rows, gate_thresholds)
    gate_by_trap = aggregate(gate_rows, ["trap"])
    effect_distribution = effect_distribution_rows(gate_rows, args.gate_threshold)
    gate_metrics = gate_auc_metrics(gate_rows)

    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "train_seeds": train_seeds,
            "probe_seeds": probe_seeds,
            "test_seeds": test_seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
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
            "false_thresholds": false_thresholds,
            "gate_thresholds": gate_thresholds,
            "include_trap_features": args.include_trap_features,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "losses": train_losses,
            "probe_examples": int(len(probe_x)),
            "probe_feature_dim": int(probe_x.shape[1]),
        },
        "model_rows": model_rows,
        "gate_rows": gate_rows,
        "false_threshold_summary": false_threshold_summary,
        "false_threshold_by_trap": false_threshold_by_trap,
        "gate_threshold_summary": gate_threshold_summary,
        "gate_by_trap": gate_by_trap,
        "effect_distribution": effect_distribution,
        "gate_metrics": gate_metrics,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)

    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(false_threshold_summary, asset_dir / f"table_{args.run_id}_false_threshold.csv")
    write_csv(false_threshold_by_trap, asset_dir / f"table_{args.run_id}_false_threshold_by_trap.csv")
    write_csv(gate_threshold_summary, asset_dir / f"table_{args.run_id}_gate_threshold.csv")
    write_csv(gate_by_trap, asset_dir / f"table_{args.run_id}_gate_by_trap.csv")
    write_csv(effect_distribution, asset_dir / f"table_{args.run_id}_effect_distribution.csv")
    write_csv(gate_rows, asset_dir / f"table_{args.run_id}_gate_examples.csv")
    make_gate_plot(gate_rows, asset_dir / f"figure_{args.run_id}_gate_probabilities.png")

    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")
    print(f"Gate ROC-AUC: {payload['gate_metrics'].get('roc_auc')}")


if __name__ == "__main__":
    main()
