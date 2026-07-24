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

from irrevocable_dual_use import (  # noqa: E402
    FinitePolicySolver,
    analytic_forced_reuse_budget,
    forced_reuse_risk_at_budget,
    make_opposed_probe_instance,
)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the N65 exact forced-reuse budget-tax gate."
    )
    parser.add_argument(
        "--thresholds",
        default="0.5,0.25,0.16,0.1",
        help="Comma-separated reader-risk thresholds in (0, 1).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "analysis",
    )
    parser.add_argument(
        "--stem",
        default="n65_irrevocable_gate_20260716",
    )
    return parser.parse_args(argv)


def _exact_result(
    budget: int,
    threshold: float,
    mode: str,
    safe_copies: int,
) -> dict[str, object]:
    instance = make_opposed_probe_instance(
        budget=budget,
        risk_threshold=threshold,
        safe_copies_per_environment=safe_copies,
    )
    solver = FinitePolicySolver(instance, mode)  # type: ignore[arg-type]
    result = solver.solve()
    return {
        "budget": budget,
        "threshold": threshold,
        "mode": mode,
        "solvable": result.solvable,
        "root_viable_actions": list(solver.viable_actions()),
        "states_evaluated": solver.states_evaluated,
        "policy": result.policy,
    }


def run(thresholds: Sequence[float]) -> dict[str, object]:
    if not thresholds:
        raise ValueError("at least one threshold is required")
    if any(not 0.0 < value < 1.0 for value in thresholds):
        raise ValueError("all thresholds must lie in (0, 1)")

    maximum_budget = max(analytic_forced_reuse_budget(value) for value in thresholds)
    safe_copies = maximum_budget
    rows: list[dict[str, object]] = []
    exact_checks: list[dict[str, object]] = []

    for threshold in thresholds:
        forced_budget = analytic_forced_reuse_budget(threshold)
        tax = forced_budget - 2
        rows.append(
            {
                "risk_threshold": threshold,
                "split_min_budget": 2,
                "forced_min_budget": forced_budget,
                "forced_reuse_budget_tax": tax,
                "risk_at_forced_boundary": forced_reuse_risk_at_budget(
                    forced_budget
                ),
                "risk_before_forced_boundary": forced_reuse_risk_at_budget(
                    forced_budget - 1
                ),
            }
        )

        budgets = sorted({1, 2, forced_budget - 1, forced_budget})
        for budget in budgets:
            forced = _exact_result(budget, threshold, "forced", safe_copies)
            expected_forced = budget >= forced_budget
            forced["matches_closed_form"] = forced["solvable"] == expected_forced
            exact_checks.append(forced)

        split_two = _exact_result(2, threshold, "split", safe_copies)
        split_two["matches_closed_form"] = split_two["solvable"] is True
        exact_checks.append(split_two)

    all_match = all(bool(item["matches_closed_form"]) for item in exact_checks)
    primary_threshold = thresholds[0]
    primary_forced_budget = analytic_forced_reuse_budget(primary_threshold)
    return {
        "schema_version": 1,
        "status": "PASS_FORMAL_OBJECT_ONLY" if all_match else "FAIL_ENUMERATION",
        "scope": (
            "Finite deterministic environments, bounded outcomes, one mandatory "
            "discovery probe, and an intercept-only least-squares correction reader."
        ),
        "claim": (
            "Split reuse succeeds with budget 2. Forced reuse requires exactly "
            "ceil(2/sqrt(rho)) queries, so its additive budget tax is "
            "ceil(2/sqrt(rho))-2."
        ),
        "closed_form": {
            "forced_risk_at_budget_B": "4 / B^2",
            "split_min_budget": 2,
            "forced_min_budget": "ceil(2 / sqrt(rho))",
        },
        "rows": rows,
        "exact_checks": exact_checks,
        "primary_witnesses": {
            "forced_before_boundary": _exact_result(
                primary_forced_budget - 1,
                primary_threshold,
                "forced",
                safe_copies,
            ),
            "split_at_two": _exact_result(
                2, primary_threshold, "split", safe_copies
            ),
            "forced_at_boundary": _exact_result(
                primary_forced_budget,
                primary_threshold,
                "forced",
                safe_copies,
            ),
        },
        "limitations": [
            "This is an existence separation for a declared reader, not a universal learner lower bound.",
            "It validates a forced-reuse tax object but does not by itself establish literature novelty.",
            "The deterministic finite-environment construction avoids the unresolved adaptive ReaderRiskUCB lemma.",
        ],
    }


def write_outputs(payload: dict[str, object], output_dir: Path, stem: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / f"{stem}.json"
    csv_path = output_dir / f"{stem}_budgets.csv"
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
        "# N65 Irrevocable Dual-Use Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "## Exact object",
        "",
        str(payload["scope"]),
        "",
        "The diagnostic query is the only failure discovery and reveals which of",
        "two deployment targets is active. Its bounded label is opposite the target.",
        "Environment-matched completion items carry the target label. The declared",
        "reader is intercept-only least squares, hence the mean of reused labels.",
        "",
        "## Verified separation",
        "",
        "| Risk threshold | Split budget | Forced budget | Additive tax |",
        "|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {risk_threshold:.4g} | {split_min_budget} | "
            "{forced_min_budget} | {forced_reuse_budget_tax} |".format(**row)
        )
    lines.extend(
        [
            "",
            "For a forced-reuse budget `B`, the best terminal reader risk is",
            "`4/B^2`. Therefore split reuse succeeds at budget 2, while forced reuse",
            "needs `ceil(2/sqrt(rho))`; the additive tax diverges as the required",
            "reader risk approaches zero. Exact policy-tree enumeration matches every",
            "tested boundary and abstains whenever no query preserves completion.",
            "",
            "## Interpretation boundary",
            "",
            "This passes only the formal-object gate. It does not establish a universal",
            "learner lower bound, a practical CARA certificate, or priority over the",
            "stochastic-probing and active-learning-reusability literatures. No fresh",
            "confirmation data are authorized by this result.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_irrevocable_gate.py",
            "python -m pytest src/test_irrevocable_dual_use.py -q",
            "```",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    thresholds = tuple(float(value) for value in args.thresholds.split(","))
    payload = run(thresholds)
    write_outputs(payload, args.output_dir, args.stem)
    print(json.dumps({"status": payload["status"], "stem": args.stem}))
    return 0 if payload["status"] == "PASS_FORMAL_OBJECT_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
