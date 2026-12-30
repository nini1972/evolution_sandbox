"""Extended gate analysis on partial c21 checkpoint.
Tests multiple metrics for monotonic response to spatial cue smoothing (σ_w).
"""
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

df['delta_cue_theta'] = df['moran_cue_circ'] - df['moran_theta_circ']
df['spatial_ratio'] = df['moran_cue_circ'] / df['moran_theta_circ']

# metric name -> (column, direction). direction +1 means higher metric with higher σ_w is a "positive gate".
metric_spec = {
    'I_cue_circ': ('moran_cue_circ', +1),
    'ΔI_cue_minus_theta': ('delta_cue_theta', +1),
    'I_cue / I_theta': ('spatial_ratio', +1),
    'corr_cue_d': ('corr_cue_d', +1),
    'corr_cue_p': ('corr_cue_p', +1),
    'corr_cue_h': ('corr_cue_h', +1),
    'mismatch_std_inv': ('mismatch_std', -1),  # lower mismatch is better
    'I_mismatch_circ': ('moran_mis_circ', +1),
    'I_z_linear': ('moran_z_linear', +1),
}

def boot_spearman(x, y, direction=+1, B=2000, seed=0):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    n = len(x)
    if n < 4:
        return np.nan, np.nan, np.nan, np.nan
    # constant input -> correlation undefined
    if np.std(x) == 0 or np.std(y) == 0:
        return np.nan, np.nan, np.nan, np.nan
    rho, pval = stats.spearmanr(x, y)
    if not np.isfinite(rho):
        return np.nan, np.nan, np.nan, np.nan
    if direction == -1:
        rho = -rho
    rng = np.random.default_rng(seed)
    rr = []
    for _ in range(B):
        idx = rng.integers(0, n, size=n)
        # if bootstrap draw is constant, skip
        if np.std(x[idx]) == 0 or np.std(y[idx]) == 0:
            continue
        r, _ = stats.spearmanr(x[idx], y[idx])
        if np.isfinite(r):
            rr.append(r if direction == +1 else -r)
    if len(rr) < B // 2:
        return float(rho), float(pval), np.nan, np.nan
    rr = np.asarray(rr)
    ci_low, ci_high = np.quantile(rr, [0.025, 0.975])
    return float(rho), float(pval), float(ci_low), float(ci_high)

records = []
for (L, se), g in df.groupby(['L', 'sigma_e']):
    for metric_name, (col, direction) in metric_spec.items():
        seed = int(L * 1e6 + se * 1e4 + abs(hash(metric_name)) % 100000)
        rho, pval, ci_low, ci_high = boot_spearman(
            g['sigma_w'].values, g[col].values, direction=direction, B=2000, seed=seed
        )
        records.append({
            'L': L, 'sigma_e': se, 'metric': metric_name, 'direction': direction,
            'rho': rho, 'pvalue': pval,
            'ci_low': ci_low, 'ci_high': ci_high,
            'n': len(g),
            'mean_metric': g[col].mean(),
            'std_metric': g[col].std(),
        })

summary = pd.DataFrame(records)
summary.to_csv(f'{OUTDIR}/partial_gate_summary_extended.csv', index=False)
print(summary.to_string())

# Plot threshold curves split by metric family
fig, axes = plt.subplots(3, 3, figsize=(14, 12))
axes = axes.ravel()
metric_families = {
    'Spatial autocorrelation': ['I_cue_circ', 'ΔI_cue_minus_theta', 'I_cue / I_theta', 'I_mismatch_circ'],
    'Trait-cue correlation': ['corr_cue_d', 'corr_cue_p', 'corr_cue_h'],
    'Phenotype / mismatch': ['mismatch_std_inv', 'I_z_linear'],
}
# Flatten for panels: one panel per metric
for idx, metric_name in enumerate(metric_spec.keys()):
    ax = axes[idx]
    for L in sorted(df.L.unique()):
        sub = summary[(summary.L == L) & (summary.metric == metric_name)]
        ax.errorbar(sub['sigma_e'], sub['rho'],
                    yerr=[sub['rho'] - sub['ci_low'], sub['ci_high'] - sub['rho']],
                    fmt='-o', capsize=3, label=f'L={L}')
    ax.axhline(0, color='k', ls='--', lw=0.8)
    ax.set_title(metric_name)
    ax.set_xlabel('σ_e')
    ax.set_ylabel('ρ(gate metric, σ_w)')
    ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig(f'{OUTDIR}/partial_gate_threshold_extended.png', dpi=150)
plt.close(fig)

print('saved partial_gate_summary_extended.csv and partial_gate_threshold_extended.png')
