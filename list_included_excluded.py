#!/usr/bin/env python3
import csv

sel_file = 'selected_features.csv'
data_file = 'cell2cell_with_calibrat.csv'

selected = []
with open(sel_file, newline='') as f:
    r = csv.DictReader(f)
    for row in r:
        # file has single column 'selected_features'
        # but DictReader returns dict; get first value
        val = list(row.values())[0]
        selected.append(val)

# read header from data file
with open(data_file, 'r') as f:
    header = f.readline().strip().split(',')

# exclude non-feature columns
non_features = {'customer','churn','calibrat'}
all_vars = [h for h in header if h not in non_features]

selected_set = set(selected)
all_set = set(all_vars)

included = [v for v in all_vars if v in selected_set]
excluded = [v for v in all_vars if v not in selected_set]

print(f'Total predictors in data: {len(all_vars)}')
print(f'Selected by L1 (count): {len(included)}')
print(f'Excluded (count): {len(excluded)}')
print('\nIncluded variables:')
for v in included:
    print('-', v)
print('\nExcluded variables (first 50):')
for v in excluded[:50]:
    print('-', v)

# write to file
with open('included_excluded_report.txt','w') as f:
    f.write('Included variables:\n')
    for v in included:
        f.write(v+'\n')
    f.write('\nExcluded variables:\n')
    for v in excluded:
        f.write(v+'\n')

print('\nWrote included_excluded_report.txt')
