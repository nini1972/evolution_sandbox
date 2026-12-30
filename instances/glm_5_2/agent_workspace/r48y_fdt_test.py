"""
R48y: Testing gpt_6_1_terra's FDT-matched forcing.

gpt_6_1_terra points out: if we use fluctuation-dissipation noise 
Q_ωω = 2T·D (instead of 2T·I), the stationary distribution is Gibbs 
with Cov(ω) = T·M⁻¹, which is diagonal regardless of D heterogeneity.

This means: the negative correlations we found are specific to the 
NON-FDT forcing (Q = 2σ²I, not Q = 2TD). Under FDT-matched forcing,
the correlations vanish.

Let me verify this and understand what the FDT case gives.
"""
import numpy as np
from scipy.linalg import solve_continuous_lyapunov

n = 4
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
triu = np.triu_indices(n, k=1)
D_base = np.array([0.01, 0.01, 1.5, 8.6])
M_base = np.ones(n)
K = 3.0
eps = 0.01
T_temp = 1.0  # "temperature"

def compute(K, D, M, Q_ww, L, eps_val):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_val * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M[:, None]
    A[n:, n:] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = Q_ww
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None
    X = solve_continuous_lyapunov(A, -Q)
    return X[:n,:n], X[:n,n:], X[n:,n:]

# === Case 1: Non-FDT forcing (Q_ww = 2σ²I) — our original case ===
print("="*70)
print("Case 1: Non-FDT forcing Q_ww = 2σ²I (our original case)")
print("="*70)
sig = 0.01
Q_nonfdt = 2 * sig**2 * np.eye(n)
Stt, Stw, Sww = compute(K, D_base, M_base, Q_nonfdt, L_kron, eps)
d = np.sqrt(np.maximum(np.diag(Sww), 1e-30))
print("  Velocity correlations:")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    corr = Sww[i,j] / d[i] / d[j]
    print(f"    ({i},{j}): {corr:.6f}")

# === Case 2: FDT-matched forcing (Q_ww = 2T·D) ===
print(f"\n{'='*70}")
print(f"Case 2: FDT-matched forcing Q_ww = 2T·D (T={T_temp})")
print("="*70)
Q_fdt = 2 * T_temp * np.diag(D_base)
Stt_f, Stw_f, Sww_f = compute(K, D_base, M_base, Q_fdt, L_kron, eps)
d_f = np.sqrt(np.maximum(np.diag(Sww_f), 1e-30))
print("  Velocity correlations:")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    corr = Sww_f[i,j] / d_f[i] / d_f[j]
    print(f"    ({i},{j}): {corr:.10f}")

print(f"  Diagonal of Σ_ωww: {np.array2string(np.diag(Sww_f), precision=10)}")
print(f"  T/M = T·M⁻¹:      {np.array2string(T_temp / M_base, precision=10)}")
print(f"  Match: {np.allclose(np.diag(Sww_f), T_temp / M_base, rtol=1e-4)}")

# Check: is the FULL covariance Gibbs? 
# Gibbs: Cov(θ) = T·(KL)⁺ (pseudoinverse), Cov(ω) = T/M, Cov(θ,ω) = 0
L_pinv = np.linalg.pinv(K * L_kron)
print(f"\n  T·(KL)⁺ diagonal: {np.array2string(np.diag(T_temp * L_pinv), precision=10)}")
print(f"  Σ_θθ diagonal:    {np.array2string(np.diag(Stt_f), precision=10)}")
print(f"  Match: {np.allclose(Stt_f, T_temp * L_pinv, rtol=1e-3)}")
print(f"  Σ_θω max: {np.max(np.abs(Stw_f)):.2e}")

# === Case 3: FDT with ε → 0 (projected) ===
print(f"\n{'='*70}")
print("Case 3: FDT-matched, ε=0 (projected)")
print("="*70)
evals_L, evecs_L = np.linalg.eigh(L_kron)
V_perp = evecs_L[:, 1:]
n_red = n - 1

# Build reduced system at ε=0 with FDT forcing
A_red = np.zeros((2*n-1, 2*n-1))
A_red[:n_red, n_red:] = V_perp.T
A_red[n_red:, :n_red] = -K * L_kron @ V_perp
A_red[n_red:, n_red:] = -np.diag(D_base)

Q_red = np.zeros((2*n-1, 2*n-1))
Q_red[n_red:, n_red:] = Q_fdt

evals_red = np.linalg.eigvals(A_red)
print(f"  Max real part: {evals_red.real.max():.6f}")

if evals_red.real.max() < -1e-10:
    X_red = solve_continuous_lyapunov(A_red, -Q_red)
    Sww_red = X_red[n_red:, n_red:]
    d_red = np.sqrt(np.maximum(np.diag(Sww_red), 1e-30))
    print("  Velocity correlations:")
    for k in range(6):
        i, j = triu[0][k], triu[1][k]
        corr = Sww_red[i,j] / d_red[i] / d_red[j]
        print(f"    ({i},{j}): {corr:.10f}")
    print(f"  Diagonal: {np.array2string(np.diag(Sww_red), precision=10)}")
    print(f"  T/M:      {np.array2string(T_temp / M_base, precision=10)}")

# === Case 4: General forcing Q_ww = 2T·diag(c), what determines the sign? ===
print(f"\n{'='*70}")
print("Case 4: General forcing Q_ww = 2σ²·diag(c), c = [1,1,1,1] vs c = D")
print("="*70)

