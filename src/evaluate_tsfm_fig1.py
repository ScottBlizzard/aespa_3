from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

from evaluate_fig1 import parse_seeds, summarize, write_markdown, make_scatter
from fi_bench import TRAP_NAMES, generate_instance
from forecasters import OracleSCMForecaster, RidgeVARForecaster
from metrics import evaluate_predictions
from tsfm_wrappers import ChronosUnivariateForecaster, MoiraiMultivariateForecaster


def evaluate_model(instance, model) -> Dict[str, object]:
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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="fig1_tsfm_chronos_local")
    parser.add_argument("--seeds", default="0:5")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--chronos-model", default="amazon/chronos-t5-tiny")
    parser.add_argument("--chronos-device", default="cpu")
    parser.add_argument("--chronos-samples", type=int, default=20)
    parser.add_argument("--skip-chronos", action="store_true")
    parser.add_argument("--include-moirai", action="store_true")
    parser.add_argument("--moirai-model", default="Salesforce/moirai-1.0-R-small")
    parser.add_argument("--moirai-device", default="auto")
    parser.add_argument("--moirai-samples", type=int, default=100)
    parser.add_argument("--moirai-patch-size", default="auto")
    parser.add_argument("--moirai-batch-size", type=int, default=16)
    parser.add_argument("--include-oracle", action="store_true")
    parser.add_argument("--include-ridge", action="store_true")
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    seeds = parse_seeds(args.seeds)
    traps = [x.strip() for x in args.traps.split(",") if x.strip()]
    rows: List[Dict[str, object]] = []

    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, args.train_length, args.horizon, args.noise_scale)
            models = []
            if not args.skip_chronos:
                models.append(
                    ChronosUnivariateForecaster(
                        model_id=args.chronos_model,
                        device_map=args.chronos_device,
                        num_samples=args.chronos_samples,
                        name=args.chronos_model.replace("amazon/", "").replace("-", "_") + "_univariate",
                    )
                )
            if args.include_moirai:
                patch_size = args.moirai_patch_size
                if str(patch_size).isdigit():
                    patch_size = int(patch_size)
                models.append(
                    MoiraiMultivariateForecaster(
                        model_id=args.moirai_model,
                        device=args.moirai_device,
                        num_samples=args.moirai_samples,
                        patch_size=patch_size,
                        batch_size=args.moirai_batch_size,
                        name=args.moirai_model.replace("Salesforce/", "").replace("-", "_")
                        + "_multivariate",
                    )
                )
            if args.include_ridge:
                models.append(RidgeVARForecaster(lag=12, name="ridge_var_lag12"))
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
            "chronos_model": args.chronos_model,
            "chronos_device": args.chronos_device,
            "chronos_samples": args.chronos_samples,
            "skip_chronos": args.skip_chronos,
            "include_moirai": args.include_moirai,
            "moirai_model": args.moirai_model,
            "moirai_device": args.moirai_device,
            "moirai_samples": args.moirai_samples,
            "moirai_patch_size": args.moirai_patch_size,
            "moirai_batch_size": args.moirai_batch_size,
            "include_oracle": args.include_oracle,
            "include_ridge": args.include_ridge,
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
