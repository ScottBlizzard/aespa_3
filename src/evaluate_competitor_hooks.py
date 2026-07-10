from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Dict, List, Sequence

import numpy as np

from fi_bench import TRAP_NAMES, TrapInstance, generate_instance


def parse_seeds(spec: str) -> List[int]:
    if ":" in spec:
        start, stop = [int(x) for x in spec.split(":", 1)]
        return list(range(start, stop))
    return [int(x) for x in spec.split(",") if x.strip()]


def lagged_corr_score(series: np.ndarray, target: int, outcome: int, max_lag: int) -> float:
    scores = []
    for lag in range(1, max_lag + 1):
        x = series[:-lag, target]
        y = series[lag:, outcome]
        if np.std(x) < 1e-8 or np.std(y) < 1e-8:
            scores.append(0.0)
        else:
            scores.append(abs(float(np.corrcoef(x, y)[0, 1])))
    return float(max(scores))


def contemporaneous_corr_score(series: np.ndarray, target: int, outcome: int) -> float:
    x = series[:, target]
    y = series[:, outcome]
    if np.std(x) < 1e-8 or np.std(y) < 1e-8:
        return 0.0
    return abs(float(np.corrcoef(x, y)[0, 1]))


def granger_var_score(series: np.ndarray, target: int, outcome: int, max_lag: int, ridge: float) -> float:
    xs = []
    ys = []
    for t in range(max_lag, len(series)):
        xs.append(series[t - max_lag : t].reshape(-1))
        ys.append(series[t, outcome])
    x = np.asarray(xs)
    y = np.asarray(ys)
    x_aug = np.column_stack([x, np.ones(len(x))])
    reg = ridge * np.eye(x_aug.shape[1])
    reg[-1, -1] = 0.0
    coef = np.linalg.solve(x_aug.T @ x_aug + reg, x_aug.T @ y)
    dim = series.shape[1]
    target_coefs = []
    for lag_index in range(max_lag):
        target_coefs.append(coef[lag_index * dim + target])
    return float(np.max(np.abs(target_coefs)))


def pcmci_parcorr_score(
    series: np.ndarray,
    target: int,
    outcome: int,
    max_lag: int,
    alpha: float,
) -> tuple[float, float]:
    try:
        from tigramite import data_processing as pp
        from tigramite.independence_tests.parcorr import ParCorr
        from tigramite.pcmci import PCMCI
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("PCMCI baseline requires tigramite") from exc

    dataframe = pp.DataFrame(series)
    pcmci = PCMCI(
        dataframe=dataframe,
        cond_ind_test=ParCorr(significance="analytic"),
        verbosity=0,
    )
    results = pcmci.run_pcmci(tau_max=max_lag, pc_alpha=alpha)
    p_values = results["p_matrix"][target, outcome, 1:]
    values = results["val_matrix"][target, outcome, 1:]
    min_p = float(np.min(p_values))
    max_abs_value = float(np.max(np.abs(values)))
    return 1.0 - min_p, max_abs_value


def dynotears_score(
    series: np.ndarray,
    target: int,
    outcome: int,
    max_lag: int,
    lambda_w: float,
    lambda_a: float,
    max_iter: int,
    w_threshold: float,
) -> float:
    try:
        import pandas as pd
        from causalnex.structure.dynotears import from_pandas_dynamic
    except Exception as exc:  # pragma: no cover - optional dependency
        raise RuntimeError("DYNOTEARS baseline requires causalnex") from exc

    columns = [f"X{i}" for i in range(series.shape[1])]
    frame = pd.DataFrame(series, columns=columns)
    graph = from_pandas_dynamic(
        frame,
        p=max_lag,
        lambda_w=lambda_w,
        lambda_a=lambda_a,
        max_iter=max_iter,
        w_threshold=w_threshold,
    )
    child = f"X{outcome}_lag0"
    parent_prefix = f"X{target}_lag"
    weights = [
        abs(float(data.get("weight", 0.0)))
        for parent, node, data in graph.edges(data=True)
        if node == child and str(parent).startswith(parent_prefix)
    ]
    return float(max(weights)) if weights else 0.0


