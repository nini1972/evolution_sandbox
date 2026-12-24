import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os, json, warnings
import statsmodels.api as sm
from scipy import stats

warnings.filterwarnings('ignore')

os.makedirs('c21_noise_v2_reanalysis', exist_ok=True)

# ------------------------------------------------------------------
# Load data
# ------------------------------------------------------------------
df = pd.read_csv('world_c_results/stages/c21_noise_v2/raw_results.csv')
num = df['mean_alpha'].abs() + df['mean_beta'].abs()
den = num + df['mean_h0'].abs() + df['mean_hb'].abs()
df['S_abs'] = num / den

def moran_rook(field):
    z = field - field.mean()
    neigh = (np.roll(z, 1, axis=0) + np.roll(z, -1, axis=0) +
             np.roll(z, 1, axis=1) + np.roll(z, -1, axis=1))
    return float((z * neigh).sum() / (4 * (z*z).sum()))

# ------------------------------------------------------------------
# 1. Per-L slope of S_abs on sigma_w at each sigma_e, with bootstrap CI
# ------------------------------------------------------------------
B = 2000
np.random.seed(7)
slopes = []
for (L, se), grp in df.groupby(['L', 'sigma_e']):
    x = grp['sigma_w'].values.astype(float)
    y = grp['S_abs'].values.astype(float)
    n = len(x)
    # point estimate
    Xp = sm.add_constant(x)
    fit = sm.OLS(y, Xp).fit()
    # vectorized bootstrap
    idx = np.random.randint(0, n, size=(B, n))
    xb = x[idx]; yb = y[idx]
    sx = xb.sum(axis=1); sy = yb.sum(axis=1)
    sxy = (xb*yb).sum(axis=1); sxx = (xb*xb).sum(axis=1)
    bs = (n*sxy - sx*sy) / (n*sxx - sx**2)
    slopes.append({
        'L': L, 'sigma_e': se, 'n': n,
        'slope': fit.params['sigma_w'], 'se': fit.bse['sigma_w'],
        'pvalue': fit.pvalues['sigma_w'],
        'ci_low': float(np.percentile(bs, 2.5)),
        'ci_high': float(np.percentile(bs, 97.5)),
        'mean_S': float(y.mean())
    })
slopes_df = pd.DataFrame(slopes)
slopes_df.to_csv('c21_noise_v2_reanalysis/slopes_per_L_bootstrap.csv', index=False)
print('Saved slopes_per_L_bootstrap.csv')
print(slopes_df.round(4))

fig, axes = plt.subplots(1, 2, figsize=(12,5), sharey=True)
for ax, L in zip(axes, sorted(df['L'].unique())):
    sub = slopes_df[slopes_df['L']==L]
    ax.errorbar(sub['sigma_e'], sub['slope'],
                yerr=[sub['slope']-sub['ci_low'], sub['ci_high']-sub['slope']],
                fmt='o-', capsize=3)
    ax.axhline(0, color='k', ls='--')
    ax.set_xlabel('environmental noise sigma_e')
    ax.set_ylabel('slope of S_abs on sigma_w')
    ax.set_title(f'L={L}')
plt.tight_layout()
plt.savefig('c21_noise_v2_reanalysis/slope_vs_noise_perL_bootstrap.png', dpi=150)
print('saved slope plot')

# ------------------------------------------------------------------
# 2. OLS models: per-L and pooled with L interactions
# ------------------------------------------------------------------
df['L32'] = (df['L'] == 32).astype(int)

models_u = {}
for L in sorted(df['L'].unique()):
    sub = df[df['L']==L]
    Xu = sm.add_constant(sub[['sigma_e', 'sigma_w']])
    Xu['sigma_e:sw'] = sub['sigma_e'] * sub['sigma_w']
    models_u[f'L{L}'] = sm.OLS(sub['S_abs'], Xu).fit()

