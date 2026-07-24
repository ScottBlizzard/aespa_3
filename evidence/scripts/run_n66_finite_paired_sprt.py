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
    simulate_paired_sprt,
)
from paired_intervention_viability import (  # noqa: E402
    natural_paired_identification_tax,
)


HIGH_ERROR = 0.05
LOW_ERROR = 0.20
RISK_THRESHOLD = 0.25
TARGET_ERRORS = (0.1, 0.03, 0.01, 0.003, 0.001, 1e-4, 1e-5, 1e-6)
REPEATS = 20000
BASE_SEED = 66001
MONTE_CARLO_ERROR_FLOOR = 10.0 / REPEATS
POLICIES = (
    ("high_only", 1.0),
    ("low_only", 0.0),
    ("viable_interior", 0.05),
)
GRID_HIGH_ERRORS = (0.02, 0.05, 0.10)
GRID_LOW_ERRORS = (0.15, 0.20, 0.30)
GRID_RISK_THRESHOLDS = (0.05, 0.10, 0.16, 0.25, 0.36, 0.64, 1.0, 2.0, 4.0)


def run() -> dict[str, object]:
    simulation_rows: list[dict[str, object]] = []
    for error_index, target_error in enumerate(TARGET_ERRORS):
        for policy_index, (policy, high_fraction) in enumerate(POLICIES):
            summary = simulate_paired_sprt(
                policy,
                target_error,
                REPEATS,
                high_fraction,
                HIGH_ERROR,
                LOW_ERROR,
                RISK_THRESHOLD,
                seed=BASE_SEED + 100 * error_index + policy_index,
            )
            row = dict(summary.__dict__)
            tolerance = (
                5.0 * summary.identification_error_standard_error
                + 1.0 / REPEATS
            )
            monte_carlo_sanity = (
                summary.observed_identification_error
                <= target_error + tolerance
                if target_error >= MONTE_CARLO_ERROR_FLOOR
                else None
            )
            row["analytic_ville_error_guarantee"] = True
            row["monte_carlo_error_sanity"] = monte_carlo_sanity
            row["error_assurance"] = (
                "ville_and_monte_carlo"
                if monte_carlo_sanity is not None
                else "ville_only_monte_carlo_underpowered"
            )
            simulation_rows.append(row)

    grid_rows: list[dict[str, object]] = []
    for high_error in GRID_HIGH_ERRORS:
        for low_error in GRID_LOW_ERRORS:
            for risk_threshold in GRID_RISK_THRESHOLDS:
                try:
                    result = natural_paired_identification_tax(
                        high_error, low_error, risk_threshold
                    )
                except ValueError:
                    grid_rows.append(
                        {
                            "high_error": high_error,
                            "low_error": low_error,
                            "risk_threshold": risk_threshold,
                            "regime": "infeasible",
                            "high_fraction": None,
                            "viable_information_rate": None,
                            "ordinary_information_rate": (
                                paired_information_drift(
                                    1.0, high_error, low_error
                                )
                            ),
                            "characteristic_time_inflation": None,
                        }
                    )
                    continue
                if math.isclose(result.high_fraction, 1.0, abs_tol=1e-12):
                    regime = "no_tax"
                else:
                    regime = "strict_tax"
                grid_rows.append(
                    {
                        "high_error": high_error,
                        "low_error": low_error,
                        "risk_threshold": risk_threshold,
                        "regime": regime,
                        "high_fraction": result.high_fraction,
                        "viable_information_rate": result.viable_information_rate,
                        "ordinary_information_rate": result.ordinary_information_rate,
                        "characteristic_time_inflation": (
                            result.characteristic_time_inflation
                        ),
                    }
                )

    regimes = {
        name: sum(row["regime"] == name for row in grid_rows)
        for name in ("infeasible", "strict_tax", "no_tax")
    }
    last_rows = {
        row["policy"]: row
        for row in simulation_rows
        if row["target_error"] == TARGET_ERRORS[-1]
    }
    passed = (
        all(
            bool(row["analytic_ville_error_guarantee"])
            for row in simulation_rows
        )
        and all(
            row["monte_carlo_error_sanity"] is not False
            for row in simulation_rows
        )
        and all(bool(row["mean_within_wald_audit"]) for row in simulation_rows)
        and float(last_rows["high_only"]["mean_reader_risk"])
        > RISK_THRESHOLD
        and float(last_rows["low_only"]["mean_reader_risk"])
        + 5.0 * float(last_rows["low_only"]["reader_risk_standard_error"])
        <= RISK_THRESHOLD
        and float(last_rows["viable_interior"]["mean_reader_risk"])
        + 5.0
        * float(last_rows["viable_interior"]["reader_risk_standard_error"])
        <= RISK_THRESHOLD
        and all(
            float(row["population_reader_risk"]) <= RISK_THRESHOLD
            for row in simulation_rows
            if row["policy"] in {"low_only", "viable_interior"}
        )
        and all(
            float(row["population_reader_risk"]) > RISK_THRESHOLD
            for row in simulation_rows
            if row["policy"] == "high_only"
        )
        and all(value > 0 for value in regimes.values())
    )
    return {
        "schema_version": 2,
        "status": (
            "PASS_N66_FINITE_PAIRED_SPRT"
            if passed
            else "FAIL_N66_FINITE_PAIRED_SPRT"
        ),
        "locked_protocol": {
            "high_error": HIGH_ERROR,
            "low_error": LOW_ERROR,
            "risk_threshold": RISK_THRESHOLD,
            "target_errors": TARGET_ERRORS,
            "repeats_per_cell": REPEATS,
            "base_seed": BASE_SEED,
            "monte_carlo_error_floor": MONTE_CARLO_ERROR_FLOOR,
            "policies": POLICIES,
            "grid_high_errors": GRID_HIGH_ERRORS,
            "grid_low_errors": GRID_LOW_ERRORS,
            "grid_risk_thresholds": GRID_RISK_THRESHOLDS,
        },
        "simulation_rows": simulation_rows,
        "grid_rows": grid_rows,
        "grid_regime_counts": regimes,
        "scope": [
            "This is a local Monte Carlo illustration of the proved paired family, not an external benchmark.",
            "The viable interior mixture is fixed at q_h=0.05 before simulation.",
            "Ville's likelihood-ratio bound supplies the error guarantee at every delta; Monte Carlo error checks are reported only where at least ten errors are expected under the target rate.",
            "No server, empirical cache, N54 response, or fresh external label is used.",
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
    simulations = payload["simulation_rows"]
    grid = payload["grid_rows"]
    assert isinstance(simulations, list)
    assert isinstance(grid, list)
    _write_csv(analysis / f"{stem}_simulation.csv", simulations)
    _write_csv(analysis / f"{stem}_grid.csv", grid)

    lines = [
        "# N66 Finite Paired-SPRT Illustration",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "Locked model: `delta_h=0.05`, `delta_l=0.20`, `rho=0.25`,",
        f"with `{REPEATS}` symmetric-environment repetitions per cell.",
        "The viable interior policy fixes `q_h=0.05`; it is not tuned on the",
        "simulation output.",
        "",
        "For target errors below the Monte Carlo resolution floor, the exact",
        "Ville guarantee remains operative but the observed zero-error count is",
        "not presented as empirical validation of a rare-event probability.",
        "",
        "| Target error | Policy | q_h | Observed error | Error evidence | Mean queries | E[tau]/log(1/delta) | Mean terminal risk | Population risk | Wald audit |",
        "|---:|---|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    for row in simulations:
        lines.append(
            "| {target_error:.3g} | {policy} | {high_fraction:.3f} | "
            "{observed_identification_error:.4f} | {error_assurance} | "
            "{mean_queries:.3f} | {normalized_mean_queries:.3f} | "
            "{mean_reader_risk:.3f} | {population_reader_risk:.3f} | "
            "{mean_within_wald_audit} |".format(**row)
        )
    regimes = payload["grid_regime_counts"]
    assert isinstance(regimes, dict)
    lines.extend(
        [
            "",
            "## Locked robustness grid",
            "",
            f"- Infeasible cells: `{regimes['infeasible']}`",
            f"- Strict-tax cells: `{regimes['strict_tax']}`",
            f"- No-tax cells: `{regimes['no_tax']}`",
            "",
            "The grid crosses three high-channel errors, three low-channel",
            "errors, and nine reader thresholds. All three regimes occur, so",
            "the canonical separation is not the only feasible grid cell.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n66_finite_paired_sprt.py",
            "python -m pytest src/test_finite_paired_sprt.py -q",
            "```",
        ]
    )
    (analysis / f"{stem}.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main(argv: Sequence[str] | None = None) -> int:
    del argv
    stem = "n66_finite_paired_sprt_20260716"
    payload = run()
    write_outputs(payload, stem)
    print(json.dumps({"status": payload["status"], "stem": stem}))
    return 0 if payload["status"] == "PASS_N66_FINITE_PAIRED_SPRT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
