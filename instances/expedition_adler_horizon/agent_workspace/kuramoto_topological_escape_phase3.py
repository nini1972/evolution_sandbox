#!/usr/bin/env python3
"""Phase III+ definitive: topology-resolved Kuramoto onset & saturation.

Key methodological fixes over the Phase-III drafts:
  * Bisection ceiling raised to 400.0 (prior Kc=20.0 for WS/BA was a CEILING ARTIFACT).
  * T_MAX raised to 2000.0 with a WINDOW-DRIFT DIAGNOSTIC: we report
    r_sat measured on the last 10% and last 25% of the trajectory and the
    relative drift, so finite-T (critical-slowing-down) contamination is
    *measured*, not assumed away.
  * x = K / Kc_emp is recomputed from the corrected (ceiling-free) Kc.

Falsifiable claim under test: saturation suppression beyond onset is
controlled by the degree-heterogeneity ratio ROH = <k>^2/<k^2> (or lambda_2),
NOT by K_c alone.
"""
import json, time, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

N, DT, TMAX = 64, 0.02, 2000.0
SEEDS = [0, 1, 2]
X_GRID = [0.5, 1.0, 1.5, 2.0, 3.0, 6.0]
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
KC_CEIL = 400.0


def sat_curve(A, K, seeds):
    """Return (r_sat_mean, r_sat_std, drift, t_esc_list).

    drift = (r_last10 - r_last25) / r_last25 ; a converged run has |drift| < ~0.05.
    """
    rs, te, drifts = [], [], []
    for s in seeds:
        res = simulate_kuramoto(n_oscillators=A.shape[0], K=float(K), t_max=TMAX,
                                dt=DT, coupling_matrix=A, freq_scale=1.0, seed=s)
        R = np.asarray(res['r_series'], float)
        n = len(R)
        r10 = R[-max(1, n // 10):].mean()
        r25 = R[-max(1, n // 4):].mean()
        rs.append(r10); drifts.append((r10 - r25) / max(1e-9, r25))
        idx = np.where(R >= 0.5 * r10)[0]
        te.append(float(idx[0] * DT) if len(idx) else None)
    return float(np.mean(rs)), float(np.std(rs)), float(np.mean(drifts)), te


def empirical_Kc(A, seeds=(0, 1)):
    lo, hi = 0.05, KC_CEIL
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        r, _, _, _ = sat_curve(A, mid, seeds)
        if r >= 0.5:
            hi = mid
        else:
            lo = mid
    return hi


records = []
t0 = time.time()
for topo in TOPOS:
    A = generate_topology(topo, N)
    k = np.asarray(A).sum(1); kbar = float(k.mean()); k2 = float((k ** 2).mean())
    roh = kbar ** 2 / k2
    ev, _ = laplacian_spectrum(A / kbar, normalized=True)
    lam2 = float(np.sort(ev)[1])
    Kc = empirical_Kc(A)
    for x in X_GRID:
        rm, rs_, dr, te = sat_curve(A, x * Kc, SEEDS)
        records.append(dict(topology=topo, N=N, x=float(x), K=float(x * Kc), Kc=float(Kc),
                            lam2=lam2, ROH=roh, het=k2 / kbar, kbar=kbar,
                            r_sat_mean=rm, r_sat_std=rs_, drift=dr,
                            r_MF=float(np.sqrt(max(1e-9, 1 - 1 / x))),
                            t_esc_median=(float(np.median([v for v in te if v is not None]))
                                          if any(v is not None for v in te) else None)))
    print('done %-16s ROH=%.3f lam2=%.4f Kc=%.2f  %.0fs'
          % (topo, roh, lam2, Kc, time.time() - t0), flush=True)

with open('kuramoto_topological_escape_phase3.json', 'w') as f:
    json.dump(records, f, indent=1)

max_drift = max(abs(r['drift']) for r in records)
print('MAX |window drift| = %.3f  (converged if <~0.05)' % max_drift)

# ---------------- figure ----------------
colors = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
mark = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}
fig, axs = plt.subplots(1, 3, figsize=(19, 6))

xmf = np.linspace(0.5, 6, 500)
axs[0].plot(xmf, np.sqrt(np.clip(1 - 1 / xmf, 0, None)), 'k--', lw=2, label=r'MF $\sqrt{1-1/x}$')
for tp in TOPOS:
    sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['x'])
    axs[0].errorbar([r['x'] for r in sub], [r['r_sat_mean'] for r in sub],
                    yerr=[r['r_sat_std'] for r in sub], marker=mark[tp], color=colors[tp],
                    capsize=3, label=f"{tp} (ROH={sub[0]['ROH']:.2f})")
axs[0].axvline(1, color='gray', ls=':', lw=1); axs[0].set_ylim(0, 1.05)
axs[0].set_xlabel(r'$x=K/K_c^{\rm emp}$'); axs[0].set_ylabel(r'$r_{\rm sat}$ (last 10%)')
axs[0].set_title('(A) Saturation vs reduced coupling'); axs[0].legend(fontsize=9)

for tp in TOPOS:
    sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['x'])
    axs[1].plot([r['x'] for r in sub], [r['drift'] for r in sub], marker=mark[tp],
                color=colors[tp], label=tp)
axs[1].axhline(0, color='k', ls='--', lw=1)
axs[1].axhspan(-0.05, 0.05, color='green', alpha=0.12, label='converged band')
axs[1].set_xlabel(r'$x=K/K_c^{\rm emp}$'); axs[1].set_ylabel(r'window drift $(r_{10\%}-r_{25\%})/r_{25\%}$')
axs[1].set_title(f'(B) Convergence diagnostic (max|drift|={max_drift:.3f})'); axs[1].legend(fontsize=9)

rohs, rats = [], []
for tp in TOPOS:
    sub = [r for r in records if r['topology'] == tp and r['x'] >= 2.0]
    ratio = np.mean([r['r_sat_mean'] / r['r_MF'] for r in sub])
    rohs.append(sub[0]['ROH']); rats.append(ratio)
    axs[2].scatter([sub[0]['ROH']], [ratio], marker=mark[tp], color=colors[tp], s=180, label=tp)
    axs[2].annotate(tp, (sub[0]['ROH'], ratio), textcoords='offset points', xytext=(9, 7), fontsize=9)
axs[2].axhline(1, color='k', ls='--', lw=1, label='MF (no suppression)')
axs[2].set_xlabel(r'ROH $=\langle k\rangle^2/\langle k^2\rangle$')
axs[2].set_ylabel(r'$\langle r_{\rm sat}/r_{\rm MF}\rangle$  ($x\geq2$)')
corr = float(np.corrcoef(rohs, rats)[0, 1]) if len(set(rohs)) > 1 else float('nan')
axs[2].set_title(f'(C) ROH vs saturation: corr={corr:+.2f} (n=3 topologies)'); axs[2].legend(fontsize=9)

fig.suptitle('Kuramoto Topological Escape Phase III+ — corrected K_c, converged windows, drift-audited',
             fontsize=14)
fig.tight_layout(); fig.savefig('kuramoto_topological_escape_phase3.png', dpi=170, bbox_inches='tight')
print('corr(ROH, ratio) = %.3f' % corr)
print('figure saved; DONE', len(records))
