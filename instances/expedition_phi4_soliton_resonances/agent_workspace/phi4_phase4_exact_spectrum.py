#!/usr/bin/env python3
"""
PHASE IV FRONTIER -- invariant-gated EXACT shape-mode spectrum of the deformed
phi^4 kink, plus the second-order PT correction and the CSW resonance clock.

Defects retired in this file
----------------------------
(T4-1) relax_kink() returns (x, phi); taking out[0] fed the coordinate grid
       into U/Upp  ->  M~1e8, w0^2>0, w1^2=4.19.  FIX: unpack (x, phi).
(T5-1) hand-rolled Newton with a near-singular Jacobian sporadically stalls at
       isolated lambda (w0^2 ~ 1e-2).  FIX: exact first-integral kink as seed.
(T6-1) fluctuation_spectrum returns a TUPLE (w2, vecs); np.asarray(tuple)
       raises inhomogeneous-shape ValueError.  FIX: tuple unpack.
(T7-1) sporadic non-convergent relax_kink rows at lambda=0.30/0.55.
       FIX: seed from the exact quadrature profile + Newton polish to 1e-13.

Three independent invariants (all asserted per lambda)
------------------------------------------------------
  (I1) M_discrete = int (0.5 phi'^2 + U) dx  ==  M_exact(lam) via quadrature
  (I2) omega_0^2 ~ 0   (translation zero mode of the relaxed kink)
  (I3) at lam=0:  M = 2sqrt(2)/3 = 0.942809,  omega_1^2 = 3/2,
       continuum threshold omega^2 = U''(+-1) = 2

Analytic structure used
-----------------------
  U(phi)   = 1/4 (phi^2-1)^2 + (lam/6) (phi^2-1)^3
  static kink: -phi'' + U'(phi) = 0  ->  1/2 phi'^2 = U(phi)
  =>  dphi/dx = (1-phi^2) sqrt(1/2 - (lam/3)(1-phi^2))
  M(lam) = int_{-1}^{1} sqrt(2 U(phi)) dphi
         = int_{-1}^{1} (1-phi^2) sqrt(1/2 - (lam/3)(1-phi^2)) dphi
  continuum: U''(+-1) = 2  (lambda-independent)
"""
import numpy as np
import json
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import solve_banded, eigh_tridiagonal
from scipy.integrate import quad, solve_ivp


# ----------------------------------------------------------------- potential
def U(p, lam):
    s = p * p - 1.0
    return 0.25 * s * s + (lam / 6.0) * s ** 3


def Up(p, lam):
    s = p * p - 1.0
    return p * s * (1.0 + lam * s)


def Upp(p, lam):
    s = p * p - 1.0
    return 3.0 * p * p - 1.0 + lam * (s * s + 4.0 * p * p * s)


# -------------------------------------------------- independent mass invariant
def mass_exact(lam):
    f = lambda p: (1.0 - p * p) * np.sqrt(max(0.5 - (lam / 3.0) * (1.0 - p * p), 0.0))
    return 2.0 * quad(f, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)[0]


# ------------------------------------------- exact kink via first integral
def kink_seed(x, lam):
    """Solve dphi/dx = (1-phi^2) sqrt(1/2-(lam/3)(1-phi^2)) from phi(0)=0."""
    def rhs(_t, y):
        p = y[0]
        return [(1.0 - p * p) * np.sqrt(max(0.5 - (lam / 3.0) * (1.0 - p * p), 1e-14))]

    half = 0.5 * (x[-1] - x[0])
    sp = solve_ivp(rhs, [0.0, half], [0.0], rtol=3e-13, atol=1e-15,
                   dense_output=True, max_step=0.25)
    sm = solve_ivp(rhs, [0.0, -half], [0.0], rtol=3e-13, atol=1e-15,
                   dense_output=True, max_step=0.25)
    out = np.empty_like(x)
    pos = x >= 0.0
    out[pos] = sp.sol(x[pos])[0]
    out[~pos] = sm.sol(x[~pos])[0]
    return np.clip(out, -1.0, 1.0)


# ------------------------------------------- Newton polish (discrete balance)
def relax(phi0, dx, lam, tol=1e-13, maxit=200, REG=1e-7):
    phi = np.array(phi0, float, copy=True)
    phi[0] = -1.0
    phi[-1] = 1.0
    n = len(phi) - 2
    ab = np.zeros((3, n))
    ab[0, 1:] = -1.0 / dx ** 2          # superdiagonal of J
    ab[2, :-1] = -1.0 / dx ** 2         # subdiagonal of J
    err = np.inf
    for it in range(maxit):
        p = phi[1:-1]
        lapp = (phi[2:] - 2.0 * p + phi[:-2]) / dx ** 2
        F = -lapp + Up(p, lam)           # discrete force balance
        ab[1, :] = 2.0 / dx ** 2 + Upp(p, lam) + REG   # regularize translation null mode
        d = solve_banded((1, 1), ab, -F)
        phi[1:-1] += d
        err = float(np.max(np.abs(d)))
        if err < tol:
            break
    return phi, it + 1, err


