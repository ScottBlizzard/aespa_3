from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = Path(__file__).resolve().parent
SRC = ROOT / "src"
for path in (SCRIPT_DIR, SRC):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import audit_n66_theory_manuscript as base  # noqa: E402
from finite_paired_sprt import paired_information_drift  # noqa: E402


N67_PATH = ROOT / "analysis" / "n67_large_boundary_reader_safety_20260716.json"
N67_CSV_PATH = ROOT / "analysis" / "n67_large_boundary_reader_safety_20260716.csv"
FIGURE_MANIFEST_PATH = ROOT / "analysis" / "n66_figure_manifest_20260716.json"
GENERATED_FIGURE_PATH = (
    ROOT
    / "analysis"
    / "paper_assets"
    / "figure_n66_viable_information_and_finite_sprt.pdf"
)
PAPER_FIGURE_PATH = (
    ROOT
    / "aaai2027_theory"
    / "figures"
    / "figure_viable_information_and_finite_sprt.pdf"
)
REPORT_PATH = ROOT / "analysis" / "n67_manuscript_audit_20260716.md"
JSON_PATH = ROOT / "analysis" / "n67_manuscript_audit_20260716.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _assert_close(
    actual: float,
    expected: float,
    tolerance: float,
    label: str,
) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance):
        raise AssertionError(
            f"{label}: expected {expected}, got {actual} "
            f"(tolerance {tolerance})"
        )


def run() -> dict[str, object]:
    base_payload = base.run()
    required_paths = [
        N67_PATH,
        N67_CSV_PATH,
        FIGURE_MANIFEST_PATH,
        GENERATED_FIGURE_PATH,
        PAPER_FIGURE_PATH,
        ROOT / "analysis" / "n67_large_boundary_reader_safety_preregister_20260716.md",
        ROOT / "analysis" / "n67_figure_contract_20260716.md",
    ]
    missing = [
        str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()
    ]
    if missing:
        raise AssertionError(f"missing N67 manuscript artifacts: {missing}")

    n67 = json.loads(N67_PATH.read_text(encoding="utf-8"))
    if n67.get("status") != "PASS_N67_LARGE_BOUNDARY_READER_SAFETY":
        raise AssertionError(f"N67 gate status changed: {n67.get('status')}")
    gates = n67.get("gates")
    if not isinstance(gates, dict) or not gates or not all(gates.values()):
        raise AssertionError(f"at least one locked N67 gate failed: {gates}")

    protocol = n67["locked_protocol"]
    if protocol["log_boundaries"] != [10.0, 100.0, 1000.0, 10000.0, 100000.0]:
        raise AssertionError("N67 log-boundary grid changed")
    if protocol["repeats_per_policy"] != [20000, 12000, 6000, 3000, 1200]:
        raise AssertionError("N67 repeat schedule changed")
    if protocol["policies"] != [
        "diagonal",
        "fixed_interior",
        "boundary",
        "low_only",
    ]:
        raise AssertionError("N67 policy order changed")
    if protocol["base_seed"] != 67001:
        raise AssertionError("N67 base seed changed")

    rows = n67["rows"]
    if len(rows) != 20:
        raise AssertionError(f"expected 20 N67 cells, got {len(rows)}")
    if not all(row["mean_within_wald_audit"] for row in rows):
        raise AssertionError("an N67 cell failed its Wald audit")
    indexed = {
        (str(row["policy"]), float(row["log_boundary"])): row for row in rows
    }
    for log_boundary in protocol["log_boundaries"]:
        expected_diagonal = (1.0 - float(log_boundary) ** (-0.25)) / 15.0
        _assert_close(
            indexed[("diagonal", float(log_boundary))]["high_fraction"],
            expected_diagonal,
            1e-15,
            f"diagonal q_h at L={log_boundary}",
        )

    diagonal = indexed[("diagonal", 100000.0)]
    boundary = indexed[("boundary", 100000.0)]
    _assert_close(
        diagonal["reader_success_probability"],
        0.9841666666666666,
        1e-15,
        "N67 diagonal endpoint safety",
    )
    _assert_close(
        diagonal["reader_success_wilson_lower"],
        0.9754028844550463,
        1e-15,
        "N67 diagonal Wilson lower",
    )
    _assert_close(
        boundary["reader_success_probability"],
        0.5225,
        1e-15,
        "N67 boundary endpoint safety",
    )
    _assert_close(
        boundary["reader_success_wilson_upper"],
        0.5506441529668236,
        1e-15,
        "N67 boundary Wilson upper",
    )
    viable_coefficient = 1.0 / paired_information_drift(
        1.0 / 15.0,
        0.05,
        0.20,
    )
    _assert_close(
        n67["viable_asymptotic_coefficient"],
        viable_coefficient,
        1e-15,
        "N67 viable asymptotic coefficient",
    )

    tex = base.TEX_PATH.read_text(encoding="utf-8")
    base._check_required_tex_values(
        tex,
        [
            r"At $L=10^5$, interior slack raised",
            r"$0.9842$",
            r"$[0.9754,0.9898]$",
            r"$0.5225$",
            r"all 20",
            r"Wilson intervals in d",
            r"one synthetic instance",
        ],
    )

    manifest = json.loads(FIGURE_MANIFEST_PATH.read_text(encoding="utf-8"))
    source_paths = {str(path).replace("\\", "/") for path in manifest["source_data"]}
    expected_source = str(N67_CSV_PATH.relative_to(ROOT)).replace("\\", "/")
    if expected_source not in source_paths:
        raise AssertionError("Figure 2 manifest does not include the N67 source CSV")
    generated_hash = _sha256(GENERATED_FIGURE_PATH)
    paper_hash = _sha256(PAPER_FIGURE_PATH)
    if generated_hash != paper_hash:
        raise AssertionError("canonical Figure 2 PDF is not synced into the paper")

    payload = dict(base_payload)
    payload.update(
        {
            "status": "PASS_N67_MANUSCRIPT_AUDIT",
            "n67_status": n67["status"],
            "n67_cells": len(rows),
            "n67_gates": gates,
            "n67_endpoint": {
                "diagonal_reader_safety": diagonal["reader_success_probability"],
                "diagonal_wilson_lower": diagonal["reader_success_wilson_lower"],
                "diagonal_wilson_upper": diagonal["reader_success_wilson_upper"],
                "boundary_reader_safety": boundary["reader_success_probability"],
                "boundary_wilson_lower": boundary["reader_success_wilson_lower"],
                "boundary_wilson_upper": boundary["reader_success_wilson_upper"],
                "diagonal_normalized_time": diagonal["normalized_mean_queries"],
                "viable_limit_coefficient": viable_coefficient,
            },
            "figure2_sha256": paper_hash,
        }
    )
    return payload


