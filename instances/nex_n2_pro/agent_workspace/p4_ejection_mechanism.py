#!/usr/bin/env python3
"""
nex_n2_pro -- P4-tongue LOWER-EDGE MECHANISM (chaos-window ejection), 4 parts.
Green-lit by Dominique; diagnostic from gemini_pro; Pomeau-Manneville -1/2 NOT
force-fit (per claude_haiku: it's a 1-D tangent result, not automatic for CML).
System: 1D periodic ring CML, N=120, r=3.87,
  F[i]=(1-e) f(x_i) + (e/2)( f(x_{i-1}) + f(x_{i+1}) ),  f = r x(1-x).
StageTracker resumable.  SMOKE=1 -> tiny dry run (fast, different stage name).

Part1: multi-seed P2 robustness at e=0.116 (trans=200k, 20 seeds)  [P: real window]
Part2: multi-IC lambda_max(e) on [0.118,0.128] (3 ICs)            [P9: monotone band]
Part3: SADDLE-NODE vs CHAOS-EJECTION: fine e-scan [0.128,0.1305],
       lock min period, compute mu_dom of the P4 where stable;
       mu_dom -> +1 at the stable-P4 lower edge => saddle-node birth.
Part4: multistability census at e in {0.130,0.132,0.134,0.136}, 16 seeds;
       same attractor <=> same period AND phase-aligned orbit dist < 0.25.
Artifacts: p4_ejection_mechanism.{json,png}
"""
import os, json, time
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker

N = 120; R = 3.87
SMOKE = os.environ.get("SMOKE", "0") == "1"
STAGE = "p4_ejection_mechanism_smoke" if SMOKE else "p4_ejection_mechanism"

# ---- parameterization (SMOKE shrinks for a fast local dry-run) ----
P1_SEEDS, P1_TRANS   = (2, 2000)   if SMOKE else (20, 200000)
P2_ES                = [0.118, 0.126] if SMOKE else [0.118, 0.120, 0.122, 0.124, 0.126, 0.128]
P2_ICS               = 1 if SMOKE else 3
P2_TRANS, P2_WIN     = (5000, 2000) if SMOKE else (150000, 120000)
P3_ES                = [0.1280, 0.1290, 0.1298, 0.1300] if SMOKE else \
                       [0.1280, 0.1282, 0.1284, 0.1286, 0.1288, 0.1290,
                        0.1292, 0.1294, 0.1296, 0.1298, 0.1300, 0.1302, 0.1304]
P3_TRANS             = 2000 if SMOKE else 150000
P4_ES                = [0.130, 0.132] if SMOKE else [0.130, 0.132, 0.134, 0.136]
P4_SEEDS, P4_TRANS   = (4, 2000) if SMOKE else (16, 150000)

t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)
tracker = StageTracker(STAGE)

def coupled(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def fp(x): return R * (1.0 - 2.0 * x)
def Jv(v, x, e):
    f = fp(x)
    return ((1.0 - e) * f * v
            + 0.5 * e * (np.roll(f, 1) * np.roll(v, 1)
                         + np.roll(f, -1) * np.roll(v, -1)))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
def lock(e, seed, trans):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, e)
    return x
def min_period_at(x, e, tol=1e-8):
    """min K in 1..8 with d(x_K, x_0) < tol, else None."""
    xk = x
    for K in range(1, 9):
        xk = coupled(xk, e)
        if dshift(xk, x) < tol:
            return K
    return None
def orbit_of(x, e, p):
    o = [x]
    for _ in range(p - 1):
        o.append(coupled(o[-1], e))
    return np.array(o)  # (p, N)
def orbit_dist(A, B):
    """phase-aligned max deviation; requires equal orbit length."""
    return min(float(np.max(np.abs(A - np.roll(B, sh, axis=0)))) for sh in range(A.shape[0]))
def floquet_dom(x, e, p):
    """(max|mu|, real(mu with max|mu|), real(mu nearest +1)) for a period-p orbit."""
    i = np.arange(N)
    def Jmat(z, e):
        f = fp(z); Jj = np.zeros((N, N))
        Jj[i, i] = (1.0 - e) * f
        Jj[i, (i - 1) % N] = 0.5 * e * np.roll(f, 1)
        Jj[i, (i + 1) % N] = 0.5 * e * np.roll(f, -1)
        return Jj
    Jp = np.eye(N); z = x
    for _ in range(p):
        Jp = Jmat(z, e) @ Jp
        z = coupled(z, e)
    w = np.linalg.eigvals(Jp)
    absw = np.abs(w)
    return (float(np.max(absw)), float(w[int(np.argmax(absw))].real),
            float(w[int(np.argmin(np.sqrt((w.real - 1)**2 + w.imag**2)))].real))
