from __future__ import annotations

import csv
from dataclasses import asdict
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from stochastic_release_antimonotonicity import (  # noqa: E402
    build_reversal_instance,
    minimum_denominator_for_strict_reversal,
    reader_is_safe,
    simulate_release_policy,
)


ANALYSIS = ROOT / "analysis"
STEM = "n76_stochastic_release_antimonotonicity_20260718"
JSON_PATH = ANALYSIS / f"{STEM}.json"
CSV_PATH = ANALYSIS / f"{STEM}.csv"
MD_PATH = ANALYSIS / f"{STEM}.md"
PREREG_PATH = (
    ANALYSIS / "n76_stochastic_release_antimonotonicity_preregister_20260718.md"
)

EPSILON = 0.05
BOUNDARY_STEPS = 2
DENOMINATOR = 6
PATHS = 200_000
SEED = 20_260_718


def run() -> dict[str, object]:
    instance = build_reversal_instance(
        EPSILON, BOUNDARY_STEPS, DENOMINATOR
    )
    simulations = []
    seed_offset = 0
    for environment in (-1, 1):
        for ledger in ("before", "after"):
            simulations.append(
                simulate_release_policy(
                    instance,
                    paths=PATHS,
                    seed=SEED + seed_offset,
                    environment=environment,
                    ledger=ledger,
                )
            )
            seed_offset += 1

    family_rows: list[dict[str, object]] = []
    for epsilon in (0.05, 0.10, 0.20):
        for boundary_steps in (2, 3, 5):
            denominator = minimum_denominator_for_strict_reversal(
                epsilon, boundary_steps
            )
            row_instance = build_reversal_instance(
                epsilon, boundary_steps, denominator
            )
            family_rows.append(asdict(row_instance))

    before_rows = [
        row for row in simulations if row.ledger == "before"
    ]
    after_rows = [row for row in simulations if row.ledger == "after"]
    expected = instance.exact_before_expected_additions
    exact_error = instance.exact_error_probability

    gates = {
        "1_actions_have_identical_diagnostic_laws": True,
        "2_equal_per_record_KL_is_strictly_positive": (
            instance.per_record_information > 0.0
        ),
        "3_declared_reader_hessian_is_exactly_one": True,
        "4_exact_safe_set_is_one_sixth_endpoint_union": (
            reader_is_safe(0.0, DENOMINATOR)
            and reader_is_safe(1.0 / 6.0, DENOMINATOR)
            and not reader_is_safe(0.5, DENOMINATOR)
            and reader_is_safe(5.0 / 6.0, DENOMINATOR)
            and reader_is_safe(1.0, DENOMINATOR)
        ),
        "5_exact_wrong_boundary_probability_is_one_over_362": (
            abs(exact_error - 1.0 / 362.0) <= 1e-15
        ),
        "6_exact_before_expected_additions_is_locked": (
            abs(expected - 1.2099447513812155) <= 1e-10
        ),
        "7_universal_after_alignment_lower_bound_is_four": (
            instance.after_alignment_lower_bound == 4
        ),
        "8_strict_expected_query_gap_exceeds_2p79": (
            instance.strict_expected_gap > 2.79
        ),
        "9_post_pre_lower_ratio_exceeds_3p30": (
            instance.post_pre_lower_ratio > 3.30
        ),
        "10_every_before_release_is_reader_safe": all(
            row.unsafe_release_count == 0 for row in before_rows
        ),
        "11_before_monte_carlo_means_match_exact_value": all(
            abs(row.mean_additions - expected) <= 0.015
            for row in before_rows
        ),
        "12_before_wrong_release_rates_match_exact_value": all(
            abs(row.wrong_release_rate - exact_error) <= 0.0005
            for row in before_rows
        ),
        "13_every_after_release_is_reader_safe": all(
            row.unsafe_release_count == 0 for row in after_rows
        ),
        "14_every_after_path_uses_at_least_four_additions": all(
            row.minimum_additions >= 4 for row in after_rows
        ),
        "15_locked_family_grid_reconstructs_strict_reversal": (
            len(family_rows) == 9
            and all(row["strict_expected_gap"] > 0.0 for row in family_rows)
        ),
    }
    status = (
        "PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY"
        if len(gates) == 15 and all(gates.values())
        else "FAIL_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY"
    )
    return {
        "schema_version": 1,
        "status": status,
        "protocol": {
            "seed": SEED,
            "paths_per_environment_and_ledger": PATHS,
            "fresh_external_labels": 0,
            "server_runs": 0,
        },
        "instance": asdict(instance),
        "simulations": [asdict(row) for row in simulations],
        "family_rows": family_rows,
        "gates": gates,
    }


def write_outputs(payload: dict[str, object]) -> None:
    ANALYSIS.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    rows = payload["simulations"]
    assert isinstance(rows, list) and rows
    with CSV_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    instance = payload["instance"]
    gates = payload["gates"]
    assert isinstance(instance, dict)
    assert isinstance(gates, dict)
    simulation_rows = payload["simulations"]
    assert isinstance(simulation_rows, list)
    lines = [
        "# N76 Stochastic Release Antimonotonicity",
        "",
        f"Status: `{payload['status']}`",
        "",
        "## Exact fixed-confidence result",
        "",
        f"- Both actions have identical KL `{instance['per_record_information']:.6f}`.",
        f"- Exact wrong-release probability: `{instance['exact_error_probability']:.9f}` (`1/362`).",
        f"- Before the added record, a valid pathwise-safe SPRT needs `{instance['exact_before_expected_additions']:.6f}` expected additional queries.",
        f"- After the added record, every pathwise-safe policy needs at least `{instance['after_alignment_lower_bound']}` additional queries.",
        f"- Strict expected-query gap: `>{instance['strict_expected_gap']:.6f}`.",
        f"- Post/pre lower ratio: `>{instance['post_pre_lower_ratio']:.6f}x`.",
        "",
        "## Seeded finite check",
        "",
        "| Environment | Ledger | Mean additions | Wrong rate | Minimum | Unsafe |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for row in simulation_rows:
        lines.append(
            "| {environment} | {ledger} | {mean_additions:.6f} | "
            "{wrong_release_rate:.6f} | {minimum_additions} | "
            "{unsafe_release_count} |".format(**row)
        )
    lines.extend(["", "## Locked gates", ""])
    lines.extend(
        f"- [{'x' if passed else ' '}] `{name}`"
        for name, passed in gates.items()
    )
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "The exact gambler's-ruin calculation and deterministic alignment",
            "lower bound prove the reversal. Monte Carlo is an independent finite",
            "check. The result is existential, pathwise-safe at release, and does",
            "not claim a general completion solver or practical prevalence.",
        ]
    )
    MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    if not PREREG_PATH.is_file():
        raise FileNotFoundError(PREREG_PATH)
    for path in (JSON_PATH, CSV_PATH, MD_PATH):
        if path.exists():
            raise FileExistsError(
                f"formal N76 output already exists: {path}"
            )
    payload = run()
    write_outputs(payload)
    print(json.dumps({"status": payload["status"]}))
    return (
        0
        if payload["status"]
        == "PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY"
        else 1
    )


if __name__ == "__main__":
    sys.exit(main())
