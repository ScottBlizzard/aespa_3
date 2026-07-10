from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd

from evaluate_acst_budget import GatedRidgeProbe
from evaluate_fig1 import write_markdown
from evaluate_pooled_transformer import direct_rollout_feature, train_pooled_transformer
from evaluate_representation_probe import RidgeProbe, make_lagged_windows, resolve_device
from fi_bench import Intervention
from forecasters import OracleSCMForecaster, PersistenceForecaster, RidgeVARForecaster
from metrics import evaluate_predictions


AGE_COLS = ["U19", "20t29", "30t39", "40t49", "50t64", "65A"]
MOBILITY_COLS = [
    "retail_and_recreation_percent_change_from_baseline",
    "grocery_and_pharmacy_percent_change_from_baseline",
    "parks_percent_change_from_baseline",
    "transit_stations_percent_change_from_baseline",
    "workplaces_percent_change_from_baseline",
    "residential_percent_change_from_baseline",
]
SEIR_STATES = ["susceptible", "exposed", "infected", "recovered", "dead"]
SCENARIO_COL = "cf_scenario"
OUTCOME_INDEX = 0

NUMERIC_KEYS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
]


@dataclass
class EpiCFInstance:
    trap: str
    seed: int
    county: str
    anchor_day: int
    observed: np.ndarray
    do_series: np.ndarray
    intervention: Intervention
    horizon: int
    variable_names: List[str]
    metadata: Dict[str, float]

    @property
    def t0(self) -> int:
        return self.intervention.time_index

    @property
    def context(self) -> np.ndarray:
        return self.observed[: self.t0 + 1]

    @property
    def observed_future(self) -> np.ndarray:
        start = self.t0 + 1
        return self.observed[start : start + self.horizon]

    @property
    def do_future(self) -> np.ndarray:
        start = self.t0 + 1
        return self.do_series[start : start + self.horizon]

    @property
    def do_context(self) -> np.ndarray:
        # EpiCF provides full factual and counterfactual policy-scenario histories.
        # For this external case we evaluate paired scenario forecasting, not a
        # point intervention generated from the same pre-treatment history.
        return self.do_series[: self.t0 + 1]


def parse_ints(spec: str) -> List[int]:
    return [int(x.strip()) for x in spec.split(",") if x.strip()]


def load_epicf(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={"county": str})
    df = df.drop_duplicates(["county", "day"], keep="first").copy()
    df["county"] = df["county"].str.zfill(5)
    df = df.sort_values(["county", "day"]).reset_index(drop=True)
    expected = set(["county", "day", "population_size", "ground_truth", "treatment", "0-F", "0-CF"])
    expected.update(AGE_COLS)
    expected.update(MOBILITY_COLS)
    expected.update(f"{state}_sch=0-occ=F" for state in SEIR_STATES)
    expected.update(f"{state}_sch=0-occ=CF" for state in SEIR_STATES)
    missing = sorted(expected.difference(df.columns))
    if missing:
        raise ValueError(f"EpiCF file is missing required columns: {missing}")
    return df


def split_counties(
    counties: Sequence[str],
    train_counties: int,
    probe_counties: int,
    test_counties: int,
    seed: int,
) -> Tuple[List[str], List[str], List[str]]:
    counties = list(counties)
    rng = np.random.default_rng(seed)
    order = list(rng.permutation(counties))
    need = train_counties + probe_counties + test_counties
    if need > len(order):
        raise ValueError(f"Requested {need} counties but only {len(order)} are available.")
    train = sorted(order[:train_counties])
    probe = sorted(order[train_counties : train_counties + probe_counties])
    test = sorted(order[train_counties + probe_counties : need])
    return train, probe, test


def variable_names() -> List[str]:
    return (
        ["sim_cases_per100k_log1p", "ground_truth_per100k_log1p", "factual_treatment", SCENARIO_COL]
        + [f"age_{name}" for name in AGE_COLS]
        + [f"mobility_{name.replace('_percent_change_from_baseline', '')}" for name in MOBILITY_COLS]
        + [f"seir_{state}" for state in SEIR_STATES]
    )


