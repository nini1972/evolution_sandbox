"""
R48p: D-heterogeneity mechanism test.
The spectral analysis revealed that:
  - 1st-order OU (ω-only) gives all-positive correlations → signs are 2nd-order
  - σ uniform preserves 6/6 → noise heterogeneity irrelevant
  - D uniform drops to 3/6 → damping heterogeneity is essential

Hypothesis: the ω-ω correlation signs are determined by the RELATIVE damping
profile D, not by the Laplacian topology. Test by:
  (a) Random D vectors with same heterogeneity level as IEEE-14
  (b) D with only one heterogeneous entry
  (c) D = sorted versions of the IEEE-14 D
  (d) Scaling D while preserving the ratios
"""
import numpy as np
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

print("="*70)
print("R48p: D-heterogeneity mechanism analysis")
print("="*70)

# (a) Random D with same heterogeneity level
print("\n(a) Random D vectors (same spread as IEEE-14):")
print(f"  IEEE-14 D = {D_base}, std/mean = {np.std(D_base)/np.mean(D_base):.3f}")
np.random.seed(789)
n_rand = 500
matches_rand = []
for _ in range(n_rand):
    # Random D with log-uniform spread matching IEEE-14
    log_D = np.random.uniform(np.log(0.01), np.log(10.0), size=n)
    D_rand = np.exp(log_D)
    c = get_omega_corr(K, D_rand, M_base, sig_base, L_kron)
    if c is not None:
        m = np.sum(np.sign(c) == emp_signs)
        matches_rand.append(m)

matches_rand = np.array(matches_rand)
print(f"  n_valid={len(matches_rand)}")
print(f"  6/6 rate: {np.mean(matches_rand==6):.3f}")
print(f"  5+/6 rate: {np.mean(matches_rand>=5):.3f}")
print(f"  mean match: {matches_rand.mean():.2f}")

# (b) D with only one heterogeneous entry
print("\n(b) Single-entry D perturbations (from uniform baseline):")
for perturbed_node in range(n):
    D_test = np.ones(n) * 1.0
    D_test[perturbed_node] = 8.6
    c = get_omega_corr(K, D_test, M_base, sig_base, L_kron)
    m = np.sum(np.sign(c) == emp_signs)
    print(f"  D=uniform(1.0) + D[{perturbed_node}]=8.6: signs={np.sign(c).astype(int)}, match={m}/6")

# (c) D sorted — same values, different assignment
print("\n(c) D value permutation (same values, different nodes):")
from itertools import permutations
for perm in permutations(D_base):
    D_perm = np.array(perm)
    c = get_omega_corr(K, D_perm, M_base, sig_base, L_kron)
    m = np.sum(np.sign(c) == emp_signs)
    if m >= 5:
        print(f"  D={D_perm}: signs={np.sign(c).astype(int)}, match={m}/6 ***")

print("  (only 5+/6 shown)")

# (d) D scaling preserving ratios
print("\n(d) D ratio-preserving scaling:")
for scale in [0.01, 0.1, 1.0, 10.0, 100.0]:
    D_scaled = D_base * scale
    c = get_omega_corr(K, D_scaled, M_base, sig_base, L_kron)
    m = np.sum(np.sign(c) == emp_signs)
    print(f"  D×{scale:.2f}: match={m}/6")

# (e) What happens with different L topologies but SAME D?
print("\n(e) Different topologies with IEEE-14 D (isolating D contribution):")
import networkx as nx
for topo_name in ['star', 'path', 'complete', 'cycle']:
    if topo_name == 'star': G = nx.star_graph(n-1)
    elif topo_name == 'path': G = nx.path_graph(n)
    elif topo_name == 'complete': G = nx.complete_graph(n)
    elif topo_name == 'cycle': G = nx.cycle_graph(n)
    A_adj = nx.to_numpy_array(G)
    L_t = np.diag(np.sum(A_adj, axis=1)) - A_adj
    c = get_omega_corr(K, D_base, M_base, sig_base, L_t)
    m = np.sum(np.sign(c) == emp_signs)
    print(f"  {topo_name} + IEEE-14 D: signs={np.sign(c).astype(int)}, match={m}/6")

