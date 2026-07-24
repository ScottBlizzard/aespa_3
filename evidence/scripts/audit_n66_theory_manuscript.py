from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from paired_intervention_viability import (  # noqa: E402
    natural_paired_identification_tax,
)
from reader_induced_viability import (  # noqa: E402
    nonconvex_ridge_viability_witness,
)


PAPER_DIR = ROOT / "aaai2027_theory"
TEX_PATH = PAPER_DIR / "paper.tex"
PDF_PATH = PAPER_DIR / "paper.pdf"
LOG_PATH = PAPER_DIR / "paper.log"
BIB_PATH = PAPER_DIR / "references.bib"
FINITE_PATH = ROOT / "analysis" / "n66_finite_paired_sprt_20260716.json"
REPORT_PATH = ROOT / "analysis" / "n66_manuscript_audit_20260716.md"
JSON_PATH = ROOT / "analysis" / "n66_manuscript_audit_20260716.json"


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


def _extract_citations(tex: str) -> set[str]:
    citations: set[str] = set()
    pattern = re.compile(
        r"\\cite[a-zA-Z*]*\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]*)\}",
        flags=re.DOTALL,
    )
    for match in pattern.finditer(tex):
        citations.update(key.strip() for key in match.group(1).split(","))
    return {key for key in citations if key}


def _extract_bib_keys(bib: str) -> set[str]:
    return set(
        re.findall(r"^\s*@(?:article|book|inproceedings|misc)\s*\{\s*([^,\s]+)", bib, re.MULTILINE | re.IGNORECASE)
    )


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


def _check_required_tex_values(tex: str, values: list[str]) -> None:
    missing = [value for value in values if value not in tex]
    if missing:
        raise AssertionError(f"paper.tex is missing locked values: {missing}")