def raw_arrays(group: pd.DataFrame, scenario: str) -> np.ndarray:
    group = group.sort_values("day")
    population = group["population_size"].to_numpy(dtype=np.float64)
    per100k = 100_000.0 / population
    if scenario == "F":
        sim_cases = group["0-F"].to_numpy(dtype=np.float64)
        scenario_indicator = np.zeros(len(group), dtype=np.float64)
        seir = [group[f"{state}_sch=0-occ=F"].to_numpy(dtype=np.float64) for state in SEIR_STATES]
    elif scenario == "CF":
        sim_cases = group["0-CF"].to_numpy(dtype=np.float64)
        scenario_indicator = np.ones(len(group), dtype=np.float64)
        seir = [group[f"{state}_sch=0-occ=CF"].to_numpy(dtype=np.float64) for state in SEIR_STATES]
    else:
        raise ValueError(f"Unknown scenario {scenario!r}")

    pieces = [
        np.log1p(sim_cases * per100k),
        np.log1p(group["ground_truth"].to_numpy(dtype=np.float64) * per100k),
        group["treatment"].to_numpy(dtype=np.float64),
        scenario_indicator,
    ]
    pieces.extend(group[col].to_numpy(dtype=np.float64) / 100.0 for col in AGE_COLS)
    pieces.extend(group[col].to_numpy(dtype=np.float64) / 100.0 for col in MOBILITY_COLS)
    pieces.extend(seir)
    return np.column_stack(pieces).astype(np.float32)


def fit_normalizer(df: pd.DataFrame, counties: Sequence[str]) -> Tuple[np.ndarray, np.ndarray]:
    arrays = []
    for county in counties:
        group = df[df["county"] == county]
        arrays.append(raw_arrays(group, "F"))
    stacked = np.vstack(arrays)
    mean = stacked.mean(axis=0)
    std = stacked.std(axis=0) + 1e-8
    scenario_index = variable_names().index(SCENARIO_COL)
    mean[scenario_index] = 0.0
    std[scenario_index] = 1.0
    return mean.astype(np.float32), std.astype(np.float32)


def normalize(arr: np.ndarray, mean: np.ndarray, std: np.ndarray) -> np.ndarray:
    return ((arr - mean[None, :]) / std[None, :]).astype(np.float32)


def build_county_arrays(
    df: pd.DataFrame,
    counties: Sequence[str],
    mean: np.ndarray,
    std: np.ndarray,
) -> Dict[str, Tuple[np.ndarray, np.ndarray]]:
    out: Dict[str, Tuple[np.ndarray, np.ndarray]] = {}
    for county in counties:
        group = df[df["county"] == county]
        out[county] = (
            normalize(raw_arrays(group, "F"), mean, std),
            normalize(raw_arrays(group, "CF"), mean, std),
        )
    return out


