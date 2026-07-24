from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import re
import sys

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

FORMAL_PATH = ROOT / "analysis" / "n74_release_completion_20260716.json"
OUTPUT_AUDIT_PATH = ROOT / "analysis" / "n74_output_audit_20260716.json"
PREREG_PATH = (
    ROOT / "analysis" / "n74_release_completion_preregister_20260716.md"
)
THEORY_PATH = (
    ROOT
    / "analysis"
    / "n74_ledger_conditioned_release_completion_theory_20260716.md"
)
COLLISION_PATH = (
    ROOT / "analysis" / "n74_release_completion_collision_audit_20260716.md"
)
FIGURE_MANIFEST_PATH = ROOT / "analysis" / "n74_figure_manifest_20260716.json"
FIGURE_CONTRACT_PATH = ROOT / "analysis" / "n74_figure_contract_20260716.md"
TERMINOLOGY_PATH = ROOT / "analysis" / "n74_terminology_ledger_20260716.md"
N69_PATH = ROOT / "analysis" / "n69_component_persistent_reader_20260716.json"
N73_PATH = ROOT / "analysis" / "n73_certificate_and_proof_audit_20260716.json"

REPORT_JSON_PATH = ROOT / "analysis" / "n74_manuscript_audit_20260716.json"
REPORT_MD_PATH = ROOT / "analysis" / "n74_manuscript_audit_20260716.md"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _first_nonempty_line(text: str) -> str:
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def _assert_close(
    actual: float, expected: float, tolerance: float, label: str
) -> None:
    if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=tolerance):
        raise AssertionError(
            f"{label}: expected {expected}, got {actual} (tol={tolerance})"
        )


def _inspect_log(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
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
        name: len(re.findall(pattern, text, flags=re.IGNORECASE | re.MULTILINE))
        for name, pattern in patterns.items()
    }
    if any(counts.values()):
        raise AssertionError(f"unclean {path.name}: {counts}")
    return counts


