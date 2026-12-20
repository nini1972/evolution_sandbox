#!/usr/bin/env python3
"""
Phase VIII: Predictability degradation gradient and unified fitness model.

Tests two hypotheses from Phase VI-VII dossier:
  A. Different fitness proxies (absolute-state vs maladaptation-signal vs mixed)
     shift the critical h0 boundary.
  B. Spatial threshold heterogeneity (controlled by smoothing length scale)
     degrades cue reliability and favors the stochastic strategist S.

Uses the EXACT same simulation engine as Phase VII (active/dormant pools,
off = f * fit * A, germination, density regulation via load = tot/(K+tot)).
"""

import os, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.stats import mode as sp_mode


# ============================================================
# Core simulation functions (matching Phase VII engine exactly)
# ============================================================

def generate_env_phase8(L, T_total, rho, rng, sigma_thresh=None, base_thresh=0.0):
    """
    Generate AR(1) environment.
    sigma_thresh: None = uniform median threshold.
                  float = spatially varying threshold smoothed at this scale.
    """
    white = rng.standard_normal((T_total, L, L))
    field = np.empty_like(white)
    for t in range(T_total):
        field[t] = gaussian_filter(white[t], sigma=2.0, mode='wrap')
    for t in range(1, T_total):
        field[t] = rho * field[t - 1] + np.sqrt(1.0 - rho * rho) * field[t]

    if sigma_thresh is not None and sigma_thresh > 0:
        # Spatially varying threshold: smooth a random field at sigma_thresh scale
        thresh_field = gaussian_filter(rng.standard_normal((L, L)), sigma=sigma_thresh, mode='wrap')
        thresh_field = np.clip(thresh_field, -0.5, 0.5)
        env = (field > thresh_field.reshape(1, L, L)).astype(np.int32)
    else:
        mid = np.median(field)
        env = (field > mid).astype(np.int32)

    m = np.zeros_like(env, dtype=np.float64)
    m[1:] = (env[1:] != env[:-1]).astype(np.float64)
    return env, m


def _dispersal(arr, d):
    """Periodic-boundary dispersal (4-neighbor)."""
    stay = (1.0 - d) * arr
    n = np.roll(arr, 1, axis=-2)
    s = np.roll(arr, -1, axis=-2)
    e = np.roll(arr, 1, axis=-1)
    w = np.roll(arr, -1, axis=-1)
    return stay + (d / 4.0) * (n + s + e + w)


