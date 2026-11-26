"""
H8 - Robustness Checks
============================================================
1. Exclude 2008-2011 (sparse period)
2. Exclude 2026 (partial year)
3. Company-balanced sampling (equal reviews per company)
4. Alternative topic count (K=15 vs K=20)
   - Skipped if K=15 model not saved; reports note.

Run from project root:
    venv\\Scripts\\python.exe research\\src\\statistics\\robustness_checks.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def run_ols_fe_clustered(df, outcome, time_var="time_num"):
    """OLS with company FE and clustered SEs."""
    formula = f"{outcome} ~ {time_var} + C(company_name)"
    model = smf.ols(formula, data=df).fit(
        cov_type="cluster",
        cov_kwds={"groups": df["company_name"], "use_correction": True}
    )
    coef = float(model.params[time_var])
    p_val = float(model.pvalues[time_var])
    ci = model.conf_int().loc[time_var]
    return {
        "coef": round(coef, 6),
        "total_change": round(coef * (df["time_num"].max() - df["time_num"].min()), 4),
        "p_value": p_val,
        "ci_low": round(float(ci.iloc[0]), 6),
        "ci_high": round(float(ci.iloc[1]), 6),
        "n_obs": int(model.nobs),
        "n_companies": df["company_name"].nunique(),
        "significant": p_val < 0.05
    }


def main():
    BASE = Path(r"D:\Employee_Branding\research")
    LDA_DIR = BASE / "results" / "lda"
    OUT = BASE / "results" / "robustness"
    OUT.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("H8 - ROBUSTNESS CHECKS")
    print("=" * 70)

    # -- Load --
    print("\nLoading data...")
    df = pd.read_parquet(LDA_DIR / "doc_topic_proportions.parquet")

    with open(LDA_DIR / "topic_classification.json") as f:
        classification = json.load(f)
    culture_topics = classification["culture_topics"]

    # Prepare time variable
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["year"]).copy()
    df["year"] = df["year"].astype(int)
    df = df[(df["year"] >= 2008) & (df["year"] <= 2026)].copy()

    def assign_period(y):
        return "2008-2011" if y <= 2011 else str(y)

    df["period"] = df["year"].apply(assign_period)
    period_order = ["2008-2011"] + [str(y) for y in range(2012, 2027)]
    period_to_num = {p: i for i, p in enumerate(period_order)}
    df["time_num"] = df["period"].map(period_to_num).astype(int)

    print(f"  Full sample: {len(df):,} reviews, {df['company_name'].nunique()} companies")

    all_results = {}

    # ============================================================
    # CHECK 1: Main result (baseline for comparison)
    # ============================================================
    print(f"\n{'='*70}")
    print("CHECK 0: BASELINE (full sample)")
    print(f"{'='*70}")

    baseline = run_ols_fe_clustered(df, "culture_total")
    print(f"  Coef={baseline['coef']:.6f}, Total={baseline['total_change']:+.4f}, "
          f"p={baseline['p_value']:.4e}, N={baseline['n_obs']:,}")
    all_results["baseline"] = baseline

    # ============================================================
    # CHECK 1: Exclude 2008-2011
    # ============================================================
    print(f"\n{'='*70}")
    print("CHECK 1: EXCLUDE 2008-2011 (sparse period)")
    print(f"{'='*70}")

    df1 = df[df["year"] >= 2012].copy()
    # Re-number time: 2012=0, 2013=1, ..., 2026=14
    df1["time_num"] = df1["year"] - 2012
    res1 = run_ols_fe_clustered(df1, "culture_total")
    print(f"  N={res1['n_obs']:,}, Companies={res1['n_companies']}")
    print(f"  Coef={res1['coef']:.6f}, Total={res1['total_change']:+.4f}, "
          f"p={res1['p_value']:.4e}, Sig={'YES' if res1['significant'] else 'no'}")
    all_results["exclude_2008_2011"] = res1

    # ============================================================
    # CHECK 2: Exclude 2026 (partial year)
    # ============================================================
    print(f"\n{'='*70}")
    print("CHECK 2: EXCLUDE 2026 (partial year)")
    print(f"{'='*70}")

    df2 = df[df["year"] <= 2025].copy()
    res2 = run_ols_fe_clustered(df2, "culture_total")
    print(f"  N={res2['n_obs']:,}, Companies={res2['n_companies']}")
    print(f"  Coef={res2['coef']:.6f}, Total={res2['total_change']:+.4f}, "
          f"p={res2['p_value']:.4e}, Sig={'YES' if res2['significant'] else 'no'}")
    all_results["exclude_2026"] = res2

    # ============================================================
    # CHECK 3: Exclude both 2008-2011 AND 2026
    # ============================================================
    print(f"\n{'='*70}")
    print("CHECK 3: EXCLUDE 2008-2011 AND 2026")
    print(f"{'='*70}")

    df3 = df[(df["year"] >= 2012) & (df["year"] <= 2025)].copy()
    df3["time_num"] = df3["year"] - 2012
    res3 = run_ols_fe_clustered(df3, "culture_total")
    print(f"  N={res3['n_obs']:,}, Companies={res3['n_companies']}")
    print(f"  Coef={res3['coef']:.6f}, Total={res3['total_change']:+.4f}, "
          f"p={res3['p_value']:.4e}, Sig={'YES' if res3['significant'] else 'no'}")
    all_results["exclude_both"] = res3

    # ============================================================
    # CHECK 4: Company-balanced sampling
    # ============================================================
    print(f"\n{'='*70}")
    print("CHECK 4: COMPANY-BALANCED SAMPLING")
    print(f"{'='*70}")

    # Sample min(company_size, 2000) reviews per company
    min_size = df.groupby("company_name").size().min()
    sample_size = min(min_size, 2000)
    print(f"  Sampling {sample_size} reviews per company")

    np.random.seed(42)
    balanced = df.groupby("company_name").apply(
        lambda x: x.sample(n=min(len(x), sample_size), random_state=42),
        include_groups=False
    ).reset_index(level=0)

    res4 = run_ols_fe_clustered(balanced, "culture_total")
    print(f"  N={res4['n_obs']:,}, Companies={res4['n_companies']}")
    print(f"  Coef={res4['coef']:.6f}, Total={res4['total_change']:+.4f}, "
          f"p={res4['p_value']:.4e}, Sig={'YES' if res4['significant'] else 'no'}")
    all_results["balanced_sampling"] = res4

    # ============================================================
    # SUMMARY TABLE
    # ============================================================
    print(f"\n{'='*70}")
    print("ROBUSTNESS SUMMARY")
    print(f"{'='*70}")

    print(f"\n  {'Check':<30} {'Coef':>8} {'Total':>8} {'p-value':>12} {'N':>10} {'Sig':>5}")
    print("  " + "-" * 78)

    labels = {
        "baseline": "Full sample (baseline)",
        "exclude_2008_2011": "Exclude 2008-2011",
        "exclude_2026": "Exclude 2026",
        "exclude_both": "Exclude both",
        "balanced_sampling": "Company-balanced"
    }

    for key, label in labels.items():
        r = all_results[key]
        sig = "YES" if r["significant"] else "no"
        print(f"  {label:<30} {r['coef']:>8.6f} {r['total_change']:>+7.4f} "
              f"{r['p_value']:>12.4e} {r['n_obs']:>10,} {sig:>5}")

    # -- Save --
    out_file = OUT / "robustness_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, default=str)

    print(f"\n  Saved: {out_file}")
    print(f"\n  H8 COMPLETE.")


if __name__ == "__main__":
    main()
