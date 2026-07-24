from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
STEM = "n74_release_completion_20260716"
JSON_PATH = ANALYSIS / f"{STEM}.json"
EXACT_CSV_PATH = ANALYSIS / f"{STEM}_exact.csv"
NOISY_CSV_PATH = ANALYSIS / f"{STEM}_noisy.csv"
PREREG_PATH = ANALYSIS / "n74_release_completion_preregister_20260716.md"
COLLISION_PATH = ANALYSIS / "n74_release_completion_collision_audit_20260716.md"
THEORY_PATH = (
    ANALYSIS / "n74_ledger_conditioned_release_completion_theory_20260716.md"
)
REPORT_JSON_PATH = ANALYSIS / "n74_output_audit_20260716.json"
REPORT_MD_PATH = ANALYSIS / "n74_output_audit_20260716.md"

BOUNDARIES = (100.0, 1000.0, 4000.0, 4500.0, 10_000.0, 12_000.0)
REPEATS = (4000, 4000, 3000, 3000, 2000, 2000)
BASE_SEED = 74_101
RETAINED_FIRST = 95
RETAINED_SECOND = 5
RETAINED_TOTAL = RETAINED_FIRST + RETAINED_SECOND
RETAINED_FRACTION = RETAINED_FIRST / RETAINED_TOTAL
RISK_THRESHOLD = 0.1
NOISE_SCALE = 0.1
DENSE_GRID_SIZE = 300_001

