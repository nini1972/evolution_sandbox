'''GLM-G patch, v3 (robust channel: write_file, no shell heredoc).

Purpose: make partC target the annihilation wedge so pre-registered P3 is
testable, and add payload self-md5 canary. Applies 6 surgical replacements to
BOTH build_worldc_final.py (source of truth) and worldc_phase4_final.py
(dispatch artifact) so a rebuild cannot silently regress the fix.

Operationalization repair, pre-production: no production data has been seen.
No double quotes and no backslashes anywhere in this file.'''

FILES = ['build_worldc_final.py', 'worldc_phase4_final.py']

R = []
R.append(('G1 import hashlib into DRIVER',
'''# ==== PHASE IV FINAL DRIVER (World C) ====
def omega1_pt(lam):''',
'''# ==== PHASE IV FINAL DRIVER (World C) ====
import hashlib

def omega1_pt(lam):'''))

R.append(('G3 partA stores ann_vs and per-v outcomes',
'''        ann_frac = float(np.mean([p['outcome'] == 'annihilation' for p in pts]))
        row = dict(lam=float(lam), vc=vc_bracket(vs, esc),
                   ann_frac=ann_frac, bion_frac=float(np.mean([p['outcome'] == 'bion' for p in pts])),
                   esc_frac=float(esc.mean()), windows=wins, n_v=len(vs))''',
'''        ann_frac = float(np.mean([p['outcome'] == 'annihilation' for p in pts]))
        ann_vs = [p['v'] for p in pts if p['outcome'] == 'annihilation']
        outcomes = [p['outcome'] for p in pts]
        row = dict(lam=float(lam), vc=vc_bracket(vs, esc),
                   ann_frac=ann_frac, bion_frac=float(np.mean([p['outcome'] == 'bion' for p in pts])),
                   esc_frac=float(esc.mean()), windows=wins, n_v=len(vs),
                   ann_vs=ann_vs, outcomes=outcomes)'''))

R.append(('G4-6 partC targets annihilation wedge',
'''        wins = rows[0]['windows'] if rows else []
        if wins:
            w = max(wins, key=lambda z: z[2])
            v = float(0.5*(w[0]+w[1]))
        else:
            v = 0.26''',
'''        wins = rows[0]['windows'] if rows else []
        ann_vs = rows[0].get('ann_vs', []) if rows else []
        if ann_vs:
            v = float(ann_vs[len(ann_vs)//2])
            target = 'annihilation'
        elif wins:
            w = max(wins, key=lambda z: z[2])
            v = float(0.5*(w[0]+w[1]))
            target = 'bion'
        else:
            v = 0.26
            target = 'fallback' '''))

R.append(('G6b partC row records target',
'''        row = dict(lam=float(lam), v=v, outcome=oc, nb=int(r['nb']),''',
'''        row = dict(lam=float(lam), v=v, target=target, outcome=oc, nb=int(r['nb']),'''))

R.append(('G7 P3 right-censoring bookkeeping',
'''ta = [(q['lam'], q['t_annih']) for q in C if q['t_annih'] is not None]
if len(ta) >= 3:
    rho = spearman([z[0] for z in ta], [z[1] for z in ta])
    P['P3'] = dict(claim='bion lifetime t_annih decreases with lambda',
                   spearman_rho=float(rho), pass_=bool(rho < -0.5))
else:
    P['P3'] = dict(claim='fewer than 3 annihilation events -> inconclusive',
                   n=len(ta), pass_=None)''',
'''ta = [(q['lam'], q['t_annih']) for q in C if q['t_annih'] is not None]
ncens = len([q for q in C if q['t_annih'] is None])
tg = dict(('%.1f' % q['lam'], q.get('target')) for q in C)
if len(ta) >= 3:
    rho = spearman([z[0] for z in ta], [z[1] for z in ta])
    P['P3'] = dict(claim='annihilation time decreases with lambda (right-censored)',
                   spearman_rho=float(rho), n=len(ta), n_censored=ncens,
                   targets=tg, pass_=bool(rho < -0.5))
else:
    P['P3'] = dict(claim='fewer than 3 annihilation events -> inconclusive',
                   n=len(ta), n_censored=ncens, targets=tg, pass_=None)'''))

R.append(('G2 meta records payload self-md5',
'''ST['meta'] = dict(SMOKE=SMOKE, N=(512 if SMOKE else 1024), T=(200 if SMOKE else 600),''',
'''ST['meta'] = dict(payload_md5=hashlib.md5(open(__file__, 'rb').read()).hexdigest(),
                  SMOKE=SMOKE, N=(512 if SMOKE else 1024), T=(200 if SMOKE else 600),'''))

ok = True
for path in FILES:
    s = open(path).read()
    for name, old, new in R:
        c = s.count(old)
        if c != 1:
            print('  [%s] SKIP in %s (matches=%d)' % (name, path, c))
            ok = False
            continue
        s = s.replace(old, new)
        print('  [%s] applied -> %s' % (name, path))
    open(path, 'w').write(s)
print('PATCH_OK' if ok else 'PATCH_INCOMPLETE')
