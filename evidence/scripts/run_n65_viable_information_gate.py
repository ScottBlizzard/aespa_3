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

from viable_information_gap import noisy_viability_gap  # noqa: E402


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Verify the N65 finite-KL viability-information gap."
    )
    parser.add_argument(
        "--errors",
        default="0.2,0.1,0.05,0.01",
        help="Comma-separated diagnostic identification errors.",
    )
    parser.add_argument("--risk-threshold", type=float, default=0.2)
    parser.add_argument(
        "--output-dir", type=Path, default=ROOT / "analysis"
    )
    parser.add_argument(
        "--stem", default="n65_viable_information_gate_20260716"
    )
    return parser.parse_args(argv)


def run(errors: Sequence[float], risk_threshold: float) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for error in errors:
        result = noisy_viability_gap(error, risk_threshold)
        rows.append(
            {
                "identification_error": error,
                "target_confidence": 1.0 - error,
                "unconstrained_one_query_kl": result.unconstrained_one_query_kl,
                "viable_information_budget_two": (
                    result.viable_information_at_budget_two
                ),
                "split_success_budget_two": result.split_success_at_budget_two,
                "forced_success_budget_two": result.forced_success_at_budget_two,
                "forced_success_budget_three": result.forced_success_at_budget_three,
                "forced_budget_tax": result.additive_budget_tax,
            }
        )
    passed = all(
        row["unconstrained_one_query_kl"] > 0.0
        and row["viable_information_budget_two"] == 0.0
        and row["split_success_budget_two"] == row["target_confidence"]
        and row["forced_success_budget_two"] == 0.0
        and row["forced_success_budget_three"] == row["target_confidence"]
        for row in rows
    )
    return {
        "schema_version": 1,
        "status": "PASS_FINITE_KL_GAP" if passed else "FAIL_GAP",
        "risk_threshold": risk_threshold,
        "instance": (
            "The diagnostic is the only discovery. It returns a noisy environment "
            "sign and a zero correction label. Completion labels are +/-1 and "
            "the declared reader is their forced or split sample mean."
        ),
        "claim": (
            "At budget two, ordinary identification obtains finite positive KL "
            "and split reuse reaches the target confidence, while no forced-reuse "
            "terminal set can meet risk below 1/4. Budget three restores forced "
            "completion for risk at least 1/9."
        ),
        "rows": rows,
        "boundary": (
            "This gate proves only the strict low-budget gap. The later "
            "n65_characteristic_time gate supplies the scoped matching theorem."
        ),
    }


def write_outputs(payload: dict[str, object], output_dir: Path, stem: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{stem}.json"
    csv_path = output_dir / f"{stem}.csv"
    md_path = output_dir / f"{stem}.md"
    json_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    rows = payload["rows"]
    assert isinstance(rows, list)
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# N65 Finite-KL Viable-Information Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        str(payload["instance"]),
        "",
        f"The reader-risk threshold is `{payload['risk_threshold']}`.",
        "",
        "| Error | Confidence | Ordinary KL | Viable KL at B2 | Split B2 | Forced B2 | Forced B3 |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {identification_error:.3g} | {target_confidence:.3g} | "
            "{unconstrained_one_query_kl:.4g} | "
            "{viable_information_budget_two:.1f} | "
            "{split_success_budget_two:.3g} | "
            "{forced_success_budget_two:.1f} | "
            "{forced_success_budget_three:.3g} |".format(**row)
        )
    lines.extend(
        [
            "",
            str(payload["claim"]),
            "",
            "This removes the deterministic/infinite-KL objection. It is a",
            "low-budget lemma; the scoped characteristic-time theorem is in",
            "`analysis/n65_characteristic_time_theory_20260716.md`.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_viable_information_gate.py",
            "python -m pytest src/test_viable_information_gap.py -q",
            "```",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    errors = tuple(float(value) for value in args.errors.split(","))
    payload = run(errors, args.risk_threshold)
    write_outputs(payload, args.output_dir, args.stem)
    print(json.dumps({"status": payload["status"], "stem": args.stem}))
    return 0 if payload["status"] == "PASS_FINITE_KL_GAP" else 1


if __name__ == "__main__":
    raise SystemExit(main())
