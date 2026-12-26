"""
R48l: Topology swap test — does the 6/6 sign structure survive replacing L_kron
with random connected Laplacians? If not, the sign structure is a genuine
topological invariant of the Kron-reduced IEEE-14 Laplacian.

Also test: which sign patterns appear most frequently across random topologies?
If the empirical pattern [-, +, -, -, -, +] is rare (<<1/64), the match is informative.
"""
import numpy as np
import json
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
eps_ref = 0.01
K = 3.0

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

# Baseline: L_kron
c0 = get_omega_correlations(K, D_base, M_base, sig_base, L_kron)
print(f"L_kron baseline: signs={np.sign(c0)}, match={np.sum(np.sign(c0)==emp_signs)}/6")
print(f"  correlations: {np.array2string(c0, precision=4)}")

# Generate random connected Laplacians
np.random.seed(42)
n_trials = 1000
topo_types = ['ER', 'WS', 'BA', 'complete', 'path', 'star', 'cycle']
results = {t: [] for t in topo_types}
all_signs = []
all_matches = []
all_corrs = []

for trial in range(n_trials):
    topo = topo_types[trial % len(topo_types)]
    seed = trial
    
    if topo == 'ER':
        p = np.random.uniform(0.3, 0.9)
        G = nx.erdos_renyi_graph(n, p, seed=seed)
    elif topo == 'WS':
        k_ws = np.random.choice([2, 3])
        G = nx.watts_strogatz_graph(n, k_ws, 0.3, seed=seed)
    elif topo == 'BA':
        G = nx.barabasi_albert_graph(n, 1, seed=seed)
    elif topo == 'complete':
        G = nx.complete_graph(n)
    elif topo == 'path':
        G = nx.path_graph(n)
    elif topo == 'star':
        G = nx.star_graph(n - 1)
    elif topo == 'cycle':
        G = nx.cycle_graph(n)
    
    if not nx.is_connected(G):
        continue
    
    A_adj = nx.to_numpy_array(G)
    # Random edge weights
    weights = np.random.uniform(0.5, 2.0, size=(n, n))
    A_adj = A_adj * weights
    A_adj = (A_adj + A_adj.T) / 2
    L_rand = np.diag(np.sum(A_adj, axis=1)) - A_adj
    
    # Also randomize D and sig slightly
    D_rand = D_base * np.random.uniform(0.5, 2.0, size=n)
    sig_rand = sig_base * np.random.uniform(0.5, 2.0, size=n)
    
    c = get_omega_correlations(K, D_rand, M_base, sig_rand, L_rand)
    if c is not None:
        s = np.sign(c).astype(int)
        m = np.sum(s == emp_signs)
        results[topo].append(m)
        all_signs.append(tuple(s))
        all_matches.append(m)
        all_corrs.append(c)

# Summary
print(f"\n{'='*70}")
print(f"Topology swap test: {len(all_matches)} valid trials")
print(f"{'='*70}")
for topo in topo_types:
    r = results[topo]
    if len(r) > 0:
        r = np.array(r)
        print(f"  {topo:>10s}: n={len(r):3d}, mean={r.mean():.2f}, 6/6 rate={np.mean(r==6):.3f}, 5+/6 rate={np.mean(r>=5):.3f}")

all_matches = np.array(all_matches)
print(f"\n  Overall: n={len(all_matches)}, mean match={all_matches.mean():.2f}/6")
print(f"  6/6 rate: {np.mean(all_matches==6):.4f}")
print(f"  5+/6 rate: {np.mean(all_matches>=5):.4f}")
print(f"  4+/6 rate: {np.mean(all_matches>=4):.4f}")
print(f"  Theoretical random chance: 1/64 = {1/64:.4f}")

# Sign pattern frequency
from collections import Counter
pattern_counts = Counter(all_signs)
print(f"\n  Most common sign patterns:")
for pattern, count in pattern_counts.most_common(10):
    m = np.sum(np.array(pattern) == emp_signs)
    print(f"    {pattern}: {count} times, match={m}/6")

# How often does empirical pattern appear?
emp_pattern = tuple((emp_signs > 0).astype(int))
print(f"\n  Empirical pattern {tuple(emp_signs.astype(int))}: {pattern_counts.get(tuple(emp_signs.astype(int)), 0)} times")

# Plot: histogram of matches
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

ax = axes[0]
ax.hist(all_matches, bins=np.arange(-0.5, 7.5, 1), color='steelblue', edgecolor='white', alpha=0.8)
ax.axvline(6, color='green', linestyle='--', alpha=0.7, label='6/6 (L_kron match)')
ax.set_xlabel('Sign matches (out of 6)')
ax.set_ylabel('Frequency')
ax.set_title(f'Topology swap: {len(all_matches)} random Laplacians\n(mean={all_matches.mean():.2f}, 6/6 rate={np.mean(all_matches==6):.4f})')
ax.legend()
ax.grid(True, alpha=0.3)

# Per-topology breakdown
ax = axes[1]
topo_names = []
topo_means = []
topo_6rates = []
for topo in topo_types:
    r = np.array(results[topo])
    if len(r) > 0:
        topo_names.append(topo)
        topo_means.append(r.mean())
        topo_6rates.append(np.mean(r == 6))

x = np.arange(len(topo_names))
width = 0.35
ax.bar(x - width/2, topo_means, width, label='Mean matches', color='steelblue', alpha=0.8)
ax.bar(x + width/2, [m*6 for m in topo_6rates], width, label='6/6 rate × 6', color='orange', alpha=0.8)
ax.set_xticks(x)
ax.set_xticklabels(topo_names, rotation=45, ha='right')
ax.set_ylabel('Matches / Rate')
ax.set_title('Sign matches by topology type')
ax.legend()
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48l_topology_swap.png', dpi=150)
print(f"\nSaved: r48l_topology_swap.png")