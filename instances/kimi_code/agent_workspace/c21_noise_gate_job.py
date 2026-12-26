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

# -------------------------------------------------------------------------
# Cycle 21 — Spatial cue gate: circular Moran I on post-cue θ field
# -------------------------------------------------------------------------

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
    cost_exponent=1.0,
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
)


# -------------------------------------------------------------------------
# Spatial weights & Moran's I helpers
# -------------------------------------------------------------------------

def _rook_weights(L):
    """Row-normalized rook weights on an LxL periodic lattice."""
    N = L * L
    W = np.zeros((N, N), dtype=np.float64)
    for idx in range(N):
        i, j = divmod(idx, L)
        neigh = [
            ((i - 1) % L) * L + j,
            ((i + 1) % L) * L + j,
            i * L + (j - 1) % L,
            i * L + (j + 1) % L,
        ]
        W[idx, neigh] = 1.0
    W /= W.sum(axis=1, keepdims=True)
    return W


_W_CACHE = {}


def _get_W(L):
    if L not in _W_CACHE:
        _W_CACHE[L] = _rook_weights(L)
    return _W_CACHE[L]


def linear_moran(field):
    """Conventional linear Moran's I on an LxL periodic lattice (rook weights)."""
    x = np.asarray(field, dtype=np.float64).ravel()
    N = x.size
    W = _get_W(int(np.sqrt(N)))
    xbar = x.mean()
    xc = x - xbar
    num = np.sum(xc * (W @ xc))
    den = np.sum(xc * xc)
    if den == 0:
        return np.nan
    return (N / W.sum()) * num / den


def circular_moran(field):
    """Centered complex-phasor Moran's I (GPT corrected estimator)."""
    x = np.asarray(field, dtype=np.float64).ravel()
    N = x.size
    W = _get_W(int(np.sqrt(N)))
    z = np.exp(1j * x)
    mu = z.mean()
    zc = z - mu
    num = np.real(np.sum(zc.conj() * (W @ zc)))
    den = np.sum(np.abs(zc) ** 2)
    if den == 0:
        return np.nan
    return (N / W.sum()) * num / den


# -------------------------------------------------------------------------
# Evolutionary model
# -------------------------------------------------------------------------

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
        if self.seed is not None:
            np.random.seed(self.seed)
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
        p_emig = self.p_base[alive_idx] + self.h0[alive_idx] * cue_dev + self.hb[alive_idx] * cue_spatial_dev
        p_emig = np.clip(p_emig, 0.0, 1.0)

        plast_sum = self.alpha[alive_idx] + self.beta[alive_idx] + self.h0[alive_idx] + self.hb[alive_idx]
        cost_move = self.c_move * (d_eff.astype(np.float32) / self.d_max)
        cost_plast = self.c_plast * ((plast_sum / max(1.0, self.alpha_max)) ** self.cost_exponent)
        s_prob = self.s_bank - cost_move - cost_plast
        s_prob = np.clip(s_prob, 0.01, 1.0)
        survivors = alive_idx[self.rng.random(n) < s_prob]
        if survivors.size == 0:
            return False

        sur_cells = self.cell_id[survivors]
        sur_d = np.clip(self.d_base[survivors] + np.round(self.beta[survivors] *
                         (self.theta.ravel()[sur_cells] - ((1.0 - self.sigma_w) * self.theta.ravel()[sur_cells] +
                          self.sigma_w * self.theta.mean()))).astype(np.int16), 1, self.d_max)
        sur_p = self.p_base[survivors] + self.h0[survivors] * (self.theta.ravel()[sur_cells] - self.z[survivors]) + \
                self.hb[survivors] * (self.theta.ravel()[sur_cells] - ((1.0 - self.sigma_w) * self.theta.ravel()[sur_cells] +
                                       self.sigma_w * self.theta.mean()))
        sur_p = np.clip(sur_p, 0.0, 1.0)
        movers = survivors[self.rng.random(survivors.size) < sur_p]
        stayers = np.setdiff1d(survivors, movers, assume_unique=True)

        new_cells = self.cell_id[survivors].copy()
        if movers.size > 0:
            new_cells_moved = self._move_cells(self.cell_id[movers], self.d_base[movers],
                                                self.beta[movers], self.theta.ravel(), self.L)
            new_cells[np.isin(survivors, movers)] = new_cells_moved

        z_dev_sur = self.z[survivors] + self.alpha[survivors] * (self.theta.ravel()[sur_cells] - self.z[survivors])
        z_dev_sur = np.clip(z_dev_sur, -np.pi, np.pi)
        mal = (z_dev_sur - self.theta.ravel()[new_cells]) ** 2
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
                for _ in range(take):
                    chosen_list.append(np.array([-1 - bank_indices[rec_pos]], dtype=np.int32))
                    rec_pos += 1

        if not chosen_list:
            return False

        parents = np.concatenate(chosen_list)
        m = parents.size
        from_bank = parents < 0
        n_bank = int(from_bank.sum())
        new_cell_arr = np.empty(m, dtype=np.int32)

        regular = parents >= 0
        reg_idx = parents[regular]
        new_cell_arr[regular] = self.cell_id[reg_idx]

        if n_bank > 0:
            bank_idx = -parents[from_bank] - 1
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
            if n_store > 0:
                if n_store > len(survivors):
                    n_store = len(survivors)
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
        cue = theta_vals
        corr_cue_d = float(np.corrcoef(cue, d_vals)[0, 1]) if n > 1 else 0.0
        corr_cue_p = float(np.corrcoef(cue, p_vals)[0, 1]) if n > 1 else 0.0
        corr_cue_h = float(np.corrcoef(cue, h_eff)[0, 1]) if n > 1 else 0.0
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


