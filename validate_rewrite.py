from __future__ import annotations

import re
import sys
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parent
MANUSCRIPT = ROOT / "manuscript"
PAPER_TEX = MANUSCRIPT / "paper.tex"
PAPER_PDF = MANUSCRIPT / "paper.pdf"
SUPP_PDF = MANUSCRIPT / "supplement.pdf"

FROZEN_TITLE = (
    "When an Informative Record Delays Release:\n"
    "Free-Disposal Failure under Mandatory Reuse"
)

PROHIBITED_SOURCE_PATTERNS = {
    "forced H float": r"\\begin\{(?:figure\*?|table\*?|algorithm)\}\[H\]",
    "forced page break": r"\\(?:clearpage|newpage|pagebreak)\b",
    "manual page/layout length": (
        r"\\setlength\{\\(?:pdfpagewidth|pdfpageheight|textwidth|textheight|"
        r"columnsep|topmargin|oddsidemargin|evensidemargin|parskip|parindent|"
        r"@fptop|@dblfptop)\}"
    ),
    "spacing manipulation": r"\\(?:vspace|vskip|linespread|baselinestretch)\b",
    "negative spacing": r"\\(?:vspace|vskip)\s*\{\s*-",
    "resizebox": r"\\resizebox\b",
    "trim or clip includegraphics": (
        r"\\includegraphics\[[^\]]*(?:trim|clip|viewport)[^\]]*\]"
    ),
    "prohibited package": (
        r"\\usepackage(?:\[[^\]]*\])?\{(?:authblk|babel|balance|cjk|epsf|"
        r"epsfig|euler|float|fullpage|geometry|graphics|hyperref|layout|"
        r"lmodern|navigator|pdfcomment|pgfplots|psfig|pstricks|t1enc|times|"
        r"titlesec|tocbibind|ulem)\}"
    ),
}

EXCLUDED_MANUSCRIPT_TERMS = [
    "BMT",
    "NCT00326417",
    "N77",
    "VIC-1911",
    "CAR-NK",
    "HCQ-Par-4",
]


def clean_text(text: str) -> str:
    return " ".join(text.split())


def inspect_log(path: Path) -> None:
    if not path.exists():
        raise AssertionError(f"missing build log: {path.relative_to(ROOT)}")
    text = path.read_text(encoding="utf-8", errors="replace")
    bad = {
        "overfull": r"Overfull \\[hv]box",
        "underfull": r"Underfull \\[hv]box",
        "warning": r"(?:LaTeX|Package [^\n]+) Warning:",
        "undefined": r"undefined references?|undefined citations?",
        "error": r"^! ",
    }
    counts = {
        key: len(re.findall(pattern, text, re.IGNORECASE | re.MULTILINE))
        for key, pattern in bad.items()
    }
    if any(counts.values()):
        raise AssertionError(f"unclean {path.name}: {counts}")


def inspect_main_pdf() -> None:
    reader = PdfReader(PAPER_PDF)
    if len(reader.pages) not in {8, 9}:
        raise AssertionError(
            f"main PDF must have 8 or 9 total pages, got {len(reader.pages)}"
        )
    for index, page in enumerate(reader.pages, 1):
        width = float(page.mediabox.width)
        height = float(page.mediabox.height)
        if abs(width - 612.0) > 0.5 or abs(height - 792.0) > 0.5:
            raise AssertionError(
                f"page {index} is not US Letter: {width} x {height}"
            )

    page7 = reader.pages[6].extract_text() or ""
    page8 = reader.pages[7].extract_text() or ""
    first_page8 = next(
        (line.strip() for line in page8.splitlines() if line.strip()), ""
    )
    if "References" in page7:
        raise AssertionError("References begins before the seven-page body ends")
    if first_page8 != "References":
        raise AssertionError(
            f"page 8 must begin with References, got {first_page8!r}"
        )
    for page in reader.pages[7:]:
        text = page.extract_text() or ""
        forbidden_sections = [
            "Discussion and Limitations",
            "Conclusion",
            "Numerical Experiments",
            "Appendix",
            "Algorithm ",
            "Figure ",
            "Table ",
        ]
        hits = [term for term in forbidden_sections if term in text]
        if hits:
            raise AssertionError(
                f"non-reference content after page 7: {hits}"
            )

    metadata = " ".join(
        str(value) for value in (reader.metadata or {}).values()
    ).lower()
    identity_terms = ["lenovo", "zju", "scottblizzard", "yi xu"]
    leaks = [term for term in identity_terms if term in metadata]
    if leaks:
        raise AssertionError(f"identifying PDF metadata: {leaks}")


def main() -> int:
    paper = PAPER_TEX.read_text(encoding="utf-8")
    supplement = (MANUSCRIPT / "supplement.tex").read_text(encoding="utf-8")

    if FROZEN_TITLE not in paper:
        raise AssertionError("the registered title changed")
    if "connected component of the reader-safe set containing" not in clean_text(
        paper
    ):
        raise AssertionError("repaired connected-component assumption missing")
    if "does not discover them" not in clean_text(paper):
        raise AssertionError("component-discovery scope lock missing")
    if "Safety is pathwise only" not in clean_text(paper):
        raise AssertionError("exact-certificate pathwise scope lock missing")

    source_hits = {
        label: re.findall(pattern, paper, re.IGNORECASE | re.MULTILINE)
        for label, pattern in PROHIBITED_SOURCE_PATTERNS.items()
    }
    source_hits = {key: value for key, value in source_hits.items() if value}
    if source_hits:
        raise AssertionError(
            "strict-rule source violations remain: "
            + ", ".join(f"{key}={len(value)}" for key, value in source_hits.items())
        )

    combined = paper + "\n" + supplement
    excluded = [term for term in EXCLUDED_MANUSCRIPT_TERMS if term in combined]
    if excluded:
        raise AssertionError(f"excluded public-task material present: {excluded}")

    inspect_main_pdf()
    if len(PdfReader(SUPP_PDF).pages) < 1:
        raise AssertionError("empty supplement PDF")
    inspect_log(MANUSCRIPT / "paper.log")
    inspect_log(MANUSCRIPT / "supplement.log")

    print("PASS_GPTPRO_REWRITE_CONTRACT")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"FAIL_GPTPRO_REWRITE_CONTRACT: {exc}", file=sys.stderr)
        raise SystemExit(1)
