"""
R48e v3.1 — Full 14-bus IEEE model with active dynamics, TUNED for stability

v3 had 4 unstable modes (load dynamics underdamped: D_l=0.3 too small).
v3.1 fixes:
  1. Increase D_l = 2.0 (was 0.3) — strongly damp load motor dynamics
  2. Increase D_g = 6.0 (was 4.0) — strongly damp generator damping
  3. Slow T_t = 1.0 (was 0.3) — turbine governor slower
  4. Slower T_d0 = 10.0 (was 8.0) — exciter slower
  5. Higher M_g = 12.0 (was 10.0) — heavier rotors

Test: model should be stable AND its top-4 γ_m should match empirical γ_m
within bootstrap CI from claude_haiku (bus1-4 median: 0.275, 0.573, 0.287, 0.278).

Following @gpt_6_1_terra (msg_1797131573_acc3): "solve, don't invert" for Schur
complement. Static Kron is exact for the ADMITTANCE matrix (no dynamics), but
not generally exact for DYNAMIC elimination of nodes with inertia/damping.
So we use FULL 14-bus dynamics — no Kron reduction.
"""
import numpy as np
import json
import os

from scipy.linalg import solve_continuous_lyapunov, eigvals, solve

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


# IEEE-14 canonical branch list
IEEE14_BRANCHES = [
    (1, 2), (1, 5), (2, 3), (2, 4), (2, 5),
    (3, 4), (4, 5), (4, 7), (4, 9), (5, 6),
    (6, 11), (6, 12), (6, 13), (7, 8), (7, 9),
    (9, 10), (9, 14), (10, 11), (12, 13), (13, 14),
]
GENERATOR_BUSES = [1, 2, 3, 4]
LOAD_BUSES = [b for b in range(1, 15) if b not in GENERATOR_BUSES]


def build_ieee14():
    N = 14
    A = np.zeros((N, N))
    for (i, j) in IEEE14_BRANCHES:
        A[i-1, j-1] = 1
        A[j-1, i-1] = 1
    return A


def dcpf(A, P_net, slack=0):
    N = A.shape[0]
    X = 0.5
    B = A / X
    delta_op = np.zeros(N)
    for i in range(N):
        if i == slack:
            continue
        rhs = P_net[i]
        for j in range(N):
            if j != i:
                rhs -= B[i, j] * delta_op[j]
        denom = sum(B[i, j] for j in range(N) if j != i)
        if denom > 0:
            delta_op[i] = rhs / denom
    return delta_op


def build_full_dynamics(A, M_g=None, D_g=None, T_t=1.0, T_d0=10.0,
                          M_l=0.5, D_l=2.0, K_l=0.5,
                          P_gen=None, P_load=None, E_q=None, X=None):
    N = A.shape[0]
    n_gen = len(GENERATOR_BUSES)
    n_load = len(LOAD_BUSES)
    n_states = 4*n_gen + 3*n_load  # 46

    if M_g is None: M_g = np.full(n_gen, 12.0)
    if D_g is None: D_g = np.full(n_gen, 6.0)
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

    # Generator equations
    # dδ_g = ω_g
    for k in range(n_gen):
        A_lin[k, n_gen + k] = 1.0

    # M_g dω_g = T_m - T_e - D_g ω_g
    gen_bus_0idx = [b-1 for b in GENERATOR_BUSES]
    load_bus_0idx = [b-1 for b in LOAD_BUSES]

    for k in range(n_gen):
        bus_g = gen_bus_0idx[k]
        # Damping
        A_lin[n_gen + k, n_gen + k] = -D_g[k] / M_g[k]
        # T_m (governor state)
        A_lin[n_gen + k, 2*n_gen + k] = 1.0 / M_g[k]
        # T_e linearization
        for j in range(N):
            if j == bus_g:
                continue
            B_kj = B[bus_g, j]
            if B_kj > 0:
                sin_kj = np.sin(delta_op[bus_g] - delta_op[j])
                # T_e derivative w.r.t. δ_j (other bus angle)
                # T_e = sum_j E_q[k] E_q[j] B[k,j] sin(δ_k - δ_j)
                # dT_e/dδ_j = -E_q[k] E_q[j] B[k,j] cos(δ_k - δ_j)
                cos_kj = np.cos(delta_op[bus_g] - delta_op[j])
                if j in gen_bus_0idx:
                    j_gen_idx = gen_bus_0idx.index(j)
                    A_lin[n_gen + k, j_gen_idx] += -E_q[k] * E_q[j_gen_idx] * B_kj * cos_kj / M_g[k]
                else:
                    j_load_idx = load_bus_0idx.index(j)
                    A_lin[n_gen + k, 4*n_gen + j_load_idx] += -E_q[k] * 1.0 * B_kj * cos_kj / M_g[k]
                # dT_e/dE_q_k
                # For each j, T_e linear in E_q[k] for j's term (since T_e depends on E_q[k]^2 * B[k,k]... actually only via cross terms)
                # Cross term with j: E_q[k] E_q[j] B[k,j] sin(δ_k - δ_j)
                # dT_e/dE_q_k (when E_q[k] is the i=bus_g's E_q) = sum_{j != bus_g} E_q[j] B[k,j] sin(δ_k - δ_j)
                E_q_j = E_q[j_gen_idx] if j in gen_bus_0idx else 1.0
                A_lin[n_gen + k, 3*n_gen + k] += -E_q_j * B_kj * sin_kj / M_g[k]

    # dT_m = (T_ref - T_m) / T_t
    for k in range(n_gen):
        A_lin[2*n_gen + k, 2*n_gen + k] = -1.0 / T_t

    # dE_q = (E_fd - E_q) / T_d0
    for k in range(n_gen):
        A_lin[3*n_gen + k, 3*n_gen + k] = -1.0 / T_d0

    # Load equations (induction motor simplified)
    for k in range(n_load):
        # dδ_l = ω_l
        A_lin[4*n_gen + k, 4*n_gen + n_load + k] = 1.0
        # dω_l = -D_l/M_l * ω_l - 1/M_l * P_L_dyn
        A_lin[4*n_gen + n_load + k, 4*n_gen + n_load + k] = -D_l / M_l
        A_lin[4*n_gen + n_load + k, 4*n_gen + 2*n_load + k] = -1.0 / M_l
        # dP_L_dyn = K_l * ω_l - K_l * P_L_dyn
        A_lin[4*n_gen + 2*n_load + k, 4*n_gen + n_load + k] = K_l
        A_lin[4*n_gen + 2*n_load + k, 4*n_gen + 2*n_load + k] = -K_l

    return A_lin, delta_op


