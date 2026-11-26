"""
Data Audit Script — reads all 100 Excel files and produces a summary report.
Read-only: does NOT modify any file.
"""
import os
import sys
import json
import warnings
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np

warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

RAW_DIR = Path(r"D:\Employee_Branding\research\data\raw")
OUT_DIR = Path(r"D:\Employee_Branding\research\results\data_quality")
OUT_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_COLS = [
    "company_name", "review_date", "overall_rating", "review_title",
    "pros", "cons", "advice_to_management", "ceo_approval",
    "business_outlook", "recommend_to_friend", "career_opportunities",
    "compensation_benefits", "culture_values", "senior_management",
    "work_life_balance", "diversity_inclusion", "reviewer_job_title",
    "reviewer_location", "employment_status", "page_number",
    "scrape_timestamp", "review_id"
]

results = []
all_columns_seen = set()
problem_files = []

files = sorted(RAW_DIR.glob("*.xlsx"))
print(f"Found {len(files)} Excel files in {RAW_DIR}\n")
print(f"{'#':>3}  {'File':<60}  {'Rows':>6}  {'Cols':>4}  {'Dates':>12}  {'Missing%':>8}")
print("-" * 110)

for idx, fpath in enumerate(files, 1):
    fname = fpath.name
    try:
        # Try reading the first sheet
        df = pd.read_excel(fpath, engine="openpyxl")
        
        # Normalize column names
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        all_columns_seen.update(df.columns.tolist())
        
        n_rows = len(df)
        n_cols = len(df.columns)
        
        # Date parsing
        date_col = None
        for candidate in ["review_date", "date", "review_datetime"]:
            if candidate in df.columns:
                date_col = candidate
                break
        
        min_date = max_date = None
        n_valid_dates = 0
        n_missing_dates = 0
        if date_col:
            dates = pd.to_datetime(df[date_col], errors="coerce")
            n_valid_dates = dates.notna().sum()
            n_missing_dates = dates.isna().sum()
            if n_valid_dates > 0:
                min_date = dates.min().strftime("%Y-%m-%d")
                max_date = dates.max().strftime("%Y-%m-%d")
        
        # Review ID duplicates
        id_col = None
        for candidate in ["review_id", "reviewid", "id"]:
            if candidate in df.columns:
                id_col = candidate
                break
        
        n_dup_ids = 0
        if id_col:
            n_dup_ids = df[id_col].dropna().duplicated().sum()
        
        # Missing values for key text fields
        text_fields = ["review_title", "pros", "cons", "advice_to_management"]
        text_missing = {}
        for tf in text_fields:
            if tf in df.columns:
                text_missing[tf] = int(df[tf].isna().sum())
            else:
                text_missing[tf] = -1  # column not found
        
        # Missing values for rating fields
        rating_fields = ["overall_rating", "career_opportunities", "compensation_benefits",
                         "culture_values", "senior_management", "work_life_balance",
                         "diversity_inclusion"]
        rating_missing = {}
        for rf in rating_fields:
            if rf in df.columns:
                rating_missing[rf] = int(df[rf].isna().sum())
            else:
                rating_missing[rf] = -1
        
        # Overall missing percentage
        total_cells = n_rows * n_cols
        total_missing = int(df.isna().sum().sum())
        missing_pct = round(total_missing / total_cells * 100, 1) if total_cells > 0 else 0
        
        # Company name
        company_name = ""
        if "company_name" in df.columns:
            company_name = str(df["company_name"].dropna().iloc[0]) if df["company_name"].notna().any() else ""
        
        # Columns present/missing from expected
        cols_present = [c for c in EXPECTED_COLS if c in df.columns]
        cols_missing = [c for c in EXPECTED_COLS if c not in df.columns]
        extra_cols = [c for c in df.columns if c not in EXPECTED_COLS]
        
        date_range_str = f"{min_date or '?'} to {max_date or '?'}" if date_col else "no_date_col"
        
        print(f"{idx:>3}  {fname:<60}  {n_rows:>6}  {n_cols:>4}  {date_range_str:>12}  {missing_pct:>7}%")
        
        results.append({
            "file": fname,
            "company_name": company_name,
            "rows": n_rows,
            "columns": n_cols,
            "column_list": list(df.columns),
            "date_column": date_col,
            "valid_dates": int(n_valid_dates),
            "missing_dates": int(n_missing_dates),
            "min_date": min_date,
            "max_date": max_date,
            "duplicate_ids": int(n_dup_ids),
            "id_column": id_col,
            "text_missing": text_missing,
            "rating_missing": rating_missing,
            "missing_pct": missing_pct,
            "expected_cols_present": cols_present,
            "expected_cols_missing": cols_missing,
            "extra_cols": extra_cols
        })
        
    except Exception as e:
        print(f"{idx:>3}  {fname:<60}  ERROR: {e}")
        problem_files.append({"file": fname, "error": str(e)})

# Summary statistics
print("\n" + "=" * 110)
total_rows = sum(r["rows"] for r in results)
total_dups = sum(r["duplicate_ids"] for r in results)
companies_with_date = sum(1 for r in results if r["date_column"])
print(f"\nSUMMARY:")
print(f"  Files successfully read:  {len(results)}")
print(f"  Files with errors:        {len(problem_files)}")
print(f"  Total reviews:            {total_rows:,}")
print(f"  Total duplicate IDs:      {total_dups:,}")
print(f"  Files with date column:   {companies_with_date}")

# Yearly review counts (across all files)
print(f"\n  YEARLY REVIEW VOLUME (all companies combined):")
yearly = {}
for r in results:
    if r["date_column"] and r["min_date"]:
        fpath = RAW_DIR / r["file"]
        df = pd.read_excel(fpath, engine="openpyxl")
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        dates = pd.to_datetime(df[r["date_column"]], errors="coerce")
        years = dates.dt.year.dropna().astype(int)
        for y, cnt in years.value_counts().items():
            yearly[y] = yearly.get(y, 0) + cnt

for y in sorted(yearly.keys()):
    print(f"    {y}: {yearly[y]:>7,}")

# Save detailed JSON
out_json = OUT_DIR / "data_audit_report.json"
report = {
    "audit_timestamp": datetime.now().isoformat(),
    "total_files": len(files),
    "files_ok": len(results),
    "files_error": len(problem_files),
    "total_reviews": total_rows,
    "total_duplicate_ids": total_dups,
    "yearly_volume": {str(k): v for k, v in sorted(yearly.items())},
    "all_columns_seen": sorted(all_columns_seen),
    "companies": results,
    "problem_files": problem_files
}
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2, ensure_ascii=False, default=str)

print(f"\n  Detailed report saved: {out_json}")
print("  AUDIT COMPLETE.")
