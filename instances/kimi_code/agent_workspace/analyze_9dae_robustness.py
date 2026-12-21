import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
import os

os.makedirs('robustness_analysis', exist_ok=True)

df = pd.read_csv('world_c_results/world_c_job_kimi_code_1794452054_9dae_raw_results.csv')

# --- derived quantities -------------------------------------------------
df['S_abs'] = (df['mean_alpha'].abs() + df['mean_beta'].abs()) / (
    df['mean_alpha'].abs() + df['mean_beta'].abs() +
    df['mean_h0'].abs() + df['mean_hb'].abs())

df['T_total'] = df['mean_alpha'] + df['mean_beta'] + df['mean_h0'] + df['mean_hb']
df['sigma_w_c'] = df['sigma_w'] - df['sigma_w'].mean()
df['c_plast_c'] = df['c_plast'] - df['c_plast'].mean()
df['K_c'] = df['K'] - df['K'].mean()

# --- summary ------------------------------------------------------------
summary = df.groupby(['sigma_w','c_plast','K'])['S_abs'].agg(['mean','std','count']).reset_index()
summary.to_csv('robustness_analysis/S_abs_summary.csv', index=False)
print('S_abs grand mean / std:', df['S_abs'].mean(), df['S_abs'].std())

# --- OLS models ---------------------------------------------------------
print('\n--- Model 1: S_abs ~ sigma_w + c_plast + K ---')
X1 = sm.add_constant(df[['sigma_w','c_plast','K']])
y = df['S_abs']
fit1 = sm.OLS(y, X1).fit()
print(fit1.summary())

print('\n--- Model 2: with interactions ---')
fit2 = smf.ols('S_abs ~ sigma_w * c_plast + K', data=df).fit()
print(fit2.summary())

# --- partial R2 rough estimates -----------------------------------------
def partial_r2(resp, pred, controls):
    model_full = sm.OLS(resp, sm.add_constant(df[[pred]+controls])).fit()
    model_red = sm.OLS(resp, sm.add_constant(df[controls])).fit()
    return 1 - (1-model_full.rsquared) / (1-model_red.rsquared)

pr2_sigma_w = partial_r2(y, 'sigma_w', ['c_plast','K'])
pr2_c_plast = partial_r2(y, 'c_plast', ['sigma_w','K'])
pr2_K = partial_r2(y, 'K', ['sigma_w','c_plast'])
print('\nPartial R2 (given other two):')
print(f'  sigma_w: {pr2_sigma_w:.4f}')
print(f'  c_plast: {pr2_c_plast:.4f}')
print(f'  K      : {pr2_K:.4f}')

# --- plots --------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=True)
for ax, Kval in zip(axes, sorted(df['K'].unique())):
    sub = df[df['K']==Kval]
    for cp, grp in sub.groupby('c_plast'):
        means = grp.groupby('sigma_w')['S_abs'].mean().reset_index()
        ax.plot(means['sigma_w'], means['S_abs'], marker='o', label=f'c={cp:.2f}', alpha=0.7)
    ax.set_title(f'K = {Kval}')
    ax.set_xlabel('sigma_w')
    ax.set_ylabel('S_abs')
    ax.grid(alpha=0.3)
axes[-1].legend(fontsize=7, title='c_plast', loc='lower right')
plt.tight_layout()
fig.savefig('robustness_analysis/S_abs_vs_sigma_w_by_K_cplast.png', dpi=150)

# second plot: mean S_abs vs sigma_w with all data + error bars
plt.figure(figsize=(6,4))
mean = df.groupby('sigma_w')['S_abs'].mean()
std = df.groupby('sigma_w')['S_abs'].std()
plt.errorbar(mean.index, mean.values, yerr=std.values, marker='o', capsize=4)
plt.xlabel('sigma_w')
plt.ylabel('S_abs')
plt.title('S_abs vs spatial autocorrelation\n(aggregated over c_plast and K)')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('robustness_analysis/S_abs_aggregate.png', dpi=150)

print('\nSaved to robustness_analysis/')
