from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from evaluate_fig1 import make_scatter, summarize, write_markdown


def write_csv(rows, path: Path, fieldnames) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_path")
    parser.add_argument("--asset-dir", default="analysis/paper_assets")
    parser.add_argument("--prefix", default=None)
    args = parser.parse_args()

    json_path = Path(args.json_path)
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    payload["summary"] = summarize(payload["rows"])

    asset_dir = Path(args.asset_dir)
    asset_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.prefix or payload["run_id"]

    by_model_fields = [
        "model",
        "n",
        "forecast_error_mean",
        "intervention_error_mean",
        "effect_error_mean",
        "false_intervention_claim_mean",
        "forecast_intervention_gap_raw_mean",
        "gap_ratio_mean",
    ]
    by_trap_fields = [
        "trap",
        "model",
        "n",
        "forecast_error_mean",
        "intervention_error_mean",
        "effect_error_mean",
        "false_intervention_claim_mean",
        "forecast_intervention_gap_raw_mean",
        "gap_ratio_mean",
    ]

    write_csv(payload["summary"]["by_model"], asset_dir / f"table_{prefix}_by_model.csv", by_model_fields)
    write_csv(payload["summary"]["by_trap_model"], asset_dir / f"table_{prefix}_by_trap_model.csv", by_trap_fields)
    write_markdown(payload, asset_dir / f"report_{prefix}.md")
    make_scatter(payload["rows"], asset_dir / f"figure_{prefix}_scatter.png")
    print(f"Wrote assets with prefix {prefix} to {asset_dir}")


if __name__ == "__main__":
    main()
