"""
Patch missing dates for 21 companies whose review_date uses
the 'DD Mon YYYY' format (e.g. '24 Jul 2026') instead of ISO format.

This script:
  1. Reads the raw Excel files for each affected company.
  2. Parses dates with dayfirst=True / mixed format.
  3. Patches master_dataset.parquet (year column).
  4. Patches doc_topic_proportions.parquet (year column).

No re-run of H3–H5 needed.
"""

import glob
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

RAW_DIR = Path(r"D:\Employee_Branding\research\data\raw")
MASTER = Path(r"D:\Employee_Branding\research\data\intermediate\master_dataset.parquet")
PROPS  = Path(r"D:\Employee_Branding\research\results\lda\doc_topic_proportions.parquet")

print("=" * 70)
print("PATCH -- RECOVERING DATES FOR 21 COMPANIES")
print("=" * 70)

# ── 1. Identify affected companies ────────────────────────────────────────────
print("\nLoading master dataset...")
master = pd.read_parquet(MASTER)
print(f"  Rows: {len(master):,}  |  Companies: {master['company_name'].nunique()}")

# Companies with ALL-null dates
null_by_company = (
    master.groupby("company_name")["review_date"]
    .apply(lambda s: s.isna().all())
)
affected = null_by_company[null_by_company].index.tolist()
print(f"\nCompanies with 100% null dates: {len(affected)}")
for c in sorted(affected):
    print(f"  {c}")

# ── 2. Build a mapping: company_name → parsed date series (review_id as index) ─
print("\nParsing dates from raw Excel files...")

raw_files = list(RAW_DIR.glob("*.xlsx"))
company_date_map = {}  # company_name -> DataFrame with review_id + parsed date

for fpath in raw_files:
    df = pd.read_excel(fpath, engine="openpyxl",
                       usecols=lambda c: c.strip().lower().replace(" ", "_")
                       in ["company_name", "review_id", "review_date"])
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    if "company_name" not in df.columns or "review_date" not in df.columns:
        continue

    company = (
        df["company_name"].dropna().iloc[0]
        if df["company_name"].notna().any()
        else None
    )
    if company not in affected:
        continue

    # Try to parse with dayfirst=True (handles '24 Jul 2026')
    df["parsed_date"] = pd.to_datetime(df["review_date"], dayfirst=True,
                                       errors="coerce")
    parsed_ok = df["parsed_date"].notna().sum()
    total = len(df)
    print(f"  {company}: {parsed_ok}/{total} dates parsed  "
          f"(sample: {df['parsed_date'].dropna().iloc[0] if parsed_ok else 'NONE'})")

    company_date_map[company] = df[["review_id", "parsed_date"]].copy()

print(f"\nSuccessfully read raw files for {len(company_date_map)} companies.")

# ── 3. Patch master_dataset.parquet ───────────────────────────────────────────
print("\nPatching master_dataset.parquet...")

for company, date_df in company_date_map.items():
    mask = master["company_name"] == company

    if "review_id" in master.columns and "review_id" in date_df.columns:
        # Deduplicate before indexing (raw files may have duplicate review_ids)
        date_series = (
            date_df.drop_duplicates(subset=["review_id"])
            .set_index("review_id")["parsed_date"]
        )
        master.loc[mask, "review_date"] = master.loc[mask, "review_id"].map(date_series)
    else:
        # Fallback: assign by position (same order as raw file)
        dates_arr = date_df["parsed_date"].values
        idx = master.index[mask]
        n = min(len(idx), len(dates_arr))
        master.loc[idx[:n], "review_date"] = dates_arr[:n]

# Recompute year
master["review_date"] = pd.to_datetime(master["review_date"], errors="coerce")
master["year"] = master["review_date"].dt.year.astype("Int64")

remaining_null = master["year"].isna().sum()
valid_companies = master.dropna(subset=["year"])["company_name"].nunique()
print(f"  Remaining null years: {remaining_null:,}")
print(f"  Companies with valid dates: {valid_companies}")

master.to_parquet(MASTER, index=False)
print(f"  Saved: {MASTER}")

# ── 4. Patch doc_topic_proportions.parquet ────────────────────────────────────
print("\nPatching doc_topic_proportions.parquet...")

props = pd.read_parquet(PROPS)
print(f"  Rows: {len(props):,}  |  Companies: {props['company_name'].nunique()}")

for company, date_df in company_date_map.items():
    mask = props["company_name"] == company

    if "review_id" in props.columns and "review_id" in date_df.columns:
        date_series_p = (
            date_df.drop_duplicates(subset=["review_id"])
            .set_index("review_id")["parsed_date"]
        )
        props.loc[mask, "review_date"] = props.loc[mask, "review_id"].map(date_series_p)
    else:
        dates_arr = date_df["parsed_date"].values
        idx = props.index[mask]
        n = min(len(idx), len(dates_arr))
        props.loc[idx[:n], "review_date"] = dates_arr[:n]

props["review_date"] = pd.to_datetime(props["review_date"], errors="coerce")
props["year"] = props["review_date"].dt.year.astype("Int64")

remaining_null_props = props["year"].isna().sum()
valid_companies_props = props.dropna(subset=["year"])["company_name"].nunique()
print(f"  Remaining null years: {remaining_null_props:,}")
print(f"  Companies with valid dates: {valid_companies_props}")

props.to_parquet(PROPS, index=False)
print(f"  Saved: {PROPS}")

print("\n" + "=" * 70)
print("PATCH COMPLETE -- now re-run temporal_test.py")
print("=" * 70)
