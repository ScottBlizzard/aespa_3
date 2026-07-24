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

from component_sticky_reader import (  # noqa: E402
    reader_component_geometry,
    simulate_adaptive_component_sprt,
    simulate_oracle_averaging_policies,
)


LOG_BOUNDARIES = (10.0, 30.0, 100.0, 300.0, 1_000.0)
REPEATS = (20_000, 15_000, 10_000, 6_000, 3_000)
PART_A_BASE_SEED = 69_501
PART_B_BASE_SEED = 69_601
PART_A_POLICIES = (
    "alternating_oracle",
    "iid_oracle",
    "sticky_left",
    "sticky_right",
)
PART_B_POLICIES = (
    "component_id_only",
    "component_joint",
    "oracle_joint",
)
RISK_THRESHOLD = 0.10
CORRECTION_NOISE_SCALE = 0.10


def run() -> dict[str, object]:
    geometry = reader_component_geometry(RISK_THRESHOLD)

    oracle_rows: list[dict[str, object]] = []
    for boundary_index, (boundary, repeats) in enumerate(
        zip(LOG_BOUNDARIES, REPEATS, strict=True)
    ):
        seed = PART_A_BASE_SEED + boundary_index
        print(
            f"N69-A L={boundary:g} repeats={repeats} seed={seed}",
            flush=True,
        )
        summaries = simulate_oracle_averaging_policies(
            boundary,
            repeats,
            seed,
            PART_A_POLICIES,
        )
        oracle_rows.extend(dict(summary.__dict__) for summary in summaries)

    adaptive_rows: list[dict[str, object]] = []
    for environment in (0, 1):
        for boundary_index, (boundary, repeats) in enumerate(
            zip(LOG_BOUNDARIES, REPEATS, strict=True)
        ):
            # Coupling the policies within a cell makes component_id_only and
            # component_joint identical up to the first diagnostic boundary.
            seed = PART_B_BASE_SEED + 100 * environment + boundary_index
            for policy in PART_B_POLICIES:
                print(
                    f"N69-B env={environment} L={boundary:g} "
                    f"policy={policy} repeats={repeats} seed={seed}",
                    flush=True,
                )
                summary = simulate_adaptive_component_sprt(
                    policy,
                    environment,
                    boundary,
                    repeats,
                    seed,
                    correction_noise_scale=CORRECTION_NOISE_SCALE,
                    risk_threshold=RISK_THRESHOLD,
                )
                row = dict(summary.__dict__)
                row["normalized_reader_guard_delay"] = (
                    summary.mean_reader_guard_delay / boundary
                )
                adaptive_rows.append(row)

    oracle_index = {
        (str(row["policy"]), float(row["log_boundary"])): row
        for row in oracle_rows
    }
    adaptive_index = {
        (
            str(row["policy"]),
            int(row["environment"]),
            float(row["log_boundary"]),
        ): row
        for row in adaptive_rows
    }
    endpoint = LOG_BOUNDARIES[-1]
    early = 30.0

    part_a_gates = {
        "disconnected_reader_geometry": (
            geometry.first_endpoint_risk < RISK_THRESHOLD
            and geometry.second_endpoint_risk < RISK_THRESHOLD
            and geometry.midpoint_risk > 0.90
            and geometry.left_component_right < 0.02
            and geometry.right_component_left > 0.97
        ),
        "sticky_endpoint_wilson_lower_at_least_0_998": all(
            float(oracle_index[(policy, endpoint)][
                "reader_safe_wilson_lower"
            ])
            >= 0.998
            for policy in ("sticky_left", "sticky_right")
        ),
        "averaged_oracle_wilson_upper_at_most_0_005": all(
            float(oracle_index[(policy, endpoint)][
                "reader_safe_wilson_upper"
            ])
            <= 0.005
            for policy in ("alternating_oracle", "iid_oracle")
        ),
        "alternating_fraction_between_0_49_and_0_51": all(
            0.49
            <= float(oracle_index[("alternating_oracle", boundary)][
                "mean_first_action_fraction"
            ])
            <= 0.51
            for boundary in LOG_BOUNDARIES
        ),
        "all_policies_share_identical_mean_stopping_time": all(
            max(
                float(oracle_index[(policy, boundary)]["mean_queries"])
                for policy in PART_A_POLICIES
            )
            - min(
                float(oracle_index[(policy, boundary)]["mean_queries"])
                for policy in PART_A_POLICIES
            )
            <= 1e-12
            for boundary in LOG_BOUNDARIES
        ),
        "endpoint_rate_within_0_02_of_exact_coefficient": abs(
            float(oracle_index[("alternating_oracle", endpoint)][
                "normalized_mean_queries"
            ])
            - float(oracle_index[("alternating_oracle", endpoint)][
                "asymptotic_normalized_queries"
            ])
        )
        <= 0.02,
    }

    part_b_gates = {
        "joint_policies_never_release_unsafe_reader": all(
            int(row["reader_safe_count"]) == int(row["repeats"])
            for row in adaptive_rows
            if str(row["policy"]) in {"component_joint", "oracle_joint"}
        ),
        "id_only_L30_wilson_upper_below_0_02": all(
            float(adaptive_index[("component_id_only", environment, early)][
                "reader_safe_wilson_upper"
            ])
            < 0.02
            for environment in (0, 1)
        ),
        "component_joint_L1000_wilson_lower_at_least_0_998": all(
            float(adaptive_index[("component_joint", environment, endpoint)][
                "reader_safe_wilson_lower"
            ])
            >= 0.998
            for environment in (0, 1)
        ),
        "component_joint_L1000_rate_within_2_percent": all(
            float(adaptive_index[("component_joint", environment, endpoint)][
                "relative_rate_error"
            ])
            <= 0.02
            for environment in (0, 1)
        ),
        "component_joint_L1000_ends_in_correct_component": (
            float(adaptive_index[("component_joint", 0, endpoint)][
                "mean_first_action_fraction"
            ])
            >= geometry.right_component_left
            and float(adaptive_index[("component_joint", 1, endpoint)][
                "mean_first_action_fraction"
            ])
            <= geometry.left_component_right
        ),
        "normalized_guard_delay_shrinks": all(
            float(adaptive_index[("component_joint", environment, endpoint)][
                "normalized_reader_guard_delay"
            ])
            < float(adaptive_index[("component_joint", environment, early)][
                "normalized_reader_guard_delay"
            ])
            for environment in (0, 1)
        ),
        "mean_component_switches_below_3": all(
            float(row["mean_component_switches"]) < 3.0
            for row in adaptive_rows
            if str(row["policy"]) == "component_joint"
        ),
        "endpoint_rate_closer_to_oracle_than_L30": all(
            abs(
                float(adaptive_index[("component_joint", environment, endpoint)][
                    "normalized_mean_queries"
                ])
                - float(adaptive_index[("component_joint", environment, endpoint)][
                    "oracle_normalized_queries"
                ])
            )
            < abs(
                float(adaptive_index[("component_joint", environment, early)][
                    "normalized_mean_queries"
                ])
                - float(adaptive_index[("component_joint", environment, early)][
                    "oracle_normalized_queries"
                ])
            )
            for environment in (0, 1)
        ),
    }
    gates = {"part_a": part_a_gates, "part_b": part_b_gates}
    passed = all(part_a_gates.values()) and all(part_b_gates.values())
    return {
        "schema_version": 1,
        "status": (
            "PASS_N69_COMPONENT_PERSISTENT_READER"
            if passed
            else "FAIL_N69_COMPONENT_PERSISTENT_READER"
        ),
        "locked_protocol": {
            "preregistration": (
                "analysis/n69_component_persistent_preregister_20260716.md"
            ),
            "log_boundaries": LOG_BOUNDARIES,
            "repeats": REPEATS,
            "part_a_base_seed": PART_A_BASE_SEED,
            "part_b_base_seed": PART_B_BASE_SEED,
            "part_a_policies": PART_A_POLICIES,
            "part_b_policies": PART_B_POLICIES,
            "risk_threshold": RISK_THRESHOLD,
            "correction_noise_scale": CORRECTION_NOISE_SCALE,
            "wilson_confidence_level": 0.95,
        },
        "geometry": dict(geometry.__dict__),
        "oracle_averaging_rows": oracle_rows,
        "adaptive_rows": adaptive_rows,
        "gates": gates,
        "scope": [
            "Local synthetic two-environment complete-record experiment.",
            "Part A isolates unsafe averaging of valid oracle components in a single-answer problem.",
            "Part B evaluates a full-record release guard after adaptive component transitions.",
            "Ville's inequality, not Monte Carlo errors, controls identification error.",
            "No N54 artifact, server output, empirical cache, or fresh external label is used.",
        ],
    }


