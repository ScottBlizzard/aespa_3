from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FixedFormatter


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "analysis" / "paper_assets"
OUT = ROOT / "aaai2027" / "figures"


PALETTE = {
    "direct": "#C85A38",
    "gated": "#2F7F73",
    "ridge": "#6A6A6A",
    "chronos": "#5B6FA8",
    "random": "#777777",
    "acst": "#2F6FB0",
    "contrast": "#8A5BA8",
    "diverse": "#D08A1E",
    "effect": "#B0437C",
}


LABELS = {
    "pooled_transformer_direct": "Pooled Tr. direct",
    "pooled_transformer_probe_gated": "Pooled Tr. gated",
    "pooled_transformer_probe_ridge": "Pooled Tr. ridge",
    "ridge_var_lag12": "Ridge VAR",
    "../external/hf/amazon_chronos_t5_small_univariate": "Chronos small",
    "acst": "ACST",
    "acst_contrast": "ACST-contrast",
    "acst_diverse": "ACST-diverse",
    "effect_claim": "Effect claim",
    "random": "Random",
    "direct": "Direct",
    "base": "Base gated",
    "best": "Best target labels",
    "active_feature_diverse": "Feature-diverse",
}


def csv(name: str) -> pd.DataFrame:
    return pd.read_csv(ASSETS / name)


def style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8.0,
            "axes.titlesize": 9.0,
            "axes.labelsize": 8.2,
            "axes.linewidth": 0.75,
            "xtick.labelsize": 7.3,
            "ytick.labelsize": 7.3,
            "legend.fontsize": 7.2,
            "figure.dpi": 150,
            "savefig.dpi": 350,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.04,
        }
    )


def clean_axis(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(True, axis="y", color="#E7E7E7", linewidth=0.6)
    ax.set_axisbelow(True)


def panel_label(ax, letter: str, title: str) -> None:
    ax.set_title(f"{letter}. {title}", loc="left", fontweight="bold", pad=4, fontsize=8.6)


def line_by_budget(ax, df: pd.DataFrame, y_col: str, strategies: list[str], color_map: dict[str, str]) -> None:
    for strategy in strategies:
        sub = df[(df["strategy"] == strategy) & (df["budget"] > 0)].sort_values("budget")
        if sub.empty:
            continue
        ax.plot(
            sub["budget"],
            sub[y_col],
            marker="o",
            markersize=3.6,
            linewidth=1.65,
            color=color_map[strategy],
            label=LABELS.get(strategy, strategy),
        )
    ax.set_xscale("log", base=2)
    budgets = sorted(df["budget"].unique())
    ax.xaxis.set_major_locator(FixedLocator(budgets))
    ax.xaxis.set_major_formatter(FixedFormatter([str(int(b)) for b in budgets]))
    ax.set_ylim(-0.02, 1.05)
    ax.set_xlabel("Probe budget")
    ax.set_ylabel("False-claim rate")
    clean_axis(ax)


def make_figure1() -> None:
    by_trap = csv("table_pooled_transformer_4090_20260701_server_by_trap_model.csv")
    core = csv("table_pooled_transformer_4090_20260701_server_by_model.csv")
    chronos = csv("table_fig1_tsfm_chronos_small_h24_s5_4090_20260701_server_by_model.csv")
    epicf = csv("table_epicf_external_4090_20260701_replicate_summary.csv")

    style()
    fig = plt.figure(figsize=(7.25, 3.15))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.38, 1.0], wspace=0.28)

    ax = fig.add_subplot(gs[0, 0])
    model_specs = [
        ("ridge_var_lag12", PALETTE["ridge"], "s"),
        ("pooled_transformer_direct", PALETTE["direct"], "o"),
        ("pooled_transformer_probe_gated", PALETTE["gated"], "D"),
    ]
    for model, color, marker in model_specs:
        sub = by_trap[by_trap["model"] == model]
        ax.scatter(
            sub["forecast_error_mean"],
            sub["intervention_error_mean"],
            s=42,
            marker=marker,
            color=color,
            edgecolor="white",
            linewidth=0.55,
            alpha=0.92,
            label=LABELS[model],
        )
    ax.plot([0, 1.15], [0, 1.15], color="#BDBDBD", linestyle="--", linewidth=1.0)
    ax.text(0.47, 8.65, "low forecast error,\nhigh do error", color="#333333", fontsize=7.5)
    ax.annotate(
        "regime switch",
        xy=(0.953, 9.497),
        xytext=(0.55, 7.4),
        arrowprops={"arrowstyle": "->", "lw": 0.8, "color": "#555555"},
        fontsize=7.2,
        color="#333333",
    )
    ax.set_xlim(0, 1.2)
    ax.set_ylim(0, 10.2)
    ax.set_xlabel("Observational forecast RMSE")
    ax.set_ylabel("Interventional do-trajectory RMSE")
    panel_label(ax, "A", "Forecast is not intervention")
    clean_axis(ax)
    ax.legend(loc="upper left", frameon=False, ncol=1, handletextpad=0.3)

    ax2 = fig.add_subplot(gs[0, 1])
    rows = []
    for model in ["ridge_var_lag12", "pooled_transformer_direct", "pooled_transformer_probe_gated"]:
        row = core[core["model"] == model].iloc[0]
        rows.append((LABELS[model], row["false_intervention_claim_mean"], row["intervention_error_mean"], model))
    c_row = chronos[chronos["model"].str.contains("chronos", case=False, regex=False)].iloc[0]
    rows.append(("Chronos small", c_row["false_intervention_claim_mean"], c_row["intervention_error_mean"], "chronos"))
    e_row = epicf[(epicf["replicate"] == "mean2") & (epicf["model"] == "pooled_transformer_probe_ridge")].iloc[0]
    rows.append(("EpiCF ridge", e_row["false_claim"], e_row["intervention_error"], "epicf"))
    y = np.arange(len(rows))
    colors = [
        PALETTE["ridge"],
        PALETTE["direct"],
        PALETTE["gated"],
        PALETTE["chronos"],
        "#8A5BA8",
    ]
    false_rates = [r[1] for r in rows]
    do_errors = [r[2] for r in rows]
    ax2.barh(y, false_rates, color=colors, height=0.58)
    for yi, fr, de in zip(y, false_rates, do_errors):
        ax2.text(min(fr + 0.018, 0.83), yi, f"Do {de:.2f}", va="center", fontsize=7.0)
    ax2.set_yticks(y)
    ax2.set_yticklabels([r[0] for r in rows])
    ax2.invert_yaxis()
    ax2.set_xlim(0, 0.86)
    ax2.set_xlabel("False intervention claims")
    panel_label(ax2, "B", "Repair changes the readout")
    clean_axis(ax2)
    ax2.grid(True, axis="x", color="#E7E7E7", linewidth=0.6)
    ax2.grid(False, axis="y")

    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "figure1_forecast_intervention_gap.png")
    plt.close(fig)


