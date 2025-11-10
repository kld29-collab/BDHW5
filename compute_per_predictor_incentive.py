#!/usr/bin/env python3
import csv
import math
import statistics

DATA = 'cell2cell_with_calibrat.csv'
OUT = 'incentive_by_predictor.csv'

predictors = ['eqpdays','mou','overage','recchrge']
# For eqpdays and overage target high (> mean+sd). For mou and recchrge target low (<= mean-sd)
high_is_target = {'eqpdays':True,'mou':False,'overage':True,'recchrge':False}

program_success_rate = 0.50
horizon_years = 6
discount_rate = 0.10

# read data header and then compute
rows = []
with open(DATA,newline='') as f:
    reader = csv.DictReader(f)
    for r in reader:
        rows.append(r)

n = len(rows)
print('Rows:', n)

# compute mean and sd for predictors and revenue
stats = {}
for p in predictors+['revenue','churn']:
    vals = []
    for r in rows:
        v = r.get(p,'')
        try:
            vals.append(float(v))
        except:
            pass
    if len(vals)>0:
        m = statistics.mean(vals)
        sd = statistics.pstdev(vals) if len(vals)>1 else 0.0
    else:
        m,sd = 0.0,0.0
    stats[p] = {'mean':m,'sd':sd,'count':len(vals)}

# function to compute PV_retained given annual_rev and churn_rate
def pv_retained_from_revenue(annual_rev, churn_rate):
    r = 1.0 - churn_rate
    pv = 0.0
    for t in range(1, horizon_years+1):
        prob = (r ** (t-1))
        pv += annual_rev * prob / ((1+discount_rate)**t)
    return pv

out_rows = []
for p in predictors:
    mean = stats[p]['mean']
    sd = stats[p]['sd']
    if high_is_target.get(p, True):
        # target values >= mean + sd
        thresh = mean + sd
        mask = lambda x: float(x.get(p,0) or 0) >= thresh
        desc = f'>= mean+1SD ({thresh:.2f})'
    else:
        thresh = mean - sd
        mask = lambda x: float(x.get(p,0) or 0) <= thresh
        desc = f'<= mean-1SD ({thresh:.2f})'

    subgroup = [r for r in rows if mask(r)]
    if len(subgroup)==0:
        churn_rate = 0.0
        mean_monthly_rev = 0.0
    else:
        churns = [float(r.get('churn') or 0) for r in subgroup]
        churn_rate = statistics.mean(churns)
        revs = [float(r.get('revenue') or 0) for r in subgroup]
        mean_monthly_rev = statistics.mean(revs) if revs else 0.0

    annual_rev = mean_monthly_rev * 12.0
    pv_ret = pv_retained_from_revenue(annual_rev, churn_rate)
    expected_benefit_per_offer = churn_rate * program_success_rate * pv_ret

    out_rows.append({
        'predictor':p,
        'target_rule':desc,
        'n_target': len(subgroup),
        'churn_rate': churn_rate,
        'mean_monthly_revenue': mean_monthly_rev,
        'annual_revenue': annual_rev,
        'pv_retained': f'{pv_ret:.2f}',
        'expected_benefit_per_offer': f'{expected_benefit_per_offer:.2f}',
        'max_subsidy_per_offer': f'{expected_benefit_per_offer:.2f}'
    })

# write CSV
fieldnames = ['predictor','target_rule','n_target','churn_rate','mean_monthly_revenue','annual_revenue','pv_retained','expected_benefit_per_offer','max_subsidy_per_offer']
with open(OUT,'w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for r in out_rows:
        writer.writerow(r)

# print results
for r in out_rows:
    print('\nPredictor:', r['predictor'])
    print(' Target rule:', r['target_rule'])
    print(' N target:', r['n_target'])
    print(' Churn rate:', '{:.3f}'.format(r['churn_rate']))
    print(' Mean monthly revenue:', '{:.2f}'.format(r['mean_monthly_revenue']))
    print(' PV_retained (6y):', r['pv_retained'])
    print(' Max subsidy per offer:', r['max_subsidy_per_offer'])

print('\nWrote', OUT)