def write_outputs(payload: dict[str, object]) -> None:
    analysis = ROOT / "analysis"
    stem = "n69_component_persistent_reader_20260716"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    oracle_rows = payload["oracle_averaging_rows"]
    adaptive_rows = payload["adaptive_rows"]
    gates = payload["gates"]
    geometry = payload["geometry"]
    assert isinstance(oracle_rows, list)
    assert isinstance(adaptive_rows, list)
    assert isinstance(gates, dict)
    assert isinstance(geometry, dict)
    _write_csv(analysis / f"{stem}_oracle_averaging.csv", oracle_rows)
    _write_csv(analysis / f"{stem}_adaptive.csv", adaptive_rows)

    lines = [
        "# N69 Component-Persistent Reader Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "The protocol was locked before the formal run in",
        "`analysis/n69_component_persistent_preregister_20260716.md`.",
        "",
        "## Part A: Single-Answer Oracle Averaging",
        "",
        "The diagnostic information is identical for both actions, so both",
        "reader-safe endpoint allocations are global oracles. Alternating or",
        "randomly averaging these valid oracle outputs targets the unsafe gap.",
        "",
        "| Reader geometry | Value |",
        "|---|---:|",
        f"| Left component right edge | {geometry['left_component_right']:.10f} |",
        f"| Right component left edge | {geometry['right_component_left']:.10f} |",
        f"| Risk at q=0 | {geometry['second_endpoint_risk']:.6f} |",
        f"| Risk at q=1 | {geometry['first_endpoint_risk']:.6f} |",
        f"| Risk at q=1/2 | {geometry['midpoint_risk']:.6f} |",
        "",
        "| L | Policy | Repeats | Mean q1 | Reader safe (95% Wilson) | E[tau]/L | 1/I | ID errors |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in oracle_rows:
        lines.append(
            "| {log_boundary:.0f} | {policy} | {repeats} | "
            "{mean_first_action_fraction:.6f} | "
            "{reader_safe_probability:.4f} "
            "[{reader_safe_wilson_lower:.4f}, "
            "{reader_safe_wilson_upper:.4f}] | "
            "{normalized_mean_queries:.6f} | "
            "{asymptotic_normalized_queries:.6f} | "
            "{identification_error_count} |".format(**row)
        )

    lines.extend(
        [
            "",
            "## Part B: Adaptive Component Persistence",
            "",
            "The two environments prefer opposite reader components. The",
            "ID-only control can cross the likelihood boundary while the",
            "retained warm-up and transition records still make the reader",
            "unsafe; the joint policy waits for direct full-record safety.",
            "",
            "| Env | L | Policy | Repeats | Safe (95% Wilson) | Mean q1 | E[tau]/L | Oracle | Guard/L | Switches | ID errors |",
            "|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in adaptive_rows:
        lines.append(
            "| {environment} | {log_boundary:.0f} | {policy} | {repeats} | "
            "{reader_safe_probability:.4f} "
            "[{reader_safe_wilson_lower:.4f}, "
            "{reader_safe_wilson_upper:.4f}] | "
            "{mean_first_action_fraction:.6f} | "
            "{normalized_mean_queries:.6f} | "
            "{oracle_normalized_queries:.6f} | "
            "{normalized_reader_guard_delay:.6f} | "
            "{mean_component_switches:.3f} | "
            "{identification_error_count} |".format(**row)
        )

    lines.extend(["", "## Locked Gates", ""])
    for part, part_gates in gates.items():
        lines.extend(
            [
                f"### {str(part).replace('_', ' ').title()}",
                "",
                "| Gate | Pass |",
                "|---|---|",
            ]
        )
        assert isinstance(part_gates, dict)
        for name, passed in part_gates.items():
            lines.append(f"| `{name}` | `{passed}` |")
        lines.append("")

    lines.extend(
        [
            "## Interpretation",
            "",
            "Part A is the structural counterexample: standard averaging of",
            "valid global oracle allocations can fail once a mandatory fitted",
            "reader disconnects the single-answer oracle set. Part B shows why",
            "complete-record retention needs a release guard during component",
            "transitions, and checks that this finite delay is lower order.",
            "",
            "This evidence does not claim novelty for GLR stopping, tracking,",
            "Sticky Track-and-Stop, or constrained bandits. The candidate new",
            "object is component persistence plus a no-deletion reader guard in",
            "a single-answer problem with reader-induced disconnected oracles.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n69_component_persistent_reader.py",
            "python -m pytest src/test_component_sticky_reader.py -q",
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
    return 0 if payload["status"] == "PASS_N69_COMPONENT_PERSISTENT_READER" else 1


if __name__ == "__main__":
    raise SystemExit(main())
