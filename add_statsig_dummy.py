#!/usr/bin/env python3
import csv

econ_path = 'economic_importance.csv'
backup_path = 'economic_importance_raw_backup.csv'

# Read is_dummy from backup
is_dummy = {}
with open(backup_path, newline='') as f:
    reader = csv.DictReader(f)
    for r in reader:
        var = r.get('variable')
        val = r.get('is_dummy')
        if var:
            is_dummy[var] = val

# Read current econ file and augment
rows = []
with open(econ_path, newline='') as f:
    reader = csv.DictReader(f)
    for r in reader:
        pred = r.get('Predictor')
        pval = r.get('p_value')
        # determine stat sig
        stat_sig = ''
        try:
            if pval != '' and float(pval) < 0.05:
                stat_sig = 'Yes'
            else:
                stat_sig = 'No'
        except:
            stat_sig = ''
        dummy = is_dummy.get(pred, '')
        rows.append({'Predictor': pred, 'mfx': r.get('mfx'), 'p_value': pval, 'DeltaProb': r.get('DeltaProb'), 'is_dummy': dummy, 'stat_sig': stat_sig})

# Write back (overwrite)
fieldnames = ['Predictor','mfx','p_value','DeltaProb','is_dummy','stat_sig']
with open(econ_path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)

print('Updated', econ_path)
