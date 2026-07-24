from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STEM = "n72_append_only_transition_debt_20260716"
ANALYSIS = ROOT / "analysis"
JSON_PATH = ANALYSIS / f"{STEM}.json"
EXACT_CSV_PATH = ANALYSIS / f"{STEM}_exact.csv"
NOISY_CSV_PATH = ANALYSIS / f"{STEM}_noisy.csv"
PREREG_PATH = (
    ANALYSIS / "n72_append_only_transition_debt_preregister_20260716.md"
)
COLLISION_PATH = ANALYSIS / "n72_transition_debt_collision_audit_20260716.md"

EXPECTED_PDFS = {
    "blanchard_lee_scott_novelty_2010.pdf": (
        "24E5208492F49A787819B88C4B8FAE0EA5CF68ED5B98C5B196E9AFFD4094000A"
    ),
    "zhu_et_al_mpe_2023.pdf": (
        "BC1214D6586E6A858B97FBA8CFCFE66FD88A9401251BFED6BD19D125A7A2570E"
    ),
    "turchetta_et_al_safe_exploration_2016.pdf": (
        "EAFA4FAD386FF4B0A9B25EE23ED9C6F3EA51A3A441CF96345ABE6BB8EA25CBD8"
    ),
}


def audit() -> dict[str, object]:
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    exact_csv = _read_csv(EXACT_CSV_PATH)
    noisy_csv = _read_csv(NOISY_CSV_PATH)
    exact_rows = payload["exact_rows"]
    noisy_rows = payload["noisy_rows"]
    gates = payload["gates"]
    protocol = payload["locked_protocol"]
    geometry = payload["geometry"]

    retained_counts = [20, 50, 100]
    repeats = [8_000, 5_000, 3_000]
    directions = ["mid_to_right", "mid_to_left"]
    a = float(geometry["left_component_right"])
    b = float(geometry["right_component_left"])
    debts = {
        "mid_to_right": (b - 0.5) / (1.0 - b),
        "mid_to_left": (0.5 - a) / a,
    }

    checks: dict[str, bool] = {
        "formal_status_is_pass": (
            payload["status"] == "PASS_N72_APPEND_ONLY_TRANSITION_DEBT"
        ),
        "exactly_12_locked_gates_all_pass": (
            len(gates) == 12 and all(bool(value) for value in gates.values())
        ),
        "locked_counts_match_preregistration": (
            protocol["retained_counts"] == retained_counts
            and protocol["repeats"] == repeats
            and protocol["directions"] == directions
            and int(protocol["base_seed"]) == 72_101
            and math.isclose(
                float(protocol["correction_noise_scale"]),
                0.1,
            )
            and math.isclose(float(protocol["risk_threshold"]), 0.1)
        ),
        "six_exact_and_six_noisy_rows": (
            len(exact_rows) == len(exact_csv) == 6
            and len(noisy_rows) == len(noisy_csv) == 6
        ),
        "csv_rows_match_json_rows": (
            _csv_matches_json(exact_csv, exact_rows)
            and _csv_matches_json(noisy_csv, noisy_rows)
        ),
        "preregistration_predates_formal_output": (
            PREREG_PATH.stat().st_mtime_ns < JSON_PATH.stat().st_mtime_ns
        ),
    }

    exact_index = {
        (str(row["direction"]), int(row["retained_records"])): row
        for row in exact_rows
    }
    exact_geometry_ok = True
    for retained in retained_counts:
        for direction in directions:
            row = exact_index[(direction, retained)]
            debt = debts[direction]
            predicted = math.ceil(retained * debt)
            previous = predicted - 1
            if direction == "mid_to_right":
                q_previous = (retained / 2 + previous) / (
                    retained + previous
                )
                q_entry = (retained / 2 + predicted) / (
                    retained + predicted
                )
                component_ok = q_previous < b <= q_entry
            else:
                q_previous = (retained / 2) / (retained + previous)
                q_entry = (retained / 2) / (retained + predicted)
                component_ok = q_previous > a >= q_entry
            exact_geometry_ok &= all(
                (
                    math.isclose(
                        float(row["debt_per_retained_record"]),
                        debt,
                        rel_tol=0.0,
                        abs_tol=1e-12,
                    ),
                    int(row["predicted_minimum_additions"]) == predicted,
                    int(row["previous_additions"]) == previous,
                    math.isclose(
                        float(row["previous_first_action_fraction"]),
                        q_previous,
                        rel_tol=0.0,
                        abs_tol=1e-15,
                    ),
                    math.isclose(
                        float(row["entry_first_action_fraction"]),
                        q_entry,
                        rel_tol=0.0,
                        abs_tol=1e-15,
                    ),
                    component_ok,
                    float(row["previous_reader_risk"]) > 0.1,
                    float(row["entry_reader_risk"]) <= 0.1,
                )
            )
    checks["exact_counts_reconstruct_first_safe_component_entry"] = (
        exact_geometry_ok
    )
    checks["directional_debt_values_and_ratio_match"] = (
        math.isclose(debts["mid_to_right"], 16.8829040448029, abs_tol=1e-9)
        and math.isclose(
            debts["mid_to_left"],
            32.3621949390925,
            abs_tol=1e-9,
        )
        and 1.85
        <= debts["mid_to_left"] / debts["mid_to_right"]
        <= 1.95
    )

    noisy_index = {
        (str(row["direction"]), int(row["retained_records"])): row
        for row in noisy_rows
    }
    noisy_cells_ok = True
    cell = 0
    for retained, cell_repeats in zip(retained_counts, repeats, strict=True):
        for direction in directions:
            row = noisy_index[(direction, retained)]
            structural = math.ceil(retained * debts[direction])
            noisy_cells_ok &= all(
                (
                    int(row["repeats"]) == cell_repeats,
                    int(row["seed"]) == 72_101 + cell,
                    int(row["structural_minimum_additions"])
                    == structural,
                    int(row["addition_cap"])
                    == math.ceil(2 * structural + 500),
                    int(row["released_count"]) == cell_repeats,
                    int(row["cap_hit_count"]) == 0,
                    int(row["release_alignment_violation_count"]) == 0,
                    int(row["release_risk_violation_count"]) == 0,
                    int(row["minimum_additions"]) >= structural,
                    float(row["maximum_release_reader_risk"]) <= 0.1,
                    float(row["relative_monte_carlo_standard_error"])
                    < 0.01,
                )
            )
            cell += 1
    checks["noisy_cells_match_locked_release_contract"] = noisy_cells_ok
    checks["noisy_asymmetry_and_excess_gates_recompute"] = (
        all(
            float(noisy_index[(direction, 100)][
                "relative_reader_only_excess"
            ])
            < 0.15
            and float(noisy_index[(direction, 100)][
                "relative_reader_only_excess"
            ])
            < float(noisy_index[(direction, 20)][
                "relative_reader_only_excess"
            ])
            for direction in directions
        )
        and 1.70
        <= float(noisy_index[("mid_to_left", 100)]["mean_additions"])
        / float(noisy_index[("mid_to_right", 100)]["mean_additions"])
        <= 2.10
    )

    prereg_text = PREREG_PATH.read_text(encoding="utf-8")
    collision_text = COLLISION_PATH.read_text(encoding="utf-8")
    scope_text = " ".join((prereg_text + "\n" + collision_text).split())
    checks["scope_language_is_locked"] = all(
        token in scope_text
        for token in (
            "Blanchard",
            "does not introduce a generic distributional distance",
            "directional",
            "not automatically a lower bound for a policy",
            "directly owns the generic mixture decomposition coefficient",
        )
    )

    manifest = (ROOT / "papers" / "pdf_manifest.csv").read_text(
        encoding="utf-8"
    )
    pdf_hashes: dict[str, str] = {}
    pdfs_ok = True
    for name, expected_hash in EXPECTED_PDFS.items():
        path = ROOT / "papers" / "n72" / name
        actual_hash = _sha256(path)
        pdf_hashes[name] = actual_hash
        pdfs_ok &= (
            actual_hash == expected_hash
            and expected_hash in manifest
            and path.read_bytes().startswith(b"%PDF-")
        )
    checks["three_primary_pdf_hashes_and_manifest_close"] = pdfs_ok

    status = (
        "PASS_N72_OUTPUT_AUDIT"
        if all(checks.values())
        else "FAIL_N72_OUTPUT_AUDIT"
    )
    return {
        "schema_version": 1,
        "status": status,
        "checks": checks,
        "formal_status": payload["status"],
        "formal_output_sha256": {
            JSON_PATH.name: _sha256(JSON_PATH),
            EXACT_CSV_PATH.name: _sha256(EXACT_CSV_PATH),
            NOISY_CSV_PATH.name: _sha256(NOISY_CSV_PATH),
        },
        "primary_pdf_sha256": pdf_hashes,
        "derived_values": {
            "midpoint_to_right_debt": debts["mid_to_right"],
            "midpoint_to_left_debt": debts["mid_to_left"],
            "left_right_debt_ratio": (
                debts["mid_to_left"] / debts["mid_to_right"]
            ),
            "n100_right_relative_reader_excess": noisy_index[
                ("mid_to_right", 100)
            ]["relative_reader_only_excess"],
            "n100_left_relative_reader_excess": noisy_index[
                ("mid_to_left", 100)
            ]["relative_reader_only_excess"],
        },
    }


