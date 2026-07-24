from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "aaai2027_theory"
ANALYSIS = ROOT / "analysis"

TEX = PAPER / "paper.tex"
PDF = PAPER / "paper.pdf"
LOG = PAPER / "paper.log"
SUPP_TEX = PAPER / "supplement.tex"
SUPP_PDF = PAPER / "supplement.pdf"
SUPP_LOG = PAPER / "supplement.log"
BIB = PAPER / "references.bib"

N75_FORMAL = ANALYSIS / "n75_immutable_data_antimonotonicity_20260716.json"
N75_CSV = ANALYSIS / "n75_immutable_data_antimonotonicity_20260716.csv"
N75_OUTPUT_AUDIT = (
    ANALYSIS / "n75_immutable_data_antimonotonicity_audit_20260716.json"
)
N75_PREREG = (
    ANALYSIS / "n75_immutable_data_antimonotonicity_preregister_20260716.md"
)
N75_THEORY = (
    ANALYSIS / "n75_immutable_data_antimonotonicity_theory_20260716.md"
)
N75_COLLISION = (
    ANALYSIS
    / "n75_immutable_data_antimonotonicity_collision_audit_20260716.md"
)
N74_FORMAL = ANALYSIS / "n74_release_completion_20260716.json"
N74_OUTPUT_AUDIT = ANALYSIS / "n74_output_audit_20260716.json"

REPORT_JSON = ANALYSIS / "n75_manuscript_audit_20260716.json"
REPORT_MD = ANALYSIS / "n75_manuscript_audit_20260716.md"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def inspect_log(path: Path) -> dict[str, int]:
    text = path.read_text(encoding="utf-8", errors="replace")
    patterns = {
        "overfull": r"Overfull \\[hv]box",
        "underfull": r"Underfull \\[hv]box",
        "latex_warning": r"LaTeX Warning:",
        "package_warning": r"Package [^\n]+ Warning:",
        "undefined": r"undefined references?|undefined citations?",
        "latex_error": r"^! ",
    }
    counts = {
        name: len(re.findall(pattern, text, re.IGNORECASE | re.MULTILINE))
        for name, pattern in patterns.items()
    }
    if any(counts.values()):
        raise AssertionError(f"unclean {path.name}: {counts}")
    return counts


