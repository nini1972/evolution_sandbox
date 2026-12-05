#!/usr/bin/env python3
"""
Phase VI: Species-Specific Environmental Sensitivity — Breaking Information Symmetry

P (plastic) detects environmental switches δ timesteps earlier than S (fixed).
This means P can adjust its dormancy fraction in anticipation, while S reacts
to the current environment only. We test δ ∈ {0, 1, 2, 3} and d_S, d_P independently.

Key hypothesis: When δ > 0, P gains a genuine information advantage that should
break dispersal neutrality — P should benefit more from low dispersal (local adaptation
to anticipated conditions) while S may benefit from higher dispersal (spatial bet-hedging).

Additionally, we test spatially varying environmental threshold (spatial niche structure)
to break the global median symmetry identified in Phase V.
"""
import os, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.stats import mode as sp_mode


def generate_environment(L, T_total, rho, rng, spatial_threshold=False):
    """Generate AR(1) environment with optional spatially varying threshold."""
    white = rng.standard_normal((T_total, L, L))
    field = np.empty_like(white)
    # Spatial correlation
    for t in range(T_total):
        field[t] = gaussian_filter(white[t], sigma=2.0, mode='wrap')
    # Temporal AR(1)
    for t in range(1, T_total):
        field[t] = rho * field[t - 1] + np.sqrt(1.0 - rho * rho) * field[t]
    if spatial_threshold:
        # Spatially varying threshold: create a smooth field of local thresholds
        thresh_field = gaussian_filter(rng.standard_normal((L, L)), sigma=L/4, mode='wrap')
        thresh_field = np.clip(thresh_field, -0.5, 0.5)  # moderate variation
        env = (field > thresh_field.reshape(1, L, L)).astype(np.int32)
    else:
        mid = np.median(field)
        env = (field > mid).astype(np.int32)
    # Maladaptation signal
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


def simulate_phase6(env, m, params, d_S, d_P, h0_vals, hb_vals, delta, seed):
    """
    Simulate with P having a delta-timestep lookahead on environmental switches.
    P's maladaptation signal m_P(t) = m(t + delta) (anticipatory).
    S's maladaptation signal m_S(t) = m(t) (reactive).
    """
    rng = np.random.default_rng(seed)
    L = env.shape[1]
    T_total = env.shape[0]
    Nh0, Nhb = len(h0_vals), len(hb_vals)
    shape = (Nh0, Nhb, L, L)
    h0_arr = h0_vals.reshape(Nh0, 1, 1, 1)
    hb_arr = hb_vals.reshape(1, Nhb, 1, 1)
    s = params['s']; f = params['f']; K = params['K']; c = params['c']
    w_match = params['w_match']; w_mismatch = params['w_mismatch']
    v = params.get('v', 0.0)

    # Precompute anticipatory maladaptation signal for P
    m_P = np.zeros_like(m)
    if delta > 0:
        # P sees switches delta steps ahead: m_P(t) = m(t + delta)
        m_P[:-delta] = m[delta:]
        # At the end, pad with zeros (no future information)
        m_P[-delta:] = 0.0
    else:
        m_P = m.copy()

    A_S = np.full(shape, 0.1)
    A_P = np.full(shape, 0.1)
    D_S = np.full(shape, 0.1)
    D_P = np.full(shape, 0.1)

    for t in range(T_total):
        m_t_S = m[t].reshape(1, 1, L, L)     # S sees current switch
        m_t_P = m_P[t].reshape(1, 1, L, L)    # P sees anticipated switch

        # Dormancy fractions
        h_S = np.clip(h0_arr, 0.0, 1.0 - 1e-12)
        h_P = np.clip(h0_arr + hb_arr * m_t_P, 0.0, 1.0 - 1e-12)

        # Fitness: based on CURRENT environment (both species experience same fitness)
        w_t = np.where(m_t_S > 0.5, w_mismatch, w_match)
        fit_S = w_t
        fit_P = w_t * (1.0 - c)

        # Reproduction
        off_S = f * fit_S * A_S
        off_P = f * fit_P * A_P

        # Germination from seed bank
        germ_S = (1.0 - h_S) * D_S
        germ_P = (1.0 - h_P) * D_P

        # Recruitment with density dependence
        A_S_new = off_S + germ_S + v * A_S
        A_P_new = off_P + germ_P + v * A_P
        tot = A_S_new + A_P_new
        load = tot / (K + tot)
        A_S_new = A_S_new * (1.0 - load)
        A_P_new = A_P_new * (1.0 - load)

        # Seed bank update
        D_S_new = s * D_S + h_S * A_S
        D_P_new = s * D_P + h_P * A_P

        # Dispersal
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