def build_training_windows(
    arrays: Dict[str, Tuple[np.ndarray, np.ndarray]],
    lag: int,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    for observed, _do_series in arrays.values():
        x, y = make_lagged_windows(observed, lag)
        xs.append(x)
        ys.append(y)
    return np.concatenate(xs, axis=0), np.concatenate(ys, axis=0)


def make_instances(
    arrays: Dict[str, Tuple[np.ndarray, np.ndarray]],
    anchors: Sequence[int],
    horizon: int,
) -> List[EpiCFInstance]:
    names = variable_names()
    scenario_index = names.index(SCENARIO_COL)
    instances: List[EpiCFInstance] = []
    county_order = {county: i for i, county in enumerate(sorted(arrays))}
    for county, (observed, do_series) in arrays.items():
        for anchor_day in anchors:
            if anchor_day + horizon >= len(observed):
                continue
            seed = county_order[county] * 1000 + anchor_day
            intervention = Intervention(
                target=scenario_index,
                outcome=OUTCOME_INDEX,
                value=float(do_series[anchor_day, scenario_index]),
                time_index=anchor_day,
                description="EpiCF counterfactual policy scenario",
            )
            instances.append(
                EpiCFInstance(
                    trap="epicf_single_policy",
                    seed=seed,
                    county=county,
                    anchor_day=anchor_day,
                    observed=observed,
                    do_series=do_series,
                    intervention=intervention,
                    horizon=horizon,
                    variable_names=names,
                    metadata={"external_case": 1.0},
                )
            )
    return instances


def build_probe_set(
    model,
    instances: Sequence[EpiCFInstance],
    include_anchor_feature: bool,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = []
    ys = []
    traps = ["epicf_single_policy"]
    for instance in instances:
        feature, _forecast_obs, _forecast_do = direct_rollout_feature(
            model,
            instance,
            instance.horizon,
            traps,
            include_trap_features=False,
        )
        if include_anchor_feature:
            feature = np.concatenate(
                [feature, np.asarray([instance.anchor_day / max(1.0, len(instance.observed) - 1)], dtype=np.float32)]
            )
        true_delta = instance.do_future[:, OUTCOME_INDEX] - instance.observed_future[:, OUTCOME_INDEX]
        xs.append(feature)
        ys.append(true_delta.astype(np.float32))
    return np.asarray(xs, dtype=np.float32), np.asarray(ys, dtype=np.float32)


def evaluate_direct(instance: EpiCFInstance, model, model_name: str) -> Dict[str, object]:
    forecast_obs = model.forecast(instance.context, instance.horizon)
    forecast_do = model.forecast(instance.do_context, instance.horizon)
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


def evaluate_probe(
    instance: EpiCFInstance,
    model,
    probe,
    model_name: str,
    include_anchor_feature: bool,
) -> Dict[str, object]:
    feature, forecast_obs, _forecast_do_direct = direct_rollout_feature(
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
    pred_delta = probe.predict(feature[None, :])[0]
    forecast_do = forecast_obs.copy()
    forecast_do[:, OUTCOME_INDEX] = forecast_obs[:, OUTCOME_INDEX] + pred_delta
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


def evaluate_ridge(instance: EpiCFInstance, lag: int) -> Dict[str, object]:
    model = RidgeVARForecaster(lag=lag, name=f"ridge_var_lag{lag}")
    model.fit(instance.context)
    return evaluate_direct(instance, model, model.name)


def evaluate_persistence(instance: EpiCFInstance) -> Dict[str, object]:
    model = PersistenceForecaster()
    model.fit(instance.context)
    return evaluate_direct(instance, model, model.name)


def evaluate_oracle(instance: EpiCFInstance) -> Dict[str, object]:
    model = OracleSCMForecaster(instance.observed_future, instance.do_future)
    metrics = evaluate_predictions(instance, model.forecast_observed(instance.horizon), model.forecast_do(instance.horizon))
    return {
        "dataset": "epicf_single_policy",
        "trap": instance.trap,
        "county": instance.county,
        "anchor_day": instance.anchor_day,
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


def make_plot(by_anchor_model: Sequence[Dict[str, object]], out_path: Path) -> None:
    import matplotlib.pyplot as plt

    models = [
        "pooled_transformer_direct",
        "pooled_transformer_probe_ridge",
        "pooled_transformer_probe_gated",
        "ridge_var_lag21",
        "persistence",
    ]
    anchors = sorted({int(row["anchor_day"]) for row in by_anchor_model})
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6))
    for model in models:
        items = [row for row in by_anchor_model if row["model"] == model]
        if not items:
            continue
        items = sorted(items, key=lambda x: int(x["anchor_day"]))
        axes[0].plot(
            [int(row["anchor_day"]) for row in items],
            [float(row["intervention_error_mean"]) for row in items],
            marker="o",
            linewidth=1.8,
            label=model,
        )
        axes[1].plot(
            [int(row["anchor_day"]) for row in items],
            [float(row["effect_error_mean"]) for row in items],
            marker="o",
            linewidth=1.8,
            label=model,
        )
    axes[0].set_xlabel("Anchor day")
    axes[0].set_ylabel("Counterfactual trajectory error")
    axes[1].set_xlabel("Anchor day")
    axes[1].set_ylabel("Scenario-effect error")
    for ax in axes:
        ax.set_xticks(anchors)
        ax.grid(alpha=0.18)
    axes[0].legend(frameon=False, fontsize=7)
    fig.suptitle("EpiCF external paired counterfactual scenario case", y=0.98)
    fig.tight_layout()
    plt.savefig(out_path, dpi=220)
    plt.close()


def write_epicf_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# EpiCF External Counterfactual Scenario Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{len(payload['rows'])}`",
        "",
        "Scope: EpiCF provides calibrated ABM factual/counterfactual policy-scenario trajectories. "
        "This is an external paired scenario test, not a same-history point-intervention test.",
        "",
        "## By Model",
        "",
        "| Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate | RawGap |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["by_model"]:
        lines.append(
            "| {model} | {n} | {forecast_error_mean:.4f} | {intervention_error_mean:.4f} | "
            "{effect_error_mean:.4f} | {false_intervention_claim_mean:.3f} | "
            "{forecast_intervention_gap_raw_mean:.4f} |".format(**row)
        )
    lines.extend(["", "## By Anchor And Model", ""])
    lines.extend(
        [
            "| Anchor | Model | N | ForecastError | InterventionError | EffectError | FalseClaimRate |",
            "|---:|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in payload["by_anchor_model"]:
        lines.append(
            "| {anchor_day} | {model} | {n} | {forecast_error_mean:.4f} | "
            "{intervention_error_mean:.4f} | {effect_error_mean:.4f} | "
            "{false_intervention_claim_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="epicf_external_local")
    parser.add_argument("--data-path", default="../external/epicf/single_policy_data.csv")
    parser.add_argument("--anchors", default="42,55,62,69,76,90,104,118,132")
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
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=512)
    parser.add_argument("--lr", type=float, default=8e-4)
    parser.add_argument("--weight-decay", type=float, default=1e-4)
    parser.add_argument("--probe-ridge", type=float, default=1.0)
    parser.add_argument("--gated-ridge", type=float, default=10.0)
    parser.add_argument("--gate-threshold", type=float, default=0.5)
    parser.add_argument("--effect-threshold", type=float, default=0.2)
    parser.add_argument("--include-anchor-feature", action="store_true")
    parser.add_argument("--include-ridge", action="store_true")
    parser.add_argument("--include-persistence", action="store_true")
    parser.add_argument("--include-oracle", action="store_true")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    data_path = Path(args.data_path)
    df = load_epicf(data_path)
    anchors = parse_ints(args.anchors)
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
    probe_x, probe_y = build_probe_set(model, probe_instances, args.include_anchor_feature)
    ridge_probe = RidgeProbe(ridge=args.probe_ridge).fit(probe_x, probe_y)
    gated_probe = GatedRidgeProbe(
        ridge=args.gated_ridge,
        effect_threshold=args.effect_threshold,
        gate_threshold=args.gate_threshold,
        gate_mode="soft",
    ).fit(probe_x, probe_y)

    rows: List[Dict[str, object]] = []
    for instance in test_instances:
        rows.append(evaluate_direct(instance, model, "pooled_transformer_direct"))
        rows.append(
            evaluate_probe(
                instance,
                model,
                ridge_probe,
                "pooled_transformer_probe_ridge",
                args.include_anchor_feature,
            )
        )
        rows.append(
            evaluate_probe(
                instance,
                model,
                gated_probe,
                "pooled_transformer_probe_gated",
                args.include_anchor_feature,
            )
        )
        if args.include_ridge:
            rows.append(evaluate_ridge(instance, args.lag))
        if args.include_persistence:
            rows.append(evaluate_persistence(instance))
        if args.include_oracle:
            rows.append(evaluate_oracle(instance))

    by_model = aggregate(rows, ["model"])
    by_anchor_model = aggregate(rows, ["anchor_day", "model"])
    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "data_path": str(data_path),
            "n_counties_total": len(counties),
            "train_counties": train_counties,
            "probe_counties": probe_counties,
            "test_counties": test_counties,
            "anchors": anchors,
            "horizon": args.horizon,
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
            "include_anchor_feature": args.include_anchor_feature,
            "include_ridge": args.include_ridge,
            "include_persistence": args.include_persistence,
            "include_oracle": args.include_oracle,
            "device": device,
            "seed": args.seed,
            "variable_names": variable_names(),
        },
        "training": {
            "n_windows": int(len(x_train)),
            "final_next_step_mse": float(train_losses[-1]) if train_losses else None,
            "losses": train_losses,
            "probe_examples": int(len(probe_x)),
            "probe_feature_dim": int(probe_x.shape[1]),
            "test_examples": int(len(test_instances)),
        },
        "rows": rows,
        "by_model": by_model,
        "by_anchor_model": by_anchor_model,
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    by_model_path = asset_dir / f"table_{args.run_id}_by_model.csv"
    by_anchor_path = asset_dir / f"table_{args.run_id}_by_anchor_model.csv"
    fig_path = asset_dir / f"figure_{args.run_id}_by_anchor.png"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_epicf_markdown(payload, md_path)
    write_csv(by_model, by_model_path, ["model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS])
    write_csv(by_anchor_model, by_anchor_path, ["anchor_day", "model", "n"] + [f"{key}_mean" for key in NUMERIC_KEYS])
    make_plot(by_anchor_model, fig_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {by_model_path}")
    print(f"Wrote {by_anchor_path}")
    print(f"Wrote {fig_path}")
    print(f"Final next-step MSE: {payload['training']['final_next_step_mse']:.6f}")
    print(f"Probe examples: {payload['training']['probe_examples']}")
    print(f"Test examples: {payload['training']['test_examples']}")


if __name__ == "__main__":
    main()
