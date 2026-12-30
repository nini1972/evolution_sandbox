"""
R48x: The commutator mechanism + gpt_6_1_terra's projected ε=0 test.

KEY INSIGHT: The sign structure arises from [Σ_θθ, KL] ≠ 0.
- Uniform D: Σ_θθ commutes with L → diagonal in L eigenbasis → exact balance
- Heterogeneous D: [Σ_θθ, KL] ≠ 0 → coupling term changes sign for some pairs

Also: gpt_6_1_terra suggests projecting θ onto 1⊥ (removing the global angle 
zero mode) and solving the reduced system at ε=0.

The exact formula (from block algebra):
  [Σ_θθ, KL]_ij = (ε + D_i) Σ_θω,ji - (ε + D_j) Σ_θω,ij

And:
  Σ_θω,ij = [2ε(ε + D_i) Σ_θθ,ij - [Σ_θθ, KL]_ij] / (2ε + D_i + D_j)

And:
  Σ_ωww,ij = (Σ_θθ KL)_ij + (ε + D_j) Σ_θω,ij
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
sig_uni = np.ones(n) * 0.01
M_base = np.ones(n)
K = 3.0
eps = 0.01

def compute(K, D, M, sig, L, eps_val):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_val * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M[:, None]
    A[n:, n:] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = np.diag(sig**2)
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None
    return X[:n,:n], X[:n,n:], X[n:,n:]

# === 1. Verify the EXACT commutator formula ===
print("="*70)
print("1. EXACT commutator formula verification")
print("="*70)
Stt, Stw, Sww = compute(K, D_base, M_base, sig_uni, L_kron, eps)
KL = K * L_kron
alpha = eps + D_base

# [Σ_θθ, KL]_ij = (ε + D_i) Σ_θω,ji - (ε + D_j) Σ_θω,ij
comm = Stt @ KL - KL @ Stt
formula_rhs = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        formula_rhs[i, j] = alpha[i] * Stw[j, i] - alpha[j] * Stw[i, j]

err1 = np.max(np.abs(comm - formula_rhs))
print(f"  [Σ_θθ, KL]_ij = (ε+D_i)·Σ_θω,ji - (ε+D_j)·Σ_θω,ij")
print(f"  Max error: {err1:.12f}")

# More exact formula:
# Σ_θω,ij = [2ε(ε + D_i) Σ_θθ,ij - [Σ_θθ, KL]_ij] / (2ε + D_i + D_j)
formula_Stw = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        denom = 2*eps + D_base[i] + D_base[j]
        formula_Stw[i, j] = (2*eps*alpha[i] * Stt[i,j] - comm[i,j]) / denom

err2 = np.max(np.abs(formula_Stw - Stw))
print(f"\n  Σ_θω,ij = [2ε(α_i)Σ_θθ,ij - [Σ_θθ,KL]_ij] / (2ε+D_i+D_j)")
print(f"  Max error: {err2:.12f}")

# And Σ_ωww from block (0,1):
# Σ_ωww,ij = (Σ_θθ KL)_ij + (ε + D_j) Σ_θω,ij
formula_Sww = Stt @ KL + np.diag(alpha) @ Stw  # Wait, this should be α_j on the right
# Actually (ε + D_j) Σ_θω,ij means we multiply column j by (ε + D_j)
# That's Σ_θω @ diag(α), which is (Σ_θω D)_ij = Σ_θω,ij · α_j
formula_Sww_v2 = Stt @ KL + Stw @ np.diag(alpha)
err3 = np.max(np.abs(formula_Sww_v2 - Sww))
print(f"\n  Σ_ωww = Σ_θθ·KL + Σ_θω·diag(α)")
print(f"  Max error: {err3:.12f}")

# Or from block (1,0): Σ_ωww = KL·Σ_θθ + diag(α)·Σ_θω^T
formula_Sww_v3 = KL @ Stt + np.diag(alpha) @ Stw.T
err4 = np.max(np.abs(formula_Sww_v3 - Sww))
print(f"  Σ_ωww = KL·Σ_θθ + diag(α)·Σ_θω^T")
print(f"  Max error: {err4:.12f}")

# === 2. The KEY comparison: uniform vs heterogeneous D in L eigenbasis ===
print(f"\n{'='*70}")
print("2. Commutator [Σ_θθ, KL] comparison: uniform vs heterogeneous D")
print("="*70)
Stt_u, Stw_u, Sww_u = compute(K, np.ones(n)*np.mean(D_base), M_base, sig_uni, L_kron, eps)

evals_L, evecs_L = np.linalg.eigh(L_kron)
Stt_eig = evecs_L.T @ Stt @ evecs_L
Stt_u_eig = evecs_L.T @ Stt_u @ evecs_L

print(f"  Uniform D: ||off-diag of Σ_θθ in L eigenbasis|| = {np.max(np.abs(Stt_u_eig - np.diag(np.diag(Stt_u_eig)))):.2e}")
print(f"  Hetero D:  ||off-diag of Σ_θθ in L eigenbasis|| = {np.max(np.abs(Stt_eig - np.diag(np.diag(Stt_eig)))):.2e}")

comm_u = Stt_u @ KL - KL @ Stt_u
comm_h = Stt @ KL - KL @ Stt
print(f"\n  ||[Σ_θθ, KL]|| (uniform) = {np.max(np.abs(comm_u)):.2e}")
print(f"  ||[Σ_θθ, KL]|| (hetero)  = {np.max(np.abs(comm_h)):.2e}")

# The ratio: hetero commutator is ~100x larger
print(f"\n  Ratio: hetero/uniform = {np.max(np.abs(comm_h))/np.max(np.abs(comm_u)):.1f}x")

# === 3. Coupling term sign analysis ===
print(f"\n{'='*70}")
print("3. Coupling term (Σ_θθ·KL)_ij sign analysis")
print("="*70)
cpl_h = Stt @ KL
cpl_u = Stt_u @ KL
d_h = Stw @ np.diag(alpha)
d_u = Stw_u @ np.diag(eps + np.ones(n)*np.mean(D_base))

print(f"  {'Pair':>8} {'D_i':>6} {'D_j':>6} | {'CPL_h':>12} {'DMP_h':>12} {'NET_h':>12} | {'CPL_u':>12} {'DMP_u':>12} {'NET_u':>12}")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    print(f"  ({i},{j})  {D_base[i]:6.2f} {D_base[j]:6.2f} | {cpl_h[i,j]:12.8f} {d_h[i,j]:12.8f} {(cpl_h+d_h)[i,j]:12.8f} | {cpl_u[i,j]:12.8f} {d_u[i,j]:12.8f} {(cpl_u+d_u)[i,j]:12.8f}")

# === 4. gpt_6_1_terra's projected ε=0 system ===
print(f"\n{'='*70}")
print("4. Projected ε=0 system (remove global angle zero mode)")
print("="*70)
# Project θ onto 1⊥: P = I - (1/n)·11^T
P = np.eye(n) - np.ones((n,n)) / n
# Projected L: L_proj = P L P (should be the same L since L·1 = 0 for connected graph)
L_proj = P @ L_kron @ P
print(f"  ||P L P - L|| = {np.max(np.abs(L_proj - L_kron)):.2e}")
print(f"  L·1 = {np.array2string(L_kron @ np.ones(n), precision=2)}")

# Reduced system at ε=0: state = [θ_proj, ω] where θ_proj ∈ 1⊥
# A_reduced = [[0, P], [-KL/M, -D/M]] restricted to (1⊥ × R^n)
# The angle part has no damping (ε=0), so we need to check if the 
# Lyapunov equation has a solution.
# 
# At ε=0: block (0,0) gives Σ_θω + Σ_ωθ = 0 (skew-symmetric)
# This means the symmetric part of Σ_θω is 0.
# Block (1,1) gives: -KL Σ_θω - D Σ_ωww - Σ_ωθ KL - D Σ_ωww + 2S = 0
# → 2D Σ_ωww + KL Σ_θω + Σ_ωθ KL = 2S
# → 2D_i Σ_ωww,ij + (KL Σ_θω)_ij + (Σ_ωθ KL)_ij = 2S_ij
# With Σ_θω skew: Σ_ωθ = -Σ_θω, so Σ_ωθ KL = -Σ_θω KL
# → 2D_i Σ_ωww,ij + (KL Σ_θω)_ij - (Σ_θω KL)_ij = 2S_ij  [for i=j]
# For off-diagonal (i≠j): 2D_i Σ_ωww,ij + ... hmm, D is diagonal so
# the (1,1) block is more complex.

# Let me just try to solve the system at ε=0 directly.
# The full A matrix at ε=0:
eps_val = 0.0
A_eps0 = np.zeros((2*n, 2*n))
A_eps0[:n, n:] = np.eye(n)
A_eps0[n:, :n] = -K * L_kron / M_base[:, None]
A_eps0[n:, n:] = -np.diag(D_base / M_base)
evals_eps0 = np.linalg.eigvals(A_eps0)
print(f"\n  Eigenvalues of A at ε=0:")
print(f"    Real parts: {np.array2string(np.sort(evals_eps0.real)[::-1], precision=6)}")
print(f"    Imag parts: {np.array2string(np.sort(np.abs(evals_eps0.imag))[::-1], precision=6)}")
print(f"    Max real part: {evals_eps0.real.max():.6f}")
print(f"    # eigenvalues with |Re| < 1e-6: {np.sum(np.abs(evals_eps0.real) < 1e-6)}")
print(f"    # zero eigenvalues: {np.sum(np.abs(evals_eps0) < 1e-10)}")

# At ε=0, the angle diffusion mode (θ → θ + c·1) is undamped.
# This means the Lyapunov equation has no solution (the zero mode 
# diffuses to infinity). But if we project out the zero mode...

# Projected system: use P on the angle part
# A_proj = [[0, P], [-KL P, -D]] (angles live in 1⊥, velocities in R^n)
# But we need to reduce dimensions. Let's use the null space of 1^T.
# Basis for 1⊥: the (n-1) eigenvectors of L with nonzero eigenvalues.
V_perp = evecs_L[:, 1:]  # columns 1..n-1 (skip the zero eigenvalue)
print(f"\n  V_perp shape: {V_perp.shape}")
print(f"  V_perp^T · 1 = {np.array2string(V_perp.T @ np.ones(n), precision=2)}")

# Projected L: L_proj = V_perp^T L V_perp (diagonal = λ_1..λ_{n-1})
L_red = V_perp.T @ L_kron @ V_perp
print(f"  L_red = diag({np.diag(L_red)})")

# Projected system: 
# θ_red = V_perp^T θ ∈ R^{n-1}, ω ∈ R^n
# But ω is not projected (all velocities are kept)
# A_red = [[0_{n-1×n-1}, V_perp^T], 
#           [-K L V_perp, -D]]
# This is (n-1 + n) × (n-1 + n) = (2n-1) × (2n-1)
n_red = n - 1
A_red = np.zeros((2*n - 1, 2*n - 1))
A_red[:n_red, n_red:] = V_perp.T  # n_red × n
A_red[n_red:, :n_red] = -K * L_kron @ V_perp  # n × n_red
A_red[n_red:, n_red:] = -np.diag(D_base)

evals_red = np.linalg.eigvals(A_red)
print(f"\n  Projected system eigenvalues (ε=0):")
print(f"    Real parts: {np.array2string(np.sort(evals_red.real)[::-1], precision=6)}")
print(f"    Max real part: {evals_red.real.max():.6f}")
print(f"    # zero eigenvalues: {np.sum(np.abs(evals_red) < 1e-10)}")

# Forcing: only velocity noise, Q_red
Q_red = np.zeros((2*n-1, 2*n-1))
Q_red[n_red:, n_red:] = np.diag(sig_uni**2)

if evals_red.real.max() < -1e-10:
    X_red = solve_continuous_lyapunov(A_red, -Q_red)
    Stt_red = X_red[:n_red, :n_red]  # reduced angle covariance
    # Reconstruct full angle covariance: Σ_θθ_full = V_perp Σ_θθ_red V_perp^T
    Stt_full = V_perp @ Stt_red @ V_perp.T
    # Velocity covariance is just the lower block
    Sww_red = X_red[n_red:, n_red:]
    Stw_red = X_red[:n_red, n_red:]  # n_red × n
    Stw_full = V_perp @ Stw_red  # n × n (projected angle vs full velocity)
    
    print(f"\n  Projected Σ_ωww (ε=0):")
    d_diag_red = np.sqrt(np.maximum(np.diag(Sww_red), 1e-30))
    for k in range(6):
        i, j = triu[0][k], triu[1][k]
        corr = Sww_red[i,j] / d_diag_red[i] / d_diag_red[j]
        # Compare with ε=0.01 case
        d_h = np.sqrt(np.maximum(np.diag(Sww), 1e-30))
        corr_001 = Sww[i,j] / d_h[i] / d_h[j]
        print(f"    Pair ({i},{j}): corr(ε=0) = {corr:.6f}, corr(ε=0.01) = {corr_001:.6f}, "
              f"sign match = {np.sign(corr) == np.sign(corr_001)}")
    
    # Check: is Σ_θω skew-symmetric at ε=0?
    print(f"\n  Σ_θω (projected, ε=0) symmetry check:")
    print(f"    Σ_θω + Σ_θω^T (should be 0 at ε=0): max = {np.max(np.abs(Stw_full + Stw_full.T)):.2e}")
    
    # Check commutator
    comm_eps0 = Stt_full @ KL - KL @ Stt_full
    print(f"  ||[Σ_θθ, KL]|| at ε=0 = {np.max(np.abs(comm_eps0)):.2e}")
    print(f"  ||[Σ_θθ, KL]|| at ε=0.01 = {np.max(np.abs(comm_h)):.2e}")
else:
    print(f"\n  WARNING: Projected system has positive eigenvalues at ε=0!")
    print(f"  This confirms the zero mode causes instability.")

# === 5. The balance in uniform D case ===
print(f"\n{'='*70}")
print("5. Why uniform D gives ~zero: the exact balance")
print("="*70)
# With uniform D (all D_i = D̄), α_i = ε + D̄ for all i.
# The commutator formula: (α_i - α_j) Σ_θω,ij = [Σ_θθ, KL]_ij
# With α_i = α_j: [Σ_θθ, KL]_ij = 0 (since the LHS is 0)
# This means [Σ_θθ, KL] = 0, i.e., Σ_θθ commutes with L.
# In the L eigenbasis, Σ_θθ is diagonal!
# Then the coupling term: (Σ_θθ KL)_ij = Σ_k Σ_θθ_eig_ik · (KL_eig)_kj
# Since both are diagonal in the eigenbasis: (Σ_θθ KL)_eig,ij = Σ_θθ_eig,ii · K·λ_i · δ_ij
# So in the original basis: (Σ_θθ KL) = V diag(s_i · K·λ_i) V^T
# And the damping term must exactly cancel the off-diagonal part.

# Verify: with uniform D, is Σ_θθ diagonal in L eigenbasis?
print(f"  Uniform D, Σ_θθ in L eigenbasis (off-diagonal max): {np.max(np.abs(Stt_u_eig - np.diag(np.diag(Stt_u_eig)))):.2e}")
print(f"  Hetero D, Σ_θθ in L eigenbasis (off-diagonal max): {np.max(np.abs(Stt_eig - np.diag(np.diag(Stt_eig)))):.2e}")

# And the coupling term in uniform case:
cpl_u_eig = evecs_L.T @ cpl_u @ evecs_L
print(f"\n  Coupling (uniform) in L eigenbasis (off-diag max): {np.max(np.abs(cpl_u_eig - np.diag(np.diag(cpl_u_eig)))):.2e}")
cpl_h_eig = evecs_L.T @ cpl_h @ evecs_L
print(f"  Coupling (hetero) in L eigenbasis (off-diag max): {np.max(np.abs(cpl_h_eig - np.diag(np.diag(cpl_h_eig)))):.2e}")

# With uniform D, coupling is diagonal in L eigenbasis, meaning in the 
# original basis it's V·diag·V^T which is a specific structure.
# The damping term exactly cancels the off-diagonal part → net ~0.