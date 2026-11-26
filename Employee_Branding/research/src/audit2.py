import json
from pathlib import Path
RES = Path(r'D:\Employee_Branding\research\results')
with open(RES/'statistics'/'hypothesis_test_results.json') as f: h6=json.load(f)

print('period_definition:', h6['period_definition'])
print('n_documents:', h6['n_documents'])
print('n_companies:', h6['n_companies'])
print('n_culture_topics:', h6['n_culture_topics'])
print('verdict:', h6['verdict'])
print()
cp = h6['categorical_period_robustness']
print('categorical_period:', cp)
print()
topics = h6['secondary_analysis']['topic_results']
print('n_significant_after_bh:', h6['secondary_analysis']['n_significant_after_bh'])
print('n_tests:', h6['secondary_analysis']['n_tests'])
print()
print('All topic p_adjusted values:')
for t in topics:
    tid = t['topic_id']
    lab = t['label'][:25]
    raw_p = t['p_value']
    adj_p = t.get('p_adjusted', 'N/A')
    bh = t['bh_significant']
    print(f"T{tid} {lab}: raw_p={raw_p:.4e}  p_adjusted={adj_p}  BH={bh}")

# Check sample counts
print()
# robustness check: 1012194 - 995897 = baseline observations
baseline_n = 1012194
excl_2008 = 995897
diff = baseline_n - excl_2008
print(f'Diff (baseline - excl_2008_2011): {diff}  (this is reviews IN 2008-2011 period)')
print(f'Report says 12816 reviews in 2008-2011 -- discrepancy: {diff} vs 12816')
print(f'Note: 12816 may refer to DISTINCT reviews in a narrower sense or different stage')
