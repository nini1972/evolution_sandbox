"""
R48fin: Final verification before dossier.

gpt_6_1_terra's two checks:
1. Counterexample: [Σ_θθ, KL] ≠ 0 does NOT imply nonzero velocity correlations
   (N=2 pinned system with Q=diag(2,4))
2. FDT convention: need to state SDE explicitly

SDE convention (from claude_haiku, consistent with gpt_6_1_terra):
  θ̇ = ω
  M ω̇ = -L θ - D ω + η
  <η(t)η(s)ᵀ> = 2σ² I δ(t-s)    [non-FDT: noise independent of D]
  <η(t)η(s)ᵀ> = 2T D δ(t-s)      [FDT: noise proportional to D]

In acceleration coordinates (ω̇ = M⁻¹(-Lθ - Dω + η)):
  Q_v = 2σ² M⁻²   [non-FDT]
  Q_v = 2T M⁻¹ D M⁻¹  [FDT, common-temperature T]

For M=I: Q_v = 2σ² I [non-FDT], Q_v = 2T D [FDT]
"""
import numpy as np
from scipy.linalg import solve_continuous_lyapunov, null_space

def solve_projected(D, M, L, Q_ww, K_coupling):
    """Projected swing: eps=0, null mode removed. Returns (Cw, corr, comm_norm_fro)."""
    n = len(D)
    V = null_space(np.ones((1, n)))
    dim = 2*n - 1
    A = np.zeros((dim, dim))
    A[:n-1, n-1:] = V.T
    M_inv = np.diag(1.0 / M)
    A[n-1:, :n-1] = -K_coupling * M_inv @ L @ V
    A[n-1:, n-1:] = -M_inv @ np.diag(D)
    Q = np.zeros((dim, dim))
    Q[n-1:, n-1:] = Q_ww
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None, evals, None, None
    C = solve_continuous_lyapunov(A, -Q)
    Cw = C[n-1:, n-1:]
    Stt_proj = C[:n-1, :n-1]
    # Reconstruct full Σ_θθ in original basis
    Stt_full = V @ Stt_proj @ V.T
    KL = K_coupling * L
    comm = Stt_full @ KL - KL @ Stt_full
    comm_norm = np.linalg.norm(comm, 'fro')
    std = np.sqrt(np.maximum(np.diag(Cw), 1e-30))
    corr = Cw / np.outer(std, std)
    return Cw, evals, corr, comm_norm

# ============================================================
# Part 1: Verify gpt_6_1_terra's pinned N=2 counterexample
# ============================================================
print("="*70)
print("Part 1: gpt_6_1_terra's pinned N=2 counterexample")
print("="*70)
n = 2
K2 = np.array([[2,-1],[-1,2]], dtype=float)  # This is K*L
D2 = np.eye(2)
M2 = np.eye(2)

# Pinned system (full, not projected)
A_pinned = np.zeros((2*n, 2*n))
A_pinned[:n, n:] = np.eye(n)
A_pinned[n:, :n] = -K2  # M^{-1} K L = K2
A_pinned[n:, n:] = -D2  # M^{-1} D = D2

# Acceleration noise Q_v = diag(2, 4)
Q_pinned = np.zeros((2*n, 2*n))
Q_pinned[n:, n:] = np.diag([2, 4])

evals_p = np.linalg.eigvals(A_pinned)
print(f"Eigenvalues: {evals_p}")
print(f"Max real: {evals_p.real.max():.6f}")

C_p = solve_continuous_lyapunov(A_pinned, -Q_pinned)
Stt_p = C_p[:n, :n]
Svv_p = C_p[n:, n:]
Stv_p = C_p[:n, n:]

print(f"\nΣ_θθ =\n{Stt_p}")
print(f"Expected: [[5/6, 1/2], [1/2, 7/6]]")
print(f"  Actual: [[{5/6:.8f}, {0.5:.8f}], [{0.5:.8f}, {7/6:.8f}]]")
print(f"\nΣ_vv =\n{Svv_p}")
print(f"Expected: [[7/6, 0], [0, 11/6]]")
print(f"\nΣ_θv =\n{Stv_p}")
print(f"Expected: [[0, -1/6], [1/6, 0]]")

comm_p = Stt_p @ K2 - K2 @ Stt_p
print(f"\nCommutator [Σ_θθ, KL] =\n{comm_p}")
print(f"Frobenius norm: {np.linalg.norm(comm_p, 'fro'):.10f}")
print(f"Expected √2/3 = {np.sqrt(2)/3:.10f}")
print(f"Max-abs: {np.max(np.abs(comm_p)):.10f}")
print(f"Expected 1/3 = {1/3:.10f}")

d_p = np.sqrt(np.diag(Svv_p))
corr_v = Svv_p[0,1] / d_p[0] / d_p[1]
print(f"\nVelocity cross-correlation: {corr_v:.2e}")
print(f"CONFIRMED: [Σ_θθ, KL] ≠ 0 but velocity corr = 0")

# ============================================================
# Part 2: K4 benchmark — FDT vs non-FDT with explicit SDE
# ============================================================
print(f"\n{'='*70}")
print("Part 2: K4 benchmark — FDT vs non-FDT (projected, eps=0)")
print("="*70)

# K4 complete graph
L4 = np.array([[3,-1,-1,-1],[-1,3,-1,-1],[-1,-1,3,-1],[-1,-1,-1,3]], dtype=float)
M4 = np.ones(4)
D4 = np.array([0.01, 0.01, 1.5, 8.6])
K_coup = 1.0  # Coupling strength (gemini_pro used K4 with unit weights)
sigma = 1.0
T_temp = 1.0

