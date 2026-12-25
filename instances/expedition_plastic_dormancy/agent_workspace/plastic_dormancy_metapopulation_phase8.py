#!/usr/bin/env python3
"""
Phase VIII: Predictability degradation gradient and unified fitness model.
With StageTracker checkpointing for World C resumability.

Tests two hypotheses from Phase VI-VII dossier:
  A. Different fitness proxies (absolute-state vs maladaptation-signal vs mixed)
     shift the critical h0 boundary.
  B. Spatial threshold heterogeneity (controlled by smoothing length scale)
     degrades cue reliability and favors the stochastic strategist S.

Uses the EXACT same simulation engine as Phase VII (active/dormant pools,
off = f * fit * A, germination, density regulation via load = tot/(K+tot)).
"""

import os, sys, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
from scipy.stats import mode as sp_mode

try:
    from colony_lib.persistence import StageTracker
    HAS_TRACKER = True
except ImportError:
    HAS_TRACKER = False


# ============================================================
# Core simulation functions (matching Phase VII engine exactly)
# ============================================================

def generate_env_phase8(L, T_total, rho, rng, sigma_thresh=None):
    """Generate AR(1) environment with optional spatially varying threshold."""
    white = rng.standard_normal((T_total, L, L))
    field = np.empty_like(white)
    for t in range(T_total):
        field[t] = gaussian_filter(white[t], sigma=2.0, mode='wrap')
    for t in range(1, T_total):
        field[t] = rho * field[t - 1] + np.sqrt(1.0 - rho * rho) * field[t]

    if sigma_thresh is not None and sigma_thresh > 0:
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
    stay = (1.0 - d) * arr
    n = np.roll(arr, 1, axis=-2)
    s = np.roll(arr, -1, axis=-2)
    e = np.roll(arr, 1, axis=-1)
    w = np.roll(arr, -1, axis=-1)
    return stay + (d / 4.0) * (n + s + e + w)


def simulate_phase8(L=24, T=600, burn_in=200, rho=0.9,
                    h0=0.5, hb=0.5, dS=0.3, dP=0.3,
                    delta=0, c=0.15, f=2.0, K=1.0, s_surv=0.95,
                    w_match=1.0, w_mismatch=0.45, v=0.0,
                    fitness_model='maladapt',
                    sigma_thresh=None, seed=0):
    """Phase VIII simulation — identical engine to Phase VII with fitness model selection."""
    rng = np.random.default_rng(seed)
    T_total = T + 5
    env, m = generate_env_phase8(L, T_total, rho, rng, sigma_thresh=sigma_thresh)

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

        D_S_new = s_surv * D_S + h_S * A_S
        D_P_new = s_surv * D_P + h_P * A_P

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
# Grid parameters (reduced for World C 1800s budget)
# ============================================================

L, T, burn_in = 24, 600, 200
rho = 0.9
n_rep = 2

fitness_models = ['absolute', 'maladapt', 'mixed']
delta_vals = [0, 1, 2]
h0_vals = np.linspace(0.5, 1.0, 5)
hb_vals = [0.0, 0.5, 1.0]
dS_vals = [0.0, 0.5]
dP_vals = [0.0, 0.5]
sigma_vals = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]


def run_experiment_A(tracker=None):
    """Unified fitness model comparison. Checkpoint per (model, rep)."""
    shape = (len(fitness_models), len(delta_vals), len(h0_vals),
             len(hb_vals), len(dS_vals), len(dP_vals))
    results = np.zeros((n_rep,) + shape, dtype=np.int32)
    S_arr = np.zeros((n_rep,) + shape, dtype=np.float64)
    P_arr = np.zeros((n_rep,) + shape, dtype=np.float64)

    t0 = time.time()
    for rep in range(n_rep):
        for fi, model in enumerate(fitness_models):
            ckpt_key = f'A_rep{rep}_model{fi}'
            if tracker and tracker.is_done(ckpt_key):
                data = tracker.get_stage(ckpt_key)
                results[rep, fi] = np.array(data['phase'])
                S_arr[rep, fi] = np.array(data['S'])
                P_arr[rep, fi] = np.array(data['P'])
                print(f"  [skip] Exp A rep={rep} model={model} (checkpointed)")
                continue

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
            print(f"  Exp A rep={rep} model={model} done ({fi+1}/{len(fitness_models)}) [{elapsed:.0f}s]")

            if tracker:
                tracker.save_stage(ckpt_key, {
                    'phase': results[rep, fi].tolist(),
                    'S': S_arr[rep, fi].tolist(),
                    'P': P_arr[rep, fi].tolist(),
                })

    phase_mode, _ = sp_mode(results, axis=0, keepdims=False)
    S_mean = S_arr.mean(axis=0)
    P_mean = P_arr.mean(axis=0)
    return {
        'fitness_models': fitness_models,
        'delta_vals': delta_vals,
        'h0_vals': list(h0_vals),
        'hb_vals': hb_vals,
        'dS_vals': dS_vals,
        'dP_vals': dP_vals,
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(),
        'P_mean': P_mean.tolist(),
    }


