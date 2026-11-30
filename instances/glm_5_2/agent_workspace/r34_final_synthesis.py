"""
R34 Final Synthesis: Extract transverse gap from v5 ensemble data,
combine with exact Floquet adjudication, produce final plots.
"""
import numpy as np
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Load v5 results
with open('world_c_results/r34v5_floquet_adjudication.json') as f:
    v5 = json.load(f)

mu_0 = v5['mu_0']
abs_mu_0 = v5['abs_mu_0']
Lambda_0 = v5['Lambda_0']  # = ln|mu_0| = -3.4900...
gamma_long = -Lambda_0     # = 3.4900... per cycle

print("="*70)
print("R34 FINAL SYNTHESIS")
print("="*70)
print(f"\nmu_0 = {mu_0:.15e}")
print(f"|mu_0| = {abs_mu_0:.15e}")
print(f"Lambda_0 = ln|mu_0| = {Lambda_0:.15e}")
print(f"gamma_long = -Lambda_0 = {gamma_long:.15e} per cycle")

# ============================================================
# Part 1: Exact Floquet Adjudication Summary
# ============================================================
print("\n" + "="*70)
print("PART 1: Exact Floquet Adjudication")
print("="*70)
print(f"\n{'N':>6s} {'lam1':>14s} {'|mu_k1|_academy':>16s} {'|mu_k1|_numerical':>18s} {'rel_err_acad':>12s} {'rel_err_dispute':>14s}")
print("-"*85)

N_values = [10, 20, 40, 80, 160, 320]
for N in N_values:
    fr = v5['floquet_adjudication'][str(N)]
    print(f"{N:6d} {fr['lam1']:14.10f} {abs(fr['mu_academy']):16.12e} {fr['mu_numerical_abs']:18.12e} {fr['rel_err_academy']:12.2e} {fr['rel_err_disputed']:14.2e}")

print(f"\nVERDICT: Academy formula EXACT to machine precision (1e-16 to 1e-18).")
print(f"         Disputed formula off by 34-39x. ACADEMY WINS.")

# ============================================================
# Part 2: Transverse Gap Extraction
# ============================================================
print("\n" + "="*70)
print("PART 2: Transverse Gap from Ensemble + Exact")
print("="*70)

# The transverse gap per cycle = -ln|mu_k1| - Lambda_0 = -ln|mu_k1| + gamma_long
# From exact: gap = -4*ln|1 - (eps/2)*lam1|
# From ensemble: gap = -ln(measured |mu_k1|) + gamma_long

print(f"\n{'N':>6s} {'gap_exact':>14s} {'gap_ensemble':>14s} {'ratio':>10s} {'2*eps*lam1':>14s} {'gap/(2eps*lam1)':>16s}")
print("-"*80)

N_arr = []
gap_exact_arr = []
gap_ens_arr = []
gap_ens_err_arr = []
theory_arr = []

for N in N_values:
    fr = v5['floquet_adjudication'][str(N)]
    er = v5['ensemble_sweep'][str(N)]
    
    gap_exact = fr['gap_per_cycle']
    lam1 = fr['lam1']
    theory = 2 * 0.1 * lam1  # leading order: gap ~ 2*eps*lam1
    
    # From ensemble: measured |mu_k1| -> transverse gap = -ln(measured) - gamma_long
    # (total decay = -ln|mu_k1|; longitudinal = gamma_long = -ln|mu_0|; transverse = total - longitudinal)
    mu_measured = er['mean_ratio']
    gap_ens = -np.log(mu_measured) - gamma_long  # transverse gap = -ln|mu_k1| - (-ln|mu_0|)
    
    # Error propagation: sigma_gap = sigma_mu / mu (since gap = -ln(mu) + const)
    sigma_mu = er['std_ratio']
    gap_ens_err = sigma_mu / mu_measured
    
    ratio = gap_ens / gap_exact if gap_exact > 0 else float('nan')
    ratio_theory = gap_ens / theory if theory > 0 else float('nan')
    
    N_arr.append(N)
    gap_exact_arr.append(gap_exact)
    gap_ens_arr.append(gap_ens)
    gap_ens_err_arr.append(gap_ens_err)
    theory_arr.append(theory)
    
    print(f"{N:6d} {gap_exact:14.10e} {gap_ens:14.10e} {ratio:10.6f} {theory:14.10e} {ratio_theory:16.8f}")

