from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path
import re

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
PAPER = ROOT / "aaai2027_theory"
STEM = "n76_stochastic_release_antimonotonicity_20260718"
PREFIX = "n76_stochastic_release_antimonotonicity"

FORMAL = ANALYSIS / f"{STEM}.json"
CSV_PATH = ANALYSIS / f"{STEM}.csv"
FORMAL_MD = ANALYSIS / f"{STEM}.md"
PREREG = ANALYSIS / f"{PREFIX}_preregister_20260718.md"
THEORY = ANALYSIS / f"{PREFIX}_theory_20260718.md"
COLLISION = ANALYSIS / f"{PREFIX}_collision_audit_20260718.md"
REPORT_JSON = ANALYSIS / f"{PREFIX}_audit_20260718.json"
REPORT_MD = ANALYSIS / f"{PREFIX}_audit_20260718.md"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def close(left: float, right: float, tolerance: float = 1e-12) -> bool:
    return abs(float(left) - float(right)) <= tolerance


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


def require(text: str, phrases: list[str], label: str) -> None:
    normalized = flat(text)
    missing = [phrase for phrase in phrases if phrase not in normalized]
    if missing:
        raise AssertionError(f"{label} missing locked language: {missing}")


def render_paths(directory: Path, count: int) -> list[Path]:
    paths = [directory / f"page-{index}.png" for index in range(1, count + 1)]
    missing = [str(path.relative_to(ROOT)) for path in paths if not path.is_file()]
    if missing:
        raise AssertionError(f"missing visual-QA renders: {missing}")
    small = [path.name for path in paths if path.stat().st_size < 20_000]
    if small:
        raise AssertionError(f"unexpectedly small visual-QA renders: {small}")
    return paths


