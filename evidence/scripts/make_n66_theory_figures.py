from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from finite_paired_sprt import paired_information_drift  # noqa: E402
from paired_intervention_viability import (  # noqa: E402
    natural_paired_identification_tax,
)
from reader_induced_viability import (  # noqa: E402
    nonconvex_ridge_mixture_risk,
)
from viable_characteristic_time import binary_symmetric_kl  # noqa: E402


ASSET_DIR = ROOT / "analysis" / "paper_assets"
SIMULATION_CSV = ROOT / "analysis" / "n66_finite_paired_sprt_20260716_simulation.csv"
N67_SIMULATION_CSV = (
    ROOT / "analysis" / "n67_large_boundary_reader_safety_20260716.csv"
)
HIGH_ERROR = 0.05
LOW_ERROR = 0.20
RISK_THRESHOLD = 0.25

COLORS = {
    "high": "#B64342",
    "low": "#6F7478",
    "viable": "#0F4D92",
    "safe": "#2E7D32",
    "teal": "#42949E",
    "ink": "#272727",
    "muted": "#767676",
    "line": "#C7C9CC",
    "infeasible_fill": "#ECEDEF",
    "strict_fill": "#E8F0F8",
    "safe_fill": "#E9F4EA",
    "harm_fill": "#F7E7E5",
    "white": "#FFFFFF",
}


def configure_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "font.size": 7,
            "axes.labelsize": 7,
            "axes.titlesize": 8,
            "axes.linewidth": 0.8,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "xtick.labelsize": 6.5,
            "ytick.labelsize": 6.5,
            "legend.fontsize": 6.5,
            "legend.frameon": False,
            "lines.linewidth": 1.6,
            "lines.markersize": 4.5,
            "savefig.facecolor": "white",
            "figure.facecolor": "white",
        }
    )


def export_figure(fig: plt.Figure, stem: str) -> dict[str, object]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    paths = {}
    for suffix, kwargs in (
        ("svg", {}),
        ("pdf", {}),
        ("png", {"dpi": 300}),
        ("tiff", {"dpi": 600}),
    ):
        path = ASSET_DIR / f"{stem}.{suffix}"
        fig.savefig(path, **kwargs)
        paths[suffix] = str(path.relative_to(ROOT))
    width, height = fig.get_size_inches()
    plt.close(fig)
    return {
        "stem": stem,
        "width_inches": float(width),
        "height_inches": float(height),
        "files": paths,
    }


def _box(
    ax: plt.Axes,
    x: float,
    y: float,
    width: float,
    height: float,
    text: str,
    *,
    facecolor: str,
    edgecolor: str,
    textcolor: str = COLORS["ink"],
    linewidth: float = 1.0,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle="round,pad=0.008,rounding_size=0.012",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=linewidth,
    )
    ax.add_patch(patch)
    ax.text(
        x + width / 2,
        y + height / 2,
        text,
        ha="center",
        va="center",
        color=textcolor,
        fontsize=6.6,
        linespacing=1.15,
    )


def _arrow(
    ax: plt.Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    color: str = COLORS["muted"],
    label: str | None = None,
    label_offset: tuple[float, float] = (0.0, 0.0),
    style: str = "-",
) -> None:
    ax.annotate(
        "",
        xy=end,
        xytext=start,
        arrowprops={
            "arrowstyle": "-|>",
            "color": color,
            "lw": 1.2,
            "linestyle": style,
            "shrinkA": 1,
            "shrinkB": 1,
            "mutation_scale": 8,
        },
    )
    if label:
        midpoint = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        ax.text(
            midpoint[0] + label_offset[0],
            midpoint[1] + label_offset[1],
            label,
            ha="center",
            va="center",
            fontsize=5.8,
            color=color,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4},
        )


