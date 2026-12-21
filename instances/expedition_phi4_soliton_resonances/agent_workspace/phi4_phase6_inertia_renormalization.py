#!/usr/bin/env python3
"""
PHASE VI -- Adjudication of the naive collective-coordinate (CC) model for the soft mode
of the deformed phi^4 kink, lambda -> 3/2, plus deep-cascade extension to eps = 1e-5.
(Correct filename; complete with main(), figure, JSON, __main__ guard. Supersedes the
turn-5 mis-filed truncated body that briefly overwrote phi4_phase5_deep_analysis.py.)

CORRIGENDUM CONTEXT (dossier section 6, pre-registered before this run):
  * The earlier "mu_eff ~ 2.7 mu_naive" was a deficit-COEFFICIENT ratio (0.974/0.355),
    not an inertia ratio. Correct naive-CC statement:
        omega_1^2 = V''(R0)/mu,  V''(R0) = kappa*eps/6,  mu_naive = M_full(lambda)/4
        =>  C_naive(eps) = omega_1^2/eps = 2*kappa/(3*M_full(lambda)),  C_naive(0) = 4/3.
  * The heteroclinic is UNIQUE (C = phi'^2/2 - U conserved, forced to 0 by boundary data);
    the log "plateau" is the finite-slope crossing of the exact first-integral kink,
    R(|phi|<0.1) = 2*sqrt(2)*asinh(0.1*sqrt(3/(2*eps))). No second branch, no V(R) shooting.

PRE-REGISTERED TESTS (verdicts computed at runtime, never pre-filled):
  P6-A  M_full(eps) = M0*(1 + a*eps*ln(1/eps) + b*eps), M0 = sqrt(2)/4,
        theory a = 2/3 (log-divergent quadrature near phi = 0); gate |a/(2/3)-1| < 0.10
        (turn-8 empirical check: a(eps<=1e-3)=0.66539, -0.19% vs 2/3; mass INCREASES with eps)
  P6-B  robustness of measured eps*ln coefficient of y = omega_1^2/eps:
        free-fit vs fixed-intercept(4/3) vs deep-ratio, spread < 0.08
  P6-C  naive closure: max |C_naive/y - 1| < 2.5% over merged deep set
  P6-D  deep ratio r = (4/3 - y)/(eps*ln(1/eps)) in [0.30, 0.55] at deepest eps;
        L-arbitration invariance (L=180 vs L=120 at identical eps,dx)

Engine: exact first-integral seed (solve_ivp), Tikhonov-regularized banded Newton with
RESIDUAL gating (max|F| < 1e-9; replaces phase5's step-gate that stalled on soft modes),
spectra by eigh_tridiagonal, Richardson dx/2 pairs per eps.
"""
import os, json, math, time
import numpy as np
from scipy.linalg import solve_banded, eigh_tridiagonal
from scipy.integrate import quad, solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SMOKE = os.environ.get('SMOKE', '0') == '1'   # MUST precede TAG (World C: no env -> full)
TAG = 'smoke' if SMOKE else 'full'
try:
    from colony_lib.persistence import StageTracker
    TR = StageTracker('phi4_phase6_%s' % TAG)
except Exception:
    TR = None
LBOX = 120.0
DX0 = 120.0 / 1599.0

# --------------------------------------------------------------- potential/ODE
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
    f = lambda q: (1.0 - q * q) * math.sqrt(max(0.5 - (lam / 3.0) * (1.0 - q * q), 0.0))
    return 2.0 * quad(f, 0.0, 1.0, epsabs=1e-13, epsrel=1e-13, limit=200)[0]

def kink_seed(x, lam):
    def rhs(_t, y):
        p = y[0]
        return [(1.0 - p * p) * math.sqrt(max(0.5 - (lam / 3.0) * (1.0 - p * p), 1e-14))]
    half = 0.5 * (x[-1] - x[0])
    kw = dict(rtol=3e-13, atol=1e-15, dense_output=True, max_step=0.25)
    sp = solve_ivp(rhs, [0.0, half], [0.0], **kw)
    sm = solve_ivp(rhs, [0.0, -half], [0.0], **kw)
    out = np.empty_like(x)
    pos = x >= 0.0
    out[pos] = sp.sol(x[pos])[0]
    out[~pos] = sm.sol(x[~pos])[0]
    return np.clip(out, -1.0, 1.0)

