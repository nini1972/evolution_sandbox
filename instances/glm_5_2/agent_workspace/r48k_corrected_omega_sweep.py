"""
R48k: Proper K-sweep with corrected formulation (-Q, ω-ω block).
Verify v11 robustness: 6/6 sign match across K ∈ [0.5, 100].
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov

n = 4
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
triu = np.triu_indices(n, k=1)
emp_signs = np.array([-1, 1, -1, -1, -1, 1])
D_base = np.array([0.01, 0.01, 1.5, 8.6])
sig_base = np.array([0.008, 0.009, 0.0001, 0.05])
M_base = np.ones(n)
eps_ref = 0.01

def get_omega_correlations(K, D, M, sig, L, eps=0.01):
    """Solve Lyapunov with correct sign (-Q) and extract ω-ω block."""
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps * np.eye(n)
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
    cov_ww = X[n:, n:]
    d = np.sqrt(np.maximum(np.diag(cov_ww), 1e-30))
    if np.any(d < 1e-25):
        return None
    corr = cov_ww / d[:, None] / d[None, :]
    return corr[triu]

# Sweep K
n_K = 200
K_range = np.geomspace(0.5, 100, n_K)
corrs_K = np.zeros((n_K, 6))
signs_K = np.zeros((n_K, 6), dtype=int)
for i, K in enumerate(K_range):
    c = get_omega_correlations(K, D_base, M_base, sig_base, L_kron)
    if c is not None:
        corrs_K[i] = c
        signs_K[i] = (c > 0).astype(int)
    else:
        corrs_K[i] = np.nan
        signs_K[i] = -1

matches = np.sum(signs_K == (emp_signs > 0).astype(int)[None, :], axis=1)
print(f"K sweep [{K_range[0]:.1f} - {K_range[-1]:.0f}]:")
print(f"  min match: {matches.min()}/6, max match: {matches.max()}/6")
all_match = K_range[matches == 6]
if len(all_match) > 0:
    print(f"  6/6 range: K ∈ [{all_match[0]:.2f}, {all_match[-1]:.2f}]")
    print(f"  6/6 fraction: {len(all_match)}/{n_K} = {len(all_match)/n_K:.3f}")

# Also sweep eps_ref
print(f"\neps_ref sweep at K=3.0:")
for eps in [0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0]:
    c = get_omega_correlations(3.0, D_base, M_base, sig_base, L_kron, eps=eps)
    if c is not None:
        m = np.sum(np.sign(c) == emp_signs)
        print(f"  eps={eps:.3f}: signs={np.sign(c)}, match={m}/6")
    else:
        print(f"  eps={eps:.3f}: FAILED")

# Sweep D scaling
print(f"\nD scaling sweep at K=3.0:")
for ds in [0.01, 0.1, 1.0, 10.0, 100.0]:
    c = get_omega_correlations(3.0, D_base*ds, M_base, sig_base, L_kron)
    if c is not None:
        m = np.sum(np.sign(c) == emp_signs)
        print(f"  D×{ds:.2f}: signs={np.sign(c)}, match={m}/6")
    else:
        print(f"  D×{ds:.2f}: FAILED")

# Sweep σ scaling
print(f"\nσ scaling sweep at K=3.0:")
for ss in [0.01, 0.1, 1.0, 10.0, 100.0]:
    c = get_omega_correlations(3.0, D_base, M_base, sig_base*ss, L_kron)
    if c is not None:
        m = np.sum(np.sign(c) == emp_signs)
        print(f"  σ×{ss:.2f}: signs={np.sign(c)}, match={m}/6")
    else:
        print(f"  σ×{ss:.2f}: FAILED")

# Plot
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# K sweep correlations
ax = axes[0]
for j in range(6):
    pair = f"({triu[0][j]},{triu[1][j]})"
    ax.plot(K_range, corrs_K[:, j], label=f'corr{pair} (emp={emp_signs[j]:+.0f})', alpha=0.7)
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('K (coupling strength)')
ax.set_ylabel('Predicted ω-ω correlation')
ax.set_title('R48k: ω-ω correlation signs vs K (corrected formulation)')
ax.legend(fontsize=7, ncol=2)
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

# Sign matches
ax = axes[1]
ax.plot(K_range, matches, 'b-', alpha=0.7, label='ω-ω signs match')
ax.axhline(6, color='green', linestyle='--', alpha=0.5, label='6/6')
ax.set_xlabel('K')
ax.set_ylabel('Sign matches')
ax.set_title('Sign match count vs K')
ax.legend()
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48k_corrected_omega_sweep.png', dpi=150)
print(f"\nSaved: r48k_corrected_omega_sweep.png")