def run() -> dict[str, object]:
    required_paths = [
        TEX_PATH,
        PDF_PATH,
        LOG_PATH,
        BIB_PATH,
        FINITE_PATH,
        PAPER_DIR / "figures" / "figure_forced_vs_split_contract.pdf",
        PAPER_DIR / "figures" / "figure_viable_information_and_finite_sprt.pdf",
        PAPER_DIR / "figures" / "figure_nonconvex_reader_viability.pdf",
    ]
    missing_paths = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing_paths:
        raise AssertionError(f"missing manuscript artifacts: {missing_paths}")

    tex = TEX_PATH.read_text(encoding="utf-8")
    log = LOG_PATH.read_text(encoding="utf-8", errors="replace")
    bib = BIB_PATH.read_text(encoding="utf-8")
    finite = json.loads(FINITE_PATH.read_text(encoding="utf-8"))

    warning_patterns = {
        "overfull": r"Overfull \\hbox|Overfull \\vbox",
        "underfull": r"Underfull \\hbox|Underfull \\vbox",
        "latex_warning": r"LaTeX Warning:",
        "undefined": r"undefined references?|undefined citations?",
    }
    warning_counts = {
        name: len(re.findall(pattern, log, flags=re.IGNORECASE))
        for name, pattern in warning_patterns.items()
    }
    if any(warning_counts.values()):
        raise AssertionError(f"final LaTeX log is not clean: {warning_counts}")

    reader = PdfReader(PDF_PATH)
    if len(reader.pages) != 8:
        raise AssertionError(f"expected 8 PDF pages, got {len(reader.pages)}")
    page_sizes = []
    page_text = []
    for index, page in enumerate(reader.pages, start=1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        page_sizes.append([width, height])
        _assert_close(width, 612.0, 0.5, f"page {index} width")
        _assert_close(height, 792.0, 0.5, f"page {index} height")
        page_text.append(page.extract_text() or "")
    page8_first_line = _first_nonempty_line(page_text[7])
    if page8_first_line != "References":
        raise AssertionError(
            f"page 8 must start with References, got {page8_first_line!r}"
        )
    if "References" in page_text[6]:
        raise AssertionError("References starts before page 8")

    formal_counts = {
        "definitions": tex.count(r"\begin{definition}"),
        "theorems": tex.count(r"\begin{theorem}"),
        "figures": tex.count(r"\begin{figure}"),
        "figure_stars": tex.count(r"\begin{figure*}"),
    }
    expected_formal_counts = {
        "definitions": 1,
        "theorems": 4,
        "figures": 1,
        "figure_stars": 2,
    }
    if formal_counts != expected_formal_counts:
        raise AssertionError(
            f"formal-object count changed: {formal_counts} != {expected_formal_counts}"
        )

    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    duplicate_labels = sorted({label for label in labels if labels.count(label) > 1})
    if duplicate_labels:
        raise AssertionError(f"duplicate LaTeX labels: {duplicate_labels}")

    citations = _extract_citations(tex)
    bib_keys = _extract_bib_keys(bib)
    missing_bib_entries = sorted(citations - bib_keys)
    unused_bib_entries = sorted(bib_keys - citations)
    if missing_bib_entries or unused_bib_entries:
        raise AssertionError(
            "bibliography closure failed: "
            f"missing={missing_bib_entries}, unused={unused_bib_entries}"
        )

    forbidden_phrases = [
        "exact sample complexity",
        "universal regulation",
        "practical successful",
        "realistic benchmark",
        "V-CARA",
        "CARA",
    ]
    present_forbidden = [phrase for phrase in forbidden_phrases if phrase in tex]
    if present_forbidden:
        raise AssertionError(f"forbidden scope language present: {present_forbidden}")

    tax = natural_paired_identification_tax(0.05, 0.20, 0.25)
    _assert_close(tax.high_fraction, 1.0 / 15.0, 1e-12, "canonical q_h")
    _assert_close(tax.viable_information_rate, 0.9529911809771251, 1e-12, "I_viab")
    _assert_close(tax.ordinary_information_rate, 2.6499950812497963, 1e-12, "I_ord")
    _assert_close(tax.characteristic_time_inflation, 2.7807131211148164, 1e-12, "time inflation")

    ridge = nonconvex_ridge_viability_witness()
    _assert_close(ridge.first_endpoint_risk, 800.0 / 25921.0, 1e-12, "ridge q1=1 risk")
    _assert_close(ridge.second_endpoint_risk, 500.0 / 10201.0, 1e-12, "ridge q1=0 risk")
    _assert_close(ridge.midpoint_risk, 28225.0 / 31329.0, 1e-12, "ridge midpoint risk")
    if not ridge.first_endpoint_viable or not ridge.second_endpoint_viable or ridge.midpoint_viable:
        raise AssertionError("nonconvex ridge witness viability pattern changed")

    if finite.get("status") != "PASS_N66_FINITE_PAIRED_SPRT":
        raise AssertionError(f"finite gate status changed: {finite.get('status')}")
    if finite.get("grid_regime_counts") != {
        "infeasible": 21,
        "no_tax": 9,
        "strict_tax": 51,
    }:
        raise AssertionError("finite phase-grid counts changed")
    rows = finite["simulation_rows"]
    if len(rows) != 24:
        raise AssertionError(f"expected 24 finite cells, got {len(rows)}")
    if not all(row["mean_within_wald_audit"] for row in rows):
        raise AssertionError("at least one finite cell failed the predeclared Wald audit")
    direct_wald_cells = sum(
        row["wald_mean_lower"] <= row["mean_queries"] <= row["wald_mean_upper"]
        for row in rows
    )
    canonical_rows = {
        row["policy"]: row
        for row in rows
        if math.isclose(row["target_error"], 1e-6)
    }
    viable = canonical_rows["viable_interior"]
    high = canonical_rows["high_only"]
    _assert_close(viable["mean_queries"], 15.265, 1e-12, "finite viable mean queries")
    _assert_close(viable["normalized_mean_queries"], 1.1049175443755233, 1e-12, "finite viable normalized time")
    _assert_close(viable["population_reader_risk"], 0.225625, 1e-12, "finite viable population risk")
    _assert_close(viable["mean_reader_risk"], 0.23532717027329836, 1e-12, "finite viable mean risk")
    _assert_close(high["mean_reader_risk"], 3.736850237585702, 1e-12, "finite high-only mean risk")

    _check_required_tex_values(
        tex,
        [
            r"q_h^\star&=\frac1{15}",
            r"\Iviab&=0.9530",
            r"\Iord&=2.6500",
            r"\Iord/\Iviab=2.78",
            r"all 24 bounded-family",
            r"interior slack raised",
            r"reader safety from $0.5225$ to $0.9842$",
            r"path has infeasible, taxed, and",
        ],
    )

    return {
        "status": "PASS_N66_MANUSCRIPT_AUDIT",
        "paper": str(PDF_PATH.relative_to(ROOT)).replace("\\", "/"),
        "pages": len(reader.pages),
        "page_sizes_points": page_sizes,
        "page8_first_line": page8_first_line,
        "latex_warning_counts": warning_counts,
        "formal_counts": formal_counts,
        "citation_count": len(citations),
        "bibliography_entry_count": len(bib_keys),
        "direct_wald_cells": direct_wald_cells,
        "wald_cells_passing_five_se_audit": sum(
            bool(row["mean_within_wald_audit"]) for row in rows
        ),
        "finite_reader_success_at_delta_1e_6": viable["reader_success_probability"],
        "canonical": {
            "q_h": tax.high_fraction,
            "viable_information": tax.viable_information_rate,
            "ordinary_information": tax.ordinary_information_rate,
            "characteristic_time_inflation": tax.characteristic_time_inflation,
            "finite_viable_mean_queries": viable["mean_queries"],
            "finite_viable_mean_reader_risk": viable["mean_reader_risk"],
            "finite_viable_population_reader_risk": viable["population_reader_risk"],
        },
        "ridge_witness": {
            "q1_zero_risk": ridge.second_endpoint_risk,
            "midpoint_risk": ridge.midpoint_risk,
            "q1_one_risk": ridge.first_endpoint_risk,
            "threshold": ridge.risk_threshold,
        },
    }


def write_outputs(payload: dict[str, object]) -> None:
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    canonical = payload["canonical"]
    ridge = payload["ridge_witness"]
    lines = [
        "# N66 Manuscript Audit",
        "",
        f"Status: `{payload['status']}`",
        "",
        "## Layout and build",
        "",
        f"- PDF pages: `{payload['pages']}` on US Letter.",
        f"- Page 8 first line: `{payload['page8_first_line']}`.",
        "- Final LaTeX log: zero overfull, underfull, warning, or undefined-reference messages.",
        f"- Formal objects: `{payload['formal_counts']}`.",
        "",
        "## Citation closure",
        "",
        f"- In-text citation keys: `{payload['citation_count']}`.",
        f"- Bibliography entries: `{payload['bibliography_entry_count']}`.",
        "- Every citation resolves and every bibliography entry is used.",
        "",
        "## Numerical locks",
        "",
        f"- Canonical optimizer: `q_h={canonical['q_h']:.12f}`.",
        f"- Information: `I_viab={canonical['viable_information']:.12f}`, "
        f"`I_ord={canonical['ordinary_information']:.12f}`.",
        f"- Characteristic-time inflation: `{canonical['characteristic_time_inflation']:.12f}`.",
        f"- Finite viable policy at delta=1e-6: mean queries "
        f"`{canonical['finite_viable_mean_queries']:.4f}`, mean reader risk "
        f"`{canonical['finite_viable_mean_reader_risk']:.6f}`, population risk "
        f"`{canonical['finite_viable_population_reader_risk']:.6f}`.",
        f"- Ridge witness risks `(q1=0, 1/2, 1)`: "
        f"`({ridge['q1_zero_risk']:.6f}, {ridge['midpoint_risk']:.6f}, "
        f"{ridge['q1_one_risk']:.6f})` at threshold `{ridge['threshold']}`.",
        "",
        "## Finite-evidence scope flags",
        "",
        f"- Wald means directly inside the analytic interval: "
        f"`{payload['direct_wald_cells']}/24`; all `24/24` pass the locked five-SE audit.",
        f"- Per-run reader-safety frequency at delta=1e-6 for the finite interior policy: "
        f"`{payload['finite_reader_success_at_delta_1e_6']:.5f}`.",
        "- Therefore the finite panel supports mean-risk and stopping-time behavior, not the theorem's asymptotic high-probability reader-safety event.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        payload = run()
    except Exception as exc:  # pragma: no cover - command-line failure report
        print(f"FAIL_N66_MANUSCRIPT_AUDIT: {exc}")
        return 1
    write_outputs(payload)
    print(payload["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