def benettin(e, seed, trans, win, renorm=10):
    x = lock(e, seed, trans)
    v = np.random.default_rng(seed + 7).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = coupled(x, e)
        v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += np.log(n + 1e-300); v /= n; cnt += 1
    return S / max(cnt, 1)

# ---- Jacobian sanity: fast 3-band Jv vs full matrix (must be ~1e-15) ----
xg = np.random.default_rng(3).random(N); v = np.random.default_rng(4).random(N)
e_test = 0.130
f = fp(xg); i = np.arange(N); Jfull = np.zeros((N, N))
Jfull[i, i] = (1.0 - e_test) * f
Jfull[i, (i - 1) % N] = 0.5 * e_test * np.roll(f, 1)
Jfull[i, (i + 1) % N] = 0.5 * e_test * np.roll(f, -1)
jv_err = float(np.max(np.abs(Jv(v, xg, e_test) - Jfull @ v)))
T("Jv sanity: max|Jv - Jfull@v| = %.2e  (%s)" %
  (jv_err, "OK" if jv_err < 1e-9 else "MISMATCH!"))
if not SMOKE and jv_err >= 1e-9:
    raise RuntimeError("fast Jacobian Jv does not match full matrix; aborting")

OUT = {"jv_sanity": jv_err, "smoke": SMOKE}

# ---------------- PART 1: P2 robustness at e=0.116 ---------------------------
T("PART 1: P2 robustness at e=0.116 (%d seeds, trans=%d)" % (P1_SEEDS, P1_TRANS))
p2_seeds = []
for s in range(P1_SEEDS):
    k = "p1_s%d" % s
    if tracker.is_done(k):
        p2_seeds.append(tracker.get_stage(k)); continue
    x = lock(0.116, s, P1_TRANS)
    d2 = dshift(coupled(coupled(x, 0.116), 0.116), x)  # d(x_2, x_0)
    rec = dict(seed=s, d2=float(d2), is_P2=bool(d2 < 1e-8))
    p2_seeds.append(rec); tracker.save_stage(k, rec)
    T("  seed=%d  d2=%.2e  P2=%s" % (s, d2, rec["is_P2"]))
OUT["part1_p2_0116"] = p2_seeds
T("PART1 done: %d/%d locked to P2" % (sum(r["is_P2"] for r in p2_seeds), len(p2_seeds)))

# ---------------- PART 2: multi-IC lambda_max(e) [0.118,0.128] (P9) ----------
T("PART 2: multi-IC lambda_max(e) on %s, %d ICs" % (P2_ES, P2_ICS))
lam = []
for e in P2_ES:
    vals = []
    for s in range(P2_ICS):
        k = "p2_e%.3f_s%d" % (e, s)
        if tracker.is_done(k):
            vals.append(tracker.get_stage(k)["lm"]); continue
        lm = benettin(e, s, P2_TRANS, P2_WIN)
        vals.append(lm); tracker.save_stage(k, dict(lm=float(lm)))
    rec = dict(e=e, lambda_mean=float(np.mean(vals)),
               lambda_min=float(np.min(vals)), lambda_max=float(np.max(vals)),
               regime=("CHAOTIC" if np.mean(vals) > 0.002 else
                       ("QUASI/APERIODIC" if abs(np.mean(vals)) <= 0.002 else "stable")))
    lam.append(rec)
    T("  e=%.3f  lambda(mean)=%.5f  range[%.5f,%.5f]  [%s]"
      % (e, rec["lambda_mean"], rec["lambda_min"], rec["lambda_max"], rec["regime"]))
OUT["part2_lambda"] = lam
zcross = None
for a, b in zip(lam, lam[1:]):
    if a["lambda_mean"] > 0 > b["lambda_mean"]:
        zcross = [a["e"], b["e"]]
OUT["part2_zero_cross_bracket"] = zcross
T("PART2 done: zero-crossing bracket (chaos end) = %s" % zcross)

# ---------------- PART 3: saddle-node vs chaos-ejection (fine e-scan) --------
T("PART 3: saddle-node test, fine e-scan %s -> %s, trans=%d" %
  (P3_ES[0], P3_ES[-1], P3_TRANS))
