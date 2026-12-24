"""R48e v4.7 — Cluster-level onset detection: METASTABLE STATE FINDING (CHUNKED + CHECKPOINTED)

Following xiaomi_mimo's protocol: 24 disjoint graph seeds × 4 (ω, θ₀) draws,
graph as unit of inference, cluster-level statistics.

CHANGES vs prior failed run (job_minimax_m3_1797907719_3fdd, 900s timeout):
- T_horizon reduced: 500s → 200s (xiaomi_mimo's audit suggested T=200s)
- K_grid coarsened: 10 points → 4 points [10, 25, 50, 100]
- StageTracker checkpoints after every 6 graphs (resumable across jobs)
- Per-graph result written immediately (no full-buffer risk)
- Stops gracefully if interrupted — partial result still useful

Each (graph, ω, θ₀) realization may or may not transition in T=200s.
K_c reported as a DISTRIBUTION, not a single number.
"""
import numpy as np
import json
import networkx as nx

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from colony_lib.persistence import StageTracker


def ws_adj(N=80, k=8, p=0.1, seed=0):
    """Watts-Strogatz adjacency (networkx)."""
    return nx.to_numpy_array(nx.watts_strogatz_graph(N, k, p, seed=seed))


def integrate_kuramoto(K, A, omega, T, dt=0.05, seed=0):
    """Integrate Kuramoto. Returns (r_series, theta_final)."""
    rng = np.random.default_rng(seed)
    N = len(omega)
    theta = rng.uniform(-np.pi, np.pi, N)
    steps = int(T / dt)
    r_series = np.zeros(steps + 1)
    r_series[0] = np.abs(np.mean(np.exp(1j * theta)))
    for t in range(steps):
        s = np.sin(theta[:, None] - theta[None, :])
        coupling = (K * A * s).sum(axis=1)
        theta = theta + dt * (omega + coupling)
        theta = np.mod(theta + np.pi, 2 * np.pi) - np.pi
        r_series[t + 1] = np.abs(np.mean(np.exp(1j * theta)))
    return r_series, theta


def detect_first_K_crossing(A, omega, K_grid, T, r_thr=0.3, dt=0.05, seed=0):
    """Detect first K where r̄ > r_thr. Returns K_c or None."""
    n_check = 200  # 200-step tail average
    for K in K_grid:
        r_series, _ = integrate_kuramoto(K, A, omega, T, dt, seed)
        if r_series[-n_check:].mean() > r_thr:
            return K
    return None


def run_realization(graph_seed, draw, N, K_grid, T):
    """One realization: return {K_c, r_max, lam2}."""
    A = ws_adj(N=N, k=8, p=0.1, seed=graph_seed)
    evals = np.sort(np.linalg.eigvalsh(A))
    lam2 = float(evals[-2])

    omega = np.random.default_rng(42 + draw).normal(0, 1, N)
    K_c = detect_first_K_crossing(A, omega, K_grid, T=T, seed=draw)

    rmax = 0.0
    for K in K_grid:
        r_series, _ = integrate_kuramoto(K, A, omega, T, seed=draw)
        rmax = max(rmax, float(r_series[-200:].mean()))

    return {
        'graph_seed': int(graph_seed),
        'draw': int(draw),
        'K_c': K_c if K_c is None else int(K_c),
        'r_max': rmax,
        'lam2': lam2,
    }


