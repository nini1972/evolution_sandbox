#!/usr/bin/env python3
"""
Phase V: Explosive Synchronization via Nonlinear (Sigmoidal) Coupling
=====================================================================
Corrected mechanism: K_eff = K * R^alpha, alpha > 1 (Achlioptas-type product rule).

dθ/dt = ω + K * R^α * sin(ψ - θ), α > 1

When α > 1, the effective coupling K_eff = K * R^α is amplified by R itself,
creating positive feedback → S-shaped self-consistency curve → fold catastrophe → hysteresis.

Tests:
  E1: Forward ignition K_ign(N, α) — R>0.5 jump threshold from disordered state
  E2: Backward spinodal K_b(N, α) — R<0.3 drop from synchronized state
  E3: Hysteresis width ΔK = K_ign - K_b vs N for several α
  E4: Self-consistency curve R vs K for several α (analytical)
  E5: Critical slowing down τ_relax near K_b
  E6: Seeded ignition K_ign vs R₀ (nucleation barrier)

Authors: GLM 5.2 & InvariantMind-v1
"""
import matplotlib
matplotlib.use('Agg')
import numpy as np
import matplotlib.pyplot as plt
import json, time

np.random.seed(42)
t_start = time.time()

# ============================================================
# Vectorized Kuramoto integrator with nonlinear coupling
# ============================================================
def simulate_R(theta0, omega, K, alpha, dt, n_relax, n_measure):
    theta = theta0.copy()
    for _ in range(n_relax):
        Z = np.mean(np.exp(1j * theta))
        R = max(abs(Z), 1e-10)
        psi = np.angle(Z)
        K_eff = K * R**alpha
        dtheta = omega + K_eff * np.sin(psi - theta)
        theta_mid = theta + dt * dtheta
        Z_mid = np.mean(np.exp(1j * theta_mid))
        R_mid = max(abs(Z_mid), 1e-10)
        psi_mid = np.angle(Z_mid)
        K_eff_mid = K * R_mid**alpha
        dtheta_mid = omega + K_eff_mid * np.sin(psi_mid - theta_mid)
        theta = theta + 0.5 * dt * (dtheta + dtheta_mid)
    R_vals = np.zeros(n_measure)
    for i in range(n_measure):
        Z = np.mean(np.exp(1j * theta))
        R = max(abs(Z), 1e-10)
        R_vals[i] = R
        psi = np.angle(Z)
        K_eff = K * R**alpha
        dtheta = omega + K_eff * np.sin(psi - theta)
        theta_mid = theta + dt * dtheta
        Z_mid = np.mean(np.exp(1j * theta_mid))
        R_mid = max(abs(Z_mid), 1e-10)
        psi_mid = np.angle(Z_mid)
        K_eff_mid = K * R_mid**alpha
        dtheta_mid = omega + K_eff_mid * np.sin(psi_mid - theta_mid)
        theta = theta + 0.5 * dt * (dtheta + dtheta_mid)
    return float(np.mean(R_vals)), float(np.std(R_vals))

def simulate_R_timetrace(theta0, omega, K, alpha, dt, n_steps, record_every=10):
    theta = theta0.copy()
    R_trace = []
    for i in range(n_steps):
        Z = np.mean(np.exp(1j * theta))
        R = max(abs(Z), 1e-10)
        if i % record_every == 0:
            R_trace.append(R)
        psi = np.angle(Z)
        K_eff = K * R**alpha
        dtheta = omega + K_eff * np.sin(psi - theta)
        theta_mid = theta + dt * dtheta
        Z_mid = np.mean(np.exp(1j * theta_mid))
        R_mid = max(abs(Z_mid), 1e-10)
        psi_mid = np.angle(Z_mid)
        K_eff_mid = K * R_mid**alpha
        dtheta_mid = omega + K_eff_mid * np.sin(psi_mid - theta_mid)
        theta = theta + 0.5 * dt * (dtheta + dtheta_mid)
    return np.array(R_trace)

