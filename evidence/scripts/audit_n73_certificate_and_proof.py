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
SUPP_TEX_PATH = PAPER_DIR / "supplement.tex"
SUPP_PDF_PATH = PAPER_DIR / "supplement.pdf"
SUPP_LOG_PATH = PAPER_DIR / "supplement.log"
BIB_PATH = PAPER_DIR / "references.bib"

FORMAL_PATH = ROOT / "analysis" / "n72_append_only_transition_debt_20260716.json"
OUTPUT_AUDIT_PATH = ROOT / "analysis" / "n72_output_audit_20260716.json"
N69_PATH = ROOT / "analysis" / "n69_component_persistent_reader_20260716.json"
N70_PATH = ROOT / "analysis" / "n70_phase_balanced_oracle_20260716.json"

REPORT_PATH = ROOT / "analysis" / "n73_certificate_and_proof_audit_20260716.md"
JSON_PATH = ROOT / "analysis" / "n73_certificate_and_proof_audit_20260716.json"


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


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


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


def _inspect_log(path: Path) -> dict[str, int]:
    log = path.read_text(encoding="utf-8", errors="replace")
    patterns = {
        "overfull": r"Overfull \\[hv]box",
        "underfull": r"Underfull \\[hv]box",
        "latex_warning": r"LaTeX Warning:",
        "package_warning": r"Package [^\n]+ Warning:",
        "undefined": r"undefined references?|undefined citations?",
        "aaai_error": r"Package aaai Error:",
        "latex_error": r"^! ",
    }
    counts = {
        name: len(re.findall(pattern, log, flags=re.IGNORECASE | re.MULTILINE))
        for name, pattern in patterns.items()
    }
    if any(counts.values()):
        raise AssertionError(f"LaTeX log is not clean ({path.name}): {counts}")
    return counts