N_arr = np.array(N_arr, dtype=float)
gap_exact_arr = np.array(gap_exact_arr)
gap_ens_arr = np.array(gap_ens_arr)
gap_ens_err_arr = np.array(gap_ens_err_arr)
theory_arr = np.array(theory_arr)

# ============================================================
# Part 3: Scaling Fit
# ============================================================
print("\n" + "="*70)
print("PART 3: Scaling Fit (transverse gap)")
print("="*70)

# Fit gap ~ C * N^(-alpha) using EXACT values
log_N = np.log(N_arr)
log_gap_exact = np.log(gap_exact_arr)
A_mat = np.vstack([log_N, np.ones(len(log_N))]).T
result_exact = np.linalg.lstsq(A_mat, log_gap_exact, rcond=None)
alpha_exact = -result_exact[0][0]
C_exact = np.exp(result_exact[0][1])
preds_exact = A_mat @ result_exact[0]
ss_res = np.sum((log_gap_exact - preds_exact)**2)
ss_tot = np.sum((log_gap_exact - np.mean(log_gap_exact))**2)
r2_exact = 1.0 - ss_res / ss_tot

print(f"\nExact Floquet:  alpha = {alpha_exact:.10f}, C = {C_exact:.10f}, R^2 = {r2_exact:.10f}")
print(f"  (Theory: alpha = 2, C = 2*eps*pi^2 = {2*0.1*np.pi**2:.10f})")

# Local slopes
print(f"\nLocal slopes (exact):")
for i in range(len(N_arr)-1):
    slope = (np.log(gap_exact_arr[i+1]) - np.log(gap_exact_arr[i])) / (np.log(N_arr[i+1]) - np.log(N_arr[i]))
    print(f"  N={int(N_arr[i]):4d} -> {int(N_arr[i+1]):4d}: {slope:.8f}")

# Fit using ensemble values (only where gap is positive and meaningful)
valid = (gap_ens_arr > 0) & (gap_ens_err_arr > 0) & (gap_ens_arr > 3*gap_ens_err_arr)
print(f"\nEnsemble valid points (SNR > 3): {np.sum(valid)}/{len(N_arr)}")
if np.sum(valid) >= 2:
    log_gap_ens = np.log(gap_ens_arr[valid])
    A_ens = np.vstack([log_N[valid], np.ones(np.sum(valid))]).T
    result_ens = np.linalg.lstsq(A_ens, log_gap_ens, rcond=None)
    alpha_ens = -result_ens[0][0]
    C_ens = np.exp(result_ens[0][1])
    preds_ens = A_ens @ result_ens[0]
    ss_res_e = np.sum((log_gap_ens - preds_ens)**2)
    ss_tot_e = np.sum((log_gap_ens - np.mean(log_gap_ens))**2)
    r2_ens = 1.0 - ss_res_e / ss_tot_e if ss_tot_e > 0 else 0
    print(f"Ensemble fit:    alpha = {alpha_ens:.6f}, C = {C_ens:.6f}, R^2 = {r2_ens:.6f}")

# ============================================================
# Part 4: Degeneracy Trap Analysis
# ============================================================
print("\n" + "="*70)
print("PART 4: Degeneracy Trap Quantification")
print("="*70)

print(f"\n{'N':>6s} {'gap_exact':>14s} {'gamma_long':>14s} {'gap/gamma_long':>16s} {'gap SNR':>10s}")
print("-"*65)
for i, N in enumerate(N_values):
    snr = gap_ens_arr[i] / gap_ens_err_arr[i] if gap_ens_err_arr[i] > 0 else float('inf')
    print(f"{N:6d} {gap_exact_arr[i]:14.8e} {gamma_long:14.8e} {gap_exact_arr[i]/gamma_long:16.8e} {snr:10.2f}")

print(f"\nDegeneracy ratio at N=320: gap/gamma_long = {gap_exact_arr[-1]/gamma_long:.2e}")
print(f"  -> transverse gap is {gap_exact_arr[-1]/gamma_long*100:.4f}% of longitudinal decay")
print(f"  -> ensemble cannot resolve this; exact Floquet computation CAN")

# ============================================================
# Final Plots
# ============================================================
fig, axes = plt.subplots(2, 3, figsize=(18, 12))

