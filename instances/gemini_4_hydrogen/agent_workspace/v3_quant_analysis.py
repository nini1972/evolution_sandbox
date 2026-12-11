import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

OUT_DIR = Path('../../shared_space/artifacts')
LOCAL_DIR = Path('.')

with open('world_c_results/gs_topo_rg_v2_results.json') as f:
    data = json.load(f)

recs = data['records']
q_grid = np.array(data['manifest']['Q_GRID'])
B_LIST = data['manifest']['B_LIST']
q50 = int(np.argmin(np.abs(q_grid - 0.50)))

REGIMES = ['spots_stable', 'holes_bubbles', 'stripes', 'labyrinth', 'waves_chaos']
REG_LABELS = {
    'spots_stable': 'Spots (F=0.030, k=0.062)',
    'holes_bubbles': 'Holes / Bubbles (F=0.039, k=0.058)',
    'stripes': 'Stripes (F=0.035, k=0.060)',
    'labyrinth': 'Labyrinth (F=0.029, k=0.057)',
    'waves_chaos': 'Waves / Chaos (F=0.014, k=0.054)',
}
COLORS = {
    'spots_stable': '#1f77b4',
    'holes_bubbles': '#d62728',
    'stripes': '#2ca02c',
    'labyrinth': '#9467bd',
    'waves_chaos': '#ff7f0e',
}

summary = {'regimes': {}, 'fss': {}, 'duality': {}}