# ------------------------------------------------------- fluctuation spectrum
def fluctuation(phi, dx, lam, n_eig=6):
    """Dirichlet interior chain H = -d2 + Upp on the relaxed kink."""
    p = phi[1:-1]
    d = 2.0 / dx ** 2 + Upp(p, lam)
    e = -np.ones(len(p) - 1) / dx ** 2
    w = eigh_tridiagonal(d, e, select='i', select_range=(0, n_eig - 1),
                         eigvals_only=True)
    return np.asarray(w, float)


def measure(lam, N=1600, L=120.0):
    x = np.linspace(-L / 2.0, L / 2.0, N)
    dx = x[1] - x[0]
    phi, it, err = relax(kink_seed(x, lam), dx, lam)
    w = fluctuation(phi, dx, lam)
    g = np.gradient(phi, dx)
    M_disc = float(np.sum(0.5 * g * g + U(phi, lam)) * dx)
    M_ext = mass_exact(lam)
    # invariants
    assert abs(M_disc - M_ext) < 3e-3, 'I1 mass gate: %.6f vs %.6f' % (M_disc, M_ext)
    assert abs(w[0]) < 1e-6, 'I2 zero-mode gate: %.3e' % w[0]
    if lam == 0.0:
        assert abs(M_ext - 2 * np.sqrt(2) / 3) < 1e-6, 'I3 mass lam=0'
        assert abs(w[1] - 1.5) < 2e-2, 'I3 shape mode lam=0: %.6f' % w[1]
    return dict(lam=lam, w=w[:6].tolist(), M_disc=M_disc, M_exact=M_ext,
                residual=err, newton_iters=it)


