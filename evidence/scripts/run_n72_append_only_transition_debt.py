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

from append_only_transition_debt import (  # noqa: E402
    deterministic_ridge_transition_audit,
    ridge_midpoint_transition_debt,
    simulate_noisy_ridge_transition,
)
from component_sticky_reader import reader_component_geometry  # noqa: E402


RETAINED_COUNTS = (20, 50, 100)
REPEATS = (8_000, 5_000, 3_000)
DIRECTIONS = ("mid_to_right", "mid_to_left")
BASE_SEED = 72_101
CORRECTION_NOISE_SCALE = 0.1
RISK_THRESHOLD = 0.1


def run() -> dict[str, object]:
    geometry = reader_component_geometry(RISK_THRESHOLD)
    debts = {
        direction: ridge_midpoint_transition_debt(
            direction,
            RISK_THRESHOLD,
        )
        for direction in DIRECTIONS
    }
    exact_rows = [
        dict(
            deterministic_ridge_transition_audit(
                direction,
                retained,
                RISK_THRESHOLD,
            ).__dict__
        )
        for retained in RETAINED_COUNTS
        for direction in DIRECTIONS
    ]

    noisy_rows: list[dict[str, object]] = []
    cell_index = 0
    for retained, repeats in zip(RETAINED_COUNTS, REPEATS, strict=True):
        for direction in DIRECTIONS:
            seed = BASE_SEED + cell_index
            cell_index += 1
            print(
                "N72 "
                f"retained={retained} direction={direction} "
                f"repeats={repeats} seed={seed}",
                flush=True,
            )
            summary = simulate_noisy_ridge_transition(
                direction,
                retained,
                repeats,
                seed,
                correction_noise_scale=CORRECTION_NOISE_SCALE,
                risk_threshold=RISK_THRESHOLD,
            )
            noisy_rows.append(dict(summary.__dict__))

    noisy_index = {
        (str(row["direction"]), int(row["retained_records"])): row
        for row in noisy_rows
    }
    right_debt = debts["mid_to_right"].new_to_retained_ratio
    left_debt = debts["mid_to_left"].new_to_retained_ratio

    gates = {
        "1_midpoint_unsafe_and_endpoints_safe": (
            geometry.midpoint_risk > RISK_THRESHOLD
            and geometry.first_endpoint_risk < RISK_THRESHOLD
            and geometry.second_endpoint_risk < RISK_THRESHOLD
        ),
        "2_predicted_integer_is_first_component_entry": all(
            bool(row["entry_in_selected_component"])
            and not bool(row["previous_in_selected_component"])
            for row in exact_rows
        ),
        "3_predicted_integer_is_first_deterministic_safe_entry": all(
            bool(row["entry_reader_safe"])
            and not bool(row["previous_reader_safe"])
            for row in exact_rows
        ),
        "4_directional_debts_exceed_locked_magnitudes": (
            right_debt > 15.0 and left_debt > 30.0
        ),
        "5_left_right_debt_ratio_in_locked_interval": (
            1.85 <= left_debt / right_debt <= 1.95
        ),
        "6_no_repetition_hits_locked_addition_cap": all(
            int(row["cap_hit_count"]) == 0 for row in noisy_rows
        ),
        "7_every_release_is_aligned_and_reader_safe": all(
            int(row["released_count"]) == int(row["repeats"])
            and int(row["release_alignment_violation_count"]) == 0
            and int(row["release_risk_violation_count"]) == 0
            and float(row["maximum_release_reader_risk"])
            <= RISK_THRESHOLD
            for row in noisy_rows
        ),
        "8_every_release_respects_structural_minimum": all(
            int(row["structural_lower_bound_count"])
            == int(row["repeats"])
            and int(row["minimum_additions"])
            >= int(row["structural_minimum_additions"])
            for row in noisy_rows
        ),
        "9_n100_reader_only_excess_below_15_percent": all(
            float(noisy_index[(direction, 100)][
                "relative_reader_only_excess"
            ])
            < 0.15
            for direction in DIRECTIONS
        ),
        "10_relative_excess_decreases_from_n20_to_n100": all(
            float(noisy_index[(direction, 100)][
                "relative_reader_only_excess"
            ])
            < float(noisy_index[(direction, 20)][
                "relative_reader_only_excess"
            ])
            for direction in DIRECTIONS
        ),
        "11_n100_mean_left_right_release_ratio_in_locked_interval": (
            1.70
            <= float(noisy_index[("mid_to_left", 100)]["mean_additions"])
            / float(noisy_index[("mid_to_right", 100)]["mean_additions"])
            <= 2.10
        ),
        "12_relative_monte_carlo_se_below_1_percent": all(
            float(row["relative_monte_carlo_standard_error"]) < 0.01
            for row in noisy_rows
        ),
    }
    passed = all(gates.values())

    return {
        "schema_version": 1,
        "status": (
            "PASS_N72_APPEND_ONLY_TRANSITION_DEBT"
            if passed
            else "FAIL_N72_APPEND_ONLY_TRANSITION_DEBT"
        ),
        "locked_protocol": {
            "preregistration": (
                "analysis/n72_append_only_transition_debt_preregister_20260716.md"
            ),
            "retained_counts": RETAINED_COUNTS,
            "repeats": REPEATS,
            "directions": DIRECTIONS,
            "base_seed": BASE_SEED,
            "seed_rule": "base_seed plus row-major cell index",
            "correction_noise_scale": CORRECTION_NOISE_SCALE,
            "risk_threshold": RISK_THRESHOLD,
            "addition_cap_rule": "ceil(2 * structural_minimum + 500)",
        },
        "geometry": dict(geometry.__dict__),
        "point_debts": {
            direction: dict(debt.__dict__)
            for direction, debt in debts.items()
        },
        "exact_rows": exact_rows,
        "noisy_rows": noisy_rows,
        "gates": gates,
        "scope": [
            "The mixture coefficient is classical; N72 tests its append-only reader-transition consequence.",
            "Debt is directional to a selected reader component, not a lower bound when any component may be selected.",
            "Part B is a controlled synthetic transition experiment and not untouched confirmation of N69.",
            "No N54 artifact, server output, empirical cache, or fresh external label is used.",
        ],
    }


