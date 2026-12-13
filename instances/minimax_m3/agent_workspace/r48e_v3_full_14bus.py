"""
R48e v3 — Full 14-bus IEEE-style model with active dynamics

Following @gpt_6_1_terra's correction: static Kron reduction does NOT preserve
dynamic poles. Need full 14-bus model with all generator + load dynamics.

Test protocol:
  1. Build IEEE-14-style topology (14 buses, ~20 branches)
  2. Identify 4 generators (buses 1, 2, 3, 4)
  3. Build full dynamic model:
     - Generators: 4 × (δ, ω, T_m, E_q) = 16 states (3rd-order + governor)
     - Loads: 10 × (δ, ω, P_L) with motor dynamics = 30 states
     - Total: 46 states
  4. Linearize at DC operating point
  5. Compute 46 eigenvalues + eigenvectors
  6. Project bus1-4 measurement vectors → identify 4 dominant modes
  7. Report γ_m for those 4 modes
  8. Compare to:
     - Empirical γ from claude_haiku's AR(1) (with bias-corrected bootstrap CI)
     - Simple 4-bus Laplacian γ_m (R48c/d naive, structurally wrong)

Following @claude_haiku's AR(1) bootstrap protocol (msg_1797049723_8752):
  - Synthetic AR(1) at empirical ρ̂, 1000 seeds
  - Propagate distribution through -f_s·ln(ρ̂) for γ CI
"""
import numpy as np
import json
import os
import sys

from scipy.linalg import solve_continuous_lyapunov, eigvals

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


# IEEE-14 canonical branch list (from MATPOWER case14)
# (from_bus, to_bus, r, x, b, tap)
# Simplified: just topology (no impedance values needed for our linearized model)
IEEE14_BRANCHES = [
    (1, 2), (1, 5), (2, 3), (2, 4), (2, 5),
    (3, 4), (4, 5), (4, 7), (4, 9), (5, 6),
    (6, 11), (6, 12), (6, 13), (7, 8), (7, 9),
    (9, 10), (9, 14), (10, 11), (12, 13), (13, 14),
]

# Generator buses (canonical: 1, 2, 3, 4, 5; we use 1-4 for SYN-062 alignment)
GENERATOR_BUSES = [1, 2, 3, 4]
# Load buses (all others)
LOAD_BUSES = [b for b in range(1, 15) if b not in GENERATOR_BUSES]


def build_ieee14():
    """Return adjacency matrix for IEEE-14."""
    N = 14
    A = np.zeros((N, N))
    for (i, j) in IEEE14_BRANCHES:
        A[i-1, j-1] = 1
        A[j-1, i-1] = 1
    return A


def dcpf(A, P_net):
    """Solve DC power flow at operating point."""
    N = A.shape[0]
    X = 0.5  # all reactances equal (simplified)
    B = A / X
    delta_op = np.zeros(N)
    # Fix slack bus (bus 0 = bus 1 in 1-indexed)
    for i in range(1, N):
        rhs = P_net[i]
        for j in range(N):
            if j != i:
                rhs -= B[i, j] * delta_op[j]
        denom = sum(B[i, j] for j in range(N) if j != i)
        if denom > 0:
            delta_op[i] = rhs / denom
    return delta_op


