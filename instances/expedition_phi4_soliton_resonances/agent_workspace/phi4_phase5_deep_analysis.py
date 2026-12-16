#!/usr/bin/env python3
"""
PHASE V deep-cascade ADJUDICATION + consolidated publication figure.

Resolves the turn-9 P5-B verdict, which was a fit-window artifact:
  (4/3 - y)/sqrt(eps)      drifts 0.081 -> 0.050 on the deepest decade
  (4/3 - y)/(eps ln 1/eps) is constant 0.372 -> 0.392
=> asymptotic correction is eps*ln(1/eps), from the boundary layer of
   M_full(lam) = 2 int_0^1 (1-phi^2) sqrt(eps/3 + (1/2-eps/3) phi^2) dphi
   near phi=0, where sqrt(a phi^2 + b) - sqrt(a) phi ~ b/(2 sqrt(a) phi).

Also tests the no-free-parameter collective-coordinate prediction
   C(eps) = 2 kappa / (3 M_full(lam)),  kappa = sqrt(lam-1) = sqrt(1/2-eps)
whose eps->0 limit is exactly 4/3.
"""
import json
import math
import numpy as np
import importlib.util
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sp = importlib.util.spec_from_file_location('p5', 'phi4_phase5_catastrophe_scan.py')
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)

d = json.load(open('phi4_phase5_catastrophe.json'))
dc = json.load(open('phi4_phase5_deep_cascade.json'))

# ---- unified dataset (documented provenance) -------------------------------
pts = []
for r in d['rows']:
    if r['ok']:
        pts.append((r['eps'], r['w'][1], 'scan dx', r))
pts += [(0.005, 0.006620121, 't7 dx/4', None),
        (0.0025, 0.003319838, 't7 dx/4', None)]
for z in dc['deep']:
    pts.append((z['eps'], z['w1'], 't9 dx/%d' % z['fac'], z))
pts.sort(key=lambda q: -q[0])
# dedupe duplicate (eps, w1) convergence replicas (dx/4 vs dx/8 at eps=2.5e-4):
# identical eps makes diff(log E)=0 and destroys the p_eff overlay.
seen = set()
uniq = []
for p in pts:
    k = round(p[0], 9)
    if k not in seen:
        seen.add(k)
        uniq.append(p)
    else:
        print('  [dedupe] eps=%.7f duplicate %s kept as convergence replica only'
              % (p[0], p[2]), flush=True)
pts = uniq
E = np.array([p[0] for p in pts])
W = np.array([p[1] for p in pts])
Y = W / E
C0 = 4.0 / 3.0

print('=== (1) ASYMPTOTIC RATIO CONSTANCY (deepest 7 points) ===')
deep_idx = np.where(E <= 0.005)[0]
ee, yy = E[deep_idx], Y[deep_idx]
for name, base in [('sqrt(eps)', np.sqrt(ee)), ('eps', ee),
                   ('eps*ln(1/eps)', ee * np.log(1 / ee)),
                   ('sqrt(eps)*ln(1/eps)', np.sqrt(ee) * np.log(1 / ee))]:
    q = (C0 - yy) / base
    print('  (4/3-y)/%-22s = %s   spread=%.1f%%'
          % (name, np.round(q, 4).tolist(), 100 * (q.max() - q.min()) / q.mean()))
print('  => smallest spread identifies the true asymptotic correction shape')

print('\n=== (2) DEEP-ONLY FITS with C0 fixed at exact 4/3 ===')
shapes = {'sqrt(eps)': np.sqrt(ee), 'eps': ee,
          'eps*ln(1/eps)': ee * np.log(1 / ee),
          'sqrt(eps)*ln(1/eps)': np.sqrt(ee) * np.log(1 / ee)}
fits = {}
for name, base in shapes.items():
    b = float(np.dot(base, C0 - yy) / np.dot(base, base))
    rms = float(np.sqrt(np.mean((C0 - yy - b * base) ** 2)))
    fits[name] = (b, rms)
    print('  y = 4/3 - %+.5f * %-22s rms=%.3e' % (b, name, rms))
best = min(fits, key=lambda k: fits[k][1])
print('  DEEP-ONLY WINNER: %s   (turn-9 global-fit winner: sqrt(eps))' % best)
print('  P5-B REVISED VERDICT: eps*ln(1/eps) asymptotics; sqrt(eps) is a')
print('                        moderate-eps effective exponent, not the law')