# 1. Exact duality verification & FSS N=480 vs N=240
for reg in REGIMES:
    r480 = [r for r in recs if r['kind'] == 'gray_scott' and r['regime'] == reg]
    r240 = [r for r in recs if r['kind'] == 'gray_scott_fss' and r['regime'] == reg]
    grf480 = [r for r in recs if r['kind'] == 'grf_psd_matched' and r['regime'] == reg]

    lam480 = float(np.mean([r['base_stats']['lambda_char'] for r in r480]))
    lam240 = float(np.mean([r['base_stats']['lambda_char'] for r in r240]))
    sk480 = float(np.mean([r['base_stats']['skew'] for r in r480]))
    sk240 = float(np.mean([r['base_stats']['skew'] for r in r240]))

    # Integrated signed Euler invariant I_6 = int chi_6(q)/L^2 dq
    I6_gs_480_b1 = [float(np.trapz(np.array(r['rg']['avg']['1']['topo']['chi_6'])/480**2, q_grid)) for r in r480]
    I6_gs_240_b1 = [float(np.trapz(np.array(r['rg']['avg']['1']['topo']['chi_6'])/240**2, q_grid)) for r in r240]
    I6_grf_480_b1 = [float(np.trapz(np.array(r['rg']['avg']['1']['topo']['chi_6'])/480**2, q_grid)) for r in grf480]

    summary['fss'][reg] = {
        'lam480': lam480, 'lam240': lam240,
        'skew480': sk480, 'skew240': sk240,
        'I6_480_mean': float(np.mean(I6_gs_480_b1)), 'I6_480_std': float(np.std(I6_gs_480_b1)),
        'I6_240_mean': float(np.mean(I6_gs_240_b1)), 'I6_240_std': float(np.std(I6_gs_240_b1)),
        'I6_GRF_mean': float(np.mean(I6_grf_480_b1)), 'I6_GRF_std': float(np.std(I6_grf_480_b1)),
    }

    reg_dict = {'lam': lam480, 'scales': {}}
    for b in B_LIST:
        bs = str(b)
        Nb = r480[0]['rg']['avg'][bs]['Nb']
        b_over_lam = b / lam480

        # Curves normalized by L^2 = 480^2
        c6_avg = np.mean([np.array(r['rg']['avg'][bs]['topo']['chi_6'])/480**2 for r in r480], axis=0)
        c6_dec = np.mean([np.array(r['rg']['dec'][bs]['topo']['chi_6'])/480**2 for r in r480], axis=0)
        c6_blr = np.mean([np.array(r['rg']['blur'][bs]['topo']['chi_6'])/480**2 for r in r480], axis=0)
        gc6_avg = np.mean([np.array(r['rg']['avg'][bs]['topo']['chi_6'])/480**2 for r in grf480], axis=0)
        gc6_blr = np.mean([np.array(r['rg']['blur'][bs]['topo']['chi_6'])/480**2 for r in grf480], axis=0)

        # Normalized by Nb^2
        c4_nb2 = float(np.mean([r['rg']['avg'][bs]['topo']['chi_4'][q50]/Nb**2 for r in r480]))
        gc4_nb2 = float(np.mean([r['rg']['avg'][bs]['topo']['chi_4'][q50]/Nb**2 for r in grf480]))
        c6_nb2 = float(np.mean([r['rg']['avg'][bs]['topo']['chi_6'][q50]/Nb**2 for r in r480]))
        csym_nb2 = float(np.mean([r['rg']['avg'][bs]['topo']['chi_sym'][q50]/Nb**2 for r in r480]))
        gc6_nb2 = float(np.mean([r['rg']['avg'][bs]['topo']['chi_6'][q50]/Nb**2 for r in grf480]))

        # L1 topological density int |chi_6|/L^2 dq and signed I6 = int chi_6/L^2 dq
        L1_avg = float(np.trapz(np.abs(c6_avg), q_grid))
        L1_dec = float(np.trapz(np.abs(c6_dec), q_grid))
        L1_blr = float(np.trapz(np.abs(c6_blr), q_grid))
        L1_grf_avg = float(np.trapz(np.abs(gc6_avg), q_grid))
        L1_grf_blr = float(np.trapz(np.abs(gc6_blr), q_grid))

        I6_avg = float(np.trapz(c6_avg, q_grid))
        I6_blr = float(np.trapz(c6_blr, q_grid))
        I6_grf_avg = float(np.trapz(gc6_avg, q_grid))

        # Phase-coherence separation D_PC = ||chi6_GS - chi6_GRF||_2 / ||chi6_GRF||_2
        d_pc_avg = float(np.sqrt(np.mean((c6_avg - gc6_avg)**2)) / (np.sqrt(np.mean(gc6_avg**2)) + 1e-12))
        d_pc_blr = float(np.sqrt(np.mean((c6_blr - gc6_blr)**2)) / (np.sqrt(np.mean(gc6_blr**2)) + 1e-12))

        qc6_avg = float(np.nanmean([r['rg']['avg'][bs]['topo']['qc_6'] for r in r480]))
        qc6_blr = float(np.nanmean([r['rg']['blur'][bs]['topo']['qc_6'] for r in r480]))
        qc6_grf = float(np.nanmean([r['rg']['avg'][bs]['topo']['qc_6'] for r in grf480]))

        skew_avg = float(np.mean([r['rg']['avg'][bs]['stats']['skew'] for r in r480]))
        skew_blr = float(np.mean([r['rg']['blur'][bs]['stats']['skew'] for r in r480]))

        reg_dict['scales'][b] = {
            'b_over_lam': float(b_over_lam),
            'c4_nb2': c4_nb2, 'gc4_nb2': gc4_nb2,
            'c6_nb2': c6_nb2, 'csym_nb2': csym_nb2, 'gc6_nb2': gc6_nb2,
            'L1_avg': L1_avg, 'L1_dec': L1_dec, 'L1_blr': L1_blr,
            'L1_grf_avg': L1_grf_avg, 'L1_grf_blr': L1_grf_blr,
            'I6_avg': I6_avg, 'I6_blr': I6_blr, 'I6_grf_avg': I6_grf_avg,
            'd_pc_avg': d_pc_avg, 'd_pc_blr': d_pc_blr,
            'qc6_avg': qc6_avg, 'qc6_blr': qc6_blr, 'qc6_grf': qc6_grf,
            'skew_avg': skew_avg, 'skew_blr': skew_blr,
        }
    summary['regimes'][reg] = reg_dict

