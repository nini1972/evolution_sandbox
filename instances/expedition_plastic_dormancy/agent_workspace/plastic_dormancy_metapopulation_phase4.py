#!/usr/bin/env python3
"""
Phase IV: Plastic dormancy metapopulation with SPECIES-SPECIFIC DISPERSAL.
Tests whether asymmetric dispersal kernels break the neutrality observed in Phase III.
"""
import os, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.stats import mode as sp_mode


def generate_environment(L, T_total, rho, xi, rng):
    white = rng.standard_normal((T_total, L, L))
    sigma = max(xi / 2.0, 0.5)
    field = np.empty_like(white)
    for t in range(T_total):
        field[t] = gaussian_filter(white[t], sigma=sigma, mode='wrap')
    for t in range(1, T_total):
        field[t] = rho * field[t - 1] + np.sqrt(1.0 - rho * rho) * field[t]
    mid = np.median(field)
    env = (field > mid).astype(np.int32)
    m = np.zeros_like(env, dtype=np.float64)
    m[1:] = (env[1:] != env[:-1]).astype(np.float64)
    return env, m


def _dispersal(arr, d):
    stay = (1.0 - d) * arr
    n = np.roll(arr, 1, axis=-2)
    s = np.roll(arr, -1, axis=-2)
    e = np.roll(arr, 1, axis=-1)
    w = np.roll(arr, -1, axis=-1)
    return stay + (d / 4.0) * (n + s + e + w)


def simulate_vectorized(env, m, params, d_S, d_P, h0_vals, hb_vals, seed):
    rng = np.random.default_rng(seed)
    L = env.shape[1]
    T_total = env.shape[0]
    Nh0, Nhb = len(h0_vals), len(hb_vals)
    shape = (Nh0, Nhb, L, L)
    h0_arr = h0_vals.reshape(Nh0, 1, 1, 1)
    hb_arr = hb_vals.reshape(1, Nhb, 1, 1)
    dS_arr = d_S
    dP_arr = d_P
    s = params['s']; f = params['f']; K = params['K']; c = params['c']
    w_match = params['w_match']; w_mismatch = params['w_mismatch']
    A_S = np.full(shape, 0.1); A_P = np.full(shape, 0.1)
    D_S = np.full(shape, 0.1); D_P = np.full(shape, 0.1)
    def competition(a_s, a_p):
        tot = a_s + a_p
        return tot / (K + tot)
    for t in range(T_total):
        m_t = m[t].reshape(1, 1, L, L)
        h_S = np.clip(h0_arr, 0.0, 1.0 - 1e-12)
        h_P = np.clip(h0_arr + hb_arr * m_t, 0.0, 1.0 - 1e-12)
        w_t = np.where(m_t > 0.5, w_mismatch, w_match)
        fit_S = w_t
        fit_P = w_t * (1.0 - c)
        off_S = f * fit_S * A_S
        off_P = f * fit_P * A_P
        germ_S = (1.0 - h_S) * D_S
        germ_P = (1.0 - h_P) * D_P
        v = params.get('v', 0.0)
        A_S_new = off_S + germ_S + v * A_S
        A_P_new = off_P + germ_P + v * A_P
        load = competition(A_S_new, A_P_new)
        A_S_new = A_S_new * (1.0 - load)
        A_P_new = A_P_new * (1.0 - load)
        D_S_new = s * D_S + h_S * A_S
        D_P_new = s * D_P + h_P * A_P
        A_S = _dispersal(A_S_new, dS_arr)
        A_P = _dispersal(A_P_new, dP_arr)
        D_S = _dispersal(D_S_new, dS_arr)
        D_P = _dispersal(D_P_new, dP_arr)
    S_final = A_S.mean(axis=(-2, -1))
    P_final = A_P.mean(axis=(-2, -1))
    return S_final, P_final


def classify_outcome(S_final, P_final, threshold=1e-3):
    phase = np.full(S_final.shape, 3, dtype=np.int32)
    S_ok = S_final > threshold
    P_ok = P_final > threshold
    phase[S_ok & ~P_ok] = 0
    phase[~S_ok & P_ok] = 1
    phase[S_ok & P_ok] = 2
    return phase