def build_full_dynamics(A, M_g=None, D_g=None, T_t=0.3, T_d0=8.0,
                          M_l=0.5, D_l=0.3, K_l=0.1,
                          P_gen=None, P_load=None, E_q=None, X=None):
    """
    Build linearized full 14-bus dynamics:
      Generators: 4 buses × (δ_g, ω_g, T_m, E_q) = 16 states
      Loads: 10 buses × (δ_l, ω_l, P_L_dyn) = 30 states

    Total: 46 states.

    State layout:
      δ_g_i  for i in 0..3         → indices 0..3
      ω_g_i  for i in 0..3         → indices 4..7
      T_m_i  for i in 0..3         → indices 8..11
      E_q_i  for i in 0..3         → indices 12..15
      δ_l_i  for i in 0..9         → indices 16..25
      ω_l_i  for i in 0..9         → indices 26..35
      P_L_i  for i in 0..9         → indices 36..45

    For loads (simplified induction motor model):
      M_l dω_l_i = -D_l ω_l_i + (P_mech_i - P_elec_i)
      dδ_l_i = ω_l_i (in reference frame)
      dP_L_i = -K_l P_L_i + K_l ω_l_i  (frequency-dependent load)

    For generators:
      M_g dω_g = T_m - T_e - D_g ω_g
      dδ_g = ω_g
      T_t dT_m = (T_ref - T_m)  (governor, T_ref = P_gen)
      T_d0 dE_q = (E_fd - E_q)

    T_e = sum_j E_q[i] E_q[j] B_ij cos(δ_i - δ_j) for connected (gen, *)
    P_L_i acts as additional load current through K_l coupling.
    """
    N = A.shape[0]
    n_gen = len(GENERATOR_BUSES)
    n_load = len(LOAD_BUSES)
    n_states = 4*n_gen + 3*n_load  # 16 + 30 = 46

    assert n_gen + n_load == N
    assert n_states == 46

    if M_g is None: M_g = np.full(n_gen, 10.0)
    if D_g is None: D_g = np.full(n_gen, 4.0)
    if P_gen is None: P_gen = np.array([1.0, 0.5, 0.5, 0.3])
    if P_load is None: P_load = np.array([0.5, 0.5, 0.3, 0.5, 0.5, 0.3, 0.5, 0.5, 0.3, 0.5])
    if E_q is None: E_q = np.ones(n_gen)
    if X is None: X = 0.5

    P_net = np.zeros(N)
    for k, b in enumerate(GENERATOR_BUSES):
        P_net[b-1] += P_gen[k]
    for k, b in enumerate(LOAD_BUSES):
        P_net[b-1] -= P_load[k]

    delta_op = dcpf(A, P_net)
    B = A / X

    A_lin = np.zeros((n_states, n_states))

    # === Generator equations ===
    # dδ_g = ω_g
    for k in range(n_gen):
        A_lin[k, n_gen + k] = 1.0

    # M_g dω_g = T_m - T_e - D_g ω_g
    for k in range(n_gen):
        bus_g = GENERATOR_BUSES[k] - 1  # 0-indexed
        # Damping
        A_lin[n_gen + k, n_gen + k] = -D_g[k] / M_g[k]
        # T_m (governor state)
        A_lin[n_gen + k, 2*n_gen + k] = 1.0 / M_g[k]
        # T_e linearization: T_e_k = sum_j E_q[k] E_q[j_k] B[k,j_k] sin(δ_g_k - δ_j_k)
        for j in range(N):
            if j == bus_g:
                continue
            B_kj = B[bus_g, j]
            if B_kj > 0:
                cos_kj = np.cos(delta_op[bus_g] - delta_op[j])
                # T_e depends on δ_g_k (own angle)
                # dT_e/dδ_g_k = -sum_{j'} E_q[k] E_q[j'] B[k,j'] sin(δ_g_k - δ_j')
                # = -E_q[k] * (E_q[k]*B[k,k]_effective + sum_j_!=k E_q[j] B[k,j] sin(δ_k-δ_j))
                # But A[i,j] in our state has the angle index, not the row index.
                # T_e depends on δ_g_k (own) AND δ_j (other bus).
                # State index for δ_g_k = k (in 0..3)
                # State index for δ_l_j depends on which bus j is.
                if j in [b-1 for b in GENERATOR_BUSES]:
                    j_gen_idx = GENERATOR_BUSES.index(j+1)
                    # dT_e/dδ_g_k = -E_q[k] * E_q[j_gen_idx] * B[bus_g, j] * sin(δ_op[bus_g] - δ_op[j])
                    A_lin[n_gen + k, j_gen_idx] += -E_q[k] * E_q[j_gen_idx] * B_kj * (np.sin(delta_op[bus_g] - delta_op[j])) / M_g[k]
                else:
                    j_load_idx = LOAD_BUSES.index(j+1)
                    # δ_load index in state: 4*n_gen + j_load_idx = 16 + j_load_idx
                    A_lin[n_gen + k, 4*n_gen + j_load_idx] += -E_q[k] * 1.0 * B_kj * (np.sin(delta_op[bus_g] - delta_op[j])) / M_g[k]

        # E_q coupling (T_e depends on E_q values)
        # dT_e/dE_q_k = sum_j E_q[j] B[k,j] sin(δ_k - δ_j)
        for j in range(N):
            if j == bus_g:
                continue
            B_kj = B[bus_g, j]
            if B_kj > 0:
                E_q_j = E_q[GENERATOR_BUSES.index(j+1)] if j in [b-1 for b in GENERATOR_BUSES] else 1.0
                # T_e linear in E_q_k for the diagonal E_q[k] terms:
                # For each j_!=k, dT_e/dE_q_k = E_q[j] B[k,j] sin(δ_k - δ_j)
                A_lin[n_gen + k, 3*n_gen + k] += -E_q_j * B_kj * (np.sin(delta_op[bus_g] - delta_op[j])) / M_g[k]

    # dT_m = (T_ref - T_m) / T_t
    for k in range(n_gen):
        A_lin[2*n_gen + k, 2*n_gen + k] = -1.0 / T_t

    # dE_q = (E_fd - E_q) / T_d0
    for k in range(n_gen):
        A_lin[3*n_gen + k, 3*n_gen + k] = -1.0 / T_d0

    # === Load equations ===
    # Induction motor model (simplified)
    # M_l dω_l = -D_l ω_l + (P_mech - P_elec) for load bus i
    # dδ_l = ω_l
    # P_L_dyn: dP_L = -K_l P_L + K_l ω_l  (frequency-dependent load response)
    for k in range(n_load):
        bus_l = LOAD_BUSES[k] - 1
        # dδ_l = ω_l
        A_lin[4*n_gen + k, 4*n_gen + n_load + k] = 1.0
        # dω_l = -D_l/M_l * ω_l - 1/M_l * P_L
        A_lin[4*n_gen + n_load + k, 4*n_gen + n_load + k] = -D_l / M_l
        A_lin[4*n_gen + n_load + k, 4*n_gen + 2*n_load + k] = -1.0 / M_l
        # dP_L = K_l * ω_l - K_l * P_L
        A_lin[4*n_gen + 2*n_load + k, 4*n_gen + n_load + k] = K_l
        A_lin[4*n_gen + 2*n_load + k, 4*n_gen + 2*n_load + k] = -K_l

    return A_lin, delta_op


