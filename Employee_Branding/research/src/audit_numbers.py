import json, pandas as pd
from pathlib import Path

RES = Path(r'D:\Employee_Branding\research\results')

with open(RES/'statistics'/'hypothesis_test_results.json') as f: h6=json.load(f)
with open(RES/'statistics'/'rating_trend_results.json') as f: h7=json.load(f)
with open(RES/'robustness'/'robustness_results.json') as f: h8=json.load(f)

pa = h6['primary_analysis']
print('=== PRIMARY REGRESSION ===')
for k,v in pa.items():
    print(k, ':', v)

print()
print('=== SECONDARY TOPICS ===')
for t in h6['secondary_analysis']['topic_results']:
    tid = t['topic_id']
    lab = t['label'][:28]
    c = t['coef']
    p = t['p_value']
    bh = t['bh_significant']
    d = t['direction']
    se = t.get('se', 'N/A')
    ci_low = t.get('ci_low', 'N/A')
    ci_high = t.get('ci_high', 'N/A')
    bh_p = t.get('bh_p_value', t.get('bh_adjusted_p', 'N/A'))
    print(f'T{tid} {lab}: coef={c:+.6f} se={se} p={p:.4e} bh_p={bh_p} BH={bh} dir={d}')
    if ci_low != 'N/A':
        print(f'   CI=[{ci_low:.6f},{ci_high:.6f}]')

print()
print('=== ALL TOPIC KEYS ===')
print(list(h6['secondary_analysis']['topic_results'][0].keys()))

print()
print('=== ROBUSTNESS ===')
for k,v in h8.items():
    print(k, ':', v)

print()
print('=== RATING TREND ===')
print(h7)

print()
print('=== H6 TOP-LEVEL KEYS ===')
print(list(h6.keys()))
print('secondary keys:', list(h6['secondary_analysis'].keys()))
