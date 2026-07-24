from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from typing import Sequence


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from complementary_viability import complementary_gap  # noqa: E402


def run() -> dict[str, object]:
    rows = []
    for budget in (2, 3, 5, 10, 20, 40):
        minimum_balanced_risk = 0.0 if budget % 2 == 0 else 1.0 / (4 * budget**2)
        result = complementary_gap(
            budget,
            identification_error=0.10,
            ridge_lambda=1.0,
            risk_threshold=max(0.01, minimum_balanced_risk),
        )
        rows.append(result.__dict__)
    passed = all(
        not bool(row["additive_cost_representation_possible"])
        and float(row["balanced_reader_risk"]) < float(row["pure_action_risk"])
        and float(row["viable_information_rate"])
        == float(row["ordinary_information_rate"])
        for row in rows
    )
    return {
        "schema_version": 1,
        "status": (
            "PASS_NONADDITIVE_READER_COMPLEMENTARITY"
            if passed
            else "FAIL_NONADDITIVE_READER_COMPLEMENTARITY"
        ),
        "instance": {
            "environments": ["theta=-1", "theta=+1"],
            "diagnostic_error": 0.10,
            "positive_channel_reader_label": 1.0,
            "negative_channel_reader_label": -1.0,
            "ridge_lambda": 1.0,
            "deployment_target": 0.0,
        },
        "rows": rows,
        "proof_boundary": [
            "Each pure channel has reader risk 1/(1+lambda)^2.",
            "A balanced mixture has zero risk for even budgets and inverse-square residual risk for odd budgets.",
            "Both channels carry the same finite KL, so balancing preserves the ordinary information rate.",
            "No nonnegative scalar per-action cost threshold can reject both pure allocations while accepting their midpoint.",
            "This separates reader-induced viability from ordinary nonnegative additive sensing costs.",
        ],
    }


def write_outputs(payload: dict[str, object], stem: str) -> None:
    analysis = ROOT / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    rows = payload["rows"]
    assert isinstance(rows, list)
    with (analysis / f"{stem}.csv").open(
        "w", encoding="utf-8", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# N65 Nonadditive Reader Complementarity",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "Two finite-KL query channels have deterministic forced reader labels",
        "`+1` and `-1`. With ridge parameter `lambda=1` and deployment target",
        "zero, either pure channel has risk `0.25`, but balanced use cancels the",
        "reader displacement without losing any identification information.",
        "",
        "| B | Positive | Negative | Pure risk | Balanced risk | Viable/ordinary information |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        ratio = float(row["viable_information_rate"]) / float(
            row["ordinary_information_rate"]
        )
        lines.append(
            "| {total_budget} | {positive_queries} | {negative_queries} | "
            "{pure_action_risk:.4f} | {balanced_reader_risk:.6f} | "
            "{ratio:.2f} |".format(ratio=ratio, **row)
        )
    lines.extend(
        [
            "",
            "If a nonnegative additive cost constraint rejected both pure",
            "allocations, each action cost would exceed its threshold. Their",
            "50/50 mixture would then also exceed the threshold, contradicting",
            "its exact reader feasibility. The viable family therefore cannot",
            "be represented by an ordinary scalar action-cost budget.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_complementarity_gate.py",
            "python -m pytest src/test_complementary_viability.py -q",
            "```",
        ]
    )
    (analysis / f"{stem}.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    del argv
    stem = "n65_complementarity_gate_20260716"
    payload = run()
    write_outputs(payload, stem)
    print(json.dumps({"status": payload["status"], "stem": stem}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