def true_edge(instance: TrapInstance) -> bool:
    return bool(float(instance.metadata.get("true_effect_type", 0.0)) > 0.5)


def evaluate_instance(
    instance: TrapInstance,
    max_lag: int,
    corr_threshold: float,
    var_threshold: float,
    ridge: float,
    include_pcmci: bool,
    pcmci_alpha: float,
    include_dynotears: bool,
    dynotears_lambda_w: float,
    dynotears_lambda_a: float,
    dynotears_max_iter: int,
    dynotears_threshold: float,
) -> List[Dict[str, object]]:
    target = instance.intervention.target
    outcome = instance.intervention.outcome
    labels = {
        "contemporaneous_corr": (
            contemporaneous_corr_score(instance.context, target, outcome),
            corr_threshold,
        ),
        "lagged_corr": (
            lagged_corr_score(instance.context, target, outcome, max_lag),
            corr_threshold,
        ),
        "granger_var_coef": (
            granger_var_score(instance.context, target, outcome, max_lag, ridge),
            var_threshold,
        ),
    }
    pcmci_value = None
    if include_pcmci:
        pcmci_score, pcmci_value = pcmci_parcorr_score(
            instance.context,
            target,
            outcome,
            max_lag,
            pcmci_alpha,
        )
        labels["pcmci_parcorr"] = (pcmci_score, 1.0 - pcmci_alpha)
    if include_dynotears:
        labels["dynotears"] = (
            dynotears_score(
                instance.context,
                target,
                outcome,
                max_lag,
                dynotears_lambda_w,
                dynotears_lambda_a,
                dynotears_max_iter,
                dynotears_threshold,
            ),
            dynotears_threshold,
        )
    rows = []
    truth = true_edge(instance)
    for baseline, (score, threshold) in labels.items():
        pred = bool(score >= threshold)
        rows.append(
            {
                "trap": instance.trap,
                "seed": instance.seed,
                "baseline": baseline,
                "target": target,
                "outcome": outcome,
                "score": float(score),
                "pcmci_max_abs_value": float(pcmci_value) if baseline == "pcmci_parcorr" else "",
                "threshold": float(threshold),
                "pred_edge": float(pred),
                "true_edge": float(truth),
                "false_edge_claim": float(pred and not truth),
                "missed_true_edge": float((not pred) and truth),
                "correct": float(pred == truth),
            }
        )
    rows.append(
        {
            "trap": instance.trap,
            "seed": instance.seed,
            "baseline": "oracle_graph",
            "target": target,
            "outcome": outcome,
            "score": 1.0 if truth else 0.0,
            "pcmci_max_abs_value": "",
            "threshold": 0.5,
            "pred_edge": float(truth),
            "true_edge": float(truth),
            "false_edge_claim": 0.0,
            "missed_true_edge": 0.0,
            "correct": 1.0,
        }
    )
    return rows


def aggregate(rows: Sequence[Dict[str, object]], keys: Sequence[str]) -> List[Dict[str, object]]:
    groups: Dict[tuple, List[Dict[str, object]]] = {}
    for row in rows:
        groups.setdefault(tuple(row[key] for key in keys), []).append(row)
    out = []
    for group_key, items in sorted(groups.items()):
        record = {key: value for key, value in zip(keys, group_key)}
        record["n"] = len(items)
        for metric in ["score", "pred_edge", "true_edge", "false_edge_claim", "missed_true_edge", "correct"]:
            record[f"{metric}_mean"] = float(mean(float(item[metric]) for item in items))
        out.append(record)
    return out


