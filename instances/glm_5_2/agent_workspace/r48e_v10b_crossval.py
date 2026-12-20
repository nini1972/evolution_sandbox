"""
R48e-v10b: Efficient cross-validation using R²-based objective and warm starts.

Key fixes from v10:
1. Use the SAME R²-based objective as v9 (normalized residuals)
2. Use v9 optimal parameters as warm starts for LOOCV (Nelder-Mead local opt)
3. Only test Models A and B (the two scientifically relevant ones)
4. Report both R² (full fit) and Q² (LOOCV prediction R²)
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_continuous_lyapunov
from scipy.optimize import differential_evolution, minimize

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
emp_c = emp_corr[triu]       # 6 correlations
emp_v = np.log(np.abs(emp_cov[triu]) + 1e-30)  # 6 log|cov|

# Normalization constants for R²
ss_corr = np.sum(emp_c**2)  # sum of squares (no mean subtraction for corr — centered at 0)
ss_cov = np.sum((emp_v - emp_v.mean())**2)

# ============================================================
# Model
# ============================================================
def build_and_predict(K, D, M, sig_diag, sig_off):
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_ref * np.eye(n)
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L_kron / M[:, None]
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
    return corr[triu], np.log(np.abs(cov[triu]) + 1e-30) if False else None

def predict_all(K, D, M, sig_diag, sig_off):
    """Returns (pred_c, pred_v) — 6-element arrays."""
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_ref * np.eye(n)
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L_kron / M[:, None]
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
    return corr[triu], np.log(np.abs(cov_w[triu]) + 1e-30)

# ============================================================
# R²-based objective (same as v9)
# ============================================================
def r2_objective(params, model_type, mask_c=None, mask_v=None):
    if model_type == 'A':
        K, D, sig = params[0], params[1:5], params[5:9]
        M = np.ones(n)
        sig_off = np.zeros(6)
    elif model_type == 'B':
        K, D, M, sig = params[0], params[1:5], params[5:9], params[9:13]
        sig_off = np.zeros(6)
    elif model_type == 'C':
        K, D, sig, sig_off = params[0], params[1:5], params[5:9], params[9:15]
        M = np.ones(n)
    else:
        raise ValueError
    
    K = np.clip(K, 0.5, 100.0)
    D = np.clip(D, 0.01, 30.0)
    sig = np.clip(sig, 1e-4, 0.05)
    if model_type == 'B':
        M = np.clip(M, 0.1, 20.0)
    if model_type == 'C':
        sig_off = np.clip(sig_off, -0.9, 0.9)
    
    pred_c, pred_v = predict_all(K, D, M, sig, sig_off)
    if pred_c is None:
        return 1e6
    
    mc = mask_c if mask_c is not None else np.ones(6, dtype=bool)
    mv = mask_v if mask_v is not None else np.ones(6, dtype=bool)
    
    # R²-based loss (same as v9): 1 - R²
    corr_resid = np.sum((pred_c[mc] - emp_c[mc])**2)
    cov_resid = np.sum((pred_v[mv] - emp_v[mv])**2)
    corr_ss = np.sum(emp_c[mc]**2)  # R² with no mean subtraction (correlations centered at 0)
    cov_ss = np.sum((emp_v[mv] - emp_v[mv].mean())**2) if np.sum(mv) > 1 else 1.0
    
    loss = corr_resid / max(corr_ss, 1e-10) + cov_resid / max(cov_ss, 1e-10)
    return loss

def compute_r2(pred_c, pred_v):
    r2_c = 1 - np.sum((pred_c - emp_c)**2) / ss_corr
    r2_v = 1 - np.sum((pred_v - emp_v)**2) / ss_cov
    return r2_c, r2_v

# ============================================================
# v9 optimal parameters (warm starts)
# ============================================================
# From v9 JSON results
v9_params = {
    'A': np.array([3.088474899380112, 0.01, 0.01, 1.5248599862483163, 8.601823814025176,
                    0.007995164059313843, 0.00894673135737805, 0.00010000470074593982, 0.04999999991749657]),
    'B': np.array([77.56371893248722, 28.67699934930301, 0.01, 26.27280478311218, 13.736800434968444,
                    17.247408360839742, 3.2874129250087663, 7.042170084522044, 12.331330529128488,
                    0.0001, 0.011686318906832853, 0.0001, 0.02647440287139271]),
    'C': np.array([60.26213648004213, 18.136729215050085, 3.7130103384832776, 9.414481639600194, 29.332432797252885,
                    0.041574448466714514, 0.04235832736922103, 0.046906452095608016, 0.03506232377097057,
                    -0.13519579312635888, 0.5085011514056338, -0.5441760490562473, -0.13084636192438115,
                    -0.2445680948114454, 0.014917912118387862]),
}

# Bounds for each model
bounds = {
    'A': [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4,
    'B': [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(0.1, 20.0)]*4 + [(1e-4, 0.05)]*4,
    'C': [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4 + [(-0.9, 0.9)]*6,
}

n_params = {'A': 9, 'B': 13, 'C': 15}
labels = {'A': 'A: Baseline', 'B': 'B: Hetero M', 'C': 'C: Corr Noise'}

# ============================================================
# Step 1: Verify v9 full-fit R² values
# ============================================================
print("="*70)
print("Step 1: Verify v9 full-fit R² values")
print("="*70)
for model in ['A', 'B', 'C']:
    p = v9_params[model]
    if model == 'A':
        pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.ones(n), np.clip(p[5:9],1e-4,0.05), np.zeros(6))
    elif model == 'B':
        pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.clip(p[5:9],0.1,20), np.clip(p[9:13],1e-4,0.05), np.zeros(6))
    else:
        pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.ones(n), np.clip(p[5:9],1e-4,0.05), np.clip(p[9:15],-0.9,0.9))
    if pred_c is not None:
        r2c, r2v = compute_r2(pred_c, pred_v)
        print(f"  {labels[model]}: R²(corr)={r2c:.4f}, R²(cov)={r2v:.4f}")
    else:
        print(f"  {labels[model]}: Lyapunov solve failed")

# ============================================================
# Step 2: Leave-one-out cross-validation with warm starts
# ============================================================
print(f"\n{'='*70}")
print("Step 2: Leave-one-out cross-validation (warm-started Nelder-Mead)")
print("="*70)

results_cv = {}
n_data = 12  # 6 corr + 6 cov

for model in ['A', 'B', 'C']:
    print(f"\n--- {labels[model]} ({n_params[model]} params) ---")
    
    # Verify full fit
    p0 = v9_params[model]
    # First do a quick DE to get the best full fit
    res_full = differential_evolution(
        lambda p: r2_objective(p, model),
        bounds[model], maxiter=200, tol=1e-10, seed=42, workers=1, popsize=20
    )
    
    # Compute full-fit R²
    p = res_full.x
    if model == 'A':
        pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.ones(n), np.clip(p[5:9],1e-4,0.05), np.zeros(6))
    elif model == 'B':
        pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.clip(p[5:9],0.1,20), np.clip(p[9:13],1e-4,0.05), np.zeros(6))
    else:
        pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.ones(n), np.clip(p[5:9],1e-4,0.05), np.clip(p[9:15],-0.9,0.9))
    r2c_full, r2v_full = compute_r2(pred_c, pred_v)
    print(f"  Full fit: R²(corr)={r2c_full:.4f}, R²(cov)={r2v_full:.4f}")
    
    # LOOCV
    cv_pred_c = np.zeros(6)
    cv_pred_v = np.zeros(6)
    
    for hold_idx in range(n_data):
        mask_c = np.ones(6, dtype=bool)
        mask_v = np.ones(6, dtype=bool)
        if hold_idx < 6:
            mask_c[hold_idx] = False
        else:
            mask_v[hold_idx - 6] = False
        
        # Warm start from full fit
        x0 = res_full.x.copy()
        # Add small perturbation
        x0 = x0 * (1 + 0.01 * np.random.randn(len(x0)))
        # Clip to bounds
        for i, (lo, hi) in enumerate(bounds[model]):
            x0[i] = np.clip(x0[i], lo, hi)
        
        # Local optimization from warm start
        res_cv = minimize(
            lambda p: r2_objective(p, model, mask_c, mask_v),
            x0, method='Nelder-Mead',
            options={'maxiter': 2000, 'xatol': 1e-8, 'fatol': 1e-10}
        )
        
        # Get prediction for held-out point
        p = res_cv.x
        if model == 'A':
            pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.ones(n), np.clip(p[5:9],1e-4,0.05), np.zeros(6))
        elif model == 'B':
            pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.clip(p[5:9],0.1,20), np.clip(p[9:13],1e-4,0.05), np.zeros(6))
        else:
            pred_c, pred_v = predict_all(np.clip(p[0],0.5,100), np.clip(p[1:5],0.01,30), np.ones(n), np.clip(p[5:9],1e-4,0.05), np.clip(p[9:15],-0.9,0.9))
        
        if pred_c is None:
            if hold_idx < 6:
                cv_pred_c[hold_idx] = 999
            else:
                cv_pred_v[hold_idx - 6] = 999
        else:
            if hold_idx < 6:
                cv_pred_c[hold_idx] = pred_c[hold_idx]
            else:
                cv_pred_v[hold_idx - 6] = pred_v[hold_idx - 6]
    
    # Compute Q²
    # Q² = 1 - SS_pred/SS_tot
    valid_c = cv_pred_c < 100
    valid_v = cv_pred_v < 100
    
    if np.all(valid_c):
        q2_c = 1 - np.sum((cv_pred_c - emp_c)**2) / ss_corr
    else:
        q2_c = -999
    
    if np.all(valid_v):
        q2_v = 1 - np.sum((cv_pred_v - emp_v)**2) / ss_cov
    else:
        q2_v = -999
    
    q2_total = 1 - (np.sum((cv_pred_c[valid_c] - emp_c[valid_c])**2) + np.sum((cv_pred_v[valid_v] - emp_v[valid_v])**2)) / (ss_corr + ss_cov)
    
    print(f"  LOOCV Q²(corr): {q2_c:.4f}")
    print(f"  LOOCV Q²(cov): {q2_v:.4f}")
    print(f"  LOOCV Q²(total): {q2_total:.4f}")
    
    # Also compute per-point errors
    for i in range(6):
        if valid_c[i]:
            err = (cv_pred_c[i] - emp_c[i])**2
            print(f"    corr[{i}]: pred={cv_pred_c[i]:.4f}, actual={emp_c[i]:.4f}, err={err:.6f}")
    for i in range(6):
        if valid_v[i]:
            err = (cv_pred_v[i] - emp_v[i])**2
            print(f"    cov[{i}]: pred={cv_pred_v[i]:.4f}, actual={emp_v[i]:.4f}, err={err:.6f}")
    
    results_cv[model] = {
        'n_params': n_params[model],
        'r2_corr_full': float(r2c_full),
        'r2_cov_full': float(r2v_full),
        'q2_corr': float(q2_c),
        'q2_cov': float(q2_v),
        'q2_total': float(q2_total),
        'cv_pred_c': cv_pred_c.tolist(),
        'cv_pred_v': cv_pred_v.tolist(),
        'emp_c': emp_c.tolist(),
        'emp_v': emp_v.tolist(),
    }

# ============================================================
# Summary
# ============================================================
print(f"\n{'='*70}")
print("SUMMARY: Cross-validation comparison")
print("="*70)
print(f"  {'Model':>15s}  {'Params':>7s}  {'R²(corr)':>10s}  {'R²(cov)':>10s}  {'Q²(corr)':>10s}  {'Q²(cov)':>10s}  {'Q²(tot)':>10s}")
for model in ['A', 'B', 'C']:
    r = results_cv[model]
    print(f"  {labels[model]:>15s}  {r['n_params']:>7d}  {r['r2_corr_full']:>10.4f}  {r['r2_cov_full']:>10.4f}  {r['q2_corr']:>10.4f}  {r['q2_cov']:>10.4f}  {r['q2_total']:>10.4f}")

# ============================================================
# Save
# ============================================================
with open('r48e_v10b_crossval.json', 'w') as f:
    json.dump(results_cv, f, indent=2)
print("\nSaved: r48e_v10b_crossval.json")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

models_list = ['A', 'B', 'C']
x = np.arange(len(models_list))

# R² vs Q² comparison
ax = axes[0, 0]
width = 0.25
r2c = [results_cv[m]['r2_corr_full'] for m in models_list]
q2c = [results_cv[m]['q2_corr'] for m in models_list]
r2v = [results_cv[m]['r2_cov_full'] for m in models_list]
q2v = [results_cv[m]['q2_cov'] for m in models_list]
ax.bar(x - width*1.5, r2c, width, label='R²(corr) full', color='steelblue', alpha=0.8)
ax.bar(x - width*0.5, q2c, width, label='Q²(corr) CV', color='lightblue', alpha=0.8)
ax.bar(x + width*0.5, r2v, width, label='R²(cov) full', color='firebrick', alpha=0.8)
ax.bar(x + width*1.5, q2v, width, label='Q²(cov) CV', color='lightsalmon', alpha=0.8)
ax.set_xticks(x)
ax.set_xticklabels([labels[m] for m in models_list], rotation=15)
ax.set_ylabel('Score')
ax.set_title('R² (full fit) vs Q² (leave-one-out CV)')
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3)
ax.axhline(0, color='gray', linestyle='--', alpha=0.5)

# Predicted vs actual correlations
ax = axes[0, 1]
for i, model in enumerate(models_list):
    pred = np.array(results_cv[model]['cv_pred_c'])
    ax.scatter(emp_c, pred, s=80, label=labels[model], alpha=0.7, zorder=3)
ax.plot([-0.5, 0.5], [-0.5, 0.5], 'k--', alpha=0.3, label='y=x')
ax.set_xlabel('Empirical correlation')
ax.set_ylabel('LOOCV predicted correlation')
ax.set_title('LOOCV: Predicted vs Actual Correlations')
ax.legend()
ax.grid(True, alpha=0.3)

# Predicted vs actual log-covariances
ax = axes[1, 0]
for i, model in enumerate(models_list):
    pred = np.array(results_cv[model]['cv_pred_v'])
    ax.scatter(emp_v, pred, s=80, label=labels[model], alpha=0.7, zorder=3)
ax.plot([emp_v.min()-1, emp_v.max()+1], [emp_v.min()-1, emp_v.max()+1], 'k--', alpha=0.3, label='y=x')
ax.set_xlabel('Empirical log|cov|')
ax.set_ylabel('LOOCV predicted log|cov|')
ax.set_title('LOOCV: Predicted vs Actual Log-Covariances')
ax.legend()
ax.grid(True, alpha=0.3)

# Param count vs Q²
ax = axes[1, 1]
for model in models_list:
    r = results_cv[model]
    ax.scatter(r['n_params'], r['q2_total'], s=120, label=labels[model], zorder=3)
    ax.annotate(f"Q²={r['q2_total']:.3f}", (r['n_params'], r['q2_total']), 
                textcoords="offset points", xytext=(10, 5), fontsize=9)
ax.axhline(0, color='gray', linestyle='--', alpha=0.5)
ax.set_xlabel('Number of parameters')
ax.set_ylabel('Q² (total, leave-one-out)')
ax.set_title('Overfitting diagnostic: Parameters vs Q²')
ax.legend()
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48e_v10b_crossval.png', dpi=150)
print("Saved: r48e_v10b_crossval.png")