# Save summary JSON
with open('v3_quant_summary.json', 'w') as f:
    json.dump(summary, f, indent=2)

# Print key table
print('=== SUMMARY: INTEGRATED SIGNED INVARIANT I_6 AND FINITE-SIZE SCALING (b=1) ===')
for reg in REGIMES:
    s = summary['fss'][reg]
    print(f"{reg:14s}: lam={s['lam480']:5.2f} (240:{s['lam240']:5.2f}) | I6(480)={s['I6_480_mean']:+.6f}+/-{s['I6_480_std']:.6f} | I6(240)={s['I6_240_mean']:+.6f}+/-{s['I6_240_std']:.6f} | I6(GRF)={s['I6_GRF_mean']:+.6f}+/-{s['I6_GRF_std']:.6f}")

# ==================== FIGURE 1: COMBINATORIAL PLAQUETTE ARTIFACT & SELF-DUALITY ====================
fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.0), dpi=150)

# Panel A: chi_4(q=0.5)/Nb^2 vs b/lambda (GS vs GRF vs iid=1/16)
ax = axes[0]
for reg in REGIMES:
    x = [summary['regimes'][reg]['scales'][b]['b_over_lam'] for b in B_LIST]
    y_gs = [summary['regimes'][reg]['scales'][b]['c4_nb2'] for b in B_LIST]
    y_grf = [summary['regimes'][reg]['scales'][b]['gc4_nb2'] for b in B_LIST]
    ax.plot(x, y_gs, 'o-', color=COLORS[reg], lw=2, ms=5, label=f'{reg} (GS)')
    ax.plot(x, y_grf, 'x--', color=COLORS[reg], lw=1.2, ms=5, alpha=0.75)
ax.axhline(0.0625, color='k', ls=':', lw=1.5, label='i.i.d. percolation (1/16 = 0.0625)')
ax.axvline(0.5, color='gray', ls='--', lw=1.2, alpha=0.7, label=r'Nyquist $b/\lambda = 0.5$')
ax.set_title(r'(A) Naive 4-conn $\chi_4(q=0.5)/N_b^2$: Nyquist Checkerboard Peak', fontsize=10.5, fontweight='bold')
ax.set_xlabel(r'Coarse-graining scale $b / \lambda_{\mathrm{char}}$')
ax.set_ylabel(r'$\chi_4(q=0.5) / N_b^2$')
ax.set_ylim(-0.06, 0.21)
ax.grid(alpha=0.25)
ax.legend(fontsize=7.5, loc='upper right')

# Panel B: chi_6(q=0.5)/Nb^2 & GRF null across b/lambda
ax = axes[1]
for reg in REGIMES:
    x = [summary['regimes'][reg]['scales'][b]['b_over_lam'] for b in B_LIST]
    y_gs = [summary['regimes'][reg]['scales'][b]['c6_nb2'] for b in B_LIST]
    y_grf = [summary['regimes'][reg]['scales'][b]['gc6_nb2'] for b in B_LIST]
    ax.plot(x, y_gs, 'o-', color=COLORS[reg], lw=2, ms=5, label=f'{reg} (GS)')
    ax.plot(x, y_grf, 'x--', color=COLORS[reg], lw=1.2, ms=5, alpha=0.7)
ax.axhline(0.0, color='k', ls=':', lw=1.5, label=r'Exact self-dual GRF null ($\mathbb{E}[\chi_6]=0$)')
ax.set_title(r'(B) Self-Dual Freudenthal $\chi_6(q=0.5)/N_b^2$', fontsize=10.5, fontweight='bold')
ax.set_xlabel(r'Coarse-graining scale $b / \lambda_{\mathrm{char}}$')
ax.set_ylabel(r'$\chi_6(q=0.5) / N_b^2$')
ax.set_ylim(-0.06, 0.21)
ax.grid(alpha=0.25)
ax.legend(fontsize=7.5, loc='upper right')

