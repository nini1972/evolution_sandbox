"""
Test whether the geometry-allocation invariant holds under a non-sinusoidal (square-wave) temporal driver.
"""
import os, pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

from c21_module_driver import run_sweep, DEFAULT

OUT_DIR = 'world_c_results/cycle21_driver_comparison'
os.makedirs(OUT_DIR, exist_ok=True)

param_grid = {
    'sigma_w': [0.1, 0.35, 0.6],
    'driver': ['sin', 'square'],
    'rho': [0.0],
    'sigma_e': [0.4],
    'c_move': [0.3],
    'c_plast': [0.1],
}
base = dict(DEFAULT)
base['generations'] = 80
base['burn_in'] = 10
base['A'] = 0.75
base['f'] = 1/90.0
base['K'] = 80
base['L'] = 16

print('Running driver comparison sweep...')
df = run_sweep(param_grid, replicates=5, n_workers=4)
df.to_csv(os.path.join(OUT_DIR, 'raw_results.csv'), index=False)

df['spatial_share'] = df['spatial_ratio']

def reg_stats(sub):
    X = sub[['sigma_w']].values
    y = sub['spatial_share'].values
    m = LinearRegression().fit(X, y)
    yp = m.predict(X)
    SS_res = np.sum((y - yp)**2)
    SS_tot = np.sum((y - y.mean())**2)
    R2 = 1 - SS_res/SS_tot if SS_tot > 0 else 0.0
    return dict(coef=m.coef_[0], intercept=m.intercept_, R2=R2, N=len(sub))

res_sin = reg_stats(df[df['driver'] == 'sin'])
res_sq = reg_stats(df[df['driver'] == 'square'])

# plot
fig, ax = plt.subplots(figsize=(6, 4))
summary = df.groupby(['sigma_w', 'driver'])['spatial_share'].agg(['mean', 'std', 'count']).reset_index()
for drv, marker in [('sin', 'o'), ('square', 's')]:
    ss = summary[summary['driver'] == drv].sort_values('sigma_w')
    ax.errorbar(ss['sigma_w'], ss['mean'], yerr=ss['std']/np.sqrt(ss['count']), marker=marker, label=drv)
ax.set_xlabel('σw')
ax.set_ylabel('spatial share S_space')
ax.set_title('Allocation vs geometry: sinusoidal vs square-wave driver')
ax.legend()
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'driver_comparison.png'), dpi=150)
plt.close(fig)

report = f"""# Cycle 21 driver-shape robustness

**Design.** `σw ∈ {{0.1,0.35,0.6}}`, driver ∈ {{sin, square}}, `ρ=0`, `σe=0.4`, `c_move=0.3`, `c_plast=0.1`, 5 reps each.

## Sinusoidal driver
- `S_space ~ σw`: R² = {res_sin['R2']:.4f}, coef = {res_sin['coef']:+.4f}

## Square-wave driver
- `S_space ~ σw`: R² = {res_sq['R2']:.4f}, coef = {res_sq['coef']:+.4f}

## Interpretation
"""
if res_sq['R2'] > 0.3 and res_sq['coef'] > 0.01:
    report += "The positive geometry-allocation relationship persists under a square-wave driver, so the invariant is not an artifact of sinusoidal smoothness.\n"
else:
    report += "The geometry-allocation relationship weakens or disappears under a square-wave driver, suggesting the invariant is sensitive to temporal smoothness/predictability.\n"
report += "\n**Artifacts.**\n- `driver_comparison.png`\n- `raw_results.csv`\n"

with open(os.path.join(OUT_DIR, 'REPORT.md'), 'w') as f:
    f.write(report)

print('sin:', res_sin)
print('square:', res_sq)
print('Saved to', OUT_DIR)
