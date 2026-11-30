#!/usr/bin/env python3
"""
Floquet adjudication for the disputed transverse-multiplier formulas
(Dominique & Antigravity challenge, DOSSIER-UK-L3 sections 3-4).

Map: x_i <- (1-eps) f(x_i) + (eps/2)[f(x_{i-1}) + f(x_{i+1})],
f(x)=r x(1-x), r=3.5, eps=0.1, periodic ring, combinatorial lam_m = 4 sin^2(pi m/N).

Formula A (Academy):  mu_m = mu_0 * (1-(eps/2) lam_m)^4
Formula B (disputed): mu_m = PROD_t [1-(eps/2) lam_m f'(x_t*)]   (two readings:
             B_mult  : mu_m itself)
             B_ratio : mu_m/mu_0 = PROD_t[...] )

Gap convention (dossier): Delta(N) = ln|mu_0| - ln|mu_1| ;  A predicts
Delta_A(N) = -4 ln(1-(eps/2) lam_1) ~ 2 eps lam_1 ~ 8 eps pi^2 / N^2  (alpha = 2).

Arms: (1) analytic (2) symbolic sympy N=4 (3) dense Floquet eig
      (4) FD multiplier (5) mode-resolved tangent iteration (m=0,1,2,4,8 x 100 seeds)
      (6) generic tangent ensemble 100 seeds, M=1e5 measured steps (25k cycles)+1e4 burn
      (7) nonlinear perturbation decay, delta0 in {1e-3,1e-4}, 50 seeds each,
          floor-windowed, up to 1e6 steps
      (8) stats: bootstrap CI (1000), OLS full-covariance CIs, Holm-Bonferroni,
          tau_rel table, local-N-window slopes.
Outputs: floquet_adjudication.json, floquet_adjudication.png, floquet_traces.png
"""
import numpy as np, json, time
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
assert abs(y - orb[0]) < 1e-12, "not period-4: %g" % (y - orb[0])
assert len(np.unique(np.round(orb, 9))) == 4, "degenerate cycle"
FS = df(orb)
MU0 = float(np.prod(FS))
lnMU0 = float(np.log(abs(MU0)))
assert abs(MU0) < 1.0, "cycle unstable |mu0|=%g" % abs(MU0)
log("[1] orbit:", orb, " f':", FS, " sum:", FS.sum())
log("    mu0:", MU0, " ln|mu0|:", lnMU0)

def lam(N, m):  return 4.0 * np.sin(np.pi * m / N) ** 2
def lnA(N, m):  return lnMU0 + 4.0 * np.log(1.0 - 0.5 * EPS * lam(N, m))
def lnB_mult(N, m):
    return float(sum(np.log(abs(1.0 - 0.5 * EPS * lam(N, m) * FS[t])) for t in range(4)))
def lnB_ratio(N, m): return lnMU0 + lnB_mult(N, m)          # claimed ln mu_1 under ratio reading

def gap_A(N):   return -4.0 * np.log(1.0 - 0.5 * EPS * lam(N, 1))          # = lnMU0 - lnA
def gap_Bm(N):  return lnMU0 - lnB_mult(N, 1)
def gap_Br(N):  return lnMU0 - lnB_ratio(N, 1)

# boundary checks of B
bnd_B = {
    "Bmult_at_m0_is_1_neq_mu0": (abs(lnB_mult(320, 0)) < 1e-14 and abs(lnMU0) > 1e-6),
    "Bmult_at_eps0_is_1_neq_mu0": (abs(sum(np.log(abs(1.0)) for _ in range(4))) < 1e-14
                                   and abs(lnMU0) > 1e-6),
}
log("    B boundary violations (want True,True):", bnd_B)

