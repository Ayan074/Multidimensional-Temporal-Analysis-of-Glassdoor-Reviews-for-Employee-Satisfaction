"""
Era-based temporal analysis (separate from year-level).
Outputs: research/results/statistics/era_hypothesis_results.json
         research/results/statistics/era_rating_results.json
         research/results/robustness/era_robustness_results.json
"""
import json, warnings, numpy as np, pandas as pd
from pathlib import Path
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

warnings.filterwarnings("ignore")

# Custom JSON encoder to convert numpy types to native Python
class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, (np.integer,)): return int(obj)
        if isinstance(obj, (np.floating,)): return float(obj)
        if isinstance(obj, np.ndarray): return obj.tolist()
        if isinstance(obj, np.bool_): return bool(obj)
        return super().default(obj)

BASE = Path(r"D:\Employee_Branding")
RES  = BASE / "research" / "results"

# ── Load data (doc_topic_proportions already has reviews + topic cols) ──
print("Loading data...")
df = pd.read_parquet(RES / "lda" / "doc_topic_proportions.parquet")
df["review_date"] = pd.to_datetime(df["review_date"], dayfirst=True, format="mixed", errors="coerce")
df["year"] = df["review_date"].dt.year
df = df.dropna(subset=["year"])
df["year"] = df["year"].astype(int)

# ── Era coding ──────────────────────────────────────────────
def year_to_era(y):
    if y <= 2012: return 0    # 2008-2012
    elif y <= 2016: return 1  # 2013-2016
    elif y <= 2020: return 2  # 2017-2020
    elif y <= 2024: return 3  # 2021-2024
    else: return 4            # 2025-2026

ERA_LABELS = {0:"2008-2012", 1:"2013-2016", 2:"2017-2020", 3:"2021-2024", 4:"2025-2026"}

df["era_num"] = df["year"].apply(year_to_era)
print(f"Total reviews with year: {len(df):,}")
print("Era distribution:")
for era in sorted(df["era_num"].unique()):
    n = (df["era_num"]==era).sum()
    print(f"  Era {era} ({ERA_LABELS[era]}): {n:,}")

# ── Culture topic columns ───────────────────────────────────
culture_topics = [0, 4, 6, 10, 13, 15, 16, 18, 19]
topic_cols = [f"topic_{t}" for t in culture_topics]
# Check columns exist
missing = [c for c in topic_cols if c not in df.columns]
if missing:
    print(f"ERROR: missing columns {missing}")
    exit(1)

if "culture_total" not in df.columns:
    df["culture_total"] = df[topic_cols].sum(axis=1)

topic_labels = {
    0: "Team Leadership & Communication",
    4: "Work-Life Balance & Culture",
    6: "Negative Management & Toxicity",
    10: "High Pressure & Stress",
    13: "Employee Care & Respect",
    15: "Friendly Work Environment",
    16: "Organizational Culture & Change",
    18: "Culture & Belonging",
    19: "Work Hours & Flexibility",
}

# ── Helper: OLS with company FE + clustered SE ──────────────
def run_ols(data, y_col, x_col="era_num"):
    y = data[y_col].values
    companies = pd.get_dummies(data["company_name"], drop_first=True, dtype=float)
    X = sm.add_constant(pd.concat([data[[x_col]].reset_index(drop=True),
                                    companies.reset_index(drop=True)], axis=1))
    model = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": data["company_name"].values})
    beta = model.params[x_col]
    se   = model.bse[x_col]
    t    = model.tvalues[x_col]
    p    = model.pvalues[x_col]
    ci   = model.conf_int().loc[x_col]
    return {
        "coef": round(beta, 6),
        "se": round(se, 6),
        "t_stat": round(t, 3),
        "p_value": p,
        "ci_low": round(ci[0], 6),
        "ci_high": round(ci[1], 6),
        "r_squared": round(model.rsquared, 4),
        "n_obs": len(data),
    }

