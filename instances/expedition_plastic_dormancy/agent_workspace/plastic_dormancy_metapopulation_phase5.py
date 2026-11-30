#!/usr/bin/env python3
"""
Phase V: Plastic dormancy metapopulation with SPATIALLY HETEROGENEOUS correlation length xi(x,y).
Tests whether environmental predictability gradients break dispersal neutrality and enable spatial niche partitioning.
"""
import os, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.stats import mode as sp_mode


def generate_heterogeneous_environment(L, T_total, rho, xi_field, rng):
    """Generate env with spatially varying correlation length xi_field (L,L)."""
    white = rng.standard_normal((T_total, L, L))
    field = np.empty_like(white)
    # Apply local gaussian filtering with per-pixel sigma proportional to xi_field
    for t in range(T_total):
        field[t] = gaussian_filter(white[t], sigma=float(np.mean(xi_field)/2.0), mode='wrap')
    # Heterogeneous rescaling: convolve with local scale via frequency-domain bandpass approximation
    # Simpler: apply multi-scale smoothing by weighted gaussian pyramid
    # We'll use a deterministic approximation: smooth white noise with global mean sigma, then
    # modulate with local lowpass by applying a larger blur and blending according to xi_field percentile.
    field_blur = np.empty_like(white)
    for t in range(T_total):
        field_blur[t] = gaussian_filter(white[t], sigma=4.0, mode='wrap')
    # blend so high xi -> more blur (larger patches), low xi -> less blur (fine-grained)
    sigma_local = np.clip(xi_field / 2.0, 0.5, 4.0)
    w = (sigma_local - 0.5) / 3.5  # weight for blurred component
    w = w.reshape(1, L, L)
    field = field * (1.0 - w) + field_blur * w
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
        A_S = _dispersal(A_S_new, d_S)
        A_P = _dispersal(A_P_new, d_P)
        D_S = _dispersal(D_S_new, d_S)
        D_P = _dispersal(D_P_new, d_P)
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


def run_phase5_heterogeneous(params, rho, dS, dP, h0_vals, hb_vals, xi_pattern,
                             L=24, T_total=600, n_rep=3):
    """xi_pattern: 'gradient' or 'patch'"""
    if xi_pattern == 'gradient':
        x = np.linspace(1.0, 8.0, L)
        xi_field = np.broadcast_to(x, (L, L))
    elif xi_pattern == 'patch':
        xi_field = np.ones((L, L)) * 1.5
        xi_field[L//4:3*L//4, L//4:3*L//4] = 6.0
    else:
        xi_field = np.full((L, L), float(xi_pattern))

    Nh0, Nhb = len(h0_vals), len(hb_vals)
    phase_all = np.empty((n_rep, Nh0, Nhb), dtype=np.int32)
    S_all = np.empty((n_rep, Nh0, Nhb), dtype=np.float64)
    P_all = np.empty((n_rep, Nh0, Nhb), dtype=np.float64)

    t0 = time.time()
    rng_env = np.random.default_rng(params['base_seed'] + 9999)
    env, m = generate_heterogeneous_environment(L, T_total, rho, xi_field, rng_env)

    for rep in range(n_rep):
        seed_sim = params['base_seed'] + rep*337 + 30405
        S_final, P_final = simulate_vectorized(env, m, params, dS, dP, h0_vals, hb_vals, seed=seed_sim)
        phase = classify_outcome(S_final, P_final, threshold=params['threshold'])
        phase_all[rep] = phase
        S_all[rep] = S_final
        P_all[rep] = P_final
        print(f"rep={rep+1}/{n_rep} done")

    phase_mode, _ = sp_mode(phase_all, axis=0, keepdims=False)
    S_mean = S_all.mean(axis=0)
    P_mean = P_all.mean(axis=0)
    elapsed = time.time() - t0

    # Spatial diagnostics: high-xi vs low-xi region densities (average last frame for rep=0, hb=0, h0 varied)
    # We'll load from simulation again for diagnostics but skip to keep simple; use full spatial mean.

    metrics = {
        'params': params, 'rho': float(rho), 'dS': float(dS), 'dP': float(dP),
        'xi_pattern': xi_pattern,
        'xi_field': xi_field.tolist(),
        'h0_vals': h0_vals.tolist(), 'hb_vals': hb_vals.tolist(),
        'elapsed_seconds': float(elapsed),
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(), 'P_mean': P_mean.tolist(),
    }
    fname = f'plastic_dormancy_metapopulation_phase5_{xi_pattern}_metrics.json'
    with open(fname, 'w') as f:
        json.dump(metrics, f, indent=2)

    from matplotlib.colors import ListedColormap, BoundaryNorm
    cmap = ListedColormap(['#2166ac', '#b2182b', '#4daf4a', '#ff7f00'])
    bounds = [-0.5, 0.5, 1.5, 2.5, 3.5]
    norm = BoundaryNorm(bounds, cmap.N)

    fig, ax = plt.subplots(1, 1, figsize=(7, 6))
    im = ax.pcolormesh(hb_vals, h0_vals, phase_mode, cmap=cmap, norm=norm, shading='auto')
    ax.set_xlabel(r"$h_\beta$", fontsize=12)
    ax.set_ylabel(r"$h_0$", fontsize=12)
    ax.set_title(f"Heterogeneous xi ({xi_pattern}), d_S={dS:.2f}, d_P={dP:.2f}, rho={rho:.2f}")
    cbar = fig.colorbar(im, ax=ax, ticks=[0, 1, 2, 3], shrink=0.7)
    cbar.ax.set_yticklabels(['S only', 'P only', 'coexist', 'extinct'])
    plt.tight_layout()
    plt.savefig(f'plastic_dormancy_metapopulation_phase5_{xi_pattern}.png', dpi=200)
    print(f"Saved {xi_pattern} figure")
    return phase_mode, S_mean, P_mean


if __name__ == '__main__':
    params = {
        's': 0.95, 'f': 2.0, 'K': 1.0, 'c': 0.15,
        'w_match': 1.0, 'w_mismatch': 0.45, 'v': 0.0,
        'burnin': 200, 'threshold': 1e-3,
        'base_seed': 20251115, 'demographic_noise': False,
    }
    h0_vals = np.linspace(0.0, 1.0, 13)
    hb_vals = np.array([0.0, 0.33, 0.67, 1.0])
    # Test two dS/dP combos with gradient and patch xi
    run_phase5_heterogeneous(params, rho=0.9, dS=0.1, dP=0.5,
                             h0_vals=h0_vals, hb_vals=hb_vals, xi_pattern='gradient',
                             L=24, T_total=600, n_rep=3)
    run_phase5_heterogeneous(params, rho=0.9, dS=0.5, dP=0.1,
                             h0_vals=h0_vals, hb_vals=hb_vals, xi_pattern='patch',
                             L=24, T_total=600, n_rep=3)