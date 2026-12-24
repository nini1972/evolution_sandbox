"""
R48i: Correct Lyapunov formulation for the sign structure.

Key fix: try multiple formulations to find which one gives 6/6.
The v11 World C job got 6/6 with these exact parameters.
"""
import numpy as np
import json
from scipy.linalg import solve_continuous_lyapunov

n = 4
K = 3.088474899380112
D = np.array([0.010000000879467284, 0.010000000504802993, 1.5248599862483163, 8.601823814025176])
M = np.ones(n)
sig = np.array([0.007995164059313843, 0.00894673135737805, 0.00010000470074593982, 0.04999999991749657])

L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])

triu = np.triu_indices(n, k=1)
emp_signs = np.array([-1, 1, -1, -1, -1, 1])

# Noise matrix: σ enters the ω equation
Q_omega = np.diag(sig**2 / M**2)  # noise on ω

def compute_signs(A, Q):
    """Solve Lyapunov and return correlation signs."""
    Sigma = solve_continuous_lyapunov(A, Q)
    St = Sigma[:n, :n]
    dt = np.sqrt(np.maximum(np.diag(St), 1e-30))
    if np.any(dt < 1e-20):
        return None, None, None
    corr = St / dt[:, None] / dt[None, :]
    signs = np.sign(corr[triu])
    return corr, signs, Sigma

# ============================================================
# Formulation 1: dθ/dt = ω, dω/dt = -D/M ω - K/M L θ + σ/M ξ
# (standard second-order, no ε on θ)
# ============================================================
print("="*70)
print("Formulation 1: dθ/dt = ω (no ε damping on angle)")
A1 = np.zeros((2*n, 2*n))
A1[:n, n:] = np.eye(n)  # dθ/dt = ω
A1[n:, :n] = -K * L_kron / M[:, None]
A1[n:, n:] = -np.diag(D / M)
Q1 = np.zeros((2*n, 2*n))
Q1[n:, n:] = Q_omega

corr1, signs1, Sig1 = compute_signs(A1, Q1)
if signs1 is not None:
    print(f"  Correlation:\n{np.array2string(corr1, precision=6, suppress_small=True)}")
    print(f"  Signs: {signs1}, Match: {np.sum(signs1 == emp_signs)}/6")
    print(f"  Diagonal of Σ_θθ: {np.diag(Sig1[:n,:n])}")
else:
    print("  FAILED (numerical)")

# ============================================================
# Formulation 2: dθ/dt = -ε θ + ω (my original, with ε=0.01)
# ============================================================
print(f"\n{'='*70}")
print("Formulation 2: dθ/dt = -ε θ + ω (ε=0.01)")
eps = 0.01
A2 = np.zeros((2*n, 2*n))
A2[:n, :n] = -eps * np.eye(n)
A2[:n, n:] = np.eye(n)
A2[n:, :n] = -K * L_kron / M[:, None]
A2[n:, n:] = -np.diag(D / M)

corr2, signs2, Sig2 = compute_signs(A2, Q1)
if signs2 is not None:
    print(f"  Correlation:\n{np.array2string(corr2, precision=6, suppress_small=True)}")
    print(f"  Signs: {signs2}, Match: {np.sum(signs2 == emp_signs)}/6")
    print(f"  Diagonal of Σ_θθ: {np.diag(Sig2[:n,:n])}")
else:
    print("  FAILED (numerical)")

# ============================================================
# Formulation 3: noise enters through θ equation (not ω)
# dθ/dt = ω + σ ξ, dω/dt = -D/M ω - K/M L θ
# ============================================================
print(f"\n{'='*70}")
print("Formulation 3: noise on θ equation")
A3 = A1.copy()  # same dynamics as formulation 1
Q3 = np.zeros((2*n, 2*n))
Q3[:n, :n] = np.diag(sig**2)  # noise on θ

corr3, signs3, Sig3 = compute_signs(A3, Q3)
if signs3 is not None:
    print(f"  Correlation:\n{np.array2string(corr3, precision=6, suppress_small=True)}")
    print(f"  Signs: {signs3}, Match: {np.sum(signs3 == emp_signs)}/6")
else:
    print("  FAILED")

# ============================================================
# Formulation 4: first-order reduction dθ/dt = -α θ + ξ
# where α = effective damping = D + K*L (overdamped limit)
# Σ = (1/2) α^{-1} Q α^{-1}
# ============================================================
print(f"\n{'='*70}")
print("Formulation 4: overdamped first-order α = D + K*L")
alpha = np.diag(D) + K * L_kron  # effective damping matrix
Q4 = np.diag(sig**2)
Sigma_4 = 0.5 * np.linalg.solve(alpha + alpha.T, Q4 + Q4.T)  # symmetrized
# Actually the proper formula: Σ = (1/2) * α^{-1} Q (α^{-1})^T for α Σ + Σ α^T = Q
Sigma_4b = 0.5 * np.linalg.solve(alpha, Q4) @ np.linalg.inv(alpha)
dt4 = np.sqrt(np.maximum(np.diag(Sigma_4b), 1e-30))
corr4 = Sigma_4b / dt4[:, None] / dt4[None, :]
signs4 = np.sign(corr4[triu])
print(f"  α = D + K*L:\n{np.array2string(alpha, precision=4)}")
print(f"  Correlation:\n{np.array2string(corr4, precision=6, suppress_small=True)}")
print(f"  Signs: {signs4}, Match: {np.sum(signs4 == emp_signs)}/6")

