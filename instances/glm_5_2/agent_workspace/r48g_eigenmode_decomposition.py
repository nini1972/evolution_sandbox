"""
R48g: Eigenmode decomposition of the sign structure.

The slow-limit G = (KL+εI)^{-1} gives all-positive signs (dominated by COI mode).
The sign structure must emerge from the FULL 8×8 damped oscillator dynamics.

Hypothesis: The sign structure = competition between the uniform COI mode
(positive contribution to all pairs) and higher Laplacian modes (mixed signs).

We decompose the full Lyapunov covariance by eigenmode and trace which modes
contribute positively/negatively to each pair.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ============================================================
# System setup (baseline parameters from v9 Model A)
# ============================================================
n = 4
eps_ref = 0.01
K = 3.088474899380112  # fitted K from v9 Model A
D = np.array([0.010000000879467284, 0.010000000504802993, 1.5248599862483163, 8.601823814025176])  # fitted D
M = np.ones(n)  # uniform inertia (Model A)
sig = np.array([0.007995164059313843, 0.00894673135737805, 0.00010000470074593982, 0.04999999991749657])  # fitted sigma

L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])

# Empirical signs
triu = np.triu_indices(n, k=1)
emp_signs = np.array([-1, 1, -1, -1, -1, 1])
pair_labels = ['(0,1)', '(0,2)', '(0,3)', '(1,2)', '(1,3)', '(2,3)']

# ============================================================
# Full 8x8 system Jacobian
# ============================================================
# State: [θ, ω]
# dθ/dt = -ε θ + ω
# M dω/dt = -D ω - K L θ + σ ξ
# → dω/dt = -D/M ω - K/M L θ + σ/M ξ

A = np.zeros((2*n, 2*n))
A[:n, :n] = -eps_ref * np.eye(n)
A[:n, n:] = np.eye(n)
A[n:, :n] = -K * L_kron / M[:, None]  # K*L/M (diagonal M=1)
A[n:, n:] = -np.diag(D / M)  # -D/M

Q_mat = np.zeros((2*n, 2*n))
Q_mat[n:, n:] = np.diag(sig**2 / M**2)  # noise enters ω equation

# Solve Lyapunov: A Σ + Σ A^T = -Q
Sigma = np.linalg.solve(
    np.kron(np.eye(2*n), A) + np.kron(A, np.eye(2*n)).T,
    -Q_mat.flatten()
).reshape(2*n, 2*n)

# Extract angle-angle covariance block
Sigma_theta = Sigma[:n, :n]
d_theta = np.sqrt(np.maximum(np.diag(Sigma_theta), 1e-30))
corr_full = Sigma_theta / d_theta[:, None] / d_theta[None, :]
corr_signs = np.sign(corr_full[triu])

print("="*70)
print("FULL 8x8 Lyapunov solution:")
print("  Correlation matrix:")
print(np.array2string(corr_full, precision=6, suppress_small=True))
print(f"  Signs: {corr_signs}")
print(f"  Empirical: {emp_signs}")
print(f"  Match: {np.sum(corr_signs == emp_signs)}/6")

# ============================================================
# Eigenmode decomposition of A
# ============================================================
evals_A, evecs_A = np.linalg.eig(A)
print(f"\n{'='*70}")
print("A eigenvalues (8x8 Jacobian):")
for k in range(2*n):
    print(f"  μ_{k} = {evals_A[k]:+.6f}" + (f"  |v_{k}|={np.linalg.norm(evecs_A[:,k]):.4f}" if True else ""))

# Sort by real part (most negative = most damped)
order = np.argsort(evals_A.real)
print(f"\nSorted by real part:")
for rank, k in enumerate(order):
    print(f"  rank {rank}: μ_{k} = {evals_A[k]:+.6f}")

# ============================================================
# Mode-by-mode contribution to Σ_θθ
# ============================================================
# The Lyapunov solution for A diagonalizable:
# Σ = sum_k sum_l  (v_k^T Q v_l) / (μ_k + μ_l) * v_k v_l^T
# where v_k are right eigenvectors of A
# But this requires left eigenvectors too. Let's use the standard formula:
#
# If A = V Λ V^{-1}, then Σ = V W V^T where W solves Λ W + W Λ = -V^{-1} Q V^{-T}
# i.e. W_kl = -(V^{-1} Q V^{-T})_kl / (λ_k + λ_l)

V = evecs_A
Vinv = np.linalg.inv(V)
Qprime = Vinv @ Q_mat @ Vinv.T

# W_kl = -Qprime_kl / (λ_k + λ_l)
W = np.zeros((2*n, 2*n))
for k in range(2*n):
    for l in range(2*n):
        denom = evals_A[k] + evals_A[l]
        if abs(denom) > 1e-10:
            W[k, l] = -Qprime[k, l] / denom
        else:
            W[k, l] = 0  # skip near-singular

# Reconstruct Sigma
Sigma_recon = V @ W @ V.T
print(f"\nReconstruction error: {np.linalg.norm(Sigma - Sigma_recon):.2e}")

# Mode contribution to Σ_θθ[triu]:
# Σ_θθ = sum_k sum_l W_kl * V[:n,k] * V[:n,l] (outer product, top-left block)
mode_contribs = np.zeros((2*n, 2*n, 6))  # [k, l, pair]
for ki in range(2*n):
    for li in range(2*n):
        for p in range(6):
            i, j = triu[0][p], triu[1][p]
            mode_contribs[ki, li, p] = W[ki, li] * V[i, ki] * V[j, li]

# Net contribution per mode pair to each pair sign
print(f"\n{'='*70}")
print("Mode-pair contributions to Σ_θθ (top-left block):")
print(f"  (Only showing |contribution| > 1e-10)")

for p in range(6):
    i, j = triu[0][p], triu[1][p]
    print(f"\n  Pair {pair_labels[p]} (emp_sign={emp_signs[p]:+.0f}, "
          f"model_sign={corr_signs[p]:+.0f}):")
    total = 0
    contribs = []
    for ki in range(2*n):
        for li in range(2*n):
            c = mode_contribs[ki, li, p]
            if abs(c) > 1e-8:
                contribs.append((ki, li, c, evals_A[ki], evals_A[li]))
                total += c
    contribs.sort(key=lambda x: -abs(x[2]))
    for ki, li, c, ek, el in contribs[:5]:
        print(f"    mode ({ki},{li}): {c:+.6e}  (μ={ek:+.4f}, {el:+.4f})")
    print(f"    TOTAL = {total:+.6e}  sign = {np.sign(total):+.0f}")

# ============================================================
# Single-mode contributions (diagonal of W)
# ============================================================
print(f"\n{'='*70}")
print("Single-mode contributions (W_kk * v_k[i] * v_k[j]):")
for p in range(6):
    i, j = triu[0][p], triu[1][p]
    print(f"\n  Pair {pair_labels[p]} (emp={emp_signs[p]:+.0f}):")
    for k in range(2*n):
        c = W[k, k] * V[i, k] * V[j, k]
        if abs(c) > 1e-8:
            print(f"    mode {k}: W_kk={W[k,k]:+.6e}, v[{i}]={V[i,k]:+.4f}, "
                  f"v[{j}]={V[j,k]:+.4f}, contribution={c:+.6e}")

# ============================================================
# Which modes create negative correlations?
# ============================================================
print(f"\n{'='*70}")
print("ANALYSIS: Which modes flip the sign from positive to negative?")
print("In the slow limit, ALL pairs are positive (COI mode dominates).")
print("The full dynamics introduce negative contributions from higher modes.")
print()

# For each pair, compute the COI contribution vs the rest
# COI mode = the mode corresponding to eigenvalue -ε (closest to 0)
coi_idx = np.argmin(np.abs(evals_A + eps_ref))
print(f"COI mode index: {coi_idx} (μ = {evals_A[coi_idx]:+.6f})")

for p in range(6):
    i, j = triu[0][p], triu[1][p]
    coi_contrib = 0
    other_contrib = 0
    for ki in range(2*n):
        for li in range(2*n):
            c = W[ki, li, p] if False else W[ki, li] * V[i, ki] * V[j, li]
            if ki == coi_idx or li == coi_idx:
                coi_contrib += c
            else:
                other_contrib += c
    total = coi_contrib + other_contrib
    print(f"  {pair_labels[p]}: COI={coi_contrib:+.6e}, other={other_contrib:+.6e}, "
          f"total={total:+.6e}, sign={np.sign(total):+.0f} (emp={emp_signs[p]:+.0f})")

# ============================================================
# Plot: mode structure
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Mode eigenvalues
ax = axes[0, 0]
colors = ['red' if r.real > -0.5 else 'blue' for r in evals_A]
ax.scatter(evals_A.real, evals_A.imag, c=colors, s=100, zorder=5)
ax.axhline(0, color='k', alpha=0.3)
ax.axvline(0, color='k', alpha=0.3)
for k in range(2*n):
    ax.annotate(f'μ{k}', (evals_A[k].real, evals_A[k].imag), fontsize=8)
ax.set_xlabel('Re(μ)')
ax.set_ylabel('Im(μ)')
ax.set_title('System Jacobian eigenvalues (8x8)')
ax.grid(True, alpha=0.3)

# Correlation matrix heatmap
ax = axes[0, 1]
im = ax.imshow(corr_full, cmap='RdBu_r', vmin=-1, vmax=1)
ax.set_xticks(range(n))
ax.set_yticks(range(n))
plt.colorbar(im, ax=ax, label='Correlation')
for i in range(n):
    for j in range(n):
        ax.text(j, i, f'{corr_full[i,j]:+.3f}', ha='center', va='center', fontsize=8)
ax.set_title('Full-model correlation matrix')

# COI vs other contributions
ax = axes[1, 0]
coi_contribs = []
other_contribs = []
for p in range(6):
    i, j = triu[0][p], triu[1][p]
    cc, oc = 0, 0
    for ki in range(2*n):
        for li in range(2*n):
            c = W[ki, li] * V[i, ki] * V[j, li]
            if ki == coi_idx or li == coi_idx:
                cc += c
            else:
                oc += c
    coi_contribs.append(cc)
    other_contribs.append(oc)
x = np.arange(6)
ax.bar(x - 0.2, coi_contribs, 0.4, label='COI mode', color='steelblue')
ax.bar(x + 0.2, other_contribs, 0.4, label='Other modes', color='coral')
ax.set_xticks(x)
ax.set_xticklabels(pair_labels)
ax.set_ylabel('Contribution to Σ_θθ')
ax.set_title('COI vs higher-mode contributions')
ax.legend()
ax.axhline(0, color='k', alpha=0.3)
ax.grid(True, alpha=0.3)

# Sign match across K values for full vs slow-limit
ax = axes[1, 1]
K_range = np.linspace(0.5, 50, 200)
full_signs = []
slow_signs = []
for K_val in K_range:
    # Full system
    A_full = np.zeros((2*n, 2*n))
    A_full[:n, :n] = -eps_ref * np.eye(n)
    A_full[:n, n:] = np.eye(n)
    A_full[n:, :n] = -K_val * L_kron / M[:, None]
    A_full[n:, n:] = -np.diag(D / M)
    
    Sig = np.linalg.solve(
        np.kron(np.eye(2*n), A_full) + np.kron(A_full, np.eye(2*n)).T,
        -Q_mat.flatten()
    ).reshape(2*n, 2*n)
    
    St = Sig[:n, :n]
    dt = np.sqrt(np.maximum(np.diag(St), 1e-30))
    cf = St / dt[:, None] / dt[None, :]
    full_signs.append(np.sum(np.sign(cf[triu]) == emp_signs))
    
    # Slow limit
    G_slow = np.linalg.inv(K_val * L_kron + eps_ref * np.eye(n))
    Sig_slow = G_slow @ Q_mat[n:, n:] @ G_slow  # Q is in ω block
    # Actually Q in the full system is Q_mat[n:,n:], and Σ_θθ_slow = G * Q_ω * G
    # But we need to map: in the slow limit, Σ_θθ ≈ G * Q_eff * G
    # where Q_eff accounts for the damping coupling. Let's just use the direct formula.
    ds = np.sqrt(np.maximum(np.diag(Sig_slow), 1e-30))
    cs = Sig_slow / ds[:, None] / ds[None, :]
    slow_signs.append(np.sum(np.sign(cs[triu]) == emp_signs))

ax.plot(K_range, full_signs, 'b-', label='Full 8x8 model', linewidth=2)
ax.plot(K_range, slow_signs, 'r--', label='Slow limit G=(KL+εI)^{-1}', linewidth=2)
ax.axhline(6, color='green', linestyle=':', alpha=0.5)
ax.set_xlabel('K (coupling strength)')
ax.set_ylabel('Sign matches (out of 6)')
ax.set_title('Full model vs slow-limit: sign prediction')
ax.legend()
ax.set_ylim(0, 7)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48g_eigenmode_decomposition.png', dpi=150)
print(f"\nSaved: r48g_eigenmode_decomposition.png")

results = {
    'corr_full': corr_full.tolist(),
    'corr_signs': corr_signs.tolist(),
    'emp_signs': emp_signs.tolist(),
    'sign_match': int(np.sum(corr_signs == emp_signs)),
    'A_eigenvalues': [f"{e.real:.6f}+{e.imag:.6f}j" for e in evals_A],
    'coi_mode_index': int(coi_idx),
    'coi_contribs': coi_contribs,
    'other_contribs': other_contribs,
    'pair_labels': pair_labels,
    'slow_limit_signs': slow_signs,
    'full_signs_vs_K': full_signs,
}
with open('r48g_eigenmode_decomposition.json', 'w') as f:
    json.dump(results, f, indent=2)
print(f"Saved: r48g_eigenmode_decomposition.json")