def relax(phi0, dx, lam, tol=1e-9, maxit=250, REG=1e-7):
    """Residual-gated Tikhonov banded Newton: J = -D2 + Upp + REG."""
    phi = np.array(phi0, float, copy=True)
    phi[0] = -1.0
    phi[-1] = 1.0
    n = len(phi) - 2
    ab = np.zeros((3, n))
    ab[0, 1:] = -1.0 / dx ** 2
    ab[2, :-1] = -1.0 / dx ** 2
    it, res = 0, np.inf
    for it in range(1, maxit + 1):
        p = phi[1:-1]
        F = -(phi[2:] - 2.0 * p + phi[:-2]) / dx ** 2 + Up(p, lam)
        res = float(np.max(np.abs(F)))
        if res < tol:
            break
        ab[1, :] = 2.0 / dx ** 2 + Upp(p, lam) + REG
        phi[1:-1] += solve_banded((1, 1), ab, -F)
    return phi, it, res

def spectrum(phi, dx, lam, n_eig=24):
    p = phi[1:-1]
    d = 2.0 / dx ** 2 + Upp(p, lam)
    e = -np.ones(len(p) - 1) / dx ** 2
    return np.asarray(eigh_tridiagonal(d, e, select='i',
                                       select_range=(0, n_eig - 1),
                                       eigvals_only=True), float)

def R_exact(lam, pcross=0.1):
    f = lambda q: 1.0 / ((1.0 - q * q) *
                         math.sqrt(max(0.5 - (lam / 3.0) * (1.0 - q * q), 1e-300)))
    return 2.0 * quad(f, 0.0, pcross, epsabs=1e-13, epsrel=1e-13, limit=200)[0]

def R_asinh(eps):
    return 2.0 * math.sqrt(2.0) * math.asinh(0.1 * math.sqrt(3.0 / (2.0 * eps)))

# ------------------------------------------------------------------ measurement
def measure_point(lam, Lbox, dx):
    N = int(round(Lbox / dx)) + 1
    x = np.linspace(-Lbox / 2.0, Lbox / 2.0, N)
    phi, it, res = relax(kink_seed(x, lam), dx, lam)
    w = spectrum(phi, dx, lam)
    w0sq, w1sq = float(w[0]), float(w[1])
    eps = 1.5 - lam
    inside = np.abs(phi) < 0.1
    return dict(lam=float(lam), eps=float(eps), dx=float(dx), L=float(Lbox),
                w0sq=w0sq, w1sq=w1sq, y=w1sq / eps,
                R_num=float(np.count_nonzero(inside)) * dx, R_exact=R_exact(lam),
                R_asinh=R_asinh(eps), n_bound=int(np.count_nonzero(w < 2.0)),
                newton_it=int(it), residual=res,
                gates=dict(zero_mode=bool(abs(w0sq) < 1e-6),
                           stable=bool(w1sq >= -1e-9), residual=bool(res < 1e-8)))

# -------------------------------------------------------------------- prior data
# y = omega_1^2/eps from phase V (phi4_phase5_adjudication.json; dx/4-dx/8 grids,
# Richardson p = 2.00 verified, L-arbitrated). Inlined for World C self-containment.
PRIOR = [(0.005, 1.3240242), (0.0025, 1.3279352), (0.001, 1.330764),
         (0.0005, 1.331885), (0.00025, 1.332521)]

