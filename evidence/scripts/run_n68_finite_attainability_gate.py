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

from finite_attainability import (  # noqa: E402
    nearest_rational_to_isolated,
    ridge_finite_attainability_witness,
    simulate_attainable_block_sprt,
)


LOG_BOUNDARIES = (10_000.0, 30_000.0, 100_000.0)
REPEATS = (12_000, 8_000, 4_000)
DENOMINATOR_AUDIT = (100, 1_000, 10_000, 100_000)
BASE_SEED = 68_001
MAX_RELATIVE_RATE_ERROR = 0.05


def run() -> dict[str, object]:
    witness = ridge_finite_attainability_witness()
    rational_rows: list[dict[str, object]] = []
    for denominator in DENOMINATOR_AUDIT:
        numerator, fraction, risk = nearest_rational_to_isolated(
            denominator,
            witness.isolated_fraction,
        )
        rational_rows.append(
            {
                "denominator": denominator,
                "numerator": numerator,
                "nearest_fraction": fraction,
                "distance_to_isolated": abs(
                    fraction - witness.isolated_fraction
                ),
                "reader_risk": risk,
                "risk_threshold": witness.risk_threshold,
                "risk_excess": risk - witness.risk_threshold,
                "reader_safe": risk <= witness.risk_threshold,
            }
        )

    simulation_rows: list[dict[str, object]] = []
    for index, (boundary, repeats) in enumerate(
        zip(LOG_BOUNDARIES, REPEATS, strict=True)
    ):
        seed = BASE_SEED + index
        print(
            f"N68 L={boundary:g} repeats={repeats} seed={seed}",
            flush=True,
        )
        summary = simulate_attainable_block_sprt(
            boundary,
            repeats,
            seed,
        )
        row = dict(summary.__dict__)
        row["five_se_normalized_lower"] = (
            summary.mean_queries
            - 5.0 * summary.query_standard_error
        ) / boundary
        row["five_se_normalized_upper"] = (
            summary.mean_queries
            + 5.0 * summary.query_standard_error
        ) / boundary
        simulation_rows.append(row)

    gates = {
        "stationary_polynomial_irreducible_mod_17": (
            witness.isolated_point_is_irrational
            and witness.modulo_17_roots == ()
        ),
        "isolated_stationary_residual_below_1e_minus_7": (
            witness.stationary_residual < 1e-7
        ),
        "all_audited_nearest_rationals_are_unsafe": all(
            not bool(row["reader_safe"]) and float(row["risk_excess"]) > 0.0
            for row in rational_rows
        ),
        "strict_characteristic_time_inflation_above_3": (
            witness.characteristic_time_inflation > 3.0
        ),
        "all_block_checkpoints_are_reader_safe": all(
            bool(row["terminal_reader_safe"]) for row in simulation_rows
        ),
        "all_block_allocations_lie_in_attainable_component": all(
            float(row["first_action_fraction"])
            >= witness.attainable_component_left
            for row in simulation_rows
        ),
        "all_rate_errors_below_5_percent": all(
            float(row["relative_rate_error"]) <= MAX_RELATIVE_RATE_ERROR
            for row in simulation_rows
        ),
        "largest_boundary_rate_closer_to_attainable_than_population": (
            abs(
                float(simulation_rows[-1]["normalized_mean_queries"])
                - 1.0 / witness.finitely_attainable_information
            )
            < abs(
                float(simulation_rows[-1]["normalized_mean_queries"])
                - 1.0 / witness.population_viable_information
            )
        ),
        "zero_observed_identification_errors_descriptive_only": all(
            int(row["identification_error_count"]) == 0
            for row in simulation_rows
        ),
    }
    passed = all(gates.values())
    return {
        "schema_version": 1,
        "status": (
            "PASS_N68_FINITE_ATTAINABILITY"
            if passed
            else "FAIL_N68_FINITE_ATTAINABILITY"
        ),
        "locked_protocol": {
            "preregistration": (
                "analysis/n68_finite_attainability_preregister_20260716.md"
            ),
            "log_boundaries": LOG_BOUNDARIES,
            "repeats": REPEATS,
            "denominator_audit": DENOMINATOR_AUDIT,
            "base_seed": BASE_SEED,
            "maximum_relative_rate_error": MAX_RELATIVE_RATE_ERROR,
            "low_channel_error": 0.20,
            "high_channel_error": 0.05,
        },
        "witness": dict(witness.__dict__),
        "rational_rows": rational_rows,
        "simulation_rows": simulation_rows,
        "gates": gates,
        "scope": [
            "Local synthetic two-environment complete-record experiment.",
            "Deterministic bounded correction responses make terminal ridge risk an exact function of finite action counts.",
            "The arithmetic witness is a theorem falsifier for unrestricted population-mixture optimization, not a prevalence claim.",
            "Ville's inequality, not zero Monte Carlo errors, controls identification error.",
            "No N54 artifact, server output, empirical cache, or fresh external label is used.",
        ],
    }


