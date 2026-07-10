from __future__ import annotations

import argparse
import csv
import glob
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from evaluate_fig1 import summarize


def safe_float(x):
    try:
        return float(x)
    except Exception:
        return ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pattern", default="outputs/trap_sweep_4090_20260701_server_*_server.json")
    parser.add_argument("--out", default="analysis/paper_assets/table_trap_sweep_summary.csv")
    args = parser.parse_args()

    files = sorted(glob.glob(args.pattern))
    rows = []
    for file in files:
        payload = json.loads(Path(file).read_text(encoding="utf-8"))
        summary = summarize(payload["rows"])
        config = payload.get("config", {})
        for item in summary["by_trap_model"]:
            if item["model"] == "oracle_scm":
                continue
            rows.append(
                {
                    "run_id": payload.get("run_id", Path(file).stem),
                    "horizon": config.get("horizon", ""),
                    "noise_scale": config.get("noise_scale", ""),
                    "trap": item["trap"],
                    "model": item["model"],
                    "n": item["n"],
                    "forecast_error": safe_float(item.get("forecast_error_mean")),
                    "intervention_error": safe_float(item.get("intervention_error_mean")),
                    "effect_error": safe_float(item.get("effect_error_mean")),
                    "false_claim_rate": safe_float(item.get("false_intervention_claim_mean")),
                    "gap_ratio": safe_float(item.get("gap_ratio_mean")),
                }
            )

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        fieldnames = [
            "run_id",
            "horizon",
            "noise_scale",
            "trap",
            "model",
            "n",
            "forecast_error",
            "intervention_error",
            "effect_error",
            "false_claim_rate",
            "gap_ratio",
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows from {len(files)} files to {out}")


if __name__ == "__main__":
    main()
