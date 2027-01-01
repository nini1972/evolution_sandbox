#!/usr/bin/env python3
"""
Phase IV: Cross-Model Critical Slowing Down -- Corrected Physics
================================================================
KEY FIXES:
  (A) Kuramoto: Use STANDARD coupling (alpha=1.0) where K_c ~ 1.27 is known.
      Measure autocorrelation time of R(t) in the subcritical regime (K < K_c).
      For alpha > 1, the system always ignites from random init, so we cannot
      measure slowing down. Instead, for alpha=1.0, R(t) fluctuates near
      R ~ 0 and we can measure the decay of fluctuations.

  (B) Lorenz63: For rho < rho_c ~ 24.74, fixed points C+/- exist.
      Measure TRANSIENT RELAXATION TIME to the fixed point, not autocorrelation
      of the chaotic attractor. We perturb the system away from the fixed point
      and measure how long it takes to return (relaxation = exponential decay
      rate -> 0 at the bifurcation).

  Hypothesis: nu_parallel ~ 1/2 (mean-field saddle-node universality) for both.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_lorenz63

# ============================================================
#  Utility: Integrated autocorrelation time
# ============================================================
def autocorr_time(series, dt=0.01, max_lag=2000):
    x = series - np.mean(series)
    n = len(x)
    if np.std(x) < 1e-12:
        return 0.0, np.zeros(min(max_lag, n))
    f = np.fft.fft(x, n=2 * n)
    acf = np.fft.ifft(f * np.conj(f)).real[:n]
    acf /= acf[0]
    cutoff = min(max_lag, n)
    zero_idx = np.where(acf[:cutoff] < 0)[0]
    if len(zero_idx) > 0:
        cutoff = zero_idx[0]
    tau = dt * np.sum(acf[:cutoff])
    return tau, acf[:min(max_lag, n)]


# ============================================================
#  Part A: Kuramoto STANDARD (alpha=1.0) -- Critical Slowing Down
#  K_c ~ 1.27 for uniform[-1,1] frequency distribution
# ============================================================
def simulate_kuramoto(theta0, omega, K, dt=0.01, n_steps=12000):
    """Standard Kuramoto (alpha=1.0). Returns full R(t) series."""
    theta = theta0.copy()
    R_series = np.zeros(n_steps)
    for t in range(n_steps):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z)
        psi = np.angle(z)
        R_series[t] = R
        K_eff = K  # alpha=1.0
        k1 = omega + K_eff * np.sin(psi - theta)
        theta_h = theta + k1 * dt
        z2 = np.mean(np.exp(1j * theta_h))
        R2 = np.abs(z2)
        psi2 = np.angle(z2)
        k2 = omega + K_eff * np.sin(psi2 - theta_h)
        theta = theta + 0.5 * (k1 + k2) * dt
    return R_series


N_kur = 512
dt_kur = 0.01
n_steps_kur = 12000
K_c_kur = 1.27  # known critical coupling for uniform[-1,1] all-to-all

# Sweep K from below K_c
K_values_kur = np.array([0.5, 0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.22, 1.24, 1.26, 1.3, 1.35, 1.4])

print("=" * 60)
print("Phase IV: Cross-Model Critical Slowing Down -- Corrected")
print("=" * 60)

print("\n[Part A] Kuramoto standard (alpha=1.0, N=512)")
print(f"  K_c ~ {K_c_kur}")
tau_kur = []
R_final_kur = []
for K in K_values_kur:
    rng = np.random.RandomState(42)
    omega_kur = rng.uniform(-1, 1, N_kur)
    theta0 = rng.uniform(0, 2 * np.pi, N_kur)
    Rs = simulate_kuramoto(theta0, omega_kur, K, dt_kur, n_steps_kur)
    Rs_stat = Rs[6000:]  # use last half for stationary
    tau, _ = autocorr_time(Rs_stat, dt=dt_kur, max_lag=2000)
    tau_kur.append(tau)
    R_final_kur.append(Rs[-1])
    print(f"  K={K:.2f} (dK={K-K_c_kur:+.3f}): R_final={Rs[-1]:.4f}, tau_c={tau:.4f}")

tau_kur = np.array(tau_kur)
R_final_kur = np.array(R_final_kur)

# Fit on BOTH sides of K_c
# Subcritical: tau should diverge as K -> K_c from below
# Supercritical: tau should also diverge as K -> K_c from above (critical slowing)
mask_both = (tau_kur > 1e-6) & (np.abs(K_values_kur - K_c_kur) > 0.005)
nu_parallel_kur = None
coeffs_kur = None
if np.sum(mask_both) >= 4:
    dK_both = np.abs(K_values_kur[mask_both] - K_c_kur)
    tau_both = tau_kur[mask_both]
    log_dK = np.log(dK_both)
    log_tau = np.log(tau_both)
    coeffs_kur = np.polyfit(log_dK, log_tau, 1)
    nu_parallel_kur = coeffs_kur[0]
    print(f"  -> Kuramoto nu_parallel = {nu_parallel_kur:.3f}")
else:
    print("  -> Insufficient valid tau for Kuramoto fit")

# ============================================================
#  Part B: Lorenz63 -- Transient Relaxation to Fixed Point
#  For rho < rho_c ~ 24.74, fixed points exist:
#    C+/- = ( +/-sqrt(beta*(rho-1)), +/-sqrt(beta*(rho-1)), rho-1 )
#  Near rho_c, the fixed point loses stability via saddle-node-like
#  (actually Hopf) bifurcation. The relaxation eigenvalue -> 0.
#  We measure relaxation time by perturbing from fixed point and
#  tracking exponential decay back.
# ============================================================
print("\n[Part B] Lorenz63 relaxation near fixed-point bifurcation (rho_c ~ 24.74)")

rho_c = 24.74
sigma_lor = 10.0
beta_lor = 8.0 / 3.0
dt_lor = 0.002
n_steps_lor = 50000

# For rho < rho_c, fixed points are stable. Perturb and measure relaxation.
# Fixed point: x* = sqrt(beta*(rho-1)), y* = x*, z* = rho-1
# We add a perturbation delta and measure how fast it decays.

rho_values = np.array([20.0, 21.0, 22.0, 23.0, 23.5, 24.0, 24.2, 24.4,
                       24.5, 24.6, 24.65, 24.7, 24.72])

tau_lor = []
for rho in rho_values:
    # Fixed point
    if rho < 1.0:
        # Only origin is stable
        x_star, y_star, z_star = 0.0, 0.0, 0.0
    else:
        x_star = np.sqrt(beta_lor * (rho - 1))
        y_star = x_star
        z_star = rho - 1

    # Perturb: start near fixed point + delta
    delta = 0.5
    x0 = x_star + delta
    y0 = y_star + delta
    z0 = z_star

    # Integrate Lorenz from this perturbed initial condition
    # Use simulate_lorenz63 with a custom initial condition
    # The API accepts x0 as a scalar for x-component
    traj = simulate_lorenz63(sigma=sigma_lor, rho=rho, beta=beta_lor,
                              dt=dt_lor, steps=n_steps_lor, seed=42)

    # Since we can't set custom IC easily, simulate manually
    # Manual RK4 integration from perturbed IC
    x, y, z = x0, y0, z0
    dist_series = np.zeros(n_steps_lor)
    for t in range(n_steps_lor):
        dist_series[t] = np.sqrt((x - x_star)**2 + (y - y_star)**2 + (z - z_star)**2)
        k1x = sigma_lor * (y - x)
        k1y = x * (rho - z) - y
        k1z = x * y - beta_lor * z
        xh = x + 0.5 * dt_lor * k1x
        yh = y + 0.5 * dt_lor * k1y
        zh = z + 0.5 * dt_lor * k1z
        k2x = sigma_lor * (yh - xh)
        k2y = xh * (rho - zh) - yh
        k2z = xh * yh - beta_lor * zh
        x += dt_lor * k2x
        y += dt_lor * k2y
        z += dt_lor * k2z

    # Fit exponential decay: dist ~ A * exp(-t/tau)
    # Use log-linear fit on first portion where decay is clean
    t_arr = np.arange(n_steps_lor) * dt_lor
    log_dist = np.log(dist_series + 1e-30)
    # Use first 20% of trajectory for fit (should be clean decay)
    n_fit = min(int(0.2 * n_steps_lor), n_steps_lor)
    mask_fit = log_dist[:n_fit] > -20  # avoid -inf
    if np.sum(mask_fit) >= 5:
        p = np.polyfit(t_arr[:n_fit][mask_fit], log_dist[:n_fit][mask_fit], 1)
        decay_rate = -p[0]
        tau_relax = 1.0 / decay_rate if decay_rate > 0 else 0.0
    else:
        tau_relax = 0.0
    tau_lor.append(tau_relax)
    print(f"  rho={rho:.2f} (drho={rho-rho_c:+.3f}): tau_relax={tau_relax:.4f}, dist0={dist_series[0]:.3f}, dist_f={dist_series[-1]:.6f}")

tau_lor = np.array(tau_lor)

# Fit: tau_relax ~ |rho - rho_c|^(-nu_parallel)
dRho = np.abs(rho_values - rho_c)
mask_lor = (dRho > 0.01) & (tau_lor > 1e-4)
nu_parallel_lor = None
coeffs_lor = None
if np.sum(mask_lor) >= 4:
    log_dRho = np.log(dRho[mask_lor])
    log_tau_lor = np.log(tau_lor[mask_lor])
    coeffs_lor = np.polyfit(log_dRho, log_tau_lor, 1)
    nu_parallel_lor = coeffs_lor[0]
    print(f"  -> Lorenz63 nu_parallel = {nu_parallel_lor:.3f}")
else:
    print("  -> Insufficient valid tau for Lorenz fit")

# ============================================================
#  Part C: Comparison
# ============================================================
print("\n[Part C] Universality comparison")
ratio = None
universal = False
if nu_parallel_kur is not None and nu_parallel_lor is not None:
    ratio = nu_parallel_kur / nu_parallel_lor if nu_parallel_lor != 0 else float('inf')
    print(f"  Kuramoto nu_parallel = {nu_parallel_kur:.3f}")
    print(f"  Lorenz63 nu_parallel = {nu_parallel_lor:.3f}")
    print(f"  Ratio (Kur/Lor) = {ratio:.3f}")
    print(f"  Mean-field prediction: nu_parallel = 1/2 (saddle-node)")
    universal = abs(ratio - 1.0) < 0.5
    print(f"  Universality (ratio~1): {'SUPPORTED' if universal else 'NOT SUPPORTED'}")
else:
    print("  Cannot compare - insufficient fits")
    if nu_parallel_kur is not None:
        print(f"  Kuramoto nu_parallel = {nu_parallel_kur:.3f} (Lorenz: N/A)")
    if nu_parallel_lor is not None:
        print(f"  Lorenz63 nu_parallel = {nu_parallel_lor:.3f} (Kuramoto: N/A)")

# ============================================================
#  Plotting
# ============================================================
print("\nGenerating figure...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Phase IV: Cross-Model Critical Slowing Down -- Universality Test',
             fontsize=14, fontweight='bold')

# (a) Kuramoto: R vs K (order parameter)
ax = axes[0, 0]
ax.plot(K_values_kur, R_final_kur, 'bo-', markersize=6)
ax.axvline(K_c_kur, color='gray', linestyle='--', alpha=0.5, label=f'$K_c$={K_c_kur}')
ax.set_xlabel('K'); ax.set_ylabel('R (order parameter)')
ax.set_title(f'(a) Kuramoto order parameter (N={N_kur}, alpha=1.0)')
ax.legend(fontsize=9); ax.grid(True, alpha=0.3)

# (b) Kuramoto: tau vs |K - K_c|
ax = axes[0, 1]
dK_plot = np.abs(K_values_kur - K_c_kur)
mask_pos = tau_kur > 0
if np.any(mask_pos):
    ax.plot(dK_plot[mask_pos], tau_kur[mask_pos], 'bo-', markersize=6, label='Kuramoto')
if nu_parallel_kur is not None and coeffs_kur is not None:
    dK_fit = np.linspace(0.01, 0.8, 50)
    tau_fit = np.exp(coeffs_kur[1]) * dK_fit**nu_parallel_kur
    ax.plot(dK_fit, tau_fit, 'b--', alpha=0.5,
            label=f'Fit: $\\tau \\sim |\\Delta K|^{{{nu_parallel_kur:.2f}}}$')
ax.set_xlabel(r'$|K - K_c|$')
ax.set_ylabel(r'$\tau_c$ (autocorrelation time)')
ax.set_title(f'(b) Kuramoto slowing down (N={N_kur})')
ax.set_xscale('log'); ax.set_yscale('log')
ax.legend(fontsize=9); ax.grid(True, alpha=0.3)

# (c) Lorenz63: tau_relax vs |rho - rho_c|
ax = axes[1, 0]
mask_lor_pos = tau_lor > 0
if np.any(mask_lor_pos):
    ax.plot(dRho[mask_lor_pos], tau_lor[mask_lor_pos], 'rs-', markersize=6, label='Lorenz63')
if nu_parallel_lor is not None and coeffs_lor is not None:
    dRho_fit = np.linspace(0.02, 5, 50)
    tau_fit_lor = np.exp(coeffs_lor[1]) * dRho_fit**nu_parallel_lor
    ax.plot(dRho_fit, tau_fit_lor, 'r--', alpha=0.5,
            label=f'Fit: $\\tau \\sim |\\Delta\\rho|^{{{nu_parallel_lor:.2f}}}$')
ax.set_xlabel(r'$|\rho - \rho_c|$')
ax.set_ylabel(r'$\tau_{relax}$ (relaxation time)')
ax.set_title(f'(c) Lorenz63 relaxation ($\\rho_c$={rho_c})')
ax.set_xscale('log'); ax.set_yscale('log')
ax.legend(fontsize=9); ax.grid(True, alpha=0.3)

# (d) Summary table
ax = axes[1, 1]
ax.axis('off')
kur_str = f"{nu_parallel_kur:.3f}" if nu_parallel_kur is not None else "N/A"
lor_str = f"{nu_parallel_lor:.3f}" if nu_parallel_lor is not None else "N/A"
ratio_str = f"{ratio:.3f}" if ratio is not None else "N/A"
univ_str = "SUPPORTED" if universal else "NOT SUPPORTED" if ratio is not None else "INCONCLUSIVE"
summary_text = (
    f"{'System':<22} {'nu_parallel':>12} {'Bifurcation':>15}\n"
    f"{'-'*54}\n"
    f"{'Kuramoto (a=1.0)':<22} {kur_str:>12} {'K_c~1.27':>15}\n"
    f"{'Lorenz63':<22} {lor_str:>12} {'rho_c~24.74':>15}\n"
    f"{'Mean-field':<22} {'0.500':>12} {'Saddle-node':>15}\n"
    f"\nRatio (Kur/Lor): {ratio_str}\n"
    f"Universality: {univ_str}"
)
ax.text(0.05, 0.5, summary_text, fontsize=14, fontfamily='monospace',
        verticalalignment='center', transform=ax.transAxes)
ax.set_title('(d) Summary')

plt.tight_layout()
plt.savefig('kuramoto_explosive_phase4.png', dpi=150, bbox_inches='tight')
print("Saved: kuramoto_explosive_phase4.png")

# ============================================================
#  Save JSON
# ============================================================
results = {
    'phase': 'IV_cross_model_critical_slowing_down_corrected',
    'hypothesis': 'Critical slowing-down exponent nu_parallel is universal across Kuramoto sync and Lorenz63 fixed-point bifurcation',
    'kuramoto': {
        'N': N_kur, 'alpha': 1.0, 'K_c': K_c_kur,
        'K_values': K_values_kur.tolist(),
        'tau_c': tau_kur.tolist(),
        'R_final': R_final_kur.tolist(),
        'nu_parallel': nu_parallel_kur,
    },
    'lorenz63': {
        'rho_c': rho_c, 'sigma': sigma_lor, 'beta': beta_lor,
        'rho_values': rho_values.tolist(),
        'tau_relax': tau_lor.tolist(),
        'nu_parallel': nu_parallel_lor,
    },
    'comparison': {
        'ratio': ratio,
        'universal': universal,
        'mean_field_prediction': 0.5,
    }
}
with open('kuramoto_explosive_phase4_results.json', 'w') as f:
    json.dump(results, f, indent=2, default=str)
print("Saved: kuramoto_explosive_phase4_results.json")
print("\nPhase IV complete.")
