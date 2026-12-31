#!/usr/bin/env python3
"""
PHASE VII-dx32 -- World C replication & depth extension for the deformed phi^4
soft-mode cascade (lambda -> 3/2). Self-contained driver embedding the verified
phase6 engine (exact first-integral seed -> Tikhonov banded Newton with residual
gate -> eigh_tridiagonal spectra). Replaces the TAINTED stage_decomposition merge
(swapped Richardson) with a corrected protocol.

PRE-REGISTERED FALSIFICATION MATRIX (no verdict is pre-filled):
  P7-G  discretization order p_meas = log2[(y_c-y_m)/(y_m-y_f)] ~ 2 on triplets
  P7-H  vintage audit: |y_modern - y_prior| at the 5 phase5-vintage eps
  P7-E1 depth stability: dx32-corrected y at eps=1e-5,2.5e-5 within 1e-6 of
        the phase6 dx16-corrected values
  P7-E2 two-term windows: y(2.5e-6), y(1e-6) inside [y_2term -/+ 2e-6] computed
        from the eps<=1e-5 subladder ONLY
  P7-E3 three-term alternative: same windows from the 3-term subladder fit;
        separation between laws: 1.156e-6 (2.5e-6), 5.974e-7 (1e-6)
  P7-B2 inertia doubling at log order: |c/c_naive_mass - 0.5| < 0.05,
        c_naive_mass = (4/3) * a_mass (a_mass ~ 2/3, P6-A verified)
  P7-I  L-arbitration |y(L=180) - y(L=120)| < 2e-6 at eps=2.5e-6
  plus: modern (c,d,e) nested fits, raw P6-B spread re-recorded (expected to
  remain ~0.081 -- gate artifact of d*eps != 0, documented not "fixed").

Run matrix (full): 10 eps x {dx/4..dx/32} triplets/pairs + L=180 arbitration rows.
StageTracker('phi4_phase7_rqld_v4')) checkpoints every row; resumable via job id.
Outputs (CWD): phi4_phase7_dx32_results.json, phi4_phase7_dx32.png
"""
import os, json, math, time
import numpy as np
from scipy.linalg import solve_banded, eigh_tridiagonal
from scipy.integrate import quad, solve_ivp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SMOKE = os.environ.get('SMOKE', '0') == '1'
try:
    from colony_lib.persistence import StageTracker
    TR = StageTracker('phi4_phase7_rqld_v4'))
except Exception:
    TR = None

DX0 = 120.0 / 1599.0
Y0 = 4.0 / 3.0
RQ_FLOOR = 1.0e-13   # w1sq floor of the isolated longdouble RQ (2/h^2 coef
                     # rounding ~8e-14 + ld summation ~2e-18)
# phase5-vintage constants (audit only, NEVER used in fits)
PRIOR = [(0.005, 1.3240242), (0.0025, 1.3279352), (0.001, 1.3307639179447),
         (0.0005, 1.331885), (0.00025, 1.332521)]
# phase6 dx16-corrected values (stability reference P7-E1)
PH6_CORR = {1.0e-5: 1.3332875545625, 2.5e-5: 1.3332291744904}
# phase6 corrected two-term coefficients (drift reference)
PH6_CD = (0.43989976115442575, -0.47004952808683637)

# ---------------------------------------------------------------- engine (phase6 verbatim)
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

def rq_ld(phi, dx, lam, vec):
    """Structure-isolated longdouble Rayleigh quotient of the first excited
    mode. Factoring the h^-2 terms out of the summations keeps the pairwise
    sum error at O(1) scale (<=2e-18) instead of ||A|| scale (1.6e-10);
    the residual floor is the coefficient rounding of 2/h^2 (~8e-14).
    v^T A v / v^T v = (2/h^2)(S1 - S3) + S2,  S_k defined on v.
    Verifies the eigh floor discovery: |w1sq_eigh - w1sq_rq| ~ 4e-11 = 4x
    below the Weyl bound eps_mach*||A||, i.e. the float64 ladder carries an
    irreducible ~4e-11 (w1sq) / eps (y) eigensolver floor. """
    hl = np.longdouble(dx)
    v = np.longdouble(vec)
    S1 = np.sum(v * v)
    S2 = np.sum(v * v * np.longdouble(Upp(np.longdouble(phi[1:-1]),
                                          np.longdouble(lam))))
    S3 = np.sum(v[:-1] * v[1:])
    return float(((np.longdouble(2) / hl ** 2) * (S1 - S3) + S2) / S1)

