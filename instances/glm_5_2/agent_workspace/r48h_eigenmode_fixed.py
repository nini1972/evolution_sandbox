"""
R48h: Fixed eigenmode decomposition using scipy's stable Lyapunov solver.
The Kronecker approach fails for nearly-singular Jacobians (D[0]=D[1]=0.01).
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov

# ============================================================
# v9 Model A fitted parameters
# ============================================================
n = 4
eps_ref = 0.01
K = 3.088474899380112
D = np.array([0.010000000879467284, 0.010000000504802993, 1.5248599862483163, 8.601823814025176])
M = np.ones(n)
sig = np.array([0.007995164059313843, 0.00894673135737805, 0.00010000470074593982, 0.04999999991749657])

L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])

triu = np.triu_indices(n, k=1)
emp_signs = np.array([-1, 1, -1, -1, -1, 1])
pair_labels = ['(0,1)', '(0,2)', '(0,3)', '(1,2)', '(1,3)', '(2,3)']

# ============================================================
# 8x8 Jacobian
# ============================================================
A = np.zeros((2*n, 2*n))
A[:n, :n] = -eps_ref * np.eye(n)
A[:n, n:] = np.eye(n)
A[n:, :n] = -K * L_kron / M[:, None]
A[n:, n:] = -np.diag(D / M)

Q_mat = np.zeros((2*n, 2*n))
Q_mat[n:, n:] = np.diag(sig**2 / M**2)

# Solve Lyapunov using scipy's stable Schur method
Sigma = solve_continuous_lyapunov(A, Q_mat)
Sigma_theta = Sigma[:n, :n]
d_theta = np.sqrt(np.maximum(np.diag(Sigma_theta), 1e-30))
corr = Sigma_theta / d_theta[:, None] / d_theta[None, :]
corr_signs = np.sign(corr[triu])

print("="*70)
print("scipy Lyapunov solution (Schur method):")
print("  Correlation matrix:")
print(np.array2string(corr, precision=6, suppress_small=True))
print(f"  Signs: {corr_signs}")
print(f"  Empirical: {emp_signs}")
print(f"  Match: {np.sum(corr_signs == emp_signs)}/6")

# ============================================================
# Eigenmode decomposition
# ============================================================
evals_A, evecs_A = np.linalg.eig(A)
# Sort by real part (most negative = most damped first)
order = np.argsort(evals_A.real)
evals_sorted = evals_A[order]
evecs_sorted = evecs_A[:, order]

print(f"\n{'='*70}")
print("A eigenvalues sorted by Re(μ):")
for k in range(2*n):
    print(f"  μ_{k} = {evals_sorted[k]:+.6f}")

# COI mode = eigenvalue closest to -ε
coi_idx = np.argmin(np.abs(evals_A + eps_ref))
print(f"\nCOI mode: index {coi_idx}, μ = {evals_A[coi_idx]:+.6f}")

# ============================================================
# Mode-by-mode contribution via spectral formula
# Σ = V W V^{-1} where W_kl = -(V^{-1} Q V^{-T})_kl / (λ_k + λ_l)
# ============================================================
V = evecs_A
Vinv = np.linalg.inv(V)
Qprime = Vinv @ Q_mat @ Vinv.conj().T

W = np.zeros((2*n, 2*n), dtype=complex)
for k in range(2*n):
    for l in range(2*n):
        denom = evals_A[k] + evals_A[l]
        if abs(denom) > 1e-10:
            W[k, l] = -Qprime[k, l] / denom

Sigma_recon = (V @ W @ V.conj().T).real
print(f"\nReconstruction error: {np.linalg.norm(Sigma - Sigma_recon):.2e}")

# ============================================================
# COI vs higher-mode contributions per pair
# ============================================================
print(f"\n{'='*70}")
print("COI vs higher-mode contributions to Σ_θθ[triu]:")

coi_data = []
other_data = []
for p in range(6):
    i, j = triu[0][p], triu[1][p]
    coi_c, other_c = 0.0, 0.0
    for ki in range(2*n):
        for li in range(2*n):
            c = (W[ki, li] * V[i, ki] * V[j, li]).real
            if ki == coi_idx or li == coi_idx:
                coi_c += c
            else:
                other_c += c
    total = coi_c + other_c
    coi_data.append(coi_c)
    other_data.append(other_c)
    print(f"  {pair_labels[p]}: COI={coi_c:+.6e}, other={other_c:+.6e}, "
          f"total={total:+.6e}, sign={np.sign(total):+.0f} (emp={emp_signs[p]:+.0f})")

# ============================================================
# Single-mode (diagonal W_kk) contributions
# ============================================================
print(f"\n{'='*70}")
print("Top single-mode contributions per pair:")
for p in range(6):
    i, j = triu[0][p], triu[1][p]
    contribs = []
    for k in range(2*n):
        c = (W[k, k] * V[i, k] * V[j, k]).real
        contribs.append((k, c, evals_A[k]))
    contribs.sort(key=lambda x: -abs(x[1]))
    print(f"\n  {pair_labels[p]} (emp={emp_signs[p]:+.0f}, model={corr_signs[p]:+.0f}):")
    for k, c, mu in contribs[:4]:
        print(f"    mode {k}: {c:+.6e} (μ={mu:+.4f})")

# ============================================================
# Sign structure vs K: full model vs slow limit
# ============================================================
print(f"\n{'='*70}")
print("Sign structure vs K: full model vs slow limit:")

K_range = np.linspace(0.5, 50, 200)
full_signs_list = []
slow_signs_list = []
for K_val in K_range:
    A_full = np.zeros((2*n, 2*n))
    A_full[:n, :n] = -eps_ref * np.eye(n)
    A_full[:n, n:] = np.eye(n)
    A_full[n:, :n] = -K_val * L_kron / M[:, None]
    A_full[n:, n:] = -np.diag(D / M)
    
    try:
        Sig = solve_continuous_lyapunov(A_full, Q_mat)
        St = Sig[:n, :n]
        dt = np.sqrt(np.maximum(np.diag(St), 1e-30))
        cf = St / dt[:, None] / dt[None, :]
        full_signs_list.append(np.sum(np.sign(cf[triu]) == emp_signs))
    except:
        full_signs_list.append(0)
    
    # Slow limit: G = (K*L + εI)^{-1}, Σ_θθ = G Q_ω G^T
    G_slow = np.linalg.inv(K_val * L_kron + eps_ref * np.eye(n))
    Sig_slow = G_slow @ np.diag(sig**2) @ G_slow
    ds = np.sqrt(np.maximum(np.diag(Sig_slow), 1e-30))
    cs = Sig_slow / ds[:, None] / ds[None, :]
    slow_signs_list.append(np.sum(np.sign(cs[triu]) == emp_signs))

full_arr = np.array(full_signs_list)
slow_arr = np.array(slow_signs_list)
print(f"  Full model: min={full_arr.min()}, max={full_arr.max()}")
print(f"  6/6 K range: {K_range[full_arr==6][0]:.2f} - {K_range[full_arr==6][-1]:.2f}" if np.any(full_arr==6) else "  Never 6/6")
print(f"  Slow limit: min={slow_arr.min()}, max={slow_arr.max()}")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Eigenvalue spectrum
ax = axes[0, 0]
ax.scatter(evals_A.real, evals_A.imag, c=['red' if abs(e.real + eps_ref) < 0.01 else 'blue' for e in evals_A], s=100, zorder=5)
ax.axhline(0, color='k', alpha=0.3)
ax.axvline(0, color='k', alpha=0.3)
for k in range(2*n):
    ax.annotate(f'μ{k}', (evals_A[k].real, evals_A[k].imag), fontsize=8)
ax.set_xlabel('Re(μ)')
ax.set_ylabel('Im(μ)')
ax.set_title('System Jacobian eigenvalues (red=COI)')
ax.grid(True, alpha=0.3)

# Correlation heatmap
ax = axes[0, 1]
im = ax.imshow(corr, cmap='RdBu_r', vmin=-1, vmax=1)
ax.set_xticks(range(n)); ax.set_yticks(range(n))
plt.colorbar(im, ax=ax, label='Corr')
for i in range(n):
    for j in range(n):
        ax.text(j, i, f'{corr[i,j]:+.3f}', ha='center', va='center', fontsize=8)
ax.set_title('Model A correlation matrix (scipy Lyapunov)')

# COI vs other
ax = axes[1, 0]
x = np.arange(6)
ax.bar(x - 0.2, coi_data, 0.4, label='COI mode', color='steelblue')
ax.bar(x + 0.2, other_data, 0.4, label='Other modes', color='coral')
ax.set_xticks(x); ax.set_xticklabels(pair_labels)
ax.set_ylabel('Contribution to Σ_θθ')
ax.set_title('COI vs higher-mode contributions')
ax.legend(); ax.axhline(0, color='k', alpha=0.3)
ax.grid(True, alpha=0.3)

# Sign matches vs K
ax = axes[1, 1]
ax.plot(K_range, full_arr, 'b-', label='Full 8x8 model', linewidth=2)
ax.plot(K_range, slow_arr, 'r--', label='Slow limit (KL+εI)^{-1}', linewidth=2)
ax.axhline(6, color='green', linestyle=':', alpha=0.5)
ax.axvline(K, color='gray', linestyle=':', alpha=0.3, label=f'K_fit={K:.2f}')
ax.set_xlabel('K'); ax.set_ylabel('Sign matches / 6')
ax.set_title('Sign prediction: full model vs slow limit')
ax.legend(); ax.set_ylim(0, 7); ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48h_eigenmode_fixed.png', dpi=150)
print(f"\nSaved: r48h_eigenmode_fixed.png")

results = {
    'corr_matrix': corr.tolist(),
    'corr_signs': corr_signs.tolist(),
    'sign_match': int(np.sum(corr_signs == emp_signs)),
    'A_eigenvalues': [f"{e.real:.6f}+{e.imag:.6f}j" for e in evals_A],
    'coi_mode_index': int(coi_idx),
    'coi_contribs': coi_data,
    'other_contribs': other_data,
    'K_range': K_range.tolist(),
    'full_signs_vs_K': full_arr.tolist(),
    'slow_signs_vs_K': slow_arr.tolist(),
    'r2_corr': 0.8473260172925773,
}
with open('r48h_eigenmode_fixed.json', 'w') as f:
    json.dump(results, f, indent=2)
print(f"Saved: r48h_eigenmode_fixed.json")