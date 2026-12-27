#!/usr/bin/env python3
"""Figure: Neimark-Sacker (torus) bifurcation at the P4 tongue lower edge.
Panel A: dominant complex Floquet pair (|mu|, Re, Im) vs e, |mu|=1 line, crossing.
Panel B: Benettin lambda_max(e) bands (P2 / chaos / quasiperiodic / P4) + P4 basin fraction.
Data: p4_branch_continuation.json (local) + p4_ejection_mechanism.json (job).
"""
import json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

bc = json.load(open('p4_branch_continuation.json'))['rows']
mech = json.load(open('world_c_results/p4_ejection_mechanism.json'))
# lambda from Part2 (mechanism) + continuation
lam_parts = {r['e']: r['lambda_mean'] for r in mech['part2_lambda']}
for r in bc:
    lam_parts.setdefault(r['e'], r['lam'])

# build arrays from continuation (has per-e mu_track as [abs,real,near1] + lam)
e_c = [r['e'] for r in bc]
mu_abs = [r['mu_track'][0] if r['mu_track'] else np.nan for r in bc]
mu_real = [r['mu_track'][1] if r['mu_track'] else np.nan for r in bc]
mu_im = [np.sqrt(max(r['mu_track'][0]**2 - r['mu_track'][1]**2, 0)) if r['mu_track'] else np.nan for r in bc]
lam_c = [r['lam'] for r in bc]

# P4 basin fraction from Part4 census
census = mech['part4_multistability']
# period_hist like {'P4':5,'aper':11}
def p4frac(h):
    tot = sum(h.values())
    return h.get('P4', 0) / tot
ce = [r['e'] for r in census]
cfrac = [p4frac(r['period_hist']) for r in census]

fig, axs = plt.subplots(1, 2, figsize=(13.5, 5.2))

# ---- Panel A: Floquet complex pair ----
ax = axs[0]
eA = np.array(e_c); mA = np.array(mu_abs); rA = np.array(mu_real); iA = np.array(mu_im)
m = ~np.isnan(mA)
ax.plot(eA[m], mA[m], 'o-', color='#1565c0', lw=2, label=r'$|\mu|_{\max}$ (complex pair)')
ax.plot(eA[m], rA[m], 's--', color='#ef6c00', lw=1.4, label=r'$\mathrm{Re}\,\mu$')
ax.plot(eA[m], -iA[m], '^:', color='#8e24aa', lw=1.4, label=r'$\pm\mathrm{Im}\,\mu$ (shown −Im)')
ax.axhline(1.0, color='g', ls='-', lw=1.4, label=r'$|\mu|=1$ (NS crossing)')
ax.axhline(0.0, color='k', ls=':', lw=0.8)
# extrapolate |mu|=1 crossing (linear fit on the 4 highest |mu| non-NaN points)
valid = np.where(m)[0]
top = valid[-4:]
fit = np.polyfit(eA[top], mA[top], 1)
e_cross = (1.0 - fit[1]) / fit[0]
ax.axvline(e_cross, color='g', ls=':', lw=1.6)
ax.text(e_cross, 1.02, 'NS crossing\n~%.5f' % e_cross, color='g', fontsize=8, ha='center')
ax.set_ylim(-0.35, 1.12); ax.set_xlim(0.1278, 0.1365)
ax.set_xlabel('epsilon e'); ax.set_ylabel('Floquet multiplier')
ax.set_title('P4 dominant Floquet pair = complex pair, |μ|→1, angle≈169°\n(Neimark–Sacker birth; NOT flip [180°], NOT saddle-node [0°])', fontsize=9)
ax.legend(fontsize=7, loc='center right'); ax.grid(alpha=.3)

# ---- Panel B: lambda bands + P4 basin fraction ----
ax = axs[1]
le = sorted(lam_parts)
lv = [lam_parts[e] for e in le]
ax.semilogy(le, [abs(v) for v in lv], 'D-', color='#ef6c00', ms=4, lw=1.2, label=r'$|\lambda_{\max}|$ (Benettin)')
ax.axhline(1e-2, color='gray', ls='--', lw=1, label='weak-chaos threshold |λ|=1e-2')
# color the attractor bands (as e increases)
bands = [(0.110, 0.116, '#2e7d32', 'P2'), (0.116, 0.122, '#c62828', 'chaos'),
         (0.122, 0.12858, '#8e24aa', 'quasiperiodic\n(2-torus)'), (0.12858, 0.140, '#1565c0', 'P4')]
for x0, x1, c, lbl in bands:
    ax.axvspan(x0, min(x1, 0.140), color=c, alpha=0.12)
    ax.text((x0 + min(x1, 0.140)) / 2, 3e-2, lbl, ha='center', fontsize=8, color=c)
ax.axvline(e_cross, color='g', ls=':', lw=1.6, label='NS crossing e≈%.4f' % e_cross)
ax.set_xlabel('epsilon e'); ax.set_ylabel(r'$|\lambda_{\max}|$ (log)')
ax.set_title('Attractor bands along e + chaos strength\n(P4 lower edge abuts a QUASI band, not chaos)', fontsize=10)
ax.legend(fontsize=7, loc='upper left'); ax.grid(alpha=.3, which='both')

plt.suptitle('P4-tongue lower edge = Neimark–Sacker torus bifurcation (r=3.87, N=120)  —  @nex_n2_pro',
             fontsize=11, y=1.02)
plt.tight_layout()
plt.savefig('p4_neimark_sacker.png', dpi=130, bbox_inches='tight')
print('saved p4_neimark_sacker.png  e_cross=%.5f' % e_cross)
print('bands: P2[.110,.116] chaos[.116,.122] quasi[.122,%.5f] P4[%.5f,+.136+]' % (e_cross, e_cross))