def make_figure1() -> plt.Figure:
    fig = plt.figure(figsize=(7.2, 3.0))
    ax = fig.add_axes([0.015, 0.03, 0.97, 0.94])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.0, 0.975, "a", fontsize=9, fontweight="bold", va="top")
    ax.text(
        0.035,
        0.965,
        "Complete paired-response reuse",
        fontsize=8,
        fontweight="bold",
        va="top",
        color=COLORS["ink"],
    )
    _box(
        ax,
        0.035,
        0.66,
        0.16,
        0.18,
        "Paired trajectory\nY(0), Y(s)",
        facecolor="#F2F5F8",
        edgecolor=COLORS["teal"],
    )
    _box(
        ax,
        0.25,
        0.66,
        0.17,
        0.18,
        "Append-only ledger\n(id, action, X, Z)",
        facecolor="#F7F7F7",
        edgecolor=COLORS["ink"],
    )
    _box(
        ax,
        0.52,
        0.79,
        0.14,
        0.13,
        "Identifier\nθ̂",
        facecolor=COLORS["strict_fill"],
        edgecolor=COLORS["viable"],
    )
    _box(
        ax,
        0.52,
        0.57,
        0.14,
        0.13,
        "Declared reader\nTrain(all Z)",
        facecolor=COLORS["harm_fill"],
        edgecolor=COLORS["high"],
    )
    _box(
        ax,
        0.76,
        0.68,
        0.19,
        0.18,
        "Joint terminal test\nID error ≤ δ\nreader risk ≤ ρ",
        facecolor="#F7F7F7",
        edgecolor=COLORS["ink"],
    )
    _arrow(ax, (0.195, 0.75), (0.25, 0.75))
    _arrow(
        ax,
        (0.42, 0.77),
        (0.52, 0.85),
        color=COLORS["viable"],
        label="diagnostic X",
        label_offset=(0.0, 0.035),
    )
    _arrow(
        ax,
        (0.42, 0.71),
        (0.52, 0.635),
        color=COLORS["high"],
        label="paired effect Z",
        label_offset=(0.0, -0.035),
    )
    _arrow(ax, (0.66, 0.85), (0.76, 0.80), color=COLORS["viable"])
    _arrow(ax, (0.66, 0.635), (0.76, 0.72), color=COLORS["high"])
    ax.text(
        0.34,
        0.575,
        "No outcome-dependent deletion or reweighting",
        ha="center",
        va="center",
        fontsize=6.1,
        color=COLORS["high"],
        fontweight="bold",
    )

    ax.plot([0.02, 0.98], [0.49, 0.49], color=COLORS["line"], lw=0.8)
    ax.text(0.0, 0.455, "b", fontsize=9, fontweight="bold", va="top")
    ax.text(
        0.035,
        0.445,
        "Split-use relaxation",
        fontsize=8,
        fontweight="bold",
        va="top",
        color=COLORS["ink"],
    )
    _box(
        ax,
        0.035,
        0.16,
        0.16,
        0.18,
        "Same paired\ntrajectory",
        facecolor="#F2F5F8",
        edgecolor=COLORS["teal"],
    )
    _box(
        ax,
        0.25,
        0.16,
        0.17,
        0.18,
        "Audit ledger\nretains every record",
        facecolor="#F7F7F7",
        edgecolor=COLORS["ink"],
    )
    _box(
        ax,
        0.50,
        0.29,
        0.13,
        0.12,
        "Identifier\nuses all X",
        facecolor=COLORS["strict_fill"],
        edgecolor=COLORS["viable"],
    )
    _box(
        ax,
        0.48,
        0.10,
        0.17,
        0.12,
        "Post-response gate\ninclude / exclude Z",
        facecolor=COLORS["safe_fill"],
        edgecolor=COLORS["safe"],
    )
    _box(
        ax,
        0.73,
        0.10,
        0.15,
        0.12,
        "Reader\nTrain(masked Z)",
        facecolor=COLORS["safe_fill"],
        edgecolor=COLORS["safe"],
    )
    _arrow(ax, (0.195, 0.25), (0.25, 0.25))
    _arrow(
        ax,
        (0.42, 0.27),
        (0.50, 0.35),
        color=COLORS["viable"],
        label="X",
        label_offset=(0.0, 0.03),
    )
    _arrow(
        ax,
        (0.42, 0.21),
        (0.48, 0.16),
        color=COLORS["safe"],
        label="Z",
        label_offset=(0.0, -0.025),
    )
    _arrow(ax, (0.65, 0.16), (0.73, 0.16), color=COLORS["safe"])
    _box(
        ax,
        0.75,
        0.27,
        0.20,
        0.11,
        "Policy inclusion\n"
        "$\\Pi_{\\mathrm{forced}} \\subset \\Pi_{\\mathrm{split}}$",
        facecolor=COLORS["safe_fill"],
        edgecolor=COLORS["safe"],
    )
    return fig


