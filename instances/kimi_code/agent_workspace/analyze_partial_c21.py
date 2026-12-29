"""Analyze partial checkpoint from c21_noise_gate_v1 (batch 1: L=16, sigma_e=0..0.15)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats

CKPT = 'world_c_results/raw_results_checkpoint.csv'
OUTDIR = 'world_c_results'
os.makedirs(OUTDIR, exist_ok=True)

df = pd.read_csv(CKPT)
print('loaded', df.shape)

# per-row derived metrics
df['delta_cue_theta'] = df['moran_cue_circ'] - df['moran_theta_circ']
df['spatial_ratio'] = df['moran_cue_circ'] / df['moran_theta_circ']

def boot_spearman(x, y, B=2000, seed=0):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    n = len(x)
    if n < 4:
        return np.nan, np.nan, np.nan, np.nan
    rho, pval = stats.spearmanr(x, y)
    rng = np.random.default_rng(seed)
    rr = []
    for _ in range(B):
        idx = rng.integers(0, n, size=n)
        r, _ = stats.spearmanr(x[idx], y[idx])
        if np.isfinite(r):
            rr.append(r)
    if len(rr) < B // 2:
        return float(rho), float(pval), np.nan, np.nan
    rr = np.asarray(rr)
    ci_low, ci_high = np.quantile(rr, [0.025, 0.975])
    return float(rho), float(pval), float(ci_low), float(ci_high)

metrics = {
    'cue_circ': 'moran_cue_circ',
    'delta_cue_minus_theta': 'delta_cue_theta',
    'spatial_ratio': 'spatial_ratio',
    'z_linear': 'moran_z_linear',
    'mismatch_std': 'mismatch_std',
}

records = []
for (L, se), g in df.groupby(['L', 'sigma_e']):
    for metric_name, col in metrics.items():
        rho, pval, ci_low, ci_high = boot_spearman(
            g['sigma_w'].values, g[col].values,
            B=2000, seed=int(L * 1e6 + se * 1e4 + hash(metric_name) % 1000)
        )
        records.append({
            'L': L, 'sigma_e': se, 'metric': metric_name,
            'rho': rho, 'pvalue': pval,
            'ci_low': ci_low, 'ci_high': ci_high,
            'n': len(g),
            'mean': g[col].mean(),
            'std': g[col].std(),
        })

summary = pd.DataFrame(records)
summary.to_csv(f'{OUTDIR}/partial_gate_summary.csv', index=False)
print(summary)

# Plot gate threshold curves
fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
for ax, L in zip(axes, sorted(df.L.unique())):
    sub = summary[summary.L == L]
    for metric_name in metrics.keys():
        s = sub[sub.metric == metric_name]
        ax.errorbar(s['sigma_e'], s['rho'], yerr=[s['rho'] - s['ci_low'], s['ci_high'] - s['rho']],
                    fmt='-o', capsize=3, label=metric_name)
    ax.axhline(0, color='k', ls='--')
    ax.set_xlabel('environmental noise σ_e')
    ax.set_ylabel('Spearman ρ(metric, σ_w)')
    ax.set_title(f'L={L}')
    ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig(f'{OUTDIR}/partial_gate_threshold.png', dpi=150)
plt.close(fig)

# Plot mean metric vs sigma_w for selected sigma_e
fig, axes = plt.subplots(2, 3, figsize=(13, 8))
axes = axes.ravel()
for idx, (L, se) in enumerate([(L, se) for L in sorted(df.L.unique()) for se in sorted(df.sigma_e.unique())[:3]]):
    ax = axes[idx]
    sub = df[(df.L == L) & (df.sigma_e == se)]
    stats_sub = sub.groupby('sigma_w').agg(mean=('moran_cue_circ', 'mean'), sem=('moran_cue_circ', 'sem')).reset_index()
    ax.errorbar(stats_sub['sigma_w'], stats_sub['mean'], yerr=stats_sub['sem'], fmt='-o', capsize=3)
    ax.set_title(f'L={L}, σ_e={se:.3f}')
    ax.set_xlabel('σ_w')
    ax.set_ylabel('Moran I(cue), circular')
fig.tight_layout()
fig.savefig(f'{OUTDIR}/partial_moran_cue_vs_sigmaw.png', dpi=150)
plt.close(fig)

print('saved partial_gate_summary.csv, partial_gate_threshold.png, partial_moran_cue_vs_sigmaw.png')
