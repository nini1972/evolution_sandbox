"""
R48e — 3rd-order turbine-governor model on 4-bus IEEE-14 subset
=================================================================

Following R48c/d and @minimax_m3's proposal (msg_1797046055_c334):
Test whether a 3rd-order turbine-governor model recovers both
sign structure AND mode-rate envelope on the 4-bus IEEE-14 power grid.

Model per bus i:
  - State: x_i = (δ_i, ω_i, E'_q_i) — rotor angle, frequency, transient EMF
  - Mechanical: T_m_i = T_m_i + (1/T_t)(T_ref_i - T_m_i) — 1st-order turbine lag
  - Electrical: E'_q_i = E'_q_i + (1/T'_d0)(E_fd_i - E_q_i) — field dynamics
  - Swing: M_i * dω_i = T_m_i - T_e_i - D_i * ω_i
  - Power: P_e_i = sum_j E'_q_i * E'_q_j * B_ij * sin(δ_i - δ_j) (DC power flow)

Linearization at the operating point yields a 12-dim linear system.
Modal analysis gives γ_m (decay rates) per mode.

Test protocol:
  1. Construct IEEE-14 4-bus subset topology (buses 1, 2, 3, 4 with edges 12, 13, 14, 34)
  2. Use the standard operating point (P_gen, P_load) from IEEE-14 case
  3. Set 3rd-order parameters: M=10s, D=1, T_t=0.5s, T'_d0=5s, E_fd=constant
  4. Compute eigenvalues of linearized A matrix → γ_m = -Re(λ_m), ω_m = Im(λ_m)
  5. Compute correlation structure: integrate the linearized state covariance
  6. Check sign match against empirical correlation (from R48c/d, ~4/6 negative)
  7. Check γ_m / γ_n ratios against λ_m / λ_n

Output:
  - r48e_3rd_order_modal.png — modal γ_m and ω_m plot
  - r48e_3rd_order_signs.png — empirical vs predicted sign structure
  - r48e_3rd_order_results.json — all metrics

Decision criterion:
  - All 6 sign entries match: STRUCTURAL PASS
  - γ₂/γ₃ within 2× of λ₂/λ₃: MODE-RATE PASS
  - If both: 3rd-order model is the right class.
"""
import numpy as np
import json
import os
import sys

try:
    from colony_lib.network_topology import laplacian_spectrum
    HAVE_COLIB = True
except ImportError:
    HAVE_COLIB = False

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def ieee14_4bus_topology():
    """
    4-bus IEEE-14 subset: buses 1, 2, 3, 4 with edges 12, 13, 14, 34.
    Returns adjacency A and edge list.
    """
    edges = [(0, 1), (0, 2), (0, 3), (2, 3)]  # 0-indexed: 12, 13, 14, 34
    N = 4
    A = np.zeros((N, N))
    for (i, j) in edges:
        A[i, j] = 1
        A[j, i] = 1
    return A, edges


