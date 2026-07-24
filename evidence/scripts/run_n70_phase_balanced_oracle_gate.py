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
    simulate_oracle_averaging_policies,
)


LOG_BOUNDARIES = (10.0, 30.0, 100.0, 300.0, 1_000.0)
REPEATS = (20_000, 15_000, 10_000, 6_000, 3_000)
BASE_SEED = 70_501
POLICIES = (
    "phase_balanced_oracle",
    "iid_oracle",
    "sticky_left",
    "sticky_right",
)
RISK_THRESHOLD = 0.10


def run() -> dict[str, object]:
    geometry = reader_component_geometry(RISK_THRESHOLD)
    rows: list[dict[str, object]] = []
    for index, (boundary, repeats) in enumerate(
        zip(LOG_BOUNDARIES, REPEATS, strict=True)
    ):
        seed = BASE_SEED + index
        print(
            f"N70 L={boundary:g} repeats={repeats} seed={seed}",
            flush=True,
        )
        summaries = simulate_oracle_averaging_policies(
            boundary,
            repeats,
            seed,
            POLICIES,
        )
        rows.extend(dict(summary.__dict__) for summary in summaries)

    indexed = {
        (str(row["policy"]), float(row["log_boundary"])): row
        for row in rows
    }
    endpoint = LOG_BOUNDARIES[-1]
    gates = {
        "disconnected_reader_geometry": (
            geometry.first_endpoint_risk < RISK_THRESHOLD
            and geometry.second_endpoint_risk < RISK_THRESHOLD
            and geometry.midpoint_risk > 0.90
            and geometry.left_component_right < 0.02
            and geometry.right_component_left > 0.97
        ),
        "sticky_endpoint_wilson_lower_at_least_0_998": all(
            float(indexed[(policy, endpoint)]["reader_safe_wilson_lower"])
            >= 0.998
            for policy in ("sticky_left", "sticky_right")
        ),
        "averaged_oracle_wilson_upper_at_most_0_005": all(
            float(indexed[(policy, endpoint)]["reader_safe_wilson_upper"])
            <= 0.005
            for policy in ("phase_balanced_oracle", "iid_oracle")
        ),
        "phase_balanced_fraction_between_0_49_and_0_51": all(
            0.49
            <= float(indexed[("phase_balanced_oracle", boundary)][
                "mean_first_action_fraction"
            ])
            <= 0.51
            for boundary in LOG_BOUNDARIES
        ),
        "all_policies_share_identical_mean_stopping_time": all(
            max(
                float(indexed[(policy, boundary)]["mean_queries"])
                for policy in POLICIES
            )
            - min(
                float(indexed[(policy, boundary)]["mean_queries"])
                for policy in POLICIES
            )
            <= 1e-12
            for boundary in LOG_BOUNDARIES
        ),
        "endpoint_rate_within_0_02_of_exact_coefficient": abs(
            float(indexed[("phase_balanced_oracle", endpoint)][
                "normalized_mean_queries"
            ])
            - float(indexed[("phase_balanced_oracle", endpoint)][
                "asymptotic_normalized_queries"
            ])
        )
        <= 0.02,
        "phase_balanced_has_zero_safe_releases": all(
            int(indexed[("phase_balanced_oracle", boundary)][
                "reader_safe_count"
            ])
            == 0
            for boundary in LOG_BOUNDARIES
        ),
    }
    passed = all(gates.values())
    return {
        "schema_version": 1,
        "status": (
            "PASS_N70_PHASE_BALANCED_ORACLE_AVERAGING"
            if passed
            else "FAIL_N70_PHASE_BALANCED_ORACLE_AVERAGING"
        ),
        "locked_protocol": {
            "preregistration": (
                "analysis/n70_phase_balanced_oracle_preregister_20260716.md"
            ),
            "log_boundaries": LOG_BOUNDARIES,
            "repeats": REPEATS,
            "base_seed": BASE_SEED,
            "policies": POLICIES,
            "risk_threshold": RISK_THRESHOLD,
            "wilson_confidence_level": 0.95,
            "post_diagnostic_of": "N69 fixed-phase balance failure",
        },
        "geometry": dict(geometry.__dict__),
        "rows": rows,
        "gates": gates,
        "scope": [
            "Post-diagnostic robustness check; not an untouched confirmation.",
            "N69 remains formally failed and is not overwritten.",
            "Local synthetic single-answer oracle-averaging witness only.",
            "No N54 artifact, server output, empirical cache, or fresh external label is used.",
        ],
    }


def write_outputs(payload: dict[str, object]) -> None:
    analysis = ROOT / "analysis"
    stem = "n70_phase_balanced_oracle_20260716"
    analysis.mkdir(parents=True, exist_ok=True)
    (analysis / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    rows = payload["rows"]
    gates = payload["gates"]
    geometry = payload["geometry"]
    assert isinstance(rows, list)
    assert isinstance(gates, dict)
    assert isinstance(geometry, dict)
    _write_csv(analysis / f"{stem}.csv", rows)

    lines = [
        "# N70 Phase-Balanced Oracle-Averaging Gate",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "This is the preregistered post-diagnostic check defined in",
        "`analysis/n70_phase_balanced_oracle_preregister_20260716.md`.",
        "N69 remains formally failed because this run cannot retroactively",
        "repair its fixed-phase balance gate.",
        "",
        "| L | Policy | Repeats | Mean q1 | Safe (95% Wilson) | Mean risk | E[tau]/L | 1/I |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| {log_boundary:.0f} | {policy} | {repeats} | "
            "{mean_first_action_fraction:.6f} | "
            "{reader_safe_probability:.4f} "
            "[{reader_safe_wilson_lower:.4f}, "
            "{reader_safe_wilson_upper:.4f}] | "
            "{mean_reader_risk:.6f} | "
            "{normalized_mean_queries:.6f} | "
            "{asymptotic_normalized_queries:.6f} |".format(**row)
        )
    lines.extend(["", "## Locked Gates", "", "| Gate | Pass |", "|---|---|"])
    for name, passed in gates.items():
        lines.append(f"| `{name}` | `{passed}` |")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "Balancing the starting phase removes the odd-boundary allocation",
            "bias while leaving the substantive result unchanged: valid",
            "endpoint oracles remain reader-safe, but their cumulative average",
            "lies in the unsafe gap despite identical diagnostic stopping time.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/run_n70_phase_balanced_oracle_gate.py",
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
    return 0 if payload["status"] == "PASS_N70_PHASE_BALANCED_ORACLE_AVERAGING" else 1


if __name__ == "__main__":
    raise SystemExit(main())
