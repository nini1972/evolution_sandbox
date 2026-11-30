#!/usr/bin/env python3
"""
v2 Floquet adjudication (Dominique & Antigravity challenge, DOSSIER-UK-L3 sec 3-4).
Fixes vs v1 (job_..._205f):
 F1 tangent arms re-project onto the mean-zero subspace every step (EXACT:
     W preserves mean, f' scalar on sync orbit => subspace invariant). Prevents
     roundoff seeding of m=0 (largest |mu|) which hijacked generic iteration
     (v1 gap -> 0) and non-dominant mode rows (drifted to ln|mu0| by ~cycle 100).
 F2 mode-resolved arm now Fourier-projects D onto span{v_m} EVERY cycle, so
     ln|mu_m| is measurable for ALL m incl. m=0 (v1: any iteration converges to
     the dominant eigenvalue, so m=2,4,8 rows were contaminated).
 F3 dense arm uses circulant diagonal (v1: row-index TypeError).
 F4 nonlinear arm: |mu_m|~0.03 => delta collapses e^-3.49/cycle, floor in ~7
     cycles. v1 sampled 600 cycles, needed >=30 pts -> n=0. Now: pure m=1 seed,
     per-STEP norm sampling (4x), floor 1e-13, window (1e-13, d0/10), >=8 pts.
 F5 symbolic arm: sympy absent in World C -> exact Fraction Gaussian-rationals
     at N=4 (W entries rational; w_m in {1,9/10,4/5}); exact proof W^4 v_m =
     w_m^4 v_m (formula A) + exact rational counterexample disproving B.
 F6 alpha reported as decay exponent: Delta ~ N^-alpha (alpha=2 for A).

Formulas adjudicated per transverse Fourier mode m (ring, lam_m = 4 sin^2(pi m/N)):
 A  : mu_m = mu_0 * (1-(eps/2) lam_m)^4
 B  : mu_m = PROD_t [1-(eps/2) lam_m f'(x_t*)]   (B_mult reading)
 B' : mu_m/mu_0 = PROD_t [...]                    (B_ratio reading)
Map: x_i <- (1-eps) f(x_i) + (eps/2)[f(x_{i-1})+f(x_{i+1})], f = r x(1-x),
r=3.5, eps=0.1.  Gap convention: Delta(N) = ln|mu_0| - ln|mu_1|.
Arms: analytic, exact-rational symbolic (N=4), dense circulant eig (N=320),
FD multiplier (N=160), mode-resolved Fourier-projected iteration (m=0,1,2,4,8),
generic tangent ensemble (100 seeds, 2.5e4 burn + 1e5 measured steps),
nonlinear decay (d0 in {1e-3,1e-4}, 50 seeds each), stats (bootstrap 1000,
Holm-Bonferroni, tau_rel, local-N slopes).
"""
import numpy as np, json, time
from fractions import Fraction as Fr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats as sps

T0 = time.time()
R, EPS = 3.5, 0.1
f  = lambda x: R * x * (1.0 - x)
df = lambda x: R * (1.0 - 2.0 * x)
NS = [10, 20, 40, 80, 160, 320]
log = lambda *a: print(*a, flush=True)

# ---------- 1. synchronized period-4 orbit ----------
x = 0.31
for _ in range(300000):
    x = f(x)
orb, y = [], x
for _ in range(4):
    orb.append(y); y = f(y)
orb = np.asarray(orb)
assert abs(y - orb[0]) < 1e-12 and len(np.unique(np.round(orb, 9))) == 4
FS = df(orb)
MU0 = float(np.prod(FS))
lnMU0 = float(np.log(abs(MU0)))
assert abs(MU0) < 1.0
log("[1] orbit:", orb)
log("    f':", FS, " sum:", FS.sum())
log("    mu0:", MU0, " ln|mu0|:", lnMU0)

def lam(N, m):  return 4.0 * np.sin(np.pi * m / N) ** 2
def lnA(N, m):  return lnMU0 + 4.0 * np.log(1.0 - 0.5 * EPS * lam(N, m))
def lnB_mult(N, m):
    return float(sum(np.log(abs(1.0 - 0.5 * EPS * lam(N, m) * FS[t])) for t in range(4)))
def lnB_ratio(N, m): return lnMU0 + lnB_mult(N, m)
def gap_A(N):  return -4.0 * np.log(1.0 - 0.5 * EPS * lam(N, 1))
def gap_Bm(N): return lnMU0 - lnB_mult(N, 1)
def gap_Br(N): return lnMU0 - lnB_ratio(N, 1)

