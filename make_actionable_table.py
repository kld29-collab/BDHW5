#!/usr/bin/env python3
import csv
import math

ECO = 'economic_importance.csv'
BACKUP = 'economic_importance_raw_backup.csv'
DATA = 'cell2cell_with_calibrat.csv'
OUT = 'step4_actionable_table.csv'
TOPN = 12

# read econ importance
econ = []
with open(ECO, newline='') as f:
    r = csv.DictReader(f)
    for row in r:
        econ.append(row)

# read is_dummy and raw stats from backup into dict
backup = {}
with open(BACKUP, newline='') as f:
    r = csv.DictReader(f)
    for row in r:
        backup[row['variable']] = row

# pick top N predictors from econ file order
top = econ[:TOPN]
vars = [t['Predictor'] for t in top]

# prepare stats holder
stats = {v: {'count':0, 'mean':0.0, 'M2':0.0} for v in vars}

# read data and compute mean & sd using Welford
with open(DATA, newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        for v in vars:
            val = row.get(v)
            if val is None or val == '':
                continue
            try:
                x = float(val)
            except:
                continue
            s = stats[v]
            s['count'] += 1
            delta = x - s['mean']
            s['mean'] += delta / s['count']
            delta2 = x - s['mean']
            s['M2'] += delta * delta2

# finalize sd
for v,s in stats.items():
    if s['count'] > 1:
        s['sd'] = math.sqrt(s['M2'] / (s['count'] - 1))
    else:
        s['sd'] = 0.0

# heuristic mappings for actionability and incentives
def actionable_and_offer(var, is_dummy):
    v = var.lower()
    # default
    actionable = 'Yes' if is_dummy == 'True' or is_dummy == 'true' else 'Maybe'
    lifecycle = 'Retention'
    offer = 'Targeted retention offer (rebate/credit or service perk)'

    if 'eqp' in v or 'refurb' in v or 'newcell' in v:
        actionable = 'Yes'
        lifecycle = 'Acquisition/Retention'
        offer = 'Equipment subsidy / upgrade discount'
    if 'mou' in v or 'outcalls' in v or 'incalls' in v:
        actionable = 'Maybe'
        lifecycle = 'Retention'
        offer = 'Usage-based incentive or plan adjustment'
    if 'retcall' in v or 'retaccpt' in v:
        actionable = 'Yes'
        lifecycle = 'Retention'
        offer = 'Personalized retention call with offer'
    if 'revenue' in v or 'setprc' in v or 'changer' in v:
        actionable = 'Yes'
        lifecycle = 'Retention'
        offer = 'Plan rebate or bill credit'
    if 'children' in v or 'marry' in v or 'age' in v:
        actionable = 'Yes'
        lifecycle = 'Segmentation/Retention'
        offer = 'Demographic-targeted communication (low-cost)'
    if 'webcap' in v or 'occh' in v:
        actionable = 'Maybe'
        lifecycle = 'Product'
        offer = 'Feature trial / promotion'

    return actionable, lifecycle, offer

# build output rows
out = []
for row in top:
    pred = row['Predictor']
    mfx = row.get('mfx','')
    dp = row.get('DeltaProb','')
    # effect size -> use DeltaProb
    try:
        eff = float(dp)
    except:
        try:
            eff = float(row.get('DeltaProb') or 0.0)
        except:
            eff = 0.0
    eff_sign = '+' if eff > 0 else ('-' if eff < 0 else '0')
    b = backup.get(pred, {})
    is_dummy = b.get('is_dummy','')
    mean = stats[pred]['mean'] if pred in stats else ''
    sd = stats[pred]['sd'] if pred in stats else ''
    actionable, lifecycle, offer = actionable_and_offer(pred, is_dummy)
    out.append({
        'Predictor': pred,
        'Effect Size': f'{eff:.3f}',
        'Effect Sign': eff_sign,
        'Mean': f'{mean:.3f}' if mean!='' else '',
        'SD': f'{sd:.3f}' if sd!='' else '',
        'Actionable?': actionable,
        'Where in Cust. Lifecycle?': lifecycle,
        'Incentive/Offer': offer
    })

# write CSV
fieldnames = ['Predictor','Effect Size','Effect Sign','Mean','SD','Actionable?','Where in Cust. Lifecycle?','Incentive/Offer']
with open(OUT, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    w.writeheader()
    for r in out:
        w.writerow(r)

print('Wrote', OUT)
