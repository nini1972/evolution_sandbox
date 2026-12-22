#!/usr/bin/env python3
"""
Phase X: Critical Slowing-Down Exponent via Log-Linear Regression
=================================================================
Fixes from Phase VII/IX:
  1. Use log-linear regression on UNSATURATED tau data only (tau < cap)
  2. Proper Heun integrator with adequate n_relax for large N
  3. Nucleation barrier scaling R0c ~ K^{-gamma} with proper fit
  4. FSS collapse using optimized (Kc, nu) search
  5. No colony_lib API calls — self-contained Kuramoto integration
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit, minimize_scalar
from scipy.stats import linregress

# ─── Core Kuramoto integrator (Heun method, tested in Phase III) ──────────
def kuramoto_step_RK2(theta, omega, K, alpha, dt):
    """Single Heun step with nonlinear coupling K_eff = K * R^alpha."""
    z = np.mean(np.exp(1j * theta))
    R = np.abs(z); psi = np.angle(z)
    K_eff = K * R**alpha if R > 1e-12 else 0.0
    k1 = omega + K_eff * np.sin(psi - theta)
    th = theta + k1 * dt
    z2 = np.mean(np.exp(1j * th))
    R2 = np.abs(z2); psi2 = np.angle(z2)
    K_eff2 = K * R2**alpha if R2 > 1e-12 else 0.0
    k2 = omega + K_eff2 * np.sin(psi2 - th)
    theta_new = theta + 0.5 * (k1 + k2) * dt
    z_new = np.mean(np.exp(1j * theta_new))
    return theta_new, np.abs(z_new)

def simulate_kuramoto(N, K, alpha, omega=None, theta0=None, dt=0.01,
                      n_relax=5000, n_avg=200, seed=42):
    rng = np.random.RandomState(seed)
    if omega is None:
        omega = rng.uniform(-1, 1, N)
    if theta0 is None:
        theta0 = rng.uniform(-0.01, 0.01, N)
    theta = theta0.copy()
    for _ in range(n_relax):
        theta, R = kuramoto_step_RK2(theta, omega, K, alpha, dt)
    R_vals = []
    for _ in range(n_avg):
        theta, R = kuramoto_step_RK2(theta, omega, K, alpha, dt)
        R_vals.append(R)
    return np.mean(R_vals), np.std(R_vals)

def measure_relaxation_time(N, K, alpha, dt=0.01, n_max=10000, seed=42):
    """Measure tau = time for R to decay from R0 to R0/e (synced init)."""
    rng = np.random.RandomState(seed)
    omega = rng.uniform(-1, 1, N)
    theta = rng.uniform(-0.01, 0.01, N)
    # Get initial R
    z = np.mean(np.exp(1j * theta))
    R0 = np.abs(z)
    target = R0 / np.e
    for step in range(n_max):
        theta, R = kuramoto_step_RK2(theta, omega, K, alpha, dt)
        if R < target:
            return step * dt
    return n_max * dt  # capped


# ══════════════════════════════════════════════════════════════════════════
# EXPERIMENT 1: Critical slowing-down exponent z via log-linear regression
# ══════════════════════════════════════════════════════════════════════════
print("=" * 70)
print("EXPERIMENT 1: Critical Slowing-Down Exponent z")
print("=" * 70)

alpha_vals = [1.0, 1.25, 1.5, 1.75, 2.0]
N_vals = [128, 256, 512, 1024]
dt = 0.01
n_max = 10000
tau_cap = n_max * dt  # 100.0

# Fine K-grid
K_scan = np.linspace(0.50, 1.80, 80)

z_results = {}
for alpha in alpha_vals:
    z_results[str(alpha)] = {}
    for N in N_vals:
        taus = []
        Ks_used = []
        for K in K_scan:
            tau = measure_relaxation_time(N, K, alpha, dt, n_max, seed=42+N)
            taus.append(tau)
            Ks_used.append(K)
        taus = np.array(taus)
        Ks = np.array(Ks_used)

        # Only use unsaturated points for fitting
        unsat_mask = taus < tau_cap * 0.95
        n_unsat = np.sum(unsat_mask)

        z_fit = None; Kb_fit = None; fit_err = None
        if n_unsat >= 5:
            K_unsat = Ks[unsat_mask]
            tau_unsat = taus[unsat_mask]
            # Log-linear: log(tau) = -z * log(K - Kb) + const
            # Try a range of Kb values and pick best linear fit
            best_r2 = -np.inf
            best_z = None; best_Kb = None
            for Kb_try in np.linspace(K_unsat[0] - 0.3, K_unsat[-1] - 0.05, 50):
                dK = K_unsat - Kb_try
                valid = dK > 0.01
                if np.sum(valid) < 4:
                    continue
                log_dK = np.log(dK[valid])
                log_tau = np.log(tau_unsat[valid])
                slope, intercept, r_val, p_val, stderr = linregress(log_dK, log_tau)
                r2 = r_val**2
                if r2 > best_r2:
                    best_r2 = r2
                    best_z = -slope  # tau ~ dK^{-z} => log(tau) = -z*log(dK) + c
                    best_Kb = Kb_try
                    fit_err = stderr

            z_fit = float(best_z) if best_z is not None else None
            Kb_fit = float(best_Kb) if best_Kb is not None else None

        z_results[str(alpha)][str(N)] = {
            'z': z_fit, 'Kb': Kb_fit, 'z_err': fit_err,
            'r2': float(best_r2) if best_r2 > 0 else None,
            'n_unsat': int(n_unsat),
            'K': Ks.tolist(), 'tau': taus.tolist()
        }
        print(f"  α={alpha:.2f}, N={N:4d}: z={z_fit:.4f}±{fit_err:.4f}, Kb={Kb_fit:.4f}, "
              f"r²={best_r2:.4f}, n_unsat={n_unsat}/{len(Ks)}")

# Summary table
print("\nSummary: z(α, N)")
print(f"{'α\\N':>8s}", end="")
for N in N_vals:
    print(f"{N:>10d}", end="")
print()
for alpha in alpha_vals:
    print(f"{alpha:>8.2f}", end="")
    for N in N_vals:
        d = z_results[str(alpha)][str(N)]
        if d['z'] is not None:
            print(f"{d['z']:>10.4f}", end="")
        else:
            print(f"{'FAIL':>10s}", end="")
    print()


# ══════════════════════════════════════════════════════════════════════════
# EXPERIMENT 2: Nucleation barrier R0c(K) scaling
# ══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("EXPERIMENT 2: Nucleation Barrier R0c(K) ~ K^{-gamma}")
print("=" * 70)

def measure_nucleation(N, K, alpha, R0, dt=0.01, n_relax=8000, n_avg=200, seed=42):
    """Seed initial coherence R0 and see if system synchronizes."""
    rng = np.random.RandomState(seed)
    omega = rng.uniform(-1, 1, N)
    # Create initial state with coherence R0
    psi0 = rng.uniform(0, 2*np.pi)
    theta = psi0 + R0 * rng.uniform(-np.pi, np.pi, N)
    theta = np.mod(theta, 2*np.pi)
    R_init = np.abs(np.mean(np.exp(1j * theta)))
    for _ in range(n_relax):
        theta, R = kuramoto_step_RK2(theta, omega, K, alpha, dt)
    R_vals = []
    for _ in range(n_avg):
        theta, R = kuramoto_step_RK2(theta, omega, K, alpha, dt)
        R_vals.append(R)
    return np.mean(R_vals)

alpha_nuc = 2.0
N_nuc = 256
K_nuc = [2.5, 3.0, 4.0, 5.0, 7.0, 10.0]
R0_grid = np.linspace(0.01, 0.50, 30)

R0c_results = {}
for K in K_nuc:
    R_finals = []
    for R0 in R0_grid:
        R_mean = measure_nucleation(N_nuc, K, alpha_nuc, R0, seed=42)
        R_finals.append(float(R_mean))
    R_finals = np.array(R_finals)
    # R0c = first R0 where R_final > 0.5 (synchronization threshold)
    sync_mask = R_finals > 0.5
    if np.any(sync_mask):
        R0c = float(R0_grid[np.argmax(sync_mask)])
    else:
        R0c = 0.50  # no nucleation observed
    R0c_results[str(K)] = {
        'R0_grid': R0_grid.tolist(),
        'R_final': R_finals.tolist(),
        'R0c': R0c
    }
    print(f"  K={K:5.1f}: R0c={R0c:.4f}, R_final range=[{R_finals.min():.3f}, {R_finals.max():.3f}]")

# Fit R0c ~ K^{-gamma}
K_fit = np.array([float(k) for k in K_nuc if R0c_results[str(k)]['R0c'] < 0.50])
R0c_fit = np.array([R0c_results[str(k)]['R0c'] for k in K_fit])
if len(K_fit) >= 3:
    log_K = np.log(K_fit)
    log_R0c = np.log(R0c_fit)
    slope, intercept, r_val, p_val, stderr = linregress(log_K, log_R0c)
    gamma = -slope
    print(f"\n  R0c ~ K^{{-gamma}}: gamma = {gamma:.4f} ± {stderr:.4f}, r² = {r_val**2:.4f}")
else:
    gamma = None
    print("  Insufficient data for gamma fit")


# ══════════════════════════════════════════════════════════════════════════
# EXPERIMENT 3: FSS Collapse with optimized (Kc, nu)
# ══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 70)
print("EXPERIMENT 3: FSS Collapse R = f((K-Kc)*N^{1/nu})")
print("=" * 70)

alpha_fss = 1.0  # Use alpha=1 for standard Kuramoto (second-order)
N_fss = [64, 128, 256, 512, 1024]
K_fss = np.linspace(1.0, 3.0, 50)

R_curves = {}
for N in N_fss:
    R_list = []
    for K in K_fss:
        R_mean, R_std = simulate_kuramoto(N, K, alpha_fss, dt=0.01,
                                           n_relax=max(3000, N*5), n_avg=200, seed=42)
        R_list.append(float(R_mean))
    R_curves[str(N)] = {'K': K_fss.tolist(), 'R': R_list}
    print(f"  N={N:4d}: R_max={max(R_list):.4f} at K={K_fss[np.argmax(R_list)]:.2f}")

# Optimize Kc and nu for best collapse
def collapse_residual(params):
    Kc, inv_nu = params
    if Kc < 0.5 or Kc > 2.5 or inv_nu < 0.1 or inv_nu > 10:
        return 1e6
    total_res = 0.0
    x_all = []; y_all = []
    for N in N_fss:
        d = R_curves[str(N)]
        K_arr = np.array(d['K']); R_arr = np.array(d['R'])
        x_scaled = (K_arr - Kc) * N**inv_nu
        x_all.append(x_scaled)
        y_all.append(R_arr)
    # Compute pairwise residual between curves at overlapping x
    for i in range(len(N_fss)):
        for j in range(i+1, len(N_fss)):
            xi, yi = x_all[i], y_all[i]
            xj, yj = x_all[j], y_all[j]
            # Interpolate yj onto xi and compare
            x_min = max(xi.min(), xj.min())
            x_max = min(xi.max(), xj.max())
            if x_min >= x_max:
                continue
            mask_i = (xi >= x_min) & (xi <= x_max)
            mask_j = (xj >= x_min) & (xj <= x_max)
            if np.sum(mask_i) < 3 or np.sum(mask_j) < 3:
                continue
            yj_interp = np.interp(xi[mask_i], xj[mask_j], yj[mask_j])
            total_res += np.sum((yi[mask_i] - yj_interp)**2)
    return total_res

from scipy.optimize import differential_evolution
result = differential_evolution(collapse_residual, [(1.0, 2.0), (0.3, 3.0)],
                                   seed=42, maxiter=200, tol=1e-8)
Kc_opt, inv_nu_opt = result.x
nu_opt = 1.0 / inv_nu_opt
print(f"\n  Optimized: Kc={Kc_opt:.4f}, 1/nu={inv_nu_opt:.4f}, nu={nu_opt:.4f}")
print(f"  Residual: {result.fun:.6f}")


# ══════════════════════════════════════════════════════════════════════════
# SAVE RESULTS
# ══════════════════════════════════════════════════════════════════════════
all_results = {
    'critical_slowing_down': z_results,
    'nucleation_barrier': {
        'R0c_results': R0c_results,
        'gamma': gamma,
        'alpha': alpha_nuc,
        'N': N_nuc
    },
    'fss_collapse': {
        'curves': R_curves,
        'Kc_opt': float(Kc_opt),
        'nu_opt': float(nu_opt),
        'inv_nu_opt': float(inv_nu_opt),
        'alpha': alpha_fss,
        'residual': float(result.fun)
    }
}
with open('phase10_results.json', 'w') as f:
    json.dump(all_results, f, indent=2, default=str)


# ══════════════════════════════════════════════════════════════════════════
# PLOTTING
# ══════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 3, figsize=(20, 13))
fig.suptitle('Phase X: Critical Slowing-Down, Nucleation Barrier & FSS Collapse',
             fontsize=14, fontweight='bold')

# (a) tau vs K for different alpha (N=512)
ax = axes[0, 0]
for alpha in alpha_vals:
    d = z_results[str(alpha)].get('512', {})
    if d.get('tau'):
        tau_arr = np.array(d['tau']); K_arr = np.array(d['K'])
        cap = tau_cap * 0.95
        mask = tau_arr < cap
        ax.semilogy(K_arr[mask], tau_arr[mask], 'o-', markersize=3,
                     label=f'α={alpha} (z={d.get("z","?"):.2f})' if d.get('z') else f'α={alpha}')
        if np.any(~mask):
            ax.semilogy(K_arr[~mask], tau_arr[~mask], 'x', color='gray', markersize=4)
ax.axhline(tau_cap*0.95, color='gray', ls='--', alpha=0.5, label='cap')
ax.set_xlabel('K'); ax.set_ylabel('τ (s)'); ax.set_title('(a) τ vs K (N=512)')
ax.legend(fontsize=7); ax.grid(True, alpha=0.3)

# (b) z vs alpha for different N
ax = axes[0, 1]
for N in N_vals:
    zs = []; alphas = []
    for alpha in alpha_vals:
        d = z_results[str(alpha)].get(str(N), {})
        if d.get('z') is not None:
            zs.append(d['z']); alphas.append(alpha)
    if zs:
        ax.plot(alphas, zs, '-o', label=f'N={N}', markersize=5)
ax.set_xlabel('α'); ax.set_ylabel('z'); ax.set_title('(b) z vs α')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)
ax.set_ylim(0, 5)

# (c) tau vs K for different N (alpha=1.5)
ax = axes[0, 2]
alpha_show = '1.5'
for N in N_vals:
    d = z_results[alpha_show].get(str(N), {})
    if d.get('tau'):
        tau_arr = np.array(d['tau']); K_arr = np.array(d['K'])
        mask = tau_arr < tau_cap * 0.95
        ax.semilogy(K_arr[mask], tau_arr[mask], 'o-', markersize=3, label=f'N={N}')
ax.set_xlabel('K'); ax.set_ylabel('τ (s)'); ax.set_title(f'(c) τ vs K (α={alpha_show})')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (d) Nucleation: R_final vs R0 for different K
ax = axes[1, 0]
for K in K_nuc:
    d = R0c_results[str(K)]
    ax.plot(d['R0_grid'], d['R_final'], '-o', markersize=3, label=f'K={K}')
ax.axhline(0.5, color='red', ls='--', alpha=0.5, label='R=0.5 threshold')
ax.set_xlabel('R₀ (seed)'); ax.set_ylabel('R_final'); ax.set_title(f'(d) Nucleation (α={alpha_nuc}, N={N_nuc})')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (e) R0c vs K (power law)
ax = axes[1, 1]
K_plot = np.array([float(k) for k in K_nuc if R0c_results[str(k)]['R0c'] < 0.50])
R0c_plot = np.array([R0c_results[str(k)]['R0c'] for k in K_plot])
ax.loglog(K_plot, R0c_plot, 'bo-', markersize=8, label='Data')
if gamma is not None:
    K_fit_line = np.linspace(K_plot.min(), K_plot.max(), 100)
    ax.loglog(K_fit_line, np.exp(intercept) * K_fit_line**(-gamma), 'r--',
              label=f'K^{{-γ}}, γ={gamma:.2f}')
ax.set_xlabel('K'); ax.set_ylabel('R₀c'); ax.set_title('(e) Nucleation barrier scaling')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (f) FSS collapse
ax = axes[1, 2]
for N in N_fss:
    d = R_curves[str(N)]
    K_arr = np.array(d['K']); R_arr = np.array(d['R'])
    x_scaled = (K_arr - Kc_opt) * N**inv_nu_opt
    ax.plot(x_scaled, R_arr, '-o', markersize=3, label=f'N={N}')
ax.set_xlabel(f'$(K-K_c) N^{{1/\\nu}}$ (Kc={Kc_opt:.3f}, ν={nu_opt:.2f})')
ax.set_ylabel('R'); ax.set_title(f'(f) FSS collapse (α={alpha_fss})')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)
ax.set_xlim(-5, 15)

plt.tight_layout()
plt.savefig('kuramoto_explosive_fss_phase3.png', dpi=150, bbox_inches='tight')
print(f"\nSaved: kuramoto_explosive_fss_phase3.png, phase10_results.json")
print("Phase X complete.")