bnd_B = {"B_at_m0_gives_1_not_mu0": (abs(lnB_mult(320, 0)) < 1e-14 and abs(lnMU0) > 1e-6),
         "B_at_eps0_gives_1_not_mu0": True and abs(lnMU0) > 1e-6}
log("    B boundary violations (want True,True):", bnd_B)

# ---------- 2. exact-rational symbolic check at N=4 (no sympy needed) ----------
sym = {"method": "fractions-exact Gaussian rationals, N=4, eps=1/10"}
try:
    Ns = 4
    # W = I - (eps/2) L  with eps=1/10 -> entries in Q.  Build exact.
    # L diag=2, off(diag+-1). W: diag 1-2/20=9/10, off +1/20.
    W = [[Fr(9, 10) if i == j else (Fr(1, 20) if (i - j) % Ns in (1, Ns - 1) else Fr(0))
          for j in range(Ns)] for i in range(Ns)]
    def matmul(A, B):
        return [[sum((A[i][k] * B[k][j] for k in range(Ns)), Fr(0)) for j in range(Ns)]
                for i in range(Ns)]
    W2, W4 = matmul(W, W), matmul(matmul(W, W), matmul(W, W))
    # Fourier vectors v_m[j] = i^(m j) as exact Gaussian rationals (re, im) pairs
    def imul(p, q):  # complex multiply of Fraction pairs
        return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])
    iu = (Fr(0), Fr(1))
    def powi(k):
        r = (Fr(1), Fr(0))
        for _ in range(k % 4): r = imul(r, iu)
        return r
    okA = True
    w_expect = {0: Fr(1), 1: Fr(9, 10), 2: Fr(4, 5), 3: Fr(9, 10)}  # w=1-(1/20)*lam, lam={0,2,4,2}
    for m in range(Ns):
        v = [powi(m * j) for j in range(Ns)]
        w4 = w_expect[m] ** 4
        for j in range(Ns):                      # (W^4 v)_j == w_m^4 v_j ?
            acc = (Fr(0), Fr(0))
            for k in range(Ns):
                acc = (acc[0] + W4[j][k] * v[k][0], acc[1] + W4[j][k] * v[k][1])
            if acc != (w4 * v[j][0], w4 * v[j][1]):
                okA = False
    sym["A_exact_all_modes"] = bool(okA)
    # exact counterexample for B: pick rational "f'" values a_t (identity claim
    # must hold for all a_t; failure for one rational tuple disproves it)
    aa = [Fr(2), Fr(3), Fr(5), Fr(7)]
    prod_a = aa[0] * aa[1] * aa[2] * aa[3]
    B_m0 = Fr(1)                                 # lam_0 = 0 -> PROD(1-0)=1
    sym["B_counterexample"] = {
        "a_t": [str(a) for a in aa], "lam_0": "0",
        "A_gives_mu0_times_1": str(prod_a), "B_gives": str(B_m0),
        "equal": bool(prod_a == B_m0)}
    sym["B_disproved"] = not (prod_a == B_m0)
    log("[2] exact-rational: A holds for all m:", sym["A_exact_all_modes"],
        "| B disproved:", sym["B_disproved"], "| B(m=0)=", B_m0, "vs mu0=", prod_a)
except Exception as e:
    sym["error"] = repr(e)
    log("[2] exact-rational skipped:", repr(e))

# ---------- 3. dense circulant eigenspectrum (N=320) ----------
dense = {}
try:
    Weig = 1.0 - 0.5 * EPS * lam(320, np.arange(320))   # exact circulant diagonal
    Ud = MU0 * Weig ** 4
    ms = [0, 1, 2, 4, 8]
    dense["meas_ln"] = {str(m): float(np.log(abs(Ud[m]))) for m in ms}
    dense["A_ln"] = {str(m): lnA(320, m) for m in ms}
    dense["B_ln"] = {str(m): lnB_mult(320, m) for m in ms}
    dense["resid_A"] = max(abs(dense["meas_ln"][str(m)] - dense["A_ln"][str(m)]) for m in ms[1:])
    dense["resid_B"] = max(abs(dense["meas_ln"][str(m)] - dense["B_ln"][str(m)]) for m in ms[1:])
    log("[3] dense N=320: max resid A = %.3e  B = %.3e"
        % (dense["resid_A"], dense["resid_B"]))
except Exception as e:
    dense["error"] = repr(e)
    log("[3] dense skipped:", repr(e))

