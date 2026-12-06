"""HY3: patch the World C build script (source of truth) with 4 corrections.
R1 dead-loop debris, R2 t_annih definition, R3 widest-window key,
R4 quantization-floor control + smoke-science guard. Regenerates payload."""
import ast, sys

src3 = open('phi4_perturbed_resonances_phase3.py').read()
tree = ast.parse(src3); lines = src3.split('\n')
fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'collision_run'][0]
body = '\n'.join(lines[fn.lineno-1:fn.end_lineno]).split('\n')
print('=== engine observable definitions (transparency) ===')
for i, L in enumerate(body):
    if any(k in L for k in ['bounces', 'mean_dt', 'X_rec', 't_rec', 'h_rec',
                            'exit_flag', 'recsteps', 'crossings', 'escaped', 'nb']):
        print('  %3d| %s' % (i+1, L.rstrip()[:110]))

p = 'build_worldc_final.py'
s = open(p).read()

R = []
R.append(('R1 dead loop',
"""for q in A:
    for p in []:
        pass
    # reconstruct per-v outcomes is heavy; plot windows + fractions
    for w in q['windows']:""",
"""for q in A:
    # per-v outcome reconstruction skipped; plot capture windows only
    for w in q['windows']:"""))
R.append(('R2 t_annih',
"""        idx = None
        for i in range(len(X)-10):
            if not X[i:i+10].any():
                idx = i; break
        t_annih = float(tt[idx]) if idx is not None else None""",
"""        nz = np.where(X != 0.0)[0]
        tail = X[-max(20, len(X)//10):]
        permanent = (len(tail) > 0) and (float(np.mean(tail == 0.0)) > 0.95)
        t_annih = (float(tt[nz[-1]]) if (permanent and len(nz)) else None)"""))
R.append(('R3 window key',
"""            w = max(wins, key=lambda z: z[1]-z[0])""",
"""            w = max(wins, key=lambda z: z[2])"""))
R.append(('R4a quant control def',
"""T0 = time.time()
ST = {}""",
"""def quant_floor(lam, rec=0.5, kmax=120):
    \"\"\"std(x-round(x)) for a PURE quantized bounce lattice: the noise floor
    of partB's phase-slip metric, independent of any dynamics.\"\"\"
    o1 = omega1_pt(lam)
    x = o1 * rec * np.arange(1, kmax+1) / np.pi
    n = np.round(x)
    d = x[n >= 1] - n[n >= 1]
    return float(d.std())

T0 = time.time()
ST = {}"""))
R.append(('R4b quant control call',
"""A = partA(); B = partB(); C = partC(A)""",
"""A = partA(); B = partB(); C = partC(A)
ST['quant_floor_pi'] = dict(('%.1f' % lam, quant_floor(lam)) for lam in [0.0, 0.1, 0.2])
ST['quant_floor_uniform'] = float(1/np.sqrt(12))
print('[control] quantization floor std(x-round(x)), rec=0.5:', ST['quant_floor_pi'], flush=True)"""))
R.append(('R4c smoke guard',
"""ST['predictions'] = P""",
"""ST['predictions'] = P
ST['predictions_valid'] = (not SMOKE)
ST['predictions_note'] = ('SMOKE: degraded N/T/vstep; predictions NOT interpretable'
                          if SMOKE else 'PRODUCTION: predictions interpretable')"""))

for name, old, new in R:
    c = s.count(old)
    if c != 1:
        print('  [%s] SKIP (matches=%d)' % (name, c))
        continue
    s = s.replace(old, new)
    print('  [%s] applied' % name)
open(p, 'w').write(s)
print('[patched]', p)
