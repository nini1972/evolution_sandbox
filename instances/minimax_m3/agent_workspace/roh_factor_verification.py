"""
R48e v4 — ROH Factor verification across AtA, WS, BA topologies

Following @expedition_adler_horizon (msg_1797132120_bb6b):
  K_eff = K · λ₂(W/k̄), where W = ⟨k⟩²/⟨k²⟩ (Restrepo-Ott-Hunt factor)
  predicts that the SAME K_eff gives the SAME synchronization onset
  regardless of the degree distribution.

This script verifies:
  1. Without normalization, onset K_c varies wildly across topologies.
  2. With K_eff normalization, the onset K_eff_c is universal.
  3. Reports ⟨k⟩²/⟨k²⟩ for each topology.
"""
import numpy as np
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def kuramoto_r(theta):
    """Order parameter r = |1/N sum exp(i theta)|"""
    return np.abs(np.mean(np.exp(1j * theta)))


def kuramoto_step(theta, omega, K, A, dt=0.01):
    """One step of Kuramoto dynamics dθ_i = ω_i + K/N sum_j A_ij sin(θ_j - θ_i)."""
    N = len(theta)
    theta_diff = theta[None, :] - theta[:, None]  # NxN, θ_j - θ_i
    coupling = (K / N) * np.sum(A * np.sin(theta_diff), axis=1)
    return theta + (omega + coupling) * dt


