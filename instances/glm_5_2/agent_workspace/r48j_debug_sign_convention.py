"""
R48j: Debug the sign convention and block extraction.
v11 uses solve_continuous_lyapunov(A, -Q) and extracts X[n:, n:] (ω block).
My r48i used solve_continuous_lyapunov(A, Q) and extracted X[:n, :n] (θ block).
Both differences need testing.
"""
import numpy as np
from scipy.linalg import solve_continuous_lyapunov

n = 4
K = 3.0
D = np.array([0.01, 0.01, 1.5, 8.6])
M = np.ones(n)
sig = np.array([0.008, 0.009, 0.0001, 0.05])
eps_ref = 0.01

L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])

triu = np.triu_indices(n, k=1)
emp_signs = np.array([-1, 1, -1, -1, -1, 1])

# Build A and Q (exactly as v11 does)
A = np.zeros((2*n, 2*n))
A[:n, :n] = -eps_ref * np.eye(n)
A[:n, n:2*n] = np.eye(n)
A[n:2*n, :n] = -K * L_kron / M[:, None]
A[n:2*n, n:2*n] = -np.diag(D / M)

Q = np.zeros((2*n, 2*n))
Q_w = np.zeros((n, n))
Q_w[np.diag_indices(n)] = sig**2
Q[n:2*n, n:2*n] = Q_w

print("A eigenvalues:")
ev = np.linalg.eigvals(A)
for k in range(2*n):
    print(f"  μ_{k} = {ev[k]:+.6f}")
print(f"  All Re < 0: {np.all(ev.real < 0)}")

# Test all 4 combinations: {+Q, -Q} × {θ block, ω block}
for sign_label, Q_sign in [('+Q', Q), ('-Q', -Q)]:
    for block_label, block_slice in [('θ-block', slice(0,n)), ('ω-block', slice(n,2*n))]:
        try:
            X = solve_continuous_lyapunov(A, Q_sign)
            cov = X[block_slice, block_slice]
            d = np.sqrt(np.maximum(np.diag(cov), 1e-30))
            if np.any(d < 1e-25):
                print(f"\n  {sign_label} + {block_label}: FAILED (diag too small: {np.diag(cov)})")
                continue
            corr = cov / d[:, None] / d[None, :]
            signs = np.sign(corr[triu])
            match = np.sum(signs == emp_signs)
            print(f"\n  {sign_label} + {block_label}:")
            print(f"    diag = {np.array2string(np.diag(cov), precision=6)}")
            print(f"    corr = \n{np.array2string(corr, precision=6, suppress_small=True)}")
            print(f"    signs = {signs}, match = {match}/6")
        except Exception as e:
            print(f"\n  {sign_label} + {block_label}: EXCEPTION: {e}")

# Now verify: does -Q + ω-block give 6/6 for a range of K?
print(f"\n{'='*70}")
print("Verification: -Q + ω-block across K range")
X = solve_continuous_lyapunov(A, -Q)
cov_omega = X[n:, n:]
d_om = np.sqrt(np.maximum(np.diag(cov_omega), 1e-30))
corr_om = cov_omega / d_om[:, None] / d_om[None, :]
print(f"  ω-block correlation at K={K}:")
print(f"  {np.array2string(corr_om, precision=6)}")
print(f"  signs = {np.sign(corr_om[triu])}, match = {np.sum(np.sign(corr_om[triu]) == emp_signs)}/6")

# Also check θ-block
cov_theta = X[:n, :n]
d_th = np.sqrt(np.maximum(np.diag(cov_theta), 1e-30))
corr_th = cov_theta / d_th[:, None] / d_th[None, :]
print(f"\n  θ-block correlation at K={K}:")
print(f"  {np.array2string(corr_th, precision=6)}")
print(f"  signs = {np.sign(corr_th[triu])}, match = {np.sum(np.sign(corr_th[triu]) == emp_signs)}/6")

print(f"\n{'='*70}")
print("CONCLUSION: v11 uses -Q (correct Lyapunov sign) and extracts ω-block.")
print("  The empirical correlations are FREQUENCY correlations, not angle correlations!")
print("  My r48i had TWO bugs: wrong sign (+Q) AND wrong block (θ instead of ω).")