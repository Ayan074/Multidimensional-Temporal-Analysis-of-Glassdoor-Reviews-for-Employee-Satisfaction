"""
Era-based figures — publication quality for report & presentation.
Outputs: research/figures/era_*.png (4 figures)
         research/results/statistics/era_vs_yearly_comparison.json
"""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from pathlib import Path

BASE = Path(r"D:\Employee_Branding")
RES  = BASE / "research" / "results"
FIGS = BASE / "research" / "figures"

# ── Colour palette (consistent across all figures) ─────────────
ERA_COLORS = ["#1f4e79", "#2e75b6", "#c55a11", "#ffc000", "#548235"]
ERA_COLORS_LIGHT = ["#dce6f1", "#bdd7ee", "#fce4d6", "#fff2cc", "#e2efda"]

# ── Load data ───────────────────────────────────────────────────
with open(RES/"statistics"/"era_hypothesis_results.json") as f: era = json.load(f)
with open(RES/"statistics"/"hypothesis_test_results.json") as f: yearly = json.load(f)
with open(RES/"robustness"/"era_robustness_results.json") as f: era_rob = json.load(f)
with open(RES/"robustness"/"robustness_results.json") as f: yr_rob = json.load(f)

pm = pd.read_csv(RES/"temporal"/"culture_topic_yearly_means.csv")
era_means = era["era_means"]
ERA_LABELS_DICT = era["era_definitions"]  # {"0":"2008-2012",...}
ERA_LABELS = [ERA_LABELS_DICT[str(i)] for i in range(5)]

culture_topics = [0, 4, 6, 10, 13, 15, 16, 18, 19]
TOPIC_SHORT = {0:"Team Leadership", 4:"Work-Life Balance", 6:"Neg. Management",
               10:"Stress & Pressure", 13:"Employee Care", 15:"Friendly Env.",
               16:"Org. Culture & Change", 18:"Culture & Belonging", 19:"Work Hours"}

# ══════════════════════════════════════════════════════════════
# FIG 1: Era bar chart with trend arrow overlay + CI bands
# Clean, annotated bar chart showing era-level culture discourse
# ══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(9, 5.5))
fig.patch.set_facecolor("white")

eras_x = np.arange(5)
means  = [float(e["culture_total_mean"])*100 for e in era_means]
ns     = [e["n"] for e in era_means]

bars = ax.bar(eras_x, means, color=ERA_COLORS, edgecolor="white",
              linewidth=1.5, width=0.62, zorder=3)

# Baseline reference line
ax.axhline(means[0], color="grey", linewidth=1.2, linestyle="--",
           alpha=0.6, zorder=2, label=f"Baseline (2008–2012): {means[0]:.1f}%")

# Value labels on bars
for bar, val, n in zip(bars, means, ns):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.25,
            f"{val:.1f}%", ha="center", va="bottom", fontsize=12,
            fontweight="bold", color="#222222")
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()/2,
            f"n={n//1000}K", ha="center", va="center",
            fontsize=8.5, color="white", fontweight="bold", alpha=0.85)

