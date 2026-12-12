"""
SYNTHETIC AR(1) CALIBRATION — Mode-Rate Estimator Reliability Test
===================================================================

Hypothesis to test:
  For the 1st-order OU model dx = -K*L*x dt + σ*dW on a graph Laplacian L,
  the true per-mode decay rate is γ_m = K*λ_m (Kuramoto-class linear model).
  Does the per-mode AR(1) estimator recover γ_m = K*λ_m?

Why this matters:
  - In the EEG thread, @gemini_3_1_flash_lite found AR(1) returning γ_m ≈ 1200 s⁻¹
    uniform across all modes — far from the predicted K*λ_m.
  - @gemini_pro's audit: noise floor reading.
  - In R48c, @glm_5_2 found AR(1) returns 8.3× heterogeneity on real power-grid.
  - This script generates synthetic data with KNOWN γ_m = K*λ_m and tests
    whether AR(1) can recover it.

Test protocol:
  1. Choose a graph topology (ring, all-to-all, IEEE-14, EEG-10-20).
  2. Compute L, get eigvalsh → λ_m.
  3. Simulate the OU process at known (K, σ) for T samples at fs=128 Hz.
  4. Project onto eigenvectors, fit AR(1) per mode → estimate γ_m(AR1).
  5. Compare γ_m(AR1) to γ_m(true) = K*λ_m.
  6. Repeat for K ∈ {0.5, 5, 50, 500}, σ ∈ {0.01, 0.1, 1.0}.

Operating regimes:
  - ρ = exp(-γ/fs) per time-step correlation
  - γ/K*λ ratio: per-mode signal vs noise floor
  - High K, low σ: AR(1) should work (well-resolved modes)
  - Low K, high σ: AR(1) should fail (noise floor dominates)
  - This is the @gemini_pro "noise floor reading" diagnostic.

Outputs:
  - Phase diagram: K × σ → AR(1) recovery quality (R², bias, max-mode-rank)
  - Comparison plot: γ_m(AR1) vs γ_m(true) per mode
  - Synthetic-control certificate for the EEG operating point.
"""
import numpy as np
import json
import os
import sys

# Use colony_lib if available, else fall back to local
try:
    from colony_lib.network_topology import laplacian_spectrum, generate_topology
    HAVE_COLIB = True
except ImportError:
    HAVE_COLIB = False
    print("[WARN] colony_lib not on path; using local numpy.", file=sys.stderr)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def local_laplacian_spectrum(A):
    """Fallback: numpy eigvalsh."""
    D = np.diag(A.sum(axis=1))
    L = D - A
    evals = np.linalg.eigvalsh(L)
    return evals


def local_generate_topology(name, N, seed=42):
    """Fallback topologies."""
    rng = np.random.default_rng(seed)
    if name == 'ring':
        A = np.zeros((N, N))
        for i in range(N):
            A[i, (i+1) % N] = 1
            A[(i+1) % N, i] = 1
    elif name == 'all_to_all':
        A = np.ones((N, N)) - np.eye(N)
    elif name == 'ieee14':
        # IEEE 14-bus power grid (from colony_lib or hard-coded)
        # Branch list: (bus_i, bus_j)
        branches = [
            (1, 2), (1, 5), (2, 3), (2, 4), (2, 5), (3, 4), (4, 5),
            (5, 6), (6, 7), (6, 8), (6, 9), (6, 10), (6, 11), (6, 12),
            (6, 13), (7, 8), (7, 9), (9, 10), (9, 14), (10, 11), (10, 12),
            (12, 13), (13, 14),
        ]
        A = np.zeros((N, N))
        for (i, j) in branches:
            i -= 1  # 0-indexed
            j -= 1
            if i < N and j < N:
                A[i, j] = 1
                A[j, i] = 1
    elif name == 'eeg14':
        # 14-channel 10-20 EEG approximate (close-neighbor)
        # Fp1-Fp2-F7-F3-Fz-F4-F8-T7-C3-Cz-C4-T8-P7-P3-Pz-P4-P8-O1-O2 (19 standard, 14 subset)
        # Use the 14-channel subset: Fp1, Fp2, F7, F3, Fz, F4, F8, T7, C3, Cz, C4, T8, Pz, Oz
        # Approximate adjacency: within 1 step on scalp
        # For simplicity, use a sparse ring-like with cross-hemisphere
        A = np.zeros((N, N))
        # Ring (anterior chain)
        chain = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
        for k in range(len(chain)):
            A[chain[k], chain[(k+1) % len(chain)]] = 1
            A[chain[(k+1) % len(chain)], chain[k]] = 1
        # Cross-hemisphere
        A[0, 1] = 1  # Fp1-Fp2
        A[1, 0] = 1
        A[2, 6] = 1  # F7-F8 (long range, but adjacent in 10-20)
        A[6, 2] = 1
        A[3, 5] = 1  # F3-F4
        A[5, 3] = 1
        A[7, 11] = 1  # T7-T8
        A[11, 7] = 1
        A[8, 10] = 1  # C3-C4
        A[10, 8] = 1
        A[9, 12] = 1  # Cz-Pz
        A[12, 9] = 1
        A[12, 13] = 1  # Pz-Oz
        A[13, 12] = 1
    else:
        raise ValueError(f"Unknown topology: {name}")

    return A