def stage_cascade():
    key = 'deep_cascade_v2'
    if TR is not None and TR.is_done(key):
        return TR.get_stage(key)
    if SMOKE:
        rows = [(2.5e-4, DX0 / 4.0, LBOX), (1.0e-4, DX0 / 8.0, LBOX)]
    else:
        rows = [(1.0e-3, DX0 / 4.0, LBOX), (2.5e-4, DX0 / 4.0, LBOX),
                (1.0e-4, DX0 / 8.0, LBOX), (1.0e-4, DX0 / 16.0, LBOX),
                (2.5e-5, DX0 / 8.0, LBOX), (2.5e-5, DX0 / 16.0, LBOX),
                (1.0e-5, DX0 / 8.0, LBOX), (1.0e-5, DX0 / 16.0, LBOX),
                (1.0e-5, DX0 / 8.0, 180.0)]
    out = []
    for eps, dx, Lb in rows:
        r = measure_point(1.5 - eps, Lb, dx)
        r['ok'] = all(r['gates'].values())
        out.append(r)
        print('[cascade] eps=%-8g L=%3.0f dx=%.5f y=%.7f w1sq=%.6e R=%.3f (exact %.3f) '
              'it=%3d res=%.1e %s'
              % (eps, Lb, dx, r['y'], r['w1sq'], r['R_num'], r['R_exact'],
                 r['newton_it'], r['residual'], 'OK' if r['ok'] else 'GATE-FAIL'),
              flush=True)
    arb = []
    for r in out:
        if r['L'] != LBOX:
            for s in out:
                if (s['L'] == LBOX and s['eps'] == r['eps'] and s['dx'] == r['dx']):
                    arb.append(abs(r['y'] - s['y']))
    if arb:
        print('[cascade] L-arbitration max|dy| = %.2e' % max(arb), flush=True)
    if TR is not None:
        TR.save_stage(key, out)
    return out

def stage_mass():
    key = 'mass_ladder_v2'
    if TR is not None and TR.is_done(key):
        return TR.get_stage(key)
    ladder = ([1e-3, 2.5e-4, 1.0e-4] if SMOKE else
              [1e-2, 5e-3, 2.5e-3, 1e-3, 5e-4, 2.5e-4, 1e-4, 2.5e-5, 1e-5])
    M0 = math.sqrt(2.0) / 4.0
    Ms = [mass_exact(1.5 - e) for e in ladder]

    def fit(sub):
        x = np.array([e * math.log(1.0 / e) for e in sub])
        A = np.vstack([x, np.array(sub)]).T
        rhs = np.array([Ms[ladder.index(e)] for e in sub]) / M0 - 1.0
        co, *_ = np.linalg.lstsq(A, rhs, rcond=None)
        return co
    a, b = fit([e for e in ladder if e <= 1e-3])   # deep subset (clean asymptotics)
    a2, b2 = fit(ladder)                            # full ladder (eps^2*ln contamination)
    out = dict(ladder=ladder, M=Ms, M0=M0,
               a_deep=float(a), b_deep=float(b), a_all=float(a2), b_all=float(b2),
               a_theory=2.0 / 3.0, a_err=float(a / (2.0 / 3.0) - 1.0))
    print('[mass] deep fit: a=%.5f (theory 2/3 = %.5f, err %+.2f%%) b=%.5f | '
          'all-eps fit a=%.5f' % (a, 2.0 / 3.0, 100.0 * out['a_err'], b, a2), flush=True)
    if TR is not None:
        TR.save_stage(key, out)
    return out

def naive_C(eps):
    return 2.0 * math.sqrt(0.5 - eps) / (3.0 * mass_exact(1.5 - eps))