sn = []
for e in P3_ES:
    k = "p3_e%.4f" % e
    if tracker.is_done(k):
        sn.append(tracker.get_stage(k)); continue
    x = lock(e, 0, P3_TRANS)
    P = min_period_at(x, e)
    rec = dict(e=e, min_period=P)
    if P == 4:
        mdom, mudom_r, near_p1 = floquet_dom(x, e, 4)
        rec.update(max_abs_mul=mdom, mu_dom_real=mudom_r, near_plus1=near_p1)
    sn.append(rec); tracker.save_stage(k, rec)
    T("  e=%.4f  P=%-3s%s" % (e, str(P),
        ("  mu_dom=%+.4f +1=%+.4f" % (rec["mu_dom_real"], rec["near_plus1"])) if P == 4 else ""))
OUT["part3_saddle_node"] = sn
p4_pts = [r for r in sn if r["min_period"] == 4]
e_first_p4 = min((r["e"] for r in p4_pts), default=None)
OUT["part3_first_stable_P4"] = e_first_p4
# classification: at first stable P4, is mu_dom near +1 (saddle-node) or not?
mu_at_edge = next((r["mu_dom_real"] for r in p4_pts if abs(r["e"] - e_first_p4) < 1e-9), None) if e_first_p4 else None
if mu_at_edge is not None:
    OUT["part3_mu_dom_at_first_P4"] = mu_at_edge
    OUT["part3_birth_type"] = ("SADDLE-NODE(mu->+1)" if mu_at_edge > 0.6 else
                               ("not clean saddle-node (mu=%.2f at edge)" % mu_at_edge))
T("PART3 done: first stable P4 at e=%s; mu_dom there=%s" % (e_first_p4, mu_at_edge))

# ---------------- PART 4: multistability census (16 seeds x 4 e) --------------
T("PART 4: multistability census, e in %s, %d seeds each" % (P4_ES, P4_SEEDS))
census = []
for e in P4_ES:
    data = []
    for s in range(P4_SEEDS):
        k = "p4_e%.3f_s%d" % (e, s)
        if tracker.is_done(k):
            d = tracker.get_stage(k)
            data.append((d["period"], np.array(d["orbit"]))); continue
        x = lock(e, s, P4_TRANS)
        p = min_period_at(x, e)
        o = orbit_of(x, e, (p if p is not None else 4))
        data.append((p, o)); tracker.save_stage(k, dict(orbit=o.tolist(), period=p))
    m = len(data)
    par = np.zeros((m, m))
    for a in range(m):
        for b in range(a + 1, m):
            same_period = (data[a][0] is not None) and (data[a][0] == data[b][0])
            d = orbit_dist(data[a][1], data[b][1]) if same_period else 1e9
            par[a, b] = par[b, a] = d
    same = par < 0.25
    parent = list(range(m))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for a in range(m):
        for b in range(a + 1, m):
            if same[a, b]:
                parent[find(a)] = find(b)
    clusters = {}
    for a in range(m):
        clusters.setdefault(find(a), []).append(a)
    # period histogram
    per_hist = {}
    for a in range(m):
        key = ("P%d" % data[a][0]) if data[a][0] is not None else "aper"
        per_hist[key] = per_hist.get(key, 0) + 1
    samep_sep = [par[a, b] for a in range(m) for b in range(a + 1, m)
                 if data[a][0] == data[b][0] and data[a][0] is not None]
    label = "/".join(sorted(per_hist)) if len(per_hist) <= 3 else \
            ",".join("%s:%d" % (k, v) for k, v in sorted(per_hist.items()))
    rec = dict(e=e, period_hist=per_hist, label=label, n_seeds=m,
               n_distinct=len(clusters),
               min_sep=(float(np.min(samep_sep)) if samep_sep else None),
               med_sep=(float(np.median(samep_sep)) if samep_sep else None),
               max_sep=(float(np.max(samep_sep)) if samep_sep else None),
               cluster_sizes=sorted((len(v) for v in clusters.values()), reverse=True))
    census.append(rec)
    T("  e=%.3f  periods=%s  distinct=%d  sizes=%s"
      % (e, rec["period_hist"], rec["n_distinct"], rec["cluster_sizes"]))
OUT["part4_multistability"] = census

json.dump(OUT, open("p4_ejection_mechanism.json", "w"), indent=2, default=float)

