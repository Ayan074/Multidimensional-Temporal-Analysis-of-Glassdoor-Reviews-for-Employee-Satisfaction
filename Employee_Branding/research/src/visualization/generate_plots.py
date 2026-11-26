"""
H9 - Visualizations
============================================================
Generates publication-quality figures for the thesis.

Run from project root:
    venv\\Scripts\\python.exe research\\src\\visualization\\generate_plots.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns


def main():
    BASE = Path(r"D:\Employee_Branding\research")
    LDA_DIR = BASE / "results" / "lda"
    STATS_DIR = BASE / "results" / "statistics"
    TEMPORAL_DIR = BASE / "results" / "temporal"
    FIG_DIR = BASE / "figures"
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    sns.set_theme(style="whitegrid", font_scale=1.1)
    COLORS = sns.color_palette("tab10", 10)

    # -- Load data --
    print("Loading data...")

    with open(LDA_DIR / "topic_classification.json") as f:
        classification = json.load(f)
    culture_topics = dict(sorted(
        classification["culture_topics"].items(),
        key=lambda x: int(x[0])
    ))

    yearly_means = pd.read_csv(TEMPORAL_DIR / "culture_topic_yearly_means.csv", index_col=0)

    with open(STATS_DIR / "hypothesis_test_results.json") as f:
        hyp_results = json.load(f)

    with open(STATS_DIR / "rating_trend_results.json") as f:
        rating_results = json.load(f)

    # Load doc-topic proportions for boxplots
    df = pd.read_parquet(LDA_DIR / "doc_topic_proportions.parquet")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df = df[(df["year"] >= 2008) & (df["year"] <= 2026)]

    def assign_period(y):
        return "2008-2011" if y <= 2011 else str(y)
    df["period"] = df["year"].apply(assign_period)

    period_order = ["2008-2011"] + [str(y) for y in range(2012, 2027)]

    # ============================================================
    # FIGURE 1: Coherence vs K
    # ============================================================
    print("  Figure 1: Coherence vs K...")

    with open(LDA_DIR / "coherence_scores.json") as f:
        coh_data = json.load(f)

    coh_df = pd.DataFrame(coh_data["results"])
    coh_avg = coh_df.groupby("k")["coherence_cv"].agg(["mean", "std"]).reset_index()

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.errorbar(coh_avg["k"], coh_avg["mean"], yerr=coh_avg["std"],
                marker="o", capsize=4, linewidth=2, markersize=8, color=COLORS[0])
    ax.set_xlabel("Number of Topics (K)")
    ax.set_ylabel("Coherence Score (c_v)")
    ax.set_title("LDA Topic Coherence vs Number of Topics")
    ax.set_xticks(coh_avg["k"])
    best_k = coh_data["best_k"]
    best_cv = coh_avg[coh_avg["k"] == best_k]["mean"].values[0]
    ax.annotate(f"Best: K={best_k}\nc_v={best_cv:.4f}",
                xy=(best_k, best_cv), xytext=(best_k - 3, best_cv + 0.01),
                arrowprops=dict(arrowstyle="->", color="red"),
                fontsize=10, color="red", fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig1_coherence_vs_k.png", dpi=300)
    plt.close()

    # ============================================================
    # FIGURE 2: Aggregate culture_total over time
    # ============================================================
    print("  Figure 2: Culture total over time...")

    fig, ax = plt.subplots(figsize=(10, 5))
    culture_vals = yearly_means["culture_total"].reindex(period_order).dropna()
    ax.plot(range(len(culture_vals)), culture_vals.values,
            marker="o", linewidth=2, markersize=7, color=COLORS[0])
    ax.set_xticks(range(len(culture_vals)))
    ax.set_xticklabels(culture_vals.index, rotation=45, ha="right")
    ax.set_xlabel("Time Period")
    ax.set_ylabel("Mean Culture Topic Proportion")
    ax.set_title("Aggregate Culture Discourse Prevalence Over Time")

    # Add trend info
    primary = hyp_results["primary_analysis"]
    ax.text(0.02, 0.95,
            f"Trend: +{primary['estimated_change_15_steps']:.4f}\n"
            f"p = {primary['p_value']:.2e} ***",
            transform=ax.transAxes, fontsize=10, verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.8))

    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig2_culture_total_trend.png", dpi=300)
    plt.close()

    # ============================================================
    # FIGURE 3: Individual culture topics over time (multi-line)
    # ============================================================
    print("  Figure 3: Individual culture topics...")

    fig, ax = plt.subplots(figsize=(12, 6))
    for i, (tid, label) in enumerate(culture_topics.items()):
        col = f"topic_{tid}"
        if col in yearly_means.columns:
            vals = yearly_means[col].reindex(period_order).dropna()
            ax.plot(range(len(vals)), vals.values,
                    marker="o", linewidth=1.5, markersize=4,
                    label=f"T{tid}: {label}", color=COLORS[i % 10])

    ax.set_xticks(range(len(period_order)))
    ax.set_xticklabels(period_order, rotation=45, ha="right", fontsize=8)
    ax.set_xlabel("Time Period")
    ax.set_ylabel("Mean Topic Proportion")
    ax.set_title("Individual Culture Topic Prevalence Over Time")
    ax.legend(loc="upper left", fontsize=7, ncol=2)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig3_culture_topics_lines.png", dpi=300)
    plt.close()

    # ============================================================
    # FIGURE 4: Topic coefficient forest plot
    # ============================================================
    print("  Figure 4: Forest plot...")

    topic_res = hyp_results["secondary_analysis"]["topic_results"]
    topic_res = sorted(topic_res, key=lambda x: x["total_change"])

    fig, ax = plt.subplots(figsize=(10, 6))
    labels = [f"T{r['topic_id']}: {r['label']}" for r in topic_res]
    changes = [r["total_change"] for r in topic_res]
    ci_low = [r["total_change"] - (r["coef"] - r["ci_low"]) * 15 for r in topic_res]
    ci_high = [r["total_change"] + (r["ci_high"] - r["coef"]) * 15 for r in topic_res]
    errors = [[c - lo for c, lo in zip(changes, ci_low)],
              [hi - c for c, hi in zip(changes, ci_high)]]

    colors = ["#2ecc71" if c > 0 else "#e74c3c" for c in changes]
    sigs = [r["bh_significant"] for r in topic_res]
    edge_colors = ["black" if s else "gray" for s in sigs]

    y_pos = range(len(labels))
    ax.barh(y_pos, changes, xerr=errors, color=colors,
            edgecolor=edge_colors, linewidth=1.5, capsize=3, height=0.6)
    ax.axvline(x=0, color="black", linewidth=0.8, linestyle="--")
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlabel("Total Change in Topic Proportion (2008-2026)")
    ax.set_title("Culture Topic Changes — Forest Plot")

    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#2ecc71", edgecolor="black", label="Increasing (BH sig.)"),
        Patch(facecolor="#e74c3c", edgecolor="black", label="Decreasing (BH sig.)"),
        Patch(facecolor="gray", edgecolor="gray", label="Not significant")
    ]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=9)

    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig4_forest_plot.png", dpi=300)
    plt.close()

    # ============================================================
    # FIGURE 5: Rating trends
    # ============================================================
    print("  Figure 5: Rating trends...")

    # Load master for rating yearly means
    master = pd.read_parquet(BASE / "data" / "intermediate" / "master_dataset.parquet")
    master["year"] = pd.to_numeric(master["year"], errors="coerce")
    master = master.dropna(subset=["year"])
    master["year"] = master["year"].astype(int)
    master = master[(master["year"] >= 2008) & (master["year"] <= 2026)]

    rating_cols = {
        "overall_rating": "Overall",
        "culture_values": "Culture & Values",
        "career_opportunities": "Career Opp.",
        "compensation_benefits": "Compensation",
        "senior_management": "Management",
        "work_life_balance": "Work-Life Bal."
    }

    fig, ax = plt.subplots(figsize=(10, 6))
    for i, (col, label) in enumerate(rating_cols.items()):
        yearly = master.groupby("year")[col].mean().dropna()
        ax.plot(yearly.index, yearly.values,
                marker="o", linewidth=1.5, markersize=4,
                label=label, color=COLORS[i])

    ax.set_xlabel("Year")
    ax.set_ylabel("Mean Rating (1-5 stars)")
    ax.set_title("Glassdoor Rating Trends Over Time")
    ax.legend(loc="lower right", fontsize=9)
    ax.set_ylim(2.5, 4.5)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig5_rating_trends.png", dpi=300)
    plt.close()

    # ============================================================
    # FIGURE 6: Robustness comparison
    # ============================================================
    print("  Figure 6: Robustness comparison...")

    with open(BASE / "results" / "robustness" / "robustness_results.json") as f:
        rob = json.load(f)

    rob_labels = {
        "baseline": "Full Sample",
        "exclude_2008_2011": "Excl. 2008-2011",
        "exclude_2026": "Excl. 2026",
        "exclude_both": "Excl. Both",
        "balanced_sampling": "Balanced"
    }

    fig, ax = plt.subplots(figsize=(8, 5))
    names = list(rob_labels.values())
    totals = [rob[k]["total_change"] for k in rob_labels.keys()]
    p_vals = [rob[k]["p_value"] for k in rob_labels.keys()]

    bars = ax.bar(names, totals, color=[COLORS[0]] * len(names),
                  edgecolor="black", linewidth=0.8)

    for bar, p in zip(bars, p_vals):
        sig = "***" if p < 0.001 else "**" if p < 0.01 else "*" if p < 0.05 else "ns"
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.001,
                sig, ha="center", va="bottom", fontweight="bold", fontsize=11)

    ax.set_ylabel("Total Change in Culture Proportion")
    ax.set_title("Robustness of Culture Trend Across Specifications")
    ax.axhline(y=0, color="black", linewidth=0.5)
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig6_robustness.png", dpi=300)
    plt.close()

    # ============================================================
    # FIGURE 7: Heatmap of culture topics by period
    # ============================================================
    print("  Figure 7: Heatmap...")

    heat_data = yearly_means[[f"topic_{t}" for t in culture_topics.keys()]].copy()
    heat_data.columns = [f"T{t}: {l[:20]}" for t, l in culture_topics.items()]
    heat_data = heat_data.reindex(period_order).dropna(how="all")

    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(heat_data.T, annot=True, fmt=".3f", cmap="YlOrRd",
                linewidths=0.5, ax=ax, cbar_kws={"label": "Mean Proportion"})
    ax.set_xlabel("Time Period")
    ax.set_ylabel("Culture Topic")
    ax.set_title("Culture Topic Prevalence Heatmap")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig7_heatmap.png", dpi=300)
    plt.close()

    # -- Done --
    print(f"\n{'='*70}")
    print("H9 COMPLETE — ALL FIGURES SAVED")
    print(f"{'='*70}")

    figs = sorted(FIG_DIR.glob("*.png"))
    for f in figs:
        size_kb = f.stat().st_size / 1024
        print(f"  {f.name:<40} ({size_kb:.0f} KB)")

    print(f"\n  Output: {FIG_DIR}")


if __name__ == "__main__":
    main()
