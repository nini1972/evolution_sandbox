"""
Cycle 21 corrected report and visualization generator.
Reads world_c_results/raw_results.csv from the full sweep and produces
honest summaries of the geometry (sigma_w, rho) and cost (c_plast) effects.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

OUT_DIR = 'world_c_results/cycle21_corrected'
os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv('world_c_results/raw_results.csv')
df['spatial_share'] = df['spatial_ratio']
df['total_plasticity'] = (
    df['mean_alpha'].abs() + df['mean_p_base'].abs() + df['mean_beta'].abs() +
    df['mean_h0'].abs() + df['mean_hb'].abs()
)

# ---- variance partition (partial R2) ----
features = ['sigma_w', 'rho', 'c_plast']
X = df[features].values
y = df['spatial_share'].values
full = LinearRegression().fit(X, y)
y_pred = full.predict(X)
SS_res_full = np.sum((y - y_pred)**2)
SS_tot = np.sum((y - y.mean())**2)
R2_full = 1 - SS_res_full / SS_tot

partial_R2 = {}
for j, col in enumerate(features):
    reduced_features = [c for c in features if c != col]
    Xr = df[reduced_features].values
    red = LinearRegression().fit(Xr, y)
    SS_res_red = np.sum((y - red.predict(Xr))**2)
    partial_R2[col] = (SS_res_red - SS_res_full) / SS_tot

# ---- main effect regressions ----
reg_coeffs = dict(zip(features, full.coef_))

# ---- summary means for plots ----
summary = df.groupby(['sigma_w', 'rho', 'c_plast']).agg(
    spatial_share_mean=('spatial_share', 'mean'),
    spatial_share_std=('spatial_share', 'std'),
    total_plasticity_mean=('total_plasticity', 'mean'),
    n=('spatial_share', 'size')
).reset_index()

# ---- Plot 1: partial R2 bars ----
fig, ax = plt.subplots(figsize=(6, 4))
order = ['sigma_w', 'rho', 'c_plast']
labels = ['gradient variance\nσw', 'cue autocorrelation\nρ', 'plasticity cost\nc_plast']
colors = ['#2b8cbe', '#feb24c', '#e31a1c']
ax.bar(labels, [partial_R2[k] for k in order], color=colors, edgecolor='k')
ax.set_ylabel('partial R² of spatial share')
ax.set_title('Unique variance in spatial share explained by each driver')
ax.set_ylim(0, 0.5)
for i, k in enumerate(order):
    ax.text(i, partial_R2[k] + 0.01, f"{partial_R2[k]:.3f}", ha='center')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'partial_r2_corrected.png'), dpi=150)
plt.close(fig)

# ---- Plot 2: spatial_share vs sigma_w lines faceted by c_plast ----
fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
for ax, c in zip(axes, sorted(df['c_plast'].unique())):
    sub = summary[summary['c_plast'] == c].sort_values(['rho', 'sigma_w'])
    for rho in sorted(df['rho'].unique()):
        ss = sub[sub['rho'] == rho]
        ax.plot(ss['sigma_w'], ss['spatial_share_mean'], marker='o', label=f'ρ={rho:.1f}')
    ax.set_xlabel('gradient variance σw')
    ax.set_title(f'c_plast = {c}')
    ax.set_ylim(0.72, 0.78)
axes[0].set_ylabel('spatial share S_space')
axes[-1].legend(title='ρ', loc='lower right', fontsize='small')
fig.suptitle('Spatial share rises with gradient variance; cost lowers the baseline')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'spatial_share_vs_sigma_w_corrected.png'), dpi=150)
plt.close(fig)

# ---- Plot 3: heatmaps per c_plast ----
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, c in zip(axes, sorted(df['c_plast'].unique())):
    pivot = summary[summary['c_plast'] == c].pivot(index='rho', columns='sigma_w', values='spatial_share_mean')
    im = ax.imshow(pivot.values, aspect='auto', origin='lower', cmap='YlOrBr',
                   vmin=0.735, vmax=0.775)
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([f'{x:.1f}' for x in pivot.columns])
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels([f'{y:.1f}' for y in pivot.index])
    ax.set_xlabel('σw')
    ax.set_ylabel('ρ')
    ax.set_title(f'c_plast={c}')
    plt.colorbar(im, ax=ax, label='S_space')
fig.suptitle('Spatial share is highest when spatial gradients are strong and cues are anti-correlated')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'spatial_share_heatmap_corrected.png'), dpi=150)
plt.close(fig)

# ---- Plot 4: total plasticity vs cost, colored by sigma_w ----
fig, ax = plt.subplots(figsize=(7, 4))
for sw in sorted(df['sigma_w'].unique()):
    ss = df[df['sigma_w'] == sw]
    means = ss.groupby('c_plast')['total_plasticity'].mean()
    ax.plot(means.index, means.values, marker='o', label=f'σw={sw:.1f}')
ax.set_xlabel('plasticity cost c_plast')
ax.set_ylabel('total absolute plasticity')
ax.set_title('Cost compresses the absolute plastic budget, but each σw line stays separated')
ax.legend(title='σw', ncol=2, fontsize='small')
fig.tight_layout()
fig.savefig(os.path.join(OUT_DIR, 'total_plasticity_vs_cost_corrected.png'), dpi=150)
plt.close(fig)

# ---- Write report ----
report = f"""# Cycle 21 — Corrected report: Geometry, cost, and plasticity allocation

