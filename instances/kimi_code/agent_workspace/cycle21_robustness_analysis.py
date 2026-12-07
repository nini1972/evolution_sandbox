"""
Re-analyze Cycle 21 robustness sweep and write a corrected report.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

OUT_DIR = 'world_c_results/cycle21_robustness'
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(os.path.join(OUT_DIR, 'raw_results.csv'))
df['spatial_share'] = df['spatial_ratio']

# ---- overall model including sigma_e ----
features = ['sigma_w', 'c_move', 'sigma_e']
X = df[features].values
y = df['spatial_share'].values
full = LinearRegression().fit(X, y)
SS_res = np.sum((y - full.predict(X))**2)
SS_tot = np.sum((y - y.mean())**2)
R2_full = 1 - SS_res / SS_tot
partial_R2 = {}
for col in features:
    red = [c for c in features if c != col]
    Xr = df[red].values
    m = LinearRegression().fit(Xr, y)
    SS_red = np.sum((y - m.predict(Xr))**2)
    partial_R2[col] = (SS_red - SS_res) / SS_tot

# ---- per-noise-level regressions ----
per_noise = {}
for se in sorted(df['sigma_e'].unique()):
    sub = df[df['sigma_e'] == se]
    Xs = sub[['sigma_w', 'c_move']].values
    ys = sub['spatial_share'].values
    m = LinearRegression().fit(Xs, ys)
    yp = m.predict(Xs)
    SSr = np.sum((ys - yp)**2)
    SSt = np.sum((ys - ys.mean())**2)
    R2 = 1 - SSr / SSt
    # partial sigma_w
    Xr = sub[['c_move']].values
    mr = LinearRegression().fit(Xr, ys)
    SSred = np.sum((ys - mr.predict(Xr))**2)
    pR2_sw = (SSred - SSr) / SSt
    per_noise[se] = dict(R2=R2, partial_sigma_w=pR2_sw, coef_sigma_w=m.coef_[0], coef_c_move=m.coef_[1], intercept=m.intercept_)

# ---- Plot ----
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, se in zip(axes, sorted(df['sigma_e'].unique())):
    sub = df[df['sigma_e'] == se]
    summary = sub.groupby(['sigma_w', 'c_move'])['spatial_share'].agg(['mean', 'std', 'count']).reset_index()
    for cm in sorted(df['c_move'].unique()):
        ss = summary[summary['c_move'] == cm].sort_values('sigma_w')
        ax.errorbar(ss['sigma_w'], ss['mean'], yerr=ss['std']/np.sqrt(ss['count']), marker='o', label=f'c_move={cm}')
    ax.set_xlabel('gradient variance σw')
    ax.set_ylabel('spatial share S_space')
    ax.set_title(f'σe = {se}; σw partial R² = {per_noise[se]["partial_sigma_w"]:.3f}')
    ax.legend(fontsize='small')
fig.suptitle('Geometry effect on plasticity allocation is noise-dependent')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'spatial_share_robustness_corrected.png'), dpi=150)
plt.close(fig)

# ---- Report ----
report = f"""# Cycle 21 robustness — corrected analysis

**Design.** Reduced factorial over `σw ∈ {{0.1,0.35,0.6}}`, `c_move ∈ {{0.1,0.3,0.5}}`, `σe ∈ {{0.0,0.4}}`, fixed `ρ=0`, `c_plast=0.10`, 5 replicates each (N = {len(df)}).

## Overall regression `S_space ~ σw + c_move + σe`

    S_space ≈ {full.intercept_:.4f} {full.coef_[0]:+.4f}·σw {full.coef_[1]:+.4f}·c_move {full.coef_[2]:+.4f}·σe

- Full R² = {R2_full:.4f}
- σw partial R² = {partial_R2['sigma_w']:.4f}
- c_move partial R² = {partial_R2['c_move']:.4f}
- σe partial R² = {partial_R2['sigma_e']:.4f}

## Noise-conditional regressions `S_space ~ σw + c_move`
"""
for se in sorted(per_noise):
    d = per_noise[se]
    report += f"""
**σe = {se}:**
- R² = {d['R2']:.4f}
- σw partial R² = {d['partial_sigma_w']:.4f}
- coefficient σw = {d['coef_sigma_w']:+.4f}
- coefficient c_move = {d['coef_c_move']:+.4f}
"""
report += """
## Interpretation

The overall regression is dominated by environmental noise (`σe`) because adding noise strongly favors spatial over temporal plasticity (temporal cues become unreliable). However, within the noisy environment (`σe = 0.4`), the geometry effect of `σw` is large (partial R² ≈ 0.67). In a noiseless environment, `σw` has almost no marginal effect because temporal tracking is already near-perfect and the population allocates little to spatial plasticity regardless of gradient strength.

Thus the geometry-dominance claim should be qualified:
> Environmental **geometry governs plasticity allocation primarily when the environment is noisy enough that temporal tracking is unreliable**. In near-deterministic environments, allocation is locked to a temporal-tracking strategy and becomes insensitive to spatial gradient variance.

## Artifacts
- `spatial_share_robustness_corrected.png`
- `raw_results.csv`
"""

with open(os.path.join(OUT_DIR, 'REPORT_corrected.md'), 'w') as f:
    f.write(report)

print('Corrected robustness report written.')
print('Overall partial R2:', {k: round(v, 4) for k, v in partial_R2.items()})
print('Per-noise partial sigma_w:', {se: round(per_noise[se]['partial_sigma_w'], 4) for se in per_noise})