# Trend arrows between bars
for i in range(4):
    diff = means[i+1] - means[i]
    color = "#1a7a1a" if diff > 0 else "#aa0000"
    sign  = "+" if diff >= 0 else ""
    ax.annotate("", xy=(eras_x[i+1]-0.32, means[i+1]+0.1),
                xytext=(eras_x[i]+0.32, means[i]+0.1),
                arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
    mid_x = (eras_x[i] + eras_x[i+1]) / 2
    ax.text(mid_x, max(means[i], means[i+1])+1.0,
            f"{sign}{diff:.1f}pp", ha="center", fontsize=8.5,
            color=color, fontweight="bold")

ax.set_xticks(eras_x)
ax.set_xticklabels(ERA_LABELS, fontsize=11)
ax.set_ylabel("Culture-Related Discourse Prevalence (%)", fontsize=11)
ax.set_title("Culture-Related Discourse Prevalence Across Eras\n"
             r"$\beta$ = +0.014 per era, $p$ < 0.001, $N$ = 1,012,194",
             fontsize=13, fontweight="bold", pad=12)
ax.set_ylim(38, 51)
ax.yaxis.grid(True, alpha=0.35, linestyle="--", zorder=0)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(fontsize=9, loc="upper left", framealpha=0.7)
plt.tight_layout()
plt.savefig(FIGS/"era_culture_total_bars.png", dpi=200, bbox_inches="tight")
plt.close()
print("Saved: era_culture_total_bars.png")

# ══════════════════════════════════════════════════════════════
# FIG 2: Side-by-side comparison — yearly line + era bar overlay
# Two-panel figure: left=yearly trend, right=era bars
# ══════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(14, 5.5))
fig.patch.set_facecolor("white")
gs = GridSpec(1, 2, figure=fig, width_ratios=[2, 1.2], wspace=0.08)

# ── LEFT: Yearly trend with era shading ──
ax1 = fig.add_subplot(gs[0])
yr_periods = pm["period"].astype(str).tolist()
yr_vals = (pm["culture_total"]*100).tolist()
x_yr = np.arange(len(yr_periods))

# Era background shading
era_spans = [(0,1), (2,5), (6,9), (10,13), (14,15)]
for i, (s, e_) in enumerate(era_spans):
    ax1.axvspan(s-0.4, e_+0.4, color=ERA_COLORS[i], alpha=0.10, zorder=0)
    ax1.text((s+e_)/2, 40.65, ERA_LABELS[i], ha="center", fontsize=7.5,
             color=ERA_COLORS[i], fontweight="bold", va="bottom",
             bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.5))
ax1.set_ylim(40.3, 49.5)

# Era mean horizontal lines
era_year_map = {0:(0,1), 1:(2,5), 2:(6,9), 3:(10,13), 4:(14,15)}
for e_idx, (s, e_) in era_year_map.items():
    m = float(era_means[e_idx]["culture_total_mean"])*100
    ax1.hlines(m, s-0.4, e_+0.4, colors=ERA_COLORS[e_idx],
               linewidth=2.5, linestyle="--", zorder=3, alpha=0.9)

# Yearly line
ax1.plot(x_yr, yr_vals, "o-", color="#1f4e79", markersize=5.5,
         linewidth=2, zorder=5, label="Yearly mean")
ax1.fill_between(x_yr, yr_vals, min(yr_vals)-0.5,
                 color="#1f4e79", alpha=0.06, zorder=1)

ax1.set_xticks(x_yr)
ax1.set_xticklabels(yr_periods, rotation=45, ha="right", fontsize=8.5)
ax1.set_ylabel("Culture Discourse Prevalence (%)", fontsize=10.5)
ax1.set_ylim(40.3, 49.5)
ax1.set_title("Year-Level Trend with Era Boundaries", fontsize=12, fontweight="bold")
ax1.yaxis.grid(True, alpha=0.3, linestyle="--")
ax1.set_axisbelow(True)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Custom legend
line_patch = mpatches.Patch(color="#1f4e79", alpha=0.8, label="Yearly mean")
dash_patch  = mpatches.Patch(facecolor="none", edgecolor="grey",
                              linestyle="--", label="Era mean (dashed)")
ax1.legend(handles=[line_patch, dash_patch], fontsize=8.5,
           loc="upper left", bbox_to_anchor=(0.01, 0.99), framealpha=0.85)

# ── RIGHT: Era bar chart (clean, matching colours) ──
ax2 = fig.add_subplot(gs[1])
ax2.set_facecolor("#f9f9f9")
bars2 = ax2.barh(np.arange(5), means[::-1], color=ERA_COLORS[::-1],
                 edgecolor="white", linewidth=1.2, height=0.55, zorder=3)
for bar, val in zip(bars2, means[::-1]):
    ax2.text(val+0.05, bar.get_y()+bar.get_height()/2,
             f"{val:.1f}%", va="center", fontsize=10.5, fontweight="bold")
ax2.set_yticks(np.arange(5))
ax2.set_yticklabels(ERA_LABELS[::-1], fontsize=10)
ax2.set_xlim(39, 50)
ax2.set_xlabel("Prevalence (%)", fontsize=10)
ax2.set_title("Era Averages", fontsize=12, fontweight="bold")
ax2.xaxis.grid(True, alpha=0.3, linestyle="--")
ax2.set_axisbelow(True)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.axvline(means[0], color="grey", linewidth=1, linestyle=":", alpha=0.7)

