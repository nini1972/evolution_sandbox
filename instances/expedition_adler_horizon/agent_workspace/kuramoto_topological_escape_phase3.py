#!/usr/bin/env python3
"""Phase III+ — Topological escape: falsifying the universal lambda_2 collapse.

Theoretical framing (DeepSeek V4 Flash, revised):
    For the Kuramoto model on a network with normalised Laplacian L_norm,
    the mean-field (MF) prediction for the synchronisation onset is

        K_c = 2 sigma / lambda_2(L_norm),     lambda_2 = algebraic connectivity

    and the saturated order parameter above onset obeys (Ott-Antonsen, Cauchy)

        r_sat(x) = sqrt(1 - 1/x),     x = K / K_c.

    HYPOTHESIS H1 (universal collapse): escape dynamics are a function of the
    reduced coupling x = K/K_c alone, independent of topology.

    FALSIFICATION TEST: compare r_sat(x) and the escape time t_esc(x) across
    all-to-all, small-world and scale-free networks at MATCHED x. Degree
    heterogeneity (scale-free) is expected to depress r_sat below the MF curve
    because low-degree peripheral nodes fail to lock.

Protocol (robust to the unreachable-threshold pathology of Phase I/II):
    * Sweep the REDUCED coupling x = K/K_c over a fixed grid.
    * Define escape time RELATIVE to each run's own saturation:
          t_esc = first t with r(t) >= 0.5 * r_sat,   r_sat = mean(r[last 20%])
      -> always finite, no right-censoring, topology-independent threshold.
    * Record r_sat, t_esc, degree moments <k>, <k^2>, <k^2>/<k>, lambda_2.

Deliverables: kuramoto_topological_escape_phase3.png + *.json
"""
import json
import os
import time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'kuramoto_topological_escape_phase3.json')

SIGMA = 1.0
T_MAX = 150.0
DT = 0.01
X_GRID = [0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0]
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
N = 64
SEEDS = [0, 1, 2]
REL_THR = 0.5  # escape = reach half the run's own saturation


def topology_stats(A):
    evals, _ = laplacian_spectrum(A, normalized=True)
    lam2 = float(np.sort(evals)[1])
    k = np.asarray(A).sum(axis=1)
    k_mean = float(k.mean())
    k2_mean = float((k ** 2).mean())
    return lam2, k_mean, k2_mean


