"""
H6 - Temporal Analysis & Hypothesis Testing
============================================================
Research hypothesis:
Culture-related topic prevalence changes significantly over time.

Primary analysis:
    culture_total ~ time_num + company fixed effects

Secondary analysis:
    Each culture topic ~ time_num + company fixed effects
    Benjamini-Hochberg FDR correction across culture topics

Robustness:
    Categorical period effects for culture_total

Notes:
    - Standard errors are clustered by company.
    - 2008-2011 is treated as one pooled period.
    - 2026 is a partial year in the current dataset.
    - The analysis measures culture themes reflected in review
      discourse, not employees' underlying expectations directly.

Run from project root:
    venv\Scripts\python.exe research\src\temporal_analysis\temporal_test.py
"""

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


# ============================================================
# CONFIGURATION
# ============================================================

BASE = Path(r"D:\Employee_Branding\research")

LDA_DIR = BASE / "results" / "lda"
OUT = BASE / "results" / "temporal"
STATS_OUT = BASE / "results" / "statistics"

INPUT_FILE = LDA_DIR / "doc_topic_proportions.parquet"
CLASSIFICATION_FILE = LDA_DIR / "topic_classification.json"

YEAR_START = 2008
YEAR_END = 2026

ALPHA = 0.05

# The first period combines 2008-2011.
PERIOD_ORDER = ["2008-2011"] + [
    str(year) for year in range(2012, YEAR_END + 1)
]

PERIOD_TO_NUM = {
    period: index
    for index, period in enumerate(PERIOD_ORDER)
}


# ============================================================
# BENJAMINI-HOCHBERG FDR CORRECTION
# ============================================================

def benjamini_hochberg(p_values, alpha=0.05):
    """
    Benjamini-Hochberg FDR correction.

    Returns:
        adjusted_p_values: Adjusted p-values in original order.
        significant: Boolean significance flags in original order.
    """

    p_values = np.asarray(p_values, dtype=float)
    m = len(p_values)

    if m == 0:
        return [], []

    if not np.all(np.isfinite(p_values)):
        raise ValueError("P-values contain non-finite values.")

    if np.any((p_values < 0) | (p_values > 1)):
        raise ValueError("P-values must be between 0 and 1.")

    sorted_indices = np.argsort(p_values)
    sorted_p = p_values[sorted_indices]

    # Calculate adjusted p-values.
    adjusted_sorted = np.zeros(m, dtype=float)

    adjusted_sorted[-1] = sorted_p[-1]

    for i in range(m - 2, -1, -1):
        adjusted_sorted[i] = min(
            adjusted_sorted[i + 1],
            sorted_p[i] * m / (i + 1)
        )

    adjusted_sorted = np.minimum(adjusted_sorted, 1.0)

    # Map adjusted p-values back to original order.
    adjusted_original = np.zeros(m, dtype=float)

    for rank, original_index in enumerate(sorted_indices):
        adjusted_original[original_index] = adjusted_sorted[rank]

    significant = adjusted_original <= alpha

    return adjusted_original.tolist(), significant.tolist()


# ============================================================
# DATA VALIDATION
# ============================================================

def validate_data(df, culture_topics):
    """Validate the required columns and topic classification."""

    required_columns = [
        "year",
        "company_name",
        "culture_total",
    ]

    for topic_id in culture_topics:
        required_columns.append(f"topic_{topic_id}")

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df["company_name"].isna().any():
        raise ValueError(
            "company_name contains missing values. "
            "Resolve these before the company fixed-effects analysis."
        )

    if df["culture_total"].isna().any():
        raise ValueError(
            "culture_total contains missing values."
        )

    if not np.isfinite(df["culture_total"]).all():
        raise ValueError(
            "culture_total contains non-finite values."
        )

    if (
        (df["culture_total"] < -1e-6).any()
        or (df["culture_total"] > 1 + 1e-6).any()
    ):
        raise ValueError(
            "culture_total must be between 0 and 1."
        )

    for topic_id in culture_topics:
        col = f"topic_{topic_id}"

        if df[col].isna().any():
            raise ValueError(f"{col} contains missing values.")

        if not np.isfinite(df[col]).all():
            raise ValueError(f"{col} contains non-finite values.")

        if (
            (df[col] < -1e-6).any()
            or (df[col] > 1 + 1e-6).any()
        ):
            raise ValueError(
                f"{col} contains values outside [0, 1]."
            )

    print("  Data validation: PASSED")