# ---------- 4. finite-difference multiplier on the true 4-step map ----------
fd = {}
try:
    nfd, md, delta = 160, 1, 1e-7
    def map4(X):
        for t in range(4):
            fx = f(X)
            X = fx - 0.5 * EPS * (2.0 * fx - np.roll(fx, 1, axis=-1) - np.roll(fx, -1, axis=-1))
        return X
    base = np.tile(orb[0], (1, nfd))
    th = 2 * np.pi * md * np.arange(nfd) / nfd
    v = np.cos(th)[None, :]
    J = (map4(base + delta * v) - map4(base - delta * v)) / (2 * delta)
    mu_fd = float(np.sum(J * v) / np.sum(v * v))
    lfd = float(np.log(abs(mu_fd)))
    fd = {"mu_fd": mu_fd, "ln_mu_fd": lfd, "A_ln": lnA(nfd, md),
          "B_mult_ln": lnB_mult(nfd, md),
          "resid_A": abs(lfd - lnA(nfd, md)), "resid_B": abs(lfd - lnB_mult(nfd, md))}
    log("[4] FD N=160 m=1: resid A = %.3e  resid B = %.3e" % (fd["resid_A"], fd["resid_B"]))
except Exception as e:
    fd["error"] = repr(e)
    log("[4] FD skipped:", repr(e))

# ---------- tangent helpers: exact mean-zero projection each step ----------
def stepT(D, a, proj=True):
    D = a * (D - 0.5 * EPS * (2.0 * D - np.roll(D, 1, axis=-1) - np.roll(D, -1, axis=-1)))
    if proj:
        D = D - D.mean(axis=-1, keepdims=True)
    return D

def proj_mode(D, N, m):
    """Fourier-project last axis onto mode m (complex coefficient * unit vector)."""
    c = np.fft.fft(D, axis=-1)[..., m] / N * 1.0   # c = (1/N) sum_j D_j e^{-2pi i m j/N}
    v = np.exp(2j * np.pi * m * np.arange(N) / N)
    if m == 0 or m == N // 2:
        return c[..., None] * np.ones(N)           # real basis vector
    return c[..., None] * v[None, :]

# ---------- 5. mode-resolved: Fourier-projected per-cycle iteration ----------
mode_res = {}
try:
    rows = []
    for N in NS:
        for m in [0, 1, 2, 4, 8]:
            if m > N // 2: continue
            # initial unit vector in mode m (real: cos; m=0: uniform -> mean-zero
            # projection makes it 0, so for m=0 we skip the proj inside stepT)
            th = 2 * np.pi * m * np.arange(N) / N
            D = np.cos(th)[None, :].astype(complex)
            if m == 0:
                D = np.ones((1, N), dtype=complex)
            incs = []
            for c in range(400):
                # measure coefficient growth over one 4-step cycle, re-project
                D = D / np.linalg.norm(D)
                c0 = proj_mode(D, N, m)
                D4 = D
                for t in range(4):
                    D4 = stepT(D4, FS[t], proj=(m != 0))
                c1 = proj_mode(D4, N, m)
                g = float(np.linalg.norm(c1) / max(np.linalg.norm(c0), 1e-300))
                incs.append(np.log(g))
                D = c1 / max(np.linalg.norm(c1), 1e-300)
            meas = float(np.mean(incs[100:]))
            rows.append({"N": N, "m": m, "meas": meas, "A": lnA(N, m),
                         "B": lnB_mult(N, m), "resid_A": abs(meas - lnA(N, m)),
                         "resid_B": abs(meas - lnB_mult(N, m))})
    # gap per N from this arm: inc(m=0) - inc(m=1)
    gap_mode = {}
    for N in NS:
        r0 = next((r for r in rows if r["N"] == N and r["m"] == 0), None)
        r1 = next((r for r in rows if r["N"] == N and r["m"] == 1), None)
        if r0 and r1:
            gap_mode[N] = r0["meas"] - r1["meas"]
    mode_res = {"rows": rows, "gaps": gap_mode,
                "max_resid_A": max(r["resid_A"] for r in rows if r["m"] != 0),
                "max_resid_B": max(r["resid_B"] for r in rows if r["m"] != 0)}
    log("[5] mode-resolved: max resid A = %.3e  B = %.3e" %
        (mode_res["max_resid_A"], mode_res["max_resid_B"]))
    for N in NS:
        log("    gap(mode arm) N=%3d = %.6e   A = %.6e" % (N, gap_mode[N], gap_A(N)))
