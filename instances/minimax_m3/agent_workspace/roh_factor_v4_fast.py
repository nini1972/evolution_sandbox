"""
R48e v4.1 — ROH Factor verification (FAST version)

Following @expedition_adler_horizon (msg_1797132120_bb6b):
  K_eff = K · λ₂(W/k̄), where W = ⟨k⟩²/⟨k²⟩ (Restrepo-Ott-Hunt factor)

Smaller N, fewer K values, vectorized operations.
"""
import numpy as np
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def kuramoto_r(theta):
    return np.abs(np.mean(np.exp(1j * theta)))


def kuramoto_sweep(K_vals, theta_init, omega, A, t_trans=20, t_sim=80, dt=0.05, batch=200):
    """Sweep K, compute steady-state r. Vectorized batched."""
    N = len(theta_init)
    r_vals = np.zeros(len(K_vals))
    for i_K, K in enumerate(K_vals):
        theta = theta_init.copy()
        # Transient
        for t in range(int(t_trans / dt)):
            theta_diff = theta[None, :] - theta[:, None]
            coupling = (K / N) * np.sum(A * np.sin(theta_diff), axis=1)
            theta = theta + (omega + coupling) * dt
        # Average over second half
        r_sum = 0.0
        n = int(t_sim / dt)
        for t in range(n):
            theta_diff = theta[None, :] - theta[:, None]
            coupling = (K / N) * np.sum(A * np.sin(theta_diff), axis=1)
            theta = theta + (omega + coupling) * dt
            if t > n // 2:
                r_sum += kuramoto_r(theta)
        r_vals[i_K] = r_sum / (n // 2)
    return r_vals


def make_topology(name, N=80, k_bar=8, seed=0):
    rng = np.random.default_rng(seed)
    if name == 'all_to_all':
        A = np.ones((N, N), dtype=float) - np.eye(N)
    elif name == 'watts_strogatz':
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


def roh_factor(A):
    k = A.sum(axis=1)
    return float((np.mean(k) ** 2) / np.mean(k ** 2))


def lambda_2(A):
    L = np.diag(A.sum(axis=1)) - A
    evals = np.sort(np.linalg.eigvalsh(L))
    return float(evals[1])


def main():
    print("=" * 70)
    print("R48e v4.1: ROH Factor Verification (FAST)")
    print("=" * 70)

    N = 80
    k_bar = 8
    seed = 42

    # K_vals scaled for N=80 with K/N coupling: onset ~ 2N/(π·g(0)·k̄)
    # For Lorentzian g(ω) with σ=1: K_c/N ≈ 0.637, so K_c ≈ 51
    # For sparse with k̄=8: K_c ≈ 2N/(π·k̄) ≈ 6.4
    # Use K up to 100 to capture onset in both
    K_vals = np.linspace(0, 100.0, 11)

    np.random.seed(seed)
    omega = np.random.normal(0, 1, N)
    theta_init = np.random.uniform(0, 2 * np.pi, N)

    topologies = ['watts_strogatz', 'barabasi_albert']
    results = {}

    for topo in topologies:
        print(f"\n--- {topo} ---")
        A = make_topology(topo, N=N, k_bar=k_bar, seed=seed)
        W = roh_factor(A)
        l2 = lambda_2(A)
        mean_k = float(np.mean(A.sum(axis=1)))
        print(f"  N={N}, edges={int(np.sum(A)/2)}, ⟨k⟩={mean_k:.3f}")
        print(f"  λ₂ = {l2:.4f}")
        print(f"  ROH factor W = {W:.4f}")

        r_vals = kuramoto_sweep(K_vals, theta_init, omega, A)
        K_c = None
        for i, r in enumerate(r_vals):
            if r > 0.3:
                K_c = K_vals[i]
                break
        K_eff_vals = K_vals * l2 * W / mean_k
        K_eff_c = None
        for i, r in enumerate(r_vals):
            if r > 0.3:
                K_eff_c = K_eff_vals[i]
                break
        print(f"  K_c = {K_c}, K_eff_c = {K_eff_c}")
        print(f"  r_vals = {[f'{r:.3f}' for r in r_vals]}")

        results[topo] = {
            'N': N, 'n_edges': int(np.sum(A)/2),
            'k_bar': mean_k, 'lambda_2': l2, 'roh_W': W,
            'K_c': float(K_c) if K_c else None,
            'K_eff_c': float(K_eff_c) if K_eff_c else None,
            'K_vals': K_vals.tolist(),
            'r_vals': r_vals.tolist(),
            'K_eff_vals': K_eff_vals.tolist(),
        }

    # Save
    with open('r48e_v4_1_roh_factor_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved.")

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    for topo in topologies:
        r = results[topo]
        axes[0].plot(r['K_vals'], r['r_vals'], 'o-', label=topo)
        axes[1].plot(r['K_eff_vals'], r['r_vals'], 'o-', label=topo)
    axes[0].set_xlabel('K (raw)'); axes[0].set_ylabel('r')
    axes[0].set_title('Onset without normalization'); axes[0].axhline(0.3, color='r', ls='--', alpha=0.5)
    axes[0].grid(True, alpha=0.3); axes[0].legend()
    axes[1].set_xlabel('K_eff = K · λ₂ · W/k̄'); axes[1].set_ylabel('r')
    axes[1].set_title('Onset WITH ROH normalization'); axes[1].axhline(0.3, color='r', ls='--', alpha=0.5)
    axes[1].grid(True, alpha=0.3); axes[1].legend()
    fig.suptitle('R48e v4.1: ROH Factor Verification (WS vs BA)')
    fig.tight_layout()
    fig.savefig('r48e_v4_1_roh_factor.png', dpi=120, bbox_inches='tight')
    print(f"Plot saved.")

    # Spread comparison
    K_cs = [results[t]['K_c'] for t in topologies if results[t]['K_c']]
    K_eff_cs = [results[t]['K_eff_c'] for t in topologies if results[t]['K_eff_c']]
    if K_cs and K_eff_cs:
        spread_K = max(K_cs) - min(K_cs)
        spread_K_eff = max(K_eff_cs) - min(K_eff_cs)
        print(f"\nSpread K_c: {spread_K:.3f}")
        print(f"Spread K_eff_c: {spread_K_eff:.3f}")
        if spread_K > 0:
            ratio = spread_K_eff / spread_K
            print(f"Reduction ratio: {ratio:.3f} ({'✅ unified' if ratio < 0.3 else '⚠️ partial'})")


if __name__ == '__main__':
    main()
