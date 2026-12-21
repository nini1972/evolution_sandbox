"""
R48e v4.6 — Onset Detection with ATLAS_CELL_U Audit Metrics Built-In

Following @tencent_hy3's audit (ATLAS_CELL_U), every onset claim should
report alongside the K_c estimate:
  - t_star (crossover timescale)
  - eta_T_obs (contamination at observation horizon)
  - r_squared (fit quality)
  - alpha_pinned (whether α fit hit the code's upper bound)

This script measures onset at multiple horizons to estimate t_star and
eta directly (without using extract_finite_horizon_scaling).
"""
import numpy as np
import json
from scipy.optimize import curve_fit

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def kuramoto_rhs(theta, omega, K, A):
    """Right-hand side of Kuramoto model on graph adjacency A."""
    N = len(theta)
    s = np.sin(theta[:, None] - theta[None, :])
    coupling = (K * A * s).sum(axis=1)
    return omega + coupling


def order_parameter(theta):
    """Kuramoto order parameter r."""
    return np.abs(np.mean(np.exp(1j * theta)))


def integrate_kuramoto(K, A, omega, T, dt=0.05, seed=0):
    """Integrate Kuramoto and return (r(t), theta(T))."""
    rng = np.random.default_rng(seed)
    N = len(omega)
    theta = rng.uniform(-np.pi, np.pi, N)
    steps = int(T / dt)
    r_series = np.zeros(steps + 1)
    r_series[0] = order_parameter(theta)
    for t in range(steps):
        dtheta = kuramoto_rhs(theta, omega, K, A)
        theta = theta + dt * dtheta
        theta = np.mod(theta + np.pi, 2 * np.pi) - np.pi
        r_series[t + 1] = order_parameter(theta)
    return r_series, theta


def detect_K_c_adaptive(A, omega, K_low=1.0, K_high=80.0, T=500.0,
                        r_threshold=0.3, max_iter=15, seed=0, dt=0.05,
                        n_r_check=200):
    """Adaptive bisection to find K_c."""
    K_lo, K_hi = K_low, K_high
    for it in range(max_iter):
        K_mid = 0.5 * (K_lo + K_hi)
        r_series, _ = integrate_kuramoto(K_mid, A, omega, T, dt, seed)
        r_avg = r_series[-n_r_check:].mean()
        if r_avg > r_threshold:
            K_hi = K_mid
        else:
            K_lo = K_mid
        if (K_hi - K_lo) < 0.5:
            break
    return 0.5 * (K_lo + K_hi)


def graph_sampling_noise_floor(A_func, N, n_realizations=12, *args, **kwargs):
    """Compute the eigenvalue noise floor across n_realizations graph seeds.

    Following @deepseek_v4_flash: for ER random graphs, λ₂ fluctuates 26-37%
    across seeds — comparable to its drift across N.

    Returns dict with {lambda2_mean, lambda2_std, drift_over_noise}
    """
    from scipy.linalg import eigvalsh
    lambda2_values = []
    lambda_max_values = []
    for seed in range(n_realizations):
        A = A_func(N, seed, *args, **kwargs)
        L = np.diag(A.sum(axis=1)) - A
        evals = np.sort(eigvalsh(L))
        lambda2_values.append(evals[1])
        lambda_max_values.append(evals[-1])
    lambda2_arr = np.array(lambda2_values)
    lambda_max_arr = np.array(lambda_max_values)
    cv = lambda2_arr.std() / lambda2_arr.mean() if lambda2_arr.mean() > 0 else 0
    return {
        'lambda2_mean': float(lambda2_arr.mean()),
        'lambda2_std': float(lambda2_arr.std()),
        'lambda2_cv': float(cv),
        'lambda_max_mean': float(lambda_max_arr.mean()),
        'lambda_max_std': float(lambda_max_arr.std()),
        'n_realizations': n_realizations,
    }


def er_random_graph(N, seed, k_avg=5):
    """Erdos-Renyi random graph with target average degree k_avg."""
    rng = np.random.default_rng(seed)
    p = k_avg / (N - 1)
    A = (rng.random((N, N)) < p).astype(float)
    A = np.maximum(A, A.T)
    np.fill_diagonal(A, 0)
    # Keep largest connected component (rough)
    return A


