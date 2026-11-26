"""Diagnose which companies are missing from temporal analysis."""
import pandas as pd

master = pd.read_parquet(r"D:\Employee_Branding\research\data\intermediate\master_dataset.parquet")
master["year"] = pd.to_numeric(master["year"], errors="coerce")
master_companies = set(master["company_name"].unique())
print(f"Master companies: {len(master_companies)}")

props = pd.read_parquet(r"D:\Employee_Branding\research\results\lda\doc_topic_proportions.parquet")
print(f"Props columns: {list(props.columns)}")
print(f"Year dtype in props: {props['year'].dtype if 'year' in props.columns else 'NO YEAR COL'}")
print(f"Sample year values: {props['year'].dropna().unique()[:10] if 'year' in props.columns else 'N/A'}")

props["year"] = pd.to_numeric(props["year"], errors="coerce")
props_valid = props.dropna(subset=["year"])
props_companies = set(props_valid["company_name"].unique())
print(f"\nProps companies with valid dates: {len(props_companies)}")
print(f"Props companies total (any): {props['company_name'].nunique()}")

missing = master_companies - props_companies
print(f"\nMissing {len(missing)} companies:")
for c in sorted(missing):
    all_docs = props[props["company_name"] == c]
    valid_docs = props_valid[props_valid["company_name"] == c]
    master_c = master[master["company_name"] == c]
    null_count = int(master_c["year"].isna().sum())
    total = len(master_c)
    print(f"  {c}:")
    print(f"    props: {len(all_docs)} total, {len(valid_docs)} with valid year")
    print(f"    master: {total} rows, {null_count} null years ({100*null_count/total:.1f}%)")
    if len(all_docs) > 0:
        print(f"    year sample in props: {all_docs['year'].unique()[:5]}")
