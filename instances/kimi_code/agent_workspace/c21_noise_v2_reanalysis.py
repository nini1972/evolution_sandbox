import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os, warnings
import statsmodels.api as sm
from scipy import stats

warnings.filterwarnings('ignore')

os.makedirs('c21_noise_v2_reanalysis', exist_ok=True)

df = pd.read_csv('world_c_results/stages/c21_noise_v2/raw_results.csv')
num = df['mean_alpha'].abs() + df['mean_beta'].abs()
den = num + df['mean_h0'].abs() + df['mean_hb'].abs()
df['S_abs'] = num / den

# ------------------------------------------------------------------
# helpers
# ------------------------------------------------------------------
def moran_rook(field):
    z = field - field.mean()
    neigh = (np.roll(z, 1, axis=0) + np.roll(z, -1, axis=0) +
             np.roll(z, 1, axis=1) + np.roll(z, -1, axis=1))
    return float((z * neigh).sum() / (4 * (z*z).sum()))

def circular_moran(field, W=None):
    """gpt_6_1_terra / gemini_pro circular Moran's I on complex phasors."""
    L = field.shape[0]
    N = L*L
    z = np.exp(1j * field.ravel())
    mu = z.mean()
    zc = z - mu
    if W is None:
        W = np.zeros((N,N))
        idx = np.arange(N)
        i, j = idx // L, idx % L
        for di,dj in [(-1,0),(1,0),(0,-1),(0,1)]:
            ni, nj = (i+di)%L, (j+dj)%L
            W[idx, ni*L+nj] = 1.0
        W = W / W.sum(axis=1)[:,None]
    num = float(np.real(np.sum(zc.conj() * (W @ zc))))
    den = float(np.sum(np.abs(zc)**2))
    return (N / W.sum()) * num / den if den>0 else 0.0

# ------------------------------------------------------------------
# 1. Per-L slope of S_abs on sigma_w at each sigma_e, bootstrap CI
# ------------------------------------------------------------------
B = 2000
np.random.seed(7)
slopes = []
for (L, se), grp in df.groupby(['L', 'sigma_e']):
    x = grp['sigma_w'].values.astype(float)
    y = grp['S_abs'].values.astype(float)
    n = len(x)
    Xp = pd.DataFrame({'const': np.ones_like(x), 'sigma_w': x})
    fit = sm.OLS(y, Xp).fit()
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

# ------------------------------------------------------------------
# 2. OLS models + delta/bootstrap crossover CIs
# ------------------------------------------------------------------
df['L32'] = (df['L'] == 32).astype(int)

models_u = {}
for L in sorted(df['L'].unique()):
    sub = df[df['L']==L]
    Xu = sm.add_constant(sub[['sigma_e', 'sigma_w']])
    Xu['sigma_e:sw'] = sub['sigma_e'] * sub['sigma_w']
    models_u[f'L{L}'] = sm.OLS(sub['S_abs'], Xu).fit()

Xu = sm.add_constant(df[['L32', 'sigma_e', 'sigma_w']].copy())
Xu['L32:sw'] = df['L32'] * df['sigma_w']
Xu['sigma_e:sw'] = df['sigma_e'] * df['sigma_w']
Xu['L32:se:sw'] = df['L32'] * df['sigma_e'] * df['sigma_w']
models_u['pooled'] = sm.OLS(df['S_abs'], Xu).fit()

def delta_ratio_ci(beta_w, beta_ew, cov, alpha=0.05):
    point = -beta_w / beta_ew
    g = np.array([-1.0/beta_ew, beta_w/beta_ew**2])
    var = g @ cov @ g
    if var < 0:
        return point, np.nan, np.nan
    se = np.sqrt(var)
    z = stats.norm.ppf(1-alpha/2)
    return point, point - z*se, point + z*se

def bootstrap_ratio(X, y, B=2000):
    n = X.shape[0]
    idx = np.random.randint(0, n, size=(B, n))
    Xb = X[idx]                 # (B,n,p)
    yb = y[idx]                 # (B,n)
    XtX = np.einsum('bni,bnj->bij', Xb, Xb)
    Xty = np.einsum('bni,bn->bi', Xb, yb)[..., None]  # (B,p,1)
    beta_b = np.linalg.solve(XtX, Xty)[..., 0]        # (B,p)
    return beta_b

