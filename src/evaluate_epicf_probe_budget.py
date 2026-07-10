from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np

from evaluate_acst_budget import GatedRidgeProbe
from evaluate_epicf_external import (
    EpiCFInstance,
    NUMERIC_KEYS,
    build_county_arrays,
    build_training_windows,
    evaluate_direct,
    fit_normalizer,
    load_epicf,
    make_instances,
    parse_ints,
    split_counties,
)
from evaluate_pooled_transformer import direct_rollout_feature
from evaluate_pooled_transformer import train_pooled_transformer
from evaluate_representation_probe import RidgeProbe, resolve_device
from metrics import evaluate_predictions


def parse_budgets(spec: str) -> List[int]:
    return [int(x.strip()) for x in spec.split(",") if x.strip()]


def direct_claim_scores(model, instances: Sequence[EpiCFInstance]) -> Dict[str, float]:
    grouped: Dict[str, List[float]] = {}
    for instance in instances:
        forecast_obs = model.forecast(instance.context, instance.horizon)
        forecast_do = model.forecast(instance.do_context, instance.horizon)
        pred_effect = float(np.mean(forecast_do[:, 0] - forecast_obs[:, 0]))
        grouped.setdefault(instance.county, []).append(abs(pred_effect))
    return {county: float(np.mean(values)) for county, values in grouped.items()}


def direct_claim_scores_from_cache(cache: Sequence[Dict[str, object]]) -> Dict[str, float]:
    grouped: Dict[str, List[float]] = {}
    for item in cache:
        instance: EpiCFInstance = item["instance"]
        pred_effect = float(item["direct_metrics"]["pred_effect"])
        grouped.setdefault(instance.county, []).append(abs(pred_effect))
    return {county: float(np.mean(values)) for county, values in grouped.items()}


def county_feature_vectors(cache: Sequence[Dict[str, object]]) -> Dict[str, np.ndarray]:
    grouped: Dict[str, List[np.ndarray]] = {}
    for item in cache:
        instance: EpiCFInstance = item["instance"]
        grouped.setdefault(instance.county, []).append(np.asarray(item["feature"], dtype=np.float64))
    counties = sorted(grouped)
    mat = np.asarray([np.mean(grouped[county], axis=0) for county in counties], dtype=np.float64)
    mat = (mat - mat.mean(axis=0, keepdims=True)) / (mat.std(axis=0, keepdims=True) + 1e-8)
    return {county: mat[i] for i, county in enumerate(counties)}


def feature_diverse_order(vectors: Dict[str, np.ndarray]) -> List[str]:
    counties = sorted(vectors)
    if not counties:
        return []
    mat = np.asarray([vectors[county] for county in counties])
    center = mat.mean(axis=0)
    first = counties[int(np.argmax(np.linalg.norm(mat - center[None, :], axis=1)))]
    selected = [first]
    remaining = [county for county in counties if county != first]
    while remaining:
        selected_vecs = np.asarray([vectors[county] for county in selected])
        scores = []
        for county in remaining:
            distances = np.linalg.norm(selected_vecs - vectors[county][None, :], axis=1)
            scores.append(float(np.min(distances)))
        pick = remaining[int(np.argmax(scores))]
        selected.append(pick)
        remaining.remove(pick)
    return selected


def claim_diverse_order(vectors: Dict[str, np.ndarray], claim_scores: Dict[str, float]) -> List[str]:
    counties = sorted(vectors)
    if not counties:
        return []
    raw_scores = np.asarray([claim_scores.get(county, 0.0) for county in counties], dtype=np.float64)
    score_min = float(raw_scores.min())
    score_max = float(raw_scores.max())
    norm_scores = {
        county: (claim_scores.get(county, 0.0) - score_min) / (score_max - score_min + 1e-8)
        for county in counties
    }
    first = max(counties, key=lambda county: claim_scores.get(county, 0.0))
    selected = [first]
    remaining = [county for county in counties if county != first]
    while remaining:
        selected_vecs = np.asarray([vectors[county] for county in selected])
        scores = []
        for county in remaining:
            distances = np.linalg.norm(selected_vecs - vectors[county][None, :], axis=1)
            diversity = float(np.min(distances))
            scores.append(diversity * (0.5 + norm_scores[county]))
        pick = remaining[int(np.argmax(scores))]
        selected.append(pick)
        remaining.remove(pick)
    return selected


