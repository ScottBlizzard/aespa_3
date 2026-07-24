from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path
from typing import Sequence


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from finite_paired_sprt import (  # noqa: E402
    paired_information_drift,
    simulate_paired_sprt_at_log_boundary,
)


HIGH_ERROR = 0.05
LOW_ERROR = 0.20
RISK_THRESHOLD = 0.25
LOG_BOUNDARIES = (10.0, 100.0, 1_000.0, 10_000.0, 100_000.0)
REPEATS = (20_000, 12_000, 6_000, 3_000, 1_200)
BASE_SEED = 67_001
BOUNDARY_HIGH_FRACTION = 1.0 / 15.0
FIXED_INTERIOR_HIGH_FRACTION = 0.05
POLICIES = ("diagonal", "fixed_interior", "boundary", "low_only")


def high_fraction_for(policy: str, log_boundary: float) -> float:
    if policy == "diagonal":
        return (1.0 - log_boundary ** (-1.0 / 4.0)) / 15.0
    if policy == "fixed_interior":
        return FIXED_INTERIOR_HIGH_FRACTION
    if policy == "boundary":
        return BOUNDARY_HIGH_FRACTION
    if policy == "low_only":
        return 0.0
    raise ValueError(f"unknown policy: {policy}")


def run() -> dict[str, object]:
    rows: list[dict[str, object]] = []
    for boundary_index, (log_boundary, repeats) in enumerate(
        zip(LOG_BOUNDARIES, REPEATS, strict=True)
    ):
        for policy_index, policy in enumerate(POLICIES):
            high_fraction = high_fraction_for(policy, log_boundary)
            seed = BASE_SEED + 100 * boundary_index + policy_index
            print(
                f"N67 L={log_boundary:g} policy={policy} "
                f"repeats={repeats} seed={seed}",
                flush=True,
            )
            summary = simulate_paired_sprt_at_log_boundary(
                policy,
                log_boundary,
                repeats,
                high_fraction,
                HIGH_ERROR,
                LOW_ERROR,
                RISK_THRESHOLD,
                seed=seed,
            )
            row = dict(summary.__dict__)
            row["seed"] = seed
            row["reader_radius_margin"] = (
                math.sqrt(RISK_THRESHOLD)
                - math.sqrt(summary.population_reader_risk)
            )
            row["mean_reader_risk_five_se_upper"] = (
                summary.mean_reader_risk
                + 5.0 * summary.reader_risk_standard_error
            )
            row["analytic_ville_error_guarantee"] = True
            row["identification_error_evidence"] = (
                "descriptive_only_ville_is_guarantee"
            )
            rows.append(row)

    indexed = {
        (str(row["policy"]), float(row["log_boundary"])): row
        for row in rows
    }
    endpoint = LOG_BOUNDARIES[-1]
    diagonal_endpoint = indexed[("diagonal", endpoint)]
    boundary_endpoint = indexed[("boundary", endpoint)]
    viable_coefficient = 1.0 / paired_information_drift(
        BOUNDARY_HIGH_FRACTION,
        HIGH_ERROR,
        LOW_ERROR,
    )

    gates = {
        "all_wald_audits": all(
            bool(row["mean_within_wald_audit"]) for row in rows
        ),
        "diagonal_endpoint_wilson_lower_at_least_0_95": (
            float(diagonal_endpoint["reader_success_wilson_lower"]) >= 0.95
        ),
        "diagonal_endpoint_separates_boundary": (
            float(diagonal_endpoint["reader_success_wilson_lower"])
            > float(boundary_endpoint["reader_success_wilson_upper"])
        ),
        "fixed_interior_wilson_lower_at_least_0_99_from_10000": all(
            float(indexed[("fixed_interior", value)][
                "reader_success_wilson_lower"
            ])
            >= 0.99
            for value in (10_000.0, 100_000.0)
        ),
        "low_only_wilson_lower_at_least_0_99_from_1000": all(
            float(indexed[("low_only", value)][
                "reader_success_wilson_lower"
            ])
            >= 0.99
            for value in (1_000.0, 10_000.0, 100_000.0)
        ),
        "boundary_endpoint_wilson_contains_half": (
            float(boundary_endpoint["reader_success_wilson_lower"])
            <= 0.5
            <= float(boundary_endpoint["reader_success_wilson_upper"])
        ),
        "endpoint_interior_mean_risks_pass_five_se": all(
            float(indexed[(policy, endpoint)][
                "mean_reader_risk_five_se_upper"
            ])
            <= RISK_THRESHOLD
            for policy in ("diagonal", "fixed_interior", "low_only")
        ),
        "diagonal_endpoint_rate_within_0_02_of_viable_coefficient": (
            abs(
                float(diagonal_endpoint["normalized_mean_queries"])
                - viable_coefficient
            )
            <= 0.02
        ),
    }
    passed = all(gates.values())
    return {
        "schema_version": 1,
        "status": (
            "PASS_N67_LARGE_BOUNDARY_READER_SAFETY"
            if passed
            else "FAIL_N67_LARGE_BOUNDARY_READER_SAFETY"
        ),
        "locked_protocol": {
            "preregistration": (
                "analysis/n67_large_boundary_reader_safety_"
                "preregister_20260716.md"
            ),
            "high_error": HIGH_ERROR,
            "low_error": LOW_ERROR,
            "risk_threshold": RISK_THRESHOLD,
            "log_boundaries": LOG_BOUNDARIES,
            "repeats_per_policy": REPEATS,
            "base_seed": BASE_SEED,
            "policies": POLICIES,
            "boundary_high_fraction": BOUNDARY_HIGH_FRACTION,
            "fixed_interior_high_fraction": (
                FIXED_INTERIOR_HIGH_FRACTION
            ),
            "wilson_confidence_level": 0.95,
        },
        "viable_asymptotic_coefficient": viable_coefficient,
        "rows": rows,
        "gates": gates,
        "scope": [
            "Local synthetic simulation of the named paired family only.",
            "The experiment illustrates finite terminal reader safety; it does not prove the theorem.",
            "Ville's inequality, not zero observed errors, guarantees identification error.",
            "No N54 artifact, server output, empirical cache, or fresh external label is used.",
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
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    rows = payload["rows"]
    gates = payload["gates"]
    assert isinstance(rows, list)
    assert isinstance(gates, dict)
    _write_csv(analysis / f"{stem}.csv", rows)

    lines = [
        "# N67 Large-Boundary Reader-Safety Experiment",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "Protocol was locked before execution in",
        "`analysis/n67_large_boundary_reader_safety_preregister_20260716.md`.",
        "This is finite synthetic evidence for the named paired family, not a",
        "proof or a general downstream-aware acquisition benchmark.",
        "",
        "| L | Policy | q_h | Repeats | Reader safe (95% Wilson) | Mean risk (SE) | E[tau]/L | 1/I(q) | Wald audit | ID errors |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for row in rows:
        lines.append(
            "| {log_boundary:.0f} | {policy} | {high_fraction:.6f} | "
            "{repeats} | {reader_success_probability:.4f} "
            "[{reader_success_wilson_lower:.4f}, "
            "{reader_success_wilson_upper:.4f}] | "
            "{mean_reader_risk:.6f} ({reader_risk_standard_error:.6f}) | "
            "{normalized_mean_queries:.6f} | "
            "{asymptotic_normalized_queries:.6f} | "
            "{mean_within_wald_audit} | "
            "{identification_error_count} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Locked Gates",
            "",
            "| Gate | Pass |",
            "|---|---|",
        ]
    )
    for name, passed in gates.items():
        lines.append(f"| `{name}` | `{passed}` |")

    endpoint_rows = {
        str(row["policy"]): row
        for row in rows
        if float(row["log_boundary"]) == LOG_BOUNDARIES[-1]
    }
    diagonal = endpoint_rows["diagonal"]
    boundary = endpoint_rows["boundary"]
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "At `L=100000`, the diagonal schedule has reader-safe frequency",
            (
                "`{:.4f}` with 95% Wilson interval `[{:.4f}, {:.4f}]`, "
                "whereas the no-margin boundary control has `[{:.4f}, "
                "{:.4f}]`."
            ).format(
                diagonal["reader_success_probability"],
                diagonal["reader_success_wilson_lower"],
                diagonal["reader_success_wilson_upper"],
                boundary["reader_success_wilson_lower"],
                boundary["reader_success_wilson_upper"],
            ),
            "The endpoint comparison is the predeclared finite signature of",
            "vanishing but positive interior slack. It does not replace the",
            "Ville, Wald, and martingale arguments in the theorem.",
            "",
            "Observed identification errors are descriptive only because",
            "Monte Carlo cannot resolve `exp(-L)` at these boundaries.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n67_large_boundary_reader_safety.py",
            "python -m pytest src/test_finite_paired_sprt.py -q",
            "```",
        ]
    )
    (analysis / f"{stem}.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def main(argv: Sequence[str] | None = None) -> int:
    del argv
    stem = "n67_large_boundary_reader_safety_20260716"
    payload = run()
    write_outputs(payload, stem)
    print(json.dumps({"status": payload["status"], "stem": stem}))
    return (
        0
        if payload["status"]
        == "PASS_N67_LARGE_BOUNDARY_READER_SAFETY"
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
