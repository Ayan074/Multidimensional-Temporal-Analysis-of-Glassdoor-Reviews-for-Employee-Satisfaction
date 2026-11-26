"""Collect all numerical results for the report."""
import json
import pandas as pd

with open(r"D:\Employee_Branding\research\results\statistics\hypothesis_test_results.json") as f:
    h6 = json.load(f)
with open(r"D:\Employee_Branding\research\results\statistics\rating_trend_results.json") as f:
    h7 = json.load(f)
with open(r"D:\Employee_Branding\research\results\robustness\robustness_results.json") as f:
    h8 = json.load(f)
with open(r"D:\Employee_Branding\research\results\lda\topic_classification.json") as f:
    tc = json.load(f)
with open(r"D:\Employee_Branding\research\results\lda\coherence_scores.json") as f:
    coh = json.load(f)

pm  = pd.read_csv(r"D:\Employee_Branding\research\results\temporal\culture_topic_yearly_means.csv")
freq = pd.read_csv(r"D:\Employee_Branding\research\results\statistics\topic_frequency.csv")

pa = h6["primary_analysis"]
print("=== PRIMARY ===")
print(f"coef        = {pa['coef_per_period']}")
print(f"se          = {pa['se']}")
print(f"t           = {pa['t_stat']}")
print(f"p           = {pa['p_value']:.4e}")
print(f"ci_low      = {pa['ci_95_low']}")
print(f"ci_high     = {pa['ci_95_high']}")
print(f"r2          = {pa['r_squared']}")
print(f"n           = {pa['n_obs']}")
print(f"total_chg   = {pa['estimated_change_15_steps']}")

baseline = float(pm[pm["period"] == "2008-2011"]["culture_total"].values[0])
latest   = float(pm[pm["period"] == "2026"]["culture_total"].values[0])
rel_chg  = (latest - baseline) / baseline * 100
print(f"baseline    = {baseline:.4f}")
print(f"latest_2026 = {latest:.4f}")
print(f"rel_change  = {rel_chg:.1f}%")

print("\n=== SECONDARY TOPICS ===")
for t in h6["secondary_analysis"]["topic_results"]:
    print(f"T{t['topic_id']:2} {t['label']:38} coef={t['coef']:+.5f}  p={t['p_value']:.3e}  bh={t['bh_significant']}")

print("\n=== RATING TRENDS ===")
for r in h7["results"]:
    print(f"{r['label']:35}  coef={r['coef_per_period']:+.4f}  p={r['p_value']:.4e}  sig={r['significant']}")

print("\n=== ROBUSTNESS ===")
if isinstance(h8, list):
    for c in h8:
        print(c)
else:
    print(h8)

print("\n=== COHERENCE ===")
if isinstance(coh, list):
    for x in coh[:5]:
        print(x)
else:
    print(list(coh.items())[:5])

print("\n=== TOPIC FREQ culture ===")
cf = freq[freq["is_culture"] == True].sort_values("weighted_pct", ascending=False)
for _, r in cf.iterrows():
    b = float(pm[pm["period"] == "2008-2011"][r["topic_col"]].values[0])
    l = float(pm[pm["period"] == "2026"][r["topic_col"]].values[0])
    rel = (l - b) / b * 100
    print(f"{r['label']:38}  dom={r['dominant_count']:>7,}  wtd%={r['weighted_pct']:.1f}%  rel={rel:+.0f}%")

print("\n=== MASTER DATASET STATS ===")
master = pd.read_parquet(r"D:\Employee_Branding\research\data\intermediate\master_dataset.parquet")
print(f"total_reviews    = {len(master):,}")
print(f"companies        = {master['company_name'].nunique()}")
print(f"dated_reviews    = {int(master['year'].notna().sum()):,}")
print(f"mean_overall_rat = {master['overall_rating'].mean():.3f}")
sizes = master.groupby("company_name").size()
print(f"min_co_reviews   = {int(sizes.min())}")
print(f"max_co_reviews   = {int(sizes.max())}")
print(f"mean_co_reviews  = {int(sizes.mean())}")