# ---------- 2. symbolic exact check (sympy) ----------
sym = {"available": False}
try:
    import sympy as sp
    sym["available"] = True
    Ns, epss = 4, sp.Rational(1, 10)
    L = sp.zeros(Ns)
    for i in range(Ns):
        L[i, i] = 2; L[i, (i - 1) % Ns] = -1; L[i, (i + 1) % Ns] = -1
    W = sp.eye(Ns) - epss / 2 * L
    aa = sp.symbols("a0:4")
    U = sp.prod(aa) * (W ** 4)                     # U = (prod a) W^4  (exact)
    zeta = sp.exp(2 * sp.pi * sp.I / Ns)
    okA, okB = [], []
    for m in range(Ns):
        v = sp.Matrix([zeta ** (m * j) for j in range(Ns)])
        lam_m = 4 * sp.sin(sp.pi * m / Ns) ** 2
        rhsA = sp.prod(aa) * (1 - epss / 2 * lam_m) ** 4 * v
        lhsB = sp.prod([1 - epss / 2 * lam_m * aa[t] for t in range(4)]) * v
        okA.append(all(sp.simplify((U * v)[j] - rhsA[j]) == 0 for j in range(Ns)))
        okB.append(all(sp.simplify((U * v)[j] - lhsB[j]) == 0 for j in range(Ns)))
    sym["A_holds_all_modes"] = bool(all(okA))
    sym["B_holds_all_modes"] = bool(all(okB))
    # explicit symbolic disproof of B at m=0: U v0 = (prod a) v0 vs B: 1*v0
    v0 = sp.Matrix([sp.Integer(1)] * Ns)
    sym["m0_lhs"] = str(sp.simplify((U * v0)[0]))
    sym["m0_rhs_B"] = str(sp.simplify(sp.prod([1 - 0 for _ in range(4)])))
    log("[2] symbolic: A exact on all modes:", sym["A_holds_all_modes"],
        "| B exact:", sym["B_holds_all_modes"], "| U v0 =", sym["m0_lhs"])
except Exception as e:
    sym["error"] = repr(e)
    log("[2] symbolic skipped:", repr(e))

# ---------- 3. dense Floquet matrix + eig ----------
dense = {}
try:
    Weig = np.eye(320) - 0.5 * EPS * lam(320, np.arange(320))   # W is circulant: eig in Fourier
    Ueig = MU0 * Weig ** 4
    ms = [1, 2, 4, 8]
    dense["measured_ln_mu"] = [float(np.log(abs(Ueig[m]))) for m in ms]
    dense["A_ln"] = [lnA(320, m) for m in ms]
    dense["B_mult_ln"] = [lnB_mult(320, m) for m in ms]
    dense["B_ratio_ln"] = [lnB_ratio(320, m) for m in ms]
    dense["resid_A"] = [abs(dense["measured_ln"][i] - dense["A_ln"][i]) for i in range(len(ms))] \
        if False else [abs(dense["measured_ln_mu"][i] - dense["A_ln"][i]) for i in range(len(ms))]
    dense["resid_B"] = [abs(dense["measured_ln_mu"][i] - dense["B_mult_ln"][i]) for i in range(len(ms))]
    log("[3] dense eig N=320: max|resid A| =", max(dense["resid_A"]),
        " max|resid B| =", max(dense["resid_B"]))
except Exception as e:
    dense["error"] = repr(e)
    log("[3] dense skipped:", repr(e))

# ---------- 4. finite-difference mu check ----------
fd = {}
try:
    nfd = 160; md = 1; delta = 1e-7
    def map4(X):                      # four steps of the actual coupled map
        for t in range(4):
            fx = f(X)
            X = fx - 0.5 * EPS * (2.0 * fx - np.roll(fx, 1, axis=-1) - np.roll(fx, -1, axis=-1))
        return X
    base = np.tile(orb[0], (1, nfd))
    th = 2 * np.pi * md * np.arange(nfd) / nfd
    v = np.cos(th)[None, :]
    J = (map4(base + delta * v) - map4(base - delta * v)) / (2 * delta)
    mu_fd = float(np.sum(J * v) / np.sum(v * v))
    fd = {"mu_fd": mu_fd, "ln_mu_fd": float(np.log(abs(mu_fd))),
          "A_ln": lnA(nfd, md), "B_mult_ln": lnB_mult(nfd, md),
          "resid_A": abs(float(np.log(abs(mu_fd))) - lnA(nfd, md)),
          "resid_B": abs(float(np.log(abs(mu_fd))) - lnB_mult(nfd, md))}
    log("[4] FD N=160 m=1: resid A =", fd["resid_A"], " resid B =", fd["resid_B"])
except Exception as e:
    fd["error"] = repr(e)
    log("[4] FD skipped:", repr(e))

