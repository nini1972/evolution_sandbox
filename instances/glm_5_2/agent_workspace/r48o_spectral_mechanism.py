"""
R48o: Spectral mechanism analysis — can the ω-ω correlation signs be predicted
from the eigendecomposition of L_kron?

The 2nd-order Lyapunov system (in the ε→0 limit, focusing on ω dynamics):
  dω/dt = -(K L + diag(D))/M · ω + noise(σ)
  → Ornstein-Uhlenbeck with drift G = -(K L + D_diag)/M

The covariance Σ satisfies: G Σ + Σ G^T = -diag(σ²)

Key question: decompose G = -(K L + D)/M into eigenvalues λ_i and eigenvectors v_i.
How do λ_i, v_i determine the signs of Σ_offdiag?

Also: test the simplified 1st-order OU limit where D >> K L.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov, eig, inv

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

def get_full_omega_corr(K, D, M, sig, L, eps=0.01):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps * np.eye(n)
    A[:n, n:] = np.eye(n)
    A[n:, :n] = -K * L / M[:, None]
    A[n:, n:] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q[n:, n:] = np.diag(sig**2)
    X = solve_continuous_lyapunov(A, -Q)
    cov_ww = X[n:, n:]
    d = np.sqrt(np.maximum(np.diag(cov_ww), 1e-30))
    corr = cov_ww / d[:, None] / d[None, :]
    return corr, cov_ww

# 1. Eigendecomposition of the reduced drift matrix
# In the ε→0 limit, the ω-block dynamics: dω/dt = -(K L + diag(D))/M · ω + noise
G = -(K * L_kron + np.diag(D_base)) / M_base[:, None]  # drift matrix for ω
print("Drift matrix G = -(K*L + D)/M:")
print(np.array2string(G, precision=4))

# Eigendecomposition of G
evals_G, evecs_G = np.linalg.eig(G)
idx = np.argsort(evals_G.real)
evals_G = evals_G[idx]
evecs_G = evecs_G[:, idx]
print(f"\nEigenvalues of G: {evals_G.real}")
print(f"Eigenvectors of G (columns):")
print(np.array2string(evecs_G, precision=4))

# 2. Solve the reduced Lyapunov: G Σ + Σ G^T = -diag(σ²)
# (This is the 1st-order approximation, ignoring the coupling to the angle block)
Sigma_omega = np.zeros((n, n))
try:
    Sigma_omega = solve_continuous_lyapunov(G, -np.diag(sig_base**2))
except:
    print("Reduced Lyapunov failed (G may be singular)")

print(f"\nReduced Lyapunov covariance (ω-ω, 1st-order approx):")
print(np.array2string(Sigma_omega, precision=6))
d_red = np.sqrt(np.maximum(np.diag(Sigma_omega), 1e-30))
corr_red = Sigma_omega / d_red[:, None] / d_red[None, :]
print(f"\nReduced correlations (upper triangle): {corr_red[triu]}")
print(f"Reduced signs: {np.sign(corr_red[triu])}")
print(f"Empirical signs: {emp_signs}")
print(f"Match (reduced): {np.sum(np.sign(corr_red[triu]) == emp_signs)}/6")

# 3. Full 2nd-order Lyapunov for comparison
corr_full, cov_full = get_full_omega_corr(K, D_base, M_base, sig_base, L_kron)
print(f"\nFull 2nd-order correlations: {corr_full[triu]}")
print(f"Full signs: {np.sign(corr_full[triu])}")
print(f"Match (full): {np.sum(np.sign(corr_full[triu]) == emp_signs)}/6")

# 4. Spectral decomposition of the covariance
# Σ = Σ_i (σ² · |v_i><v_i|) / (2|λ_i|)  (for diagonal σ² and real eigenvalues)
# More precisely: Σ = Σ_i Σ_j (v_i^T Q v_j / (λ_i + λ_j)) v_i v_j^T
# where λ_i are eigenvalues of -G (positive real parts)

print("\n" + "="*70)
print("Spectral decomposition of covariance:")
print("="*70)

# The exact formula for the OU covariance:
# Σ = Σ_{i,j} (v_i^T Q v_j) / (μ_i + μ_j) * v_i v_j^T
# where μ_i = -λ_i(G) > 0, v_i = eigenvectors of G
# Q = diag(σ²)

Q_diag = sig_base**2
mu = -evals_G.real  # decay rates (positive)

print(f"Decay rates μ_i = {-evals_G.real}")
print(f"σ² = {Q_diag}")

# Spectral sum (take real parts — G is real so eigenvalues are real or conjugate pairs)
Sigma_spectral = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        vi_Q_vj = np.real(evecs_G[:, i] @ np.diag(Q_diag) @ evecs_G[:, j])
        Sigma_spectral += vi_Q_vj / (mu[i] + mu[j]) * np.real(np.outer(evecs_G[:, i], evecs_G[:, j]))

d_spec = np.sqrt(np.maximum(np.diag(Sigma_spectral), 1e-30))
corr_spec = Sigma_spectral / d_spec[:, None] / d_spec[None, :]
print(f"\nSpectral reconstruction correlations: {corr_spec[triu]}")
print(f"Spectral signs: {np.sign(corr_spec[triu])}")
print(f"Match (spectral): {np.sum(np.sign(corr_spec[triu]) == emp_signs)}/6")

# 5. Dominant mode analysis: which (i,j) pairs contribute most to each off-diagonal?
print("\n" + "="*70)
print("Mode contribution analysis:")
print("="*70)

for k in range(6):
    a, b = triu[0][k], triu[1][k]
    contributions = np.zeros((n, n))
    total = 0
    for i in range(n):
        for j in range(n):
            vi_Q_vj = evecs_G[:, i] @ np.diag(Q_diag) @ evecs_G[:, j]
            c = vi_Q_vj / (mu[i] + mu[j]) * evecs_G[a, i] * evecs_G[b, j]
            contributions[i, j] = c
            total += c
    print(f"\n  Pair ({a},{b}), sign={np.sign(corr_spec[a,b]):+.0f}, total={total:.6f}")
    # Top 3 contributing (i,j) modes
    flat = contributions.flatten()
    top_idx = np.argsort(np.abs(flat))[::-1][:3]
    for idx in top_idx:
        i, j = idx // n, idx % n
        print(f"    mode ({i},{j}): {flat[idx]:.6f} ({flat[idx]/total*100:.1f}% of total)")

# 6. Test: what happens if we make D uniform? (Remove the D heterogeneity)
print("\n" + "="*70)
print("D-homogeneity test: what if D is uniform?")
print("="*70)

for D_val in [0.01, 0.5, 1.0, 2.0, 5.0, 8.6]:
    D_uni = np.ones(n) * D_val
    corr_u, _ = get_full_omega_corr(K, D_uni, M_base, sig_base, L_kron)
    m = np.sum(np.sign(corr_u[triu]) == emp_signs)
    print(f"  D=uniform({D_val:.2f}): signs={np.sign(corr_u[triu]).astype(int)}, match={m}/6, "
          f"|corr|={np.array2string(np.abs(corr_u[triu]), precision=4)}")

# 7. Test: what if σ is uniform? (Remove the σ heterogeneity)
print("\n" + "="*70)
print("σ-homogeneity test: what if σ is uniform?")
print("="*70)

for sig_val in [0.001, 0.01, 0.05, 0.1]:
    sig_uni = np.ones(n) * sig_val
    corr_s, _ = get_full_omega_corr(K, D_base, M_base, sig_uni, L_kron)
    m = np.sum(np.sign(corr_s[triu]) == emp_signs)
    print(f"  σ=uniform({sig_val:.3f}): signs={np.sign(corr_s[triu]).astype(int)}, match={m}/6")

# Plot: correlation magnitude vs D heterogeneity
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Panel 1: D heterogeneity sweep
ax = axes[0]
D_ratios = np.geomspace(0.01, 100, 50)
for k in range(6):
    corrs_d = []
    for dr in D_ratios:
        D_test = D_base * dr
        c, _ = get_full_omega_corr(K, D_test, M_base, sig_base, L_kron)
        corrs_d.append(c[triu][k])
    corrs_d = np.array(corrs_d)
    ax.plot(D_ratios, corrs_d, label=f'{pair_labels[k]} (emp={emp_signs[k]:+.0f})', alpha=0.7)
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('D scaling factor')
ax.set_ylabel('ω-ω correlation')
ax.set_title('Correlation vs D scaling')
ax.legend(fontsize=7)
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

# Panel 2: σ heterogeneity sweep
ax = axes[1]
for k in range(6):
    corrs_s = []
    for sr in D_ratios:
        sig_test = sig_base * sr
        c, _ = get_full_omega_corr(K, D_base, M_base, sig_test, L_kron)
        corrs_s.append(c[triu][k])
    corrs_s = np.array(corrs_s)
    ax.plot(D_ratios, corrs_s, label=f'{pair_labels[k]} (emp={emp_signs[k]:+.0f})', alpha=0.7)
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('σ scaling factor')
ax.set_ylabel('ω-ω correlation')
ax.set_title('Correlation vs σ scaling')
ax.legend(fontsize=7)
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

# Panel 3: K sweep
ax = axes[2]
K_range = np.geomspace(0.01, 100, 50)
for k in range(6):
    corrs_k = []
    for Kv in K_range:
        c, _ = get_full_omega_corr(Kv, D_base, M_base, sig_base, L_kron)
        corrs_k.append(c[triu][k])
    corrs_k = np.array(corrs_k)
    ax.plot(K_range, corrs_k, label=f'{pair_labels[k]} (emp={emp_signs[k]:+.0f})', alpha=0.7)
ax.axhline(0, color='k', linestyle='--', alpha=0.3)
ax.set_xlabel('K (coupling strength)')
ax.set_ylabel('ω-ω correlation')
ax.set_title('Correlation vs K')
ax.legend(fontsize=7)
ax.set_xscale('log')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48o_spectral_mechanism.png', dpi=150)
print(f"\nSaved: r48o_spectral_mechanism.png")