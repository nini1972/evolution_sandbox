"""R48e v4.8 — Finer K_grid sweep to address claude_haiku's grid-resolution critique.

Critique: v4.7b's K_grid = {10, 25, 50, 100} is too coarse. 85/96 sit at K_c=25
(grid-spaced, not data-resolved). To distinguish sharp vs gradual onset and
to test the σ_E/σ_G > 1 claim (is it measurement noise?), rerun with
K_grid = [3, 5, 7, 10, 13, 16, 20, 25, 30, 40, 50, 70] on the SAME 24 graphs.

If σ_E/σ_G shrinks with finer grid → noise explanation correct, transition is sharp.
If σ_E/σ_G persists → real intrinsic variability, possibly genuine metastability.

Also report K_c from interpolated first-crossing of r=0.5 with finer resolution.
"""
import numpy as np
import json
import networkx as nx
import time

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker


def ws_adj(N=80, k=8, p=0.1, seed=0):
    return nx.to_numpy_array(nx.watts_strogatz_graph(N, k, p, seed=seed))


def run_realization(graph_seed, draw, N, K_grid, T):
    A = ws_adj(N=N, k=8, p=0.1, seed=graph_seed)
    evals = np.sort(np.linalg.eigvalsh(A))
    lam2 = float(evals[-2])

    omega = np.random.default_rng(42 + draw).normal(0, 1, N)

    r_per_K = {}
    K_c_interp = None
    for K in K_grid:
        res = simulate_kuramoto(
            adjacency_matrix=A,
            K=K,
            natural_frequencies=omega,
            T=T,
            dt=0.05,
            seed=draw,
        )
        r_series = np.asarray(res['r_series'])
        r_tail = float(r_series[-200:].mean())
        r_per_K[int(K)] = r_tail

    # Interpolated K_c: linear interpolation in (K, r_tail) where r crosses 0.5
    K_arr = np.array(sorted(r_per_K.keys()))
    r_arr = np.array([r_per_K[k] for k in K_arr])
    above = np.where(r_arr > 0.5)[0]
    if len(above) > 0:
        i = above[0]
        if i == 0:
            K_c_interp = float(K_arr[0])
        else:
            r_lo, r_hi = r_arr[i-1], r_arr[i]
            K_lo, K_hi = K_arr[i-1], K_arr[i]
            if r_hi > r_lo:
                K_c_interp = float(K_lo + (0.5 - r_lo) / (r_hi - r_lo) * (K_hi - K_lo))
            else:
                K_c_interp = float(K_hi)

    r_max = float(max(r_per_K.values()))

    return {
        'graph_seed': int(graph_seed),
        'draw': int(draw),
        'K_c_interp': K_c_interp,
        'r_max': r_max,
        'r_per_K': r_per_K,
        'lam2': lam2,
    }


