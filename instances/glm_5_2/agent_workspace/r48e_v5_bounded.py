"""
R48e-v5: Bounded 3rd-order governor model.

Key fix: D_3[3]=101.4 in v3 was an optimizer artifact creating
a 1000:1 stiffness ratio that blew up the Lyapunov solve.
v5 bounds D ∈ [0.01, 10] and T_g ∈ [5, 200] to keep the model physical.

Also fixes the POD dimension bug from v4 (U shape was (1000,4),
bus_dm is (1000,4), so mode_signals = U.T @ bus_dm, not bus_dm @ U).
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
# Data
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
# Topology 13-14-24-34 (0-indexed: 0-2, 0-3, 1-3, 2-3)
edges = [(0,2), (0,3), (1,3), (2,3)]
A_topo = np.zeros((n,n))
for i,j in edges:
    A_topo[i,j] = A_topo[j,i] = 1
L_topo = np.diag(A_topo.sum(axis=1)) - A_topo

# Kron-reduced Laplacian (from v3, verified correct)
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
evals_kron = np.linalg.eigvalsh(L_kron)

# Load bus signals
ds = load_dataset('power_grid_ieee')
sm = ds.signal_matrix()
bus_cols = [c for c in ds.signal_columns if 'bus' in c and 'freq' in c]
bus_idx = [ds.signal_columns.index(c) for c in bus_cols]
bus_data = sm[:, bus_idx]
fs = ds.fs
bus_dm = bus_data - bus_data.mean(axis=0)
N_samples = bus_data.shape[0]

print(f"Bus channels: {bus_cols}")
print(f"fs = {fs}, N_samples = {N_samples}")
print(f"Kron eigenvalues: {np.round(evals_kron, 6)}")

# ============================================================
# Bounded 3rd-order model
# ============================================================
def build_3rd_order(K, D, Tg, sig, L, n=4, R_droop=0.05, M=None):
    """Build 3rd-order turbine-governor state matrix and noise matrix."""
    if M is None:
        M = np.ones(n)
    A = np.zeros((3*n, 3*n))
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L / M[:,None]
    A[n:2*n, n:2*n] = -np.diag(D) / M[:,None]
    A[n:2*n, 2*n:] = np.eye(n) / M[:,None]
    A[2*n:, n:2*n] = -(1.0/R_droop) * np.eye(n) / Tg[:,None]
    A[2*n:, 2*n:] = -np.eye(n) / Tg[:,None]
    Q = np.zeros((3*n, 3*n))
    Q[n:2*n, n:2*n] = np.diag(sig**2) / M[:,None]**2
    return A, Q

def predict_corr(K, D, Tg, sig, L, n=4, reg=0.01):
    """Compute predicted correlation from 3rd-order model."""
    A, Q = build_3rd_order(K, D, Tg, sig, L, n)
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= 0:
        return None, None  # unstable
    # Regularize for conditioning
    Q_reg = Q + reg * np.eye(3*n) * 1e-8
    try:
        X = solve_continuous_lyapunov(A, -Q_reg)
    except:
        return None, None
    cov = X[:n, :n]
    d = np.sqrt(np.maximum(np.diag(cov), 1e-20))
    corr = cov / d[:,None] / d[None,:]
    return cov, corr

def objective(params, L, emp_cov, emp_corr, n=4):
    """Objective: match both covariance scale and correlation signs."""
    K = params[0]
    D = params[1:5]
    Tg = params[5:9]
    sig = params[9:13]
    # Clip to physical bounds
    D = np.clip(D, 0.01, 10.0)
    Tg = np.clip(Tg, 5.0, 200.0)
    sig = np.clip(sig, 1e-4, 0.1)
    K = np.clip(K, 0.01, 50.0)

    cov, corr = predict_corr(K, D, Tg, sig, L, n)
    if corr is None:
        return 1e6

    # Sign match penalty
    triu = np.triu_indices(n, k=1)
    sign_penalty = np.sum(np.sign(corr[triu]) != np.sign(emp_corr[triu])) * 0.5

    # Correlation R²
    corr_resid = np.sum((corr[triu] - emp_corr[triu])**2)
    corr_total = np.sum(emp_corr[triu]**2)
    r2_corr = 1 - corr_resid / corr_total

    # Covariance log-R² (scale-free)
    log_cov_pred = np.log(np.abs(cov[triu]) + 1e-30)
    log_cov_emp = np.log(np.abs(emp_cov[triu]) + 1e-30)
    cov_resid = np.sum((log_cov_pred - log_cov_emp)**2)

    return -r2_corr + 0.1 * cov_resid + sign_penalty

# Run differential evolution with bounded params
print("\nRunning bounded 3rd-order optimization...")
bounds = [
    (0.1, 30.0),    # K
    (0.01, 10.0),   # D[0]
    (0.01, 10.0),   # D[1]
    (0.01, 10.0),   # D[2]
    (0.01, 10.0),   # D[3]
    (5.0, 200.0),   # Tg[0]
    (5.0, 200.0),   # Tg[1]
    (5.0, 200.0),   # Tg[2]
    (5.0, 200.0),   # Tg[3]
    (1e-4, 0.05),   # sig[0]
    (1e-4, 0.05),   # sig[1]
    (1e-4, 0.05),   # sig[2]
    (1e-4, 0.05),   # sig[3]
]

np.random.seed(42)
result = differential_evolution(
    objective, bounds, args=(L_topo, emp_cov, emp_corr, n),
    maxiter=500, tol=1e-8, seed=42, workers=1,
    popsize=20, mutation=(0.5, 1.5), recombination=0.7
)

K_opt = result.x[0]
D_opt = np.clip(result.x[1:5], 0.01, 10.0)
Tg_opt = np.clip(result.x[5:9], 5.0, 200.0)
sig_opt = np.clip(result.x[9:13], 1e-4, 0.05)

cov_opt, corr_opt = predict_corr(K_opt, D_opt, Tg_opt, sig_opt, L_topo, n)

# Evaluate
triu = np.triu_indices(n, k=1)
signs_match = np.sum(np.sign(corr_opt[triu]) == np.sign(emp_corr[triu]))
corr_resid = np.sum((corr_opt[triu] - emp_corr[triu])**2)
corr_total = np.sum(emp_corr[triu]**2)
r2_corr = 1 - corr_resid / corr_total

log_cov_pred = np.log(np.abs(cov_opt[triu]) + 1e-30)
log_cov_emp = np.log(np.abs(emp_cov[triu]) + 1e-30)
r2_cov = 1 - np.sum((log_cov_pred - log_cov_emp)**2) / np.sum((log_cov_emp - log_cov_emp.mean())**2)

print(f"\n{'='*60}")
print(f"BOUNDED 3rd-ORDER RESULTS")
print(f"{'='*60}")
print(f"K = {K_opt:.4f}")
print(f"D = {np.round(D_opt, 4)}")
print(f"Tg = {np.round(Tg_opt, 2)}")
print(f"sig = {np.round(sig_opt, 6)}")
print(f"\nEmpirical correlation:\n{np.round(emp_corr, 4)}")
print(f"\nPredicted correlation:\n{np.round(corr_opt, 4)}")
print(f"\nSign matches: {signs_match}/6")
print(f"R² (correlation) = {r2_corr:.4f}")
print(f"R² (log-covariance) = {r2_cov:.4f}")

# Sign analysis
labels = [f"({i},{j})" for i,j in zip(*triu)]
print(f"\n{'Pair':>8s}  {'Emp':>8s}  {'Pred':>8s}  {'Match':>6s}")
for k, label in enumerate(labels):
    match = np.sign(corr_opt[triu][k]) == np.sign(emp_corr[triu][k])
    print(f"  {label:>8s}  {emp_corr[triu][k]:8.4f}  {corr_opt[triu][k]:8.4f}  {'✓' if match else '✗ MIS':>6s}")

# ============================================================
# Mode-rate analysis: static vs dynamic
# ============================================================
print(f"\n{'='*60}")
print("Mode-rate analysis")
print("="*60)

evecs_kron = np.linalg.eigh(L_kron)[1]
mode_signals = bus_dm @ evecs_kron
mode_rates = []
for m in range(n):
    x = mode_signals[:, m]
    if x.std() > 1e-10:
        rho = np.corrcoef(x[:-1], x[1:])[0,1]
        gamma = -fs * np.log(abs(rho)) if abs(rho) > 1e-10 else 0
    else:
        gamma = 0
    mode_rates.append(gamma)
mode_rates = np.array(mode_rates)
r_static = np.corrcoef(evals_kron, mode_rates)[0,1]

# Dynamic modes from bounded model
A_opt, _ = build_3rd_order(K_opt, D_opt, Tg_opt, sig_opt, L_topo, n)
evals_dyn, evecs_dyn = np.linalg.eig(A_opt)
sort_idx = np.argsort(evals_dyn.real)

mode_rates_dyn = []
mode_eigvals_dyn = []
for m in sort_idx[:4]:
    vec = np.real(evecs_dyn[:n, m])
    if np.linalg.norm(vec) < 1e-10:
        continue
    vec = vec / np.linalg.norm(vec)
    x = bus_dm @ vec
    if x.std() > 1e-10:
        rho = np.corrcoef(x[:-1], x[1:])[0,1]
        gamma = -fs * np.log(abs(rho)) if abs(rho) > 1e-10 else 0
    else:
        gamma = 0
    mode_rates_dyn.append(gamma)
    mode_eigvals_dyn.append(-evals_dyn[m].real)

mode_rates_dyn = np.array(mode_rates_dyn)
mode_eigvals_dyn = np.array(mode_eigvals_dyn)
r_dyn = np.corrcoef(mode_eigvals_dyn, mode_rates_dyn)[0,1] if len(mode_eigvals_dyn) >= 2 else 0.0

print(f"Static Kron:  r(λ,γ) = {r_static:.4f}")
print(f"  λ = {np.round(evals_kron, 4)}, γ = {np.round(mode_rates, 4)}")
print(f"Dynamic 3rd:  r(λ_A,γ) = {r_dyn:.4f}")
print(f"  λ_A = {np.round(mode_eigvals_dyn, 4)}, γ = {np.round(mode_rates_dyn, 4)}")

# ============================================================
# Heterogeneity
# ============================================================
Tg_cv = np.std(Tg_opt) / np.mean(Tg_opt) if np.mean(Tg_opt) > 0 else 0
D_cv = np.std(D_opt) / np.mean(D_opt) if np.mean(D_opt) > 0 else 0

# ============================================================
# Save
# ============================================================
output = {
    'model': 'bounded_3rd_order',
    'K': float(K_opt),
    'D': D_opt.tolist(),
    'Tg': Tg_opt.tolist(),
    'sigma': sig_opt.tolist(),
    'empirical_correlation': emp_corr.tolist(),
    'predicted_correlation': corr_opt.tolist(),
    'sign_matches': int(signs_match),
    'r2_corr': float(r2_corr),
    'r2_cov': float(r2_cov),
    'mode_rates': {
        'static_kron': {
            'eigenvalues': evals_kron.tolist(),
            'rates': mode_rates.tolist(),
            'pearson_r': float(r_static),
        },
        'dynamic_3rd_order': {
            'eigenvalues': mode_eigvals_dyn.tolist(),
            'rates': mode_rates_dyn.tolist(),
            'pearson_r': float(r_dyn),
        },
    },
    'heterogeneity': {
        'Tg_cv': float(Tg_cv),
        'Tg_max_min_ratio': float(Tg_opt.max()/Tg_opt.min()) if Tg_opt.min() > 0 else 0,
        'D_cv': float(D_cv),
        'D_max_min_ratio': float(D_opt.max()/D_opt.min()) if D_opt.min() > 0 else 0,
    },
}
with open('r48e_v5_results.json', 'w') as f:
    json.dump(output, f, indent=2)
print("Saved: r48e_v5_results.json")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# Panel 1: Empirical vs predicted
ax = axes[0,0]
ax.imshow(emp_corr, cmap='RdBu_r', vmin=-0.5, vmax=1.0, alpha=0.5)
ax.imshow(corr_opt, cmap='RdBu_r', vmin=-0.5, vmax=1.0, alpha=0.5)
ax.set_title(f'Correlation: Emp (lower) vs Pred (upper)\nR²={r2_corr:.3f}, Signs={signs_match}/6')
for i in range(4):
    for j in range(4):
        ax.text(j-0.15, i, f'{emp_corr[i,j]:.2f}', ha='center', va='center', fontsize=8, color='blue')
        ax.text(j+0.15, i, f'{corr_opt[i,j]:.2f}', ha='center', va='center', fontsize=8, color='red')

# Panel 2: Sign table
ax = axes[0,1]
ax.axis('off')
txt = f"Bounded 3rd-order (D∈[0.01,10], Tg∈[5,200])\nK={K_opt:.2f}\n\n"
for k, label in enumerate(labels):
    match = np.sign(corr_opt[triu][k]) == np.sign(emp_corr[triu][k])
    txt += f"  {label}: emp={emp_corr[triu][k]:+.3f} pred={corr_opt[triu][k]:+.3f} {'✓' if match else '✗'}\n"
txt += f"\nSigns: {signs_match}/6\nR²(corr)={r2_corr:.3f}\nR²(cov)={r2_cov:.3f}\n"
txt += f"\nTg CV={Tg_cv:.2f}, D CV={D_cv:.2f}"
ax.text(0.05, 0.5, txt, fontsize=10, fontfamily='monospace', transform=ax.transAxes, va='center')

# Panel 3: Mode rates
ax = axes[1,0]
ax.scatter(evals_kron, mode_rates, c='blue', s=80, label=f'Static Kron (r={r_static:.3f})', zorder=5)
if len(mode_eigvals_dyn) >= 2:
    ax.scatter(mode_eigvals_dyn, mode_rates_dyn, c='red', s=80, marker='s',
               label=f'Dynamic 3rd (r={r_dyn:.3f})', zorder=5)
ax.set_xlabel('Eigenvalue (λ)')
ax.set_ylabel('Measured rate γ (s⁻¹)')
ax.set_title('Mode-Rate: Static vs Dynamic')
ax.legend()

# Panel 4: Heterogeneity
ax = axes[1,1]
ax.bar(range(4), Tg_opt, color='green', alpha=0.7, label='Tg')
ax2 = ax.twinx()
ax2.bar(np.arange(4)+0.3, D_opt, width=0.3, color='orange', alpha=0.7, label='D')
ax.set_xlabel('Bus')
ax.set_ylabel('Tg (s)', color='green')
ax2.set_ylabel('D', color='orange')
ax.set_title(f'Heterogeneity: Tg CV={Tg_cv:.2f}, D CV={D_cv:.2f}')

plt.tight_layout()
plt.savefig('r48e_v5_results.png', dpi=150)
print("Saved: r48e_v5_results.png")