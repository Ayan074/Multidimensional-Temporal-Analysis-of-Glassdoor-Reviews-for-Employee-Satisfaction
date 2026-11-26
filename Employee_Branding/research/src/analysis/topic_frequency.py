"""
Topic Frequency Distribution
-----------------------------
Computes how many reviews are associated with each of the 20 LDA topics using:
  1. Dominant topic (hard assignment - argmax)
  2. Weighted count (sum of proportions across all reviews)

Outputs:
  results/statistics/topic_frequency.csv
  figures/fig8_topic_frequency.png
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE        = Path(r"D:\Employee_Branding\research")
PROPS_FILE  = BASE / "results" / "lda" / "doc_topic_proportions.parquet"
CLASS_FILE  = BASE / "results" / "lda" / "topic_classification.json"
OUT_CSV     = BASE / "results" / "statistics" / "topic_frequency.csv"
OUT_FIG     = BASE / "figures" / "fig8_topic_frequency.png"

print("=" * 70)
print("TOPIC FREQUENCY DISTRIBUTION")
print("=" * 70)

# ── Load data ─────────────────────────────────────────────────────────────────
print("\nLoading data...")
df = pd.read_parquet(PROPS_FILE)
print(f"  Reviews: {len(df):,}  |  Companies: {df['company_name'].nunique()}")

with open(CLASS_FILE) as f:
    classification = json.load(f)

culture_topics   = [f"topic_{t}" for t in classification["culture_topics"]]
non_culture_cols = [f"topic_{t}" for t in classification["non_culture_topics"]]
all_topic_cols   = [f"topic_{i}" for i in range(20)]

# Topic labels (short)
LABELS = {
    "topic_0":  "T0: Team Leadership & Comms",
    "topic_1":  "T1: (Non-culture)",
    "topic_2":  "T2: (Non-culture)",
    "topic_3":  "T3: (Non-culture)",
    "topic_4":  "T4: Work-Life Balance",
    "topic_5":  "T5: (Non-culture)",
    "topic_6":  "T6: Negative Management",
    "topic_7":  "T7: (Non-culture)",
    "topic_8":  "T8: (Non-culture)",
    "topic_9":  "T9: (Non-culture)",
    "topic_10": "T10: High Pressure & Stress",
    "topic_11": "T11: (Non-culture)",
    "topic_12": "T12: (Non-culture)",
    "topic_13": "T13: Employee Care & Respect",
    "topic_14": "T14: (Non-culture)",
    "topic_15": "T15: Friendly Work Env.",
    "topic_16": "T16: Org. Culture & Change",
    "topic_17": "T17: (Non-culture)",
    "topic_18": "T18: Culture & Belonging",
    "topic_19": "T19: Work Hours & Flexibility",
}

# ── 1. Dominant topic (argmax) ────────────────────────────────────────────────
print("\nComputing dominant topic (argmax)...")
dominant = df[all_topic_cols].idxmax(axis=1)
dom_counts = dominant.value_counts().sort_index()

# ── 2. Weighted count (sum of proportions) ────────────────────────────────────
print("Computing weighted counts (sum of proportions)...")
weighted = df[all_topic_cols].sum()

# ── 3. Build summary table ────────────────────────────────────────────────────
n_reviews = len(df)

results = []
for col in all_topic_cols:
    is_culture = col in culture_topics
    dom_n   = int(dom_counts.get(col, 0))
    wtd_n   = float(weighted[col])
    results.append({
        "topic_col":        col,
        "label":            LABELS.get(col, col),
        "is_culture":       is_culture,
        "dominant_count":   dom_n,
        "dominant_pct":     100 * dom_n / n_reviews,
        "weighted_count":   round(wtd_n),
        "weighted_pct":     100 * wtd_n / n_reviews,
        "mean_proportion":  df[col].mean(),
    })

result_df = pd.DataFrame(results).sort_values("weighted_count", ascending=False)

# ── 4. Print table ────────────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("RESULTS (sorted by weighted count)")
print("=" * 70)
print(f"\n{'Topic':<32} {'Cult':5} {'Dom N':>10} {'Dom%':>7} {'Wtd N':>12} {'Wtd%':>7} {'Mean Prop':>10}")
print("-" * 90)
for _, r in result_df.iterrows():
    cult = "YES" if r["is_culture"] else "---"
    print(f"{r['label']:<32} {cult:5} {r['dominant_count']:>10,} {r['dominant_pct']:>6.1f}% "
          f"{r['weighted_count']:>12,} {r['weighted_pct']:>6.1f}% {r['mean_proportion']:>10.4f}")

# Culture topics subtotal
cult_df = result_df[result_df["is_culture"]]
print("-" * 90)
print(f"{'CULTURE TOPICS TOTAL':<32} {'':5} {cult_df['dominant_count'].sum():>10,} "
      f"{cult_df['dominant_pct'].sum():>6.1f}% "
      f"{cult_df['weighted_count'].sum():>12,} "
      f"{cult_df['weighted_pct'].sum():>6.1f}% "
      f"{cult_df['mean_proportion'].sum():>10.4f}")

# ── 5. Save CSV ───────────────────────────────────────────────────────────────
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
result_df.to_csv(OUT_CSV, index=False)
print(f"\nSaved: {OUT_CSV}")

# ── 6. Plot ───────────────────────────────────────────────────────────────────
print("Generating figure...")

# Sort by weighted count descending for the chart
plot_df = result_df.sort_values("weighted_count", ascending=True)  # horizontal bar: bottom=smallest

colors = ["#2196F3" if c else "#B0BEC5" for c in plot_df["is_culture"]]

fig, axes = plt.subplots(1, 2, figsize=(16, 8))
fig.suptitle("LDA Topic Frequency Distribution\n(1,028,110 Reviews · 20 Topics · 87 Companies)",
             fontsize=14, fontweight="bold", y=1.01)

# -- Panel A: Dominant topic --
ax1 = axes[0]
bars1 = ax1.barh(range(len(plot_df)), plot_df["dominant_pct"], color=colors, edgecolor="white", height=0.7)
ax1.set_yticks(range(len(plot_df)))
ax1.set_yticklabels(plot_df["label"], fontsize=8.5)
ax1.set_xlabel("% of Reviews (dominant topic assignment)", fontsize=10)
ax1.set_title("A. Dominant Topic\n(each review assigned to its highest-proportion topic)", fontsize=10)
ax1.axvline(x=5, color="gray", linestyle="--", linewidth=0.7, alpha=0.5)
for i, (bar, row) in enumerate(zip(bars1, plot_df.itertuples())):
    ax1.text(bar.get_width() + 0.2, i, f"{row.dominant_pct:.1f}%", va="center", fontsize=7.5)
ax1.set_xlim(0, plot_df["dominant_pct"].max() * 1.18)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# -- Panel B: Weighted count --
ax2 = axes[1]
bars2 = ax2.barh(range(len(plot_df)), plot_df["weighted_pct"], color=colors, edgecolor="white", height=0.7)
ax2.set_yticks(range(len(plot_df)))
ax2.set_yticklabels(plot_df["label"], fontsize=8.5)
ax2.set_xlabel("% of Total Topic Weight (sum of proportions)", fontsize=10)
ax2.set_title("B. Weighted Count\n(fractional credit — reflects LDA soft assignments)", fontsize=10)
ax2.axvline(x=5, color="gray", linestyle="--", linewidth=0.7, alpha=0.5)
for i, (bar, row) in enumerate(zip(bars2, plot_df.itertuples())):
    ax2.text(bar.get_width() + 0.2, i, f"{row.weighted_pct:.1f}%", va="center", fontsize=7.5)
ax2.set_xlim(0, plot_df["weighted_pct"].max() * 1.18)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

# Legend
culture_patch     = mpatches.Patch(color="#2196F3", label="Culture topic (9)")
non_culture_patch = mpatches.Patch(color="#B0BEC5", label="Non-culture topic (11)")
fig.legend(handles=[culture_patch, non_culture_patch],
           loc="lower center", ncol=2, fontsize=10,
           bbox_to_anchor=(0.5, -0.03), frameon=False)

plt.tight_layout()
OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
plt.savefig(OUT_FIG, dpi=150, bbox_inches="tight")
plt.close()
print(f"Saved: {OUT_FIG}  ({OUT_FIG.stat().st_size // 1024} KB)")

print("\n" + "=" * 70)
print("DONE")
print("=" * 70)
