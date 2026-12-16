#!/usr/bin/env python3
"""
PHASE V / OPEN FRONTIER -- lambda -> 3/2 catastrophe scan of the deformed phi^4 kink.

Pre-registered (adjudicated by THIS run, not asserted):
  HYP-Phi4-5A' : omega_1^2 ~ C * eps^p, eps = 1.5 - lam.
                 p = 1  [single-instanton kappa*R splitting, kappa=sqrt(lam-1)]
                 p = 2  [double-tail 2*kappa*R exponent] -- competing claim
                 saturation omega_1^2 -> lam-1 + (pi/R)^2 ~ 0.5 [plateau well]
  HYP-Phi4-5B  : N_bound (omega^2 < 2) grows ~ const * ln(1/eps), and is L-independent
                 (Dirichlet box continuum states always have omega^2 > 2).

Analytic backbone
-----------------
  U(phi) = 1/4 (phi^2-1)^2 + (lam/6)(phi^2-1)^3
  first integral:  dphi/dx = (1-phi^2) sqrt(1/2 - (lam/3)(1-phi^2))
  U(0) = 1/4 - lam/6  -> barrier extinction at lam_c = 3/2
  U''(0) = lam - 1    -> false vacuum at phi=0 for 1 < lam < 3/2
  plateau: phi ~ sqrt(eps/(3(lam-1))) sinh(sqrt(lam-1) x)
           R ~ (1/sqrt(lam-1)) ln(1/eps) = sqrt(2) ln(1/eps) at lam->1.5
  plateau well: V = U''(0) = lam-1, standing waves omega^2 ~ (lam-1)+(n pi/R)^2
  core tails into false vacuum decay as exp(-kappa x), kappa = sqrt(lam-1)
  => relative (plateau-length) mode: omega_1^2 ~ C exp(-kappa R) = C eps^(kappa/sqrt(lam-1)) = C eps

Invariant gates per lambda (all must pass):
  I1  |M_disc - M_exact| < 3e-3     (quadrature mass)
  I2  |omega_0^2| < 1e-6            (translation zero mode)
  I3  omega_1^2 >= -1e-6            (stability)
L-arbitration: bound-mode count must be identical at L=120/180/240 (dx fixed).
"""
import numpy as np
import json
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_banded, eigh_tridiagonal
from scipy.integrate import quad, solve_ivp

try:
    from colony_lib.persistence import StageTracker
    TR = StageTracker('phi4_catastrophe_scan')
except Exception:
    TR = None

DX = 120.0 / 1599.0


# ------------------------------------------------------------------ potential
def U(p, lam):
    s = p * p - 1.0
    return 0.25 * s * s + (lam / 6.0) * s ** 3


def Up(p, lam):
    s = p * p - 1.0
    return p * s * (1.0 + lam * s)


def Upp(p, lam):
    s = p * p - 1.0
    return 3.0 * p * p - 1.0 + lam * (s * s + 4.0 * p * p * s)


def mass_exact(lam):
    f = lambda p: (1.0 - p * p) * np.sqrt(max(0.5 - (lam / 3.0) * (1.0 - p * p), 0.0))
    return 2.0 * quad(f, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)[0]


# ------------------------------------------------- exact kink (first integral)
def kink_seed(x, lam):
    def rhs(_t, y):
        p = y[0]
        return [(1.0 - p * p) * np.sqrt(max(0.5 - (lam / 3.0) * (1.0 - p * p), 1e-14))]
    half = 0.5 * (x[-1] - x[0])
    kw = dict(rtol=3e-13, atol=1e-15, dense_output=True, max_step=0.25)
    sp = solve_ivp(rhs, [0.0, half], [0.0], **kw)
    sm = solve_ivp(rhs, [0.0, -half], [0.0], **kw)
    out = np.empty_like(x)
    pos = x >= 0.0
    out[pos] = sp.sol(x[pos])[0]
    out[~pos] = sm.sol(x[~pos])[0]
    return np.clip(out, -1.0, 1.0)