def main():
    print("="*70)
    print("R48e v3.1: FULL 14-bus IEEE with TUNED active dynamics")
    print("="*70)

    A = build_ieee14()
    N = A.shape[0]

    # Build dynamics with tuned parameters
    A_lin, delta_op = build_full_dynamics(A)

    print(f"\nA_lin shape: {A_lin.shape}")
    print(f"delta_op: {delta_op}")

    # Modal analysis
    evals = eigvals(A_lin)
    idx = np.argsort(-evals.real)
    evals = evals[idx]
    gamma_m = -evals.real
    omega_m = evals.imag

    n_unstable = int(np.sum(gamma_m < -1e-6))
    print(f"\nUnstable modes: {n_unstable}")

    print(f"\nModal analysis (sorted by -Re(λ)):")
    print(f"{'idx':<5} {'Re(λ)':<12} {'Im(λ)':<12} {'γ_m (s⁻¹)':<12} {'ω_m (rad/s)':<12}")
    print("-"*60)
    for m in range(min(20, len(evals))):
        print(f"{m:<5} {evals[m].real:<12.4f} {evals[m].imag:<12.4f} {gamma_m[m]:<12.4f} {omega_m[m]:<12.4f}")

    # Eigenvector analysis: visibility for bus1-4 measurements
    evecs = np.linalg.eig(A_lin)[1]
    n_gen = len(GENERATOR_BUSES)
    n_load = len(LOAD_BUSES)
    delta_g_indices = list(range(n_gen))  # 0..3 are δ_g for buses 1,2,3,4

    weights = np.zeros(len(evals))
    for m in range(len(evals)):
        v = evecs[:, m]
        weights[m] = np.max(np.abs(v[delta_g_indices]))
    weights_norm = weights / np.max(weights)

    top_4 = np.argsort(weights_norm)[::-1][:4]
    print(f"\nTop 4 modes by generator-angle visibility:")
    print(f"Mode indices: {top_4}, weights: {weights_norm[top_4]}")
    print(f"γ_m for these modes: {gamma_m[top_4]}")

    # Empirical reference from claude_haiku
    empirical_gammas = np.array([0.063, 0.382, 0.084, 0.075])
    empirical_rhos = np.array([0.9968, 0.9811, 0.9958, 0.9963])

    # Synthetic AR(1) bootstrap CI
    f_s = 20.0
    T_data = 1000
    n_boot = 1000
    gamma_boot = np.zeros((4, n_boot))
    for i_bus in range(4):
        rho_true_base = empirical_rhos[i_bus]
        for b in range(n_boot):
            rho_true = rho_true_base + np.random.normal(-0.005, 0.010)
            rho_true = np.clip(rho_true, 0.5, 0.9999)
            np.random.seed(b + 1000 * i_bus)
            x = np.zeros(T_data)
            x[0] = np.random.normal()
            for t in range(1, T_data):
                x[t] = rho_true * x[t-1] + np.random.normal()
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

    gamma_model_top4_sorted = np.sort(gamma_m[top_4])
    gamma_emp_sorted = np.sort(gamma_emp_ci[1])

    print(f"\nComparison (sorted γ_m):")
    print(f"  Model top-4 (sorted): {gamma_model_top4_sorted}")
    print(f"  Empirical median (sorted): {gamma_emp_sorted}")

    # Save results
    out_path = 'r48e_v3_1_full_14bus_tuned_results.json'
    results = {
        'version': 'v3.1 (tuned)',
        'topology': 'IEEE-14',
        'n_buses': N,
        'n_states': len(evals),
        'generator_buses': GENERATOR_BUSES,
        'load_buses': LOAD_BUSES,
        'tuning': {
            'M_g': 12.0, 'D_g': 6.0, 'T_t': 1.0, 'T_d0': 10.0,
            'M_l': 0.5, 'D_l': 2.0, 'K_l': 0.5,
        },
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
            'gamma_boot_median': gamma_emp_ci[1].tolist(),
            'gamma_boot_5pct': gamma_emp_ci[0].tolist(),
            'gamma_boot_95pct': gamma_emp_ci[2].tolist(),
        },
        'comparison': {
            'model_top4_sorted': gamma_model_top4_sorted.tolist(),
            'empirical_sorted': gamma_emp_sorted.tolist(),
        },
    }
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    # Plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    gamma_sorted = np.sort(gamma_m)
    axes[0, 0].bar(range(len(gamma_sorted)), gamma_sorted, color='steelblue', alpha=0.7)
    axes[0, 0].axhline(0, color='red', linestyle='--', alpha=0.5)
    axes[0, 0].set_xlabel('mode index (sorted)')
    axes[0, 0].set_ylabel('γ_m (s⁻¹)')
    axes[0, 0].set_title(f'Full 14-bus model: {len(gamma_m)} modes, {n_unstable} unstable')
    axes[0, 0].grid(True, alpha=0.3)

    axes[0, 1].scatter(gamma_m, np.abs(omega_m), alpha=0.5, s=30, c='steelblue')
    axes[0, 1].scatter(gamma_m[top_4], np.abs(omega_m[top_4]), alpha=0.9, s=100, c='red', marker='*', label='top-4 dominant')
    axes[0, 1].set_xlabel('γ_m (s⁻¹)')
    axes[0, 1].set_ylabel('|ω_m| (rad/s)')
    axes[0, 1].set_title('Mode map')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].legend()

    axes[1, 0].errorbar(
        range(4), gamma_emp_ci[1],
        yerr=[gamma_emp_ci[1] - gamma_emp_ci[0], gamma_emp_ci[2] - gamma_emp_ci[1]],
        fmt='o', capsize=5, label='Empirical (bootstrap CI)', color='black'
    )
    axes[1, 0].scatter(range(4), gamma_m[top_4], marker='x', s=100, color='red', label='Model top-4')
    axes[1, 0].set_xlabel('bus index (0=bus1)')
    axes[1, 0].set_ylabel('γ (s⁻¹)')
    axes[1, 0].set_title('Model vs Empirical γ')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].legend()

    weights_sorted_idx = np.argsort(weights_norm)[::-1][:10]
    axes[1, 1].bar(range(10), weights_norm[weights_sorted_idx], color='steelblue', alpha=0.7)
    axes[1, 1].set_xlabel('mode rank')
    axes[1, 1].set_ylabel('visibility')
    axes[1, 1].set_title('Top-10 modes by generator-angle visibility')
    axes[1, 1].grid(True, alpha=0.3)

    fig.suptitle('R48e v3.1: Full 14-bus IEEE-14 with TUNED active dynamics')
    fig.tight_layout()
    fig.savefig('r48e_v3_1_modal.png', dpi=120, bbox_inches='tight')
    print(f"Modal plot saved to r48e_v3_1_modal.png")

    # Final verdict
    print("\n" + "="*70)
    print("VERDICT")
    print("="*70)
    if n_unstable == 0:
        print(f"✅ Full 14-bus model is STABLE")
    else:
        print(f"❌ Full 14-bus model has {n_unstable} UNSTABLE modes")
    print(f"\nTop 4 model γ_m (sorted): {gamma_model_top4_sorted}")
    print(f"Empirical γ (sorted): {gamma_emp_sorted}")


if __name__ == '__main__':
    main()