# ══════════════════════════════════════════════════════════════
# 1. PRIMARY ANALYSIS: culture_total ~ era_num + company FE
# ══════════════════════════════════════════════════════════════
print("\n--- Primary analysis ---")
primary = run_ols(df, "culture_total")
primary["estimated_change_4_eras"] = round(primary["coef"] * 4, 6)
print(f"  beta={primary['coef']:+.6f}  p={primary['p_value']:.4e}  n={primary['n_obs']:,}")

# Era means
era_means = df.groupby("era_num")["culture_total"].mean()
print("  Era means:")
for e, m in era_means.items():
    print(f"    Era {e} ({ERA_LABELS[e]}): {m*100:.2f}%")

# ══════════════════════════════════════════════════════════════
# 2. SECONDARY: individual topic regressions + BH FDR
# ══════════════════════════════════════════════════════════════
print("\n--- Individual topic analysis ---")
topic_results = []
for tid in culture_topics:
    col = f"topic_{tid}"
    r = run_ols(df, col)
    r["topic_id"] = tid
    r["label"] = topic_labels[tid]
    r["direction"] = "increasing" if r["coef"] > 0 else "decreasing"
    topic_results.append(r)
    sig = "***" if r["p_value"]<0.001 else ("**" if r["p_value"]<0.01 else ("*" if r["p_value"]<0.05 else "ns"))
    print(f"  T{tid:2d} {topic_labels[tid][:28]:28s} beta={r['coef']:+.6f}  p={r['p_value']:.3e} {sig}")

# BH correction
raw_ps = [t["p_value"] for t in topic_results]
reject, adj_ps, _, _ = multipletests(raw_ps, alpha=0.05, method="fdr_bh")
for i, t in enumerate(topic_results):
    t["p_adjusted"] = round(adj_ps[i], 6)
    t["bh_significant"] = bool(reject[i])

n_sig = sum(1 for t in topic_results if t["bh_significant"])
print(f"\n  BH significant: {n_sig}/9")

# ══════════════════════════════════════════════════════════════
# 3. CATEGORICAL ERA F-TEST
# ══════════════════════════════════════════════════════════════
print("\n--- Categorical era F-test ---")
era_dummies = pd.get_dummies(df["era_num"], prefix="era", drop_first=True, dtype=float)
companies = pd.get_dummies(df["company_name"], drop_first=True, dtype=float)
X_cat = sm.add_constant(pd.concat([era_dummies.reset_index(drop=True),
                                    companies.reset_index(drop=True)], axis=1))
y = df["culture_total"].values
model_cat = sm.OLS(y, X_cat).fit(cov_type="cluster", cov_kwds={"groups": df["company_name"].values})
era_cols = [c for c in X_cat.columns if c.startswith("era_")]
f_test = model_cat.f_test(np.eye(len(model_cat.params))[
    [list(model_cat.params.index).index(c) for c in era_cols]])
cat_result = {
    "f_statistic": round(float(f_test.fvalue), 4),
    "p_value": float(f_test.pvalue),
    "df_num": len(era_cols),
    "era_coefficients": []
}
for c in era_cols:
    cat_result["era_coefficients"].append({
        "era": c,
        "coef_vs_baseline": round(model_cat.params[c], 6),
        "p_value": float(model_cat.pvalues[c])
    })
print(f"  F={cat_result['f_statistic']}, p={cat_result['p_value']:.4e}")

# ══════════════════════════════════════════════════════════════
# 4. ROBUSTNESS CHECKS
# ══════════════════════════════════════════════════════════════
print("\n--- Robustness ---")
robustness = {}

# Baseline (full)
robustness["baseline"] = {**run_ols(df, "culture_total"), "label": "Full sample"}
print(f"  baseline:  beta={robustness['baseline']['coef']:+.6f}  p={robustness['baseline']['p_value']:.3e}")

# Exclude era 0 (2008-2012)
df_no0 = df[df["era_num"] > 0].copy()
robustness["exclude_era0"] = {**run_ols(df_no0, "culture_total"), "label": "Exclude 2008-2012"}
print(f"  excl era0: beta={robustness['exclude_era0']['coef']:+.6f}  p={robustness['exclude_era0']['p_value']:.3e}  n={robustness['exclude_era0']['n_obs']:,}")