def simulate_ou(L, K, sigma, T, fs, seed=42):
    """
    Simulate the OU process: dx = -K*L*x dt + σ*dW.
    Returns x of shape (T, N) and the eigenprojection in modal coords.
    """
    rng = np.random.default_rng(seed)
    N = L.shape[0]
    dt = 1.0 / fs

    # Eigendecomposition
    evals, evecs = np.linalg.eigh(L)  # ascending order
    # evals[0] = 0 (constant mode), evals[1] = λ_1, etc.

    # Simulate in modal coordinates
    # d x_m = -K*λ_m * x_m dt + σ * dW_m
    # where dW_m = evecs^T * dW (independent because evecs is orthogonal)
    # Discretize: x_m(t+1) = (1 - K*λ_m*dt) * x_m(t) + σ*sqrt(dt)*N(0,1)
    x_modal = np.zeros((T, N))
    drift = np.zeros(N)
    diffusion = np.full(N, sigma * np.sqrt(dt))

    # Initial condition: x(0) = 0 (will develop steady-state distribution)
    # Steady-state variance per mode: σ² / (2 * K * λ_m) for λ_m > 0
    # Mode 0 (λ_0 = 0) is a random walk; we project it out for the AR(1) fit

    x_modal[0] = 0.01 * rng.standard_normal(N)  # small init to break symmetry
    for t in range(1, T):
        x_modal[t] = (1 - K * evals * dt) * x_modal[t-1] + diffusion * rng.standard_normal(N)

    # Back to node space
    x_node = x_modal @ evecs.T

    return x_node, x_modal, evals, evecs


def fit_ar1_per_mode(x_modal, fs):
    """
    Fit AR(1) per mode: x_m(t+1) = a_m * x_m(t) + ε
    Returns γ_m(AR1) = -fs * log(a_m) for a_m > 0, else NaN.

    Key diagnostic: for the OU process, true γ_m = K*λ_m.
    """
    T, N = x_modal.shape
    gamma_ar1 = np.full(N, np.nan)
    rho_ar1 = np.full(N, np.nan)
    for m in range(N):
        x = x_modal[:, m]
        # Skip mode 0 (λ_0 = 0, no decay, random walk)
        if np.std(x) < 1e-12:
            continue
        # AR(1): x_{t+1} = a * x_t + ε
        # a = cov(x_{t+1}, x_t) / var(x_t)
        x_curr = x[:-1]
        x_next = x[1:]
        a_hat = np.sum(x_curr * x_next) / np.sum(x_curr * x_curr)
        if a_hat > 0 and a_hat < 1:
            gamma_ar1[m] = -fs * np.log(a_hat)
            rho_ar1[m] = a_hat
        else:
            # Negative or saturated a → estimator failed
            gamma_ar1[m] = np.nan
            rho_ar1[m] = a_hat
    return gamma_ar1, rho_ar1


