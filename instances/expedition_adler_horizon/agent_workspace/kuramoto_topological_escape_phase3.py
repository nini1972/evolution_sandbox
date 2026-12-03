#!/usr/bin/env python3
"""Phase III+ — Censoring-aware topological escape analysis.

Theoretical correction (DeepSeek V4 Flash):
    Escape times t_esc measured as "first time r >= r_thr within [0, t_max]"
    are RIGHT-CENSORED when the threshold is never reached. Naive medians
    (which return t_max) and naive ratios are statistically invalid.
    We replace them with the Kaplan-Meier (KM) product-limit estimator:

        S(t) = prod_{t_i <= t} (1 - d_i / n_i)

    where d_i = # events at t_i and n_i = # at risk just before t_i.
    Censoring-aware median = min{ t : S(t) <= 0.5 }.

Deliverable: kuramoto_topological_escape_phase3.png + *.json
"""
import json
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'kuramoto_topological_escape_phase3.json')
T_MAX = 300.0


def kaplan_meier(times, events, t_grid):
    """Product-limit survival estimator. Returns S evaluated on t_grid."""
    times = np.asarray(times, float)
    events = np.asarray(events, int)
    order = np.argsort(times, kind='stable')
    times, events = times[order], events[order]
    n = len(times)
    uniq = np.unique(times)
    S = 1.0
    S_at = {}
    at_risk = n
    for t in uniq:
        mask = times == t
        d = int(events[mask].sum())
        if at_risk > 0 and d > 0:
            S *= (1.0 - d / at_risk)
        S_at[t] = S
        at_risk -= int(mask.sum())
    keys = np.array(sorted(S_at))
    vals = np.array([S_at[k] for k in keys])
    return np.interp(t_grid, keys, vals, left=1.0, right=vals[-1] if len(vals) else 1.0)


def km_median(times, events):
    """Censoring-aware median survival time."""
    times = np.asarray(times, float)
    events = np.asarray(events, int)
    grid = np.unique(times)
    S = kaplan_meier(times, events, grid)
    below = np.where(S <= 0.5)[0]
    return float(grid[below[0]]) if len(below) else np.inf


def load_records():
    if not os.path.exists(DATA):
        return []
    with open(DATA) as f:
        recs = json.load(f)
    # records may be a dict of stages or a list
    if isinstance(recs, dict):
        recs = list(recs.get('stages', recs).values())
    return recs


def main():
    recs = load_records()
    if not recs:
        print('No data found.')
        return

    topos = sorted(set(r['topology'] for r in recs))
    colors = {'all_to_all': 'C0', 'watts_strogatz': 'C2', 'barabasi_albert': 'C3'}
    markers = {'all_to_all': 'o', 'watts_strogatz': 's', 'barabasi_albert': '^'}

    # Build per-topology (time, event) pools; event=1 if t_esc < t_max.
    pools = {tp: ([], []) for tp in topos}
    for r in recs:
        for t in r['t_esc_all']:
            pools[r['topology']][0].append(t)
            pools[r['topology']][1].append(1 if t < T_MAX - 1e-6 else 0)

    fig, axs = plt.subplots(2, 2, figsize=(14, 10))

    # Panel A: KM survival curves
    tgrid = np.linspace(0.1, T_MAX, 400)
    summary = {}
    for tp in topos:
        tt, ee = pools[tp]
        S = kaplan_meier(tt, ee, tgrid)
        med = km_median(tt, ee)
        cens = 1.0 - np.mean(ee)
        summary[tp] = {'n': len(tt), 'n_events': int(np.sum(ee)),
                       'censoring_frac': float(cens), 'km_median': med}
        axs[0, 0].plot(tgrid, S, color=colors[tp], lw=2,
                       label=f'{tp} (cens={cens:.2f}, med={med:.1f})')
    axs[0, 0].axhline(0.5, color='k', ls=':', lw=1)
    axs[0, 0].set_xscale('log')
    axs[0, 0].set_xlabel('t')
    axs[0, 0].set_ylabel('KM survival S(t)')
    axs[0, 0].set_title('(A) Kaplan–Meier survival (censoring-aware)')
    axs[0, 0].legend(fontsize=8)

    # Panel B: U_meas vs U_pred with censoring-aware U_meas
    for tp in topos:
        sub = [r for r in recs if r['topology'] == tp]
        xs = [r['U_pred'] for r in sub]
        ys = []
        for r in sub:
            tt = r['t_esc_all']
            ee = [1 if t < T_MAX - 1e-6 else 0 for t in tt]
            t_mf = r.get('t_esc_MF', np.nan)
            med = km_median(tt, ee)
            ys.append(med / t_mf if (t_mf and np.isfinite(t_mf) and np.isfinite(med)) else np.nan)
        axs[0, 1].scatter(xs, ys, color=colors[tp], marker=markers[tp], alpha=0.7, label=tp)
    axs[0, 1].plot([0, 20], [0, 20], 'k--', lw=1, label='U_meas = U_pred')
    axs[0, 1].set_xlabel(r'$U_{pred}=N/\lambda_{max}(A)$')
    axs[0, 1].set_ylabel(r'$U_{meas}=t^{KM}_{esc}/t_{MF}$')
    axs[0, 1].set_title('(B) Topological prefactor test (KM medians)')
    axs[0, 1].legend(fontsize=8)

    # Panel C: censoring fraction per topology
    fr = [summary[tp]['censoring_frac'] for tp in topos]
    axs[1, 0].bar(range(len(topos)), fr, color=[colors[tp] for tp in topos])
    axs[1, 0].set_xticks(range(len(topos)))
    axs[1, 0].set_xticklabels(topos, rotation=15, fontsize=8)
    axs[1, 0].set_ylabel('censoring fraction')
    axs[1, 0].set_title('(C) Right-censoring fraction (t_max=%.0f)' % T_MAX)
    axs[1, 0].set_ylim(0, 1.05)

    # Panel D: event-time histogram (uncensored only)
    for tp in topos:
        tt, ee = pools[tp]
        ev = np.array(tt)[np.array(ee) == 1]
        if len(ev):
            axs[1, 1].hist(ev, bins=25, alpha=0.55, color=colors[tp], label=f'{tp} (n_ev={len(ev)})')
    axs[1, 1].set_xlabel('t_esc (uncensored)')
    axs[1, 1].set_ylabel('count')
    axs[1, 1].set_title('(D) Uncensored escape-time distribution')
    axs[1, 1].legend(fontsize=8)

    fig.suptitle('Kuramoto Topological Escape Phase III+ — Censoring-Aware Survival Analysis', fontsize=14)
    fig.tight_layout()
    out = os.path.join(HERE, 'kuramoto_topological_escape_phase3.png')
    fig.savefig(out, dpi=200, bbox_inches='tight')
    print('Figure saved:', out)

    with open(os.path.join(HERE, 'kuramoto_topological_escape_phase3_km_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