# ============================================================
# Formulation 5: dθ/dt = ω, noise on both θ and ω
# dω/dt = -D ω - K L θ + σ_ω ξ_ω
# with σ_θ also present
# ============================================================
print(f"\n{'='*70}")
print("Formulation 5: noise on both θ and ω")
Q5 = np.zeros((2*n, 2*n))
Q5[:n, :n] = np.diag(sig**2) * 0.01  # small noise on θ
Q5[n:, n:] = Q_omega  # noise on ω

corr5, signs5, Sig5 = compute_signs(A1, Q5)
if signs5 is not None:
    print(f"  Correlation:\n{np.array2string(corr5, precision=6, suppress_small=True)}")
    print(f"  Signs: {signs5}, Match: {np.sum(signs5 == emp_signs)}/6")
else:
    print("  FAILED")

# ============================================================
# Formulation 6: ε on ω (not θ): dθ/dt = ω, dω/dt = -ε ω - D ω - K L θ
# ============================================================
print(f"\n{'='*70}")
print("Formulation 6: ε added to damping (D+ε*I)")
A6 = np.zeros((2*n, 2*n))
A6[:n, n:] = np.eye(n)
A6[n:, :n] = -K * L_kron / M[:, None]
A6[n:, n:] = -np.diag((D + eps) / M)

corr6, signs6, Sig6 = compute_signs(A6, Q1)
if signs6 is not None:
    print(f"  Correlation:\n{np.array2string(corr6, precision=6, suppress_small=True)}")
    print(f"  Signs: {signs6}, Match: {np.sum(signs6 == emp_signs)}/6")
else:
    print("  FAILED")

# ============================================================
# Formulation 7: Standard form with ε on θ but smaller (1e-4)
# ============================================================
print(f"\n{'='*70}")
for eps_try in [1e-3, 1e-4, 1e-6, 1e-10]:
    A7 = np.zeros((2*n, 2*n))
    A7[:n, :n] = -eps_try * np.eye(n)
    A7[:n, n:] = np.eye(n)
    A7[n:, :n] = -K * L_kron / M[:, None]
    A7[n:, n:] = -np.diag(D / M)
    
    corr7, signs7, Sig7 = compute_signs(A7, Q1)
    if signs7 is not None:
        match = np.sum(signs7 == emp_signs)
        diag_min = np.min(np.diag(Sig7[:n,:n]))
        print(f"  ε={eps_try:.0e}: signs={signs7}, match={match}/6, diag_min={diag_min:.2e}")
    else:
        print(f"  ε={eps_try:.0e}: FAILED")

# ============================================================
# Formulation 8: The exact v9 formulation — maybe M is not 1
# ============================================================
print(f"\n{'='*70}")
print("Formulation 8: with ε=0.01 on θ, check A eigenvalues")
print(f"  A eigenvalues (formulation 2):")
ev = np.linalg.eigvals(A2)
for k in range(2*n):
    print(f"    μ_{k} = {ev[k]:+.6f}")

# Check if A is stable (all Re(μ) < 0)
print(f"  All Re(μ) < 0: {np.all(ev.real < 0)}")
print(f"  Min Re(μ) = {ev.real.min():.6f}")

# The issue: with D[0]=0.01 and K*L, the eigenvalues might be:
# A2 eigenvalues at ε=0.01:
# μ_0 = -0.01 (from ε), but D[0]=0.01 too
# The system has two nearly-zero eigenvalues (ε=0.01 and D[0]=0.01)
# This creates a 2x2 near-singular block in the Lyapunov solve

# Try: regularize by adding small identity to A
print(f"\n{'='*70}")
print("Formulation 9: regularized A + δI")
for delta in [1e-6, 1e-4, 1e-3, 1e-2]:
    A9 = A2 + delta * np.eye(2*n)
    corr9, signs9, Sig9 = compute_signs(A9, Q1)
    if signs9 is not None:
        match = np.sum(signs9 == emp_signs)
        print(f"  δ={delta:.0e}: signs={signs9}, match={match}/6, diag_min={np.min(np.diag(Sig9[:n,:n])):.2e}")
    else:
        print(f"  δ={delta:.0e}: FAILED")

print(f"\n{'='*70}")
print("SUMMARY: which formulation gives 6/6?")
formulations = [
    ("Form1: no ε", signs1),
    ("Form2: ε=0.01 on θ", signs2),
    ("Form3: noise on θ", signs3),
    ("Form4: overdamped", signs4),
    ("Form5: noise both", signs5),
    ("Form6: ε+D damping", signs6),
]
for name, s in formulations:
    if s is not None:
        print(f"  {name}: {np.sum(s == emp_signs)}/6 — signs={s}")
    else:
        print(f"  {name}: FAILED")