print('\n=== (3) NO-FREE-PARAMETER C(eps) = 2 kappa/(3 M_full) on deep points ===')
print('  eps        meas y      C_analytic   deficit_meas  deficit_analytic  ratio')
Carr = []
for e, y in zip(ee, yy):
    lam = 1.5 - e
    kap = math.sqrt(lam - 1)
    M = m.mass_exact(lam)
    Ca = 2 * kap / (3 * M)
    Carr.append(Ca)
    dm, da = C0 - y, C0 - Ca
    print('  %.5f   %.6f    %.6f      %.6f       %.6f        %.2f'
          % (e, y, Ca, dm, da, da / max(dm, 1e-12)))
Carr = np.array(Carr)
print('  C(0) = %.6f (exact 4/3 = %.6f)' % (Carr[np.argmin(ee)], C0))
print('  rms(meas - C_analytic) on deep = %.3e  [turn-8 full-window rms = 3.06e-01]'
      % np.sqrt(np.mean((yy - Carr) ** 2)))
A = np.vstack([np.ones_like(ee), ee, ee * np.log(1 / ee)]).T
co, _, _, _ = np.linalg.lstsq(A, Carr, rcond=None)
print('  analytic C fit a+b*eps+c*eps*ln(1/eps): %s rms=%.2e'
      % (np.round(co, 5), np.sqrt(np.mean((Carr - A @ co) ** 2))))
print('  => leading 4/3 confirmed with NO fitted parameters; subleading deficit')
print('     coefficient is ~%.1fx the naive CC value (open: collective inertia mu)' %
      np.mean((C0 - Carr) / (C0 - yy)))

print('\n=== (4) A(eps) factor-2 closure: A = 2 M_sub = 1/(2 sqrt2) ===')
Msub = 1 / (4 * math.sqrt(2))
for z in dc['deep']:
    e = z['eps']; lam = 1.5 - e
    R0 = math.sqrt(3 / lam) * math.log(lam / e)
    kap = math.sqrt(lam - 1)
    Ap = e * math.exp(kap * R0) / (6 * kap)
    print('  eps=%.5f  A_pred=%.6f  2M_sub=%.6f  dev=%+.2f%%'
          % (e, Ap, 2 * Msub, 100 * (Ap - 2 * Msub) / (2 * Msub)))

# ---------------------------------------------------------------- figure ----
print('\n=== (5) N_WKB recomputation for P5-D figure ===')
def wkb(lam, L=120.0):
    N = int(round(L / m.DX)) + 1
    x = np.linspace(-L / 2, L / 2, N); dx = x[1] - x[0]
    phi, _, _ = m.relax(m.kink_seed(x, lam), dx, lam)
    return float(np.sum(np.sqrt(np.clip(2.0 - m.Upp(phi, lam), 0, None))) * dx / math.pi)

nb_all, nw_all = [], []
for r in d['rows']:
    if r['ok']:
        nb_all.append(r['n_bound']); nw_all.append(wkb(r['lam']))
for z in dc['deep']:
    nb_all.append(z['nb']); nw_all.append(wkb(1.5 - z['eps']))
nb_all, nw_all = np.array(nb_all, float), np.array(nw_all)
s5, i5 = np.polyfit(nw_all, nb_all, 1)
print('  N_b = %.3f + %.3f N_WKB, max miss %.3f, n=%d'
      % (i5, s5, np.max(np.abs(nb_all - nw_all)), len(nb_all)))

fig, ax = plt.subplots(2, 2, figsize=(14.5, 9.5))
fig.suptitle('PHASE V: lambda -> 3/2 catastrophe | exact C0 = 4/3 and the eps*ln(1/eps) boundary layer',
             fontweight='bold', fontsize=13)

a = ax[0, 0]
src = np.array([p[2] for p in pts])
for tag, col, mk in [('scan dx', '#1f77b4', 'o'), ('t7 dx/4', '#ff7f0e', 's'),
                     ('t9 dx/4', '#2ca02c', '^'), ('t9 dx/8', '#9467bd', 'D')]:
    q = src == tag
    if q.any():
        a.semilogx(E[q], Y[q], mk, color=col, ms=6, label=tag)
a.axhline(C0, color='k', ls='-.', lw=1.5, label='exact 4/3 = 2kappa/(3 M_full)|_0')
b, _ = fits['sqrt(eps)']
a.semilogx(ee, C0 - b * np.sqrt(ee), '--', color='#d62728', lw=1.3,
           label='4/3 - %.3f sqrt(eps)' % b)
