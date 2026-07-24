from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
STEM = "n75_immutable_data_antimonotonicity_20260716"
FORMAL_JSON = ANALYSIS / f"{STEM}.json"
FORMAL_CSV = ANALYSIS / f"{STEM}.csv"
FORMAL_MD = ANALYSIS / f"{STEM}.md"
PREREG = (
    ANALYSIS / "n75_immutable_data_antimonotonicity_preregister_20260716.md"
)
AUDIT_JSON = ANALYSIS / "n75_immutable_data_antimonotonicity_audit_20260716.json"
AUDIT_MD = ANALYSIS / "n75_immutable_data_antimonotonicity_audit_20260716.md"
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
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest.upper()


def _ridge_risk(fraction: float) -> float:
    q = float(fraction)
    numerator = 100.0 * (
        40_000.0 * q**4
        - 80_000.0 * q**3
        + 39_865.0 * q**2
        + 138.0 * q
        + 5.0
    )
    denominator = (1_600.0 * q**2 - 1_660.0 * q - 101.0) ** 2
    return numerator / denominator


def _bisect(lower: float, upper: float) -> float:
    left = lower
    right = upper
    left_value = _ridge_risk(left) - 0.1
    for _ in range(120):
        midpoint = 0.5 * (left + right)
        value = _ridge_risk(midpoint) - 0.1
        if left_value * value <= 0.0:
            right = midpoint
        else:
            left = midpoint
            left_value = value
    return 0.5 * (left + right)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def audit() -> dict[str, object]:
    required = [
        FORMAL_JSON,
        FORMAL_CSV,
        FORMAL_MD,
        PREREG,
        ROOT / "src" / "immutable_release_burden.py",
        ROOT / "src" / "test_immutable_release_burden.py",
        ROOT / "scripts" / "run_n75_immutable_data_antimonotonicity.py",
        ROOT / "papers" / "n75" / "manifest.csv",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise AssertionError(f"missing N75 artifacts: {missing}")

    payload = json.loads(FORMAL_JSON.read_text(encoding="utf-8"))
    rows = payload["general_rows"]
    csv_rows = _read_csv(FORMAL_CSV)
    ridge = payload["ridge_witness"]
    formal_gates = payload["gates"]
    left = _bisect(0.0003392096755339964, 0.44)
    right = _bisect(0.44, 0.9997326872498289)

    general_rows_exact = len(rows) == len(csv_rows) == 12
    split_monotone = True
    family_exact = True
    csv_matches = True
    for row, csv_row in zip(rows, csv_rows, strict=True):
        r = int(row["baseline_required_additions"])
        increase = int(row["prescribed_increase"])
        denominator = r + increase + 2
        family_exact &= all(
            (
                math.isclose(
                    float(row["left_component_right"]),
                    1.0 / denominator,
                    abs_tol=1e-15,
                ),
                math.isclose(
                    float(row["right_component_left"]),
                    1.0 - 1.0 / denominator,
                    abs_tol=1e-15,
                ),
                int(row["before_mandatory_additions"]) == r,
                int(row["after_mandatory_additions"]) == r + increase,
                int(row["observed_mandatory_increase"]) == increase,
            )
        )
        split_monotone &= (
            int(row["before_split_use_additions"]) == r
            and int(row["after_split_use_additions"]) == r - 1
        )
        for key, value in row.items():
            if isinstance(value, float):
                csv_matches &= math.isclose(
                    float(csv_row[key]), value, rel_tol=0.0, abs_tol=1e-15
                )
            else:
                csv_matches &= str(csv_row[key]) == str(value)

    ridge_exact = all(
        (
            math.isclose(float(ridge["left_component_right"]), left, abs_tol=1e-12),
            math.isclose(float(ridge["right_component_left"]), right, abs_tol=1e-12),
            int(ridge["before_mandatory_additions"]) == 1,
            int(ridge["after_mandatory_additions"]) == 34,
            int(ridge["mandatory_increase"]) == 33,
            int(ridge["split_use_after_additions"]) == 0,
            int(ridge["left_route_additions"]) == math.ceil(1.0 / left - 2.0),
            int(ridge["right_route_additions"])
            == math.ceil((2.0 * right - 1.0) / (1.0 - right)),
            math.isclose(
                float(ridge["terminal_first_action_fraction"]),
                35.0 / 36.0,
                abs_tol=1e-15,
            ),
        )
    )

    literature_hashes: dict[str, str] = {}
    literature_ok = True
    for filename, expected in EXPECTED_PDF_HASHES.items():
        path = ROOT / "papers" / "n75" / filename
        if not path.is_file():
            literature_ok = False
            continue
        actual = _sha256(path)
        literature_hashes[filename] = actual
        literature_ok &= actual == expected and path.read_bytes().startswith(b"%PDF-")

    scope_text = " ".join(
        (
            ANALYSIS
            / "n75_immutable_data_antimonotonicity_collision_audit_20260716.md"
        ).read_text(encoding="utf-8").split()
    )
    scope_ok = all(
        phrase in scope_text
        for phrase in (
            "KILL_GENERIC_ATTAINABILITY",
            "trusted, equally informative data",
            "no stochastic expected-stopping equality",
            "no fresh-label experiment",
        )
    )

    checks = {
        "formal_status_and_twelve_gates_pass": (
            payload["status"] == "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY"
            and len(formal_gates) == 12
            and all(bool(value) for value in formal_gates.values())
        ),
        "preregistration_predates_formal_outputs": all(
            PREREG.stat().st_mtime_ns < path.stat().st_mtime_ns
            for path in (FORMAL_JSON, FORMAL_CSV, FORMAL_MD)
        ),
        "twelve_general_rows_and_csv_close": general_rows_exact and csv_matches,
        "general_family_reconstructs_exactly": family_exact,
        "free_disposal_rows_are_nonincreasing": split_monotone,
        "frozen_ridge_geometry_and_1_to_34_reconstruct": ridge_exact,
        "three_primary_pdf_hashes_close": literature_ok,
        "collision_and_scope_language_remains_locked": scope_ok,
        "formal_outputs_contain_no_random_paths_or_fresh_labels": (
            int(payload["protocol"]["random_paths"]) == 0
            and int(payload["protocol"]["fresh_labels"]) == 0
        ),
    }
    status = (
        "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY_AUDIT"
        if all(checks.values())
        else "FAIL_N75_IMMUTABLE_DATA_ANTIMONOTONICITY_AUDIT"
    )
    return {
        "schema_version": 1,
        "status": status,
        "formal_status": payload["status"],
        "checks": checks,
        "reconstructed": {
            "left_component_right": left,
            "right_component_left": right,
            "ridge_before": 1,
            "ridge_after": 34,
            "ridge_increase": 33,
        },
        "formal_output_sha256": {
            FORMAL_JSON.name: _sha256(FORMAL_JSON),
            FORMAL_CSV.name: _sha256(FORMAL_CSV),
        },
        "literature_pdf_sha256": literature_hashes,
    }


def write_report(payload: dict[str, object]) -> None:
    AUDIT_JSON.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    checks = payload["checks"]
    reconstructed = payload["reconstructed"]
    assert isinstance(checks, dict)
    assert isinstance(reconstructed, dict)
    lines = [
        "# N75 Immutable-Data Antimonotonicity Audit",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "This audit independently reconstructs the deterministic family,",
        "the frozen ridge geometry, all retained hashes, and the no-random-data",
        "protocol without importing the formal completion implementation.",
        "",
        "## Checks",
        "",
        "| Check | Pass |",
        "|---|---|",
    ]
    lines.extend(f"| `{name}` | `{passed}` |" for name, passed in checks.items())
    lines.extend(
        [
            "",
            "## Reconstructed ridge result",
            "",
            f"- Before: `{reconstructed['ridge_before']}`.",
            f"- After: `{reconstructed['ridge_after']}`.",
            f"- Increase: `{reconstructed['ridge_increase']}`.",
        ]
    )
    AUDIT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    payload = audit()
    write_report(payload)
    print(json.dumps({"status": payload["status"]}))
    return (
        0
        if payload["status"]
        == "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY_AUDIT"
        else 1
    )


if __name__ == "__main__":
    sys.exit(main())
