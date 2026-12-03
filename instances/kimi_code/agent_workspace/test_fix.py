import sys
sys.path.insert(0, '.')
from c21_worldc_reduced import simulate, DEFAULT
import pandas as pd

# quick 2x3 test with few replicates
sigma_ws = [0.1, 0.35, 0.6]
rhos = [-0.7, 0.0, 0.7]
c_plasts = [0.04, 0.2]
rows = []
for sw in sigma_ws:
    for rho in rhos:
        for cp in c_plasts:
            for rep in range(3):
                p = dict(DEFAULT)
                p.update({'sigma_w': sw, 'rho': rho, 'c_plast': cp,
                          'generations': 50, 'burn_in': 5,
                          'seed': 10000 + hash((sw, rho, cp, rep)) % 90000})
                r = simulate(p)
                if r:
                    rows.append({
                        'sigma_w': sw, 'rho': rho, 'c_plast': cp,
                        'spatial_share': r['spatial_ratio'],
                        'alpha': r.get('alpha'),
                        'beta': r.get('beta'),
                        'h0': r.get('h0'),
                        'hb': r.get('hb'),
                        'final_N': r['final_N']
                    })
df = pd.DataFrame(rows)
print(df.groupby(['sigma_w','rho'])['spatial_share'].agg(['mean','std','min','max']).round(4))
print('\nOverall correlation:')
print(df[['sigma_w','rho','c_plast','spatial_share']].corr()['spatial_share'].round(3))
df.to_csv('test_fix.csv', index=False)