EXPECTED_PDFS = {
    "blanchard_lee_scott_novelty_2010.pdf": (
        "24E5208492F49A787819B88C4B8FAE0EA5CF68ED5B98C5B196E9AFFD4094000A"
    ),
    "degenne_koolen_multiple_correct_answers_2019.pdf": (
        "F51DA593BA20404A4FD634B9A2F1868C5D0C745F047ED8B5F386CE110C28D518"
    ),
    "poiani_et_al_nonasymptotic_sticky_2026.pdf": (
        "595E8892477E78FB9CE2665D7F37EDD72F068ED9345613355E8843E24CDAEA4D"
    ),
    "poiani_et_al_infinite_answers_2025.pdf": (
        "AA2CB0E6A498A050B268D682B6F38FB6AA3D78D1DC21EA0F8AF862F198ADF60F"
    ),
    "wang_you_multiple_answers_nonanswerable_2026.pdf": (
        "2E9FC4741365A412130F0915137B837A0A5CC28F62A450AB734BF94B7BEAEE9E"
    ),
    "kanarios_zhang_ying_cost_aware_bai_2024.pdf": (
        "F66988048DB7D42DB3FD4F04DC4CD658B022237ED4D283B3D56B3A45430D9042"
    ),
    "mwai_et_al_switching_constraints_2025.pdf": (
        "C1788897D880A7F8133EF21830F9D33A5A463C9825EC943E1BF67F21FCA28004"
    ),
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _csv_matches_json(
    csv_rows: list[dict[str, str]], json_rows: list[dict[str, object]]
) -> bool:
    if len(csv_rows) != len(json_rows):
        return False
    for csv_row, json_row in zip(csv_rows, json_rows, strict=True):
        if set(csv_row) != set(json_row):
            return False
        for key, value in json_row.items():
            raw = csv_row[key]
            if isinstance(value, bool):
                if raw != str(value):
                    return False
            elif isinstance(value, (int, float)):
                if not math.isclose(
                    float(raw), float(value), rel_tol=1e-12, abs_tol=1e-12
                ):
                    return False
            elif raw != str(value):
                return False
    return True


def _ridge_risk(q: float) -> float:
    numerator = 100.0 * (
        40_000.0 * q**4
        - 80_000.0 * q**3
        + 39_865.0 * q**2
        + 138.0 * q
        + 5.0
    )
    denominator = (1_600.0 * q**2 - 1_660.0 * q - 101.0) ** 2
    return numerator / denominator


def _bisect_root(lower: float, upper: float, iterations: int = 120) -> float:
    left = float(lower)
    right = float(upper)
    left_value = _ridge_risk(left) - RISK_THRESHOLD
    right_value = _ridge_risk(right) - RISK_THRESHOLD
    if left_value * right_value > 0.0:
        raise AssertionError("ridge root is not bracketed")
    for _ in range(iterations):
        midpoint = 0.5 * (left + right)
        midpoint_value = _ridge_risk(midpoint) - RISK_THRESHOLD
        if left_value * midpoint_value <= 0.0:
            right = midpoint
        else:
            left = midpoint
            left_value = midpoint_value
    return 0.5 * (left + right)


def _bernoulli_kl(p: float, q: float) -> float:
    return p * math.log(p / q) + (1.0 - p) * math.log(
        (1.0 - p) / (1.0 - q)
    )


def _point_plan(
    target: float,
    boundary: float,
    information: tuple[float, float],
) -> dict[str, float | str]:
    if target <= 0.0 and RETAINED_FRACTION > 0.0:
        retention = math.inf
    elif target >= 1.0 and RETAINED_FRACTION < 1.0:
        retention = math.inf
    else:
        retention = RETAINED_TOTAL * max(
            1.0,
            RETAINED_FRACTION / target,
            (1.0 - RETAINED_FRACTION) / (1.0 - target),
        )
    rate = target * information[0] + (1.0 - target) * information[1]
    evidence = boundary / rate
    terminal = max(retention, evidence)
    if math.isclose(retention, evidence, rel_tol=1e-10, abs_tol=1e-10):
        binding = "both"
    elif retention > evidence:
        binding = "retention"
    else:
        binding = "information"
    return {
        "target": target,
        "terminal": terminal,
        "added": terminal - RETAINED_TOTAL,
        "retention": retention,
        "information": evidence,
        "binding": binding,
    }


def _interval_plan(
    lower: float,
    upper: float,
    boundary: float,
    information: tuple[float, float],
) -> dict[str, float | str]:
    q = RETAINED_FRACTION
    candidates = {lower, upper}
    if lower <= q <= upper:
        candidates.add(q)
    slope = information[0] - information[1]

    left_denominator = boundary - RETAINED_TOTAL * q * slope
    if q > 0.0 and not math.isclose(left_denominator, 0.0, abs_tol=1e-15):
        intersection = RETAINED_TOTAL * q * information[1] / left_denominator
        if lower <= intersection <= upper and intersection <= q:
            candidates.add(intersection)

    right_denominator = boundary + RETAINED_TOTAL * (1.0 - q) * slope
    if q < 1.0 and not math.isclose(right_denominator, 0.0, abs_tol=1e-15):
        intersection = (
            boundary - RETAINED_TOTAL * (1.0 - q) * information[1]
        ) / right_denominator
        if lower <= intersection <= upper and intersection >= q:
            candidates.add(intersection)

    return min(
        (_point_plan(target, boundary, information) for target in candidates),
        key=lambda plan: (float(plan["terminal"]), float(plan["target"])),
    )


def _dense_terminal(
    lower: float,
    upper: float,
    boundary: float,
    information: tuple[float, float],
) -> tuple[float, float]:
    targets = np.linspace(lower, upper, DENSE_GRID_SIZE)
    rates = targets * information[0] + (1.0 - targets) * information[1]
    with np.errstate(divide="ignore", invalid="ignore"):
        first = RETAINED_FRACTION / targets
        second = (1.0 - RETAINED_FRACTION) / (1.0 - targets)
    retention = RETAINED_TOTAL * np.maximum.reduce(
        [np.ones_like(targets), first, second]
    )
    terminals = np.maximum(retention, boundary / rates)
    index = int(np.argmin(terminals))
    return float(targets[index]), float(terminals[index])


def _find(
    rows: list[dict[str, object]], component: str, boundary: float
) -> dict[str, object]:
    matches = [
        row
        for row in rows
        if row["component"] == component
        and float(row["log_boundary"]) == boundary
    ]
    if len(matches) != 1:
        raise AssertionError(
            f"expected one {component}, L={boundary:g} row; got {len(matches)}"
        )
    return matches[0]


def _close(actual: object, expected: float, tolerance: float = 1e-9) -> bool:
    return math.isclose(
        float(actual), expected, rel_tol=0.0, abs_tol=tolerance
    )


def audit() -> dict[str, object]:
    required_paths = [
        JSON_PATH,
        EXACT_CSV_PATH,
        NOISY_CSV_PATH,
        PREREG_PATH,
        COLLISION_PATH,
        THEORY_PATH,
        ROOT / "src" / "ledger_release_completion.py",
        ROOT / "src" / "test_ledger_release_completion.py",
        ROOT / "scripts" / "run_n74_release_completion.py",
        ROOT / "papers" / "n74" / "manifest.csv",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing N74 artifacts: {missing}")

    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    exact_rows = payload["exact_rows"]
    noisy_rows = payload["noisy_rows"]
    completion_rows = payload["completion_rows"]
    formal_gates = payload["gates"]
    protocol = payload["locked_protocol"]
    exact_csv = _read_csv(EXACT_CSV_PATH)
    noisy_csv = _read_csv(NOISY_CSV_PATH)

    left = _bisect_root(0.0003392096755339964, 0.44)
    right = _bisect_root(0.44, 0.9997326872498289)
    information = (_bernoulli_kl(0.99, 0.50), _bernoulli_kl(0.50, 0.01))
    components = {"left": (0.0, left), "right": (right, 1.0)}

    checks: dict[str, bool] = {
        "formal_status_is_pass": (
            payload["status"]
            == "PASS_N74_LEDGER_CONDITIONED_RELEASE_COMPLETION"
        ),
        "exactly_13_locked_gates_all_pass": (
            len(formal_gates) == 13 and all(bool(value) for value in formal_gates.values())
        ),
        "locked_protocol_matches_preregistration": (
            int(protocol["environment"]) == 1
            and _close(protocol["risk_threshold"], RISK_THRESHOLD)
            and int(protocol["retained_first_action_count"]) == RETAINED_FIRST
            and int(protocol["retained_second_action_count"]) == RETAINED_SECOND
            and _close(protocol["retained_first_action_fraction"], RETAINED_FRACTION)
            and _close(protocol["correction_noise_scale"], NOISE_SCALE)
            and tuple(float(value) for value in protocol["boundaries"]) == BOUNDARIES
            and tuple(int(value) for value in protocol["repeats"]) == REPEATS
            and int(protocol["base_seed"]) == BASE_SEED
            and int(protocol["dense_grid_size"]) == DENSE_GRID_SIZE
            and protocol["component_index"] == {"left": 0, "right": 1}
            and protocol["seed_rule"]
            == "base_seed plus 10*boundary_index plus component_index"
            and protocol["cap_rule"]
            == "ceil(2.5 * max(predicted additions, 1) + 2000)"
        ),
        "twelve_exact_twelve_noisy_six_completion_rows": (
            len(exact_rows) == len(exact_csv) == 12
            and len(noisy_rows) == len(noisy_csv) == 12
            and len(completion_rows) == 6
        ),
        "csv_rows_match_json_rows": (
            _csv_matches_json(exact_csv, exact_rows)
            and _csv_matches_json(noisy_csv, noisy_rows)
        ),
        "preregistration_predates_all_formal_outputs": all(
            PREREG_PATH.stat().st_mtime_ns < path.stat().st_mtime_ns
            for path in (
                JSON_PATH,
                EXACT_CSV_PATH,
                NOISY_CSV_PATH,
                ANALYSIS / f"{STEM}.md",
            )
        ),
    }

    geometry = payload["geometry"]
    checks["ridge_geometry_and_information_reconstruct"] = all(
        (
            _close(geometry["left_component_right"], left, 1e-12),
            _close(geometry["right_component_left"], right, 1e-12),
            _close(geometry["retained_population_risk"], _ridge_risk(0.95), 1e-12),
            _close(geometry["first_endpoint_risk"], _ridge_risk(1.0), 1e-12),
            _close(geometry["second_endpoint_risk"], _ridge_risk(0.0), 1e-12),
            _close(payload["action_information"]["first"], information[0], 1e-12),
            _close(payload["action_information"]["second"], information[1], 1e-12),
        )
    )

    plans: dict[tuple[str, float], dict[str, float | str]] = {}
    exact_reconstruction_ok = True
    independent_dense_ok = True
    selected_by_boundary: dict[float, str] = {}
    for boundary in BOUNDARIES:
        for component, (lower, upper) in components.items():
            plan = _interval_plan(lower, upper, boundary, information)
            plans[(component, boundary)] = plan
            dense_target, dense_terminal = _dense_terminal(
                lower, upper, boundary, information
            )
            row = _find(exact_rows, component, boundary)
            exact_reconstruction_ok &= all(
                (
                    _close(row["target_first_action_fraction"], float(plan["target"]), 1e-10),
                    _close(row["terminal_records"], float(plan["terminal"]), 1e-8),
                    _close(row["added_records"], float(plan["added"]), 1e-8),
                    _close(row["retention_terminal_records"], float(plan["retention"]), 1e-8),
                    _close(row["information_terminal_records"], float(plan["information"]), 1e-8),
                    row["binding_constraint"] == plan["binding"],
                )
            )
            independent_dense_ok &= (
                abs(float(plan["terminal"]) - dense_terminal)
                / float(plan["terminal"])
                <= 2e-5
                and abs(float(row["dense_terminal_records"]) - dense_terminal)
                / float(plan["terminal"])
                <= 1e-10
                and abs(float(row["dense_target_first_action_fraction"]) - dense_target)
                <= max((upper - lower) / (DENSE_GRID_SIZE - 1), 1e-12)
            )
        selected_by_boundary[boundary] = min(
            ("left", "right"),
            key=lambda name: (
                float(plans[(name, boundary)]["terminal"]),
                name,
                float(plans[(name, boundary)]["target"]),
            ),
        )
    checks["exact_rows_reconstruct_from_frozen_formula"] = exact_reconstruction_ok
    checks["independent_dense_grid_confirms_all_plans"] = independent_dense_ok

    def difference(boundary: float) -> float:
        left_plan = _interval_plan(0.0, left, boundary, information)
        right_plan = _interval_plan(right, 1.0, boundary, information)
        return float(left_plan["terminal"]) - float(right_plan["terminal"])

    crossover_left = 4000.0
    crossover_right = 4500.0
    left_value = difference(crossover_left)
    for _ in range(120):
        midpoint = 0.5 * (crossover_left + crossover_right)
        midpoint_value = difference(midpoint)
        if left_value * midpoint_value <= 0.0:
            crossover_right = midpoint
        else:
            crossover_left = midpoint
            left_value = midpoint_value
    crossover = 0.5 * (crossover_left + crossover_right)
    checks["crossover_reconstructs_independently"] = (
        4200.0 <= crossover <= 4225.0
        and _close(payload["crossover_log_boundary"], crossover, 1e-9)
    )

    low_left_exact = _find(exact_rows, "left", 100.0)
    low_right_exact = _find(exact_rows, "right", 100.0)
    low_left_noisy = _find(noisy_rows, "left", 100.0)
    low_right_noisy = _find(noisy_rows, "right", 100.0)
    high_exact = {
        boundary: float(_find(exact_rows, "right", boundary)["added_records"])
        / float(_find(exact_rows, "left", boundary)["added_records"])
        for boundary in (10_000.0, 12_000.0)
    }
    high_noisy = {
        boundary: float(_find(noisy_rows, "right", boundary)["mean_additions"])
        / float(_find(noisy_rows, "left", boundary)["mean_additions"])
        for boundary in (10_000.0, 12_000.0)
    }

    noisy_contract_ok = True
    for boundary_index, (boundary, repeats) in enumerate(zip(BOUNDARIES, REPEATS, strict=True)):
        for component_index, component in enumerate(("left", "right")):
            row = _find(noisy_rows, component, boundary)
            plan = plans[(component, boundary)]
            expected_cap = math.ceil(2.5 * max(float(plan["added"]), 1.0) + 2000.0)
            selected = selected_by_boundary[boundary] == component
            noisy_contract_ok &= all(
                (
                    int(row["repeats"]) == repeats,
                    int(row["seed"]) == BASE_SEED + 10 * boundary_index + component_index,
                    _close(row["predicted_additions"], float(plan["added"]), 1e-8),
                    int(row["maximum_additions"]) == expected_cap,
                    int(row["released_count"]) == repeats,
                    int(row["cap_hit_count"]) == 0,
                    int(row["alignment_violation_count"]) == 0,
                    int(row["release_risk_violation_count"]) == 0,
                    float(row["maximum_release_reader_risk"]) <= RISK_THRESHOLD + 1e-12,
                    float(row["relative_monte_carlo_standard_error"]) < 0.01,
                    bool(row["selected_by_information_only"]) == (component == "left"),
                    bool(row["selected_by_debt_only"]) == (component == "right"),
                    bool(row["selected_by_completion"]) == selected,
                )
            )
    checks["all_noisy_cells_match_locked_contract"] = noisy_contract_ok

    completion_contract_ok = True
    for row in completion_rows:
        boundary = float(row["log_boundary"])
        selected = selected_by_boundary[boundary]
        alternative = "right" if selected == "left" else "left"
        selected_noisy = _find(noisy_rows, selected, boundary)
        alternative_noisy = _find(noisy_rows, alternative, boundary)
        observed_minimum = min(
            float(selected_noisy["mean_additions"]),
            float(alternative_noisy["mean_additions"]),
        )
        completion_contract_ok &= all(
            (
                row["selected_component"] == selected,
                row["alternative_component"] == alternative,
                _close(row["analytic_added_records"], float(plans[(selected, boundary)]["added"]), 1e-8),
                _close(row["mean_additions"], float(selected_noisy["mean_additions"]), 1e-12),
                _close(row["alternative_mean_additions"], float(alternative_noisy["mean_additions"]), 1e-12),
                _close(row["observed_lower_envelope_mean"], observed_minimum, 1e-12),
                bool(row["matches_observed_lower_envelope"]),
            )
        )
    checks["completion_rows_are_same_seed_lower_envelope"] = completion_contract_ok

    reconstructed_gates = {
        "1_retained_ledger_unsafe_and_components_safe": (
            not (0.0 <= RETAINED_FRACTION <= left)
            and not (right <= RETAINED_FRACTION <= 1.0)
            and _ridge_risk(RETAINED_FRACTION) > RISK_THRESHOLD
            and _ridge_risk(1.0) <= RISK_THRESHOLD
            and _ridge_risk(0.0) <= RISK_THRESHOLD
        ),
        "2_analytic_plans_match_dense_grid": independent_dense_ok,
        "3_crossover_in_locked_interval": 4200.0 <= crossover <= 4225.0,
        "4_completion_selector_reverses_at_locked_boundary": all(
            selected_by_boundary[boundary]
            == ("right" if boundary <= 4000.0 else "left")
            for boundary in BOUNDARIES
        ),
        "5_low_boundary_information_only_exact_penalty_at_least_50x": (
            float(low_left_exact["added_records"])
            / float(low_right_exact["added_records"])
            >= 50.0
        ),
        "6_high_boundary_debt_only_exact_penalty_at_least_2x": all(
            value >= 2.0 for value in high_exact.values()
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
        "10_completion_aware_matches_observed_lower_envelope": completion_contract_ok,
        "11_low_boundary_stochastic_information_penalty_at_least_25x": (
            float(low_left_noisy["mean_additions"])
            / float(low_right_noisy["mean_additions"])
            >= 25.0
        ),
        "12_high_boundary_stochastic_debt_penalty_at_least_1_8x": all(
            value >= 1.8 for value in high_noisy.values()
        ),
        "13_relative_monte_carlo_se_below_1_percent": all(
            float(row["relative_monte_carlo_standard_error"]) < 0.01
            for row in noisy_rows
        ),
    }
    checks["all_13_gates_recompute_without_simulator"] = (
        reconstructed_gates == formal_gates
        and len(reconstructed_gates) == 13
        and all(reconstructed_gates.values())
    )

    prereg_text = PREREG_PATH.read_text(encoding="utf-8")
    collision_text = COLLISION_PATH.read_text(encoding="utf-8")
    theory_text = THEORY_PATH.read_text(encoding="utf-8")
    scope = " ".join((prereg_text + collision_text + theory_text).split())
    checks["novelty_and_scope_language_remains_locked"] = all(
        phrase in scope
        for phrase in (
            "mandatory response reuse",
            "exact completion envelope",
            "no new generic sticky",
            "no stochastic equality",
            "candidate-conditioned",
            "supplied reader-safe component",
        )
    )

    manifest_path = ROOT / "papers" / "n74" / "manifest.csv"
    manifest_rows = {
        row["filename"]: row
        for row in _read_csv(manifest_path)
    }
    pdf_hashes: dict[str, str] = {}
    pdfs_ok = set(manifest_rows) == set(EXPECTED_PDFS)
    for name, expected_hash in EXPECTED_PDFS.items():
        path = ROOT / "papers" / "n74" / name
        if not path.is_file():
            pdfs_ok = False
            continue
        actual_hash = _sha256(path)
        pdf_hashes[name] = actual_hash
        pdfs_ok &= (
            actual_hash == expected_hash
            and manifest_rows[name]["sha256"] == expected_hash
            and path.read_bytes().startswith(b"%PDF-")
        )
    checks["seven_primary_pdf_hashes_and_manifest_close"] = pdfs_ok

    status = (
        "PASS_N74_OUTPUT_AUDIT"
        if all(checks.values())
        else "FAIL_N74_OUTPUT_AUDIT"
    )
    return {
        "schema_version": 1,
        "status": status,
        "formal_status": payload["status"],
        "checks": checks,
        "reconstructed_gates": reconstructed_gates,
        "formal_output_sha256": {
            JSON_PATH.name: _sha256(JSON_PATH),
            EXACT_CSV_PATH.name: _sha256(EXACT_CSV_PATH),
            NOISY_CSV_PATH.name: _sha256(NOISY_CSV_PATH),
        },
        "primary_pdf_sha256": pdf_hashes,
        "derived_values": {
            "left_component_right": left,
            "right_component_left": right,
            "first_action_information": information[0],
            "second_action_information": information[1],
            "crossover_log_boundary": crossover,
            "l100_information_only_penalty_exact": (
                float(low_left_exact["added_records"])
                / float(low_right_exact["added_records"])
            ),
            "l100_information_only_penalty_stochastic": (
                float(low_left_noisy["mean_additions"])
                / float(low_right_noisy["mean_additions"])
            ),
            "l12000_debt_only_penalty_exact": high_exact[12_000.0],
            "l12000_debt_only_penalty_stochastic": high_noisy[12_000.0],
        },
    }


def write_report(payload: dict[str, object]) -> None:
    REPORT_JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    checks = payload["checks"]
    derived = payload["derived_values"]
    assert isinstance(checks, dict)
    assert isinstance(derived, dict)
    lines = [
        "# N74 Formal Output Audit",
        "",
        f"Decision: `{payload['status']}`",
        "",
        f"Frozen formal decision: `{payload['formal_status']}`",
        "",
        "This audit reads the retained N74 outputs and independently",
        "reconstructs the analytic envelope and all 13 gates. It does not",
        "call the formal simulator or generate new Monte Carlo paths.",
        "",
        "## Checks",
        "",
        "| Check | Pass |",
        "|---|---|",
    ]
    for name, passed in checks.items():
        lines.append(f"| `{name}` | `{passed}` |")
    lines.extend(
        [
            "",
            "## Reconstructed Values",
            "",
            f"- Component crossover: `{derived['crossover_log_boundary']:.12f}`.",
            "- L=100 information-only penalty: "
            f"exact `{derived['l100_information_only_penalty_exact']:.3f}x`, "
            f"stochastic `{derived['l100_information_only_penalty_stochastic']:.3f}x`.",
            "- L=12000 debt-only penalty: "
            f"exact `{derived['l12000_debt_only_penalty_exact']:.3f}x`, "
            f"stochastic `{derived['l12000_debt_only_penalty_stochastic']:.3f}x`.",
            "",
            "The retained claim is the exact divisible deterministic KL",
            "completion envelope plus a candidate-conditioned ridge witness.",
            "It is not a general expected-stopping equality or a component",
            "discovery theorem.",
        ]
    )
    REPORT_MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    payload = audit()
    write_report(payload)
    print(json.dumps({"status": payload["status"]}))
    return 0 if payload["status"] == "PASS_N74_OUTPUT_AUDIT" else 1


if __name__ == "__main__":
    sys.exit(main())
