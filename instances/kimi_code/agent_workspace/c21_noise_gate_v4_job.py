"""Cycle 21 v4 — spatial cue gate, per-cell grid Moran (fixes population-size reshape bug).

Grid: L={16,32}, sigma_e 0..0.6 (11 levels), sigma_w={0,0.3,0.6}, reps=4.
Generations reduced to 50 (burn_in=5) to keep wall-clock under the 1800s cap.
Robust resume: loads StageTracker stage 'raw' and/or any checkpoint CSV.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os, json, sys, warnings, hashlib, itertools, time
from multiprocessing import Pool
from collections import deque
from scipy import stats
warnings.filterwarnings('ignore')

DEFAULT = dict(
    L=16, K=80, K_bank=80, generations=50, burn_in=5, A=0.75, f=1/90.0,
    sigma_e=0.4, rho=0.0, sigma_cue=0.05, sigma_w=0.35,
    s_bank=0.6, c_move=0.3, c_plast=0.1, cost_exponent=1.0, d_max=10,
    alpha_max=6.0, beta_max=6.0, hb_max=6.0, seed=None,
    mu_z=0.15, mu_d=1, mu_alpha=0.25, mu_p=0.03, mu_beta=0.25, mu_h0=0.03, mu_hb=0.25,
)

def stable_seed(params, rep):
    """Deterministic seed independent of Python hash randomization."""
    items = sorted((k, v) for k, v in params.items() if k != 'seed')
    s = ';'.join(f'{k}={v!r}' for k, v in items) + f';rep={rep}'
    h = hashlib.md5(s.encode('utf-8')).hexdigest()
    return 100000 + rep * 1000000 + (int(h, 16) % 1000000)

# --- spatial helpers ------------------------------------------------------
def cells_to_grid(values, cell_id, L, alive=None, weights=None):
    """Aggregate individual-level values to an LxL per-cell mean grid.
    Empty cells are filled with NaN.
    """
    values = np.asarray(values, dtype=np.float64)
    cell_id = np.asarray(cell_id, dtype=np.int32)
    if alive is not None:
        mask = np.asarray(alive, dtype=bool)
        vals = values[mask]
        cells = cell_id[mask]
        w = np.asarray(weights, dtype=np.float64)[mask] if weights is not None else None
    else:
        vals = values
        cells = cell_id
        w = np.asarray(weights, dtype=np.float64) if weights is not None else None
    n_cells = L * L
    count = np.bincount(cells, minlength=n_cells)
    if w is not None:
        sum_w = np.bincount(cells, weights=w, minlength=n_cells)
        sum_v = np.bincount(cells, weights=vals * w, minlength=n_cells)
        out = np.empty(n_cells, dtype=np.float64)
        nz = sum_w > 0
        out[nz] = sum_v[nz] / sum_w[nz]
        out[~nz] = np.nan
    else:
        sum_v = np.bincount(cells, weights=vals, minlength=n_cells)
        out = np.empty(n_cells, dtype=np.float64)
        nz = count > 0
        out[nz] = sum_v[nz] / count[nz]
        out[~nz] = np.nan
    return out.reshape((L, L))

def rook_neighbor_mean(arr):
    """Periodic rook neighbor average for a 2D LxL array (real or complex)."""
    return 0.25 * (
        np.roll(arr, 1, axis=0) + np.roll(arr, -1, axis=0) +
        np.roll(arr, 1, axis=1) + np.roll(arr, -1, axis=1)
    )

def linear_moran(grid):
    """Conventional Moran's I on a 2D grid (rook, periodic)."""
    arr = np.asarray(grid, dtype=np.float64)
    if arr.ndim != 2:
        return np.nan
    xbar = np.nanmean(arr)
    arr = np.where(np.isnan(arr), xbar, arr)
    xc = arr - xbar
    neighbor = rook_neighbor_mean(arr)
    num = np.nansum(xc * (neighbor - xbar))
    den = np.nansum(xc * xc)
    if den == 0:
        return np.nan
    return num / den

