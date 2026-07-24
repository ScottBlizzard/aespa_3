from __future__ import annotations

from dataclasses import asdict
import csv
import json
import math
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from component_sticky_reader import (  # noqa: E402
    diagnostic_information,
    reader_component_geometry,
)
from finite_attainability import ridge_risk_closed_form  # noqa: E402
from ledger_release_completion import (  # noqa: E402
    IntervalComponent,
    choose_completion_plan,
    dense_interval_completion_plan,
    find_component_crossover,
    interval_completion_plan,
    simulate_ridge_candidate_completion,
)


ANALYSIS = ROOT / "analysis"
JSON_PATH = ANALYSIS / "n74_release_completion_20260716.json"
REPORT_PATH = ANALYSIS / "n74_release_completion_20260716.md"
EXACT_CSV_PATH = ANALYSIS / "n74_release_completion_20260716_exact.csv"
NOISY_CSV_PATH = ANALYSIS / "n74_release_completion_20260716_noisy.csv"

BOUNDARIES = (100.0, 1000.0, 4000.0, 4500.0, 10_000.0, 12_000.0)
REPEATS = (4000, 4000, 3000, 3000, 2000, 2000)
BASE_SEED = 74_101
RETAINED_FIRST = 95
RETAINED_SECOND = 5
RETAINED_TOTAL = RETAINED_FIRST + RETAINED_SECOND
RETAINED_FRACTION = RETAINED_FIRST / RETAINED_TOTAL
ENVIRONMENT = 1
RISK_THRESHOLD = 0.1
CORRECTION_NOISE_SCALE = 0.1
DENSE_GRID_SIZE = 300_001


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"cannot write empty CSV: {path}")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _find(
    rows: list[dict[str, object]], component: str, boundary: float
) -> dict[str, object]:
    matches = [
        row
        for row in rows
        if row["component"] == component
        and float(row["log_boundary"]) == float(boundary)
    ]
    if len(matches) != 1:
        raise AssertionError(
            f"expected one {component}, L={boundary:g} row; got {len(matches)}"
        )
    return matches[0]