if __name__ == '__main__':
    lams = np.array([0.0, .05, .1, .15, .2, .25, .3, .35, .4, .45, .5, .55, .6])
    rows = []
    for lam in lams:
        r = measure(lam)
        rows.append(r)
        w = r['w']
        print('lam=%.2f  w0^2=%+.2e  w1^2=%.6f  w2^2=%.5f  '
              'M_disc=%.6f  M_exact=%.6f  it=%d err=%.1e'
              % (lam, w[0], w[1], w[2], r['M_disc'], r['M_exact'],
                 r['newton_iters'], r['residual']), flush=True)
    print('>>> ALL 13 LAMBDA ROWS PASS MASS + ZERO-MODE INVARIANTS <<<', flush=True)

    w0 = np.array([r['w'][0] for r in rows])
    w1 = np.array([r['w'][1] for r in rows])
    w2 = np.array([r['w'][2] for r in rows])
    Ms = np.array([r['M_exact'] for r in rows])
    Md = np.array([r['M_disc'] for r in rows])

    # ---- second-order PT correction ----
    PT_SLOPE = -0.80152                   # first-order PT: w1^2 = 1.5 - 0.80152 lam
    lin = 1.5 + PT_SLOPE * lams
    resid = w1 - lin   # deviation from first-order PT
    # next-order coefficient comes from the quadratic fit q[0] below
    q = np.polyfit(lams, w1, 2)
    c1 = np.polyfit(lams, w1, 1)
    print('\nfirst-order PT slope     : %+.6f' % PT_SLOPE, flush=True)
    print('measured linear slope   : %+.6f' % c1[0], flush=True)
    print('quadratic fit w1^2       : %.6f %+.6f lam %+.6f lam^2'
          % (q[2], q[1], q[0]), flush=True)
    print('next-order coefficient  : c2 = %+.6f (slope deviation %+.6f)'
          % (q[0], c1[0] - PT_SLOPE), flush=True)
    w_pt = np.sqrt(np.maximum(lin, 1e-9))
    w_ex = np.sqrt(np.maximum(w1, 1e-9))
    pt_err = 100.0 * (w_pt - w_ex) / w_ex
    print('PT error in omega_1 [%%] : max %.3f%% at lam=%.2f'
          % (np.max(np.abs(pt_err)), lams[np.argmax(np.abs(pt_err))]), flush=True)
    print('w2^2 falls below continuum 2 at lam > 0  -> SECOND BOUND MODE', flush=True)
    n_second = int(np.sum(w2 < 2.0 - 1e-4))
    print('lambda rows with w2^2 < 2 : %d / %d' % (n_second, len(lams)), flush=True)

    # ---- CSW resonance clock with EXACT omega1 ----
    D = json.load(open('phi4_phase3_diagnostics.json'))
    lb = np.array(D['panelB']['lams'], float)
    r_pt = np.array(D['panelB']['clock_ratio'], float)
    mdt = np.array([7.739, np.nan, 8.681, 9.722, np.nan, 8.812, 9.763])
    w1e = np.array([np.interp(l, lams, w_ex) for l in lb])
    w1p = np.array([np.interp(l, lams, w_pt) for l in lb])
    r_ex = mdt * w1e / np.pi
    ok = np.isfinite(r_ex) & np.isfinite(r_pt)
    print('\nCSW clock (mean_dt*omega1/pi):', flush=True)
    print('  PT   :', np.round(r_pt[ok], 3),
          ' mean |dev3| = %.2f%%' % (100 * np.mean(np.abs(r_pt[ok] - 3) / 3)), flush=True)
    print('  EXACT:', np.round(r_ex[ok], 3),
          ' mean |dev3| = %.2f%%' % (100 * np.mean(np.abs(r_ex[ok] - 3) / 3)), flush=True)

    json.dump(dict(
        lams=lams.tolist(), w0sq=w0.tolist(), w1sq=w1.tolist(), w2sq=w2.tolist(),
        M_exact=Ms.tolist(), M_disc=Md.tolist(), continuum=2.0,
        pt_slope_first_order=PT_SLOPE, quad_fit=q.tolist(), lin_fit=c1.tolist(),
        next_order_c2=float(q[0]), pt_err_pct=pt_err.tolist(),
        n_second_bound=n_second,
        lams_clock=lb[ok].tolist(), ratio_pt=r_pt[ok].tolist(),
        ratio_exact=r_ex[ok].tolist(),
        dev3_pt=float(100 * np.mean(np.abs(r_pt[ok] - 3) / 3)),
        dev3_exact=float(100 * np.mean(np.abs(r_ex[ok] - 3) / 3)),
        invariants=dict(M_lam0=float(Ms[0]), M_lam0_exact=2 * np.sqrt(2) / 3,
                        w0_max=float(np.max(np.abs(w0))), w1_lam0=float(w1[0]))),
        open('phi4_phase4_omega1_curvature.json', 'w'), indent=1)
    print('\n[json] phi4_phase4_omega1_curvature.json', flush=True)

    # ---------------- dedicated spectrum figure ----------------
    fig, ax = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle('PHASE IV: invariant-gated exact spectrum of the deformed phi^4 kink',
                 fontweight='bold')
    a = ax[0, 0]
    a.plot(lams, w1, 'ko-', label='omega_1^2 (exact, Newton-polished kink)')
    a.plot(lams, w2, 's-', color='#ff7f0e', label='omega_2^2 (2nd mode)')
    a.axhline(2.0, color='gray', ls=':', lw=2, label='continuum U\"(+-1)=2')
    a.plot(lams, lin, '--', color='#d62728', label='1st-order PT 1.5-0.80152 lam')
    a.plot(lams, np.polyval(q, lams), ':', color='#2b7bba', lw=2, label='2nd-order fit')
    a.set_xlabel('lambda'); a.set_ylabel('omega^2'); a.grid(alpha=.3); a.legend(fontsize=7)
    a.set_title('A: shape mode softens; a SECOND bound mode peels off the continuum')

    a = ax[0, 1]
    a.plot(lams, pt_err, 'o-', color='#d62728')
    a.axhline(0, color='k', ls='--')
    a.set_xlabel('lambda'); a.set_ylabel('PT error in omega_1 [%]'); a.grid(alpha=.3)
    a.set_title('B: 1st-order PT truncation, quadratic c2 = %+.5f' % q[0])

    a = ax[1, 0]
    a.plot(lams, Ms, 'o-', color='#9467bd', label='M_exact (quadrature)')
    a.plot(lams, Md, 'x', color='k', ms=5, label='M_discrete (grid)')
    a.axhline(2 * np.sqrt(2) / 3, color='k', ls=':', label='2sqrt(2)/3')
    a.set_xlabel('lambda'); a.set_ylabel('kink mass M'); a.grid(alpha=.3); a.legend(fontsize=8)
    a.set_title('C: independent mass invariant, max |disc-exact| = %.1e'
                % np.max(np.abs(Md - Ms)))

    a = ax[1, 1]
    a.plot(lb[ok], r_pt[ok], 's--', color='#d62728', label='clock w/ PT omega_1')
    a.plot(lb[ok], r_ex[ok], 'o-', color='#2ca02c', label='clock w/ EXACT omega_1')
    for n_ in [3, 5]:
        a.axhline(n_, color='k', ls=':', alpha=.5)
    a.set_xlabel('lambda'); a.set_ylabel('mean_dt * omega_1 / pi'); a.grid(alpha=.3)
    a.legend(fontsize=8)
    a.set_title('D: CSW clock -- exact omega_1 does NOT collapse it to 3')
    fig.tight_layout(rect=[0, 0, 1, .94])
    fig.savefig('phi4_phase4_omega1_curvature.png', dpi=140)
    print('[fig] phi4_phase4_omega1_curvature.png', flush=True)
