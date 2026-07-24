from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Sequence


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from viable_information_gap import feasible_channel_gap  # noqa: E402


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Verify the N65 feasible strict viable-information gap."
    )
    parser.add_argument(
        "--high-errors", default="0.1,0.05,0.02,0.01"
    )
    parser.add_argument("--low-error", type=float, default=0.2)
    parser.add_argument("--risk-threshold", type=float, default=0.5)
    parser.add_argument(
        "--output-dir", type=Path, default=ROOT / "analysis"
    )
    parser.add_argument(
        "--stem", default="n65_feasible_channel_gate_20260716"
    )
    return parser.parse_args(argv)


def run(
    high_errors: Sequence[float], low_error: float, risk_threshold: float
) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for high_error in high_errors:
        result = feasible_channel_gap(high_error, low_error, risk_threshold)
        rows.append(
            {
                "high_channel_error": high_error,
                "low_channel_error": low_error,
                "target_confidence": result.target_confidence,
                "unconstrained_information": result.unconstrained_information,
                "viable_information": result.viable_information,
                "information_ratio": result.information_ratio,
                "high_success_budget_two": (
                    result.high_channel_success_at_budget_two
                ),
                "low_success_budget_two": result.low_channel_success_at_budget_two,
                "high_success_budget_three": (
                    result.high_channel_success_at_budget_three
                ),
            }
        )
    passed = all(
        row["unconstrained_information"] > row["viable_information"] > 0.0
        and row["low_success_budget_two"] >= row["target_confidence"]
        and row["high_success_budget_two"] < row["target_confidence"]
        and row["high_success_budget_three"] >= row["target_confidence"]
        for row in rows
    )
    return {
        "schema_version": 1,
        "status": "PASS_FEASIBLE_STRICT_GAP" if passed else "FAIL_GAP",
        "risk_threshold": risk_threshold,
        "instance": (
            "Both channels return finite-KL noisy signs and one discovery. "
            "The high-information channel contributes correction label -X; "
            "the low-information channel contributes correction label X."
        ),
        "claim": (
            "At budget two the overall problem is feasible, but the most "
            "informative channel cannot meet terminal reader confidence. Hence "
            "0 < I_viable < I_unconstrained. One extra completion query restores "
            "the high-information channel."
        ),
        "rows": rows,
    }


def write_outputs(payload: dict[str, object], output_dir: Path, stem: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = payload["rows"]
    assert isinstance(rows, list)
    (output_dir / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    with (output_dir / f"{stem}.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# N65 Feasible Strict Information Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        str(payload["instance"]),
        "",
        "| High error | Target confidence | Ordinary info | Viable info | Info ratio | High B2 | Low B2 | High B3 |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {high_channel_error:.3g} | {target_confidence:.3g} | "
            "{unconstrained_information:.4g} | {viable_information:.4g} | "
            "{information_ratio:.3g} | {high_success_budget_two:.3g} | "
            "{low_success_budget_two:.3g} | {high_success_budget_three:.3g} |".format(
                **row
            )
        )
    lines.extend(
        [
            "",
            str(payload["claim"]),
            "",
            "This is the feasible finite-budget separation used by the later",
            "matching repeated-query theorem in",
            "`analysis/n65_characteristic_time_theory_20260716.md`.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_feasible_channel_gate.py",
            "python -m pytest src/test_viable_information_gap.py -q",
            "```",
        ]
    )
    (output_dir / f"{stem}.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    high_errors = tuple(float(value) for value in args.high_errors.split(","))
    payload = run(high_errors, args.low_error, args.risk_threshold)
    write_outputs(payload, args.output_dir, args.stem)
    print(json.dumps({"status": payload["status"], "stem": args.stem}))
    return 0 if payload["status"] == "PASS_FEASIBLE_STRICT_GAP" else 1


if __name__ == "__main__":
    raise SystemExit(main())