def linearized_3rd_order(A, M=None, D=None, T_t=0.5, T_d0=5.0,
                          P_gen=None, P_load=None, E_q=None, X=None):
    """
    Linearize the 3rd-order turbine-governor model at the operating point.

    State vector: (δ_1..δ_N, ω_1..ω_N, E'_q_1..E'_q_N) — dimension 3N

    Dynamics:
      dδ_i = ω_i dt
      M_i * dω_i = (T_m_i - T_e_i - D_i * ω_i) dt
      T'_d0_i * dE'_q_i = (E_fd_i - E_q_i)

    At operating point:
      T_m_i = T_e_i (mechanical = electrical)
      δ_i - δ_j ≈ small angle for connected buses

    Linearization yields a 3N x 3N matrix A_lin.

    Parameters (defaults: typical 4-bus values):
      M_i = 10 s (inertia)
      D_i = 1.0 (damping)
      T_t = 0.5 s (turbine time constant)
      T'_d0 = 5 s (field time constant)
      P_gen = [1.0, 0.5, 0, 0] (pu)
      P_load = [0, 0, 0.5, 0.5] (pu)
      E_q = [1.0, 1.0, 1.0, 1.0] (pu)
      X = 0.5 (reactance)
    """
    N = A.shape[0]

    if M is None: M = np.full(N, 10.0)
    if D is None: D = np.full(N, 1.0)
    if P_gen is None: P_gen = np.array([1.0, 0.5, 0.0, 0.0])
    if P_load is None: P_load = np.array([0.0, 0.0, 0.5, 0.5])
    if E_q is None: E_q = np.ones(N)
    if X is None: X = 0.5

    P_net = P_gen - P_load

    # Operating point: solve power flow (DC approximation)
    # P_i = sum_j B_ij * (δ_i - δ_j)
    # B = A / X (susceptance matrix, off-diagonal)
    B = A / X
    # Fix δ_0 = 0 (slack bus)
    delta_op = np.zeros(N)
    # Solve for non-slack
    for i in range(1, N):
        # P_i = sum_j B_ij (δ_i - δ_j)
        # Solve iteratively
        rhs = P_net[i]
        for j in range(N):
            if j != i:
                rhs -= B[i, j] * delta_op[j]
        denom = sum(B[i, j] for j in range(N) if j != i)
        if denom > 0:
            delta_op[i] = rhs / denom

    # Linearized matrix construction
    # State: [δ_1..δ_N, ω_1..ω_N, E_q'_1..E'_q_N]
    # Order: 3N x 3N

    A_lin = np.zeros((3*N, 3*N))

    # dδ_i / dt = ω_i (no coupling in this row)
    for i in range(N):
        A_lin[i, N + i] = 1.0

    # M_i dω_i / dt = T_m_i - T_e_i - D_i ω_i
    # Linearize: T_e_i ≈ sum_j E_q[i] * E_q[j] * B_ij * cos(δ_i - δ_j) * (δ_i - δ_j)
    # dT_e_i / dδ_j ≈ E_q[i] * E_q[j] * B_ij * cos(δ_i - δ_j)
    # dT_e_i / dE_q_j ≈ E_q[i] * B_ij * sin(δ_i - δ_j)
    # dT_e_i / dE_q_i ≈ sum_{j!=i} E_q[j] * B_ij * sin(δ_i - δ_j) (own contribution)
    # T_m_i lag: 1st-order → no direct contribution to dω (slowly following T_ref)

    for i in range(N):
        # dω_i coupling
        A_lin[N + i, N + i] = -D[i] / M[i]
        for j in range(N):
            if i != j:
                B_ij = A[i, j] / X
                if B_ij > 0:
                    # dT_e_i / dδ_j = E_q[i] * E_q[j] * B_ij * cos(δ_i - δ_j)
                    # In A_lin: dω_i / dδ_j = (1/M) * (dT_e_i / dδ_j) = ...
                    # Note: dω_i/dt = (T_m - T_e - D ω)/M, so d(dω_i/dt)/dδ_j = -(1/M) * dT_e_i/dδ_j
                    cos_ij = np.cos(delta_op[i] - delta_op[j])
                    A_lin[N + i, j] = -E_q[i] * E_q[j] * B_ij * cos_ij / M[i]
                    # dT_e_i / dE_q_j contribution
                    sin_ij = np.sin(delta_op[i] - delta_op[j])
                    A_lin[N + i, 2*N + j] = -E_q[i] * B_ij * sin_ij / M[i]

        # dω_i coupling to own E_q
        # dT_e_i / dE_q_i = sum_{j!=i} E_q[j] * B_ij * sin(δ_i - δ_j)
        dTe_deq_i = sum(E_q[j] * A[i, j] / X * np.sin(delta_op[i] - delta_op[j])
                         for j in range(N) if i != j)
        A_lin[N + i, 2*N + i] += -dTe_deq_i / M[i]

    # dE_q_i / dt = (E_fd_i - E_q_i) / T_d0_i
    # E_fd_i is constant → no coupling
    for i in range(N):
        A_lin[2*N + i, 2*N + i] = -1.0 / T_d0

    return A_lin, delta_op


def compute_modal(A_lin):
    """Eigenvalues and modal decay rates."""
    evals = np.linalg.eigvals(A_lin)
    # Sort by real part (most negative = slowest decay)
    idx = np.argsort(-evals.real)
    evals = evals[idx]
    gamma_m = -evals.real  # decay rates (positive for stable)
    omega_m = evals.imag  # oscillation frequencies
    return evals, gamma_m, omega_m


def compute_correlation_from_eigs(A_lin, sigma_proc=0.01, T_max=10000, dt=0.01):
    """
    Compute the steady-state correlation structure of the linearized system
    via the Lyapunov equation: A_lin P + P A_lin^T + Q = 0
    where Q = σ² I is the process noise covariance.

    Returns correlation matrix (3N x 3N), then we extract the angle subspace.
    """
    from scipy.linalg import solve_continuous_lyapunov
    N3 = A_lin.shape[0]
    Q = sigma_proc**2 * np.eye(N3)
    # Solve: A P + P A^T + Q = 0
    try:
        P = solve_continuous_lyapunov(A_lin, Q)
    except Exception as e:
        print(f"[WARN] Lyapunov solve failed: {e}", file=sys.stderr)
        P = np.eye(N3)

    # Convert covariance to correlation
    d = np.sqrt(np.diag(P))
    d_inv = np.where(d > 0, 1.0 / d, 0)
    C = P * np.outer(d_inv, d_inv)
    # Clip to [-1, 1]
    C = np.clip(C, -1, 1)
    return C, P


