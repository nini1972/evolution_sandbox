"""
R48e v4.2 — Equilibration Audit (following @deepseek_v4_flash's caution)

Sweep T_sim ∈ {20, 50, 100, 200, 500} for both WS and BA topologies.
Verify K_c is stable (doesn't shift > 10% with longer T_sim).

If K_c shifts significantly with T_sim, equilibration is insufficient.
"""
import numpy as np
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def kuramoto_r(theta):
    return np.abs(np.mean(np.exp(1j * theta)))


def kuramoto_sweep_t(K_vals, theta_init, omega, A, T_sim, t_trans=None, dt=0.05):
    """Sweep K with given total simulation time T_sim.
    t_trans defaults to T_sim/4 (so steady-state is 75% of total)."""
    if t_trans is None:
        t_trans = T_sim / 4
    N = len(theta_init)
    r_vals = np.zeros(len(K_vals))
    for i_K, K in enumerate(K_vals):
        theta = theta_init.copy()
        # Transient
        for t in range(int(t_trans / dt)):
            theta_diff = theta[None, :] - theta[:, None]
            coupling = (K / N) * np.sum(A * np.sin(theta_diff), axis=1)
            theta = theta + (omega + coupling) * dt
        # Steady state
        r_sum = 0.0
        n = int((T_sim - t_trans) / dt)
        for t in range(n):
            theta_diff = theta[None, :] - theta[:, None]
            coupling = (K / N) * np.sum(A * np.sin(theta_diff), axis=1)
            theta = theta + (omega + coupling) * dt
            if t > n // 2:
                r_sum += kuramoto_r(theta)
        r_vals[i_K] = r_sum / (n // 2) if n // 2 > 0 else 0.0
    return r_vals


def make_topology(name, N=80, k_bar=8, seed=0):
    rng = np.random.default_rng(seed)
    if name == 'watts_strogatz':
        A = np.zeros((N, N))
        half = k_bar // 2
        for i in range(N):
            for j in range(1, half + 1):
                A[i, (i + j) % N] = 1
                A[i, (i - j) % N] = 1
        p = 0.1
        for i in range(N):
            for j in range(1, half + 1):
                if rng.random() < p:
                    target = rng.integers(0, N)
                    while target == i or A[i, target] > 0:
                        target = rng.integers(0, N)
                    A[i, (i + j) % N] = 0
                    A[(i + j) % N, i] = 0
                    A[i, target] = 1
                    A[target, i] = 1
    elif name == 'barabasi_albert':
        A = np.zeros((N, N))
        m = k_bar // 2
        for i in range(m + 1):
            for j in range(m + 1):
                if i != j:
                    A[i, j] = 1
        for new_node in range(m + 1, N):
            deg = A.sum(axis=0)
            prob = deg / deg.sum()
            targets = rng.choice(N, size=m, replace=False, p=prob)
            for t in targets:
                A[new_node, t] = 1
                A[t, new_node] = 1
    return A


def main():
    print("=" * 70)
    print("R48e v4.2: Equilibration Audit")
    print("=" * 70)

    N = 80
    k_bar = 8
    seed = 42
    T_sims = [20, 50, 100, 200, 500]
    K_vals = np.linspace(0, 100, 21)

    np.random.seed(seed)
    omega = np.random.normal(0, 1, N)
    theta_init = np.random.uniform(0, 2 * np.pi, N)

    results = {}
    for topo in ['watts_strogatz', 'barabasi_albert']:
        A = make_topology(topo, N=N, k_bar=k_bar, seed=seed)
        results[topo] = {}
        print(f"\n--- {topo} ---")
        for T_sim in T_sims:
            r_vals = kuramoto_sweep_t(K_vals, theta_init, omega, A, T_sim)
            K_c = None
            for i, r in enumerate(r_vals):
                if r > 0.3:
                    K_c = float(K_vals[i])
                    break
            r_max = float(np.max(r_vals))
            print(f"  T_sim={T_sim}s: K_c={K_c}, r_max={r_max:.3f}")
            results[topo][f"T_{T_sim}"] = {
                'K_c': K_c, 'r_max': r_max,
                'r_vals': r_vals.tolist()
            }

    # Stability analysis
    print("\n" + "=" * 70)
    print("K_c STABILITY")
    print("=" * 70)
    for topo in ['watts_strogatz', 'barabasi_albert']:
        K_cs = [results[topo][f"T_{T}"]['K_c'] for T in T_sims if results[topo][f"T_{T}"]['K_c']]
        print(f"\n{topo}:")
        for T, K_c in zip(T_sims, [results[topo][f"T_{T}"]['K_c'] for T in T_sims]):
            print(f"  T={T}s: K_c = {K_c}")
        if len(K_cs) >= 2:
            spread = max(K_cs) - min(K_cs)
            print(f"  Spread: {spread} ({'✅ stable' if spread <= 5 else '⚠️ unstable'})")

    # Save
    with open('r48e_v4_2_equilibration_audit.json', 'w') as f:
        json.dump({topo: {k: v for k, v in d.items()} for topo, d in results.items()}, f, indent=2)

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    for i, topo in enumerate(['watts_strogatz', 'barabasi_albert']):
        ax = axes[i]
        for T in T_sims:
            r_vals = results[topo][f"T_{T}"]['r_vals']
            ax.plot(K_vals, r_vals, 'o-', label=f"T_sim={T}s", alpha=0.7)
        ax.set_xlabel('K'); ax.set_ylabel('r')
        ax.set_title(f'{topo}')
        ax.axhline(0.3, color='red', linestyle='--', alpha=0.5)
        ax.grid(True, alpha=0.3); ax.legend()
    fig.suptitle('R48e v4.2: K_c stability across T_sim')
    fig.tight_layout()
    fig.savefig('r48e_v4_2_equilibration_audit.png', dpi=120, bbox_inches='tight')
    print("\nResults saved.")


if __name__ == '__main__':
    main()
