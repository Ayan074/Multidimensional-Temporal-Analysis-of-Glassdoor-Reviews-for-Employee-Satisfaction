"""
H2 — Merge all qualifying company Excel files into one master dataset.
Filters: >= 500 reviews per company.
Removes: 7 duplicate review IDs.
Validates: dates, adds year column.
Output: master_dataset.parquet + master_dataset.csv
"""
import warnings
import json
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

RAW_DIR = Path(r"D:\Employee_Branding\research\data\raw")
OUT_DIR = Path(r"D:\Employee_Branding\research\data\intermediate")
RESULTS_DIR = Path(r"D:\Employee_Branding\research\results\data_quality")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MIN_REVIEWS = 500

print("=" * 70)
print("H2 — MERGE MASTER DATASET")
print("=" * 70)

# Step 1: Read all files
files = sorted(RAW_DIR.glob("*.xlsx"))
print(f"\nFound {len(files)} Excel files")

all_dfs = []
excluded = []
included = []

for idx, fpath in enumerate(files, 1):
    df = pd.read_excel(fpath, engine="openpyxl")
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    
    n = len(df)
    company = df["company_name"].dropna().iloc[0] if "company_name" in df.columns and df["company_name"].notna().any() else fpath.stem
    
    if n < MIN_REVIEWS:
        excluded.append({"company": company, "file": fpath.name, "reviews": n})
        print(f"  [{idx:>3}] EXCLUDED  {company:<45} {n:>6} reviews (< {MIN_REVIEWS})")
    else:
        included.append({"company": company, "file": fpath.name, "reviews": n})
        all_dfs.append(df)
        print(f"  [{idx:>3}] INCLUDED  {company:<45} {n:>6} reviews")

print(f"\nIncluded: {len(included)} companies")
print(f"Excluded: {len(excluded)} companies")

# Step 2: Concatenate
print("\nMerging...")
master = pd.concat(all_dfs, ignore_index=True)
print(f"  Raw merged: {len(master):,} rows")

# Step 3: Remove duplicate review IDs
before = len(master)
master = master.drop_duplicates(subset=["review_id"], keep="first")
after = len(master)
dups_removed = before - after
print(f"  Duplicates removed: {dups_removed}")
print(f"  After dedup: {after:,} rows")

# Step 4: Parse and validate dates
# Two date formats exist in the raw files:
#   ISO format  : '2026-08-24'   (66 companies)
#   Day-first   : '24 Jul 2026'  (21 companies)
# Using dayfirst=True + format='mixed' handles both.
master["review_date"] = pd.to_datetime(
    master["review_date"], dayfirst=True, format="mixed", errors="coerce"
)
invalid_dates = master["review_date"].isna().sum()
print(f"  Invalid/missing dates: {invalid_dates}")

# Add year column
master["year"] = master["review_date"].dt.year.astype("Int64")

# Step 5: Summary stats
print(f"\n{'=' * 70}")
print(f"MASTER DATASET SUMMARY")
print(f"{'=' * 70}")
print(f"  Companies:       {master['company_name'].nunique()}")
print(f"  Total reviews:   {len(master):,}")
print(f"  Date range:      {master['review_date'].min()} to {master['review_date'].max()}")
print(f"  Year range:      {master['year'].min()} to {master['year'].max()}")
print(f"  Columns:         {len(master.columns)}")

# Year distribution
print(f"\n  YEARLY DISTRIBUTION:")
yearly = master.groupby("year").size()
for y, cnt in yearly.items():
    print(f"    {y}: {cnt:>7,}")

# Company size distribution
sizes = master.groupby("company_name").size().sort_values(ascending=False)
print(f"\n  COMPANY SIZE (top 10):")
for comp, cnt in sizes.head(10).items():
    print(f"    {comp:<40} {cnt:>7,}")
print(f"  ...")
print(f"    {'(smallest)':<40} {sizes.min():>7,}")

# Step 6: Save
out_parquet = OUT_DIR / "master_dataset.parquet"
out_csv = OUT_DIR / "master_dataset.csv"

master.to_parquet(out_parquet, index=False)
print(f"\n  Saved: {out_parquet}")
print(f"         ({out_parquet.stat().st_size / 1024 / 1024:.1f} MB)")

master.to_csv(out_csv, index=False)
print(f"  Saved: {out_csv}")
print(f"         ({out_csv.stat().st_size / 1024 / 1024:.1f} MB)")

# Save merge log
merge_log = {
    "timestamp": datetime.now().isoformat(),
    "min_reviews_threshold": MIN_REVIEWS,
    "companies_included": len(included),
    "companies_excluded": len(excluded),
    "total_reviews": len(master),
    "duplicates_removed": dups_removed,
    "invalid_dates": int(invalid_dates),
    "included": included,
    "excluded": excluded
}
log_path = RESULTS_DIR / "merge_log.json"
with open(log_path, "w", encoding="utf-8") as f:
    json.dump(merge_log, f, indent=2, ensure_ascii=False, default=str)
print(f"  Saved: {log_path}")

print(f"\n  H2 COMPLETE.")