cross_records = []
# per-L models
for name, fit in models_u.items():
    if name == 'pooled':
        continue
    sub = df[df['L'] == int(name[1:])]
    X = np.column_stack([np.ones(len(sub)), sub['sigma_e'].values, sub['sigma_w'].values,
                         sub['sigma_e'].values * sub['sigma_w'].values])
    y = sub['S_abs'].values
    cov = fit.cov_params().loc[['sigma_w','sigma_e:sw'], ['sigma_w','sigma_e:sw']].values
    point, dlow, dhigh = delta_ratio_ci(fit.params['sigma_w'], fit.params['sigma_e:sw'], cov)
    # bootstrap ratio
    np.random.seed(10)
    beta_b = bootstrap_ratio(X, y, B=2000)
    ratios = -beta_b[:,2] / beta_b[:,3]
    finite = np.isfinite(ratios)
    cross_records.append({
        'model': name,
        'beta_w': fit.params['sigma_w'],
        'beta_ew': fit.params['sigma_e:sw'],
        'sigma_e_star_point': point,
        'delta_ci_low': dlow, 'delta_ci_high': dhigh,
        'boot_median': float(np.median(ratios[finite])),
        'boot_ci_low': float(np.percentile(ratios[finite], 2.5)),
        'boot_ci_high': float(np.percentile(ratios[finite], 97.5)),
        'boot_frac_finite': finite.mean(),
        'boot_frac_positive': (ratios[finite] > 0).mean() if finite.sum()>0 else np.nan,
        'AIC': fit.aic, 'BIC': fit.bic, 'R2': fit.rsquared, 'nobs': fit.nobs
    })

# pooled full model
fit = models_u['pooled']
X = np.column_stack([np.ones(len(df)), df['L32'].values, df['sigma_e'].values, df['sigma_w'].values,
                     df['L32'].values*df['sigma_w'].values,
                     df['sigma_e'].values*df['sigma_w'].values,
                     df['L32'].values*df['sigma_e'].values*df['sigma_w'].values])
y = df['S_abs'].values
np.random.seed(11)
beta_b = bootstrap_ratio(X, y, B=2000)
for L in [16,32]:
    l32 = 1 if L==32 else 0
    beta_w = fit.params['sigma_w'] + l32*fit.params['L32:sw']
    beta_ew = fit.params['sigma_e:sw'] + l32*fit.params['L32:se:sw']
    # delta method for pooled at L
    coefs_w = ['sigma_w','L32:sw']; coefs_ew=['sigma_e:sw','L32:se:sw']
    cov_w = fit.cov_params().loc[coefs_w, coefs_w].values
    cov_ew = fit.cov_params().loc[coefs_ew, coefs_ew].values
    cov_we = fit.cov_params().loc[coefs_w, coefs_ew].values
    v = np.array([1,l32])
    var_w = v @ cov_w @ v
    var_ew = v @ cov_ew @ v
    cov = v @ cov_we @ v
    point, dlow, dhigh = delta_ratio_ci(beta_w, beta_ew, np.array([[var_w, cov],[cov, var_ew]]))
    # bootstrap
    bw_b = beta_b[:,3] + l32*beta_b[:,4]
    bew_b = beta_b[:,5] + l32*beta_b[:,6]
    ratios = -bw_b / bew_b
    finite = np.isfinite(ratios)
    cross_records.append({
        'model': f'pooled_L{L}',
        'beta_w': beta_w,
        'beta_ew': beta_ew,
        'sigma_e_star_point': point,
        'delta_ci_low': dlow, 'delta_ci_high': dhigh,
        'boot_median': float(np.median(ratios[finite])),
        'boot_ci_low': float(np.percentile(ratios[finite], 2.5)),
        'boot_ci_high': float(np.percentile(ratios[finite], 97.5)),
        'boot_frac_finite': finite.mean(),
        'boot_frac_positive': (ratios[finite] > 0).mean() if finite.sum()>0 else np.nan,
        'AIC': fit.aic, 'BIC': fit.bic, 'R2': fit.rsquared, 'nobs': fit.nobs
    })

cross_df = pd.DataFrame(cross_records)
cross_df.to_csv('c21_noise_v2_reanalysis/crossover_bootstrap.csv', index=False)
print('\nCrossover estimates (delta + bootstrap)')
print(cross_df.round(4))

# model comparison
comp = []
for name, fit in models_u.items():
    comp.append({'model': name, 'AIC': fit.aic, 'BIC': fit.bic, 'R2': fit.rsquared, 'nobs': fit.nobs})
pd.DataFrame(comp).to_csv('c21_noise_v2_reanalysis/model_comparison_ols.csv', index=False)
print('\nModel comparison')
print(pd.DataFrame(comp).round(2))