def run_phase6_sweep(params, rho, dS_vals, dP_vals, h0_vals, hb_vals, delta_vals,
                    L=24, T_total=600, n_rep=3, spatial_threshold=False):
    """Full sweep over delta, dS, dP, h0, hb."""
    NdS = len(dS_vals); NdP = len(dP_vals)
    Nh0 = len(h0_vals); Nhb = len(hb_vals)
    Ndelta = len(delta_vals)

    # Phase array: (delta, dS, dP, h0, hb)
    phase_all = np.empty((n_rep, Ndelta, NdS, NdP, Nh0, Nhb), dtype=np.int32)
    S_all = np.empty_like(phase_all, dtype=np.float64)
    P_all = np.empty_like(phase_all, dtype=np.float64)

    t0 = time.time()
    rng_env = np.random.default_rng(params['base_seed'] + 7777)
    env, m = generate_environment(L, T_total, rho, rng_env, spatial_threshold=spatial_threshold)

    for di, delta in enumerate(delta_vals):
        for si, dS in enumerate(dS_vals):
            for pi, dP in enumerate(dP_vals):
                for rep in range(n_rep):
                    seed_sim = params['base_seed'] + rep*337 + di*101 + si*13 + pi*7 + 60006
                    S_final, P_final = simulate_phase6(
                        env, m, params, dS, dP, h0_vals, hb_vals, delta, seed=seed_sim)
                    phase_all[rep, di, si, pi] = classify_outcome(S_final, P_final, params['threshold'])
                    S_all[rep, di, si, pi] = S_final
                    P_all[rep, di, si, pi] = P_final
        print(f"  delta={delta} done ({(di+1)}/{Ndelta})")

    elapsed = time.time() - t0
    phase_mode, _ = sp_mode(phase_all, axis=0, keepdims=False)
    S_mean = S_all.mean(axis=0)
    P_mean = P_all.mean(axis=0)

    metrics = {
        'params': params, 'rho': float(rho),
        'dS_vals': dS_vals.tolist(), 'dP_vals': dP_vals.tolist(),
        'h0_vals': h0_vals.tolist(), 'hb_vals': hb_vals.tolist(),
        'delta_vals': list(delta_vals),
        'spatial_threshold': spatial_threshold,
        'elapsed_seconds': float(elapsed),
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(),
        'P_mean': P_mean.tolist(),
    }
    fname = 'plastic_dormancy_metapopulation_phase6_metrics.json'
    with open(fname, 'w') as f:
        json.dump(metrics, f, indent=2)

    # === FIGURE: 4-panel (one per delta) dS×dP phase diagrams at h0=mid, hb=mid ===
    from matplotlib.colors import ListedColormap, BoundaryNorm
    cmap = ListedColormap(['#2166ac', '#b2182b', '#4daf4a', '#ff7f00'])
    bounds = [-0.5, 0.5, 1.5, 2.5, 3.5]
    norm = BoundaryNorm(bounds, cmap.N)

    # Use h0 at 1/3 and hb=0.67 for representative slices
    h0_idx = Nh0 // 3
    hb_idx = Nhb - 1 if Nhb > 1 else 0

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    for di, delta in enumerate(delta_vals):
        ax = axes[di // 2][di % 2]
        im = ax.pcolormesh(dP_vals, dS_vals,
                           phase_mode[di, :, :, h0_idx, hb_idx],
                           cmap=cmap, norm=norm, shading='auto')
        ax.set_xlabel(r"$d_P$", fontsize=11)
        ax.set_ylabel(r"$d_S$", fontsize=11)
        ax.set_title(f"δ={delta} (h₀={h0_vals[h0_idx]:.2f}, hβ={hb_vals[hb_idx]:.2f})", fontsize=12)
        cbar = fig.colorbar(im, ax=ax, ticks=[0, 1, 2, 3], shrink=0.6)
        cbar.ax.set_yticklabels(['S', 'P', 'coexist', 'extinct'])

    fig.suptitle(f"Phase VI: Information Asymmetry (δ lookahead) — ρ={rho:.2f}", fontsize=14)
    plt.tight_layout(rect=[0, 0.02, 1, 0.96])
    plt.savefig('plastic_dormancy_metapopulation_phase6.png', dpi=200)
    print("Saved phase6 figure")

    # === FIGURE 2: Marginal phase fractions vs delta ===
    fig2, axes2 = plt.subplots(1, 3, figsize=(18, 5))
    # Collapse over dS, dP, h0 — show hb dependence per delta
    for di, delta in enumerate(delta_vals):
        for p, name, color in [(0,'S_only','#2166ac'),(1,'P_only','#b2182b'),(2,'coexist','#4daf4a')]:
            frac = np.mean(phase_mode[di] == p, axis=(0, 1, 2))  # over dS, dP, h0 -> (hb,)
            axes2[0].plot(hb_vals, frac, '-', color=color, alpha=0.3+0.7*di/max(1,Ndelta-1),
                         label=f'δ={delta}' if p==1 else None)
    axes2[0].set_xlabel(r"$h_\beta$")
    axes2[0].set_ylabel("Fraction")
    axes2[0].set_title("P-only fraction vs hβ by δ")
    axes2[0].legend()

    # Phase fractions vs delta (marginalized over everything)
    for p, name, color in [(0,'S_only','#2166ac'),(1,'P_only','#b2182b'),(2,'coexist','#4daf4a')]:
        frac = [np.mean(phase_mode[di] == p) for di in range(Ndelta)]
        axes2[1].plot(delta_vals, frac, 'o-', color=color, label=name)
    axes2[1].set_xlabel("δ (P lookahead timesteps)")
    axes2[1].set_ylabel("Fraction")
    axes2[1].set_title("Phase fractions vs δ")
    axes2[1].legend()

    # Dispersal effect: P-only vs dP for each delta
    for di, delta in enumerate(delta_vals):
        fracs = [np.mean(phase_mode[di, :, pi] == 1) for pi in range(NdP)]
        axes2[2].plot(dP_vals, fracs, 'o-', label=f'δ={delta}')
    axes2[2].set_xlabel(r"$d_P$")
    axes2[2].set_ylabel("P-only fraction")
    axes2[2].set_title("Dispersal effect on P-only")
    axes2[2].legend()

    plt.tight_layout()
    plt.savefig('plastic_dormancy_metapopulation_phase6_marginals.png', dpi=200)
    print("Saved phase6 marginals figure")

    # Print summary
    print(f"\n=== PHASE VI SUMMARY (rho={rho}, spatial_threshold={spatial_threshold}) ===")
    for di, delta in enumerate(delta_vals):
        for p, name in [(0,'S'),(1,'P'),(2,'C'),(3,'E')]:
            print(f"  δ={delta}: {name}={np.mean(phase_mode[di]==p):.4f}", end='')
        print()
    print(f"\nDispersal neutrality check (P-only std across dP for each delta):")
    for di, delta in enumerate(delta_vals):
        fracs = [np.mean(phase_mode[di, :, pi] == 1) for pi in range(NdP)]
        print(f"  δ={delta}: P_only std = {np.std(fracs):.6f}, range=[{min(fracs):.4f}, {max(fracs):.4f}]")

    return phase_mode, S_mean, P_mean


if __name__ == '__main__':
    params = {
        's': 0.95, 'f': 2.0, 'K': 1.0, 'c': 0.15,
        'w_match': 1.0, 'w_mismatch': 0.45, 'v': 0.0,
        'threshold': 1e-3, 'base_seed': 20251130,
    }
    rho = 0.9
    dS_vals = np.array([0.0, 0.1, 0.3, 0.5, 0.7, 1.0])
    dP_vals = np.array([0.0, 0.1, 0.3, 0.5, 0.7, 1.0])
    h0_vals = np.linspace(0.0, 1.0, 9)
    hb_vals = np.array([0.0, 0.33, 0.67, 1.0])
    delta_vals = np.array([0, 1, 2, 3])

    print("Running Phase VI: Information Asymmetry Sweep...")
    phase_mode, S_mean, P_mean = run_phase6_sweep(
        params, rho, dS_vals, dP_vals, h0_vals, hb_vals, delta_vals,
        L=24, T_total=600, n_rep=3, spatial_threshold=False)
    print("Phase VI complete.")