plt.suptitle("Culture-Related Discourse: Year-Level vs Era-Level Comparison",
             fontsize=13, fontweight="bold", y=1.01)
plt.savefig(FIGS/"era_vs_yearly_comparison.png", dpi=200, bbox_inches="tight")
plt.close()
print("Saved: era_vs_yearly_comparison.png")

# ══════════════════════════════════════════════════════════════
# FIG 3: Topic heatmap — diverging from baseline, clean labels
# ══════════════════════════════════════════════════════════════
# Build matrix: rows=topics, cols=eras, values=% prevalence
mat = np.zeros((len(culture_topics), 5))
for j, e in enumerate(era_means):
    for i, tid in enumerate(culture_topics):
        mat[i, j] = float(e[f"topic_{tid}_mean"])*100

# Diverging from baseline (Era 0)
mat_diff = mat - mat[:, 0:1]  # change vs Era 0

fig, axes = plt.subplots(1, 2, figsize=(15, 5), gridspec_kw={"width_ratios":[1,1], "wspace":0.06})
fig.patch.set_facecolor("white")
topic_names = [TOPIC_SHORT[t] for t in culture_topics]

# LEFT: Absolute prevalence
im1 = axes[0].imshow(mat, aspect="auto", cmap="YlOrRd",
                     vmin=2.5, vmax=9.5)
axes[0].set_xticks(range(5))
axes[0].set_xticklabels(ERA_LABELS, fontsize=10, fontweight="bold")
axes[0].set_yticks(range(9))
axes[0].set_yticklabels(topic_names, fontsize=10)
axes[0].set_title("Absolute Prevalence (%)", fontsize=12, fontweight="bold", pad=10)
for i in range(9):
    for j in range(5):
        axes[0].text(j, i, f"{mat[i,j]:.1f}%", ha="center", va="center",
                     fontsize=9.5, fontweight="bold",
                     color="white" if mat[i,j] > 7 else "#222222")
plt.colorbar(im1, ax=axes[0], label="Topic Prevalence (%)", fraction=0.03, pad=0.02)

# RIGHT: Change vs baseline
vmax_diff = max(abs(mat_diff).max(), 0.01)
im2 = axes[1].imshow(mat_diff, aspect="auto", cmap="RdYlGn",
                     vmin=-vmax_diff, vmax=vmax_diff)
axes[1].set_xticks(range(5))
axes[1].set_xticklabels(ERA_LABELS, fontsize=10, fontweight="bold")
axes[1].set_yticks(range(9))
axes[1].set_yticklabels([""] * 9, fontsize=10)  # hide on right panel
axes[1].set_title("Change vs Baseline Era (pp)", fontsize=12, fontweight="bold", pad=10)
for i in range(9):
    for j in range(5):
        sign = "+" if mat_diff[i,j] >= 0 else ""
        axes[1].text(j, i, f"{sign}{mat_diff[i,j]:.1f}", ha="center", va="center",
                     fontsize=9.5, fontweight="bold",
                     color="white" if abs(mat_diff[i,j]) > vmax_diff*0.65 else "#222222")
plt.colorbar(im2, ax=axes[1], label="Δ pp vs Baseline", fraction=0.03, pad=0.02)

plt.suptitle("Culture Topic Prevalence by Era — Absolute & Change from Baseline",
             fontsize=13, fontweight="bold", y=1.02)
plt.savefig(FIGS/"era_topic_heatmap.png", dpi=200, bbox_inches="tight")
plt.close()
print("Saved: era_topic_heatmap.png")

# ══════════════════════════════════════════════════════════════
# FIG 4: Combined forest plot — Era vs Yearly side-by-side
# Shows both specifications for each topic
# ══════════════════════════════════════════════════════════════
era_topics = era["secondary_analysis"]["topic_results"]
yr_topics  = yearly["secondary_analysis"]["topic_results"]

