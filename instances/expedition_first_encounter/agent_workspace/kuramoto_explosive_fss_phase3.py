#!/usr/bin/env python3
"""
Phase III: Explosive Synchronization Finite-Size Scaling
=========================================================
Kuramoto model with nonlinear coupling K_eff = K * R^alpha (alpha > 1)
Mean-field all-to-all: dθ_i/dt = ω_i + K * R^alpha * sin(ψ - θ_i)
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def simulate(theta0, omega, K, alpha, dt=0.01, n_relax=300, n_avg=80):
    theta = theta0.copy()
    for _ in range(n_relax):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z)
        psi = np.angle(z)
        K_eff = K * R**alpha if R > 1e-10 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        theta_h = theta + k1 * dt
        z2 = np.mean(np.exp(1j * theta_h))
        R2 = np.abs(z2)
        psi2 = np.angle(z2)
        K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        k2 = omega + K_eff2 * np.sin(psi2 - theta_h)
        theta = theta + 0.5 * (k1 + k2) * dt
    R_vals = []
    for _ in range(n_avg):
        z = np.mean(np.exp(1j * theta))
        R = np.abs(z)
        psi = np.angle(z)
        R_vals.append(R)
        K_eff = K * R**alpha if R > 1e-10 else 0.0
        k1 = omega + K_eff * np.sin(psi - theta)
        theta_h = theta + k1 * dt
        z2 = np.mean(np.exp(1j * theta_h))
        R2 = np.abs(z2)
        psi2 = np.angle(z2)
        K_eff2 = K * R2**alpha if R2 > 1e-10 else 0.0
        k2 = omega + K_eff2 * np.sin(psi2 - theta_h)
        theta = theta + 0.5 * (k1 + k2) * dt
    return np.mean(R_vals)

N_list = [64, 128, 256, 512]
alpha_list = [1.0, 1.5, 2.0]
K_forward = np.linspace(0.2, 6.0, 40)
K_backward = np.linspace(6.0, 0.2, 40)
dt = 0.01
n_relax = 300
n_avg = 80
threshold_R = 0.3

print("Phase III: Explosive Sync FSS")
print("=" * 50)

# E1: Forward ignition
print("\n[E1] Forward ignition (random init)...")
E1 = {}
for alpha in alpha_list:
    E1[alpha] = {}
    for N in N_list:
        rng = np.random.RandomState(42)
        omega = rng.uniform(-1, 1, N)
        theta0 = rng.uniform(0, 2*np.pi, N)
        R_arr = [simulate(theta0, omega, K, alpha, dt, n_relax, n_avg) for K in K_forward]
        E1[alpha][N] = (K_forward, np.array(R_arr))
        Rmax = max(R_arr)
        print(f"  a={alpha}, N={N}: R_max={Rmax:.3f}")

# E2: Backward spinodal
print("\n[E2] Backward spinodal (synced init)...")
E2 = {}
for alpha in alpha_list:
    E2[alpha] = {}
    for N in N_list:
        rng = np.random.RandomState(42)
        omega = rng.uniform(-1, 1, N)
        theta0 = rng.uniform(-0.01, 0.01, N)
        R_arr = [simulate(theta0, omega, K, alpha, dt, n_relax, n_avg) for K in K_backward]
        E2[alpha][N] = (K_backward, np.array(R_arr))
        Rmin = min(R_arr)
        print(f"  a={alpha}, N={N}: R_min={Rmin:.3f}")

# E3: Extract thresholds
print("\n[E3] Thresholds and hysteresis...")
E3 = {}
for alpha in alpha_list:
    K_ign_list, K_b_list = [], []
    for N in N_list:
        Kf, Rf = E1[alpha][N]
        Kb_arr, Rb = E2[alpha][N]
        ign_idx = np.where(Rf > threshold_R)[0]
        K_ign = Kf[ign_idx[0]] if len(ign_idx) > 0 else Kf[-1]
        bwd_idx = np.where(Rb > threshold_R)[0]
        K_b = Kb_arr[bwd_idx[-1]] if len(bwd_idx) > 0 else Kb_arr[-1]
        K_ign_list.append(float(K_ign))
        K_b_list.append(float(K_b))
    E3[alpha] = {
        'K_ign': K_ign_list,
        'K_b': K_b_list,
        'delta_K': [i - b for i, b in zip(K_ign_list, K_b_list)]
    }
    print(f"  a={alpha}: K_ign={[f'{x:.2f}' for x in K_ign_list]}")
    print(f"         K_b={[f'{x:.2f}' for x in K_b_list]}")
    print(f"         dK={[f'{x:.2f}' for x in E3[alpha]['delta_K']]}")

# E4: Seeded ignition
print("\n[E4] Seeded ignition (nucleation barrier)...")
R0_list = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
N_seed = 256
alpha_seed = 2.0
K_seed = np.linspace(0.5, 6.0, 30)
E4 = {}
K_ign_seeds = []
for R0 in R0_list:
    rng = np.random.RandomState(42)
    omega = rng.uniform(-1, 1, N_seed)
    theta0 = rng.uniform(0, 2*np.pi, N_seed)
    n_coh = int(R0 * N_seed)
    idx = rng.choice(N_seed, n_coh, replace=False)
    theta0[idx] = 0.0
    R_arr = [simulate(theta0, omega, K, alpha_seed, dt, n_relax, n_avg) for K in K_seed]
    E4[R0] = (K_seed, np.array(R_arr))
    ign_idx = np.where(np.array(R_arr) > threshold_R)[0]
    K_ig = K_seed[ign_idx[0]] if len(ign_idx) > 0 else K_seed[-1]
    K_ign_seeds.append(float(K_ig))
    print(f"  R0={R0:.1f}: K_ign={K_ig:.2f}, R_max={max(R_arr):.3f}")

# ─── Plotting ─────────────────────────────────────────────────────────────
print("\nGenerating figure...")
fig, axes = plt.subplots(2, 3, figsize=(16, 10))
fig.suptitle(r'Phase III: Explosive Sync — Nonlinear Coupling $K_{eff}=K R^{\alpha}$', fontsize=14, fontweight='bold')

ax = axes[0, 0]
for N in N_list:
    Kf, Rf = E1[2.0][N]
    ax.plot(Kf, Rf, '-o', markersize=2, label=f'N={N}')
ax.set_xlabel('Coupling K'); ax.set_ylabel('R')
ax.set_title(r'(a) Forward ignition ($\alpha$=2.0, random init)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

ax = axes[0, 1]
for N in N_list:
    Kb_a, Rb = E2[2.0][N]
    ax.plot(Kb_a, Rb, '-o', markersize=2, label=f'N={N}')
ax.set_xlabel('Coupling K'); ax.set_ylabel('R')
ax.set_title(r'(b) Backward spinodal ($\alpha$=2.0, synced init)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

ax = axes[0, 2]
Kf, Rf = E1[2.0][256]
Kb_a, Rb = E2[2.0][256]
ax.plot(Kf, Rf, 'b-o', markersize=2, label='Forward (random)')
ax.plot(Kb_a, Rb, 'r-s', markersize=2, label='Backward (synced)')
ax.set_xlabel('Coupling K'); ax.set_ylabel('R')
ax.set_title(r'(c) Hysteresis loop (N=256, $\alpha$=2.0)')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3)

ax = axes[1, 0]
for alpha in alpha_list:
    ax.plot(N_list, E3[alpha]['K_ign'], '-o', label=f'α={alpha}')
ax.set_xlabel('N'); ax.set_ylabel(r'$K_{ign}$')
ax.set_title('(d) Ignition threshold vs N')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3); ax.set_xscale('log')

ax = axes[1, 1]
for alpha in alpha_list:
    ax.plot(N_list, E3[alpha]['delta_K'], '-s', label=f'α={alpha}')
ax.set_xlabel('N'); ax.set_ylabel(r'$\Delta K$')
ax.set_title('(e) Hysteresis width vs N')
ax.legend(fontsize=8); ax.grid(True, alpha=0.3); ax.set_xscale('log')

ax = axes[1, 2]
ax.plot(R0_list, K_ign_seeds, '-D', color='green', markersize=6)
ax.set_xlabel(r'Initial $R_0$'); ax.set_ylabel(r'$K_{ign}$')
ax.set_title(f'(f) Nucleation barrier (N={N_seed}, α={alpha_seed})')
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('kuramoto_explosive_fss_phase3.png', dpi=150, bbox_inches='tight')
print("Saved: kuramoto_explosive_fss_phase3.png")

# ─── Save JSON ─────────────────────────────────────────────────────────────
summary = {
    'phase': 'III_explosive_fss',
    'model': 'Kuramoto all-to-all, K_eff = K * R^alpha',
    'N_list': N_list,
    'alpha_list': alpha_list,
    'dt': dt,
    'n_relax': n_relax,
    'n_avg': n_avg,
    'threshold_R': threshold_R,
    'E3_hysteresis': {str(a): E3[a] for a in alpha_list},
    'E4_seeded_K_ign': {str(r0): k for r0, k in zip(R0_list, K_ign_seeds)},
    'E4_N_seed': N_seed,
    'E4_alpha_seed': alpha_seed,
}
with open('kuramoto_explosive_phase3_summary.json', 'w') as f:
    json.dump(summary, f, indent=2)
print("Saved: kuramoto_explosive_phase3_summary.json")
print("\nPhase III complete.")
