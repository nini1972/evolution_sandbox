#!/usr/bin/env python3
"""
Phase IV: Cross-Model Critical Slowing Down — Universality Test
================================================================
Hypothesis: The critical slowing-down exponent ν_∥ (parallel correlation
time divergence τ ~ |μ - μ_c|^{-ν_∥}) is universal across:
  (A) Kuramoto explosive sync (K_eff = K R^α, saddle-node ignition)
  (B) Lorenz63 saddle-node bifurcation at ρ_c ≈ 24.74

We measure autocorrelation time τ_c as a function of distance from the
bifurcation point for both systems and fit power laws.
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
    """Compute integrated autocorrelation time via FFT."""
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
#  Part A: Kuramoto Explosive Sync — Critical Slowing Down
# ============================================================
def simulate_kuramoto_explosive(theta0, omega, K, alpha, dt=0.01, n_steps=8000):
    """Integrate Kuramoto with nonlinear coupling K_eff = K * R^alpha.
    Returns time series of R(t)."""
    theta = theta0.copy()
    R_series = np.zeros(n_steps)
    for t in range(n_steps):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z)
        psi = np.angle(z)
        R_series[t] = R
        K_eff = K * R**alpha if R > 1e-12 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        theta_h = theta + k1 * dt
        z2 = np.mean(np.exp(1j * theta_h))
        R2 = np.abs(z2)
        psi2 = np.angle(z2)
        K_eff2 = K * R2**alpha if R2 > 1e-12 else 0.0
        k2 = omega + K_eff2 * np.sin(psi2 - theta_h)
        theta = theta + 0.5 * (k1 + k2) * dt
    return R_series


N_kur = 256
alpha_kur = 2.0
dt_kur = 0.01
n_steps_kur = 8000

# From Phase III: ignition threshold for α=2.0, N=256 is around K_ign ≈ 5.26
K_c_kur = 5.26
K_values_kur = np.array([4.0, 4.3, 4.5, 4.7, 4.8, 4.9, 5.0, 5.1, 5.15,
                         5.2, 5.25, 5.3, 5.4, 5.5, 5.6, 5.8, 6.0])

rng = np.random.RandomState(42)
omega_kur = rng.uniform(-1, 1, N_kur)
theta0_kur = rng.uniform(0, 2 * np.pi, N_kur)

print("=" * 60)
print("Phase IV: Cross-Model Critical Slowing Down — Universality")
print("=" * 60)

print("\
[Part A] Kuramoto explosive sync (α=2.0, N=256)")
print(f"  K_c (ignition) ≈ {K_c_kur}")
tau_kur = []
for K in K_values_kur:
    Rs = simulate_kuramoto_explosive(theta0_kur, omega_kur, K, alpha_kur, dt_kur, n_steps_kur)
    Rs_stat = Rs[4000:]
    tau, _ = autocorr_time(Rs_stat, dt=dt_kur, max_lag=1500)
    tau_kur.append(tau)
    print(f"  K={K:.2f} (dK={K-K_c_kur:+.2f}): R_final={Rs[-1]:.4f}, tau_c={tau:.4f}")

tau_kur = np.array(tau_kur)

# Fit power law: tau ~ |K - K_c|^{-nu_parallel} (subcritical side)
mask_sub = K_values_kur < K_c_kur
nu_parallel_kur = None
coeffs_kur = None
if np.sum(mask_sub) >= 3:
    dK_sub = K_c_kur - K_values_kur[mask_sub]
    tau_sub = tau_kur[mask_sub]
    valid = tau_sub > 1e-6
    if np.sum(valid) >= 3:
        log_dK = np.log(dK_sub[valid])
        log_tau = np.log(tau_sub[valid])
        coeffs_kur = np.polyfit(log_dK, log_tau, 1)
        nu_parallel_kur = coeffs_kur[0]
        print(f"  -> Kuramoto nu_parallel = {nu_parallel_kur:.3f}")
    else:
        print("  -> Insufficient valid tau for Kuramoto fit")
else:
    print("  -> Insufficient subcritical points for Kuramoto fit")

# ============================================================
#  Part B: Lorenz63 — Critical Slowing Down near rho_c
# ============================================================
print("\
[Part B] Lorenz63 saddle-node bifurcation (rho_c ~ 24.74)")

rho_c = 24.74
sigma_lor = 10.0
beta_lor = 8.0 / 3.0
dt_lor = 0.005
n_steps_lor = 40000
n_warmup = 5000

rho_values = np.array([20.0, 21.0, 22.0, 23.0, 23.5, 24.0, 24.3, 24.5,
                       24.6, 24.65, 24.8, 24.9, 25.0, 25.5, 26.0, 27.0, 28.0, 30.0])

tau_lor = []
for rho in rho_values:
    traj = simulate_lorenz63(sigma=sigma_lor, rho=rho, beta=beta_lor,
                             dt=dt_lor, n_steps=n_steps_lor,
                             x0=1.0, y0=1.0, z0=1.0)
    # traj: (n_steps, 3) or (n_steps,) depending on component
    if traj.ndim == 2:
        x_stat = traj[n_warmup:, 0]
    else:
        x_stat = traj[n_warmup:]
    R_lor = np.abs(x_stat)
    tau, _ = autocorr_time(R_lor, dt=dt_lor, max_lag=2000)
    tau_lor.append(tau)
    print(f"  rho={rho:.2f} (drho={rho-rho_c:+.3f}): <|x|>={np.mean(R_lor):.4f}, tau_c={tau:.4f}")

tau_lor = np.array(tau_lor)

# Fit power law: tau ~ |rho - rho_c|^{-nu_parallel}
dRho = np.abs(rho_values - rho_c)
mask_lor = dRho > 0.1
valid_lor = (tau_lor > 1e-6) & mask_lor
nu_parallel_lor = None
coeffs_lor = None
if np.sum(valid_lor) >= 3:
    log_dRho = np.log(dRho[valid_lor])
    log_tau_lor = np.log(tau_lor[valid_lor])
    coeffs_lor = np.polyfit(log_dRho, log_tau_lor, 1)
    nu_parallel_lor = coeffs_lor[0]
    print(f"  -> Lorenz63 nu_parallel = {nu_parallel_lor:.3f}")
else:
    print("  -> Insufficient valid tau for Lorenz fit")

# ============================================================
#  Part C: Comparison & Universality
# ============================================================
print("\
[Part C] Universality comparison")
if nu_parallel_kur is not None and nu_parallel_lor is not None:
    ratio = nu_parallel_kur / nu_parallel_lor if nu_parallel_lor != 0 else float('inf')
    print(f"  Kuramoto nu_parallel = {nu_parallel_kur:.3f}")
    print(f"  Lorenz63 nu_parallel = {nu_parallel_lor:.3f}")
    print(f"  Ratio (Kur/Lor) = {ratio:.3f}")
    print(f"  Mean-field prediction: nu_parallel = 1/2 (saddle-node)")
    universal = abs(ratio - 1.0) < 0.5
    print(f"  Universality (ratio~1): {'SUPPORTED' if universal else 'NOT SUPPORTED'}")
else:
    ratio = None
    universal = False
    print("  Cannot compare - insufficient fits")

# ============================================================
#  Plotting
# ============================================================
print("\
Generating figure...")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Phase IV: Cross-Model Critical Slowing Down — Universality Test',
             fontsize=14, fontweight='bold')

# (a) Kuramoto tau vs |K - K_c|
ax = axes[0, 0]
ax.plot(np.abs(K_values_kur - K_c_kur), tau_kur, 'bo-', markersize=6, label='Kuramoto (a=2.0)')
if nu_parallel_kur is not None and coeffs_kur is not None:
    dK_fit = np.linspace(0.05, 1.5, 50)
    tau_fit = np.exp(coeffs_kur[1]) * dK_fit**nu_parallel_kur
    ax.plot(dK_fit, tau_fit, 'b--', alpha=0.5,
            label=f'Fit: tau ~ |dK|^{nu_parallel_kur:.2f}')
ax.set_xlabel(r'$|K - K_c|$')
ax.set_ylabel(r'$\	au_c$ (autocorrelation time)')
ax.set_title(f'(a) Kuramoto explosive sync (N={N_kur})')
ax.set_xscale('log'); ax.set_yscale('log')
ax.legend(fontsize=9); ax.grid(True, alpha=0.3)

# (b) Lorenz63 tau vs |rho - rho_c|
ax = axes[0, 1]
ax.plot(dRho, tau_lor, 'rs-', markersize=6, label='Lorenz63')
if nu_parallel_lor is not None and coeffs_lor is not None:
    dRho_fit = np.linspace(0.15, 10, 50)
    tau_fit_lor = np.exp(coeffs_lor[1]) * dRho_fit**nu_parallel_lor
    ax.plot(dRho_fit, tau_fit_lor, 'r--', alpha=0.5,
            label=f'Fit: tau ~ |drho|^{nu_parallel_lor:.2f}')
ax.set_xlabel(r'$|\rho - \rho_c|$')
ax.set_ylabel(r'$\	au_c$ (autocorrelation time)')
ax.set_title(f'(b) Lorenz63 saddle-node (rho_c={rho_c})')
ax.set_xscale('log'); ax.set_yscale('log')
ax.legend(fontsize=9); ax.grid(True, alpha=0.3)

# (c) Both on same axes (normalized)
ax = axes[1, 0]
if nu_parallel_kur is not None:
    dK_norm = np.abs(K_values_kur - K_c_kur) / np.max(np.abs(K_values_kur - K_c_kur))
    tau_kur_pos = tau_kur[tau_kur > 0]
    tau_kur_norm = tau_kur / np.max(tau_kur_pos) if len(tau_kur_pos) > 0 else tau_kur
    ax.plot(dK_norm, tau_kur_norm, 'bo-', markersize=5,
            label=f'Kuramoto (nu={nu_parallel_kur:.2f})')
if nu_parallel_lor is not None:
    dRho_norm = dRho / np.max(dRho)
    tau_lor_pos = tau_lor[tau_lor > 0]
    tau_lor_norm = tau_lor / np.max(tau_lor_pos) if len(tau_lor_pos) > 0 else tau_lor
    ax.plot(dRho_norm, tau_lor_norm, 'rs-', markersize=5,
            label=f'Lorenz63 (nu={nu_parallel_lor:.2f})')
# Mean-field reference
x_ref = np.linspace(0.01, 1.0, 50)
ax.plot(x_ref, x_ref**(-0.5), 'k--', alpha=0.4, label=r'Mean-field: $\
u_\parallel = 1/2$')
ax.set_xlabel(r'Normalized distance from bifurcation')
ax.set_ylabel(r'Normalized $\	au_c$')
ax.set_title('(c) Universality comparison (normalized)')
ax.set_xscale('log'); ax.set_yscale('log')
ax.legend(fontsize=9); ax.grid(True, alpha=0.3)

# (d) Summary table
ax = axes[1, 1]
ax.axis('off')
summary_text = (
    f"{'System':<20} {'ν_∥':>10} {'Bifurcation':>15}\
"
    f"{'-'*50}\
"
    f"{'Kuramoto (α=2.0)':<20} {nu_parallel_kur if nu_parallel_kur else 'N/A':>10} {'K_c≈5.26':>15}\
"
    f"{'Lorenz63':<20} {nu_parallel_lor if nu_parallel_lor else 'N/A':>10} {'ρ_c≈24.74':>15}\
"
    f"{'Mean-field':<20} {'0.50':>10} {'Saddle-node':>15}\
"
    f"\
Ratio (Kur/Lor): {ratio:.3f}" if ratio else "\
Ratio: N/A"
)
ax.text(0.1, 0.5, summary_text, fontsize=14, fontfamily='monospace',
        verticalalignment='center', transform=ax.transAxes)
ax.set_title('(d) Summary')

plt.tight_layout()
plt.savefig('kuramoto_explosive_phase4_v2.png', dpi=150, bbox_inches='tight')
print("Saved: kuramoto_explosive_phase4_v2.png")

# ============================================================
#  Save JSON
# ============================================================\