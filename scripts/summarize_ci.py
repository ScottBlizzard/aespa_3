from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np


DEFAULT_METRICS = [
    "forecast_error",
    "intervention_error",
    "effect_error",
    "false_intervention_claim",
    "forecast_intervention_gap_raw",
    "gap_ratio",
]


def parse_cols(spec: str) -> List[str]:
    return [x.strip() for x in spec.split(",") if x.strip()]


def group_rows(rows: Sequence[Dict[str, object]], group_cols: Sequence[str]) -> Dict[Tuple[object, ...], List[Dict[str, object]]]:
    grouped: Dict[Tuple[object, ...], List[Dict[str, object]]] = {}
    for row in rows:
        if not all(col in row for col in group_cols):
            continue
        key = tuple(row[col] for col in group_cols)
        grouped.setdefault(key, []).append(row)
    return grouped


def block_values(
    rows: Sequence[Dict[str, object]],
    metric: str,
    block_col: str,
) -> np.ndarray:
    if block_col and all(block_col in row for row in rows):
        blocks: Dict[object, List[float]] = {}
        for row in rows:
            if metric in row:
                blocks.setdefault(row[block_col], []).append(float(row[metric]))
        return np.asarray([float(np.mean(values)) for values in blocks.values()], dtype=np.float64)
    return np.asarray([float(row[metric]) for row in rows if metric in row], dtype=np.float64)


def bootstrap_ci(values: np.ndarray, n_boot: int, alpha: float, rng: np.random.Generator) -> Tuple[float, float]:
    if len(values) == 0:
        return float("nan"), float("nan")
    if len(values) == 1:
        value = float(values[0])
        return value, value
    means = np.empty(n_boot, dtype=np.float64)
    n = len(values)
    for i in range(n_boot):
        idx = rng.integers(0, n, size=n)
        means[i] = float(np.mean(values[idx]))
    low = float(np.quantile(means, alpha / 2))
    high = float(np.quantile(means, 1 - alpha / 2))
    return low, high


def summarize(
    rows: Sequence[Dict[str, object]],
    group_cols: Sequence[str],
    metrics: Sequence[str],
    block_col: str,
    n_boot: int,
    alpha: float,
    seed: int,
) -> List[Dict[str, object]]:
    rng = np.random.default_rng(seed)
    out_rows: List[Dict[str, object]] = []
    for key, items in sorted(group_rows(rows, group_cols).items()):
        out: Dict[str, object] = {col: value for col, value in zip(group_cols, key)}
        out["n_rows"] = len(items)
        if block_col and all(block_col in row for row in items):
            out["n_blocks"] = len({row[block_col] for row in items})
        else:
            out["n_blocks"] = len(items)
        for metric in metrics:
            values = block_values(items, metric, block_col)
            if len(values) == 0:
                continue
            low, high = bootstrap_ci(values, n_boot=n_boot, alpha=alpha, rng=rng)
            out[f"{metric}_mean"] = float(np.mean(values))
            out[f"{metric}_ci_low"] = low
            out[f"{metric}_ci_high"] = high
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
            writer.writerow(row)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_path")
    parser.add_argument("--group-cols", default="model")
    parser.add_argument("--metrics", default=",".join(DEFAULT_METRICS))
    parser.add_argument("--block-col", default="seed")
    parser.add_argument("--n-boot", type=int, default=5000)
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--asset-dir", default="analysis/paper_assets")
    parser.add_argument("--prefix", default=None)
    args = parser.parse_args()

    json_path = Path(args.json_path)
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    rows = payload["rows"]
    group_cols = parse_cols(args.group_cols)
    metrics = parse_cols(args.metrics)
    prefix = args.prefix or payload.get("run_id", json_path.stem)
    group_name = "_".join(group_cols)
    out_path = Path(args.asset_dir) / f"table_{prefix}_ci_by_{group_name}.csv"
    out_rows = summarize(
        rows=rows,
        group_cols=group_cols,
        metrics=metrics,
        block_col=args.block_col,
        n_boot=args.n_boot,
        alpha=args.alpha,
        seed=args.seed,
    )
    write_csv(out_rows, out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