def select_instances(
    instances: Sequence[EpiCFInstance],
    selected_counties: Sequence[str],
) -> List[EpiCFInstance]:
    selected = set(selected_counties)
    return [instance for instance in instances if instance.county in selected]


def precompute_features(model, instances: Sequence[EpiCFInstance], include_anchor_feature: bool) -> List[Dict[str, object]]:
    cache: List[Dict[str, object]] = []
    for instance in instances:
        feature, forecast_obs, forecast_do_direct = direct_rollout_feature(
            model,
            instance,
            instance.horizon,
            ["epicf_single_policy"],
            include_trap_features=False,
        )
        if include_anchor_feature:
            feature = np.concatenate(
                [feature, np.asarray([instance.anchor_day / max(1.0, len(instance.observed) - 1)], dtype=np.float32)]
            )
        true_delta = instance.do_future[:, 0] - instance.observed_future[:, 0]
        direct_metrics = evaluate_predictions(instance, forecast_obs, forecast_do_direct)
        cache.append(
            {
                "instance": instance,
                "feature": feature.astype(np.float32),
                "true_delta": true_delta.astype(np.float32),
                "forecast_obs": forecast_obs,
                "direct_metrics": direct_metrics,
            }
        )
    return cache


def probe_arrays_from_cache(cache: Sequence[Dict[str, object]], selected_counties: Sequence[str]) -> Tuple[np.ndarray, np.ndarray]:
    selected = set(selected_counties)
    items = [item for item in cache if item["instance"].county in selected]
    if not items:
        raise ValueError("No probe examples selected.")
    x = np.asarray([item["feature"] for item in items], dtype=np.float32)
    y = np.asarray([item["true_delta"] for item in items], dtype=np.float32)
    return x, y