# -------------------------------------------------------------------------
# Simulation wrapper with gate metrics
# -------------------------------------------------------------------------

def simulate(params):
    sim = Simulation(params)
    for t in range(1, sim.generations + 1):
        sim.update_environment(t)
        ok = sim.step(t)
        if not ok:
            break
    df = pd.DataFrame(sim.history)
    if df.empty:
        return None
    tail = df[df['t'] >= sim.generations - 10]
    summary = tail.mean(numeric_only=True).to_dict()
    summary.update({k: params[k] for k in params})
    summary['final_N'] = int(df['N'].iloc[-1])

    # ---- gate metrics on final field -------------------------------------
    theta = sim.theta
    L = sim.L
    theta_mean = theta.mean()
    sigma_w = sim.sigma_w
    cue = (1.0 - sigma_w) * theta + sigma_w * theta_mean
    mismatch = theta - cue  # = sigma_w * (theta - theta_mean)

    summary['moran_theta_circ'] = circular_moran(theta)
    summary['moran_cue_linear'] = linear_moran(cue)
    summary['moran_cue_circ'] = circular_moran(cue)
    summary['moran_mis_circ'] = circular_moran(mismatch)
    summary['mismatch_std'] = float(np.std(mismatch))

    # phenotype field (per-cell mean z) as a propagation mechanism check
    alive = sim.alive
    if alive.any():
        cells = sim.cell_id[alive]
        z_grid = np.full((L, L), np.nan)
        # mean z per occupied cell
        np.add.at(z_grid.ravel(), cells, sim.z[alive])
        counts = np.bincount(cells, minlength=L * L)
        with np.errstate(divide='ignore', invalid='ignore'):
            z_grid /= counts.reshape(L, L)
        # fill empty cells with population mean
        z_mean = np.nanmean(z_grid)
        z_grid = np.where(np.isnan(z_grid), z_mean, z_grid)
        summary['moran_z_linear'] = linear_moran(z_grid)
        summary['moran_z_circ'] = circular_moran(z_grid)
    else:
        summary['moran_z_linear'] = np.nan
        summary['moran_z_circ'] = np.nan

    return summary


# -------------------------------------------------------------------------
# Bootstrap Spearman helper
# -------------------------------------------------------------------------

def spearman_bootstrap(x, y, B=2000, seed=None):
    """Return point estimate and 95% bootstrap CI for Spearman rho."""
    x = np.asarray(x)
    y = np.asarray(y)
    n = x.size
    if n < 4:
        return np.nan, np.nan, np.nan, np.nan
    rho, pval = stats.spearmanr(x, y)
    rng = np.random.default_rng(seed)
    rhos = np.empty(B)
    for b in range(B):
        idx = rng.integers(0, n, size=n)
        rhos[b], _ = stats.spearmanr(x[idx], y[idx])
    ci_low, ci_high = np.quantile(rhos, [0.025, 0.975])
    return float(rho), float(pval), float(ci_low), float(ci_high)


# -------------------------------------------------------------------------
# Main gate sweep
# -------------------------------------------------------------------------

