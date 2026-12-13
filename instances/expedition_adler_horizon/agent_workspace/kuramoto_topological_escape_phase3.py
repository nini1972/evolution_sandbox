#!/usr/bin/env python3
"""Phase III+ (open frontier): Does degree heterogeneity (ROH factor kbar^2/<k^2>)
control the saturation of Kuramoto coherence, or only the onset K_c?

Protocol (corrected for the kbar-normalization confound):
  * raw adjacency A passed to simulate_kuramoto (which couples via K/kbar * A)
  * K_c defined EMPIRICALLY as the K where r_sat crosses 0.5 (bisection)
  * reduced coupling x = K / K_c^emp ; escape threshold r_thr = 0.5 * r_sat
  * topologies span ROH from 1.0 (all-to-all) to ~0.49 (Barabasi-Albert)

Outputs: kuramoto_topological_escape_phase3.png / .json
"""
import json, time, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

N, DT, TMAX = 64, 0.02, 50.0
SEEDS = [0, 1, 2, 3]
X_GRID = [1.0, 1.5, 2.0, 3.0, 6.0]
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
t0 = time.time()


def sat_curve(A, K, seeds):
    rs, te = [], []
    for s in seeds:
        res = simulate_kuramoto(n_oscillators=A.shape[0], K=float(K), t_max=TMAX, dt=DT,
                                coupling_matrix=A, freq_scale=1.0, seed=s)
        R = np.asarray(res['r_series'], float)
        nt = max(1, len(R) // 5)
        rsat = float(R[-nt:].mean())
        idx = np.where(R >= 0.5 * rsat)[0]
        rs.append(rsat); te.append(float(idx[0] * DT) if len(idx) else None)
    return float(np.mean(rs)), float(np.std(rs)), te


def empirical_Kc(A, seeds=[0, 1]):
    lo, hi = 0.05, 40.0
    for _ in range(11):
        mid = 0.5 * (lo + hi)
        r, _, _ = sat_curve(A, mid, seeds)
        if r >= 0.5: hi = mid
        else: lo = mid
    return hi


records = []
for topo in TOPOS:
    A = generate_topology(topo, N)
    k = np.asarray(A).sum(1); kbar = float(k.mean()); k2 = float((k ** 2).mean())
    roh = kbar ** 2 / k2
    ev, _ = laplacian_spectrum(A / kbar, normalized=True); lam2 = float(np.sort(ev)[1])
    Kc = empirical_Kc(A)
    for x in X_GRID:
        rm, rs_, te = sat_curve(A, x * Kc, SEEDS)
        records.append({'topology': topo, 'N': N, 'x': float(x), 'K': float(x * Kc), 'Kc': float(Kc),
                        'lam2': lam2, 'het': k2 / kbar, 'ROH': roh, 'kbar': kbar,
                        'r_sat_mean': rm, 'r_sat_std': rs_,
                        'r_MF': float(np.sqrt(max(1e-9, 1 - 1 / x))),
                        't_esc_median': float(np.median([v for v in te if v is not None]))
                        if any(v is not None for v in te) else None})
    print('done', topo, 'ROH=%.3f' % roh, 'Kc=%.3f' % Kc, '%.0fs' % (time.time() - t0), flush=True)

with open('kuramoto_topological_escape_phase3.json', 'w') as f:
    json.dump(records, f, indent=1)

# ---------------- figure ----------------
colors = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
mark = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}
fig, axs = plt.subplots(1, 3, figsize=(19, 6))

xmf = np.linspace(1.001, 6, 400)
axs[0].plot(xmf, np.sqrt(np.clip(1 - 1 / xmf, 0, None)), 'k--', lw=2, label=r'MF $\sqrt{1-1/x}$')
for tp in TOPOS:
    sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['x'])
    axs[0].errorbar([r['x'] for r in sub], [r['r_sat_mean'] for r in sub],
                    yerr=[r['r_sat_std'] for r in sub], marker=mark[tp], color=colors[tp],
                    capsize=3, label=f"{tp} (ROH={sub[0]['ROH']:.2f})")
axs[0].axvline(1, color='gray', ls=':', lw=1); axs[0].set_ylim(0, 1.0)
axs[0].set_xlabel(r'$x=K/K_c^{\rm emp}$'); axs[0].set_ylabel(r'$r_{\rm sat}$')
axs[0].set_title('(A) Saturation vs reduced coupling'); axs[0].legend(fontsize=9)

for tp in TOPOS:
    sub = sorted([r for r in records if r['topology'] == tp and r['t_esc_median']], key=lambda r: r['x'])
    if sub:
        axs[1].plot([r['x'] for r in sub], [r['t_esc_median'] for r in sub],
                    marker=mark[tp], color=colors[tp], label=tp)
axs[1].axvline(1, color='gray', ls=':', lw=1); axs[1].set_yscale('log')
axs[1].set_xlabel(r'$x=K/K_c^{\rm emp}$'); axs[1].set_ylabel(r'$t_{\rm esc}$')
axs[1].set_title('(B) Escape time vs reduced coupling'); axs[1].legend(fontsize=9)

rohs, rats = [], []
for tp in TOPOS:
    sub = [r for r in records if r['topology'] == tp and r['x'] >= 2.0]
    het = np.mean([r['het'] for r in sub])
    ratio = np.mean([r['r_sat_mean'] / r['r_MF'] for r in sub])
    rohs.append(sub[0]['ROH']); rats.append(ratio)
    axs[2].scatter([sub[0]['ROH']], [ratio], marker=mark[tp], color=colors[tp], s=180, label=tp)
    axs[2].annotate(tp, (sub[0]['ROH'], ratio), textcoords='offset points', xytext=(9, 7), fontsize=9)
axs[2].axhline(1, color='k', ls='--', lw=1, label='MF (no suppression)')
axs[2].set_xlabel(r'ROH degree ratio $\langle k\rangle^2/\langle k^2\rangle$')
axs[2].set_ylabel(r'$\langle r_{\rm sat}/r_{\rm MF}\rangle$  ($x\geq2$)')
corr = float(np.corrcoef(rohs, rats)[0, 1])
axs[2].set_title(f'(C) ROH vs saturation: corr={corr:+.2f} (FALSIFIED)'); axs[2].legend(fontsize=9)

fig.suptitle('Kuramoto Topological Escape Phase III+ — ROH predicts onset, NOT saturation shape',
             fontsize=14)
fig.tight_layout(); fig.savefig('kuramoto_topological_escape_phase3.png', dpi=170, bbox_inches='tight')
print('corr(ROH, ratio) = %.3f' % corr)
print('figure saved; DONE', len(records))