# ============================================================
# COMPANY FIXED EFFECTS WITH CLUSTERED STANDARD ERRORS
# ============================================================

def run_ols_fe(df, outcome, time_var="time_num"):
    """
    OLS with company fixed effects and company-clustered SEs.

    Model:
        outcome ~ time_var + C(company_name)

    Note:
        Company fixed effects account for stable company-level
        differences. Clustered standard errors account for
        within-company error dependence.
    """

    formula = f"{outcome} ~ {time_var} + C(company_name)"

    model = smf.ols(
        formula=formula,
        data=df
    ).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": df["company_name"],
            "use_correction": True
        }
    )

    coef = float(model.params[time_var])
    se = float(model.bse[time_var])
    t_stat = float(model.tvalues[time_var])
    p_value = float(model.pvalues[time_var])

    ci = model.conf_int().loc[time_var]

    return {
        "coef": coef,
        "se": se,
        "t_stat": t_stat,
        "p_value": p_value,
        "ci_low": float(ci.iloc[0]),
        "ci_high": float(ci.iloc[1]),
        "r_squared": float(model.rsquared),
        "n_obs": int(model.nobs)
    }


# ============================================================
# CATEGORICAL PERIOD ROBUSTNESS TEST
# ============================================================

def run_categorical_period_test(df):
    """
    Test whether culture_total differs across time periods.

    Model:
        culture_total ~ C(period) + C(company_name)

    Uses company-clustered standard errors.

    The joint Wald/F-test tests all period coefficients together.
    """

    formula = "culture_total ~ C(period) + C(company_name)"

    model = smf.ols(
        formula=formula,
        data=df
    ).fit(
        cov_type="cluster",
        cov_kwds={
            "groups": df["company_name"],
            "use_correction": True
        }
    )

    # Identify period coefficients, excluding company coefficients.
    period_params = [
        name
        for name in model.params.index
        if name.startswith("C(period)[T.")
    ]

    if not period_params:
        raise ValueError(
            "No categorical period coefficients were found."
        )

    # Construct restriction matrix for joint test.
    parameter_names = list(model.params.index)

    restriction_matrix = np.zeros(
        (len(period_params), len(parameter_names))
    )

    for row, parameter_name in enumerate(period_params):
        column = parameter_names.index(parameter_name)
        restriction_matrix[row, column] = 1.0

    # Joint test of all period coefficients = 0.
    f_test = model.f_test(restriction_matrix)

    f_value = float(np.asarray(f_test.fvalue).squeeze())
    p_value = float(np.asarray(f_test.pvalue).squeeze())

    period_results = []

    for parameter_name in period_params:
        coefficient = float(model.params[parameter_name])
        raw_p = float(model.pvalues[parameter_name])

        period_label = parameter_name.split("[T.")[1].rstrip("]")

        period_results.append({
            "period": period_label,
            "coef_vs_baseline": coefficient,
            "p_value": raw_p
        })

    return {
        "f_statistic": f_value,
        "p_value": p_value,
        "df_num": int(len(period_params)),
        "df_denom": int(model.df_resid),
        "period_coefficients": period_results
    }


# ============================================================
# MAIN
# ============================================================

def main():

    OUT.mkdir(parents=True, exist_ok=True)
    STATS_OUT.mkdir(parents=True, exist_ok=True)

    # --------------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------------

    print("=" * 75)
    print("H6 - TEMPORAL ANALYSIS & HYPOTHESIS TESTING")
    print("=" * 75)

    print("\nLoading document-topic proportions...")

    df = pd.read_parquet(INPUT_FILE)
    print("\nCompanies before date filtering:",
      df["company_name"].nunique())
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    company_audit = (
    df.groupby("company_name")
    .agg(
        total_reviews=("year", "size"),
        valid_years=("year", "count"),
        missing_years=("year", lambda x: x.isna().sum()),
        min_year=("year", "min"),
        max_year=("year", "max"),
    )
    .sort_values("valid_years")
)
    print("\nCompanies with zero valid years:")
    print(company_audit[company_audit["valid_years"] == 0])

    print("\nCompany-level audit:")
    print(company_audit.to_string())

    company_audit.to_csv(OUT / "company_date_audit.csv")