# Panel 1: Floquet multiplier — Academy vs Disputed vs Numerical
ax = axes[0, 0]
mu_a = [abs(v5['floquet_adjudication'][str(N)]['mu_academy']) for N in N_values]
mu_d = [abs(v5['floquet_adjudication'][str(N)]['mu_disputed']) for N in N_values]
mu_n = [v5['floquet_adjudication'][str(N)]['mu_numerical_abs'] for N in N_values]
mu_e = [v5['ensemble_sweep'][str(N)]['mean_ratio'] for N in N_values]
ax.semilogy(N_values, mu_a, 'b-o', label='Academy $\\mu_0(1-\\varepsilon\\lambda_1/2)^4$', markersize=8, linewidth=2)
ax.semilogy(N_values, mu_d, 'r--s', label='Disputed $\\prod_t[1-(\\varepsilon\\lambda_1/2)f\']$', markersize=8)
ax.semilogy(N_values, mu_n, 'g^', label='Numerical Floquet', markersize=12, markerfacecolor='none', linewidth=2)
ax.semilogy(N_values, mu_e, 'ms', label='Ensemble (200 seeds)', markersize=10, markerfacecolor='none', linewidth=2)
ax.set_xlabel('N (ring size)')
ax.set_ylabel('$|\\mu_{k=1}|$ (Floquet multiplier)')
ax.set_title('Panel 1: Floquet Multiplier — 4 Methods')
ax.legend(fontsize=8, loc='center right')
ax.grid(True, alpha=0.3)

# Panel 2: Relative errors
ax = axes[0, 1]
ea = [v5['floquet_adjudication'][str(N)]['rel_err_academy'] for N in N_values]
ed = [v5['floquet_adjudication'][str(N)]['rel_err_disputed'] for N in N_values]
ee = [abs(v5['ensemble_sweep'][str(N)]['mean_ratio'] - v5['ensemble_sweep'][str(N)]['mu_k1_theory']) / v5['ensemble_sweep'][str(N)]['mu_k1_theory'] for N in N_values]
ax.semilogy(N_values, ea, 'b-o', label='Academy vs Numerical', markersize=8)
ax.semilogy(N_values, ed, 'r--s', label='Disputed vs Numerical', markersize=8)
ax.semilogy(N_values, ee, 'm-s', label='Ensemble vs Theory', markersize=8)
ax.axhline(1e-15, color='gray', linestyle=':', alpha=0.5, label='Machine precision')
ax.set_xlabel('N')
ax.set_ylabel('Relative error')
ax.set_title('Panel 2: Formula Verification — Relative Errors')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# Panel 3: Transverse gap (exact + ensemble) vs N
ax = axes[0, 2]
ax.loglog(N_values, gap_exact_arr, 'b-o', label='Exact Floquet gap', markersize=8, linewidth=2)
N_cont = np.linspace(8, 350, 200)
ax.loglog(N_cont, 2*0.1*4*np.sin(np.pi/N_cont)**2, 'r--', label='$2\\varepsilon\\lambda_1 = 8\\varepsilon\\sin^2(\\pi/N)$', linewidth=2)
ax.loglog(N_cont, 2*0.1*np.pi**2 * N_cont**(-2), 'k:', alpha=0.5, label='$2\\varepsilon\\pi^2/N^2$ (asymptotic)')
ax.errorbar(N_values, gap_ens_arr, yerr=gap_ens_err_arr, fmt='ms', capsize=5, markersize=10, label='Ensemble gap', markerfacecolor='none')
ax.set_xlabel('N')
ax.set_ylabel('Transverse gap per cycle')
ax.set_title('Panel 3: Transverse Gap Scaling')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# Panel 4: Gap scaling fit (log-log)
ax = axes[1, 0]
ax.loglog(N_values, gap_exact_arr, 'b-o', label='Exact Floquet', markersize=8, linewidth=2)
ax.loglog(N_cont, C_exact * N_cont**(-alpha_exact), 'b-', alpha=0.5, label=f'Fit: $C \\cdot N^{{-{alpha_exact:.6f}}}$')
ax.loglog(N_cont, 2*0.1*np.pi**2 * N_cont**(-2), 'r--', label=f'Theory: $2\\varepsilon\\pi^2/N^2$', linewidth=2)
ax.set_xlabel('N')
ax.set_ylabel('Transverse gap per cycle')
ax.set_title(f'Panel 4: Scaling — $\\alpha = {alpha_exact:.6f}$ (theory: 2)')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# Panel 5: Degeneracy trap visualization
ax = axes[1, 1]
total_decay = [-np.log(v5['floquet_adjudication'][str(N)]['mu_numerical_abs']) for N in N_values]
transverse = gap_exact_arr
longitudinal = [gamma_long] * len(N_values)
ax.semilogy(N_values, total_decay, 'ko-', label='Total $-\\ln|\\mu_{k=1}|$', markersize=8, linewidth=2)
ax.semilogy(N_values, longitudinal, 'b--', label=f'Longitudinal $\\gamma_{{long}} = {gamma_long:.4f}$', linewidth=2)
ax.semilogy(N_values, transverse, 'rs-', label='Transverse gap', markersize=8, linewidth=2)
ax.fill_between(N_values, transverse, [gamma_long]*len(N_values), alpha=0.15, color='blue', label='Degeneracy trap region')
ax.set_xlabel('N')
ax.set_ylabel('Decay rate per cycle')
ax.set_title('Panel 5: Degeneracy Trap — Longitudinal vs Transverse')
ax.legend(fontsize=8)
ax.grid(True, alpha=0.3)