def relax(phi0, dx, lam, tol=1e-11, maxit=250, REG=1e-7):
    """Tikhonov-regularized banded Newton: J = -D2 + Upp + REG*I."""
    phi = np.array(phi0, float, copy=True)
    phi[0] = -1.0
    phi[-1] = 1.0
    n = len(phi) - 2
    ab = np.zeros((3, n))
    ab[0, 1:] = -1.0 / dx ** 2
    ab[2, :-1] = -1.0 / dx ** 2
    for it in range(maxit):
        p = phi[1:-1]
        F = -(phi[2:] - 2.0 * p + phi[:-2]) / dx ** 2 + Up(p, lam)
        ab[1, :] = 2.0 / dx ** 2 + Upp(p, lam) + REG
        d = solve_banded((1, 1), ab, -F)
        phi[1:-1] += d
        if float(np.max(np.abs(d))) < tol:
            break
    return phi, it + 1, float(np.max(np.abs(d)))


def spectrum(phi, dx, lam, n_eig=24):
    p = phi[1:-1]
    d = 2.0 / dx ** 2 + Upp(p, lam)
    e = -np.ones(len(p) - 1) / dx ** 2
    w = eigh_tridiagonal(d, e, select='i', select_range=(0, n_eig - 1),
                         eigvals_only=True)
    return np.asarray(w, float)


def measure(lam, L=120.0):
    N = int(round(L / DX)) + 1
    x = np.linspace(-L / 2.0, L / 2.0, N)
    dx = x[1] - x[0]
    phi, it, err = relax(kink_seed(x, lam), dx, lam)
    w = spectrum(phi, dx, lam)
    g = np.gradient(phi, dx)
    M_disc = float(np.sum(0.5 * g * g + U(phi, lam)) * dx)
    M_ext = mass_exact(lam)
    R = float(np.sum(np.abs(phi) < 0.1) * dx)          # |phi|<0.1 plateau length
    nb = int(np.sum(w < 2.0 - 1e-4))                    # bound modes below continuum
    gates = dict(mass=abs(M_disc - M_ext) < 3e-3,
                 zero=abs(w[0]) < 1e-6,
                 stable=w[1] >= -1e-6)
    return dict(lam=float(lam), eps=1.5 - float(lam), L=float(L), dx=float(dx),
                w=w[:12].tolist(), M_disc=M_disc, M_exact=M_ext,
                newton_iters=it, newton_err=err, R=R, n_bound=nb,
                gates=gates, ok=all(gates.values()),
                plateau_well_ground=float((lam - 1.0) + (math.pi / max(R, 1e-3)) ** 2))


