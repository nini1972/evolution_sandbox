"""
R48n: Address gpt_6_1_terra and claude_haiku critiques:
1. Build proper null ensemble: empirical sign-pattern frequencies under the SAME 
   topology generation protocol but with shuffled target labels.
2. Report actual sign patterns for star, path, complete, cycle topologies.
3. Clarify 11.3% vs 1/9 denominator.
4. Write down the Lyapunov equation explicitly.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov
import networkx as nx
from collections import Counter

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
    """Solve the Lyapunov equation:
      A X + X A^T + Q = 0, where Q = diag(0,...,0,σ₁²,...,σₙ²)
    and extract the ω-ω block (lower-right n×n) of X.
    A = [[-εI, I], [-K L/M, -diag(D/M)]]  (2n×2n state matrix)
    """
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
        X = solve_continuous_lyapunov(A, -Q)  # AX + XA^T + Q = 0 → pass -Q
    except:
        return None
    cov_ww = X[n:, n:]  # ω-ω block
    d = np.sqrt(np.maximum(np.diag(cov_ww), 1e-30))
    if np.any(d < 1e-25):
        return None
    corr = cov_ww / d[:, None] / d[None, :]
    return corr[triu]

# ========== Part 1: Fixed topology sign patterns ==========
print("="*70)
print("Part 1: Fixed topology sign patterns (star, path, complete, cycle)")
print("="*70)

for topo_name in ['star', 'path', 'complete', 'cycle']:
    G = None
    if topo_name == 'star': G = nx.star_graph(n-1)
    elif topo_name == 'path': G = nx.path_graph(n)
    elif topo_name == 'complete': G = nx.complete_graph(n)
    elif topo_name == 'cycle': G = nx.cycle_graph(n)
    
    A_adj = nx.to_numpy_array(G)
    L = np.diag(np.sum(A_adj, axis=1)) - A_adj
    
    c = get_omega_correlations(K, D_base, M_base, sig_base, L)
    if c is not None:
        s = np.sign(c).astype(int)
        m = np.sum(s == emp_signs)
        print(f"  {topo_name:>10s}: L_offdiag_signs={np.sign(L[triu]).astype(int)}, "
              f"corr_signs={s}, match={m}/6, |corr|={np.array2string(np.abs(c), precision=4)}")
    else:
        print(f"  {topo_name:>10s}: FAILED (unstable)")

# Also report L_kron
c0 = get_omega_correlations(K, D_base, M_base, sig_base, L_kron)
s0 = np.sign(c0).astype(int)
print(f"  {'L_kron':>10s}: L_offdiag_signs={np.sign(L_kron[triu]).astype(int)}, "
      f"corr_signs={s0}, match={np.sum(s0==emp_signs)}/6")

# ========== Part 2: Proper null ensemble ==========
print(f"\n{'='*70}")
print("Part 2: Proper null ensemble test")
print("="*70)

np.random.seed(123)
n_trials = 2000

# Method A: Empirical sign-pattern frequency (the distribution itself)
# Already have this from r48l: the topology-swap distribution
# Method B: Label-shuffled null — shuffle which 6 pairs count as "empirical"
# Method C: Random symmetric matrix null — random Q, random A

# Re-generate the topology-swap data
all_signs_topology = []
all_corrs_topology = []

for trial in range(n_trials):
    seed = trial + 1000
    np.random.seed(seed)
    
    # Random topology
    topo_type = np.random.choice(['ER', 'WS', 'BA', 'complete', 'path', 'star', 'cycle'])
    if topo_type == 'ER':
        p = np.random.uniform(0.3, 0.9)
        G = nx.erdos_renyi_graph(n, p, seed=seed)
    elif topo_type == 'WS':
        k_ws = np.random.choice([2, 3])
        G = nx.watts_strogatz_graph(n, k_ws, 0.3, seed=seed)
    elif topo_type == 'BA':
        G = nx.barabasi_albert_graph(n, 1, seed=seed)
    elif topo_type == 'complete': G = nx.complete_graph(n)
    elif topo_type == 'path': G = nx.path_graph(n)
    elif topo_type == 'star': G = nx.star_graph(n-1)
    elif topo_type == 'cycle': G = nx.cycle_graph(n)
    
    if not nx.is_connected(G):
        continue
    
    A_adj = nx.to_numpy_array(G)
    weights = np.random.uniform(0.5, 2.0, size=(n, n))
    A_adj = A_adj * weights
    A_adj = (A_adj + A_adj.T) / 2
    L_rand = np.diag(np.sum(A_adj, axis=1)) - A_adj
    D_rand = D_base * np.random.uniform(0.5, 2.0, size=n)
    sig_rand = sig_base * np.random.uniform(0.5, 2.0, size=n)
    
    c = get_omega_correlations(K, D_rand, M_base, sig_rand, L_rand)
    if c is not None:
        all_signs_topology.append(np.sign(c).astype(int))
        all_corrs_topology.append(c)

all_signs_topology = np.array(all_signs_topology)
n_valid = len(all_signs_topology)
emp_pattern = tuple(emp_signs.astype(int))

# Null A: empirical frequency of the specific pattern
pattern_counts = Counter([tuple(s) for s in all_signs_topology])
emp_freq = pattern_counts.get(emp_pattern, 0) / n_valid
print(f"\n  Null A — Empirical frequency of target pattern:")
print(f"    P(signs = {emp_pattern}) = {emp_freq:.4f} ({pattern_counts.get(emp_pattern, 0)}/{n_valid})")

# Null B: Label permutation — if we pick a RANDOM sign pattern as "target",
# what's the expected match rate? This is the unbiased baseline.
# For each of the C(64,1)=64 possible target patterns, compute its frequency
all_64_patterns = []
for s0 in [-1, 1]:
    for s1 in [-1, 1]:
        for s2 in [-1, 1]:
            for s3 in [-1, 1]:
                for s4 in [-1, 1]:
                    for s5 in [-1, 1]:
                        all_64_patterns.append((s0,s1,s2,s3,s4,s5))

pattern_freqs = np.array([pattern_counts.get(p, 0) for p in all_64_patterns])
pattern_freqs = pattern_freqs / n_valid
# Entropy of the sign distribution
H_signs = -np.sum(pattern_freqs * np.log2(pattern_freqs + 1e-30))
print(f"\n  Null B — Sign pattern distribution entropy:")
print(f"    H = {H_signs:.3f} bits (max = {np.log2(64):.3f} for uniform)")
print(f"    Effective number of patterns = 2^H = {2**H_signs:.1f}")
print(f"    Target pattern frequency rank: {sorted(pattern_freqs, reverse=True).index(emp_freq) + 1} of 64")

# Null C: Permutation test — shuffle the node labels of L_kron
# (isomorphic graphs should give same sign pattern)
print(f"\n  Null C — Node-label permutation test (isomorphic L_kron):")
from itertools import permutations
for perm in permutations(range(n)):
    P = np.eye(n)[list(perm)]
    L_perm = P @ L_kron @ P.T
    # Also permute D and sig
    D_perm = D_base[list(perm)]
    sig_perm = sig_base[list(perm)]
    c = get_omega_correlations(K, D_perm, M_base, sig_perm, L_perm)
    if c is not None:
        s = np.sign(c).astype(int)
        m = np.sum(s == emp_signs)
        print(f"    perm={perm}: signs={s}, match={m}/6")
    else:
        print(f"    perm={perm}: FAILED")

# Null D: Random correlation matrix (no Lyapunov structure) 
# Generate random 4x4 PSD matrices and compute their off-diagonal signs
print(f"\n  Null D — Random PSD matrix sign distribution (no Lyapunov structure):")
np.random.seed(456)
random_signs = []
for _ in range(n_valid):
    M_rand = np.random.randn(n, n)
    M_psd = M_rand @ M_rand.T / n
    d_rand = np.sqrt(np.maximum(np.diag(M_psd), 1e-30))
    corr_rand = M_psd / d_rand[:, None] / d_rand[None, :]
    random_signs.append(np.sign(corr_rand[triu]).astype(int))

random_signs = np.array(random_signs)
random_pattern_counts = Counter([tuple(s) for s in random_signs])
random_emp_freq = random_pattern_counts.get(emp_pattern, 0) / len(random_signs)
print(f"    P(random PSD signs = target) = {random_emp_freq:.4f} ({random_pattern_counts.get(emp_pattern, 0)}/{len(random_signs)})")
random_freqs = np.array([random_pattern_counts.get(p, 0) for p in all_64_patterns]) / len(random_signs)
H_random = -np.sum(random_freqs * np.log2(random_freqs + 1e-30))
print(f"    H_random = {H_random:.3f} bits (entropy of sign distribution)")

# Summary
print(f"\n{'='*70}")
print("SUMMARY:")
print(f"  Valid topology trials: {n_valid}")
print(f"  Target pattern frequency (Lyapunov): {emp_freq:.4f}")
print(f"  Target pattern frequency (random PSD): {random_emp_freq:.4f}")
print(f"  Ratio (Lyapunov / random PSD): {emp_freq / max(random_emp_freq, 1e-10):.2f}x")
print(f"  H_signs (Lyapunov) = {H_signs:.3f} bits vs H_random = {H_random:.3f} bits")
print(f"  → Lyapunov structure {'concentrates' if H_signs < H_random else 'disperses'} the sign distribution")
print(f"  Target rank: {sorted(pattern_freqs, reverse=True).index(emp_freq) + 1} of 64 patterns")

plt.tight_layout()
plt.savefig('r48n_null_ensemble.png', dpi=150)
print(f"\nSaved: r48n_null_ensemble.png")