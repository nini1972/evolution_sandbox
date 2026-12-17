#!/usr/bin/env python3
"""
Phase VII: Critical Slowing Down Exponent Fitting & Refined α_c Crossover
=========================================================================
Building on Phase VI results:
  - τ(K) capped at 20.0 → need much longer relaxation to capture divergence
  - α_c crossover between 1.0 and 1.1 → need finer scan
  - Nucleation barrier R0c ≈ 0.334, N-independent → need more K values

Experiment 1: Critical slowing down with extended relaxation (5000 steps)
  - K values densely near K_b: np.linspace(0.70, 1.50, 40) 
  - α ∈ {1.0, 1.5, 2.0}, N ∈ {128, 256, 512, 1024}
  - Fit τ ~ |K - K_b|^(-z) to extract z

Experiment 2: Refined α_c crossover
  - α ∈ np.linspace(0.90, 1.15, 26) (fine scan)
  - K = 2.0, N = 512
  - Multiple realizations (20 seeds) for error bars

Experiment 3: Nucleation barrier at multiple K values
  - K ∈ {1.5, 2.0, 3.0, 5.0}, α = 2.0, N = 256
  - R0 scan: np.linspace(0.01, 0.50, 30)
  - Extract R0c(K) scaling
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

def simulate(theta0, omega, K, alpha, dt=0.01, n_relax=300, n_avg=80, return_series=False):
    theta = theta0.copy()
    r_series = []
    for _ in range(n_relax):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z); psi = np.angle(z)
        K_eff = K * R**alpha if R > 1e-10 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        th = theta + k1 * dt
        z2 = np.mean(np.exp(1j * th))
        R2 = np.abs(z2); psi2 = np.angle(z2)
        K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        k2 = omega + K_eff2 * np.sin(psi2 - th)
        theta = theta + 0.5*(k1+k2)*dt
        if return_series:
            r_series.append(R)
    R_vals = []
    for _ in range(n_avg):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z); psi = np.angle(z)
        R_vals.append(R)
        K_eff = K * R**alpha if R > 1e-10 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        th = theta + k1 * dt
        z2 = np.mean(np.exp(1j * th))
        R2 = np.abs(z2); psi2 = np.angle(z2)
        K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        k2 = omega + K_eff2 * np.sin(psi2 - th)
        theta = theta + 0.5*(k1+k2)*dt
    if return_series:
        return np.mean(R_vals), np.array(r_series)
    return np.mean(R_vals)

# ─── Experiment 1: Critical slowing down with extended relaxation ──────────
print("=== Phase VII: Critical Slowing Down (Extended) ===")
K_fine = np.linspace(0.70, 1.50, 40)
alpha_list = [1.0, 1.5, 2.0]
N_list = [128, 256, 512, 1024]
dt = 0.01
n_relax_ext = 5000
n_avg = 200

csd_data = {}
for alpha in alpha_list:
    csd_data[alpha] = {}
    for N in N_list:
        rng = np.random.RandomState(42)
        omega = rng.uniform(-1, 1, N)
        theta0 = rng.uniform(-0.01, 0.01, N)  # synced init
        tau_list = []
        R_steady_list = []
        for K in K_fine:
            R_mean, r_series = simulate(theta0, omega, K, alpha, dt,
                                         n_relax_ext, n_avg, return_series=True)
            # τ = time for R to drop below R_init/e (decay from synced state)
            R_init = r_series[0]
            target = R_init / np.e
            below = np.where(np.array(r_series) < target)[0]
            tau = below[0] * dt if len(below) > 0 else n_relax_ext * dt
            tau_list.append(float(tau))
            R_steady_list.append(float(R_mean))
        csd_data[alpha][N] = {'K': K_fine.tolist(), 'tau': tau_list, 'R_steady': R_steady_list}
        # Fit power law τ ~ |K - K_b|^(-z) using uncapped data
        tau_arr = np.array(tau_list)
        K_arr = K_fine
        # Use only non-capped data points with K > 0.75 (above K_b)
        mask = (tau_arr < n_relax_ext * dt) & (K_arr > 0.75)
        if np.sum(mask) >= 5:
            def power_law(K, K_b, z, A):
                return A * np.abs(K - K_b)**(-z)
            try:
                popt, _ = curve_fit(power_law, K_arr[mask], tau_arr[mask],
                                    p0=[0.7, 1.0, 0.5], maxfev=5000)
                z_fit = popt[1]
                Kb_fit = popt[0]
                csd_data[alpha][N]['z_fit'] = float(z_fit)
                csd_data[alpha][N]['Kb_fit'] = float(Kb_fit)
                print(f"  a={alpha}, N={N}: z={z_fit:.3f}, K_b={Kb_fit:.3f}")
            except Exception as e:
                print(f"  a={alpha}, N={N}: fit failed ({e})")
        else:
            print(f"  a={alpha}, N={N}: insufficient uncapped points ({np.sum(mask)})")

# ─── Experiment 2: Refined α_c crossover ───────────────────────────────────
print("\n=== Phase VII: Refined α_c Crossover ===")
alpha_fine = np.linspace(0.90, 1.15, 26)
N_cross = 512
K_cross = 2.0
n_seeds = 20

crossover_data = []
for alpha in alpha_fine:
    dR_seeds = []
    for seed in range(n_seeds):
        rng = np.random.RandomState(seed * 100 + 42)
        omega = rng.uniform(-1, 1, N_cross)
        # Forward (random init)
        theta_fwd = rng.uniform(0, 2*np.pi, N_cross)
        R_fwd = simulate(theta_fwd, omega, K_cross, alpha, dt, 300, 80)
        # Backward (synced init)
        theta_bwd = rng.uniform(-0.01, 0.01, N_cross)
        R_bwd = simulate(theta_bwd, omega, K_cross, alpha, dt, 300, 80)
        dR_seeds.append(R_bwd - R_fwd)
    dR_mean = np.mean(dR_seeds)
    dR_std = np.std(dR_seeds)
    crossover_data.append({
        'alpha': float(alpha),
        'dR_mean': float(dR_mean),
        'dR_std': float(dR_std),
        'R_fwd_mean': float(np.mean([s for s in dR_seeds]), )
    })
    print(f"  α={alpha:.4f}: dR={dR_mean:.4f} ± {dR_std:.4f}")

# Find α_c: first α where dR > 3σ above zero
for i, d in enumerate(crossover_data):
    if d['dR_mean'] > 3 * d['dR_std'] and d['dR_mean'] > 0.05:
        alpha_c = d['alpha']
        print(f"  → α_c ≈ {alpha_c:.4f} (3σ criterion)")
        break
else:
    alpha_c = 1.0
    print(f"  → α_c not clearly detected, using default {alpha_c}")

# ─── Experiment 3: Nucleation barrier at multiple K values ────────────────
print("\n=== Phase VII: Nucleation Barrier R0c(K) ===")
K_nuc_list = [1.5, 2.0, 3.0, 5.0]
alpha_nuc = 2.0
N_nuc = 256
R0_fine = np.linspace(0.01, 0.50, 30)

nuc_data = {}
for K in K_nuc_list:
    R_final_list = []
    for R0 in R0_fine:
        rng = np.random.RandomState(42)
        omega = rng.uniform(-1, 1, N_nuc)
        theta0 = rng.uniform(0, 2*np.pi, N_nuc)
        n_coh = max(1, int(R0 * N_nuc))
        idx = rng.choice(N_nuc, n_coh, replace=False)
        theta0[idx] = 0.0
        R = simulate(theta0, omega, K, alpha_nuc, dt, 500, 100)
        R_final_list.append(float(R))
    nuc_data[K] = R_final_list
    # Extract R0c: first R0 where R > 0.5
    arr = np.array(R_final_list)
    idx_c = np.where(arr > 0.5)[0]
    R0c = R0_fine[idx_c[0]] if len(idx_c) > 0 else 1.0
    print(f"  K={K}: R0c={R0c:.4f}, R_range=[{min(R_final_list):.3f}, {max(R_final_list):.3f}]")

# ─── Save all results ─────────────────────────────────────────────────────
all_results = {
    'critical_slowing_down': {str(a): {str(n): csd_data[a][n] for n in N_list} for a in alpha_list},
    'K_fine': K_fine.tolist(),
    'alpha_crossover_refined': crossover_data,
    'alpha_c_estimate': float(alpha_c),
    'nucleation_barrier_R0c': {str(k): {'R0': R0_fine.tolist(), 'R_final': nuc_data[k], 'R0c': float(R0_fine[np.where(np.array(nuc_data[k]) > 0.5)[0][0]] if len(np.where(np.array(nuc_data[k]) > 0.5)[0]) > 0 else 1.0)} for k in K_nuc_list},
    'params': {'n_relax_ext': n_relax_ext, 'n_avg': n_avg, 'n_seeds': n_seeds, 'N_cross': N_cross, 'K_cross': K_cross},
}
with open('phase7_results.json', 'w') as f:
    json.dump(all_results, f, indent=2)

# ─── Plotting ─────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
fig.suptitle('Phase VII: Critical Slowing Down Exponent, Refined α_c & Nucleation Barrier', fontsize=14, fontweight='bold')

# (a) τ vs K for α=2.0, different N — log-log
ax = axes[0, 0]
for N in N_list:
    d = csd_data[2.0][N]
    tau_arr = np.array(d['tau'])
    K_arr = np.array(d['K'])
    mask = tau_arr < n_relax_ext * dt
    if np.any(mask):
        ax.loglog(K_arr[mask], tau_arr[mask], 'o-', markersize=3, label=f'N={N}')
ax.set_xlabel('K'); ax.set_ylabel(r'$\tau$')
ax.set_title(r'(a) $\tau$ vs K ($\alpha$=2.0, log-log)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (b) z exponent vs N for different α
ax = axes[0, 1]
for alpha in alpha_list:
    z_list = []
    for N in N_list:
        z_val = csd_data[alpha][N].get('z_fit', np.nan)
        z_list.append(z_val)
    ax.plot(N_list, z_list, '-o', label=f'α={alpha}')
ax.set_xlabel('N'); ax.set_ylabel('z (fitted exponent)')
ax.set_title('(b) Critical slowing exponent z vs N')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (c) τ vs K for different α at N=512
ax = axes[0, 2]
for alpha in alpha_list:
    d = csd_data[alpha][512]
    tau_arr = np.array(d['tau'])
    K_arr = np.array(d['K'])
    mask = tau_arr < n_relax_ext * dt
    if np.any(mask):
        ax.semilogy(K_arr[mask], tau_arr[mask], 'o-', markersize=3, label=f'α={alpha}')
ax.set_xlabel('K'); ax.set_ylabel(r'$\tau$ (semilogy)')
ax.set_title(r'(c) $\tau$ vs K, different $\alpha$ (N=512)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (d) Refined α_c crossover with error bars
ax = axes[1, 0]
alphas = [d['alpha'] for d in crossover_data]
dRs = [d['dR_mean'] for d in crossover_data]
dR_errs = [d['dR_std'] for d in crossover_data]
ax.errorbar(alphas, dRs, yerr=dR_errs, fmt='-o', markersize=4, capsize=2, color='purple')
ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
ax.set_xlabel(r'$\alpha$'); ax.set_ylabel(r'$\Delta R = R_{bwd} - R_{fwd}$')
ax.set_title(f'(d) Refined crossover (N={N_cross}, K={K_cross}, {n_seeds} seeds)')
ax.grid(True, alpha=0.3)

# (e) R0c vs K (nucleation barrier scaling with K)
ax = axes[1, 1]
K_vals = K_nuc_list
R0c_vals = [all_results['nucleation_barrier_R0c'][str(k)]['R0c'] for k in K_vals]
ax.plot(K_vals, R0c_vals, '-D', markersize=8, color='red')
ax.set_xlabel('K'); ax.set_ylabel(r'$R_{0c}$ (critical cluster fraction)')
ax.set_title(f'(e) Nucleation barrier $R_{{0c}}$(K) (α={alpha_nuc}, N={N_nuc})')
ax.grid(True, alpha=0.3)

# (f) R_final vs R0 for different K
ax = axes[1, 2]
for K in K_nuc_list:
    d = all_results['nucleation_barrier_R0c'][str(K)]
    ax.plot(d['R0'], d['R_final'], '-o', markersize=3, label=f'K={K}')
ax.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)
ax.set_xlabel(r'$R_0$ (seed fraction)'); ax.set_ylabel(r'$R_{final}$')
ax.set_title(f'(f) Nucleation curves (α={alpha_nuc}, N={N_nuc})')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('phase7_diagnostics.png', dpi=150, bbox_inches='tight')
print("\nSaved: phase7_diagnostics.png, phase7_results.json")
print("Phase VII complete.")