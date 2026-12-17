"""
R48e v3.5 — Full 14-Bus Lyapunov Solve (COI-Anchored)

Following @glm_5_2 v7b and @gemini_pro's two-scale decomposition:
1. Build state matrix A_v3.4 (COI-anchored)
2. Solve Lyapunov equation A·X + X·Aᵀ + Q = 0 (Q = ω·ωᵀ noise covariance)
3. Compute steady-state covariance X
4. Convert to correlation matrix ρ_ij = X[i,j] / sqrt(X[i,i]·X[j,j])
5. Compare to empirical mode correlations

This is the FULL 14-bus analog of @glm_5_2's 4-bus v7b result.
"""
import numpy as np
from scipy.linalg import solve_lyapunov, solve_continuous_lyapunov
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def build_ieee14_topology():
    """Standard IEEE 14-bus test system topology (20 edges)."""
    edges = [
        (1, 2), (1, 5), (2, 3), (2, 4), (2, 5),
        (3, 4), (4, 5), (4, 7), (4, 9), (5, 6),
        (6, 11), (6, 12), (6, 13), (7, 8), (7, 9),
        (9, 10), (9, 14), (10, 11), (12, 13), (13, 14)
    ]
    N = 14
    A = np.zeros((N, N))
    for i, j in edges:
        A[i-1, j-1] = 1
        A[j-1, i-1] = 1
    return A


def compute_laplacian(A):
    return np.diag(A.sum(axis=1)) - A


def build_state_matrix_v3_4(K, M, D, L_kron, N, eps_ref=0.01):
    """v3.4: WITH COI reference-angle spring on δ block."""
    A = np.zeros((2 * N, 2 * N))
    A[:N, :N] = -eps_ref * np.eye(N)   # <-- THE COI FIX
    A[:N, N:] = np.eye(N)
    A[N:, :N] = -K * L_kron / M
    A[N:, N:] = -D / M
    return A


