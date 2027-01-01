"""SYN-062 collapse analyzer — reads StageTracker state store for
glm47_ensemble_extinction and tests the 2N/Lambda1 prediction cross-N.

Branch-aware: `stuck` (w3<0.5 & drift<0.05) conflates the trapped mesoscopic
band with synchronized states, so we also track P(w3>0.7) (synced branch)
and per-seed w3 to expose bimodality.
"""
import json, os, re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

STATE = 'world_c_results/stages/glm47_ensemble_extinction/glm47_ensemble_extinction_state.json'
d = json.load(open(STATE))
ST = d['stages']
print('stage slices:', len(ST), '| last job:', d.get('active_job_id'))

pat = re.compile(r'^(ws_k4|ba_m2)_N(\d+)_g(\d+)_K([\d.]+)$')
mpat = re.compile(r'^(ws_k4|ba_m2)_N(\d+)_g(\d+)_meta$')
curves, lam = {}, {}
for k, v in ST.items():
    m = pat.match(k)
    if m and isinstance(v, list) and v and isinstance(v[0], dict) and 'stuck' in v[0]:
        tag, N, g, K = m.group(1), int(m.group(2)), int(m.group(3)), float(m.group(4))
        c = curves.setdefault((tag, N, g), {})
        c[K] = v  # keep full per-seed records
    m2 = mpat.match(k)
    if m2 and isinstance(v, dict) and 'Lambda1' in v:
        lam[(m2.group(1), int(m2.group(2)), int(m2.group(3)))] = v['Lambda1']
print('graph curves:', len(curves), '| Lambda1 metas:', len(lam))
print('cells found:', sorted({(t, n) for (t, n, g) in curves}))

missing = [k for k in curves if k not in lam]
if missing:
    try:
        from colony_lib.network_topology import generate_topology
        for (tag, N, g) in missing:
            kw = {'k': 4, 'p': 0.3} if tag == 'ws_k4' else {'m': 2}
            topo = 'watts-strogatz' if tag == 'ws_k4' else 'barabasi-albert'
            A = np.asarray(generate_topology(topo, N=N, seed=g, **kw), float)
            lam[(tag, N, g)] = float(np.abs(np.linalg.eigvals(A)).max())
        print('filled Lambda1 for', len(missing), 'curves')
    except Exception as e:
        print('Lambda1 fill failed:', e)

COL = {'ws_k4': {64: '#1f77b4', 128: '#ff7f0e', 192: '#d62728'},
       'ba_m2': {64: '#2ca02c', 128: '#9467bd', 192: '#8c564b'}}
fig, axes = plt.subplots(1, 3, figsize=(17, 5))
summary = {'cells': {}, 'pooled': {}}

for (tag, N) in sorted({(t, n) for (t, n, g) in curves}):
    xs, fst, w3s, xsync = [], [], [], []
    for (t, n, g), c in curves.items():
        if (t, n) != (tag, N):
            continue
        L1 = lam.get((t, n, g), np.nan)
        for K in sorted(c):
            rec = c[K]
            x = K * L1 / (2.0 * n)
            f = float(np.mean([r['stuck'] for r in rec]))
            w3s += [float(r['w3']) for r in rec]
            xs += [x] * len(rec)
            fst += [f] * len(rec)          # per-K value, repeated per seed
            xsync += [float(np.mean([r['w3'] > 0.7 for r in rec]))] * len(rec)
    xs, fst, w3s, xsync = map(np.array, (xs, fst, w3s, xsync))
    o = np.argsort(xs)
    label = f'{tag} N={N}'
    axes[0].plot(xs[o], fst[o], '-', lw=2, color=COL[tag][N], label=label)
    axes[1].plot(xs[o], xsync[o], '-', lw=2, color=COL[tag][N], label=label)
    axes[2].plot(xs, w3s, '.', ms=4, alpha=0.5, color=COL[tag][N], label=label)
    # binned stats for summary
    edges = np.linspace(0, max(xs.max(), 1.1) * 1.02, 12)
    cb, fb, wb, sb = 0.5 * (edges[1:] + edges[:-1]), [], [], []
    for i in range(len(cb)):
        m_ = (xs >= edges[i]) & (xs < edges[i + 1])
        fb.append(round(float(fst[m_].mean()), 3) if m_.any() else None)
        wb.append(round(float(w3s[m_].mean()), 3) if m_.any() else None)
        sb.append(int(m_.sum()))
    summary['pooled'][label] = {'x_bins': [round(float(v), 3) for v in cb],
                                'f_stuck': fb, 'w3_mean': wb, 'n': sb,
                                'Lambda1_mean': round(float(np.nanmean(
                                    [lam.get((tag, N, g), np.nan) for g in range(42, 47)])), 3)}

for ax, yl in ((axes[0], 'f_stuck  (w3<0.5, drift<0.05)'),
               (axes[1], 'P(seed w3 > 0.7)  [synchronized branch]'),
               (axes[2], 'per-seed w3')):
    ax.axvline(1.0, color='gray', ls=':', lw=1.2)
    ax.set_xlabel(r'$x = K\Lambda_1/(2N)$')
    ax.set_ylabel(yl)
axes[2].axhline(0.5, color='gray', ls=':', lw=1)
axes[0].legend(fontsize=8); axes[1].legend(fontsize=8); axes[2].legend(fontsize=8)
fig.suptitle('SYN-062 cross-N collapse test: trapped band vs synchronized branch')
fig.tight_layout()
fig.savefig('world_c_results/../syn062_collapse_v2.png', dpi=140)
json.dump(summary, open('syn062_collapse_summary_v2.json', 'w'), indent=1)
print('\nWROTE syn062_collapse_v2.png + syn062_collapse_summary_v2.json')
print('\n=== pooled f_stuck(x) ===')
for lab, s in summary['pooled'].items():
    print(lab, 'L1~', s['Lambda1_mean'])
    print('  x :', s['x_bins'])
    print('  f :', s['f_stuck'])
    print('  w3:', s['w3_mean'])