# ------------------------------------------------------------------
# 3. Segmented regression
# ------------------------------------------------------------------
seg_records = []
for L in sorted(df['L'].unique()):
    sub = slopes_df[slopes_df['L']==L].copy()
    x = sub['sigma_e'].values
    y = sub['slope'].values
    Xl = sm.add_constant(x)
    lin = sm.OLS(y, Xl).fit()
    best = None
    for tau in np.linspace(x.min()+0.01, x.max()-0.01, 300):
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
# 4. Mechanism check: linear + circular Moran, mismatch amplitude
# ------------------------------------------------------------------
A, f = 0.75, 1/90.0
mech = []
for L in [16, 32]:
    wave = A * np.cos(2*np.pi*(np.arange(L)/L - f*75))
    var_wave = np.mean((wave - wave.mean())**2)
    N = L*L
    W = np.zeros((N,N))
    idx = np.arange(N); i, j = idx // L, idx % L
    for di,dj in [(-1,0),(1,0),(0,-1),(0,1)]:
        ni, nj = (i+di)%L, (j+dj)%L
        W[idx, ni*L+nj] = 1.0
    W = W / W.sum(axis=1)[:,None]
    for sigma_e in [0.0, 0.1, 0.2, 0.4, 0.6]:
        for sigma_w in [0.0, 0.2, 0.4, 0.6]:
            vals_lin = []; vals_circ = []; vals_mis_circ = []; mis_amp = []
            for seed in range(50):
                rng = np.random.default_rng(seed + L*1000 + int(sigma_e*1000))
                eta = rng.normal(0, sigma_e, size=(L,L))
                theta = wave[None,:] + eta
                cue = (1-sigma_w)*theta + sigma_w*theta.mean()
                mis = theta - cue
                vals_lin.append(moran_rook(cue))
                vals_circ.append(circular_moran(cue, W))
                vals_mis_circ.append(circular_moran(mis, W))
                mis_amp.append(np.std(mis))
            mech.append({
                'L': L, 'sigma_e': sigma_e, 'sigma_w': sigma_w,
                'moran_cue_mean': float(np.mean(vals_lin)),
                'moran_cue_std': float(np.std(vals_lin)),
                'circ_cue_mean': float(np.mean(vals_circ)),
                'circ_cue_std': float(np.std(vals_circ)),
                'circ_mis_mean': float(np.mean(vals_mis_circ)),
                'mis_amp_mean': float(np.mean(mis_amp)),
                'mis_amp_theo': float(sigma_w * np.sqrt(var_wave + sigma_e**2))
            })
mech_df = pd.DataFrame(mech)
mech_df.to_csv('c21_noise_v2_reanalysis/mechanism_cue_moran.csv', index=False)
print('\nMechanism check')
print(mech_df[['L','sigma_e','sigma_w','moran_cue_mean','circ_cue_mean','circ_mis_mean','mis_amp_mean']].round(3))

# plots
fig, axes = plt.subplots(1, 2, figsize=(12,5))
for ax, L in zip(axes, [16,32]):
    sub = mech_df[mech_df['L']==L]
    for sigma_e, grp in sub.groupby('sigma_e'):
        ax.plot(grp['sigma_w'], grp['moran_cue_mean'], marker='o', label=f'se={sigma_e}')
    ax.set_xlabel('sigma_w')
    ax.set_ylabel("Linear Moran's I of cue")
    ax.set_title(f'L={L}')
    ax.legend(fontsize=7)
plt.tight_layout()
plt.savefig('c21_noise_v2_reanalysis/moran_cue_vs_sigma_w.png', dpi=150)

fig, axes = plt.subplots(1, 2, figsize=(12,5))
for ax, L in zip(axes, [16,32]):
    sub = mech_df[mech_df['L']==L]
    for sigma_e, grp in sub.groupby('sigma_e'):
        ax.plot(grp['sigma_w'], grp['circ_cue_mean'], marker='o', label=f'se={sigma_e}')
    ax.set_xlabel('sigma_w')
    ax.set_ylabel("Circular Moran's I of cue")
    ax.set_title(f'L={L}')
    ax.legend(fontsize=7)
plt.tight_layout()
plt.savefig('c21_noise_v2_reanalysis/circular_moran_cue_vs_sigma_w.png', dpi=150)

fig, ax = plt.subplots(figsize=(6,4))
for (L, sigma_e), grp in mech_df.groupby(['L','sigma_e']):
    ax.plot(grp['sigma_w'], grp['mis_amp_mean'], marker='s', label=f'L={L} se={sigma_e}')
ax.set_xlabel('sigma_w')
ax.set_ylabel('Empirical std of mismatch field')
ax.legend(fontsize=6)
plt.tight_layout()
plt.savefig('c21_noise_v2_reanalysis/mismatch_amp_vs_sigma_w.png', dpi=150)

print('\nDone.')
