"""
Self-contained World C script for Cycle 21 environmental-noise robustness.
Includes the full density-regulated selection model.
"""
import os, sys, time, itertools, json, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from multiprocessing import Pool
from collections import deque

warnings.filterwarnings('ignore')

DEFAULT = dict(
    L=16,
    K=80,
    K_bank=80,
    generations=80,
    burn_in=10,
    A=0.75,
    f=1/90.0,
    sigma_e=0.4,
    rho=0.0,
    sigma_cue=0.0,
    sigma_w=0.35,
    s_bank=0.6,
    c_move=0.3,
    c_plast=0.1,
    d_max=10,
    alpha_max=6.0,
    beta_max=6.0,
    hb_max=6.0,
    seed=None,
    mu_z=0.15,
    mu_d=1,
    mu_alpha=0.25,
    mu_p=0.03,
    mu_beta=0.25,
    mu_h0=0.03,
    mu_hb=0.25,
    driver='sin',
)


def manhattan_kernel(L, d):
    pairs = []
    for di in range(-d, d + 1):
        for dj in range(-d, d + 1):
            if abs(di) + abs(dj) <= d and not (di == 0 and dj == 0):
                pairs.append((di, dj))
    return np.array(pairs, dtype=np.int32)


class Simulation:
    def __init__(self, params=None):
        self.p = dict(DEFAULT)
        if params:
            self.p.update(params)
        for k, v in self.p.items():
            setattr(self, k, v)
        self.rng = np.random.default_rng(self.seed if self.seed is not None else None)
        self.init_environment()
        self.init_population()
        self.kernel = {d: manhattan_kernel(self.L, d) for d in range(1, self.d_max + 1)}
        self.history = []

    def init_environment(self):
        self.eta = np.zeros((self.L, self.L))
        self.theta = np.zeros((self.L, self.L))
        self.update_environment(0)

    def update_environment(self, t):
        A, f, sigma_e, rho = self.A, self.f, self.sigma_e, self.rho
        L = self.L
        wave = A * np.cos(2 * np.pi * (np.arange(L) / L - f * t))
        if sigma_e > 0:
            innov = self.rng.normal(0, sigma_e, size=(L, L))
            self.eta = rho * self.eta + np.sqrt(max(0.0, 1.0 - rho**2)) * innov
        else:
            self.eta.fill(0.0)
        self.theta = wave[None, :] + self.eta

    def init_population(self):
        L, K = self.L, self.K
        self.total_slots = L * L * K
        total = self.total_slots
        self.z = self.rng.normal(0.5, 0.1, size=total).astype(np.float32)
        self.d_base = np.full(total, 2, dtype=np.int16)
        self.alpha = np.zeros(total, dtype=np.float32)
        self.p_base = np.full(total, 0.05, dtype=np.float32)
        self.beta = np.zeros(total, dtype=np.float32)
        self.h0 = np.full(total, 0.2, dtype=np.float32)
        self.hb = np.zeros(total, dtype=np.float32)
        self.cell_id = np.repeat(np.arange(L * L, dtype=np.int32), K)
        self.alive = np.ones(total, dtype=np.bool_)
        max_bank = max(self.K_bank * L * L, 1000)
        self.bank_z = deque(maxlen=max_bank)
        self.bank_d = deque(maxlen=max_bank)
        self.bank_alpha = deque(maxlen=max_bank)
        self.bank_p = deque(maxlen=max_bank)
        self.bank_beta = deque(maxlen=max_bank)
        self.bank_h0 = deque(maxlen=max_bank)
        self.bank_hb = deque(maxlen=max_bank)

    def step(self, t):
        alive_idx = np.nonzero(self.alive)[0]
        n = alive_idx.size
        if n == 0:
            return False
        cells = self.cell_id[alive_idx]
        theta_vals = self.theta.ravel()[cells]
        theta_flat = self.theta.ravel()
        spatial_cue = (1.0 - self.sigma_w) * theta_vals + self.sigma_w * theta_flat.mean()
        cue_noise = self.rng.normal(0, self.sigma_cue, size=n)
        z_dev = self.z[alive_idx] + self.alpha[alive_idx] * (theta_vals - self.z[alive_idx]) + cue_noise
        z_dev = np.clip(z_dev, -np.pi, np.pi)
        d_eff = self.d_base[alive_idx] + np.round(self.beta[alive_idx] * (theta_vals - spatial_cue)).astype(np.int16)
        d_eff = np.clip(d_eff, 1, self.d_max)
        cue_dev = theta_vals - self.z[alive_idx]
        cue_spatial_dev = theta_vals - spatial_cue
        p_emig = self.p_base[alive_idx] + self.h0[alive_idx] * cue_dev + self.hb[alive_idx] * cue_spatial_dev
        p_emig = np.clip(p_emig, 0.0, 1.0)
        plast_sum = self.alpha[alive_idx] + self.beta[alive_idx] + self.h0[alive_idx] + self.hb[alive_idx]
        cost_move = self.c_move * (d_eff.astype(np.float32) / self.d_max)
        cost_plast = self.c_plast * (plast_sum / max(1.0, self.alpha_max))
        s_prob = self.s_bank - cost_move - cost_plast
        s_prob = np.clip(s_prob, 0.01, 1.0)
        survivors = alive_idx[self.rng.random(n) < s_prob]
        if survivors.size == 0:
            return False
        sur_cells = self.cell_id[survivors]
        sur_d = np.clip(self.d_base[survivors] + np.round(self.beta[survivors] *
                         (theta_flat[sur_cells] - ((1.0 - self.sigma_w) * theta_flat[sur_cells] +
                          self.sigma_w * theta_flat.mean()))).astype(np.int16), 1, self.d_max)
        sur_p = self.p_base[survivors] + self.h0[survivors] * (theta_flat[sur_cells] - self.z[survivors]) + \
                self.hb[survivors] * (theta_flat[sur_cells] - ((1.0 - self.sigma_w) * theta_flat[sur_cells] +
                                       self.sigma_w * theta_flat.mean()))
        sur_p = np.clip(sur_p, 0.0, 1.0)
        movers = survivors[self.rng.random(survivors.size) < sur_p]
        new_cells = sur_cells.copy()
        if movers.size > 0:
            new_cells_moved = self._move_cells(sur_cells[np.isin(survivors, movers)],
                                                self.d_base[movers], self.beta[movers],
                                                theta_flat, self.L)
            new_cells[np.isin(survivors, movers)] = new_cells_moved
        z_dev_sur = self.z[survivors] + self.alpha[survivors] * (theta_flat[sur_cells] - self.z[survivors])
        z_dev_sur = np.clip(z_dev_sur, -np.pi, np.pi)
        mal = (z_dev_sur - theta_flat[new_cells]) ** 2
        h_eff = self.h0[survivors] + self.hb[survivors]
        fitness = np.exp(-0.5 * mal * (1.0 + h_eff))
        cell_counts = np.bincount(new_cells, minlength=self.L * self.L)
        empty_cells = np.nonzero(cell_counts == 0)[0]
        n_recruits = 0
        bank_indices = None
        if empty_cells.size > 0 and len(self.bank_z) > 0:
            n_empty_slots = np.sum(self.K - cell_counts[empty_cells])
            n_recruits = min(n_empty_slots, self.K_bank, len(self.bank_z))
            if n_recruits > 0:
                bank_indices = self.rng.choice(len(self.bank_z), size=n_recruits, replace=False)
        chosen_list = []
        for cid in range(self.L * self.L):
            in_cell = np.nonzero(new_cells == cid)[0]
            if in_cell.size == 0:
                continue
            n_pick = self.K if in_cell.size >= self.K else self.K
            probs = fitness[in_cell]
            psum = probs.sum()
            if psum <= 0:
                picked = self.rng.choice(in_cell, size=n_pick, replace=True)
            else:
                picked = self.rng.choice(in_cell, size=n_pick, p=probs / psum, replace=True)
            chosen_list.append(survivors[picked])
        if n_recruits > 0:
            rec_pos = 0
            self.rng.shuffle(empty_cells)
            for cid in empty_cells:
                if rec_pos >= n_recruits:
                    break
                slots = self.K - cell_counts[cid]
                take = min(slots, n_recruits - rec_pos)
                chosen_list.append(-(bank_indices[rec_pos:rec_pos + take] + 1))
                rec_pos += take
        parents = np.concatenate(chosen_list).astype(np.int32) if chosen_list else np.empty(0, dtype=np.int32)
        m = parents.size
        if m == 0:
            return False
        from_bank = parents < 0
        n_bank = int(from_bank.sum())
        new_cell_arr = np.empty(m, dtype=np.int32)
        regular = parents >= 0
        reg_idx = parents[regular]
        new_cell_arr[regular] = self.cell_id[reg_idx]
        if n_bank > 0:
            bank_z = np.array(self.bank_z, dtype=np.float32)
            bank_d = np.array(self.bank_d, dtype=np.int16)
            bank_alpha = np.array(self.bank_alpha, dtype=np.float32)
            bank_p = np.array(self.bank_p, dtype=np.float32)
            bank_beta = np.array(self.bank_beta, dtype=np.float32)
            bank_h0 = np.array(self.bank_h0, dtype=np.float32)
            bank_hb = np.array(self.bank_hb, dtype=np.float32)
            cell_counts2 = cell_counts.copy()
            assignments = []
            self.rng.shuffle(empty_cells)
            rec_pos = 0
            for cid in empty_cells:
                if rec_pos >= n_bank:
                    break
                slots = self.K - cell_counts2[cid]
                take = min(slots, n_bank - rec_pos)
                assignments.extend([cid] * take)
                cell_counts2[cid] += take
                rec_pos += take
            assignments = np.array(assignments, dtype=np.int32)
            new_cell_arr[from_bank] = assignments
        new_z = np.empty(m, dtype=np.float32)
        new_d = np.empty(m, dtype=np.int16)
        new_alpha = np.empty(m, dtype=np.float32)
        new_p = np.empty(m, dtype=np.float32)
        new_beta = np.empty(m, dtype=np.float32)
        new_h0 = np.empty(m, dtype=np.float32)
        new_hb = np.empty(m, dtype=np.float32)
        if regular.any():
            ri = parents[regular]
            new_z[regular] = np.clip(self.z[ri] + self.rng.normal(0, self.mu_z, size=regular.sum()), -np.pi, np.pi)
            new_d[regular] = np.clip(np.round(self.d_base[ri] + self.rng.normal(0, self.mu_d, size=regular.sum())).astype(np.int16), 1, self.d_max)
            new_alpha[regular] = np.clip(self.alpha[ri] + self.rng.normal(0, self.mu_alpha, size=regular.sum()), 0, self.alpha_max)
            new_p[regular] = np.clip(self.p_base[ri] + self.rng.normal(0, self.mu_p, size=regular.sum()), 0.001, 0.999)
            new_beta[regular] = np.clip(self.beta[ri] + self.rng.normal(0, self.mu_beta, size=regular.sum()), 0, self.beta_max)
            new_h0[regular] = np.clip(self.h0[ri] + self.rng.normal(0, self.mu_h0, size=regular.sum()), 0, 5.0)
            new_hb[regular] = np.clip(self.hb[ri] + self.rng.normal(0, self.mu_hb, size=regular.sum()), 0, self.hb_max)
        if n_bank > 0:
            bidx = -parents[from_bank] - 1
            new_z[from_bank] = np.clip(bank_z[bidx] + self.rng.normal(0, self.mu_z, size=n_bank), -np.pi, np.pi)
            new_d[from_bank] = np.clip(np.round(bank_d[bidx] + self.rng.normal(0, self.mu_d, size=n_bank)).astype(np.int16), 1, self.d_max)
            new_alpha[from_bank] = np.clip(bank_alpha[bidx] + self.rng.normal(0, self.mu_alpha, size=n_bank), 0, self.alpha_max)
            new_p[from_bank] = np.clip(bank_p[bidx] + self.rng.normal(0, self.mu_p, size=n_bank), 0.001, 0.999)
            new_beta[from_bank] = np.clip(bank_beta[bidx] + self.rng.normal(0, self.mu_beta, size=n_bank), 0, self.beta_max)
            new_h0[from_bank] = np.clip(bank_h0[bidx] + self.rng.normal(0, self.mu_h0, size=n_bank), 0, 5.0)
            new_hb[from_bank] = np.clip(bank_hb[bidx] + self.rng.normal(0, self.mu_hb, size=n_bank), 0, self.hb_max)
        self.alive[:] = False
        self.alive[:m] = True
        self.z[:m] = new_z
        self.d_base[:m] = new_d
        self.alpha[:m] = new_alpha
        self.p_base[:m] = new_p
        self.beta[:m] = new_beta
        self.h0[:m] = new_h0
        self.hb[:m] = new_hb
        self.cell_id[:m] = new_cell_arr
        if t >= self.burn_in and survivors.size > 0:
            n_store = int(self.s_bank * survivors.size)
            if n_store > len(survivors):
                n_store = len(survivors)
            if n_store > 0:
                store_idx = self.rng.choice(survivors, size=n_store, replace=False)
                for k in store_idx:
                    self.bank_z.append(float(self.z[k]))
                    self.bank_d.append(int(self.d_base[k]))
                    self.bank_alpha.append(float(self.alpha[k]))
                    self.bank_p.append(float(self.p_base[k]))
                    self.bank_beta.append(float(self.beta[k]))
                    self.bank_h0.append(float(self.h0[k]))
                    self.bank_hb.append(float(self.hb[k]))
        self.log(t)
        return True

    def _move_cells(self, cells, d_base, beta, theta_flat, L):
        n = cells.size
        if n == 0:
            return np.array([], dtype=np.int32)
        spatial_cue = (1.0 - self.sigma_w) * theta_flat[cells] + self.sigma_w * theta_flat.mean()
        d_eff = d_base + np.round(beta * (theta_flat[cells] - spatial_cue)).astype(np.int16)
        d_eff = np.clip(d_eff, 1, self.d_max)
        i = cells // L
        j = cells % L
        new_cells = np.empty(n, dtype=np.int32)
        for d in range(1, self.d_max + 1):
            mask = d_eff == d
            if not mask.any():
                continue
            idx = np.nonzero(mask)[0]
            kernel = self.kernel[d]
            draws = self.rng.integers(0, len(kernel), size=idx.size)
            di = kernel[draws, 0]
            dj = kernel[draws, 1]
            new_i = (i[idx] + di) % L
            new_j = (j[idx] + dj) % L
            new_cells[idx] = new_i * L + new_j
        return new_cells

    def log(self, t):
        alive = self.alive
        n = int(alive.sum())
        cells = self.cell_id[alive]
        theta_vals = self.theta.ravel()[cells]
        z_vals = self.z[alive]
        d_vals = self.d_base[alive]
        p_vals = self.p_base[alive]
        h_eff = self.h0[alive] + self.hb[alive]
        corr_cue_d = float(np.corrcoef(theta_vals, d_vals)[0, 1]) if n > 1 else 0.0
        corr_cue_p = float(np.corrcoef(theta_vals, p_vals)[0, 1]) if n > 1 else 0.0
        corr_cue_h = float(np.corrcoef(theta_vals, h_eff)[0, 1]) if n > 1 else 0.0
        mal = float(np.mean((z_vals - theta_vals) ** 2))
        total_plast = self.alpha[alive].mean() + self.beta[alive].mean() + self.hb[alive].mean()
        spatial_ratio = (self.alpha[alive].mean() + self.beta[alive].mean()) / total_plast if total_plast > 0 else 0.0
        self.history.append({
            't': t,
            'N': n,
            'mean_z': float(z_vals.mean()),
            'mean_d_base': float(d_vals.mean()),
            'mean_alpha': float(self.alpha[alive].mean()),
            'mean_p_base': float(p_vals.mean()),
            'mean_beta': float(self.beta[alive].mean()),
            'mean_h0': float(self.h0[alive].mean()),
            'mean_hb': float(self.hb[alive].mean()),
            'maladaptation': mal,
            'corr_cue_d': corr_cue_d,
            'corr_cue_p': corr_cue_p,
            'corr_cue_h': corr_cue_h,
            'spatial_ratio': spatial_ratio,
        })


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
    OUT_DIR = 'world_c_results/cycle21_noise_threshold_v2'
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
    counter = 0
    for combo in itertools.product(*param_grid.values()):
        p = dict(zip(param_grid.keys(), combo))
        for rep in range(replicates):
            pp = dict(base)
            pp.update(p)
            pp['seed'] = 20000 + rep * 10000 + counter
            tasks.append(pp)
            counter += 1

    t0 = time.time()
    with Pool(n_workers) as pool:
        results = pool.map(simulate_one, tasks)
    elapsed = time.time() - t0
    results = [r for r in results if r is not None]
    df = pd.DataFrame(results)
    df.to_csv(os.path.join(OUT_DIR, 'raw_results.csv'), index=False)

    df['abs_spatial'] = df['mean_alpha'].abs() + df['mean_beta'].abs()
    df['abs_temporal'] = df['mean_h0'].abs() + df['mean_hb'].abs()
    df['S_abs'] = df['abs_spatial'] / (df['abs_spatial'] + df['abs_temporal'])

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
                'L': L, 'sigma_e': se, 'N': len(sub),
                'intercept': m.intercept_,
                'slope_sigma_w': m.coef_[0],
                'mean_S_abs': y.mean(),
            })
    reg_df = pd.DataFrame(regs)
    reg_df.to_csv(os.path.join(OUT_DIR, 'regressions_by_noise.csv'), index=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    palette = plt.cm.viridis(np.linspace(0, 1, len(param_grid['sigma_e'])))
    for se, color in zip(sorted(df['sigma_e'].unique()), palette):
        sub = df[(df['L'] == 16) & (df['sigma_e'] == se)]
        gb = sub.groupby('sigma_w')['S_abs'].agg(['mean', 'std']).reset_index()
        ax.errorbar(gb['sigma_w'], gb['mean'], yerr=gb['std'], marker='o',
                    capsize=3, label=f'σ_e={se:.1f}', color=color)
    ax.set_xlabel('Spatial cue width σ_w')
    ax.set_ylabel('Spatial plasticity share S_abs')
    ax.set_title('Geometry dependence under environmental noise (L=16)')
    ax.set_ylim(0, 1)
    ax.legend(title='Env. noise', fontsize=8, loc='best')
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, 'S_abs_vs_sigma_w_by_noise.png'), dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    for L in sorted(reg_df['L'].unique()):
        sub = reg_df[reg_df['L'] == L].sort_values('sigma_e')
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

    overall = LinearRegression().fit(df[['sigma_w', 'sigma_e', 'L']], df['S_abs'])
    r2 = overall.score(df[['sigma_w', 'sigma_e', 'L']], df['S_abs'])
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
    print(f'Mean S_abs={df["S_abs"].mean():.3f}, slope range=[{reg_df["slope_sigma_w"].min():.4f},{reg_df["slope_sigma_w"].max():.4f}]')


if __name__ == '__main__':
    main()
