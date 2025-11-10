#!/usr/bin/env python3
import csv

# Parameters (assumptions)
annual_revenue = 48 * 12  # $48/month -> annual
horizon_years = 6
discount_rate = 0.10
program_success_rate = 0.50  # given

# Read decile 1 churn rate from decile_table.csv
decile1_churn = None
with open('decile_table.csv', newline='') as f:
    reader = csv.DictReader(f)
    for r in reader:
        if r['Decile'].strip() == '1':
            decile1_churn = float(r['Churn Rate (%)']) / 100.0
            break
if decile1_churn is None:
    raise SystemExit('Decile 1 not found in decile_table.csv')

# We'll assume the churn probability in the table is the annual churn probability.
# If a customer is "saved" (i.e., intervention prevents the immediate churn),
# their future expected revenues equal the PV of an account with annual retention r = 1 - decile1_churn

r = 1.0 - decile1_churn

# Compute PV of future revenues over horizon if customer retained now
pv_retained = 0.0
for t in range(1, horizon_years + 1):
    # probability the customer produces revenue in year t after being saved now = r^(t-1)
    prob = (r ** (t - 1))
    pv_retained += annual_revenue * prob / ((1 + discount_rate) ** t)

# Expected benefit per offered customer = probability they would churn * program_success_rate * PV_retained
expected_benefit_per_offer = decile1_churn * program_success_rate * pv_retained

# If the company offers incentive only to those targeted, the maximum subsidy per offered customer to break even = expected_benefit_per_offer
# We will also compute max subsidy per *accepted* (i.e., per saved customer) which equals PV_retained (since if saved, you get full PV_retained),
# but more relevant is per-offer cost.

# Save results
out_rows = [
    ['metric','value','notes'],
    ['annual_revenue', f'{annual_revenue:.2f}', '$48/mo * 12'],
    ['decile1_churn', f'{decile1_churn:.4f}', 'observed churn rate in decile 1 (fraction)'],
    ['retention_rate_r', f'{r:.4f}', '1 - decile1_churn'],
    ['horizon_years', str(horizon_years), 'time horizon for CLV (years)'],
    ['discount_rate', f'{discount_rate:.2%}', 'annual discount rate'],
    ['program_success_rate', f'{program_success_rate:.2%}', 'fraction of would-be-churners saved by program'],
    ['pv_retained', f'{pv_retained:.2f}', 'PV of future revenue if saved now'],
    ['expected_benefit_per_offer', f'{expected_benefit_per_offer:.2f}', 'decile1_churn * success_rate * pv_retained'],
    ['max_subsidy_per_offer', f'{expected_benefit_per_offer:.2f}', 'same as expected benefit (break-even per offer)'],
    ['max_subsidy_per_saved_customer', f'{pv_retained:.2f}', 'if paying only to those saved (upper bound)']
]

with open('step4_incentive_plan.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerows(out_rows)

# Print summary
print('Decile 1 churn (annual):', decile1_churn)
print('PV of future revenue if saved (6y): ${:.2f}'.format(pv_retained))
print('Expected benefit per offered customer (at 50% success): ${:.2f}'.format(expected_benefit_per_offer))
print('Saved CSV: step4_incentive_plan.csv')
