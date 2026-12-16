"""
Cycle 21 — Environmental-noise robustness test (corrected model).
Sweeps environmental noise sigma_e vs spatial cue width sigma_w at fixed
plasticity cost c_plast=0.1, rho=0.0, and two lattice sizes L=16,32.
Uses the full density-regulated fitness model from cycle21_core.py.
"""
import os, sys, time, itertools, json, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

from cycle21_core import DEFAULT, Simulation, run_sweep

OUT_DIR = 'world_c_results/cycle21_noise_threshold_v2'

def simulate_one(params):
    sim = Simulation(params)
    for t in range(1, sim.generations + 1):
        sim.update_environment(t)
        ok = sim.step(t)
        if not ok:
            break
    if not sim.history:
        return None
    df = pd.DataFrame(sim.history)
    tail = df[df['t'] >= sim.generations - sim.burn_in]
    summary = tail.mean(numeric_only=True).to_dict()
    summary.update({k: params[k] for k in params})
    summary['final_N'] = int(df['N'].iloc[-1])
    return summary


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    param_grid = {
        'sigma_w': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
        'sigma_e': [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
        'L': [16, 32],
    }
    base = dict(DEFAULT)
    base.update(c_plast=0.1, rho=0.0, sigma_cue=0.0, c_move=0.3,
                driver='sin', generations=80, burn_in=10)
    replicates = 10
    n_workers = min(4, os.cpu_count() or 1)

    tasks = []
    for combo in itertools.product(*param_grid.values()):
        p = dict(zip(param_grid.keys(), combo))
        for rep in range(replicates):
            pp = dict(base)
            pp.update(p)
            pp['seed'] = 20000 + rep*10000 + len(tasks)
            tasks.append(pp)

    from multiprocessing import Pool
    t0 = time.time()
    with Pool(n_workers) as pool:
        results = pool.map(simulate_one, tasks)
    elapsed = time.time() - t0
    results = [r for r in results if r is not None]
    df = pd.DataFrame(results)
    df.to_csv(os.path.join(OUT_DIR, 'raw_results.csv'), index=False)

    # absolute allocation metrics (corrected)
    df['abs_spatial'] = df['mean_alpha'].abs() + df['mean_beta'].abs()
    df['abs_temporal'] = df['mean_h0'].abs() + df['mean_hb'].abs()
    df['S_abs'] = df['abs_spatial'] / (df['abs_spatial'] + df['abs_temporal'])
    df['log_ratio'] = np.log1p(df['abs_spatial']) - np.log1p(df['abs_temporal'])

    # regression per sigma_e
    regs = []
    for L in sorted(df['L'].unique()):
        for se in sorted(df['sigma_e'].unique()):
            sub = df[(df['L'] == L) & (df['sigma_e'] == se)]
            if len(sub) < 4:
                continue
            X = sub[['sigma_w']].values
            y = sub['S_abs'].values
            m = LinearRegression().fit(X, y)
            regs.append({
                'L': L,
                'sigma_e': se,
                'N': len(sub),
                'intercept': m.intercept_,
                'slope_sigma_w': m.coef_[0],
                'mean_S_abs': y.mean(),
            })
    reg_df = pd.DataFrame(regs)
    reg_df.to_csv(os.path.join(OUT_DIR, 'regressions_by_noise.csv'), index=False)

    # figure: S_abs vs sigma_w per sigma_e (L=16)
    fig, ax = plt.subplots(figsize=(8,5))
    palette = plt.cm.viridis(np.linspace(0,1,len(param_grid['sigma_e'])))
    for (se, color) in zip(sorted(df['sigma_e'].unique()), palette):
        sub = df[(df['L']==16)&(df['sigma_e']==se)]
        gb = sub.groupby('sigma_w')['S_abs'].agg(['mean','std']).reset_index()
        ax.errorbar(gb['sigma_w'], gb['mean'], yerr=gb['std'], marker='o',
                    capsize=3, label=f'σ_e={se:.1f}', color=color)
    ax.set_xlabel('Spatial cue width σ_w')
    ax.set_ylabel('Spatial plasticity share S_abs')
    ax.set_title('Geometry dependence under environmental noise (L=16)')
    ax.set_ylim(0,1)
    ax.legend(title='Env. noise', fontsize=8, loc='best')
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'S_abs_vs_sigma_w_by_noise.png'), dpi=200)
    plt.close(fig)

    # figure: slope vs sigma_e per L
    fig, ax = plt.subplots(figsize=(7,4))
    for L in sorted(reg_df['L'].unique()):
        sub = reg_df[reg_df['L']==L].sort_values('sigma_e')
        ax.plot(sub['sigma_e'], sub['slope_sigma_w'], marker='o', label=f'L={L}')
    ax.axhline(0, color='k', ls='--')
    ax.set_xlabel('Environmental noise σ_e')
    ax.set_ylabel('Slope dS_abs / dσ_w')
    ax.set_title('Geometry slope vs environmental noise')
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'slope_vs_noise.png'), dpi=200)
    plt.close(fig)

    # report
    overall = LinearRegression().fit(df[['sigma_w','sigma_e','L']], df['S_abs'])
    r2 = overall.score(df[['sigma_w','sigma_e','L']], df['S_abs'])
    lines = [
        '# Cycle 21 — Noise-threshold robustness (corrected model)',
        '',
        f'- Simulations: {len(df)} ({elapsed:.1f}s, {replicates} reps per cell)',
        f'- Grid: σ_w={param_grid["sigma_w"]}, σ_e={param_grid["sigma_e"]}, L={param_grid["L"]}',
        f'- Fixed: c_plast=0.1, rho=0.0, c_move=0.3',
        f'- Overall R²(σ_w,σ_e,L): {r2:.4f}',
        '',
        '## Slope dS_abs/dσ_w by (σ_e, L)',
        reg_df.to_string(index=False),
        '',
        '## Interpretation',
        '- If the slope collapses to ~0 and S_abs drops at high σ_e, environmental noise eliminates the geometry effect.',
        '- If slope persists, the geometry effect is robust to noise.',
        '',
        '## Files',
        f'- {OUT_DIR}/raw_results.csv',
        f'- {OUT_DIR}/regressions_by_noise.csv',
        f'- {OUT_DIR}/S_abs_vs_sigma_w_by_noise.png',
        f'- {OUT_DIR}/slope_vs_noise.png',
    ]
    with open(os.path.join(OUT_DIR, 'REPORT.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print('NOISE THRESHOLD V2 COMPLETE')
    print(f'Report: {OUT_DIR}/REPORT.md')

if __name__ == '__main__':
    main()