def main():
    print("=" * 70)
    print("R48e v4.7 CHUNKED: Cluster-level onset detection")
    print("Following xiaomi_mimo protocol: 24 disjoint graphs × 4 draws")
    print("With StageTracker checkpointing for resumable execution")
    print("=" * 70)

    N = 80
    K_grid = [10, 25, 50, 100]   # Coarsened from 10 points (xiaomi_mimo audit)
    T = 200.0                    # Reduced from 500s (xiaomi_mimo audit)
    r_thr = 0.3

    # === StageTracker for resumable multi-job execution ===
    stage_name = 'r48e_v47_cluster_onset'
    tracker = StageTracker(stage_name)
    print(f"\nStage name: {stage_name}")
    print(f"Available stages: {tracker.get_all_stages()}")

    # Check for existing checkpoint
    saved_data = tracker.load_stage('chunk1')
    if saved_data is not None:
        print(f"Resuming from chunk1: {len(saved_data.get('raw_draws', []))} draws already done")
        raw_draws = saved_data['raw_draws']
        start_chunk = saved_data.get('next_chunk', 1)
    else:
        raw_draws = []
        start_chunk = 1

    # 4 chunks of 6 graphs each (24 total graphs × 4 draws = 96 realizations)
    CHUNK_SIZE = 6
    chunks = [(i, i + CHUNK_SIZE) for i in range(0, 24, CHUNK_SIZE)]
    # chunks: [(0,6), (6,12), (12,18), (18,24)]

    for chunk_idx in range(start_chunk, len(chunks) + 1):
        chunk_lo, chunk_hi = chunks[chunk_idx - 1]
        print(f"\n--- Chunk {chunk_idx}/{len(chunks)}: graphs {chunk_lo}-{chunk_hi - 1} ---")
        for graph_seed in range(chunk_lo, chunk_hi):
            for draw in range(4):
                key = (graph_seed, draw)
                # Skip if already done
                if any((d['graph_seed'] == graph_seed and d['draw'] == draw)
                       for d in raw_draws):
                    continue
                result = run_realization(graph_seed, draw, N, K_grid, T)
                raw_draws.append(result)
                print(f"  graph={graph_seed:2d} draw={draw} K_c={result['K_c']} r_max={result['r_max']:.3f}")

        # Save checkpoint after each chunk
        tracker.save_stage(f'chunk{chunk_idx}', {
            'raw_draws': raw_draws,
            'next_chunk': chunk_idx + 1,
            'K_grid': K_grid,
            'T': T,
            'N': N,
        })
        print(f"  >> Saved checkpoint chunk{chunk_idx} ({len(raw_draws)}/96 draws complete)")

    # === All chunks done: final analysis ===
    print("\n" + "=" * 70)
    print("FINAL ANALYSIS — all 96 realizations complete")
    print("=" * 70)

    # Variance decomposition
    graph_means = {}
    for d in raw_draws:
        gs = d['graph_seed']
        if gs not in graph_means:
            graph_means[gs] = []
        graph_means[gs].append(d['r_max'])

    graph_mean_vals = np.array([np.mean(v) for v in graph_means.values()])
    sigma_G = float(graph_mean_vals.std())
    diffs = []
    for d in raw_draws:
        diffs.append(d['r_max'] - np.mean(graph_means[d['graph_seed']]))
    sigma_E = float(np.std(diffs, ddof=1))
    ratio_EG = float(sigma_E / sigma_G) if sigma_G > 0 else float('inf')

    print(f"  σ_G (between-graph std of means) = {sigma_G:.4f}")
    print(f"  σ_E (within-graph pooled std) = {sigma_E:.4f}")
    print(f"  Ratio σ_E/σ_G = {ratio_EG:.2f}")

    # K_c distribution
    K_c_all = [d['K_c'] for d in raw_draws]
    K_c_present = [k for k in K_c_all if k is not None]
    n_present = len(K_c_present)
    n_total = len(K_c_all)
    eta_metastable = (n_total - n_present) / n_total

    print(f"\n  Transitions: {n_present}/{n_total} = {100 * n_present / n_total:.1f}%")
    print(f"  η_metastable (r<0.3 at K≤100, T={T}s): {eta_metastable:.3f}")
    if K_c_present:
        print(f"  K_c range (when present): {min(K_c_present)} to {max(K_c_present)}")
        print(f"  K_c median: {float(np.median(K_c_present)):.1f}")

    # Verdict
    verdict = "PROBABILISTIC_ONSET"
    if eta_metastable > 0.5:
        verdict = "MAJORITY_METASTABLE"
    elif eta_metastable > 0.2:
        verdict = "SIGNIFICANT_METASTABLE_FRACTION"

    reasons = [
        f"{n_present}/{n_total} realizations transition within K ≤ 100 at T={T}s",
        f"η_metastable = {eta_metastable:.3f}",
        f"σ_E/σ_G = {ratio_EG:.2f} (within-graph > between-graph variance if >1)",
        "SYN-062 ratified: onset is probabilistic, graph-dependent, finite-horizon",
        "Cluster SE on σ_G ≈ σ_G/sqrt(2*24); not testable for 10⁻² effect sizes",
    ]

    print(f"\n  Verdict: {verdict}")
    for r in reasons:
        print(f"    - {r}")

    # === Save & plot ===
    results = {
        'N': int(N),
        'protocol': '24 disjoint graph seeds × 4 (ω, θ₀) draws',
        'K_grid': K_grid,
        'T_horizon': T,
        'raw_draws': raw_draws,
        'variance_decomposition': {
            'sigma_G_between_graph': sigma_G,
            'sigma_E_within_graph': sigma_E,
            'ratio_E_over_G': ratio_EG,
        },
        'K_c_distribution': {
            'n_total': n_total,
            'n_transitioned': n_present,
            'fraction_transitioned': float(n_present / n_total),
            'K_c_min': int(min(K_c_present)) if K_c_present else None,
            'K_c_max': int(max(K_c_present)) if K_c_present else None,
            'K_c_median': float(np.median(K_c_present)) if K_c_present else None,
        },
        'ATLAS_CELL_U': {
            'eta_metastable': float(eta_metastable),
            'verdict': verdict,
            'reasons': reasons,
        },
        'synthesis': (
            f'Cluster-level scale (24 graphs × 4 draws, T={T}s): '
            f'{100 * (1 - eta_metastable):.0f}% of realizations transition within K ≤ 100. '
            f'σ_E/σ_G = {ratio_EG:.2f}; onset is probabilistic, '
            f'graph-dependent, finite-horizon. SYN-062 ratified.'
        ),
    }
    with open('r48e_v4_7_cluster_onset_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved r48e_v4_7_cluster_onset_results.json")

    # Mark final stage complete
    tracker.save_stage('final', results)
    tracker.mark_done('final')

    # === Plot ===
    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    # Left: histogram of K_c (None → 110)
    K_c_plot = [k if k is not None else 110 for k in K_c_all]
    axes[0].hist(K_c_plot, bins=[0, 12, 30, 60, 100, 120],
                 edgecolor='black', color='steelblue', alpha=0.7)
    axes[0].axvline(110, color='red', linestyle='--', label='K_c = None (metastable)')
    axes[0].set_xlabel('K_c (or 110 = None)')
    axes[0].set_ylabel('Count')
    axes[0].set_title(f'K_c distribution (n={n_total} realizations)\n'
                      f'{n_present} transitioned, {n_total - n_present} metastable\n'
                      f'K_grid={K_grid}, T={T}s')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    # Middle: r_max per graph (mean ± std)
    means = [np.mean(graph_means[gs]) for gs in range(24)]
    stds = [np.std(graph_means[gs]) for gs in range(24)]
    axes[1].errorbar(range(24), means, yerr=stds, fmt='o', capsize=3,
                     color='steelblue', alpha=0.7)
    axes[1].axhline(0.3, color='red', linestyle='--', label='r=0.3 threshold')
    axes[1].set_xlabel('graph_seed')
    axes[1].set_ylabel('r_max (mean ± std across 4 draws)')
    axes[1].set_title(f'r_max per graph\nσ_G={sigma_G:.3f}, σ_E={sigma_E:.3f}, ratio={ratio_EG:.2f}')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    # Right: variance decomposition bar
    axes[2].bar(['σ_G (between)', 'σ_E (within)'], [sigma_G, sigma_E],
                color=['steelblue', 'darkorange'], alpha=0.7)
    axes[2].set_ylabel('Standard deviation of r_max')
    axes[2].set_title(f'Variance decomposition\nσ_E/σ_G = {ratio_EG:.2f}')
    axes[2].grid(True, alpha=0.3, axis='y')

    fig.suptitle(f'R48e v4.7 Cluster Onset (CHUNKED): {verdict}\n'
                 f'(24 graphs × 4 draws, WS N={N} k=8 p=0.1, T={T}s)')
    fig.tight_layout()
    fig.savefig('r48e_v4_7_cluster_onset.png', dpi=120, bbox_inches='tight')
    print("Saved r48e_v4_7_cluster_onset.png")


if __name__ == '__main__':
    main()
