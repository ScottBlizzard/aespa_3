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

from viable_characteristic_time import (  # noqa: E402
    allocation_from_counts,
    exact_fixed_budget_performance,
    finite_certified_allocation,
    viable_information_rate,
)


HIGH_ERROR = 0.05
LOW_ERROR = 0.20
RISK_THRESHOLD = 0.10
READER_FAILURE_PROBABILITY = 0.05
BUDGETS = (20, 40, 80, 160, 320)


def run() -> dict[str, object]:
    kl_rate = viable_information_rate(
        HIGH_ERROR, LOW_ERROR, RISK_THRESHOLD, metric="kl"
    )
    chernoff_rate = viable_information_rate(
        HIGH_ERROR, LOW_ERROR, RISK_THRESHOLD, metric="chernoff"
    )
    rows: list[dict[str, object]] = []
    for budget in BUDGETS:
        certified = finite_certified_allocation(
            budget,
            HIGH_ERROR,
            LOW_ERROR,
            RISK_THRESHOLD,
            reader_failure_probability=READER_FAILURE_PROBABILITY,
            metric="chernoff",
        )
        certified_performance = exact_fixed_budget_performance(
            certified, HIGH_ERROR, LOW_ERROR, RISK_THRESHOLD
        )
        high_only = allocation_from_counts(
            budget, budget, 0, HIGH_ERROR, LOW_ERROR, metric="chernoff"
        )
        high_performance = exact_fixed_budget_performance(
            high_only, HIGH_ERROR, LOW_ERROR, RISK_THRESHOLD
        )
        low_only = allocation_from_counts(
            budget, 0, budget, HIGH_ERROR, LOW_ERROR, metric="chernoff"
        )
        low_performance = exact_fixed_budget_performance(
            low_only, HIGH_ERROR, LOW_ERROR, RISK_THRESHOLD
        )
        rows.append(
            {
                "budget": budget,
                "certified_high_queries": certified.high_queries,
                "certified_low_queries": certified.low_queries,
                "certified_completions": certified.completions,
                "certified_information_rate": certified.information_rate,
                "certified_reader_risk_upper": certified.certified_reader_risk,
                "certified_identification_success": (
                    certified_performance.identification_success
                ),
                "certified_reader_success_given_correct": (
                    certified_performance.reader_success_given_correct_identification
                ),
                "certified_joint_success": (
                    certified_performance.joint_identification_and_reader_success
                ),
                "high_only_identification_success": (
                    high_performance.identification_success
                ),
                "high_only_joint_success": (
                    high_performance.joint_identification_and_reader_success
                ),
                "low_only_identification_success": low_performance.identification_success,
                "low_only_joint_success": (
                    low_performance.joint_identification_and_reader_success
                ),
            }
        )

    passed = (
        0.0 < kl_rate.information_rate < kl_rate.ordinary_information_rate
        and 0.0
        < chernoff_rate.information_rate
        < chernoff_rate.ordinary_information_rate
        and kl_rate.characteristic_time_inflation > 1.0
        and chernoff_rate.characteristic_time_inflation > 1.0
        and all(
            float(row["certified_reader_risk_upper"])
            <= RISK_THRESHOLD + 1e-12
            for row in rows
        )
        and float(rows[-1]["certified_joint_success"]) >= 0.90
        and float(rows[-1]["high_only_identification_success"]) >= 0.99
        and float(rows[-1]["high_only_joint_success"]) <= 0.01
    )
    return {
        "schema_version": 1,
        "status": (
            "PASS_VIABLE_CHARACTERISTIC_TIME"
            if passed
            else "FAIL_VIABLE_CHARACTERISTIC_TIME"
        ),
        "instance": {
            "high_error": HIGH_ERROR,
            "high_reader_label": "-X",
            "low_error": LOW_ERROR,
            "low_reader_label": "X",
            "completion_reader_label": "estimated target sign",
            "risk_threshold": RISK_THRESHOLD,
            "finite_reader_failure_probability": READER_FAILURE_PROBABILITY,
        },
        "asymptotic_kl": kl_rate.__dict__,
        "asymptotic_chernoff": chernoff_rate.__dict__,
        "finite_rows": rows,
        "interpretation_boundary": [
            "The allocation optimizer is a constrained controlled-sensing LP, not a novelty claim.",
            "The candidate novelty is that the constraint is induced endogenously by forced training on the same joint responses.",
            "The matching theorem is for a two-environment intercept-reader family.",
            "Finite reader validity uses a conservative Hoeffding bound and exact enumeration verifies, but does not replace, the proof.",
            "No empirical cache, N54 response, fresh label, or server run is used.",
        ],
    }


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_outputs(payload: dict[str, object], stem: str) -> None:
    analysis = ROOT / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    _write_csv(
        analysis / f"{stem}.csv",
        payload["finite_rows"],  # type: ignore[arg-type]
    )
    kl_rate = payload["asymptotic_kl"]
    chernoff_rate = payload["asymptotic_chernoff"]
    lines = [
        "# N65 Viability-Restricted Characteristic Time",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "Two symmetric environments are observed through a high-information",
        "channel `(delta=0.05, Z=-X)` and a lower-information channel",
        "`(delta=0.20, Z=X)`. Every response is forced into an intercept",
        "correction reader; completion labels carry no environment information.",
        "The reader-risk threshold is `rho=0.10`.",
        "",
        "## Asymptotic rates",
        "",
        "| Metric | High fraction | Low fraction | Completion fraction | Viable rate | Ordinary rate | Time inflation |",
        "|---|---:|---:|---:|---:|---:|---:|",
        "| Sequential KL | {high_fraction:.3f} | {low_fraction:.3f} | "
        "{completion_fraction:.3f} | {information_rate:.4f} | "
        "{ordinary_information_rate:.4f} | {characteristic_time_inflation:.2f}x |".format(
            **kl_rate
        ),
        "| Fixed-horizon Chernoff | {high_fraction:.3f} | {low_fraction:.3f} | "
        "{completion_fraction:.3f} | {information_rate:.4f} | "
        "{ordinary_information_rate:.4f} | {characteristic_time_inflation:.2f}x |".format(
            **chernoff_rate
        ),
        "",
        "The more informative high channel is not selected: its information per",
        "unit of reader contamination is lower. A positive fraction of the total",
        "budget must be spent on zero-information completion queries.",
        "",
        "## Finite certified policy",
        "",
        "| B | High | Low | Complete | Info rate | Reader UCB | ID success | Reader pass given ID | Joint success | High-only ID | High-only joint |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in payload["finite_rows"]:  # type: ignore[union-attr]
        lines.append(
            "| {budget} | {certified_high_queries} | {certified_low_queries} | "
            "{certified_completions} | {certified_information_rate:.4f} | "
            "{certified_reader_risk_upper:.4f} | "
            "{certified_identification_success:.4f} | "
            "{certified_reader_success_given_correct:.4f} | "
            "{certified_joint_success:.4f} | "
            "{high_only_identification_success:.4f} | "
            "{high_only_joint_success:.4f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "The finite policy uses a two-sided Hoeffding allowance for the",
            "realized correction labels. Exact binomial enumeration is used only",
            "to audit the bound and the joint success probability.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_characteristic_time_gate.py",
            "python -m pytest src/test_viable_characteristic_time.py -q",
            "```",
        ]
    )
    (analysis / f"{stem}.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    del argv
    stem = "n65_characteristic_time_gate_20260716"
    payload = run()
    write_outputs(payload, stem)
    print(json.dumps({"status": payload["status"], "stem": stem}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
