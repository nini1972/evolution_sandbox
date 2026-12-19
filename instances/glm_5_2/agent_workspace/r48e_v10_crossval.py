"""
R48e-v10: Cross-validation of v9 models.

v9 found that correlated noise (Model C) gives R²=1.000 and heterogeneous 
inertia (Model B) gives R²≈0.95. But Model C has 15 parameters for 12 data 
points — only 3 DOF. This is likely overfitting.

Cross-validation protocol:
1. Leave-one-out CV (LOOCV): fit on 11 of 12 upper-triangular elements 
   (6 corr + 6 cov), predict the held-out one. Repeat 12 times.
2. Report mean prediction error for each model.
3. Compare Model B (hetero M, 9 params) vs Model C (corr noise, 15 params).

Also: check physical reasonableness of M_i values.
IEEE-14 generator inertia constants (from literature):
  Bus 1 (slack): H ≈ 5.15s on 100MVA base → M = 2H/ω₀ ≈ 10.3/377 ≈ ...
  Actually, M = 2H (in per-unit with ω₀=1). Typical H values:
  - Large steam (bus 1): H ≈ 5.0 → M ≈ 10
  - Medium (bus 2): H ≈ 4.0 → M ≈ 8  
  - Small gas (bus 3): H ≈ 3.0 → M ≈ 6
  - Hydro (bus 8): H ≈ 3.5 → M ≈ 7

Our optimal M = [17.2, 3.3, 7.0, 12.3] — ratio ~5:1. IEEE-14 ratios are
typically ~2:1. So M is somewhat outside the physical range, but not 
wildly. The ranking (bus 1 largest, bus 2 smallest) is plausible.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov
from scipy.optimize import differential_evolution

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
eps_ref = 0.01
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])
triu = np.triu_indices(n, k=1)
n_data = len(triu[0])  # 6 correlations + 6 covariances = 12

# Flatten data into 12-element vectors for CV
# First 6: correlations, next 6: log|covariances|
emp_corr_flat = emp_corr[triu]
emp_cov_flat = emp_cov[triu]
emp_logcov_flat = np.log(np.abs(emp_cov_flat) + 1e-30)

# ============================================================
# Model builders (same as v9)
# ============================================================
def build_model(K, D, M, sig_diag, sig_off, L, eps_ref, n=4):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_ref * np.eye(n)
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L / M[:, None]
    A[n:2*n, n:2*n] = -np.diag(D / M)
    Q = np.zeros((2*n, 2*n))
    Q_w = np.zeros((n, n))
    Q_w[np.diag_indices(n)] = sig_diag**2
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
        return None, None
    try:
        X = solve_continuous_lyapunov(A, -Q)
    except:
        return None, None
    cov_w = X[n:2*n, n:2*n]
    d = np.sqrt(np.maximum(np.diag(cov_w), 1e-30))
    if np.any(d < 1e-25):
        return None, None
    corr = cov_w / d[:,None] / d[None,:]
    return corr, cov_w

def get_predictions(K, D, M, sig_diag, sig_off, L, eps_ref, n=4):
    A, Q = build_model(K, D, M, sig_diag, sig_off, L, eps_ref, n)
    corr, cov = predict(A, Q, n)
    if corr is None:
        return None, None
    return corr[triu], np.log(np.abs(cov[triu]) + 1e-30)

# ============================================================
# Full-fit objective for each model
# ============================================================
def obj_model_A(params, mask_corr=None, mask_cov=None):
    """Baseline: M=1, diagonal noise. 8 params."""
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    A, Q = build_model(K, D, np.ones(n), sig, np.zeros(6), L_kron, eps_ref, n)
    corr, cov = predict(A, Q, n)
    if corr is None:
        return 1e6
    pred_c = corr[triu]
    pred_v = np.log(np.abs(cov[triu]) + 1e-30)
    loss = 0.0
    mc = mask_corr if mask_corr is not None else np.ones(6, dtype=bool)
    mv = mask_cov if mask_cov is not None else np.ones(6, dtype=bool)
    loss += np.sum((pred_c[mc] - emp_corr_flat[mc])**2)
    loss += 0.5 * np.sum((pred_v[mv] - emp_logcov_flat[mv])**2)
    return loss

def obj_model_B(params, mask_corr=None, mask_cov=None):
    """Heterogeneous M. 12 params."""
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    M = np.clip(params[5:9], 0.1, 20.0)
    sig = np.clip(params[9:13], 1e-4, 0.05)
    A, Q = build_model(K, D, M, sig, np.zeros(6), L_kron, eps_ref, n)
    corr, cov = predict(A, Q, n)
    if corr is None:
        return 1e6
    pred_c = corr[triu]
    pred_v = np.log(np.abs(cov[triu]) + 1e-30)
    loss = 0.0
    mc = mask_corr if mask_corr is not None else np.ones(6, dtype=bool)
    mv = mask_cov if mask_cov is not None else np.ones(6, dtype=bool)
    loss += np.sum((pred_c[mc] - emp_corr_flat[mc])**2)
    loss += 0.5 * np.sum((pred_v[mv] - emp_logcov_flat[mv])**2)
    return loss

def obj_model_C(params, mask_corr=None, mask_cov=None):
    """Correlated noise. 15 params."""
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    sig_off = np.clip(params[9:15], -0.9, 0.9)
    # Check PSD
    Q_w = np.zeros((n, n))
    Q_w[np.diag_indices(n)] = sig**2
    idx = 0
    for i in range(n):
        for j in range(i+1, n):
            Q_w[i, j] = sig_off[idx] * sig[i] * sig[j]
            Q_w[j, i] = Q_w[i, j]
            idx += 1
    try:
        np.linalg.cholesky(Q_w + 1e-15*np.eye(n))
    except:
        return 1e6
    A, Q = build_model(K, D, np.ones(n), sig, sig_off, L_kron, eps_ref, n)
    corr, cov = predict(A, Q, n)
    if corr is None:
        return 1e6
    pred_c = corr[triu]
    pred_v = np.log(np.abs(cov[triu]) + 1e-30)
    loss = 0.0
    mc = mask_corr if mask_corr is not None else np.ones(6, dtype=bool)
    mv = mask_cov if mask_cov is not None else np.ones(6, dtype=bool)
    loss += np.sum((pred_c[mc] - emp_corr_flat[mc])**2)
    loss += 0.5 * np.sum((pred_v[mv] - emp_logcov_flat[mv])**2)
    return loss

# ============================================================
# Leave-one-out cross-validation
# ============================================================
models = {
    'A_baseline': (obj_model_A, [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4, 8),
    'B_hetero_M': (obj_model_B, [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(0.1, 20.0)]*4 + [(1e-4, 0.05)]*4, 12),
    'C_corr_noise': (obj_model_C, [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4 + [(-0.9, 0.9)]*6, 15),
}

results_cv = {}

for model_name, (obj_fn, bounds, n_params) in models.items():
    print(f"\n{'='*60}")
    print(f"Cross-validation: {model_name} ({n_params} params, {n_data*2} data points)")
    print(f"{'='*60}")
    
    # Full fit
    res_full = differential_evolution(obj_fn, bounds, maxiter=500, tol=1e-10, seed=42, workers=1, popsize=25)
    pred_c_full, pred_v_full = get_predictions(
        np.clip(res_full.x[0], 0.5, 100.0),
        np.clip(res_full.x[1:5], 0.01, 30.0) if model_name == 'A_baseline' else np.clip(res_full.x[1:5], 0.01, 30.0),
        np.ones(n) if model_name == 'A_baseline' else (np.clip(res_full.x[5:9], 0.1, 20.0) if model_name == 'B_hetero_M' else np.ones(n)),
        np.clip(res_full.x[5:9], 1e-4, 0.05) if model_name == 'A_baseline' else (np.clip(res_full.x[9:13], 1e-4, 0.05) if model_name == 'B_hetero_M' else np.clip(res_full.x[5:9], 1e-4, 0.05)),
        np.zeros(6) if model_name == 'A_baseline' else (np.zeros(6) if model_name == 'B_hetero_M' else np.clip(res_full.x[9:15], -0.9, 0.9)),
        L_kron, eps_ref, n
    )
    if pred_c_full is not None:
        r2c_full = 1 - np.sum((pred_c_full - emp_corr_flat)**2) / np.sum(emp_corr_flat**2)
        r2v_full = 1 - np.sum((pred_v_full - emp_logcov_flat)**2) / np.sum((emp_logcov_flat - emp_logcov_flat.mean())**2)
    else:
        r2c_full = r2v_full = -1e6
    print(f"  Full fit: R²(corr)={r2c_full:.4f}, R²(cov)={r2v_full:.4f}")
    
    # LOOCV: hold out one of 12 data points at a time
    n_total = 12  # 6 corr + 6 cov
    cv_errors = []
    
    for hold_idx in range(n_total):
        mask_corr = np.ones(6, dtype=bool)
        mask_cov = np.ones(6, dtype=bool)
        
        if hold_idx < 6:
            mask_corr[hold_idx] = False
        else:
            mask_cov[hold_idx - 6] = False
        
        # Refit with this mask
        res_cv = differential_evolution(lambda p: obj_fn(p, mask_corr, mask_cov), bounds, 
                                        maxiter=300, tol=1e-8, seed=42+hold_idx, workers=1, popsize=20)
        
        # Predict held-out point
        if model_name == 'A_baseline':
            K = np.clip(res_cv.x[0], 0.5, 100.0)
            D = np.clip(res_cv.x[1:5], 0.01, 30.0)
            M = np.ones(n)
            sig = np.clip(res_cv.x[5:9], 1e-4, 0.05)
            sig_off = np.zeros(6)
        elif model_name == 'B_hetero_M':
            K = np.clip(res_cv.x[0], 0.5, 100.0)
            D = np.clip(res_cv.x[1:5], 0.01, 30.0)
            M = np.clip(res_cv.x[5:9], 0.1, 20.0)
            sig = np.clip(res_cv.x[9:13], 1e-4, 0.05)
            sig_off = np.zeros(6)
        else:  # C
            K = np.clip(res_cv.x[0], 0.5, 100.0)
            D = np.clip(res_cv.x[1:5], 0.01, 30.0)
            M = np.ones(n)
            sig = np.clip(res_cv.x[5:9], 1e-4, 0.05)
            sig_off = np.clip(res_cv.x[9:15], -0.9, 0.9)
        
        pred_c, pred_v = get_predictions(K, D, M, sig, sig_off, L_kron, eps_ref, n)
        if pred_c is None:
            cv_errors.append(1e6)
            continue
        
        if hold_idx < 6:
            # Held out a correlation
            err = (pred_c[hold_idx] - emp_corr_flat[hold_idx])**2
        else:
            # Held out a covariance
            cov_idx = hold_idx - 6
            err = (pred_v[cov_idx] - emp_logcov_flat[cov_idx])**2
        cv_errors.append(err)
    
    cv_errors = np.array(cv_errors)
    cv_rmse = np.sqrt(np.mean(cv_errors))
    cv_rmse_corr = np.sqrt(np.mean(cv_errors[:6]))
    cv_rmse_cov = np.sqrt(np.mean(cv_errors[6:]))
    
    print(f"  LOOCV RMSE (all): {cv_rmse:.6f}")
    print(f"  LOOCV RMSE (corr): {cv_rmse_corr:.6f}")
    print(f"  LOOCV RMSE (cov): {cv_rmse_cov:.6f}")
    
    # Q² (leave-one-out prediction R²)
    ss_tot_corr = np.sum((emp_corr_flat - emp_corr_flat.mean())**2)
    ss_tot_cov = np.sum((emp_logcov_flat - emp_logcov_flat.mean())**2)
    q2_corr = 1 - np.sum(cv_errors[:6]) / ss_tot_corr
    q2_cov = 1 - np.sum(cv_errors[6:]) / ss_tot_cov
    q2_total = 1 - np.sum(cv_errors) / (ss_tot_corr + ss_tot_cov)
    
    print(f"  Q²(corr): {q2_corr:.4f}")
    print(f"  Q²(cov): {q2_cov:.4f}")
    print(f"  Q²(total): {q2_total:.4f}")
    
    results_cv[model_name] = {
        'n_params': n_params,
        'r2_corr_full': float(r2c_full),
        'r2_cov_full': float(r2v_full),
        'q2_corr': float(q2_corr),
        'q2_cov': float(q2_cov),
        'q2_total': float(q2_total),
        'cv_rmse_corr': float(cv_rmse_corr),
        'cv_rmse_cov': float(cv_rmse_cov),
        'cv_errors': cv_errors.tolist(),
    }

# ============================================================
# Summary
# ============================================================
print(f"\n{'='*60}")
print("SUMMARY: Cross-validation comparison")
print(f"{'='*60}")
print(f"  {'Model':>15s}  {'Params':>7s}  {'R²(corr)':>10s}  {'R²(cov)':>10s}  {'Q²(corr)':>10s}  {'Q²(cov)':>10s}  {'Q²(tot)':>10s}")
for name, r in results_cv.items():
    print(f"  {name:>15s}  {r['n_params']:>7d}  {r['r2_corr_full']:>10.4f}  {r['r2_cov_full']:>10.4f}  {r['q2_corr']:>10.4f}  {r['q2_cov']:>10.4f}  {r['q2_total']:>10.4f}")

# ============================================================
# Save
# ============================================================
with open('r48e_v10_crossval.json', 'w') as f:
    json.dump(results_cv, f, indent=2)
print("\nSaved: r48e_v10_crossval.json")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

names = list(results_cv.keys())
labels = ['A: Baseline', 'B: Hetero M', 'C: Corr Noise']
x = np.arange(len(names))

# R² vs Q² comparison
ax = axes[0]
width = 0.35
r2c = [results_cv[k]['r2_corr_full'] for k in names]
r2v = [results_cv[k]['r2_cov_full'] for k in names]
q2c = [results_cv[k]['q2_corr'] for k in names]
q2v = [results_cv[k]['q2_cov'] for k in names]
ax.bar(x - width*1.5, r2c, width, label='R²(corr)', color='blue', alpha=0.7)
ax.bar(x - width*0.5, q2c, width, label='Q²(corr)', color='lightblue', alpha=0.7)
ax.bar(x + width*0.5, r2v, width, label='R²(cov)', color='red', alpha=0.7)
ax.bar(x + width*1.5, q2v, width, label='Q²(cov)', color='lightsalmon', alpha=0.7)
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=15)
ax.set_ylabel('Score')
ax.set_title('R² (full fit) vs Q² (leave-one-out CV)')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)
ax.axhline(0, color='gray', linestyle='--', alpha=0.5)

# CV errors by data point
ax = axes[1]
for i, (name, r) in enumerate(results_cv.items()):
    errors = r['cv_errors']
    ax.plot(range(1, 13), errors, 'o-', label=labels[i], alpha=0.8)
ax.set_xlabel('Held-out data point (1-6: correlations, 7-12: log|covariances|)')
ax.set_ylabel('Squared prediction error')
ax.set_title('Leave-One-Out CV Errors by Data Point')
ax.legend()
ax.grid(True, alpha=0.3)
ax.set_yscale('log')

plt.tight_layout()
plt.savefig('r48e_v10_crossval.png', dpi=150)
print("Saved: r48e_v10_crossval.png")