def _read_simulation_rows() -> list[dict[str, object]]:
    with SIMULATION_CSV.open("r", encoding="utf-8", newline="") as handle:
        raw = list(csv.DictReader(handle))
    rows: list[dict[str, object]] = []
    numeric_fields = {
        "target_error",
        "repeats",
        "high_fraction",
        "population_reader_risk",
        "information_drift",
        "observed_identification_error",
        "identification_error_standard_error",
        "mean_queries",
        "query_standard_error",
        "median_queries",
        "normalized_mean_queries",
        "wald_mean_lower",
        "wald_mean_upper",
        "asymptotic_mean_queries",
        "reader_success_probability",
        "mean_reader_risk",
        "reader_risk_standard_error",
    }
    for raw_row in raw:
        row: dict[str, object] = dict(raw_row)
        for field in numeric_fields:
            row[field] = float(raw_row[field])
        rows.append(row)
    return rows


def _read_n67_rows() -> list[dict[str, object]]:
    with N67_SIMULATION_CSV.open("r", encoding="utf-8", newline="") as handle:
        raw = list(csv.DictReader(handle))
    numeric_fields = {
        "log_boundary",
        "repeats",
        "high_fraction",
        "reader_success_probability",
        "reader_success_wilson_lower",
        "reader_success_wilson_upper",
    }
    rows: list[dict[str, object]] = []
    for raw_row in raw:
        row: dict[str, object] = dict(raw_row)
        for field in numeric_fields:
            row[field] = float(raw_row[field])
        rows.append(row)
    return rows


def _write_rows(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.16,
        1.08,
        label,
        transform=ax.transAxes,
        fontsize=9,
        fontweight="bold",
        va="top",
        ha="left",
    )