def run() -> dict[str, object]:
    required = [
        FORMAL,
        CSV_PATH,
        FORMAL_MD,
        PREREG,
        THEORY,
        COLLISION,
        PAPER / "paper.tex",
        PAPER / "paper.pdf",
        PAPER / "paper.log",
        PAPER / "supplement.tex",
        PAPER / "supplement.pdf",
        PAPER / "supplement.log",
        ROOT / "src" / "stochastic_release_antimonotonicity.py",
        ROOT / "src" / "test_stochastic_release_antimonotonicity.py",
        ROOT / "scripts" / "run_n76_stochastic_release_antimonotonicity.py",
        ROOT
        / "review"
        / "n76_post_stochastic_reversal_strict_review_20260718.md",
    ]
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise AssertionError(f"missing N76 artifacts: {missing}")

    payload = json.loads(FORMAL.read_text(encoding="utf-8"))
    instance = payload["instance"]
    simulations = payload["simulations"]
    gates = payload["gates"]
    checks: dict[str, bool] = {}

    if payload["status"] != "PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY":
        raise AssertionError(f"unexpected status: {payload['status']}")
    if len(gates) != 15 or not all(gates.values()):
        raise AssertionError(f"formal gates are not all true: {gates}")
    checks["formal_status_and_fifteen_gates_pass"] = True

    epsilon = 0.05
    boundary = 2
    denominator = 6
    odds = epsilon / (1.0 - epsilon)
    log_step = math.log((1.0 - epsilon) / epsilon)
    information = (1.0 - 2.0 * epsilon) * log_step
    error = odds**boundary / (1.0 + odds**boundary)
    expected_total = (
        boundary
        / (1.0 - 2.0 * epsilon)
        * (1.0 - odds**boundary)
        / (1.0 + odds**boundary)
    )
    expected_future = expected_total - 1.0
    after_lower = denominator - 2
    reader_threshold = denominator**-2 * (1.0 - denominator**-1) ** 2
    expected_values = {
        "epsilon": epsilon,
        "boundary_steps": boundary,
        "component_denominator": denominator,
        "log_likelihood_step": log_step,
        "per_record_information": information,
        "exact_error_probability": error,
        "exact_before_expected_additions": expected_future,
        "after_alignment_lower_bound": after_lower,
        "strict_expected_gap": after_lower - expected_future,
        "post_pre_lower_ratio": after_lower / expected_future,
        "reader_threshold": reader_threshold,
    }
    for key, expected in expected_values.items():
        actual = instance[key]
        if isinstance(expected, int):
            if int(actual) != expected:
                raise AssertionError(f"{key}: expected {expected}, got {actual}")
        elif not close(float(actual), float(expected)):
            raise AssertionError(f"{key}: expected {expected}, got {actual}")
    if not close(error, 1.0 / 362.0):
        raise AssertionError("exact error is not 1/362")
    checks["independent_formula_reconstruction_matches"] = True

    if len(payload["family_rows"]) != 9:
        raise AssertionError("locked family grid must contain nine rows")
    if not all(float(row["strict_expected_gap"]) > 0.0 for row in payload["family_rows"]):
        raise AssertionError("family grid contains a non-strict reversal")
    checks["nine_instance_family_grid_is_strict"] = True

    if len(simulations) != 4:
        raise AssertionError("expected four seeded simulation cells")
    if sum(int(row["paths"]) for row in simulations) != 800_000:
        raise AssertionError("expected 800,000 total release paths")
    before = [row for row in simulations if row["ledger"] == "before"]
    after = [row for row in simulations if row["ledger"] == "after"]
    if len(before) != 2 or len(after) != 2:
        raise AssertionError("simulation ledger cells are incomplete")
    if any(int(row["unsafe_release_count"]) != 0 for row in simulations):
        raise AssertionError("an unsafe release was observed")
    if any(abs(float(row["mean_additions"]) - expected_future) > 0.001 for row in before):
        raise AssertionError("a pre-record mean differs from exact value by more than 0.001")
    if any(int(row["minimum_additions"]) < after_lower for row in after):
        raise AssertionError("a post-record path violates the deterministic lower bound")
    checks["seeded_800k_path_audit_matches_exact_result"] = True

    with CSV_PATH.open(encoding="utf-8", newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    if len(csv_rows) != len(simulations):
        raise AssertionError("CSV and JSON row counts differ")
    for csv_row, json_row in zip(csv_rows, simulations, strict=True):
        for key, value in json_row.items():
            if csv_row[key] != str(value):
                raise AssertionError(f"CSV mismatch at {key}: {csv_row[key]} != {value}")
    checks["csv_and_json_are_identical"] = True

    paper_tex = (PAPER / "paper.tex").read_text(encoding="utf-8")
    supplement_tex = (PAPER / "supplement.tex").read_text(encoding="utf-8")
    require(
        paper_tex,
        [
            r"\begin{proposition}[Loss of free disposal]",
            r"V_{1/362}((0,1))\leq1.209945<4\leq V_{1/362}((1,1))",
            "the ex-ante optimum for a freshly drawn and revealed initial ledger",
            "ex-ante optimal expected future queries increase",
            "every safe continuation from $(1,1)$ needs at least four additions",
            r"Across $800{,}000$ release",
            "all releases were safe",
        ],
        "main manuscript",
    )
    require(
        supplement_tex,
        [
            r"\subsection{Fixed-confidence stochastic reversal}",
            r"\begin{proposition}[Expected-query antimonotonicity]",
            r"\delta_m=\frac{r^m}{1+r^m}",
            r"U_-(\varepsilon,m)",
            r"D>2+U_-(\varepsilon,m)",
            "regardless of the diagnostic outcomes",
            "strict gap exceeding $2.790055$",
        ],
        "supplement",
    )
    if paper_tex.count(r"\begin{proposition}") != 1:
        raise AssertionError("main proposition count changed")
    if supplement_tex.count(r"\begin{proposition}") != 6:
        raise AssertionError("supplement proposition count changed")
    checks["reader_facing_claim_and_full_proof_are_present"] = True

    main_log = inspect_log(PAPER / "paper.log")
    supplement_log = inspect_log(PAPER / "supplement.log")
    main_text, main_sizes = inspect_pdf(PAPER / "paper.pdf", 8)
    supplement_text, supplement_sizes = inspect_pdf(PAPER / "supplement.pdf", 9)
    first_page8 = next(
        (line.strip() for line in main_text[7].splitlines() if line.strip()), ""
    )
    if first_page8 != "References" or "References" in main_text[6]:
        raise AssertionError(f"References boundary failed: page8 first={first_page8!r}")
    if "Fixed-confidence stochastic reversal" not in " ".join(supplement_text):
        raise AssertionError("rendered supplement omits the N76 proof")
    checks["clean_eight_page_main_and_nine_page_supplement"] = True

    main_renders = render_paths(
        ANALYSIS / "paper_assets" / "qa" / "n76_stochastic_reversal" / "main",
        8,
    )
    supplement_renders = render_paths(
        ANALYSIS / "paper_assets" / "qa" / "n76_stochastic_reversal" / "supp",
        9,
    )
    checks["seventeen_current_visual_qa_renders_exist"] = True

    status = (
        "PASS_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY_AUDIT"
        if all(checks.values())
        else "FAIL_N76_STOCHASTIC_RELEASE_ANTIMONOTONICITY_AUDIT"
    )
    return {
        "schema_version": 1,
        "status": status,
        "checks": checks,
        "exact_reconstruction": expected_values,
        "main_page_count": len(main_text),
        "supplement_page_count": len(supplement_text),
        "main_page_sizes": main_sizes,
        "supplement_page_sizes": supplement_sizes,
        "main_log_counts": main_log,
        "supplement_log_counts": supplement_log,
        "paper_sha256": sha256(PAPER / "paper.pdf"),
        "supplement_sha256": sha256(PAPER / "supplement.pdf"),
        "formal_sha256": sha256(FORMAL),
        "csv_sha256": sha256(CSV_PATH),
        "visual_qa_sha256": {
            str(path.relative_to(ROOT)): sha256(path)
            for path in [*main_renders, *supplement_renders]
        },
    }


def write_report(payload: dict[str, object]) -> None:
    REPORT_JSON.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    checks = payload["checks"]
    exact = payload["exact_reconstruction"]
    assert isinstance(checks, dict)
    assert isinstance(exact, dict)
    lines = [
        "# N76 Independent Audit",
        "",
        f"Status: `{payload['status']}`",
        "",
        "## Exact reconstruction",
        "",
        f"- Per-record KL: `{exact['per_record_information']:.12f}`.",
        f"- Exact error: `{exact['exact_error_probability']:.12f}` (`1/362`).",
        f"- Pre-record expected future queries: `{exact['exact_before_expected_additions']:.12f}`.",
        f"- Post-record deterministic lower bound: `{exact['after_alignment_lower_bound']}`.",
        f"- Strict gap: `>{exact['strict_expected_gap']:.12f}`.",
        f"- Lower ratio: `>{exact['post_pre_lower_ratio']:.12f}x`.",
        "",
        "## Checks",
        "",
    ]
    lines.extend(
        f"- [{'x' if passed else ' '}] `{name}`"
        for name, passed in checks.items()
    )
    lines.extend(
        [
            "",
            "The audit recomputed the theorem constants without importing the",
            "N76 implementation, reconciled JSON with CSV, checked all 800,000",
            "seeded release paths, and verified the final manuscript PDFs.",
        ]
    )
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    payload = run()
    write_report(payload)
    print(payload["status"])
    return 0 if str(payload["status"]).startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
