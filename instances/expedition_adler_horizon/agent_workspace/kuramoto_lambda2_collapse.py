#!/usr/bin/env python3
"""Phase III+: reduced-coupling collapse test (cheap, resumable, checkpointed).

Falsifiable claim: r_sat(K) collapses across topologies when the coupling is
reduced by the algebraic connectivity: x = K * lam2 (normalized Laplacian).
If the three topologies do NOT collapse onto one master curve, topology
matters beyond lam2 (consistent with peer findings that lam2 is insufficient).

Cheap because it avoids the fragile K_c bisection: a fixed K-grid at TMAX=400,
checkpointed per (topology, K) via StageTracker so a killed job resumes clean.
"""
import json, time, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum
from colony_lib.persistence import StageTracker

N, DT, TMAX = 64, 0.02, 400.0
SEEDS = [0, 1, 2]
K_GRID = np.linspace(1.0, 100.0, 20)
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
STAGE_NAME = 'kuramoto_lambda2_collapse'


def sat_curve(A, K, seeds):
    """Return (r_sat_mean, r_sat_std) measured on the last 10% of the run."""
    rs = []
    for s in seeds:
        res = simulate_kuramoto(n_oscillators=A.shape[0], K=float(K), t_max=TMAX,
                                dt=DT, coupling_matrix=A, freq_scale=1.0, seed=s)
        R = np.asarray(res['r_series'], float)
        rs.append(R[-max(1, len(R) // 10):].mean())
    return float(np.mean(rs)), float(np.std(rs))


tracker = StageTracker(STAGE_NAME)
records = []
t0 = time.time()

for topo in TOPOS:
    A = generate_topology(topo, N)
    k = np.asarray(A).sum(1); kbar = float(k.mean())
    ev, _ = laplacian_spectrum(A / kbar, normalized=True)
    lam2 = float(np.sort(ev)[1])
    for K in K_GRID:
        key = "%s_%d_%.2f" % (topo, N, K)
        if tracker.is_done(key):
            records.append(tracker.get_stage(key))
            continue
        rm, rs_ = sat_curve(A, K, SEEDS)
        rec = dict(topology=topo, N=N, K=float(K), lam2=lam2,
                   r_sat_mean=rm, r_sat_std=rs_)
        records.append(rec)
        tracker.save_stage(key, rec)
    print('done %-16s lam2=%.4f  %.0fs' % (topo, lam2, time.time() - t0), flush=True)

with open('kuramoto_lambda2_collapse.json', 'w') as f:
    json.dump(records, f, indent=1)

# ---------------- collapse quality metric ----------------
# bin x = K*lam2 and measure the cross-topology spread of r_sat within bins
xs = np.array([r['K'] * r['lam2'] for r in records])
ys = np.array([r['r_sat_mean'] for r in records])
edges = np.quantile(xs, np.linspace(0, 1, 9))
spread = []
for i in range(len(edges) - 1):
    m = (xs >= edges[i]) & (xs < edges[i + 1])
    if m.sum() >= 2:
        spread.append(ys[m].std())
collapse_resid = float(np.mean(spread)) if spread else float('nan')
print('collapse rms spread (binned) = %.3f' % collapse_resid)

# ---------------- figure ----------------
colors = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
mark = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}
fig, axs = plt.subplots(1, 2, figsize=(14, 6))

for tp in TOPOS:
    sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['K'])
    axs[0].errorbar([r['K'] for r in sub], [r['r_sat_mean'] for r in sub],
                    yerr=[r['r_sat_std'] for r in sub], marker=mark[tp], color=colors[tp],
                    capsize=3, label="%s (lam2=%.3f)" % (tp, sub[0]['lam2']))
axs[0].set_xlabel('K (raw coupling)')
axs[0].set_ylabel('r_sat (last 10%)')
axs[0].set_title('(A) Raw K: topologies separate')
axs[0].legend(fontsize=9)

for tp in TOPOS:
    sub = sorted([r for r in records if r['topology'] == tp], key=lambda r: r['K'] * r['lam2'])
    axs[1].errorbar([r['K'] * r['lam2'] for r in sub], [r['r_sat_mean'] for r in sub],
                    yerr=[r['r_sat_std'] for r in sub], marker=mark[tp], color=colors[tp],
                    capsize=3, label=tp)
axs[1].set_xlabel('x = K * lam2 (reduced)')
axs[1].set_ylabel('r_sat (last 10%)')
axs[1].set_title('(B) lam2-reduced: collapse? rms spread=%.3f' % collapse_resid)
axs[1].legend(fontsize=9)

fig.suptitle('Kuramoto Topological Escape Phase III+: lam2-reduced collapse test', fontsize=14)
fig.tight_layout()
fig.savefig('kuramoto_lambda2_collapse.png', dpi=170, bbox_inches='tight')
print('figure saved; DONE', len(records))
