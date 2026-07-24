from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "analysis" / "paper_assets"
N69_CSV = ROOT / "analysis" / "n69_component_persistent_reader_20260716_adaptive.csv"
N74_JSON = ROOT / "analysis" / "n74_release_completion_20260716.json"
N74_EXACT_CSV = ROOT / "analysis" / "n74_release_completion_20260716_exact.csv"
N74_NOISY_CSV = ROOT / "analysis" / "n74_release_completion_20260716_noisy.csv"
RIDGE_CSV = ASSET_DIR / "source_figure_n74_ridge_oracle_trap.csv"
CURVE_CSV = ASSET_DIR / "source_figure_n74_completion_curve.csv"
MANIFEST = ROOT / "analysis" / "n74_figure_manifest_20260716.json"

COLORS = {
    "blue": "#155A8A",
    "red": "#B4473E",
    "green": "#2F7D4A",
    "gold": "#B07A1E",
    "ink": "#262626",
    "muted": "#70757A",
    "line": "#C8CDD1",
    "safe_fill": "#E7F2E9",
    "harm_fill": "#F6E6E3",
}


def configure_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "font.size": 6.6,
            "axes.labelsize": 6.6,
            "axes.titlesize": 7.2,
            "axes.titleweight": "bold",
            "axes.linewidth": 0.75,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "xtick.labelsize": 6.0,
            "ytick.labelsize": 6.0,
            "legend.fontsize": 5.6,
            "legend.frameon": False,
            "lines.linewidth": 1.45,
            "lines.markersize": 4.0,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def ridge_risk(q1: np.ndarray) -> np.ndarray:
    numerator = 100.0 * (
        40_000.0 * q1**4
        - 80_000.0 * q1**3
        + 39_865.0 * q1**2
        + 138.0 * q1
        + 5.0
    )
    denominator = (1_600.0 * q1**2 - 1_660.0 * q1 - 101.0) ** 2
    return numerator / denominator


def completion_curves(
    boundaries: np.ndarray,
    left_endpoint: float,
    right_endpoint: float,
    first_information: float,
    second_information: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    retained = 100.0
    q = 0.95
    left_targets = np.minimum(
        left_endpoint,
        retained
        * q
        * second_information
        / (boundaries + retained * q * (second_information - first_information)),
    )
    left_rates = (
        left_targets * first_information
        + (1.0 - left_targets) * second_information
    )
    left_terminal = np.maximum(
        retained * q / left_targets,
        boundaries / left_rates,
    )
    right_rate = (
        right_endpoint * first_information
        + (1.0 - right_endpoint) * second_information
    )
    right_terminal = np.maximum(
        retained * (1.0 - q) / (1.0 - right_endpoint),
        boundaries / right_rate,
    )
    return left_terminal - retained, right_terminal - retained, left_targets


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.13,
        1.06,
        label,
        transform=ax.transAxes,
        fontsize=8.2,
        fontweight="bold",
        va="top",
    )


