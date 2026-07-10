from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List

import numpy as np

from fi_bench import TRAP_NAMES, TrapInstance, generate_instance
from forecasters import OracleSCMForecaster, build_forecasters
from metrics import evaluate_predictions


def parse_seeds(spec: str) -> List[int]:
    if ":" in spec:
        start, stop = [int(x) for x in spec.split(":", 1)]
        return list(range(start, stop))
    return [int(x) for x in spec.split(",") if x.strip()]


def evaluate_model(instance: TrapInstance, model, include_oracle: bool = False) -> Dict[str, object]:
    if isinstance(model, OracleSCMForecaster):
        forecast_obs = model.forecast_observed(instance.horizon)
        forecast_do = model.forecast_do(instance.horizon)
    else:
        model.fit(instance.context)
        forecast_obs = model.forecast(instance.context, instance.horizon)
        forecast_do = model.forecast(instance.do_context, instance.horizon)

    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "trap": instance.trap,
        "seed": instance.seed,
        "model": getattr(model, "name", model.__class__.__name__),
        "target": instance.intervention.target,
        "outcome": instance.intervention.outcome,
        "intervention_value": float(instance.intervention.value),
        **metrics,
    }


def summarize(rows: List[Dict[str, object]]) -> Dict[str, object]:
    numeric_keys = [
        "forecast_error",
        "intervention_error",
        "effect_error",
        "false_intervention_claim",
        "forecast_intervention_gap_raw",
        "gap_ratio",
    ]
    grouped: Dict[tuple, List[Dict[str, object]]] = {}
    for row in rows:
        grouped.setdefault((row["trap"], row["model"]), []).append(row)

    by_trap_model = []
    for (trap, model), items in sorted(grouped.items()):
        out = {"trap": trap, "model": model, "n": len(items)}
        for key in numeric_keys:
            out[f"{key}_mean"] = float(mean(float(item[key]) for item in items))
        by_trap_model.append(out)

    model_grouped: Dict[str, List[Dict[str, object]]] = {}
    for row in rows:
        model_grouped.setdefault(str(row["model"]), []).append(row)
    by_model = []
    for model, items in sorted(model_grouped.items()):
        out = {"model": model, "n": len(items)}
        for key in numeric_keys:
            out[f"{key}_mean"] = float(mean(float(item[key]) for item in items))
        by_model.append(out)

    non_oracle = [r for r in rows if r["model"] != "oracle_scm"]
    high_gap = []
    high_effect_gap = []
    for trap in sorted({str(r["trap"]) for r in non_oracle}):
        items = [r for r in non_oracle if r["trap"] == trap]
        if len(items) < 3:
            continue
        forecast_values = np.asarray([float(x["forecast_error"]) for x in items])
        intervention_values = np.asarray([float(x["intervention_error"]) for x in items])
        effect_values = np.asarray([float(x["effect_error"]) for x in items])
        forecast_cut = np.quantile(forecast_values, 0.45)
        intervention_cut = np.quantile(intervention_values, 0.55)
        effect_cut = np.quantile(effect_values, 0.55)
        for item in items:
            if (
                float(item["forecast_error"]) <= forecast_cut
                and float(item["intervention_error"]) >= intervention_cut
                and float(item["gap_ratio"]) >= 2.0
            ):
                high_gap.append(item)
            if float(item["forecast_error"]) <= forecast_cut and float(item["effect_error"]) >= effect_cut:
                high_effect_gap.append(item)
    return {
        "n_rows": len(rows),
        "by_trap_model": by_trap_model,
        "by_model": by_model,
        "high_forecast_low_intervention_count": len(high_gap),
        "high_forecast_low_intervention_examples": high_gap[:20],
        "high_forecast_high_effect_error_count": len(high_effect_gap),
        "high_forecast_high_effect_error_examples": high_effect_gap[:20],
    }


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    summary = payload["summary"]
    lines = [
        "# Figure 1 Minimal Forecast-Intervention Gap Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{summary['n_rows']}`",
        f"High-F/low-I examples: `{summary['high_forecast_low_intervention_count']}`",
        f"High-F/high-effect-error examples: `{summary['high_forecast_high_effect_error_count']}`",
        "",
        "## By Model",
        "",
        "| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary["by_model"]:
        lines.append(
            "| {model} | {n} | {forecast_error_mean:.4f} | {intervention_error_mean:.4f} | "
            "{effect_error_mean:.4f} | {false_intervention_claim_mean:.3f} | "
            "{forecast_intervention_gap_raw_mean:.4f} |".format(**row)
        )
    lines.extend(["", "## By Trap And Model", ""])
    lines.extend(
        [
            "| Trap | Model | N | ForecastError | InterventionError | FalseClaimRate |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for row in summary["by_trap_model"]:
        lines.append(
            "| {trap} | {model} | {n} | {forecast_error_mean:.4f} | "
            "{intervention_error_mean:.4f} | {false_intervention_claim_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def make_scatter(rows: List[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    traps = sorted({str(r["trap"]) for r in rows})
    markers = ["o", "s", "^", "D", "P", "X"]
    colors = {
        "persistence": "#7f7f7f",
        "ridge_var_lag4": "#1f77b4",
        "ridge_var_lag12": "#ff7f0e",
        "mlp_lag12": "#2ca02c",
        "oracle_scm": "#000000",
    }
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.8))
    for ax, y_key, y_label in [
        (axes[0], "intervention_error", "Counterfactual trajectory error"),
        (axes[1], "effect_error", "Treatment-effect error"),
    ]:
        for i, trap in enumerate(traps):
            trap_rows = [r for r in rows if r["trap"] == trap]
            for model in sorted({str(r["model"]) for r in trap_rows}):
                items = [r for r in trap_rows if r["model"] == model]
                ax.scatter(
                    [float(r["forecast_error"]) for r in items],
                    [float(r[y_key]) for r in items],
                    s=38,
                    alpha=0.72,
                    marker=markers[i % len(markers)],
                    c=colors.get(model, "#9467bd"),
                    label=f"{trap} / {model}" if (y_key == "intervention_error" and model != "oracle_scm") else None,
                    edgecolors="white",
                    linewidths=0.35,
                )
        ax.set_xlabel("Forecast error on observational future")
        ax.set_ylabel(y_label)
        ax.grid(alpha=0.18)
    axes[0].set_title("Forecast vs do-trajectory")
    axes[1].set_title("Forecast vs intervention effect")
    handles, labels = axes[0].get_legend_handles_labels()
    if len(labels) > 14:
        handles, labels = handles[:14], labels[:14]
    fig.legend(handles, labels, fontsize=7, frameon=False, ncol=4, loc="lower center")
    fig.suptitle("Forecasting accuracy does not imply intervention fidelity", y=0.98)
    fig.subplots_adjust(bottom=0.25, top=0.86, wspace=0.28)
    plt.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="fig1_minimal_local")
    parser.add_argument("--seeds", default="0:5", help="Either start:stop or comma-separated seeds.")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--no-mlp", action="store_true")
    parser.add_argument("--include-oracle", action="store_true")
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    seeds = parse_seeds(args.seeds)
    traps = [x.strip() for x in args.traps.split(",") if x.strip()]
    rows: List[Dict[str, object]] = []

    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, args.train_length, args.horizon, args.noise_scale)
            models = build_forecasters(seed=seed, include_mlp=not args.no_mlp)
            if args.include_oracle:
                models.append(OracleSCMForecaster(instance.observed_future, instance.do_future))
            for model in models:
                rows.append(evaluate_model(instance, model))

    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "seeds": seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "include_mlp": not args.no_mlp,
            "include_oracle": args.include_oracle,
        },
        "rows": rows,
        "summary": summarize(rows),
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    fig_path = asset_dir / f"{args.run_id}_scatter.png"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    make_scatter(rows, fig_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