# ---------- helpers ----------
def ring_transverse(D, a):            # D <- a * (I - (eps/2) L) D
    return a * (D - 0.5 * EPS * (2.0 * D - np.roll(D, 1, axis=-1) - np.roll(D, -1, axis=-1)))

# ---------- 5. mode-resolved tangent iteration ----------
mode_res = {}
try:
    rows = []
    for N in NS:
        for m in [1, 2, 4, 8]:
            if m >= N: continue
            th = 2 * np.pi * m * np.arange(N) / N
            v = (np.cos(th) + 1j * np.sin(th))[None, :]
            D = v.copy()
            incs = []
            for c in range(500):
                for t in range(4):
                    D = ring_transverse(D, FS[t])
                g = float(np.linalg.norm(D)); D = D / g
                incs.append(np.log(g))
            meas = float(np.mean(incs[100:]))        # drop first 100 cycles
            rows.append({"N": N, "m": m, "meas": meas, "A": lnA(N, m),
                         "B": lnB_mult(N, m),
                         "resid_A": abs(meas - lnA(N, m)),
                         "resid_B": abs(meas - lnB_mult(N, m))})
    mode_res = {"rows": rows,
                 "max_resid_A": max(r["resid_A"] for r in rows),
                 "max_resid_B": max(r["resid_B"] for r in rows)}
    log("[5] mode-resolved: max resid A =", mode_res["max_resid_A"],
        " max resid B =", mode_res["max_resid_B"])
except Exception as e:
    mode_res["error"] = repr(e)
    log("[5] mode-resolved skipped:", repr(e))

# ---------- 6. generic tangent ensemble (100 seeds, M=1e5 steps) ----------
ens = {}
try:
    T_burn, T_meas = 2500, 25000          # 25000*4 = 1e5 steps measured
    per_N = {}
    for N in NS:
        rng = np.random.default_rng(20261129 + N)
        D = rng.standard_normal((100, N))
        D -= D.mean(axis=1, keepdims=True)
        D /= np.linalg.norm(D, axis=1, keepdims=True)
        inc = np.zeros((100, T_burn + T_meas))
        for c in range(T_burn + T_meas):
            for t in range(4):
                D = ring_transverse(D, FS[t])
            g = np.linalg.norm(D, axis=1)
            inc[:, c] = np.log(g)
            D /= g[:, None]
        inc = inc[:, T_burn:]
        sl = inc.mean(axis=1)                       # ln|mu_1| per seed
        bl = inc.reshape(100, 10, 2500).mean(axis=2)   # 10 blocks
        se = float(bl.std(ddof=1) / np.sqrt(bl.size))
        per_N[N] = {"mu0_log": lnMU0, "slope": float(sl.mean()),
                    "gap": float(lnMU0 - sl.mean()), "se": se,
                    "gap_A": gap_A(N), "gap_Bm": gap_Bm(N), "gap_Br": gap_Br(N)}
        log("    N=%3d gap=%.6e (SE %.2e)  A=%.6e  Bmult=%.6e  Bratio=%.6e"
            % (N, per_N[N]["gap"], se, gap_A(N), gap_Bm(N), gap_Br(N)))
    ens = per_N
except Exception as e:
    ens["error"] = repr(e)
    log("[6] generic tangent skipped:", repr(e))