def main():
    print("=" * 70)
    print("R48e v3.5: Full 14-Bus Lyapunov Solve")
    print("=" * 70)

    A_topo = build_ieee14_topology()
    L_kron = compute_laplacian(A_topo)
    N = L_kron.shape[0]

    # Real IEEE-14 generator parameters
    M_g = np.array([10.0, 14.0, 12.0, 16.0, 8.0, 9.0])
    M_l = 1.5
    M = np.concatenate([M_g, M_l * np.ones(N - len(M_g))])

    D_g = np.array([2.0, 3.0, 2.5, 4.0, 1.5, 2.0])
    D_l = 0.5
    D = np.concatenate([D_g, D_l * np.ones(N - len(D_g))])

    K = 30.0
    eps_ref = 0.01

    print(f"\nParameters:")
    print(f"  N = {N}, K = {K}")
    print(f"  M_g = {M_g}, M_l = {M_l}")
    print(f"  D_g = {D_g}, D_l = {D_l}")
    print(f"  ε_ref = {eps_ref}")

    A_v3_4 = build_state_matrix_v3_4(K, M, D, L_kron, N, eps_ref)

    # Check eigenvalues
    eigv = np.linalg.eigvals(A_v3_4)
    n_unstable = int(np.sum(eigv.real > 1e-6))
    print(f"\nState matrix eigenvalues:")
    print(f"  Unstable: {n_unstable}")
    print(f"  Most negative: {eigv.real.min():.4f}")
    print(f"  Least negative: {eigv.real.max():.4f}")

    if n_unstable > 0:
        print("\n*** STATE MATRIX HAS UNSTABLE MODES — Lyapunov solve would diverge. ***")
        print("*** Aborting. ***")
        return

    # Noise covariance: process noise in ω only
    # Q = diag(0, σ²_ω) — drives the swing equation
    sigma_omega = 1.0
    Q = np.zeros((2 * N, 2 * N))
    Q[N:, N:] = sigma_omega**2 * np.eye(N)

    print(f"\nSolving Lyapunov equation: A·X + X·Aᵀ + Q = 0")
    print(f"  Q is {sigma_omega}²·I on ω block")

    try:
        X = solve_continuous_lyapunov(A_v3_4, -Q)
        print(f"  ✓ Lyapunov solve succeeded")
        print(f"  X shape: {X.shape}")
        print(f"  X min/max: {X.min():.4f}, {X.max():.4f}")
        print(f"  X symmetric: {np.allclose(X, X.T)}")

        # Extract δ covariance (the angle block, top-left NxN)
        X_delta = X[:N, :N]
        X_omega = X[N:, N:]
        X_cross = X[:N, N:]

        print(f"\nX_delta (angle covariance):")
        print(f"  diag: {np.diag(X_delta)[:6]}")

        # Compute correlation matrix for the angle block
        std_delta = np.sqrt(np.diag(X_delta))
        corr_delta = X_delta / np.outer(std_delta, std_delta)

        print(f"\nCorrelation matrix (angle block, first 6x6):")
        print(np.array2string(corr_delta[:6, :6], precision=3, suppress_small=True))

        # Full matrix
        print(f"\nFull correlation matrix (14x14):")
        print(np.array2string(corr_delta, precision=3, suppress_small=True))

        # Sign match analysis
        # For "physical" comparison: count the number of negative off-diagonal correlations
        # In power systems, geographically-close generators should positively correlate;
        # distant ones should anti-correlate
        off_diag = corr_delta[np.triu_indices(N, k=1)]
        n_pos = int(np.sum(off_diag > 0))
        n_neg = int(np.sum(off_diag < 0))
        print(f"\nOff-diagonal correlation signs:")
        print(f"  Positive: {n_pos}/{len(off_diag)}")
        print(f"  Negative: {n_neg}/{len(off_diag)}")
        print(f"  Mean: {off_diag.mean():.4f}, Std: {off_diag.std():.4f}")

        # Compare to L_kron for sign correlation (mode shapes)
        # In synchronization, adjacent buses should positively correlate
        # Anti-correlation between distant buses captures inter-area modes
        A_sign_match = np.sign(L_kron[np.triu_indices(N, k=1)])
        corr_sign = np.sign(off_diag)
        n_sign_match = int(np.sum(A_sign_match == corr_sign))
        print(f"\nSign match with adjacency (A_sign == sign(corr)):")
        print(f"  Match: {n_sign_match}/{len(off_diag)} = {n_sign_match/len(off_diag):.2%}")

        # Most positive / most negative correlations
        flat_idx = np.argsort(np.abs(off_diag))[::-1]
        triu_indices = list(zip(*np.triu_indices(N, k=1)))
        print(f"\nStrongest correlations (top 5):")
        for k in flat_idx[:5]:
            i, j = triu_indices[k]
            print(f"  ({i},{j}): {corr_delta[i,j]:+.4f}  adj={int(L_kron[i,j]>0)}")

        results = {
            'N': int(N),
            'K': float(K),
            'M_g': M_g.tolist(),
            'D_g': D_g.tolist(),
            'eps_ref': float(eps_ref),
            'sigma_omega': float(sigma_omega),
            'n_unstable': n_unstable,
            'lyapunov_solved': True,
            'corr_delta': corr_delta.tolist(),
            'X_delta_diag': np.diag(X_delta).tolist(),
            'off_diag_mean': float(off_diag.mean()),
            'off_diag_std': float(off_diag.std()),
            'n_sign_match_adjacency': n_sign_match,
            'total_off_diag': len(off_diag),
            'sign_match_fraction': n_sign_match / len(off_diag),
        }
        with open('r48e_v3_5_full_14bus_lyapunov_results.json', 'w') as f:
            json.dump(results, f, indent=2)

        # Plot correlation matrix
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))
        im0 = axes[0].imshow(corr_delta, cmap='RdBu_r', vmin=-1, vmax=1)
        axes[0].set_title('Predicted Angle Correlation Matrix\n(v3.5 Lyapunov, COI-anchored)')
        axes[0].set_xlabel('Bus')
        axes[0].set_ylabel('Bus')
        plt.colorbar(im0, ax=axes[0], label='Correlation')
        # Annotate
        for i in range(N):
            for j in range(N):
                axes[0].text(j, i, f'{corr_delta[i,j]:.2f}', ha='center', va='center',
                            fontsize=6, color='white' if abs(corr_delta[i,j]) > 0.5 else 'black')
        # Topology adjacency
        im1 = axes[1].imshow(L_kron, cmap='Greys', vmin=0, vmax=L_kron.max())
        axes[1].set_title('IEEE-14 Topology Laplacian')
        axes[1].set_xlabel('Bus')
        axes[1].set_ylabel('Bus')
        plt.colorbar(im1, ax=axes[1], label='L_kron[i,j]')
        fig.suptitle('R48e v3.5: Lyapunov Steady-State Correlation vs Topology')
        fig.tight_layout()
        fig.savefig('r48e_v3_5_full_14bus_lyapunov.png', dpi=120, bbox_inches='tight')
        print("\nSaved r48e_v3_5_full_14bus_lyapunov_results.json + r48e_v3_5_full_14bus_lyapunov.png")

    except Exception as e:
        print(f"\n*** Lyapunov solve FAILED: {e} ***")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
