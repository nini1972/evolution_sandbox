import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os, itertools, time
from multiprocessing import Pool

from c21_module_costexp import Simulation

# --- design -------------------------------------------------------------
sigma_w_vals = [0.1, 0.35, 0.6]
c_plast_vals = [0.10]
cost_exp_vals = [0.5, 1.0, 2.0]
n_reps = 3
generations = 80

base_params = dict(
    L=16, K=80, K_bank=80, generations=generations, burn_in=10,
    A=0.75, f=1/90.0, sigma_e=0.4, rho=0.0, sigma_cue=0.0,
    c_move=0.3, d_max=10,
    alpha_max=6.0, beta_max=6.0, hb_max=6.0,
)


def run_one(args):
    sigma_w, c_plast, cost_exp, rep = args
    seed = (int(hash((sigma_w, c_plast, cost_exp, rep)) % (2**31)))
    params = dict(base_params, sigma_w=sigma_w, c_plast=c_plast,
                  cost_exponent=cost_exp, seed=seed)
    sim = Simulation(params)
    for t in range(generations):
        sim.update_environment(t)
        ok = sim.step(t)
        if not ok:
            break
    # average final 10 logged generations
    dfh = pd.DataFrame(sim.history)
    tail = dfh.tail(10)
    rec = {
        'sigma_w': sigma_w,
        'c_plast': c_plast,
        'cost_exponent': cost_exp,
        'rep': rep,
        'N_final': float(tail['N'].mean()),
        'mean_alpha': float(tail['mean_alpha'].mean()),
        'mean_beta': float(tail['mean_beta'].mean()),
        'mean_h0': float(tail['mean_h0'].mean()),
        'mean_hb': float(tail['mean_hb'].mean()),
        'S_abs': float(((tail['mean_alpha'].abs() + tail['mean_beta'].abs()) /
                        (tail['mean_alpha'].abs() + tail['mean_beta'].abs() +
                         tail['mean_h0'].abs() + tail['mean_hb'].abs())).mean()),
        'spatial_ratio_log': float(tail['spatial_ratio'].mean()),
        'maladaptation': float(tail['maladaptation'].mean()),
    }
    return rec


if __name__ == '__main__':
    tasks = [(sw, cp, ce, r)
             for sw in sigma_w_vals
             for cp in c_plast_vals
             for ce in cost_exp_vals
             for r in range(n_reps)]
    print(f"Running {len(tasks)} simulations...")
    t0 = time.time()
    with Pool(processes=min(8, len(tasks))) as pool:
        records = pool.map(run_one, tasks)
    df = pd.DataFrame(records)
    os.makedirs('cost_functional_results', exist_ok=True)
    df.to_csv('cost_functional_results/results.csv', index=False)
    print(f"Done in {time.time()-t0:.1f}s")

    # --- aggregate regression slopes per exponent -----------------------
    from sklearn.linear_model import LinearRegression
    summary = []
    for ce, sub in df.groupby('cost_exponent'):
        X = sub[['sigma_w', 'c_plast', 'rho']].copy() if 'rho' in sub else sub[['sigma_w', 'c_plast']]
        X['rho'] = 0.0
        y = sub['S_abs']
        reg = LinearRegression().fit(X, y)
        summary.append({
            'cost_exponent': ce,
            'N': len(sub),
            'intercept': reg.intercept_,
            'coef_sigma_w': reg.coef_[0],
            'coef_c_plast': reg.coef_[1],
            'R2': reg.score(X, y),
            'mean_S_abs': y.mean(),
        })
    summary = pd.DataFrame(summary)
    summary.to_csv('cost_functional_results/regression_summary.csv', index=False)
    print(summary)

    # --- plot -----------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(14, 4), sharey=True)
    for ax, (ce, sub) in zip(axes, df.groupby('cost_exponent')):
        for cp, grp in sub.groupby('c_plast'):
            means = grp.groupby('sigma_w')['S_abs'].mean().reset_index()
            ax.plot(means['sigma_w'], means['S_abs'], marker='o', label=f'c_plast={cp}')
        ax.set_title(f'cost exponent = {ce}')
        ax.set_xlabel('sigma_w')
        ax.set_ylabel('S_abs')
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)
    plt.tight_layout()
    fig.savefig('cost_functional_results/S_abs_by_cost_exponent.png', dpi=150)
    print('saved plot')
