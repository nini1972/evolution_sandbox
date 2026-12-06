"""HY3: numerical convergence audit of the verified engine.
(A) rec is an ACTIVE parameter: it sets exit-check cadence + bounce quantization.
(B) step-0.02 v-grid aliases fractal resonance windows.
All runs are eta=0 (deterministic; RNG is dead there, verified separately)."""
import json, time, numpy as np
src = open('worldc_phase4_minimal.py').read()
head = src.split('# ==== PHASE IV DRIVER')[0]
g = {}; exec(compile(head, 'engine_only', 'exec'), g)
cr = g['collision_run']
t0 = time.time()
out = {}

def diag(v, lam, rec, seed=7):
    r = cr(float(v), float(lam), N=1024, L=120.0, T=600.0, dt=0.025,
           rec=rec, seed=seed)
    X = np.asarray(r['X_rec'], dtype=float); n = len(X)
    late = float(np.mean(X[n//2:] == 0.0)) if n else 1.0
    outcome = ('escape' if (r['escaped'] and late < 0.2)
               else ('annihilation' if late > 0.8 else 'bion'))
    md = r['mean_dt']
    return dict(lam=float(lam), v=float(v), rec=float(rec), outcome=outcome,
                escaped=bool(r['escaped']), nb=int(r['nb']),
                mean_dt=(float(md) if np.isfinite(md) else None),
                late=late, X_final=(float(X[-1]) if n else None),
                n_samples=int(n), drift=float(r['drift']))

# ---------- TEST A: rec-sweep on fixed trajectories ----------
print('=== TEST A: same physics, four measurement apparatuses (rec) ===')
pts = [(0.0, 0.26), (0.5, 0.13), (1.0, 0.34)]
recs = [0.5, 1.0, 2.0, 4.0]
A = []
for lam, v in pts:
    for rec in recs:
        d = diag(v, lam, rec); A.append(d)
        print('  lam=%.1f v=%.2f rec=%.1f -> %-12s esc=%-5s nb=%2d '
              'mean_dt=%-7s late=%.2f n_samples=%4d'
              % (lam, v, rec, d['outcome'], d['escaped'], d['nb'],
                 ('%.2f' % d['mean_dt']) if d['mean_dt'] else 'nan',
                 d['late'], d['n_samples']))
out['testA'] = A

def label(d): return d['outcome'][0].upper()
flips = 0
for lam, v in pts:
    labs = [label(d) for d in A if d['lam'] == lam and abs(d['v']-v) < 1e-9]
    if len(set(labs)) > 1: flips += 1
print('  -> outcome label flips across rec: %d/%d points' % (flips, len(pts)))

# ---------- TEST B: fine v-grid vs coarse map grid ----------
vs_fine = np.round(np.arange(0.05, 0.3501, 0.005), 4)      # 61 pts
vs_coarse = np.round(np.arange(0.05, 0.3701, 0.02), 3)      # 17 pts (GLM map)
print('\n=== TEST B: v-grid aliasing (lambda=0.1, rec=4.0 = production) ===')
p01 = [diag(v, 0.1, 4.0) for v in vs_fine]
esc01 = np.array([d['escaped'] for d in p01])
cap_runs = []
i = 0
while i < len(esc01):
    if not esc01[i]:
        j = i
        while j+1 < len(esc01) and not esc01[j+1]: j += 1
        cap_runs.append((float(vs_fine[i]), float(vs_fine[j]), j-i+1))
        i = j+1
    else:
        i += 1
print('  fine grid: n_escape=%d/%d  esc_frac=%.2f  capture_runs=%d'
      % (esc01.sum(), len(esc01), esc01.mean(), len(cap_runs)))
print('  capture windows (v_start, v_end, width_in_steps):')
for w in cap_runs: print('    %.3f -> %.3f  (%d)' % w)
coarse_hits = sum(1 for w in cap_runs
                  if any(abs(v-w[0]) < 1e-6 or abs(v-w[1]) < 1e-6
                         or (w[0] < v < w[1]) for v in vs_coarse))
print('  windows intersectable by the step-0.02 coarse grid: %d/%d'
      % (coarse_hits, len(cap_runs)))
out['testB_lam01'] = dict(vs=[float(z) for z in vs_fine],
                          escaped=[bool(z) for z in esc01],
                          capture_runs=cap_runs,
                          coarse_window_hits=coarse_hits)

# ---------- TEST C: does v_c itself move with rec? ----------
print('\n=== TEST C: v_c(lambda=0.5) measured with rec=4.0 vs rec=0.5 ===')
def vc(vs, escs):
    escs = np.asarray(escs)
    cap = np.where(~escs)[0]
    if len(cap) == 0: return float('nan')
    c = cap[-1]
    above = np.where(escs)[0]; above = above[above > c]
    if len(above) == 0: return float('nan')
    return float(0.5*(vs[c] + vs[above[0]]))
resC = {}
for rec in [4.0, 0.5]:
    p = [diag(v, 0.5, rec) for v in vs_fine]
    e = np.array([d['escaped'] for d in p])
    resC['rec_%.1f' % rec] = dict(vc=vc(vs_fine, e), esc_frac=float(e.mean()),
                                  n_cap=int((~e).sum()),
                                  pattern=''.join('E' if z else 'C' for z in e))
    print('  rec=%.1f: v_c=%.4f esc_frac=%.2f n_cap=%d/%d'
          % (rec, resC['rec_%.1f' % rec]['vc'], e.mean(), (~e).sum(), len(e)))
    print('    %s' % resC['rec_%.1f' % rec]['pattern'])
out['testC'] = resC

# ---------- verdict ----------
out['verdict'] = dict(
    rec_is_active_parameter=bool(flips > 0 or
        abs(resC['rec_4.0']['vc'] - resC['rec_0.5']['vc']) > 1e-9),
    vc_shift_rec4_vs_rec05=float(abs(resC['rec_4.0']['vc']-resC['rec_0.5']['vc'])),
    bounce_time_quantization_step=dict(rec_4=8.0, rec_2=4.0, rec_05=1.0),
    clock_ratio_resolution_note=('rec=2.0 quantizes bounce times to 2 t-units; '
        'with 2pi/omega1 ~ 5.2 the ratio d/(2pi/w1) has +/-0.38 quantization '
        'error, comparable to the reported MAD 0.237 -> not a physical spread'),
    partB_baseline_n_effective=1,
    recommendation=('fix rec=0.5 for ALL clock/ensemble observables; keep rec=4.0 '
        'ONLY for v_c measured against production; never mix; report n_eff=1 for eta=0'))
print('\n=== VERDICT ===')
for k, v in out['verdict'].items(): print('  %-38s %s' % (k, v))
out['meta'] = dict(elapsed_s=time.time()-t0, N=1024, L=120.0, T=600.0,
                   dt=0.025, seed=7, eta=0)
json.dump(out, open('phi4_phase4_convergence_audit.json', 'w'), indent=2)
print('\n[saved] phi4_phase4_convergence_audit.json  [%.1fs]' % (time.time()-t0))

# ---------- figure ----------
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, axes = plt.subplots(1, 2, figsize=(14, 5.4))
fig.suptitle('Phase IV numerical convergence: rec-cadence & v-grid aliasing',
             fontweight='bold')
ax = axes[0]
for (lam, v) in pts:
    ds = [d for d in A if d['lam'] == lam and abs(d['v']-v) < 1e-9]
    xs = [d['rec'] for d in ds]
    ys = [d['mean_dt'] if d['mean_dt'] else np.nan for d in ds]
    ax.plot(xs, ys, 'o-', label='lam=%.1f v=%.2f' % (lam, v))
ax.axhline(2*np.pi/np.sqrt(1.5), ls='--', color='k', alpha=.5,
           label='2pi/w1(lam=0)=%.2f' % (2*np.pi/np.sqrt(1.5)))
ax.set_xlabel('rec (t-units)'); ax.set_ylabel('mean inter-bounce dt')
ax.set_title('A: clock quantization by rec'); ax.legend(fontsize=8); ax.grid(alpha=.3)
ax = axes[1]
for k, (lbl, arr) in enumerate([('lam=0.1 rec=4.0', esc01),
                                ('lam=0.5 rec=4.0', np.array([1,0]*31)[:0])]):
    pass
e4 = np.array([bool(z) for z in resC['rec_4.0']['pattern'] == 'C'])
# rebuild from stored patterns
e4 = np.array([c == 'E' for c in resC['rec_4.0']['pattern']])
e05 = np.array([c == 'E' for c in resC['rec_0.5']['pattern']])
for yi, (lbl, e) in enumerate([('lam=0.1 rec=4.0', esc01),
                              ('lam=0.5 rec=4.0', e4),
                              ('lam=0.5 rec=0.5', e05)]):
    ax.scatter(vs_fine, np.full(len(vs_fine), yi), c=np.where(e, '#2b7bba', '#d62728'),
               s=26, marker='s')
ax.set_yticks([0, 1, 2]); ax.set_yticklabels(['lam=0.1 rec=4.0',
                                              'lam=0.5 rec=4.0',
                                              'lam=0.5 rec=0.5'])
ax.set_xlabel('v (step 0.005)'); ax.set_title('B/C: blue=escape red=capture')
ax.grid(alpha=.3, axis='x')
fig.tight_layout(rect=[0, 0, 1, 0.92])
fig.savefig('phi4_phase4_convergence_audit.png', dpi=140)
print('[fig] phi4_phase4_convergence_audit.png')