def write_outputs(payload: dict[str, object]) -> None:
    analysis = ROOT / "analysis"
    stem = "n68_finite_attainability_20260716"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    rational_rows = payload["rational_rows"]
    simulation_rows = payload["simulation_rows"]
    assert isinstance(rational_rows, list)
    assert isinstance(simulation_rows, list)
    _write_csv(analysis / f"{stem}_rational_grid.csv", rational_rows)
    _write_csv(analysis / f"{stem}_simulation.csv", simulation_rows)

    witness = payload["witness"]
    gates = payload["gates"]
    assert isinstance(witness, dict)
    assert isinstance(gates, dict)
    lines = [
        "# N68 Finite-Terminal Attainability Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "The protocol was locked before the formal run in",
        "`analysis/n68_finite_attainability_preregister_20260716.md`.",
        "This gate tests a theorem-level obstruction: finite stopped action",
        "frequencies are rational, whereas population optimization ranges over",
        "the full simplex.",
        "",
        "## Exact Witness",
        "",
        "| Quantity | Value |",
        "|---|---:|",
        f"| Isolated viable fraction | {witness['isolated_fraction']:.15f} |",
        f"| Reader threshold | {witness['risk_threshold']:.15f} |",
        f"| Attainable component left edge | {witness['attainable_component_left']:.15f} |",
        f"| Population viable information | {witness['population_viable_information']:.9f} |",
        f"| Finitely attainable information | {witness['finitely_attainable_information']:.9f} |",
        f"| Characteristic-time inflation | {witness['characteristic_time_inflation']:.6f}x |",
        "",
        "The stationary cubic reduces modulo 17 to",
        "`q^3 + 3 q^2 + 13 q + 2`, which has no root in `F_17`.",
        "It is therefore irreducible over the rationals; the isolated root is",
        "irrational and no finite action-count ratio can equal it.",
        "",
        "## Nearest Finite Allocations",
        "",
        "| Denominator | Nearest q | Distance | Risk excess | Safe |",
        "|---:|---:|---:|---:|---|",
    ]
    for row in rational_rows:
        lines.append(
            "| {denominator} | {nearest_fraction:.10f} | "
            "{distance_to_isolated:.3e} | {risk_excess:.3e} | "
            "{reader_safe} |".format(**row)
        )
    lines.extend(
        [
            "",
            "## Safe Block-SPRT",
            "",
            "| L | Repeats | Block | q | Risk | E[tau]/L | 1/I(q) | Relative error | ID errors |",
            "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in simulation_rows:
        lines.append(
            "| {log_boundary:.0f} | {repeats} | {block_size} | "
            "{first_action_fraction:.9f} | {terminal_reader_risk:.9f} | "
            "{normalized_mean_queries:.6f} | "
            "{asymptotic_normalized_queries:.6f} | "
            "{relative_rate_error:.4f} | "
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
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The naive population optimum is reader-safe as a real-valued",
            "mixture but cannot be the empirical frequency of any finite",
            "stopped experiment. The safe block test instead approaches the",
            "right viable component and matches its information coefficient.",
            "This establishes a finite-attainability correction to the general",
            "reader interface; it does not alter the paired linear theorem,",
            "whose viable interval is rationally dense.",
            "",
            "Observed identification errors are descriptive only. The",
            "two-sided likelihood-ratio martingale gives the analytic",
            "`exp(-L)` error guarantee even when inspected only at block",
            "checkpoints.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n68_finite_attainability_gate.py",
            "python -m pytest src/test_finite_attainability.py -q",
            "```",
        ]
    )
    (analysis / f"{stem}.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main(argv: Sequence[str] | None = None) -> int:
    del argv
    payload = run()
    write_outputs(payload)
    print(json.dumps({"status": payload["status"]}))
    return 0 if payload["status"] == "PASS_N68_FINITE_ATTAINABILITY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