def make_figure2() -> None:
    exposure = csv("table_active_exposure_curve.csv")
    repair = csv("table_active_probe_repair_curve.csv")

    style()
    fig, axes = plt.subplots(1, 2, figsize=(7.25, 2.85), sharey=False)
    exposure_strategies = ["random", "effect_claim", "acst", "acst_diverse"]
    repair_strategies = ["random", "acst_contrast", "acst_diverse", "acst"]
    color_map = {
        "random": PALETTE["random"],
        "effect_claim": PALETTE["effect"],
        "acst": PALETTE["acst"],
        "acst_contrast": PALETTE["contrast"],
        "acst_diverse": PALETTE["diverse"],
    }

    line_by_budget(axes[0], exposure, "false_intervention_claim_mean", exposure_strategies, color_map)
    panel_label(axes[0], "A", "Active probes expose false claims")
    axes[0].legend(frameon=False, loc="lower left", ncol=1)
    axes[0].annotate(
        "budget 5:\nACST = 1.00",
        xy=(5, 1.0),
        xytext=(8, 0.72),
        arrowprops={"arrowstyle": "->", "lw": 0.8, "color": "#555555"},
        fontsize=7.2,
    )

    line_by_budget(axes[1], repair, "false_intervention_claim_mean", repair_strategies, color_map)
    panel_label(axes[1], "B", "Probe labels calibrate repair")
    axes[1].axhline(0.435, color="#555555", linestyle=":", linewidth=1.2)
    axes[1].axhspan(0.0, 0.10, color="#2F7F73", alpha=0.09, zorder=0)
    axes[1].text(5.3, 0.075, "low false-claim band", color=PALETTE["gated"], fontsize=7.2)
    axes[1].legend(frameon=False, loc="upper right", ncol=1)
    axes[1].text(6.2, 0.455, "unrepaired false = 0.435", fontsize=7.0, color="#333333")

    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "figure2_active_exposure.png")
    plt.close(fig)


