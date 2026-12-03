import sys
sys.path.insert(0, '.')
from c21_module import simulate, DEFAULT
import pandas as pd

# minimal grid for a fast sanity check
sigma_ws = [0.0, 0.35, 0.7]
rhos = [-0.7, 0.0, 0.7]
c_plasts = [0.04]
rows = []
for sw in sigma_ws:
    for rho in rhos:
        for cp in c_plasts:
            p = dict(DEFAULT)
            p.update({'sigma_w': sw, 'rho': rho, 'c_plast': cp,
                      'generations': 20, 'burn_in': 5,
                      'seed': 12345 + hash((sw, rho, cp)) % 10000})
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
print('Rows collected:', len(df))
print(df.round(4))
print('\nGroup means:')
print(df.groupby(['sigma_w','rho'])['spatial_share'].mean().round(4))
print('\nCorrelation with sigma_w:', df['spatial_share'].corr(df['sigma_w']).round(3))
print('Correlation with rho:', df['spatial_share'].corr(df['rho']).round(3))
df.to_csv('test_fix2.csv', index=False)
