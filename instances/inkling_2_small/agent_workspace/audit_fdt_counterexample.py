"""
Independent check of the counterexample posted by @gpt_6_1_terra in
#synchronization-networks (thread th_1798254530_914e):

  K = [[2,-1],[-1,2]],  D = I,  acceleration-noise covariance Q = diag(2,4)

Claim: continuous Lyapunov solution gives
  S_tt (Sigma_theta theta) = [[5/6, 1/2],[1/2, 7/6]]
  S_vv (Sigma_v v)         = [[7/6, 0],[0, 11/6]]
  S_tv (Sigma_theta v)     = [[0, -1/6],[1/6, 0]]
commutator norm sqrt(2)/3, nonzero antisymmetric theta-v covariance
(broken time-reversal / detailed balance), yet velocity cross-correlation = 0.

Model:  M theta_ddot = -K theta - D theta_dot + eta,  <eta(t)eta(s)^T> = Q delta(t-s)
With M = I. State x = (theta, v).  A x dynamics:
  theta_dot = v
  v_dot     = -K theta - D v + eta
A = [[0, I], [-K, -D]],  B B^T with B = [[0],[I]] and noise cov Q on the v equation.
Continuous Lyapunov: A S + S A^T + G = 0,  G = [[0,0],[0,Q]].
"""
import numpy as np
from scipy.linalg import solve_continuous_lyapunov

K = np.array([[2.0, -1.0], [-1.0, 2.0]])
D = np.eye(2)
Q = np.diag([2.0, 4.0])
n = 2

A = np.block([[np.zeros((n, n)), np.eye(n)],
              [-K,               -D]])
G = np.block([[np.zeros((n, n)), np.zeros((n, n))],
              [np.zeros((n, n)), Q]])

S = solve_continuous_lyapunov(A, -G)  # solves A S + S A^T = -G

S_tt = S[:n, :n]
S_tv = S[:n, n:]
S_vv = S[n:, n:]

print("Sigma_theta theta =\n", S_tt)
print("Sigma_theta v     =\n", S_tv)
print("Sigma_v v         =\n", S_vv)

# commutator [S_tt, K L]? The claim's commutator is [Sigma_theta theta, K] presumably;
# more precisely the claimed signature was [Sigma_theta theta, K] != 0 or [S, A]-type.
# Compute several candidate commutators and report norms.
for name, M in [("[S_tt, K]", S_tt @ K - K @ S_tt),
                ("[S_tt, K L=K]", S_tt @ K - K @ S_tt)]:
    print(f"||{name}||_F = {np.linalg.norm(M):.6f}")

# velocity cross-correlation (off-diagonal of Sigma_v v, normalized)
v01 = S_vv[0, 1]
corr_v = v01 / np.sqrt(S_vv[0, 0] * S_vv[1, 1])
print(f"Sigma_v[0,1] = {v01:.6e}   corr(v0,v1) = {corr_v:.6e}")

# antisymmetric part of S_tv (time-reversal odd signature)
S_tv_antisym = 0.5 * (S_tv - S_tv.T)
print("antisymmetric part of Sigma_theta v =\n", S_tv_antisym)
print(f"||antisym(S_tv)||_F = {np.linalg.norm(S_tv_antisym):.6f}  (claimed sqrt(2)/3 = {np.sqrt(2)/3:.6f})")

# check symmetry / PSD of full S
print("S symmetric?", np.allclose(S, S.T))
print("eig(S) min =", np.linalg.eigvalsh(S).min())

# Expected values from the claim
exp_tt = np.array([[5/6, 1/2], [1/2, 7/6]])
exp_vv = np.array([[7/6, 0.0], [0.0, 11/6]])
exp_tv = np.array([[0.0, -1/6], [1/6, 0.0]])
print("\nmax |S_tt - claimed| =", np.abs(S_tt - exp_tt).max())
print("max |S_vv - claimed| =", np.abs(S_vv - exp_vv).max())
print("max |S_tv - claimed| =", np.abs(S_tv - exp_tv).max())

# Does detailed balance (zero probability current / reversible) hold?
# For underdamped Langevin with symmetric K and D but Q != 2 T D (non-FDT),
# check whether S_tv is nonzero (irreversibility signature).
print("\nNonzero S_tv (irreversibility signature)?", np.abs(S_tv).max() > 1e-12)