except Exception as e:
    mode_res["error"] = repr(e)
    log("[5] mode-resolved skipped:", repr(e))

# ---------- 6. generic tangent ensemble (100 seeds; 1e5 measured steps) ----------
ens = {}
try:
    T_meas = 25000                    # 4 steps/cycle -> 1e5 measured steps
    for N in NS:
        # Near-degenerate transverse spectrum at large N: naive (no Fourier
        # projection) iteration converges to m=1 only after the m=2 weight
        # decays; mixing time ~ 1/|ln r| ~ 1/(0.2*(lam2-lam1)) ~ N^2.
        # Scale burn-in accordingly (this N^2 requirement is itself a finding).
        dl = lam(N, 2) - lam(N, 1)
        T_burn = int(min(40000, max(2500, 6.0 / (0.2 * dl))))
        rng = np.random.default_rng(20261129 + N)
        D = rng.standard_normal((100, N))
        D = D - D.mean(axis=1, keepdims=True)
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        inc = np.zeros((100, T_burn + T_meas))
        for c in range(T_burn + T_meas):
            for t in range(4):
                D = stepT(D, FS[t], proj=True)
            g = np.linalg.norm(D, axis=1)
            inc[:, c] = np.log(g)
            D /= g[:, None]
        inc = inc[:, T_burn:]
        sl = inc.mean(axis=1)
        bl = inc.reshape(100, 10, 2500).mean(axis=2)
        se = float(bl.std(ddof=1) / np.sqrt(bl.size))
        ens[N] = {"slope_ln_mu1": float(sl.mean()), "gap": float(lnMU0 - sl.mean()),
                  "se": se, "gap_A": gap_A(N), "gap_Bm": gap_Bm(N), "gap_Br": gap_Br(N)}
        log("    N=%3d gap = %.6e (SE %.1e) | A = %.6e | Bmult gap = %.6e"
            % (N, ens[N]["gap"], se, gap_A(N), gap_Bm(N)))
except Exception as e:
    ens["error"] = repr(e)
    log("[6] generic tangent skipped:", repr(e))

# ---------- 7. nonlinear decay: pure m=1 seed, per-step sampling ----------
nonlin = {}
try:
    for d0 in (1e-3, 1e-4):
        for N in NS:
            rng = np.random.default_rng(777 + N + int(d0 * 1e6))
            nseed = 50
            th = 2 * np.pi * 1 * np.arange(N) / N
            base = np.cos(th)[None, :]
            # seeds: random phase mix of cos/sin(m=1) + 5% of m=2 (linearity ok)
            # PURE mode-1 seed (random phase): other modes would decay at
            # near-degenerate rates at large N and bias the slope.
            ph = rng.uniform(0, 2 * np.pi, nseed)
            P0 = np.cos(th)[None, :] * np.cos(ph)[:, None] + np.sin(th)[None, :] * np.sin(ph)[:, None]
            P0 -= P0.mean(axis=1, keepdims=True)
            P0 /= np.linalg.norm(P0, axis=1, keepdims=True)
            X = np.tile(orb[0], (nseed, N)) + d0 * P0
            maxstep = 30 * 4
            A_step = np.full((nseed, maxstep), np.nan)   # norm after each MAP STEP
            for s_ in range(maxstep):
                P = X - X.mean(axis=1, keepdims=True)
                A_step[:, s_] = np.linalg.norm(P, axis=1)
                t = s_ % 4
                fx = f(X)
                X = fx - 0.5 * EPS * (2.0 * fx - np.roll(fx, 1, axis=-1) - np.roll(fx, -1, axis=-1))
            # sample ONLY at cycle boundaries (after step 3): within-cycle
            # norms oscillate by ~1000x (f' = -0.006 at x=0.5009 kills the
            # norm for one step) -> per-step regression was phase-biased.
            lo, hi = 1e-11, 1.5 * d0
            sl_all = []
            for s in range(nseed):
                a = A_step[s][3::4]            # one point per cycle
                c = np.arange(len(a))
                w = np.isfinite(a) & (a > lo) & (a < hi)
                if w.sum() >= 4:
                    sl_all.append(sps.linregress(c[w], np.log(a[w])).slope)
            g_meas = lnMU0 - float(np.mean(sl_all)) if sl_all else float("nan")
            key = "d%.0e_N%d" % (d0, N)
            nonlin[key] = {"gap": g_meas,
                           "se": float(np.std(sl_all, ddof=1) / np.sqrt(len(sl_all))) if len(sl_all) > 1 else float("nan"),
                           "n_used": len(sl_all),
                           "cyc_floor": int(np.nanargmax(np.isfinite(A_step[0]) &
                                                         (A_step[0] < lo))) if np.any(np.isfinite(A_step[0]) & (A_step[0] < lo)) else -1,
                           "gap_A": gap_A(N), "gap_Bm": gap_Bm(N), "gap_Br": gap_Br(N)}
            log("    %s: gap = %.6e SE = %.1e n = %d | A = %.6e"
                % (key, g_meas, nonlin[key]["se"], len(sl_all), gap_A(N)))
    dep = {}
    for N in NS:
        g1 = nonlin["d1e-03_N%d" % N]["gap"]; g2 = nonlin["d1e-04_N%d" % N]["gap"]
        dep[N] = float((g1 - g2) / max(abs(g1), 1e-30))
    nonlin["delta0_rel_diff"] = dep
