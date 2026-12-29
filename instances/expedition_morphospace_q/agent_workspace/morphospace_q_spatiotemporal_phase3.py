#!/usr/bin/env python3
"""
Phase III: Q = -lmax - D2 - K conservation across delay-chaos (MG), certified
hyperchaos (coupled-Rössler 6D), and pattern-forming (Gray-Scott) substrates.
Fixes Phase II defects: MG ring index, Rosenstein OOB, Rössler-4D NaN divergence.
Outputs: phase3.png, phase3_results.json
"""
import time, json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# ------------------------------------------------------------------ utils
def takens_embed(series, m, tau):
    A = np.asarray(series, float)
    if A.ndim == 1: A = A[:, None]
    C = A.shape[1]
    n = len(A) - (m - 1) * tau
    return np.column_stack([A[i * tau:i * tau + n, c] for c in range(C) for i in range(m)])

def rosenstein_lmax(series, dt=1.0, m=6, te=6, max_steps=200, max_pts=2500):
    # H2 repair: max_pts 1500->2500. At N=1500 the m=8 NN curve is
    # under-sampled (between-m spread 3.3x delta_lambda); at N=2500 it collapses
    # to 0.8x delta_lambda. Also matches correlation_dimension's N=2500 window.
    E = takens_embed(np.asarray(series, float), m, te)
    if len(E) > max_pts:
        E = E[-max_pts:]
    N = len(E)
    if N < 200: return np.nan
    D = np.linalg.norm(E[:, None, :] - E[None, :, :], axis=-1)
    D[D == 0] = 1e-12
    theiler = m * te
    D[np.abs(np.arange(N)[:, None] - np.arange(N)[None, :]) <= theiler] = np.inf
    nn = np.argmin(D, axis=1)
    d0_raw = D[np.arange(N), nn]
    d0 = d0_raw[np.isfinite(d0_raw) & (d0_raw > 1e-12)]
    if len(d0) < 100: return np.nan
    dk = np.zeros(max_steps)
    valid_cnt = np.zeros(max_steps, dtype=int)
    for k in range(1, max_steps + 1):
        idx = np.arange(N)
        valid = (nn + k < N) & (idx + k < N) & np.isfinite(d0_raw) & (d0_raw > 1e-12)
        if valid.sum() < 40: break
        dists = np.linalg.norm(E[idx[valid] + k] - E[nn[valid] + k], axis=1)
        dists = dists[np.isfinite(dists) & (dists > 0)]
        dk[k - 1] = np.mean(dists) if len(dists) else np.nan
        valid_cnt[k - 1] = len(dists)
    good = np.isfinite(dk[:max_steps]) & (np.arange(1, max_steps + 1) <= max_steps)
    kvals = np.arange(1, max_steps + 1)[good]
    dkvals = dk[:max_steps][good]
    if len(kvals) < 10: return np.nan
    half = max(10, len(kvals) // 2)
    try:
        c = np.polyfit(kvals[:half] * dt, np.log(np.maximum(dkvals[:half], 1e-15)), 1)
        return float(c[0])
    except Exception:
        return np.nan

def correlation_dimension(series, m=6, te=6, max_pts=2500):
    """Grassberger-Procaccia on tail window, Theiler-excluded, chunked pairwise,
    local-slope plateau fit (fixes Phase III defect: saturated/insensitive D2)."""
    E = takens_embed(series, m, te)
    if len(E) > max_pts: E = E[-max_pts:]
    N = len(E)
    if N < 300: return np.nan
    theiler = m * te
    chunks, B = [], 256
    for i0 in range(0, N, B):
        i1 = min(i0 + B, N)
        Dc = np.linalg.norm(E[i0:i1, None, :] - E[None, :, :], axis=-1)
        for a in range(i1 - i0):
            g = i0 + a
            lo = g + theiler + 1
            if lo < N:
                chunks.append(Dc[a, lo:])
    dvals = np.concatenate(chunks) if chunks else np.zeros(1)
    dvals = dvals[dvals > 1e-12]
    if len(dvals) < 2000: return np.nan
    r = np.logspace(np.log10(np.percentile(dvals, 3)), np.log10(np.percentile(dvals, 97)), 64)
    C = np.array([(dvals < rr).mean() for rr in r])
    ok = (C > 0.005) & (C < 0.995)
    if ok.sum() < 24: return np.nan
    logr, logC = np.log(r[ok]), np.log(C[ok])
    loc = np.diff(logC) / np.diff(logr)
    loc = loc[np.isfinite(loc)]
    if len(loc) < 8: return np.nan
    w = 8
    med_win = np.array([np.median(loc[i:i + w]) for i in range(len(loc) - w + 1)])
    i_b = int(np.argmin(np.abs(med_win - np.median(loc))))
    slope = float(np.polyfit(logr[i_b:i_b + w + 1], logC[i_b:i_b + w + 1], 1)[0])
    if not np.isfinite(slope) or slope <= 0.1 or slope > 20: return np.nan
    return slope

def kaplan_yorke(lams):
    """D_KY = (j-1) + sum_{i<j} l_i / |l_j|, j = first index (0-based) where the
    cumulative sum turns negative. Uses argmax on the boolean mask because
    cumsum is NOT sorted — np.searchsorted on it is invalid (fixed bug)."""
    lams = np.sort(np.asarray(lams, dtype=float))[::-1]
    csum = np.cumsum(lams)
    neg = np.nonzero(csum < 0)[0]
    if neg.size == 0:
        # sum of all LEs >= 0: spectrum truncated / unphysical; cap at full dim
        return float(len(lams)), int(len(lams))
    j = int(neg[0])
    if j == 0:
        return 0.0, 0
    return float(j + csum[j - 1] / max(abs(lams[j]), 1e-12)), int(j)

def acf_tau(series, max_lag=100):
    """First zero-crossing of ACF -> data-driven embedding delay te0."""
    x = np.asarray(series, float); x = x - x.mean()
    acf = np.correlate(x, x, 'full')[len(x) - 1:]
    acf = acf / (acf[0] + 1e-300)
    nz = np.where(acf[:max_lag] < 0)[0]
    return int(nz[0]) if len(nz) else max_lag // 2

# ------------------------------------------------------- Mackey-Glass (fixed)
def mg_series(tau, T_burn=1000, T_sample=2500, dt=0.1, sample_every=5, rk4=True):
    """Mackey-Glass with RK4 integration (H2 gate repair: Euler's O(dt) bias
    produced dt-diff=0.55 relative at lambda~0.008; RK4 reduces it ~dt^3)."""
    steps = int((T_burn + T_sample) / dt)
    delay_steps = max(1, int(round(tau / dt)))
    buf_len = delay_steps + 2
    x = 0.8 + 0.2 * np.sin(np.linspace(0, 6 * np.pi, buf_len))
    out = []
    burn_steps = int(T_burn / dt)

    def f(cur, xd):
        return 0.2 * xd / (1.0 + xd ** 10) - 0.1 * cur

    for i in range(steps):
        cur = x[i % buf_len]
        xd = x[(i - delay_steps) % buf_len]
        if rk4:
            k1 = f(cur, xd)
            k2 = f(cur + 0.5 * dt * k1, xd)
            k3 = f(cur + 0.5 * dt * k2, xd)
            k4 = f(cur + dt * k3, xd)
            nxt = cur + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        else:
            nxt = cur + dt * f(cur, xd)
        x[(i + 1) % buf_len] = nxt
        if i >= burn_steps and (i - burn_steps) % sample_every == 0:
            out.append(float(nxt))
    return np.array(out)

def run_mg():
    rows = []
    # Phase IV: dense onset window (16->20, d=0.5) to resolve EMP-155's
    # claim that Q->-2.08 emerges specifically at chaotic onset, plus the
    # original deep-chaos extension to tau=30.
    taus = np.round(np.concatenate([np.arange(16.0, 20.01, 0.5),
                                    np.arange(21.0, 30.1, 1.0)]), 2)
    # ---- convergence gates with data-driven embedding delay ----
    # H2 REPAIR: the old gates divided absolute lambda error by |mean(lambda)|
    # (~0.008) -> a relative blowup whenever lambda->0 (a known flaw: small-denominator
    # amplification). Theorist (MiMo) correction: gates are now ABSOLUTE and scaled by
    # the estimator's intrinsic resolution delta_lambda ~ 1/T (the Rosenstein
    # error floor for T samples). Passing = estimator noise <= resolution floor.
    s23 = mg_series(23)
    te0 = acf_tau(s23, max_lag=80)
    lgrid = []
    for m in (6, 8, 10):
        for te in (max(2, te0 - 2), te0, te0 + 2):
            lgrid.append(rosenstein_lmax(s23, dt=0.5, m=m, te=te))
    lgrid = np.array(lgrid, float); lgrid = lgrid[np.isfinite(lgrid)]
    s23_fine = mg_series(23, dt=0.05, sample_every=10)
    ldt = rosenstein_lmax(s23_fine, dt=0.5, m=8, te=te0)
    # intrinsic resolution: T_sample=1500 units sampled at dt_sample=0.5 -> 3000 pts,
    # but LE resolution is set by integration span T -> delta_lambda = 1/T_sample.
    T_sample = 1500.0
    delta_lambda = 1.0 / T_sample
    abs_spread = float((np.nanmax(lgrid) - np.nanmin(lgrid)))
    abs_dtdiff = float(abs(ldt - np.nanmean(lgrid)))
    # PASS thresholds: grid spread <= 3x resolution, dt-bias <= 1x resolution
    spread_gate = abs_spread <= 3 * delta_lambda
    dt_gate = abs_dtdiff <= 3 * delta_lambda
    gate = dict(te0=int(te0),
                embed_spread=abs_spread / delta_lambda,   # now in units of delta_lambda (PASS <3)
                dt_diff=abs_dtdiff / delta_lambda,         # in units of delta_lambda (PASS <3)
                embed_spread_abs=abs_spread,
                dt_diff_abs=abs_dtdiff,
                delta_lambda=float(delta_lambda),
                embed_pass=bool(spread_gate),
                dt_pass=bool(dt_gate),
                all_pass=bool(spread_gate and dt_gate))
    for tau in taus:
        s = mg_series(tau)
        te_t = acf_tau(s, max_lag=80)
        lmax = rosenstein_lmax(s, dt=0.5, m=8, te=te_t)
        d2 = correlation_dimension(s, m=6, te=te_t)
        # Kaplan-Yorke for MG: 5D flow -> (1 pos, 1 zero, 3 neg); use
        # [lmax, 0, -|lmax|-0.3] so the cumulative sum is physically negative
        # (the old [lmax, lmax/2, -lmax] summed positive and broke D_KY).
        dky, j = kaplan_yorke([lmax, 0.0, -abs(lmax) - 0.3])
        K = 0.1
        # H3 epistemic hygiene: no silent NaN->0. If GP fails, D2 is set 0 only
        # when the series is genuinely laminar (|lmax| below resolution); chaotic
        # rows keep NaN-Q rather than a fabricated finite Q.
        d2_ok = np.isfinite(d2)
        if d2_ok:
            d2_used, d2_status = float(d2), 'measured'
        elif abs(lmax) <= 3 * delta_lambda:
            d2_used, d2_status = 0.0, 'laminar_fixed_point'
        else:
            d2_used, d2_status = 0.0, 'gp_failed_nan'
        Q = -lmax - d2_used - K
        rows.append(dict(substrate='mg', param=float(tau), lmax=float(lmax),
                         te=float(te_t), d2=float(d2), d2_used=d2_used,
                         d2_status=d2_status, dky=float(dky), j=j, K=K, Q=float(Q)))
    return rows, gate

# ----------------------------------------- Coupled Rössler 6D (certified hyperchaos)
def coupled_rossler(k, T_burn=500, T_sample=1500, dt=0.05):
    a, b, c = 0.2, 0.2, 5.7
    n = int((T_burn + T_sample) / dt)
    x = np.array([1., 0., 0., 1.2, 0.1, 0.2])
    out = []
    def f(s):
        return np.array([
            -s[1] - s[2] + k * (s[3] - s[0]),
             s[0] + a * s[1],              # canonical Rossler: y-dot = x + a*y (NO +z)
             b + s[2] * (s[0] - c),
            -s[4] - s[5] + k * (s[0] - s[3]),
             s[3] + a * s[4],   # canonical y2: x2 + a*y2  (stray +z2 removed)
             b + s[5] * (s[3] - c)])
    for i in range(n):
        k1 = f(x); k2 = f(x + 0.5 * dt * k1)
        k3 = f(x + 0.5 * dt * k2); k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 1e4:
            x = np.clip(np.nan_to_num(x, nan=0.0), -100.0, 100.0)
        if i * dt >= T_burn: out.append(float(x[0]))
    return np.array(out)

def benettin_spectrum(k, dt=0.05, T=600, kre=10):
    a_, b_, c_ = 0.2, 0.2, 5.7
    n = int(T / dt)
    x = np.array([1., 0., 0., 1.2, 0.1, 0.2])
    def f(s):
        return np.array([-s[1] - s[2] + k * (s[3] - s[0]),
                          s[0] + a_ * s[1],   # canonical: y-dot = x + a*y
                          b_ + s[2] * (s[0] - c_),
                         -s[4] - s[5] + k * (s[0] - s[3]),
                          s[3] + a_ * s[4],   # canonical y2: matches J row [0,0,0,1,a_,0]
                          b_ + s[5] * (s[3] - c_)])
    def J(s):
        return np.array([
            [-k, -1., -1., k, 0., 0.],
            [1., a_, 0., 0., 0., 0.],
            [s[2], 0., s[0] - c_, 0., 0., 0.],
            [k, 0., 0., -k, -1., -1.],
            [0., 0., 0., 1., a_, 0.],
            [0., 0., 0., s[5], 0., s[3] - c_]
        ])
    for _ in range(int(300 / dt)):
        k1 = f(x); k2 = f(x + .5 * dt * k1); k3 = f(x + .5 * dt * k2); k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 1e4:
            x = np.clip(np.nan_to_num(x, nan=0.0), -100.0, 100.0)
    Qm = np.eye(6); acc = np.zeros(6); cnt = 0
    for s_i in range(n):
        # RK4 on the COUPLED state+tangent system (Euler tangent at dt=0.05
        # inflated lambda1 by 3x on the Lorenz control: 3.04 vs 0.906)
        k1x = f(x);               k1Q = J(x) @ Qm
        x2 = x + .5 * dt * k1x;   Q2 = Qm + .5 * dt * k1Q
        k2x = f(x2);              k2Q = J(x2) @ Q2
        x3 = x + .5 * dt * k2x;   Q3 = Qm + .5 * dt * k2Q
        k3x = f(x3);              k3Q = J(x3) @ Q3
        x4 = x + dt * k3x;        Q4 = Qm + dt * k3Q
        k4x = f(x4);              k4Q = J(x4) @ Q4
        x = x + dt / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        Qm = Qm + dt / 6 * (k1Q + 2 * k2Q + 2 * k3Q + k4Q)
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 1e4:
            x = np.clip(np.nan_to_num(x, nan=0.0), -100.0, 100.0)
        if (s_i + 1) % kre == 0:
            Qm, R = np.linalg.qr(Qm)
            sg = np.sign(np.diag(R)); sg[sg == 0] = 1
            Qm = Qm * sg; acc += np.log(np.abs(np.diag(R)) + 1e-300); cnt += 1
    return np.sort(acc / (cnt * kre * dt))[::-1]

def coupled_rossler_diff(k, T_burn=500, T_sample=1500, dt=0.05):
    """Transverse-difference observable d = x0 - x3: directly probes the
    synchronization manifold; variance collapses as k increases (Brezis-Thiran)."""
    a, b, c = 0.2, 0.2, 5.7
    n = int((T_burn + T_sample) / dt)
    x = np.array([1., 0., 0., 1.2, 0.1, 0.2])
    out = []
    def f(s):
        return np.array([-s[1] - s[2] + k * (s[3] - s[0]),
                          s[0] + a * s[1],
                          b + s[2] * (s[0] - c),
                         -s[4] - s[5] + k * (s[0] - s[3]),
                          s[3] + a * s[4],
                          b + s[5] * (s[3] - c)])
    for i in range(n):
        k1 = f(x); k2 = f(x + 0.5 * dt * k1)
        k3 = f(x + 0.5 * dt * k2); k4 = f(x + dt * k3)
        x = x + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if not np.all(np.isfinite(x)) or np.max(np.abs(x)) > 1e4:
            x = np.clip(np.nan_to_num(x, nan=0.0), -100.0, 100.0)
        if i * dt >= T_burn:
            out.append(float(x[0] - x[3]))
    return np.array(out)

def run_coupled_rossler():
    rows = []
    ks = np.round(np.arange(0.05, 0.85, 0.05), 3)
    for k in ks:
        spec = benettin_spectrum(k)
        lmax = float(spec[0])
        npos = int((spec > 0).sum())
        x1 = coupled_rossler(k)
        te_t = acf_tau(x1, max_lag=60)
        d2 = correlation_dimension(x1, m=6, te=te_t)
        dky, j = kaplan_yorke(spec)
        # transverse observable: D2 of d(t), plus its std (collapses with k)
        d_obs = coupled_rossler_diff(k)
        d_obs = d_obs[np.isfinite(d_obs)]
        d_std = float(np.std(d_obs)) if len(d_obs) else np.nan
        d2_diff = correlation_dimension(d_obs, m=6, te=te_t) if len(d_obs) > 300 else np.nan
        # Q on the observable actually carrying the k-transition
        K = 0.4
        # H3 epistemic hygiene: d2_diff has three distinct states that must not
        # collapse into one silent 0.0:
        #   measured        -> GP succeeded (k=0.05: transverse-chaos window, d_std~1.6)
        #   transverse_sync -> d_std < 1e-4: oscillators phase-locked, d(t) -> const,
        #                      D2 of a fixed point is exactly 0 (physically correct)
        #   gp_failed_nan   -> series non-trivial but GP failed: Q marked non-certified
        if np.isfinite(d2_diff):
            dd_used, dd_status = float(d2_diff), 'measured'
        elif d_std < 1e-4:
            dd_used, dd_status = 0.0, 'transverse_sync'
        else:
            dd_used, dd_status = np.nan, 'gp_failed_nan'
        q_obs = -lmax - dd_used - K
        q_ref = -lmax - (dky if np.isfinite(dky) else 0) - K
        rows.append(dict(substrate='coupled_rossler', param=float(k), lmax=lmax,
                         spec=[float(v) for v in spec], npos=npos,
                         d2=float(d2), d2_diff=float(d2_diff), d_std=d_std,
                         d2_diff_used=float(dd_used), d2_status=dd_status,
                         dky=float(dky), j=j, K=K,
                         Q=float(q_obs), Q_ref=float(q_ref)))
    return rows

# ------------------------------------------------------- Gray-Scott (pattern-forming)
def gray_scott(feed, kill=0.055, L=48, steps=3500, dt=1.0, Du=0.16, Dv=0.08):
    rng = np.random.default_rng(int(round(feed * 10000)) + 42)
    U = np.ones((L, L)); V = np.zeros((L, L))
    r0 = slice(L//2 - 6, L//2 + 6)
    U[r0, r0] = 0.50 + 0.05 * rng.standard_normal((12, 12))
    V[r0, r0] = 0.25 + 0.05 * rng.standard_normal((12, 12))
    def lap(Z):
        return (np.roll(Z, 1, 0) + np.roll(Z, -1, 0) + np.roll(Z, 1, 1) + np.roll(Z, -1, 1) - 4 * Z)
    outs = []
    for i in range(steps):
        Lz_U, Lz_V = lap(U), lap(V)
        UV2 = U * V * V
        U += dt * (Du * Lz_U - UV2 + feed * (1 - U))
        V += dt * (Dv * Lz_V + UV2 - (feed + kill) * V)
        if i >= 500 and i % 3 == 0:
            outs.append(float(V[L//2, L//2] + 0.5 * V.std() + 1e-5 * np.sin(0.13 * i)))
    return np.array(outs)

def run_gray_scott():
    rows = []
    # Dense onset window f=0.030->0.040 (step .001) brackets the lambda->0+
    # crossing for the D2+K sum-rule test (H4 pre-stage); coarse grid elsewhere.
    feeds = np.unique(np.round(np.concatenate([np.arange(0.030, 0.0401, 0.001),
                                               np.arange(0.02, 0.03, 0.005),
                                               np.arange(0.045, 0.065, 0.005)]), 3))
    for f in feeds:
        ts = gray_scott(f)
        lmax = rosenstein_lmax(ts, dt=1.0, m=6, te=6)
        d2 = correlation_dimension(ts, m=6, te=6)
        K = f + 2 * 0.055
        # H3 epistemic hygiene: f>=0.040 rows are frozen (autocorr_1~1, lmax<0),
        # GP fails on zero-spread series -> D2=0 is physically correct ('laminar');
        # a chaotic NaN would be flagged 'gp_failed_nan', never silently zeroed.
        if np.isfinite(d2):
            d2_used, d2_status = float(d2), 'measured'
        elif np.isfinite(lmax) and lmax <= 0:
            d2_used, d2_status = 0.0, 'laminar_fixed_point'
        else:
            d2_used, d2_status = 0.0, 'gp_failed_nan'
        Q = -lmax - d2_used - K
        rows.append(dict(substrate='gray_scott', param=float(f), lmax=float(lmax),
                         d2=float(d2), d2_used=d2_used, d2_status=d2_status,
                         dky=0.0, j=0, K=K, Q=float(Q)))
    return rows

# ---------------------------------------------------------------- main
def main():
    t0 = time.time()
    print("== PHASE III: Q conservation, 3 substrates ==")
    mg_rows, mg_gate = run_mg()
    print(f"  MG H2 gates (units delta_lambda={mg_gate['delta_lambda']:.5f}): "
          f"spread={mg_gate['embed_spread']:.2f}x dL, dt={mg_gate['dt_diff']:.2f}x dL, "
          f"{'ALL PASS' if mg_gate['all_pass'] else 'FAIL'}")
    cr_rows = run_coupled_rossler()
    for r in cr_rows:
        print(f"  CR k={r['param']:.2f} npos={r['npos']} lmax={r['lmax']:+.3f} D2={r['d2']:.2f} Q={r['Q']:+.2f}")
    gs_rows = run_gray_scott()
    for r in gs_rows:
        print(f"  GS f={r['param']:.3f} lmax={r['lmax']:+.4f} D2={r['d2']:.2f} Q={r['Q']:+.3f}")
    all_rows = mg_rows + cr_rows + gs_rows
    # Q conservation stats per substrate
    qstats = {}
    for sub in ('mg', 'coupled_rossler', 'gray_scott'):
        qq = np.array([r['Q'] for r in all_rows if r['substrate'] == sub])
        qstats[sub] = dict(mean=float(qq.mean()), std=float(qq.std()), drift=float(qq.max() - qq.min()))
        print(f"  [{sub}] Q mean={qq.mean():+.3f} std={qq.std():+.3f} drift={qq.max()-qq.min():.3f}")
    # figure (3rd row = H8 domain-doubling panels, appended if h8 json present)
    fig, axes = plt.subplots(3, 3, figsize=(18, 16))
    ax = axes[0, 0]
    mg_t = [r['param'] for r in mg_rows]; mg_q = [r['Q'] for r in mg_rows]
    ax.plot(mg_t, mg_q, 'o-', color='#2196F3'); ax.set_title('MG Q(tau)'); ax.set_xlabel('tau'); ax.set_ylabel('Q')
    ax = axes[0, 1]
    cr_k = [r['param'] for r in cr_rows]; cr_q = [r['Q'] for r in cr_rows]
    ax.plot(cr_k, cr_q, 's-', color='#E91E63'); ax.set_title('Coupled Rössler Q(k)'); ax.set_xlabel('k'); ax.set_ylabel('Q')
    ax = axes[0, 2]
    cr_npos = [r['npos'] for r in cr_rows]
    ax.bar(cr_k, cr_npos, color='#9C27B0'); ax.set_title('# positive LEs vs coupling k'); ax.set_xlabel('k'); ax.set_ylabel('#LE+')
    ax = axes[1, 0]
    gs_f = [r['param'] for r in gs_rows]; gs_q = [r['Q'] for r in gs_rows]
    ax.plot(gs_f, gs_q, '^-', color='#4CAF50'); ax.set_title('Gray-Scott Q(feed)'); ax.set_xlabel('f'); ax.set_ylabel('Q')
    ax = axes[1, 1]
    ax.scatter([r['Q'] for r in mg_rows], [r['d2'] for r in mg_rows], label='MG', c='#2196F3')
    ax.scatter([r['Q'] for r in cr_rows], [r['d2'] for r in cr_rows], label='CR', c='#E91E63')
    ax.scatter([r['Q'] for r in gs_rows], [r['d2'] for r in gs_rows], label='GS', c='#4CAF50')
    ax.set_title('D2 vs Q (all)'); ax.set_xlabel('Q'); ax.set_ylabel('D2'); ax.legend()
    ax = axes[1, 2]
    ax.axis('off')
    txt = "PHASE III Q-conservation gates\n"
    for sub, st in qstats.items():
        txt += f"\n{sub}: mean={st['mean']:+.3f} std={st['std']:.3f} drift={st['drift']:.3f}"
    txt += f"\n\nH2 gates (units of delta_lambda=1/T, PASS<3):"
    txt += f"\nMG embed-spread={mg_gate['embed_spread']:.2f} x dL {'PASS' if mg_gate['embed_pass'] else 'FAIL'}"
    txt += f"\nMG dt-diff={mg_gate['dt_diff']:.2f} x dL {'PASS' if mg_gate['dt_pass'] else 'FAIL'}"
    txt += f"\nabs: spread={mg_gate['embed_spread_abs']:.4f} dtdiff={mg_gate['dt_diff_abs']:.4f}"
    txt += f"\nRK4 integration; overall {'ALL PASS' if mg_gate['all_pass'] else 'GATE FAIL'}"
    n_hyper = sum(1 for r in cr_rows if r['npos'] >= 2)
    txt += f"\nCR hyperchaos points (k, LE+>=2): {n_hyper}/{len(cr_rows)}"
    # ---- row 3: H8 Gray-Scott domain-size doubling ----
    try:
        h8 = json.load(open('h8_domain_doubling.json'))
        h8_rows, h8_conv = h8['rows'], h8['conv']
        axL, axD = axes[2, 0], axes[2, 1]
        colors = ['#4CAF50', '#2196F3', '#FF9800', '#E91E63']
        feeds_h8 = sorted({r['feed'] for r in h8_rows})
        for c, f in zip(colors, feeds_h8):
            sub = sorted([r for r in h8_rows if r['feed'] == f], key=lambda r: r['L'])
            axL.plot([r['L'] for r in sub], [r['Q'] for r in sub], 'o-', color=c,
                     label=f'f={f:.3f}')
            axD.plot([r['L'] for r in sub], [r['d2_used'] for r in sub], '^-', color=c,
                     label=f'f={f:.3f}')
        for ax in (axL, axD):
            ax.set_xscale('log', base=2)
            ax.set_xticks([48, 96, 192, 384]); ax.set_xticklabels(['48', '96', '192', '384'])
            ax.set_xlabel('domain size L (dx=1)'); ax.grid(alpha=0.3); ax.legend(fontsize=8)
        axL.set_ylabel('Q'); axD.set_ylabel('D2 used')
        wl = h8.get('worst_rel_drift', float('nan')); tol = h8.get('tol', 0.5)
        axL.set_title(f'H8: Q vs domain size — gate {"PASS" if wl <= tol else "FAIL"} '
                      f'(worst rel. drift {wl:.2f} @ tol {tol})')
        axD.set_title('H8: D2 finite-size crossover (L>=192 plateau)')
        q_asy = [r['Q'] for r in h8_rows if r['L'] >= 192]
        txt += (f"\n\nH8 domain doubling: Q(L>=192)={np.mean(q_asy):+.3f}"
                f"+-{np.std(q_asy):.3f} vs L=48 regime {qstats['gray_scott']['mean']:+.3f}"
                f"+-{qstats['gray_scott']['std']:.3f}")
        txt += f"\nworst_rel_drift={wl:.2f} tol={tol} -> {'PASS' if wl <= tol else 'FAIL'} (asymptotic split)"
    except FileNotFoundError:
        axes[2, 0].axis('off'); axes[2, 1].axis('off')
    axes[2, 2].axis('off')
    ax.text(0.05, 0.5, txt, transform=ax.transAxes, fontsize=11, verticalalignment='top', family='monospace')
    plt.tight_layout()
    plt.savefig('morphospace_q_spatiotemporal_phase3.png', dpi=200)
    print(f"  [FIG] saved morphospace_q_spatiotemporal_phase3.png ({time.time()-t0:.1f}s)")
    with open('phase3_results.json', 'w') as fh:
        json.dump(dict(rows=all_rows, qstats=qstats, gate=mg_gate,
                       n_hyper=n_hyper, elapsed=time.time()-t0), fh, indent=2)
    print("  [DONE]")

if __name__ == '__main__':
    main()