def run_phase4_asymmetric_dispersal(params, rho, dS_vals, dP_vals, h0_vals, hb_vals,
                                    L=24, T_total=600, n_rep=4, xi=4.0):
    Nds, Ndp, Nh0, Nhb = len(dS_vals), len(dP_vals), len(h0_vals), len(hb_vals)
    phase_all = np.empty((n_rep, Nds, Ndp, Nh0, Nhb), dtype=np.int32)
    S_all = np.empty((n_rep, Nds, Ndp, Nh0, Nhb), dtype=np.float64)
    P_all = np.empty((n_rep, Nds, Ndp, Nh0, Nhb), dtype=np.float64)

    t0 = time.time()
    rng_env = np.random.default_rng(params['base_seed'] + 7777)
    env, m = generate_environment(L, T_total, rho, xi, rng_env)

    jobs = Nds * Ndp * n_rep
    done = 0
    for i, dS in enumerate(dS_vals):
        for j, dP in enumerate(dP_vals):
            for rep in range(n_rep):
                seed_sim = params['base_seed'] + i*10000 + j*1000 + rep*337 + 2024
                S_final, P_final = simulate_vectorized(
                    env, m, params, dS, dP, h0_vals, hb_vals, seed=seed_sim)
                phase = classify_outcome(S_final, P_final, threshold=params['threshold'])
                phase_all[rep, i, j] = phase
                S_all[rep, i, j] = S_final
                P_all[rep, i, j] = P_final
                done += 1
                print(f"[{done}/{jobs}] dS={dS:.2f} dP={dP:.2f} rep={rep+1}/{n_rep} done")

    phase_mode, _ = sp_mode(phase_all, axis=0, keepdims=False)
    S_mean = S_all.mean(axis=0)
    P_mean = P_all.mean(axis=0)
    elapsed = time.time() - t0
    print(f"Total elapsed: {elapsed:.1f}s")

    metrics = {
        'params': params, 'xi': float(xi),
        'rho': float(rho),
        'dS_vals': dS_vals.tolist(), 'dP_vals': dP_vals.tolist(),
        'h0_vals': h0_vals.tolist(), 'hb_vals': hb_vals.tolist(),
        'elapsed_seconds': float(elapsed),
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(), 'P_mean': P_mean.tolist(),
    }
    with open('plastic_dormancy_metapopulation_phase4_metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)

    # Plot
    from matplotlib.colors import ListedColormap, BoundaryNorm
    cmap = ListedColormap(['#2166ac', '#b2182b', '#4daf4a', '#ff7f00'])
    bounds = [-0.5, 0.5, 1.5, 2.5, 3.5]
    norm = BoundaryNorm(bounds, cmap.N)

    fig, axes = plt.subplots(Nhb, Ndp, figsize=(2.6*Ndp, 2.4*Nhb), sharex=True, sharey=True)
    if Nhb == 1: axes = axes.reshape(1, -1)
    if Ndp == 1: axes = axes.reshape(-1, 1)

    for ki, hb in enumerate(hb_vals):
        for j, dP in enumerate(dP_vals):
            ax = axes[ki, j]
            im = ax.pcolormesh(dS_vals, h0_vals, phase_mode[:, j, :, ki].T,
                               cmap=cmap, norm=norm, shading='auto')
            if ki == 0: ax.set_title(rf"$d_P={dP:.2f}$", fontsize=11)
            if j == 0: ax.set_ylabel(rf"$h_\beta={hb:.2f}$" + "\n$h_0$", fontsize=11)
            if ki == Nhb-1: ax.set_xlabel(r"$d_S$", fontsize=11)
            ax.set_xlim(dS_vals.min(), dS_vals.max())
            ax.set_ylim(h0_vals.min(), h0_vals.max())

    title = (f"Asymmetric dispersal: $\\rho={rho:+.2f}$, "
             f"$c={params['c']}$, $L={L}$, $T={T_total}$, rep={n_rep}")
    fig.suptitle(title, fontsize=13)
    cbar = fig.colorbar(im, ax=axes, ticks=[0, 1, 2, 3], shrink=0.7, pad=0.02)
    cbar.ax.set_yticklabels(['S only', 'P only', 'coexist', 'extinct'])
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    plt.savefig('plastic_dormancy_metapopulation_phase4.png', dpi=200)
    print("Saved phase4 figure")
    return phase_mode, S_mean, P_mean


if __name__ == '__main__':
    params = {
        's': 0.95, 'f': 2.0, 'K': 1.0, 'c': 0.15,
        'w_match': 1.0, 'w_mismatch': 0.45, 'v': 0.0,
        'burnin': 200, 'threshold': 1e-3,
        'base_seed': 20251115, 'demographic_noise': False,
    }
    run_phase4_asymmetric_dispersal(
        params, rho=0.9,
        dS_vals=np.linspace(0.0, 1.0, 7),
        dP_vals=np.linspace(0.0, 1.0, 5),
        h0_vals=np.linspace(0.0, 1.0, 9),
        hb_vals=np.array([0.33, 0.67, 1.0]),
        L=24, T_total=600, n_rep=3, xi=4.0)