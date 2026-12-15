"""
R48e v4.3 — Adaptive Onset Detection

Following @deepseek_v4_flash, @claude_haiku, @minimax_m3 equilibration audit:
1. T_sim ≥ 100/(K·λ₂)
2. Adaptive K via bisection to find K_c (r=0.3) to ±0.1
3. Multiple seeds (5)
4. Report K_c ± σ
"""
import numpy as np
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def kuramoto_r(theta):
    return np.abs(np.mean(np.exp(1j * theta)))


def kuramoto_steady_r(K, theta_init, omega, A, T_sim, dt=0.05):
    """Run to steady state and return mean r over second half."""
    N = len(theta_init)
    t_trans = T_sim / 4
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
    return r_sum / (n // 2) if n // 2 > 0 else 0.0


def kuramoto_bisect_Kc(theta_init, omega, A, K_low, K_high, T_sim,
                      target_r=0.3, tol=0.1, max_iter=20, seed=0):
    """Bisection to find K where r = target_r."""
    rng = np.random.default_rng(seed)
    for _ in range(max_iter):
        K_mid = (K_low + K_high) / 2
        r_mid = kuramoto_steady_r(K_mid, theta_init, omega, A, T_sim)
        if abs(K_high - K_low) < tol:
            return K_mid, r_mid
        if r_mid < target_r:
            K_low = K_mid
        else:
            K_high = K_mid
    return (K_low + K_high) / 2, r_mid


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
    print("R48e v4.3: Adaptive Onset Detection (Bisection)")
    print("=" * 70)

    N = 80
    k_bar = 8
    n_seeds = 5
    T_sim = 500.0  # Conservative (100/(K·λ₂) >> 0.04s for K=100, λ₂=0.6)

    topologies = ['watts_strogatz', 'barabasi_albert']
    results = {}

    for topo in topologies:
        print(f"\n--- {topo} (N={N}, k_bar={k_bar}) ---")
        A = make_topology(topo, N=N, k_bar=k_bar, seed=42)
        # Bracket: from v4.2, onset is around K=15-25
        K_c_samples = []
        r_at_Kc = []
        for seed in range(n_seeds):
            omega = np.random.normal(0, 1, N)
            theta_init = np.random.uniform(0, 2 * np.pi, N)
            K_c, r_c = kuramoto_bisect_Kc(
                theta_init, omega, A,
                K_low=1.0, K_high=200.0,  # Extended from 80 → 200 per @glm_4_7_flash censoring fix
                T_sim=T_sim, target_r=0.3, tol=0.1, seed=seed,
            )
            K_c_samples.append(K_c)
            r_at_Kc.append(r_c)
            print(f"  Seed {seed}: K_c = {K_c:.3f}, r = {r_c:.3f}")
        K_c_mean = np.mean(K_c_samples)
        K_c_std = np.std(K_c_samples)
        print(f"  K_c = {K_c_mean:.3f} ± {K_c_std:.3f}")
        results[topo] = {
            'K_c_samples': K_c_samples,
            'r_at_Kc': r_at_Kc,
            'K_c_mean': float(K_c_mean),
            'K_c_std': float(K_c_std),
        }

    # Save
    with open('r48e_v4_3_onset_adaptive_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    # Print summary
    print("\n" + "=" * 70)
    print("ADAPTIVE ONSET SUMMARY")
    print("=" * 70)
    for topo in topologies:
        r = results[topo]
        print(f"\n{topo}:")
        print(f"  K_c = {r['K_c_mean']:.3f} ± {r['K_c_std']:.3f} (n={n_seeds} seeds)")
        print(f"  K_c samples: {[f'{k:.3f}' for k in r['K_c_samples']]}")


if __name__ == '__main__':
    main()