def evaluate_probe_from_cache(item: Dict[str, object], probe, model_name: str) -> Dict[str, object]:
    instance: EpiCFInstance = item["instance"]
    feature = item["feature"]
    pred_delta = probe.predict(feature[None, :])[0]
    forecast_obs = item["forecast_obs"]
    forecast_do = forecast_obs.copy()
    forecast_do[:, 0] = forecast_obs[:, 0] + pred_delta
    metrics = evaluate_predictions(instance, forecast_obs, forecast_do)
    return {
        "dataset": "epicf_single_policy",
        "trap": instance.trap,
        "county": instance.county,
        "anchor_day": instance.anchor_day,
        "seed": instance.seed,
        "model": model_name,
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

    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    plotted = set()
    strategies = ["random", "active_direct_claim", "active_feature_diverse", "active_claim_diverse"]
    for strategy in strategies:
        for model in ["pooled_transformer_probe_ridge", "pooled_transformer_probe_gated"]:
            items = [r for r in curve if r["strategy"] == strategy and r["model"] == model]
            if not items:
                continue
            items = sorted(items, key=lambda x: int(x["budget_counties"]))
            label = f"{strategy} / {model.replace('pooled_transformer_probe_', '')}"
            plotted.add(label)
            axes[0].plot(
                [int(r["budget_counties"]) for r in items],
                [float(r["intervention_error_mean"]) for r in items],
                marker="o",
                linewidth=1.8,
                label=label,
            )
            axes[1].plot(
                [int(r["budget_counties"]) for r in items],
                [float(r["false_intervention_claim_mean"]) for r in items],
                marker="o",
                linewidth=1.8,
                label=label,
            )
    direct = [r for r in curve if r["strategy"] == "direct" and r["model"] == "pooled_transformer_direct"]
    if direct:
        direct_row = direct[0]
        for ax, key in [
            (axes[0], "intervention_error_mean"),
            (axes[1], "false_intervention_claim_mean"),
        ]:
            ax.axhline(float(direct_row[key]), color="#444444", linestyle="--", linewidth=1.2, label="direct baseline")
    axes[0].set_xlabel("Labeled probe counties")
    axes[0].set_ylabel("Counterfactual scenario error")
    axes[1].set_xlabel("Labeled probe counties")
    axes[1].set_ylabel("False claim rate")
    for ax in axes:
        ax.grid(alpha=0.18)
    axes[0].legend(frameon=False, fontsize=7)
    fig.suptitle("EpiCF probe-label efficiency", y=0.98)
    fig.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# EpiCF Probe-Label Efficiency Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{len(payload['rows'])}`",
        "",
        "## Budget Curve",
        "",
        "| Strategy | BudgetCounties | Model | N | InterventionError | EffectError | FalseClaimRate |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for row in payload["curve"]:
        lines.append(
            "| {strategy} | {budget_counties} | {model} | {n} | {intervention_error_mean:.4f} | "
            "{effect_error_mean:.4f} | {false_intervention_claim_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="epicf_probe_budget_local")
    parser.add_argument("--data-path", default="../external/epicf/single_policy_data.csv")
    parser.add_argument("--anchors", default="42,55,62,69,76,90,104,118,132")
    parser.add_argument("--budgets", default="3,5,10,20,30")
    parser.add_argument("--random-repeats", type=int, default=5)
    parser.add_argument("--horizon", type=int, default=21)
    parser.add_argument("--lag", type=int, default=21)
    parser.add_argument("--train-counties", type=int, default=90)
    parser.add_argument("--probe-counties", type=int, default=30)
    parser.add_argument("--test-counties", type=int, default=33)
    parser.add_argument("--d-model", type=int, default=96)
    parser.add_argument("--nhead", type=int, default=4)
    parser.add_argument("--layers", type=int, default=3)
    parser.add_argument("--ff-mult", type=int, default=4)
    parser.add_argument("--dropout", type=float, default=0.05)
    parser.add_argument("--epochs", type=int, default=45)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=1.0)
    parser.add_argument("--gated-ridge", type=float, default=10.0)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--include-anchor-feature", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    df = load_epicf(Path(args.data_path))
    anchors = parse_ints(args.anchors)
    budgets = parse_budgets(args.budgets)
    counties = sorted(df["county"].unique())
    train_counties, probe_counties, test_counties = split_counties(
        counties,
        args.train_counties,
        args.probe_counties,
        args.test_counties,
        args.seed,
    )
    normalizer_mean, normalizer_std = fit_normalizer(df, train_counties)
    train_arrays = build_county_arrays(df, train_counties, normalizer_mean, normalizer_std)
    probe_arrays = build_county_arrays(df, probe_counties, normalizer_mean, normalizer_std)
    test_arrays = build_county_arrays(df, test_counties, normalizer_mean, normalizer_std)
    x_train, y_train = build_training_windows(train_arrays, args.lag)

    device = resolve_device(args.device)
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

    probe_instances = make_instances(probe_arrays, anchors, args.horizon)
    test_instances = make_instances(test_arrays, anchors, args.horizon)
    probe_cache = precompute_features(model, probe_instances, args.include_anchor_feature)
    test_cache = precompute_features(model, test_instances, args.include_anchor_feature)
    rows: List[Dict[str, object]] = []

    for item in test_cache:
        instance: EpiCFInstance = item["instance"]
        metrics = item["direct_metrics"]
        row = {
            "dataset": "epicf_single_policy",
            "trap": instance.trap,
            "county": instance.county,
            "anchor_day": instance.anchor_day,
            "seed": instance.seed,
            "model": "pooled_transformer_direct",
            "target": instance.intervention.target,
            "outcome": instance.intervention.outcome,
            "intervention_value": float(instance.intervention.value),
            **metrics,
        }
        row.update({"strategy": "direct", "budget_counties": 0, "repeat": 0, "selected_counties": ""})
        rows.append(row)

    probe_scores = direct_claim_scores_from_cache(probe_cache)
    probe_vectors = county_feature_vectors(probe_cache)
    active_order = [county for county, _score in sorted(probe_scores.items(), key=lambda item: item[1], reverse=True)]
    feature_order = feature_diverse_order(probe_vectors)
    claim_diverse_order_ = claim_diverse_order(probe_vectors, probe_scores)
    random_rng = np.random.default_rng(args.seed + 50_000)

    for budget in budgets:
        selections: List[Tuple[str, int, List[str]]] = []
        selections.append(("active_direct_claim", 0, active_order[:budget]))
        selections.append(("active_feature_diverse", 0, feature_order[:budget]))
        selections.append(("active_claim_diverse", 0, claim_diverse_order_[:budget]))
        for repeat in range(args.random_repeats):
            order = list(random_rng.permutation(probe_counties))
            selections.append(("random", repeat, sorted(order[:budget])))

        for strategy, repeat, selected_counties in selections:
            probe_x, probe_y = probe_arrays_from_cache(probe_cache, selected_counties)
            ridge_probe = RidgeProbe(ridge=args.probe_ridge).fit(probe_x, probe_y)
            gated_probe = GatedRidgeProbe(
                ridge=args.gated_ridge,
                effect_threshold=args.effect_threshold,
                gate_threshold=args.gate_threshold,
                gate_mode="soft",
            ).fit(probe_x, probe_y)
            selected_text = ",".join(selected_counties)
            for item in test_cache:
                ridge_row = evaluate_probe_from_cache(item, ridge_probe, "pooled_transformer_probe_ridge")
                ridge_row.update(
                    {
                        "strategy": strategy,
                        "budget_counties": budget,
                        "repeat": repeat,
                        "selected_counties": selected_text,
                    }
                )
                rows.append(ridge_row)
                gated_row = evaluate_probe_from_cache(item, gated_probe, "pooled_transformer_probe_gated")
                gated_row.update(
                    {
                        "strategy": strategy,
                        "budget_counties": budget,
                        "repeat": repeat,
                        "selected_counties": selected_text,
                    }
                )
                rows.append(gated_row)

    curve = aggregate(rows, ["strategy", "budget_counties", "model"])
    by_strategy_budget_repeat = aggregate(rows, ["strategy", "budget_counties", "repeat", "model"])
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "data_path": args.data_path,
            "train_counties": train_counties,
            "probe_counties": probe_counties,
            "test_counties": test_counties,
            "anchors": anchors,
            "budgets": budgets,
            "random_repeats": args.random_repeats,
            "horizon": args.horizon,
            "lag": args.lag,
            "d_model": args.d_model,
            "nhead": args.nhead,
            "layers": args.layers,
            "epochs": args.epochs,
            "batch_size": args.batch_size,
            "include_anchor_feature": args.include_anchor_feature,
            "device": device,
            "seed": args.seed,
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "probe_examples_total": int(len(probe_instances)),
            "test_examples": int(len(test_instances)),
            "active_probe_county_scores": probe_scores,
        },
        "rows": rows,
        "curve": curve,
        "by_strategy_budget_repeat": by_strategy_budget_repeat,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    curve_path = asset_dir / f"table_{args.run_id}_curve.csv"
    repeat_path = asset_dir / f"table_{args.run_id}_by_strategy_budget_repeat.csv"
    fig_path = asset_dir / f"figure_{args.run_id}_curve.png"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    curve_fields = ["strategy", "budget_counties", "model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS]
    write_csv(curve, curve_path, curve_fields)
    write_csv(
        by_strategy_budget_repeat,
        repeat_path,
        ["strategy", "budget_counties", "repeat", "model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS],
    )
    make_plot(curve, fig_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {curve_path}")
    print(f"Wrote {repeat_path}")
    print(f"Wrote {fig_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")


if __name__ == "__main__":
    main()