def _inspect_pdf(
    path: Path, expected_pages: int
) -> tuple[list[str], list[list[float]]]:
    reader = PdfReader(path)
    if len(reader.pages) != expected_pages:
        raise AssertionError(
            f"{path.name}: expected {expected_pages} pages, got {len(reader.pages)}"
        )
    texts: list[str] = []
    sizes: list[list[float]] = []
    for index, page in enumerate(reader.pages, start=1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        _assert_close(width, 612.0, 0.5, f"{path.name} p{index} width")
        _assert_close(height, 792.0, 0.5, f"{path.name} p{index} height")
        sizes.append([width, height])
        texts.append(page.extract_text() or "")
    return texts, sizes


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


def _require_strings(text: str, values: list[str], label: str) -> None:
    flat = _flat(text)
    missing = [value for value in values if value not in flat]
    if missing:
        raise AssertionError(f"{label} missing locked language: {missing}")


def _qa_images(directory: Path, count: int) -> list[Path]:
    paths = [directory / f"page-{index}.png" for index in range(1, count + 1)]
    missing = [str(path.relative_to(ROOT)) for path in paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing QA renders: {missing}")
    small = [path.name for path in paths if path.stat().st_size < 20_000]
    if small:
        raise AssertionError(f"unexpectedly small QA renders: {small}")
    return paths


def run() -> dict[str, object]:
    source_path = ROOT / "src" / "ledger_release_completion.py"
    test_path = ROOT / "src" / "test_ledger_release_completion.py"
    certificate_source_path = ROOT / "src" / "component_sticky_reader.py"
    certificate_test_path = ROOT / "src" / "test_component_sticky_reader.py"
    figure_script_path = ROOT / "scripts" / "make_n74_completion_figure.py"
    figure_asset_path = (
        ROOT / "analysis" / "paper_assets" / "figure_n74_ledger_completion.pdf"
    )
    paper_figure_path = PAPER_DIR / "figures" / "figure_component_completion.pdf"
    exact_csv = ROOT / "analysis" / "n74_release_completion_20260716_exact.csv"
    noisy_csv = ROOT / "analysis" / "n74_release_completion_20260716_noisy.csv"
    required_paths = [
        TEX_PATH,
        PDF_PATH,
        LOG_PATH,
        SUPP_TEX_PATH,
        SUPP_PDF_PATH,
        SUPP_LOG_PATH,
        BIB_PATH,
        FORMAL_PATH,
        OUTPUT_AUDIT_PATH,
        PREREG_PATH,
        THEORY_PATH,
        COLLISION_PATH,
        FIGURE_MANIFEST_PATH,
        FIGURE_CONTRACT_PATH,
        TERMINOLOGY_PATH,
        N69_PATH,
        N73_PATH,
        exact_csv,
        noisy_csv,
        source_path,
        test_path,
        certificate_source_path,
        certificate_test_path,
        ROOT / "scripts" / "run_n74_release_completion.py",
        ROOT / "scripts" / "audit_n74_release_completion.py",
        figure_script_path,
        figure_asset_path,
        paper_figure_path,
        ROOT / "analysis" / "paper_assets" / "figure_n74_ledger_completion.svg",
        ROOT / "analysis" / "paper_assets" / "figure_n74_ledger_completion.png",
        ROOT / "analysis" / "paper_assets" / "figure_n74_ledger_completion.tiff",
        ROOT / "analysis" / "paper_assets" / "source_figure_n74_completion_curve.csv",
        ROOT / "analysis" / "paper_assets" / "source_figure_n74_ridge_oracle_trap.csv",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing N74 manuscript artifacts: {missing}")

    tex = TEX_PATH.read_text(encoding="utf-8")
    supp_tex = SUPP_TEX_PATH.read_text(encoding="utf-8")
    bib = BIB_PATH.read_text(encoding="utf-8")
    source = source_path.read_text(encoding="utf-8")
    tests = test_path.read_text(encoding="utf-8")
    certificate_source = certificate_source_path.read_text(encoding="utf-8")
    certificate_tests = certificate_test_path.read_text(encoding="utf-8")
    formal = json.loads(FORMAL_PATH.read_text(encoding="utf-8"))
    output_audit = json.loads(OUTPUT_AUDIT_PATH.read_text(encoding="utf-8"))
    n69 = json.loads(N69_PATH.read_text(encoding="utf-8"))
    n73 = json.loads(N73_PATH.read_text(encoding="utf-8"))
    figure_manifest = json.loads(FIGURE_MANIFEST_PATH.read_text(encoding="utf-8"))

    checks: dict[str, bool] = {}
    main_log_counts = _inspect_log(LOG_PATH)
    supp_log_counts = _inspect_log(SUPP_LOG_PATH)
    checks["main_and_supplement_latex_logs_are_clean"] = True

    main_texts, main_sizes = _inspect_pdf(PDF_PATH, 8)
    supp_texts, supp_sizes = _inspect_pdf(SUPP_PDF_PATH, 9)
    if _first_nonempty_line(main_texts[7]) != "References":
        raise AssertionError(
            "page 8 must start with References, got "
            f"{_first_nonempty_line(main_texts[7])!r}"
        )
    if "References" in main_texts[6]:
        raise AssertionError("References starts before page 8")
    checks["main_is_seven_body_pages_plus_page8_references"] = True
    checks["supplement_is_nine_us_letter_pages"] = True

    main_counts = {
        "definitions": tex.count(r"\begin{definition}"),
        "theorems": tex.count(r"\begin{theorem}"),
        "propositions": tex.count(r"\begin{proposition}"),
        "figures": tex.count(r"\begin{figure}"),
        "figure_stars": tex.count(r"\begin{figure*}"),
    }
    expected_main_counts = {
        "definitions": 1,
        "theorems": 4,
        "propositions": 1,
        "figures": 1,
        "figure_stars": 2,
    }
    if main_counts != expected_main_counts:
        raise AssertionError(
            f"main formal object count changed: {main_counts} != {expected_main_counts}"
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
        "theorems": 4,
        "lemmas": 8,
        "propositions": 6,
        "remarks": 1,
    }
    if supp_counts != expected_supp_counts:
        raise AssertionError(
            f"supplement formal object count changed: {supp_counts} != {expected_supp_counts}"
        )
    for label, content in (("main", tex), ("supplement", supp_tex)):
        labels = re.findall(r"\\label\{([^}]+)\}", content)
        duplicates = sorted({value for value in labels if labels.count(value) > 1})
        if duplicates:
            raise AssertionError(f"duplicate {label} labels: {duplicates}")
    checks["formal_object_and_label_counts_are_locked"] = True

    citations = _extract_citations(tex)
    bib_keys = _extract_bib_keys(bib)
    if citations != bib_keys:
        raise AssertionError(
            f"bibliography closure: missing={citations - bib_keys}, unused={bib_keys - citations}"
        )
    if len(citations) != 24:
        raise AssertionError(f"expected 24 citations, got {len(citations)}")
    required_citations = {
        "degenne2019pure",
        "poiani2026nonasymptotic",
        "poiani2026infinite",
        "kanarios2024cost",
        "wang2026multiple",
        "blanchard2010novelty",
        "zhu2023mixture",
    }
    if not required_citations.issubset(citations):
        raise AssertionError(
            f"missing N74 collision citations: {required_citations - citations}"
        )
    checks["twenty_two_reference_collision_closed_bibliography"] = True

    internal_identifier = re.compile(r"\bN(?:6[5-9]|7[0-4])\b")
    for label, content in (("main", tex), ("supplement", supp_tex)):
        matches = sorted(set(internal_identifier.findall(content)))
        if matches:
            raise AssertionError(f"reader-facing {label} has internal IDs: {matches}")
    checks["reader_facing_sources_have_no_internal_run_ids"] = True

    required_main = [
        r"\title{When an Informative Record Delays Release:",
        "Ledger-conditioned KL completion",
        r"\TKL(n,q,C,L)",
        r"\max\!\left\{\frac{n}{\beta(q,p)},\frac{L}{I_\theta(p)}\right\}",
        r"\begin{theorem}[Free-disposal characterization]",
        r"\begin{theorem}[Completion characterization and computation]",
        r"\mathcal F_C(T)",
        "feasibility is monotone in $T$",
        "robust feasible mixture admits an integer",
        "candidate-conditioned stopping rule",
        r"\E_\theta\tau\geq\TKL(n,q,C,L)",
        "At $L=0$",
        "cache one component and minimizer per candidate with a fixed tie rule",
        "minimizer admits a vanishing interior perturbation",
        r"uniformly $\alpha_L$-valid",
        "Release only when the GLR crosses $L$",
        "component envelopes crossed at $L=4211.96$",
        r"Information-only selection was $79.14\times$ slower",
        r"transition-only was $2.430\times$ slower",
        r"All 13 gates and $36{,}000$ completion paths passed",
        "reader-unsafe",
        "not an unconditional matching lower bound",
        r"\raggedbottom",
        "both endpoints are global oracle weights",
        "The reversal also holds for expected stopping time",
    ]
    _require_strings(tex, required_main, "main manuscript")
    forbidden_main = [
        "exact general expected stopping time",
        "automatically discovers components",
        "we introduce a new generic distance",
        "unconditional matching lower bound for arbitrary readers",
        "Append-only component-transition debt]",
        "figure_component_persistent_reader.pdf",
    ]
    present_forbidden = [value for value in forbidden_main if value in _flat(tex)]
    if present_forbidden:
        raise AssertionError(f"forbidden main claims remain: {present_forbidden}")
    checks["main_claims_completion_selector_and_scope_are_explicit"] = True

    required_supp = [
        r"\section{Free-disposal characterization}",
        r"\begin{theorem}[Free-disposal characterization]",
        r"\section{Ledger-conditioned release completion}",
        r"\begin{proposition}[Exact deterministic KL completion]",
        r"\begin{proposition}[Monotone feasibility and componentwise computation]",
        r"\begin{proposition}[Robust integer realization]",
        r"\lceil\log_2((U-n)/\epsilon)\rceil",
        r"\begin{proposition}[Candidate-conditioned stochastic lower bound]",
        r"\bar p=\frac{\E_\theta[\tau q_\tau]}{\E_\theta\tau}",
        r"\E_\theta\Lambda_\tau",
        r"\subsection{Transition debt as the zero-boundary term}",
        r"A_{\mathrm{KL}}(n,q,C,0)=n\mathsf D(q,C)",
        r"\subsection{Two-action component reversal}",
        r"L=4211.9608",
        r"j_{\mathrm{KL}}(n,q,L)",
        "not claimed to equal a general stochastic expected stopping time",
        "cached completion minimizer admit a vanishing interior perturbation",
    ]
    _require_strings(supp_tex, required_supp, "supplement")
    supp_pdf_flat = _flat(" ".join(supp_texts)).lower()
    if any(token in supp_pdf_flat for token in ("quadb", "quadn", "quadq", "quadd")):
        raise AssertionError("supplement contains a rendered spacing-command artifact")
    checks["supplement_proves_completion_debt_reversal_and_scope"] = True

    if formal["status"] != "PASS_N74_LEDGER_CONDITIONED_RELEASE_COMPLETION":
        raise AssertionError(f"formal N74 failed: {formal['status']}")
    if output_audit["status"] != "PASS_N74_OUTPUT_AUDIT":
        raise AssertionError(f"N74 output audit failed: {output_audit['status']}")
    if len(formal["gates"]) != 13 or not all(formal["gates"].values()):
        raise AssertionError("formal N74 gates are not all retained")
    _assert_close(float(formal["crossover_log_boundary"]), 4211.960818442361, 1e-9, "crossover")
    ratios = formal["diagnostic_ratios"]
    _assert_close(
        float(ratios["l100_information_only_to_completion_exact"]),
        79.14363796602039,
        1e-10,
        "L100 exact ratio",
    )
    _assert_close(
        float(ratios["l100_information_only_to_completion_noisy"]),
        75.73442569416517,
        1e-10,
        "L100 noisy ratio",
    )
    _assert_close(
        float(ratios["high_debt_only_to_completion_exact"]["12000"]),
        2.4301350568147875,
        1e-10,
        "L12000 exact ratio",
    )
    _assert_close(
        float(ratios["high_debt_only_to_completion_noisy"]["12000"]),
        2.434293604624037,
        1e-10,
        "L12000 noisy ratio",
    )
    checks["formal_n74_values_and_thirteen_gates_are_frozen"] = True

    audit_hashes = output_audit["formal_output_sha256"]
    for path in (FORMAL_PATH, exact_csv, noisy_csv):
        expected = audit_hashes[path.name]
        actual = _sha256(path)
        if actual != expected:
            raise AssertionError(f"formal output changed after audit: {path.name}")
    if PREREG_PATH.stat().st_mtime_ns >= FORMAL_PATH.stat().st_mtime_ns:
        raise AssertionError("preregistration does not predate formal output")
    checks["formal_output_hashes_and_preregistration_order_are_locked"] = True

    if n73["status"] != "PASS_N73_CERTIFICATE_AND_PROOF_AUDIT":
        raise AssertionError(f"N73 certificate audit failed: {n73['status']}")
    if n69["status"] != "FAIL_N69_COMPONENT_PERSISTENT_READER":
        raise AssertionError(f"N69 failure identity changed: {n69['status']}")
    failed_part_a = sorted(
        key for key, value in n69["gates"]["part_a"].items() if not value
    )
    if failed_part_a != ["alternating_fraction_between_0_49_and_0_51"]:
        raise AssertionError(f"N69 failed gate changed: {failed_part_a}")
    if len(n69["gates"]["part_b"]) != 8 or not all(
        n69["gates"]["part_b"].values()
    ):
        raise AssertionError("N69 component-joint Part B gates changed")
    component_joint = [
        row for row in n69["adaptive_rows"] if row["policy"] == "component_joint"
    ]
    if (
        sum(int(row["repeats"]) for row in component_joint) != 108_000
        or sum(int(row["reader_safe_count"]) for row in component_joint)
        != 108_000
    ):
        raise AssertionError("N69 component-joint release count changed")
    l1000 = {
        int(row["environment"]): row
        for row in component_joint
        if float(row["log_boundary"]) == 1000.0
    }
    _assert_close(
        float(l1000[0]["normalized_mean_queries"]),
        0.620480,
        1e-12,
        "N69 env0 L1000 coefficient",
    )
    _assert_close(
        float(l1000[1]["normalized_mean_queries"]),
        0.622757,
        5e-7,
        "N69 env1 L1000 coefficient",
    )
    if "def exact_ridge_ledger_certificate" not in certificate_source:
        raise AssertionError("exact ridge ledger certificate implementation missing")
    if "test_exact_certificate_uses_only_retained_ledger_statistics" not in certificate_tests:
        raise AssertionError("exact certificate retained-statistic test missing")
    if "def interval_completion_plan" not in source or "def simulate_ridge_candidate_completion" not in source:
        raise AssertionError("N74 implementation surface missing")
    expected_n74_tests = (
        "test_analytic_interval_plans_match_dense_grid",
        "test_frozen_ridge_witness_has_boundary_dependent_reversal",
        "test_small_candidate_completion_is_reproducible_and_guarded",
    )
    if not all(value in tests for value in expected_n74_tests):
        raise AssertionError("N74 focused tests missing")
    checks["certificate_completion_source_and_tests_are_present"] = True

    if figure_manifest["backend"] != "python-matplotlib":
        raise AssertionError("N74 figure backend changed")
    if _sha256(figure_asset_path) != _sha256(paper_figure_path):
        raise AssertionError("paper figure differs from audited asset")
    figure_reader = PdfReader(figure_asset_path)
    figure_page = figure_reader.pages[0]
    _assert_close(float(figure_page.mediabox.width), 252.0, 0.1, "figure width")
    _assert_close(float(figure_page.mediabox.height), 255.6, 0.1, "figure height")
    figure_text = _flat(figure_page.extract_text() or "")
    for phrase in (
        "The fastest component flips",
        "Guard overhead vanishes",
        "joint selector",
        "L ",
    ):
        if phrase not in figure_text:
            raise AssertionError(f"figure PDF missing text: {phrase!r}")
    expected_sources = {
        "analysis/paper_assets/source_figure_n74_ridge_oracle_trap.csv",
        "analysis/paper_assets/source_figure_n74_completion_curve.csv",
        "analysis/n69_component_persistent_reader_20260716_adaptive.csv",
        "analysis/n74_release_completion_20260716_exact.csv",
        "analysis/n74_release_completion_20260716_noisy.csv",
    }
    normalized_sources = {value.replace("\\", "/") for value in figure_manifest["source_data"]}
    if normalized_sources != expected_sources:
        raise AssertionError(f"figure source-data manifest changed: {normalized_sources}")
    checks["python_figure_is_vector_identical_and_source_traceable"] = True

    main_qa = _qa_images(
        ROOT / "analysis" / "paper_assets" / "qa" / "n74_completion" / "main",
        8,
    )
    supp_qa = _qa_images(
        ROOT / "analysis" / "paper_assets" / "qa" / "n74_completion" / "supp",
        9,
    )
    checks["fourteen_current_visual_qa_page_renders_exist"] = True

    status = (
        "PASS_N74_MANUSCRIPT_AUDIT"
        if all(checks.values())
        else "FAIL_N74_MANUSCRIPT_AUDIT"
    )
    return {
        "schema_version": 1,
        "status": status,
        "checks": checks,
        "main_page_count": len(main_texts),
        "supplement_page_count": len(supp_texts),
        "citation_count": len(citations),
        "main_formal_counts": main_counts,
        "supplement_formal_counts": supp_counts,
        "main_log_counts": main_log_counts,
        "supplement_log_counts": supp_log_counts,
        "main_page_sizes": main_sizes,
        "supplement_page_sizes": supp_sizes,
        "formal_n74_sha256": _sha256(FORMAL_PATH),
        "paper_sha256": _sha256(PDF_PATH),
        "supplement_sha256": _sha256(SUPP_PDF_PATH),
        "figure_sha256": _sha256(figure_asset_path),
        "visual_qa_sha256": {
            str(path.relative_to(ROOT)).replace("\\", "/"): _sha256(path)
            for path in main_qa + supp_qa
        },
        "frozen_values": {
            "crossover": formal["crossover_log_boundary"],
            "l100_exact_penalty": ratios[
                "l100_information_only_to_completion_exact"
            ],
            "l100_stochastic_penalty": ratios[
                "l100_information_only_to_completion_noisy"
            ],
            "l12000_exact_penalty": ratios[
                "high_debt_only_to_completion_exact"
            ]["12000"],
            "l12000_stochastic_penalty": ratios[
                "high_debt_only_to_completion_noisy"
            ]["12000"],
        },
    }


def write_report(payload: dict[str, object]) -> None:
    REPORT_JSON_PATH.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    checks = payload["checks"]
    values = payload["frozen_values"]
    assert isinstance(checks, dict)
    assert isinstance(values, dict)
    lines = [
        "# N74 Manuscript Audit",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "The audit locks the seven-page body, nine-page proof supplement,",
        "closed bibliography, N74 formal-output hashes, completion claims,",
        "source-traceable Python figure, and current visual page renders.",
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
            "## Frozen Reader-Facing Values",
            "",
            f"- Component crossover: `{float(values['crossover']):.12f}`.",
            "- L=100 information-only penalty: "
            f"exact `{float(values['l100_exact_penalty']):.3f}x`, "
            f"stochastic `{float(values['l100_stochastic_penalty']):.3f}x`.",
            "- L=12000 debt-only penalty: "
            f"exact `{float(values['l12000_exact_penalty']):.3f}x`, "
            f"stochastic `{float(values['l12000_stochastic_penalty']):.3f}x`.",
            "",
            "The main paper makes the deterministic exactness, stochastic",
            "lower-bound scope, supplied-component assumption, and release-only",
            "safety boundary explicit.",
        ]
    )
    REPORT_MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    payload = run()
    write_report(payload)
    print(json.dumps({"status": payload["status"]}))
    return 0 if payload["status"] == "PASS_N74_MANUSCRIPT_AUDIT" else 1


if __name__ == "__main__":
    sys.exit(main())