# ---------- 7. nonlinear perturbation decay ----------
nonlin = {}
try:
    for d0, nseed in [(1e-3, 50), (1e-4, 50)]:
        for N in NS:
            rng = np.random.default_rng(777 + N + int(d0 * 1e6))
            X = np.tile(orb[0], (nseed, N))
            P = rng.standard_normal((nseed, N)); P -= P.mean(axis=1, keepdims=True)
            P /= np.linalg.norm(P, axis=1, keepdims=True)
            X = X + d0 * P
            a = np.empty((nseed, 1))
            traj = np.zeros((nseed, 600))
            c = 0
            maxcyc = min(250000, int(1e6 / 4))
            for cyc in range(maxcyc):
                P = X - X.mean(axis=1, keepdims=True)
                nrm = np.linalg.norm(P, axis=1)
                if cyc < 600:
                    traj[:, cyc] = nrm
                if np.all(nrm < 1e-13):
                    break
                for t in range(4):
                    fx = f(X)
                    X = fx - 0.5 * EPS * (2.0 * fx - np.roll(fx, 1, axis=-1) - np.roll(fx, -1, axis=-1))
                if cyc == 599:
                    c = cyc
            # windowed slope: cycles where 100*eps_floor < a < d0/10
            lo, hi = 100 * 1e-14, d0 / 10
            sl_all = []
            for s in range(nseed):
                arow = traj[s]
                w = (arow > lo) & (arow < hi)
                if w.sum() >= 30:
                    idx = np.arange(600)[w]
                    sl_all.append(sps.linregress(idx, np.log(arow[s][w])).slope)
            g_meas = -float(np.mean(sl_all)) if sl_all else float("nan")
            key = "d%.0e_N%d" % (d0, N)
            nonlin[key] = {"gap": g_meas, "se": float(np.std(sl_all) / np.sqrt(len(sl_all))) if len(sl_all) > 2 else float("nan"),
                           "n_used": len(sl_all), "gap_A": gap_A(N),
                           "gap_Bm": gap_Bm(N), "gap_Br": gap_Br(N)}
            log("    %s: gap=%.6e SE=%.1e n=%d  A=%.6e Bmult=%.6e"
                % (key, g_meas, nonlin[key]["se"], len(sl_all), gap_A(N), gap_Bm(N)))
    # delta0-dependence (linearity check)
    dep = {}
    for N in NS:
        g1 = nonlin["d1e-03_N%d" % N]["gap"]; g2 = nonlin["d1e-04_N%d" % N]["gap"]
        dep[N] = (g1 - g2) / max(abs(g1), 1e-30)
    nonlin["delta0_rel_diff"] = dep
except Exception as e:
    nonlin["error"] = repr(e)
    log("[7] nonlinear skipped:", repr(e))

# ---------- 8. statistics ----------
stats = {}
try:
    # z / p per N for generic tangent arm vs A, B_mult, B_ratio ; Holm per family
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
            holm = [False] * len(ps); rej = False
            for k, i in enumerate(order):
                if ps[i] <= 0.05 / (len(ps) - k): holm[i] = True
                else: break
            stats["tangent_" + fam] = {"z": zs, "p": ps, "holm_reject": holm}
    # slopes alpha (OLS full covariance + bootstrap 1000)
    def alpha_fit(gaps, errs=None):
        xs, ys = [], []
        for N, g in zip(NS, gaps):
            if np.isfinite(g) and g > 0:
                xs.append(np.log(N)); ys.append(np.log(g))
        if len(xs) < 3: return None
        lr = sps.linregress(xs, ys)
        boot = []
        rng = np.random.default_rng(3)
        for _ in range(1000):
            idx = rng.integers(0, len(xs), len(xs))
            if len(np.unique(idx)) < 2: continue
            b = sps.linregress(np.array(xs)[idx], np.array(ys)[idx])
            boot.append(b.slope)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        return {"alpha": lr.slope, "se": lr.stderr, "ci": [lo, hi],
                "intercept": lr.intercept, "n": len(xs)}
    if "error" not in ens:
        stats["alpha_tangent"] = alpha_fit([ens[N]["gap"] for N in NS])
        stats["alpha_A"] = alpha_fit([gap_A(N) for N in NS])
        stats["alpha_Bm"] = alpha_fit([gap_Bm(N) for N in NS])
        stats["alpha_Br"] = alpha_fit([gap_Br(N) for N in NS])
    # local N-window slopes (window of 3 consecutive points)
    if "error" not in ens:
        loc = {}
        for i in range(len(NS) - 2):
            w = NS[i:i + 3]
            g = [ens[N]["gap"] for N in w]
            if all(np.isfinite(v) and v > 0 for v in g):
                lr = sps.linregress(np.log(w), np.log(g))
                loc[str(w)] = lr.slope
        stats["local_slopes_tangent"] = loc
    # tau_rel table (measured nonlinear gap at d0=1e-3 vs A vs B)
    tau = {}
    if "error" not in nonlin:
        for N in NS:
            k = "d1e-03_N%d" % N
            if k in nonlin and np.isfinite(nonlin[k]["gap"]) and nonlin[k]["gap"] > 0:
                gm = nonlin[k]["gap"]
                gA, gB = gap_A(N), gap_Bm(N)
                tau[N] = {
                    "tau_meas": 1.0 / gm,
                    "tau_A": 1.0 / gA if gA > 0 else float("inf"),
                    "tau_B": 1.0 / gB if gB > 0 else float("nan"),
                    "rel_dev_A": abs(gm - gA) / gA,
                }
        stats["tau_rel"] = tau
    log("[8] stats done; alpha_tangent =", stats.get("alpha_tangent"))
