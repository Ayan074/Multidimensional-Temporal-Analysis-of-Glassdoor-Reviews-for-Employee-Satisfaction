import json

with open(r"D:\Employee_Branding\research\results\data_quality\data_audit_report.json", encoding="utf-8") as f:
    r = json.load(f)

# Company size distribution
rows_list = sorted([c["rows"] for c in r["companies"]])
print("=== COMPANY SIZE DISTRIBUTION ===")
print(f"  Min: {rows_list[0]}  Max: {rows_list[-1]}  Median: {rows_list[len(rows_list)//2]}")
print(f"  < 100 reviews: {sum(1 for x in rows_list if x < 100)}")
print(f"  < 500 reviews: {sum(1 for x in rows_list if x < 500)}")
print(f"  < 1000 reviews: {sum(1 for x in rows_list if x < 1000)}")
print(f"  1000-10000: {sum(1 for x in rows_list if 1000 <= x < 10000)}")
print(f"  10000+: {sum(1 for x in rows_list if x >= 10000)}")

# Smallest companies
print("\n=== SMALLEST COMPANIES (< 500 reviews) ===")
small = sorted([c for c in r["companies"] if c["rows"] < 500], key=lambda x: x["rows"])
for c in small:
    fn = c["file"]
    rw = c["rows"]
    print(f"  {fn:<60} {rw:>5} rows")

# Largest companies
print("\n=== LARGEST COMPANIES (> 20000 reviews) ===")
big = sorted([c for c in r["companies"] if c["rows"] > 20000], key=lambda x: -x["rows"])
for c in big:
    fn = c["file"]
    rw = c["rows"]
    print(f"  {fn:<60} {rw:>6} rows")

# Schema consistency
print("\n=== SCHEMA ISSUES ===")
schema_issues = 0
for c in r["companies"]:
    if c["expected_cols_missing"]:
        print(f"  {c['file']}: missing cols: {c['expected_cols_missing']}")
        schema_issues += 1
    if c["extra_cols"]:
        print(f"  {c['file']}: extra cols: {c['extra_cols']}")
        schema_issues += 1
if schema_issues == 0:
    print("  All 100 files have the expected 22-column schema. No issues.")

# Missing text fields
print("\n=== TEXT FIELD AVAILABILITY (across all companies) ===")
fields = ["review_title", "pros", "cons", "advice_to_management"]
for f in fields:
    missing_counts = [c["text_missing"].get(f, -1) for c in r["companies"]]
    not_found = sum(1 for x in missing_counts if x == -1)
    has_col = [x for x in missing_counts if x >= 0]
    total_missing = sum(has_col)
    total_rows = sum(c["rows"] for c in r["companies"] if c["text_missing"].get(f, -1) >= 0)
    pct = round(total_missing / total_rows * 100, 1) if total_rows > 0 else 0
    print(f"  {f:<25} not_in_schema: {not_found}  missing_values: {total_missing:>7} ({pct}%)")

# Missing rating fields
print("\n=== RATING FIELD AVAILABILITY (across all companies) ===")
rfields = ["overall_rating", "culture_values", "career_opportunities",
           "compensation_benefits", "senior_management", "work_life_balance",
           "diversity_inclusion"]
for f in rfields:
    missing_counts = [c["rating_missing"].get(f, -1) for c in r["companies"]]
    not_found = sum(1 for x in missing_counts if x == -1)
    has_col = [x for x in missing_counts if x >= 0]
    total_missing = sum(has_col)
    total_rows = sum(c["rows"] for c in r["companies"] if c["rating_missing"].get(f, -1) >= 0)
    pct = round(total_missing / total_rows * 100, 1) if total_rows > 0 else 0
    print(f"  {f:<25} not_in_schema: {not_found}  missing_values: {total_missing:>7} ({pct}%)")

# Duplicate IDs
print("\n=== DUPLICATE IDs ===")
dup_count = 0
for c in r["companies"]:
    if c["duplicate_ids"] > 0:
        print(f"  {c['file']}: {c['duplicate_ids']} duplicate review IDs")
        dup_count += 1
if dup_count == 0:
    print("  No duplicates found in any file.")
else:
    total_dups = sum(c["duplicate_ids"] for c in r["companies"])
    print(f"  Total: {total_dups} duplicates across {dup_count} files")

# Top-5 highest missing % files
print("\n=== FILES WITH HIGHEST OVERALL MISSING % ===")
by_missing = sorted(r["companies"], key=lambda x: -x["missing_pct"])
for c in by_missing[:8]:
    fn = c["file"]
    mp = c["missing_pct"]
    rw = c["rows"]
    print(f"  {fn:<60} {mp:>5}%  ({rw} rows)")
