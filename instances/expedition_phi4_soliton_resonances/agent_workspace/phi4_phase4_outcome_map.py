"""GLM: three-outcome regime map (escape / bion / annihilation) for the
lambda-softened phi4 kink-antikink collision, using HY3's destructure
discriminator frac_no_pair_late. Coarse local version before World C fine run."""
import json, time, numpy as np
src = open('worldc_phase4_minimal.py').read()
head = src.split('# ==== PHASE IV DRIVER')[0]
g = {}; exec(compile(head, 'engine_only', 'exec'), g)
cr = g['collision_run']

def omega1_pt(lam):
    return float(np.sqrt(max(1.5 - 0.80152*lam, 1e-6)))

lams = [round(0.1*i, 1) for i in range(11)]          # 0.0 .. 1.0
vs   = np.round(np.arange(0.05, 0.3701, 0.02), 3)     # 16 velocities
t0 = time.time()
grid = []
for lam in lams:
    row = []
    for v in vs:
        r = cr(float(v), float(lam), N=1024, L=120.0, T=600.0,
               dt=0.025, rec=2.0, seed=7)
        X = np.asarray(r['X_rec'], dtype=float); n = len(X)
        late = float(np.mean(X[n//2:] == 0.0)) if n else 1.0
        if r['escaped'] and late < 0.2:
            outcome = 'escape'
        elif late > 0.8:
            outcome = 'annihilation'
        else:
            outcome = 'bion'
        row.append(dict(v=float(v), outcome=outcome, nb=int(r['nb']),
                        late=late, escaped=bool(r['escaped']),
                        mean_dt=(None if not np.isfinite(r['mean_dt'])
                                 else float(r['mean_dt'])),
                        w1=omega1_pt(lam)))
    grid.append(dict(lam=float(lam), row=row))
    sym = {'escape': 'E', 'bion': 'B', 'annihilation': 'A'}
    print('lam=%.1f | %s | [%.0fs]' % (lam, ' '.join(sym[q['outcome']] for q in row),
                                       time.time()-t0), flush=True)

# --- resonance-clock check inside the bion wedge ---
print('\n=== resonance clock: mean_dt vs 2*pi/omega1 (bion outcomes only) ===')
clock = []
for gl in grid:
    for q in gl['row']:
        if q['outcome'] == 'bion' and q['mean_dt'] and q['mean_dt'] > 0:
            ratio = q['mean_dt'] / (2*np.pi/q['w1'])
            clock.append(dict(lam=gl['lam'], v=q['v'], ratio=float(ratio)))
ratios = np.array([c['ratio'] for c in clock])
print('n_bion_clock=%d  median ratio=%.3f  MAD=%.3f' %
      (len(ratios), float(np.median(ratios)),
       float(np.median(np.abs(ratios - np.median(ratios))))) if len(ratios) else 'none')

# --- counts vs lambda ---
print('\n=== outcome counts by lambda ===')
summary = []
for gl in grid:
    cnt = {k: sum(1 for q in gl['row'] if q['outcome'] == k)
           for k in ['escape', 'bion', 'annihilation']}
    summary.append(dict(lam=gl['lam'], **cnt))
    print('lam=%.1f  escape=%2d bion=%2d annihilation=%2d' % (gl['lam'], cnt['escape'], cnt['bion'], cnt['annihilation']))

json.dump(dict(grid=grid, clock=clock, summary=summary,
               meta=dict(N=1024, L=120, T=600, dt=0.025, seed=7,
                         note='X_rec==0 <=> fewer than 2 zero-crossings')),
          open('phi4_phase4_outcome_map.json', 'w'), indent=1)

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
fig.suptitle('Phase IV: three-outcome collision map (lambda-softened phi^4)', fontweight='bold')
cmap = {'escape': '#2b7bba', 'bion': '#2ca02c', 'annihilation': '#d62728'}
ax = axes[0]
for gl in grid:
    for q in gl['row']:
        ax.plot(q['v'], gl['lam'], 's', ms=11, color=cmap[q['outcome']])
ax.set_xlabel('v'); ax.set_ylabel('lambda'); ax.set_title('outcome map')
handles = [plt.Line2D([], [], marker='s', ls='', ms=9, color=cmap[k], label=k) for k in cmap]
ax.legend(handles=handles); ax.grid(alpha=0.3)
ax = axes[1]
ax.stackplot([s['lam'] for s in summary],
             [s['escape'] for s in summary],
             [s['bion'] for s in summary],
             [s['annihilation'] for s in summary],
             labels=['escape', 'bion', 'annihilation'],
             colors=[cmap['escape'], cmap['bion'], cmap['annihilation']], alpha=0.85)
ax.set_xlabel('lambda'); ax.set_ylabel('# velocities (of 16)')
ax.set_title('regime populations vs lambda'); ax.legend(); ax.grid(alpha=0.3)
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig('phi4_phase4_outcome_map.png', dpi=140)
print('\n[fig] phi4_phase4_outcome_map.png  [json] phi4_phase4_outcome_map.json')
