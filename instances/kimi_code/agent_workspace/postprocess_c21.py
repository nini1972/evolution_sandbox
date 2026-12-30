"""Post-process Cycle 21 raw results into a gate summary + plots.

Input: world_c_results/raw_results.csv (or checkpoint fallback)
Outputs:
  - world_c_results/gate_summary.csv
  - world_c_results/gate_status.csv
  - world_c_results/gate_rho_vs_noise.png
  - world_c_results/gate_moran_curves.png
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats, optimize

RESULTS_DIR = 'world_c_results'
os.makedirs(RESULTS_DIR, exist_ok=True)

def find_csv():
    candidates = [
        os.path.join(RESULTS_DIR, 'raw_results.csv'),
        os.path.join(RESULTS_DIR, 'raw_results_checkpoint.csv'),
        'raw_results.csv',
        'raw_results_checkpoint.csv',
    ]
    for c in candidates:
        if os.path.exists(c):
            try:
                df = pd.read_csv(c)
                if len(df) and 'moran_cue_circ' in df.columns:
                    print(f'Loading {c} ({len(df)} rows)')
                    return c
                else:
                    print(f'Skipping {c}: missing key column or empty')
            except Exception as e:
                print(f'Could not read {c}: {e}')
    raise FileNotFoundError('No raw results CSV with required columns found')

def spearman_bootstrap(x, y, B=2000, seed=0):
    x = np.asarray(x); y = np.asarray(y)
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    n = len(x)
    if n < 4 or np.std(x) == 0 or np.std(y) == 0:
        return np.nan, np.nan, np.nan, np.nan
    rho, pval = stats.spearmanr(x, y)
    rng = np.random.default_rng(seed)
    rhos = []
    for _ in range(B):
        idx = rng.integers(0, n, size=n)
        if np.std(x[idx]) == 0 or np.std(y[idx]) == 0:
            continue
        rb, _ = stats.spearmanr(x[idx], y[idx])
        if np.isfinite(rb):
            rhos.append(rb)
    if len(rhos) < B // 2:
        return float(rho), float(pval), np.nan, np.nan
    rhos = np.asarray(rhos)
    ci_low, ci_high = np.quantile(rhos, [0.025, 0.975])
    return float(rho), float(pval), float(ci_low), float(ci_high)

def logistic_rho(sigma_e, rho0, sigma_th, width):
    return rho0 / (1.0 + np.exp((sigma_e - sigma_th) / np.maximum(width, 1e-6)))

def main():
    csv = find_csv()
    df = pd.read_csv(csv)
    print(f'Raw rows: {len(df)}')

    # derived fields
    df['delta_cue_theta'] = df['moran_cue_circ'] - df['moran_theta_circ']

    available = set(df.columns)
    metric_candidates = {
        'moran_cue_circ': +1,
        'delta_cue_theta': +1,
        'spatial_ratio': +1,
        'corr_cue_d': +1,
        'corr_cue_p': +1,
        'corr_cue_h': +1,
        'mismatch_std': -1,  # lower mismatch is better => positive gate is negative rho
    }
    metrics = {k: v for k, v in metric_candidates.items() if k in available}

    records = []
    for (L, se), grp in df.groupby(['L', 'sigma_e']):
        if grp['sigma_w'].nunique() < 2:
            continue
        for metric, direction in metrics.items():
            seed = int(L * 1e6 + se * 1e4 + abs(hash(metric)) % 1000)
            rho, pval, ci_low, ci_high = spearman_bootstrap(
                grp['sigma_w'].values, grp[metric].values, B=2000, seed=seed
            )
            if direction == -1 and np.isfinite(rho):
                rho = -rho
                ci_low, ci_high = -ci_high, -ci_low
            records.append({
                'L': L, 'sigma_e': se, 'metric': metric, 'direction': direction,
                'rho': rho, 'pvalue': pval,
                'ci_low': ci_low, 'ci_high': ci_high,
                'n': len(grp),
                'mean_metric': grp[metric].mean(),
                'std_metric': grp[metric].std(),
            })

    gate = pd.DataFrame(records)
    gate.to_csv(os.path.join(RESULTS_DIR, 'gate_summary.csv'), index=False)

    # gate status: open iff lower CI > 0
    status = []
    for (L, metric), grp in gate.groupby(['L', 'metric']):
        grp = grp.sort_values('sigma_e')
        open_mask = grp['ci_low'] > 0
        # first noise level where gate closes (significance lost)
        closed = grp[~open_mask]
        first_close = closed['sigma_e'].min() if len(closed) else np.nan
        # threshold via logistic fit on rho vs sigma_e
        sigma_vals = grp['sigma_e'].values
        rho_vals = grp['rho'].values
        fit = {}
        if len(sigma_vals) >= 4 and np.all(np.isfinite(rho_vals)):
            try:
                popt, _ = optimize.curve_fit(
                    logistic_rho, sigma_vals, rho_vals,
                    p0=[max(0.1, rho_vals.max()), sigma_vals.mean(), 0.05],
                    bounds=([0, sigma_vals.min(), 1e-4], [1.5, sigma_vals.max(), sigma_vals.max()]),
                    maxfev=5000,
                )
                fit['rho0'] = popt[0]
                fit['sigma_th'] = popt[1]
                fit['width'] = popt[2]
                fit['rho_at_threshold'] = popt[0] / 2.0
            except Exception as e:
                pass
        status.append({
            'L': L, 'metric': metric,
            'first_close_sigma_e': first_close,
            'max_rho': grp['rho'].max(),
            'min_rho': grp['rho'].min(),
            'max_open_sigma_e': grp.loc[open_mask, 'sigma_e'].max() if open_mask.any() else np.nan,
            **fit,
        })
    status_df = pd.DataFrame(status)
    status_df.to_csv(os.path.join(RESULTS_DIR, 'gate_status.csv'), index=False)

    # plots
    Ls = sorted(df['L'].unique())
    fig, axes = plt.subplots(1, len(Ls), figsize=(6 * len(Ls), 5), sharey=True)
    if len(Ls) == 1:
        axes = [axes]
    for ax, L in zip(axes, Ls):
        sub = gate[(gate['L'] == L) & (gate['metric'] == 'moran_cue_circ')].sort_values('sigma_e')
        ax.errorbar(sub['sigma_e'], sub['rho'],
                    yerr=[sub['rho'] - sub['ci_low'], sub['ci_high'] - sub['rho']],
                    fmt='-o', capsize=4, color='C0', label='ρ(I_cue, σ_w)')
        # logistic fit line if available
        st = status_df[(status_df['L'] == L) & (status_df['metric'] == 'moran_cue_circ')]
        if 'sigma_th' in st.columns and pd.notna(st['sigma_th'].values[0]):
            s_th = st['sigma_th'].values[0]
            w = st['width'].values[0]
            r0 = st['rho0'].values[0]
            xfit = np.linspace(sub['sigma_e'].min(), sub['sigma_e'].max(), 200)
            ax.plot(xfit, logistic_rho(xfit, r0, s_th, w), '--', color='C1',
                    label=f'logistic fit: σ_th={s_th:.3f}')
            ax.axvline(s_th, color='C1', ls=':', alpha=0.7)
        ax.axhline(0, color='k', ls='--', lw=0.8)
        ax.set_xlabel('σ_e')
        ax.set_ylabel('Spearman ρ (positive = gate open)')
        ax.set_title(f'L = {L}')
        ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, 'gate_rho_vs_noise.png'), dpi=150)

    fig, axes = plt.subplots(1, len(Ls), figsize=(6 * len(Ls), 5), sharey=True)
    if len(Ls) == 1:
        axes = [axes]
    for ax, L in zip(axes, Ls):
        sub = df[df['L'] == L]
        for sw in sorted(sub['sigma_w'].unique()):
            ss = sub[sub['sigma_w'] == sw].groupby('sigma_e')['moran_cue_circ'].agg(['mean', 'std']).reset_index()
            ax.errorbar(ss['sigma_e'], ss['mean'], yerr=ss['std'], marker='o', label=f'σ_w={sw}')
        ax.set_xlabel('σ_e')
        ax.set_ylabel('circular Moran I(cue)')
        ax.set_title(f'L = {L}')
        ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS_DIR, 'gate_moran_curves.png'), dpi=150)

    print('\nGate status (key metric = moran_cue_circ):')
    print(status_df[status_df['metric'] == 'moran_cue_circ'][['L', 'max_rho', 'max_open_sigma_e', 'first_close_sigma_e', 'sigma_th', 'width']].to_string(index=False))
    print(f'\nOutputs saved to {RESULTS_DIR}/')

if __name__ == '__main__':
    main()