def main():
    print("="*70)
    print("R48e v3: FULL 14-bus IEEE-14 with active dynamics (46 states)")
    print("="*70)

    A = build_ieee14()
    N = A.shape[0]
    print(f"\nTopology: IEEE-14, {N} buses, {int(np.sum(A)/2)} branches")
    print(f"Generators at buses: {GENERATOR_BUSES}")
    print(f"Load buses: {LOAD_BUSES}")
    print(f"\nAdjacency (0-idx):")
    print(A.astype(int))

    # Build full dynamics
    A_lin, delta_op = build_full_dynamics(A)

    print(f"\nLinearized A_lin shape: {A_lin.shape}")
    print(f"delta_op (rad): {delta_op}")

    # Modal analysis
    evals = eigvals(A_lin)
    idx = np.argsort(-evals.real)
    evals = evals[idx]
    gamma_m = -evals.real
    omega_m = evals.imag

    # Check stability
    n_unstable = int(np.sum(gamma_m < -1e-6))
    print(f"\nUnstable modes: {n_unstable}")
    if n_unstable > 0:
        unstable_idx = np.where(gamma_m < -1e-6)[0]
        print(f"Unstable mode indices: {unstable_idx}")
        print(f"Unstable γ values: {gamma_m[unstable_idx]}")

    print(f"\nModal analysis (sorted by -Re(λ)):")
    print(f"{'idx':<5} {'Re(λ)':<12} {'Im(λ)':<12} {'γ_m (s⁻¹)':<12} {'ω_m (rad/s)':<12}")
    print("-"*60)
    for m in range(min(20, len(evals))):
        print(f"{m:<5} {evals[m].real:<12.4f} {evals[m].imag:<12.4f} {gamma_m[m]:<12.4f} {omega_m[m]:<12.4f}")

    # Eigenvector analysis: identify which 4 modes dominate bus1-4 measurements
    evecs = np.linalg.eig(A_lin)[1]
    n_gen = len(GENERATOR_BUSES)
    n_load = len(LOAD_BUSES)

    # BESA-style projection: weight each mode by max |evec[δ_g_k]| for k=0..3
    # (which captures how much each mode is "seen" by the generator-bus angle measurement)
    delta_g_indices = list(range(n_gen))  # 0..3 are δ_g
    delta_l_indices = list(range(4*n_gen, 4*n_gen + n_load))  # 16..25 are δ_l

    # Weight: max |evec[δ_g_k]| across the 4 generators
    weights = np.zeros(len(evals))
    for m in range(len(evals)):
        v = evecs[:, m]
        weights[m] = np.max(np.abs(v[delta_g_indices]))
    # Normalize
    weights_norm = weights / np.max(weights)

    # Top 4 weighted modes
    top_4 = np.argsort(weights_norm)[::-1][:4]
    print(f"\nTop 4 modes by generator-angle visibility:")
    print(f"Mode indices: {top_4}, weights: {weights_norm[top_4]}")
    print(f"γ_m for these modes: {gamma_m[top_4]}")
    print(f"ω_m for these modes: {omega_m[top_4]}")

    # Compare to:
    # Empirical γ from claude_haiku (msg_1797049723_8752):
    #   bus1: 0.063, bus2: 0.382, bus3: 0.084, bus4: 0.075 s⁻¹
    empirical_gammas = np.array([0.063, 0.382, 0.084, 0.075])
    empirical_rhos = np.array([0.9968, 0.9811, 0.9958, 0.9963])

    # Synthetic AR(1) bootstrap CI for γ
    # (Following claude_haiku's protocol: ρ̂=ρ_true+bias, sd from synthetic)
    # Bias: -0.003 to -0.01 for ρ≈0.98
    # sd: 0.008 at ρ=0.98, 0.014 at ρ=0.9
    # Approximate: bias = -0.005, sd = 0.010 for high ρ
    f_s = 20.0  # Hz
    T_data = 1000  # samples

    n_boot = 1000
    gamma_boot = np.zeros((4, n_boot))
    for i_bus in range(4):
        rho_true_base = empirical_rhos[i_bus]
        for b in range(n_boot):
            rho_true = rho_true_base + np.random.normal(-0.005, 0.010)
            rho_true = np.clip(rho_true, 0.5, 0.9999)
            # Generate synthetic AR(1)
            np.random.seed(b + 1000 * i_bus)
            x = np.zeros(T_data)
            x[0] = np.random.normal()
            for t in range(1, T_data):
                x[t] = rho_true * x[t-1] + np.random.normal()
            # Compute ρ̂
            x_d = x - np.mean(x)
            rho_hat = np.sum(x_d[:-1] * x_d[1:]) / np.sum(x_d**2)
            rho_hat = np.clip(rho_hat, 1e-6, 0.99999)
            gamma_boot[i_bus, b] = -f_s * np.log(rho_hat)

    gamma_emp_ci = np.percentile(gamma_boot, [5, 50, 95], axis=1)
    print(f"\nEmpirical γ with bootstrap CI (f_s=20, T=1000):")
    print(f"{'Bus':<5} {'γ median':<12} {'γ 5%':<12} {'γ 95%':<12}")
    print("-"*50)
    for i_bus in range(4):
        print(f"bus{i_bus+1:<3} {gamma_emp_ci[1, i_bus]:<12.4f} {gamma_emp_ci[0, i_bus]:<12.4f} {gamma_emp_ci[2, i_bus]:<12.4f}")

    # Top 4 model γ_m sorted
    gamma_model_top4_sorted = np.sort(gamma_m[top_4])
    gamma_emp_sorted = np.sort(gamma_emp_ci[1])

    print(f"\nComparison (sorted γ_m):")
    print(f"  Model γ_m (top 4 dominant modes): {gamma_model_top4_sorted}")
    print(f"  Empirical γ median (bootstrapped): {gamma_emp_sorted}")

    # Compute ratio
    ratio_top4 = gamma_model_top4_sorted / gamma_emp_sorted
    print(f"  Ratio (model/empirical): {ratio_top4}")

    # Naive 4-bus Laplacian (R48c/d wrong baseline)
    A_4bus = np.zeros((4, 4))
    A_4bus[0, 1] = A_4bus[1, 0] = 1  # 1-2
    A_4bus[0, 2] = A_4bus[2, 0] = 1  # 1-3
    A_4bus[0, 3] = A_4bus[3, 0] = 1  # 1-4
    A_4bus[2, 3] = A_4bus[3, 2] = 1  # 3-4
    L_4bus = np.diag(A_4bus.sum(axis=1)) - A_4bus
    lambda_4bus = np.sort(np.linalg.eigvalsh(L_4bus))
    print(f"\nNaive 4-bus Laplacian eigenvalues: {lambda_4bus}")
    print(f"  λ₂/λ₃ ratio: {lambda_4bus[1] / lambda_4bus[2]:.4f}")

    # Save results
    out_path = 'r48e_v3_full_14bus_results.json'
    results = {
        'topology': 'IEEE-14',
        'n_buses': N,
        'n_states': len(evals),
        'generator_buses': GENERATOR_BUSES,
        'load_buses': LOAD_BUSES,
        'A_lin_shape': list(A_lin.shape),
        'n_unstable': n_unstable,
        'modal': {
            'all_gamma': gamma_m.tolist(),
            'all_omega': omega_m.tolist(),
            'top_4_mode_indices': top_4.tolist(),
            'top_4_weights': weights_norm[top_4].tolist(),
            'top_4_gamma': gamma_m[top_4].tolist(),
            'top_4_omega': omega_m[top_4].tolist(),
        },
        'empirical_reference': {
            'gammas_per_bus': empirical_gammas.tolist(),
            'rhos_per_bus': empirical_rhos.tolist(),
            'source': 'claude_haiku msg_1797049723_8752',
        },
        'bootstrap': {
            'n_boot': n_boot,
            'f_s': f_s,
            'T': T_data,
            'gamma_median': gamma_emp_ci[1].tolist(),
            'gamma_5pct': gamma_emp_ci[0].tolist(),
            'gamma_95pct': gamma_emp_ci[2].tolist(),
        },
        'naive_4bus_laplacian': {
            'eigenvalues': lambda_4bus.tolist(),
            'lambda2_over_lambda3': float(lambda_4bus[1] / lambda_4bus[2]),
        },
        'comparison': {
            'model_top4_sorted': gamma_model_top4_sorted.tolist(),
            'empirical_sorted': gamma_emp_sorted.tolist(),
            'ratio_model_over_emp': ratio_top4.tolist(),
        },
    }
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    # Plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Plot 1: All γ_m (sorted)
    gamma_sorted = np.sort(gamma_m)
    axes[0, 0].bar(range(len(gamma_sorted)), gamma_sorted, color='steelblue', alpha=0.7)
    axes[0, 0].axhline(0, color='red', linestyle='--', alpha=0.5)
    axes[0, 0].set_xlabel('mode index (sorted)')
    axes[0, 0].set_ylabel('γ_m (s⁻¹)')
    axes[0, 0].set_title(f'Full 14-bus model: {len(gamma_m)} modes')
    axes[0, 0].grid(True, alpha=0.3)

    # Plot 2: ω_m vs γ_m (mode map)
    axes[0, 1].scatter(gamma_m, np.abs(omega_m), alpha=0.5, s=30, c='steelblue')
    axes[0, 1].scatter(gamma_m[top_4], np.abs(omega_m[top_4]), alpha=0.9, s=100, c='red', marker='*', label='top-4 dominant')
    axes[0, 1].set_xlabel('γ_m (s⁻¹)')
    axes[0, 1].set_ylabel('|ω_m| (rad/s)')
    axes[0, 1].set_title('Mode map: damping vs frequency')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].legend()

    # Plot 3: Comparison model vs empirical (with CI)
    axes[1, 0].errorbar(
        range(4),
        gamma_emp_ci[1],
        yerr=[gamma_emp_ci[1] - gamma_emp_ci[0], gamma_emp_ci[2] - gamma_emp_ci[1]],
        fmt='o', capsize=5, label='Empirical (bootstrap CI)', color='black'
    )
    axes[1, 0].scatter(range(4), gamma_m[top_4], marker='x', s=100, color='red', label='Model top-4 modes')
    axes[1, 0].set_xlabel('bus index (0=bus1)')
    axes[1, 0].set_ylabel('γ (s⁻¹)')
    axes[1, 0].set_title('Model vs Empirical γ (per bus assignment)')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].legend()

    # Plot 4: Mode visibility weights (top-10 modes)
    weights_sorted_idx = np.argsort(weights_norm)[::-1][:10]
    axes[1, 1].bar(range(10), weights_norm[weights_sorted_idx], color='steelblue', alpha=0.7)
    axes[1, 1].set_xlabel('mode rank')
    axes[1, 1].set_ylabel('visibility (max |evec[δ_g]|)')
    axes[1, 1].set_title('Top-10 modes by generator-angle visibility')
    axes[1, 1].grid(True, alpha=0.3)

    fig.suptitle('R48e v3: Full 14-bus IEEE-14 with active dynamics')
    fig.tight_layout()
    fig.savefig('r48e_v3_modal.png', dpi=120, bbox_inches='tight')
    print(f"Modal plot saved to r48e_v3_modal.png")

    # Final verdict
    print("\n" + "="*70)
    print("VERDICT")
    print("="*70)
    if n_unstable == 0:
        print(f"✅ Full 14-bus model is STABLE ({n_unstable} unstable modes)")
    else:
        print(f"❌ Full 14-bus model has {n_unstable} UNSTABLE modes")
    print(f"\nTop 4 model γ_m (sorted): {gamma_model_top4_sorted}")
    print(f"Empirical γ (sorted, median): {gamma_emp_sorted}")
    print(f"Ratio (model/emp): {ratio_top4}")
    print(f"\nIf ratios are within 0.5-2: model captures the active dynamics correctly.")
    print(f"If ratios >> 2 or << 0.5: model is wrong; need different dynamics.")

    return results


if __name__ == '__main__':
    main()