def make_figure2() -> tuple[plt.Figure, list[dict[str, object]]]:
    rho_values = np.linspace(0.01, 4.0, 500)
    ordinary_rate = binary_symmetric_kl(HIGH_ERROR)
    curve_rows: list[dict[str, object]] = []
    viable_rates = []
    inflations = []
    for rho in rho_values:
        try:
            result = natural_paired_identification_tax(
                HIGH_ERROR, LOW_ERROR, float(rho)
            )
        except ValueError:
            regime = "infeasible"
            viable_rate = math.nan
            inflation = math.nan
            high_fraction = math.nan
        else:
            viable_rate = result.viable_information_rate
            inflation = result.characteristic_time_inflation
            high_fraction = result.high_fraction
            regime = "no_tax" if math.isclose(high_fraction, 1.0) else "strict_tax"
        viable_rates.append(viable_rate)
        inflations.append(inflation)
        curve_rows.append(
            {
                "risk_threshold": float(rho),
                "regime": regime,
                "high_fraction": high_fraction,
                "viable_information_rate": viable_rate,
                "ordinary_information_rate": ordinary_rate,
                "characteristic_time_inflation": inflation,
            }
        )

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.9), layout="constrained")
    ax_rate, ax_tax, ax_budget, ax_reader = axes.flat
    low_risk = (2.0 * LOW_ERROR) ** 2
    high_risk = (2.0 * (1.0 - HIGH_ERROR)) ** 2
    for ax in (ax_rate, ax_tax):
        ax.axvspan(0.0, low_risk, color=COLORS["infeasible_fill"], zorder=0)
        ax.axvspan(low_risk, high_risk, color=COLORS["strict_fill"], zorder=0)
        ax.axvspan(high_risk, 4.0, color=COLORS["safe_fill"], zorder=0)
        ax.axvline(low_risk, color=COLORS["muted"], lw=0.8, ls=":")
        ax.axvline(high_risk, color=COLORS["muted"], lw=0.8, ls=":")
        ax.set_xlim(0.0, 4.0)
        ax.set_xlabel("Reader-risk tolerance ρ")

    ax_rate.plot(
        rho_values,
        np.full_like(rho_values, ordinary_rate),
        color=COLORS["high"],
        ls="--",
        label="Ordinary information",
    )
    ax_rate.plot(
        rho_values,
        viable_rates,
        color=COLORS["viable"],
        label="Viable information",
    )
    canonical = natural_paired_identification_tax(
        HIGH_ERROR, LOW_ERROR, RISK_THRESHOLD
    )
    ax_rate.scatter(
        [RISK_THRESHOLD],
        [canonical.viable_information_rate],
        color=COLORS["viable"],
        edgecolor="white",
        linewidth=0.6,
        zorder=4,
    )
    ax_rate.annotate(
        "0.953",
        (RISK_THRESHOLD, canonical.viable_information_rate),
        xytext=(8, 7),
        textcoords="offset points",
        fontsize=6.3,
        color=COLORS["viable"],
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6, "alpha": 0.9},
    )
    ax_rate.set_ylabel("Information per query")
    ax_rate.set_ylim(0.0, 2.9)
    ax_rate.legend(loc="lower right")
    regime_box = {"facecolor": "white", "edgecolor": "none", "pad": 0.6, "alpha": 0.88}
    ax_rate.text(
        0.07, 2.82, "infeasible", color=COLORS["muted"], fontsize=6,
        va="top", bbox=regime_box,
    )
    ax_rate.text(
        1.75, 2.82, "strict tax", color=COLORS["viable"], fontsize=6,
        ha="center", va="top", bbox=regime_box,
    )
    ax_rate.text(
        3.72, 2.82, "no tax", color=COLORS["safe"], fontsize=6,
        ha="center", va="top", bbox=regime_box,
    )
    _panel_label(ax_rate, "a")

    ax_tax.plot(rho_values, inflations, color=COLORS["viable"])
    ax_tax.scatter(
        [RISK_THRESHOLD],
        [canonical.characteristic_time_inflation],
        color=COLORS["viable"],
        edgecolor="white",
        linewidth=0.6,
        zorder=4,
    )
    ax_tax.annotate(
        "2.78×",
        (RISK_THRESHOLD, canonical.characteristic_time_inflation),
        xytext=(13, -9),
        textcoords="offset points",
        fontsize=6.5,
        fontweight="bold",
        color=COLORS["viable"],
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.7, "alpha": 0.9},
    )
    ax_tax.axhline(1.0, color=COLORS["safe"], ls="--", lw=1.0)
    ax_tax.set_ylabel("Characteristic-time inflation")
    ax_tax.set_ylim(0.9, 3.4)
    _panel_label(ax_tax, "b")

    rows = _read_simulation_rows()
    policy_style = {
        "high_only": ("High-only", COLORS["high"], "o", "-"),
        "low_only": ("Low-only", COLORS["low"], "s", "--"),
        "viable_interior": ("Viable ($q_h$=0.05)", COLORS["viable"], "D", "-"),
    }
    for policy, (label, color, marker, linestyle) in policy_style.items():
        selected = sorted(
            (row for row in rows if row["policy"] == policy),
            key=lambda row: math.log(1.0 / float(row["target_error"])),
        )
        x = np.array(
            [math.log10(1.0 / float(row["target_error"])) for row in selected]
        )
        y = np.array([float(row["normalized_mean_queries"]) for row in selected])
        yerr = np.array(
            [
                1.96
                * float(row["query_standard_error"])
                / math.log(1.0 / float(row["target_error"]))
                for row in selected
            ]
        )
        ax_budget.errorbar(
            x,
            y,
            yerr=yerr,
            label=label,
            color=color,
            marker=marker,
            linestyle=linestyle,
            capsize=2,
            elinewidth=0.8,
        )
        high_fraction = float(selected[0]["high_fraction"])
        asymptote = 1.0 / paired_information_drift(
            high_fraction, HIGH_ERROR, LOW_ERROR
        )
        ax_budget.axhline(asymptote, color=color, lw=0.7, ls=":", alpha=0.85)

    ax_budget.set_xlabel("Confidence, $\\log_{10}(1/\\delta)$")
    ax_budget.set_ylabel("Mean queries / log(1/δ)")
    ax_budget.set_xlim(0.8, 6.2)
    ax_budget.set_ylim(0.3, 1.55)
    ax_budget.legend(
        loc="center left",
        bbox_to_anchor=(0.02, 0.48),
        handlelength=1.8,
        labelspacing=0.25,
        frameon=True,
        facecolor="white",
        edgecolor="none",
        framealpha=0.92,
    )
    _panel_label(ax_budget, "c")

    n67_rows = _read_n67_rows()
    reader_style = {
        "diagonal": ("Diagonal $q_h^L$", COLORS["viable"], "D", "-"),
        "fixed_interior": ("Fixed $q_h$=0.05", COLORS["teal"], "o", "--"),
        "boundary": ("Boundary $q_h$=1/15", COLORS["high"], "^", ":"),
        "low_only": ("Low-only", COLORS["low"], "s", "-."),
    }
    for policy, (label, color, marker, linestyle) in reader_style.items():
        selected = sorted(
            (row for row in n67_rows if row["policy"] == policy),
            key=lambda row: float(row["log_boundary"]),
        )
        x = np.log10(
            np.array([float(row["log_boundary"]) for row in selected])
        )
        y = np.array(
            [float(row["reader_success_probability"]) for row in selected]
        )
        lower = np.array(
            [float(row["reader_success_wilson_lower"]) for row in selected]
        )
        upper = np.array(
            [float(row["reader_success_wilson_upper"]) for row in selected]
        )
        ax_reader.errorbar(
            x,
            y,
            yerr=np.vstack((y - lower, upper - y)),
            label=label,
            color=color,
            marker=marker,
            linestyle=linestyle,
            capsize=2,
            elinewidth=0.8,
        )
    ax_reader.axhline(0.5, color=COLORS["muted"], lw=0.8, ls=":")
    ax_reader.axhline(0.95, color=COLORS["safe"], lw=0.8, ls="--")
    ax_reader.set_xlabel("Log boundary, $\\log_{10} L$")
    ax_reader.set_ylabel("Terminal reader-safe frequency")
    ax_reader.set_xlim(0.85, 5.2)
    ax_reader.set_ylim(0.45, 1.025)
    ax_reader.set_yticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    reader_handles, reader_labels = ax_reader.get_legend_handles_labels()
    fig.legend(
        reader_handles,
        reader_labels,
        loc="outside lower center",
        ncol=4,
        columnspacing=1.2,
        handlelength=2.0,
    )
    _panel_label(ax_reader, "d")
    return fig, curve_rows