def main():
    LAMS = np.array([0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.35,
                     1.40, 1.43, 1.45, 1.47, 1.48, 1.49])
    rows = []
    for lam in LAMS:
        key = 'lam_%.4f' % lam
        if TR is not None and TR.is_done(key):
            r = TR.get_stage(key)
        else:
            r = measure(lam)
            if TR is not None:
                TR.save_stage(key, r)
        rows.append(r)
        print('lam=%.3f eps=%.4f  w0^2=%+.2e w1^2=%.6f w2^2=%.5f  N_b=%d  R=%.3f '
              'dM=%.1e  %s' % (lam, r['eps'], r['w'][0], r['w'][1], r['w'][2],
                              r['n_bound'], r['R'], r['M_disc'] - r['M_exact'],
                              'OK' if r['ok'] else 'FLAGGED'), flush=True)

    good = [r for r in rows if r['ok']]
    print('invariant gates: %d / %d rows pass' % (len(good), len(rows)), flush=True)

    # ------------------------------------------- L-arbitration (bound-mode count)
    arb = []
    for lam in [1.20, 1.40, 1.47]:
        line = []
        for L in [120.0, 180.0, 240.0]:
            r = measure(lam, L=L)
            line.append(dict(L=L, n_bound=r['n_bound'], w1sq=r['w'][1],
                             w2sq=r['w'][2], ok=r['ok']))
            print('  ARB lam=%.2f L=%3.0f N=%4d  N_b=%d w1^2=%.7f'
                  % (lam, L, int(round(L / DX)) + 1, r['n_bound'], r['w'][1]), flush=True)
        arb.append(dict(lam=lam, line=line,
                        count_clean=len({z['n_bound'] for z in line}) == 1,
                        w1_clean=float(np.ptp([z['w1sq'] for z in line])) < 1e-5))
    print('L-arbitration verdict:', [(a['lam'], a['count_clean'], a['w1_clean']) for a in arb],
          flush=True)

    # ---------------------------------------------------- HYP-5A': p exponent fit
    hi = [r for r in good if r['lam'] >= 1.20 and r['w'][1] > 0]
    le = np.log(np.array([r['eps'] for r in hi]))
    lw = np.log(np.array([r['w'][1] for r in hi]))
    p_fit, logC = np.polyfit(le, lw, 1)
    p_resid = float(np.sqrt(np.mean((np.polyval([p_fit, logC], le) - lw) ** 2)))
    print('\nHYP-Phi4-5A\': log-log fit omega_1^2 ~ C eps^p', flush=True)
    print('  measured p = %+.4f   C = %.4f   rms resid = %.4f  (n=%d, eps<=0.30)'
          % (p_fit, math.exp(logC), p_resid, len(hi)), flush=True)
    for name, p0 in [('p=1 instanton', 1.0), ('p=2 double-tail', 2.0)]:
        sc = float(np.exp(np.mean(lw - p0 * le)))
        err = float(np.sqrt(np.mean((lw - (p0 * le + np.log(max(sc, 1e-300)))) ** 2)))
        print('  forced %-18s rms log-resid = %.4f' % (name, err), flush=True)
    verdict_5A = ('p=1 instanton' if abs(p_fit - 1) < abs(p_fit - 2) and p_fit < 1.35
                  else 'p=2 double-tail' if p_fit >= 1.35 else 'other')
    w1_last = hi[-1]['w'][1] if hi else float('nan')
    sat = float(w1_last - (hi[-1]['plateau_well_ground'] if hi else 0))
    print('  omega_1^2 at eps=%.3f = %.6f ; plateau-well ground = %.4f'
          % (hi[-1]['eps'] if hi else 0, w1_last,
             hi[-1]['plateau_well_ground'] if hi else 0), flush=True)
    print('  VERDICT: %s (saturation hypothesis would require omega_1^2 ~ 0.5)' % verdict_5A,
          flush=True)

    # ---------------------------------------------------- HYP-5B: bound-mode tower
    sel = [r for r in good if r['lam'] >= 1.0]
    lninv = np.array([math.log(1.0 / r['eps']) for r in sel])
    nb = np.array([r['n_bound'] for r in sel], float)
    sl, ic = np.polyfit(lninv, nb, 1)
    print('\nHYP-Phi4-5B: N_bound vs ln(1/eps)', flush=True)
    print('  ln(1/eps):', np.round(lninv, 3), flush=True)
    print('  N_bound  :', nb.astype(int), flush=True)
    print('  slope = %+.4f  intercept = %+.4f  (expected ~ sqrt(3-lam)*sqrt(2)/pi ~ 0.55)'
          % (sl, ic), flush=True)
    print('  VERDICT:', 'TOWER GROWS' if sl > 0.15 else 'NO TOWER', flush=True)

    # -------------------------------------------------------------- plateau check
    pl = [(r['eps'], r['R'], math.sqrt(2) * math.log(1.0 / r['eps']))
          for r in good if r['lam'] > 1.0]
    print('\nplateau R vs sqrt(2)ln(1/eps):',
          [(round(a, 3), round(b, 3), round(c, 3)) for a, b, c in pl[:6]], '...',
          flush=True)

    # ------------------------------------------------------------------- outputs
    out = dict(lams=LAMS.tolist(), rows=rows, arb=arb,
               hyp5A=dict(p=float(p_fit), C=float(math.exp(logC)), rms=p_resid,
                          verdict=verdict_5A, n_fit=len(hi),
                          eps=[r['eps'] for r in hi], w1sq=[r['w'][1] for r in hi]),
               hyp5B=dict(slope=float(sl), intercept=float(ic),
                          verdict='TOWER GROWS' if sl > 0.15 else 'NO TOWER',
                          ln_inv_eps=lninv.tolist(), n_bound=nb.tolist()),
               plateau=pl,
               gates_pass=len(good), gates_total=len(rows))
    json.dump(out, open('phi4_phase5_catastrophe.json', 'w'), indent=1)
    print('\n[json] phi4_phase5_catastrophe.json', flush=True)

    fig, ax = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle('PHASE V: lambda -> 3/2 catastrophe scan (kink barrier extinction)',
                 fontweight='bold')
    a = ax[0, 0]
    lms = [r['lam'] for r in good]
    for k, c, mk in [(1, '#1f77b4', 'o'), (2, '#ff7f0e', 's'), (3, '#2ca02c', '^')]:
        a.plot(lms, [r['w'][k] for r in good], mk + '-', color=c, ms=4, label='omega_%d^2' % k)
    a.axhline(2, color='gray', ls=':', label='continuum U\'\'(+-1)=2')
    a.plot(lms, [max(r['lam'] - 1, 0) for r in good], '--', color='k', alpha=.5,
           label='plateau well bottom lam-1')
    for x0, lab in [(1.0, 'lam=1: U\'\'(0)=0'), (1.5, 'lam_c=3/2: U(0)=0')]:
        a.axvline(x0, color='k', ls='-.', alpha=.4)
        a.text(x0, 1.9, lab, rotation=90, fontsize=7, va='top')
    a.set_xlabel('lambda'); a.set_ylabel('omega^2'); a.grid(alpha=.3); a.legend(fontsize=7)
    a.set_title('A: lowest eigenvalues; second/third modes peel off below continuum')

    a = ax[0, 1]
    a.loglog([r['eps'] for r in hi], [r['w'][1] for r in hi], 'o', color='#1f77b4',
             label='measured omega_1^2')
    ee = np.array([r['eps'] for r in hi])
    a.loglog(ee, math.exp(logC) * ee ** p_fit, '-', color='#d62728',
             label='fit p=%.3f' % p_fit)
    a.loglog(ee, math.exp(np.mean(lw - 1.0 * le)) * ee ** 1.0, '--', color='#2ca02c',
             label='p=1 instanton')
    a.loglog(ee, math.exp(np.mean(lw - 2.0 * le)) * ee ** 2.0, '--', color='#9467bd',
             label='p=2 double-tail')
    a.set_xlabel('eps = 1.5 - lambda'); a.set_ylabel('omega_1^2'); a.grid(alpha=.3, which='both')
    a.legend(fontsize=7)
    a.set_title('B: HYP-5A adjudication — measured p=%.3f, verdict %s' % (p_fit, verdict_5A))

    a = ax[1, 0]
    a.plot(lninv, nb, 'o-', color='#1f77b4', label='L=120 scan')
    a.plot(lninv, np.polyval([sl, ic], lninv), '--', color='#d62728',
           label='slope %+.3f' % sl)
    for z in arb:
        a.plot([math.log(1 / (1.5 - z['lam']))] * 3,
               [q['n_bound'] for q in z['line']], 'x', color='k', ms=7, alpha=.7)
    a.set_xlabel('ln(1/eps)'); a.set_ylabel('N bound modes (omega^2 < 2)'); a.grid(alpha=.3)
    a.legend(fontsize=7)
    a.set_title('C: HYP-5B bound-mode tower; x = L=120/180/240 arbitration (clean: %s)'
                % all(z['count_clean'] for z in arb))

    a = ax[1, 1]
    a.plot([b for _, b, _ in pl], [c for _, _, c in pl], 'o', color='#9467bd')
    a.plot([0, max(c for _, _, c in pl)], [0, max(c for _, _, c in pl)], '--', color='k')
    a.set_xlabel('measured plateau R (|phi|<0.1)'); a.set_ylabel('sqrt(2) ln(1/eps)')
    a.grid(alpha=.3)
    a.set_title('D: plateau length vs analytic log law; gates %d/%d' % (len(good), len(rows)))
    fig.tight_layout(rect=[0, 0, 1, .94])
    fig.savefig('phi4_phase5_catastrophe.png', dpi=140)
    print('[fig] phi4_phase5_catastrophe.png', flush=True)



if __name__ == "__main__":
    main()