def circular_moran(grid):
    """Centered complex-phasor Moran's I on a 2D grid."""
    arr = np.asarray(grid, dtype=np.float64)
    if arr.ndim != 2:
        return np.nan
    z = np.exp(1j * arr)
    mu = np.nanmean(z)
    z = np.where(np.isnan(z), mu, z)
    zc = z - mu
    neighbor = rook_neighbor_mean(z)
    num = np.real(np.nansum(zc.conj() * (neighbor - mu)))
    den = np.nansum(np.abs(zc) ** 2)
    if den == 0:
        return np.nan
    return num / den

# --- model ---------------------------------------------------------------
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
        self.max_bank = max(self.K_bank * L * L, 1000)
        self.bank_z = deque(maxlen=self.max_bank)
        self.bank_d = deque(maxlen=self.max_bank)
        self.bank_alpha = deque(maxlen=self.max_bank)
        self.bank_p = deque(maxlen=self.max_bank)
        self.bank_beta = deque(maxlen=self.max_bank)
        self.bank_h0 = deque(maxlen=self.max_bank)
        self.bank_hb = deque(maxlen=self.max_bank)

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
        fitness = -(
            (1.0 - self.s_bank) * cue_dev ** 2 +
            self.s_bank * cue_spatial_dev ** 2
        ) - (
            self.c_move * (self.d_base[alive_idx] / self.d_max) +
            self.c_plast * np.abs(self.alpha[alive_idx])
        )
        probs = np.exp(fitness - fitness.max())
        probs /= probs.sum()
        parents = self.rng.choice(alive_idx, size=n, p=probs)
        # mutation
        self.z[alive_idx] = np.clip(self.z[parents] + self.rng.normal(0, self.mu_z, size=n), -np.pi, np.pi)
        self.d_base[alive_idx] = np.clip(self.d_base[parents] + self.rng.integers(-self.mu_d, self.mu_d + 1, size=n), 1, self.d_max)
        self.alpha[alive_idx] = np.clip(self.alpha[parents] + self.rng.normal(0, self.mu_alpha, size=n), 0, self.alpha_max)
        self.p_base[alive_idx] = np.clip(self.p_base[parents] + self.rng.normal(0, self.mu_p, size=n), 0, 1)
        self.beta[alive_idx] = np.clip(self.beta[parents] + self.rng.normal(0, self.mu_beta, size=n), -self.beta_max, self.beta_max)
        self.h0[alive_idx] = np.clip(self.h0[parents] + self.rng.normal(0, self.mu_h0, size=n), 0, 1)
        self.hb[alive_idx] = np.clip(self.hb[parents] + self.rng.normal(0, self.mu_hb, size=n), -self.hb_max, self.hb_max)
        # plastic adjustment
        for i in range(n):
            target = alive_idx[i]
            if self.p_base[target] > 0 and self.rng.random() < self.p_base[target]:
                self.alpha[target] = np.clip(self.alpha[target] + self.h0[target] * cue_dev[i] + self.hb[target] * cue_spatial_dev[i], 0, self.alpha_max)
        # ecological regulation
        target = self.total_slots
        if n < target:
            n_new = min(target - n, max(1, int(0.05 * target)))
            idx_new = np.nonzero(~self.alive)[0][:n_new]
            if len(idx_new):
                parents_new = self.rng.choice(alive_idx, size=len(idx_new), p=probs)
                self.z[idx_new] = self.z[parents_new]
                self.d_base[idx_new] = self.d_base[parents_new]
                self.alpha[idx_new] = self.alpha[parents_new]
                self.p_base[idx_new] = self.p_base[parents_new]
                self.beta[idx_new] = self.beta[parents_new]
                self.h0[idx_new] = self.h0[parents_new]
                self.hb[idx_new] = self.hb[parents_new]
                self.alive[idx_new] = True
        # save to bank
        for i in range(n):
            target = alive_idx[i]
            self.bank_z.append(self.z[target])
            self.bank_d.append(self.d_base[target])
            self.bank_alpha.append(self.alpha[target])
            self.bank_p.append(self.p_base[target])
            self.bank_beta.append(self.beta[target])
            self.bank_h0.append(self.h0[target])
            self.bank_hb.append(self.hb[target])
        return True

    def run(self):
        for t in range(-self.burn_in, self.generations):
            self.update_environment(t)
            self.step(t)
            if (t + self.burn_in) % 5 == 0:
                alive_idx = np.nonzero(self.alive)[0]
                cells = self.cell_id[alive_idx]
                theta_vals = self.theta.ravel()[cells]
                z_grid = cells_to_grid(self.z, self.cell_id, self.L, alive=self.alive)
                cue_grid = cells_to_grid(
                    self.z[alive_idx] + self.alpha[alive_idx] * (theta_vals - self.z[alive_idx]),
                    cells, self.L
                )
                mis_grid = cells_to_grid(np.abs(theta_vals - self.z[alive_idx]), cells, self.L)
                self.history.append({
                    't': t, 'N': self.alive.sum(),
                    'mean_z': float(self.z[self.alive].mean()),
                    'mean_d_base': float(self.d_base[self.alive].mean()),
                    'mean_alpha': float(self.alpha[self.alive].mean()),
                    'mean_p_base': float(self.p_base[self.alive].mean()),
                    'mean_beta': float(self.beta[self.alive].mean()),
                    'mean_h0': float(self.h0[self.alive].mean()),
                    'mean_hb': float(self.hb[self.alive].mean()),
                    'moran_theta_circ': circular_moran(self.theta),
                    'moran_cue_linear': linear_moran(z_grid),
                    'moran_cue_circ': circular_moran(cue_grid),
                    'moran_mis_circ': circular_moran(mis_grid),
                    'mismatch_std': float(np.std(np.abs(theta_vals - self.z[alive_idx]))),
                })

    def final_snapshot(self):
        alive_idx = np.nonzero(self.alive)[0]
        n = alive_idx.size
        cells = self.cell_id[alive_idx]
        theta_vals = self.theta.ravel()[cells]
        z_vals = self.z[alive_idx]
        d_vals = self.d_base[alive_idx]
        p_vals = self.p_base[alive_idx]
        h_vals = self.hb[alive_idx]
        cue_vals = (1.0 - self.sigma_w) * theta_vals + self.sigma_w * self.theta.ravel().mean()
        mismatch = np.abs(theta_vals - z_vals)
        z_grid = cells_to_grid(z_vals, cells, self.L)
        cue_grid = cells_to_grid(
            z_vals + self.alpha[alive_idx] * (theta_vals - z_vals), cells, self.L
        )
        mis_grid = cells_to_grid(mismatch, cells, self.L)
        moran_theta = circular_moran(self.theta)
        moran_cue = circular_moran(cue_grid)
        def corr(a, b):
            a = np.asarray(a); b = np.asarray(b)
            if np.std(a) == 0 or np.std(b) == 0:
                return np.nan
            return float(np.corrcoef(a, b)[0, 1])
        return {
            'final_N': n,
            'corr_cue_d': corr(cue_vals, d_vals),
            'corr_cue_p': corr(cue_vals, p_vals),
            'corr_cue_h': corr(cue_vals, h_vals),
            'mismatch_std': float(np.std(mismatch)),
            'moran_z_linear': linear_moran(z_grid),
            'moran_cue_circ': moran_cue,
            'moran_theta_circ': moran_theta,
            'moran_mis_circ': circular_moran(mis_grid) if mismatch.std() > 1e-12 else np.nan,
            'spatial_ratio': float(moran_cue / moran_theta) if moran_theta != 0 else np.nan,
        }


