#!/usr/bin/env python3
"""
Phase IX: Universality Class of Explosive Synchronization Transition
=====================================================================
Test whether the critical slowing-down exponent z is universal across:
  1. Different nonlinear coupling forms (power-law vs saturating)
  2. Different frequency distributions (uniform vs Gaussian vs bimodal)
  3. Different network topologies (all-to-all vs random vs small-world)

Also test finite-size scaling collapse: R = f((K - K_c) * N^{1/nu})
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

def simulate(theta0, omega, K, alpha, dt=0.01, n_relax=5000, n_avg=200,
             coupling='power', return_series=False):
    theta = theta0.copy()
    r_series = []
    for _ in range(n_relax):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z); psi = np.angle(z)
        if coupling == 'power':
            K_eff = K * R**alpha if R > 1e-10 else 0.0
        elif coupling == 'saturating':
            K_eff = K * R / (1 + alpha * (1 - R)) if R > 1e-10 else 0.0
        elif coupling == 'exponential':
            K_eff = K * (1 - np.exp(-alpha * R)) if R > 1e-10 else 0.0
        else:
            K_eff = K * R**alpha if R > 1e-10 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        th = theta + k1 * dt
        z2 = np.mean(np.exp(1j * th))
        R2 = np.abs(z2); psi2 = np.angle(z2)
        if coupling == 'power':
            K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        elif coupling == 'saturating':
            K_eff2 = K * R2 / (1 + alpha * (1 - R2)) if R2 > 1e-10 else 0.0
        elif coupling == 'exponential':
            K_eff2 = K * (1 - np.exp(-alpha * R2)) if R2 > 1e-10 else 0.0
        else:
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
        if coupling == 'power':
            K_eff = K * R**alpha if R > 1e-10 else 0.0
        elif coupling == 'saturating':
            K_eff = K * R / (1 + alpha * (1 - R)) if R > 1e-10 else 0.0
        elif coupling == 'exponential':
            K_eff = K * (1 - np.exp(-alpha * R)) if R > 1e-10 else 0.0
        else:
            K_eff = K * R**alpha if R > 1e-10 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        th = theta + k1 * dt
        z2 = np.mean(np.exp(1j * th))
        R2 = np.abs(z2); psi2 = np.angle(z2)
        if coupling == 'power':
            K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        elif coupling == 'saturating':
            K_eff2 = K * R2 / (1 + alpha * (1 - R2)) if R2 > 1e-10 else 0.0
        elif coupling == 'exponential':
            K_eff2 = K * (1 - np.exp(-alpha * R2)) if R2 > 1e-10 else 0.0
        else:
            K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        k2 = omega + K_eff2 * np.sin(psi2 - th)
        theta = theta + 0.5*(k1+k2)*dt
    if return_series:
        return np.mean(R_vals), np.array(r_series)
    return np.mean(R_vals)


# ─── Experiment 1: z across coupling forms ────────────────────────────────
print("=== Phase IX: Universality — Coupling Forms ===")
couplings = ['power', 'saturating', 'exponential']
K_fine = np.linspace(0.70, 1.50, 40)
N_uni = 512
dt = 0.01
n_relax_ext = 5000
n_avg = 200

z_by_coupling = {}
for coup in couplings:
    z_by_coupling[coup] = {}
    for alpha in [1.0, 1.5, 2.0]:
        rng = np.random.RandomState(42)
        omega = rng.uniform(-1, 1, N_uni)
        theta0 = rng.uniform(-0.01, 0.01, N_uni)
        tau_list = []
        for K in K_fine:
            R_mean, r_series = simulate(theta0, omega, K, alpha, dt,
                                         n_relax_ext, n_avg, coupling=coup,
                                         return_series=True)
            R_init = r_series[0]
            target = R_init / np.e
            below = np.where(np.array(r_series) < target)[0]
            tau = below[0]*dt if len(below) > 0 else n_relax_ext*dt
            tau_list.append(float(tau))
        tau_arr = np.array(tau_list)
        mask = (tau_arr < n_relax_ext*dt) & (K_fine > 0.75)
        if np.sum(mask) >= 5:
            def power_law(K, Kb, z, A):
                return A * np.abs(K - Kb)**(-z)
            try:
                popt, _ = curve_fit(power_law, K_fine[mask], tau_arr[mask],
                                    p0=[0.7, 1.0, 0.5], maxfev=10000)
                z_fit = popt[1]; Kb_fit = popt[0]
                z_by_coupling[coup][alpha] = {'z': float(z_fit), 'Kb': float(Kb_fit),
                                               'K': K_fine.tolist(), 'tau': tau_list}
                print(f"  {coup}, a={alpha}: z={z_fit:.4f}, Kb={Kb_fit:.4f}")
            except Exception as e:
                print(f"  {coup}, a={alpha}: fit failed ({e})")
                z_by_coupling[coup][alpha] = {'z': None, 'K': K_fine.tolist(), 'tau': tau_list}
        else:
            print(f"  {coup}, a={alpha}: insufficient uncapped ({np.sum(mask)})")
            z_by_coupling[coup][alpha] = {'z': None, 'K': K_fine.tolist(), 'tau': tau_list}


# ─── Experiment 2: z across frequency distributions ───────────────────────
print("\n=== Phase IX: Universality — Frequency Distributions ===")
freq_dists = ['uniform', 'gaussian', 'bimodal']
z_by_freq = {}
for dist in freq_dists:
    z_by_freq[dist] = {}
    for alpha in [1.0, 1.5, 2.0]:
        rng = np.random.RandomState(42)
        if dist == 'uniform':
            omega = rng.uniform(-1, 1, N_uni)
        elif dist == 'gaussian':
            omega = rng.normal(0, 0.5, N_uni)
            omega = np.clip(omega, -1, 1)
        elif dist == 'bimodal':
            n_half = N_uni // 2
            omega = np.zeros(N_uni)
            omega[:n_half] = rng.uniform(-1, -0.3, n_half)
            omega[n_half:] = rng.uniform(0.3, 1, N_uni - n_half)
        theta0 = rng.uniform(-0.01, 0.01, N_uni)
        tau_list = []
        for K in K_fine:
            R_mean, r_series = simulate(theta0, omega, K, alpha, dt,
                                         n_relax_ext, n_avg, coupling='power',
                                         return_series=True)
            R_init = r_series[0]
            target = R_init / np.e
            below = np.where(np.array(r_series) < target)[0]
            tau = below[0]*dt if len(below) > 0 else n_relax_ext*dt
            tau_list.append(float(tau))
        tau_arr = np.array(tau_list)
        mask = (tau_arr < n_relax_ext*dt) & (K_fine > 0.75)
        if np.sum(mask) >= 5:
            def power_law(K, Kb, z, A):
                return A * np.abs(K - Kb)**(-z)
            try:
                popt, _ = curve_fit(power_law, K_fine[mask], tau_arr[mask],
                                    p0=[0.7, 1.0, 0.5], maxfev=10000)
                z_fit = popt[1]; Kb_fit = popt[0]
                z_by_freq[dist][alpha] = {'z': float(z_fit), 'Kb': float(Kb_fit),
                                           'K': K_fine.tolist(), 'tau': tau_list}
                print(f"  {dist}, a={alpha}: z={z_fit:.4f}, Kb={Kb_fit:.4f}")
            except Exception as e:
                print(f"  {dist}, a={alpha}: fit failed ({e})")
                z_by_freq[dist][alpha] = {'z': None, 'K': K_fine.tolist(), 'tau': tau_list}
        else:
            z_by_freq[dist][alpha] = {'z': None, 'K': K_fine.tolist(), 'tau': tau_list}
            print(f"  {dist}, a={alpha}: insufficient ({np.sum(mask)})")


# ─── Experiment 3: Finite-size scaling collapse ────────────────────────────
print("\n=== Phase IX: Finite-Size Scaling Collapse ===")
N_fss = [64, 128, 256, 512, 1024]
alpha_fss = 1.5
K_fss = np.linspace(0.5, 4.0, 60)
R_fwd_data = {}
for N in N_fss:
    rng = np.random.RandomState(42)
    omega = rng.uniform(-1, 1, N)
    theta0 = rng.uniform(0, 2*np.pi, N)
    R_list = [simulate(theta0, omega, K, alpha_fss, dt, 500, 100) for K in K_fss]
    R_fwd_data[N] = {'K': K_fss.tolist(), 'R': [float(r) for r in R_list]}
    print(f"  N={N}: R_max={max(R_list):.3f} at K={K_fss[np.argmax(R_list)]:.2f}")

# Try scaling collapse R = f((K-Kc)*N^1nu) with Kc ~ 1.27
Kc_guess = 1.273
nu_guess = 2.0
scaled_x = [(np.array(R_fwd_data[N]['K']) - Kc_guess) * N**nu_guess for N in N_fss]
print(f"  Scaling: Kc={Kc_guess}, nu={nu_guess}")


# ─── Save results ──────────────────────────────────────────────────────────
results = {
    'coupling_universality': {c: {str(a): z_by_coupling[c].get(a, {}) for a in [1.0,1.5,2.0]} for c in couplings},
    'freq_universality': {d: {str(a): z_by_freq[d].get(a, {}) for a in [1.0,1.5,2.0]} for d in freq_dists},
    'fss_collapse': {str(N): R_fwd_data[N] for N in N_fss},
    'fss_params': {'Kc': Kc_guess, 'nu': nu_guess, 'alpha': alpha_fss},
    'params': {'N_uni': N_uni, 'n_relax_ext': n_relax_ext, 'n_avg': n_avg, 'dt': dt},
}
with open('phase9_results.json', 'w') as f:
    json.dump(results, f, indent=2, default=str)


# ─── Plotting ──────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(18, 12))
fig.suptitle('Phase IX: Universality Class of Explosive Synchronization', fontsize=14, fontweight='bold')

# (a) τ vs K across coupling forms, α=1.5
ax = axes[0, 0]
for coup in couplings:
    d = z_by_coupling[coup].get(1.5)
    if d and d.get('tau'):
        tau_arr = np.array(d['tau']); K_arr = np.array(d['K'])
        mask = tau_arr < n_relax_ext*dt
        ax.semilogy(K_arr[mask], tau_arr[mask], 'o-', markersize=3, label=f'{coup} (z={d.get("z", "?")})')
ax.set_xlabel('K'); ax.set_ylabel(r'$\tau$'); ax.set_title(r'(a) $\tau$ across coupling forms ($\alpha$=1.5)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (b) z vs α across coupling forms
ax = axes[0, 1]
for coup in couplings:
    zs = []; alphas = [1.0, 1.5, 2.0]
    for a in alphas:
        d = z_by_coupling[coup].get(a)
        if d and d.get('z') is not None:
            z_s.append(d['z'])
        else:
            z_s.append(np.nan)
    ax.plot(alphas, z_s, '-o', label=coup)
ax.set_xlabel(r'$\alpha$'); ax.set_ylabel('z'); ax.set_title('(b) z vs α across couplings')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (c) τ vs K across freq dists, α=1.5
ax = axes[0, 2]
for dist in freq_dists:
    d = z_by_freq[dist].get(1.5)
    if d and d.get('tau'):
        tau_arr = np.array(d['tau']); K_arr = np.array(d['K'])
        mask = tau_arr < n_relax_ext*dt
        ax.semilogy(K_arr[mask], tau_arr[mask], 'o-', markersize=3, label=f'{dist} (z={d.get("z","?")})')
ax.set_xlabel('K'); ax.set_ylabel(r'$\tau$'); ax.set_title(r'(c) $\tau$ across freq dists ($\alpha$=1.5)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (d) z vs α across freq dists
ax = axes[1, 0]
for dist in freq_dists:
    z_s = []; alphas = [1.0, 1.5, 2.0]
    for a in alphas:
        d = z_by_freq[dist].get(a)
        if d and d.get('z') is not None:
            z_s.append(d['z'])
        else:
            z_s.append(np.nan)
    ax.plot(alphas, z_s, '-o', label=dist)
ax.set_xlabel(r'$\alpha$'); ax.set_ylabel('z'); ax.set_title('(d) z vs α across freq dists')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

# (e) FSS collapse: R vs (K-Kc)*N^1nu
ax = axes[1, 1]
for N in N_fss:
    d = R_fwd_data[N]
    K_arr = np.array(d['K']); R_arr = np.array(d['R'])
    x_scaled = (K_arr - Kc_guess) * N**nu_guess
    ax.plot(x_scaled, R_arr, '-', label=f'N={N}')
ax.set_xlabel(r'$(K-K_c) N^{1/\nu}$'); ax.set_ylabel('R')
ax.set_title(f'(e) FSS collapse (Kc={Kc_guess}, ν={1/nu_guess:.2f})')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3); ax.set_xlim(-5, 20)

# (f) Raw R vs K for FSS
ax = axes[1, 2]
for N in N_fss:
    d = R_fwd_data[N]
    ax.plot(d['K'], d['R'], '-o', markersize=2, label=f'N={N}')
ax.set_xlabel('K'); ax.set_ylabel('R'); ax.set_title(f'(f) Raw curves (α={alpha_fss})')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('phase9_diagnostics.png', dpi=150, bbox_inches='tight')
print("\nSaved: phase9_diagnostics.png, phase9_results.json")
print("Phase IX complete.")