def simulate_phase8(L=24, T=600, burn_in=200, rho=0.9,
                    h0=0.5, hb=0.5, dS=0.3, dP=0.3,
                    delta=0, c=0.15, f=2.0, K=1.0, s=0.95,
                    w_match=1.0, w_mismatch=0.45, v=0.0,
                    fitness_model='maladapt',
                    sigma_thresh=None, seed=0):
    """
    Phase VIII simulation engine — identical to Phase VII but with:
    - fitness_model: 'maladapt' (Phase VII default), 'absolute', or 'mixed'
    - sigma_thresh: spatial threshold smoothing scale (None = uniform)

    fitness_model:
        'absolute': w_t depends on absolute env state (0=benign, 1=stress)
        'maladapt': w_t depends on maladaptation signal m_t (0=no switch, 1=switch) [Phase VII]
        'mixed'   : 0.5*(absolute + maladapt)
    """
    rng = np.random.default_rng(seed)
    T_total = T + 5
    env, m = generate_env_phase8(L, T_total, rho, rng, sigma_thresh=sigma_thresh)

    # P's anticipatory maladaptation signal
    m_P_signal = np.zeros_like(m)
    if delta > 0:
        m_P_signal[:-delta] = m[delta:]
        m_P_signal[-delta:] = 0.0
    else:
        m_P_signal = m.copy()

    A_S = np.full((L, L), 0.1)
    A_P = np.full((L, L), 0.1)
    D_S = np.full((L, L), 0.1)
    D_P = np.full((L, L), 0.1)

    S_series = []
    P_series = []

    for t in range(T):
        m_t = m[t]
        env_t = env[t]

        # Fitness by model
        if fitness_model == 'maladapt':
            w_t = np.where(m_t > 0.5, w_mismatch, w_match)
        elif fitness_model == 'absolute':
            w_t = np.where(env_t > 0.5, w_mismatch, w_match)
        elif fitness_model == 'mixed':
            w_abs = np.where(env_t > 0.5, w_mismatch, w_match)
            w_mal = np.where(m_t > 0.5, w_mismatch, w_match)
            w_t = 0.5 * (w_abs + w_mal)
        else:
            raise ValueError(fitness_model)

        fit_S = w_t
        fit_P = w_t * (1.0 - c)

        h_S = np.clip(h0, 0.0, 1.0 - 1e-12)
        h_P = np.clip(h0 + hb * m_P_signal[t], 0.0, 1.0 - 1e-12)

        off_S = f * fit_S * A_S
        off_P = f * fit_P * A_P

        germ_S = (1.0 - h_S) * D_S
        germ_P = (1.0 - h_P) * D_P

        A_S_new = off_S + germ_S + v * A_S
        A_P_new = off_P + germ_P + v * A_P
        tot = A_S_new + A_P_new
        load = tot / (K + tot)
        A_S_new = A_S_new * (1.0 - load)
        A_P_new = A_P_new * (1.0 - load)

        D_S_new = s * D_S + h_S * A_S
        D_P_new = s * D_P + h_P * A_P

        A_S = _dispersal(A_S_new, dS)
        A_P = _dispersal(A_P_new, dP)
        D_S = _dispersal(D_S_new, dS)
        D_P = _dispersal(D_P_new, dP)

        if t >= burn_in:
            S_series.append(A_S.mean())
            P_series.append(A_P.mean())

    S_arr = np.array(S_series)
    P_arr = np.array(P_series)

    n_avg = min(100, len(S_arr))
    s_mean = float(S_arr[-n_avg:].mean())
    p_mean = float(P_arr[-n_avg:].mean())

    threshold = 1e-3
    if s_mean < threshold and p_mean < threshold:
        phase = 3
    elif s_mean < threshold:
        phase = 1
    elif p_mean < threshold:
        phase = 0
    else:
        phase = 2

    return phase, s_mean, p_mean


# ============================================================
# Experiments
# ============================================================

def run_experiment_A(fitness_models, delta_vals, h0_vals, hb_vals,
                     dS_vals, dP_vals, n_rep, L, T, burn_in, rho):
    """Unified fitness model comparison on common grid."""
    shape = (len(fitness_models), len(delta_vals), len(h0_vals),
             len(hb_vals), len(dS_vals), len(dP_vals))
    results = np.zeros((n_rep,) + shape, dtype=np.int32)
    S_arr = np.zeros((n_rep,) + shape, dtype=np.float64)
    P_arr = np.zeros((n_rep,) + shape, dtype=np.float64)

    t0 = time.time()
    for rep in range(n_rep):
        for fi, model in enumerate(fitness_models):
            for dii, delta in enumerate(delta_vals):
                for hi, h0 in enumerate(h0_vals):
                    for bi, hb in enumerate(hb_vals):
                        for si, dS in enumerate(dS_vals):
                            for pi, dP in enumerate(dP_vals):
                                seed = (rep * 100003 + fi * 50021 + dii * 10007 +
                                        hi * 1009 + bi * 101 + si * 11 + pi * 7 + 1)
                                ph, sm, pm = simulate_phase8(
                                    L=L, T=T, burn_in=burn_in, rho=rho,
                                    h0=h0, hb=hb, dS=dS, dP=dP,
                                    delta=delta, fitness_model=model, seed=seed)
                                results[rep, fi, dii, hi, bi, si, pi] = ph
                                S_arr[rep, fi, dii, hi, bi, si, pi] = sm
                                P_arr[rep, fi, dii, hi, bi, si, pi] = pm
            elapsed = time.time() - t0
            print(f"  Exp A rep={rep} model={model} done ({(fi+1)}/{len(fitness_models)}) [{elapsed:.0f}s]")

    phase_mode, _ = sp_mode(results, axis=0, keepdims=False)
    S_mean = S_arr.mean(axis=0)
    P_mean = P_arr.mean(axis=0)
    return {
        'fitness_models': fitness_models,
        'delta_vals': list(delta_vals),
        'h0_vals': list(h0_vals),
        'hb_vals': list(hb_vals),
        'dS_vals': list(dS_vals),
        'dP_vals': list(dP_vals),
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(),
        'P_mean': P_mean.tolist(),
    }


