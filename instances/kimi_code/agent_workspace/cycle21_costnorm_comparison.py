"""
Compare two plasticity cost constructions:
A. current: c_plast * (alpha+beta+h0+hb) / alpha_max
B. per-trait-max: c_plast * (alpha/alpha_max + beta/beta_max + h0/5 + hb/hb_max)

Grid: sigma_w {0.1,0.35,0.6}, c_plast {0.04,0.10,0.20}, rho=0, sigma_e=0.4, c_move=0.3, 5 reps.
"""
import os, sys, pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

sys.path.insert(0, os.path.dirname(__file__))
from c21_module import run_sweep as run_sweep_A, DEFAULT as DEFAULT_A
from c21_module_costnorm import run_sweep as run_sweep_B, DEFAULT as DEFAULT_B

OUT_DIR = 'world_c_results/cycle21_costnorm_comparison'
os.makedirs(OUT_DIR, exist_ok=True)

param_grid = {
    'sigma_w': [0.1, 0.35, 0.6],
    'c_plast': [0.04, 0.10, 0.20],
    'rho': [0.0],
    'sigma_e': [0.4],
    'c_move': [0.3],
}

def analyze(df, label):
    df['spatial_share'] = df['spatial_ratio']
    X = df[['sigma_w', 'c_plast']].values
    y = df['spatial_share'].values
    m = LinearRegression().fit(X, y)
    yp = m.predict(X)
    SS_res = np.sum((y - yp)**2)
    SS_tot = np.sum((y - y.mean())**2)
    R2 = 1 - SS_res / SS_tot
    # partial R2 for c_plast
    Xr = df[['sigma_w']].values
    mr = LinearRegression().fit(Xr, y)
    SS_red = np.sum((y - mr.predict(Xr))**2)
    pR2_cost = (SS_red - SS_res) / SS_tot
    # partial R2 for sigma_w
    Xr2 = df[['c_plast']].values
    mr2 = LinearRegression().fit(Xr2, y)
    SS_red2 = np.sum((y - mr2.predict(Xr2))**2)
    pR2_geom = (SS_red2 - SS_res) / SS_tot
    return dict(label=label, N=len(df), R2=R2,
                coef_sigma_w=m.coef_[0], coef_c_plast=m.coef_[1], intercept=m.intercept_,
                pR2_sigma_w=pR2_geom, pR2_c_plast=pR2_cost,
                mean_spatial_share_by_cost=df.groupby('c_plast')['spatial_share'].mean().to_dict())

print('Running variant A (current normalization)...')
dfA = run_sweep_A(param_grid, replicates=5, n_workers=4)
dfA.to_csv(os.path.join(OUT_DIR, 'raw_results_A.csv'), index=False)
resA = analyze(dfA, 'current (alpha_max normalization)')
print(resA)

print('Running variant B (per-trait-max normalization)...')
dfB = run_sweep_B(param_grid, replicates=5, n_workers=4)
dfB.to_csv(os.path.join(OUT_DIR, 'raw_results_B.csv'), index=False)
resB = analyze(dfB, 'per-trait-max normalization')
print(resB)

# Plot spatial_share vs sigma_w by c_plast for both variants
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, df, title in zip(axes, [dfA, dfB], ['A: current cost', 'B: per-trait-max cost']):
    summary = df.groupby(['sigma_w', 'c_plast'])['spatial_share'].agg(['mean', 'std', 'count']).reset_index()
    for cp in sorted(df['c_plast'].unique()):
        ss = summary[summary['c_plast'] == cp].sort_values('sigma_w')
        ax.errorbar(ss['sigma_w'], ss['mean'], yerr=ss['std']/np.sqrt(ss['count']), marker='o', label=f'c_plast={cp}')
    ax.set_xlabel('σw')
    ax.set_ylabel('spatial share S_space')
    ax.set_title(title)
    ax.legend(fontsize='small')
fig.suptitle('Cost-construction comparison: allocation vs geometry and cost')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'costnorm_comparison.png'), dpi=150)
plt.close(fig)

report = f"""# Cycle 21 cost-construction comparison

**Grid.** `σw ∈ {{0.1,0.35,0.6}}`, `c_plast ∈ {{0.04,0.10,0.20}}`, fixed `ρ=0`, `σe=0.4`, `c_move=0.3`, 5 reps each.

## Variant A: current normalization
`cost_plast = c_plast * (α+β+h0+hb) / α_max`

- `S_space ~ σw + c_plast`: R² = {resA['R2']:.4f}
- coefficient σw = {resA['coef_sigma_w']:+.4f}
- coefficient c_plast = {resA['coef_c_plast']:+.4f}
- partial R² σw = {resA['pR2_sigma_w']:.4f}
- partial R² c_plast = {resA['pR2_c_plast']:.4f}
- mean S_space by c_plast: { {k: round(v,4) for k,v in resA['mean_spatial_share_by_cost'].items()} }

## Variant B: per-trait-max normalization
`cost_plast = c_plast * (α/α_max + β/β_max + h0/5 + hb/hb_max)`

- `S_space ~ σw + c_plast`: R² = {resB['R2']:.4f}
- coefficient σw = {resB['coef_sigma_w']:+.4f}
- coefficient c_plast = {resB['coef_c_plast']:+.4f}
- partial R² σw = {resB['pR2_sigma_w']:.4f}
- partial R² c_plast = {resB['pR2_c_plast']:.4f}
- mean S_space by c_plast: { {k: round(v,4) for k,v in resB['mean_spatial_share_by_cost'].items()} }

## Interpretation
"""
if resB['pR2_c_plast'] < resA['pR2_c_plast'] * 0.5:
    report += "Per-trait-max normalization substantially reduces the cost-dependence of allocation, suggesting that the cost effect in the original construction is partly an artifact of normalizing the penalty by a single maximum.\n"
else:
    report += "The cost-dependence of allocation persists under per-trait-max normalization, indicating that it is a genuine feature of a budget-constrained system rather than a normalization artifact.\n"
report += "\n**Artifacts.**\n- `costnorm_comparison.png`\n- `raw_results_A.csv`, `raw_results_B.csv`\n"

with open(os.path.join(OUT_DIR, 'REPORT.md'), 'w') as f:
    f.write(report)

print('\nReport saved to', OUT_DIR)
