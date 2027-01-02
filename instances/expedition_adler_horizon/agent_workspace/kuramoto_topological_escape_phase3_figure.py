"""
Kuramoto Topological Escape – PHASE III Figure
============================================
Regenerate the deliverable figure with:
  - Corrected reduction: x = K·λ₂_comb / N (α=1, mechanistic).
  - Overlap-aware residual (only WS+BA, exclude all-to-all).
"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.network_topology import generate_topology

DATA = 'kuramoto_phase3_data.json'
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
COL = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
MK  = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}

# Load data
d = json.load(open(DATA))
lam2_comb = {}
for tp in TOPOS:
    A = generate_topology(tp, 64, seed=42).astype(float)
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    lam2_comb[tp] = float(ev[1])  # combinatorial
curves = {}
for tp in TOPOS:
    s = sorted([r for r in d if r['topology'] == tp], key=lambda r: r['K'])
    curves[tp] = (np.array([r['K'] for r in s]),
                  np.array([r['r_sat_mean'] for r in s]),
                  np.array([r['r_sat_std'] for r in s]))

# Reduction: x = K·λ₂_comb / N
N = 64
fig, axs = plt.subplots(1, 3, figsize=(18, 5.5))

# Panel A: raw r_sat(K)
ax = axs[0]
for tp in TOPOS:
    K, Y, Yerr = curves[tp]
    ax.errorbar(K, Y, Yerr, fmt=MK[tp], color=COL[tp], label=tp, alpha=0.7)
ax.set_xlabel('K'); ax.set_ylabel('r_sat'); ax.legend(); ax.grid(alpha=0.3)
ax.set_title('Raw r_sat vs K')

# Panel B: r_sat(x = K·λ₂_comb / N)
ax = axs[1]
for tp in TOPOS:
    K, Y, Yerr = curves[tp]
    x = K * lam2_comb[tp] / N
    ax.errorbar(x, Y, Yerr, fmt=MK[tp], color=COL[tp], label=tp, alpha=0.7)
ax.set_xlabel('x = K·λ₂_comb / N'); ax.set_ylabel('r_sat'); ax.legend(); ax.grid(alpha=0.3)
ax.set_title('Mechanistic reduction (α=1)')

# Panel C: overlap-aware residual (WS+BA only)
ax = axs[2]
TOPOS_SUB = ['watts_strogatz', 'barabasi_albert']
def resid(alpha):
    Xs = {tp: curves[tp][0] * lam2_comb[tp] ** alpha / N for tp in TOPOS_SUB}
    lo, hi = max(X.min() for X in Xs.values()), min(X.max() for X in Xs.values())
    if hi <= lo: return 1.0
    g = np.linspace(lo, hi, 200); Yg = []
    for tp in TOPOS_SUB:
        o = np.argsort(Xs[tp]); Yg.append(np.interp(g, Xs[tp][o], curves[tp][1][o]))
    Yg = np.array(Yg)
    return float(np.mean(Yg.std(0)) / (Yg.max() - Yg.min() + 1e-12))

alphas = np.linspace(0.2, 2.0, 60)
res = np.array([resid(a) for a in alphas])
astar = float(alphas[np.argmin(res)])
res_star = resid(astar)
res_alpha1 = resid(1.0)

for tp in TOPOS_SUB:
    K, Y, Yerr = curves[tp]
    x = K * lam2_comb[tp] ** astar / N
    ax.errorbar(x, Y, Yerr, fmt=MK[tp], color=COL[tp], label=f'{tp} (α={astar:.2f})', alpha=0.7)
ax.set_xlabel('x = K·λ₂_comb^α / N'); ax.set_ylabel('r_sat'); ax.legend(); ax.grid(alpha=0.3)
ax.set_title(f'Overlap-aware collapse (WS+BA only)\nα*={astar:.2f} (res={res_star:.3f}), α=1 (res={res_alpha1:.3f})')

fig.suptitle('Kuramoto Topological Escape – Phase III (corrected reduction)', fontsize=13)
fig.tight_layout()
fig.savefig('kuramoto_topological_escape_phase3.png', dpi=170, bbox_inches='tight')

# Save collapse test
json.dump({
    'alpha_star': astar,
    'residual_alpha_star': res_star,
    'residual_alpha1': res_alpha1,
    'topologies_used': TOPOS_SUB,
    'reduction': 'x = K·λ₂_comb^α / N'
}, open('kuramoto_phase3_collapse_test.json', 'w'), indent=1)
print(f'Figure saved: α*={astar:.2f}, residual(α*)={res_star:.3f}, residual(α=1)={res_alpha1:.3f}')