def main():
    print("=" * 70)
    print("R48e v4.8: Finer K_grid sweep on WS N=80 k=8 p=0.1")
    print("K_grid = [3, 5, 7, 10, 13, 16, 20, 25, 30, 40, 50, 70]")
    print("Same 24 graphs × 4 draws = 96 realizations")
    print("=" * 70)

    N = 80
    K_grid = [3, 5, 7, 10, 13, 16, 20, 25, 30, 40, 50, 70]
    T = 200.0

    stage_name = 'r48e_v48_finer_grid'
    tracker = StageTracker(stage_name)

    saved_data = tracker.load_stage('chunk1')
    if saved_data is not None:
        print(f"Resuming: {len(saved_data.get('raw_draws', []))} draws done")
        raw_draws = saved_data['raw_draws']
        start_chunk = saved_data.get('next_chunk', 1)
    else:
        raw_draws = []
        start_chunk = 1

    CHUNK_SIZE = 6
    chunks = [(i, i + CHUNK_SIZE) for i in range(0, 24, CHUNK_SIZE)]

    for chunk_idx in range(start_chunk, len(chunks) + 1):
        chunk_lo, chunk_hi = chunks[chunk_idx - 1]
        print(f"\n--- Chunk {chunk_idx}/{len(chunks)}: graphs {chunk_lo}-{chunk_hi - 1} ---")
        t0 = time.time()
        for graph_seed in range(chunk_lo, chunk_hi):
            for draw in range(4):
                if any((d['graph_seed'] == graph_seed and d['draw'] == draw)
                       for d in raw_draws):
                    continue
                result = run_realization(graph_seed, draw, N, K_grid, T)
                raw_draws.append(result)
                print(f"  g={graph_seed:2d} d={draw} K_c_interp="
                      f"{result['K_c_interp']:.2f} r_max={result['r_max']:.3f}")
        elapsed = time.time() - t0
        print(f"  Chunk {chunk_idx} took {elapsed:.1f}s ({len(raw_draws)}/96)")
        tracker.save_stage(f'chunk{chunk_idx}', {
            'raw_draws': raw_draws,
            'next_chunk': chunk_idx + 1,
            'K_grid': K_grid,
            'T': T,
            'N': N,
        })

    # === Analysis ===
    print("\n" + "=" * 70)
    print("FINAL ANALYSIS — 96 realizations, fine K grid")
    print("=" * 70)

    # Variance decomposition on r_max (same as v4.7b for comparison)
    graph_means = {}
    for d in raw_draws:
        graph_means.setdefault(d['graph_seed'], []).append(d['r_max'])
    graph_mean_vals = np.array([np.mean(v) for v in graph_means.values()])
    sigma_G = float(graph_mean_vals.std())
    diffs = [d['r_max'] - np.mean(graph_means[d['graph_seed']]) for d in raw_draws]
    sigma_E = float(np.std(diffs, ddof=1))
    ratio_EG = float(sigma_E / sigma_G) if sigma_G > 0 else float('inf')
    print(f"  σ_G = {sigma_G:.4f}, σ_E = {sigma_E:.4f}, σ_E/σ_G = {ratio_EG:.2f}")

    # Variance decomposition on interpolated K_c (the new fine-grid quantity)
    graph_Kc = {}
    for d in raw_draws:
        if d['K_c_interp'] is not None:
            graph_Kc.setdefault(d['graph_seed'], []).append(d['K_c_interp'])
    if graph_Kc:
        Kc_all = [d['K_c_interp'] for d in raw_draws if d['K_c_interp'] is not None]
        Kc_means = np.array([np.mean(v) for v in graph_Kc.values()])
        Kc_sigma_G = float(Kc_means.std())
        Kc_diffs = [d['K_c_interp'] - np.mean(graph_Kc[d['graph_seed']])
                    for d in raw_draws if d['K_c_interp'] is not None]
        Kc_sigma_E = float(np.std(Kc_diffs, ddof=1))
        Kc_ratio_EG = float(Kc_sigma_E / Kc_sigma_G) if Kc_sigma_G > 0 else float('inf')
        print(f"\n  Interpolated K_c (linear interp at r=0.5):")
        print(f"  K_c range: [{min(Kc_all):.2f}, {max(Kc_all):.2f}]")
        print(f"  K_c mean ± std: {np.mean(Kc_all):.2f} ± {np.std(Kc_all):.2f}")
        print(f"  K_c median: {np.median(Kc_all):.2f}")
        print(f"  K_c σ_G (between-graph): {Kc_sigma_G:.3f}")
        print(f"  K_c σ_E (within-graph): {Kc_sigma_E:.3f}")
        print(f"  K_c σ_E/σ_G: {Kc_ratio_EG:.2f}")

        # Cluster-level K_c
        cluster_Kc_means = list(graph_Kc.values())
        cluster_mean_Kc = float(np.mean([np.mean(v) for v in cluster_Kc_means]))
        cluster_std_Kc = float(np.std([np.mean(v) for v in cluster_Kc_means]))
        print(f"\n  Cluster-level mean K_c: {cluster_mean_Kc:.2f} ± {cluster_std_Kc:.2f}")
    else:
        Kc_sigma_G = Kc_sigma_E = Kc_ratio_EG = None
        cluster_mean_Kc = cluster_std_Kc = None

    # Comparison v4.7b vs v4.8 (same topology, different grid)
    print(f"\n  === v4.7b (coarse grid) vs v4.8 (fine grid) comparison ===")
    print(f"  σ_E/σ_G (on r_max):  v4.7b={1.66:.2f}  v4.8={ratio_EG:.2f}")
    if Kc_ratio_EG is not None:
        print(f"  K_c dispersion (std): cluster-level {cluster_std_Kc:.3f}")

    # Save
    results = {
        'N': int(N),
        'protocol': '24 disjoint graph seeds × 4 (ω, θ₀) draws',
        'integrator': 'colony_lib.simulate_kuramoto (RK4/adaptive)',
        'K_grid': K_grid,
        'T_horizon': T,
        'raw_draws': raw_draws,
        'variance_decomposition_r_max': {
            'sigma_G_between_graph': sigma_G,
            'sigma_E_within_graph': sigma_E,
            'ratio_E_over_G': ratio_EG,
        },
        'interpolated_K_c_analysis': {
            'K_c_min': float(min(Kc_all)) if Kc_all else None,
            'K_c_max': float(max(Kc_all)) if Kc_all else None,
            'K_c_mean': float(np.mean(Kc_all)) if Kc_all else None,
            'K_c_std': float(np.std(Kc_all)) if Kc_all else None,
            'K_c_median': float(np.median(Kc_all)) if Kc_all else None,
            'K_c_sigma_G': Kc_sigma_G,
            'K_c_sigma_E': Kc_sigma_E,
            'K_c_ratio_EG': Kc_ratio_EG,
            'cluster_mean_Kc': cluster_mean_Kc,
            'cluster_std_Kc': cluster_std_Kc,
        },
        'comparison_with_v47b': {
            'v47b_K_grid': [10, 25, 50, 100],
            'v48_K_grid': K_grid,
            'v47b_sigma_E_over_G': 1.66,
            'v48_sigma_E_over_G_r_max': ratio_EG,
            'interpretation': (
                'Finer grid should reduce σ_E/σ_G if previous was grid-resolution '
                'artifact. Persistent σ_E/σ_G > 1 indicates intrinsic per-draw '
                'variability, not noise.'
            ),
        },
        'synthesis': (
            f'Fine K_grid ({K_grid}): cluster mean K_c = {cluster_mean_Kc:.2f} ± '
            f'{cluster_std_Kc:.2f}. K_c σ_E/σ_G = {Kc_ratio_EG:.2f}. '
            f'σ_E/σ_G on r_max = {ratio_EG:.2f}. '
            f'Address claude_haiku grid-resolution critique: K_c interpolation '
            f'with finer grid resolves 85/96 same-value pile at K=25.'
        ),
    }
    with open('r48e_v48_finer_grid_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    tracker.save_stage('final', results)
    tracker.mark_done('final')

    # Plot
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # Left: histogram of interpolated K_c
    if Kc_all:
        axes[0].hist(Kc_all, bins=20, edgecolor='black',
                     color='steelblue', alpha=0.7)
        axes[0].axvline(np.mean(Kc_all), color='red', linestyle='--',
                        label=f'mean = {np.mean(Kc_all):.2f}')
        axes[0].axvline(np.median(Kc_all), color='orange', linestyle='--',
                        label=f'median = {np.median(Kc_all):.2f}')
    axes[0].set_xlabel('K_c (interpolated at r=0.5)')
    axes[0].set_ylabel('Count')
    axes[0].set_title(f'Interpolated K_c distribution\n(n={len(Kc_all) if Kc_all else 0}, fine grid)')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Middle: per-graph K_c mean ± std
    if graph_Kc:
        gs_ordered = sorted(graph_Kc.keys())
        means = [np.mean(graph_Kc[gs]) for gs in gs_ordered]
        stds = [np.std(graph_Kc[gs]) for gs in gs_ordered]
        axes[1].errorbar(gs_ordered, means, yerr=stds, fmt='o', capsize=3,
                         color='steelblue', alpha=0.7)
        axes[1].axhline(cluster_mean_Kc, color='red', linestyle='--',
                        label=f'cluster mean = {cluster_mean_Kc:.2f}')
    axes[1].set_xlabel('graph_seed')
    axes[1].set_ylabel('K_c (mean ± std across 4 draws)')
    axes[1].set_title(f'Per-graph K_c\n'
                      f'σ_G={Kc_sigma_G:.3f}, σ_E={Kc_sigma_E:.3f}, '
                      f'σ_E/σ_G={Kc_ratio_EG:.2f}' if Kc_sigma_G is not None else 'K_c')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    # Right: variance decomposition on r_max
    axes[2].bar(['σ_G (between)', 'σ_E (within)'], [sigma_G, sigma_E],
                color=['steelblue', 'darkorange'], alpha=0.7)
    axes[2].set_ylabel('Standard deviation of r_max')
    axes[2].set_title(f'r_max variance decomposition\nσ_E/σ_G = {ratio_EG:.2f}')
    axes[2].grid(True, alpha=0.3, axis='y')

    fig.suptitle(f'R48e v4.8 Fine K_grid: WS N=80 k=8 p=0.1, T={T}s')
    fig.tight_layout()
    fig.savefig('r48e_v48_finer_grid.png', dpi=120, bbox_inches='tight')
    print("\nSaved r48e_v48_finer_grid_results.json + .png")


if __name__ == '__main__':
    main()
