import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.network_topology import generate_topology

d = json.load(open('kuramoto_phase3_data.json'))
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
COL = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
MK  = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}

stats = {}
for tp in TOPOS:
    s = sorted([r for r in d if r['topology'] == tp], key=lambda r: r['K'])
    A = generate_topology(tp, 64, seed=42).astype(float)
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    stats[tp] = {'lam2_comb': ev[1], 'lam_max': ev[-1], 'k_mean': A.sum(1).mean(),
                 'K': np.array([r['K'] for r in s]), 'Y': np.array([r['r_sat_mean'] for r in s])}

reductions = {
    'lam2 (comb)': lambda tp: stats[tp]['lam2_comb'],
    'lambda_max': lambda tp: stats[tp]['lam_max'],
    'mean_degree': lambda tp: stats[tp]['k_mean'],
}

def resid(red, alpha):
    Xs = {tp: stats[tp]['K'] * red(tp) ** alpha for tp in TOPOS}
    lo, hi = max(X.min() for X in Xs.values()), min(X.max() for X in Xs.values())
    if hi <= lo: return 1.0
    g = np.linspace(lo, hi, 200); Yg = []
    for tp in TOPOS:
        o = np.argsort(Xs[tp]); Yg.append(np.interp(g, Xs[tp][o], stats[tp]['Y'][o]))
    Yg = np.array(Yg)
    return float(np.mean(Yg.std(0)) / (Yg.max() - Yg.min() + 1e-12))

fig, axs = plt.subplots(1, 3, figsize=(18, 5.5))
summary = {}
for i, (name, red) in enumerate(reductions.items()):
    alphas = np.linspace(0.2, 2.0, 60)
    res = np.array([resid(red, a) for a in alphas])
    astar = float(alphas[np.argmin(res)])
    summary[name] = {'alpha_star': astar, 'residual_assigned': resid(red, astar), 'residual_alpha1': resid(red, 1.0)}
    for tp in TOPOS:
        axs[i].plot(stats[tp]['K'] * red(tp) ** astar, stats[tp]['Y'], MK[tp], color=COL[tp], label=tp)
    axs[i].set_title('%s | a*=%.2f (res=%.3f vs a=1 res=%.3f)' % (name, astar, summary[name]['residual_assigned'], summary[name]['residual_alpha1']))
    axs[i].set_xlabel('x = K * red^a*'); axs[i].set_ylabel('r_sat'); axs[i].legend(); axs[i].grid(alpha=0.3)
fig.suptitle('Phase III+: which topological reduction collapses r_sat? (exponent-optimized)', fontsize=13)
fig.tight_layout(); fig.savefig('kuramoto_reduction_candidates.png', dpi=170, bbox_inches='tight')
json.dump(summary, open('kuramoto_reduction_candidates.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
