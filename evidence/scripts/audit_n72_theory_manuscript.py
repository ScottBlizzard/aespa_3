from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PAPER_DIR = ROOT / "aaai2027_theory"
TEX_PATH = PAPER_DIR / "paper.tex"
PDF_PATH = PAPER_DIR / "paper.pdf"
LOG_PATH = PAPER_DIR / "paper.log"
BIB_PATH = PAPER_DIR / "references.bib"
FORMAL_PATH = ROOT / "analysis" / "n72_append_only_transition_debt_20260716.json"
OUTPUT_AUDIT_PATH = ROOT / "analysis" / "n72_output_audit_20260716.json"
N69_PATH = ROOT / "analysis" / "n69_component_persistent_reader_20260716.json"
N70_PATH = ROOT / "analysis" / "n70_phase_balanced_oracle_20260716.json"
REPORT_PATH = ROOT / "analysis" / "n72_manuscript_audit_20260716.md"
JSON_PATH = ROOT / "analysis" / "n72_manuscript_audit_20260716.json"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _assert_close(actual: float, expected: float, tolerance: float, label: str) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance):
        raise AssertionError(
            f"{label}: expected {expected}, got {actual} (tolerance {tolerance})"
        )


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""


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
        re.findall(
            r"^\s*@(?:article|book|inproceedings|misc)\s*\{\s*([^,\s]+)",
            bib,
            flags=re.MULTILINE | re.IGNORECASE,
        )
    )


def _row(
    rows: list[dict[str, object]], direction: str, retained_records: int
) -> dict[str, object]:
    matches = [
        row
        for row in rows
        if row["direction"] == direction
        and int(row["retained_records"]) == retained_records
    ]
    if len(matches) != 1:
        raise AssertionError(
            f"expected one {direction}, n={retained_records} row; got {len(matches)}"
        )
    return matches[0]


