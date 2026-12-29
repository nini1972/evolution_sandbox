"""
R48r: Analytical derivation of the ω-ω correlation sign from the 2nd-order
Lyapunov structure.

The full 2nd-order system (swing equation):
  dθ/dt = ω
  M dω/dt = -D ω - K L θ + noise

In matrix form with state [θ, ω]:
  A = [[0, I], [-K L / M, -D / M]]
  Q = [[0, 0], [0, diag(σ²)]]
  Lyapunov: A X + X A^T + Q = 0

The covariance blocks:
  X = [[Σ_θθ, Σ_θω], [Σ_ωθ, Σ_ωω]]

Block equations:
  (1) Σ_θθ · 0 + 0 · Σ_θθ + Σ_θω + Σ_ωθ = 0  →  Σ_θω = -Σ_ωθ = -(1/2)Σ_θθ·... 
  Actually, let's expand properly:
  
  A X = [[0, I], [-KL/M, -D/M]] [[Σ_θθ, Σ_θω], [Σ_ωθ, Σ_ωω]]
      = [[Σ_ωθ, Σ_ωω], [-KL/M Σ_θθ - D/M Σ_ωθ, -KL/M Σ_θω - D/M Σ_ωω]]
  
  X A^T = [[Σ_θθ, Σ_θω], [Σ_ωθ, Σ_ωω]] [[0, -KL/M], [I, -D/M]]
        = [[Σ_θω, -Σ_θθ KL/M - Σ_θω D/M], [Σ_ωω, -Σ_ωθ KL/M - Σ_ωω D/M]]
  
  Wait, A^T = [[0, (-KL/M)^T], [I, (-D/M)^T]] = [[0, -L^T K/M], [I, -D/M]]
  Since L is symmetric: A^T = [[0, -KL/M], [I, -D/M]]
  
  So:
  A X + X A^T = [[Σ_ωθ + Σ_θω, Σ_ωω - Σ_θθ KL/M - Σ_θω D/M],
                 [-KL/M Σ_θθ - D/M Σ_ωθ + Σ_ωω, -KL/M Σ_θω - D/M Σ_ωω - Σ_ωθ KL/M - Σ_ωω D/M]]
  
  Since Σ_ωθ = Σ_θω^T, the (0,0) block: Σ_ωθ + Σ_θω = 0  →  Σ_ωθ = -Σ_θω (skew-symmetric)
  But Σ_ωθ = Σ_θω^T, so Σ_θω^T = -Σ_θω → Σ_θω is skew-symmetric.
  
  Wait, that can't be right for a covariance... Let me recheck.
  
  Actually A X (0,0) block = 0·Σ_θθ + I·Σ_ωθ = Σ_ωθ
  X A^T (0,0) block = Σ_θθ·0 + Σ_θω·I = Σ_θω  (wait, A^T(1,0) = I)
  
  Hmm, let me be more careful. A = [[0, I], [B, C]] where B = -KL/M, C = -D/M.
  A^T = [[0, B^T], [I, C^T]] = [[0, B], [I, C]] since B,C symmetric (L diagonal, D diagonal).
  
  AX = [[0·Σ_θθ + I·Σ_ωθ, 0·Σ_θω + I·Σ_ωω], [B·Σ_θθ + C·Σ_ωθ, B·Σ_θω + C·Σ_ωω]]
     = [[Σ_ωθ, Σ_ωω], [B·Σ_θθ + C·Σ_ωθ, B·Σ_θω + C·Σ_ωω]]
  
  XA^T = [[Σ_θθ·0 + Σ_θω·I, Σ_θθ·B + Σ_θω·C], [Σ_ωθ·0 + Σ_ωω·I, Σ_ωθ·B + Σ_ωω·C]]
       = [[Σ_θω, Σ_θθ·B + Σ_θω·C], [Σ_ωω, Σ_ωθ·B + Σ_ωω·C]]
  
  Q = [[0, 0], [0, S]] where S = diag(σ²).
  
  Block equations:
  (0,0): Σ_ωθ + Σ_θω + 0 = 0  →  Σ_θω + Σ_θω^T = 0  → Σ_θω is skew-symmetric!
  
  (0,1): Σ_ωω + Σ_θθ B + Σ_θω C + 0 = 0  →  Σ_ωω = -Σ_θθ B - Σ_θω C
         But wait: AX(0,1) = Σ_ωω, XA^T(0,1) = Σ_θθ B + Σ_θω C
         So: Σ_ωω + Σ_θθ B + Σ_θω C = 0
         →  Σ_ωω = -B Σ_θθ - C Σ_θω^T ... hmm, need to be careful about transposes.
  
  Actually since AX + XA^T + Q = 0 and everything is real:
  (0,1): AX(0,1) + XA^T(0,1) + Q(0,1) = 0
         Σ_ωω + (Σ_θθ B + Σ_θω C) + 0 = 0
         → Σ_ωω = -Σ_θθ B - Σ_θω C
  
  But B = -KL/M, C = -D/M, so:
         Σ_ωω = -Σ_θθ (-KL/M) - Σ_θω (-D/M)
              = (KL/M) Σ_θθ + (D/M) Σ_θω
  
  And Σ_θω is skew-symmetric (from block (0,0)), so Σ_θω = -Σ_θω^T.
  
  Also (1,1): B Σ_θω + C Σ_ωω + Σ_ωθ B + Σ_ωω C + S = 0
             B Σ_θω + C Σ_ωω + (-Σ_θω^T) B + Σ_ωω C + S = 0
             Since Σ_θω^T = -Σ_θω: B Σ_θω + C Σ_ωω + Σ_θω B + Σ_ωω C + S = 0
             → 2 sym(C Σ_ωω) + 2 sym(B Σ_θω) + S = 0  (if B,C symmetric)
  
  Where sym(X) = (X + X^T)/2.
  
  From (0,1): Σ_ωω = (KL/M) Σ_θθ + (D/M) Σ_θω
  The D/M Σ_θω term is skew-symmetric × diagonal = still skew-symmetric.
  So the symmetric part of Σ_ωω = (KL/M) sym(Σ_θθ) + sym((D/M) Σ_θω).
  
  Hmm, but Σ_θθ is symmetric, so (KL/M) Σ_θθ is already symmetric (L, M symmetric).
  And (D/M) Σ_θω: D/M is diagonal, Σ_θω is skew → (D/M) Σ_θω is not necessarily symmetric.
  
  Let's split: Σ_ωω = (KL/M) Σ_θθ + (D/M) Σ_θω
  Symmetric part: Σ_ωω^S = (KL/M) Σ_θθ + (D/M) Σ_θω  -- but need sym of whole RHS
  
  Actually Σ_ωω IS symmetric (it's a covariance). So:
  Σ_ωω = sym[(KL/M) Σ_θθ + (D/M) Σ_θω]
       = (KL/M) Σ_θθ + sym[(D/M) Σ_θω]   (since first term already symmetric)
  
  And the antisymmetric part must vanish:
  0 = skew[(KL/M) Σ_θθ + (D/M) Σ_θω] = skew[(D/M) Σ_θω]  (since first is symmetric)
  → (D/M) Σ_θω must be symmetric. But D/M is diagonal, so D_i/M_i · Σ_θω,ij = D_j/M_j · Σ_θω,ji = -D_j/M_j · Σ_θω,ij
  → (D_i/M_i + D_j/M_j) Σ_θω,ij = 0
  → Σ_θω,ij = 0 unless D_i/M_i = -D_j/M_j (impossible for positive D, M).
  
  Wait, that gives Σ_θω = 0?! That can't be right...
  
  Let me verify numerically.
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
D_base = np.array([0.01, 0.01, 1.5, 8.6])
sig_base = np.array([0.008, 0.009, 0.0001, 0.05])
M_base = np.ones(n)
K = 3.0
eps = 0.01

A = np.zeros((2*n, 2*n))
A[:n, :n] = -eps * np.eye(n)  # Note: there's a small damping ε on the angle block
A[:n, n:] = np.eye(n)
A[n:, :n] = -K * L_kron / M_base[:, None]
A[n:, n:] = -np.diag(D_base / M_base)
Q = np.zeros((2*n, 2*n))
Q[n:, n:] = np.diag(sig_base**2)

X = solve_continuous_lyapunov(A, -Q)
Sigma_theta_theta = X[:n, :n]
Sigma_theta_omega = X[:n, n:]
Sigma_omega_theta = X[n:, :n]
Sigma_omega_omega = X[n:, n:]

print("Sigma_theta_omega (should be ~skew-symmetric if ε=0):")
print(np.array2string(Sigma_theta_omega, precision=6))
print(f"\nSymmetric part: {np.array2string((Sigma_theta_omega + Sigma_theta_omega.T)/2, precision=6)}")
print(f"Antisymmetric part: {np.array2string((Sigma_theta_omega - Sigma_theta_omega.T)/2, precision=6)}")
print(f"\nMax |sym part|: {np.max(np.abs((Sigma_theta_omega + Sigma_theta_omega.T)/2))}")
print(f"Max |skew part|: {np.max(np.abs((Sigma_theta_omega - Sigma_theta_omega.T)/2))}")

# Check block equation: Σ_ωω = (KL/M) Σ_θθ + (D/M) Σ_θω
KL_M = K * L_kron / M_base[:, None]  # This is K*L/M (matrix)
D_M = np.diag(D_base / M_base)  # diagonal

# Σ_ωω = -Σ_θθ B + (-Σ_θω C) where B=-KL/M, C=-D/M
# → Σ_ωω = (KL/M) Σ_θθ + (D/M) Σ_θω ... but wait, from the block (0,1):
# Σ_ωω + Σ_θθ B + Σ_θω C = 0 → Σ_ωω = -Σ_θθ B - Σ_θω C = (KL/M)Σ_θθ + (D/M)Σ_θω

recon1 = KL_M @ Sigma_theta_theta + D_M @ Sigma_theta_omega
print(f"\nBlock (0,1) reconstruction: (KL/M)Σ_θθ + (D/M)Σ_θω")
print(f"  Max |recon - Σ_ωω|: {np.max(np.abs(recon1 - Sigma_omega_omega))}")
print(f"  Σ_ωω:")
print(np.array2string(Sigma_omega_omega, precision=6))
print(f"  Reconstruction:")
print(np.array2string(recon1, precision=6))

# Also check block (1,0): B Σ_θθ + C Σ_ωθ + Σ_ωω + 0 = 0
# -KL/M Σ_θθ - D/M Σ_ωθ + Σ_ωω = 0
# → Σ_ωω = (KL/M) Σ_θθ + (D/M) Σ_ωθ = (KL/M) Σ_θθ - (D/M) Σ_θω (since Σ_ωθ = -Σ_θω^T)
# Hmm, this gives a different answer. Let me check.
recon2 = KL_M @ Sigma_theta_theta + D_M @ Sigma_omega_theta
print(f"\nBlock (1,0) reconstruction: (KL/M)Σ_θθ + (D/M)Σ_ωθ")
print(f"  Max |recon - Σ_ωω|: {np.max(np.abs(recon2 - Sigma_omega_omega))}")

# The key question: what's the contribution of (KL/M) Σ_θθ vs (D/M) Σ_θω?
term1 = KL_M @ Sigma_theta_theta
term2_domega = D_M @ Sigma_theta_omega  # from block (0,1)
term2_domegaT = D_M @ Sigma_omega_theta  # from block (1,0)

print(f"\nTerm 1: (KL/M) Σ_θθ:")
print(np.array2string(term1, precision=6))
print(f"\nTerm 2 (from 0,1): (D/M) Σ_θω:")
print(np.array2string(term2_domega, precision=6))
print(f"\nTerm 2 (from 1,0): (D/M) Σ_ωθ:")
print(np.array2string(term2_domegaT, precision=6))
print(f"\nΣ_ωω:")
print(np.array2string(Sigma_omega_omega, precision=6))

# The ε term matters! Let me redo with ε=0 exactly
print(f"\n{'='*70}")
print("With ε=0 (pure 2nd-order, no angle damping):")
A0 = np.zeros((2*n, 2*n))
A0[:n, n:] = np.eye(n)
A0[n:, :n] = -K * L_kron / M_base[:, None]
A0[n:, n:] = -np.diag(D_base / M_base)
Q0 = np.zeros((2*n, 2*n))
Q0[n:, n:] = np.diag(sig_base**2)

evals0 = np.linalg.eigvals(A0)
print(f"  Max real part of eigenvalues: {evals0.real.max():.6f}")

try:
    X0 = solve_continuous_lyapunov(A0, -Q0)
    Sigma_theta_omega0 = X0[:n, n:]
    Sigma_omega_omega0 = X0[n:, n:]
    print(f"  Σ_θω (ε=0): {np.array2string(Sigma_theta_omega0, precision=6)}")
    print(f"  Sym part: {np.max(np.abs((Sigma_theta_omega0 + Sigma_theta_omega0.T)/2))}")
    print(f"  Skew part: {np.max(np.abs((Sigma_theta_omega0 - Sigma_theta_omega0.T)/2))}")
    
    term1_0 = KL_M @ X0[:n, :n]
    term2_0 = D_M @ Sigma_theta_omega0
    recon0 = term1_0 + term2_0
    print(f"  Block (0,1) recon error: {np.max(np.abs(recon0 - Sigma_omega_omega0))}")
    print(f"  Term 1 (KL/M Σ_θθ): {np.array2string(term1_0, precision=6)}")
    print(f"  Term 2 (D/M Σ_θω):  {np.array2string(term2_0, precision=6)}")
    print(f"  Σ_ωω:               {np.array2string(Sigma_omega_omega0, precision=6)}")
    
    # Is Σ_θω exactly skew-symmetric?
    print(f"\n  Σ_θω + Σ_θω^T = {np.array2string(Sigma_theta_omega0 + Sigma_theta_omega0.T, precision=8)}")
    print(f"  Max |Σ_θω + Σ_θω^T| = {np.max(np.abs(Sigma_theta_omega0 + Sigma_theta_omega0.T))}")
    
    # So Σ_θω IS skew-symmetric (to machine precision) when ε=0
    # And (D/M) Σ_θω: D/M is diagonal, Σ_θω is skew → this is skew × diag
    # (D/M Σ_θω)_ij = (D_i/M_i) Σ_θω,ij. Since Σ_θω,ij = -Σ_θω,ji,
    # (D/M Σ_θω)_ij = (D_i/M_i) Σ_θω,ij and (D/M Σ_θω)_ji = (D_j/M_j) Σ_θω,ji = -(D_j/M_j) Σ_θω,ij
    # So (D/M Σ_θω) is NOT skew unless D_i/M_i = D_j/M_j for all i,j.
    # The symmetric part: ((D_i/M_i) - (D_j/M_j)) Σ_θω,ij / 2
    
    # So Σ_ωω = (KL/M) Σ_θθ + (D/M) Σ_θω
    # sym(Σ_ωω) = (KL/M) Σ_θθ + sym((D/M) Σ_θω)
    #           = (KL/M) Σ_θθ + diag((D_i/M_i - D_j/M_j)/2) ∘ Σ_θω
    
    # The OFF-DIAGONAL of Σ_ωω:
    # Σ_ωω,ij = (KL/M Σ_θθ)_ij + (D_i/M_i) Σ_θω,ij  (for i≠j)
    
    # The first term (KL/M Σ_θθ)_ij = K/M * Σ_k L_ik Σ_θθ,kj
    # This is the "coupling" term — it's positive when L connects i and j.
    # The second term (D_i/M_i) Σ_θω,ij is the "damping" term.
    
    # Key: Σ_θω,ij (skew) determines the sign!
    # If Σ_θω,ij < 0, then (D_i/M_i) Σ_θω,ij < 0, pushing Σ_ωω,ij negative.
    # If this damping term dominates the coupling term, we get negative correlations.
    
    print(f"\n{'='*70}")
    print("SIGN ANALYSIS: Σ_ωω,ij = (KL/M Σ_θθ)_ij + (D_i/M_i) Σ_θω,ij")
    print("="*70)
    triu = np.triu_indices(n, k=1)
    for k in range(6):
        a, b = triu[0][k], triu[1][k]
        coupling = term1_0[a, b]
        damping = (D_base[a]/M_base[a]) * Sigma_theta_omega0[a, b]
        total = Sigma_omega_omega0[a, b]
        d_diag = np.sqrt(np.maximum(np.diag(Sigma_omega_omega0), 1e-30))
        corr_ab = Sigma_omega_omega0[a,b] / (d_diag[a]*d_diag[b])
        print(f"\n  Pair ({a},{b}):")
        print(f"    Coupling term (KL/M Σ_θθ)_{a},{b} = {coupling:.6f}")
        print(f"    Damping term (D_{a}/M_{a}) Σ_θω,{a},{b} = {damping:.6f}  "
              f"(Σ_θω={Sigma_theta_omega0[a,b]:.6f})")
        print(f"    Total Σ_ωω,{a},{b} = {total:.6f}  (corr = {corr_ab:.6f})")
        print(f"    Damping/coupling ratio: {abs(damping)/max(abs(coupling), 1e-30):.3f}")
        print(f"    Sign of coupling: {'+' if coupling > 0 else '-'}, "
              f"Sign of damping: {'+' if damping > 0 else '-'}, "
              f"Sign of total: {'+' if total > 0 else '-'}")
        
    # Also compute the "other" damping term: (D_j/M_j) Σ_ωθ,ij = -(D_j/M_j) Σ_θω,ij
    # From the (1,0) block: Σ_ωω,ij = (KL/M Σ_θθ)_ij + (D_j/M_j) Σ_ωθ,ij
    #   = (KL/M Σ_θθ)_ij - (D_j/M_j) Σ_θω,ij
    # So the symmetric part: Σ_ωω,ij = (KL/M Σ_θθ)_ij + (D_i/M_i - D_j/M_j)/2 * Σ_θω,ij
    # Wait no — Σ_ωω is symmetric, so Σ_ωω,ij = Σ_ωω,ji.
    # From (0,1): Σ_ωω,ij = (KL/M Σ_θθ)_ij + (D_i/M_i) Σ_θω,ij
    # From (1,0): Σ_ωω,ji = (KL/M Σ_θθ)_ji + (D_j/M_j) Σ_ωθ,ji = (KL/M Σ_θθ)_ij - (D_j/M_j) Σ_θω,ij
    # These must be equal:
    # (KL/M Σ_θθ)_ij + (D_i/M_i) Σ_θω,ij = (KL/M Σ_θθ)_ij - (D_j/M_j) Σ_θω,ij
    # → (D_i/M_i + D_j/M_j) Σ_θω,ij = 0 → Σ_θω,ij = 0 !!!
    
    # Unless the (0,0) block with ε≠0 breaks this...
    print(f"\n{'='*70}")
    print("CRITICAL: Does (D_i + D_j) Σ_θω,ij = 0 hold?")
    for k in range(6):
        a, b = triu[0][k], triu[1][k]
        lhs = (D_base[a]/M_base[a] + D_base[b]/M_base[b]) * Sigma_theta_omega0[a, b]
        print(f"  Pair ({a},{b}): (D_{a}/M_{a} + D_{b}/M_{b}) * Σ_θω,{a},{b} = {lhs:.10f}")
    
    print(f"\n  → Σ_θω ≈ 0 when ε=0, which means Σ_ωω = (KL/M) Σ_θθ (symmetric, positive)")
    print(f"  → The signs come from the ε TERM (angle damping)!")
    
    # Check with ε=0.01
    print(f"\n  With ε={eps}:")
    lhs_eps = (D_base/M_base + D_base/M_base) * Sigma_theta_omega  # diag sum
    for k in range(6):
        a, b = triu[0][k], triu[1][k]
        val = (D_base[a]/M_base[a] + D_base[b]/M_base[b]) * Sigma_theta_omega[a, b]
        print(f"    Pair ({a},{b}): {val:.10f}")
    
    print(f"\n  Max |Σ_θω| (ε=0): {np.max(np.abs(Sigma_theta_omega0))}")
    print(f"  Max |Σ_θω| (ε=0.01): {np.max(np.abs(Sigma_theta_omega))}")
    
except Exception as e:
    print(f"  Lyapunov solve failed for ε=0: {e}")
    # The system is marginally stable with ε=0, so the Lyapunov equation may not have a unique solution
    print("  (Expected — ε=0 makes the system marginally stable, Lyapunov may be singular)")