def write_report(payload: dict[str, object]) -> None:
    stem = "n72_output_audit_20260716"
    (ANALYSIS / f"{stem}.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    checks = payload["checks"]
    derived = payload["derived_values"]
    assert isinstance(checks, dict)
    assert isinstance(derived, dict)
    lines = [
        "# N72 Formal Output Audit",
        "",
        f"Decision: `{payload['status']}`",
        "",
        f"Frozen formal decision: `{payload['formal_status']}`",
        "",
        "This audit reads the retained N72 outputs and independently",
        "reconstructs the preregistered gates. It does not rerun simulation.",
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
            f"- Midpoint to right debt: `{derived['midpoint_to_right_debt']:.12f}`.",
            f"- Midpoint to left debt: `{derived['midpoint_to_left_debt']:.12f}`.",
            f"- Left/right debt ratio: `{derived['left_right_debt_ratio']:.12f}`.",
            f"- N=100 right reader-only excess: `{derived['n100_right_relative_reader_excess']:.6%}`.",
            f"- N=100 left reader-only excess: `{derived['n100_left_relative_reader_excess']:.6%}`.",
            "",
            "The generic minimum mixture coefficient remains assigned to",
            "Blanchard--Lee--Scott. The retained scope is its exact",
            "append-only record-count consequence for transitions to a",
            "selected viable reader component.",
        ]
    )
    (ANALYSIS / f"{stem}.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _csv_matches_json(
    csv_rows: list[dict[str, str]],
    json_rows: list[dict[str, object]],
) -> bool:
    if len(csv_rows) != len(json_rows):
        return False
    for csv_row, json_row in zip(csv_rows, json_rows, strict=True):
        if set(csv_row) != set(json_row):
            return False
        for key, json_value in json_row.items():
            csv_value = csv_row[key]
            if isinstance(json_value, bool):
                if csv_value != str(json_value):
                    return False
            elif isinstance(json_value, (int, float)):
                if not math.isclose(
                    float(csv_value),
                    float(json_value),
                    rel_tol=1e-12,
                    abs_tol=1e-12,
                ):
                    return False
            elif csv_value != str(json_value):
                return False
    return True


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def main() -> int:
    payload = audit()
    write_report(payload)
    print(json.dumps({"status": payload["status"]}))
    return 0 if payload["status"] == "PASS_N72_OUTPUT_AUDIT" else 1


if __name__ == "__main__":
    sys.exit(main())
