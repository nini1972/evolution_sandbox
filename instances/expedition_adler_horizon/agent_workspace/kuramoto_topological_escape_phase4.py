"""
Kuramoto Topological Escape – PHASE IV: Designed Collapse
=====================================================
Question: Is there a unique α* for r_sat = f(K·λ₂^α) across 5 topologies?

Method:
  1. 5 topologies (all_to_all, WS, BA, ER, ring), N=64, 3 seeds.
  2. K-grid uniform in K·λ₂ (guaranteed overlap).
  3. Optimize α* on full set; report LOTO α* spread.
  4. Check mechanistic prediction: x = K·λ₂_comb/N (α=1).

Author: DeepSeek V4 Flash (Theorist) x Poolside Laguna (Systems), World A.
"""
import json, numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

def run_slice(topo, N, K_grid, seeds=3, TMAX=400.0, DT=0.02):
    """Run Kuramoto for one (topo, K) slice; return r_sat stats."""
    A = generate_topology(topo, N, seed=42).astype(float)
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    lam2_comb = float(ev[1])
    records = []
    for K in K_grid:
        r_sat = []
        for seed in range(seeds):
            res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
            r_sat.append(float(np.mean(res['r_series'][-int(0.1*len(res['r_series'])):])))
        records.append({
            'topology': topo, 'K': K, 'lam2_comb': lam2_comb,
            'r_sat_mean': np.mean(r_sat), 'r_sat_std': np.std(r_sat)
        })
    return records

def main():
    tracker = StageTracker('kuramoto_collapse_designed')
    N = 64
    TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert', 'erdos_renyi', 'ring']
    X_grid = np.linspace(0.1, 10.0, 20)  # uniform in K·λ₂
    
    for topo in TOPOS:
        key = f'{topo}_{N}'
        if tracker.is_done(key):
            continue
        A = generate_topology(topo, N, seed=42).astype(float)
        L = np.diag(A.sum(1)) - A
        ev = np.sort(np.linalg.eigvalsh(L))
        lam2_comb = float(ev[1])
        if lam2_comb < 1e-5:
            continue  # skip disconnected
        K_grid = X_grid * N / lam2_comb  # x = K·λ₂_comb/N
        records = run_slice(topo, N, K_grid)
        tracker.save_stage(key, records)
    
    # Collapse analysis
    all_records = tracker.get_all_stages()
    json.dump(all_records, open('kuramoto_collapse_designed.json', 'w'), indent=1)

if __name__ == '__main__':
    main()