def run() -> dict[str, object]:
    exact_csv = ROOT / "analysis" / "n72_append_only_transition_debt_20260716_exact.csv"
    noisy_csv = ROOT / "analysis" / "n72_append_only_transition_debt_20260716_noisy.csv"
    primary_pdfs = {
        "blanchard_lee_scott_novelty_2010.pdf": (
            ROOT / "papers" / "n72" / "blanchard_lee_scott_novelty_2010.pdf"
        ),
        "zhu_et_al_mpe_2023.pdf": ROOT / "papers" / "n72" / "zhu_et_al_mpe_2023.pdf",
        "turchetta_et_al_safe_exploration_2016.pdf": (
            ROOT / "papers" / "n72" / "turchetta_et_al_safe_exploration_2016.pdf"
        ),
    }
    required_paths = [
        TEX_PATH,
        PDF_PATH,
        LOG_PATH,
        BIB_PATH,
        FORMAL_PATH,
        exact_csv,
        noisy_csv,
        OUTPUT_AUDIT_PATH,
        N69_PATH,
        N70_PATH,
        ROOT / "analysis" / "n72_append_only_transition_debt_preregister_20260716.md",
        ROOT / "analysis" / "n72_transition_debt_collision_audit_20260716.md",
        ROOT / "analysis" / "n69_component_persistent_preregister_20260716.md",
        ROOT / "analysis" / "n70_phase_balanced_oracle_preregister_20260716.md",
        ROOT / "analysis" / "n71_figure_manifest_20260716.json",
        ROOT / "analysis" / "paper_assets" / "figure_n71_component_persistent_reader.pdf",
        PAPER_DIR / "figures" / "figure_component_persistent_reader.pdf",
        *primary_pdfs.values(),
    ]
    missing = [
        str(path.relative_to(ROOT)).replace("\\", "/")
        for path in required_paths
        if not path.is_file()
    ]
    if missing:
        raise AssertionError(f"missing N72 manuscript artifacts: {missing}")

    tex = TEX_PATH.read_text(encoding="utf-8")
    log = LOG_PATH.read_text(encoding="utf-8", errors="replace")
    bib = BIB_PATH.read_text(encoding="utf-8")
    formal = json.loads(FORMAL_PATH.read_text(encoding="utf-8"))
    output_audit = json.loads(OUTPUT_AUDIT_PATH.read_text(encoding="utf-8"))
    n69 = json.loads(N69_PATH.read_text(encoding="utf-8"))
    n70 = json.loads(N70_PATH.read_text(encoding="utf-8"))

    warning_patterns = {
        "overfull": r"Overfull \\[hv]box",
        "underfull": r"Underfull \\[hv]box",
        "latex_warning": r"LaTeX Warning:",
        "package_warning": r"Package [^\n]+ Warning:",
        "undefined": r"undefined references?|undefined citations?",
        "aaai_error": r"Package aaai Error:",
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
    page_text: list[str] = []
    page_sizes: list[list[float]] = []
    for index, page in enumerate(reader.pages, start=1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        _assert_close(width, 612.0, 0.5, f"page {index} width")
        _assert_close(height, 792.0, 0.5, f"page {index} height")
        page_sizes.append([width, height])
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
        "propositions": tex.count(r"\begin{proposition}"),
        "figures": tex.count(r"\begin{figure}"),
        "figure_stars": tex.count(r"\begin{figure*}"),
    }
    expected_counts = {
        "definitions": 1,
        "theorems": 3,
        "propositions": 1,
        "figures": 1,
        "figure_stars": 2,
    }
    if formal_counts != expected_counts:
        raise AssertionError(
            f"formal-object count changed: {formal_counts} != {expected_counts}"
        )
    labels = re.findall(r"\\label\{([^}]+)\}", tex)
    duplicate_labels = sorted({label for label in labels if labels.count(label) > 1})
    if duplicate_labels:
        raise AssertionError(f"duplicate LaTeX labels: {duplicate_labels}")

    citations = _extract_citations(tex)
    bib_keys = _extract_bib_keys(bib)
    if citations != bib_keys:
        raise AssertionError(
            "bibliography closure failed: "
            f"missing={sorted(citations - bib_keys)}, "
            f"unused={sorted(bib_keys - citations)}"
        )
    if len(citations) != 19:
        raise AssertionError(f"expected 19 closed citations, got {len(citations)}")
    required_citations = {
        "blanchard2010novelty",
        "zhu2023mixture",
        "turchetta2016safe",
        "degenne2019pure",
        "poiani2026nonasymptotic",
        "carlsson2024pure",
        "das2026learning",
    }
    if not required_citations.issubset(citations):
        raise AssertionError(
            f"collision citations missing: {sorted(required_citations - citations)}"
        )

    required_tex = [
        r"\title{Viable Information and Transition Debt under Mandatory Response Reuse}",
        r"\label{eq:transition-debt}",
        r"\begin{proposition}[Append-only component-transition debt]",
        r"Starting from the ridge midpoint",
        r"toward either selected",
        r"not a new generic distance",
        r"debt is directional and can be infinite",
        r"It applies to a selected component",
        r"\begin{theorem}[Conditional component achievability]",
        r"q_\tau&\in C_{\widehat\theta,L}",
        r"\text{on every release}",
        r"$16.8829$ and $32.3622$",
        r"$1.9169\times$",
        r"$1689$ and $3237$",
        r"$1699.82$ and $3253.26$",
        r"$0.641\%$ and",
        r"$0.502\%$",
        r"All 12 preregistered gates passed",
        r"none of $32{,}000$ noisy paths",
        r"N69 Part A's only failure",
        r"explicitly post-diagnostic evidence",
        r"itself is not our claim",
        r"The guard does not reject data",
    ]
    missing_tex = [value for value in required_tex if value not in tex]
    if missing_tex:
        raise AssertionError(f"paper is missing N72 scope/value locks: {missing_tex}")
    forbidden_tex = [
        "new generic transition distance",
        "universal component-transition lower bound",
        "pathwise safe throughout acquisition",
        "N69 passed all gates",
        "untouched confirmation",
    ]
    present_forbidden = [value for value in forbidden_tex if value in tex]
    if present_forbidden:
        raise AssertionError(f"forbidden scope language present: {present_forbidden}")

    if formal["status"] != "PASS_N72_APPEND_ONLY_TRANSITION_DEBT":
        raise AssertionError(f"N72 status changed: {formal['status']}")
    gates = formal["gates"]
    if len(gates) != 12 or not all(gates.values()):
        raise AssertionError(f"N72 gate closure changed: {gates}")
    if len(formal["exact_rows"]) != 6 or len(formal["noisy_rows"]) != 6:
        raise AssertionError("N72 must retain six exact and six noisy rows")
    protocol = formal["locked_protocol"]
    if protocol["retained_counts"] != [20, 50, 100]:
        raise AssertionError("N72 retained-count grid changed")
    if protocol["repeats"] != [8000, 5000, 3000]:
        raise AssertionError("N72 repeat schedule changed")
    if protocol["base_seed"] != 72101 or protocol["correction_noise_scale"] != 0.1:
        raise AssertionError("N72 seed or correction-noise scale changed")

    right_debt = float(formal["point_debts"]["mid_to_right"]["new_to_retained_ratio"])
    left_debt = float(formal["point_debts"]["mid_to_left"]["new_to_retained_ratio"])
    debt_ratio = left_debt / right_debt
    _assert_close(right_debt, 16.882904044802874, 1e-13, "right transition debt")
    _assert_close(left_debt, 32.36219493909252, 1e-13, "left transition debt")
    _assert_close(debt_ratio, 1.9168618653053762, 1e-13, "debt asymmetry")

    exact_right = _row(formal["exact_rows"], "mid_to_right", 100)
    exact_left = _row(formal["exact_rows"], "mid_to_left", 100)
    if (
        int(exact_right["predicted_minimum_additions"]),
        int(exact_left["predicted_minimum_additions"]),
    ) != (1689, 3237):
        raise AssertionError("N72 exact n=100 first-entry counts changed")
    if not all(bool(row["entry_in_selected_component"]) for row in formal["exact_rows"]):
        raise AssertionError("an exact N72 entry is outside its selected component")
    if not all(bool(row["entry_reader_safe"]) for row in formal["exact_rows"]):
        raise AssertionError("an exact N72 entry is reader-unsafe")
    if any(bool(row["previous_in_selected_component"]) for row in formal["exact_rows"]):
        raise AssertionError("an N72 predecessor is already in the selected component")

    noisy_right = _row(formal["noisy_rows"], "mid_to_right", 100)
    noisy_left = _row(formal["noisy_rows"], "mid_to_left", 100)
    _assert_close(
        float(noisy_right["mean_additions"]),
        1699.8186666666666,
        1e-12,
        "N72 noisy right mean",
    )
    _assert_close(
        float(noisy_left["mean_additions"]),
        3253.263,
        1e-12,
        "N72 noisy left mean",
    )
    _assert_close(
        float(noisy_right["relative_reader_only_excess"]),
        0.006405368067890206,
        1e-15,
        "N72 noisy right excess",
    )
    _assert_close(
        float(noisy_left["relative_reader_only_excess"]),
        0.005024096385542144,
        1e-15,
        "N72 noisy left excess",
    )
    total_paths = sum(int(row["repeats"]) for row in formal["noisy_rows"])
    if total_paths != 32000:
        raise AssertionError(f"expected 32,000 N72 paths, got {total_paths}")
    for row in formal["noisy_rows"]:
        if int(row["cap_hit_count"]) != 0:
            raise AssertionError("an N72 noisy cell hit its locked cap")
        if int(row["release_alignment_violation_count"]) != 0:
            raise AssertionError("an N72 noisy release is component-misaligned")
        if int(row["release_risk_violation_count"]) != 0:
            raise AssertionError("an N72 noisy release is reader-unsafe")
        if int(row["released_count"]) != int(row["repeats"]):
            raise AssertionError("an N72 noisy path did not release")

    if output_audit["status"] != "PASS_N72_OUTPUT_AUDIT":
        raise AssertionError(f"N72 output audit changed: {output_audit['status']}")
    if len(output_audit["checks"]) != 12 or not all(output_audit["checks"].values()):
        raise AssertionError(f"N72 output-audit checks changed: {output_audit['checks']}")
    formal_files = {
        FORMAL_PATH.name: FORMAL_PATH,
        exact_csv.name: exact_csv,
        noisy_csv.name: noisy_csv,
    }
    for name, path in formal_files.items():
        if _sha256(path) != output_audit["formal_output_sha256"][name]:
            raise AssertionError(f"formal N72 artifact hash changed: {name}")
    for name, path in primary_pdfs.items():
        if _sha256(path) != output_audit["primary_pdf_sha256"][name]:
            raise AssertionError(f"N72 primary-source PDF hash changed: {name}")

    if n69["status"] != "FAIL_N69_COMPONENT_PERSISTENT_READER":
        raise AssertionError(f"N69 status changed: {n69['status']}")
    failed_part_a = sorted(
        key for key, value in n69["gates"]["part_a"].items() if not value
    )
    if failed_part_a != ["alternating_fraction_between_0_49_and_0_51"]:
        raise AssertionError(f"N69 failure identity changed: {failed_part_a}")
    if len(n69["gates"]["part_b"]) != 8 or not all(n69["gates"]["part_b"].values()):
        raise AssertionError("N69 Part B gate closure changed")
    if n70["status"] != "PASS_N70_PHASE_BALANCED_ORACLE_AVERAGING":
        raise AssertionError(f"N70 status changed: {n70['status']}")
    if len(n70["gates"]) != 7 or not all(n70["gates"].values()):
        raise AssertionError("N70 seven-gate closure changed")
    if n70["locked_protocol"]["post_diagnostic_of"] != "N69 fixed-phase balance failure":
        raise AssertionError("N70 post-diagnostic identity changed")

    generated_figure = (
        ROOT / "analysis" / "paper_assets" / "figure_n71_component_persistent_reader.pdf"
    )
    paper_figure = PAPER_DIR / "figures" / "figure_component_persistent_reader.pdf"
    if _sha256(generated_figure) != _sha256(paper_figure):
        raise AssertionError("canonical component-persistence figure is not synced")

    return {
        "status": "PASS_N72_MANUSCRIPT_AUDIT",
        "paper": str(PDF_PATH.relative_to(ROOT)).replace("\\", "/"),
        "paper_sha256": _sha256(PDF_PATH),
        "pages": len(reader.pages),
        "page_sizes_points": page_sizes,
        "page8_first_line": page8_first_line,
        "latex_warning_counts": warning_counts,
        "formal_counts": formal_counts,
        "citation_count": len(citations),
        "bibliography_entry_count": len(bib_keys),
        "n72_status": formal["status"],
        "n72_output_audit_status": output_audit["status"],
        "n72_gates_passing": sum(bool(value) for value in gates.values()),
        "n72_total_noisy_paths": total_paths,
        "transition_debts": {"right": right_debt, "left": left_debt},
        "transition_debt_ratio": debt_ratio,
        "n100_exact_additions": {
            "right": int(exact_right["predicted_minimum_additions"]),
            "left": int(exact_left["predicted_minimum_additions"]),
        },
        "n100_noisy_mean_additions": {
            "right": float(noisy_right["mean_additions"]),
            "left": float(noisy_left["mean_additions"]),
        },
        "n100_relative_reader_excess": {
            "right": float(noisy_right["relative_reader_only_excess"]),
            "left": float(noisy_left["relative_reader_only_excess"]),
        },
        "n69_status": n69["status"],
        "n69_failed_part_a_gates": failed_part_a,
        "n69_part_b_gates_passing": sum(
            bool(value) for value in n69["gates"]["part_b"].values()
        ),
        "n70_status": n70["status"],
        "n70_gates_passing": sum(bool(value) for value in n70["gates"].values()),
        "primary_pdf_count": len(primary_pdfs),
    }


def write_outputs(payload: dict[str, object]) -> None:
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    debts = payload["transition_debts"]
    exact = payload["n100_exact_additions"]
    noisy = payload["n100_noisy_mean_additions"]
    excess = payload["n100_relative_reader_excess"]
    assert isinstance(debts, dict)
    assert isinstance(exact, dict)
    assert isinstance(noisy, dict)
    assert isinstance(excess, dict)
    lines = [
        "# N72 Manuscript Audit",
        "",
        f"Status: {payload['status']}",
        "",
        "## Build and layout",
        "",
        f"- PDF: {payload['pages']} US-Letter pages; SHA256 `{payload['paper_sha256']}`.",
        f"- Page 8 first nonempty line: {payload['page8_first_line']}; page 7 has no References heading.",
        "- Final LaTeX log has zero warnings, overfull/underfull boxes, undefined citations, or undefined references.",
        f"- Formal objects: {payload['formal_counts']}.",
        f"- Citation closure: {payload['citation_count']} cited keys and {payload['bibliography_entry_count']} used bibliography entries.",
        "",
        "## N72 evidence lock",
        "",
        f"- Formal status: {payload['n72_status']}; independent output audit: {payload['n72_output_audit_status']}.",
        f"- All {payload['n72_gates_passing']}/12 preregistered gates pass across {payload['n72_total_noisy_paths']:,} noisy paths.",
        f"- Directional debts: right {debts['right']:.12f}, left {debts['left']:.12f}; ratio {payload['transition_debt_ratio']:.12f}.",
        f"- At n=100, exact first entries are {exact['right']} and {exact['left']}; noisy means are {noisy['right']:.6f} and {noisy['left']:.6f}.",
        f"- Relative noisy excess is {100 * excess['right']:.3f}% and {100 * excess['left']:.3f}%; no cap, alignment, or release-risk violation occurs.",
        f"- All three primary-source PDFs are hash-locked; generic mixture proportion and safe reachability are explicitly not claimed as new.",
        "",
        "## Historical and scope locks",
        "",
        f"- N69 remains {payload['n69_status']}; only its parity-balance nuisance gate fails, while Part B passes {payload['n69_part_b_gates_passing']}/8 gates.",
        f"- N70 remains {payload['n70_status']} with {payload['n70_gates_passing']}/7 gates and is explicitly post-diagnostic.",
        "- The proposition is restricted to append-only entry into a selected reader component; debt is directional and may be infinite.",
        "- The algorithmic theorem remains conditional on supplied components/oracles and direct full-ledger risk evaluation.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        payload = run()
    except Exception as exc:  # pragma: no cover - command-line failure report
        print(f"FAIL_N72_MANUSCRIPT_AUDIT: {exc}")
        return 1
    write_outputs(payload)
    print(payload["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