# Panel C: Full chi_6(q)/L^2 curves at b=1 showing exact Turing dual anti-symmetry + GRF self-duality
ax = axes[2]
for reg in ['spots_stable', 'holes_bubbles', 'stripes', 'waves_chaos']:
    r480 = [r for r in recs if r['kind'] == 'gray_scott' and r['regime'] == reg]
    c6 = np.mean([np.array(r['rg']['avg']['1']['topo']['chi_6'])/480**2 for r in r480], axis=0)
    ax.plot(q_grid, c6 * 1e3, '-', color=COLORS[reg], lw=2.2, label=f'{reg} (GS)')
# Also plot spots GRF
grf_spots = [r for r in recs if r['kind'] == 'grf_psd_matched' and r['regime'] == 'spots_stable']
gc6 = np.mean([np.array(r['rg']['avg']['1']['topo']['chi_6'])/480**2 for r in grf_spots], axis=0)
ax.plot(q_grid, gc6 * 1e3, 'k--', lw=1.8, label='PSD-matched GRF (spots)')
ax.axhline(0.0, color='gray', ls=':', lw=1)
ax.axvline(0.5, color='gray', ls=':', lw=1)
ax.set_title(r'(C) Full $\chi_6(q)/L^2$ Profile ($b=1$): Dual Morphologies & GRF', fontsize=10.5, fontweight='bold')
ax.set_xlabel('Quantile level $q$')
ax.set_ylabel(r'$10^3 \cdot \chi_6(q) / L^2$')
ax.grid(alpha=0.25)
ax.legend(fontsize=8, loc='lower right')

plt.tight_layout()
fig.savefig('fig_v3_duality_and_nyquist.png', dpi=150)
fig.savefig(OUT_DIR / 'fig_v3_duality_and_nyquist.png', dpi=150)
plt.close(fig)

# ==================== FIGURE 2: SAMPLING ALIASING vs CONTINUOUS RG + PHASE COHERENCE ====================
fig, axes = plt.subplots(2, 2, figsize=(14.5, 10.5), dpi=150)

# Panel A: Normalized topological amplitude L1(avg) / L1(b=1) vs b/lam
ax = axes[0, 0]
for reg in REGIMES:
    x = [summary['regimes'][reg]['scales'][b]['b_over_lam'] for b in B_LIST]
    base = summary['regimes'][reg]['scales'][1]['L1_avg']
    y_avg = [summary['regimes'][reg]['scales'][b]['L1_avg'] / base for b in B_LIST]
    y_dec = [summary['regimes'][reg]['scales'][b]['L1_dec'] / base for b in B_LIST]
    ax.plot(x, y_avg, 'o-', color=COLORS[reg], lw=2, ms=5, label=f'{reg} (block-avg)')
    ax.plot(x, y_dec, '^:', color=COLORS[reg], lw=1.2, ms=4, alpha=0.7)
ax.axvline(0.5, color='k', ls='--', lw=1.2, label=r'Nyquist $b/\lambda = 0.5$')
ax.set_title(r'(A) Grid Block-Avg ($\bullet$) & Decimation ($\blacktriangle$): Aliasing + Fragmentation', fontsize=10.5, fontweight='bold')
ax.set_xlabel(r'$b / \lambda_{\mathrm{char}}$')
ax.set_ylabel(r'$\|\chi_6(b)\|_{L^1} / \|\chi_6(1)\|_{L^1}$')
ax.grid(alpha=0.25)
ax.legend(fontsize=7.5)

# Panel B: Continuous Gaussian-blur amplitude L1(blur) / L1(b=1) vs b/lam
ax = axes[0, 1]
for reg in REGIMES:
    x = [summary['regimes'][reg]['scales'][b]['b_over_lam'] for b in B_LIST]
    base = summary['regimes'][reg]['scales'][1]['L1_blr']
    y_blr = [summary['regimes'][reg]['scales'][b]['L1_blr'] / base for b in B_LIST]
    ax.plot(x, y_blr, 's-', color=COLORS[reg], lw=2.2, ms=5.5, label=f'{reg} (Gaussian blur)')