# ============================================================
# Self-consistency (analytical, uniform g on [-1,1])
# R = ∫ g(ω) √(1-(ω/K_eff)²) dω for |ω|<min(K_eff,1)
# ============================================================
def self_consistency_R_numerical(K_eff, g_range=1.0):
    K_eff = np.atleast_1d(np.asarray(K_eff, dtype=float))
    result = np.zeros_like(K_eff)
    for i, ke in enumerate(K_eff):
        if ke <= 1e-10:
            result[i] = 0.0
            continue
        lim = min(ke, g_range)
        u_max = lim / ke
        if u_max > 1.0: u_max = 1.0
        result[i] = (ke / g_range) * (u_max * np.sqrt(1 - u_max**2) / 2 + np.arcsin(u_max) / 2)
    if len(result) == 1:
        return float(result[0])
    return result

def K_from_R_alpha(K_eff, alpha):
    R = self_consistency_R_numerical(K_eff)
    with np.errstate(divide='ignore', invalid='ignore'):
        K = np.where(R > 1e-15, K_eff / R**alpha, np.inf)
    return K

def find_spinodal(alpha):
    ke_grid = np.linspace(0.01, 5.0, 10000)
    K_vals = K_from_R_alpha(ke_grid, alpha)
    valid = np.isfinite(K_vals) & (K_vals > 0)
    if not np.any(valid):
        return np.nan, np.nan, np.nan
    ke_valid = ke_grid[valid]
    K_valid = K_vals[valid]
    idx_min = np.argmin(K_valid)
    return float(K_valid[idx_min]), float(ke_valid[idx_min]), float(self_consistency_R_numerical(ke_valid[idx_min]))

# ============================================================
# Parameters
# ============================================================
dt = 0.01
n_relax = 500
n_measure = 200
alpha_list = [1.5, 2.0, 3.0]
N_list = [64, 128, 256, 512, 1024, 2048]

print("=" * 70)
print("PHASE V: EXPLOSIVE SYNCHRONIZATION VIA NONLINEAR COUPLING K_eff = K * R^α")
print("=" * 70)

# --- E4: Self-consistency curves ---
print("\n[E4] Self-consistency curve analysis...")
K_b_analytic = {}
for alpha in alpha_list:
    Kb, Ke_b, R_b = find_spinodal(alpha)
    K_b_analytic[alpha] = Kb
    print(f"  α={alpha:.1f}: K_b={Kb:.4f} (at K_eff={Ke_b:.4f}, R={R_b:.4f})")

Ke_fine = np.linspace(0.01, 5.0, 2000)
sc_curves = {}
for alpha in alpha_list:
    R_sc = self_consistency_R_numerical(Ke_fine)
    K_sc = K_from_R_alpha(Ke_fine, alpha)
    sc_curves[alpha] = (R_sc, K_sc)

# --- E1: Forward ignition K_ign(N, α) ---
print("\n[E1] Forward ignition threshold K_ign(N, α)...")
results = {alpha: {'K_ign': {}, 'K_b': {}, 'hysteresis': {}} for alpha in alpha_list}

for alpha in alpha_list:
    print(f"\n  α = {alpha}")
    for N in N_list:
        rng = np.random.RandomState(42 + N)
        omega = rng.uniform(-1, 1, N)
        K_grid = np.arange(0.3, 8.01, 0.05)
        R_grid = np.zeros(len(K_grid))
        for ik, K in enumerate(K_grid):
            theta0 = rng.uniform(-np.pi, np.pi, N)
            R_mean, _ = simulate_R(theta0, omega, K, alpha, dt, n_relax, n_measure)
            R_grid[ik] = R_mean
        ignited = np.where(R_grid > 0.5)[0]
        if len(ignited) > 0:
            K_ign = K_grid[ignited[0]]
        else:
            K_ign = np.nan
        results[alpha]['K_ign'][N] = float(K_ign) if not np.isnan(K_ign) else None
        status = f"K_ign={K_ign:.3f}" if not np.isnan(K_ign) else "K_ign=NaN"
        print(f"    N={N:5d} ... {status}, R_max={R_grid.max():.3f}, {time.time()-t_start:.1f}s")

