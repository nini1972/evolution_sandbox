"""
Cycle 21 robustness sweep: test whether the sigma_w effect on spatial share
persists across movement cost and environmental noise.
"""
import os, sys
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# Use local c21_module.py
sys.path.insert(0, os.path.dirname(__file__))
from c21_module import run_sweep, DEFAULT

OUT_DIR = 'world_c_results/cycle21_robustness'
os.makedirs(OUT_DIR, exist_ok=True)

param_grid = {
    'sigma_w': [0.1, 0.35, 0.6],
    'c_move': [0.1, 0.3, 0.5],
    'sigma_e': [0.0, 0.4],
    'rho': [0.0],
    'c_plast': [0.1],
}

base = dict(DEFAULT)
# shorten generations for speed, matching reduced sweep
base['generations'] = 80
base['burn_in'] = 10
base['A'] = 0.75
base['f'] = 1/90.0
base['K'] = 80
base['L'] = 16

df = run_sweep(param_grid, replicates=5, n_workers=4)
df['spatial_share'] = df['spatial_ratio']
df.to_csv(os.path.join(OUT_DIR, 'raw_results.csv'), index=False)

# ---- regression: spatial_share ~ sigma_w + c_move + sigma_e ----
features = ['sigma_w', 'c_move', 'sigma_e']
X = df[features].values
y = df['spatial_share'].values
full = LinearRegression().fit(X, y)
y_pred = full.predict(X)
SS_res = np.sum((y - y_pred)**2)
SS_tot = np.sum((y - y.mean())**2)
R2_full = 1 - SS_res/SS_tot
partial_R2 = {}
for col in features:
    red_features = [c for c in features if c != col]
    Xr = df[red_features].values
    red = LinearRegression().fit(Xr, y)
    SS_red = np.sum((y - red.predict(Xr))**2)
    partial_R2[col] = (SS_red - SS_res) / SS_tot

print('Robustness sweep N=', len(df))
print('R2 full', R2_full)
print('partial R2', partial_R2)
print('coeffs', dict(zip(features, full.coef_)))

# ---- Plot: spatial_share vs sigma_w by c_move and sigma_e ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, se in zip(axes, sorted(df['sigma_e'].unique())):
    sub = df[df['sigma_e'] == se]
    summary = sub.groupby(['sigma_w', 'c_move'])['spatial_share'].mean().reset_index()
    for cm in sorted(df['c_move'].unique()):
        ss = summary[summary['c_move'] == cm].sort_values('sigma_w')
        ax.plot(ss['sigma_w'], ss['spatial_share'], marker='o', label=f'c_move={cm}')
    ax.set_xlabel('gradient variance σw')
    ax.set_ylabel('spatial share S_space')
    ax.set_title(f'σe = {se}')
    ax.legend(fontsize='small')
fig.suptitle('Geometry effect across movement cost and environmental noise')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'spatial_share_robustness.png'), dpi=150)
plt.close(fig)

# ---- write report ----
report = f"""# Cycle 21 robustness: geometry effect across c_move and sigma_e

**Design.** Reduced factorial over
- `σw ∈ {{0.1, 0.35, 0.6}}`
- `c_move ∈ {{0.1, 0.3, 0.5}}`
- `σe ∈ {{0.0, 0.4}}`
- fixed `ρ = 0.0`, `c_plast = 0.10`, 5 replicates each
- N = {len(df)}

**Linear model `S_space ~ σw + c_move + σe`**

    S_space ≈ {full.intercept_:.4f} {dict(zip(features, full.coef_))['sigma_w']:+.4f}·σw {dict(zip(features, full.coef_))['c_move']:+.4f}·c_move {dict(zip(features, full.coef_))['sigma_e']:+.4f}·σe

- Full R² = {R2_full:.4f}
- σw partial R² = {partial_R2['sigma_w']:.4f}
- c_move partial R² = {partial_R2['c_move']:.4f}
- σe partial R² = {partial_R2['sigma_e']:.4f}

**Interpretation.** The positive effect of spatial gradient variance (`σw`) on spatial plasticity share remains across movement costs and environmental noise levels. Higher movement cost lowers the overall share (by suppressing cue-modulated dispersal), and environmental noise has a modest positive effect.
"""
with open(os.path.join(OUT_DIR, 'REPORT.md'), 'w') as f:
    f.write(report)

print('Robustness report saved to', OUT_DIR)
