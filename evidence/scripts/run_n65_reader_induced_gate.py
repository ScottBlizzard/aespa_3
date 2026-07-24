from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Sequence


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from paired_intervention_viability import (  # noqa: E402
    natural_paired_identification_tax,
    paired_intervention_gap,
)
from reader_induced_viability import (  # noqa: E402
    endogenous_viability_separation,
    nonconvex_ridge_viability_witness,
)
from stopped_viability_bounds import (  # noqa: E402
    canonical_proof_schedule,
    stopped_expected_budget_lower_bound,
)
from viable_characteristic_time import viable_information_rate  # noqa: E402


def run() -> dict[str, object]:
    limiting_rate = viable_information_rate(
        0.05, 0.20, 0.10, metric="kl"
    ).information_rate
    stopped_rows: list[dict[str, object]] = []
    for log_confidence in (1e8, 1e12, 1e16, 1e20):
        likelihood_slack, martingale_slack, start = canonical_proof_schedule(
            log_confidence
        )
        result = stopped_expected_budget_lower_bound(
            log_confidence,
            safety_failure_probability=likelihood_slack,
            high_error=0.05,
            low_error=0.20,
            risk_threshold=0.10,
            likelihood_slack=likelihood_slack,
            martingale_slack=martingale_slack,
            uniform_control_start=start,
        )
        stopped_rows.append(
            {
                "log_inverse_error": log_confidence,
                "slack": likelihood_slack,
                "uniform_control_start": start,
                "event_probability_lower_bound": (
                    result.event_probability_lower_bound
                ),
                "enlarged_viable_information_rate": (
                    result.enlarged_viable_information_rate
                ),
                "expected_bound_to_limit_ratio": (
                    result.expected_budget_lower_bound
                    / (log_confidence / limiting_rate)
                ),
            }
        )

    paired = paired_intervention_gap(
        20,
        identification_error=0.10,
        ridge_lambda=1.0,
        risk_threshold=0.01,
    )
    natural_tax = natural_paired_identification_tax(0.05, 0.20, 0.25)
    endogenous = endogenous_viability_separation(1.0)
    nonconvex = nonconvex_ridge_viability_witness()
    passed = (
        float(stopped_rows[-1]["event_probability_lower_bound"]) > 0.99
        and float(stopped_rows[-1]["expected_bound_to_limit_ratio"]) > 0.97
        and paired.balanced_excess_risk == 0.0
        and paired.pure_excess_risk > 0.01
        and paired.viable_information_rate == paired.ordinary_information_rate
        and natural_tax.completion_fraction == 0.0
        and natural_tax.characteristic_time_inflation > 2.7
        and endogenous.diagnostic_information_identical
        and not endogenous.action_only_constraint_can_represent_both
        and nonconvex.first_endpoint_viable
        and nonconvex.second_endpoint_viable
        and not nonconvex.midpoint_viable
        and not nonconvex.convex_constraint_representation_possible
    )
    return {
        "schema_version": 1,
        "status": (
            "PASS_READER_INDUCED_VIABILITY"
            if passed
            else "FAIL_READER_INDUCED_VIABILITY"
        ),
        "stopped_lower_bound_rows": stopped_rows,
        "paired_intervention": paired.__dict__,
        "natural_paired_identification_tax": natural_tax.__dict__,
        "same_information_separation": endogenous.__dict__,
        "nonconvex_ridge_witness": nonconvex.__dict__,
        "claim_boundary": [
            "The stopped lower bound uses no action-fraction convergence or uniform-integrability assumption.",
            "Forced reuse applies only under the complete paired-response reuse contract.",
            "The natural complementarity witness uses the bounded structural response Y=U^2.",
            "A bounded strongly convex ridge reader can induce a nonconvex viable action-mixture set.",
            "Optimization over a supplied constrained set remains borrowed active-testing machinery.",
        ],
    }


def write_outputs(payload: dict[str, object], stem: str) -> None:
    analysis = ROOT / "analysis"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    paired = payload["paired_intervention"]
    natural_tax = payload["natural_paired_identification_tax"]
    nonconvex = payload["nonconvex_ridge_witness"]
    assert isinstance(paired, dict)
    assert isinstance(natural_tax, dict)
    assert isinstance(nonconvex, dict)
    lines = [
        "# N65 Reader-Induced Viability Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "## No-regularity stopped lower bound",
        "",
        "The finite audit applies the canonical vanishing-slack schedule to the",
        "two-environment characteristic-time lower bound.",
        "",
        "| log(1/delta) | Slack | Uniform start | Good-event lower bound | Expected-bound / limit |",
        "|---:|---:|---:|---:|---:|",
    ]
    for row in payload["stopped_lower_bound_rows"]:  # type: ignore[union-attr]
        lines.append(
            "| {log_inverse_error:.0e} | {slack:.4f} | "
            "{uniform_control_start:.0f} | {event_probability_lower_bound:.4f} | "
            "{expected_bound_to_limit_ratio:.4f} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Bounded paired intervention",
            "",
            "The atomic response is `(X,E)` with diagnostic sign `X` and paired",
            "effect `E=U^2`. A no-intercept ridge reader fits `E` from `U`.",
            "Balanced interventions recover the deployment projection while",
            "either one-sided design induces a spurious odd effect.",
            "",
            "| Pure excess risk | Balanced excess risk | Viable/ordinary information |",
            "|---:|---:|---:|",
            "| {pure_excess_risk:.4f} | {balanced_excess_risk:.4f} | {ratio:.2f} |".format(
                ratio=float(paired["viable_information_rate"])
                / float(paired["ordinary_information_rate"]),
                **paired,
            ),
            "",
            "## Natural paired identification tax without completions",
            "",
            "A second paired scalar trajectory uses the baseline marker for",
            "environment identification and its intervention difference for the",
            "reader. Every action remains informative and no completion or",
            "policy-written label is available.",
            "",
            "| High fraction | Low fraction | Completion | Viable rate | Ordinary rate | Time inflation |",
            "|---:|---:|---:|---:|---:|---:|",
            "| {high_fraction:.4f} | {low_fraction:.4f} | "
            "{completion_fraction:.1f} | {viable_information_rate:.4f} | "
            "{ordinary_information_rate:.4f} | "
            "{characteristic_time_inflation:.2f}x |".format(**natural_tax),
            "",
            "## Nonconvex reader-induced viability",
            "",
            "A two-dimensional bounded ridge system has two safe pure",
            "allocations and an unsafe midpoint at `rho=0.1`.",
            "",
            "| First endpoint | Second endpoint | Midpoint |",
            "|---:|---:|---:|",
            "| {first_endpoint_risk:.6f} | {second_endpoint_risk:.6f} | "
            "{midpoint_risk:.6f} |".format(**nonconvex),
            "",
            "This feasible set is nonconvex, so it cannot equal a predeclared",
            "convex action-budget region. The same diagnostic information can",
            "also induce different viable sets under different correction laws.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n65_reader_induced_gate.py",
            "python -m pytest src/test_stopped_viability_bounds.py src/test_paired_intervention_viability.py src/test_reader_induced_viability.py -q",
            "```",
        ]
    )
    (analysis / f"{stem}.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    del argv
    stem = "n65_reader_induced_viability_gate_20260716"
    payload = run()
    write_outputs(payload, stem)
    print(json.dumps({"status": payload["status"], "stem": stem}))
    return 0 if payload["status"] == "PASS_READER_INDUCED_VIABILITY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