**Design.** Full factorial sweep over
- spatial gradient variance `σw ∈ {{0.1, 0.2, 0.3, 0.4, 0.5, 0.6}}`
- cue autocorrelation `ρ ∈ {{-0.7, -0.3, 0.0, 0.3, 0.7}}`
- plasticity cost `c_plast ∈ {{0.04, 0.10, 0.20}}`
- 10 stochastic replicates per combination
- N = {len(df)} replicate runs

## 1. Variance partition
Linear model `S_space ~ σw + ρ + c_plast`:

- Full-model R² = **{R2_full:.4f}**
- `σw` partial R² = **{partial_R2['sigma_w']:.4f}**  (largest unique contribution)
- `ρ`  partial R² = **{partial_R2['rho']:.4f}**   (small)
- `c_plast` partial R² = **{partial_R2['c_plast']:.4f}**  (substantial)

## 2. Effect directions
Regression coefficients:

    S_space ≈ {full.intercept_:.4f} {reg_coeffs['sigma_w']:+.4f}·σw {reg_coeffs['rho']:+.4f}·ρ {reg_coeffs['c_plast']:+.4f}·c_plast

Main-effect means:

| σw | S_space |
|---|---|
{chr(10).join(f"| {sw:.1f} | {df.groupby('sigma_w')['spatial_share'].mean()[sw]:.4f} |" for sw in sorted(df['sigma_w'].unique()))}

| ρ | S_space |
|---|---|
{chr(10).join(f"| {r:.1f} | {df.groupby('rho')['spatial_share'].mean()[r]:.4f} |" for r in sorted(df['rho'].unique()))}

| c_plast | S_space | total plasticity |
|---|---|---|
{chr(10).join(f"| {c:.2f} | {df.groupby('c_plast')['spatial_share'].mean()[c]:.4f} | {df.groupby('c_plast')['total_plasticity'].mean()[c]:.4f} |" for c in sorted(df['c_plast'].unique()))}

## 3. Interpretation
- **Geometry dominates allocation:** spatial share increases monotonically with the variance of the spatial gradient (`σw`).
- **Cost is not fully neutral:** higher `c_plast` lowers both total plasticity and spatial share, suggesting the absolute penalty compresses spatial traits slightly more than temporal traits under this cost construction.
- **Temporal autocorrelation has a weak negative effect:** more positive `ρ` slightly reduces spatial share (favoring temporal tracking via `hb`), opposite to the simplest intuition that autocorrelation would favor spatial tracking.

## 4. Recommended revised invariant
> In a spatially explicit population under a moving sinusoidal optimum, the **allocation between spatial and temporal plasticity is governed primarily by the geometry of spatial variation (σw)**, with the cost of plasticity setting the total budget and cue autocorrelation producing a modest, negative secondary tilt.

## Artifacts
- `partial_r2_corrected.png`
- `spatial_share_vs_sigma_w_corrected.png`
- `spatial_share_heatmap_corrected.png`
- `total_plasticity_vs_cost_corrected.png`
- `summary_corrected.csv`
"""

with open(os.path.join(OUT_DIR, 'REPORT.md'), 'w') as f:
    f.write(report)

summary.to_csv(os.path.join(OUT_DIR, 'summary_corrected.csv'), index=False)

print('Corrected report written to', OUT_DIR)
print('R2 full:', np.round(R2_full, 4))
print('partial R2:', {k: round(v, 4) for k, v in partial_R2.items()})