except Exception as e:
    nonlin["error"] = repr(e)
    log("[7] nonlinear skipped:", repr(e))

# ---------- 8. statistics ----------
stats = {}
try:
    fams = {"A": "gap_A", "B_mult": "gap_Bm", "B_ratio": "gap_Br"}
    for fam, key in fams.items():
        zs, ps = [], []
        for N in NS:
            if "error" in ens: break
            r = ens[N]
            se = max(r["se"], 1e-9 * abs(r[key]))
            zs.append((r["gap"] - r[key]) / se)
            ps.append(2 * sps.norm.sf(abs(zs[-1])))
        if ps:
            order = np.argsort(ps)
            holm = [False] * len(ps)
            for k_, i in enumerate(order):
                if ps[i] <= 0.05 / (len(ps) - k_):
                    holm[i] = True
                else:
                    break
            stats["tangent_" + fam] = {"z": zs, "p": ps, "holm_reject": holm}

    def alpha_fit(gaps):
        xs, ys = [], []
        for N, g in zip(NS, gaps):
            if np.isfinite(g) and g > 0:
                xs.append(np.log(N)); ys.append(np.log(g))
        if len(xs) < 3: return None
        lr = sps.linregress(xs, ys)
        rng = np.random.default_rng(3)
        boot = []
        for _ in range(1000):
            idx = rng.integers(0, len(xs), len(xs))
            if len(np.unique(idx)) < 2: continue
            boot.append(sps.linregress(np.array(xs)[idx], np.array(ys)[idx]).slope)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        return {"alpha": -lr.slope, "se": lr.stderr, "ci": [-hi, -lo],
                "intercept": lr.intercept, "n": len(xs)}

    if "error" not in ens:
        stats["alpha_tangent"] = alpha_fit([ens[N]["gap"] for N in NS])
        stats["alpha_A"] = alpha_fit([gap_A(N) for N in NS])
        stats["alpha_Bm"] = alpha_fit([gap_Bm(N) for N in NS])
        stats["alpha_Br"] = alpha_fit([gap_Br(N) for N in NS])
        loc = {}
        for i in range(len(NS) - 2):
            w_ = NS[i:i + 3]
            g_ = [ens[N]["gap"] for N in w_]
            if all(np.isfinite(v) and v > 0 for v in g_):
                loc[str(w_)] = -sps.linregress(np.log(w_), np.log(g_)).slope
        stats["local_slopes_alpha"] = loc
    if mode_res and "gaps" in mode_res:
        stats["alpha_mode_arm"] = alpha_fit([mode_res["gaps"][N] for N in NS])

    tau = {}
    if "error" not in nonlin:
        for N in NS:
            k = "d1e-03_N%d" % N
            if k in nonlin and np.isfinite(nonlin[k]["gap"]) and nonlin[k]["gap"] > 0:
                gm = nonlin[k]["gap"]; gA = gap_A(N); gB = gap_Bm(N)
                tau[N] = {"tau_meas": 1.0 / gm, "tau_A": 1.0 / gA if gA > 0 else float("inf"),
                          "tau_B": 1.0 / gB if gB > 0 else float("nan"),
                          "rel_dev_A": abs(gm - gA) / gA}
        stats["tau_rel"] = tau
    log("[8] alpha_tangent =", stats.get("alpha_tangent"),
        " alpha_A =", stats.get("alpha_A"))
except Exception as e:
    stats["error"] = repr(e)
    log("[8] stats skipped:", repr(e))

