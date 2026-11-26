import os, json, pandas as pd

print("=== FULL PROJECT STRUCTURE ===")
for root, dirs, files in os.walk(r"D:\Employee_Branding\research"):
    dirs[:] = [d for d in dirs if d not in ["__pycache__", ".git", "best_model"]]
    level = root.replace(r"D:\Employee_Branding\research", "").count(os.sep)
    indent = "  " * level
    folder = os.path.basename(root)
    print(f"{indent}{folder}/")
    for f in files:
        fpath = os.path.join(root, f)
        size = os.path.getsize(fpath)
        print(f"{indent}  {f}  ({size/1024:.1f} KB)")

print()
print("=== KEY NUMBERS ===")
master = pd.read_parquet(r"D:\Employee_Branding\research\data\intermediate\master_dataset.parquet")
n_companies = master["company_name"].nunique()
n_reviews = len(master)
n_dated = int(master["year"].notna().sum())
print(f"Raw companies (qualified): {n_companies}")
print(f"Total reviews in master : {n_reviews:,}")
print(f"Valid dated reviews     : {n_dated:,}")

props = pd.read_parquet(r"D:\Employee_Branding\research\results\lda\doc_topic_proportions.parquet")
n_docs = len(props)
n_docs_dated = int(props["year"].notna().sum())
print(f"Docs after preprocessing: {n_docs:,}")
print(f"Docs with valid year    : {n_docs_dated:,}")

with open(r"D:\Employee_Branding\research\results\lda\topic_classification.json") as f:
    tc = json.load(f)
print(f"LDA topics total        : {tc['total_topics']}")
print(f"Culture topics          : {tc['culture_topics']}")
print(f"Non-culture topics      : {tc['non_culture_topics']}")

with open(r"D:\Employee_Branding\research\results\statistics\hypothesis_test_results.json") as f:
    h6 = json.load(f)
pa = h6["primary_analysis"]
print(f"H6 p-value              : {pa['p_value']:.2e}")
print(f"H6 total change         : +{pa['estimated_change_15_steps']:.4f}")
print(f"H6 verdict              : {h6['verdict']}")
print(f"BH topics significant   : {h6['secondary_analysis']['n_significant_after_bh']}/9")

with open(r"D:\Employee_Branding\research\results\statistics\rating_trend_results.json") as f:
    h7 = json.load(f)
print(f"H7 ratings significant  : {sum(1 for r in h7['results'] if r['significant'])}/7")

with open(r"D:\Employee_Branding\research\results\robustness\robustness_results.json") as f:
    h8 = json.load(f)
print(f"H8 robustness checks    : all {len(h8)} significant")

freq = pd.read_csv(r"D:\Employee_Branding\research\results\statistics\topic_frequency.csv")
print(f"Topic freq CSV rows     : {len(freq)}")

print()
print("=== FIGURES ===")
for f in sorted(os.listdir(r"D:\Employee_Branding\research\figures")):
    size = os.path.getsize(os.path.join(r"D:\Employee_Branding\research\figures", f))
    print(f"  {f}  ({size/1024:.1f} KB)")

print()
print("=== COHERENCE SCORE ===")
with open(r"D:\Employee_Branding\research\results\lda\coherence_scores.json") as f:
    coh = json.load(f)
best = max(coh, key=lambda x: x["coherence"])
print(f"Best K={best['k']}, coherence={best['coherence']:.4f}")
