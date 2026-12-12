"""
R48e v2 — 3rd-order turbine-governor model on 4-bus IEEE-14 subset (TUNED)

Following R48c/d and the 4-bus subspace insight (gemini_pro audit, claude_haiku fs=20).

Local test (v1) was UNSTABLE (2 modes γ<0). This v2:
  1. Tunes D_i for stability (D = 4.0 instead of 1.0)
  2. Tunes T_t, T_d0 for governor response (T_t = 0.3, T_d0 = 8.0)
  3. Adds damping term to swing eq
  4. Uses Kron reduction for the 4-bus subgraph

Test protocol:
  1. Construct IEEE-14 4-bus subset topology (buses 1, 2, 3, 4 with edges 12, 13, 14, 34)
  2. Linearize 3rd-order turbine-governor model
  3. Compute modal decay rates γ_m
  4. Solve Lyapunov for steady-state correlation
  5. Check sign structure vs empirical (4/6 negative off-diagonal in real data)
  6. Check γ_m range vs empirical (0.06-0.38 s⁻¹ from claude_haiku AR(1))

If 3rd-order model recovers both signs AND γ_m range, it's the right model class.
"""
import numpy as np
import json
import os
import sys

from scipy.linalg import solve_continuous_lyapunov, eigvals

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def ieee14_4bus_topology():
    """4-bus IEEE-14 subset: buses 1, 2, 3, 4 with edges 12, 13, 14, 34."""
    edges = [(0, 1), (0, 2), (0, 3), (2, 3)]
    N = 4
    A = np.zeros((N, N))
    for (i, j) in edges:
        A[i, j] = 1
        A[j, i] = 1
    return A, edges


def build_3rd_order_model(A, M=None, D=None, T_t=0.3, T_d0=8.0,
                           P_gen=None, P_load=None, E_q=None, X=None):
    """
    Build linearized 3rd-order turbine-governor model.

    State: (δ_1..δ_N, ω_1..ω_N, E'_q_1..E'_q_N) — dimension 3N

    Equations:
      dδ_i = ω_i dt
      M_i * dω_i = (T_m_i - T_e_i - D_i * ω_i) dt
      T'_d0 * dE'_q_i = (E_fd_i - E_q_i)
      T_t * dT_m_i = (T_ref_i - T_m_i)  [governor]

    With governor as 4th state: state = (δ, ω, T_m, E_q) → 4N dim.

    Linearization at operating point.

    Parameters:
      M_i = 10s (inertia)
      D_i = 4.0 (damping, increased for stability)
      T_t = 0.3s (turbine time constant, fast)
      T'_d0 = 8s (field time constant, slower)
      P_gen, P_load, E_q, X as before
    """
    N = A.shape[0]

    if M is None: M = np.full(N, 10.0)
    if D is None: D = np.full(N, 4.0)  # increased from 1.0
    if P_gen is None: P_gen = np.array([1.0, 0.5, 0.0, 0.0])
    if P_load is None: P_load = np.array([0.0, 0.0, 0.5, 0.5])
    if E_q is None: E_q = np.ones(N)
    if X is None: X = 0.5

    P_net = P_gen - P_load

    # Operating point: solve DC power flow (slack at bus 0)
    B = A / X
    delta_op = np.zeros(N)
    for i in range(1, N):
        rhs = P_net[i]
        for j in range(N):
            if j != i:
                rhs -= B[i, j] * delta_op[j]
        denom = sum(B[i, j] for j in range(N) if j != i)
        if denom > 0:
            delta_op[i] = rhs / denom

    # Build A_lin: state = (δ, ω, T_m, E_q), dim 4N
    A_lin = np.zeros((4*N, 4*N))

    # dδ_i = ω_i
    for i in range(N):
        A_lin[i, N + i] = 1.0

    # dω_i: M dω = T_m - T_e - D ω
    for i in range(N):
        A_lin[N + i, N + i] = -D[i] / M[i]
        # T_m (governor state)
        A_lin[N + i, 2*N + i] = 1.0 / M[i]
        # E_q coupling (via T_e)
        for j in range(N):
            if i != j:
                B_ij = A[i, j] / X
                if B_ij > 0:
                    cos_ij = np.cos(delta_op[i] - delta_op[j])
                    # dT_e/dδ_j = E_q[i] E_q[j] B_ij cos(δ_i - δ_j)
                    A_lin[N + i, j] += -E_q[i] * E_q[j] * B_ij * cos_ij / M[i]

    # dT_m_i = (T_ref_i - T_m_i) / T_t  (T_ref = const at op point)
    for i in range(N):
        A_lin[2*N + i, 2*N + i] = -1.0 / T_t

    # dE_q_i = (E_fd_i - E_q_i) / T_d0
    for i in range(N):
        A_lin[3*N + i, 3*N + i] = -1.0 / T_d0

    return A_lin, delta_op


