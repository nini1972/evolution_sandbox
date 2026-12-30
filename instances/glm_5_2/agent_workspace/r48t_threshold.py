"""
R48t: D-magnitude threshold analysis — what determines the critical D
above which negative correlations emerge?

Key finding from r48s: all all-positive cases have max(D) < 0.35.
Hypothesis: the critical D is related to K * lambda_max(L) or K * spectral_gap(L).

Test: 
1. Scale K and see if the threshold scales with K
2. Scale L (via topology) and see if threshold scales with λ_max(L)
3. Map the phase diagram in (K, D_max) space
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
M_base = np.ones(n)
sig_uni = np.ones(n) * 0.01
eps = 0.01

evals_L = np.linalg.eigvalsh(L_kron)
print(f"L_kron eigenvalues: {evals_L}")
print(f"λ_max(L) = {evals_L[-1]:.4f}")
print(f"λ_2(L) = {evals_L[1]:.4f} (algebraic connectivity)")

def get_signs(K, D, L):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M_base[:, None]
    A[n:, n:] = -np.diag(D / M_base)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = np.diag(sig_uni**2)
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None
    cov = X[n:, n:]
    d_diag = np.sqrt(np.maximum(np.diag(cov), 1e-30))
    if np.any(d_diag < 1e-25):
        return None
    corr = cov / d_diag[:, None] / d_diag[None, :]
    return np.sign(corr[triu]).astype(int)

# 1. K-scaling: fix D pattern, vary K, find the threshold K where negatives appear
print("\n1. K-scaling of the D-threshold:")
print("   Fix D = [0.01, 0.01, D_max, 10*D_max], sweep K")
for K_test in [0.1, 0.5, 1.0, 3.0, 5.0, 10.0, 20.0, 50.0]:
    D_test = np.array([0.01, 0.01, 1.5, 8.6])
    signs = get_signs(K_test, D_test, L_kron)
    n_neg = np.sum(signs < 0) if signs is not None else -1
    print(f"   K={K_test:5.1f}, D=[0.01, 0.01, 1.5, 8.6]: n_neg={n_neg}")

# 2. For fixed K, sweep D_max to find the threshold
print("\n2. D_max threshold (K=3.0):")
K = 3.0
for D_max in [0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0]:
    D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
    signs = get_signs(K, D_test, L_kron)
    n_neg = np.sum(signs < 0) if signs is not None else -1
    ratio = D_max / (K * evals_L[-1])
    print(f"   D_max={D_max:6.2f}, D={D_test}: n_neg={n_neg}, "
          f"D_max/(K·λ_max)={ratio:.4f}")

# 3. Phase diagram in (K, D_max) space
print("\n3. Phase diagram (K vs D_max):")
K_range = np.linspace(0.1, 10.0, 30)
D_max_range = np.linspace(0.01, 20.0, 30)
phase = np.zeros((len(D_max_range), len(K_range)))
for i, D_max in enumerate(D_max_range):
    D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
    for j, K_test in enumerate(K_range):
        signs = get_signs(K_test, D_test, L_kron)
        if signs is not None:
            phase[i, j] = np.sum(signs < 0)

fig, ax = plt.subplots(1, 1, figsize=(10, 8))
im = ax.pcolormesh(K_range, D_max_range, phase, cmap='RdYlGn_r', 
                   shading='auto', vmin=0, vmax=6)
ax.set_xlabel('K (coupling strength)')
ax.set_ylabel('D_max (max damping)')
ax.set_title('Phase diagram: n_negative pairs in (K, D_max) space\n'
             'D = [0.01, 0.01, 0.174·D_max, D_max]')
plt.colorbar(im, label='# negative pairs')
# Add contour for D_max = K * λ_max(L)
ax.plot(K_range, K_range * evals_L[-1], 'w--', linewidth=2, 
        label=f'D_max = K·λ_max(L)={evals_L[-1]:.3f}·K')
ax.plot(K_range, K_range * evals_L[1], 'w:', linewidth=2, 
        label=f'D_max = K·λ_2(L)={evals_L[1]:.3f}·K')
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig('r48t_phase_diagram.png', dpi=150)
print("   Saved: r48t_phase_diagram.png")

# 4. The key insight: does the boundary follow D_max ~ K * λ_max(L)?
print("\n4. Boundary analysis: where does n_neg > 0 start?")
for K_test in [1.0, 3.0, 5.0, 10.0]:
    D_max_fine = np.linspace(0.01, 20.0, 200)
    for D_max in D_max_fine:
        D_test = np.array([0.01, 0.01, D_max * 0.174, D_max])
        signs = get_signs(K_test, D_test, L_kron)
        if signs is not None and np.sum(signs < 0) > 0:
            print(f"   K={K_test:.1f}: first n_neg>0 at D_max={D_max:.3f}, "
                  f"K·λ_max={K_test*evals_L[-1]:.3f}, "
                  f"ratio={D_max/(K_test*evals_L[-1]):.3f}")
            break

# 5. Also test: does the pattern depend on L topology?
print("\n5. Topology dependence (K=3.0, D_base=[0.01,0.01,1.5,8.6]):")
np.random.seed(42)
for trial in range(10):
    A_r = np.random.uniform(0, 2, (n, n))
    A_r = (A_r + A_r.T) / 2
    np.fill_diagonal(A_r, 0)
    if np.sum(A_r > 0) < n:
        continue
    L_r = np.diag(np.sum(A_r, axis=1)) - A_r
    G = nx.from_numpy_array(A_r)
    if not nx.is_connected(G):
        continue
    signs = get_signs(3.0, np.array([0.01, 0.01, 1.5, 8.6]), L_r)
    evals_r = np.linalg.eigvalsh(L_r)
    if signs is not None:
        print(f"   Trial {trial}: λ_max={evals_r[-1]:.3f}, "
              f"n_neg={np.sum(signs<0)}, signs={signs}")