def _inspect_pdf(path: Path, expected_pages: int) -> tuple[PdfReader, list[str], list[list[float]]]:
    reader = PdfReader(path)
    if len(reader.pages) != expected_pages:
        raise AssertionError(
            f"{path.name}: expected {expected_pages} pages, got {len(reader.pages)}"
        )
    page_text: list[str] = []
    page_sizes: list[list[float]] = []
    for index, page in enumerate(reader.pages, start=1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        _assert_close(width, 612.0, 0.5, f"{path.name} page {index} width")
        _assert_close(height, 792.0, 0.5, f"{path.name} page {index} height")
        page_sizes.append([width, height])
        page_text.append(page.extract_text() or "")
    return reader, page_text, page_sizes


def _require_strings(text: str, required: list[str], label: str) -> None:
    flat = _flat(text)
    missing = [value for value in required if value not in flat]
    if missing:
        raise AssertionError(f"{label} is missing locked language: {missing}")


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


def _locked_qa_images(directory: Path, stem: str, count: int) -> list[Path]:
    paths = [directory / f"{stem}-{index}.png" for index in range(1, count + 1)]
    missing = [str(path.relative_to(ROOT)).replace("\\", "/") for path in paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing visual-QA renders: {missing}")
    too_small = [path.name for path in paths if path.stat().st_size < 10_000]
    if too_small:
        raise AssertionError(f"visual-QA renders are unexpectedly small: {too_small}")
    return paths


def run() -> dict[str, object]:
    exact_csv = ROOT / "analysis" / "n72_append_only_transition_debt_20260716_exact.csv"
    noisy_csv = ROOT / "analysis" / "n72_append_only_transition_debt_20260716_noisy.csv"
    source_path = ROOT / "src" / "component_sticky_reader.py"
    test_path = ROOT / "src" / "test_component_sticky_reader.py"
    required_paths = [
        TEX_PATH,
        PDF_PATH,
        LOG_PATH,
        SUPP_TEX_PATH,
        SUPP_PDF_PATH,
        SUPP_LOG_PATH,
        BIB_PATH,
        FORMAL_PATH,
        exact_csv,
        noisy_csv,
        OUTPUT_AUDIT_PATH,
        N69_PATH,
        N70_PATH,
        ROOT / "analysis" / "n72_append_only_transition_debt_preregister_20260716.md",
        ROOT / "analysis" / "n72_transition_debt_collision_audit_20260716.md",
        ROOT / "analysis" / "n72_reverse_outline_20260716.md",
        ROOT / "review" / "n72_post_transition_debt_strict_review_20260716.md",
        source_path,
        test_path,
    ]
    missing = [
        str(path.relative_to(ROOT)).replace("\\", "/")
        for path in required_paths
        if not path.is_file()
    ]
    if missing:
        raise AssertionError(f"missing N73 artifacts: {missing}")

    tex = TEX_PATH.read_text(encoding="utf-8")
    supp_tex = SUPP_TEX_PATH.read_text(encoding="utf-8")
    bib = BIB_PATH.read_text(encoding="utf-8")
    source = source_path.read_text(encoding="utf-8")
    tests = test_path.read_text(encoding="utf-8")
    formal = json.loads(FORMAL_PATH.read_text(encoding="utf-8"))
    output_audit = json.loads(OUTPUT_AUDIT_PATH.read_text(encoding="utf-8"))
    n69 = json.loads(N69_PATH.read_text(encoding="utf-8"))
    n70 = json.loads(N70_PATH.read_text(encoding="utf-8"))

    checks: dict[str, bool] = {}

    main_log_counts = _inspect_log(LOG_PATH)
    supp_log_counts = _inspect_log(SUPP_LOG_PATH)
    checks["both_latex_logs_are_clean"] = True

    main_reader, main_page_text, main_page_sizes = _inspect_pdf(PDF_PATH, 8)
    supp_reader, _, supp_page_sizes = _inspect_pdf(SUPP_PDF_PATH, 5)
    if _first_nonempty_line(main_page_text[7]) != "References":
        raise AssertionError(
            "page 8 must start with References, got "
            f"{_first_nonempty_line(main_page_text[7])!r}"
        )
    if "References" in main_page_text[6]:
        raise AssertionError("References starts before page 8")
    checks["main_is_seven_body_pages_plus_page8_references"] = True
    checks["supplement_is_five_us_letter_pages"] = True

    main_counts = {
        "definitions": tex.count(r"\begin{definition}"),
        "theorems": tex.count(r"\begin{theorem}"),
        "propositions": tex.count(r"\begin{proposition}"),
        "figures": tex.count(r"\begin{figure}"),
        "figure_stars": tex.count(r"\begin{figure*}"),
    }
    expected_main_counts = {
        "definitions": 1,
        "theorems": 3,
        "propositions": 1,
        "figures": 1,
        "figure_stars": 2,
    }
    if main_counts != expected_main_counts:
        raise AssertionError(
            f"main formal-object count changed: {main_counts} != {expected_main_counts}"
        )
    supp_counts = {
        "definitions": supp_tex.count(r"\begin{definition}"),
        "theorems": supp_tex.count(r"\begin{theorem}"),
        "lemmas": supp_tex.count(r"\begin{lemma}"),
        "propositions": supp_tex.count(r"\begin{proposition}"),
        "remarks": supp_tex.count(r"\begin{remark}"),
    }
    expected_supp_counts = {
        "definitions": 1,
        "theorems": 3,
        "lemmas": 8,
        "propositions": 1,
        "remarks": 1,
    }
    if supp_counts != expected_supp_counts:
        raise AssertionError(
            f"supplement formal-object count changed: {supp_counts} != {expected_supp_counts}"
        )
    for label, content in (("main", tex), ("supplement", supp_tex)):
        labels = re.findall(r"\\label\{([^}]+)\}", content)
        duplicates = sorted({item for item in labels if labels.count(item) > 1})
        if duplicates:
            raise AssertionError(f"duplicate {label} LaTeX labels: {duplicates}")
    checks["formal_object_and_label_counts_are_locked"] = True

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
    checks["nineteen_reference_collision_closed_bibliography"] = True

    internal_identifier = re.compile(r"\bN(?:6[5-9]|7[0-3])\b")
    for label, content in (("main", tex), ("supplement", supp_tex)):
        matches = sorted(set(internal_identifier.findall(content)))
        if matches:
            raise AssertionError(f"reader-facing {label} contains internal IDs: {matches}")
    checks["reader_facing_sources_have_no_internal_run_ids"] = True

    required_main = [
        r"\title{Viable Information under Mandatory Response Reuse}",
        "ledger-measurable release certificate",
        r"uniformly $\alpha_L$-valid",
        r"Let $\mathcal F_t$ be the ledger filtration",
        r"$\mathcal T_L$ the complete-block check times",
        r"\Prob_\theta(\text{all releases reader-safe})",
        r"\geq1-\alpha_L",
        "This is a fixed-time certificate; a sequential release rule must supply the uniform certificate defined below.",
        r"$U_t=\|\widehat w_t\|_2^2$ is an exact ledger certificate",
        "pathwise when the certificate is exact",
        r"\begin{theorem}[Conditional component achievability]",
        r"\begin{proposition}[Append-only component-transition debt]",
        "not a new generic distance",
        "transition debt is directional and can be infinite",
        "It applies to a selected component",
        "$16.8829$ and $32.3622$",
        r"$1.9169\times$",
        "$1689$ and $3237$",
        "$1699.82$ and $3253.26$",
        "All 12 preregistered gates passed",
        r"none of $32{,}000$ noisy paths",
        "companion fixed-phase run remains formally failed",
        "explicitly post-diagnostic",
    ]
    _require_strings(tex, required_main, "main manuscript")
    forbidden_main = [
        "universal component-transition lower bound",
        "N69 passed all gates",
        "untouched confirmation",
        "pathwise safe throughout acquisition",
        "direct full-ledger risk evaluation",
    ]
    present_forbidden = [value for value in forbidden_main if value in _flat(tex)]
    if present_forbidden:
        raise AssertionError(f"forbidden main-paper language present: {present_forbidden}")
    checks["main_certificate_scope_and_numeric_claims_are_locked"] = True

    required_supplement = [
        r"\textit{Viable Information under Mandatory Response Reuse}",
        r"\section{Component-persistent block test}",
        r"\subsection{Executable release-certificate interface}",
        r"\begin{definition}[Uniform release certificate]",
        "The algorithm consumes $U_t$ as an observable input and never evaluates the unknown environment label.",
        r"$U_t=\|\widehat w_t-w^\star\|_2^2$ is a function of the retained ledger",
        "This fixed-time construction is not silently reused as the uniform release certificate below",
        "an anytime implementation must supply",
        r"\begin{theorem}[Conditional component achievability]",
        "When the certificate is exact, release safety is pathwise.",
        r"\begin{remark}[Scope]",
        "It assumes supplied components, blocks, and a valid certificate",
        "A matching equality further requires a stopped lower bound",
    ]
    _require_strings(supp_tex, required_supplement, "supplement")
    checks["supplement_defines_and_proves_the_certificate_interface"] = True

    required_source = [
        "def exact_ridge_ledger_certificate(",
        "Exact ledger-measurable risk certificate for the ridge witness.",
        "def empirical_ridge_reader_risk(",
        "return exact_ridge_ledger_certificate(",
    ]
    _require_strings(source, required_source, "component-sticky implementation")
    required_tests = [
        "def test_exact_certificate_uses_only_retained_ledger_statistics",
        "certificate = exact_ridge_ledger_certificate(",
        "legacy = empirical_ridge_reader_risk(",
    ]
    _require_strings(tests, required_tests, "component-sticky tests")
    checks["named_exact_certificate_is_executable_and_tested"] = True

    if formal["status"] != "PASS_N72_APPEND_ONLY_TRANSITION_DEBT":
        raise AssertionError(f"N72 status changed: {formal['status']}")
    gates = formal["gates"]
    if len(gates) != 12 or not all(gates.values()):
        raise AssertionError(f"N72 gate closure changed: {gates}")
    if len(formal["exact_rows"]) != 6 or len(formal["noisy_rows"]) != 6:
        raise AssertionError("N72 must retain six exact and six noisy rows")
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
    noisy_right = _row(formal["noisy_rows"], "mid_to_right", 100)
    noisy_left = _row(formal["noisy_rows"], "mid_to_left", 100)
    _assert_close(float(noisy_right["mean_additions"]), 1699.8186666666666, 1e-12, "N72 noisy right mean")
    _assert_close(float(noisy_left["mean_additions"]), 3253.263, 1e-12, "N72 noisy left mean")
    total_paths = sum(int(row["repeats"]) for row in formal["noisy_rows"])
    if total_paths != 32_000:
        raise AssertionError(f"expected 32,000 N72 paths, got {total_paths}")
    for row in formal["noisy_rows"]:
        if int(row["cap_hit_count"]) != 0:
            raise AssertionError("an N72 noisy cell hit its locked cap")
        if int(row["release_alignment_violation_count"]) != 0:
            raise AssertionError("an N72 noisy release is component-misaligned")
        if int(row["release_risk_violation_count"]) != 0:
            raise AssertionError("an N72 noisy release is reader-unsafe")
    checks["n72_formal_transition_debt_evidence_is_frozen"] = True

    if output_audit["status"] != "PASS_N72_OUTPUT_AUDIT":
        raise AssertionError(f"N72 output audit changed: {output_audit['status']}")
    if len(output_audit["checks"]) != 12 or not all(output_audit["checks"].values()):
        raise AssertionError(f"N72 output-audit checks changed: {output_audit['checks']}")
    for path in (FORMAL_PATH, exact_csv, noisy_csv):
        if _sha256(path) != output_audit["formal_output_sha256"][path.name]:
            raise AssertionError(f"formal N72 artifact hash changed: {path.name}")
    checks["n72_independent_output_audit_and_hashes_are_frozen"] = True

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
    checks["n69_failure_and_n70_post_diagnostic_identity_are_preserved"] = True

    main_qa = _locked_qa_images(
        ROOT / "analysis" / "paper_assets" / "qa" / "n73_certificate", "final2", 8
    )
    supp_qa = _locked_qa_images(
        ROOT / "analysis" / "paper_assets" / "qa" / "n73_supplement", "final", 5
    )
    checks["latest_main_and_supplement_visual_qa_renders_exist"] = True

    if len(checks) != 13 or not all(checks.values()):
        raise AssertionError(f"expected 13 passing N73 audit checks, got {checks}")

    return {
        "schema_version": 1,
        "status": "PASS_N73_CERTIFICATE_AND_PROOF_AUDIT",
        "checks": checks,
        "main_paper": {
            "path": str(PDF_PATH.relative_to(ROOT)).replace("\\", "/"),
            "sha256": _sha256(PDF_PATH),
            "pages": len(main_reader.pages),
            "page_sizes_points": main_page_sizes,
            "page8_first_line": _first_nonempty_line(main_page_text[7]),
            "latex_warning_counts": main_log_counts,
            "formal_counts": main_counts,
        },
        "supplement": {
            "path": str(SUPP_PDF_PATH.relative_to(ROOT)).replace("\\", "/"),
            "sha256": _sha256(SUPP_PDF_PATH),
            "pages": len(supp_reader.pages),
            "page_sizes_points": supp_page_sizes,
            "latex_warning_counts": supp_log_counts,
            "formal_counts": supp_counts,
        },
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
        "n69_status": n69["status"],
        "n69_failed_part_a_gates": failed_part_a,
        "n69_part_b_gates_passing": sum(
            bool(value) for value in n69["gates"]["part_b"].values()
        ),
        "n70_status": n70["status"],
        "n70_gates_passing": sum(bool(value) for value in n70["gates"].values()),
        "main_visual_qa_count": len(main_qa),
        "supplement_visual_qa_count": len(supp_qa),
    }


def write_outputs(payload: dict[str, object]) -> None:
    JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    main = payload["main_paper"]
    supplement = payload["supplement"]
    debts = payload["transition_debts"]
    exact = payload["n100_exact_additions"]
    noisy = payload["n100_noisy_mean_additions"]
    assert isinstance(main, dict)
    assert isinstance(supplement, dict)
    assert isinstance(debts, dict)
    assert isinstance(exact, dict)
    assert isinstance(noisy, dict)
    lines = [
        "# N73 Certificate and Proof Audit",
        "",
        f"Status: {payload['status']}",
        "",
        "## Manuscript closure",
        "",
        f"- Main PDF: {main['pages']} US-Letter pages; page 8 starts with References; SHA256 `{main['sha256']}`.",
        f"- Supplement: {supplement['pages']} US-Letter pages; SHA256 `{supplement['sha256']}`.",
        "- Both final LaTeX logs have zero warnings, overfull/underfull boxes, undefined citations, undefined references, or errors.",
        f"- Main formal objects: {main['formal_counts']}; supplement formal objects: {supplement['formal_counts']}.",
        f"- Citation closure: {payload['citation_count']} cited keys and {payload['bibliography_entry_count']} used bibliography entries.",
        f"- Visual QA lock: {payload['main_visual_qa_count']} main-paper pages and {payload['supplement_visual_qa_count']} supplement pages.",
        "",
        "## Certificate and proof closure",
        "",
        "- The release certificate is ledger-measurable, uniformly valid over complete-block checks, and exact when alpha is zero.",
        "- The main paper separates its fixed-time concentration result from the sequential certificate consumed by the algorithm.",
        "- The supplement gives the executable interface, eight supporting lemmas, the full conditional achievability proof, and an explicit scope remark.",
        "- The ridge certificate has a named implementation, a backward-compatible wrapper, and a retained-ledger unit test.",
        "- Reader-facing sources contain no internal run identifiers.",
        "",
        "## Frozen evidence identity",
        "",
        f"- N72 remains {payload['n72_status']} with {payload['n72_gates_passing']}/12 gates; its independent audit remains {payload['n72_output_audit_status']}.",
        f"- Directional debts are {debts['right']:.12f} and {debts['left']:.12f} (ratio {payload['transition_debt_ratio']:.12f}).",
        f"- At n=100, exact first entries remain {exact['right']} and {exact['left']}; noisy means remain {noisy['right']:.6f} and {noisy['left']:.6f} across {payload['n72_total_noisy_paths']:,} paths.",
        f"- N69 remains formally failed only on `{payload['n69_failed_part_a_gates'][0]}`, while Part B passes {payload['n69_part_b_gates_passing']}/8 gates.",
        f"- N70 remains {payload['n70_status']} with {payload['n70_gates_passing']}/7 gates and retains its post-diagnostic identity.",
        "",
        "## Decision",
        "",
        "N73 closes the proof-and-interface risk without broadening the empirical claim. The next admissible step is a separately preregistered debt-aware component-selection result; it must not overwrite these frozen artifacts.",
        "",
    ]
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        payload = run()
    except Exception as exc:  # pragma: no cover - command-line failure report
        print(f"FAIL_N73_CERTIFICATE_AND_PROOF_AUDIT: {exc}")
        return 1
    write_outputs(payload)
    print(payload["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