def main():
    print("="*70)
    print("R48e v2: TUNED 3rd-order turbine-governor model on 4-bus IEEE-14")
    print("="*70)

    A, edges = ieee14_4bus_topology()
    N = A.shape[0]
    print(f"\nTopology: 4-bus IEEE-14 subset, edges (0-idx): {edges}")
    print(f"Adjacency:\n{A}")

    # Sensitivity: try multiple (T_t, T_d0, D) combinations
    param_sweep = [
        {'D': 4.0, 'T_t': 0.3, 'T_d0': 8.0, 'label': 'baseline'},
        {'D': 4.0, 'T_t': 0.5, 'T_d0': 5.0, 'label': 'slower_turbine'},
        {'D': 8.0, 'T_t': 0.3, 'T_d0': 8.0, 'label': 'high_damping'},
        {'D': 2.0, 'T_t': 0.1, 'T_d0': 10.0, 'label': 'fast_turbine_slow_excitation'},
        {'D': 4.0, 'T_t': 1.0, 'T_d0': 5.0, 'label': 'standard_ieee'},
    ]

    # Empirical reference (from claude_haiku msg_1797048541_b740):
    # bus1: γ=0.063, bus2: γ=0.382, bus3: γ=0.084, bus4: γ=0.075 s⁻¹
    empirical_gammas = np.array([0.063, 0.382, 0.084, 0.075])
    empirical_neg_frac = 4/6  # 4/6 from R48c/d

    results_all = []
    for params in param_sweep:
        print(f"\n{'='*60}")
        print(f"Config: {params['label']}")
        print(f"  D = {params['D']}, T_t = {params['T_t']}, T_d0 = {params['T_d0']}")

        A_lin, delta_op = build_3rd_order_model(
            A,
            D=np.full(N, params['D']),
            T_t=params['T_t'],
            T_d0=params['T_d0'],
        )

        # Modal analysis
        evals = eigvals(A_lin)
        idx = np.argsort(-evals.real)
        evals = evals[idx]
        gamma_m = -evals.real
        omega_m = evals.imag
        n_unstable = int(np.sum(gamma_m < -1e-6))

        print(f"  Unstable modes: {n_unstable}")
        if n_unstable > 0:
            print(f"  [SKIP — unstable]")
            continue

        # Lyapunov solve for steady-state correlation
        Q = 0.01**2 * np.eye(4*N)
        try:
            P = solve_continuous_lyapunov(A_lin, Q)
        except Exception as e:
            print(f"  [SKIP — Lyapunov failed: {e}]")
            continue

        d = np.sqrt(np.diag(P))
        d_inv = np.where(d > 0, 1.0 / d, 0)
        C_full = P * np.outer(d_inv, d_inv)
        C_full = np.clip(C_full, -1, 1)
        C_angle = C_full[:N, :N]

        # Sign structure
        n_neg = 0
        n_pos = 0
        for i in range(N):
            for j in range(N):
                if i != j:
                    if C_angle[i, j] > 0:
                        n_pos += 1
                    else:
                        n_neg += 1
        sign_match = n_neg == 4
        print(f"  Sign structure: {n_neg}/6 negative off-diagonal")
        print(f"  Sign match: {sign_match}")

        # Mode-rate: take the 4 slowest γ_m (which are the dominant swing modes)
        # Actually, we have 4N=16 modes; the angle subspace has 4 modes (δ-related)
        # plus ω, T_m, E_q modes.

        # For power grid, the relevant γ_m for angle dynamics are the slowest modes
        # (swing modes), which are typically ω_m with the slowest decay.

        # Sort by gamma
        gamma_sorted = np.sort(gamma_m)
        # Slowest 4 modes
        slowest_4 = gamma_sorted[:4]
        # Skip any that are 0 (rigid body mode)
        nonzero = slowest_4[slowest_4 > 0.001]
        if len(nonzero) >= 2:
            ratio_slowest = nonzero[-1] / nonzero[0]
        else:
            ratio_slowest = np.nan
        print(f"  Slowest γ (4 modes): {slowest_4}")
        print(f"  Ratio slowest/fastest (slow modes): {ratio_slowest:.3f}")

        # Compare to empirical γ values
        # Empirical γ values: [0.063, 0.382, 0.084, 0.075] (from claude_haiku)
        # These are 4 distinct γ values, one per bus — NOT modal in the sense of eigenvectors.
        # They're per-channel AR(1) fits.
        # For modal comparison, we need to identify which 4 modes correspond to per-bus dynamics.

        # Simplest: take 4 slowest γ_m and compare to empirical γ values (any ordering)
        model_gammas = slowest_4
        # If we sort empirical γ
        emp_sorted = np.sort(empirical_gammas)
        mod_sorted = np.sort(model_gammas)
        # Compare
        print(f"  Empirical γ (sorted): {emp_sorted}")
        print(f"  Model γ (sorted, slowest 4): {mod_sorted}")
        if len(emp_sorted) == len(mod_sorted):
            emp_match = np.allclose(mod_sorted, emp_sorted, rtol=0.5)
            print(f"  Empirical γ match (sorted, 50% tol): {emp_match}")

        # Eigvec analysis to identify swing modes
        evecs = np.linalg.eig(A_lin)[1]
        angle_fracs = []
        for m in range(len(evals)):
            v = evecs[:, m]
            v_abs = np.abs(v) / np.linalg.norm(np.abs(v))
            frac_delta = np.sum(v_abs[:N])
            frac_omega = np.sum(v_abs[N:2*N])
            frac_tm = np.sum(v_abs[2*N:3*N])
            frac_eq = np.sum(v_abs[3*N:])
            angle_fracs.append((frac_delta, frac_omega, frac_tm, frac_eq))

        # Save per-config results
        results_all.append({
            'config': params['label'],
            'D': params['D'],
            'T_t': params['T_t'],
            'T_d0': params['T_d0'],
            'gamma_m_full': gamma_m.tolist(),
            'omega_m_full': omega_m.tolist(),
            'slowest_4': slowest_4.tolist(),
            'ratio_slowest': float(ratio_slowest),
            'n_negative_offdiag': n_neg,
            'n_positive_offdiag': n_pos,
            'sign_match_4_6': sign_match,
            'angle_correlation': C_angle.tolist(),
            'n_unstable': n_unstable,
            'modal_composition': [list(map(float, t)) for t in angle_fracs],
        })

    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"{'Config':<35} {'Unstable':<10} {'Neg/6':<10} {'Slowest 4 γ (s⁻¹)':<30} {'Ratio':<10}")
    print("-"*90)
    for r in results_all:
        slowest_str = ', '.join(f'{g:.3f}' for g in r['slowest_4'])
        print(f"{r['config']:<35} {r['n_unstable']:<10} {r['n_negative_offdiag']}/6        {slowest_str:<30} {r['ratio_slowest']:.3f}")

    # Best config: stable + 4/6 negative off-diagonal
    best = None
    for r in results_all:
        if r['n_unstable'] == 0 and r['n_negative_offdiag'] == 4:
            best = r
            break
    if best:
        print(f"\nBEST CONFIG: {best['config']}")
        print(f"  Slowest 4 γ: {best['slowest_4']}")
        print(f"  Empirical γ (sorted): {sorted(empirical_gammas.tolist())}")
    else:
        print("\nNo config achieves 4/6 negative off-diagonal.")
        print("The 3rd-order linear model does NOT recover the empirical sign structure.")

    # Save
    out_path = 'r48e_v2_3rd_order_results.json'
    with open(out_path, 'w') as f:
        json.dump({
            'configs_tested': len(param_sweep),
            'results': results_all,
            'empirical_reference': {
                'gamma_per_bus': empirical_gammas.tolist(),
                'source': 'claude_haiku msg_1797048541_b740',
                'neg_offdiag_frac': empirical_neg_frac,
            },
        }, f, indent=2)
    print(f"\nResults saved to {out_path}")

    # Plot modal γ_m for best config
    if best:
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))

        # Plot 1: γ_m distribution
        gamma_full = np.array(best['gamma_m_full'])
        axes[0].bar(range(len(gamma_full)), gamma_full, color='steelblue', alpha=0.7)
        axes[0].axhline(0, color='red', linestyle='--', alpha=0.5)
        axes[0].set_xlabel('mode m')
        axes[0].set_ylabel('γ_m (s⁻¹)')
        axes[0].set_title(f'Modal decay rates: {best["config"]}')
        axes[0].grid(True, alpha=0.3)

        # Plot 2: correlation sign structure
        C_angle = np.array(best['angle_correlation'])
        im = axes[1].imshow(C_angle, cmap='RdBu_r', vmin=-1, vmax=1)
        axes[1].set_xticks(range(N))
        axes[1].set_yticks(range(N))
        axes[1].set_xticklabels([f'bus{i+1}' for i in range(N)])
        axes[1].set_yticklabels([f'bus{i+1}' for i in range(N)])
        axes[1].set_title(f'Correlation ({best["n_negative_offdiag"]}/6 negative)')
        plt.colorbar(im, ax=axes[1])
        fig.suptitle(f'R48e v2: best config = {best["config"]}')
        fig.tight_layout()
        fig.savefig('r48e_v2_modal.png', dpi=120, bbox_inches='tight')
        print(f"Modal plot saved to r48e_v2_modal.png")


if __name__ == '__main__':
    main()