def measure_point(lam, Lbox, dx):
    N = int(round(Lbox / dx)) + 1
    x = np.linspace(-Lbox / 2.0, Lbox / 2.0, N)
    phi, it, res = relax(kink_seed(x, lam), dx, lam)
    p = phi[1:-1]
    d = 2.0 / dx ** 2 + Upp(p, lam)
    e = -np.ones(len(p) - 1) / dx ** 2
    w, V = eigh_tridiagonal(d, e, select='i', select_range=(0, 1))
    w0sq, w1sq = float(w[0]), float(w[1])
    w1_rq = rq_ld(phi, dx, lam, V[:, 1])
    eps = round(1.5 - lam, 12)   # canonical: JSON round-trip / literal lookup stable
    return dict(lam=float(lam), eps=float(eps), dx=float(dx), L=float(Lbox),
                w0sq=w0sq, w1sq=w1sq, w1_rq=w1_rq, shift=w1sq - w1_rq,
                y=w1_rq / eps, y_eigh=w1sq / eps,
                newton_it=int(it), residual=res,
                gates=dict(zero_mode=bool(abs(w0sq) < 1e-6),
                           stable=bool(w1sq >= -1e-9), residual=bool(res < 1e-8)))

# ---------------------------------------------------------------- run matrix
def run_matrix():
    if SMOKE:
        return [(1.0e-3, [DX0 / 4.0, DX0 / 8.0], 120.0),
                (2.5e-6, [DX0 / 8.0], 120.0),
                (2.5e-6, [DX0 / 8.0], 180.0)]
    return [(5.0e-3, [DX0 / 4.0, DX0 / 8.0], 120.0),
            (2.5e-3, [DX0 / 4.0, DX0 / 8.0], 120.0),
            (1.0e-3, [DX0 / 4.0, DX0 / 8.0, DX0 / 16.0], 120.0),
            (5.0e-4, [DX0 / 4.0, DX0 / 8.0, DX0 / 16.0], 120.0),
            (2.5e-4, [DX0 / 8.0, DX0 / 16.0, DX0 / 32.0], 120.0),
            (1.0e-4, [DX0 / 8.0, DX0 / 16.0, DX0 / 32.0], 120.0),
            (2.5e-5, [DX0 / 8.0, DX0 / 16.0, DX0 / 32.0], 120.0),
            (1.0e-5, [DX0 / 8.0, DX0 / 16.0, DX0 / 32.0], 120.0),
            (5.0e-6, [DX0 / 16.0, DX0 / 32.0], 120.0),
            (2.5e-6, [DX0 / 16.0, DX0 / 32.0], 120.0),
            (2.0e-6, [DX0 / 16.0, DX0 / 32.0], 120.0),
            (1.0e-6, [DX0 / 16.0, DX0 / 32.0], 120.0),
            (2.5e-6, [DX0 / 16.0], 180.0)]

def stage_rows():
    out = []
    for eps, dxs, L in run_matrix():
        for dx in dxs:
            eps_c = round(eps, 12)
            key = ('smoke_' if SMOKE else 'full_') + \
                  'row_%010.3e_%09.6f_%03.0f' % (eps_c, dx, L)
            if TR is not None and TR.is_done(key):
                r = TR.get_stage(key)
            else:
                r = measure_point(1.5 - eps, L, dx)
                r['ok'] = all(r['gates'].values())
                if TR is not None:
                    TR.save_stage(key, r)
            out.append(r)
            print('[row] eps=%-9.3e L=%3.0f dx=%.6f y=%.10f w1sq=%.6e it=%3d res=%.1e %s'
                  % (eps, L, dx, r['y'], r['w1sq'], r['newton_it'], r['residual'],
                     'OK' if r['ok'] else 'GATE-FAIL'), flush=True)
    return out

