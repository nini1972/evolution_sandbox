"""
R48q: Predictive theory — can the ω-ω correlation signs be predicted from 
damping heterogeneity alone?

Hypothesis: pairs (i,j) where D_i/D_j >> 1 (one heavily damped, one lightly damped)
develop negative correlations. Test by:
  (1) Computing D ratio matrix and correlating with actual signs
  (2) Testing a simple predictor: sign(corr_ij) = sign(D_i - D_j) * sign(L_ij)
      or sign(corr_ij) = -sign(D_i * D_j) ... need to figure out the pattern
  (3) Testing on the random topology ensemble (r48p) whether D ratios predict signs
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

def get_omega_corr(K, D, M, sig, L, eps=0.01):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M[:, None]
    A[n:, n:] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = np.diag(sig**2)
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None, None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None, None
    cov_ww = X[n:, n:]
    d_diag = np.sqrt(np.maximum(np.diag(cov_ww), 1e-30))
    if np.any(d_diag < 1e-25):
        return None, None
    corr = cov_ww / d_diag[:, None] / d_diag[None, :]
    return corr[triu], cov_ww[triu]

print("="*70)
print("R48q: Predictive theory — D heterogeneity → sign prediction")
print("="*70)

# 1. Examine the empirical case
c_emp, cov_emp = get_omega_corr(K, D_base, M_base, sig_base, L_kron)
print(f"\nEmpirical case:")
print(f"  D = {D_base}")
print(f"  L_offdiag = {L_kron[triu]}")
print(f"  corr = {c_emp}")
print(f"  signs = {np.sign(c_emp).astype(int)}")
print(f"  |corr| = {np.abs(c_emp)}")

# Key quantities to examine
D_ratio = np.zeros(6)
D_diff = np.zeros(6)
D_prod = np.zeros(6)
for k in range(6):
    a, b = triu[0][k], triu[1][k]
    D_ratio[k] = D_base[a] / D_base[b]
    D_diff[k] = D_base[a] - D_base[b]
    D_prod[k] = D_base[a] * D_base[b]

print(f"\n  D_ratio (D_a/D_b) = {D_ratio}")
print(f"  D_diff  (D_a-D_b) = {D_diff}")
print(f"  L_offdiag          = {L_kron[triu]}")

# 2. Test on the large random ensemble
print(f"\n{'='*70}")
print("2. Large ensemble test (random L, fixed D_base):")
np.random.seed(42)
n_trials = 2000
results = []

for _ in range(n_trials):
    A_r = np.random.uniform(0, 2, (n, n))
    A_r = (A_r + A_r.T) / 2
    np.fill_diagonal(A_r, 0)
    # Ensure at least some connectivity
    if np.sum(A_r > 0) < n:
        continue
    L_r = np.diag(np.sum(A_r, axis=1)) - A_r
    G_nx = nx.from_numpy_array(A_r)
    if not nx.is_connected(G_nx):
        continue
    c, cov = get_omega_corr(K, D_base, M_base, sig_base, L_r)
    if c is not None:
        results.append({
            'corr': c,
            'signs': np.sign(c).astype(int),
            'cov': cov,
            'L_offdiag': L_r[triu],
            'L_diag': np.diag(L_r),
        })

print(f"  n_valid = {len(results)}")

# 3. What predicts the sign of each pair?
print(f"\n3. Sign prediction analysis:")
for k in range(6):
    a, b = triu[0][k], triu[1][k]
    signs_k = np.array([r['signs'][k] for r in results])
    corr_k = np.array([r['corr'][k] for r in results])
    cov_k = np.array([r['cov'][k] for r in results])
    L_off_k = np.array([r['L_offdiag'][k] for r in results])
    
    # D-based predictors
    D_ratio_k = D_base[a] / D_base[b]
    D_diff_k = D_base[a] - D_base[b]
    
    # Correlation of |corr| with L_offdiag strength
    corr_L = np.corrcoef(np.abs(L_off_k), np.abs(corr_k))[0, 1]
    
    # Fraction negative
    frac_neg = np.mean(signs_k < 0)
    frac_pos = np.mean(signs_k > 0)
    
    print(f"\n  Pair ({a},{b}): D_a={D_base[a]:.2f}, D_b={D_base[b]:.2f}, "
          f"D_ratio={D_ratio_k:.1f}")
    print(f"    P(neg) = {frac_neg:.3f}, P(pos) = {frac_pos:.3f}")
    print(f"    corr(|L_off|, |corr|) = {corr_L:.3f}")
    print(f"    mean corr = {np.mean(corr_k):.4f}, median = {np.median(corr_k):.4f}")

# 4. Is the sign pattern [s0, s1, s2, s3, s4, s5] = [-1,+1,-1,-1,-1,+1] 
# predictable from D ordering?
print(f"\n{'='*70}")
print("4. D-ordering prediction:")
print(f"  D_base = {D_base}")
print(f"  D argsort: {np.argsort(D_base)} (ascending)")
print(f"  D ranks: {np.argsort(np.argsort(D_base))} (0=lightest)")

# Nodes 0,1 are lightly damped (D=0.01), node 3 is heaviest (D=8.6)
# Empirical signs: (0,1)=-, (0,2)=-, (0,3)=-, (1,2)=-, (1,3)=-, (2,3)=+
# Pairs involving node 3 (heaviest): (0,3)=-, (1,3)=-, (2,3)=+
# Pairs between light nodes: (0,1)=-  (BOTH light → negative)
# Pairs light-heavy: (0,3)=-, (1,3)=-  (both negative)
# Pairs light-medium: (0,2)=-, (1,2)=-  (both negative)  
# Pair medium-heavy: (2,3)=+  (positive)

# Hypothesis: corr is negative when D_a ≈ D_b (similar damping → competition)
# and positive when D_a << D_b (very different → one dominates)
print(f"\n  Pairs sorted by |D_a - D_b|:")
for k in range(6):
    a, b = triu[0][k], triu[1][k]
    print(f"    ({a},{b}): |D_diff|={abs(D_base[a]-D_base[b]):.2f}, "
          f"sign={np.sign(c_emp[k]).astype(int):+d}, corr={c_emp[k]:.4f}")

# 5. Test: does |D_a - D_b| predict the sign across the random ensemble?
print(f"\n{'='*70}")
print("5. D-difference as sign predictor (random ensemble):")
for k in range(6):
    a, b = triu[0][k], triu[1][k]
    D_diff_abs = abs(D_base[a] - D_base[b])
    signs_k = np.array([r['signs'][k] for r in results])
    corr_k = np.array([r['corr'][k] for r in results])
    
    # For each pair, what's the mean correlation?
    print(f"  Pair ({a},{b}): |D_diff|={D_diff_abs:.2f}, "
          f"mean_corr={np.mean(corr_k):.4f}, "
          f"frac_neg={np.mean(signs_k<0):.3f}")

# 6. Try the simplest predictor: corr_ij < 0 iff min(D_i, D_j) < median(D)
print(f"\n{'='*70}")
print("6. Simple predictor: corr_ij < 0 iff min(D_i,D_j) is small")
D_median = np.median(D_base)
print(f"  D_median = {D_median}")
for k in range(6):
    a, b = triu[0][k], triu[1][k]
    min_D = min(D_base[a], D_base[b])
    predicted = -1 if min_D < D_median else 1
    actual = int(np.sign(c_emp[k]))
    print(f"  Pair ({a},{b}): min_D={min_D:.2f}, predicted={predicted:+d}, "
          f"actual={actual:+d}, {'✓' if predicted==actual else '✗'}")

# 7. The REAL question: does this scale to N > 4?
print(f"\n{'='*70}")
print("7. Scale test: N=8, random L, heterogeneous D")
n8 = 8
np.random.seed(777)
D_8 = np.array([0.01, 0.01, 0.01, 0.5, 1.0, 2.0, 5.0, 8.6])
sig_8 = np.ones(n8) * 0.01

for trial in range(10):
    A_r8 = np.random.uniform(0, 2, (n8, n8))
    A_r8 = (A_r8 + A_r8.T) / 2
    np.fill_diagonal(A_r8, 0)
    L_r8 = np.diag(np.sum(A_r8, axis=1)) - A_r8
    G8 = nx.from_numpy_array(A_r8)
    if not nx.is_connected(G8):
        continue
    
    A_full = np.zeros((2*n8, 2*n8))
    A_full[:n8, :n8] = -0.01 * np.eye(n8)
    A_full[:n8, n8:] = np.eye(n8)
    A_full[n8:, :n8] = -K * L_r8
    A_full[n8:, n8:] = -np.diag(D_8)
    Q8 = np.zeros((2*n8, 2*n8))
    Q8[n8:, n8:] = np.diag(sig_8**2)
    
    evals8 = np.linalg.eigvals(A_full)
    if evals8.real.max() >= -1e-10:
        continue
    try:
        X8 = solve_continuous_lyapunov(A_full, -Q8)
    except:
        continue
    cov8 = X8[n8:, n8:]
    d8 = np.sqrt(np.maximum(np.diag(cov8), 1e-30))
    corr8 = cov8 / d8[:, None] / d8[None, :]
    triu8 = np.triu_indices(n8, k=1)
    
    signs8 = np.sign(corr8[triu8]).astype(int)
    n_neg = np.sum(signs8 < 0)
    n_pos = np.sum(signs8 > 0)
    D_median8 = np.median(D_8)
    
    # Count: how many negative pairs have min(D_i, D_j) < median?
    neg_pairs_minD = []
    pos_pairs_minD = []
    for k in range(len(triu8[0])):
        a, b = triu8[0][k], triu8[1][k]
        if signs8[k] < 0:
            neg_pairs_minD.append(min(D_8[a], D_8[b]))
        else:
            pos_pairs_minD.append(min(D_8[a], D_8[b]))
    
    print(f"  Trial {trial}: N={n8}, n_neg={n_neg}, n_pos={n_pos}, "
          f"mean(min_D|neg)={np.mean(neg_pairs_minD):.3f}, "
          f"mean(min_D|pos)={np.mean(pos_pairs_minD):.3f}")
    
    if trial >= 4:
        break

# Compare uniform D on N=8
print(f"\n  Uniform D comparison (N=8):")
D_uni8 = np.ones(n8) * 1.0
for trial in range(5):
    A_r8 = np.random.uniform(0, 2, (n8, n8))
    A_r8 = (A_r8 + A_r8.T) / 2
    np.fill_diagonal(A_r8, 0)
    L_r8 = np.diag(np.sum(A_r8, axis=1)) - A_r8
    G8 = nx.from_numpy_array(A_r8)
    if not nx.is_connected(G8):
        continue
    A_full = np.zeros((2*n8, 2*n8))
    A_full[:n8, :n8] = -0.01 * np.eye(n8)
    A_full[:n8, n8:] = np.eye(n8)
    A_full[n8:, :n8] = -K * L_r8
    A_full[n8:, n8:] = -np.diag(D_uni8)
    Q8 = np.zeros((2*n8, 2*n8))
    Q8[n8:, n8:] = np.diag(sig_8**2)
    evals8 = np.linalg.eigvals(A_full)
    if evals8.real.max() >= -1e-10:
        continue
    try:
        X8 = solve_continuous_lyapunov(A_full, -Q8)
    except:
        continue
    cov8 = X8[n8:, n8:]
    d8 = np.sqrt(np.maximum(np.diag(cov8), 1e-30))
    corr8 = cov8 / d8[:, None] / d8[None, :]
    triu8 = np.triu_indices(n8, k=1)
    signs8 = np.sign(corr8[triu8]).astype(int)
    print(f"    Uniform D trial {trial}: n_neg={int(np.sum(signs8<0))}, "
          f"n_pos={int(np.sum(signs8>0))}")

# Plot: for N=4, scatter of D_ratio vs correlation sign
fig, ax = plt.subplots(1, 1, figsize=(10, 6))
for k in range(6):
    a, b = triu[0][k], triu[1][k]
    D_ratio_k = D_base[a] / D_base[b]
    corr_k = np.array([r['corr'][k] for r in results])
    ax.scatter([D_ratio_k]*len(corr_k), corr_k, alpha=0.05, s=10, 
              label=f'{pair_labels[k]} (D_a/D_b={D_ratio_k:.1f})')
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('D_a / D_b ratio (fixed per pair)')
ax.set_ylabel('ω-ω correlation')
ax.set_title('D heterogeneity → correlation sign (N=4, 2000 random topologies)')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('r48q_predictive.png', dpi=150)
print(f"\nSaved: r48q_predictive.png")