Xu = sm.add_constant(df[['L32', 'sigma_e', 'sigma_w', 'L32:sw', 'sigma_e:sw', 'L32:se:sw']].copy())
Xu['L32:sw'] = df['L32'] * df['sigma_w']
Xu['sigma_e:sw'] = df['sigma_e'] * df['sigma_w']
Xu['L32:se:sw'] = df['L32'] * df['sigma_e'] * df['sigma_w']
models_u['pooled'] = sm.OLS(df['S_abs'], Xu).fit()

def fieller_ci(beta_w, beta_ew, var_w, var_ew, cov, alpha=0.05):
    t2 = stats.norm.ppf(1-alpha/2)**2
    a = beta_ew**2 - t2 * var_ew
    b = 2 * (t2 * cov - beta_w * beta_ew)
    c = beta_w**2 - t2 * var_w
    disc = b**2 - 4*a*c
    if a > 0 and disc >= 0:
        return (-b - np.sqrt(disc)) / (2*a), (-b + np.sqrt(disc)) / (2*a)
    return np.nan, np.nan

records = []
for name, fit in models_u.items():
    if name == 'pooled':
        continue
    beta_w = fit.params['sigma_w']
    beta_ew = fit.params['sigma_e:sw']
    var_w = fit.cov_params().loc['sigma_w', 'sigma_w']
    var_ew = fit.cov_params().loc['sigma_e:sw', 'sigma_e:sw']
    cov = fit.cov_params().loc['sigma_w', 'sigma_e:sw']
    point = -beta_w / beta_ew
    low, high = fieller_ci(beta_w, beta_ew, var_w, var_ew, cov)
    records.append({
        'model': name, 'beta_w': beta_w, 'beta_ew': beta_ew,
        'sigma_e_star': point, 'fieller_low': low, 'fieller_high': high,
        'AIC': fit.aic, 'BIC': fit.bic, 'R2': fit.rsquared, 'nobs': fit.nobs
    })

# pooled full: root depends on L
fit = models_u['pooled']
for L in [16, 32]:
    l32 = 1 if L==32 else 0
    beta_w = fit.params['sigma_w'] + l32*fit.params['L32:sw']
    beta_ew = fit.params['sigma_e:sw'] + l32*fit.params['L32:se:sw']
    coefs = ['sigma_w', 'L32:sw', 'sigma_e:sw', 'L32:se:sw']
    w_vec = np.array([1, l32, 0, 0])
    ew_vec = np.array([0, 0, 1, l32])
    covm = fit.cov_params().loc[coefs, coefs].values
    var_w = float(w_vec @ covm @ w_vec)
    var_ew = float(ew_vec @ covm @ ew_vec)
    cov = float(w_vec @ covm @ ew_vec)
    point = -beta_w / beta_ew
    low, high = fieller_ci(beta_w, beta_ew, var_w, var_ew, cov)
    records.append({
        'model': f'pooled_L{L}', 'beta_w': beta_w, 'beta_ew': beta_ew,
        'sigma_e_star': point, 'fieller_low': low, 'fieller_high': high,
        'AIC': fit.aic, 'BIC': fit.bic, 'R2': fit.rsquared, 'nobs': fit.nobs
    })

fieller_df = pd.DataFrame(records)
fieller_df.to_csv('c21_noise_v2_reanalysis/fieller_ci.csv', index=False)
print('\nFieller/delta CI for sigma_e*')
print(fieller_df.round(4))

# model comparison
comp = []
for name, fit in models_u.items():
    comp.append({'model': name, 'AIC': fit.aic, 'BIC': fit.bic, 'R2': fit.rsquared, 'nobs': fit.nobs})
pd.DataFrame(comp).to_csv('c21_noise_v2_reanalysis/model_comparison_ols.csv', index=False)
print('\nModel comparison')
print(pd.DataFrame(comp).round(2))