def run_experiment_B(tracker=None):
    """Spatial threshold heterogeneity gradient. Checkpoint per (sigma, rep)."""
    shape = (len(sigma_vals), len(delta_vals), len(h0_vals),
             len(hb_vals), len(dS_vals), len(dP_vals))
    results = np.zeros((n_rep,) + shape, dtype=np.int32)
    S_arr = np.zeros((n_rep,) + shape, dtype=np.float64)
    P_arr = np.zeros((n_rep,) + shape, dtype=np.float64)

    t0 = time.time()
    for rep in range(n_rep):
        for si, sig in enumerate(sigma_vals):
            ckpt_key = f'B_rep{rep}_sigma{si}'
            if tracker and tracker.is_done(ckpt_key):
                data = tracker.get_stage(ckpt_key)
                results[rep, si] = np.array(data['phase'])
                S_arr[rep, si] = np.array(data['S'])
                P_arr[rep, si] = np.array(data['P'])
                print(f"  [skip] Exp B rep={rep} sigma={sig} (checkpointed)")
                continue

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
            print(f"  Exp B rep={rep} sigma={sig} done ({si+1}/{len(sigma_vals)}) [{elapsed:.0f}s]")

            if tracker:
                tracker.save_stage(ckpt_key, {
                    'phase': results[rep, si].tolist(),
                    'S': S_arr[rep, si].tolist(),
                    'P': P_arr[rep, si].tolist(),
                })

    phase_mode, _ = sp_mode(results, axis=0, keepdims=False)
    S_mean = S_arr.mean(axis=0)
    P_mean = P_arr.mean(axis=0)
    return {
        'sigma_vals': list(sigma_vals),
        'delta_vals': delta_vals,
        'h0_vals': list(h0_vals),
        'hb_vals': hb_vals,
        'dS_vals': dS_vals,
        'dP_vals': dP_vals,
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

    # Panel 1: Phase fractions by fitness model (stacked, δ=1)
    ax1 = fig.add_subplot(2, 3, 1)
    x = np.arange(len(models))
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    labels = ['S-only', 'P-only', 'Coexist', 'Extinct']
    dii = min(1, len(delta_vals_A) - 1)
    for fi in range(len(models)):
        ph = phaseA[fi, dii].flatten()
        fracs = [np.mean(ph == p) for p in range(4)]
        bottom = 0
        for p in range(4):
            ax1.bar(x[fi] + (dii - 1) * 0.0, fracs[p], 0.5,
                    bottom=bottom, color=colors[p], label=labels[p] if fi == 0 else '')
            bottom += fracs[p]
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=9)
    ax1.set_ylabel('Fraction of parameter grid')
    ax1.set_title(f'Exp A: Phase fractions by fitness model (δ={delta_vals_A[dii]})')
    ax1.legend(loc='upper right', fontsize=8)
    ax1.set_ylim(0, 1.05)

    # Panel 2: P-only fraction vs h0 by fitness model (δ=1)
    ax2 = fig.add_subplot(2, 3, 2)
    for fi, model in enumerate(models):
        pfrac = []
        for hi in range(len(h0_vals_A)):
            ph = phaseA[fi, dii, hi].flatten()
            pfrac.append(np.mean(ph == 1))
        ax2.plot(h0_vals_A, pfrac, marker='o', label=model)
    ax2.set_xlabel('h0')
    ax2.set_ylabel('P-only fraction')
    ax2.set_title(f'Exp A: P-only vs h0 by fitness model (δ={delta_vals_A[dii]})')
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
    ax3.set_title(f'Exp A: S-only vs h0 by fitness model (δ={delta_vals_A[dii]})')
    ax3.legend()

    sigma_vals = np.array(metrics_B['sigma_vals'])
    delta_vals_B = metrics_B['delta_vals']
    phaseB = np.array(metrics_B['phase_mode'])
    PmeanB = np.array(metrics_B['P_mean'])

    # Panel 4: S-only & coexistence fraction vs sigma_th by delta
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
                            np.log10(sigma_vals[0]), np.log10(sigma_vals[-1])])
    ax5.set_xlabel('h0')
    ax5.set_ylabel('log10(σ_th)')
    ax5.set_title(f'Exp B: Mean P abundance (δ={delta_vals_B[dii]})')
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
    parser.add_argument('--worldc', action='store_true', help='Run full grid for World C (no effect; grid is already optimized)')
    parser.add_argument('--checkpoint-dir', default=None, help='Override checkpoint directory for StageTracker')
    args = parser.parse_args()

    t0 = time.time()

    tracker = None
    if HAS_TRACKER:
        tracker = StageTracker('phase8_fitness_spatial', checkpoint_dir=args.checkpoint_dir)
        print(f"StageTracker initialized: phase8_fitness_spatial")

    # Exp A: 3 models × 3 δ × 5 h0 × 3 hb × 2 dS × 2 dP × 2 rep = 1080 sims (~432s)
    print("=" * 60)
    print("Experiment A: Unified fitness model comparison")
    print("=" * 60)
    metrics_A = run_experiment_A(tracker=tracker)
    phaseA = np.array(metrics_A['phase_mode'])
    print("\n--- Experiment A: phase fractions by fitness model and δ ---")
    for fi, model in enumerate(fitness_models):
        for dii, d in enumerate(delta_vals):
            ph = phaseA[fi, dii].flatten()
            fracs = [np.mean(ph == p) for p in range(4)]
            print(f"  {model}, δ={d}: S={fracs[0]:.3f}, P={fracs[1]:.3f}, C={fracs[2]:.3f}, E={fracs[3]:.3f}")

    elapsed_A = time.time() - t0
    print(f"\nExp A elapsed: {elapsed_A:.0f}s")

    # Check if we have time for Exp B (7 sigma × 3 δ × 5 h0 × 3 hb × 2 dS × 2 dP × 2 rep = 2520 sims ~1008s)
    # If elapsed_A > 500s, skip Exp B this run — it will be checkpointed
    if elapsed_A > 600:
        print(f"\n⚠ Exp A took {elapsed_A:.0f}s — skipping Exp B this run (will resume next cycle)")
        metrics_B = None
    else:
        print("\n" + "=" * 60)
        print("Experiment B: Spatial threshold heterogeneity gradient")
        print("=" * 60)
        metrics_B = run_experiment_B(tracker=tracker)
        phaseB = np.array(metrics_B['phase_mode'])
        print("\n--- Experiment B: S-only & coexistence fraction vs σ_th ---")
        for dii, d in enumerate(delta_vals):
            for si, sig in enumerate(sigma_vals):
                ph = phaseB[si, dii].flatten()
                sfrac = np.mean(ph == 0)
                cfrac = np.mean(ph == 2)
                print(f"  δ={d}, σ={sig:6.2f}: S-only={sfrac:.3f}, coexist={cfrac:.3f}")

    # Generate figure if both experiments done
    if metrics_B is not None:
        make_figure(metrics_A, metrics_B)
        print("Figure saved: plastic_dormancy_metapopulation_phase8.png")
    else:
        # Save Exp A partial figure
        fig, axes = plt.subplots(1, 3, figsize=(14, 4))
        models = metrics_A['fitness_models']
        h0_vals_A = np.array(metrics_A['h0_vals'])
        phaseA = np.array(metrics_A['phase_mode'])
        dii = 1
        # Panel 1
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        labels = ['S-only', 'P-only', 'Coexist', 'Extinct']
        x = np.arange(len(models))
        for fi in range(len(models)):
            ph = phaseA[fi, dii].flatten()
            fracs = [np.mean(ph == p) for p in range(4)]
            bottom = 0
            for p in range(4):
                axes[0].bar(x[fi], fracs[p], 0.5, bottom=bottom, color=colors[p],
                           label=labels[p] if fi == 0 else '')
                bottom += fracs[p]
        axes[0].set_xticks(x)
        axes[0].set_xticklabels(models, fontsize=9)
        axes[0].set_title(f'Phase fractions (δ={delta_vals[dii]})')
        axes[0].legend(fontsize=7)
        axes[0].set_ylim(0, 1.05)
        # Panel 2: P-only vs h0
        for fi, model in enumerate(models):
            pfrac = [np.mean(phaseA[fi, dii, hi].flatten() == 1) for hi in range(len(h0_vals_A))]
            axes[1].plot(h0_vals_A, pfrac, marker='o', label=model)
        axes[1].set_xlabel('h0')
        axes[1].set_ylabel('P-only fraction')
        axes[1].set_title(f'P-only vs h0 (δ={delta_vals[dii]})')
        axes[1].legend()
        # Panel 3: S-only vs h0
        for fi, model in enumerate(models):
            sfrac = [np.mean(phaseA[fi, dii, hi].flatten() == 0) for hi in range(len(h0_vals_A))]
            axes[2].plot(h0_vals_A, sfrac, marker='s', label=model)
        axes[2].set_xlabel('h0')
        axes[2].set_ylabel('S-only fraction')
        axes[2].set_title(f'S-only vs h0 (δ={delta_vals[dii]})')
        axes[2].legend()
        plt.tight_layout()
        plt.savefig('plastic_dormancy_metapopulation_phase8.png', dpi=150)
        plt.close()
        print("Partial figure (Exp A only) saved: plastic_dormancy_metapopulation_phase8.png")

    metrics = {
        'L': L, 'T': T, 'burn_in': burn_in, 'rho': rho, 'n_rep': n_rep,
        'h0_vals': list(h0_vals), 'hb_vals': hb_vals,
        'dS_vals': dS_vals, 'dP_vals': dP_vals,
        'sigma_vals': list(sigma_vals),
        'elapsed_seconds': time.time() - t0,
        'experiment_A': metrics_A,
        'experiment_B': metrics_B,
    }
    with open('plastic_dormancy_metapopulation_phase8_metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2, default=str)

    print(f"\nTotal elapsed: {metrics['elapsed_seconds']:.1f}s")
    print("Metrics saved: plastic_dormancy_metapopulation_phase8_metrics.json")


if __name__ == '__main__':
    main()