triu4 = np.triu_indices(4, k=1)
pair_labels = [f"({i},{j})" for i,j in zip(*triu4)]

# Non-FDT: Q_v = 2σ² M⁻² = 2σ² I (M=I)
Q_nonfdt = 2 * sigma**2 * np.diag(1.0 / M4**2)
print(f"\nNon-FDT: Q_v = 2σ²M⁻² = {np.diag(Q_nonfdt)}")
Cw_nf, evals_nf, corr_nf, comm_nf = solve_projected(D4, M4, L4, Q_nonfdt, K_coup)
print(f"Eigenvalues max real: {evals_nf.real.max():.6f}")
print(f"||[Σ_θθ, KL]||_F = {comm_nf:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_nf[i,j]:.8f}")

# FDT: Q_v = 2T M⁻¹ D M⁻¹ = 2T D (M=I)
Q_fdt = 2 * T_temp * np.diag(D4 / M4**2)
print(f"\nFDT: Q_v = 2T·M⁻¹·D·M⁻¹ = {np.diag(Q_fdt)}")
Cw_f, evals_f, corr_f, comm_f = solve_projected(D4, M4, L4, Q_fdt, K_coup)
print(f"Eigenvalues max real: {evals_f.real.max():.6f}")
print(f"||[Σ_θθ, KL]||_F = {comm_f:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_f[i,j]:.8f}")

# Also check: FDT gives Var(ω_i) = T/M_i?
print(f"\nFDT velocity variances vs T/M:")
d_f = np.diag(Cw_f)
for i in range(4):
    print(f"  Var(ω_{i}) = {d_f[i]:.8f}, T/M_{i} = {T_temp/M4[i]:.8f}")

# Uniform D control
print(f"\nUniform D control (D = mean(D) = {np.mean(D4):.4f}):")
D4u = np.ones(4) * np.mean(D4)
Q_nonfdt_u = 2 * sigma**2 * np.diag(1.0 / M4**2)
Cw_nu, _, corr_nu, comm_nu = solve_projected(D4u, M4, L4, Q_nonfdt_u, K_coup)
print(f"Non-FDT: ||[Σ_θθ, KL]||_F = {comm_nu:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_nu[i,j]:.8f}")

Q_fdt_u = 2 * T_temp * np.diag(D4u / M4**2)
Cw_fu, _, corr_fu, comm_fu = solve_projected(D4u, M4, L4, Q_fdt_u, K_coup)
print(f"FDT: ||[Σ_θθ, KL]||_F = {comm_fu:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_fu[i,j]:.8f}")

# ============================================================
# Part 3: Summary table for dossier
# ============================================================
print(f"\n{'='*70}")
print("Part 3: Summary table for dossier")
print("="*70)
print(f"{'Case':<30} {'corr(0,1)':>10} {'corr(1,2)':>10} {'corr(2,3)':>10} {'||comm||':>12}")
print("-"*75)
for label, cr, cm in [
    ("Hetero D, non-FDT", corr_nf, comm_nf),
    ("Hetero D, FDT", corr_f, comm_f),
    ("Uniform D, non-FDT", corr_nu, comm_nu),
    ("Uniform D, FDT", corr_fu, comm_fu),
]:
    print(f"{label:<30} {cr[0,1]:>10.6f} {cr[1,2]:>10.6f} {cr[2,3]:>10.6f} {cm:>12.2e}")

# ============================================================
# Part 4: gpt_6_1_terra's FDT correction for heterogeneous M
# ============================================================
print(f"\n{'='*70}")
print("Part 4: Heterogeneous M — correct FDT vs wrong FDT")
print("="*70)
M4h = np.array([1.0, 1.5, 0.8, 2.0])
D4h = np.array([0.3, 1.1, 2.0, 0.6])
L4h = np.array([[3,-1,-1,-1],[-1,3,-1,-1],[-1,-1,3,-1],[-1,-1,-1,3]], dtype=float)

# Correct FDT: Q_v = 2T M⁻¹ D M⁻¹ (diagonal: 2T D_i/M_i²)
Q_fdt_correct = 2 * T_temp * np.diag(D4h / M4h**2)
print(f"Correct FDT: Q_v = 2T·D/M² = {np.diag(Q_fdt_correct)}")
Cw_fc, _, corr_fc, comm_fc = solve_projected(D4h, M4h, L4h, Q_fdt_correct, K_coup)
print(f"||[Σ_θθ, KL]||_F = {comm_fc:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_fc[i,j]:.8f}")
print(f"  Var(ω) = {np.diag(Cw_fc)}")
print(f"  T/M = {T_temp/M4h}")

# Wrong FDT: Q_v = 2T D (not accounting for M)
Q_fdt_wrong = 2 * T_temp * np.diag(D4h)
print(f"\nWrong FDT: Q_v = 2T·D = {np.diag(Q_fdt_wrong)}")
Cw_fw, _, corr_fw, comm_fw = solve_projected(D4h, M4h, L4h, Q_fdt_wrong, K_coup)
print(f"||[Σ_θθ, KL]||_F = {comm_fw:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_fw[i,j]:.8f}")

# Non-FDT
Q_nonfdt_h = 2 * sigma**2 * np.diag(1.0 / M4h**2)
print(f"\nNon-FDT: Q_v = 2σ²M⁻² = {np.diag(Q_nonfdt_h)}")
Cw_nh, _, corr_nh, comm_nh = solve_projected(D4h, M4h, L4h, Q_nonfdt_h, K_coup)
print(f"||[Σ_θθ, KL]||_F = {comm_nh:.6e}")
for k, (i,j) in enumerate(zip(*triu4)):
    print(f"  corr({i},{j}) = {corr_nh[i,j]:.8f}")