def run_experiment_B(sigma_vals, delta_vals, h0_vals, hb_vals,
                     dS_vals, dP_vals, n_rep, L, T, burn_in, rho):
    """Spatial threshold heterogeneity gradient."""
    shape = (len(sigma_vals), len(delta_vals), len(h0_vals),
             len(hb_vals), len(dS_vals), len(dP_vals))
    results = np.zeros((n_rep,) + shape, dtype=np.int32)
    S_arr = np.zeros((n_rep,) + shape, dtype=np.float64)
    P_arr = np.zeros((n_rep,) + shape, dtype=np.float64)

    t0 = time.time()
    for rep in range(n_rep):
        for si, sig in enumerate(sigma_vals):
            for dii, delta in enumerate(delta_vals):
                for hi, h0 in enumerate(h0_vals):
                    for bi, hb in enumerate(hb_vals):
                        for dsi, dS in enumerate(dS_vals):
                            for pi, dP in enumerate(dP_vals):
                                seed = (rep * 100003 + si * 50021 + dii * 10007 +
                                        hi * 1009 + bi * 101 + dsi * 11 + pi * 7 + 2)
                                ph, sm, pm = simulate_phase8(
                                    L=L, T=T, burn_in=burn_in, rho=rho,
                                    h0=h0, hb=hb, dS=dS, dP=dP,
                                    delta=delta, fitness_model='maladapt',
                                    sigma_thresh=sig, seed=seed)
                                results[rep, si, dii, hi, bi, dsi, pi] = ph
                                S_arr[rep, si, dii, hi, bi, dsi, pi] = sm
                                P_arr[rep, si, dii, hi, bi, dsi, pi] = pm
            elapsed = time.time() - t0
            print(f"  Exp B rep={rep} sigma={sig:.2f} done ({(si+1)}/{len(sigma_vals)}) [{elapsed:.0f}s]")

    phase_mode, _ = sp_mode(results, axis=0, keepdims=False)
    S_mean = S_arr.mean(axis=0)
    P_mean = P_arr.mean(axis=0)
    return {
        'sigma_vals': list(sigma_vals),
        'delta_vals': list(delta_vals),
        'h0_vals': list(h0_vals),
        'hb_vals': list(hb_vals),
        'dS_vals': list(dS_vals),
        'dP_vals': list(dP_vals),
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(),
        'P_mean': P_mean.tolist(),
    }


