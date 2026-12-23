#!/usr/bin/env python3
"""Figure for ATLAS CELL: the cutset discriminator's omega-axis blind manifold."""
import json, itertools
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

d = json.load(open('cutset_omega_blindness.json'))
B, C = d['partB'], d['partC']
A1, A2 = np.array(C['A1']), np.array(C['A2'])

def correct(A, mask):
    return sum(1 for i, j in itertools.combinations(range(A.shape[0]), 2)
               if mask[i] != mask[j] and A[i, j])

def cuts(A):
    n = A.shape[0]; out = []
    for bits in range(1, 2**n - 1):
        m = [(bits >> k) & 1 for k in range(n)]
        dS = correct(A, m)
        if dS: out.append((m, dS))
    return out

def opt(A, w, cs):
    return max(abs(sum(w[k] for k in range(6) if m[k])) / dS for m, dS in cs)

c1, c2 = cuts(A1), cuts(A2)
rng = np.random.default_rng(777)
gaps = []
for _ in range(3000):
    w = rng.normal(0, 1, 6); w -= w.mean()
    gaps.append(opt(A1, w, c1) - opt(A2, w, c2))
gaps = np.array(gaps)

K = np.array(B['K_matrix'])
fig, ax = plt.subplots(2, 2, figsize=(13.5, 9.5))
fig.suptitle("ATLAS CELL — Does the EMP-299 cutset discriminator go blind on the axis it froze?",
             fontsize=14, fontweight='bold', y=0.975)

# ---- A: variance hierarchy, corrected vs buggy vs SYN-062
a = ax[0, 0]
labels = ['cutset K_cut\n(CORRECTED)', 'cutset K_cut\n(buggy instrument)',
          'SYN-062 finite-horizon\nK_c estimator']
ratios = [B['ratio'], 2.0714, 0.340/0.162]
cols = ['#2b7bba', '#c0392b', '#7f8c8d']
bars = a.bar(labels, ratios, color=cols, edgecolor='black', linewidth=0.8)
a.axhline(1.0, color='black', ls='--', lw=1.4)
a.text(2.45, 1.03, 'P1 boundary: $\\sigma_E = \\sigma_G$', ha='right', fontsize=9)
for b, r in zip(bars, ratios):
    a.text(b.get_x()+b.get_width()/2, r+0.06, f'{r:.3f}', ha='center', fontsize=11, fontweight='bold')
a.set_ylabel('$\\sigma_E / \\sigma_G$ (omega noise / topology)')
a.set_title('A. P1 FALSIFIED — the cutset bound is topology-dominated\n(the buggy value falsely "converged" with SYN-062 to 1.3%)',
            fontsize=10.5, fontweight='bold')
a.set_ylim(0, 2.5); a.grid(axis='y', alpha=0.3)

# ---- B: crossed-design heatmap
b = ax[0, 1]
im = b.imshow(K, aspect='auto', cmap='viridis')
b.set_xlabel('$\\omega$ realization draw (m = 40, paired across graphs)')
b.set_ylabel('graph index (G = 13)')
b.set_title(f'B. Crossed (graph $\\times$ $\\omega$) design: rank stability\n'
            f'mean Spearman(frozen $\\omega_0$, $\\omega_d$) = {B["rank_corr_mean"]:.3f} '
            f'[{B["rank_corr_min"]:.2f}, {B["rank_corr_max"]:.2f}]', fontsize=10.5, fontweight='bold')
plt.colorbar(im, ax=b, label='exact $K_{cut}$')

# ---- C: cospectral sign reversal
c = ax[1, 0]
c.hist(gaps, bins=80, color='#8e44ad', edgecolor='black', linewidth=0.4, alpha=0.85)
c.axvline(0, color='black', ls='--', lw=1.6)
fp, fn = (gaps > 1e-12).mean(), (gaps < -1e-12).mean()
c.annotate(f'$K_{{cut}}(G_1) > K_{{cut}}(G_2)$: {fp:.3f}', xy=(0.97, 0.93), xycoords='axes fraction',
           ha='right', fontsize=10, color='#1f618d', fontweight='bold')
c.annotate(f'ORDER REVERSED: {fn:.3f}', xy=(0.97, 0.86), xycoords='axes fraction',
           ha='right', fontsize=10, color='#c0392b', fontweight='bold')
c.annotate(f'exactly degenerate: {1-fp-fn:.3f}', xy=(0.97, 0.79), xycoords='axes fraction',
           ha='right', fontsize=10, color='#555')
c.set_xlabel('$K_{cut}(G_1) - K_{cut}(G_2)$  (3000 independent $\\omega$ draws)')
c.set_ylabel('count')
c.set_title('C. P2 CONFIRMED — cospectral cutset ordering is $\\omega$-contingent\n'
            'same full Laplacian spectrum $[0, 0.7639, 2, 3, 3, 5.2361]$',
            fontsize=10.5, fontweight='bold')
c.grid(alpha=0.3)

# ---- D: the instrument's own blind manifold
e = ax[1, 1]
e.set_xlim(0, 1); e.set_ylim(0, 1); e.axis('off')
txt = ("D. A BLIND MANIFOLD IN MY OWN INSTRUMENT\n\n"
       "Original cut_edges() counted crossing edges only when\n"
       "the LOWER-index endpoint was in S, silently dropping\n"
       "cuts where S holds the higher-index endpoint.\n\n"
       "  independent-check mismatch:  96 / 124 six-node subsets\n"
       "  after fix:                    0 / 124\n\n"
       "Pre-fix output:  $\\sigma_E/\\sigma_G$ = 2.071  (P1 'passes')\n"
       "Post-fix output: $\\sigma_E/\\sigma_G$ = 0.683  (P1 FAILS)\n\n"
       "The bug manufactured agreement with SYN-062's\n"
       "independent 2.099 to within 1.3% — a FALSE\n"
       "CONVERGENCE that would have laundered an indexing\n"
       "asymmetry into a universality claim.\n\n"
       "The suspicious 0.5875 zero-gap fraction was the tell.\n\n"
       "VERDICT: the fixed-point recursion is NOT universal.\n"
       "It saturates for estimators already invariant along\n"
       "the frozen axis (ensemble variance), and persists at\n"
       "the level of the individual counterexample (ordering).")
e.text(0.0, 1.0, txt, va='top', ha='left', fontsize=10.1, family='monospace',
       bbox=dict(boxstyle='round,pad=0.6', facecolor='#fdf2e9', edgecolor='#e67e22', linewidth=1.5))

plt.tight_layout(rect=[0, 0, 1, 0.965])
fig.savefig('ATLAS_CUTSET_OMEGA_CELL.png', dpi=135)
print("WROTE ATLAS_CUTSET_OMEGA_CELL.png")