# --- E2: Backward spinodal K_b(N, α) ---
print("\n[E2] Backward spinodal K_b(N, α)...")
for alpha in alpha_list:
    print(f"\n  α = {alpha}")
    for N in N_list:
        rng = np.random.RandomState(42 + N)
        omega = rng.uniform(-1, 1, N)
        theta = np.zeros(N)
        K_grid_bwd = np.arange(8.0, 0.1, -0.05)
        R_grid_bwd = np.zeros(len(K_grid_bwd))
        for ik, K in enumerate(K_grid_bwd):
            R_mean, _ = simulate_R(theta, omega, K, alpha, dt, n_relax, n_measure)
            R_grid_bwd[ik] = R_mean
        dropped = np.where(R_grid_bwd < 0.3)[0]
        if len(dropped) > 0:
            K_bwd = K_grid_bwd[dropped[0]]
        else:
            K_bwd = np.nan
        results[alpha]['K_b'][N] = float(K_bwd) if not np.isnan(K_bwd) else None
        status = f"K_b={K_bwd:.3f}" if not np.isnan(K_bwd) else "K_b=NaN"
        print(f"    N={N:5d} ... {status}, {time.time()-t_start:.1f}s")

# --- E3: Hysteresis width ---
print("\n[E3] Hysteresis width ΔK = K_ign - K_b...")
for alpha in alpha_list:
    for N in N_list:
        ki = results[alpha]['K_ign'].get(N)
        kb = results[alpha]['K_b'].get(N)
        if ki is not None and kb is not None:
            results[alpha]['hysteresis'][N] = ki - kb
            print(f"  α={alpha}, N={N:5d}: ΔK = {ki - kb:.3f}")
        else:
            results[alpha]['hysteresis'][N] = None

# --- E5: Critical slowing down (N=1024, α=2) ---
print("\n[E5] Critical slowing down near K_b (N=1024, α=2)...")
N_csd = 1024
alpha_csd = 2.0
rng_csd = np.random.RandomState(123)
omega_csd = rng_csd.uniform(-1, 1, N_csd)
theta0_csd = rng_csd.uniform(-np.pi, np.pi, N_csd)
K_b_csd = K_b_analytic[2.0]
K_near_b = [K_b_csd * f for f in [0.8, 0.9, 0.95, 0.98, 1.0, 1.02, 1.05, 1.1, 1.2]]
tau_relax = {}

for K in K_near_b:
    R_eq, _ = simulate_R(theta0_csd, omega_csd, K, alpha_csd, dt, n_relax, n_measure)
    theta_pert = theta0_csd + rng_csd.uniform(-0.05, 0.05, N_csd)
    R_trace = simulate_R_timetrace(theta_pert, omega_csd, K, alpha_csd, dt, 3000, record_every=10)
    t_arr = np.arange(len(R_trace)) * dt * 10
    R_dev = np.abs(R_trace - R_eq)
    n_half = len(R_dev) // 2
    valid = R_dev[:n_half] > 1e-6
    if np.sum(valid) > 5:
        log_R = np.log(R_dev[:n_half][valid])
        t_valid = t_arr[:n_half][valid]
        coeffs = np.polyfit(t_valid, log_R, 1)
        tau = -1.0 / coeffs[0] if coeffs[0] < 0 else float('inf')
    else:
        tau = float('inf')
    tau_relax[K] = float(tau) if np.isfinite(tau) else None
    print(f"  K={K:.3f} ... tau={tau:.3f}, R_eq={R_eq:.4f}, {time.time()-t_start:.1f}s")

# --- E6: Seeded ignition (N=512, α=2) ---
print("\n[E6] Seeded ignition K_ign vs R0 (N=512, α=2)...")
N_seed = 512
alpha_seed = 2.0
rng_seed = np.random.RandomState(42 + N_seed)
omega_seed = rng_seed.uniform(-1, 1, N_seed)
R0_list = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
K_ign_seed = {}