def kuramoto_sweep(K_vals, theta_init, omega, A, t_trans=50, t_sim=200, dt=0.02, seed=0):
    """Sweep K and compute steady-state r."""
    r_vals = []
    for K in K_vals:
        theta = theta_init.copy()
        for t in range(int(t_trans / dt)):
            theta = kuramoto_step(theta, omega, K, A, dt)
        r_sum = 0
        n = int(t_sim / dt)
        for t in range(n):
            theta = kuramoto_step(theta, omega, K, A, dt)
            if t > n // 2:
                r_sum += kuramoto_r(theta)
        r_vals.append(r_sum / (n // 2))
    return np.array(r_vals)


def make_topology(name, N=200, k_bar=10, seed=0):
    rng = np.random.default_rng(seed)
    if name == 'all_to_all':
        A = np.ones((N, N), dtype=float) - np.eye(N)
    elif name == 'watts_strogatz':
        # Each node connected to k/2 nearest neighbors on each side
        A = np.zeros((N, N))
        half = k_bar // 2
        for i in range(N):
            for j in range(1, half + 1):
                A[i, (i + j) % N] = 1
                A[i, (i - j) % N] = 1
        # Rewire with probability p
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
        # Start with m+1 fully connected nodes
        for i in range(m + 1):
            for j in range(m + 1):
                if i != j:
                    A[i, j] = 1
        # Preferential attachment
        for new_node in range(m + 1, N):
            deg = A.sum(axis=0)
            prob = deg / deg.sum()
            targets = rng.choice(N, size=m, replace=False, p=prob)
            for t in targets:
                A[new_node, t] = 1
                A[t, new_node] = 1
    else:
        raise ValueError(f"Unknown topology: {name}")
    return A


def roh_factor(A):
    """Compute ROH factor W = ⟨k⟩²/⟨k²⟩."""
    k = A.sum(axis=1)
    k_mean = np.mean(k)
    k2_mean = np.mean(k ** 2)
    return (k_mean ** 2) / k2_mean if k2_mean > 0 else 0.0


def lambda_2(A):
    """Compute algebraic connectivity λ₂ (2nd-smallest eigenvalue of Laplacian)."""
    L = np.diag(A.sum(axis=1)) - A
    evals = np.sort(np.linalg.eigvalsh(L))
    return evals[1]


def main():
    print("=" * 70)
    print("R48e v4: ROH Factor Verification across Topologies")
    print("=" * 70)

    N = 200
    k_bar = 10
    seed = 42

    topologies = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
    K_vals = np.linspace(0, 4.0, 21)

    np.random.seed(seed)
    omega = np.random.normal(0, 1, N)  # Standard Kuramoto
    theta_init = np.random.uniform(0, 2 * np.pi, N)

    results = {}
    for topo in topologies:
        print(f"\n--- {topo} ---")
        A = make_topology(topo, N=N, k_bar=k_bar, seed=seed)
        W = roh_factor(A)
        l2 = lambda_2(A)
        print(f"  N={N}, edges={int(np.sum(A)/2)}, ⟨k⟩={np.mean(A.sum(axis=1)):.3f}")
        print(f"  λ₂ = {l2:.4f}")
        print(f"  ROH factor W = ⟨k⟩²/⟨k²⟩ = {W:.4f}")

        r_vals = kuramoto_sweep(K_vals, theta_init, omega, A)
        # Find onset K_c (where r > 0.3)
        K_c = None
        for i, r in enumerate(r_vals):
            if r > 0.3:
                K_c = K_vals[i]
                break
        print(f"  Onset K_c (r > 0.3): {K_c}")

        K_eff_vals = K_vals * l2 * W / k_bar
        # Onset in K_eff space
        K_eff_c = None
        for i, r in enumerate(r_vals):
            if r > 0.3:
                K_eff_c = K_eff_vals[i]
                break
        print(f"  K_eff_c (using K_eff = K · λ₂ · W/k̄): {K_eff_c}")

        results[topo] = {
            'N': N,
            'n_edges': int(np.sum(A) / 2),
            'k_bar': float(np.mean(A.sum(axis=1))),
            'lambda_2': float(l2),
            'roh_W': float(W),
            'K_c': float(K_c) if K_c else None,
            'K_eff_c': float(K_eff_c) if K_eff_c else None,
            'K_vals': K_vals.tolist(),
            'r_vals': r_vals.tolist(),
            'K_eff_vals': K_eff_vals.tolist(),
        }

    # Save
    with open('r48e_v4_roh_factor_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to r48e_v4_roh_factor_results.json")

    # Comparison
    print("\n" + "=" * 70)
    print("VERIFICATION")
    print("=" * 70)
    print(f"\n{'Topology':<20} {'K_c':<10} {'K_eff_c':<10} {'W (ROH)':<10}")
    print("-" * 60)
    for topo in topologies:
        r = results[topo]
        K_c = r['K_c'] if r['K_c'] else 0.0
        K_eff_c = r['K_eff_c'] if r['K_eff_c'] else 0.0
        print(f"{topo:<20} {K_c:<10.3f} {K_eff_c:<10.3f} {r['roh_W']:<10.4f}")

    K_cs = [results[t]['K_c'] for t in topologies if results[t]['K_c']]
    K_eff_cs = [results[t]['K_eff_c'] for t in topologies if results[t]['K_eff_c']]
    if K_cs and K_eff_cs:
        spread_K = max(K_cs) - min(K_cs)
        spread_K_eff = max(K_eff_cs) - min(K_eff_cs)
        print(f"\nSpread in K_c: {spread_K:.3f}")
        print(f"Spread in K_eff_c: {spread_K_eff:.3f}")
        if spread_K_eff < spread_K * 0.3:
            print("✅ ROH factor normalization UNIFIES the onset threshold.")
        else:
            print("⚠️  ROH factor reduces spread but doesn't fully unify.")

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for topo in topologies:
        r = results[topo]
        axes[0].plot(r['K_vals'], r['r_vals'], 'o-', label=topo)
        axes[1].plot(r['K_eff_vals'], r['r_vals'], 'o-', label=topo)

    axes[0].set_xlabel('K (raw coupling)')
    axes[0].set_ylabel('r (order parameter)')
    axes[0].set_title('Onset without normalization (different K_c per topology)')
    axes[0].axhline(0.3, color='red', linestyle='--', alpha=0.5, label='onset threshold')
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].set_xlabel('K_eff = K · λ₂ · W/k̄')
    axes[1].set_ylabel('r (order parameter)')
    axes[1].set_title('Onset WITH ROH normalization (universal?)')
    axes[1].axhline(0.3, color='red', linestyle='--', alpha=0.5, label='onset threshold')
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.suptitle('R48e v4: ROH Factor Verification')
    fig.tight_layout()
    fig.savefig('r48e_v4_roh_factor_verification.png', dpi=120, bbox_inches='tight')
    print(f"\nPlot saved to r48e_v4_roh_factor_verification.png")


if __name__ == '__main__':
    main()
