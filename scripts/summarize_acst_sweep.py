from __future__ import annotations

import argparse
import csv
import glob
import json
from pathlib import Path


def write_csv(rows, path: Path, fieldnames) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pattern", required=True)
    parser.add_argument("--out", default="analysis/paper_assets/table_gated_repair_sweep.csv")
    parser.add_argument("--by-trap-out", default="analysis/paper_assets/table_gated_repair_sweep_by_trap.csv")
    args = parser.parse_args()

    curve_rows = []
    trap_rows = []
    for path_str in sorted(glob.glob(args.pattern)):
        path = Path(path_str)
        payload = json.loads(path.read_text(encoding="utf-8"))
        cfg = payload["config"]
        base = {
            "run_id": payload["run_id"],
            "horizon": cfg["horizon"],
            "noise_scale": cfg["noise_scale"],
            "probe_type": cfg.get("probe_type", ""),
            "gate_mode": cfg.get("gate_mode", ""),
        }
        for row in payload["curve"]:
            curve_rows.append({**base, **row})
        for row in payload["curve_by_trap"]:
            trap_rows.append({**base, **row})

    curve_fields = [
        "run_id",
        "horizon",
        "noise_scale",
        "probe_type",
        "gate_mode",
        "strategy",
        "budget",
        "n",
        "forecast_error_mean",
        "intervention_error_mean",
        "effect_error_mean",
        "false_intervention_claim_mean",
        "forecast_intervention_gap_raw_mean",
        "gap_ratio_mean",
    ]
    trap_fields = [
        "run_id",
        "horizon",
        "noise_scale",
        "probe_type",
        "gate_mode",
        "strategy",
        "budget",
        "trap",
        "n",
        "forecast_error_mean",
        "intervention_error_mean",
        "effect_error_mean",
        "false_intervention_claim_mean",
        "forecast_intervention_gap_raw_mean",
        "gap_ratio_mean",
    ]
    write_csv(curve_rows, Path(args.out), curve_fields)
    write_csv(trap_rows, Path(args.by_trap_out), trap_fields)
    print(f"Wrote {args.out} with {len(curve_rows)} rows")
    print(f"Wrote {args.by_trap_out} with {len(trap_rows)} rows")


if __name__ == "__main__":
    main()