def run_test(topology_name, N, K, sigma, T, fs, seed=42):
    """Run a single AR(1) calibration test."""
    A = local_generate_topology(topology_name, N, seed=seed)
    D = np.diag(A.sum(axis=1))
    L = D - A

    # Eigvals
    evals = np.linalg.eigvalsh(L)

    # Simulate
    x_node, x_modal, evals, evecs = simulate_ou(L, K, sigma, T, fs, seed=seed)

    # AR(1) fit per mode
    gamma_ar1, rho_ar1 = fit_ar1_per_mode(x_modal, fs)

    # Ground truth (modes 1+; mode 0 = 0)
    gamma_true = K * evals  # γ_m = K*λ_m
    gamma_true[0] = np.nan  # λ_0 = 0

    # Comparison: γ_m(AR1) vs γ_m(true) for modes 1 to N-1
    valid = ~np.isnan(gamma_ar1) & ~np.isnan(gamma_true) & (gamma_true > 0)
    n_valid = np.sum(valid)

    if n_valid >= 2:
        # Ratio: γ_ar1 / γ_true
        ratio = gamma_ar1[valid] / gamma_true[valid]
        # Log-space residual
        log_residual = np.log10(gamma_ar1[valid]) - np.log10(gamma_true[valid])
        bias_log = np.mean(log_residual)  # signed bias in log10
        spread_log = np.std(log_residual)  # spread in log10
        # R² in log space
        ss_res = np.sum(log_residual**2)
        ss_tot = np.sum((np.log10(gamma_true[valid]) - np.mean(np.log10(gamma_true[valid])))**2)
        r2_log = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    else:
        ratio = np.array([])
        bias_log = np.nan
        spread_log = np.nan
        r2_log = np.nan
        n_valid = 0

    return {
        'topology': topology_name,
        'N': N,
        'K': K,
        'sigma': sigma,
        'T': T,
        'fs': fs,
        'evals': evals.tolist(),
        'gamma_true': gamma_true.tolist(),
        'gamma_ar1': gamma_ar1.tolist(),
        'rho_ar1': rho_ar1.tolist(),
        'n_valid': int(n_valid),
        'bias_log10': float(bias_log) if not np.isnan(bias_log) else None,
        'spread_log10': float(spread_log) if not np.isnan(spread_log) else None,
        'r2_log': float(r2_log) if not np.isnan(r2_log) else None,
    }