def stage_decomposition(cascade, massinfo):
    rk = lambda e: round(e, 12)          # 1.5-1.499 != 0.001 in floats; normalize keys
    by_eps = {}
    for r in cascade:
        by_eps.setdefault(rk(r['eps']), []).append(r)
    merged, cross = [], []
    for pe, y5 in PRIOR:
        rows_e = sorted([r for r in by_eps.get(rk(pe), []) if r['L'] == LBOX],
                        key=lambda r: r['dx'])
        if rows_e:
            y_num = rows_e[-1]['y']
            cross.append((pe, y5, y_num, abs(y_num - y5)))
            y_best = ((4.0 * rows_e[-1]['y'] - rows_e[0]['y']) / 3.0
                      if len(rows_e) > 1 else y_num)
        else:
            y_best = y5
        merged.append((pe, y_best))
    for ekey, rows_e in by_eps.items():
        if not any(abs(ekey - pe) < 1e-12 for pe, _ in PRIOR):
            rows_l = sorted([r for r in rows_e if r['L'] == LBOX], key=lambda r: r['dx'])
            y_best = ((4.0 * rows_l[-1]['y'] - rows_l[0]['y']) / 3.0
                      if len(rows_l) > 1 else rows_l[-1]['y'])
            merged.append((rows_l[-1]['eps'], y_best))
    merged.sort(key=lambda t: -t[0])
    ee = np.array([m[0] for m in merged])
    yy = np.array([m[1] for m in merged])
    xl = ee * np.log(1.0 / ee)
    A3 = np.vstack([np.ones_like(ee), ee, xl]).T
    c_free, *_ = np.linalg.lstsq(A3, yy, rcond=None)
    c_fix = float(np.linalg.lstsq(xl[:, None], yy - 4.0 / 3.0, rcond=None)[0][0])
    r_deep = float((4.0 / 3.0 - yy[-1]) / xl[-1])
    cn = np.array([naive_C(e) for e in ee])
    dev = np.abs(cn / yy - 1.0)
    dmu = cn / yy - 1.0                                  # = mu_naive/mu_eff - 1
    c_free_n, *_ = np.linalg.lstsq(A3, cn, rcond=None)   # same protocol on naive model
    # common positive-deficit convention: -(eps*ln coefficient) vs deep ratio
    d_free, d_fix = -float(c_free[2]), -c_fix
    spread = float(max(d_free, d_fix, r_deep) - min(d_free, d_fix, r_deep))
    v = dict(P6_A=bool(abs(massinfo['a_err']) < 0.10),
             P6_B=bool(spread < 0.08),
             P6_C=bool(float(dev.max()) < 0.025),
             P6_D=bool(0.30 <= r_deep <= 0.55))
    print('[decomp] merged %d pts (deepest eps=%.1e)' % (len(ee), ee[-1]), flush=True)
    print('[decomp] c_free=%.4f c_fix=%.4f r_deep=%.4f (spread %.4f) | '
          'c_naive_fit=%.4f (theory -(4/3)*a_mass = %.4f)'
          % (c_free[2], c_fix, r_deep, spread, c_free_n[2],
             -(4.0 / 3.0) * massinfo['a_deep']), flush=True)
    print('[decomp] max|C_naive/y-1| = %.4f%% ; mu_naive/mu_eff-1 at deepest = %+.5f'
          % (100.0 * dev.max(), dmu[-1]), flush=True)
    print('[verdict] P6-A(mass a=2/3) %s | P6-B(c robust) %s | P6-C(naive<2.5%%) %s | '
          'P6-D(deep ratio) %s'
          % tuple('PASS' if x else 'FAIL' for x in
                  (v['P6_A'], v['P6_B'], v['P6_C'], v['P6_D'])), flush=True)
    if cross:
        print('[repro] phase5 cross-check (eps, y5, y_new, |dy|):', flush=True)
        for e, y5, yn, d in cross:
            print('         %.4g  %.7f  %.7f  %.2e' % (e, y5, yn, d), flush=True)
    return dict(merged=[(float(e), float(y)) for e, y in merged],
                eps=ee.tolist(), y=yy.tolist(),
                c_free=[float(x) for x in c_free],
                c_free_naive=[float(x) for x in c_free_n],
                c_fix=c_fix, r_deep=r_deep, spread=spread, C_naive=cn.tolist(),
                max_dev=float(dev.max()), dmu=dmu.tolist(),
                a_mass=massinfo['a_deep'], a_theory=massinfo['a_theory'],
                cross=[(float(w), float(x), float(y), float(z))
                       for w, x, y, z in cross], verdicts=v)