# Exclude era 4 (2025-2026)
df_no4 = df[df["era_num"] < 4].copy()
robustness["exclude_era4"] = {**run_ols(df_no4, "culture_total"), "label": "Exclude 2025-2026"}
print(f"  excl era4: beta={robustness['exclude_era4']['coef']:+.6f}  p={robustness['exclude_era4']['p_value']:.3e}  n={robustness['exclude_era4']['n_obs']:,}")

# Exclude both endpoints
df_mid = df[(df["era_num"] > 0) & (df["era_num"] < 4)].copy()
robustness["exclude_both"] = {**run_ols(df_mid, "culture_total"), "label": "Exclude endpoints"}
print(f"  excl both: beta={robustness['exclude_both']['coef']:+.6f}  p={robustness['exclude_both']['p_value']:.3e}  n={robustness['exclude_both']['n_obs']:,}")

# Balanced sampling
min_n = df.groupby("company_name").size().min()
sampled_idx = []
for _, grp in df.groupby("company_name"):
    sampled_idx.extend(grp.sample(n=min(min_n, len(grp)), random_state=42).index.tolist())
df_bal = df.loc[sampled_idx].copy()
robustness["balanced_sampling"] = {**run_ols(df_bal, "culture_total"), "label": f"Balanced ({min_n}/company)"}
print(f"  balanced:  beta={robustness['balanced_sampling']['coef']:+.6f}  p={robustness['balanced_sampling']['p_value']:.3e}  n={robustness['balanced_sampling']['n_obs']:,}")

# ══════════════════════════════════════════════════════════════
# 5. RATING TRENDS (era-based)
# ══════════════════════════════════════════════════════════════
print("\n--- Rating trends ---")
rating_cols = ["overall_rating", "culture_values"]
rating_results = []
for rc in rating_cols:
    sub = df.dropna(subset=[rc])
    if len(sub) > 1000:
        r = run_ols(sub, rc)
        r["rating"] = rc
        r["n_reviews"] = len(sub)
        rating_results.append(r)
        print(f"  {rc}: beta={r['coef']:+.6f}  p={r['p_value']:.3e}")

# ══════════════════════════════════════════════════════════════
# 6. ERA MEANS TABLE (for comparison with yearly)
# ══════════════════════════════════════════════════════════════
era_summary = []
for era in sorted(df["era_num"].unique()):
    sub = df[df["era_num"] == era]
    row = {"era": era, "label": ERA_LABELS[era], "n": len(sub),
           "culture_total_mean": round(sub["culture_total"].mean(), 6)}
    for tid in culture_topics:
        row[f"topic_{tid}_mean"] = round(sub[f"topic_{tid}"].mean(), 6)
    era_summary.append(row)

# ══════════════════════════════════════════════════════════════
# SAVE ALL RESULTS
# ══════════════════════════════════════════════════════════════
out_h6 = {
    "analysis_type": "era-based (5 eras)",
    "era_definitions": ERA_LABELS,
    "primary_analysis": primary,
    "secondary_analysis": {"n_significant_after_bh": n_sig, "n_tests": 9, "topic_results": topic_results},
    "categorical_era_test": cat_result,
    "era_means": era_summary,
}
with open(RES/"statistics"/"era_hypothesis_results.json", "w") as f:
    json.dump(out_h6, f, indent=2, cls=NumpyEncoder)
print(f"\nSaved: {RES/'statistics'/'era_hypothesis_results.json'}")

with open(RES/"robustness"/"era_robustness_results.json", "w") as f:
    json.dump(robustness, f, indent=2, cls=NumpyEncoder)
print(f"Saved: {RES/'robustness'/'era_robustness_results.json'}")

with open(RES/"statistics"/"era_rating_results.json", "w") as f:
    json.dump(rating_results, f, indent=2, cls=NumpyEncoder)
print(f"Saved: {RES/'statistics'/'era_rating_results.json'}")

print("\nDone. All era-based results saved.")
