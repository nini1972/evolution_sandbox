"""
R48e-v6: 2nd-order swing equation model + regularized 3rd-order.

The 3rd-order governor model has a conditioning problem:
  - T_g ~ 100s creates a slow mode
  - D ~ 10 creates a stiff mode
  - 100:1 timescale separation makes Lyapunov ill-conditioned

v6 tests:
1. Pure 2nd-order swing (δ, ω only, no governor) with heterogeneous D
   - States: [δ, ω], 2n×2n system
   - A = [[0, I], [-K*L/M, -D/M]]
   - Much better conditioned (no slow governor mode)
   
2. Regularized 3rd-order with diagonal loading ε·I

3. Compare sign matches and R² across models.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov
from scipy.optimize import differential_evolution
from colony_lib.datasets import load_dataset

# ============================================================
# Data (embedded from v3)
# ============================================================
emp_corr = np.array([
    [1.0, -0.21801808534653278, 0.45085414770944404, -0.23289189954438191],
    [-0.21801808534653275, 1.0, -0.2418112583748279, -0.12296216490435437],
    [0.4508541477094441, -0.2418112583748279, 1.0, 0.050063474582855906],
    [-0.2328918995443819, -0.12296216490435437, 0.0500634745828559, 1.0]
])
emp_cov = np.array([
    [5.273758506578488e-05, -2.15764747255891e-05, 3.280165451802465e-05, -9.26115577619326e-06],
    [-2.15764747255891e-05, 0.00018571872619013927, -3.301443934989069e-05, -9.175928813204369e-06],
    [3.280165451802465e-05, -3.301443934989069e-05, 0.00010036889030037278, 2.74644708378255e-06],
    [-9.26115577619326e-06, -9.175928813204369e-06, 2.74644708378255e-06, 2.9984814975406174e-05]
])

n = 4
edges = [(0,2), (0,3), (1,3), (2,3)]
A_topo = np.zeros((n,n))
for i,j in edges:
    A_topo[i,j] = A_topo[j,i] = 1
L_topo = np.diag(A_topo.sum(axis=1)) - A_topo

# Load bus signals for mode-rate analysis
ds = load_dataset('power_grid_ieee')
sm = ds.signal_matrix()
bus_cols = [c for c in ds.signal_columns if 'bus' in c and 'freq' in c]
bus_idx = [ds.signal_columns.index(c) for c in bus_cols]
bus_data = sm[:, bus_idx]
fs = ds.fs
bus_dm = bus_data - bus_data.mean(axis=0)

L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
evals_kron = np.linalg.eigvalsh(L_kron)

triu = np.triu_indices(n, k=1)
labels = [f"({i},{j})" for i,j in zip(*triu)]

# ============================================================
# Model builders
# ============================================================
def build_2nd_order(K, D, sig, L, n=4, M=None):
    """2nd-order swing: δ_dot=ω, M·ω_dot=-D·ω-K·L·δ+σ·ξ"""
    if M is None:
        M = np.ones(n)
    A = np.zeros((2*n, 2*n))
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L / M[:,None]
    A[n:2*n, n:2*n] = -np.diag(D) / M[:,None]
    Q = np.zeros((2*n, 2*n))
    Q[n:2*n, n:2*n] = np.diag(sig**2) / M[:,None]**2
    return A, Q

def build_3rd_order(K, D, Tg, sig, L, n=4, R_droop=0.05, M=None):
    """3rd-order: adds governor Pm with time constant Tg"""
    if M is None:
        M = np.ones(n)
    A = np.zeros((3*n, 3*n))
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L / M[:,None]
    A[n:2*n, n:2*n] = -np.diag(D) / M[:,None]
    A[n:2*n, 2*n:3*n] = np.eye(n) / M[:,None]
    A[2*n:3*n, n:2*n] = -(1.0/R_droop) * np.eye(n) / Tg[:,None]
    A[2*n:3*n, 2*n:3*n] = -np.eye(n) / Tg[:,None]
    Q = np.zeros((3*n, 3*n))
    Q[n:2*n, n:2*n] = np.diag(sig**2) / M[:,None]**2
    return A, Q

def predict_corr(A, Q, n=4, reg_eps=1e-6):
    """Solve Lyapunov, extract δ-δ correlation."""
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= 0:
        return None, None, None
    # Regularize Q for conditioning
    Q_reg = Q + reg_eps * np.eye(A.shape[0])
    try:
        X = solve_continuous_lyapunov(A, -Q_reg)
    except Exception as e:
        print(f"    Lyapunov failed: {e}")
        return None, None, None
    cov = X[:n, :n]
    d = np.sqrt(np.maximum(np.diag(cov), 1e-30))
    if np.any(d < 1e-20):
        return None, None, None
    corr = cov / d[:,None] / d[None,:]
    return cov, corr, evals

def evaluate(corr, emp_corr, emp_cov=None, cov=None):
    """Compute metrics."""
    if corr is None:
        return {'signs': 0, 'r2_corr': -1e6, 'r2_cov': -1e6}
    triu = np.triu_indices(corr.shape[0], k=1)
    signs = int(np.sum(np.sign(corr[triu]) == np.sign(emp_corr[triu])))
    corr_resid = np.sum((corr[triu] - emp_corr[triu])**2)
    corr_total = np.sum(emp_corr[triu]**2)
    r2_corr = 1 - corr_resid / corr_total
    r2_cov = 0.0
    if cov is not None and emp_cov is not None:
        log_pred = np.log(np.abs(cov[triu]) + 1e-30)
        log_emp = np.log(np.abs(emp_cov[triu]) + 1e-30)
        r2_cov = 1 - np.sum((log_pred - log_emp)**2) / np.sum((log_emp - log_emp.mean())**2)
    return {'signs': signs, 'r2_corr': float(r2_corr), 'r2_cov': float(r2_cov)}

# ============================================================
# 1. 2nd-order swing equation fit
# ============================================================
print("="*60)
print("1. 2nd-order swing equation (δ, ω only)")
print("="*60)

def obj_2nd(params, L, emp_corr, emp_cov, n=4):
    K = np.clip(params[0], 0.1, 50)
    D = np.clip(params[1:5], 0.01, 20)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    A, Q = build_2nd_order(K, D, sig, L, n)
    cov, corr, evals = predict_corr(A, Q, n)
    if corr is None:
        return 1e6
    m = evaluate(corr, emp_corr, emp_cov, cov)
    sign_pen = (6 - m['signs']) * 0.3
    return -m['r2_corr'] + sign_pen

bounds_2nd = [
    (0.1, 50),     # K
    (0.01, 20),    # D[0:4]
    (0.01, 20),
    (0.01, 20),
    (0.01, 20),
    (1e-4, 0.05),  # sig[0:4]
    (1e-4, 0.05),
    (1e-4, 0.05),
    (1e-4, 0.05),
]

print("  Running differential evolution...")
result_2nd = differential_evolution(
    obj_2nd, bounds_2nd, args=(L_topo, emp_corr, emp_cov, n),
    maxiter=500, tol=1e-10, seed=42, workers=1, popsize=25,
    mutation=(0.5, 1.5), recombination=0.7
)

K_2 = np.clip(result_2nd.x[0], 0.1, 50)
D_2 = np.clip(result_2nd.x[1:5], 0.01, 20)
sig_2 = np.clip(result_2nd.x[5:9], 1e-4, 0.05)

A_2, Q_2 = build_2nd_order(K_2, D_2, sig_2, L_topo, n)
cov_2, corr_2, evals_2 = predict_corr(A_2, Q_2, n)
m_2 = evaluate(corr_2, emp_corr, emp_cov, cov_2)

print(f"  K={K_2:.4f}, D={np.round(D_2,4)}, sig={np.round(sig_2,6)}")
print(f"  Eigenvalues: {np.round(np.sort(evals_2.real), 4)}")
print(f"  Signs: {m_2['signs']}/6, R²(corr)={m_2['r2_corr']:.4f}, R²(cov)={m_2['r2_cov']:.4f}")
print(f"  Predicted corr:\n{np.round(corr_2, 4)}")

# Sign detail
for k, label in enumerate(labels):
    match = np.sign(corr_2[triu][k]) == np.sign(emp_corr[triu][k])
    print(f"    {label}: emp={emp_corr[triu][k]:+.4f} pred={corr_2[triu][k]:+.4f} {'✓' if match else '✗'}")

# ============================================================
# 2. Regularized 3rd-order with looser bounds
# ============================================================
print(f"\n{'='*60}")
print("2. Regularized 3rd-order (D∈[0.01,50], Tg∈[5,500])")
print("="*60)

def obj_3rd(params, L, emp_corr, emp_cov, n=4):
    K = np.clip(params[0], 0.1, 50)
    D = np.clip(params[1:5], 0.01, 50)
    Tg = np.clip(params[5:9], 5, 500)
    sig = np.clip(params[9:13], 1e-4, 0.05)
    A, Q = build_3rd_order(K, D, Tg, sig, L, n)
    cov, corr, evals = predict_corr(A, Q, n, reg_eps=1e-4)
    if corr is None:
        return 1e6
    m = evaluate(corr, emp_corr, emp_cov, cov)
    sign_pen = (6 - m['signs']) * 0.3
    return -m['r2_corr'] + sign_pen

bounds_3rd = [
    (0.1, 50),     # K
    (0.01, 50),    # D
    (0.01, 50),
    (0.01, 50),
    (0.01, 50),
    (5, 500),      # Tg
    (5, 500),
    (5, 500),
    (5, 500),
    (1e-4, 0.05),  # sig
    (1e-4, 0.05),
    (1e-4, 0.05),
    (1e-4, 0.05),
]

print("  Running differential evolution...")
result_3rd = differential_evolution(
    obj_3rd, bounds_3rd, args=(L_topo, emp_corr, emp_cov, n),
    maxiter=500, tol=1e-10, seed=123, workers=1, popsize=25,
    mutation=(0.5, 1.5), recombination=0.7
)

K_3 = np.clip(result_3rd.x[0], 0.1, 50)
D_3 = np.clip(result_3rd.x[1:5], 0.01, 50)
Tg_3 = np.clip(result_3rd.x[5:9], 5, 500)
sig_3 = np.clip(result_3rd.x[9:13], 1e-4, 0.05)

A_3, Q_3 = build_3rd_order(K_3, D_3, Tg_3, sig_3, L_topo, n)
cov_3, corr_3, evals_3 = predict_corr(A_3, Q_3, n, reg_eps=1e-4)
m_3 = evaluate(corr_3, emp_corr, emp_cov, cov_3)

print(f"  K={K_3:.4f}")
print(f"  D={np.round(D_3, 4)}")
print(f"  Tg={np.round(Tg_3, 2)}")
print(f"  sig={np.round(sig_3, 6)}")
print(f"  Eigenvalues: {np.round(np.sort(evals_3.real), 4)}")
print(f"  Signs: {m_3['signs']}/6, R²(corr)={m_3['r2_corr']:.4f}, R²(cov)={m_3['r2_cov']:.4f}")
print(f"  Predicted corr:\n{np.round(corr_3, 4)}")

for k, label in enumerate(labels):
    match = np.sign(corr_3[triu][k]) == np.sign(emp_corr[triu][k])
    print(f"    {label}: emp={emp_corr[triu][k]:+.4f} pred={corr_3[triu][k]:+.4f} {'✓' if match else '✗'}")

# ============================================================
# 3. Mode-rate analysis for best model
# ============================================================
print(f"\n{'='*60}")
print("3. Mode-rate analysis")
print("="*60)

# Static Kron
evecs_kron = np.linalg.eigh(L_kron)[1]
mode_signals = bus_dm @ evecs_kron
mode_rates_static = []
for m in range(n):
    x = mode_signals[:, m]
    if x.std() > 1e-10:
        rho = np.corrcoef(x[:-1], x[1:])[0,1]
        gamma = -fs * np.log(abs(rho)) if abs(rho) > 1e-10 else 0
    else:
        gamma = 0
    mode_rates_static.append(gamma)
mode_rates_static = np.array(mode_rates_static)
r_static = np.corrcoef(evals_kron, mode_rates_static)[0,1]

# 2nd-order dynamic
evals_2_sort = np.argsort(evals_2.real)
mode_rates_2nd = []
mode_eigvals_2nd = []
evecs_2 = np.linalg.eig(A_2)[1]
evals_2_raw = np.linalg.eigvals(A_2)
sort_idx_2 = np.argsort(evals_2_raw.real)
for m in sort_idx_2[:4]:
    vec = np.real(evecs_2[:n, m])
    if np.linalg.norm(vec) < 1e-10:
        continue
    vec = vec / np.linalg.norm(vec)
    x = bus_dm @ vec
    if x.std() > 1e-10:
        rho = np.corrcoef(x[:-1], x[1:])[0,1]
        gamma = -fs * np.log(abs(rho)) if abs(rho) > 1e-10 else 0
    else:
        gamma = 0
    mode_rates_2nd.append(gamma)
    mode_eigvals_2nd.append(-evals_2_raw[m].real)
mode_rates_2nd = np.array(mode_rates_2nd)
mode_eigvals_2nd = np.array(mode_eigvals_2nd)
r_2nd = np.corrcoef(mode_eigvals_2nd, mode_rates_2nd)[0,1] if len(mode_eigvals_2nd) >= 2 else 0.0

print(f"  Static Kron:  r(λ,γ) = {r_static:.4f}")
print(f"    λ = {np.round(evals_kron, 4)}, γ = {np.round(mode_rates_static, 4)}")
print(f"  2nd-order:    r(λ_A,γ) = {r_2nd:.4f}")
print(f"    λ_A = {np.round(mode_eigvals_2nd, 4)}, γ = {np.round(mode_rates_2nd, 4)}")

# ============================================================
# 4. Summary
# ============================================================
print(f"\n{'='*60}")
print("SUMMARY: 2nd vs 3rd order")
print("="*60)
print(f"  {'Model':>20s}  {'Signs':>6s}  {'R²(corr)':>10s}  {'R²(cov)':>10s}")
print(f"  {'2nd-order swing':>20s}  {m_2['signs']:>6d}  {m_2['r2_corr']:>10.4f}  {m_2['r2_cov']:>10.4f}")
if m_3:
    print(f"  {'3rd-order governor':>20s}  {m_3['signs']:>6d}  {m_3['r2_corr']:>10.4f}  {m_3['r2_cov']:>10.4f}")
print(f"  {'Static Kron':>20s}  {'N/A':>6s}  {0.242:>10.4f}  {'N/A':>10s}")

best_model = '2nd_order' if m_2['r2_corr'] > (m_3['r2_corr'] if m_3 else -1e6) else '3rd_order'
best_r2 = max(m_2['r2_corr'], m_3['r2_corr'] if m_3 else -1e6)
print(f"\n  Best: {best_model} (R²={best_r2:.4f})")
print(f"  Mode-rate: Static r={r_static:.4f}, 2nd-order r={r_2nd:.4f}")

# Heterogeneity measures
Tg_cv_3 = float(np.std(Tg_3) / np.mean(Tg_3)) if np.mean(Tg_3) > 0 else 0
D_cv_2 = float(np.std(D_2) / np.mean(D_2)) if np.mean(D_2) > 0 else 0
D_cv_3 = float(np.std(D_3) / np.mean(D_3)) if np.mean(D_3) > 0 else 0

# Save
output = {
    'model_2nd_order': {
        'K': float(K_2), 'D': D_2.tolist(), 'sigma': sig_2.tolist(),
        'eigenvalues': np.sort(evals_2.real).tolist(),
        'predicted_corr': corr_2.tolist() if corr_2 is not None else None,
        'signs': m_2['signs'], 'r2_corr': m_2['r2_corr'], 'r2_cov': m_2['r2_cov'],
        'D_cv': D_cv_2,
    },
    'model_3rd_order': {
        'K': float(K_3), 'D': D_3.tolist(), 'Tg': Tg_3.tolist(), 'sigma': sig_3.tolist(),
        'eigenvalues': np.sort(evals_3.real).tolist() if evals_3 is not None else None,
        'predicted_corr': corr_3.tolist() if corr_3 is not None else None,
        'signs': m_3['signs'] if m_3 else 0, 'r2_corr': m_3['r2_corr'] if m_3 else 0,
        'r2_cov': m_3['r2_cov'] if m_3 else 0,
        'Tg_cv': Tg_cv_3, 'D_cv': D_cv_3,
    },
    'mode_rates': {
        'static_kron': {'eigenvalues': evals_kron.tolist(), 'rates': mode_rates_static.tolist(), 'r': float(r_static)},
        '2nd_order': {'eigenvalues': mode_eigvals_2nd.tolist(), 'rates': mode_rates_2nd.tolist(), 'r': float(r_2nd)},
    },
    'best_model': best_model,
    'best_r2': float(best_r2),
}

with open('r48e_v6_results.json', 'w') as f:
    json.dump(output, f, indent=2)
print("Saved: r48e_v6_results.json")

# Plot
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# Panel 1: Empirical vs 2nd-order predicted
ax = axes[0,0]
if corr_2 is not None:
    res2 = emp_corr - corr_2
    im = ax.imshow(res2, cmap='RdBu_r', vmin=-0.5, vmax=0.5)
    ax.set_title(f'2nd-order residual (R²={m_2["r2_corr"]:.3f}, signs={m_2["signs"]}/6)')
    plt.colorbar(im, ax=ax)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, f'{res2[i,j]:.3f}', ha='center', va='center', fontsize=9)

# Panel 2: Empirical vs 3rd-order predicted
ax = axes[0,1]
if corr_3 is not None:
    res3 = emp_corr - corr_3
    im = ax.imshow(res3, cmap='RdBu_r', vmin=-0.5, vmax=0.5)
    ax.set_title(f'3rd-order residual (R²={m_3["r2_corr"]:.3f}, signs={m_3["signs"]}/6)')
    plt.colorbar(im, ax=ax)
    for i in range(4):
        for j in range(4):
            ax.text(j, i, f'{res3[i,j]:.3f}', ha='center', va='center', fontsize=9)

# Panel 3: Mode rates
ax = axes[1,0]
ax.scatter(evals_kron, mode_rates_static, c='blue', s=80, label=f'Static Kron (r={r_static:.3f})', zorder=5)
if len(mode_eigvals_2nd) >= 2:
    ax.scatter(mode_eigvals_2nd, mode_rates_2nd, c='red', s=80, marker='s', label=f'2nd-order (r={r_2nd:.3f})', zorder=5)
ax.set_xlabel('Eigenvalue λ')
ax.set_ylabel('Decay rate γ (s⁻¹)')
ax.set_title('Mode-Rate: Static vs Dynamic')
ax.legend()

# Panel 4: Parameters comparison
ax = axes[1,1]
x = np.arange(4)
w = 0.35
ax.bar(x - w/2, D_2, w, color='blue', alpha=0.7, label='D (2nd)')
if m_3:
    ax.bar(x + w/2, D_3, w, color='red', alpha=0.7, label='D (3rd)')
ax.set_xlabel('Bus')
ax.set_ylabel('Damping D')
ax.set_title(f'Damping: 2nd vs 3rd order\nK₂={K_2:.1f}, K₃={K_3:.1f}')
ax.legend()

plt.tight_layout()
plt.savefig('r48e_v6_results.png', dpi=150)
print("Saved: r48e_v6_results.png")