def make_figure3() -> None:
    loto = csv("table_pooled_transformer_loto_4090_20260701_server_summary.csv")
    amp = csv("table_amplitude_label_efficiency_4090_20260701_server_label_efficiency_summary.csv")
    dim = csv("table_dimension_augmented_4090_20260701_server_by_dim_model.csv")
    epicf = csv("table_epicf_probe_budget_selectors_4090_20260701_replicate_summary.csv")

    style()
    fig, axes = plt.subplots(2, 2, figsize=(7.25, 4.55))
    axes = axes.ravel()

    traps = ["common_driver", "proxy_variable", "delayed_effect", "regime_switch", "seasonal_confounding"]
    trap_labels = ["common", "proxy", "delayed", "regime", "seasonal"]
    x = np.arange(len(traps))
    direct = []
    gated = []
    for trap in traps:
        direct.append(
            loto[(loto["held_out_trap"] == trap) & (loto["model"] == "pooled_transformer_direct")][
                "false_intervention_claim_mean"
            ].iloc[0]
        )
        gated.append(
            loto[(loto["held_out_trap"] == trap) & (loto["model"] == "pooled_transformer_probe_gated")][
                "false_intervention_claim_mean"
            ].iloc[0]
        )
    w = 0.36
    axes[0].bar(x - w / 2, direct, width=w, color=PALETTE["direct"], label="Direct")
    axes[0].bar(x + w / 2, gated, width=w, color=PALETTE["gated"], label="Gated")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(trap_labels, rotation=20, ha="right")
    axes[0].set_ylim(0, 1.05)
    axes[0].set_ylabel("False-claim rate")
    panel_label(axes[0], "A", "Mechanism holdout")
    clean_axis(axes[0])
    axes[0].legend(frameon=False, loc="upper left", ncol=2)
    axes[0].text(3.18, 0.86, "fails on\nregime", fontsize=7.1, color="#333333")

    amp["test_intervention_scale"] = amp["test_intervention_scale"].astype(float)
    amp = amp.sort_values("test_intervention_scale")
    axes[1].plot(
        amp["test_intervention_scale"],
        amp["direct_false_claim"],
        marker="o",
        color=PALETTE["direct"],
        linewidth=1.7,
        label="Direct",
    )
    axes[1].plot(
        amp["test_intervention_scale"],
        amp["base_false_claim"],
        marker="D",
        color=PALETTE["gated"],
        linewidth=1.7,
        label="Base gated",
    )
    axes[1].plot(
        amp["test_intervention_scale"],
        amp["best_false_claim"],
        marker="s",
        color=PALETTE["contrast"],
        linewidth=1.7,
        label="Target labels",
    )
    for _, row in amp.iterrows():
        if row["test_intervention_scale"] > 0.5:
            axes[1].text(
                row["test_intervention_scale"] + 0.02,
                row["best_false_claim"] + 0.025,
                f"B={int(row['best_budget'])}",
                fontsize=6.8,
                color=PALETTE["contrast"],
            )
    axes[1].set_xticks([0.5, 1.5, 2.0])
    axes[1].set_ylim(0, 0.82)
    axes[1].set_xlabel("Intervention amplitude scale")
    axes[1].set_ylabel("False-claim rate")
    panel_label(axes[1], "B", "Amplitude shift")
    clean_axis(axes[1])
    leg = axes[1].legend(frameon=True, loc="upper left")
    leg.get_frame().set_facecolor("white")
    leg.get_frame().set_alpha(0.82)
    leg.get_frame().set_edgecolor("white")

    dims = [8, 12]
    xd = np.arange(len(dims))
    direct_d = []
    gated_d = []
    for d in dims:
        direct_d.append(
            dim[(dim["target_dim"] == d) & (dim["model"] == "pooled_transformer_direct")][
                "false_intervention_claim_mean"
            ].iloc[0]
        )
        gated_d.append(
            dim[(dim["target_dim"] == d) & (dim["model"] == "pooled_transformer_probe_gated")][
                "false_intervention_claim_mean"
            ].iloc[0]
        )
    axes[2].bar(xd - w / 2, direct_d, width=w, color=PALETTE["direct"], label="Direct")
    axes[2].bar(xd + w / 2, gated_d, width=w, color=PALETTE["gated"], label="Gated")
    axes[2].set_xticks(xd)
    axes[2].set_xticklabels(["8 vars", "12 vars"])
    axes[2].set_ylim(0, 0.82)
    axes[2].set_ylabel("False-claim rate")
    panel_label(axes[2], "C", "Dimensional scaling")
    clean_axis(axes[2])
    axes[2].legend(frameon=False, loc="upper right")

    ep = epicf[
        (epicf["model"] == "pooled_transformer_probe_gated")
        & (epicf["strategy"].isin(["random", "active_feature_diverse"]))
        & (epicf["budget_counties"] > 0)
    ].copy()
    line_specs = {
        ("seed0", "active_feature_diverse"): (PALETTE["diverse"], "-", "Feature-diverse seed0"),
        ("seed1", "active_feature_diverse"): (PALETTE["diverse"], "--", "Feature-diverse seed1"),
        ("seed0", "random"): (PALETTE["random"], "-", "Random seed0"),
        ("seed1", "random"): (PALETTE["random"], "--", "Random seed1"),
    }
    for (rep, strat), (color, linestyle, label) in line_specs.items():
        sub = ep[(ep["replicate"] == rep) & (ep["strategy"] == strat)].sort_values("budget_counties")
        if sub.empty:
            continue
        axes[3].plot(
            sub["budget_counties"],
            sub["false_claim"],
            marker="o",
            markersize=3.2,
            linewidth=1.45,
            linestyle=linestyle,
            color=color,
            label=label,
        )
    axes[3].set_xticks([3, 5, 10, 20, 30])
    axes[3].set_ylim(0, 0.52)
    axes[3].set_xlabel("Probe counties")
    axes[3].set_ylabel("False-claim rate")
    panel_label(axes[3], "D", "EpiCF selector instability")
    clean_axis(axes[3])
    axes[3].legend(frameon=False, loc="upper right", ncol=1, fontsize=6.5)

    fig.tight_layout(h_pad=1.0, w_pad=1.2)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "figure3_boundary_dashboard.png")
    plt.close(fig)


def main() -> None:
    make_figure1()
    make_figure2()
    make_figure3()
    print(f"Wrote polished paper figures to {OUT}")


if __name__ == "__main__":
    main()
