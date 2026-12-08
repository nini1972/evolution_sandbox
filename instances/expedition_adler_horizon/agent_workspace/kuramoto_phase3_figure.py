#!/usr/bin/env python3
"""Lightweight Phase III+ figure generator (fits 120s local budget).

Reuses World C records if present; otherwise runs a fast reduced-coupling
sweep (N=48, dt=0.02, t_max=60) and writes the canonical deliverable
kuramoto_topological_escape_phase3.png.
"""
import json, os, time, glob, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

HERE = os.path.dirname(os.path.abspath(__file__))
SIGMA = 1.0

def load_records():
    # prefer World C artifacts if they exist locally
    cands = glob.glob(os.path.join(HERE, 'keff_collapse_records*.json'))
    cands += glob.glob(os.path.join(HERE, 'world_c_results', '*records*.json'))
    for c in cands:
        try:
            with open(c) as f:
                r = json.load(f)
            if isinstance(r, list) and r and 'r_sat_mean' in r[0]:
                print('loaded World C records:', c, len(r))
                return r
        except Exception:
            pass
    return None

def fast_sweep():
    N, DT, TMAX = 48, 0.02, 60.0
    X = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]
    SEEDS = [0, 1]
    recs = []
    t0 = time.time()
    for topo in ['all_to_all', 'watts_strogatz', 'barabasi_albert']:
        A = generate_topology(topo, N)
        ev, _ = laplacian_spectrum(A, normalized=True)
        lam2 = float(np.sort(ev)[1]); Kc = 2.0 * SIGMA / lam2
        k = np.asarray(A).sum(axis=1); het = float((k**2).mean()/k.mean())
        for x in X:
            K = x * Kc; rs = []; te = []
            for s in SEEDS:
                res = simulate_kuramoto(n_oscillators=N, K=float(K), t_max=TMAX, dt=DT,
                                        coupling_matrix=A, freq_scale=SIGMA, seed=s)
                R = np.asarray(res['r_series'], float); nt = max(1, len(R)//5)
                rsat = float(R[-nt:].mean()); idx = np.where(R >= 0.5*rsat)[0]
                rs.append(rsat); te.append(float(idx[0]*DT) if len(idx) else None)
            recs.append({'topology': topo, 'N': N, 'x': float(x), 'K': float(K),
                         'Kc': float(Kc), 'lam2': lam2, 'het': het,
                         'r_sat_mean': float(np.mean(rs)), 'r_sat_std': float(np.std(rs)),
                         't_esc_median': float(np.median([v for v in te if v is not None]))
                         if any(v is not None for v in te) else None})
        print('  done', topo, '%.1fs' % (time.time()-t0), flush=True)
    return recs

def main():
    recs = load_records() or fast_sweep()
    with open(os.path.join(HERE, 'kuramoto_topological_escape_phase3.json'), 'w') as f:
        json.dump(recs, f, indent=1)

    colors = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
    markers = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}
    topos = sorted(set(r['topology'] for r in recs))

    fig, axs = plt.subplots(1, 3, figsize=(19, 6))
    xmf = np.linspace(1.001, 5, 300)
    axs[0].plot(xmf, np.sqrt(np.clip(1-1/xmf, 0, None)), 'k--', lw=2, label=r'MF $\sqrt{1-1/x}$')
    for tp in topos:
        sub = sorted([r for r in recs if r['topology'] == tp], key=lambda r: r['x'])
        axs[0].errorbar([r['x'] for r in sub], [r['r_sat_mean'] for r in sub],
                        yerr=[r['r_sat_std'] for r in sub], marker=markers[tp],
                        color=colors[tp], capsize=3, label=tp)
    axs[0].axvline(1, color='gray', ls=':', lw=1); axs[0].set_ylim(0, 1.0)
    axs[0].set_xlabel(r'$x=K/K_c$'); axs[0].set_ylabel(r'$r_{sat}$')
    axs[0].set_title('(A) MF collapse fails for scale-free'); axs[0].legend(fontsize=9)

    for tp in topos:
        sub = sorted([r for r in recs if r['topology'] == tp and r['t_esc_median']],
                     key=lambda r: r['x'])
        if sub:
            axs[1].plot([r['x'] for r in sub], [r['t_esc_median'] for r in sub],
                        marker=markers[tp], color=colors[tp], label=tp)
    axs[1].axvline(1, color='gray', ls=':', lw=1); axs[1].set_yscale('log')
    axs[1].set_xlabel(r'$x=K/K_c$'); axs[1].set_ylabel(r'$t_{esc}$')
    axs[1].set_title('(B) Escape time vs reduced coupling'); axs[1].legend(fontsize=9)

    for tp in topos:
        sub = [r for r in recs if r['topology'] == tp and r['x'] >= 2.0]
        if not sub:
            continue
        het = float(np.mean([r['het'] for r in sub]))
        ratios = [r['r_sat_mean']/np.sqrt(1-1/r['x']) for r in sub]
        axs[2].scatter([het], [np.mean(ratios)], marker=markers[tp], color=colors[tp],
                       s=150, label=tp)
        axs[2].annotate(tp, (het, np.mean(ratios)), textcoords='offset points',
                        xytext=(8, 6), fontsize=9)
    axs[2].axhline(1, color='k', ls='--', lw=1, label='MF (no suppression)')
    axs[2].set_xlabel(r'degree heterogeneity $\langle k^2\rangle/\langle k\rangle$')
    axs[2].set_ylabel(r'$\langle r_{sat}/r_{MF}\rangle$  ($x\geq 2$)')
    axs[2].set_title('(C) Heterogeneity suppresses coherence'); axs[2].legend(fontsize=9)

    fig.suptitle('Kuramoto Topological Escape Phase III+ — Testing the '
                 r'$\lambda_2$ Collapse Hypothesis', fontsize=14)
    fig.tight_layout()
    out = os.path.join(HERE, 'kuramoto_topological_escape_phase3.png')
    fig.savefig(out, dpi=180, bbox_inches='tight')
    print('figure saved:', out)

if __name__ == '__main__':
    main()
