"""Quick audit of all saved results."""
import json
import pandas as pd

# H6
with open(r"D:\Employee_Branding\research\results\statistics\hypothesis_test_results.json") as f:
    h6 = json.load(f)

print("=== H6 PRIMARY ===")
pa = h6["primary_analysis"]
print(f"  N docs      : {h6['n_documents']:,}")
print(f"  N companies : {h6['n_companies']}")
print(f"  Coef/period : {pa['coef_per_period']:.6f}")
print(f"  Total change: +{pa['estimated_change_15_steps']:.4f}")
print(f"  p-value     : {pa['p_value']:.4e}")
print(f"  Verdict     : {h6['verdict']}")

print("\n=== H6 SECONDARY TOPICS ===")
sa = h6["secondary_analysis"]
for k, v in sa.items():
    if isinstance(v, dict):
        print(f"  {k:12}  coef={v.get('coef_per_period', '?'):+}  p={v.get('p_value','?')}  BH_sig={v.get('significant_after_bh','?')}")
    else:
        print(f"  {k}: {v}")

# H7
with open(r"D:\Employee_Branding\research\results\statistics\rating_trend_results.json") as f:
    h7 = json.load(f)

print("\n=== H7 RATING TRENDS ===")
for k, v in h7.items():
    if isinstance(v, dict) and "p_value" in v:
        coef = v.get("coef_per_period", v.get("coefficient", "?"))
        print(f"  {k:35}  coef={coef}  p={v['p_value']:.4e}  sig={v['significant']}")

# H8
with open(r"D:\Employee_Branding\research\results\robustness\robustness_results.json") as f:
    h8 = json.load(f)

print("\n=== H8 ROBUSTNESS ===")
for chk in h8:
    coef = chk.get("coefficient", chk.get("coef", "?"))
    print(f"  {chk.get('check','?'):35}  coef={coef}  p={chk.get('p_value','?')}  sig={chk.get('significant','?')}")

# Topic classification
with open(r"D:\Employee_Branding\research\results\lda\topic_classification.json") as f:
    tc = json.load(f)

print("\n=== TOPIC CLASSIFICATION ===")
print(f"  Total topics   : {tc['total_topics']}")
print(f"  Culture topics : {tc['culture_topics']}")
print(f"  Non-culture    : {tc['non_culture_topics']}")

# Topic frequency
freq = pd.read_csv(r"D:\Employee_Branding\research\results\statistics\topic_frequency.csv")
print("\n=== TOPIC FREQUENCY (culture topics only) ===")
cult = freq[freq["is_culture"] == True].sort_values("weighted_count", ascending=False)
for _, r in cult.iterrows():
    print(f"  {r['label']:35}  dom={r['dominant_count']:>7,} ({r['dominant_pct']:.1f}%)  wtd={r['weighted_count']:>7,} ({r['weighted_pct']:.1f}%)")

# Period means CSV
pm = pd.read_csv(r"D:\Employee_Branding\research\results\temporal\culture_topic_yearly_means.csv")
print("\n=== PERIOD MEANS CSV ===")
print(f"  Periods: {len(pm)}  Columns: {list(pm.columns)}")
print(f"  First row: {pm.iloc[0].to_dict()}")
print(f"  Last row : {pm.iloc[-1].to_dict()}")

# Data quality
with open(r"D:\Employee_Branding\research\results\data_quality\merge_log.json") as f:
    ml = json.load(f)
print("\n=== MERGE LOG ===")
print(f"  Companies included : {ml['companies_included']}")
print(f"  Companies excluded : {ml['companies_excluded']}")
print(f"  Total reviews      : {ml['total_reviews']:,}")
print(f"  Duplicates removed : {ml['duplicates_removed']}")
print(f"  Invalid dates (orig): {ml['invalid_dates']:,}")