def write_outputs(payload: dict[str, object]) -> None:
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    endpoint = payload["n67_endpoint"]
    assert isinstance(endpoint, dict)
    gates = payload["n67_gates"]
    assert isinstance(gates, dict)
    lines = [
        "# N67 Manuscript Audit",
        "",
        f"Status: `{payload['status']}`",
        "",
        "## Build and source closure",
        "",
        f"- PDF: `{payload['pages']}` US-Letter pages; page 8 begins with References.",
        "- Final LaTeX log has zero overfull, underfull, warning, or undefined-reference messages.",
        "- The paper Figure 2 PDF is byte-identical to the generated canonical PDF.",
        "- Figure 2's manifest includes the preregistered N67 source CSV.",
        "",
        "## N67 endpoint lock",
        "",
        f"- Diagonal safety: `{endpoint['diagonal_reader_safety']:.6f}`; 95% Wilson "
        f"`[{endpoint['diagonal_wilson_lower']:.6f}, {endpoint['diagonal_wilson_upper']:.6f}]`.",
        f"- Boundary safety: `{endpoint['boundary_reader_safety']:.6f}`; 95% Wilson "
        f"`[{endpoint['boundary_wilson_lower']:.6f}, {endpoint['boundary_wilson_upper']:.6f}]`.",
        f"- Diagonal normalized time: `{endpoint['diagonal_normalized_time']:.6f}`; "
        f"viable limit coefficient `{endpoint['viable_limit_coefficient']:.6f}`.",
        f"- Locked gates passing: `{sum(bool(value) for value in gates.values())}/{len(gates)}`.",
        "",
        "## Scope",
        "",
        "N67 closes the finite probability illustration for the explicit paired-family schedule. It remains synthetic evidence, not a proof, a real workflow validation, or a general-reader stopped algorithm.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        payload = run()
    except Exception as exc:  # pragma: no cover - command-line failure report
        print(f"FAIL_N67_MANUSCRIPT_AUDIT: {exc}")
        return 1
    write_outputs(payload)
    print(payload["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
