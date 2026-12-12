"""
Cycle 21 invariant: non-sinusoidal driver robustness.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from c21_module_driver import run_sweep, DEFAULT

OUT = 'world_c_results/cycle21_driver_robustness'
os.makedirs(OUT, exist_ok=True)

param_grid = {
    'sigma_w': [0.1, 0.35, 0.6],
    'driver': ['sin', 'square'],
}
base = dict(DEFAULT)
base['rho'] = 0.0
base['sigma_e'] = 0.4
base['c_move'] = 0.3
base['c_plast'] = 0.1
base['generations'] = 80
base['burn_in'] = 10
base['K'] = 80
base['A'] = 0.75
base['f'] = 1/90.0

print('Running driver-shape robustness sweep...')
df = run_sweep(param_grid, replicates=4, n_workers=4)
df.to_csv(os.path.join(OUT, 'raw_results.csv'), index=False)

def stats(sub):
    X = sub[['sigma_w']].values
    y = sub['spatial_ratio'].values
    m = LinearRegression().fit(X, y)
    yp = m.predict(X)
    R2 = 1 - np.sum((y-yp)**2)/np.sum((y-y.mean())**2) if np.std(y)>0 else 0.0
    return dict(coef=float(m.coef_[0]), intercept=float(m.intercept_), R2=float(R2), N=len(sub))

results = []
for driver, grp in df.groupby('driver'):
    r = stats(grp)
    r['driver'] = driver
    results.append(r)
rdf = pd.DataFrame(results)
rdf = rdf[['driver','coef','intercept','R2','N']]
rdf.to_csv(os.path.join(OUT, 'by_driver.csv'), index=False)

fig, ax = plt.subplots(figsize=(6,4))
summary = df.groupby(['sigma_w','driver'])['spatial_ratio'].agg(['mean','std','count']).reset_index()
for driver in sorted(df['driver'].unique()):
    ss = summary[summary['driver']==driver].sort_values('sigma_w')
    ax.errorbar(ss['sigma_w'], ss['mean'], yerr=ss['std']/np.sqrt(ss['count']), marker='o', label=f'driver={driver}')
ax.set_xlabel('σw')
ax.set_ylabel('spatial share S_space')
ax.legend()
ax.set_title('Geometry-allocation invariant vs driver shape')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'driver_robustness.png'), dpi=150)
plt.close(fig)

rows = []
for r in results:
    rows.append(f"- driver={r['driver']}: coef={r['coef']:.4f}, R²={r['R2']:.4f}, N={r['N']}")
report = "# Cycle 21 driver-shape robustness\n\nLinear model S_space ~ σw for each driver shape:\n\n" + "\n".join(rows)
report += "\n\nInterpretation: A positive σw coefficient across qualitatively different periodic drivers suggests the geometry-allocation invariant is not an artifact of sinusoidal structure.\n"
with open(os.path.join(OUT, 'REPORT.md'), 'w') as f:
    f.write(report)
print(report)
print('Saved to', OUT)