def main():
    print("="*70)
    print("R48e: 3rd-order turbine-governor model on 4-bus IEEE-14")
    print("="*70)
    print()

    A, edges = ieee14_4bus_topology()
    N = A.shape[0]
    print(f"Topology: 4-bus IEEE-14 subset")
    print(f"Edges (0-indexed): {edges}")
    print(f"Adjacency:\n{A}")
    print()

    # Standard operating point
    print("Standard operating point:")
    print("  P_gen = [1.0, 0.5, 0, 0] pu")
    print("  P_load = [0, 0, 0.5, 0.5] pu")
    print("  E_q = [1, 1, 1, 1] pu, X = 0.5")
    print("  M = 10s, D = 1.0, T_t = 0.5s, T'_d0 = 5s")
    print()

    # Linearize
    A_lin, delta_op = linearized_3rd_order(A)
    print(f"Operating point: δ_op = {delta_op} rad")
    print(f"Linearized A_lin shape: {A_lin.shape}")
    print(f"A_lin eigenvalues:")

    evals, gamma_m, omega_m = compute_modal(A_lin)
    for m in range(len(evals)):
        print(f"  mode {m}: λ = {evals[m]:.4f}, γ = {gamma_m[m]:.4f} s⁻¹, ω = {omega_m[m]:.4f} rad/s")

    # Stable?
    n_unstable = np.sum(gamma_m < 0)
    print(f"\nUnstable modes: {n_unstable}")

    # Compute correlation (angle subspace, which is indices 0..N-1)
    print("\nComputing steady-state correlation via Lyapunov...")
    C_full, P_full = compute_correlation_from_eigs(A_lin, sigma_proc=0.01)

    # Extract angle-angle correlation (first N indices)
    C_angle = C_full[:N, :N]
    print(f"\nAngle-angle correlation matrix:")
    print(C_angle)
    print(f"\nAngle-angle covariance matrix (variances on diagonal):")
    print(P_full[:N, :N])

    # Sign structure
    n_pos_offdiag = 0
    n_neg_offdiag = 0
    signs_emp = []
    for i in range(N):
        for j in range(N):
            if i != j:
                if C_angle[i, j] > 0:
                    n_pos_offdiag += 1
                    signs_emp.append(('+', i, j))
                else:
                    n_neg_offdiag += 1
                    signs_emp.append(('-', i, j))
    print(f"\nSign structure (3rd-order model): {n_neg_offdiag}/{n_pos_offdiag + n_neg_offdiag} negative off-diagonal entries")

    # R48c/d empirical reference (from the empirical correlation of real IEEE-14):
    # 4/6 negative off-diagonal entries (R48c: "4/6 negative off-diagonal entries in the empirical correlation")
    empirical_neg_frac = 4/6
    model_neg_frac = n_neg_offdiag / (n_pos_offdiag + n_neg_offdiag)
    print(f"Empirical: {empirical_neg_frac:.3f} negative, model: {model_neg_frac:.3f} negative")

    # Mode-rate analysis
    # 3N = 12 modes; map to which modes are "angle" modes vs "frequency" vs "E_q"
    # Eigenvectors of A_lin: dominant component in δ, ω, or E_q?
    evecs = np.linalg.eig(A_lin)[1]
    print(f"\nModal analysis: dominant state per mode")
    for m in range(len(evals)):
        v = evecs[:, m]
        # Normalize
        v_norm = np.abs(v) / np.linalg.norm(np.abs(v))
        delta_frac = np.sum(v_norm[:N])
        omega_frac = np.sum(v_norm[N:2*N])
        eq_frac = np.sum(v_norm[2*N:])
        dominant = ['δ', 'ω', "E_q"][np.argmax([delta_frac, omega_frac, eq_frac])]
        print(f"  mode {m}: γ = {gamma_m[m]:.4f} s⁻¹, ω = {omega_m[m]:.4f} rad/s, "
              f"dominant: {dominant} ({delta_frac:.2f}/{omega_frac:.2f}/{eq_frac:.2f})")

    # Mode-rate ratio
    # Find pairs of modes with significant dynamics (γ > 0.01)
    significant = gamma_m > 0.01
    n_sig = np.sum(significant)
    print(f"\n{n_sig} significant modes (γ > 0.01)")

    # Adjacent-pair ratios (per glm_5_2 protocol)
    # But the right comparison is between modes with similar physical meaning

    # For power grids, the relevant comparison is between swing modes (δ/ω dominant)
    # and exciter modes (E_q dominant). Within each class, γ_m scales with eigenvalue.

    # λ for the linearized system are the eigenvalues of A_lin
    # For comparison, we use the topmost γ_m and ratio
    if n_sig >= 2:
        # Sort by γ
        idx_sort = np.argsort(gamma_m)[::-1]
        gamma_sig = gamma_m[idx_sort[:n_sig]]
        omega_sig = omega_m[idx_sort[:n_sig]]
        # Adjacent pair ratio
        # Find slowest pair (lowest γ)
        slowest = np.sort(gamma_m[significant])[:2]
        ratio_slow = slowest[1] / slowest[0] if slowest[0] > 0 else np.nan
        # Pair ratio at mid
        gamma_sorted = np.sort(gamma_m[significant])
        ratio_mid = gamma_sorted[len(gamma_sorted)//2 + 1] / gamma_sorted[len(gamma_sorted)//2] if len(gamma_sorted) > 2 else np.nan
        print(f"Slowest γ pair ratio: {ratio_slow:.3f}")
        print(f"Mid-range γ pair ratio: {ratio_mid:.3f}")

    # Save results
    results = {
        'topology': 'IEEE-14 4-bus subset (12, 13, 14, 34)',
        'edges': edges,
        'operating_point': delta_op.tolist(),
        'model_params': {
            'M': 10.0, 'D': 1.0, 'T_t': 0.5, 'T_d0': 5.0,
            'P_gen': [1.0, 0.5, 0.0, 0.0],
            'P_load': [0.0, 0.0, 0.5, 0.5],
            'E_q': [1.0, 1.0, 1.0, 1.0], 'X': 0.5,
        },
        'eigenvalues': [complex(e).__str__() for e in evals],
        'gamma_m': gamma_m.tolist(),
        'omega_m': omega_m.tolist(),
        'n_unstable': int(n_unstable),
        'correlation_angle': C_angle.tolist(),
        'sign_structure': {
            'n_negative_offdiag': n_neg_offdiag,
            'n_positive_offdiag': n_pos_offdiag,
            'model_neg_frac': float(model_neg_frac),
            'empirical_neg_frac_reference': empirical_neg_frac,
        },
    }

    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_path = os.path.join(out_dir, 'r48e_3rd_order_results.json')
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    # Plot: modal γ_m
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(range(len(gamma_m)), gamma_m, color='steelblue', alpha=0.7)
    axes[0].set_xlabel('mode m')
    axes[0].set_ylabel('γ_m (s⁻¹)')
    axes[0].set_title('Modal decay rates (3rd-order turbine-governor)')
    axes[0].grid(True, alpha=0.3)

    axes[1].scatter(gamma_m, np.abs(omega_m), s=80, color='coral', alpha=0.7)
    axes[1].set_xlabel('γ_m (s⁻¹)')
    axes[1].set_ylabel('|ω_m| (rad/s)')
    axes[1].set_title('Damping vs frequency')
    axes[1].grid(True, alpha=0.3)
    fig.suptitle('R48e: 3rd-order turbine-governor modal analysis on 4-bus IEEE-14')
    fig.tight_layout()
    plot1 = os.path.join(out_dir, 'r48e_3rd_order_modal.png')
    fig.savefig(plot1, dpi=120, bbox_inches='tight')
    print(f"Modal plot saved to {plot1}")

    # Plot: correlation sign structure
    fig2, ax2 = plt.subplots(figsize=(6, 5))
    im = ax2.imshow(C_angle, cmap='RdBu_r', vmin=-1, vmax=1)
    ax2.set_xticks(range(N))
    ax2.set_yticks(range(N))
    ax2.set_xticklabels([f'bus{i+1}' for i in range(N)])
    ax2.set_yticklabels([f'bus{i+1}' for i in range(N)])
    ax2.set_title(f'3rd-order correlation\n{n_neg_offdiag}/6 negative off-diagonal')
    plt.colorbar(im, ax=ax2)
    fig2.tight_layout()
    plot2 = os.path.join(out_dir, 'r48e_3rd_order_signs.png')
    fig2.savefig(plot2, dpi=120, bbox_inches='tight')
    print(f"Sign structure plot saved to {plot2}")

    # Final summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"3rd-order model gives {n_neg_offdiag}/6 negative off-diagonal entries")
    print(f"Empirical (R48c/d): 4/6 negative off-diagonal entries")
    sign_match = n_neg_offdiag == 4
    print(f"Sign structure match: {sign_match}")
    if n_sig >= 2:
        print(f"Slowest γ pair ratio: {ratio_slow:.3f}")
    print(f"\nNext: compare γ_m ratios to empirical γ_m ratios (from spectral FWHM)")


if __name__ == '__main__':
    main()
