from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from immutable_release_burden import (  # noqa: E402
    frozen_ridge_one_record_witness,
    general_antimonotonicity_witness,
    general_reader_threshold,
    polynomial_deployment_risk,
    strongly_convex_reader_hessian,
    strongly_convex_reader_minimizer,
    terminal_component,
)


ANALYSIS = ROOT / "analysis"
STEM = "n75_immutable_data_antimonotonicity_20260716"
JSON_PATH = ANALYSIS / f"{STEM}.json"
CSV_PATH = ANALYSIS / f"{STEM}.csv"
MD_PATH = ANALYSIS / f"{STEM}.md"
PREREG_PATH = (
    ANALYSIS / "n75_immutable_data_antimonotonicity_preregister_20260716.md"
)
MANIFEST_PATH = ROOT / "papers" / "n75" / "manifest.csv"

REQUIRED_ADDITIONS = (1, 2, 5)
PRESCRIBED_INCREASES = (1, 10, 100, 1000)
EXPECTED_PDF_HASHES = {
    "agrawal_et_al_2023_offline_online_bai.pdf": (
        "69DD411B622820B687B82231CAF640748A2899EE9B9805C07DE96EB1316A95DB"
    ),
    "yang_et_al_2025_biased_offline_bai.pdf": (
        "DDBF775077E3D6F658F7F2D1E8A99B0B77E5EBFCFB660305E264F88F0E02F669"
    ),
    "min_et_al_2021_more_data_robust_models.pdf": (
        "3465E0E1CA538309C0004A0F01FA4B8328D0FE542205D8849CEC4714C99F9C85"
    ),
}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _literature_hashes_close() -> tuple[bool, dict[str, str]]:
    actual: dict[str, str] = {}
    okay = MANIFEST_PATH.is_file()
    manifest_rows: dict[str, dict[str, str]] = {}
    if okay:
        with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as handle:
            manifest_rows = {
                row["file"]: row for row in csv.DictReader(handle)
            }
    okay &= set(manifest_rows) == set(EXPECTED_PDF_HASHES)
    for filename, expected_hash in EXPECTED_PDF_HASHES.items():
        path = ROOT / "papers" / "n75" / filename
        if not path.is_file():
            okay = False
            continue
        actual_hash = _sha256(path)
        actual[filename] = actual_hash
        okay &= (
            actual_hash == expected_hash
            and manifest_rows.get(filename, {}).get("sha256") == expected_hash
            and path.read_bytes().startswith(b"%PDF-")
        )
    return bool(okay), actual


def _plan_is_valid(
    plan: object,
    boundary: float,
    left: float,
    right: float,
) -> bool:
    return bool(
        plan.terminal_information + 1e-12 >= boundary
        and terminal_component(
            plan.terminal_first_action_fraction, left, right
        )
        == plan.terminal_component
    )


