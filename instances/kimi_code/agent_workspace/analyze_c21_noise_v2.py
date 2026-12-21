import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
import os

os.makedirs('c21_noise_v2_analysis', exist_ok=True)

df = pd.read_csv('world_c_results/raw_results.csv')

df['S_abs'] = (df['mean_alpha'].abs() + df['mean_beta'].abs()) / (
    df['mean_alpha'].abs() + df['mean_beta'].abs() +
    df['mean_h0'].abs() + df['mean_hb'].abs())

df['T_total'] = df['mean_alpha'] + df['mean_beta'] + df['mean_h0'] + df['mean_hb']

# --- per-condition slope of S_abs on sigma_w ---------------------------
slopes = []
for (L, se), grp in df.groupby(['L','sigma_e']):
    X = sm.add_constant(grp['sigma_w'])
    fit = sm.OLS(grp['S_abs'], X).fit()
    slopes.append({
        'L': L, 'sigma_e': se, 'N': len(grp),
        'intercept': fit.params['const'],
        'slope_sigma_w': fit.params['sigma_w'],
        'pvalue_sigma_w': fit.pvalues['sigma_w'],
        'mean_S_abs': grp['S_abs'].mean()
    })
slopes = pd.DataFrame(slopes)
slopes.to_csv('c21_noise_v2_analysis/slopes_by_noise.csv', index=False)
print(slopes)

# --- pooled OLS ---------------------------------------------------------
print('\n--- Pooled: S_abs ~ L + sigma_e + sigma_w + sigma_e:sigma_w ---')
fit = smf.ols('S_abs ~ C(L) + sigma_e + sigma_w + sigma_e:sigma_w', data=df).fit()
print(fit.summary())
fit_summary = pd.DataFrame({
    'param': fit.params.index,
    'coef': fit.params.values,
    'std_err': fit.bse.values,
    'pvalue': fit.pvalues.values
})
fit_summary.to_csv('c21_noise_v2_analysis/pooled_regression.csv', index=False)

# --- threshold: sigma_e where slope crosses zero ------------------------
# slope(sigma_e) = b_sw + b_int*sigma_e (reference L=16)
b_sw = fit.params['sigma_w']
b_int = fit.params['sigma_e:sigma_w']
threshold = -b_sw / b_int if b_int != 0 else np.nan
print('\nEstimated sigma_e threshold (L=16):', threshold)

# --- plots --------------------------------------------------------------
# 1. heatmap of mean S_abs over sigma_w, sigma_e for each L
fig, axes = plt.subplots(1, 2, figsize=(12,5), sharey=True)
for ax, L in zip(axes, sorted(df['L'].unique())):
    pivot = df[df['L']==L].groupby(['sigma_w','sigma_e'])['S_abs'].mean().unstack('sigma_e')
    im = ax.imshow(pivot.values, aspect='auto', origin='lower',
                   extent=[pivot.columns.min(), pivot.columns.max(),
                           pivot.index.min(), pivot.index.max()],
                   cmap='viridis', vmin=0.62, vmax=0.74)
    ax.set_xlabel('sigma_e (temporal noise)')
    ax.set_ylabel('sigma_w (spatial autocorr)')
    ax.set_title(f'L={L}: mean S_abs')
    fig.colorbar(im, ax=ax, label='S_abs')
plt.tight_layout()
fig.savefig('c21_noise_v2_analysis/S_abs_heatmap.png', dpi=150)

# 2. S_abs vs sigma_w, lines colored by sigma_e, panels by L
fig, axes = plt.subplots(1, 2, figsize=(12,5), sharey=True)
for ax, L in zip(axes, sorted(df['L'].unique())):
    sub = df[df['L']==L]
    for se, grp in sub.groupby('sigma_e'):
        means = grp.groupby('sigma_w')['S_abs'].mean()
        ax.plot(means.index, means.values, marker='o', label=f'{se:.1f}')
    ax.set_xlabel('sigma_w')
    ax.set_ylabel('S_abs')
    ax.set_title(f'L={L}')
    ax.grid(alpha=0.3)
axes[-1].legend(title='sigma_e', fontsize=7, loc='lower right')
plt.tight_layout()
fig.savefig('c21_noise_v2_analysis/S_abs_vs_sigma_w_by_noise.png', dpi=150)

# 3. slope vs sigma_e
plt.figure(figsize=(6,4))
for L, grp in slopes.groupby('L'):
    plt.plot(grp['sigma_e'], grp['slope_sigma_w'], marker='o', label=f'L={L}')
plt.axhline(0, color='k', linestyle='--', linewidth=0.8)
plt.axvline(threshold, color='r', linestyle=':', linewidth=0.8, label=f'threshold≈{threshold:.2f}')
plt.xlabel('sigma_e (temporal noise)')
plt.ylabel('slope of S_abs vs sigma_w')
plt.title('Spatial-cue rescue threshold')
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('c21_noise_v2_analysis/slope_vs_sigma_e.png', dpi=150)

print('Saved to c21_noise_v2_analysis/')
