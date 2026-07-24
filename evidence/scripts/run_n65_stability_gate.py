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

from forced_reuse_stability import (  # noqa: E402
    required_budget_lipschitz,
    required_budget_stationary,
    tight_group_linear_witness,
    tight_linear_witness,
)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Verify the N65 strongly-convex RERM reuse-tax bounds."
    )
    parser.add_argument(
        "--margins",
        default="0.5,0.25,0.1,0.05,0.01",
        help="Comma-separated risk margins.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "analysis",
    )
    parser.add_argument(
        "--stem",
        default="n65_stability_gate_20260716",
    )
    return parser.parse_args(argv)


def run(margins: Sequence[float]) -> dict[str, object]:
    rows: list[dict[str, object]] = []
    checks: list[bool] = []
    for margin in margins:
        general_budget = required_budget_lipschitz(
            margin, 1.0, 1.0, 1.0
        )
        stationary_budget = required_budget_stationary(
            margin, 1.0, 1.0, 1.0
        )
        general = tight_linear_witness(general_budget)
        stationary = tight_linear_witness(stationary_budget)
        general_previous = (
            tight_linear_witness(general_budget - 1)
            if general_budget > 2
            else None
        )
        stationary_previous = (
            tight_linear_witness(stationary_budget - 1)
            if stationary_budget > 2
            else None
        )
        general_pass = general.lipschitz_risk_gap <= margin + 1e-12
        stationary_pass = stationary.stationary_risk_gap <= margin + 1e-12
        general_tight = (
            general_previous is None
            or general_previous.lipschitz_risk_gap > margin - 1e-12
        )
        stationary_tight = (
            stationary_previous is None
            or stationary_previous.stationary_risk_gap > margin - 1e-12
        )
        checks.extend(
            [general_pass, stationary_pass, general_tight, stationary_tight]
        )
        rows.append(
            {
                "risk_margin": margin,
                "general_lipschitz_budget": general_budget,
                "general_gap_at_budget": general.lipschitz_risk_gap,
                "stationary_smooth_budget": stationary_budget,
                "stationary_gap_at_budget": stationary.stationary_risk_gap,
                "general_rate": "Theta(1/epsilon)",
                "stationary_rate": "Theta(1/sqrt(epsilon))",
            }
        )
    group_rows: list[dict[str, object]] = []
    for forced_count in (5, 10, 25, 50):
        small = tight_group_linear_witness(100, forced_count)
        large = tight_group_linear_witness(1000, forced_count * 10)
        group_tight = (
            abs(small.parameter_shift - small.parameter_bound) <= 1e-12
            and abs(small.lipschitz_risk_gap - small.lipschitz_risk_bound)
            <= 1e-12
            and abs(small.stationary_risk_gap - small.stationary_risk_bound)
            <= 1e-12
            and abs(small.parameter_shift - large.parameter_shift) <= 1e-12
        )
        checks.append(group_tight)
        group_rows.append(
            {
                "forced_fraction": small.forced_fraction,
                "parameter_shift_B100": small.parameter_shift,
                "parameter_shift_B1000": large.parameter_shift,
                "general_risk_gap": small.lipschitz_risk_gap,
                "stationary_risk_gap": small.stationary_risk_gap,
                "nonvanishing_at_fixed_fraction": group_tight,
            }
        )
    return {
        "schema_version": 1,
        "status": "PASS_READER_CLASS_BOUND" if all(checks) else "FAIL_BOUND",
        "assumptions": [
            "The regularized empirical objective is lambda-strongly convex.",
            "Every per-example loss is convex and L-Lipschitz in the reader parameter.",
            "The general deployment risk is G-Lipschitz, or beta-smooth with zero gradient at the split-reader solution.",
        ],
        "bounds": {
            "parameter_shift": "2 L / (lambda B)",
            "general_risk_gap": "2 G L / (lambda B)",
            "stationary_smooth_gap": "2 beta L^2 / (lambda^2 B^2)",
            "misaligned_smooth_gap": (
                "2 ||grad R(w_split)|| L / (lambda B) "
                "+ 2 beta L^2 / (lambda^2 B^2)"
            ),
            "group_parameter_shift": "2 k L / (lambda B)",
            "group_general_risk_gap": "2 G k L / (lambda B)",
            "group_stationary_gap": "2 beta k^2 L^2 / (lambda^2 B^2)",
        },
        "rows": rows,
        "group_rows": group_rows,
        "interpretation": (
            "The add-one stability lemma is standard. N65's candidate addition "
            "is its forced-reuse budget interpretation and the coupling to "
            "viability-restricted identification."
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
    group_rows = payload["group_rows"]
    assert isinstance(group_rows, list)
    with (output_dir / f"{stem}_group.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(group_rows[0].keys()))
        writer.writeheader()
        writer.writerows(group_rows)

    lines = [
        "# N65 Reader-Class Stability Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "For a `lambda`-strongly convex regularized ERM with `L`-Lipschitz",
        "per-example losses, forcing one discovery response into a total reader",
        "sample of size `B` moves the fitted parameter by at most",
        "`2L/(lambda B)`. This gives two distinct budget laws.",
        "",
        "| Risk margin | General budget | Stationary budget |",
        "|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {risk_margin:.4g} | {general_lipschitz_budget} | "
            "{stationary_smooth_budget} |".format(**row)
        )
    lines.extend(
        [
            "",
            "A one-dimensional linear-loss RERM attains the parameter bound and",
            "both risk-rate constants exactly. Therefore the general",
            "`Theta(1/epsilon)` and stationary `Theta(1/sqrt(epsilon))` budget",
            "rates cannot be improved under the stated assumptions.",
            "",
            "The stability lemma is borrowed theory, not a standalone novelty",
            "claim. Its role is to lift the N65 forced-reuse tax beyond one ridge",
            "construction and expose deployment-gradient alignment as the switch",
            "between linear and quadratic dilution.",
            "",
            "## Multiple forced responses",
            "",
            "For `k` forced discovery responses, the tight parameter bound is",
            "`2kL/(lambda B)`. The corresponding general and aligned smooth",
            "risk bounds scale as `k/B` and `(k/B)^2`; they do not vanish when",
            "the discovery-heavy fraction remains constant.",
            "",
            "| Forced fraction | Shift at B=100 | Shift at B=1000 | General gap | Stationary gap |",
            "|---:|---:|---:|---:|---:|",
        ]
    )
    for row in group_rows:
        lines.append(
            "| {forced_fraction:.2f} | {parameter_shift_B100:.3f} | "
            "{parameter_shift_B1000:.3f} | {general_risk_gap:.3f} | "
            "{stationary_risk_gap:.3f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_stability_gate.py",
            "python -m pytest src/test_forced_reuse_stability.py -q",
            "```",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    margins = tuple(float(value) for value in args.margins.split(","))
    payload = run(margins)
    write_outputs(payload, args.output_dir, args.stem)
    print(json.dumps({"status": payload["status"], "stem": args.stem}))
    return 0 if payload["status"] == "PASS_READER_CLASS_BOUND" else 1


if __name__ == "__main__":
    raise SystemExit(main())