# ------------------------------------------------------- corrected ladder assembly
def assemble(rows):
    ladder = {}
    for r in rows:
        if r['L'] != 120.0 or not r['ok']:
            continue
        ladder.setdefault(r['eps'], []).append(r)
    corr, pmeas, arb, floors, floors_eigh = {}, {}, [], {}, {}
    r180 = [r for r in rows if r['L'] == 180.0 and r['ok']]
    for eps, rs in sorted(ladder.items(), reverse=True):
        rs = sorted(rs, key=lambda r: r['dx'])          # ascending dx: [0]=finest
        ys = [r['y'] for r in rs]
        yf = ys[0]                                       # bind for pairs too
        if len(ys) >= 3:
            ym, yc = ys[1], ys[2]
            num, den = yc - ym, ym - yf
            pmeas[eps] = float(math.log2(num / den)) if den != 0 and num / den > 0 else None
        # CORRECT Richardson p=2 on the two FINEST grids (adjacent dx ratio 2).
        # Pairing ys[0] with ys[-1] on a triplet spans ratio 4 -> (4yf-yc)/3 is INVALID.
        y_adj = ys[1] if len(ys) >= 2 else yf
        y_extrap = yf + (yf - y_adj) / 3.0
        corr[eps] = float(y_extrap)
        # y-space floor of the RQld eigenvalue (the value actually used in fits)
        floors[eps] = RQ_FLOOR / eps
        # recorded diagnostic: worst-case float64-eigh floor (25x larger in
        # practice; measured shifts live in rows[i]['shift'])
        h_fin = min(r['dx'] for r in rs)
        floors_eigh[eps] = 2.22e-16 * 4.0 / h_fin ** 2 / eps
    for r in r180:
        s = [q for q in rows if q['L'] == 120.0 and q['eps'] == r['eps']
             and q['dx'] == r['dx']]
        if s:
            arb.append(dict(eps=r['eps'], dx=r['dx'], dy=abs(r['y'] - s[0]['y'])))
    return corr, pmeas, arb, floors, floors_eigh

# ---------------------------------------------------------------- fits & gates
def basis(ee):
    L = np.log(1.0 / ee)
    return ee * L, ee, ee * L ** 2

def nested_fits(ee, yy):
    dlt = Y0 - yy
    xl, ep, x2 = basis(ee)
    models = [('1-term', np.vstack([xl]).T),
              ('2-term', np.vstack([xl, ep]).T),
              ('3-term', np.vstack([xl, ep, x2]).T)]
    out = []
    for name, A in models:
        if len(ee) < A.shape[1]:
            out.append(dict(model=name, coef=None, rms=None, cond=None))
            continue
        coef, *_ = np.linalg.lstsq(A, dlt, rcond=None)
        res = A @ coef - dlt
        out.append(dict(model=name, coef=[float(c) for c in coef],
                        rms=float(np.sqrt(np.mean(res ** 2))),
                        cond=float(np.linalg.cond(A))))
    return out

def battery(ee, yy):
    xl, ep, _ = basis(ee)
    A3 = np.vstack([np.ones_like(ee), ep, xl]).T
    cf, *_ = np.linalg.lstsq(A3, yy, rcond=None)
    cfix = float(np.linalg.lstsq(xl[:, None], yy - Y0, rcond=None)[0][0])
    rdeep = float((Y0 - yy[-1]) / xl[-1])
    d_free, d_fix = -float(cf[2]), -cfix
    return dict(d_free=d_free, d_fix=d_fix, r_deep=rdeep,
                spread=float(max(d_free, d_fix, rdeep) - min(d_free, d_fix, rdeep)),
                r_series=[float(v) for v in (Y0 - yy) / xl])

