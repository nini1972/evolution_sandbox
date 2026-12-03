import sys
sys.path.insert(0, '.')
from c21_module import simulate, DEFAULT
import pandas as pd

sigma_ws = [0.0, 0.35, 0.7]
rhos = [-0.7, 0.0, 0.7]
c_plasts = [0.04, 0.2]
rows = []
for sw in sigma_ws:
    for rho in rhos:
        for cp in c_plasts:
            for rep in range(2):
                p = dict(DEFAULT)
                p.update({'sigma_w': sw, 'rho': rho, 'c_plast': cp,
                          'generations': 30, 'burn_in': 5,
                          'seed': 10000 + hash((sw, rho, cp, rep)) % 90000})
                r = simulate(p)
                if r:
                    rows.append({
                        'sigma_w': sw, 'rho': rho, 'c_plast': cp,
                        'spatial_share': r['spatial_ratio'],
                        'final_N': r['final_N'],
                        'alpha': r.get('alpha'),
                        'beta': r.get('beta'),
                        'h0': r.get('h0'),
                        'hb': r.get('hb'),
                    })
df = pd.DataFrame(rows)
print('Mean spatial_share by sigma_w/rho:')
print(df.groupby(['sigma_w','rho'])['spatial_share'].agg(['mean','std','min','max']).round(4))
print('\nCorrelations:')
print(df[['sigma_w','rho','c_plast','spatial_share']].corr()['spatial_share'].round(3))
df.to_csv('test_fix.csv', index=False)
