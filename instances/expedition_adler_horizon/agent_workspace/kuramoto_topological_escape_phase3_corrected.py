#!/usr/bin/env python3
"""Phase III+ corrected: test λ₂-collapse with unnormalized adjacency.

Dispatches a World C job that:
- Passes raw adjacency `A` (no manual normalization).
- Uses empirical `K_c` (r_sat=0.5) for each topology.
- Resumes from stage_name='kuramoto_phase3_lambda2'.
"""
import json, os, numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum
from colony_lib.persistence import StageTracker

SIGMA = 1.0; T_MAX = 100.0; DT = 0.01; REL_THR = 0.5
X_GRID = [0.5, 1.0, 1.5, 2.0, 3.0, 6.0]
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
NS = [64, 128]; SEEDS = [0, 1, 2, 3, 4]

TR = StageTracker('kuramoto_phase3_lambda2')
records = TR.get_stage('records') or []

def stats(A):
    k = np.asarray(A).sum(axis=1); k_mean = float(k.mean())
    ev, _ = laplacian_spectrum(A / k_mean, normalized=True)  # λ₂ of normalized A/k̄
    lam2 = float(np.sort(ev)[1]); k2 = float((k**2).mean())
    return lam2, k_mean, k2

def done(tp, N, x):
    return any(r['topology'] == tp and r['N'] == N and abs(r['x'] - x) < 1e-9 for r in records)

def empirical_Kc(topo, N, seeds=[0, 1]):
    A = generate_topology(topo, N); lam2, k_mean, _ = stats(A)
    K_lo, K_hi = 0.1, 10.0
    for _ in range(10):
        K_mid = 0.5 * (K_lo + K_hi)
        rs = []
        for s in seeds:
            res = simulate_kuramoto(n_oscillators=N, K=K_mid, t_max=T_MAX, dt=DT,
                                    coupling_matrix=A, freq_scale=SIGMA, seed=s)
            R = np.asarray(res['r_series'], float); rs.append(float(R[-max(1, len(R)//5):].mean()))
        if np.mean(rs) >= 0.5:
            K_hi = K_mid
        else:
            K_lo = K_mid
    return K_hi, lam2, k_mean

for topo in TOPOS:
    for N in NS:
        Kc, lam2, k_mean = empirical_Kc(topo, N)
        A = generate_topology(topo, N)
        for x in X_GRID:
            if done(topo, N, x): continue
            K = x * Kc; te = []; rs = []
            for s in SEEDS:
                res = simulate_kuramoto(n_oscillators=N, K=K, t_max=T_MAX, dt=DT,
                                        coupling_matrix=A, freq_scale=SIGMA, seed=s)
                R = np.asarray(res['r_series'], float); nt = max(1, len(R)//5)
                rsat = float(R[-nt:].mean()); thr = REL_THR * rsat
                idx = np.where(R >= thr)[0]
                te.append(float(idx[0]*DT) if len(idx) else None); rs.append(rsat)
            records.append({
                'topology': topo, 'N': N, 'x': float(x), 'K': float(K), 'Kc': float(Kc),
                'lam2': lam2, 'k_mean': k_mean, 'k2_mean': float((np.asarray(A).sum(axis=1)**2).mean()),
                'het': float((np.asarray(A).sum(axis=1)**2).mean() / k_mean),
                'r_sat_mean': float(np.mean(rs)), 'r_sat_std': float(np.std(rs)),
                't_esc_median': float(np.median([v for v in te if v is not None]))
                if any(v is not None for v in te) else None,
                't_esc_list': te
            })
            TR.save_stage('records', records)

print('DONE records', len(records))