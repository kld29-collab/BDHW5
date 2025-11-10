#!/usr/bin/env python3
import csv
import re
from math import isnan

logit_path = 'logit_summary.txt'
econ_path = 'economic_importance.csv'
backup_path = 'economic_importance_raw_backup.csv'

# Read p-values from logit summary
pvals = {}
with open(logit_path, 'r') as f:
    for line in f:
        # match lines that start with variable name followed by numeric columns
        m = re.match(r"^\s*([A-Za-z0-9_]+)\s+([-0-9.Ee]+)\s+([-0-9.Ee]+)\s+([-0-9.Ee]+)\s+([-0-9.Ee]+)", line)
        if m:
            var = m.group(1)
            try:
                p = float(m.group(5))
            except:
                p = None
            pvals[var] = p

# Read existing economic importance
rows = []
with open(econ_path, newline='') as f:
    reader = csv.DictReader(f)
    for r in reader:
        var = r.get('variable') or r.get('Variable')
        try:
            mfx = float(r.get('ame') or r.get('mfx') or '')
        except:
            mfx = None
        try:
            delta = float(r.get('normalized_delta_prob') or r.get('delta_prob') or r.get('DeltaProb') or '')
        except:
            delta = None
        pv = pvals.get(var)
        rows.append({'Predictor': var, 'mfx': mfx, 'p_value': pv, 'DeltaProb': delta})

# Sort by absolute DeltaProb descending (None -> last)
rows.sort(key=lambda r: (-(abs(r['DeltaProb']) if r['DeltaProb'] is not None else -1)))

# Back up original
import shutil
shutil.copyfile(econ_path, backup_path)

# Write new formatted CSV (rounded)
out_path = econ_path
with open(out_path, 'w', newline='') as f:
    fieldnames = ['Predictor', 'mfx', 'p_value', 'DeltaProb']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in rows:
        mfx = ('{:.3f}'.format(r['mfx'])) if (r['mfx'] is not None) else ''
        pv = ''
        if r['p_value'] is not None:
            # cap display at 3 decimals
            pv = '{:.3f}'.format(r['p_value'])
        dp = ('{:.3f}'.format(r['DeltaProb'])) if (r['DeltaProb'] is not None) else ''
        writer.writerow({'Predictor': r['Predictor'], 'mfx': mfx, 'p_value': pv, 'DeltaProb': dp})

print('Wrote formatted economic importance to', out_path)
print('Backup saved to', backup_path)