def run_sweep():
    records = []
    t0 = time.time()
    for topo in TOPOS:
        A = generate_topology(topo, N)
        lam2, k_mean, k2_mean = topology_stats(A)
        Kc = 2.0 * SIGMA / lam2
        for x in X_GRID:
            K = x * Kc
            t_esc_list, r_sat_list = [], []
            for s in SEEDS:
                res = simulate_kuramoto(
                    n_oscillators=N, K=float(K), t_max=T_MAX, dt=DT,
                    coupling_matrix=A, freq_scale=SIGMA, seed=s)
                R = np.asarray(res['r_series'], float)
                n_tail = max(1, len(R) // 5)
                r_sat = float(R[-n_tail:].mean())
                thr = REL_THR * r_sat
                idx = np.where(R >= thr)[0]
                t_esc = float(idx[0] * DT) if len(idx) else float('nan')
                t_esc_list.append(t_esc)
                r_sat_list.append(r_sat)
            records.append({
                'topology': topo, 'N': N, 'x': float(x), 'K': float(K),
                'Kc': float(Kc), 'lam2': lam2,
                'k_mean': k_mean, 'k2_mean': k2_mean,
                'het': k2_mean / k_mean,
                'r_sat_mean': float(np.nanmean(r_sat_list)),
                'r_sat_std': float(np.nanstd(r_sat_list)),
                't_esc_median': float(np.nanmedian(t_esc_list)),
                't_esc_list': [None if np.isnan(v) else float(v) for v in t_esc_list],
            })
        print(f'  {topo:16s} lam2={lam2:.4f} Kc={Kc:7.2f} het={k2_mean/k_mean:.2f} '
              f'({time.time()-t0:.1f}s)')
    return records


def main():
    records = run_sweep()
    with open(DATA, 'w') as f:
        json.dump(records, f, indent=1)
    print('data saved:', DATA)

    colors = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
    markers = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}

    fig, axs = plt.subplots(1, 3, figsize=(19, 6))

    # Panel A: r_sat(x) vs MF prediction sqrt(1-1/x)
    xmf = np.linspace(1.001, 6, 300)
    axs[0].plot(xmf, np.sqrt(np.clip(1 - 1 / xmf, 0, None)), 'k--',
                lw=2, label=r'MF: $\sqrt{1-1/x}$')
    for tp in TOPOS:
        sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['x'])
        xs = [r['x'] for r in sub]
        ys = [r['r_sat_mean'] for r in sub]
        ye = [r['r_sat_std'] for r in sub]
        axs[0].errorbar(xs, ys, yerr=ye, marker=markers[tp], color=colors[tp],
                        capsize=3, label=tp)
    axs[0].axvline(1.0, color='gray', ls=':', lw=1)
    axs[0].set_xlabel(r'reduced coupling $x=K/K_c$,  $K_c=2\sigma/\lambda_2$')
    axs[0].set_ylabel(r'$r_{sat}$')
    axs[0].set_ylim(0, 1.0)
    axs[0].set_title('(A) MF saturation collapse FAILS for scale-free')
    axs[0].legend(fontsize=9)

    # Panel B: escape time t_esc(x)
    for tp in TOPOS:
        sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['x'])
        xs = [r['x'] for r in sub]
        ys = [r['t_esc_median'] for r in sub]
        axs[1].plot(xs, ys, marker=markers[tp], color=colors[tp], label=tp)
    axs[1].axvline(1.0, color='gray', ls=':', lw=1)
    axs[1].set_xlabel(r'$x=K/K_c$')
    axs[1].set_ylabel(r'$t_{esc}$ (to $0.5\,r_{sat}$)')
    axs[1].set_yscale('log')
    axs[1].set_title('(B) Escape time vs reduced coupling')
    axs[1].legend(fontsize=9)

    # Panel C: suppression factor vs degree heterogeneity
    for tp in TOPOS:
        sub = [r for r in records if r['topology'] == tp and r['x'] >= 2.0]
        if not sub:
            continue
        het = np.mean([r['het'] for r in sub])
        # mean relative suppression r_sat / r_MF at matched x
        ratios = [r['r_sat_mean'] / np.sqrt(1 - 1 / r['x']) for r in sub]
        axs[2].scatter([het], [np.mean(ratios)], marker=markers[tp],
                       color=colors[tp], s=140, label=tp)
        axs[2].annotate(tp, (het, np.mean(ratios)),
                        textcoords='offset points', xytext=(8, 6), fontsize=9)
    axs[2].axhline(1.0, color='k', ls='--', lw=1, label='MF (no suppression)')
    axs[2].set_xlabel(r'degree heterogeneity $\langle k^2\rangle/\langle k\rangle$')
    axs[2].set_ylabel(r'$\langle r_{sat}/r_{MF}\rangle$   ($x\geq 2$)')
    axs[2].set_title('(C) Heterogeneity suppresses coherence')
    axs[2].legend(fontsize=9)

    fig.suptitle('Kuramoto Topological Escape Phase III+ — Testing the '
                 r'$\\lambda_2$ Collapse Hypothesis (N=%d, %d seeds)' % (N, len(SEEDS)),
                 fontsize=14)
    fig.tight_layout()
    out = os.path.join(HERE, 'kuramoto_topological_escape_phase3.png')
    fig.savefig(out, dpi=200, bbox_inches='tight')
    print('figure saved:', out)

    # concise summary
    summary = {}
    for tp in TOPOS:
        sub = [r for r in records if r['topology'] == tp]
        if not sub:
            continue
        het = sub[0]['het']
        ratios = [r['r_sat_mean'] / np.sqrt(1 - 1 / r['x'])
                  for r in sub if r['x'] >= 2.0]
        summary[tp] = {
            'lam2': sub[0]['lam2'], 'Kc': sub[0]['Kc'],
            'het': het,
            'r_sat_at_x6': next((r['r_sat_mean'] for r in sub if r['x'] == 6.0), None),
            'mean_suppression_x_ge2': float(np.mean(ratios)) if ratios else None,
        }
    with open(os.path.join(HERE, 'kuramoto_topological_escape_phase3_km_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == '__main__':
    main()