def run() -> dict[str, object]:
    geometry = reader_component_geometry(RISK_THRESHOLD)
    components = (
        IntervalComponent("left", 0.0, geometry.left_component_right),
        IntervalComponent("right", geometry.right_component_left, 1.0),
    )
    information = (
        diagnostic_information(ENVIRONMENT, 0),
        diagnostic_information(ENVIRONMENT, 1),
    )
    crossover = find_component_crossover(
        RETAINED_TOTAL,
        RETAINED_FRACTION,
        components[0],
        components[1],
        information,
        4000.0,
        4500.0,
    )

    exact_rows: list[dict[str, object]] = []
    plans_by_cell = {}
    selected_by_boundary: dict[float, str] = {}
    for boundary in BOUNDARIES:
        plans = []
        for component in components:
            plan = interval_completion_plan(
                RETAINED_TOTAL,
                RETAINED_FRACTION,
                component,
                boundary,
                information,
            )
            dense = dense_interval_completion_plan(
                RETAINED_TOTAL,
                RETAINED_FRACTION,
                component,
                boundary,
                information,
                grid_size=DENSE_GRID_SIZE,
            )
            plans.append(plan)
            plans_by_cell[(component.name, boundary)] = plan
            relative_error = abs(
                plan.terminal_records - dense.terminal_records
            ) / plan.terminal_records
            exact_rows.append(
                {
                    "component": component.name,
                    "log_boundary": boundary,
                    "target_first_action_fraction": plan.target_first_action_fraction,
                    "terminal_records": plan.terminal_records,
                    "added_records": plan.added_records,
                    "retention_terminal_records": plan.retention_terminal_records,
                    "information_terminal_records": plan.information_terminal_records,
                    "binding_constraint": plan.binding_constraint,
                    "dense_target_first_action_fraction": dense.target_first_action_fraction,
                    "dense_terminal_records": dense.terminal_records,
                    "dense_relative_error": relative_error,
                    "selected_by_information_only": component.name == "left",
                    "selected_by_debt_only": component.name == "right",
                    "selected_by_completion": False,
                }
            )
        selected = choose_completion_plan(plans)
        selected_by_boundary[boundary] = selected.component
        for row in exact_rows:
            if (
                float(row["log_boundary"]) == boundary
                and row["component"] == selected.component
            ):
                row["selected_by_completion"] = True

    noisy_rows: list[dict[str, object]] = []
    for boundary_index, (boundary, repeats) in enumerate(zip(BOUNDARIES, REPEATS)):
        for component_index, component in enumerate(components):
            plan = plans_by_cell[(component.name, boundary)]
            maximum_additions = int(
                math.ceil(2.5 * max(plan.added_records, 1.0) + 2000.0)
            )
            seed = BASE_SEED + 10 * boundary_index + component_index
            print(
                f"N74 L={boundary:g} component={component.name} "
                f"repeats={repeats} cap={maximum_additions}",
                flush=True,
            )
            summary = simulate_ridge_candidate_completion(
                plan,
                component,
                log_boundary=boundary,
                repeats=repeats,
                seed=seed,
                maximum_additions=maximum_additions,
                retained_first_action_count=RETAINED_FIRST,
                retained_second_action_count=RETAINED_SECOND,
                environment=ENVIRONMENT,
                risk_threshold=RISK_THRESHOLD,
                correction_noise_scale=CORRECTION_NOISE_SCALE,
            )
            row = asdict(summary)
            row["selected_by_information_only"] = component.name == "left"
            row["selected_by_debt_only"] = component.name == "right"
            row["selected_by_completion"] = (
                selected_by_boundary[boundary] == component.name
            )
            noisy_rows.append(row)

    completion_rows: list[dict[str, object]] = []
    for boundary in BOUNDARIES:
        selected_component = selected_by_boundary[boundary]
        alternative_component = "right" if selected_component == "left" else "left"
        selected_exact = _find(exact_rows, selected_component, boundary)
        selected_noisy = _find(noisy_rows, selected_component, boundary)
        alternative_noisy = _find(noisy_rows, alternative_component, boundary)
        observed_minimum = min(
            float(selected_noisy["mean_additions"]),
            float(alternative_noisy["mean_additions"]),
        )
        completion_rows.append(
            {
                "log_boundary": boundary,
                "selected_component": selected_component,
                "analytic_added_records": float(selected_exact["added_records"]),
                "mean_additions": float(selected_noisy["mean_additions"]),
                "alternative_component": alternative_component,
                "alternative_mean_additions": float(
                    alternative_noisy["mean_additions"]
                ),
                "observed_lower_envelope_mean": observed_minimum,
                "matches_observed_lower_envelope": math.isclose(
                    float(selected_noisy["mean_additions"]),
                    observed_minimum,
                    rel_tol=0.0,
                    abs_tol=0.0,
                ),
            }
        )

    low_left_exact = _find(exact_rows, "left", 100.0)
    low_right_exact = _find(exact_rows, "right", 100.0)
    low_left_noisy = _find(noisy_rows, "left", 100.0)
    low_right_noisy = _find(noisy_rows, "right", 100.0)

    high_exact_ratios = {}
    high_noisy_ratios = {}
    for boundary in (10_000.0, 12_000.0):
        left_exact = _find(exact_rows, "left", boundary)
        right_exact = _find(exact_rows, "right", boundary)
        left_noisy = _find(noisy_rows, "left", boundary)
        right_noisy = _find(noisy_rows, "right", boundary)
        high_exact_ratios[str(int(boundary))] = (
            float(right_exact["added_records"])
            / float(left_exact["added_records"])
        )
        high_noisy_ratios[str(int(boundary))] = (
            float(right_noisy["mean_additions"])
            / float(left_noisy["mean_additions"])
        )

    gates = {
        "1_retained_ledger_unsafe_and_components_safe": (
            not components[0].contains(RETAINED_FRACTION)
            and not components[1].contains(RETAINED_FRACTION)
            and ridge_risk_closed_form(RETAINED_FRACTION) > RISK_THRESHOLD
            and geometry.first_endpoint_risk <= RISK_THRESHOLD
            and geometry.second_endpoint_risk <= RISK_THRESHOLD
        ),
        "2_analytic_plans_match_dense_grid": all(
            float(row["dense_relative_error"]) <= 2e-5 for row in exact_rows
        ),
        "3_crossover_in_locked_interval": 4200.0 <= crossover <= 4225.0,
        "4_completion_selector_reverses_at_locked_boundary": all(
            selected_by_boundary[boundary] == (
                "right" if boundary <= 4000.0 else "left"
            )
            for boundary in BOUNDARIES
        ),
        "5_low_boundary_information_only_exact_penalty_at_least_50x": (
            float(low_left_exact["added_records"])
            / float(low_right_exact["added_records"])
            >= 50.0
        ),
        "6_high_boundary_debt_only_exact_penalty_at_least_2x": all(
            value >= 2.0 for value in high_exact_ratios.values()
        ),
        "7_no_path_hits_locked_cap": all(
            int(row["cap_hit_count"]) == 0 for row in noisy_rows
        ),
        "8_every_release_is_aligned_and_reader_safe": all(
            int(row["released_count"]) == int(row["repeats"])
            and int(row["alignment_violation_count"]) == 0
            and int(row["release_risk_violation_count"]) == 0
            and float(row["maximum_release_reader_risk"])
            <= RISK_THRESHOLD + 1e-12
            for row in noisy_rows
        ),
        "9_stochastic_means_track_analytic_plans": all(
            abs(float(row["mean_additions"]) - float(row["predicted_additions"]))
            <= max(0.05 * float(row["predicted_additions"]), 25.0)
            for row in noisy_rows
        ),
        "10_completion_aware_matches_observed_lower_envelope": all(
            bool(row["matches_observed_lower_envelope"])
            for row in completion_rows
        ),
        "11_low_boundary_stochastic_information_penalty_at_least_25x": (
            float(low_left_noisy["mean_additions"])
            / float(low_right_noisy["mean_additions"])
            >= 25.0
        ),
        "12_high_boundary_stochastic_debt_penalty_at_least_1_8x": all(
            value >= 1.8 for value in high_noisy_ratios.values()
        ),
        "13_relative_monte_carlo_se_below_1_percent": all(
            float(row["relative_monte_carlo_standard_error"]) < 0.01
            for row in noisy_rows
        ),
    }
    passed = all(gates.values())
    return {
        "schema_version": 1,
        "status": (
            "PASS_N74_LEDGER_CONDITIONED_RELEASE_COMPLETION"
            if passed
            else "FAIL_N74_LEDGER_CONDITIONED_RELEASE_COMPLETION"
        ),
        "locked_protocol": {
            "preregistration": "analysis/n74_release_completion_preregister_20260716.md",
            "environment": ENVIRONMENT,
            "risk_threshold": RISK_THRESHOLD,
            "retained_first_action_count": RETAINED_FIRST,
            "retained_second_action_count": RETAINED_SECOND,
            "retained_first_action_fraction": RETAINED_FRACTION,
            "correction_noise_scale": CORRECTION_NOISE_SCALE,
            "boundaries": list(BOUNDARIES),
            "repeats": list(REPEATS),
            "base_seed": BASE_SEED,
            "seed_rule": "base_seed plus 10*boundary_index plus component_index",
            "component_index": {"left": 0, "right": 1},
            "cap_rule": "ceil(2.5 * max(predicted additions, 1) + 2000)",
            "dense_grid_size": DENSE_GRID_SIZE,
        },
        "geometry": {
            "left_component_right": geometry.left_component_right,
            "right_component_left": geometry.right_component_left,
            "retained_population_risk": ridge_risk_closed_form(
                RETAINED_FRACTION
            ),
            "first_endpoint_risk": geometry.first_endpoint_risk,
            "second_endpoint_risk": geometry.second_endpoint_risk,
        },
        "action_information": {
            "first": information[0],
            "second": information[1],
        },
        "crossover_log_boundary": crossover,
        "exact_rows": exact_rows,
        "noisy_rows": noisy_rows,
        "completion_rows": completion_rows,
        "diagnostic_ratios": {
            "l100_information_only_to_completion_exact": (
                float(low_left_exact["added_records"])
                / float(low_right_exact["added_records"])
            ),
            "l100_information_only_to_completion_noisy": (
                float(low_left_noisy["mean_additions"])
                / float(low_right_noisy["mean_additions"])
            ),
            "high_debt_only_to_completion_exact": high_exact_ratios,
            "high_debt_only_to_completion_noisy": high_noisy_ratios,
        },
        "gates": gates,
        "scope": [
            "The exact formula is for divisible deterministic KL completion.",
            "The stochastic experiment is candidate-conditioned and does not replace Ville error control.",
            "Components, diagnostic rates, and the ledger certificate are supplied interfaces.",
            "N74 is a controlled ridge witness, not a benchmark or prevalence claim.",
        ],
    }