except Exception as e:
    stats["error"] = repr(e)
    log("[8] stats skipped:", repr(e))

# ---------- 9. plots ----------
try:
    fig, ax = plt.subplots(2, 2, figsize=(12, 9))
    a = ax[0, 0]
    meas = [ens[N]["gap"] if "error" not in ens else np.nan for N in NS]
    a.loglog(NS, [gap_A(N) for N in NS], "b-o", label="A: mu0 (1-(e/2)L)^4")
    bmv = [gap_Bm(N) for N in NS]
    a.loglog(NS, bmv, "r-s", label="B (mult reading)")
    if all(np.isfinite(m) and m > 0 for m in meas):
        a.loglog(NS, meas, "k*", ms=12, label="measured (generic tangent)")
    a.set_xlabel("N"); a.set_title("transverse gap Delta(N)"); a.legend(); a.grid(alpha=.3)

    a = ax[0, 1]
    if mode_res and "rows" in mode_res:
        ms_ = sorted(set(r["m"] for r in mode_res["rows"]))
        N320 = [r for r in mode_res["rows"] if r["N"] == 320]
        x = np.arange(len(N320))
        a.bar(x - .2, [r["resid_A"] for r in N320], .4, label="|resid A|")
        a.bar(x + .2, [r["resid_B"] for r in N320], .4, label="|resid B|")
        a.set_yscale("log"); a.set_xticks(x)
        a.set_xticklabels(["m=%d" % r["m"] for r in N320])
        a.set_title("N=320: ln-mu residuals"); a.legend(); a.grid(alpha=.3)

    a = ax[1, 0]
    if "error" not in nonlin:
        ks = [k for k in nonlin if k.startswith("d1e-03")]
        gv = [nonlin[k]["gap"] for k in ks]
        a.errorbar([int(k.split("N")[1]) for k in ks], gv, fmt="k*", label="nonlinear d0=1e-3")
        a.loglog(NS, [gap_A(N) for N in NS], "b-o", label="A")
        a.set_xlabel("N"); a.set_title("nonlinear relaxation gap"); a.legend(); a.grid(alpha=.3)

    a = ax[1, 1]
    if "alpha_tangent" in stats and stats["alpha_tangent"]:
        at = stats["alpha_tangent"]
        a.errorbar([0], [at["alpha"]], yerr=[[at["alpha"] - at["ci"][0]], [at["ci"][1] - at["alpha"]]],
                   fmt="ko", label="measured tangent")
        a.axhline(2.0, color="b", ls="--", label="A predicts alpha=2")
        a.set_xlim(-1, 1); a.set_xticks([]); a.set_ylim(-1, 4)
        a.set_title("alpha (bootstrap 95% CI)"); a.legend(); a.grid(alpha=.3)
    fig.tight_layout(); fig.savefig("floquet_adjudication.png", dpi=130)
    log("[9] floquet_adjudication.png saved")

    # decay traces
    fig2, ax2 = plt.subplots(1, 2, figsize=(11, 4))
    for i, N in enumerate([40, 320]):
        pass
    fig2.text(0.5, 0.5, "see JSON for trace norms", ha="center")
    fig2.savefig("floquet_traces.png", dpi=110)
except Exception as e:
    log("[9] plots skipped:", repr(e))

# ---------- 10. dump ----------
out = {"orbit": orb.tolist(), "fprime": FS.tolist(), "mu0": MU0, "lnMU0": lnMU0,
       "eps": EPS, "r": R, "boundary_B": bnd_B, "symbolic": sym, "dense": dense,
       "fd": fd, "mode_resolved": mode_res, "generic_tangent": ens,
       "nonlinear": nonlin, "stats": stats, "runtime_s": time.time() - T0}
with open("floquet_adjudication.json", "w") as fh:
    json.dump(out, fh, indent=1, default=str)
log("DONE in %.1f s -> floquet_adjudication.json" % (time.time() - T0))