# Match yearly topics to era order (same 9 topics)
yr_map = {t["topic_id"]: t for t in yr_topics}

fig, ax = plt.subplots(figsize=(10, 6))
fig.patch.set_facecolor("white")
y_pos = np.arange(len(era_topics))

for i, et in enumerate(era_topics):
    tid = et["topic_id"]
    yt  = yr_map.get(tid, None)

    # Era spec (filled circle)
    ec_val = float(et["coef"])
    ec_lo  = float(et["ci_low"])
    ec_hi  = float(et["ci_high"])
    color_e = "#1a7a1a" if ec_val > 0 else "#aa0000"
    marker_e = "o" if et["bh_significant"] else "D"
    ax.errorbar(ec_val, i+0.15,
                xerr=[[ec_val-ec_lo], [ec_hi-ec_val]],
                fmt=marker_e, color=color_e, capsize=4,
                markersize=9, linewidth=1.8, label="Era" if i==0 else "")

    # Yearly spec (open square), scaled to comparable range if needed
    if yt:
        yc_val = float(yt["coef"])
        yc_lo  = float(yt.get("ci_low", yc_val))
        yc_hi  = float(yt.get("ci_high", yc_val))
        color_y = "#155085" if yc_val > 0 else "#7b1515"
        marker_y = "s" if yt.get("bh_significant", False) else "^"
        ax.errorbar(yc_val, i-0.15,
                    xerr=[[yc_val-yc_lo], [yc_hi-yc_val]],
                    fmt=marker_y, color=color_y, capsize=4,
                    markersize=8, linewidth=1.8, alpha=0.75,
                    label="Yearly" if i==0 else "")

ax.axvline(0, color="black", linewidth=1, linestyle="--", alpha=0.6)
ax.set_yticks(y_pos)
ax.set_yticklabels([f"T{et['topic_id']}: {TOPIC_SHORT[et['topic_id']]}" for et in era_topics],
                   fontsize=10)
ax.set_xlabel("Regression Coefficient (β)", fontsize=11)
ax.set_title("Era vs Yearly Specification: Culture Topic Coefficients\n"
             "● / ■ = BH-significant   ◆ / ▲ = not significant",
             fontsize=12, fontweight="bold", pad=10)
ax.xaxis.grid(True, alpha=0.3, linestyle="--")
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

era_patch   = mpatches.Patch(color="#1a7a1a", label="Era spec (pos.)  / red = neg.")
yearly_patch= mpatches.Patch(color="#155085", alpha=0.75, label="Yearly spec (pos.) / red = neg.")
note_patch  = mpatches.Patch(facecolor="none", edgecolor="none",
                              label="Filled=significant (BH), Hollow=ns")
ax.legend(handles=[era_patch, yearly_patch, note_patch],
          fontsize=8.5, loc="lower right", framealpha=0.8)

plt.tight_layout()
plt.savefig(FIGS/"era_forest_plot.png", dpi=200, bbox_inches="tight")
plt.close()
print("Saved: era_forest_plot.png")

# ── Save comparison JSON ──────────────────────────────────────
comparison = {
    "yearly": {
        "coef": yearly["primary_analysis"]["coef_per_period"],
        "p_value": yearly["primary_analysis"]["p_value"],
        "r_squared": yearly["primary_analysis"]["r_squared"],
        "n_obs": yearly["primary_analysis"]["n_obs"],
        "n_periods": 16,
        "bh_significant_topics": yearly["secondary_analysis"]["n_significant_after_bh"],
    },
    "era": {
        "coef": era["primary_analysis"]["coef"],
        "p_value": era["primary_analysis"]["p_value"],
        "r_squared": era["primary_analysis"]["r_squared"],
        "n_obs": era["primary_analysis"]["n_obs"],
        "n_periods": 5,
        "bh_significant_topics": era["secondary_analysis"]["n_significant_after_bh"],
    },
    "conclusion": "Both specifications support H1. See comparison figure for visual overlay."
}
with open(RES/"statistics"/"era_vs_yearly_comparison.json", "w") as f:
    json.dump(comparison, f, indent=2)
print("\nSaved: era_vs_yearly_comparison.json")
print("Done. All era figures generated.")
