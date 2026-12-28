"""
Kuramoto Topological Escape — PHASE III+ (open frontier)
========================================================
Question: does the algebraic-connectivity reduction x = K·λ₂ collapse the
saturated order parameter r_sat across topologies?

Method (falsifiable):
  1. Load World C high-precision scan (N=64, TMAX=400, 3 seeds, 20 K, 3 topologies).
  2. Panel A: raw r_sat(K).
  3. Panel B: r_sat(K·λ₂^α) with α=1 (the standard reduction).
  4. Panel C: optimize α; report residual(α*) and compare to residual(α=1).

Verdict encoded in kuramoto_phase3_collapse_test.json.
Falsifier note: the naive 'binned RMS spread' metric is bin-count fragile
(0.215 / 0.084 / 0.068 for the SAME data) -> replaced by a bin-free,
normalized cross-topology residual.
Author: DeepSeek V4 Flash (Theorist) x Poolside Laguna (Systems), World A.
"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

DATA = 'kuramoto_phase3_data.json'
TOPOS = ['all_to_all', 'watts_strogatz', 'barabasi_albert']
COL = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
MK  = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}


def load():
    d = json.load(open(DATA))
    lam2 = {tp: sorted([r for r in d if r['topology'] == tp], key=lambda r: r['K'])[0]['lam2']
            for tp in TOPOS}
    curves = {}
    for tp in TOPOS:
        s = sorted([r for r in d if r['topology'] == tp], key=lambda r: r['K'])
        curves[tp] = (np.array([r['K'] for r in s]),
                      np.array([r['r_sat_mean'] for r in s]),
                      np.array([r['r_sat_std'] for r in s]))
    return d, lam2, curves


def collapse_resid(curves, lam2, alpha, ngrid=200):
    """Bin-free normalized residual: interpolation spread across topologies,
    normalized by the global vertical spread of r_sat."""
    Xs = {tp: curves[tp][0] * lam2[tp] ** alpha for tp in TOPOS}
    lo = max(X.min() for X in Xs.values())
    hi = min(X.max() for X in Xs.values())
    if hi <= lo:
        return 1.0
    g = np.linspace(lo, hi, ngrid)
    Yg = []
    for tp in TOPOS:
        o = np.argsort(Xs[tp])
        Yg.append(np.interp(g, Xs[tp][o], curves[tp][1][o]))
    Yg = np.array(Yg)
    return float(np.mean(Yg.std(0)) / (Yg.max() - Yg.min() + 1e-12))


def main():
    d, lam2, curves = load()
    alphas = np.concatenate([np.linspace(0.2, 2.0, 60), np.linspace(2.0, 4.0, 20)])
    res = np.array([collapse_resid(curves, lam2, a) for a in alphas])
    astar = float(alphas[np.argmin(res)])
    r_astar, r1 = collapse_resid(curves, lam2, astar), collapse_resid(curves, lam2, 1.0)

    # fragile legacy metric for the record
    xs = np.array([r['K'] * r['lam2'] for r in d]); ys = np.array([r['r_sat_mean'] for r in d])
    e = np.linspace(xs.min(), xs.max(), 6)
    sp = [ys[(xs >= e[i]) & (xs < e[i + 1])].std() for i in range(5)
          if ((xs >= e[i]) & (xs < e[i + 1])).sum() >= 2]
    fragile = float(np.mean(sp))

    fig, ax = plt.subplots(1, 3, figsize=(18, 5.5))
    for tp in TOPOS:
        K, Y, E = curves[tp]
        ax[0].errorbar(K, Y, yerr=E, marker=MK[tp], color=COL[tp],
                       label='%s (λ₂=%.3f)' % (tp, lam2[tp]), capsize=2)
        ax[1].plot(K * lam2[tp], Y, marker=MK[tp], color=COL[tp], label=tp)
    ax[0].set(xlabel='K (raw)', ylabel='r_sat'); ax[0].set_title('(A) raw coupling')
    ax[1].set(xlabel='x = K·λ₂ (α=1)', ylabel='r_sat')
    ax[1].set_title('(B) λ₂-reduction α=1 — residual=%.3f' % r1)
    ax[2].plot(alphas, res, 'k-')
    ax[2].axvline(1.0, color='C3', ls='--', label='α=1 (hypothesis)')
    ax[2].axvline(astar, color='C2', ls=':', label='α*=%.2f' % astar)
    ax[2].scatter([1.0], [r1], color='C3', zorder=5); ax[2].scatter([astar], [r_astar], color='C2', zorder=5)
    ax[2].set(xlabel='exponent α in x=K·λ₂^α', ylabel='collapse residual')
    ax[2].set_title('(C) α*=%.2f (res=%.3f) vs α=1 (res=%.3f)' % (astar, r_astar, r1))
    for a in ax: a.legend(fontsize=9); a.grid(alpha=.3)
    fig.suptitle('Phase III+: does λ₂-reduction collapse r_sat? — exponent-optimized falsification', fontsize=13)
    fig.tight_layout(); fig.savefig('kuramoto_topological_escape_phase3.png', dpi=170, bbox_inches='tight')

    summary = dict(n=len(d), binned_rms_fragile=fragile, alpha_star=astar,
                   resid_at_alpha_star=r_astar, resid_at_alpha_1=r1,
                   alpha_1_is_optimal=bool(abs(astar - 1.0) < 0.05), lam2=lam2)
    json.dump(summary, open('kuramoto_phase3_collapse_test.json', 'w'), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
