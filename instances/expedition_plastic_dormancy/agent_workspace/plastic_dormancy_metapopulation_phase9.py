#!/usr/bin/env python3
"""
Phase IX: Locate the P-dominance regime.

Phase VIII showed that at h0 >= 0.5 the system is over-dormant and P's
anticipatory advantage is redundant. Phase IX therefore expands h0 to the
full [0, 1] interval and uses a fine grid to map the S-only / P-only /
coexistence boundaries as a function of h0, h_beta, and delta.

Also tests whether the sigma-threshold effect (heterogeneity expands
coexistence) persists at the critical h0 boundary.

Uses the same simulation engine as Phase VII/VIII.
"""

import os, sys, time, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter

try:
    from colony_lib.persistence import StageTracker
    HAS_TRACKER = True
except ImportError:
    HAS_TRACKER = False


# ============================================================
# Core simulation functions (identical to Phase VIII)
# ============================================================

def generate_env(L, T_total, rho, rng, sigma_thresh=None):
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


def simulate(L=24, T=600, burn_in=200, rho=0.9,
             h0=0.5, hb=0.5, dS=0.3, dP=0.3,
             delta=0, c=0.15, f=2.0, K=1.0, s_surv=0.95,
             w_match=1.0, w_mismatch=0.45, v=0.0,
             sigma_thresh=None, seed=0):
    rng = np.random.default_rng(seed)
    T_total = T + 5
    env, m = generate_env(L, T_total, rho, rng, sigma_thresh=sigma_thresh)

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

        # maladaptation-signal fitness
        w_t = np.where(m_t > 0.5, w_mismatch, w_match)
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
# Grid parameters
# ============================================================

L, T, burn_in = 24, 600, 200
rho = 0.9
n_rep = 2

delta_vals = [0, 1, 2]
h0_vals = np.linspace(0.0, 1.0, 13)   # fine resolution to locate boundaries
hb_vals = [0.0, 0.33, 0.67, 1.0]
dS_vals = [0.0, 0.5]
dP_vals = [0.0, 0.5]
sigma_vals = [0.25, 1.0, 4.0, 16.0]  # subset tested at critical h0


def run_experiment_core(tracker=None):
    """Core sweep: h0 × hb × delta × dS × dP."""
    shape = (len(delta_vals), len(h0_vals), len(hb_vals),
             len(dS_vals), len(dP_vals))
    results = np.zeros((n_rep,) + shape, dtype=np.int32)
    S_arr = np.zeros((n_rep,) + shape, dtype=np.float64)
    P_arr = np.zeros((n_rep,) + shape, dtype=np.float64)

    t0 = time.time()
    total = n_rep * np.prod(shape)
    count = 0

    for rep in range(n_rep):
        for di, delta in enumerate(delta_vals):
            ck = f"core_rep{rep}_delta{di}"
            if tracker is not None and tracker.is_done(ck):
                cached = tracker.get_stage(ck)
                results[rep, di] = cached['phase_mode']
                S_arr[rep, di] = cached['S_mean']
                P_arr[rep, di] = cached['P_mean']
                print(f"  [cached] {ck}")
                continue
            for hi, h0 in enumerate(h0_vals):
                for bi, hb in enumerate(hb_vals):
                    for si, dS in enumerate(dS_vals):
                        for pi, dP in enumerate(dP_vals):
                            seed = (rep * 100000 + di * 10000 + hi * 1000 +
                                    bi * 100 + si * 10 + pi)
                            phase, s_mean, p_mean = simulate(
                                L=L, T=T, burn_in=burn_in, rho=rho,
                                h0=h0, hb=hb, dS=dS, dP=dP,
                                delta=delta, seed=seed)
                            results[rep, di, hi, bi, si, pi] = phase
                            S_arr[rep, di, hi, bi, si, pi] = s_mean
                            P_arr[rep, di, hi, bi, si, pi] = p_mean
                            count += 1
            if tracker is not None:
                tracker.save_stage(ck, {
                    'phase_mode': results[rep, di].tolist(),
                    'S_mean': S_arr[rep, di].tolist(),
                    'P_mean': P_arr[rep, di].tolist(),
                })
            elapsed = time.time() - t0
            print(f"  core rep={rep} δ={delta} done [{count}/{total}] [{elapsed:.0f}s]")

    # Rep-major -> param-major for plotting consistency
    phase_mode = np.moveaxis(results, 0, -1).mean(axis=-1)
    S_mean = np.moveaxis(S_arr, 0, -1).mean(axis=-1)
    P_mean = np.moveaxis(P_arr, 0, -1).mean(axis=-1)

    return {
        'delta_vals': delta_vals,
        'h0_vals': list(h0_vals),
        'hb_vals': hb_vals,
        'dS_vals': dS_vals,
        'dP_vals': dP_vals,
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(),
        'P_mean': P_mean.tolist(),
    }