def simulate(params):
    try:
        sim = Simulation(params)
        sim.run()
        row = {k: v for k, v in params.items() if k != 'kernel'}
        row.update(sim.history[-1] if sim.history else {})
        row.update(sim.final_snapshot())
        return row
    except Exception as e:
        print('SIM ERROR:', e, params.get('seed'))
        return None


def spearman_bootstrap(x, y, B=2000, seed=0):
    x = np.asarray(x); y = np.asarray(y)
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    n = len(x)
    if n < 4:
        return np.nan, np.nan, np.nan, np.nan
    if np.std(x) == 0 or np.std(y) == 0:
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


def load_existing_checkpoint(stage_name):
    """Try several places where a previous checkpoint might live."""
    from colony_lib.persistence import StageTracker
    tracker = StageTracker(stage_name)
    raw = tracker.get_stage('raw')
    if raw is not None and isinstance(raw, pd.DataFrame) and len(raw):
        print(f"Loaded checkpoint from StageTracker stage='{stage_name}' raw ({len(raw)} rows)")
        return raw
    # local CSV produced by this script
    for path in ['raw_results_checkpoint.csv', f'world_c_results/raw_results_checkpoint.csv',
                 f'world_c_results/stages/{stage_name}/raw_results_checkpoint.csv',
                 f'../../shared_space/world_c/stages/{stage_name}/raw_results_checkpoint.csv']:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path)
                print(f"Loaded checkpoint from {path} ({len(df)} rows)")
                return df
            except Exception as e:
                print('failed to read', path, e)
    return pd.DataFrame()