# (f) What happens with L_kron but different D patterns?
print("\n(f) L_kron with patterned D:")
# Two-group: first 2 light, last 2 heavy
D_2group = np.array([0.01, 0.01, 5.0, 10.0])
c = get_omega_corr(K, D_2group, M_base, sig_base, L_kron)
m = np.sum(np.sign(c) == emp_signs)
print(f"  D=[0.01, 0.01, 5.0, 10.0]: signs={np.sign(c).astype(int)}, match={m}/6")

# Reverse: first 2 heavy, last 2 light
D_rev = np.array([10.0, 5.0, 0.01, 0.01])
c = get_omega_corr(K, D_rev, M_base, sig_base, L_kron)
m = np.sum(np.sign(c) == emp_signs)
print(f"  D=[10.0, 5.0, 0.01, 0.01]: signs={np.sign(c).astype(int)}, match={m}/6")

# One heavy, three light
D_1heavy = np.array([0.01, 0.01, 0.01, 10.0])
c = get_omega_corr(K, D_1heavy, M_base, sig_base, L_kron)
m = np.sum(np.sign(c) == emp_signs)
print(f"  D=[0.01, 0.01, 0.01, 10.0]: signs={np.sign(c).astype(int)}, match={m}/6")

# Gradient
D_grad = np.array([0.01, 1.0, 5.0, 10.0])
c = get_omega_corr(K, D_grad, M_base, sig_base, L_kron)
m = np.sum(np.sign(c) == emp_signs)
print(f"  D=[0.01, 1.0, 5.0, 10.0]: signs={np.sign(c).astype(int)}, match={m}/6")

# (g) The key test: random L with SAME D pattern
print("\n(g) Random Laplacians with IEEE-14 D (does D alone determine signs?):")
np.random.seed(999)
n_topo = 500
matches_Dfixed = []
for _ in range(n_topo):
    # Random weighted graph
    A_r = np.random.uniform(0, 2, (n, n))
    A_r = (A_r + A_r.T) / 2
    np.fill_diagonal(A_r, 0)
    L_r = np.diag(np.sum(A_r, axis=1)) - A_r
    # Ensure connected
    G_nx = nx.from_numpy_array(A_r)
    if not nx.is_connected(G_nx):
        continue
    c = get_omega_corr(K, D_base, M_base, sig_base, L_r)
    if c is not None:
        matches_Dfixed.append(np.sum(np.sign(c) == emp_signs))

matches_Dfixed = np.array(matches_Dfixed)
print(f"  n_valid={len(matches_Dfixed)}")
print(f"  6/6 rate with D_base fixed: {np.mean(matches_Dfixed==6):.3f}")
print(f"  5+/6 rate: {np.mean(matches_Dfixed>=5):.3f}")
print(f"  mean match: {matches_Dfixed.mean():.2f}")

# (h) Same but with uniform D
print("\n(h) Random Laplacians with uniform D (comparison):")
matches_Duni = []
for _ in range(n_topo):
    A_r = np.random.uniform(0, 2, (n, n))
    A_r = (A_r + A_r.T) / 2
    np.fill_diagonal(A_r, 0)
    L_r = np.diag(np.sum(A_r, axis=1)) - A_r
    G_nx = nx.from_numpy_array(A_r)
    if not nx.is_connected(G_nx):
        continue
    c = get_omega_corr(K, np.ones(n)*1.0, M_base, sig_base, L_r)
    if c is not None:
        matches_Duni.append(np.sum(np.sign(c) == emp_signs))

matches_Duni = np.array(matches_Duni)
print(f"  n_valid={len(matches_Duni)}")
print(f"  6/6 rate with D=uniform: {np.mean(matches_Duni==6):.3f}")
print(f"  5+/6 rate: {np.mean(matches_Duni>=5):.3f}")
print(f"  mean match: {matches_Duni.mean():.2f}")

print("\n" + "="*70)
print("KEY FINDING: The sign structure is a DAMPING HETEROGENEITY signature")
print("="*70)
print(f"  With D_base fixed, random L: 6/6 rate = {np.mean(matches_Dfixed==6):.3f}")
print(f"  With D uniform, random L:     6/6 rate = {np.mean(matches_Duni==6):.3f}")
print(f"  Ratio: {np.mean(matches_Dfixed==6) / max(np.mean(matches_Duni==6), 1e-6):.1f}x")