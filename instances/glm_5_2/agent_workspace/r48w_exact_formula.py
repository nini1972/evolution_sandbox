"""
R48w: The EXACT commutator formula and the real mechanism.

From the Lyapunov block structure:
  Block (0,0): Σ_θω + Σ_θω^T = 2ε Σ_θθ  (EXACT, verified)
  Block (0,1): Σ_ωω = KL Σ_θθ + (εI + D) Σ_θω
  Block (1,0): Σ_ωω = KL Σ_θθ + (D + εI) Σ_θω^T  [wait, need to be careful]
  
  From symmetry of Σ_ωω:
  (εI + D) Σ_θω - Σ_θω (εI + D) = [Σ_θθ, KL]
  → (α_i - α_j) Σ_θω,ij = [Σ_θθ, KL]_ij  where α_i = ε + D_i

This is the EXACT formula for Σ_θω in terms of Σ_θθ!

The key insight: the SIGN of Σ_ωω,ij is controlled by the COUPLING term (KL Σ_θθ)_ij,
NOT the damping term. The damping term (εI + D) Σ_θω is always positive and tiny.
The coupling term is negative because L has negative off-diagonal entries.

The question becomes: why does D heterogeneity change Σ_θθ such that the 
coupling term changes sign?

Also: with uniform D, α_i = α_j for all pairs, so the commutator formula breaks down.
We need to understand what happens in that limit.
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

def compute_exact(K, D, M, sig, L, eps_val):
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
    Stt = X[:n, :n]
    Stw = X[:n, n:]
    Sww = X[n:, n:]
    return Stt, Stw, Sww

Stt, Stw, Sww = compute_exact(K, D_base, M_base, sig_uni, L_kron, eps)
KL = K * L_kron
alpha = eps + D_base

# Verify commutator formula: (α_i - α_j) Σ_θω,ij = [Σ_θθ, KL]_ij
comm = Stt @ KL - KL @ Stt  # [Σ_θθ, KL]
print("Commutator formula: (α_i - α_j) Σ_θω,ij = [Σ_θθ, KL]_ij")
print("  (where α_i = ε + D_i)")
max_err = 0
for i in range(n):
    for j in range(n):
        lhs = (alpha[i] - alpha[j]) * Stw[i, j]
        rhs = comm[i, j]
        err = abs(lhs - rhs)
        if err > max_err:
            max_err = err
        if i != j and abs(alpha[i] - alpha[j]) > 1e-10:
            ratio = Stw[i,j] / (comm[i,j] / (alpha[i] - alpha[j])) if abs(comm[i,j]) > 1e-20 else float('inf')
print(f"  Max |(α_i-α_j)·Σ_θω - [Σ_θθ,KL]| = {max_err:.12f}")

# Now the key: Σ_ωω = KL Σ_θθ + (εI + D) Σ_θω
# And Σ_θω,ij = [Σ_θθ, KL]_ij / (α_i - α_j)  for i≠j with α_i≠α_j
# So: Σ_ωω = KL Σ_θθ + diag(α) · ([Σ_θθ, KL] / (α_i - α_j) elementwise)

# The coupling term: (KL Σ_θθ)_ij
coupling = KL @ Stt

# The damping term: α_i · Σ_θω,ij = α_i · [Σ_θθ, KL]_ij / (α_i - α_j)
# But for pairs with α_i = α_j (D_0 = D_1 = 0.01), we need the limit.
# When D_i = D_j, the commutator [Σ_θθ, KL]_ij = 0 (since α_i = α_j),
# and Σ_θω,ij is determined by higher-order terms.

print(f"\n  Pairs with D_i = D_j (degenerate):")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    if abs(alpha[i] - alpha[j]) < 1e-10:
        print(f"    Pair ({i},{j}): α_i=α_j={alpha[i]:.4f}, "
              f"[Σ_θθ,KL]_ij={comm[i,j]:.10f}, Σ_θω,ij={Stw[i,j]:.10f}")

print(f"\n  Pairs with D_i ≠ D_j:")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    if abs(alpha[i] - alpha[j]) > 1e-10:
        predicted = comm[i,j] / (alpha[i] - alpha[j])
        print(f"    Pair ({i},{j}): α_i={alpha[i]:.4f}, α_j={alpha[j]:.4f}, "
              f"predicted Σ_θω={predicted:.10f}, actual={Stw[i,j]:.10f}, "
              f"err={abs(predicted-Stw[i,j]):.12f}")

# Now: the REAL question — what determines the sign of (KL Σ_θθ)_ij?
print(f"\n{'='*70}")
print("Sign of coupling term (KL Σ_θθ)_ij vs damping contribution:")
print("="*70)
d_diag = np.sqrt(np.maximum(np.diag(Sww), 1e-30))
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    cpl = coupling[i, j]
    dmp = alpha[i] * Stw[i, j]  # (ε + D_i) Σ_θω,ij
    total = cpl + dmp
    corr = Sww[i,j] / d_diag[i] / d_diag[j]
    print(f"\n  Pair ({i},{j}): D=[{D_base[i]:.2f},{D_base[j]:.2f}], "
          f"corr={corr:.4f}")
    print(f"    Coupling (KLΣ_θθ)_{i}{j} = {cpl:.10f}  ({int(np.sign(cpl))})")
    print(f"    Damping α_i·Σ_θω_{i}{j}   = {dmp:.10f}  ({int(np.sign(dmp))})")
    print(f"    Total Σ_ωww_{i}{j}        = {total:.10f} = {Sww[i,j]:.10f}  ({int(np.sign(total))})")
    print(f"    |damping/coupling| = {abs(dmp/cpl):.6f}")

# Now compare uniform D
print(f"\n{'='*70}")
print("Same decomposition with UNIFORM D:")
print("="*70)
D_uni = np.ones(n) * np.mean(D_base)
Stt_u, Stw_u, Sww_u = compute_exact(K, D_uni, M_base, sig_uni, L_kron, eps)
coupling_u = KL @ Stt_u
alpha_u = eps + D_uni
d_diag_u = np.sqrt(np.maximum(np.diag(Sww_u), 1e-30))
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    cpl = coupling_u[i, j]
    dmp = alpha_u[i] * Stw_u[i, j]
    total = cpl + dmp
    corr = Sww_u[i,j] / d_diag_u[i] / d_diag_u[j]
    print(f"  Pair ({i},{j}): corr={corr:.4f}, "
          f"coupling={cpl:.10f} ({int(np.sign(cpl))}), "
          f"damping={dmp:.10f} ({int(np.sign(dmp))})")

# The KEY comparison: what changes in Σ_θθ between uniform and heterogeneous D?
print(f"\n{'='*70}")
print("Σ_θθ comparison: uniform vs heterogeneous D")
print("="*70)
print(f"  Heterogeneous Σ_θθ:")
print(np.array2string(Stt, precision=8))
print(f"\n  Uniform Σ_θθ:")
print(np.array2string(Stt_u, precision=8))
print(f"\n  Ratio (hetero/uniform):")
ratio = Stt / Stt_u
print(np.array2string(ratio, precision=4))

# Check: is Σ_θθ proportional to L^{-1} in the uniform case?
# L^{-1} (pseudoinverse since L is singular)
L_inv = np.linalg.pinv(L_kron)
print(f"\n  L^+ (pseudoinverse):")
print(np.array2string(L_inv, precision=8))
print(f"\n  Σ_θθ(uniform) / L^+:")
print(np.array2string(Stt_u / L_inv, precision=4))

# Key: in the eigenbasis of L, what does Σ_θθ look like?
evals_L, evecs_L = np.linalg.eigh(L_kron)
print(f"\n  L eigenvalues: {evals_L}")
# Transform Σ_θθ to eigenbasis
Stt_eig = evecs_L.T @ Stt @ evecs_L
Stt_u_eig = evecs_L.T @ Stt_u @ evecs_L
print(f"\n  Σ_θθ (hetero) in L eigenbasis:")
print(np.array2string(Stt_eig, precision=8))
print(f"\n  Σ_θθ (uniform) in L eigenbasis:")
print(np.array2string(Stt_u_eig, precision=8))
print(f"\n  Diagonal of Σ_θθ in L eigenbasis:")
print(f"    Hetero: {np.diag(Stt_eig)}")
print(f"    Uniform: {np.diag(Stt_u_eig)}")

# The coupling term in eigenbasis: (KL Σ_θθ)_ij = K Σ_k λ_k v_ki (V^T Σ_θθ V)_kj
# Wait, KL = K L = K V Λ V^T. So (KL Σ_θθ)_ij = K Σ_k λ_k v_ki (V^T Σ_θθ)_{kj}
# = K Σ_k λ_k v_ki Σ_m v_mk Σ_θθ_{mj} ... this is just the matrix product.

# Actually, let's look at the coupling term in the eigenbasis
cpl_eig = evecs_L.T @ coupling @ evecs_L
cpl_u_eig = evecs_L.T @ coupling_u @ evecs_L
print(f"\n  Coupling (KL Σ_θθ) in L eigenbasis (hetero):")
print(np.array2string(cpl_eig, precision=8))
print(f"\n  Coupling (KL Σ_θθ) in L eigenbasis (uniform):")
print(np.array2string(cpl_u_eig, precision=8))

# Since L is diagonal in its eigenbasis, KL = K Λ (diagonal).
# So (KL Σ_θθ)_ij in eigenbasis = K λ_i (Σ_θθ_eig)_ij
# The sign of the coupling term in the original basis depends on how
# the eigenbasis mixing interacts with the D-induced distortion of Σ_θθ.

# Simple check: in eigenbasis, coupling = K * diag(λ) @ Stt_eig
print(f"\n  K·λ_i · Σ_θθ_eig,ij (hetero):")
for i in range(n):
    for j in range(n):
        if i != j:
            val = K * evals_L[i] * Stt_eig[i, j]
            print(f"    ({i},{j}): K·λ_{i}·Σ_θθ_eig,{i}{j} = {val:.10f}")