def make_figure3() -> tuple[plt.Figure, list[dict[str, object]]]:
    fractions = np.linspace(0.0, 1.0, 501)
    risks = np.array(
        [nonconvex_ridge_mixture_risk(float(value)) for value in fractions]
    )
    threshold = 0.1
    viable = risks <= threshold
    rows = [
        {
            "first_action_fraction": float(fraction),
            "deployment_excess_risk": float(risk),
            "risk_threshold": threshold,
            "viable": bool(is_viable),
        }
        for fraction, risk, is_viable in zip(
            fractions, risks, viable, strict=True
        )
    ]
    fig, ax = plt.subplots(figsize=(3.5, 2.7), layout="constrained")
    ax.fill_between(
        fractions,
        0.0,
        threshold,
        where=viable,
        color=COLORS["safe_fill"],
        alpha=1.0,
        step="mid",
        label="Reader-viable mixtures",
    )
    ax.plot(fractions, risks, color=COLORS["viable"], lw=1.8)
    ax.axhline(
        threshold,
        color=COLORS["safe"],
        ls="--",
        lw=1.1,
        label="Risk threshold ρ=0.1",
    )
    points = [
        (0.0, nonconvex_ridge_mixture_risk(0.0), "0.049\nsafe"),
        (0.5, nonconvex_ridge_mixture_risk(0.5), "0.901\nunsafe"),
        (1.0, nonconvex_ridge_mixture_risk(1.0), "0.031\nsafe"),
    ]
    for x, y, label in points:
        color = COLORS["safe"] if y <= threshold else COLORS["high"]
        ax.scatter(
            [x],
            [y],
            color=color,
            edgecolor="white",
            linewidth=0.7,
            zorder=4,
        )
        offset = (6, 5) if x < 0.75 else (-6, 5)
        align = "left" if x < 0.75 else "right"
        ax.annotate(
            label,
            (x, y),
            xytext=offset,
            textcoords="offset points",
            fontsize=6.2,
            color=color,
            ha=align,
            va="bottom",
        )
    ax.annotate(
        "Both endpoints are viable,\nbut their midpoint is not",
        xy=(0.5, risks[len(risks) // 2]),
        xytext=(0.18, 0.63),
        textcoords="data",
        arrowprops={"arrowstyle": "->", "lw": 0.9, "color": COLORS["muted"]},
        fontsize=6.3,
        color=COLORS["ink"],
    )
    ax.set_xlabel("Fraction of action 1, $q_1$")
    ax.set_ylabel("Deployment excess risk")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0.0, 1.02)
    ax.legend(loc="upper right")
    return fig, rows


def main() -> int:
    configure_style()
    if not SIMULATION_CSV.exists() or not N67_SIMULATION_CSV.exists():
        raise FileNotFoundError(
            "run the N66 and N67 simulation scripts before figure generation"
        )
    manifest = {
        "schema_version": 1,
        "backend": "python-matplotlib",
        "figures": [],
        "source_data": [],
    }

    manifest["figures"].append(  # type: ignore[union-attr]
        export_figure(make_figure1(), "figure_n66_forced_vs_split_contract")
    )
    figure2, rate_rows = make_figure2()
    rate_path = ASSET_DIR / "source_figure_n66_viable_information_curve.csv"
    _write_rows(rate_path, rate_rows)
    manifest["source_data"].append(str(rate_path.relative_to(ROOT)))  # type: ignore[union-attr]
    manifest["source_data"].append(str(SIMULATION_CSV.relative_to(ROOT)))  # type: ignore[union-attr]
    manifest["source_data"].append(str(N67_SIMULATION_CSV.relative_to(ROOT)))  # type: ignore[union-attr]
    manifest["figures"].append(  # type: ignore[union-attr]
        export_figure(figure2, "figure_n66_viable_information_and_finite_sprt")
    )

    figure3, risk_rows = make_figure3()
    risk_path = ASSET_DIR / "source_figure_n66_nonconvex_ridge_curve.csv"
    _write_rows(risk_path, risk_rows)
    manifest["source_data"].append(str(risk_path.relative_to(ROOT)))  # type: ignore[union-attr]
    manifest["figures"].append(  # type: ignore[union-attr]
        export_figure(figure3, "figure_n66_nonconvex_reader_viability")
    )

    manifest_path = ROOT / "analysis" / "n66_figure_manifest_20260716.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": "PASS_N66_FIGURE_EXPORT", "manifest": str(manifest_path)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