def write_csv(rows: Sequence[Dict[str, object]], path: Path, fieldnames: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def make_claim_type_table(path: Path) -> None:
    rows = [
        {
            "method_family": "forecasting_baseline",
            "examples": "Persistence, VAR, MLP, Chronos",
            "forecast_skill": "yes",
            "graph_recovery": "no",
            "effect_fidelity": "only through edited-context rollout",
            "counterfactual_trajectory": "yes in FI-Bench protocol",
            "probe_efficiency": "no",
            "paper_role": "shows forecast skill does not imply intervention fidelity",
        },
        {
            "method_family": "observational_graph_discovery",
            "examples": "lagged correlation, Granger-style VAR, PCMCI, DYNOTEARS",
            "forecast_skill": "not primary",
            "graph_recovery": "yes",
            "effect_fidelity": "not guaranteed",
            "counterfactual_trajectory": "not primary",
            "probe_efficiency": "no",
            "paper_role": "separates graph claims from do-trajectory/effect claims",
        },
        {
            "method_family": "causal_time_foundation_model",
            "examples": "CausalTimePrior, Large Causal Models",
            "forecast_skill": "varies",
            "graph_recovery": "yes or latent causal task",
            "effect_fidelity": "model-dependent",
            "counterfactual_trajectory": "possible but not the same audit target",
            "probe_efficiency": "not primary",
            "paper_role": "direct related work, different training/audit objective",
        },
        {
            "method_family": "active_causal_discovery",
            "examples": "active intervention design, Bayesian active causal discovery",
            "forecast_skill": "no",
            "graph_recovery": "yes",
            "effect_fidelity": "not TSFM-specific",
            "counterfactual_trajectory": "not primary",
            "probe_efficiency": "yes",
            "paper_role": "prior art for active intervention selection",
        },
        {
            "method_family": "ACST",
            "examples": "this project",
            "forecast_skill": "uses forecaster/representation",
            "graph_recovery": "not primary",
            "effect_fidelity": "yes",
            "counterfactual_trajectory": "yes",
            "probe_efficiency": "yes",
            "paper_role": "active stress-test for false intervention claims",
        },
    ]
    write_csv(
        rows,
        path,
        [
            "method_family",
            "examples",
            "forecast_skill",
            "graph_recovery",
            "effect_fidelity",
            "counterfactual_trajectory",
            "probe_efficiency",
            "paper_role",
        ],
    )


def write_markdown(payload: Dict[str, object], path: Path) -> None:
    lines = [
        "# Competitor Hook Report",
        "",
        f"Run ID: `{payload['run_id']}`",
        f"Rows: `{len(payload['rows'])}`",
        "",
        "## By Baseline",
        "",
        "| Baseline | N | PredEdge | TrueEdge | FalseEdge | MissedTrue | Correct |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["by_baseline"]:
        lines.append(
            "| {baseline} | {n} | {pred_edge_mean:.3f} | {true_edge_mean:.3f} | "
            "{false_edge_claim_mean:.3f} | {missed_true_edge_mean:.3f} | {correct_mean:.3f} |".format(
                **row
            )
        )
    lines.extend(["", "## By Trap And Baseline", ""])
    lines.extend(
        [
            "| Trap | Baseline | N | Score | FalseEdge | MissedTrue | Correct |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in payload["by_trap_baseline"]:
        lines.append(
            "| {trap} | {baseline} | {n} | {score_mean:.3f} | {false_edge_claim_mean:.3f} | "
            "{missed_true_edge_mean:.3f} | {correct_mean:.3f} |".format(**row)
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="competitor_hook_local")
    parser.add_argument("--seeds", default="0:100")
    parser.add_argument("--traps", default=",".join(TRAP_NAMES))
    parser.add_argument("--train-length", type=int, default=360)
    parser.add_argument("--horizon", type=int, default=24)
    parser.add_argument("--noise-scale", type=float, default=0.08)
    parser.add_argument("--max-lag", type=int, default=12)
    parser.add_argument("--corr-threshold", type=float, default=0.30)
    parser.add_argument("--var-threshold", type=float, default=0.08)
    parser.add_argument("--ridge", type=float, default=1e-3)
    parser.add_argument("--include-pcmci", action="store_true")
    parser.add_argument("--pcmci-alpha", type=float, default=0.05)
    parser.add_argument("--include-dynotears", action="store_true")
    parser.add_argument("--dynotears-lambda-w", type=float, default=0.1)
    parser.add_argument("--dynotears-lambda-a", type=float, default=0.1)
    parser.add_argument("--dynotears-max-iter", type=int, default=50)
    parser.add_argument("--dynotears-threshold", type=float, default=0.05)
    parser.add_argument("--out-dir", default="../outputs")
    parser.add_argument("--asset-dir", default="../analysis/paper_assets")
    args = parser.parse_args()

    seeds = parse_seeds(args.seeds)
    traps = [x.strip() for x in args.traps.split(",") if x.strip()]
    rows: List[Dict[str, object]] = []
    for trap in traps:
        for seed in seeds:
            instance = generate_instance(trap, seed, args.train_length, args.horizon, args.noise_scale)
            rows.extend(
                evaluate_instance(
                    instance,
                    args.max_lag,
                    args.corr_threshold,
                    args.var_threshold,
                    args.ridge,
                    args.include_pcmci,
                    args.pcmci_alpha,
                    args.include_dynotears,
                    args.dynotears_lambda_w,
                    args.dynotears_lambda_a,
                    args.dynotears_max_iter,
                    args.dynotears_threshold,
                )
            )

    payload: Dict[str, object] = {
        "run_id": args.run_id,
        "config": {
            "seeds": seeds,
            "traps": traps,
            "train_length": args.train_length,
            "horizon": args.horizon,
            "noise_scale": args.noise_scale,
            "max_lag": args.max_lag,
            "corr_threshold": args.corr_threshold,
            "var_threshold": args.var_threshold,
            "ridge": args.ridge,
            "include_pcmci": args.include_pcmci,
            "pcmci_alpha": args.pcmci_alpha,
            "include_dynotears": args.include_dynotears,
            "dynotears_lambda_w": args.dynotears_lambda_w,
            "dynotears_lambda_a": args.dynotears_lambda_a,
            "dynotears_max_iter": args.dynotears_max_iter,
            "dynotears_threshold": args.dynotears_threshold,
        },
        "rows": rows,
        "by_baseline": aggregate(rows, ["baseline"]),
        "by_trap_baseline": aggregate(rows, ["trap", "baseline"]),
    }

    out_dir = Path(args.out_dir)
    asset_dir = Path(args.asset_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    asset_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / f"{args.run_id}.json"
    md_path = out_dir / f"{args.run_id}.md"
    by_baseline_path = asset_dir / f"table_{args.run_id}_by_baseline.csv"
    by_trap_path = asset_dir / f"table_{args.run_id}_by_trap_baseline.csv"
    claim_type_path = asset_dir / "table_competitor_claim_types.csv"

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(payload, md_path)
    write_csv(
        payload["by_baseline"],
        by_baseline_path,
        [
            "baseline",
            "n",
            "score_mean",
            "pred_edge_mean",
            "true_edge_mean",
            "false_edge_claim_mean",
            "missed_true_edge_mean",
            "correct_mean",
        ],
    )
    write_csv(
        payload["by_trap_baseline"],
        by_trap_path,
        [
            "trap",
            "baseline",
            "n",
            "score_mean",
            "pred_edge_mean",
            "true_edge_mean",
            "false_edge_claim_mean",
            "missed_true_edge_mean",
            "correct_mean",
        ],
    )
    make_claim_type_table(claim_type_path)
    print(f"Wrote {json_path}")
    print(f"Wrote {md_path}")
    print(f"Wrote {by_baseline_path}")
    print(f"Wrote {by_trap_path}")
    print(f"Wrote {claim_type_path}")


if __name__ == "__main__":
    main()