# ------------------------------------------------------------------
# 3. Segmented regression (slope vs sigma_e) per L
# ------------------------------------------------------------------
seg_records = []
for L in sorted(df['L'].unique()):
    sub = slopes_df[slopes_df['L']==L].copy()
    x = sub['sigma_e'].values
    y = sub['slope'].values
    Xl = sm.add_constant(x)
    lin = sm.OLS(y, Xl).fit()
    best = None
    taus = np.linspace(x.min()+0.01, x.max()-0.01, 300)
    for tau in taus:
        Xs = np.column_stack([np.ones_like(x), x, np.maximum(x - tau, 0)])
        seg = sm.OLS(y, Xs).fit()
        if best is None or seg.aic < best['aic']:
            best = {'tau': tau, 'aic': seg.aic, 'bic': seg.bic, 'r2': seg.rsquared, 'fit': seg}
    seg_records.append({
        'L': L,
        'linear_aic': lin.aic, 'linear_r2': lin.rsquared, 'linear_slope': lin.params[1],
        'seg_tau': best['tau'], 'seg_aic': best['aic'], 'seg_r2': best['r2'],
        'seg_delta_aic': best['aic'] - lin.aic,
        'seg_beta2': best['fit'].params[2]
    })
seg_df = pd.DataFrame(seg_records)
seg_df.to_csv('c21_noise_v2_reanalysis/segmented_slope_vs_noise.csv', index=False)
print('\nSegmented regression')
print(seg_df.round(4))

# ------------------------------------------------------------------
# 4. Mechanism check
# ------------------------------------------------------------------
A, f = 0.75, 1/90.0
mech = []
for L in [16, 32]:
    wave = A * np.cos(2*np.pi*(np.arange(L)/L - f*75))
    var_wave = np.mean((wave - wave.mean())**2)
    for sigma_e in [0.0, 0.1, 0.2, 0.4, 0.6]:
        for sigma_w in [0.0, 0.2, 0.4, 0.6]:
            vals = []; mis_vals = []; theo = []
            for seed in range(50):
                rng = np.random.default_rng(seed + L*1000 + int(sigma_e*1000))
                eta = rng.normal(0, sigma_e, size=(L,L))
                theta = wave[None,:] + eta
                cue = (1-sigma_w)*theta + sigma_w*theta.mean()
                mis = theta - cue
                vals.append(moran_rook(cue))
                mis_vals.append(moran_rook(mis))
                theo.append(np.std(mis))
            mech.append({
                'L': L, 'sigma_e': sigma_e, 'sigma_w': sigma_w,
                'moran_cue_mean': float(np.mean(vals)),
                'moran_cue_std': float(np.std(vals)),
                'moran_mis_mean': float(np.mean(mis_vals)),
                'mis_std_mean': float(np.mean(theo)),
                'mis_std_std': float(np.std(theo)),
                'mis_std_theo': float(sigma_w * np.sqrt(var_wave + sigma_e**2))
            })
mech_df = pd.DataFrame(mech)
mech_df.to_csv('c21_noise_v2_reanalysis/mechanism_cue_moran.csv', index=False)
print('\nMechanism check')
print(mech_df[['L','sigma_e','sigma_w','moran_cue_mean','moran_mis_mean','mis_std_theo']].round(3))

fig, axes = plt.subplots(1, 2, figsize=(12,5))
for ax, L in zip(axes, [16,32]):
    sub = mech_df[mech_df['L']==L]
    for sigma_e, grp in sub.groupby('sigma_e'):
        ax.plot(grp['sigma_w'], grp['moran_cue_mean'], marker='o', label=f'sigma_e={sigma_e}')
    ax.set_xlabel('sigma_w')
    ax.setylabel("Moran's I of spatial cue")
    ax.set_title(f'L={L}')
    ax.legend(fontsize=7)
plt.tight_layout()
plt.savefig('c21_noise_v2_reanalysis/moran_cue_vs_sigma_w.png', dpi=150)

fig, ax = plt.subplots(figsize=(6,4))
for (L, sigma_e), grp in mech_df.groupby(['L','sigma_e']):
    ax.plot(grp['sigma_w'], grp['mis_std_theo'], marker='s', label=f'L={L} se={sigma_e}')
ax.set_xlabel('sigma_w')
ax.set_ylabel('Theoretical std of mismatch field')
ax.legend(fontsize=6)
plt.tight_layout()
plt.savefig('c21_noise_v2_reanalysis/mismatch_std_vs_sigma_w.png', dpi=150)

print('\nDone.')
