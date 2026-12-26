"""
R48m: Laplacian perturbation analysis — how much can we perturb L_kron
before the 6/6 sign structure breaks? This tests LOCAL robustness (unlike
the topology swap which tests GLOBAL uniqueness).

Also: decompose the sign structure into which pairs are most/least robust.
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
K = 3.0

pair_labels = [f"({triu[0][j]},{triu[1][j]})" for j in range(6)]

def get_omega_correlations(K, D, M, sig, L, eps=0.01):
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

# Perturbation sweep: add symmetric noise to L_kron
np.random.seed(42)
n_pert = 50
n_trials_per = 50
pert_strengths = np.geomspace(1e-4, 2.0, n_pert)

# For each perturbation strength, run n_trials random perturbations
pair_stability = np.zeros((n_pert, 6))  # fraction of trials where each pair's sign matches
overall_6rate = np.zeros(n_pert)
mean_match = np.zeros(n_pert)
min_corr = np.zeros(n_pert)

for i, ps in enumerate(pert_strengths):
    matches_all = []
    sign_correct = np.zeros((n_trials_per, 6))
    corr_min = []
    
    for j in range(n_trials_per):
        # Random symmetric perturbation
        noise = np.random.randn(n, n)
        noise = (noise + noise.T) / 2
        # Ensure diagonal dominance is maintained
        L_pert = L_kron + ps * noise
        # Fix diagonal to maintain Laplacian property
        L_pert = L_pert - np.diag(np.diag(L_pert)) + np.diag(np.sum(np.abs(L_pert - np.diag(np.diag(L_pert))), axis=1))
        # Ensure it's still a valid Laplacian
        L_pert = (L_pert + L_pert.T) / 2
        
        c = get_omega_correlations(K, D_base, M_base, sig_base, L_pert)
        if c is not None:
            s = np.sign(c)
            sign_correct[j] = (s == emp_signs).astype(int)
            matches_all.append(np.sum(s == emp_signs))
            corr_min.append(np.min(np.abs(c)))
    
    if len(matches_all) > 0:
        m = np.array(matches_all)
        mean_match[i] = m.mean()
        overall_6rate[i] = np.mean(m == 6)
        pair_stability[i] = sign_correct[:len(matches_all)].mean(axis=0)
        min_corr[i] = np.mean(corr_min)

# Print pair stability
print("Pair stability (fraction of perturbation trials where sign is correct):")
print(f"{'Pert strength':>12s}", end="")
for pl in pair_labels:
    print(f"  {pl:>8s}", end="")
print(f"  {'Mean':>6s} {'6/6%':>6s} {'Min|c|':>8s}")
for i in range(0, n_pert, 5):
    print(f"  {pert_strengths[i]:10.4f}", end="")
    for j in range(6):
        print(f"  {pair_stability[i,j]:7.3f}", end="")
    print(f"  {mean_match[i]:5.2f} {overall_6rate[i]:5.3f} {min_corr[i]:8.5f}")

# Find the perturbation strength where 6/6 rate drops below 50%
if np.any(overall_6rate < 0.5):
    idx_50 = np.where(overall_6rate < 0.5)[0][0]
    print(f"\n  6/6 rate drops below 50% at perturbation strength ≈ {pert_strengths[idx_50]:.4f}")
else:
    print(f"\n  6/6 rate stays above 50% across all perturbation strengths")

# Find the perturbation strength where 6/6 rate drops to 0%
if np.any(overall_6rate == 0):
    idx_0 = np.where(overall_6rate == 0)[0][0]
    print(f"  6/6 rate drops to 0% at perturbation strength ≈ {pert_strengths[idx_0]:.4f}")
else:
    print(f"  6/6 rate never drops to 0% in tested range")

# Which pairs are most fragile?
print(f"\n  Pair fragility (perturbation strength where pair sign first flips >50%):")
for j in range(6):
    fragile = pert_strengths[pair_stability[:, j] < 0.5]
    if len(fragile) > 0:
        print(f"    {pair_labels[j]}: breaks at perturbation ≈ {fragile[0]:.4f}")
    else:
        print(f"    {pair_labels[j]}: stable across all perturbations")

# Plot
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Per-pair stability vs perturbation strength
ax = axes[0]
for j in range(6):
    ax.plot(pert_strengths, pair_stability[:, j], label=pair_labels[j], alpha=0.8)
ax.set_xlabel('Laplacian perturbation strength')
ax.set_ylabel('Fraction of trials with correct sign')
ax.set_title('Per-pair sign stability under Laplacian perturbation')
ax.legend()
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

# Overall 6/6 rate and mean match
ax = axes[1]
ax.plot(pert_strengths, overall_6rate, 'g-', label='6/6 rate', alpha=0.8)
ax.plot(pert_strengths, mean_match/6, 'b--', label='Mean match / 6', alpha=0.8)
ax.plot(pert_strengths, min_corr, 'r:', label='Mean min|corr|', alpha=0.8)
ax.set_xlabel('Laplacian perturbation strength')
ax.set_ylabel('Value')
ax.set_title('Overall sign robustness vs Laplacian perturbation')
ax.legend()
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48m_perturbation_analysis.png', dpi=150)
print(f"\nSaved: r48m_perturbation_analysis.png")