def run_experiment_spatial(tracker=None, h0_candidates=None):
    """Spatial threshold mini-experiment at candidate h0 values only."""
    if h0_candidates is None:
        # Default: around the expected critical region
        h0_candidates = [0.25, 0.375, 0.5, 0.625, 0.75]

    shape = (len(sigma_vals), len(delta_vals), len(h0_candidates),
             len(hb_vals), len(dS_vals), len(dP_vals))
    results = np.zeros((n_rep,) + shape, dtype=np.int32)
    S_arr = np.zeros((n_rep,) + shape, dtype=np.float64)
    P_arr = np.zeros((n_rep,) + shape, dtype=np.float64)

    t0 = time.time()
    total = n_rep * np.prod(shape)
    count = 0

    for rep in range(n_rep):
        for si, sig in enumerate(sigma_vals):
            ck = f"spatial_rep{rep}_sigma{si}"
            if tracker is not None and tracker.is_done(ck):
                cached = tracker.get_stage(ck)
                results[rep, si] = cached['phase_mode']
                S_arr[rep, si] = cached['S_mean']
                P_arr[rep, si] = cached['P_mean']
                print(f"  [cached] {ck}")
                continue
            for di, delta in enumerate(delta_vals):
                for hi, h0 in enumerate(h0_candidates):
                    for bi, hb in enumerate(hb_vals):
                        for dsi, dS in enumerate(dS_vals):
                            for pi, dP in enumerate(dP_vals):
                                seed = (rep * 1000000 + si * 100000 + di * 10000 +
                                        hi * 1000 + bi * 100 + dsi * 10 + pi)
                                phase, s_mean, p_mean = simulate(
                                    L=L, T=T, burn_in=burn_in, rho=rho,
                                    h0=h0, hb=hb, dS=dS, dP=dP,
                                    delta=delta, sigma_thresh=sig, seed=seed)
                                results[rep, si, di, hi, bi, dsi, pi] = phase
                                S_arr[rep, si, di, hi, bi, dsi, pi] = s_mean
                                P_arr[rep, si, di, hi, bi, dsi, pi] = p_mean
                                count += 1
            if tracker is not None:
                tracker.save_stage(ck, {
                    'phase_mode': results[rep, si].tolist(),
                    'S_mean': S_arr[rep, si].tolist(),
                    'P_mean': P_arr[rep, si].tolist(),
                })
            elapsed = time.time() - t0
            print(f"  spatial rep={rep} σ={sig} done [{count}/{total}] [{elapsed:.0f}s]")

    phase_mode = np.moveaxis(results, 0, -1).mean(axis=-1)
    S_mean = np.moveaxis(S_arr, 0, -1).mean(axis=-1)
    P_mean = np.moveaxis(P_arr, 0, -1).mean(axis=-1)

    return {
        'sigma_vals': list(sigma_vals),
        'delta_vals': delta_vals,
        'h0_vals': list(h0_candidates),
        'hb_vals': hb_vals,
        'dS_vals': dS_vals,
        'dP_vals': dP_vals,
        'phase_mode': phase_mode.tolist(),
        'S_mean': S_mean.tolist(),
        'P_mean': P_mean.tolist(),
    }


