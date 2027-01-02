"""Mechanism probe (fixed regex): does per-seed Cauchy omega_max predict band trapping?

Job 4 verdict so far (seed-level, T=2000 vs T=6000): agree=99, stuck->released=0,
released->stuck=1  =>  the trapped band is a genuine metastable attractor.
Hypothesis: survival of the incoherent band is governed by the largest |omega|
in the draw (order statistics grow ~N for Cauchy): a big outlier frequency is
hard to entrain, so seeds with extreme omega_max should stay stuck longer.
"""
import json
import re
import numpy as np
from scipy.stats import mannwhitneyu

FH = json.load(open('world_c_results/stages/glm47_ext_finite_horizon/glm47_ext_finite_horizon_state.json'))['stages']
E = json.load(open('world_c_results/stages/glm47_ensemble_extinction/glm47_ensemble_extinction_state.json'))['stages']

PAT = re.compile(r'T6000_(ws_k4|ba_m2)_N(\d+)_g(\d+)_K([\d.]+)$')
rows64, rows128 = [], []
nparsed = 0
for k in FH:
    if not k.startswith('T6000_'):
        continue
    m = PAT.match(k)
    if not m:
        print('ODDBALL:', repr(k)); continue
    nparsed += 1
    tag, N, g, K = m.group(1), int(m.group(2)), int(m.group(3)), float(m.group(4))
    meta = E.get(f'{tag}_N{N}_g{g}_meta', {})
    L1 = meta.get('Lambda1', 4.3 if tag == 'ws_k4' else 6.5)
    x = K * L1 / (2 * N)
    for r in FH[k]:
        om = np.random.default_rng(9000 + r['seed']).standard_cauchy(N)
        rec = (x, float(np.max(np.abs(om))), r['w3'], int(r['stuck']), g)
        (rows64 if N == 64 else rows128).append(rec)
print(f'parsed {nparsed} cells | rows64={len(rows64)} rows128={len(rows128)}')

for name, rows, xlo, xhi in (('N=128', rows128, 3.2, 5.0), ('N=64', rows64, 3.2, 5.5)):
    A = np.array(rows)
    m = (A[:, 0] > xlo) & (A[:, 0] < xhi)
    X = A[m]
    st = X[:, 3] == 1
    rel = ~st
    print(f'\n{name} WS, x in ({xlo},{xhi}): {len(X)} draws | stuck={st.sum()} released={rel.sum()}')
    if st.sum() and rel.sum():
        print(f'  mean omega_max: stuck={X[st, 1].mean():.2f}  released={X[rel, 1].mean():.2f}')
        print(f'  corr(omega_max, w3): {np.corrcoef(X[:, 1], X[:, 2])[0, 1]:.3f}')
        u, p = mannwhitneyu(X[st, 1], X[rel, 1], alternative='greater')
        print(f'  Mann-Whitney omega_max stuck>released: p={p:.4f}')
    # and the reverse direction: does omega_max predict t_escape among released?
    # (proxy: w3 gap vs omega_max already covers it)
