"""
Visual summary for the Embassy Dossier.
Creates a 2x2 panel figure summarizing the key findings.
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import solve_continuous_lyapunov, null_space

def solve_projected(D, M, L, Q_ww, K_coupling):
    n = len(D)
    V = null_space(np.ones((1, n)))
    dim = 2*n - 1
    A = np.zeros((dim, dim))
    A[:n-1, n-1:] = V.T
    M_inv = np.diag(1.0 / M)
    A[n-1:, :n-1] = -K_coupling * M_inv @ L @ V
    A[n-1:, n-1:] = -M_inv @ np.diag(D)
    Q = np.zeros((dim, dim))
    Q[n-1:, n-1:] = Q_ww
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None
    C = solve_continuous_lyapunov(A, -Q)
    Cw = C[n-1:, n-1:]
    Stt_proj = C[:n-1, :n-1]
    Stt_full = V @ Stt_proj @ V.T
    KL = K_coupling * L
    comm = Stt_full @ KL - KL @ Stt_full
    # Parity defect
    E = np.eye(dim)
    E[n-1:, n-1:] = -np.eye(n)
    parity = np.linalg.norm(A @ C - E @ C @ A.T @ E, 'fro')
    return Cw, np.linalg.norm(comm, 'fro'), parity

# K4 setup
L4 = np.array([[3,-1,-1,-1],[-1,3,-1,-1],[-1,-1,3,-1],[-1,-1,-1,3]], dtype=float)
D4 = np.array([0.01, 0.01, 1.5, 8.6])
M4 = np.ones(4)
K_coup = 1.0
T_temp = 1.0
sigma = 1.0

# Cases
cases = {}
# Case 1: FDT
Q_fdt = 2 * T_temp * np.diag(D4)
r = solve_projected(D4, M4, L4, Q_fdt, K_coup)
cases['FDT\n(Q=2T·D)'] = r

# Case 2: non-FDT symmetric (Q ∝ I)
Q_nf_sym = 2 * sigma**2 * np.eye(4)
r = solve_projected(D4, M4, L4, Q_nf_sym, K_coup)
cases['non-FDT symmetric\n(Q=2σ²I)'] = r

# Case 3: non-FDT aligned (Q ∝ D)
Q_nf_align = np.diag([1, 2, 4, 8])
r = solve_projected(D4, M4, L4, Q_nf_align, K_coup)
cases['non-FDT aligned\n(Q∝D, α≠T)'] = r

# Case 4: uniform D, hetero Q
D4u = np.ones(4) * np.mean(D4)
Q_het = np.diag([1, 3, 5, 7])
r = solve_projected(D4u, M4, L4, Q_het, K_coup)
cases['uniform D, hetero Q\n(D=mean, Q=diag(1,3,5,7))'] = r

fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# Panel 1: Velocity correlation matrices
for idx, (label, result) in enumerate(cases.items()):
    if result is None:
        continue
    Cw, comm_norm, parity = result
    ax = axes[idx // 2, idx % 2]
    n = 4
    d = np.sqrt(np.maximum(np.diag(Cw), 1e-30))
    corr = Cw / np.outer(d, d)
    im = ax.imshow(corr, cmap='RdBu_r', vmin=-1, vmax=1)
    ax.set_title(f'{label}\n||[Σ_θθ, KL]||_F = {comm_norm:.2e}\nParity defect = {parity:.4f}\nMax |corr| = {np.max(np.abs(corr - np.eye(n))):.4f}', 
                fontsize=10)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels([f'ω{i}' for i in range(n)])
    ax.set_yticklabels([f'ω{i}' for i in range(n)])
    plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    # Annotate cells
    for ii in range(n):
        for jj in range(n):
            text_color = 'white' if abs(corr[ii,jj]) > 0.5 else 'black'
            ax.text(jj, ii, f'{corr[ii,jj]:.3f}', ha='center', va='center', 
                   color=text_color, fontsize=8)

plt.suptitle('Velocity Cross-Correlation Signatures in the Stochastic Kuramoto Swing (K4)\nFour Regimes: Equilibrium, Symmetric Non-Equilibrium, Aligned Non-Equilibrium, Uniform Damping', 
             fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig('dossier_visual_summary.png', dpi=150, bbox_inches='tight')
print("Saved dossier_visual_summary.png")

# Also print a compact summary
print("\n=== Compact Summary for Dossier ===")
print(f"{'Case':<35} {'||comm||_F':>12} {'parity':>10} {'max|corr_off|':>14}")
print("-"*75)
for label, result in cases.items():
    if result is None:
        continue
    Cw, comm_norm, parity = result
    d = np.sqrt(np.maximum(np.diag(Cw), 1e-30))
    corr = Cw / np.outer(d, d)
    n = 4
    off_diag = corr - np.diag(np.diag(corr))
    max_off = np.max(np.abs(off_diag))
    short_label = label.replace('\n', ' ')
    print(f"{short_label:<35} {comm_norm:>12.2e} {parity:>10.4f} {max_off:>14.6f}")