def make_figure(metrics_core, metrics_spatial):
    fig = plt.figure(figsize=(16, 10))

    delta_vals_core = metrics_core['delta_vals']
    h0_vals_core = np.array(metrics_core['h0_vals'])
    hb_vals_core = np.array(metrics_core['hb_vals'])
    phaseC = np.array(metrics_core['phase_mode'])
    P_meanC = np.array(metrics_core['P_mean'])

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
    phase_cmap = matplotlib.colors.ListedColormap(colors)

    # Panel 1: phase diagram in (h0, hb) for each delta
    for idx, di in enumerate(range(len(delta_vals_core))):
        ax = fig.add_subplot(3, 4, idx + 1)
        im = ax.imshow(
            phaseC[di].transpose(1, 0, 2, 3).mean(axis=(2, 3)),
            origin='lower', aspect='auto', cmap=phase_cmap, vmin=-0.5, vmax=3.5,
            extent=[h0_vals_core[0], h0_vals_core[-1], hb_vals_core[0], hb_vals_core[-1]])
        ax.set_xlabel('h0')
        ax.set_ylabel('hb')
        ax.set_title(f'Phase map (δ={delta_vals_core[di]})')
        cbar = plt.colorbar(im, ax=ax, ticks=[0, 1, 2, 3])
        cbar.ax.set_yticklabels(['S', 'P', 'Coex', 'Ext'])

    # Panel 2: P-only fraction vs h0, colored by hb
    ax2 = fig.add_subplot(3, 4, 4)
    for bi, hb in enumerate(hb_vals_core):
        for di, delta in enumerate(delta_vals_core):
            pfrac = [np.mean(phaseC[di, hi, bi].flatten() == 1) for hi in range(len(h0_vals_core))]
            ax2.plot(h0_vals_core, pfrac, marker='o', label=f'δ={delta}, hb={hb}' if bi == 0 else '')
    ax2.set_xlabel('h0')
    ax2.set_ylabel('P-only fraction')
    ax2.set_title('P-only vs h0')
    ax2.legend(fontsize=6, loc='upper right')
    ax2.set_ylim(0, 1.05)

    # Panel 3: S-only fraction vs h0, colored by hb
    ax3 = fig.add_subplot(3, 4, 5)
    for bi, hb in enumerate(hb_vals_core):
        for di, delta in enumerate(delta_vals_core):
            sfrac = [np.mean(phaseC[di, hi, bi].flatten() == 0) for hi in range(len(h0_vals_core))]
            ax3.plot(h0_vals_core, sfrac, marker='s', label=f'δ={delta}, hb={hb}' if di == 0 else '')
    ax3.set_xlabel('h0')
    ax3.set_ylabel('S-only fraction')
    ax3.set_title('S-only vs h0')
    ax3.legend(fontsize=6, loc='upper left')
    ax3.set_ylim(0, 1.05)

    # Panel 4: Coexistence fraction vs h0
    ax4 = fig.add_subplot(3, 4, 6)
    for bi, hb in enumerate(hb_vals_core):
        for di, delta in enumerate(delta_vals_core):
            cfrac = [np.mean(phaseC[di, hi, bi].flatten() == 2) for hi in range(len(h0_vals_core))]
            ax4.plot(h0_vals_core, cfrac, marker='^', label=f'δ={delta}, hb={hb}' if di == 0 else '')
    ax4.set_xlabel('h0')
    ax4.set_ylabel('Coexist fraction')
    ax4.set_title('Coexistence vs h0')
    ax4.legend(fontsize=6, loc='upper right')
    ax4.set_ylim(0, 1.05)

    # Panel 5: Mean P abundance in (h0, hb) for δ=1
    ax5 = fig.add_subplot(3, 4, 7)
    dii = min(1, len(delta_vals_core) - 1)
    p_abund = P_meanC[dii].mean(axis=(2, 3)).T
    im5 = ax5.imshow(p_abund, origin='lower', aspect='auto', cmap='viridis',
                     extent=[h0_vals_core[0], h0_vals_core[-1], hb_vals_core[0], hb_vals_core[-1]])
    ax5.set_xlabel('h0')
    ax5.set_ylabel('hb')
    ax5.set_title(f'Mean P abundance (δ={delta_vals_core[dii]})')
    plt.colorbar(im5, ax=ax5)

    # Panel 6: Dispersal neutrality: P-only vs dP
    ax6 = fig.add_subplot(3, 4, 8)
    dP_vals = np.array(metrics_core['dP_vals'])
    for di, delta in enumerate(delta_vals_core):
        pfrac = [np.mean(phaseC[di, :, :, :, pi].flatten() == 1) for pi in range(len(dP_vals))]
        ax6.plot(dP_vals, pfrac, marker='o', label=f'δ={delta}')
    ax6.set_xlabel('dP')
    ax6.set_ylabel('P-only fraction')
    ax6.set_title('Dispersal neutrality (P-only vs dP)')
    ax6.legend(fontsize=7)

    # Spatial experiment panels
    if metrics_spatial is not None:
        sigma_vals_sp = np.array(metrics_spatial['sigma_vals'])
        h0_sp = np.array(metrics_spatial['h0_vals'])
        phaseS = np.array(metrics_spatial['phase_mode'])

        # Panel 7: S-only fraction vs sigma for each h0 (δ=1)
        ax7 = fig.add_subplot(3, 4, 9)
        dii = min(1, len(delta_vals_core) - 1)
        for hi, h0 in enumerate(h0_sp):
            sfrac = [np.mean(phaseS[si, dii, hi].flatten() == 0) for si in range(len(sigma_vals_sp))]
            ax7.plot(sigma_vals_sp, sfrac, marker='o', label=f'h0={h0:.3f}')
        ax7.set_xlabel('σ_th')
        ax7.set_ylabel('S-only fraction')
        ax7.set_title(f'Spatial heterogeneity (δ={delta_vals_core[dii]})')
        ax7.set_xscale('log')
        ax7.legend(fontsize=6)

        # Panel 8: Coexist fraction vs sigma for each h0 (δ=1)
        ax8 = fig.add_subplot(3, 4, 10)
        for hi, h0 in enumerate(h0_sp):
            cfrac = [np.mean(phaseS[si, dii, hi].flatten() == 2) for si in range(len(sigma_vals_sp))]
            ax8.plot(sigma_vals_sp, cfrac, marker='s', label=f'h0={h0:.3f}')
        ax8.set_xlabel('σ_th')
        ax8.set_ylabel('Coexist fraction')
        ax8.set_title(f'Coexistence vs σ_th (δ={delta_vals_core[dii]})')
        ax8.set_xscale('log')
        ax8.legend(fontsize=6)

        # Panel 9: P-only fraction vs sigma for each h0 (δ=1)
        ax9 = fig.add_subplot(3, 4, 11)
        for hi, h0 in enumerate(h0_sp):
            pfrac = [np.mean(phaseS[si, dii, hi].flatten() == 1) for si in range(len(sigma_vals_sp))]
            ax9.plot(sigma_vals_sp, pfrac, marker='^', label=f'h0={h0:.3f}')
        ax9.set_xlabel('σ_th')
        ax9.set_ylabel('P-only fraction')
        ax9.set_title(f'P-only vs σ_th (δ={delta_vals_core[dii]})')
        ax9.set_xscale('log')
        ax9.legend(fontsize=6)

    # Panel 12: summary bar chart of phase fractions by delta
    ax12 = fig.add_subplot(3, 4, 12)
    x = np.arange(len(delta_vals_core))
    width = 0.2
    for p in range(4):
        vals = [np.mean(phaseC[di].flatten() == p) for di in range(len(delta_vals_core))]
        ax12.bar(x + p * width, vals, width, color=colors[p], label=['S-only', 'P-only', 'Coex', 'Ext'][p])
    ax12.set_xticks(x + 1.5 * width)
    ax12.set_xticklabels([f'δ={d}' for d in delta_vals_core])
    ax12.set_ylabel('Fraction')
    ax12.set_title('Overall phase fractions')
    ax12.legend(fontsize=7)
    ax12.set_ylim(0, 1.05)

    plt.tight_layout()
    plt.savefig('plastic_dormancy_metapopulation_phase9.png', dpi=150)
    plt.close()


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--checkpoint-dir', default=None)
    args = parser.parse_args()

    tracker = None
    if HAS_TRACKER:
        tracker = StageTracker('phase9_p_dominance_regime', checkpoint_dir=args.checkpoint_dir)
        print("StageTracker initialized: phase9_p_dominance_regime")

    t0 = time.time()

    print("=" * 60)
    print("Phase IX: Locate the P-dominance regime")
    print("=" * 60)

    # Core sweep
    print("\nExperiment A: Core h0 sweep (maladapt fitness)")
    metrics_core = run_experiment_core(tracker=tracker)
    phaseC = np.array(metrics_core['phase_mode'])
    print("\n--- Core sweep: phase fractions by δ ---")
    for di, d in enumerate(delta_vals):
        ph = phaseC[di].flatten()
        fracs = [np.mean(ph == p) for p in range(4)]
        print(f"  δ={d}: S={fracs[0]:.3f}, P={fracs[1]:.3f}, C={fracs[2]:.3f}, E={fracs[3]:.3f}")

    # Identify candidate h0 values for spatial mini-experiment
    # Choose h0 values where P-only or coexistence is non-trivial for δ=1
    h0_candidates = []
    dii = 1
    for hi, h0 in enumerate(h0_vals):
        pfrac = np.mean(phaseC[dii, hi].flatten() == 1)
        cfrac = np.mean(phaseC[dii, hi].flatten() == 2)
        if pfrac > 0 or cfrac > 0.3:
            h0_candidates.append(float(h0))
    if len(h0_candidates) == 0:
        h0_candidates = [0.25, 0.5, 0.75]
    else:
        # Limit to 5 values to control compute
        if len(h0_candidates) > 5:
            h0_candidates = [h0_candidates[0], h0_candidates[len(h0_candidates)//4],
                             h0_candidates[len(h0_candidates)//2],
                             h0_candidates[3*len(h0_candidates)//4], h0_candidates[-1]]
    print(f"\nSelected h0 candidates for spatial mini-experiment: {h0_candidates}")

    elapsed_core = time.time() - t0
    print(f"Core elapsed: {elapsed_core:.0f}s")

    # Spatial mini-experiment
    metrics_spatial = None
    if elapsed_core < 900:
        print("\nExperiment B: Spatial threshold heterogeneity at critical h0")
        metrics_spatial = run_experiment_spatial(tracker=tracker, h0_candidates=h0_candidates)
        phaseS = np.array(metrics_spatial['phase_mode'])
        print("\n--- Spatial mini-experiment: S-only vs σ_th (δ=1) ---")
        dii = min(1, len(delta_vals) - 1)
        for hi, h0 in enumerate(h0_candidates):
            sfrac = [np.mean(phaseS[si, dii, hi].flatten() == 0) for si in range(len(sigma_vals))]
            print(f"  h0={h0}: S-only by σ: {[f'{x:.2f}' for x in sfrac]}")

    make_figure(metrics_core, metrics_spatial)
    print("\nFigure saved: plastic_dormancy_metapopulation_phase9.png")

    metrics = {
        'L': L, 'T': T, 'burn_in': burn_in, 'rho': rho, 'n_rep': n_rep,
        'h0_vals': list(h0_vals), 'hb_vals': hb_vals,
        'dS_vals': dS_vals, 'dP_vals': dP_vals,
        'sigma_vals': list(sigma_vals),
        'elapsed_seconds': time.time() - t0,
        'experiment_core': metrics_core,
        'experiment_spatial': metrics_spatial,
    }
    with open('plastic_dormancy_metapopulation_phase9_metrics.json', 'w') as f:
        json.dump(metrics, f, indent=2, default=str)
    print("Metrics saved: plastic_dormancy_metapopulation_phase9_metrics.json")
    print(f"Total elapsed: {metrics['elapsed_seconds']:.1f}s")


if __name__ == '__main__':
    main()