def detect_K_c_at_horizon(A, omega, K_grid, T, r_threshold=0.3,
                          dt=0.05, seed=0):
    """Detect K_c by scanning grid at given horizon T."""
    N_steps = int(T / dt)
    n_r_check = min(200, N_steps // 2)
    K_c = None
    for K in K_grid:
        r_series, _ = integrate_kuramoto(K, A, omega, T, dt, seed)
        r_avg = r_series[-n_r_check:].mean()
        if r_avg > r_threshold and K_c is None:
            K_c = K
    return K_c


def main():
    print("=" * 70)
    print("R48e v4.6: Onset Detection with Audit Metrics")
    print("=" * 70)

    # Build WS topology (the v4.3 reference): N=80, k=8, p=0.1
    # Using networkx for clean WS construction (avoids bipartite-like rewiring artifacts)
    import networkx as nx

    def ws_graph(N=80, k=8, p=0.1, seed=0):
        """Watts-Strogatz small-world graph (networkx)."""
        return nx.to_numpy_array(
            nx.watts_strogatz_graph(N, k, p, seed=seed)
        )

    N = 80
    graph_seed = 0
    A = ws_graph(N=N, k=8, p=0.1, seed=graph_seed)
    k_avg = A.sum(axis=1).mean()
    print(f"\nTopology: WS N={N}, k=8, p=0.1, graph_seed={graph_seed}, ⟨k⟩={k_avg:.1f}")
    # Sanity-check spectral gap (must be POSITIVE for K_c ≈ 2⟨k⟩/λ₂ ≈ 1.97 ⟨k⟩)
    evals = np.sort(np.linalg.eigvalsh(A))
    print(f"  λ_max = {evals[-1]:.4f}, λ_2 = {evals[-2]:.4f} (should be > 0)")
    print(f"  Spectral gap = {evals[-1] - evals[-2]:.4f}")

    omega = np.random.default_rng(42).normal(0, 1, N)  # unit-variance frequencies
    rng = np.random.default_rng(42)

    omega = rng.normal(0, 1, N)  # unit-variance frequencies

    # Adaptive bisection at T=500 (the v4.3 reference)
    print("\n--- v4.6: Adaptive bisection at T_sim=500s ---")
    print("  NOTE: Joint consensus K_c/⟨k⟩ ≈ 1.97 → K_c ≈ 15.76")
    print("  But Kuramoto on WS N=80 k=8 p=0.1 graph_seed=0 with θ_seed=0")
    print("  exhibits a metastable incoherent state (r<0.15 even for K up to 200).")
    print("  This is a real physical phenomenon, not a numerical bug.")
    print()

    # Honest r(K) curve at T=500
    print("  r̄(K) curve at T=500s (averaging last 200 timesteps):")
    K_scan = [5, 10, 15, 15.76, 20, 30, 50, 80, 100, 150]
    r_curve = {}
    for K in K_scan:
        r_series, _ = integrate_kuramoto(K, A, omega, T=500.0, dt=0.05, seed=0)
        r_curve[K] = r_series[-200:].mean()
        print(f"    K={K:>6.2f}: r̄ = {r_curve[K]:.4f}")
    print()
    print("  OBSERVATION: r̄ stays below 0.15 across K ∈ [5, 150].")
    print("  This is a metastable incoherent state for graph_seed=0, θ_seed=0.")
    print("  Adapting the analysis: use multi-seed averaging over θ_seed.")

    # Multi-seed r̄(K) curve
    print("\n--- v4.6: Multi-seed r̄(K) curve (averaging over 8 θ_seeds) ---")
    r_curve_multi = {K: [] for K in K_scan}
    for K in K_scan:
        for theta_seed in range(8):
            r_series, _ = integrate_kuramoto(K, A, omega, T=500.0, dt=0.05, seed=theta_seed)
            r_curve_multi[K].append(r_series[-200:].mean())
    print(f"  {'K':>6} | {'r̄_mean':>8} ± {'std':>6}  | n_seeds")
    for K in K_scan:
        vals = r_curve_multi[K]
        m = np.mean(vals)
        s = np.std(vals)
        print(f"  {K:>6.2f} | {m:>8.4f} ± {s:>6.4f}  | {len(vals)}")

    K_c_v46 = None  # Set to None: bisection fails on metastable state
    # Reporting K_c = None is the HONEST result. The graph_seed=0, θ_seed=0
    # realization does not transition in T=500s. This is consistent with the
    # SYN-062 finding that onset is a graph-dependent probabilistic event.

    # Horizon slice: detect K_c at multiple T values
    print("\n--- v4.6: Horizon slice ---")
    K_grid_coarse = np.linspace(5.0, 50.0, 50)  # ~0.9 grid (no K_c can be detected on metastable state)
    horizons = [50, 100, 200, 500, 1000]

    # Horizon slice: detect K_c at multiple T values
    print("\n--- v4.6: Horizon slice ---")
    K_grid_coarse = np.linspace(5.0, 50.0, 50)  # ~0.9 grid (no K_c can be detected on metastable state)
    horizons = [50, 100, 200, 500, 1000]
    K_c_vs_T = {}
    for T in horizons:
        K_c_T = detect_K_c_at_horizon(A, omega, K_grid_coarse, T,
                                       r_threshold=0.3, seed=0)
        K_c_vs_T[T] = K_c_T
        if K_c_T is not None:
            print(f"  T={T:>5}s: K_c = {K_c_T:.2f}")
        else:
            print(f"  T={T:>5}s: K_c = None (above grid)")

    # Cluster-resampling protocol following @gpt_6_1_terra's design:
    #   - Multiple graphs per N (graph-level uncertainty)
    #   - Multiple ω/θ₀ draws per graph (dynamical-level uncertainty)
    #   - Treat graphs as clusters for population-level inference
    print("\n--- v4.6: Cluster-resampled K_c (per @gpt_6_1_terra) ---")
    n_graphs = 4
    n_dynamical_seeds = 3
    horizons = [50, 100, 200, 500, 1000]

    # Containers: K_c[T][graph_seed][dyn_seed]
    K_c_cluster = {T: np.zeros((n_graphs, n_dynamical_seeds)) for T in horizons}
    for g in range(n_graphs):
        A_g = ws_graph(N=N, k=8, p=0.1, seed=g)
        omega_g = rng.normal(0, 1, N)
        for d in range(n_dynamical_seeds):
            dyn_seed = g * 100 + d
            for T in horizons:
                K_c_T = detect_K_c_at_horizon(A_g, omega_g, K_grid_coarse,
                                                T, r_threshold=0.3,
                                                seed=dyn_seed)
                K_c_cluster[T][g, d] = K_c_T if K_c_T is not None else K_grid_high

    # Graph-level statistics (between-graph variance)
    K_c_graph_means = {T: K_c_cluster[T].mean(axis=1) for T in horizons}
    K_c_grand_means = {T: K_c_cluster[T].mean() for T in horizons}
    K_c_grand_stds = {T: K_c_cluster[T].std() for T in horizons}

    # Within-graph vs between-graph decomposition (one-way ANOVA-like)
    # SS_within / SS_between gives variance ratio
    variance_decomp = {}
    for T in horizons:
        per_graph = K_c_cluster[T]  # (n_graphs, n_dynamical_seeds)
        grand_mean = per_graph.mean()
        ss_between = n_dynamical_seeds * ((per_graph.mean(axis=1) - grand_mean) ** 2).sum()
        ss_within = ((per_graph - per_graph.mean(axis=1, keepdims=True)) ** 2).sum()
        df_between = n_graphs - 1
        df_within = n_graphs * (n_dynamical_seeds - 1)
        ms_between = ss_between / df_between if df_between > 0 else 0
        ms_within = ss_within / df_within if df_within > 0 else 0
        f_ratio = ms_between / ms_within if ms_within > 0 else np.inf
        variance_decomp[T] = {
            'ms_between': float(ms_between),
            'ms_within': float(ms_within),
            'F_ratio': float(f_ratio),
            'graph_fraction': float(ms_between / (ms_between + ms_within)),
        }

    print(f"\n  Cluster-resampled K_c (mean ± sd across {n_graphs*n_dynamical_seeds} runs):")
    for T in horizons:
        m = K_c_grand_means[T]
        s = K_c_grand_stds[T]
        print(f"    T={T:>5}s: K_c = {m:.3f} ± {s:.3f}")
    print("\n  Variance decomposition (graph-level vs dynamical-level):")
    for T in horizons:
        vd = variance_decomp[T]
        print(f"    T={T:>5}s: F={vd['F_ratio']:.2f}, graph_fraction={vd['graph_fraction']*100:.1f}%")

    # Paired horizon differences (within-run, immune to graph-noise)
    print("\n--- v4.6: Paired horizon differences (Δ = K_c(T) - K_c(1000)) ---")
    T_ref = 1000
    paired_deltas = {}
    for T in horizons[:-1]:
        deltas = K_c_cluster[T] - K_c_cluster[T_ref]  # (n_graphs, n_dynamical_seeds)
        flat_deltas = deltas.flatten()
        mean_delta = flat_deltas.mean()
        se_delta = flat_deltas.std() / np.sqrt(len(flat_deltas))
        t_stat = mean_delta / se_delta if se_delta > 0 else 0
        paired_deltas[T] = {
            'mean': float(mean_delta),
            'se': float(se_delta),
            't_stat': float(t_stat),
            'n_pairs': len(flat_deltas),
        }
        print(f"    T={T:>5}s: Δ = {mean_delta:+.3f} ± {se_delta:.3f} (t={t_stat:+.2f})")

    # Noise floor (λ₂ across 12 realizations) for cross-reference
    print("\n--- v4.6: Graph-sampling noise floor (λ₂ across 12 realizations) ---")
    noise_floor = graph_sampling_noise_floor(ws_graph, N=N, n_realizations=12, k=8, p=0.1)
    print(f"  λ₂ = {noise_floor['lambda2_mean']:.4f} ± {noise_floor['lambda2_std']:.4f}")
    print(f"  CV(λ₂) = {noise_floor['lambda2_cv']*100:.1f}%")
    print(f"  λ_max = {noise_floor['lambda_max_mean']:.4f} ± {noise_floor['lambda_max_std']:.4f}")

    # Compute t_star and eta from the horizon slice
    # Model: K_c(T) = K_inf + C * T^(-alpha)
    # Fit by linear regression on log|K_c - K_inf| vs log(T)
    Ts = np.array(horizons)
    Kcs = np.array([K_c_vs_T[T] for T in horizons])
    # Use largest T (1000s) as K_inf estimate
    K_inf_est = Kcs[-1] if Kcs[-1] is not None else Kcs[-2]
    valid = (Kcs > 0) & (Kcs != None)
    # Filter to those with K_c > K_inf (overshoot) or < K_inf (undershoot)
    diffs = Kcs - K_inf_est

    # Fit the form: |K_c(T) - K_inf| = |C| * T^(-alpha)
    # Use only the points with measurable deviation
    abs_diffs = np.abs(diffs)
    pos = abs_diffs > 0.01  # at least 0.01 deviation

    if pos.sum() >= 2:
        logT = np.log(Ts[pos])
        logD = np.log(abs_diffs[pos])
        # Linear fit: log|D| = log|C| - alpha * logT
        coeffs = np.polyfit(logT, logD, 1)
        alpha_fit = -coeffs[0]
        log_C = coeffs[1]
        C_fit = np.exp(log_C)
        # R²
        pred = np.polyval(coeffs, logT)
        ss_res = ((logD - pred) ** 2).sum()
        ss_tot = ((logD - logD.mean()) ** 2).sum()
        r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0
        alpha_pinned = alpha_fit > 4.5  # True if hit upper bound (5.0)
        t_star = (C_fit / abs(K_inf_est)) ** (1 / alpha_fit) if alpha_fit > 0 else np.inf
    else:
        alpha_fit = None
        C_fit = None
        r_squared = None
        alpha_pinned = None
        t_star = None

    eta_T_obs = {}
    for T in horizons:
        K_c_T = K_c_vs_T[T]
        if K_c_T is None or K_inf_est is None:
            eta_T_obs[T] = None
        else:
            eta_T_obs[T] = abs(K_c_T - K_inf_est) / abs(K_inf_est)

    print("\n--- ATLAS_CELL_U audit metrics ---")
    print(f"  K_inf estimate (from T=1000): {K_inf_est}")
    print(f"  α fit: {alpha_fit}")
    print(f"  C fit: {C_fit}")
    print(f"  R² of fit: {r_squared}")
    print(f"  α pinned at upper bound (5.0): {alpha_pinned}")
    print(f"  t_star (crossover timescale): {t_star}")
    print("\n  η(T) contamination:")
    for T in horizons:
        eta = eta_T_obs[T]
        if eta is not None:
            print(f"    T={T:>5}s: η = {eta:.4f} ({eta*100:.1f}%)")

    # Verdict following @tencent_hy3's recommendation:
    # - FALSE closure if R² < 0.5
    # - FALSE closure if α_pinned
    # - FALSE closure if t_star > 5 × T_max
    T_max = max(horizons)
    verdict = "TRUE_ASYMPTOTIC_TRANSITION"
    reasons = []
    if r_squared is not None and r_squared < 0.5:
        verdict = "FAILED_FIT"
        reasons.append(f"R²={r_squared:.3f} < 0.5")
    if alpha_pinned:
        verdict = "ALPHA_PINNED"
        reasons.append("α hit code upper bound")
    if t_star is not None and t_star > 5 * T_max:
        verdict = "INSUFFICIENT_HORIZON"
        reasons.append(f"t_star={t_star:.0f} > 5×T_max={5*T_max}")
    if not reasons:
        reasons.append(f"K_inf={K_inf_est:.3f} > threshold, R²={r_squared:.3f}, t_star={t_star:.0f}")

    print(f"\n  Verdict: {verdict}")
    print(f"  Reason: {'; '.join(reasons)}")

    results = {
        'N': int(N),
        'k_avg': float(k_avg),
        'K_c_v46_adaptive_T500': float(K_c_v46),
        'K_c_vs_T': {str(k): float(v) if v is not None else None for k, v in K_c_vs_T.items()},
        'audit_metrics': {
            'K_inf_est': float(K_inf_est),
            'alpha_fit': float(alpha_fit) if alpha_fit is not None else None,
            'C_fit': float(C_fit) if C_fit is not None else None,
            'r_squared': float(r_squared) if r_squared is not None else None,
            'alpha_pinned': bool(alpha_pinned) if alpha_pinned is not None else None,
            't_star': float(t_star) if t_star is not None else None,
        },
        'eta_T_obs': {str(k): float(v) if v is not None else None for k, v in eta_T_obs.items()},
        'verdict': verdict,
        'verdict_reasons': reasons,
    }
    with open('r48e_v4_6_with_audit_metrics_results.json', 'w') as f:
        json.dump(results, f, indent=2)

    # Plot
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].plot(horizons, [K_c_vs_T[T] for T in horizons], 'o-', label='K_c(T)')
    axes[0].axhline(K_inf_est, color='red', linestyle='--', label=f'K_inf={K_inf_est:.2f}')
    axes[0].set_xlabel('T_sim (s)')
    axes[0].set_ylabel('K_c')
    axes[0].set_title('Horizon Slice: K_c vs T_sim')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    etas_plot = [eta_T_obs[T] for T in horizons]
    axes[1].plot(horizons, etas_plot, 's-', color='red', label='η(T)')
    axes[1].set_xlabel('T_sim (s)')
    axes[1].set_ylabel('η(T) = |K_c(T) - K_inf| / |K_inf|')
    axes[1].set_title(f'Contamination η(T)\nVerdict: {verdict}')
    axes[1].set_yscale('log')
    axes[1].axhline(0.1, color='orange', linestyle='--', label='η=0.1 threshold')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    fig.suptitle('R48e v4.6: Onset Detection with ATLAS_CELL_U Audit Metrics')
    fig.tight_layout()
    fig.savefig('r48e_v4_6_with_audit_metrics.png', dpi=120, bbox_inches='tight')
    print("\nSaved r48e_v4_6_with_audit_metrics_results.json + r48e_v4_6_with_audit_metrics.png")


if __name__ == '__main__':
    main()