def write_outputs(payload: dict[str, object]) -> None:
    analysis = ROOT / "analysis"
    stem = "n72_append_only_transition_debt_20260716"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    exact_rows = payload["exact_rows"]
    noisy_rows = payload["noisy_rows"]
    gates = payload["gates"]
    geometry = payload["geometry"]
    point_debts = payload["point_debts"]
    assert isinstance(exact_rows, list)
    assert isinstance(noisy_rows, list)
    assert isinstance(gates, dict)
    assert isinstance(geometry, dict)
    assert isinstance(point_debts, dict)
    _write_csv(analysis / f"{stem}_exact.csv", exact_rows)
    _write_csv(analysis / f"{stem}_noisy.csv", noisy_rows)

    right = point_debts["mid_to_right"]
    left = point_debts["mid_to_left"]
    lines = [
        "# N72 Append-Only Transition Debt",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "The protocol and all 12 gates were locked before the formal run in",
        "`analysis/n72_append_only_transition_debt_preregister_20260716.md`.",
        "",
        "## Directional Geometry",
        "",
        "| Quantity | Value |",
        "|---|---:|",
        f"| Left component right edge | {geometry['left_component_right']:.12f} |",
        f"| Right component left edge | {geometry['right_component_left']:.12f} |",
        f"| Midpoint to right debt | {right['new_to_retained_ratio']:.9f} |",
        f"| Midpoint to left debt | {left['new_to_retained_ratio']:.9f} |",
        f"| Left/right debt ratio | {left['new_to_retained_ratio'] / right['new_to_retained_ratio']:.9f} |",
        "",
        "## Exact Integer Audit",
        "",
        "| n old | Direction | Real debt | First integer | q before | q at entry | Risk before | Risk at entry |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in exact_rows:
        lines.append(
            "| {retained_records} | {direction} | {exact_real_additions:.6f} | "
            "{predicted_minimum_additions} | "
            "{previous_first_action_fraction:.9f} | "
            "{entry_first_action_fraction:.9f} | "
            "{previous_reader_risk:.9f} | {entry_reader_risk:.9f} |".format(
                **row
            )
        )

    lines.extend(
        [
            "",
            "## Noisy Full-Record Release Audit",
            "",
            "| n old | Direction | Repeats | Structural | Mean release | Relative excess | MC SE / mean | Cap hits |",
            "|---:|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in noisy_rows:
        lines.append(
            "| {retained_records} | {direction} | {repeats} | "
            "{structural_minimum_additions} | {mean_additions:.3f} | "
            "{relative_reader_only_excess:.4%} | "
            "{relative_monte_carlo_standard_error:.4%} | "
            "{cap_hit_count} |".format(**row)
        )

    lines.extend(["", "## Locked Gates", "", "| Gate | Pass |", "|---|---|"])
    for name, passed in gates.items():
        lines.append(f"| `{name}` | `{passed}` |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The structural count is the exact no-deletion cost of aligning",
            "the retained empirical mixture with a selected viable reader",
            "component. Direct empirical-risk evaluation can add a finite",
            "reader-only delay under noisy correction targets, but cannot",
            "release before the structural component-entry count.",
            "",
            "The coefficient itself is not presented as new: minimum mixture",
            "proportions are classical. The candidate contribution is its",
            "operational coupling to complete-record reuse, disconnected",
            "reader components, and a component-aligned release guard.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n72_append_only_transition_debt.py",
            "python -m pytest src/test_append_only_transition_debt.py -q",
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
    return 0 if payload["status"] == "PASS_N72_APPEND_ONLY_TRANSITION_DEBT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