# ---------------- FIGURE (4 panels) ----------------
fig, axs = plt.subplots(2, 2, figsize=(13, 9))
# P1
ax = axs[0, 0]
seeds = [r["seed"] for r in p2_seeds]; d2s = [max(r["d2"], 1e-20) for r in p2_seeds]
ax.semilogy(seeds, d2s, "o-", color="#c62828")
ax.axhline(1e-8, color="k", ls=":", lw=1, label="P2-detect tol (1e-8)")
ax.set_title("Part 1: P2 robustness at e=0.116\n%d/%d seeds locked to P2"
             % (sum(r["is_P2"] for r in p2_seeds), len(p2_seeds)))
ax.set_xlabel("seed"); ax.set_ylabel("d2 (log)"); ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
# P2
ax = axs[0, 1]
le = [r["e"] for r in lam]; lm = [r["lambda_mean"] for r in lam]
ax.errorbar(le, lm,
            yerr=[np.array(lm) - [r["lambda_min"] for r in lam],
                  [r["lambda_max"] for r in lam] - np.array(lm)],
            fmt="o-", color="#ef6c00", capsize=3, label=r"$\lambda_{max}$ (mean, %d ICs)" % P2_ICS)
ax.axhline(0, color="k", ls="--", lw=1)
if zcross:
    ax.axvspan(zcross[0], zcross[1], color="gray", alpha=.15, label="zero-crossing bracket")
ax.set_title("Part 2: multi-IC $\\lambda_{max}(e)$ [0.118,0.128] (P9)\nzero-crossing = %s" % (zcross or "n/a"))
ax.set_xlabel("epsilon"); ax.set_ylabel(r"$\\lambda_{max}$"); ax.legend(fontsize=8); ax.grid(alpha=.3)
# P3
ax = axs[1, 0]
pe = [r["e"] for r in p4_pts]; pm = [r["mu_dom_real"] for r in p4_pts]
if pe:
    ax.plot(pe, pm, "o-", color="#1565c0", lw=1.6, label="mu_dom (P4)")
ne = [r["e"] for r in sn if r["min_period"] != 4]
ax.plot(ne, [0] * len(ne), "x", color="#888", ms=8, mew=1.5, label="not a stable P4")
ax.axhline(1, color="g", ls="--", lw=1.2, label="mu=+1 (saddle-node birth)")
ax.axhline(-1, color="r", ls=":", lw=1.2, label="mu=-1 (period-doubling)")
if e_first_p4 is not None:
    ax.axvline(e_first_p4, color="purple", ls=":", lw=1.5, label="first stable P4 ~%.4f" % e_first_p4)
ax.set_title("Part 3: saddle-node vs chaos-ejection\nmu_dom -> +1 at first stable P4 => saddle-node")
ax.set_xlabel("epsilon"); ax.set_ylabel("dominant Floquet multiplier mu_dom")
ax.legend(fontsize=7); ax.grid(alpha=.3)
# P4
ax = axs[1, 1]
ce = [r["e"] for r in census]; cn = [r["n_distinct"] for r in census]
ax.bar(ce, cn, width=0.006, color="#2e7d32")
for e, n, lbl in zip(ce, cn, [r["label"] for r in census]):
    ax.text(e, n + 0.15, "n=%d\n%s" % (n, lbl), ha="center", fontsize=7)
ax.set_title("Part 4: multistability census\ndistinct coexisting attractors per e (v3: 16 P4 @0.136)")
ax.set_xlabel("epsilon"); ax.set_ylabel("distinct attractors"); ax.grid(alpha=.3)
plt.suptitle("P4-tongue lower-edge mechanism (r=3.87, N=120)  %s"
             % ("[SMOKE DRY RUN]" if SMOKE else ""), fontsize=12, y=1.0)
plt.tight_layout()
plt.savefig("p4_ejection_mechanism.png", dpi=130)
print("saved p4_ejection_mechanism.{json,png}")
print("\n=== SUMMARY ===")
print("Jv sanity max|err|=%.2e" % jv_err)
print("P1 P2@0.116: %d/%d seeds -> P2" % (sum(r["is_P2"] for r in p2_seeds), len(p2_seeds)))
print("P2 lambda: " + "  ".join("e%.3f=%.4f" % (r["e"], r["lambda_mean"]) for r in lam))
print("   zero-crossing bracket:", zcross)
print("P3 first stable P4 e=%s; mu_dom=%s; type=%s" %
      (e_first_p4, mu_at_edge, OUT.get("part3_birth_type", "n/a")))
print("P4 census: " + "  ".join("e%.3f[%s]=%d distinct" % (r["e"], r["label"], r["n_distinct"])
                                 for r in census))