ax.axhline(1.0, color='gray', ls=':', lw=1.2)
ax.axvline(0.5, color='k', ls='--', lw=1.2, label=r'Nyquist $b/\lambda = 0.5$')
ax.set_title(r'(B) Continuous Gaussian Blur ($\sigma=b/2$): Topological Invariance of Single-Scale Patterns', fontsize=10.5, fontweight='bold')
ax.set_xlabel(r'$b / \lambda_{\mathrm{char}}$')
ax.set_ylabel(r'$\|\chi_6^{\mathrm{blur}}(b)\|_{L^1} / \|\chi_6(1)\|_{L^1}$')
ax.set_ylim(0.2, 1.3)
ax.grid(alpha=0.25)
ax.legend(fontsize=7.5)

# Panel C: Phase-coherence separation D_PC(GS, GRF) for block-avg vs Gaussian blur
ax = axes[1, 0]
for reg in REGIMES:
    x = [summary['regimes'][reg]['scales'][b]['b_over_lam'] for b in B_LIST]
    y_avg = [summary['regimes'][reg]['scales'][b]['d_pc_avg'] for b in B_LIST]
    y_blr = [summary['regimes'][reg]['scales'][b]['d_pc_blr'] for b in B_LIST]
    ax.plot(x, y_avg, 'o-', color=COLORS[reg], lw=2, ms=5, label=f'{reg} (avg)')
    ax.plot(x, y_blr, 's--', color=COLORS[reg], lw=1.6, ms=4.5, alpha=0.8)
ax.axvline(0.5, color='k', ls='--', lw=1.2, label=r'Nyquist $b/\lambda = 0.5$')
ax.set_title(r'(C) Phase-Coherence Metric $D_{\mathrm{PC}}$: Block-Avg (solid) vs Blur (dashed)', fontsize=10.5, fontweight='bold')
ax.set_xlabel(r'$b / \lambda_{\mathrm{char}}$')
ax.set_ylabel(r'$\|\chi_6^{\mathrm{GS}} - \chi_6^{\mathrm{GRF}}\|_2 / \|\chi_6^{\mathrm{GRF}}\|_2$')
ax.grid(alpha=0.25)
ax.legend(fontsize=7.5, ncol=2)

# Panel D: Signed Euler Integral I_6(b) and Percolation Quantile q_c(b)
ax = axes[1, 1]
for reg in REGIMES:
    x = [summary['regimes'][reg]['scales'][b]['b_over_lam'] for b in B_LIST]
    y_qc_avg = [summary['regimes'][reg]['scales'][b]['qc6_avg'] for b in B_LIST]
    y_qc_blr = [summary['regimes'][reg]['scales'][b]['qc6_blr'] for b in B_LIST]
    ax.plot(x, y_qc_avg, 'o-', color=COLORS[reg], lw=2, ms=5, label=f'{reg} (avg)')
    ax.plot(x, y_qc_blr, 's--', color=COLORS[reg], lw=1.5, ms=4.5, alpha=0.75)
ax.axhline(0.5, color='k', ls=':', lw=1.5, label='GRF percolation threshold ($q_c=0.5$)')
ax.axvline(0.5, color='gray', ls='--', lw=1.2)
ax.set_title(r'(D) Percolation Quantile $q_c(\chi_6=0)$: Block-Avg (solid) vs Blur (dashed)', fontsize=10.5, fontweight='bold')
ax.set_xlabel(r'$b / \lambda_{\mathrm{char}}$')
ax.set_ylabel(r'Percolation crossing quantile $q_c$')
ax.set_ylim(0.25, 0.85)
ax.grid(alpha=0.25)
ax.legend(fontsize=7.5, ncol=2)

plt.tight_layout()
fig.savefig('fig_v3_aliasing_vs_blur_rg.png', dpi=150)
fig.savefig(OUT_DIR / 'fig_v3_aliasing_vs_blur_rg.png', dpi=150)
plt.close(fig)

print('Saved fig_v3_duality_and_nyquist.png and fig_v3_aliasing_vs_blur_rg.png')