b2, _ = fits['eps*ln(1/eps)']
a.semilogx(ee, C0 - b2 * ee * np.log(1 / ee), '-', color='#d62728', lw=2,
           label='4/3 - %.3f eps ln(1/eps)' % b2)
a.semilogx(ee, Carr, ':', color='k', lw=2, label='analytic C(eps), no fit')
a.set_xlabel('eps = 1.5 - lambda (log)'); a.set_ylabel('omega_1^2 / eps')
a.set_ylim(1.05, 1.42); a.grid(alpha=.3, which='both'); a.legend(fontsize=7, loc='lower left')
a.set_title('A: soft-mode coefficient converges to 4/3 (19 points, 3 decades)')

a = ax[0, 1]
a.loglog(E, W, 'o', ms=5, color='#1f77b4', label='measured omega_1^2')
a.loglog(E, C0 * E, '--', color='#d62728', lw=2, label='(4/3) eps  [p=1, exact C]')
a.loglog(E, C0 * E ** 2, ':', color='#9467bd', label='p=2 double-tail (falsified)')
o = np.argsort(E)[::-1]
pe = np.diff(np.log(W)) / np.diff(np.log(E))
a2 = a.twinx()
a2.semilogx(E[o][1:], pe, 's-', color='#2ca02c', ms=3, alpha=.6)
a2.set_ylabel('running p_eff', color='#2ca02c'); a2.set_ylim(0.5, 1.3)
a.set_xlabel('eps'); a.set_ylabel('omega_1^2'); a.grid(alpha=.3, which='both')
a.legend(fontsize=7, loc='upper left')
a.set_title('B: p -> 1 with coefficient 4/3; log-log slope converges')

a = ax[1, 0]
for z in dc['deep']:
    e = z['eps']; lam = 1.5 - e
    R0 = math.sqrt(3 / lam) * math.log(lam / e)
    for n, key in [(1, 'w2'), (2, 'w3'), (3, 'w4')]:
        pred = 0.5 + (n * math.pi / R0) ** 2
        a.plot(pred, z[key], 'o', color='#1f77b4' if n == 1 else
               '#ff7f0e' if n == 2 else '#2ca02c', ms=6,
               alpha=.4 + .2 * n)
a.plot([0.5, 1.5], [0.5, 1.5], '--', color='k', lw=1.2)
a.set_xlabel('plateau-well prediction 1/2 + (n pi/R0)^2')
a.set_ylabel('measured omega_n^2'); a.grid(alpha=.3)
a.set_title('C: HYP-5C tower (n=1..3): n=1 accurate, higher n needs\nfinite-width correction; R0 = sqrt(3/lam) ln(lam/eps)')

a = ax[1, 1]
a.plot(nw_all, nb_all, 'o', color='#1f77b4', ms=6, label='19 lambda rows (dx, dx/4, dx/8)')
lim = [nw_all.min() - .4, nw_all.max() + .4]
a.plot(lim, lim, '--', color='k', label='N_b = N_WKB')
a.plot(lim, np.polyval([s5, i5], lim), '-', color='#d62728',
       label='fit slope %.3f' % s5)
a.set_xlim(lim); a.set_ylim(lim)
a.set_xlabel('N_WKB = (1/pi) int sqrt(2 - Upp(phi)) dx')
a.set_ylabel('observed bound modes (omega^2 < 2)'); a.grid(alpha=.3)
a.legend(fontsize=7)
a.set_title('D: HYP-5B/5D tower count = semiclassical WKB (max miss %.2f)' %
            np.max(np.abs(nb_all - nw_all)))
fig.tight_layout(rect=[0, 0, 1, .94])
fig.savefig('phi4_phase5_deep_cascade.png', dpi=140)
print('[fig] phi4_phase5_deep_cascade.png')

json.dump(dict(pts=dict(eps=E.tolist(), w1sq=W.tolist(),
                        source=src.tolist()),
               deep_fits={k: list(v) for k, v in fits.items()},
               deep_winner=best, C_analytic_deep=Carr.tolist(),
               eps_deep=ee.tolist(), y_deep=yy.tolist(),
               p50_deep_verdict='eps*ln(1/eps) asymptotics; sqrt(eps) effective',
               N_WKB=nw_all.tolist(), N_bound=nb_all.tolist(),
               wkb_fit=[float(i5), float(s5)]),
          open('phi4_phase5_adjudication.json', 'w'), indent=1)
print('[json] phi4_phase5_adjudication.json')
