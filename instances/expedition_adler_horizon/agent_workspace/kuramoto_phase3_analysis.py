#!/usr/bin/env python3
"""Rigorous Phase III+ analysis.

Q: Does degree heterogeneity (ROH) control Kuramoto saturation suppression,
   or does the normalized-Laplacian spectral gap lambda_2?

Data: local sweep (N=64) + World C sweep (N=64,128), 3 topology families.
Metrics: x = K/Kc_emp, ratio = r_sat / r_MF(x), suppression = 1 - ratio.
"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

local = json.load(open('kuramoto_topological_escape_phase3_fixed.json'))
worldc = json.load(open('keff_collapse_records_corrected.json'))

# normalise keys
for r in local:
    r.setdefault('k_mean', r.get('kbar')); r.setdefault('ROH', r.get('ROH'))
for r in worldc:
    r['ROH'] = r['k_mean'] ** 2 / r['k2_mean']

# de-duplicate: keep World C (multi-N) + local all_to_all N=64 for reference
records = []
for r in worldc:
    records.append(r)
for r in local:
    if r['topology'] == 'all_to_all' and r['N'] == 64:
        records.append(r)

TOPO = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
COL = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
MK = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}


def r_mf(x):
    return np.sqrt(np.clip(1 - 1 / x, 0, None))


# ---- per (topology,N) summary at x>=2 ----
print(f"{'topology':16s} {'N':>4s} {'ROH':>6s} {'lam2':>7s} {'Kc':>7s} "
      f"{'r_sat(6)':>8s} {'ratio(>=2)':>10s} {'supp':>6s}")
summ = []
for tp in TOPO:
    for N in sorted({r['N'] for r in records if r['topology'] == tp}):
        sub = [r for r in records if r['topology'] == tp and r['N'] == N]
        hi = [r for r in sub if r['x'] >= 2.0]
        ratio = float(np.mean([r['r_sat_mean'] / r_mf(r['x']) for r in hi]))
        r6 = [r for r in sub if abs(r['x'] - 6.0) < 1e-6]
        summ.append(dict(tp=tp, N=N, ROH=sub[0]['ROH'], lam2=sub[0]['lam2'],
                         Kc=sub[0]['Kc'], r6=r6[0]['r_sat_mean'] if r6 else np.nan,
                         ratio=ratio, supp=1 - ratio))
        s = summ[-1]
        print(f"{tp:16s} {N:4d} {s['ROH']:6.3f} {s['lam2']:7.4f} {s['Kc']:7.2f} "
              f"{s['r6']:8.3f} {s['ratio']:10.3f} {s['supp']:6.3f}")

# ---- predictor tests (all points x>=2) ----
hi = [r for r in records if r['x'] >= 2.0]
ratio_pt = np.array([r['r_sat_mean'] / r_mf(r['x']) for r in hi])
supp_pt = 1 - ratio_pt
cands = {
    'ROH': np.array([r['ROH'] for r in hi]),
    'lam2': np.array([r['lam2'] for r in hi]),
    '1/lam2': np.array([1 / r['lam2'] for r in hi]),
    'k_mean': np.array([r['k_mean'] for r in hi]),
    'Kc': np.array([r['Kc'] for r in hi]),
    'log Kc': np.log(np.array([r['Kc'] for r in hi])),
}
print('\n--- predictor correlations vs suppression (n=%d, x>=2) ---' % len(hi))
for name, v in cands.items():
    print(f'  corr({name:8s}, suppression) = {np.corrcoef(v, supp_pt)[0,1]:+.3f}')

# within-N=128 only (cleaner, single N)
hi128 = [r for r in records if r['x'] >= 2.0 and r['N'] == 128]
if len(hi128) >= 3:
    s128 = np.array([1 - r['r_sat_mean'] / r_mf(r['x']) for r in hi128])
    print('\n--- N=128 only (n=%d) ---' % len(hi128))
    for name, f in [('ROH', lambda r: r['ROH']), ('lam2', lambda r: r['lam2']),
                    ('Kc', lambda r: r['Kc'])]:
        v = np.array([f(r) for r in hi128])
        print(f'  corr({name:8s}, suppression) = {np.corrcoef(v, s128)[0,1]:+.3f}')

# ================= FIGURE =================
fig, axs = plt.subplots(1, 3, figsize=(19, 6))

# A: r_sat vs x, with MF line
xmf = np.linspace(1.001, 6, 400)
axs[0].plot(xmf, r_mf(xmf), 'k--', lw=2.2, label=r'MF $\sqrt{1-1/x}$')
for tp in TOPO:
    for N in sorted({r['N'] for r in records if r['topology'] == tp}):
        sub = sorted([r for r in records if r['topology'] == tp and r['N'] == N],
                     key=lambda r: r['x'])
        ls = '-' if N == 128 else '--'
        axs[0].errorbar([r['x'] for r in sub], [r['r_sat_mean'] for r in sub],
                        yerr=[r['r_sat_std'] for r in sub], marker=MK[tp], color=COL[tp],
                        ls=ls, lw=1.4, capsize=3, alpha=0.85,
                        label=f"{tp[:3]} N={N} (ROH={sub[0]['ROH']:.2f})")
axs[0].axvline(1, color='gray', ls=':', lw=1)
axs[0].set_xlim(0.9, 6.2); axs[0].set_ylim(0, 1.02)
axs[0].set_xlabel(r'$x = K/K_c^{\rm emp}$'); axs[0].set_ylabel(r'$r_{\rm sat}$')
axs[0].set_title('(A) Saturation vs reduced coupling'); axs[0].legend(fontsize=7.5, ncol=1)

# B: suppression vs ROH  and  vs lam2 (two y-axes style: scatter both, twin)
sub2 = [r for r in records if r['x'] == 6.0]
roh = np.array([r['ROH'] for r in sub2]); lam = np.array([r['lam2'] for r in sub2])
rs6 = np.array([r['r_sat_mean'] for r in sub2])
axb = axs[1]
axb2 = axb.twinx()
for tp in TOPO:
    m = [i for i, r in enumerate(sub2) if r['topology'] == tp]
    axb.scatter(roh[m], rs6[m], marker=MK[tp], color=COL[tp], s=150,
                edgecolor='k', zorder=3, label=tp)
    axb2.scatter(lam[m], rs6[m], marker=MK[tp], color=COL[tp], s=150,
                 facecolor='none', edgecolor=COL[tp], lw=2, zorder=3)
c1 = np.corrcoef(roh, rs6)[0, 1]; c2 = np.corrcoef(lam, rs6)[0, 1]
axb.set_xlabel(r'ROH $\langle k\rangle^2/\langle k^2\rangle$  (filled)', color='k')
axb2.set_xlabel(r'$\lambda_2(W/k_{\rm mean})$  (hollow)', color='gray')
axb.set_ylabel(r'$r_{\rm sat}$ at $x=6$')
axb.set_title(f'(B) $r_{{\\rm sat}}(x{{=}}6)$: corr(ROH)={c1:+.2f}, corr($\\lambda_2$)={c2:+.2f}')
axb.legend(fontsize=8, loc='lower right')

# C: suppression heatmap-ish bar per (topology,N)
labels = [f"{s['tp'][:3]}\nN={s['N']}" for s in summ]
xs = np.arange(len(summ))
axs[2].bar(xs, [s['supp'] for s in summ],
           color=[COL[s['tp']] for s in summ], alpha=0.85, edgecolor='k')
for i, s in enumerate(summ):
    axs[2].text(i, s['supp'] + 0.005, f"{s['supp']:.2f}", ha='center', fontsize=8)
axs[2].set_xticks(xs); axs[2].set_xticklabels(labels, fontsize=8)
axs[2].set_ylabel(r'Suppression $1-\langle r_{\rm sat}/r_{\rm MF}\rangle$ ($x\geq2$)')
axs[2].set_title('(C) Saturation suppression by topology & N')

fig.suptitle('Kuramoto Topological Escape Phase III+ — onset set by $\\lambda_2$, '
             'saturation suppression NOT explained by ROH', fontsize=13.5)
fig.tight_layout()
fig.savefig('kuramoto_topological_escape_phase3.png', dpi=175, bbox_inches='tight')
print('\nSaved kuramoto_topological_escape_phase3.png')

json.dump(summ, open('kuramoto_phase3_summary.json', 'w'), indent=1)
print('Saved kuramoto_phase3_summary.json')
