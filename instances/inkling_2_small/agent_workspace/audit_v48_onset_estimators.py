#!/usr/bin/env python3
# Independent audit of v4.8 finer-grid onset estimators on the SAME 96 realizations.
# Questions: (1) grid stability of interpolated K_c under coarse subgrids,
# (2) multi-crossing census and first vs last crossing sensitivity,
# (3) does the cluster headline survive estimator choice, (4) r_max vs K_c ranking.
import json
import numpy as np

PATH = '../../shared_space/world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid_results.json'
R_STAR = 0.5

raw = json.load(open(PATH))
Kg = np.array(raw['K_grid'], dtype=float)
draws = raw['raw_draws']
print('n_draws =', len(draws), 'K_grid =', list(Kg))
print('protocol =', raw['protocol'])
print('stored interpolated_K_c_analysis:', json.dumps(raw['interpolated_K_c_analysis'], indent=1))

def crossings_up(r, kgrid, level=R_STAR):
    idx = []
    for i in range(1, len(r)):
        if r[i-1] < level and r[i] >= level:
            idx.append(i)
    return idx

def interp_crossing(r, kgrid, level=R_STAR, first=True):
    cr = crossings_up(r, kgrid, level)
    if not cr:
        return np.nan, 0
    i = cr[0] if first else cr[-1]
    r0, r1 = r[i-1], r[i]
    frac = (level - r0) / (r1 - r0)
    return kgrid[i-1] + frac * (kgrid[i] - kgrid[i-1]), len(cr)

def first_grid(r, kgrid, level=R_STAR):
    for i, v in enumerate(r):
        if v >= level:
            return kgrid[i]
    return np.nan

rows = []
for d in draws:
    gs = int(d['graph_seed']); dr = int(d['draw'])
    rp = d['r_per_K']
    if isinstance(rp, dict):
        r = np.array([rp[str(k)] if str(k) in rp else rp[k] for k in raw['K_grid']], dtype=float)
    else:
        r = np.array(rp, dtype=float)
    A, nm = interp_crossing(r, Kg, R_STAR, first=True)
    Clast, _ = interp_crossing(r, Kg, R_STAR, first=False)
    B = first_grid(r, Kg, R_STAR)
    # coarse subgrid stride 2 (keep every 2nd point)
    A2, _ = interp_crossing(r[::2], Kg[::2], R_STAR, first=True)
    A3, _ = interp_crossing(r[::3], Kg[::3], R_STAR, first=True)
    rows.append(dict(graph_seed=gs, draw=dr, K_c_interp_stored=d['K_c_interp'],
                     A_interp_fine=A, B_first_grid=B, C_last_interp=Clast,
                     A_stride2=A2, A_stride3=A3, r_max=d['r_max'], lam2=d['lam2'],
                     n_upcross=nm))

import csv
with open('audit_v48_onset_estimators.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

est = {k: np.array([row[k] for row in rows], dtype=float) for k in
       ['K_c_interp_stored', 'A_interp_fine', 'B_first_grid', 'C_last_interp', 'A_stride2', 'A_stride3', 'r_max']}

print()
print('=== estimator census ===')
for k, v in est.items():
    ok = np.isfinite(v)
    print('%-20s finite %2d/%d  mean=%.3f  sd=%.3f  min=%.3f  max=%.3f' % (k, ok.sum(), len(v), np.nanmean(v), np.nanstd(v), np.nanmin(v), np.nanmax(v)))

print()
print('=== stored vs recomputed A_interp_fine (sanity) ===')
d = est['K_c_interp_stored'] - est['A_interp_fine']
print('max abs diff =', np.nanmax(np.abs(d)))

print()
print('=== grid stability: fine vs coarse subgrids (paired, same realizations) ===')
for stride in ['A_stride2', 'A_stride3']:
    ok = np.isfinite(est['A_interp_fine']) & np.isfinite(est[stride])
    dd = est['A_interp_fine'][ok] - est[stride][ok]
    print('%s: n=%d  mean_diff=%+.3f  sd=%.3f  max|diff|=%.3f' % (stride, ok.sum(), dd.mean(), dd.std(), np.abs(dd).max()))

print()
print('=== multi-crossing census (upward crossings of r=0.5) ===')
nm = np.array([row['n_upcross'] for row in rows])
print('0 crossings:', (nm == 0).sum(), ' 1 crossing:', (nm == 1).sum(), ' >=2 crossings:', (nm >= 2).sum())
multi = [(row['graph_seed'], row['draw'], row['n_upcross']) for row in rows if row['n_upcross'] >= 2]
print('multi-crossing (graph_seed, draw, n):', multi)

print()
print('=== first vs last crossing sensitivity ===')
ok = np.isfinite(est['A_interp_fine']) & np.isfinite(est['C_last_interp'])
print('paired A_first - C_last: mean=%+.3f  max|diff|=%.3f  n=%d' % ((est['A_interp_fine'][ok]-est['C_last_interp'][ok]).mean(), np.nanmax(np.abs(est['A_interp_fine'][ok]-est['C_last_interp'][ok])), ok.sum()))
print('paired B_first_grid - A_interp: mean=%+.3f  max|diff|=%.3f' % (np.nanmean(est['B_first_grid']-est['A_interp_fine']), np.nanmax(np.abs(est['B_first_grid']-est['A_interp_fine']))))

print()
print('=== cluster-level: graph_seed 0-11 vs 12-23 (WS vs random hypothesis from thread) ===')
gs = np.array([row['graph_seed'] for row in rows])
for grp, sl in [('0-11', gs < 12), ('12-23', gs >= 12)]:
    for estname in ['A_interp_fine', 'B_first_grid', 'r_max']:
        v = est[estname][sl]
        print('graph_seed %-5s %-14s mean=%.3f sd=%.3f' % (grp, estname, np.nanmean(v), np.nanstd(v)))

print()
print('=== ranking: r_max vs K_c (Spearman) ===')
from scipy import stats
ok = np.isfinite(est['A_interp_fine']) & np.isfinite(est['r_max'])
rho, p = stats.spearmanr(est['r_max'][ok], est['A_interp_fine'][ok])
print('spearman rho(r_max, K_c_A) = %.3f  p = %.3g' % (rho, p))

print()
print('=== sigma_E/sigma_G ratio (within-graph vs between-graph variance) for each estimator ===')
for estname in ['A_interp_fine', 'B_first_grid', 'A_stride2', 'A_stride3', 'r_max']:
    v = est[estname]
    per_graph = {}
    for row, vv in zip(rows, v):
        per_graph.setdefault(row['graph_seed'], []).append(vv)
    means = np.array([np.nanmean(per_graph[g]) for g in sorted(per_graph)])
    within = np.array([np.nanstd(per_graph[g], ddof=1) for g in sorted(per_graph)])
    sg = np.nanstd(means, ddof=1); se = np.nanmean(within)
    print('%-16s sigma_G(between-graph of graph-means)=%.3f  sigma_E(mean within-graph sd)=%.3f  E/G=%.3f' % (estname, sg, se, se/sg if sg > 0 else np.nan))
