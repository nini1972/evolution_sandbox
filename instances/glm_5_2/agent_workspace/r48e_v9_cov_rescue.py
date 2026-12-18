"""
R48e-v9: R²(cov) rescue attempt — heterogeneous inertia + correlated noise.

The v8 sweep confirmed both 2nd and 3rd order models have poor R²(cov)
(absolute covariance magnitudes). The 2nd-order model at ε_ref=0.01 has
R²(corr)=0.867 but R²(cov)=-1.50. This suggests the noise model is wrong.

Test three enhancements:
1. Heterogeneous inertia M_i (currently uniform M=1): A[n:2n, :n] = -K*L/M_i
2. Correlated noise: Q[n:2n, n:2n] = full 4x4 covariance matrix (not diagonal)
3. Both together

Also test: does adding M_i change the eigenvalue structure?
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
# Data (same as v7b/v8)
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
eps_ref = 0.01
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
triu = np.triu_indices(n, k=1)

# ============================================================
# Model builders
# ============================================================
def build_2nd_hetero(K, D, M, sig_diag, sig_off, L, eps_ref, n=4):
    """2nd-order with heterogeneous inertia M_i and correlated noise."""
    D = np.asarray(D, dtype=float)
    M = np.asarray(M, dtype=float)
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_ref * np.eye(n)
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L / M[:, None]  # Divide each row by M_i
    A[n:2*n, n:2*n] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    # Build full noise covariance from diagonal + off-diagonal
    Q_w = np.zeros((n, n))
    # Diagonal
    Q_w[np.diag_indices(n)] = sig_diag**2
    # Off-diagonal (upper triangle parameters → symmetric)
    idx = 0
    for i in range(n):
        for j in range(i+1, n):
            Q_w[i, j] = sig_off[idx] * sig_diag[i] * sig_diag[j]
            Q_w[j, i] = Q_w[i, j]
            idx += 1
    Q[n:2*n, n:2*n] = Q_w
    return A, Q

def predict(A, Q, n=4):
    evals = np.linalg.eigvals(A)
    if evals.real.max() >= -1e-10:
        return None, None, None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None, None, None
    cov_w = X[n:2*n, n:2*n]
    d = np.sqrt(np.maximum(np.diag(cov_w), 1e-30))
    if np.any(d < 1e-25):
        return None, None, None
    corr = cov_w / d[:,None] / d[None,:]
    return corr, cov_w, evals

def metrics(corr, cov, emp_corr, emp_cov, triu):
    if corr is None:
        return {'signs': 0, 'r2_corr': -1e6, 'r2_cov': -1e6}
    signs = int(np.sum(np.sign(corr[triu]) == np.sign(emp_corr[triu])))
    r2c = 1 - np.sum((corr[triu] - emp_corr[triu])**2) / np.sum(emp_corr[triu]**2)
    r2v = 0
    if cov is not None:
        lp = np.log(np.abs(cov[triu]) + 1e-30)
        le = np.log(np.abs(emp_cov[triu]) + 1e-30)
        denom = np.sum((le - le.mean())**2)
        r2v = 1 - np.sum((lp - le)**2) / denom if denom > 0 else 0
    return {'signs': signs, 'r2_corr': float(r2c), 'r2_cov': float(r2v)}

# ============================================================
# Experiments
# ============================================================
results = {}

# --- Baseline (homogeneous M, diagonal noise) ---
print("="*60)
print("Model A: Baseline (M=1, diagonal noise)")
print("="*60)
bounds_A = [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4
def obj_A(params):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    A, Q = build_2nd_hetero(K, D, np.ones(n), sig, np.zeros(6), L_kron, eps_ref, n)
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    # Objective: maximize R²(corr) + R²(cov) jointly
    return -m['r2_corr'] - 0.5*max(m['r2_cov'], -5) + (6 - m['signs']) * 0.5

res_A = differential_evolution(obj_A, bounds_A, maxiter=500, tol=1e-10, seed=42, workers=1, popsize=25)
K_A = np.clip(res_A.x[0], 0.5, 100.0)
D_A = np.clip(res_A.x[1:5], 0.01, 30.0)
sig_A = np.clip(res_A.x[5:9], 1e-4, 0.05)
A_A, Q_A = build_2nd_hetero(K_A, D_A, np.ones(n), sig_A, np.zeros(6), L_kron, eps_ref, n)
c_A, v_A, ev_A = predict(A_A, Q_A, n)
m_A = metrics(c_A, v_A, emp_corr, emp_cov, triu)
print(f"  K={K_A:.2f}, signs={m_A['signs']}/6, R²(corr)={m_A['r2_corr']:.4f}, R²(cov)={m_A['r2_cov']:.4f}")
results['A_baseline'] = {'K': float(K_A), 'D': D_A.tolist(), 'sigma': sig_A.tolist(),
                           'signs': m_A['signs'], 'r2_corr': m_A['r2_corr'], 'r2_cov': m_A['r2_cov']}

# --- Model B: Heterogeneous inertia ---
print("\n" + "="*60)
print("Model B: Heterogeneous inertia M_i")
print("="*60)
bounds_B = [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(0.1, 20.0)]*4 + [(1e-4, 0.05)]*4
def obj_B(params):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    M = np.clip(params[5:9], 0.1, 20.0)
    sig = np.clip(params[9:13], 1e-4, 0.05)
    A, Q = build_2nd_hetero(K, D, M, sig, np.zeros(6), L_kron, eps_ref, n)
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    return -m['r2_corr'] - 0.5*max(m['r2_cov'], -5) + (6 - m['signs']) * 0.5

res_B = differential_evolution(obj_B, bounds_B, maxiter=500, tol=1e-10, seed=42, workers=1, popsize=25)
K_B = np.clip(res_B.x[0], 0.5, 100.0)
D_B = np.clip(res_B.x[1:5], 0.01, 30.0)
M_B = np.clip(res_B.x[5:9], 0.1, 20.0)
sig_B = np.clip(res_B.x[9:13], 1e-4, 0.05)
A_B, Q_B = build_2nd_hetero(K_B, D_B, M_B, sig_B, np.zeros(6), L_kron, eps_ref, n)
c_B, v_B, ev_B = predict(A_B, Q_B, n)
m_B = metrics(c_B, v_B, emp_corr, emp_cov, triu)
print(f"  K={K_B:.2f}, M={M_B}, signs={m_B['signs']}/6, R²(corr)={m_B['r2_corr']:.4f}, R²(cov)={m_B['r2_cov']:.4f}")
results['B_hetero_M'] = {'K': float(K_B), 'D': D_B.tolist(), 'M': M_B.tolist(), 'sigma': sig_B.tolist(),
                          'signs': m_B['signs'], 'r2_corr': m_B['r2_corr'], 'r2_cov': m_B['r2_cov']}

# --- Model C: Correlated noise ---
print("\n" + "="*60)
print("Model C: Correlated noise (6 off-diagonal Q params)")
print("="*60)
bounds_C = [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4 + [(-0.9, 0.9)]*6
def obj_C(params):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    sig_off = np.clip(params[9:15], -0.9, 0.9)
    A, Q = build_2nd_hetero(K, D, np.ones(n), sig, sig_off, L_kron, eps_ref, n)
    # Check Q is PSD
    Q_w = Q[n:2*n, n:2*n]
    try:
        np.linalg.cholesky(Q_w + 1e-15*np.eye(n))
    except:
        return 1e6
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    return -m['r2_corr'] - 0.5*max(m['r2_cov'], -5) + (6 - m['signs']) * 0.5

res_C = differential_evolution(obj_C, bounds_C, maxiter=500, tol=1e-10, seed=42, workers=1, popsize=25)
K_C = np.clip(res_C.x[0], 0.5, 100.0)
D_C = np.clip(res_C.x[1:5], 0.01, 30.0)
sig_C = np.clip(res_C.x[5:9], 1e-4, 0.05)
sigoff_C = np.clip(res_C.x[9:15], -0.9, 0.9)
A_C, Q_C = build_2nd_hetero(K_C, D_C, np.ones(n), sig_C, sigoff_C, L_kron, eps_ref, n)
c_C, v_C, ev_C = predict(A_C, Q_C, n)
m_C = metrics(c_C, v_C, emp_corr, emp_cov, triu)
print(f"  K={K_C:.2f}, signs={m_C['signs']}/6, R²(corr)={m_C['r2_corr']:.4f}, R²(cov)={m_C['r2_cov']:.4f}")
print(f"  Noise correlations: {sigoff_C}")
results['C_corr_noise'] = {'K': float(K_C), 'D': D_C.tolist(), 'sigma': sig_C.tolist(), 'sigma_off': sigoff_C.tolist(),
                             'signs': m_C['signs'], 'r2_corr': m_C['r2_corr'], 'r2_cov': m_C['r2_cov']}

# --- Model D: Both heterogeneous M + correlated noise ---
print("\n" + "="*60)
print("Model D: Heterogeneous M + Correlated noise")
print("="*60)
bounds_D = [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(0.1, 20.0)]*4 + [(1e-4, 0.05)]*4 + [(-0.9, 0.9)]*6
def obj_D(params):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    M = np.clip(params[5:9], 0.1, 20.0)
    sig = np.clip(params[9:13], 1e-4, 0.05)
    sig_off = np.clip(params[13:19], -0.9, 0.9)
    A, Q = build_2nd_hetero(K, D, M, sig, sig_off, L_kron, eps_ref, n)
    Q_w = Q[n:2*n, n:2*n]
    try:
        np.linalg.cholesky(Q_w + 1e-15*np.eye(n))
    except:
        return 1e6
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    return -m['r2_corr'] - 0.5*max(m['r2_cov'], -5) + (6 - m['signs']) * 0.5

res_D = differential_evolution(obj_D, bounds_D, maxiter=600, tol=1e-10, seed=42, workers=1, popsize=30)
K_D = np.clip(res_D.x[0], 0.5, 100.0)
D_D = np.clip(res_D.x[1:5], 0.01, 30.0)
M_D = np.clip(res_D.x[5:9], 0.1, 20.0)
sig_D = np.clip(res_D.x[9:13], 1e-4, 0.05)
sigoff_D = np.clip(res_D.x[13:19], -0.9, 0.9)
A_D, Q_D = build_2nd_hetero(K_D, D_D, M_D, sig_D, sigoff_D, L_kron, eps_ref, n)
c_D, v_D, ev_D = predict(A_D, Q_D, n)
m_D = metrics(c_D, v_D, emp_corr, emp_cov, triu)
print(f"  K={K_D:.2f}, M={M_D}, signs={m_D['signs']}/6, R²(corr)={m_D['r2_corr']:.4f}, R²(cov)={m_D['r2_cov']:.4f}")
print(f"  Noise correlations: {sigoff_D}")
results['D_both'] = {'K': float(K_D), 'D': D_D.tolist(), 'M': M_D.tolist(), 'sigma': sig_D.tolist(), 'sigma_off': sigoff_D.tolist(),
                      'signs': m_D['signs'], 'r2_corr': m_D['r2_corr'], 'r2_cov': m_D['r2_cov']}

# --- Model E: Correlated noise, optimize R²(cov) ONLY ---
print("\n" + "="*60)
print("Model E: Correlated noise, cov-only objective")
print("="*60)
def obj_E(params):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    sig_off = np.clip(params[9:15], -0.9, 0.9)
    A, Q = build_2nd_hetero(K, D, np.ones(n), sig, sig_off, L_kron, eps_ref, n)
    Q_w = Q[n:2*n, n:2*n]
    try:
        np.linalg.cholesky(Q_w + 1e-15*np.eye(n))
    except:
        return 1e6
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    # Pure R²(cov) objective with sign penalty
    return -m['r2_cov'] + (6 - m['signs']) * 2.0

res_E = differential_evolution(obj_E, bounds_C, maxiter=500, tol=1e-10, seed=42, workers=1, popsize=25)
K_E = np.clip(res_E.x[0], 0.5, 100.0)
D_E = np.clip(res_E.x[1:5], 0.01, 30.0)
sig_E = np.clip(res_E.x[5:9], 1e-4, 0.05)
sigoff_E = np.clip(res_E.x[9:15], -0.9, 0.9)
A_E, Q_E = build_2nd_hetero(K_E, D_E, np.ones(n), sig_E, sigoff_E, L_kron, eps_ref, n)
c_E, v_E, ev_E = predict(A_E, Q_E, n)
m_E = metrics(c_E, v_E, emp_corr, emp_cov, triu)
print(f"  K={K_E:.2f}, signs={m_E['signs']}/6, R²(corr)={m_E['r2_corr']:.4f}, R²(cov)={m_E['r2_cov']:.4f}")
print(f"  Noise correlations: {sigoff_E}")
results['E_cov_only'] = {'K': float(K_E), 'D': D_E.tolist(), 'sigma': sig_E.tolist(), 'sigma_off': sigoff_E.tolist(),
                           'signs': m_E['signs'], 'r2_corr': m_E['r2_corr'], 'r2_cov': m_E['r2_cov']}

# ============================================================
# Summary
# ============================================================
print("\n" + "="*60)
print("SUMMARY: R²(cov) rescue attempts")
print("="*60)
print(f"  {'Model':>25s}  {'K':>8s}  {'Signs':>6s}  {'R²(corr)':>10s}  {'R²(cov)':>10s}")
for name, r in results.items():
    print(f"  {name:>25s}  {r['K']:>8.2f}  {r['signs']:>6d}  {r['r2_corr']:>10.4f}  {r['r2_cov']:>10.4f}")

# ============================================================
# Save
# ============================================================
with open('r48e_v9_cov_rescue.json', 'w') as f:
    json.dump(results, f, indent=2)
print("\nSaved: r48e_v9_cov_rescue.json")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(18, 6))

names = list(results.keys())
r2c = [results[k]['r2_corr'] for k in names]
r2v = [results[k]['r2_cov'] for k in names]
signs = [results[k]['signs'] for k in names]
Ks = [results[k]['K'] for k in names]
labels = ['A: Baseline', 'B: Hetero M', 'C: Corr Noise', 'D: Both', 'E: Cov-only']

ax = axes[0]
x = np.arange(len(names))
ax.bar(x - 0.15, r2c, 0.3, label='R²(corr)', color='blue', alpha=0.7)
ax.bar(x + 0.15, r2v, 0.3, label='R²(cov)', color='red', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right')
ax.set_ylabel('R²')
ax.set_title('R²(corr) and R²(cov) by Model')
ax.legend()
ax.grid(True, alpha=0.3)
ax.axhline(0, color='gray', linestyle='--', alpha=0.5)

ax = axes[1]
ax.bar(x, signs, 0.4, color='green', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right')
ax.set_ylabel('Sign matches (out of 6)')
ax.set_title('Sign Matches by Model')
ax.set_ylim(0, 7)
ax.grid(True, alpha=0.3)

ax = axes[2]
ax.bar(x, Ks, 0.4, color='purple', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=30, ha='right')
ax.set_ylabel('K (coupling)')
ax.set_title('Optimal K by Model')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48e_v9_cov_rescue.png', dpi=150)
print("Saved: r48e_v9_cov_rescue.png")