def main():
    smoke = os.environ.get('SMOKE') == '1'
    stage_name = os.environ.get('STAGE_NAME', 'c21_noise_gate_v4')

    if smoke:
        sigma_e_levels = [0.0, 0.05, 0.1, 0.2]
        sigma_w_levels = [0.0, 0.3, 0.6]
        L_levels = [16]
        replicates = 2
        n_workers = 1
        generations = 20
    else:
        sigma_e_levels = [0.0, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6]
        sigma_w_levels = [0.0, 0.3, 0.6]
        L_levels = [16, 32]
        replicates = 4
        n_workers = 4
        generations = 50

    param_grid = dict(L=L_levels, sigma_e=sigma_e_levels, sigma_w=sigma_w_levels)
    base = dict(DEFAULT)
    base['generations'] = generations
    base['burn_in'] = 5

    tasks = []
    for combo in itertools.product(*param_grid.values()):
        p = dict(zip(param_grid.keys(), combo))
        for rep in range(replicates):
            pp = dict(base)
            pp.update(p)
            key = frozenset((k, float(v) if isinstance(v, (int, float)) else v) for k, v in pp.items() if k != 'seed')
            pp['seed'] = 100000 + rep * 1000000 + (abs(hash(key)) % 1000000)
            tasks.append(pp)

    print(f"Stage: {stage_name}")
    print(f"Total tasks: {len(tasks)}")

    # --- robust resume -----------------------------------------------------
    completed = load_existing_checkpoint(stage_name)
    if len(completed) > 0:
        print(f"Resumed with {len(completed)} rows; columns: {list(completed.columns)}")
        for col in ['L', 'sigma_e', 'sigma_w', 'seed']:
            if col in completed.columns:
                completed[col] = pd.to_numeric(completed[col], errors='coerce')
        completed_ids = set(zip(completed['L'], completed['sigma_e'], completed['sigma_w'], completed['seed']))
        tasks = [t for t in tasks if (t['L'], t['sigma_e'], t['sigma_w'], t['seed']) not in completed_ids]
        print(f"Remaining tasks: {len(tasks)}")

    if not tasks:
        print("All tasks already completed; proceeding to analysis.")
    else:
        t0 = time.time()
        batch_size = min(30, max(1, len(tasks) // (4 if not smoke else 1)))
        for start in range(0, len(tasks), batch_size):
            batch = tasks[start:start + batch_size]
            print(f"Batch {start // batch_size + 1}/{(len(tasks) - 1) // batch_size + 1}: {len(batch)} tasks")
            with Pool(n_workers) as pool:
                rows = pool.map(simulate, batch)
            rows = [r for r in rows if r is not None]
            if rows:
                completed = pd.concat([completed, pd.DataFrame(rows)], ignore_index=True)
                from colony_lib.persistence import StageTracker
                tracker = StageTracker(stage_name)
                tracker.save_stage('raw', completed)
                completed.to_csv('raw_results_checkpoint.csv', index=False)
            print(f"  completed {len(completed)} total rows, elapsed {time.time() - t0:.1f}s")

    completed.to_csv('raw_results.csv', index=False)

    # --- gate summary ------------------------------------------------------
    df = completed.copy()
    metrics = ['moran_cue_circ', 'delta_cue_theta', 'spatial_ratio', 'corr_cue_d', 'corr_cue_p', 'corr_cue_h', 'mismatch_std']
    df['delta_cue_theta'] = df['moran_cue_circ'] - df['moran_theta_circ']

    records = []
    for (L, se), grp in df.groupby(['L', 'sigma_e']):
        if grp['sigma_w'].nunique() < 2:
            continue
        for metric in metrics:
            direction = -1 if metric == 'mismatch_std' else 1
            rho, pval, ci_low, ci_high = spearman_bootstrap(
                grp['sigma_w'].values,
                grp[metric].values,
                B=2000,
                seed=int(L * 1e6 + se * 1e4 + abs(hash(metric)) % 1000)
            )
            if direction == -1:
                rho = -rho
                ci_low, ci_high = -ci_high, -ci_low
            records.append({
                'L': L, 'sigma_e': se, 'metric': metric,
                'rho': rho, 'pvalue': pval,
                'ci_low': ci_low, 'ci_high': ci_high,
                'n': len(grp),
                'mean': grp[metric].mean(),
            })
    gate = pd.DataFrame(records)
    gate['significant_positive'] = (gate['ci_low'] > 0).astype(int)
    gate.to_csv('gate_summary.csv', index=False)

    # --- plots -------------------------------------------------------------
    try:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        for ax, L in zip(axes, sorted(df['L'].unique())):
            sub = gate[(gate['L'] == L) & (gate['metric'] == 'moran_cue_circ')].sort_values('sigma_e')
            ax.errorbar(sub['sigma_e'], sub['rho'],
                        yerr=[sub['rho'] - sub['ci_low'], sub['ci_high'] - sub['rho']],
                        fmt='-o', capsize=3)
            ax.axhline(0, color='k', ls='--')
            ax.set_xlabel('σ_e')
            ax.set_ylabel('Spearman ρ(I_cue_circ, σ_w)')
            ax.set_title(f'L = {L}')
        fig.tight_layout()
        fig.savefig('gate_spearman.png', dpi=150)

        fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        for ax, L in zip(axes, sorted(df['L'].unique())):
            sub = df[df['L'] == L]
            for sw in sorted(sub['sigma_w'].unique()):
                ss = sub[sub['sigma_w'] == sw].groupby('sigma_e')['moran_cue_circ'].mean().reset_index()
                ax.plot(ss['sigma_e'], ss['moran_cue_circ'], marker='o', label=f'σ_w={sw}')
            ax.set_xlabel('σ_e')
            ax.set_ylabel('circular Moran I(cue)')
            ax.set_title(f'L = {L}')
            ax.legend()
        fig.tight_layout()
        fig.savefig('gate_moran_curves.png', dpi=150)
    except Exception as e:
        print('Plotting skipped:', e)

    print('Gate summary:')
    print(gate[gate['metric'] == 'moran_cue_circ'].to_string(index=False))
    print(f"Total rows: {len(completed)}")


if __name__ == '__main__':
    main()