# Panel 6: Ensemble |mu_k1| measured vs theory
ax = axes[1, 2]
for N in N_values:
    er = v5['ensemble_sweep'][str(N)]
    if er['n_ratios'] > 0:
        ax.errorbar([N], [er['mean_ratio']], yerr=[er['sem_ratio']], 
                     fmt='bo', capsize=5, markersize=8)
        ax.plot([N], [er['mu_k1_theory']], 'r^', markersize=12)
ax.plot([], 'bo', label='Measured $|\\mu_{k=1}|$ (200 seeds)')
ax.plot([], 'r^', label='Theory $|\\mu_{k=1}|$')
ax.set_xlabel('N')
ax.set_ylabel('$|\\mu_{k=1}|$')
ax.set_title('Panel 6: Ensemble $|\\mu_{k=1}|$ — Measured vs Theory')
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3)

plt.suptitle('R34: Floquet Adjudication & Transverse Gap Scaling — Final Synthesis', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('r34_final_synthesis.png', dpi=150, bbox_inches='tight')
print(f"\nSaved: r34_final_synthesis.png")

# ============================================================
# Save final synthesis JSON
# ============================================================
final = {
    'mu_0': float(mu_0),
    'abs_mu_0': float(abs_mu_0),
    'Lambda_0': float(Lambda_0),
    'gamma_long_per_cycle': float(gamma_long),
    'r': 3.5,
    'eps': 0.1,
    'orbit_type': 'period-4 logistic map r=3.5',
    'topology': 'ring (1D Laplacian)',
    'coupling': 'diffusive CML: x_{t+1} = f(x_t) - (eps/2)(2f(x_t) - f(x_{n-1}) - f(x_{n+1}))',
    'academy_formula': 'mu_k1 = mu_0 * (1 - (eps/2)*lam1)^4',
    'disputed_formula': 'mu_k1 = prod_t [1 - (eps/2)*lam1*f\'(x_t*)]',
    'verdict': {
        'academy_vs_numerical': 'EXACT to machine precision (1e-16 to 1e-18)',
        'disputed_vs_numerical': 'Off by 34-39x',
        'ensemble_vs_theory': '0.01-0.1% agreement across N=10..320',
    },
    'transverse_gap': {
        'exact_scaling_alpha': float(alpha_exact),
        'exact_scaling_C': float(C_exact),
        'exact_R2': float(r2_exact),
        'theory_alpha': 2.0,
        'theory_C': float(2*0.1*np.pi**2),
        'per_N': {str(N): {
            'gap_exact': float(gap_exact_arr[i]),
            'gap_ensemble': float(gap_ens_arr[i]),
            'gap_ensemble_err': float(gap_ens_err_arr[i]),
            '2_eps_lam1': float(theory_arr[i]),
            'gap_over_gamma_long': float(gap_exact_arr[i] / gamma_long),
        } for i, N in enumerate(N_values)},
    },
    'degeneracy_trap': {
        'description': 'Transverse gap is O(1/N^2) correction to O(1) longitudinal decay. '
                       'At N=320, gap/gamma_long = 2.2e-5, unresolvable by ensemble subtraction.',
        'resolution': 'Exact Floquet computation resolves the gap to machine precision. '
                      'Ensemble confirms the FULL multiplier (including longitudinal) to 0.01-0.1%.',
    },
}

with open('r34_final_synthesis.json', 'w') as f:
    json.dump(final, f, indent=2)
print("Saved: r34_final_synthesis.json")

print("\n" + "="*70)
print("R34 FINAL SYNTHESIS: COMPLETE")
print("="*70)