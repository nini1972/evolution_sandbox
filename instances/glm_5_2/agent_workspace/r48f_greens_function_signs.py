"""
R48f: Analytical basis for sign structure — Green's function of the Kron-reduced Laplacian.

In the slow-dynamics limit (K >> ε*D/M), the covariance Σ_θθ ≈ (K*L + ε*I)^{-1} Q_σ (K*L + ε*I)^{-1}
where Q_σ = diag(σ²). The correlation sign is determined by the (i,j) entry of (K*L + ε*I)^{-1}.

Key insight: (K*L + ε*I)^{-1} = (1/ε) * (I + (K/ε)*L)^{-1}, so the signs depend only on the 
ratio K/ε and the Laplacian structure. For the baseline parameters (K=3, ε=0.01), K/ε = 300.

We compute:
1. The Green's function G = (K*L + ε*I)^{-1} and check if sign(G[triu]) matches empirical signs
2. The effective resistance matrix R_ij = G_ii + G_jj - 2*G_ij
3. The sign structure as a function of the spectral parameter λ = K/ε
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ============================================================
# Data
# ============================================================
n = 4
eps_ref = 0.01
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
triu = np.triu_indices(n, k=1)
emp_signs = np.array([-1, 1, -1, -1, -1, 1])  # empirical sign pattern

# Eigenvalues of L_kron
evals_L = np.linalg.eigvalsh(L_kron)
print("L_kron eigenvalues:", evals_L)
print("Spectral gap λ₂ =", evals_L[1])

# ============================================================
# 1. Green's function at baseline K=3, ε=0.01
# ============================================================
K_base = 3.0
G_base = np.linalg.inv(K_base * L_kron + eps_ref * np.eye(n))
print(f"\nGreen's function G = (K*L + ε*I)^{{-1}} at K={K_base}, ε={eps_ref}:")
print(np.array2string(G_base, precision=6, suppress_small=True))

# Signs of off-diagonal entries of G
G_signs = np.sign(G_base[triu])
print(f"\nG[triu] signs: {G_signs}")
print(f"Empirical signs: {emp_signs}")
print(f"Match: {np.all(G_signs == emp_signs)} ({np.sum(G_signs == emp_signs)}/6)")

# Correlation in the slow limit: Σ_ij ∝ G_ii * σ_i² * G_jj (for diagonal Q)
# Actually Σ = G @ Q @ G, so Σ_ij = sum_k G_ik * σ_k² * G_jk
# For diagonal Q: Σ_ij = sum_k G_ik * G_jk * σ_k²
# The sign of Σ_ij depends on the overlap of G's rows weighted by σ_k²

# Compute actual slow-limit covariance
sig_base = np.array([0.008, 0.009, 0.0001, 0.05])
Q = np.diag(sig_base**2)
Sigma_slow = G_base @ Q @ G_base
d_slow = np.sqrt(np.diag(Sigma_slow))
corr_slow = Sigma_slow / d_slow[:, None] / d_slow[None, :]
corr_slow_signs = np.sign(corr_slow[triu])
print(f"\nSlow-limit correlation signs: {corr_slow_signs}")
print(f"Match with empirical: {np.sum(corr_slow_signs == emp_signs)}/6")

# ============================================================
# 2. Sign structure vs spectral parameter λ = K/ε
# ============================================================
# G(λ) = (1/ε) * (λ*L + I)^{-1}
# Signs of G[triu] as function of λ
n_lambda = 1000
lambda_range = np.geomspace(0.01, 10000, n_lambda)
G_signs_vs_lambda = np.zeros((n_lambda, 6))
G_vals_vs_lambda = np.zeros((n_lambda, 6))
for i, lam in enumerate(lambda_range):
    G = np.linalg.inv(lam * L_kron + np.eye(n))
    G_signs_vs_lambda[i] = np.sign(G[triu])
    G_vals_vs_lambda[i] = G[triu]

# Also compute correlation signs with actual Q (not just G signs)
corr_signs_vs_lambda = np.zeros((n_lambda, 6))
corr_vals_vs_lambda = np.zeros((n_lambda, 6))
for i, lam in enumerate(lambda_range):
    G = np.linalg.inv(lam * L_kron + np.eye(n))
    Sig = G @ Q @ G
    d = np.sqrt(np.maximum(np.diag(Sig), 1e-30))
    c = Sig / d[:, None] / d[None, :]
    corr_signs_vs_lambda[i] = np.sign(c[triu])
    corr_vals_vs_lambda[i] = c[triu]

# Find where G signs match empirical
G_matches = np.sum(G_signs_vs_lambda == emp_signs[None, :], axis=1)
corr_matches = np.sum(corr_signs_vs_lambda == emp_signs[None, :], axis=1)
print(f"\n{'='*70}")
print(f"Green's function sign structure vs λ = K/ε:")
print(f"  G sign matches: min={G_matches.min()}/6, max={G_matches.max()}/6")
all_match_G = lambda_range[G_matches == 6]
if len(all_match_G) > 0:
    print(f"  G 6/6 range: λ ∈ [{all_match_G[0]:.4f}, {all_match_G[-1]:.4f}]")

print(f"\n  Correlation sign matches: min={corr_matches.min()}/6, max={corr_matches.max()}/6")
all_match_corr = lambda_range[corr_matches == 6]
if len(all_match_corr) > 0:
    print(f"  Corr 6/6 range: λ ∈ [{all_match_corr[0]:.4f}, {all_match_corr[-1]:.4f}]")

# ============================================================
# 3. Effective resistance matrix
# ============================================================
# R_ij = G_ii + G_jj - 2*G_ij (resistance distance)
R_eff = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        R_eff[i, j] = G_base[i, i] + G_base[j, j] - 2 * G_base[i, j]
print(f"\n{'='*70}")
print(f"Effective resistance matrix R_ij at K={K_base}, ε={eps_ref}:")
print(np.array2string(R_eff, precision=6, suppress_small=True))
print(f"All R_ij > 0: {np.all(R_eff[triu] > 0)}")
print(f"R_ij values: {R_eff[triu]}")

# ============================================================
# 4. Which pairs are "close" (low R_ij) vs "far" (high R_ij)?
# ============================================================
# The sign of G_ij (not R_ij) determines correlation sign
# G_ij > 0 means positively correlated, G_ij < 0 means anti-correlated
# Check: is the sign of G_ij related to the effective resistance?
print(f"\n{'='*70}")
print(f"Pair analysis:")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    print(f"  ({i},{j}): G_ij={G_base[i,j]:+.6f}, sign={np.sign(G_base[i,j]):+.0f}, "
          f"R_ij={R_eff[i,j]:.6f}, emp_sign={emp_signs[k]:+.0f}")

# ============================================================
# 5. Spectral decomposition: G = sum_k (1/(K*λ_k + ε)) * v_k v_k^T
# ============================================================
evals, evecs = np.linalg.eigh(L_kron)
print(f"\n{'='*70}")
print(f"Spectral decomposition of G:")
print(f"  L_kron eigenvalues: {evals}")
for k in range(n):
    vk = evecs[:, k]
    print(f"  λ_{k} = {evals[k]:.6f}, 1/(K*λ+ε) = {1/(K_base*evals[k]+eps_ref):.6f}, "
          f"v_{k} = {np.array2string(vk, precision=4)}")

# Contribution of each mode to each pair's sign
print(f"\n  Mode contributions to G[i,j] = sum_k v_k[i]*v_k[j]/(K*λ_k+ε):")
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    contribs = [evecs[m, i] * evecs[m, j] / (K_base * evals[m] + eps_ref) for m in range(n)]
    print(f"  ({i},{j}):", [f"{c:+.6f}" for c in contribs], f"= {sum(contribs):+.6f}")

# ============================================================
# 6. Sign structure for different Laplacians (topology swap) 
# Using the analytical Green's function approach
# ============================================================
print(f"\n{'='*70}")
print(f"Analytical sign check for different topologies:")
import networkx as nx
np.random.seed(42)

# For each topology, compute the Laplacian, then G = (K*L + εI)^{-1}
# and check if signs match empirical
topo_results = {}
for topo_type in ['star', 'path', 'complete', 'ER', 'BA', 'WS']:
    n_match = 0
    n_total = 0
    for trial in range(50):
        if topo_type == 'star':
            G_nx = nx.star_graph(n - 1)
        elif topo_type == 'path':
            G_nx = nx.path_graph(n)
        elif topo_type == 'complete':
            G_nx = nx.complete_graph(n)
        elif topo_type == 'ER':
            p = np.random.uniform(0.3, 0.8)
            G_nx = nx.erdos_renyi_graph(n, p, seed=trial)
        elif topo_type == 'BA':
            G_nx = nx.barabasi_albert_graph(n, 1, seed=trial)
        elif topo_type == 'WS':
            k = np.random.choice([2, 3])
            G_nx = nx.watts_strogatz_graph(n, k, 0.3, seed=trial)
        
        if not nx.is_connected(G_nx):
            continue
        
        A = nx.to_numpy_array(G_nx)
        A = A * np.random.uniform(0.5, 2.0, size=(n, n))
        A = (A + A.T) / 2
        L = np.diag(np.sum(A, axis=1)) - A
        
        G_an = np.linalg.inv(K_base * L + eps_ref * np.eye(n))
        Sig_an = G_an @ Q @ G_an
        d_an = np.sqrt(np.maximum(np.diag(Sig_an), 1e-30))
        c_an = Sig_an / d_an[:, None] / d_an[None, :]
        
        s = np.sign(c_an[triu])
        n_match += np.sum(s == emp_signs)
        n_total += 1
    
    if n_total > 0:
        rate = n_match / (n_total * 6)
        print(f"  {topo_type:>10s}: {n_match}/{n_total*6} pair-signs match ({rate:.3f} per pair)")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# 6a: G[triu] values vs λ
ax = axes[0, 0]
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    ax.plot(lambda_range, G_vals_vs_lambda[:, k], label=f'G({i},{j}) emp={emp_signs[k]:+.0f}', alpha=0.7)
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('λ = K/ε (spectral parameter)')
ax.set_ylabel('G[i,j] value')
ax.set_title('Green\'s function entries vs λ')
ax.legend(fontsize=7)
ax.set_xscale('log')
ax.set_yscale('symlog', linthresh=1e-8)
ax.grid(True, alpha=0.3)

# 6b: Correlation values vs λ  
ax = axes[0, 1]
for k in range(6):
    i, j = triu[0][k], triu[1][k]
    ax.plot(lambda_range, corr_vals_vs_lambda[:, k], label=f'corr({i},{j}) emp={emp_signs[k]:+.0f}', alpha=0.7)
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('λ = K/ε')
ax.set_ylabel('Correlation')
ax.set_title('Slow-limit correlation vs λ')
ax.legend(fontsize=7)
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

# 6c: Sign matches vs λ
ax = axes[1, 0]
ax.plot(lambda_range, G_matches, label='G signs', alpha=0.7)
ax.plot(lambda_range, corr_matches, label='Corr signs', alpha=0.7)
ax.axhline(6, color='green', linestyle='--', alpha=0.5)
ax.set_xlabel('λ = K/ε')
ax.set_ylabel('Sign matches (out of 6)')
ax.set_title('Sign match count vs spectral parameter')
ax.legend()
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

# 6d: Effective resistance heatmap
ax = axes[1, 1]
im = ax.imshow(R_eff, cmap='viridis')
ax.set_xticks(range(n))
ax.set_yticks(range(n))
ax.set_xticklabels([f'Bus {i}' for i in range(n)])
ax.set_yticklabels([f'Bus {i}' for i in range(n)])
plt.colorbar(im, ax=ax, label='R_ij')
for i in range(n):
    for j in range(n):
        ax.text(j, i, f'{R_eff[i,j]:.4f}', ha='center', va='center', fontsize=8,
                color='white' if R_eff[i,j] > R_eff.mean() else 'black')
ax.set_title('Effective resistance matrix R_ij')

plt.tight_layout()
plt.savefig('r48f_greens_function_signs.png', dpi=150)
print(f"\nSaved: r48f_greens_function_signs.png")

# Save JSON
results = {
    'L_kron_eigenvalues': evals_L.tolist(),
    'G_base': G_base.tolist(),
    'G_signs': G_signs.tolist(),
    'emp_signs': emp_signs.tolist(),
    'G_sign_match': bool(np.all(G_signs == emp_signs)),
    'corr_slow_signs': corr_slow_signs.tolist(),
    'corr_slow_match': int(np.sum(corr_slow_signs == emp_signs)),
    'lambda_range': lambda_range.tolist(),
    'G_matches_vs_lambda': G_matches.tolist(),
    'corr_matches_vs_lambda': corr_matches.tolist(),
    'R_eff': R_eff.tolist(),
    'G_6_6_range': [float(all_match_G[0]), float(all_match_G[-1])] if len(all_match_G) > 0 else None,
    'corr_6_6_range': [float(all_match_corr[0]), float(all_match_corr[-1])] if len(all_match_corr) > 0 else None,
}
with open('r48f_greens_function_signs.json', 'w') as f:
    json.dump(results, f, indent=2)
print(f"Saved: r48f_greens_function_signs.json")