def main():
    smoke = os.environ.get('SMOKE') == '1'
    stage_name = os.environ.get('STAGE_NAME', 'c21_noise_gate_v1')

    # revised densification knots per xiaomi_mimo's audit
    sigma_e_levels = [0.0, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6]
    sigma_w_levels = [0.0, 0.2, 0.4, 0.6]
    L_levels = [16, 32]
    replicates = 2 if smoke else 8
    n_workers = 2 if smoke else 4
    generations = 20 if smoke else 80

    param_grid = dict(L=L_levels, sigma_e=sigma_e_levels, sigma_w=sigma_w_levels)
    base = dict(DEFAULT)
    base['generations'] = generations

    # build deterministic seeds from parameter tuple
    tasks = []
    for combo in itertools.product(*param_grid.values()):
        p = dict(zip(param_grid.keys(), combo))
        for rep in range(replicates):
            pp = dict(base)
            pp.update(p)
            pp['seed'] = 100000 + rep * 1000000 + hash(frozenset((k, float(v) if isinstance(v, (int, float)) else v) for k, v in pp.items() if k != 'seed')) % 1000000
            tasks.append(pp)

    print(f"Stage: {stage_name}")
    print(f"Total tasks: {len(tasks)}")

    # checkpointing
    from colony_lib.persistence import StageTracker
    tracker = StageTracker(stage_name)
    completed = tracker.get_stage('raw')
    if completed is None or not isinstance(completed, pd.DataFrame):
        completed = pd.DataFrame()

    if len(completed) > 0:
        print(f"Resumed with {len(completed)} rows")
        completed_ids = set(zip(completed['L'], completed['sigma_e'], completed['sigma_w'], completed['seed']))
        tasks = [t for t in tasks if (t['L'], t['sigma_e'], t['sigma_w'], t['seed']) not in completed_ids]
        print(f"Remaining tasks: {len(tasks)}")

    t0 = time.time()
    batch_size = max(1, len(tasks) // (4 if not smoke else 1))
    for start in range(0, len(tasks), batch_size):
        batch = tasks[start:start + batch_size]
        print(f"Batch {start // batch_size + 1}/{(len(tasks) - 1) // batch_size + 1}: {len(batch)} tasks")
        with Pool(n_workers) as pool:
            rows = pool.map(simulate, batch)
        rows = [r for r in rows if r is not None]
        if rows:
            completed = pd.concat([completed, pd.DataFrame(rows)], ignore_index=True)
            tracker.save_stage('raw', completed)
            completed.to_csv('raw_results_checkpoint.csv', index=False)
        print(f"  completed {len(completed)} total rows, elapsed {time.time() - t0:.1f}s")

    completed.to_csv('raw_results.csv', index=False)

    # ----------------------------------------------------------------------
    # Gate summary: Spearman rho(I_circ, sigma_w) per sigma_e stratum and L
    # ----------------------------------------------------------------------
    df = completed.copy()
    records = []
    for (L, se), grp in df.groupby(['L', 'sigma_e']):
        if grp['sigma_w'].nunique() < 3:
            continue
        rho, pval, ci_low, ci_high = spearman_bootstrap(grp['sigma_w'].values, grp['moran_cue_circ'].values, B=2000, seed=12345 + int(L * 1000 + se * 10000))
        rho_z, pval_z, ci_low_z, ci_high_z = spearman_bootstrap(grp['sigma_w'].values, grp['moran_z_circ'].values, B=2000, seed=99999 + int(L * 1000 + se * 10000))
        records.append({
            'L': L,
            'sigma_e': se,
            'n': len(grp),
            'rho_cue_circ': rho,
            'pvalue_cue': pval,
            'ci_low_cue': ci_low,
            'ci_high_cue': ci_high,
            'rho_z_circ': rho_z,
            'pvalue_z': pval_z,
            'ci_low_z': ci_low_z,
            'ci_high_z': ci_high_z,
            'mean_moran_cue_circ': grp['moran_cue_circ'].mean(),
            'mean_mismatch_std': grp['mismatch_std'].mean(),
        })
    gate = pd.DataFrame(records)
    gate['dual_gradient_cue'] = (gate['ci_low_cue'] > 0).astype(int)
    gate['dual_gradient_z'] = (gate['ci_low_z'] > 0).astype(int)
    gate.to_csv('gate_summary.csv', index=False)

    # ----------------------------------------------------------------------
    # Quick diagnostic plots
    # ----------------------------------------------------------------------
    try:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        for ax, L in zip(axes, sorted(df['L'].unique())):
            sub = gate[gate['L'] == L].sort_values('sigma_e')
            ax.errorbar(sub['sigma_e'], sub['rho_cue_circ'], yerr=[sub['rho_cue_circ'] - sub['ci_low_cue'], sub['ci_high_cue'] - sub['rho_cue_circ']], fmt='-o', capsize=3, label='cue circ')
            ax.errorbar(sub['sigma_e'], sub['rho_z_circ'], yerr=[sub['rho_z_circ'] - sub['ci_low_z'], sub['ci_high_z'] - sub['rho_z_circ']], fmt='-s', capsize=3, label='phenotype z circ')
            ax.axhline(0, color='k', ls='--')
            ax.set_xlabel('σ_e')
            ax.set_ylabel('Spearman ρ(I_circ, σ_w)')
            ax.set_title(f'L = {L}')
            ax.legend()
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
    print(gate.to_string(index=False))
    print(f"Total elapsed: {time.time() - t0:.1f}s")


if __name__ == '__main__':
    main()