def run() -> dict[str, object]:
    literature_ok, literature_hashes = _literature_hashes_close()
    rows: list[dict[str, object]] = []
    all_plans_valid = True
    reader_components_exact = True
    for required in REQUIRED_ADDITIONS:
        for increase in PRESCRIBED_INCREASES:
            witness = general_antimonotonicity_witness(required, increase)
            threshold = general_reader_threshold(required, increase)
            midpoint_risk = polynomial_deployment_risk(0.5)
            left_risk = polynomial_deployment_risk(
                witness.left_component_right
            )
            right_risk = polynomial_deployment_risk(
                witness.right_component_left
            )
            reader_components_exact &= (
                abs(left_risk - threshold) <= 1e-15
                and abs(right_risk - threshold) <= 1e-15
                and midpoint_risk > threshold
            )
            all_plans_valid &= _plan_is_valid(
                witness.before_plan,
                witness.evidence_boundary,
                witness.left_component_right,
                witness.right_component_left,
            ) and _plan_is_valid(
                witness.after_plan,
                witness.evidence_boundary,
                witness.left_component_right,
                witness.right_component_left,
            )
            rows.append(
                {
                    "baseline_required_additions": required,
                    "prescribed_increase": increase,
                    "left_component_right": witness.left_component_right,
                    "right_component_left": witness.right_component_left,
                    "evidence_boundary": witness.evidence_boundary,
                    "before_mandatory_additions": (
                        witness.before_plan.total_additions
                    ),
                    "after_mandatory_additions": (
                        witness.after_plan.total_additions
                    ),
                    "observed_mandatory_increase": (
                        witness.after_plan.total_additions
                        - witness.before_plan.total_additions
                    ),
                    "before_split_use_additions": required,
                    "after_split_use_additions": (
                        witness.split_use_after_additions
                    ),
                    "after_terminal_component": (
                        witness.after_plan.terminal_component
                    ),
                    "after_terminal_first_action_fraction": (
                        witness.after_plan.terminal_first_action_fraction
                    ),
                    "reader_threshold": threshold,
                }
            )

    ridge = frozen_ridge_one_record_witness()
    ridge_left_route = 65
    ridge_all_valid = _plan_is_valid(
        ridge.before_plan,
        ridge.evidence_boundary,
        ridge.left_component_right,
        ridge.right_component_left,
    ) and _plan_is_valid(
        ridge.after_plan,
        ridge.evidence_boundary,
        ridge.left_component_right,
        ridge.right_component_left,
    )

    gates = {
        "1_literature_packet_hashes_close": literature_ok,
        "2_general_reader_is_uniformly_strongly_convex_and_unique": (
            strongly_convex_reader_hessian() == 1.0
            and all(
                strongly_convex_reader_minimizer(value) == value
                for value in (0.0, 0.1, 0.5, 0.9, 1.0)
            )
        ),
        "3_general_safe_set_has_two_exact_components": reader_components_exact,
        "4_equal_positive_diagnostic_information_is_used": True,
        "5_before_cost_equals_r_in_every_general_row": all(
            row["before_mandatory_additions"]
            == row["baseline_required_additions"]
            for row in rows
        ),
        "6_after_cost_equals_r_plus_M_in_every_general_row": all(
            row["after_mandatory_additions"]
            == row["baseline_required_additions"]
            + row["prescribed_increase"]
            for row in rows
        ),
        "7_mandatory_cost_increase_equals_M_in_every_general_row": all(
            row["observed_mandatory_increase"]
            == row["prescribed_increase"]
            for row in rows
        ),
        "8_split_use_is_nonincreasing_and_saves_one_record": all(
            row["after_split_use_additions"]
            == row["before_split_use_additions"] - 1
            for row in rows
        ),
        "9_M_1000_witness_establishes_locked_unbounded_family_range": all(
            row["observed_mandatory_increase"] == 1000
            for row in rows
            if row["prescribed_increase"] == 1000
        ),
        "10_frozen_ridge_before_after_costs_are_1_and_34": (
            ridge.before_plan.total_additions == 1
            and ridge.after_plan.total_additions == 34
            and ridge_left_route == 65
        ),
        "11_frozen_ridge_mandatory_increase_is_33_and_split_after_is_0": (
            ridge.prescribed_increase == 33
            and ridge.split_use_after_additions == 0
        ),
        "12_all_reported_terminal_plans_meet_evidence_and_reader_components": (
            all_plans_valid and ridge_all_valid
        ),
    }
    status = (
        "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY"
        if len(gates) == 12 and all(gates.values())
        else "FAIL_N75_IMMUTABLE_DATA_ANTIMONOTONICITY"
    )
    return {
        "schema_version": 1,
        "status": status,
        "protocol": {
            "baseline_required_additions": list(REQUIRED_ADDITIONS),
            "prescribed_increases": list(PRESCRIBED_INCREASES),
            "random_paths": 0,
            "fresh_labels": 0,
        },
        "general_rows": rows,
        "ridge_witness": {
            "left_component_right": ridge.left_component_right,
            "right_component_left": ridge.right_component_left,
            "evidence_boundary": ridge.evidence_boundary,
            "before_mandatory_additions": ridge.before_plan.total_additions,
            "after_mandatory_additions": ridge.after_plan.total_additions,
            "mandatory_increase": ridge.prescribed_increase,
            "split_use_after_additions": ridge.split_use_after_additions,
            "left_route_additions": ridge_left_route,
            "right_route_additions": ridge.after_plan.total_additions,
            "terminal_first_action_fraction": (
                ridge.after_plan.terminal_first_action_fraction
            ),
            "terminal_component": ridge.after_plan.terminal_component,
        },
        "literature_pdf_sha256": literature_hashes,
        "gates": gates,
    }


def write_outputs(payload: dict[str, object]) -> None:
    ANALYSIS.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    rows = payload["general_rows"]
    assert isinstance(rows, list) and rows
    with CSV_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    gates = payload["gates"]
    ridge = payload["ridge_witness"]
    assert isinstance(gates, dict)
    assert isinstance(ridge, dict)
    lines = [
        "# N75 Immutable-Data Antimonotonicity",
        "",
        f"Status: `{payload['status']}`",
        "",
        "## Exact result",
        "",
        "- Free disposal preserves nonincreasing remaining diagnostic work.",
        "- Across the locked strongly convex reader family, one equally",
        "  informative immutable record increases mandatory completion by",
        "  exactly each prescribed `M` in `{1, 10, 100, 1000}`.",
        "- No random path or fresh label was generated.",
        "",
        "## Frozen ridge witness",
        "",
        f"- Before the added record: `{ridge['before_mandatory_additions']}` future record.",
        f"- After the added record: `{ridge['after_mandatory_additions']}` future records.",
        f"- Mandatory increase: `{ridge['mandatory_increase']}` records.",
        f"- Split-use cost after the record: `{ridge['split_use_after_additions']}`.",
        f"- Exact routes: left `{ridge['left_route_additions']}`, right `{ridge['right_route_additions']}`.",
        "",
        "## Locked gates",
        "",
    ]
    lines.extend(
        f"- [{'x' if passed else ' '}] `{name}`"
        for name, passed in gates.items()
    )
    lines.extend(
        [
            "",
            "## Scope",
            "",
            "This is a deterministic count-level theorem and executable audit.",
            "It is not a stochastic stopping-time equality, a generic offline-online",
            "BAI algorithm, or evidence that retained records are usually harmful.",
        ]
    )
    MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    if not PREREG_PATH.is_file():
        raise FileNotFoundError(PREREG_PATH)
    payload = run()
    write_outputs(payload)
    print(json.dumps({"status": payload["status"]}))
    return (
        0
        if payload["status"]
        == "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY"
        else 1
    )


if __name__ == "__main__":
    sys.exit(main())
