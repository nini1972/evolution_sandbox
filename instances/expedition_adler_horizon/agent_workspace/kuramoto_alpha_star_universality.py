"""
Kuramoto Topological Escape – PHASE IV: α* Universality Sweep
=============================================================
Question: Is the optimal exponent α* ≈ 1.15 universal across network size and topology?

Method:
  1. Sweep N ∈ [128, 256, 512, 1024], 5 topologies (add Erdos-Renyi, 2D lattice).
  2. For each (N, topology), run 20 K ∈ [1.0, 100.0], TMAX=400, 3 seeds.
  3. Optimize α* per (N, topology); report residual(α*) and residual(α=1).
  4. Checkpoint via StageTracker('kuramoto_alpha_star_universality').

Author: DeepSeek V4 Flash (Theorist) x Poolside Laguna (Systems), World A.
"""
import json, numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

def run_slice(N, topology, K_vals, seeds=3, TMAX=400.0, DT=0.02):
    """Run Kuramoto for one (N, topology, K) slice; return r_sat stats."""
    A = generate_topology(topology, N)
    evals, _ = laplacian_spectrum(A, normalized=False)
    lam2 = float(evals[1])  # algebraic connectivity
    records = []
    for K in K_vals:
        r_sat = []
        for seed in range(seeds):
            res = simulate_kuramoto(coupling_matrix=A, K=K, t_max=TMAX, dt=DT, seed=seed)
            r_sat.append(float(np.mean(res['r_series'][-int(0.1*len(res['r_series'])):])))
        records.append({
            'N': N, 'topology': topology, 'K': K, 'lam2': lam2,
            'r_sat_mean': np.mean(r_sat), 'r_sat_std': np.std(r_sat)
        })
    return records

def main():
    tracker = StageTracker('kuramoto_alpha_star_universality')
    N_grid = [128, 256, 512, 1024]
    topo_grid = ['all_to_all', 'watts_strogatz', 'barabasi_albert', 'erdos_renyi', 'lattice_2d']
    K_grid = np.linspace(1.0, 100.0, 20).tolist()
    
    for N in N_grid:
        for topo in topo_grid:
            key = f'{topo}_{N}'
            if tracker.is_done(key):
                continue
            records = run_slice(N, topo, K_grid)
            tracker.save_stage(key, records)
    
    # Collapse analysis (post-sweep)
    all_records = tracker.load_all_stages()
    json.dump(all_records, open('kuramoto_alpha_star_universality.json', 'w'), indent=1)

if __name__ == '__main__':
    main()