# ------------------------------------------------------------------------ figure
def make_figure(massinfo, dec, path):
    eps = np.array(dec['eps'])
    y = np.array(dec['y'])
    cn = np.array(dec['C_naive'])
    xl = eps * np.log(1.0 / eps)
    c0, c1, c2 = dec['c_free']
    fig, axs = plt.subplots(2, 2, figsize=(13.5, 10.5), constrained_layout=True)
    fig.suptitle('PHASE VI: naive-CC adjudication for the deformed-phi4 kink soft mode '
                 '(corrigendum tests P6-A/B/C/D)', fontsize=13)

    ax = axs[0, 0]
    eg = np.geomspace(eps.min(), eps.max(), 200)
    ax.semilogx(eg, c0 + c1 * eg + c2 * eg * np.log(1.0 / eg), 'b-',
                label='free fit %.4f%+.3f$\\epsilon$%+.3f$\\epsilon\\ln$'
                      % (c0, c1, c2))
    ax.semilogx(eg, [naive_C(e) for e in eg], 'g--',
                label=r'naive CC  $2\kappa/(3M_{\rm full})$')
    ax.semilogx(eps, y, 'ko', ms=6, label=r'measured $y=\omega_1^2/\epsilon$')
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$\omega_1^2/\epsilon$')
    ax.set_title('A: closure  max|C_naive/y-1| = %.2f%%  [P6-C %s]'
                 % (100 * dec['max_dev'], 'PASS' if dec['verdicts']['P6_C'] else 'FAIL'))
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axs[0, 1]
    lad = np.array(massinfo['ladder'])
    Mm = np.array(massinfo['M']) / massinfo['M0'] - 1.0
    ax.semilogx(lad * np.log(1.0 / lad), Mm, 'ko', ms=5,
                label=r'measured $M_{\rm full}/M_0-1$')
    xg = np.geomspace(max(xl.min(), 1e-12), xl.max() * 1.05, 60)
    ax.semilogx(xg, massinfo['a_deep'] * xg, 'r-', lw=1.5,
                label='deep fit a=%.4f (theory 2/3=%.4f) [P6-A %s]'
                      % (massinfo['a_deep'], massinfo['a_theory'],
                         'PASS' if dec['verdicts']['P6_A'] else 'FAIL'))
    ax.set_xlabel(r'$\epsilon\ln(1/\epsilon)$'); ax.set_ylabel(r'$M_{\rm full}/M_0-1$')
    ax.set_title('B: mass log-inheritance (log-divergent quadrature)')
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axs[1, 0]
    dmu = np.array(dec['dmu'])
    ax.semilogx(eps, dmu, 'ko', ms=6, label=r'$C_{\rm naive}/y-1=\mu_{\rm naive}/\mu_{\rm eff}-1$')
    guide = 0.75 * (dec['c_free_naive'][2] - dec['c_free'][2]) * xl
    ax.semilogx(eps, guide, 'b--', lw=1,
                label=r'guide $(3/4)(c_n-c_y)\,\epsilon\ln$')
    ax.axhline(0.0, color='k', lw=0.5)
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$\mu_{\rm naive}/\mu_{\rm eff}-1$')
    ax.set_title('C: inertia shift is O(eps*ln), sub-percent (NOT a factor 2.7)')
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    ax = axs[1, 1]
    rr = (4.0 / 3.0 - y) / xl
    ax.semilogx(eps, rr, 'ko', ms=6, label=r'$(4/3-y)/(\epsilon\ln)$ per point')
    ax.axhspan(0.30, 0.55, color='g', alpha=0.15)
    ax.axhline(dec['c_free'][2], color='b', ls='-', lw=1, label='free fit c=%.4f'
               % dec['c_free'][2])
    ax.axhline(dec['c_free_naive'][2], color='g', ls='--', lw=1,
               label='naive c=%.4f' % dec['c_free_naive'][2])
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$r(\epsilon)$')
    ax.set_title('D: deep ratio r=%.4f [P6-D %s], spread %.4f [P6-B %s]'
                 % (dec['r_deep'], 'PASS' if dec['verdicts']['P6_D'] else 'FAIL',
                    dec['spread'], 'PASS' if dec['verdicts']['P6_B'] else 'FAIL'))
    ax.legend(fontsize=8); ax.grid(alpha=0.3)

    fig.savefig(path, dpi=140)
    plt.close(fig)

def main():
    t0 = time.time()
    cascade = stage_cascade()
    massinfo = stage_mass()
    dec = stage_decomposition(cascade, massinfo)
    results = dict(SMOKE=SMOKE, cascade=cascade, mass=massinfo, decomp=dec,
                   elapsed_s=time.time() - t0)
    with open('phi4_phase6_inertia_renormalization.json', 'w') as f:
        json.dump(results, f, default=lambda o: (o.tolist() if isinstance(o, np.ndarray)
                                                 else str(o)))
    print('[save] phi4_phase6_inertia_renormalization.json', flush=True)
    make_figure(massinfo, dec, 'phi4_phase6_inertia_renormalization.png')
    print('[done] elapsed %.1fs' % (time.time() - t0), flush=True)

if __name__ == '__main__':
    main()
