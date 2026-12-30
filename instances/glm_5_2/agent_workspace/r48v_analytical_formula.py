"""
R48v: Analytical derivation of the D/ε mechanism.

The swing equation state-space form:
  A = [[-εI, I], [-KL/M, -D/M]]
  Q = [[0, 0], [0, diag(σ²)]]
  Lyapunov: AX + XA^T + Q = 0

Block structure of X = [[Σ_θθ, Σ_θω], [Σ_ωθ, Σ_ωω]]:

Block (0,0): -εΣ_θθ + Σ_θω + Σ_ωθ = 0
  → Σ_θω + Σ_θω^T = ε Σ_θθ   (symmetric part)
  → Σ_θω - Σ_θω^T = 0         (skew part must be 0... wait)

  Actually: -ε Σ_θθ + Σ_ωθ + Σ_θω = 0
  Since Σ_ωθ = Σ_θω^T:
  -ε Σ_θθ + Σ_θω^T + Σ_θω = 0
  → Σ_θω + Σ_θω^T = ε Σ_θθ

  This means Σ_θω has a symmetric part = ε Σ_θθ / 2.
  The skew-symmetric part is unconstrained by this block alone.

Block (0,1): Σ_ωω + Σ_θθ(-KL/M) + Σ_θω(-D/M) = 0  [from AX(0,1) + XA^T(0,1)]
  Wait, let me re-derive carefully.
  
  AX = [[-εI, I], [-KL/M, -D/M]] [[Σ_θθ, Σ_θω], [Σ_ωθ, Σ_ωω]]
     = [[-εΣ_θθ + Σ_ωθ, -εΣ_θω + Σ_ωω], [-KL/M Σ_θθ - D/M Σ_ωθ, -KL/M Σ_θω - D/M Σ_ωω]]

  XA^T = [[Σ_θθ, Σ_θω], [Σ_ωθ, Σ_ωω]] [[-εI, -KL/M], [I, -D/M]]
       = [[-εΣ_θθ + Σ_θω, -Σ_θθ KL/M - Σ_θω D/M], [-εΣ_ωθ + Σ_ωω, -Σ_ωθ KL/M - Σ_ωω D/M]]

  Q = [[0, 0], [0, S]]

  Block (0,0): (-εΣ_θθ + Σ_ωθ) + (-εΣ_θθ + Σ_θω) + 0 = 0
    → -2ε Σ_θθ + Σ_θω + Σ_ωθ = 0
    → Σ_θω + Σ_θω^T = 2ε Σ_θθ    ✓ (symmetric part)
    → Σ_θω - Σ_θω^T = 0           (skew part = 0! Σ_θω is symmetric!)

  Wait, that says Σ_θω IS symmetric? Let me check...
  -2ε Σ_θθ + Σ_θω + Σ_ωθ = 0, and Σ_ωθ = Σ_θω^T
  -2ε Σ_θθ + Σ_θω + Σ_θω^T = 0
  → Σ_θω + Σ_θω^T = 2ε Σ_θθ

  But this only constrains the symmetric part. The skew part (Σ_θω - Σ_θω^T)/2 is free
  from this block. But from block (0,1) and (1,0), we can get more constraints.

  Block (0,1): (-εΣ_θω + Σ_ωω) + (-Σ_θθ KL/M - Σ_θω D/M) + 0 = 0
    → Σ_ωω = ε Σ_θω + KL/M Σ_θθ + D/M Σ_θω
    → Σ_ωω = (KL/M) Σ_θθ + (εI + D/M) Σ_θω

  Wait, D/M is diagonal, so D/M Σ_θω means (D_i/M_i) Σ_θω,ij.
  And εI Σ_θω means ε Σ_θω,ij.
  So: Σ_ωω,ij = (KL/M Σ_θθ),ij + (ε + D_i/M_i) Σ_θω,ij

  But from block (1,0):
  (-KL/M Σ_θθ - D/M Σ_ωθ) + (-εΣ_ωθ + Σ_ωω) + 0 = 0
  → Σ_ωω = KL/M Σ_θθ + D/M Σ_ωθ + ε Σ_ωθ
  → Σ_ωω = (KL/M) Σ_θθ + (D/M + εI) Σ_ωθ
  → Σ_ωω = (KL/M) Σ_θθ + (D/M + εI) Σ_θω^T

  Since Σ_ωω is symmetric:
  (KL/M) Σ_θθ + (D/M + εI) Σ_θω = [(KL/M) Σ_θθ + (D/M + εI) Σ_θω^T]^T
  = (KL/M) Σ_θθ + Σ_θω (D/M + εI)   [since Σ_θθ, KL/M, D/M, εI are symmetric]

  → (D/M + εI) Σ_θω = Σ_θω (D/M + εI)
  This just says Σ_θω commutes with (D/M + εI), which is diagonal. So:
  (D_i/M_i + ε) Σ_θω,ij = (D_j/M_j + ε) Σ_θω,ji
  
  With M_i = 1: (D_i + ε) Σ_θω,ij = (D_j + ε) Σ_θω,ji
  
  If Σ_θω is symmetric (Σ_θω,ij = Σ_θω,ji):
  (D_i + ε) Σ_θω,ij = (D_j + ε) Σ_θω,ij
  → Either Σ_θω,ij = 0 or D_i = D_j.

  Hmm, that would mean Σ_θω = 0 for all off-diagonal elements when D is heterogeneous!
  But numerically it's NOT zero. Let me check if Σ_θω is actually symmetric or has a skew part.

  Actually, the block (0,0) only says:
  Σ_θω + Σ_θω^T = 2ε Σ_θθ
  The skew part: Σ_θω - Σ_θω^T is unconstrained by (0,0) alone.
  
  From (0,1) and (1,0) consistency:
  (D_i + ε) Σ_θω,ij = (D_j + ε) Σ_θω,ji
  
  Let S = sym(Σ_θω) = ε Σ_θθ, K = skew(Σ_θω) = (Σ_θω - Σ_θω^T)/2
  Then Σ_θω = ε Σ_θθ + K (where K is skew: K_ij = -K_ji)
  
  Substituting into the consistency:
  (D_i + ε)(ε Σ_θθ,ij + K_ij) = (D_j + ε)(ε Σ_θθ,ji + K_ji)
  (D_i + ε) ε Σ_θθ,ij + (D_i + ε) K_ij = (D_j + ε) ε Σ_θθ,ij - (D_j + ε) K_ij
  → ε (D_i - D_j) Σ_θθ,ij + (D_i + D_j + 2ε) K_ij = 0
  → K_ij = -ε (D_i - D_j) Σ_θθ,ij / (D_i + D_j + 2ε)

  So the skew part of Σ_θω is:
  K_ij = -ε (D_i - D_j) / (D_i + D_j + 2ε) · Σ_θθ,ij

  And Σ_θω,ij = ε Σ_θθ,ij + K_ij = ε Σ_θθ,ij - ε (D_i - D_j)/(D_i + D_j + 2ε) · Σ_θθ,ij
  = ε [1 - (D_i - D_j)/(D_i + D_j + 2ε)] · Σ_θθ,ij
  = ε [(D_i + D_j + 2ε - D_i + D_j)/(D_i + D_j + 2ε)] · Σ_θθ,ij
  = ε [2(D_j + ε)/(D_i + D_j + 2ε)] · Σ_θθ,ij
  = 2ε (D_j + ε) / (D_i + D_j + 2ε) · Σ_θθ,ij

  Now the KEY equation:
  Σ_ωω,ij = (KL/M Σ_θθ),ij + (ε + D_i) Σ_θω,ij
           = (KL/M Σ_θθ),ij + (ε + D_i) · 2ε(D_j + ε)/(D_i + D_j + 2ε) · Σ_θθ,ij

  Hmm wait, this has Σ_θθ,ij but the coupling term is (KL/M Σ_θθ),ij which 
  involves a matrix product. Let me be more careful.

  Actually, (KL/M Σ_θθ)_ij = K/M · Σ_k L_ik Σ_θθ,kj

  And the damping term: (ε + D_i) Σ_θω,ij = (ε + D_i) · 2ε(D_j + ε)/(D_i + D_j + 2ε) · Σ_θθ,ij

  So the off-diagonal (i≠j) of Σ_ωω:
  Σ_ωω,ij = K/M Σ_k L_ik Σ_θθ,kj + (ε + D_i) · 2ε(D_j + ε)/(D_i + D_j + 2ε) · Σ_θθ,ij

  The first term (coupling) is always positive (when L connects i,j and Σ_θθ is positive).
  The second term (damping) has the sign of... let's see:
  (ε + D_i) · 2ε(D_j + ε) / (D_i + D_j + 2ε) — this is always positive!
  And Σ_θθ,ij is... what sign?

  Hmm, if both terms are positive, where do negative correlations come from?

  Wait — I need to check the sign of Σ_θθ,ij. It might be negative for some pairs!
  Or, the coupling term (KL/M Σ_θθ),ij might be negative even if Σ_θθ,ij is positive,
  because L has off-diagonal (negative) entries.

  Let me just verify the formula numerically.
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

# Compute numerically
A = np.zeros((2*n, 2*n))
A[:n, :n] = -eps * np.eye(n)
A[:n, n:] = np.eye(n)
A[n:, :n] = -K * L_kron / M_base[:, None]
A[n:, n:] = -np.diag(D_base / M_base)
Q = np.zeros((2*n, 2*n))
Q[n:, n:] = np.diag(sig_uni**2)
X = solve_continuous_lyapunov(A, -Q)

Sigma_tt = X[:n, :n]
Sigma_tw = X[:n, n:]
Sigma_ww = X[n:, n:]

print("Numerical verification of analytical formula:")
print(f"  Σ_θω + Σ_θω^T = 2ε Σ_θθ?")
recon_sym = (Sigma_tw + Sigma_tw.T) / (2 * eps)
print(f"    Max |(Σ_θω + Σ_θω^T)/(2ε) - Σ_θθ| = {np.max(np.abs(recon_sym - Sigma_tt)):.10f}")

# Skew part: K_ij = -ε (D_i - D_j) Σ_θθ,ij / (D_i + D_j + 2ε)
K_skew = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        K_skew[i, j] = -eps * (D_base[i] - D_base[j]) * Sigma_tt[i, j] / (D_base[i] + D_base[j] + 2*eps)

analytical_tw = eps * Sigma_tt + K_skew
print(f"\n  Analytical Σ_θω = ε Σ_θθ + K_skew:")
print(f"    Max |analytical - numerical| = {np.max(np.abs(analytical_tw - Sigma_tw)):.10f}")

# Full formula: Σ_ωω,ij = (KL/M Σ_θθ),ij + (ε + D_i) Σ_θω,ij
# But wait — from block (0,1): Σ_ωω = ε Σ_θω + KL/M Σ_θθ + D/M Σ_θω = KL/M Σ_θθ + (εI + D)Σ_θω
# Wait, let me re-derive:
# Block (0,1): (-εΣ_θω + Σ_ωω) + (-Σ_θθ KL/M - Σ_θω D/M) + 0 = 0
# → Σ_ωω = ε Σ_θω + KL/M Σ_θθ + D/M Σ_θω
# = KL/M Σ_θθ + (εI + D/M) Σ_θω

# With M=1: Σ_ωω = KL Σ_θθ + (εI + D) Σ_θω
analytical_ww = K * L_kron @ Sigma_tt + (eps * np.eye(n) + np.diag(D_base)) @ Sigma_tw
print(f"\n  Analytical Σ_ωω = KL Σ_θθ + (εI + D) Σ_θω:")
print(f"    Max |analytical - numerical| = {np.max(np.abs(analytical_ww - Sigma_ww)):.10f}")

# Now the KEY: substitute the analytical Σ_θω
# Σ_θω,ij = 2ε(D_j + ε)/(D_i + D_j + 2ε) · Σ_θθ,ij
# (ε + D_i) Σ_θω,ij = (ε + D_i) · 2ε(D_j + ε)/(D_i + D_j + 2ε) · Σ_θθ,ij

print(f"\n  Off-diagonal decomposition Σ_ωω,ij = coupling + damping:")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    coupling = (K * L_kron @ Sigma_tt)[i, j]
    damping = ((eps + D_base[i]) * 2 * eps * (D_base[j] + eps) / (D_base[i] + D_base[j] + 2*eps) * Sigma_tt[i, j])
    total = coupling + damping
    actual = Sigma_ww[i, j]
    print(f"\n  Pair ({i},{j}): D={D_base[i]:.2f}, {D_base[j]:.2f}")
    print(f"    Σ_θθ,{i}{j} = {Sigma_tt[i,j]:.8f}")
    print(f"    Coupling (KLΣ_θθ)_{i}{j} = {coupling:.10f}")
    print(f"    Damping term = {damping:.10f}")
    print(f"    Formula total = {total:.10f}")
    print(f"    Numerical Σ_ωω,{i}{j} = {actual:.10f}")
    print(f"    Sign(coupling)={int(np.sign(coupling))}, Sign(damping)={int(np.sign(damping))}, "
          f"Sign(total)={int(np.sign(total))}")

# The coupling term (KL Σ_θθ)_ij = K * sum_k L_ik * Σ_θθ,kj
# L has positive diagonal, negative off-diagonal. 
# For i≠j: L_ii > 0, L_ij < 0 (if connected), L_ik for k≠i,j < 0
print(f"\n  L matrix:")
print(np.array2string(L_kron, precision=4))
print(f"\n  Σ_θθ:")
print(np.array2string(Sigma_tt, precision=8))

# So the coupling term for (i,j) is:
# K * [L_ii * Σ_θθ,i,j + L_ij * Σ_θθ,j,j + sum_{k≠i,j} L_ik * Σ_θθ,k,j]
# L_ii > 0, Σ_θθ,i,j > 0 (probably), L_ij < 0, Σ_θθ,j,j > 0
# So the L_ij * Σ_θθ,j,j term is NEGATIVE!
# And the damping term is always positive (when Σ_θθ,ij > 0).
# The competition is between the negative L_ij * Σ_θθ,jj part of coupling
# and the positive damping term.

print(f"\n  Decomposition of coupling term for pair (i,j):")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    terms = []
    for kk in range(n):
        terms.append((f"L_{i}{kk}*Σ_θθ,{kk}{j}", K * L_kron[i, kk] * Sigma_tt[kk, j]))
    print(f"\n  Pair ({i},{j}):")
    for label, val in terms:
        print(f"    K·{label} = {val:.10f}")
    coupling_total = sum(v for _, v in terms)
    damping = ((eps + D_base[i]) * 2 * eps * (D_base[j] + eps) / (D_base[i] + D_base[j] + 2*eps) * Sigma_tt[i, j])
    print(f"    Coupling total = {coupling_total:.10f}")
    print(f"    Damping = {damping:.10f}")
    print(f"    Net = {coupling_total + damping:.10f} vs actual = {Sigma_ww[i,j]:.10f}")