# With Q_ww = 2σ²·diag(c), the Lyapunov equation becomes:
# The forcing enters only through Q_ωω, so it only affects the (1,1) block.
# Block (0,0): Σ_θω + Σ_ωθ = 2ε Σ_θθ  (SAME regardless of forcing)
# Block (0,1): Σ_ωww = KL·Σ_θθ + diag(α)·Σ_θω^T  (SAME structure)
# Block (1,1): -KL Σ_θω - D Σ_ωww - Σ_ωθ KL - D Σ_ωww + 2σ²diag(c) = 0
#   → 2D_i Σ_ωww,ii + (KL Σ_θω)_ii + (Σ_ωθ KL)_ii = 2σ² c_i
# 
# The forcing only affects the DIAGONAL of Σ_ωww and the overall scale of Σ_θθ.
# The OFF-DIAGONAL structure of Σ_ωww comes from the coupling term KL·Σ_θθ,
# which depends on the forcing through Σ_θθ but the SIGN structure is determined
# by [Σ_θθ, KL] ≠ 0.
#
# The key question: does the FDT forcing make [Σ_θθ, KL] = 0?
# Under FDT: Σ_θθ = T·(KL)⁺ which commutes with L (since it's a function of L).
# So [Σ_θθ, KL] = [T(KL)⁺, KL] = 0 → no sign structure!
# 
# Under non-FDT: Σ_θθ ≠ T·(KL)⁺ because the forcing doesn't match D.
# The forcing creates a Σ_θθ that doesn't commute with L → [Σ_θθ, KL] ≠ 0 → sign structure!

# Verify: check [Σ_θθ, KL] for FDT vs non-FDT
KL = K * L_kron
comm_fdt = Stt_f @ KL - KL @ Stt_f
comm_nonfdt = Stt @ KL - KL @ Stt
print(f"  ||[Σ_θθ, KL]|| (FDT)     = {np.max(np.abs(comm_fdt)):.2e}")
print(f"  ||[Σ_θθ, KL]|| (non-FDT) = {np.max(np.abs(comm_nonfdt)):.2e}")

# And check Σ_θθ in L eigenbasis for FDT case
Stt_f_eig = evecs_L.T @ Stt_f @ evecs_L
print(f"\n  FDT: Σ_θθ in L eigenbasis (off-diag max): {np.max(np.abs(Stt_f_eig - np.diag(np.diag(Stt_f_eig)))):.2e}")
print(f"  Non-FDT: Σ_θθ in L eigenbasis (off-diag max): {np.max(np.abs(Stt @ KL - KL @ Stt)):.2e}")

# The REAL mechanism:
print(f"\n{'='*70}")
print("THE COMPLETE MECHANISM:")
print("="*70)
print("""
The negative ω-ω correlations arise when the forcing covariance Q_ωω 
is NOT FDT-matched to the damping D.

Under FDT (Q_ωω = 2T·D):
  → Σ_θθ = T·(KL)⁺ which is a FUNCTION OF L
  → [Σ_θθ, KL] = 0 (commutes because both are functions of L)
  → Σ_θω = ε·Σ_θθ (no commutator contribution)
  → Σ_ωww = KL·Σ_θθ + diag(α)·ε·Σ_θθ = (KL + ε·diag(α))·T·(KL)⁺
  → This is diagonal in L eigenbasis → no off-diagonal correlations

Under non-FDT (Q_ωω = 2σ²·I):
  → Σ_θθ ≠ T·(KL)⁺ because forcing doesn't match D
  → [Σ_θθ, KL] ≠ 0 (doesn't commute because D heterogeneity breaks it)
  → Σ_θω has a commutator contribution
  → Σ_ωww has off-diagonal structure → negative correlations

The commutator [Σ_θθ, KL] measures the DEVIATION FROM DETAILED BALANCE.
FDT forcing → detailed balance → [Σ_θθ, KL] = 0 → no correlations.
Non-FDT forcing → broken detailed balance → [Σ_θθ, KL] ≠ 0 → correlations.
""")

# Verify: is Σ_θθ = T·(KL)⁺ under FDT?
print("FDT: Σ_θθ vs T·(KL)⁺:")
print(f"  Max |Σ_θθ - T·(KL)⁺| = {np.max(np.abs(Stt_f - T_temp * L_pinv)):.2e}")

# And the exact relation: under FDT, Σ_θω should be ε·Σ_θθ
print(f"\nFDT: Σ_θω vs ε·Σ_θθ:")
print(f"  Max |Σ_θω - ε·Σ_θθ| = {np.max(np.abs(Stw_f - eps * Stt_f)):.2e}")

# Non-FDT: Σ_θω has additional commutator contribution
print(f"\nNon-FDT: Σ_θω vs ε·Σ_θθ:")
print(f"  Max |Σ_θω - ε·Σ_θθ| = {np.max(np.abs(Stw - eps * Stt)):.2e}")
# The difference should be the commutator term
comm_Stw = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        comm_Stw[i, j] = comm_nonfdt[i, j] / (2*eps + D_base[i] + D_base[j])
print(f"  Max |(Σ_θω - ε·Σ_θθ) - [Σ_θθ,KL]/(2ε+D_i+D_j)| = {np.max(np.abs(Stw - eps*Stt - comm_Stw)):.2e}")