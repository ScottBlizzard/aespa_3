from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "analysis"
MANIFEST = ANALYSIS / "n66_figure_manifest_20260716.json"
QA_DIR = ANALYSIS / "paper_assets" / "qa"


def _relative(path: Path) -> str:
    return str(path.relative_to(ROOT)).replace("\\", "/")


def _image_audit(
    path: Path,
    expected_width: int,
    expected_height: int,
    *,
    write_grayscale: bool,
) -> dict[str, object]:
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        pixels = np.asarray(rgb, dtype=np.uint8)
        width, height = rgb.size
        if (width, height) != (expected_width, expected_height):
            raise AssertionError(
                f"{path.name}: expected {(expected_width, expected_height)}, "
                f"got {(width, height)}"
            )
        luminance = np.asarray(rgb.convert("L"), dtype=np.uint8)
        foreground_fraction = float(np.mean(np.min(pixels, axis=2) < 245))
        unique_luminance_levels = int(np.unique(luminance).size)
        if not 0.01 < foreground_fraction < 0.75:
            raise AssertionError(
                f"{path.name}: implausible foreground fraction "
                f"{foreground_fraction:.4f}"
            )
        if unique_luminance_levels < 64:
            raise AssertionError(
                f"{path.name}: only {unique_luminance_levels} luminance levels"
            )
        grayscale_path = None
        if write_grayscale:
            QA_DIR.mkdir(parents=True, exist_ok=True)
            grayscale_path = QA_DIR / f"{path.stem}_grayscale.png"
            rgb.convert("L").convert("RGB").save(grayscale_path, dpi=(300, 300))
        return {
            "width_pixels": width,
            "height_pixels": height,
            "foreground_fraction": foreground_fraction,
            "unique_luminance_levels": unique_luminance_levels,
            "grayscale_preview": (
                _relative(grayscale_path) if grayscale_path is not None else None
            ),
        }


def _pdf_audit(path: Path, width_inches: float, height_inches: float) -> dict[str, object]:
    reader = PdfReader(path)
    if len(reader.pages) != 1:
        raise AssertionError(f"{path.name}: expected one PDF page")
    page = reader.pages[0]
    width_points = float(page.mediabox.width)
    height_points = float(page.mediabox.height)
    if abs(width_points - 72.0 * width_inches) > 0.5:
        raise AssertionError(f"{path.name}: incorrect PDF width")
    if abs(height_points - 72.0 * height_inches) > 0.5:
        raise AssertionError(f"{path.name}: incorrect PDF height")
    resources = page.get("/Resources")
    if resources is not None:
        resources = resources.get_object()
    fonts = resources.get("/Font") if resources is not None else None
    if fonts is not None:
        fonts = fonts.get_object()
    if not fonts:
        raise AssertionError(f"{path.name}: no vector text fonts found")
    return {
        "pages": len(reader.pages),
        "width_points": width_points,
        "height_points": height_points,
        "font_resources": len(fonts),
    }


def _svg_audit(path: Path) -> dict[str, object]:
    root = ET.parse(path).getroot()
    tags = [element.tag.rsplit("}", 1)[-1] for element in root.iter()]
    text_nodes = tags.count("text")
    image_nodes = tags.count("image")
    raw = path.read_text(encoding="utf-8")
    if text_nodes < 8:
        raise AssertionError(f"{path.name}: too few editable text nodes")
    if image_nodes:
        raise AssertionError(f"{path.name}: unexpected raster image nodes")
    if "\ufffd" in raw:
        raise AssertionError(f"{path.name}: replacement glyph found")
    return {
        "text_nodes": text_nodes,
        "raster_image_nodes": image_nodes,
        "view_box": root.attrib.get("viewBox"),
    }


def run() -> dict[str, object]:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    audited_figures = []
    for figure in manifest["figures"]:
        width_inches = float(figure["width_inches"])
        height_inches = float(figure["height_inches"])
        files = {
            suffix: ROOT / relative_path
            for suffix, relative_path in figure["files"].items()
        }
        for path in files.values():
            if not path.is_file() or path.stat().st_size <= 0:
                raise AssertionError(f"missing or empty figure export: {path}")
        png = _image_audit(
            files["png"],
            round(width_inches * 300),
            round(height_inches * 300),
            write_grayscale=True,
        )
        tiff = _image_audit(
            files["tiff"],
            round(width_inches * 600),
            round(height_inches * 600),
            write_grayscale=False,
        )
        audited_figures.append(
            {
                "stem": figure["stem"],
                "png": png,
                "tiff": tiff,
                "pdf": _pdf_audit(files["pdf"], width_inches, height_inches),
                "svg": _svg_audit(files["svg"]),
                "file_sizes_bytes": {
                    suffix: path.stat().st_size for suffix, path in files.items()
                },
            }
        )

    source_data = []
    for relative_path in manifest["source_data"]:
        path = ROOT / relative_path
        if not path.is_file():
            raise AssertionError(f"missing source data: {path}")
        row_count = max(0, len(path.read_text(encoding="utf-8").splitlines()) - 1)
        if row_count < 3:
            raise AssertionError(f"too few source-data rows: {path}")
        source_data.append({"path": _relative(path), "rows": row_count})

    return {
        "schema_version": 1,
        "status": "PASS_N66_FIGURE_QA",
        "checks": [
            "all SVG, PDF, PNG, and TIFF exports exist and are nonempty",
            "PNG and TIFF dimensions match the declared physical size",
            "PDF exports are single-page vector documents with font resources",
            "SVG text remains editable and contains no embedded raster image",
            "raster exports are nonblank and retain grayscale dynamic range",
            "all source-data tables exist and contain data rows",
        ],
        "figures": audited_figures,
        "source_data": source_data,
    }


def write_report(payload: dict[str, object]) -> None:
    json_path = ANALYSIS / "n66_figure_qa_20260716.json"
    json_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# N66 Figure QA",
        "",
        f"Decision: `{payload['status']}`",
        "",
        "Automated gates:",
    ]
    lines.extend(f"- {check}" for check in payload["checks"])
    lines.extend(["", "| Figure | PNG | TIFF | SVG text | PDF fonts | Foreground |", "|---|---:|---:|---:|---:|---:|"])
    for figure in payload["figures"]:
        lines.append(
            "| {stem} | {pw}x{ph} | {tw}x{th} | {text_nodes} | "
            "{fonts} | {foreground:.3f} |".format(
                stem=figure["stem"],
                pw=figure["png"]["width_pixels"],
                ph=figure["png"]["height_pixels"],
                tw=figure["tiff"]["width_pixels"],
                th=figure["tiff"]["height_pixels"],
                text_nodes=figure["svg"]["text_nodes"],
                fonts=figure["pdf"]["font_resources"],
                foreground=figure["png"]["foreground_fraction"],
            )
        )
    lines.extend(
        [
            "",
            "Manual visual review remains required for semantic accuracy,",
            "legend placement, and grayscale distinguishability.",
            "",
            "## Reproduction",
            "",
            "```powershell",
            "python scripts/make_n66_theory_figures.py",
            "python scripts/audit_n66_theory_figures.py",
            "```",
        ]
    )
    (ANALYSIS / "n66_figure_qa_20260716.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> int:
    payload = run()
    write_report(payload)
    print(json.dumps({"status": payload["status"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