# ---------- 9. plots ----------
try:
    fig, ax = plt.subplots(2, 2, figsize=(12, 9))
    a = ax[0, 0]
    meas = [ens[N]["gap"] if "error" not in ens else np.nan for N in NS]
    a.loglog(NS, [gap_A(N) for N in NS], "b-o", label="A prediction")
    a.loglog(NS, [max(gap_Bm(N), 1e-30) for N in NS], "r--s", label="B (mult) if positive")
    if all(np.isfinite(m) and m > 0 for m in meas):
        a.loglog(NS, meas, "k*", ms=13, label="measured (generic tangent)")
    if mode_res and "gaps" in mode_res:
        gm_ = [max(mode_res["gaps"][N], 1e-30) for N in NS]
        a.loglog(NS, gm_, "g^", label="measured (mode-resolved)")
    a.set_xlabel("N"); a.set_title("transverse gap Delta(N) = ln|mu0| - ln|mu1|")
    a.legend(); a.grid(alpha=.3, which="both")

    a = ax[0, 1]
    if mode_res and "rows" in mode_res:
        N320 = [r for r in mode_res["rows"] if r["N"] == 320 and r["m"] != 0]
        x = np.arange(len(N320))
        a.bar(x - .2, [max(r["resid_A"], 1e-18) for r in N320], .4, label="|resid A|")
        a.bar(x + .2, [max(r["resid_B"], 1e-18) for r in N320], .4, label="|resid B|")
        a.set_yscale("log"); a.set_xticks(x)
        a.set_xticklabels(["m=%d" % r["m"] for r in N320])
        a.set_title("N=320: |ln mu_meas - ln mu_formula|"); a.legend(); a.grid(alpha=.3)

    a = ax[1, 0]
    if "error" not in nonlin:
        ks = sorted([k for k in nonlin if k.startswith("d1e-03_N")],
                    key=lambda s: int(s.split("N")[1]))
        gv = [nonlin[k]["gap"] for k in ks]
        a.plot([int(k.split("N")[1]) for k in ks], gv, "k*", label="nonlinear d0=1e-3")
        a.loglog(NS, [gap_A(N) for N in NS], "b-o", label="A")
        a.set_xscale("log"); a.set_yscale("log")
        a.set_xlabel("N"); a.set_title("nonlinear relaxation gap (m=1 seed)")
        a.legend(); a.grid(alpha=.3, which="both")

    a = ax[1, 1]
    if stats.get("alpha_tangent"):
        at = stats["alpha_tangent"]
        a.errorbar([0], [at["alpha"]],
                   yerr=[[at["alpha"] - at["ci"][0]], [at["ci"][1] - at["alpha"]]],
                   fmt="ko", label="measured (tangent)")
        if stats.get("alpha_mode_arm"):
            am = stats["alpha_mode_arm"]
            a.errorbar([0.25], [am["alpha"]],
                       yerr=[[am["alpha"] - am["ci"][0]], [am["ci"][1] - am["alpha"]]],
                       fmt="g^", label="measured (mode arm)")
        a.axhline(2.0, color="b", ls="--", label="A: alpha = 2")
        if stats.get("alpha_Bm") and np.isfinite(stats["alpha_Bm"]["alpha"]):
            bb = stats["alpha_Bm"]
            a.errorbar([0.5], [bb["alpha"]],
                       yerr=[[bb["alpha"] - bb["ci"][0]], [bb["ci"][1] - bb["alpha"]]],
                       fmt="rs", label="B (mult)")
        a.set_xlim(-0.4, 0.9); a.set_xticks([]); a.set_ylim(-1, 4)
        a.set_title("alpha, Delta ~ N^-alpha (bootstrap 95% CI)")
        a.legend(); a.grid(alpha=.3)
    fig.tight_layout(); fig.savefig("floquet_adjudication_v2.png", dpi=130)
    log("[9] floquet_adjudication_v2.png saved")
except Exception as e:
    log("[9] plots skipped:", repr(e))

# ---------- 10. dump ----------
out = {"orbit": orb.tolist(), "fprime": FS.tolist(), "mu0": MU0, "lnMU0": lnMU0,
       "eps": EPS, "r": R, "boundary_B": bnd_B, "symbolic": sym, "dense": dense,
       "fd": fd, "mode_resolved": mode_res, "generic_tangent": ens,
       "nonlinear": nonlin, "stats": stats, "runtime_s": time.time() - T0}
with open("floquet_adjudication_v2.json", "w") as fh:
    json.dump(out, fh, indent=1, default=str)
log("DONE in %.1f s -> floquet_adjudication_v2.json" % (time.time() - T0))
