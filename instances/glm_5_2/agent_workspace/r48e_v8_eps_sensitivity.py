"""
R48e-v8: ε_ref sensitivity sweep.

Sweep ε_ref ∈ {0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0}
For each ε_ref, optimize 2nd-order and 3rd-order models,
measure:
  - Sign matches (out of 6)
  - R²(corr)
  - R²(cov)
  - Max eigenvalue shift vs ε_ref=0 (oscillatory modes)
  - COI eigenvalue (should be exactly -ε_ref)

This answers: Is ε_ref=0.01 optimal? Does correlation recovery
quality depend on ε_ref? What's the spectral contamination?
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
# Data (same as v7b)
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
L_kron = np.array([
    [1.6992337164750957, -1.3007662835249043, 0.0, -0.3984674329501912],
    [-1.3007662835249043, 3.6992337164750957, -1.0, -1.3984674329501912],
    [0.0, -1.0, 2.0, -1.0],
    [-0.39846743295019144, -1.3984674329501914, -1.0, 2.7969348659003823]
])

triu = np.triu_indices(n, k=1)

# Load bus signals for mode-rate analysis
ds = load_dataset('power_grid_ieee')
sm = ds.signal_matrix()
bus_cols = [c for c in ds.signal_columns if 'bus' in c and 'freq' in c]
bus_idx = [ds.signal_columns.index(c) for c in bus_cols]
bus_data = sm[:, bus_idx]
fs = ds.fs
bus_dm = bus_data - bus_data.mean(axis=0)

# Static Kron mode rates
evals_kron = np.linalg.eigvalsh(L_kron)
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

# ============================================================
# Model builders
# ============================================================
def build_2nd(K, D, sig, L, eps_ref, n=4):
    D = np.asarray(D, dtype=float)
    sig = np.asarray(sig, dtype=float)
    A = np.zeros((2*n, 2*n))
    A[:n, :n] = -eps_ref * np.eye(n)
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L
    A[n:2*n, n:2*n] = -np.diag(D)
    Q = np.zeros((2*n, 2*n))
    Q[n:2*n, n:2*n] = np.diag(sig**2)
    return A, Q

def build_3rd(K, D, Tg, sig, L, eps_ref, n=4, R_droop=0.05):
    D = np.asarray(D, dtype=float)
    Tg = np.asarray(Tg, dtype=float)
    sig = np.asarray(sig, dtype=float)
    A = np.zeros((3*n, 3*n))
    A[:n, :n] = -eps_ref * np.eye(n)
    A[:n, n:2*n] = np.eye(n)
    A[n:2*n, :n] = -K * L
    A[n:2*n, n:2*n] = -np.diag(D)
    A[n:2*n, 2*n:3*n] = np.eye(n)
    A[2*n:3*n, n:2*n] = -(1.0/R_droop) * np.eye(n) / Tg[:,None]
    A[2*n:3*n, 2*n:3*n] = -np.eye(n) / Tg[:,None]
    Q = np.zeros((3*n, 3*n))
    Q[n:2*n, n:2*n] = np.diag(sig**2)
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
# Reference: ε_ref=0 (non-Hurwitz, for eigenvalue comparison)
# ============================================================
print("Reference: ε_ref=0 (non-Hurwitz)")
A_ref, Q_ref = build_2nd(73.6, np.array([8, 18, 18, 20]), np.array([0.03, 0.02, 0.02, 0.01]), L_kron, 0.0)
evals_ref = np.linalg.eigvals(A_ref)
# Filter non-COI modes (those with |Im| > 0.1 are swing modes)
swing_mask = np.abs(evals_ref.imag) > 0.1
swing_evals_ref = evals_ref[swing_mask]
print(f"  Swing modes (ε=0): {np.round(swing_evals_ref, 4)}")

# ============================================================
# Sweep
# ============================================================
eps_values = [0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0]
results_2nd = []
results_3rd = []

bounds_2nd = [(0.5, 100.0)] + [(0.01, 30.0)]*4 + [(1e-4, 0.05)]*4
bounds_3rd = [(0.5, 100.0)] + [(0.01, 50.0)]*4 + [(5.0, 500.0)]*4 + [(1e-4, 0.05)]*4

def obj_2(params, eps, L, emp_corr, emp_cov, triu, n=4):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 30.0)
    sig = np.clip(params[5:9], 1e-4, 0.05)
    A, Q = build_2nd(K, D, sig, L, eps, n)
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    return -m['r2_corr'] + (6 - m['signs']) * 0.5

def obj_3(params, eps, L, emp_corr, emp_cov, triu, n=4):
    K = np.clip(params[0], 0.5, 100.0)
    D = np.clip(params[1:5], 0.01, 50.0)
    Tg = np.clip(params[5:9], 5.0, 500.0)
    sig = np.clip(params[9:13], 1e-4, 0.05)
    A, Q = build_3rd(K, D, Tg, sig, L, eps, n)
    corr, cov, ev = predict(A, Q, n)
    if corr is None:
        return 1e6
    if np.all(np.abs(corr[triu] - 1.0) < 0.01):
        return 5e5
    m = metrics(corr, cov, emp_corr, emp_cov, triu)
    return -m['r2_corr'] + (6 - m['signs']) * 0.5

for eps in eps_values:
    print(f"\n{'='*60}")
    print(f"ε_ref = {eps}")
    print(f"{'='*60}")

    # 2nd order
    print(f"  2nd-order: optimizing...")
    res2 = differential_evolution(obj_2, bounds_2nd, args=(eps, L_kron, emp_corr, emp_cov, triu, n),
                                    maxiter=400, tol=1e-10, seed=42, workers=1, popsize=20)
    K2 = np.clip(res2.x[0], 0.5, 100.0)
    D2 = np.clip(res2.x[1:5], 0.01, 30.0)
    sig2 = np.clip(res2.x[5:9], 1e-4, 0.05)
    A2, Q2 = build_2nd(K2, D2, sig2, L_kron, eps, n)
    c2, v2, ev2 = predict(A2, Q2, n)
    m2 = metrics(c2, v2, emp_corr, emp_cov, triu)

    # Eigenvalue shift analysis
    shift_2 = None
    coi_2 = None
    if ev2 is not None:
        # Find COI mode (closest to -eps)
        coi_idx = np.argmin(np.abs(ev2.real + eps))
        coi_2 = float(ev2[coi_idx].real)
        # Find swing modes
        swing2 = ev2[np.abs(ev2.imag) > 0.1]
        if len(swing2) > 0 and len(swing_evals_ref) > 0:
            shift_2 = float(np.max(np.abs(swing2.real - swing_evals_ref[np.argsort(np.abs(swing_evals_ref.imag))][:len(swing2)].real)))

    print(f"    K={K2:.2f}, signs={m2['signs']}/6, R²(corr)={m2['r2_corr']:.4f}, R²(cov)={m2['r2_cov']:.4f}")
    if coi_2 is not None:
        print(f"    COI eigenvalue={coi_2:.6f} (expected={-eps}), shift={shift_2:.6f}")

    results_2nd.append({
        'eps_ref': eps, 'K': float(K2), 'D': D2.tolist(), 'sigma': sig2.tolist(),
        'signs': m2['signs'], 'r2_corr': m2['r2_corr'], 'r2_cov': m2['r2_cov'],
        'coi_eig': coi_2, 'swing_shift': shift_2,
        'eigenvalues': np.sort(ev2.real).tolist() if ev2 is not None else None,
    })

    # 3rd order
    print(f"  3rd-order: optimizing...")
    res3 = differential_evolution(obj_3, bounds_3rd, args=(eps, L_kron, emp_corr, emp_cov, triu, n),
                                    maxiter=400, tol=1e-10, seed=123, workers=1, popsize=20)
    K3 = np.clip(res3.x[0], 0.5, 100.0)
    D3 = np.clip(res3.x[1:5], 0.01, 50.0)
    Tg3 = np.clip(res3.x[5:9], 5.0, 500.0)
    sig3 = np.clip(res3.x[9:13], 1e-4, 0.05)
    A3, Q3 = build_3rd(K3, D3, Tg3, sig3, L_kron, eps, n)
    c3, v3, ev3 = predict(A3, Q3, n)
    m3 = metrics(c3, v3, emp_corr, emp_cov, triu)

    # For 3rd order, COI is the eigenvalue closest to -eps
    coi_3 = None
    if ev3 is not None:
        coi_idx = np.argmin(np.abs(ev3.real + eps))
        coi_3 = float(ev3[coi_idx].real)

    print(f"    K={K3:.2f}, signs={m3['signs']}/6, R²(corr)={m3['r2_corr']:.4f}, R²(cov)={m3['r2_cov']:.4f}")
    if coi_3 is not None:
        print(f"    COI eigenvalue={coi_3:.6f} (expected={-eps})")

    results_3rd.append({
        'eps_ref': eps, 'K': float(K3), 'D': D3.tolist(), 'Tg': Tg3.tolist(), 'sigma': sig3.tolist(),
        'signs': m3['signs'], 'r2_corr': m3['r2_corr'], 'r2_cov': m3['r2_cov'],
        'coi_eig': coi_3,
        'eigenvalues': np.sort(ev3.real).tolist() if ev3 is not None else None,
    })

# ============================================================
# Summary
# ============================================================
print(f"\n{'='*60}")
print("SUMMARY: ε_ref sensitivity")
print("="*60)
print(f"\nStatic Kron mode-rate r = {r_static:.4f}")
print(f"\n2nd-order:")
print(f"  {'ε_ref':>8s}  {'K':>8s}  {'Signs':>6s}  {'R²(corr)':>10s}  {'R²(cov)':>10s}  {'COI λ':>10s}")
for r in results_2nd:
    print(f"  {r['eps_ref']:>8.3f}  {r['K']:>8.2f}  {r['signs']:>6d}  {r['r2_corr']:>10.4f}  {r['r2_cov']:>10.4f}  {r['coi_eig']:>10.6f}")

print(f"\n3rd-order:")
print(f"  {'ε_ref':>8s}  {'K':>8s}  {'Signs':>6s}  {'R²(corr)':>10s}  {'R²(cov)':>10s}  {'COI λ':>10s}")
for r in results_3rd:
    print(f"  {r['eps_ref']:>8.3f}  {r['K']:>8.2f}  {r['signs']:>6d}  {r['r2_corr']:>10.4f}  {r['r2_cov']:>10.4f}  {r['coi_eig']:>10.6f}")

# ============================================================
# Save
# ============================================================
output = {
    'v8_eps_sensitivity': {
        'static_kron_r': float(r_static),
        'eps_values': eps_values,
        '2nd_order': results_2nd,
        '3rd_order': results_3rd,
    }
}

with open('r48e_v8_eps_sensitivity.json', 'w') as f:
    json.dump(output, f, indent=2)
print("\nSaved: r48e_v8_eps_sensitivity.json")

# ============================================================
# Plot
# ============================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 12))

# R²(corr) vs ε_ref
ax = axes[0,0]
r2c_2 = [r['r2_corr'] for r in results_2nd]
r2c_3 = [r['r2_corr'] for r in results_3rd]
ax.plot(eps_values, r2c_2, 'bo-', label='2nd-order', markersize=8)
ax.plot(eps_values, r2c_3, 'rs-', label='3rd-order', markersize=8)
ax.set_xscale('log')
ax.set_xlabel('ε_ref (s⁻¹)')
ax.set_ylabel('R²(corr)')
ax.set_title('Correlation R² vs ε_ref')
ax.legend()
ax.grid(True, alpha=0.3)
ax.axhline(0, color='gray', linestyle='--', alpha=0.5)

# R²(cov) vs ε_ref
ax = axes[0,1]
r2v_2 = [r['r2_cov'] for r in results_2nd]
r2v_3 = [r['r2_cov'] for r in results_3rd]
ax.plot(eps_values, r2v_2, 'bo-', label='2nd-order', markersize=8)
ax.plot(eps_values, r2v_3, 'rs-', label='3rd-order', markersize=8)
ax.set_xscale('log')
ax.set_xlabel('ε_ref (s⁻¹)')
ax.set_ylabel('R²(cov)')
ax.set_title('Covariance R² vs ε_ref')
ax.legend()
ax.grid(True, alpha=0.3)

# K vs ε_ref
ax = axes[1,0]
K_2 = [r['K'] for r in results_2nd]
K_3 = [r['K'] for r in results_3rd]
ax.plot(eps_values, K_2, 'bo-', label='2nd-order', markersize=8)
ax.plot(eps_values, K_3, 'rs-', label='3rd-order', markersize=8)
ax.set_xscale('log')
ax.set_xlabel('ε_ref (s⁻¹)')
ax.set_ylabel('K (coupling)')
ax.set_title('Optimal K vs ε_ref')
ax.legend()
ax.grid(True, alpha=0.3)

# Signs vs ε_ref
ax = axes[1,1]
s_2 = [r['signs'] for r in results_2nd]
s_3 = [r['signs'] for r in results_3rd]
ax.plot(eps_values, s_2, 'bo-', label='2nd-order', markersize=8)
ax.plot(eps_values, s_3, 'rs-', label='3rd-order', markersize=8)
ax.set_xscale('log')
ax.set_xlabel('ε_ref (s⁻¹)')
ax.set_ylabel('Sign matches (out of 6)')
ax.set_title('Sign matches vs ε_ref')
ax.set_ylim(-0.5, 6.5)
ax.legend()
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('r48e_v8_eps_sensitivity.png', dpi=150)
print("Saved: r48e_v8_eps_sensitivity.png")