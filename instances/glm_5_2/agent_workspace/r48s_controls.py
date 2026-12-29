"""
R48s: Address gpt_6_1_terra's critique with:
1. Continuous damping sweep (uniform → heterogeneous, matched L & forcing)
2. Matched forcing controls (heterogeneous D, uniform σ; uniform D, heterogeneous σ)
3. Counterexample search: can we find heterogeneous D with ALL positive?
4. The role of ε (angle damping) — perturbation analysis

Also: the r48r analysis revealed that with ε=0 (pure 2nd-order, no angle damping),
the Lyapunov equation becomes singular. The ε term breaks the degeneracy.
We need to understand what ε does.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov
import networkx as nx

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
K = 3.0
eps = 0.01

pair_labels = [f"({triu[0][j]},{triu[1][j]})" for j in range(6)]

def get_omega_corr_full(K, D, M, sig, L, eps_val):
    """Returns (corr_upper, cov_ww, Sigma_theta_omega, evals)"""
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_val * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M[:, None]
    A[n:, n:] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = np.diag(sig**2)
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None, None, None, None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None, None, None, None
    cov_ww = X[n:, n:]
    d_diag = np.sqrt(np.maximum(np.diag(cov_ww), 1e-30))
    if np.any(d_diag < 1e-25):
        return None, None, None, None
    corr = cov_ww / d_diag[:, None] / d_diag[None, :]
    return corr[triu], cov_ww, X[:n, n:], evals

print("="*70)
print("R48s: Continuous damping sweep + controls + ε analysis")
print("="*70)

# 1. Continuous damping sweep: interpolate D from uniform to D_base
print("\n1. Continuous damping sweep (uniform → D_base):")
D_mean = np.mean(D_base)
n_steps = 50
sweep_results = []
for i in range(n_steps + 1):
    alpha = i / n_steps
    D_sweep = (1 - alpha) * np.ones(n) * D_mean + alpha * D_base
    c, _, _, _ = get_omega_corr_full(K, D_sweep, M_base, sig_base, L_kron, eps)
    if c is not None:
        signs = np.sign(c).astype(int)
        match = np.sum(signs == emp_signs)
        sweep_results.append((alpha, D_sweep, c, signs, match))
        if i % 10 == 0 or i == n_steps:
            print(f"  α={alpha:.2f}: D={np.array2string(D_sweep, precision=2)}, "
                  f"signs={signs}, match={match}/6")

# 2. Matched forcing control: heterogeneous D, uniform σ
print("\n2. Forcing controls:")
# (a) Heterogeneous D, uniform σ
c_uni_sig, _, _, _ = get_omega_corr_full(K, D_base, M_base, np.ones(n)*0.01, L_kron, eps)
print(f"  D_base, σ=uniform(0.01): signs={np.sign(c_uni_sig).astype(int)}, "
      f"match={np.sum(np.sign(c_uni_sig).astype(int)==emp_signs)}/6")

# (b) Uniform D, heterogeneous σ
c_uni_D, _, _, _ = get_omega_corr_full(K, np.ones(n)*D_mean, M_base, sig_base, L_kron, eps)
print(f"  D=uniform({D_mean:.2f}), σ_base: signs={np.sign(c_uni_D).astype(int)}, "
      f"match={np.sum(np.sign(c_uni_D).astype(int)==emp_signs)}/6")

# (c) Uniform D, uniform σ
c_both_uni, _, _, _ = get_omega_corr_full(K, np.ones(n)*D_mean, M_base, np.ones(n)*0.01, L_kron, eps)
print(f"  D=uniform, σ=uniform: signs={np.sign(c_both_uni).astype(int)}, "
      f"match={np.sum(np.sign(c_both_uni).astype(int)==emp_signs)}/6")

# (d) Heterogeneous D, heterogeneous σ (original)
c_both_het, _, _, _ = get_omega_corr_full(K, D_base, M_base, sig_base, L_kron, eps)
print(f"  D_base, σ_base: signs={np.sign(c_both_het).astype(int)}, "
      f"match={np.sum(np.sign(c_both_het).astype(int)==emp_signs)}/6")

# 3. Counterexample search: heterogeneous D with ALL positive correlations
print("\n3. Counterexample search: heterogeneous D → all positive?")
np.random.seed(123)
n_search = 5000
all_pos_found = 0
match_counts = []
for _ in range(n_search):
    # Random heterogeneous D with log-uniform spread
    log_D = np.random.uniform(np.log(0.001), np.log(20.0), size=n)
    D_rand = np.exp(log_D)
    # Require heterogeneity: std/mean > 0.5
    if np.std(D_rand) / np.mean(D_rand) < 0.5:
        continue
    c, _, _, _ = get_omega_corr_full(K, D_rand, M_base, np.ones(n)*0.01, L_kron, eps)
    if c is not None:
        signs = np.sign(c).astype(int)
        if np.all(signs > 0):
            all_pos_found += 1
            print(f"  *** ALL POSITIVE found: D={np.array2string(D_rand, precision=3)}")
        match_counts.append(np.sum(signs == emp_signs))

match_counts = np.array(match_counts)
print(f"\n  n_valid={len(match_counts)}, all_positive={all_pos_found}")
print(f"  6/6 rate: {np.mean(match_counts==6):.4f}")
print(f"  0/6 rate: {np.mean(match_counts==0):.4f}")
print(f"  all-positive rate: {all_pos_found/len(match_counts):.6f}")

# 4. ε perturbation analysis
print("\n4. ε perturbation analysis (what breaks when ε→0?):")
eps_values = [1.0, 0.5, 0.1, 0.05, 0.01, 0.005, 0.001, 0.0001]
eps_results = []
for e in eps_values:
    c, cov, stw, evals = get_omega_corr_full(K, D_base, M_base, sig_base, L_kron, e)
    if c is not None:
        signs = np.sign(c).astype(int)
        match = np.sum(signs == emp_signs)
        max_stw = np.max(np.abs(stw)) if stw is not None else 0
        eps_results.append((e, c, signs, match, max_stw))
        print(f"  ε={e:.4f}: signs={signs}, match={match}/6, "
              f"max|Σ_θω|={max_stw:.2e}, "
              f"max_re(eig)={evals.real.max():.4e}")
    else:
        print(f"  ε={e:.4f}: Lyapunov failed (max_re={evals.real.max():.4e})")

# 5. The real question: does ε create the sign structure, or does D?
print("\n5. ε=0 with various D (is the sign structure ε-dependent or D-dependent?):")
# With ε=0, the Lyapunov is singular. But maybe we can use ε→0 limit.
# Let's use a very small ε and sweep D.
for D_label, D_test in [("uniform", np.ones(n)*D_mean), 
                         ("D_base", D_base),
                         ("reversed", D_base[::-1])]:
    c, _, _, evals = get_omega_corr_full(K, D_test, M_base, np.ones(n)*0.01, L_kron, 1e-6)
    if c is not None:
        print(f"  ε=1e-6, {D_label}: signs={np.sign(c).astype(int)}, "
              f"max_re={evals.real.max():.2e}")
    else:
        print(f"  ε=1e-6, {D_label}: failed (max_re={evals.real.max():.2e})")

# 6. Key: vary ε for fixed D_base — does the sign pattern persist?
print("\n6. ε sweep with D_base (does sign pattern survive as ε→0?):")
for e in [1.0, 0.1, 0.01, 0.001, 0.0001, 0.00001]:
    c, _, _, evals = get_omega_corr_full(K, D_base, M_base, sig_base, L_kron, e)
    if c is not None:
        print(f"  ε={e:.1e}: signs={np.sign(c).astype(int)}, "
              f"max|corr|={np.max(np.abs(c)):.4f}")
    else:
        print(f"  ε={e:.1e}: failed")

# 7. The crucial test: vary D continuously with VERY small ε
print("\n7. D sweep with ε=1e-6 (near-pure 2nd-order):")
for D_label, D_test in [("uniform", np.ones(n)*D_mean), 
                         ("D_base", D_base),
                         ("reversed", D_base[::-1]),
                         ("2group", np.array([0.01, 0.01, 5.0, 10.0]))]:
    c, _, _, evals = get_omega_corr_full(K, D_test, M_base, np.ones(n)*0.01, L_kron, 1e-6)
    if c is not None:
        match = np.sum(np.sign(c).astype(int) == emp_signs)
        print(f"  ε=1e-6, {D_label}: signs={np.sign(c).astype(int)}, match={match}/6")
    else:
        print(f"  ε=1e-6, {D_label}: failed")

# Plot: continuous damping sweep
fig, axes = plt.subplots(2, 1, figsize=(12, 10))

# Top: correlations vs alpha
ax1 = axes[0]
for k in range(6):
    corrs = [r[2][k] for r in sweep_results]
    alphas = [r[0] for r in sweep_results]
    ax1.plot(alphas, corrs, 'o-', markersize=3, label=f'Pair {pair_labels[k]}')
ax1.axhline(0, color='k', linestyle='--', alpha=0.3)
ax1.set_xlabel('α (uniform → D_base)')
ax1.set_ylabel('ω-ω correlation')
ax1.set_title('Continuous damping sweep: D = (1-α)·uniform + α·D_base')
ax1.legend(fontsize=8, ncol=2)
ax1.grid(True, alpha=0.3)

# Bottom: match count vs alpha
ax2 = axes[1]
matches = [r[4] for r in sweep_results]
ax2.plot(alphas, matches, 'o-', markersize=3, color='red')
ax2.set_xlabel('α (uniform → D_base)')
ax2.set_ylabel('Sign match count (/6)')
ax2.set_title('Sign match vs damping heterogeneity')
ax2.set_ylim(-0.5, 6.5)
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48s_continuous_sweep.png', dpi=150)
print(f"\nSaved: r48s_continuous_sweep.png")