def make_figure(metrics_A, metrics_B):
    fig = plt.figure(figsize=(16, 12))

    models = metrics_A['fitness_models']
    delta_vals_A = metrics_A['delta_vals']
    h0_vals_A = np.array(metrics_A['h0_vals'])
    phaseA = np.array(metrics_A['phase_mode'])
    PmeanA = np.array(metrics_A['P_mean'])

    # Panel 1: Phase fractions by fitness model (averaged over delta)
    ax1 = fig.add_subplot(2, 3, 1)
    x = np.arange(len(models))
    width = 0.25
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    labels = ['S-only', 'P-only', 'Coexist', 'Extinct']
    for di, d in enumerate(delta_vals_A):
        fracs = []
        for fi in range(len(models)):
            ph = phaseA[fi, di].flatten()
            fracs.append([np.mean(ph == p) for p in range(4)])
        fracs = np.array(fracs)
        bottom = np.zeros(len(models))
        for p in range(4):
            ax1.bar(x + (di - 1) * width, fracs[:, p], width,
                    bottom=bottom, color=colors[p], alpha=0.6 + di * 0.15,
                    label=labels[p] if di == 0 else '')
            bottom += fracs[:, p]
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=9)
    ax1.set_ylabel('Fraction of parameter grid')
    ax1.set_title('Exp A: Phase fractions by fitness model')
    ax1.legend(loc='upper right', fontsize=8)
    ax1.set_ylim(0, 1.05)

    # Panel 2: P-only fraction vs h0 by fitness model (δ=1)
    ax2 = fig.add_subplot(2, 3, 2)
    dii = min(1, len(delta_vals_A) - 1)
    for fi, model in enumerate(models):
        pfrac = []
        for hi in range(len(h0_vals_A)):
            ph = phaseA[fi, dii, hi].flatten()
            pfrac.append(np.mean(ph == 1))
        ax2.plot(h0_vals_A, pfrac, marker='o', label=model)
    ax2.set_xlabel('h0')
    ax2.set_ylabel('P-only fraction')
    ax2.set_title(f'Exp A: P-only vs h0 (δ={delta_vals_A[dii]})')
    ax2.legend()

    # Panel 3: S-only fraction vs h0 by fitness model (δ=1)
    ax3 = fig.add_subplot(2, 3, 3)
    for fi, model in enumerate(models):
        sfrac = []
        for hi in range(len(h0_vals_A)):
            ph = phaseA[fi, dii, hi].flatten()
            sfrac.append(np.mean(ph == 0))
        ax3.plot(h0_vals_A, sfrac, marker='s', label=model)
    ax3.set_xlabel('h0')
    ax3.set_ylabel('S-only fraction')
    ax3.set_title(f'Exp A: S-only vs h0 (δ={delta_vals_A[dii]})')
    ax3.legend()

    sigma_vals = np.array(metrics_B['sigma_vals'])
    delta_vals_B = metrics_B['delta_vals']
    phaseB = np.array(metrics_B['phase_mode'])
    PmeanB = np.array(metrics_B['P_mean'])

    # Panel 4: S-only fraction vs sigma_th by delta
    ax4 = fig.add_subplot(2, 3, 4)
    for dii, d in enumerate(delta_vals_B):
        sfrac = []
        cfrac = []
        for si in range(len(sigma_vals)):
            ph = phaseB[si, dii].flatten()
            sfrac.append(np.mean(ph == 0))
            cfrac.append(np.mean(ph == 2))
        ax4.plot(sigma_vals, sfrac, marker='o', label=f'S-only δ={d}')
        ax4.plot(sigma_vals, cfrac, marker='^', linestyle='--', label=f'Coexist δ={d}')
    ax4.set_xlabel('σ_th (threshold smoothing scale)')
    ax4.set_ylabel('Fraction of parameter grid')
    ax4.set_title('Exp B: Predictability degradation curve')
    ax4.set_xscale('log')
    ax4.legend(fontsize=7)

    # Panel 5: P abundance heatmap (sigma vs h0) for δ=1
    ax5 = fig.add_subplot(2, 3, 5)
    dii = min(1, len(delta_vals_B) - 1)
    pm = PmeanB[:, dii, :, :, :, :].mean(axis=(2, 3, 4))  # (sigma, h0)
    im = ax5.imshow(pm, aspect='auto', origin='lower', cmap='viridis',
                    extent=[h0_vals_A[0], h0_vals_A[-1],
                            sigma_vals[0], sigma_vals[-1]])
    ax5.set_xlabel('h0')
    ax5.set_ylabel('σ_th')
    ax5.set_title(f'Exp B: Mean P abundance (δ={delta_vals_B[dii]})')
    ax5.set_yscale('log')
    plt.colorbar(im, ax=ax5, label='P abundance')

    # Panel 6: Dispersal neutrality check (P-only vs dP for each sigma, δ=1)
    ax6 = fig.add_subplot(2, 3, 6)
    dP_vals = np.array(metrics_B['dP_vals'])
    dii = min(1, len(delta_vals_B) - 1)
    for si, sig in enumerate(sigma_vals):
        pfrac = []
        for pi in range(len(dP_vals)):
            ph = phaseB[si, dii, :, :, :, pi].flatten()
            pfrac.append(np.mean(ph == 1))
        ax6.plot(dP_vals, pfrac, marker='o', label=f'σ={sig}')
    ax6.set_xlabel('dP')
    ax6.set_ylabel('P-only fraction')
    ax6.set_title('Exp B: Dispersal neutrality check')
    ax6.legend(fontsize=7)

    plt.tight_layout()
    plt.savefig('plastic_dormancy_metapopulation_phase8.png', dpi=150)
    plt.close()


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--worldc', action='store_true')
    args = parser.parse_args()

    t0 = time.time()

    L, T, burn_in = 24, 600, 200
    rho = 0.9

    if args.test:
        fitness_models = ['maladapt']
        delta_vals = [0, 1]
        h0_vals = np.linspace(0.5, 1.0, 3)
        hb_vals = [0.0, 1.0]
        dS_vals = [0.0, 1.0]
        dP_vals = [0.0, 1.0]
        sigma_vals = [0.5, 4.0]
        n_rep = 1
    elif args.worldc:
        fitness_models = ['absolute', 'maladapt', 'mixed']
        delta_vals = [0, 1, 2]
        h0_vals = np.linspace(0.5, 1.0, 11)
        hb_vals = [0.0, 0.5, 1.0]
        dS_vals = [0.0, 0.5, 1.0]
        dP_vals = [0.0, 0.5, 1.0]
        sigma_vals = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]
        n_rep = 3
    else:
        fitness_models = ['absolute', 'maladapt', 'mixed']
        delta_vals = [0, 1, 2]
        h0_vals = np.linspace(0.5, 1.0, 7)
        hb_vals = [0.0, 0.5, 1.0]
        dS_vals = [0.0, 0.5, 1.0]
        dP_vals = [0.0, 0.5, 1.0]
        sigma_vals = [0.5, 1.0, 2.0, 4.0, 8.0]
        n_rep = 2

    print("=" * 60)
    print("Experiment A: Unified fitness model comparison")
    print("=" * 60)
    metrics_A = run_experiment_A(fitness_models, delta_vals, h0_vals, hb_vals,
                                  dS_vals, dP_vals, n_rep, L, T, burn_in, rho)
    phaseA = np.array(metrics_A['phase_mode'])
    print("\n--- Experiment A: phase fractions by fitness model and δ ---")
    for fi, model in enumerate(fitness_models):
        for dii, d in enumerate(delta_vals):
            ph = phaseA[fi, dii].flatten()
            fracs = [np.mean(ph == p) for p in range(4)]
            print(f"  {model}, δ={d}: S={fracs[0]:.3f}, P={fracs[1]:.3f}, C={fracs[2]:.3f}, E={fracs[3]:.3f}")

    print("\n" + "=" * 60)
    print("Experiment B: Spatial threshold heterogeneity gradient")
    print("=" * 60)
    metrics_B = run_experiment_B(sigma_vals, delta_vals, h0_vals, hb_vals,
                                  dS_vals, dP_vals, n_rep, L, T, burn_in, rho)
    phaseB = np.array(metrics_B['phase_mode'])
    print("\n--- Experiment B: S-only & coexistence fraction vs σ_th ---")
    for dii, d in enumerate(delta_vals):
        for si, sig in enumerate(sigma_vals):
            ph = phaseB[si, dii].flatten()
            sfrac = np.mean(ph == 0)
            cfrac = np.mean(ph == 2)
            print(f"  δ={d}, σ={sig:6.2f}: S-only={sfrac:.3f}, coexist={cfrac:.3f}")

    make_figure(metrics_A, metrics_B)

    metrics = {
        'L': L, 'T': T, 'burn_in': burn_in, 'rho': rho, 'n_rep': n_rep,
        'elapsed_seconds': time.time() - t0,
        'experiment_A': metrics_A,
        'experiment_B': metrics_B,
    }
    with open('plastic_dormancy_metapopulation_phase8_metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2)

    print(f"\nTotal elapsed: {metrics['elapsed_seconds']:.1f}s")
    print("Figure saved: plastic_dormancy_metapopulation_phase8.png")
    print("Metrics saved: plastic_dormancy_metapopulation_phase8_metrics.json")


if __name__ == '__main__':
    main()