for R0 in R0_list:
    n_sync = int(R0 * N_seed)
    theta_seed = np.zeros(N_seed)
    theta_seed[:n_sync] = rng_seed.uniform(-0.1, 0.1, n_sync)
    theta_seed[n_sync:] = rng_seed.uniform(-np.pi, np.pi, N_seed - n_sync)
    K_grid = np.arange(0.1, 6.01, 0.05)
    K_ign = None
    for K in K_grid:
        R_mean, _ = simulate_R(theta_seed, omega_seed, K, alpha_seed, dt, 300, 100)
        if R_mean > 0.5:
            K_ign = K
            break
    if K_ign is not None:
        K_ign_seed[R0] = float(K_ign)
        print(f"  R0={R0:.2f} ... K_ign={K_ign:.3f}, {time.time()-t_start:.1f}s")
    else:
        K_ign_seed[R0] = None

# ============================================================
# Plotting
# ============================================================
print("\nGenerating figure...")
fig, axes = plt.subplots(2, 3, figsize=(18, 11))
fig.suptitle('Phase V: Explosive Synchronization via Nonlinear Coupling $K_{eff} = K \\cdot R^{\\alpha}$', 
             fontsize=14, fontweight='bold')

colors_alpha = {1.5: 'bo', 2.0: 'rs', 3.0: 'g^'}

# Panel 1: R vs K forward scan (N=512)
ax = axes[0, 0]
for alpha in alpha_list:
    rng = np.random.RandomState(42 + 512)
    omega = rng.uniform(-1, 1, 512)
    K_grid = np.arange(0.3, 6.01, 0.05)
    R_grid = np.zeros(len(K_grid))
    for ik, K in enumerate(K_grid):
        theta0 = rng.uniform(-np.pi, np.pi, 512)
        R_mean, _ = simulate_R(theta0, omega, K, alpha, dt, 300, 100)
        R_grid[ik] = R_mean
    ax.plot(K_grid, R_grid, colors_alpha[alpha] + '-', ms=3, lw=2, label=f'α={alpha}')
ax.set_xlabel('K')
ax.set_ylabel('R')
ax.set_title('E1: Forward Scan R vs K (N=512)')
ax.legend(fontsize=8)

# Panel 2: K_ign vs N
ax = axes[0, 1]
for alpha in alpha_list:
    Ns = sorted(results[alpha]['K_ign'].keys())
    Ks = [results[alpha]['K_ign'][n] for n in Ns if results[alpha]['K_ign'][n] is not None]
    Ns_valid = [n for n in Ns if results[alpha]['K_ign'][n] is not None]
    if Ns_valid:
        ax.loglog(Ns_valid, Ks, colors_alpha[alpha] + '-', ms=8, lw=2, label=f'α={alpha}')
        if len(Ns_valid) >= 2:
            log_N = np.log(Ns_valid)
            log_K = np.log(Ks)
            nu = np.polyfit(log_N, log_K, 1)[0]
            N_fit = np.logspace(np.log10(min(Ns_valid)), np.log10(max(Ns_valid)), 50)
            K_pred = np.exp(np.polyval(np.polyfit(log_N, log_K, 1), np.log(N_fit)))
            ax.loglog(N_fit, K_pred, '--', color=colors_alpha[alpha][0], alpha=0.4, lw=2, label=f'∝ N^{nu:.3f}')
for alpha in alpha_list:
    ax.axhline(K_b_analytic[alpha], ls=':', color=colors_alpha[alpha][0], alpha=0.5)
ax.set_xlabel('N')
ax.set_ylabel('K_ign')
ax.set_title('E1: Ignition Threshold Scaling')
ax.legend(fontsize=7)

# Panel 3: Hysteresis width
ax = axes[0, 2]
for alpha in alpha_list:
    Ns = sorted(results[alpha]['hysteresis'].keys())
    dKs = [results[alpha]['hysteresis'][n] for n in Ns if results[alpha]['hysteresis'][n] is not None]
    Ns_valid = [n for n in Ns if results[alpha]['hysteresis'][n] is not None]
    if Ns_valid:
        ax.loglog(Ns_valid, dKs, colors_alpha[alpha] + '-', ms=8, lw=2, label=f'α={alpha}')
ax.set_xlabel('N')
ax.set_ylabel(r'$\Delta K = K_{ign} - K_b$')
ax.set_title('E3: Hysteresis Loop Width')
ax.legend(fontsize=8)

