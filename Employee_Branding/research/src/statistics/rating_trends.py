"""
H7 - Rating-Trend Analysis
============================================================
Complementary analysis: tests whether numerical Glassdoor
ratings change significantly over time.

For each rating dimension:
    rating ~ time_num + C(company_name)
    with company-clustered standard errors

Run from project root:
    venv\\Scripts\\python.exe research\\src\\statistics\\rating_trends.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def main():
    BASE = Path(r"D:\Employee_Branding\research")
    INPUT = BASE / "data" / "intermediate" / "master_dataset.parquet"
    OUT = BASE / "results" / "statistics"
    OUT.mkdir(parents=True, exist_ok=True)

    # -- Load --
    print("=" * 70)
    print("H7 - RATING-TREND ANALYSIS")
    print("=" * 70)

    print("\nLoading master dataset...")
    df = pd.read_parquet(INPUT)
    print(f"  Loaded: {len(df):,} reviews")

    # -- Filter valid dates --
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

    n_companies = df["company_name"].nunique()
    print(f"  Reviews with valid dates: {len(df):,}")
    print(f"  Companies: {n_companies}")

    # -- Rating dimensions --
    RATINGS = {
        "overall_rating": "Overall Satisfaction",
        "culture_values": "Culture & Values",
        "career_opportunities": "Career Opportunities",
        "compensation_benefits": "Compensation & Benefits",
        "senior_management": "Senior Management",
        "work_life_balance": "Work-Life Balance",
        "diversity_inclusion": "Diversity & Inclusion",
    }

    # -- Yearly means --
    print(f"\n{'='*70}")
    print("MEAN RATINGS BY PERIOD")
    print(f"{'='*70}")

    header = f"{'Period':<12}" + "".join(
        f"{name[:8]:>10}" for name in RATINGS.values()
    )
    print(header)
    print("-" * len(header))

    for period in period_order:
        subset = df[df["period"] == period]
        if len(subset) == 0:
            continue
        row = f"{period:<12}"
        for col in RATINGS.keys():
            val = subset[col].dropna()
            if len(val) > 0:
                row += f"{val.mean():>10.2f}"
            else:
                row += f"{'---':>10}"
        print(row)

    # -- Temporal tests --
    print(f"\n{'='*70}")
    print("TEMPORAL TREND TESTS (OLS + Company FE + Clustered SEs)")
    print(f"{'='*70}")

    results = []

    for col, label in RATINGS.items():
        # Drop rows where this rating is missing
        sub = df.dropna(subset=[col, "company_name", "time_num"]).copy()
        n_valid = len(sub)
        n_comp = sub["company_name"].nunique()

        if n_valid < 100 or n_comp < 2:
            print(f"\n{label}: SKIPPED (n={n_valid}, companies={n_comp})")
            continue

        # Check which years have data
        min_year = sub["year"].min()
        max_year = sub["year"].max()

        formula = f"{col} ~ time_num + C(company_name)"
        model = smf.ols(formula, data=sub).fit(
            cov_type="cluster",
            cov_kwds={"groups": sub["company_name"], "use_correction": True}
        )

        coef = float(model.params["time_num"])
        se = float(model.bse["time_num"])
        t_stat = float(model.tvalues["time_num"])
        p_val = float(model.pvalues["time_num"])
        ci = model.conf_int().loc["time_num"]
        total_change = coef * 15

        sig = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else "ns"

        print(f"\n  {label}")
        print(f"    N={n_valid:,}, Companies={n_comp}, Years={min_year}-{max_year}")
        print(f"    Coef={coef:.4f}/period, Total={total_change:+.3f} stars")
        print(f"    SE={se:.4f}, t={t_stat:.3f}, p={p_val:.4e} {sig}")
        print(f"    95% CI: [{float(ci.iloc[0]):.4f}, {float(ci.iloc[1]):.4f}]")

        results.append({
            "rating": col,
            "label": label,
            "n_reviews": n_valid,
            "n_companies": n_comp,
            "year_range": f"{min_year}-{max_year}",
            "coef_per_period": round(coef, 6),
            "total_change_stars": round(total_change, 3),
            "se": round(se, 6),
            "t_stat": round(t_stat, 3),
            "p_value": p_val,
            "ci_low": round(float(ci.iloc[0]), 6),
            "ci_high": round(float(ci.iloc[1]), 6),
            "significant": p_val < 0.05,
            "direction": "increasing" if coef > 0 else "decreasing"
        })

    # -- Summary --
    print(f"\n{'='*70}")
    print("RATING TREND SUMMARY")
    print(f"{'='*70}")

    print(f"\n  {'Rating':<28} {'Change':>8} {'p-value':>12} {'Sig':>5}")
    print("  " + "-" * 58)
    for r in results:
        sig = "YES" if r["significant"] else "no"
        print(f"  {r['label']:<28} {r['total_change_stars']:>+7.3f} {r['p_value']:>12.4e} {sig:>5}")

    # -- Save --
    out_file = OUT / "rating_trend_results.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({
            "method": "OLS with company FE and clustered SEs",
            "n_companies": n_companies,
            "results": results
        }, f, indent=2, default=str)

    print(f"\n  Saved: {out_file}")
    print(f"\n  H7 COMPLETE.")


if __name__ == "__main__":
    main()