def inspect_pdf(path: Path, expected_pages: int) -> tuple[list[str], list[list[float]]]:
    reader = PdfReader(path)
    if len(reader.pages) != expected_pages:
        raise AssertionError(
            f"{path.name}: expected {expected_pages} pages, got {len(reader.pages)}"
        )
    texts: list[str] = []
    sizes: list[list[float]] = []
    for index, page in enumerate(reader.pages, 1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        if abs(width - 612.0) > 0.5 or abs(height - 792.0) > 0.5:
            raise AssertionError(
                f"{path.name} p{index}: expected US letter, got {width}x{height}"
            )
        texts.append(page.extract_text() or "")
        sizes.append([width, height])
    return texts, sizes


def citations(tex: str) -> set[str]:
    found: set[str] = set()
    pattern = re.compile(
        r"\\cite[a-zA-Z*]*\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]*)\}",
        re.DOTALL,
    )
    for match in pattern.finditer(tex):
        found.update(key.strip() for key in match.group(1).split(","))
    return {key for key in found if key}


def bib_keys(bib: str) -> set[str]:
    return set(
        re.findall(
            r"^\s*@[a-zA-Z]+\s*\{\s*([^,\s]+)", bib, re.MULTILINE
        )
    )


def require(text: str, phrases: list[str], label: str) -> None:
    normalized = flat(text)
    missing = [phrase for phrase in phrases if phrase not in normalized]
    if missing:
        raise AssertionError(f"{label} missing locked language: {missing}")


def qa_images(directory: Path, count: int) -> list[Path]:
    paths = [directory / f"page-{index}.png" for index in range(1, count + 1)]
    missing = [str(path.relative_to(ROOT)) for path in paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing QA renders: {missing}")
    small = [path.name for path in paths if path.stat().st_size < 20_000]
    if small:
        raise AssertionError(f"unexpectedly small QA renders: {small}")
    return paths


def run() -> dict[str, object]:
    literature = {
        "agrawal_et_al_2023_offline_online_bai.pdf": (
            ROOT / "papers" / "n75" / "agrawal_et_al_2023_offline_online_bai.pdf"
        ),
        "yang_et_al_2025_biased_offline_bai.pdf": (
            ROOT / "papers" / "n75" / "yang_et_al_2025_biased_offline_bai.pdf"
        ),
        "min_et_al_2021_more_data_robust_models.pdf": (
            ROOT / "papers" / "n75" / "min_et_al_2021_more_data_robust_models.pdf"
        ),
    }
    required_paths = [
        TEX,
        PDF,
        LOG,
        SUPP_TEX,
        SUPP_PDF,
        SUPP_LOG,
        BIB,
        N75_FORMAL,
        N75_CSV,
        N75_OUTPUT_AUDIT,
        N75_PREREG,
        N75_THEORY,
        N75_COLLISION,
        N74_FORMAL,
        N74_OUTPUT_AUDIT,
        ROOT / "papers" / "n75" / "manifest.csv",
        ROOT / "papers" / "n75" / "README.md",
        ROOT / "src" / "immutable_release_burden.py",
        ROOT / "src" / "test_immutable_release_burden.py",
        ROOT / "scripts" / "run_n75_immutable_data_antimonotonicity.py",
        ROOT / "scripts" / "audit_n75_immutable_data_antimonotonicity.py",
        *literature.values(),
    ]
    missing = [str(path.relative_to(ROOT)) for path in required_paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing N75 manuscript artifacts: {missing}")

    tex = TEX.read_text(encoding="utf-8")
    supp_tex = SUPP_TEX.read_text(encoding="utf-8")
    bib = BIB.read_text(encoding="utf-8")
    formal = json.loads(N75_FORMAL.read_text(encoding="utf-8"))
    output_audit = json.loads(N75_OUTPUT_AUDIT.read_text(encoding="utf-8"))
    n74 = json.loads(N74_FORMAL.read_text(encoding="utf-8"))
    n74_output_audit = json.loads(N74_OUTPUT_AUDIT.read_text(encoding="utf-8"))

    checks: dict[str, bool] = {}
    main_log = inspect_log(LOG)
    supp_log = inspect_log(SUPP_LOG)
    checks["main_and_supplement_logs_are_clean"] = True

    main_text, main_sizes = inspect_pdf(PDF, 8)
    supp_text, supp_sizes = inspect_pdf(SUPP_PDF, 9)
    first_page8 = next(
        (line.strip() for line in main_text[7].splitlines() if line.strip()), ""
    )
    if first_page8 != "References" or "References" in main_text[6]:
        raise AssertionError(
            f"References boundary failed: page8 first={first_page8!r}"
        )
    checks["seven_body_pages_and_page8_references"] = True
    checks["supplement_is_nine_us_letter_pages"] = True

    main_counts = {
        "definitions": tex.count(r"\begin{definition}"),
        "theorems": tex.count(r"\begin{theorem}"),
        "propositions": tex.count(r"\begin{proposition}"),
        "figures": tex.count(r"\begin{figure}"),
        "figure_stars": tex.count(r"\begin{figure*}"),
    }
    expected_main = {
        "definitions": 1,
        "theorems": 4,
        "propositions": 1,
        "figures": 1,
        "figure_stars": 2,
    }
    supp_counts = {
        "definitions": supp_tex.count(r"\begin{definition}"),
        "theorems": supp_tex.count(r"\begin{theorem}"),
        "lemmas": supp_tex.count(r"\begin{lemma}"),
        "propositions": supp_tex.count(r"\begin{proposition}"),
        "remarks": supp_tex.count(r"\begin{remark}"),
    }
    expected_supp = {
        "definitions": 1,
        "theorems": 4,
        "lemmas": 8,
        "propositions": 6,
        "remarks": 1,
    }
    if main_counts != expected_main or supp_counts != expected_supp:
        raise AssertionError(
            f"formal counts changed: main={main_counts}, supp={supp_counts}"
        )
    for label, source in (("main", tex), ("supplement", supp_tex)):
        labels = re.findall(r"\\label\{([^}]+)\}", source)
        duplicates = sorted({value for value in labels if labels.count(value) > 1})
        if duplicates:
            raise AssertionError(f"duplicate {label} labels: {duplicates}")
        internal = sorted(set(re.findall(r"\bN(?:6\d|7[0-5])\b", source)))
        if internal:
            raise AssertionError(f"reader-facing {label} has run IDs: {internal}")
    checks["formal_objects_labels_and_reader_facing_ids_are_locked"] = True

    cited = citations(tex)
    keys = bib_keys(bib)
    if cited != keys or len(cited) != 24:
        raise AssertionError(
            f"bibliography closure failed: count={len(cited)}, "
            f"missing={cited - keys}, unused={keys - cited}"
        )
    if not {"agrawal2023offline", "yang2025biased"}.issubset(cited):
        raise AssertionError("N75 nearest-neighbor citations missing")
    checks["twenty_four_reference_bibliography_is_closed"] = True

    require(
        tex,
        [
            r"\title{When an Informative Record Delays Release:",
            r"\begin{theorem}[Free-disposal characterization]",
            r"\begin{proposition}[Loss of free disposal]",
            r"\AZ((0,1),C,L)=r",
            r"\AZ((1,1),C,L)=r+M",
            "arbitrarily prescribed amount $M$",
            "frozen ridge the costs",
            "while split use needs $0$",
            "recovered every locked",
            "Trusted offline counts can reduce",
            "Our record is trusted and equally informative",
            "count family varies its threshold",
            "expected-time reversal is one synthetic instance",
            r"\raggedbottom",
        ],
        "main manuscript",
    )
    forbidden = [
        "more data always hurts",
        "harmful records are prevalent",
        "new offline-online BAI algorithm",
        "general stochastic expected stopping-time equality",
        "automatically discovers components",
    ]
    present = [phrase for phrase in forbidden if phrase in flat(tex).lower()]
    if present:
        raise AssertionError(f"forbidden main claims remain: {present}")
    checks["main_antimonotonicity_claim_and_scope_are_explicit"] = True

    require(
        supp_tex,
        [
            r"\subsection{Loss of free disposal}",
            r"\begin{proposition}[Immutable-data antimonotonicity]",
            r"\AZ((0,1),C,L)=r",
            r"\AZ((1,1),C,L)=r+M",
            "Under split use, the remaining cost after the added action-1 record is instead",
            "Its Hessian is one and its unique population minimizer is $w(p)=p$",
            "reader-safe set is exactly",
            "the exact remaining mandatory cost changes from $1$ to $34$",
            "post-record cost is zero",
        ],
        "supplement",
    )
    rendered_supp = flat(" ".join(supp_text)).lower()
    if any(token in rendered_supp for token in ("quadb", "quadn", "quadq", "quadd")):
        raise AssertionError("supplement contains rendered spacing-command artifact")
    checks["supplement_contains_full_integer_and_ridge_proofs"] = True

    if formal["status"] != "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY":
        raise AssertionError(f"formal N75 failed: {formal['status']}")
    if output_audit["status"] != "PASS_N75_IMMUTABLE_DATA_ANTIMONOTONICITY_AUDIT":
        raise AssertionError(f"N75 output audit failed: {output_audit['status']}")
    if len(formal["gates"]) != 12 or not all(formal["gates"].values()):
        raise AssertionError("N75 twelve gates are not all retained")
    if len(formal["general_rows"]) != 12:
        raise AssertionError("N75 exact family no longer has 12 rows")
    ridge = formal["ridge_witness"]
    expected_ridge = {
        "before_mandatory_additions": 1,
        "after_mandatory_additions": 34,
        "mandatory_increase": 33,
        "split_use_after_additions": 0,
        "left_route_additions": 65,
        "right_route_additions": 34,
    }
    for key, value in expected_ridge.items():
        if int(ridge[key]) != value:
            raise AssertionError(f"ridge {key}: expected {value}, got {ridge[key]}")
    for row in formal["general_rows"]:
        if int(row["observed_mandatory_increase"]) != int(
            row["prescribed_increase"]
        ):
            raise AssertionError("N75 prescribed increase changed")
    checks["formal_n75_twelve_gates_family_and_ridge_are_frozen"] = True

    for path in (N75_FORMAL, N75_CSV):
        expected = output_audit["formal_output_sha256"][path.name]
        if sha256(path) != expected:
            raise AssertionError(f"formal N75 output changed: {path.name}")
    if N75_PREREG.stat().st_mtime_ns >= N75_FORMAL.stat().st_mtime_ns:
        raise AssertionError("N75 preregistration does not predate formal output")
    for name, path in literature.items():
        if sha256(path) != formal["literature_pdf_sha256"][name]:
            raise AssertionError(f"literature packet changed: {name}")
    checks["n75_output_and_literature_hashes_are_locked"] = True

    if n74["status"] != "PASS_N74_LEDGER_CONDITIONED_RELEASE_COMPLETION":
        raise AssertionError(f"N74 formal status changed: {n74['status']}")
    if n74_output_audit["status"] != "PASS_N74_OUTPUT_AUDIT":
        raise AssertionError(f"N74 output audit status changed: {n74_output_audit['status']}")
    ratios = n74["diagnostic_ratios"]
    frozen_n74 = {
        "crossover": float(n74["crossover_log_boundary"]),
        "l100_exact": float(ratios["l100_information_only_to_completion_exact"]),
        "l100_noisy": float(ratios["l100_information_only_to_completion_noisy"]),
        "l12000_exact": float(
            ratios["high_debt_only_to_completion_exact"]["12000"]
        ),
        "l12000_noisy": float(
            ratios["high_debt_only_to_completion_noisy"]["12000"]
        ),
    }
    checks["n74_completion_evidence_remains_available"] = True

    main_qa = qa_images(
        ANALYSIS / "paper_assets" / "qa" / "n75_antimonotonicity" / "main", 8
    )
    supp_qa = qa_images(
        ANALYSIS / "paper_assets" / "qa" / "n75_antimonotonicity" / "supp", 9
    )
    checks["fifteen_current_visual_qa_renders_exist"] = True

    status = "PASS_N75_MANUSCRIPT_AUDIT" if all(checks.values()) else "FAIL_N75_MANUSCRIPT_AUDIT"
    return {
        "schema_version": 1,
        "status": status,
        "checks": checks,
        "main_page_count": len(main_text),
        "supplement_page_count": len(supp_text),
        "citation_count": len(cited),
        "main_formal_counts": main_counts,
        "supplement_formal_counts": supp_counts,
        "main_log_counts": main_log,
        "supplement_log_counts": supp_log,
        "main_page_sizes": main_sizes,
        "supplement_page_sizes": supp_sizes,
        "paper_sha256": sha256(PDF),
        "supplement_sha256": sha256(SUPP_PDF),
        "n75_formal_sha256": sha256(N75_FORMAL),
        "visual_qa_sha256": {
            str(path.relative_to(ROOT)).replace("\\", "/"): sha256(path)
            for path in main_qa + supp_qa
        },
        "frozen_n75": {
            "before": ridge["before_mandatory_additions"],
            "after": ridge["after_mandatory_additions"],
            "increase": ridge["mandatory_increase"],
            "split_after": ridge["split_use_after_additions"],
            "largest_audited_prescribed_increase": max(
                int(row["prescribed_increase"]) for row in formal["general_rows"]
            ),
        },
        "frozen_n74": frozen_n74,
    }


def write_report(payload: dict[str, object]) -> None:
    REPORT_JSON.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    checks = payload["checks"]
    n75 = payload["frozen_n75"]
    n74 = payload["frozen_n74"]
    assert isinstance(checks, dict)
    assert isinstance(n75, dict)
    assert isinstance(n74, dict)
    lines = [
        "# N75 Manuscript Audit",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "This audit locks the seven-page body, page-8 reference boundary,",
        "nine-page proof supplement, closed bibliography, N74/N75 evidence,",
        "primary-paper hashes, and current visual page renders.",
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
            "## Frozen Reader-Facing Values",
            "",
            f"- Immutable ridge record: `{n75['before']} -> {n75['after']}` "
            f"remaining records; increase `{n75['increase']}`; split-use after "
            f"`{n75['split_after']}`.",
            "- Largest audited prescribed family increase: "
            f"`{n75['largest_audited_prescribed_increase']}`.",
            f"- Completion crossover: `{float(n74['crossover']):.6f}`.",
            f"- L=100 information-only penalty: exact `{float(n74['l100_exact']):.3f}x`, "
            f"stochastic `{float(n74['l100_noisy']):.3f}x`.",
            f"- L=12000 debt-only penalty: exact `{float(n74['l12000_exact']):.3f}x`, "
            f"stochastic `{float(n74['l12000_noisy']):.3f}x`.",
            "",
            "The manuscript states the count-level scope, threshold-varying family,",
            "supplied-component assumption, and release-only safety boundary.",
        ]
    )
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    payload = run()
    write_report(payload)
    print(json.dumps({"status": payload["status"]}))
    return 0 if payload["status"] == "PASS_N75_MANUSCRIPT_AUDIT" else 1


if __name__ == "__main__":
    sys.exit(main())