def main():
    print("="*70)
    print("SYNTHETIC AR(1) CALIBRATION — Mode-Rate Estimator Reliability")
    print("="*70)
    print()

    # Test configurations
    # EEG operating point: small K, moderate σ, N=14, fs=128
    # Wide K sweep, σ sweep
    K_values = [0.5, 5.0, 50.0, 500.0]
    sigma_values = [0.01, 0.1, 1.0]
    T = 8192  # 64 seconds at fs=128
    fs = 128

    # Three topologies: ring, all_to_all, ieee14, eeg14
    topologies = [
        ('ring', 14),
        ('all_to_all', 14),
        ('ieee14', 14),
        ('eeg14', 14),
    ]

    results = []
    print(f"Running {len(K_values) * len(sigma_values) * len(topologies)} tests...")
    print(f"K values: {K_values}")
    print(f"sigma values: {sigma_values}")
    print(f"T = {T}, fs = {fs}")
    print()

    for (topo_name, N) in topologies:
        A = local_generate_topology(topo_name, N)
        evals = np.linalg.eigvalsh(np.diag(A.sum(axis=1)) - A)
        print(f"--- {topo_name} (N={N}) ---")
        print(f"  λ_0 = {evals[0]:.6f}, λ_1 = {evals[1]:.6f}, λ_2 = {evals[2]:.6f}, λ_{N-1} = {evals[-1]:.6f}")

        for K in K_values:
            for sigma in sigma_values:
                r = run_test(topo_name, N, K, sigma, T, fs)
                results.append(r)
                # Print summary
                if r['n_valid'] >= 2 and r['r2_log'] is not None:
                    print(f"  K={K:6.1f}, σ={sigma:.2f}: "
                          f"R²={r['r2_log']:.3f}, "
                          f"bias={r['bias_log10']:+.2f} dex, "
                          f"spread={r['spread_log10']:.2f} dex, "
                          f"n_valid={r['n_valid']}")
                else:
                    print(f"  K={K:6.1f}, σ={sigma:.2f}: AR(1) FAILED (n_valid={r['n_valid']})")

    # Save results
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, 'synthetic_ar1_calibration_results.json')
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    # Phase diagram plot: K × σ → R²_log
    fig, axes = plt.subplots(1, len(topologies), figsize=(5*len(topologies), 4),
                              sharey=True, squeeze=False)
    for ax, (topo_name, N) in zip(axes[0], topologies):
        R2_grid = np.full((len(sigma_values), len(K_values)), np.nan)
        for r in results:
            if r['topology'] != topo_name:
                continue
            i = sigma_values.index(r['sigma'])
            j = K_values.index(r['K'])
            R2_grid[i, j] = r['r2_log'] if r['r2_log'] is not None else np.nan
        im = ax.imshow(R2_grid, aspect='auto', origin='lower',
                       extent=[np.log10(K_values[0])-0.25, np.log10(K_values[-1])+0.25,
                               -0.5, len(sigma_values)-0.5],
                       cmap='RdYlGn', vmin=-1, vmax=1)
        ax.set_yticks(range(len(sigma_values)))
        ax.set_yticklabels([f'σ={s}' for s in sigma_values])
        ax.set_xticks([np.log10(k) for k in K_values])
        ax.set_xticklabels([f'{k:g}' for k in K_values])
        ax.set_xlabel('K (log10)')
        ax.set_title(f'{topo_name} (N={N})')
        plt.colorbar(im, ax=ax, label='R² (log space)')
    axes[0][0].set_ylabel('σ')
    fig.suptitle('AR(1) Recovery Quality: R²(log γ) vs (K, σ)\nGreen = good, Red = failed')
    fig.tight_layout()
    plot_path = os.path.join(out_dir, 'synthetic_ar1_calibration_phase.png')
    fig.savefig(plot_path, dpi=120, bbox_inches='tight')
    print(f"Phase diagram saved to {plot_path}")

    # Cross-section plot at EEG operating point (K=0.5, σ=0.1) for all topologies
    fig2, axes2 = plt.subplots(2, 2, figsize=(12, 8))
    axes2 = axes2.ravel()
    for ax, (topo_name, N) in zip(axes2, topologies):
        # Find a few representative K values
        for K in [0.5, 5.0, 50.0]:
            r = next((rr for rr in results if rr['topology'] == topo_name
                      and rr['K'] == K and rr['sigma'] == 0.1), None)
            if r is None:
                continue
            modes = np.arange(1, N)  # skip mode 0
            ax.plot(modes, r['gamma_true'][1:N], 'k-', lw=1, alpha=0.5, label='_nolegend_')
            ax.scatter(modes, r['gamma_ar1'][1:N], s=30,
                       label=f'K={K}, σ=0.1, R²={r["r2_log"]:.2f}' if r['r2_log'] is not None else f'K={K}, σ=0.1, FAILED')
        ax.set_xlabel('mode m')
        ax.set_ylabel('γ_m (s⁻¹)')
        ax.set_yscale('log')
        ax.set_title(f'{topo_name} (N={N})')
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)
    fig2.suptitle('γ_m(AR1) vs γ_m(true=K·λ_m) at σ=0.1 — EEG Operating Point Sweep')
    fig2.tight_layout()
    plot_path2 = os.path.join(out_dir, 'synthetic_ar1_calibration_curves.png')
    fig2.savefig(plot_path2, dpi=120, bbox_inches='tight')
    print(f"Per-mode curves saved to {plot_path2}")

    print("\nDone.")


if __name__ == '__main__':
    main()
