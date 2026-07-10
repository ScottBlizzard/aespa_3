from __future__ import annotations

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "analysis" / "paper_assets"
EXPOSURE_CSV = ASSET_DIR / "table_acst_principled_4090_20260709_n27_server_exposure_curve.csv"
REPAIR_CSV = ASSET_DIR / "table_acst_principled_4090_20260709_n27_server_curve.csv"
OUT = ASSET_DIR / "figure_n27_exposure_repair_separation"


STRATEGIES = {
    "random": "Random",
    "acst": "ACST ratio",
    "bicd": "BICD exposure",
    "bicd_diverse": "BICD-diverse",
    "bicd_adaptive": "BICD-adaptive",
    "oracle_false": "Oracle exposure",
}

COLORS = {
    "random": "#7A7A7A",
    "acst": "#2F6FAE",
    "bicd": "#D8892B",
    "bicd_diverse": "#2C8C6B",
    "bicd_adaptive": "#7E63B6",
    "oracle_false": "#111111",
}

MARKERS = {
    "random": "o",
    "acst": "s",
    "bicd": "D",
    "bicd_diverse": "^",
    "bicd_adaptive": "v",
    "oracle_false": "X",
}


def read_metric(path: Path, metric: str) -> dict[str, dict[int, float]]:
    table: dict[str, dict[int, float]] = {key: {} for key in STRATEGIES}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            strategy = row["strategy"]
            if strategy not in table:
                continue
            budget = int(row["budget"])
            if budget == 0 or budget > 160:
                continue
            table[strategy][budget] = float(row[metric])
    return table


def draw_panel(ax, data: dict[str, dict[int, float]], ylabel: str, title: str, band: tuple[float, float] | None) -> None:
    budgets = [5, 10, 20, 40, 80, 160]
    if band is not None:
        ax.axhspan(band[0], band[1], color="#EAF3EF", zorder=0)
    for strategy, label in STRATEGIES.items():
        ys = [data[strategy].get(b) for b in budgets]
        if any(y is None for y in ys):
            continue
        linestyle = "--" if strategy == "oracle_false" else "-"
        linewidth = 1.9 if strategy not in {"random", "oracle_false"} else 1.5
        ax.plot(
            budgets,
            ys,
            marker=MARKERS[strategy],
            markersize=4.2,
            linewidth=linewidth,
            linestyle=linestyle,
            color=COLORS[strategy],
            label=label,
        )
    ax.set_xscale("log", base=2)
    ax.set_xticks(budgets)
    ax.set_xticklabels([str(b) for b in budgets])
    ax.set_xlabel("Intervention-label budget")
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", fontweight="bold", pad=8)
    ax.set_ylim(-0.03, 1.04)
    ax.grid(axis="y", color="#D8D8D8", linewidth=0.6, alpha=0.75)
    ax.grid(axis="x", color="#E5E5E5", linewidth=0.5, alpha=0.45)


def main() -> None:
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
            "svg.fonttype": "none",
            "pdf.fonttype": 42,
            "font.size": 7.5,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.linewidth": 0.8,
            "legend.frameon": False,
        }
    )

    exposure = read_metric(EXPOSURE_CSV, "false_intervention_claim_mean")
    repair = read_metric(REPAIR_CSV, "false_intervention_claim_mean")

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.55), sharex=True)
    draw_panel(
        axes[0],
        exposure,
        "Selected false-claim rate",
        "A. Discover unsupported claims",
        (0.90, 1.0),
    )
    draw_panel(
        axes[1],
        repair,
        "Held-out false-claim rate after repair",
        "B. Calibrate after labels",
        (0.0, 0.05),
    )

    axes[0].text(5.4, 0.925, "high-exposure band", color="#2C8C6B", fontsize=7)
    axes[1].text(5.4, 0.062, "low-false repair band", color="#2C8C6B", fontsize=7)
    axes[1].annotate(
        "Exposure-optimal\nlabels can be bad\nrepair labels",
        xy=(40, repair["oracle_false"][40]),
        xytext=(58, 0.56),
        arrowprops=dict(arrowstyle="-|>", color="#111111", lw=0.8),
        ha="left",
        va="center",
        fontsize=7,
        color="#111111",
    )
    axes[1].annotate(
        "Diverse/adaptive\nselection repairs",
        xy=(40, repair["bicd_diverse"][40]),
        xytext=(16, 0.22),
        arrowprops=dict(arrowstyle="-|>", color=COLORS["bicd_diverse"], lw=0.8),
        ha="left",
        va="center",
        fontsize=7,
        color=COLORS["bicd_diverse"],
    )

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=6,
        bbox_to_anchor=(0.5, -0.025),
        columnspacing=1.0,
        handlelength=1.6,
    )
    fig.tight_layout(rect=(0, 0.10, 1, 1), w_pad=2.4)
    fig.savefig(f"{OUT}.png", dpi=600, bbox_inches="tight")
    fig.savefig(f"{OUT}.pdf", bbox_inches="tight")
    fig.savefig(f"{OUT}.svg", bbox_inches="tight")
    print(f"Wrote {OUT}.png")
    print(f"Wrote {OUT}.pdf")
    print(f"Wrote {OUT}.svg")


if __name__ == "__main__":
    main()