# ===== COMPANY DATE AUDIT: END =====



    print(f"  Loaded documents: {len(df):,}")

    with open(CLASSIFICATION_FILE, "r", encoding="utf-8") as f:
        classification = json.load(f)

    culture_topics = classification["culture_topics"]

    # Ensure topic IDs are strings for consistent ordering.
    culture_topics = {
        str(topic_id): label
        for topic_id, label in culture_topics.items()
    }

    culture_topics = dict(
        sorted(
            culture_topics.items(),
            key=lambda item: int(item[0])
        )
    )

    print(f"  Culture topics: {len(culture_topics)}")

    # --------------------------------------------------------
    # FILTER VALID DATES
    # --------------------------------------------------------

    print("\nFiltering reviews with valid years...")

    df["year"] = pd.to_numeric(
        df["year"],
        errors="coerce"
    )

    df = df.dropna(subset=["year"]).copy()

    df["year"] = df["year"].astype(int)

    # Keep only years within the planned analysis period.
    df = df[
        (df["year"] >= YEAR_START)
        & (df["year"] <= YEAR_END)
    ].copy()

    print(f"  Reviews with valid years: {len(df):,}")
    print(f"  Companies: {df['company_name'].nunique():,}")

    if df.empty:
        raise ValueError(
            "No reviews remain after filtering valid years."
        )

    # --------------------------------------------------------
    # CREATE TIME PERIODS
    # --------------------------------------------------------

    def assign_period(year):
        if year <= 2011:
            return "2008-2011"
        return str(year)

    df["period"] = df["year"].apply(assign_period)

    df["time_num"] = df["period"].map(PERIOD_TO_NUM)

    df = df.dropna(subset=["time_num"]).copy()

    df["time_num"] = df["time_num"].astype(int)

    # --------------------------------------------------------
    # VALIDATE
    # --------------------------------------------------------

    validate_data(df, culture_topics)

    n_documents = len(df)
    n_companies = df["company_name"].nunique()

    if n_companies < 2:
        raise ValueError(
            "At least two companies are required for clustered SEs."
        )

    print(f"\nAnalysis sample: {n_documents:,} reviews")
    print(f"Company clusters: {n_companies:,}")

    # --------------------------------------------------------
    # REVIEW COUNTS BY PERIOD
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("REVIEWS PER PERIOD")
    print("=" * 75)

    period_counts = df["period"].value_counts()

    for period in PERIOD_ORDER:
        count = int(period_counts.get(period, 0))

        if count > 0:
            print(f"  {period:<12}: {count:>10,}")

    # --------------------------------------------------------
    # MEAN TOPIC PREVALENCE BY PERIOD
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("MEAN TOPIC PREVALENCE BY PERIOD")
    print("=" * 75)

    culture_columns = [
        f"topic_{topic_id}"
        for topic_id in culture_topics.keys()
    ]

    yearly_df = (
        df.groupby("period")[culture_columns + ["culture_total"]]
        .mean()
        .reindex(PERIOD_ORDER)
    )

    header = (
        f"{'Period':<12}"
        + "".join(
            f"T{topic_id:>6}"
            for topic_id in culture_topics.keys()
        )
        + f"{'Culture':>10}"
    )

    print(header)
    print("-" * len(header))

    for period in PERIOD_ORDER:
        if period not in yearly_df.index:
            continue

        if yearly_df.loc[period].isna().all():
            continue

        row = f"{period:<12}"

        for topic_id in culture_topics.keys():
            value = yearly_df.loc[period, f"topic_{topic_id}"]
            row += f"{value:>7.3f}"

        culture_value = yearly_df.loc[period, "culture_total"]
        row += f"{culture_value:>10.3f}"

        print(row)

    # --------------------------------------------------------
    # PRIMARY ANALYSIS: AGGREGATE CULTURE PROPORTION
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("PRIMARY ANALYSIS: AGGREGATE CULTURE PROPORTION")
    print("=" * 75)

    print(
        "Model: culture_total ~ time_num + C(company_name)"
    )
    print("Standard errors: clustered by company")

    primary = run_ols_fe(
        df=df,
        outcome="culture_total"
    )

    # There are 15 coded steps from baseline to 2026.
    total_change = primary["coef"] * 15

    if primary["p_value"] < 0.001:
        significance = "***"
    elif primary["p_value"] < 0.01:
        significance = "**"
    elif primary["p_value"] < 0.05:
        significance = "*"
    else:
        significance = "ns"

    print(f"\n  Coefficient per period: {primary['coef']:.6f}")
    print(f"  Estimated change over 15 steps: {total_change:+.4f}")
    print(f"  Standard error: {primary['se']:.6f}")
    print(f"  t-statistic: {primary['t_stat']:.3f}")
    print(f"  p-value: {primary['p_value']:.4e} {significance}")

    print(
        "  95% CI: "
        f"[{primary['ci_low']:.6f}, {primary['ci_high']:.6f}]"
    )

    print(f"  R-squared: {primary['r_squared']:.4f}")
    print(f"  Observations: {primary['n_obs']:,}")

    print(
        "  Direction: "
        + (
            "Increasing"
            if primary["coef"] > 0
            else "Decreasing"
            if primary["coef"] < 0
            else "No linear trend"
        )
    )

    # --------------------------------------------------------
    # SECONDARY ANALYSIS: INDIVIDUAL CULTURE TOPICS
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("SECONDARY ANALYSIS: INDIVIDUAL CULTURE TOPICS")
    print("=" * 75)

    topic_results = []

    for topic_id, label in culture_topics.items():

        col = f"topic_{topic_id}"

        print(f"\nTopic {topic_id}: {label}")

        try:
            result = run_ols_fe(
                df=df,
                outcome=col
            )

            topic_total_change = result["coef"] * 15

            if result["p_value"] < 0.001:
                sig = "***"
            elif result["p_value"] < 0.01:
                sig = "**"
            elif result["p_value"] < 0.05:
                sig = "*"
            else:
                sig = "ns"

            print(
                f"  Coef={result['coef']:.6f}, "
                f"Total={topic_total_change:+.4f}, "
                f"p={result['p_value']:.4e} {sig}, "
                f"CI=[{result['ci_low']:.6f}, "
                f"{result['ci_high']:.6f}]"
            )

            topic_results.append({
                "topic_id": int(topic_id),
                "label": label,
                "coef": round(result["coef"], 6),
                "total_change": round(topic_total_change, 4),
                "se": round(result["se"], 6),
                "t_stat": round(result["t_stat"], 3),
                "p_value": result["p_value"],
                "ci_low": round(result["ci_low"], 6),
                "ci_high": round(result["ci_high"], 6),
                "r_squared": round(result["r_squared"], 4),
                "n_obs": result["n_obs"],
                "direction": (
                    "increasing"
                    if result["coef"] > 0
                    else "decreasing"
                    if result["coef"] < 0
                    else "no linear trend"
                )
            })

        except Exception as e:
            warnings.warn(
                f"Topic {topic_id} failed: {e}"
            )

    # --------------------------------------------------------
    # BENJAMINI-HOCHBERG CORRECTION
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("BENJAMINI-HOCHBERG FDR CORRECTION")
    print("=" * 75)

    p_values = [
        result["p_value"]
        for result in topic_results
    ]

    adjusted_p_values, significant_flags = benjamini_hochberg(
        p_values,
        alpha=ALPHA
    )

    for index, result in enumerate(topic_results):
        result["p_adjusted"] = round(
            adjusted_p_values[index],
            6
        )

        result["bh_significant"] = bool(
            significant_flags[index]
        )

    print(
        f"\n{'Topic':>5} "
        f"{'Label':<36} "
        f"{'p-raw':>12} "
        f"{'p-adj':>10} "
        f"{'Sig':>6}"
    )

    print("-" * 75)

    for result in sorted(
        topic_results,
        key=lambda item: item["p_value"]
    ):
        sig = (
            "YES"
            if result["bh_significant"]
            else "no"
        )

        print(
            f"T{result['topic_id']:>3} "
            f"{result['label']:<36} "
            f"{result['p_value']:>12.3e} "
            f"{result['p_adjusted']:>10.4f} "
            f"{sig:>6}"
        )

    n_significant = sum(
        result["bh_significant"]
        for result in topic_results
    )

    print(
        f"\nSignificant after BH correction: "
        f"{n_significant} / {len(topic_results)} topics"
    )

    # --------------------------------------------------------
    # ROBUSTNESS: CATEGORICAL PERIOD TEST
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("ROBUSTNESS: CATEGORICAL PERIOD EFFECTS")
    print("=" * 75)

    print(
        "Model: culture_total ~ C(period) + C(company_name)"
    )
    print("Standard errors: clustered by company")

    categorical_result = run_categorical_period_test(df)

    print(
        "\n  Joint period-effect test: "
        f"F={categorical_result['f_statistic']:.3f}, "
        f"p={categorical_result['p_value']:.4e}"
    )

    print(
        "  Degrees of freedom: "
        f"({categorical_result['df_num']}, "
        f"{categorical_result['df_denom']})"
    )

    print(
        "\n  Period coefficients relative to 2008-2011:"
    )

    for item in categorical_result["period_coefficients"]:
        sig = "*" if item["p_value"] < ALPHA else ""

        print(
            f"    {item['period']}: "
            f"{item['coef_vs_baseline']:+.4f} "
            f"(p={item['p_value']:.4e}) {sig}"
        )

    # --------------------------------------------------------
    # HYPOTHESIS VERDICT
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("HYPOTHESIS VERDICT")
    print("=" * 75)

    primary_significant = primary["p_value"] < ALPHA

    if primary_significant:
        verdict = "H1 supported"

        print("PRIMARY RESULT: H1 SUPPORTED")
        print(
            "culture_total shows a statistically significant "
            "linear temporal trend."
        )

        print(
            f"Estimated change over 15 coded steps: "
            f"{total_change:+.4f}"
        )

        print(
            f"Primary p-value: {primary['p_value']:.4e}"
        )

        print(
            f"{n_significant} individual culture topics "
            "are significant after BH correction."
        )

    else:
        verdict = "H0 not rejected"

        print("PRIMARY RESULT: H0 NOT REJECTED")
        print(
            "The primary culture_total outcome does not show "
            "a statistically significant linear trend."
        )

        print(
            f"Primary p-value: {primary['p_value']:.4e}"
        )

    print("=" * 75)

    # --------------------------------------------------------
    # SAVE YEARLY / PERIOD MEANS
    # --------------------------------------------------------

    yearly_output = OUT / "culture_topic_yearly_means.csv"

    yearly_df.to_csv(yearly_output)

    print(f"\nSaved period means: {yearly_output}")

    # --------------------------------------------------------
    # SAVE FULL RESULTS
    # --------------------------------------------------------

    results_out = {
        "hypothesis": (
            "Culture topic prevalence changes significantly "
            "over time (2008-2026)"
        ),

        "operationalization": (
            "Changes in culture-related topic prevalence "
            "reflected in employee review discourse"
        ),

        "primary_method": (
            "OLS with company fixed effects and "
            "company-clustered standard errors"
        ),

        "secondary_correction": (
            "Benjamini-Hochberg FDR at alpha=0.05"
        ),

        "period_definition": {
            "baseline": "2008-2011",
            "annual_periods": "2012-2026",
            "2026": "Partial year"
        },

        "n_documents": n_documents,
        "n_companies": n_companies,
        "n_culture_topics": len(culture_topics),

        "primary_analysis": {
            "outcome": "culture_total",
            "coef_per_period": round(primary["coef"], 6),
            "estimated_change_15_steps": round(
                total_change,
                4
            ),
            "se": round(primary["se"], 6),
            "t_stat": round(primary["t_stat"], 3),
            "p_value": primary["p_value"],
            "ci_95_low": round(primary["ci_low"], 6),
            "ci_95_high": round(primary["ci_high"], 6),
            "r_squared": round(primary["r_squared"], 4),
            "n_obs": primary["n_obs"],
            "significant": bool(primary_significant)
        },

        "secondary_analysis": {
            "n_significant_after_bh": int(n_significant),
            "n_tests": len(topic_results),
            "topic_results": topic_results
        },

        "categorical_period_robustness": categorical_result,

        "verdict": verdict
    }

    results_file = (
        STATS_OUT / "hypothesis_test_results.json"
    )

    with open(
        results_file,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            results_out,
            f,
            indent=2,
            ensure_ascii=False,
            default=str
        )

    print(f"Saved statistical results: {results_file}")

    print("\nH6 COMPLETE.")


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