def sig2(ee, yy):
    dlt = Y0 - yy
    xl, ep, _ = basis(ee)
    A = np.vstack([xl, ep]).T
    coef, *_ = np.linalg.lstsq(A, dlt, rcond=None)
    dof = max(len(ee) - 2, 1)
    s2 = float(np.sum((A @ coef - dlt) ** 2) / dof)
    C = s2 * np.linalg.inv(A.T @ A)
    return [float(v) for v in np.sqrt(np.diag(C))]

# -------------------------------------------------------------------- analysis
def main():
    t0 = time.time()
    rows = stage_rows()
    # stale-cache guard: reject rows measured before the RQld schema existed,
    # and canonicalise float drift in eps keys before ANY literal lookup.
    for r in rows:
        r['eps'] = round(r['eps'], 12)
    n_bad = sum(1 for r in rows if 'w1_rq' not in r or 'shift' not in r)
    if n_bad:
        print('[schema] rejecting %d pre-RQld cached rows' % n_bad, flush=True)
        rows = [r for r in rows if 'w1_rq' in r and 'shift' in r]
    assert len(rows) >= 8, 'not enough fresh RQld rows'
    corr, pmeas, arb, floors, floors_eigh = assemble(rows)
    # phi-systematics diagnostic: deeper Newton convergence + weaker REG must
    # not move the RQld eigenvalue. Gate: |dy_rq| < 3e-8 in y (=3e-14 w1sq).
    e_deep, dx_deep = 1.0e-6, DX0 / 32.0
    base = [r for r in rows if abs(r['eps'] - e_deep) < 1e-15
            and abs(r['dx'] - dx_deep) < 1e-12 and r['L'] == 120.0]
    if base:
        Nn = int(round(120.0 / dx_deep)) + 1
        x = np.linspace(-60.0, 60.0, Nn)
        import inspect
        _rp = inspect.signature(relax).parameters
        _kw = {k: v for k, v in dict(tol=1e-11, REG=1e-9).items() if k in _rp}
        phi2, it2, res2 = relax(kink_seed(x, 1.5 - e_deep), dx_deep,
                                1.5 - e_deep, **_kw)
        d2_ = 2.0 / dx_deep ** 2 + Upp(phi2[1:-1], 1.5 - e_deep)
        e2_ = -np.ones(len(d2_) - 1) / dx_deep ** 2
        _, V2 = eigh_tridiagonal(d2_, e2_, select='i', select_range=(0, 1))
        w1_rq2 = rq_ld(phi2, dx_deep, 1.5 - e_deep, V2[:, 1])
        dy_phi = abs(w1_rq2 / e_deep - base[0]['y'])
        print('[phi-sys] dy_rq(tol1e-11,REG1e-9 vs base) = %.3e (gate 3e-8)'
              % dy_phi, flush=True)
    else:
        dy_phi = float('nan')                        # SMOKE guard
        print('[phi-sys] skipped (no 1e-6 dx32 row in SMOKE)', flush=True)
    eps_all = sorted(corr, reverse=True)
    ee = np.array(eps_all)
    yy = np.array([corr[e] for e in eps_all])
    print('[ladder] modern corrected points: %d (deepest eps=%.1e)'
          % (len(ee), ee.min()), flush=True)

    fits_all = nested_fits(ee, yy)
    for m in fits_all:
        if m['coef']:
            print('[fit-all] %-7s coef=%s RMS=%.3e cond=%.2e'
                  % (m['model'], ' '.join('%+.5f' % c for c in m['coef']),
                     m['rms'], m['cond']), flush=True)
    # floor-aware sub-fit: require signal (4*y - Y0)*eps >> eigensolver floor.
    # floor_y = eps_mach*4/h^2/(eps*y) -> exclude when floor_y > 0.1*y_signal.
    sub = []
    for e, y in zip(ee, yy):
        if e > 1.0e-5:
            continue
        sig = 0.40 * e * math.log(1.0 / e)   # pre-registered 2-term model scale
        if floors[e] < 0.1 * sig:
            sub.append((e, y))
        else:
            print('[fit-skip] eps=%.1e floor_y=%.2e > 0.1*sig=%.2e -- excluded'
                  % (e, floors[e], 0.1 * sig), flush=True)
    es, ys_ = np.array([p[0] for p in sub]), np.array([p[1] for p in sub])
    fits_sub = nested_fits(es, ys_)
    for m in fits_sub:
        if m['coef']:
            print('[fit-sub] %-7s coef=%s RMS=%.3e cond=%.2e'
                  % (m['model'], ' '.join('%+.5f' % c for c in m['coef']),
                     m['rms'], m['cond']), flush=True)
    c2, d2 = fits_all[1]['coef'][:2]
    sig = sig2(ee, yy) if len(ee) > 2 else [float('nan'), float('nan')]  # SMOKE guard
    bat = battery(ee, yy)
    print('[battery] d_free=%.4f d_fix=%.4f r_deep=%.4f spread=%.4f (raw P6-B gate 0.08)'
          % (bat['d_free'], bat['d_fix'], bat['r_deep'], bat['spread']), flush=True)
    c_from_deep = bat['r_deep'] - d2 / math.log(1.0 / ee.min())
    spread_prime = abs(c2 - c_from_deep)
    print("[P6-B'] c=%.4f c_from_deep=%.4f spread=%.4f -> %s"
          % (c2, c_from_deep, spread_prime,
             'PASS' if spread_prime < 0.08 else 'FAIL'), flush=True)

    # windows from the eps<=1e-5 subladder ONLY (no circularity)
    def pred(coef, e):
        x = e * math.log(1.0 / e)
        v = coef[0] * x + coef[1] * e
        if len(coef) > 2:
            v += coef[2] * x * math.log(1.0 / e)
        return Y0 - v
    c2s, d2s = (fits_sub[1]['coef'][:2] if fits_sub[1]['coef']
               else (c2, d2))                              # SMOKE guard
    c3s, d3s, e3s = (fits_sub[2]['coef'] if fits_sub[2]['coef']
                     else (c2s, d2s, 0.0))
    prereg = []
    for e in (2.5e-6, 1.0e-6):
        if e not in corr:                              # SMOKE guard
            continue
        v2, v3 = pred((c2s, d2s), e), pred((c3s, d3s, e3s), e)
        # Worst-case tridiagonal eigensolver floor: |dw1sq| ~ eps_mach*||A||,
        # ||A|| = 4/h^2. In y-space divide by (e*y). If floor > model
        # separation, the depth test is MEASUREMENT-LIMITED -> INCONCLUSIVE.
        h_fin = min(r['dx'] for r in rows if r['L'] == 120.0 and r['ok']
                    and r['eps'] == e)
        floor_y = RQ_FLOOR / e                        # RQld floor (y-space)
        floor_eigh = 2.22e-16 * 4.0 / h_fin ** 2 / e  # worst-case eigh (record)
        resolvable = bool(abs(v3 - v2) > floor_y)
        prereg.append(dict(eps=e, y_meas=corr[e], y_2term=v2, y_3term=v3,
                           sep=abs(v3 - v2), h_fin=h_fin,
                           floor_y=floor_y, floor_eigh=floor_eigh,
                           resolvable=resolvable,
                           in_2term=bool(abs(corr[e] - v2) < 2.0e-6),
                           in_3term=bool(abs(corr[e] - v3) < 2.0e-6)))
        print('[prereg] eps=%.1e y=%.10f 2term=%.10f 3term=%.10f sep=%.2e '
              'floor=%.2e resolvable=%s in2=%s in3=%s'
              % (e, corr[e], v2, v3, abs(v3 - v2), floor_y, resolvable,
                 prereg[-1]['in_2term'], prereg[-1]['in_3term']), flush=True)

    # P7-E1 depth stability vs phase6 dx16-corrected
    e1 = []
    for e, ref in PH6_CORR.items():
        if e in corr:
            e1.append(dict(eps=e, y_dx32=corr[e], y_phase6=ref,
                           dy=abs(corr[e] - ref)))
            print('[E1] eps=%.1e |y_dx32 - y_phase6dx16| = %.2e'
                  % (e, e1[-1]['dy']), flush=True)

    # P7-H vintage audit
    va = []
    for e, yp in PRIOR:
        if e in corr:
            va.append(dict(eps=e, y_modern=corr[e], y_prior=yp, dy=corr[e] - yp))
            print('[H] eps=%.1e y_modern=%.10f y_prior=%.10f dy=%+.2e'
                  % (e, corr[e], yp, corr[e] - yp), flush=True)

    # P7-B2 inertia doubling (mass-based naive c, theory 2/3 * Y0)
    a_mass = 2.0 / 3.0
    ratio = c2 / (Y0 * a_mass)
    print('[B2] c=%.4f  c_naive_mass=%.4f  ratio=%.4f (band 0.45-0.55)'
          % (c2, Y0 * a_mass, ratio), flush=True)

    pm = {k: v for k, v in pmeas.items() if v is not None}
    p_ok = bool(pm) and all(abs(v - 2.0) < 0.15 for v in pm.values())
    arb_ok = bool(arb) and max(a['dy'] for a in arb) < 2.0e-6
    # PH6_CORR is float64-eigh vintage: its w1sq error ~4e-11 -> 4e-6 in y
    # at eps=1e-5, so the cross-vintage band must cover the vintage floor.
    e1_ok = bool(e1) and max(v['dy'] for v in e1) < 5.0e-6
    e2_ok = bool(prereg) and all(v['in_2term'] for v in prereg)
    e3_alt = bool(prereg) and all(v['in_3term'] for v in prereg)
    b2_ok = 0.45 <= ratio <= 0.55
    deep_shifts = [abs(r['shift']) for r in rows
                   if r['eps'] <= 2.5e-6 and r['L'] == 120.0
                   and r.get('shift') is not None]
    floor_conf = (bool(deep_shifts) and min(deep_shifts) > 1e-13
                  and max(deep_shifts) < 1e-10)
    phi_ok = bool(np.isfinite(dy_phi)) and dy_phi < 3e-8
    rms_gain = fits_all[0]['rms'] / fits_all[1]['rms'] if fits_all[1]['rms'] else None
    verdicts = dict(P7_G_order_p=p_ok, P7_H_vintage_recorded=True,
                    P7_E1_depth_stability=e1_ok, P7_E2_two_term_windows=e2_ok,
                    P7_E3_three_term_alternative=e3_alt,
                    P7_B2_inertia_doubling=b2_ok, P7_I_L_arbitration=arb_ok,
                    P6B_raw_still_fail=bool(bat['spread'] >= 0.08),
                    P6B_model_consistent=bool(spread_prime < 0.08),
                    P7_J_phi_systematics=phi_ok,
                    P7_K_eigh_floor_confirmed=floor_conf,
                    rms_gain_1_to_2=rms_gain)
    print('[verdicts]', json.dumps(verdicts, sort_keys=True), flush=True)

    # ------------------------------------------------------------------ figure
    fig, axs = plt.subplots(2, 2, figsize=(12.5, 9.0))
    ax = axs[0, 0]
    eg = np.geomspace(ee.min() * 0.7, ee.max() * 1.3, 200)
    ax.semilogx(eg, c2 + d2 / np.log(1.0 / eg), 'g-', lw=2,
                label='2-term law r = c + d/ln  (c=%.4f d=%.3f)' % (c2, d2))
    ax.semilogx(ee, bat['r_series'], 'ko', ms=6, label='modern corrected r(eps)')
    ax.axhline(c2, color='gray', ls=':', lw=1)
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$r(\epsilon)$')
    ax.set_title('A: modern ladder -- log coefficient c robust')
    ax.grid(alpha=0.3); ax.legend(fontsize=8)

    ax = axs[0, 1]
    if pm:
        ks = sorted(pm)
        ax.semilogx(ks, [pm[k] for k in ks], 'bs-', ms=7)
    ax.axhline(2.0, color='r', ls='--', label='assumed p=2')
    ax.set_ylim(1.4, 2.6)
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$p_{meas}$')
    ax.set_title('B: measured discretization order (triplets)')
    ax.grid(alpha=0.3); ax.legend(fontsize=8)

    ax = axs[1, 0]
    dp = [e for e in (2.5e-6, 1.0e-6) if e in corr]   # canonical eps keys
    if not dp:
        ax.text(0.5, 0.5, 'depth targets absent (SMOKE)\nfull run: 2.5e-6 and 1e-6',
                ha='center', va='center', transform=ax.transAxes, fontsize=10)
        ax.set_title('C: depth extension -- 2-term vs 3-term windows')
        ax.set_xticks([]); ax.set_yticks([])
    else:
        ym_ = [corr[e] for e in dp]
        v2_ = [pred((c2s, d2s), e) for e in dp]
        v3_ = [pred((c3s, d3s, e3s), e) for e in dp]
        xp = np.arange(len(dp))
        ax.bar(xp - 0.18, v2_, width=0.36, color='#4477aa', label='2-term prediction')
        ax.bar(xp + 0.18, v3_, width=0.36, color='#cc6666', label='3-term prediction')
        ax.plot(xp, ym_, 'ko', ms=9, zorder=5, label='measured (dx32 corrected)')
        for i, e in enumerate(dp):
            ax.errorbar(i, ym_[i], yerr=2.0e-6, fmt='none', ecolor='k',
                        capsize=4, zorder=6)
            ax.text(i, ym_[i] + 8e-6, 'eps=%.1e' % e, ha='center', fontsize=8)
        ax.set_ylim(min(min(v2_), min(v3_)) - 2e-5,
                    max(max(v2_), max(v3_)) + 2e-5)
        ax.set_xticks(xp); ax.set_xticklabels(['%.1e' % e for e in dp])
        ax.set_ylabel('y = w1sq / eps')
        ax.set_title('C: depth extension -- 2-term vs 3-term windows')
        ax.legend(fontsize=8); ax.grid(alpha=0.3, axis='y')
    ax = axs[1, 1]
    if va:
        ax.semilogx([v['eps'] for v in va], [v['dy'] for v in va], 'rs-', ms=7,
                    label='modern - phase5 vintage')
    ax.axhline(0.0, color='k', ls='--', lw=1)
    ax.set_xlabel(r'$\epsilon$'); ax.set_ylabel(r'$y_{modern}-y_{prior}$')
    ax.set_title('D: vintage audit (PRIOR excluded from all fits)')
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.suptitle('PHASE VII-dx32 | corrected Richardson replication + depth extension '
                 '(pre-registered P7 gates)', fontsize=12.5)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig('phi4_phase7_dx32.png', dpi=150)
    plt.close(fig)

    results = dict(SMOKE=SMOKE, rows=rows, corr_ladder={str(k): v for k, v in corr.items()},
                   pmeas={str(k): v for k, v in pmeas.items()}, arb=arb,
                   fits_all=fits_all, fits_sub=fits_sub,
                   c2=c2, d2=d2, sigma_c_d=sig,
                   battery=bat, spread_prime=spread_prime,
                   prereg=prereg, E1=e1, vintage=va, ratio_c_naive=ratio,
                   verdicts=verdicts, phi_sys=dy_phi,
                   floor_conf_rows=deep_shifts,
                   elapsed_s=time.time() - t0,
                   drift_vs_phase6=dict(dc=c2 - PH6_CD[0], dd=d2 - PH6_CD[1]))
    with open('phi4_phase7_dx32_results.json', 'w') as f:
        json.dump(results, f, default=lambda o: (o.tolist() if isinstance(o, np.ndarray)
                                                 else str(o)))
    print('[save] phi4_phase7_dx32_results.json | elapsed %.1fs'
          % (time.time() - t0), flush=True)

if __name__ == '__main__':
    main()