def write_outputs(payload: dict[str, object]) -> None:
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    exact_rows = payload["exact_rows"]
    noisy_rows = payload["noisy_rows"]
    completion_rows = payload["completion_rows"]
    gates = payload["gates"]
    ratios = payload["diagnostic_ratios"]
    assert isinstance(exact_rows, list)
    assert isinstance(noisy_rows, list)
    assert isinstance(completion_rows, list)
    assert isinstance(gates, dict)
    assert isinstance(ratios, dict)
    _write_csv(EXACT_CSV_PATH, exact_rows)
    _write_csv(NOISY_CSV_PATH, noisy_rows)

    lines = [
        "# N74 Ledger-Conditioned Release Completion",
        "",
        f"Status: {payload['status']}",
        "",
        "## Frozen result",
        "",
        f"- Exact component crossover: `{payload['crossover_log_boundary']:.12f}`.",
        f"- At L=100, information-only / completion-aware added-mass ratio: exact `{ratios['l100_information_only_to_completion_exact']:.3f}x`, stochastic `{ratios['l100_information_only_to_completion_noisy']:.3f}x`.",
        f"- At L=10000, debt-only / completion-aware ratio: exact `{ratios['high_debt_only_to_completion_exact']['10000']:.3f}x`, stochastic `{ratios['high_debt_only_to_completion_noisy']['10000']:.3f}x`.",
        f"- At L=12000, debt-only / completion-aware ratio: exact `{ratios['high_debt_only_to_completion_exact']['12000']:.3f}x`, stochastic `{ratios['high_debt_only_to_completion_noisy']['12000']:.3f}x`.",
        "",
        "## Completion-aware lower envelope",
        "",
        "| L | Selected component | Analytic additions | Mean stochastic additions | Alternative mean |",
        "|---:|---|---:|---:|---:|",
    ]
    for row in completion_rows:
        lines.append(
            f"| {row['log_boundary']:.0f} | {row['selected_component']} | "
            f"{row['analytic_added_records']:.3f} | {row['mean_additions']:.3f} | "
            f"{row['alternative_mean_additions']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Locked gates",
            "",
        ]
    )
    for name, passed in gates.items():
        lines.append(f"- [{'x' if passed else ' '}] `{name}`")
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "The formula is exact for divisible deterministic KL completion. The stochastic study is a candidate-conditioned ridge witness with an exact retained-ledger release certificate. It is not a general expected-stopping equality, component-discovery method, or benchmark.",
            "",
        ]
    )
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    payload = run()
    write_outputs(payload)
    print(payload["status"])
    return 0 if str(payload["status"]).startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
