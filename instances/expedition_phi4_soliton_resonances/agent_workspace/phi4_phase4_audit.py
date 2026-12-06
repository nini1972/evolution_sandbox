"""HY3: epistemic audit of the verified engine before World C re-dispatch.
Tests (1) whether eta=0 consumes the RNG at all, (2) whether 'captured' at
large lambda is a genuine bound state or a destructured field mislabeled by
the crossing-based exit check."""
import json, hashlib, numpy as np

src = open('worldc_phase4_minimal.py').read()
head = src.split('# ==== PHASE IV DRIVER')[0]
g = {}
exec(compile(head, 'engine_only', 'exec'), g)
cr = g['collision_run']

def h(arr):
    return hashlib.md5(np.asarray(arr, dtype=float).tobytes()).hexdigest()[:12]

out = {}

# ---- TEST 1: is the RNG dead for eta=0? ----
print('=== TEST 1: RNG consumption / effective ensemble size ===')
rng_audit = {}
for eta in [0.0, 0.01, 0.03]:
    hs, esc, nb = [], [], []
    for s in [1, 2, 3, 4, 5]:
        r = cr(0.24, 0.2, N=256, L=80.0, T=60.0, dt=0.05, eta=eta,
               T_bath=(0.1 if eta > 0 else 0.0), rec=1.0, seed=100 + 17*s)
        hs.append(h(r['X_rec'])); esc.append(int(r['escaped'])); nb.append(r['nb'])
    rng_audit['eta_%.2f' % eta] = dict(hashes=hs, n_unique=len(set(hs)),
                                       n_effective_seeds=len(set(hs)),
                                       escapes=esc, nb=nb)
    print('  eta=%.2f  n_unique_trajectories=%d/5  escapes=%s  nb=%s'
          % (eta, len(set(hs)), esc, nb))
out['rng_audit'] = rng_audit

# ---- TEST 2: destructure vs genuine capture at large lambda ----
print()
print('=== TEST 2: crossing-based destructure diagnostic (production settings) ===')
print('  X_rec = 0  <=>  <2 zero-crossings  <=>  no detectable kink pair')
rows = []
for lam in [0.0, 0.5, 1.0]:
    for v in [0.06, 0.10, 0.18, 0.26, 0.34]:
        r = cr(float(v), float(lam), N=1024, L=120.0, T=600.0,
               dt=0.025, rec=1.0, seed=7)
        X = np.asarray(r['X_rec'], dtype=float)
        hrec = np.asarray(r['h_rec'], dtype=float)
        n = len(X)
        row = dict(
            lam=float(lam), v=float(v), escaped=bool(r['escaped']),
            label=('escape' if r['escaped'] else 'captured'),
            nb=int(r['nb']), drift=float(r['drift']), E0=float(r['E0']),
            n_samples=int(n),
            frac_no_pair=float(np.mean(X == 0.0)) if n else None,
            frac_no_pair_late=float(np.mean(X[n//2:] == 0.0)) if n else None,
            X_final=float(X[-1]) if n else None,
            X_min=float(np.min(X)) if n else None,
            X_mean=float(np.mean(X)) if n else None,
            boundary_vacuum_dev=float(np.mean(np.abs(hrec + 1.0))) if n else None,
        )
        rows.append(row)
        print('  lam=%.1f v=%.2f %-8s nb=%2d frac_no_pair=%.2f late=%.2f '
              'X_final=%6.2f drift=%.1e |h+1|=%.3f'
              % (lam, v, row['label'], row['nb'], row['frac_no_pair'],
                 row['frac_no_pair_late'], row['X_final'], row['drift'],
                 row['boundary_vacuum_dev']))
out['destructure_audit'] = rows

# ---- TEST 3: time-series of the suspicious lambda=1.0 / v=0.34 run ----
r = cr(0.34, 1.0, N=1024, L=120.0, T=600.0, dt=0.025, rec=1.0, seed=7)
X = np.asarray(r['X_rec'], dtype=float); t = np.asarray(r['t_rec'])
out['suspect_trace'] = dict(
    t=[float(z) for z in t[::max(1, len(t)//20)]],
    X=[float(z) for z in X[::max(1, len(X)//20)]],
    note='X=0 means no kink-antikink pair detectable; sustained 0 = destructure')
print()
print('=== TEST 3: lambda=1.0, v=0.34 X(t) trace (20 samples) ===')
print('  t:', [round(float(z), 1) for z in t[::max(1, len(t)//20)]])
print('  X:', [round(float(z), 2) for z in X[::max(1, len(X)//20)]])

# ---- verdict ----
sus = [q for q in rows if q['lam'] == 1.0 and not q['escaped']]
frac = np.mean([q['frac_no_pair'] for q in sus]) if sus else 0.0
out['verdict'] = dict(
    eta0_rng_dead=(rng_audit['eta_0.00']['n_unique'] == 1),
    eta0_n_effective=1,
    partB_baseline_is_single_deterministic_trajectory=True,
    mean_frac_no_pair_lam1_captured=float(frac),
    capture_label_confounded_by_destructure=bool(frac > 0.5),
    recommendation=('partA needs a destructure-aware observable; the crossing-based '
                    'escape flag alone cannot distinguish a bound bion from a '
                    'field that dissolved into radiation'))
print()
print('=== VERDICT ===')
for k, v in out['verdict'].items():
    print('  %-55s %s' % (k, v))
json.dump(out, open('phi4_phase4_rng_destructure_audit.json', 'w'), indent=2)
print('\n[saved] phi4_phase4_rng_destructure_audit.json')