def make_figure() -> tuple[
    plt.Figure,
    list[dict[str, object]],
    list[dict[str, float]],
]:
    n69 = read_rows(N69_CSV)
    n74 = json.loads(N74_JSON.read_text(encoding="utf-8"))
    noisy = read_rows(N74_NOISY_CSV)

    fig = plt.figure(figsize=(3.5, 3.55), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=[1.08, 1.0])
    ax_risk = fig.add_subplot(grid[0, :])
    ax_completion = fig.add_subplot(grid[1, 0])
    ax_rate = fig.add_subplot(grid[1, 1])

    fractions = np.linspace(0.0, 1.0, 501)
    risks = ridge_risk(fractions)
    threshold = 0.1
    viable = risks <= threshold
    ax_risk.fill_between(
        fractions,
        0.0,
        threshold,
        where=viable,
        color=COLORS["safe_fill"],
        step="mid",
    )
    ax_risk.fill_between(
        fractions,
        threshold,
        risks,
        where=risks > threshold,
        color=COLORS["harm_fill"],
        alpha=0.65,
    )
    ax_risk.plot(fractions, risks, color=COLORS["blue"], lw=1.65)
    ax_risk.axhline(threshold, color=COLORS["green"], ls="--", lw=1.0)
    point_specs = [
        (0.0, "oracle A", (9, 14), "left"),
        (0.5, "average\nunsafe", (0, -15), "center"),
        (1.0, "oracle B", (-9, 14), "right"),
    ]
    for fraction, label, offset, align in point_specs:
        risk = float(ridge_risk(np.asarray([fraction]))[0])
        color = COLORS["green"] if risk <= threshold else COLORS["red"]
        ax_risk.scatter(
            [fraction], [risk], color=color, edgecolor="white", linewidth=0.6, zorder=4
        )
        ax_risk.annotate(
            label,
            (fraction, risk),
            xytext=offset,
            textcoords="offset points",
            ha=align,
            va="top" if fraction == 0.5 else "bottom",
            fontsize=5.9,
            color=color,
            fontweight="bold",
            linespacing=0.95,
            bbox={
                "facecolor": "white",
                "edgecolor": "none",
                "pad": 0.55,
                "alpha": 0.9,
            },
        )
    ax_risk.text(
        0.76,
        0.17,
        "$\\rho=0.1$",
        transform=ax_risk.transAxes,
        ha="center",
        va="center",
        fontsize=5.9,
        color=COLORS["green"],
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.55, "alpha": 0.9},
    )
    ax_risk.set_title("Unique answer, disconnected release components", pad=3)
    ax_risk.set_xlabel("Action-1 fraction, $q_1$")
    ax_risk.set_ylabel("Reader risk")
    ax_risk.set_xlim(-0.02, 1.02)
    ax_risk.set_ylim(0.0, 1.02)
    ax_risk.set_xticks([0.0, 0.5, 1.0])
    ax_risk.set_yticks([0.0, 0.5, 1.0])
    panel_label(ax_risk, "a")

    geometry = n74["geometry"]
    information = n74["action_information"]
    crossover = float(n74["crossover_log_boundary"])
    curve_boundaries = np.geomspace(100.0, 12_000.0, 401)
    left_curve, right_curve, left_targets = completion_curves(
        curve_boundaries,
        float(geometry["left_component_right"]),
        float(geometry["right_component_left"]),
        float(information["first"]),
        float(information["second"]),
    )
    ax_completion.plot(
        curve_boundaries,
        left_curve,
        color=COLORS["blue"],
        label="info-favored left",
    )
    ax_completion.plot(
        curve_boundaries,
        right_curve,
        color=COLORS["gold"],
        label="debt-favored right",
    )
    ax_completion.plot(
        curve_boundaries,
        np.minimum(left_curve, right_curve),
        color=COLORS["green"],
        lw=2.1,
        label="joint selector",
        zorder=3,
    )
    for component, color, marker in (
        ("left", COLORS["blue"], "o"),
        ("right", COLORS["gold"], "s"),
    ):
        rows = sorted(
            (row for row in noisy if row["component"] == component),
            key=lambda row: float(row["log_boundary"]),
        )
        ax_completion.errorbar(
            [float(row["log_boundary"]) for row in rows],
            [float(row["mean_additions"]) for row in rows],
            yerr=[float(row["addition_standard_error"]) for row in rows],
            fmt=marker,
            ms=3.0,
            mfc="white",
            mec=color,
            mew=0.8,
            ecolor=color,
            elinewidth=0.6,
            capsize=1.0,
            zorder=4,
        )
    ax_completion.axvline(crossover, color=COLORS["red"], ls="--", lw=0.85)
    ax_completion.annotate(
        "$L_\\times=4212$",
        (crossover, 6_100),
        xytext=(0.60, 0.82),
        textcoords="axes fraction",
        ha="center",
        va="center",
        fontsize=5.2,
        color=COLORS["red"],
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.65, "alpha": 0.94},
        arrowprops={"arrowstyle": "-", "color": COLORS["red"], "lw": 0.6},
    )
    ax_completion.set_xscale("log")
    ax_completion.set_yscale("log")
    ax_completion.set_title("The fastest component flips", pad=3)
    ax_completion.set_xlabel("Evidence boundary, $L$")
    ax_completion.set_ylabel("Added records")
    ax_completion.set_xticks([100, 1000, 10_000], ["100", "1k", "10k"])
    ax_completion.set_yticks([100, 1000, 10_000], ["100", "1k", "10k"])
    ax_completion.set_ylim(55.0, 25_000.0)
    ax_completion.grid(axis="y", which="major", color=COLORS["line"], lw=0.5, alpha=0.7)
    ax_completion.legend(
        loc="lower right",
        handlelength=1.4,
        labelspacing=0.22,
        frameon=True,
        facecolor="white",
        edgecolor="none",
        framealpha=0.9,
    )
    panel_label(ax_completion, "b")

    for environment, color, marker in (
        ("0", COLORS["blue"], "o"),
        ("1", COLORS["gold"], "s"),
    ):
        rows = sorted(
            (
                row
                for row in n69
                if row["policy"] == "component_joint"
                and row["environment"] == environment
            ),
            key=lambda row: float(row["log_boundary"]),
        )
        boundaries = np.asarray([float(row["log_boundary"]) for row in rows])
        ratios = np.asarray(
            [
                float(row["normalized_mean_queries"])
                / float(row["oracle_normalized_queries"])
                for row in rows
            ]
        )
        ax_rate.plot(
            boundaries,
            ratios,
            color=color,
            marker=marker,
            label=f"env. {environment}",
        )
        ax_rate.annotate(
            f"{ratios[-1]:.3f}$\\times$",
            (boundaries[-1], ratios[-1]),
            xytext=(-8, -13 if environment == "0" else 12),
            textcoords="offset points",
            ha="right",
            fontsize=5.5,
            color=color,
            bbox={
                "facecolor": "white",
                "edgecolor": "none",
                "pad": 0.45,
                "alpha": 0.92,
            },
        )
    ax_rate.axhline(1.0, color=COLORS["green"], ls="--", lw=0.9)
    ax_rate.set_xscale("log")
    ax_rate.set_yscale("log")
    ax_rate.set_title("Guard overhead vanishes", pad=3)
    ax_rate.set_xlabel("Likelihood boundary, $L$")
    ax_rate.set_ylabel("Queries / oracle")
    ax_rate.set_xticks([10, 100, 1000], ["10", "100", "1000"])
    ax_rate.set_yticks([1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"])
    ax_rate.set_ylim(0.9, 30.0)
    ax_rate.grid(axis="y", which="major", color=COLORS["line"], lw=0.5, alpha=0.7)
    ax_rate.legend(loc="upper right", handlelength=1.6)
    panel_label(ax_rate, "c")

    ridge_rows = [
        {
            "first_action_fraction": float(fraction),
            "deployment_excess_risk": float(risk),
            "risk_threshold": threshold,
            "viable": bool(is_viable),
        }
        for fraction, risk, is_viable in zip(fractions, risks, viable, strict=True)
    ]
    curve_rows = [
        {
            "log_boundary": float(boundary),
            "left_added_records": float(left_added),
            "right_added_records": float(right_added),
            "completion_aware_added_records": float(min(left_added, right_added)),
            "left_target_first_action_fraction": float(left_target),
        }
        for boundary, left_added, right_added, left_target in zip(
            curve_boundaries,
            left_curve,
            right_curve,
            left_targets,
            strict=True,
        )
    ]
    return fig, ridge_rows, curve_rows


def write_rows(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def export_figure(fig: plt.Figure) -> dict[str, object]:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    stem = "figure_n74_ledger_completion"
    files: dict[str, str] = {}
    for suffix, kwargs in (
        ("svg", {}),
        ("pdf", {}),
        ("png", {"dpi": 300}),
        ("tiff", {"dpi": 600}),
    ):
        path = ASSET_DIR / f"{stem}.{suffix}"
        fig.savefig(path, **kwargs)
        files[suffix] = str(path.relative_to(ROOT))
    width, height = fig.get_size_inches()
    plt.close(fig)
    return {
        "stem": stem,
        "width_inches": float(width),
        "height_inches": float(height),
        "files": files,
    }


def main() -> int:
    configure_style()
    for path in (N69_CSV, N74_JSON, N74_EXACT_CSV, N74_NOISY_CSV):
        if not path.exists():
            raise FileNotFoundError(path)

    figure, ridge_rows, curve_rows = make_figure()
    write_rows(RIDGE_CSV, ridge_rows)
    write_rows(CURVE_CSV, curve_rows)
    manifest = {
        "schema_version": 1,
        "backend": "python-matplotlib",
        "conclusion": (
            "Disconnected reader-safe components make oracle averaging unsafe, "
            "while immutable retained counts make the fastest component depend "
            "jointly on history and the evidence boundary."
        ),
        "figure": export_figure(figure),
        "source_data": [
            str(RIDGE_CSV.relative_to(ROOT)),
            str(CURVE_CSV.relative_to(ROOT)),
            str(N69_CSV.relative_to(ROOT)),
            str(N74_EXACT_CSV.relative_to(ROOT)),
            str(N74_NOISY_CSV.relative_to(ROOT)),
        ],
        "statistics": {
            "n74_repeats_per_component_and_boundary": [4000, 4000, 3000, 3000, 2000, 2000],
            "center": "Monte Carlo mean additions",
            "spread": "standard error of the mean",
            "analytic_line": "divisible deterministic KL-completion envelope",
        },
    }
    MANIFEST.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "status": "PASS_N74_FIGURE_EXPORT",
                "manifest": str(MANIFEST.relative_to(ROOT)),
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