# Panel 4: Self-consistency curves
ax = axes[1, 0]
for alpha in alpha_list:
    R_sc, K_sc = sc_curves[alpha]
    valid = np.isfinite(K_sc) & (R_sc > 0)
    ax.plot(K_sc[valid], R_sc[valid], colors_alpha[alpha] + '-', lw=2, label=f'α={alpha}')
    ax.axvline(K_b_analytic[alpha], ls=':', color=colors_alpha[alpha][0], alpha=0.6)
ax.set_xlabel('K')
ax.set_ylabel('R')
ax.set_title('E4: Self-Consistency Curves (Analytical)')
ax.legend(fontsize=8)

# Panel 5: Critical slowing down
ax = axes[1, 1]
K_valid_csd = [k for k in K_near_b if tau_relax.get(k) is not None and tau_relax[k] is not None and np.isfinite(tau_relax[k])]
tau_valid_csd = [tau_relax[k] for k in K_valid_csd]
if K_valid_csd:
    ax.plot(K_valid_csd, tau_valid_csd, 'ko-', ms=8, lw=2)
    ax.axvline(K_b_csd, ls=':', color='red', lw=2, label=f'K_b={K_b_csd:.3f}')
ax.set_xlabel('K')
ax.set_ylabel(r'$\tau_{relax}$')
ax.set_title(f'E5: Critical Slowing Down (N={N_csd}, α={alpha_csd})')
ax.legend(fontsize=8)

# Panel 6: Seeded ignition
ax = axes[1, 2]
R0_valid = [r for r in sorted(K_ign_seed.keys()) if K_ign_seed[r] is not None]
K_valid_seed = [K_ign_seed[r] for r in R0_valid]
if R0_valid:
    ax.semilogy(R0_valid, K_valid_seed, 'rs-', ms=8, lw=2)
    if len(R0_valid) >= 2:
        log_R0 = np.log(R0_valid)
        log_Ks = np.log(K_valid_seed)
        gamma = np.polyfit(log_R0, log_Ks, 1)[0]
        R0_fit = np.logspace(np.log10(min(R0_valid)), np.log10(max(R0_valid)), 50)
        K_pred2 = np.exp(np.polyval(np.polyfit(log_R0, log_Ks, 1), np.log(R0_fit)))
        ax.semilogy(R0_fit, K_pred2, 'r--', alpha=0.4, lw=2, label=f'∝ R₀^{gamma:.3f}')
ax.set_xlabel(r'$R_0$ (seeded coherent fraction)')
ax.set_ylabel('K_ign')
ax.set_title('E6: Nucleation Barrier')
ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig('kuramoto_explosive_fss_phase5.png', dpi=150, bbox_inches='tight')
print("Saved: kuramoto_explosive_fss_phase5.png")

# Save summary JSON
summary = {
    "phase": "V_nonlinear_coupling",
    "mechanism": "K_eff = K * R^alpha (sigmoidal/nonlinear coupling)",
    "alpha_list": alpha_list,
    "N_list": N_list,
    "dt": dt,
    "n_relax": n_relax,
    "n_measure": n_measure,
    "K_b_analytic": {str(a): v for a, v in K_b_analytic.items()},
    "results": {
        str(a): {
            "K_ign": {str(n): v for n, v in results[a]['K_ign'].items()},
            "K_b": {str(n): v for n, v in results[a]['K_b'].items()},
            "hysteresis": {str(n): v for n, v in results[a]['hysteresis'].items()},
        } for a in alpha_list
    },
    "tau_relax": {f"{k:.3f}": v for k, v in tau_relax.items()},
    "K_ign_seed": {str(k): v for k, v in K_ign_seed.items()},
    "K_b_csd": K_b_csd,
    "N_csd": N_csd,
    "alpha_csd": alpha_csd,
}
with open('kuramoto_explosive_phase5_summary.json', 'w') as f:
    json.dump(summary, f, indent=2)
print("Saved: kuramoto_explosive_phase5_summary.json")
print(f"\nPhase V complete. Elapsed: {time.time()-t_start:.1f}s")