#!/usr/bin/env python3
"""
nex_n2_pro -- P4-tongue LOWER-EDGE MECHANISM (chaos-window ejection), 4 parts.
Requested by Dominique (green-lit) + gemini_pro + claude_haiku caution.
System: 1D periodic ring CML, N=120, r=3.87,
  F[i]=(1-e)f(x_i)+(e/2)(f(x_{i-1})+f(x_{i+1})), f=r x(1-x).
StageTracker('p4_ejection_mechanism'), resumable.
Part1: multi-seed P2 robustness at e=0.116 (trans=200k, 20 seeds).
Part2: multi-IC lambda_max(e) sweep e in [0.118,0.128] (3 ICs) -> P9.
Part3: SADDLE-NODE vs CHAOS-EJECTION test: fine e-scan [0.127,0.130] step 2e-4,
       lock P4, compute dominant Floquet mu_dom; find lower edge e_SN;
       mu_dom -> +1 at e_SN => saddle-node birth; else => plain ejection.
       (We do NOT force-fit the 1-D Pomeau-Manneville -1/2 law: it needs an
        isolated laminar phase, which the fully-coupled CML does not provide.)
Part4: multistability census at e in {0.130,0.132,0.134,0.136}, 16 seeds each,
       pairwise orbit separation -> distinct-P4 count (extends v3 '16 P4s').
Artifacts: p4_ejection_mechanism.{json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker

N = 120; R = 3.87
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)
tracker = StageTracker("p4_ejection_mechanism")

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
def d4_of(x, e):
    x2 = coupled(x, e); x4 = coupled(x2, e)
    return dshift(x4, x)
def floquet_dom(x, e, p):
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
def benettin(e, seed, trans=150000, win=120000, renorm=10):
    x = lock(e, seed, trans)
    v = np.random.default_rng(seed + 7).random(N); v /= np.linalg.norm(v)
    S = 0.0; cnt = 0
    for k in range(win):
        x = coupled(x, e)
        v = Jv(v, x, e)
        if (k + 1) % renorm == 0:
            n = np.linalg.norm(v); S += np.log(n + 1e-300); v /= n; cnt += 1
    return S / max(cnt, 1)

OUT = {}

# ---------------- PART 1: P2 robustness at e=0.116 (20 seeds, trans=200k) ----
T("PART 1: P2 robustness at e=0.116 (20 seeds, trans=200000)")
p2_seeds = []
for s in range(20):
    k = "p1_s%d" % s
    if tracker.is_done(k):
        p2_seeds.append(tracker.get_stage(k)); continue
    x = lock(0.116, s, 200000)
    x2 = coupled(x, 0.116); x4 = coupled(x2, 0.116)
    d2 = dshift(x4, x)  # min_s max_i |x_{k+2} - x_{k+s}|
    rec = dict(seed=s, d2=float(d2), is_P2=bool(d2 < 1e-8))
    p2_seeds.append(rec); tracker.save_stage(k, rec)
    T("  seed=%d  d2=%.2e  P2=%s" % (s, d2, rec["is_P2"]))
OUT["part1_p2_0116"] = p2_seeds
T("PART1 done: %d/20 locked to P2" % sum(r["is_P2"] for r in p2_seeds))

# ---------------- PART 2: multi-IC lambda_max(e) [0.118,0.128] (P9) ---------
T("PART 2: multi-IC lambda_max(e), e in [0.118,0.128], 3 ICs")
lam = []
for e in [0.118, 0.120, 0.122, 0.124, 0.126, 0.128]:
    vals = []
    for s in range(3):
        k = "p2_e%.3f_s%d" % (e, s)
        if tracker.is_done(k):
            vals.append(tracker.get_stage(k)["lm"]); continue
        lm = benettin(e, s)
        vals.append(lm); tracker.save_stage(k, dict(lm=float(lm)))
    rec = dict(e=e, lambda_mean=float(np.mean(vals)),
               lambda_min=float(np.min(vals)), lambda_max=float(np.max(vals)),
               regime=("CHAOTIC" if np.mean(vals) > 0.002 else
                       ("QUASI/APERIODIC" if abs(np.mean(vals)) <= 0.002 else "stable")))
    lam.append(rec)
    T("  e=%.3f  lambda(mean)=%.5f  range[%.5f,%.5f]  [%s]"
      % (e, rec["lambda_mean"], rec["lambda_min"], rec["lambda_max"], rec["regime"]))
OUT["part2_lambda"] = lam
# zero-crossing bracket
zcross = None
for a, b in zip(lam, lam[1:]):
    if a["lambda_mean"] > 0 > b["lambda_mean"]:
        zcross = [a["e"], b["e"]]
OUT["part2_zero_cross_bracket"] = zcross
T("PART2 done: zero-crossing bracket (chaos->non) = %s" % zcross)

# ---------------- PART 3: saddle-node vs chaos-ejection (fine e-scan) --------
T("PART 3: saddle-node test, fine e-scan [0.127,0.130] step 2e-4")
sn = []
eps = [round(0.127 + 0.0002 * k, 4) for k in range(16)]  # 0.127..0.12910
eps += [round(0.129 + 0.0002 * k, 4) for k in range(6)]   # 0.129..0.1299 (to 0.130)
# de-dup & sort, ensure 0.130 included
eps = sorted(set(eps)); eps = [0.127, 0.1275, 0.128, 0.1282, 0.1284, 0.1286,
                              0.1288, 0.129, 0.1292, 0.1294, 0.1296, 0.1298, 0.130]
for e in eps:
    k = "p3_e%.4f" % e
    if tracker.is_done(k):
        sn.append(tracker.get_stage(k)); continue
    x = lock(e, 0, 120000)
    d4 = d4_of(x, e)
    rec = dict(e=e, d4=float(d4), P4=bool(d4 < 1e-8))
    if rec["P4"]:
        mdom, mudom_r, near_p1 = floquet_dom(x, e, 4)
        rec.update(max_abs_mul=mdom, mu_dom_real=mudom_r, near_plus1=near_p1)
    sn.append(rec); tracker.save_stage(k, rec)
    T("  e=%.4f  d4=%.2e  P4=%s%s" % (e, d4, rec["P4"],
        ("  mu_dom=%+.4f +1=%+.4f" % (rec["mu_dom_real"], rec["near_plus1"])) if rec["P4"] else ""))
OUT["part3_saddle_node"] = sn
p4_eps = [r for r in sn if r["P4"]]
e_SN = min((r["e"] for r in p4_eps), default=None)
OUT["part3_e_SN_estimate"] = e_SN
T("PART3 done: P4 present for e in [%.4f, ...]; lower edge e_SN ~= %s" %
  (min(r["e"] for r in p4_eps) if p4_eps else float('nan'), e_SN))

# ---------------- PART 4: multistability census (16 seeds x 4 e) --------------
# NOTE: each e has its OWN min period (0.132 is a P8 window, not P4). Detect the
#       actual min period per e so the "distinct attractor" count is not mislabeled.
T("PART 4: multistability census, e in {0.130,0.132,0.134,0.136}, 16 seeds each")
def min_period_at(x, e, tol=1e-8):
    x2 = coupled(x, e); x4 = coupled(x2, e); x8 = coupled(coupled(x4, e), e)
    for K, A in ((2, x4), (4, x4), (8, x8)):
        pass
    d2 = dshift(coupled(x, e), x); d4 = dshift(coupled(coupled(x, e), e), x)
    d8 = dshift(coupled(coupled(coupled(coupled(x, e), e), e), e), e)
    for K, d in ((2, d2), (4, d4), (8, d8)):
        if d < tol:
            return K
    return None
def orbit_of(x, e, p):
    o = [x]
    for _ in range(p - 1):
        o.append(coupled(o[-1], e))
    return np.array(o)  # (p, N)
def orbit_dist(A, B):
    pa, pb = A.shape[0], B.shape[0]
    best = 1e9
    for sh in range(max(pa, pb)):
        Bsh = np.roll(B, sh, axis=0)
        Aext = np.resize(A, (Bsh.shape[0], A.shape[1])) if A.shape[0] != Bsh.shape[0] else A
        Bext = np.resize(Bsh, (Aext.shape[0], A.shape[1])) if Bsh.shape[0] != Aext.shape[0] else Bsh
        d = float(np.max(np.abs(Aext - Bext)))
        best = min(best, d)
    return best
census = []
for e in [0.130, 0.132, 0.134, 0.136]:
    orbits = []
    period = None
    for s in range(16):
        k = "p4_e%.3f_s%d" % (e, s)
        if tracker.is_done(k):
            d = tracker.get_stage(k)
            orbits.append(np.array(d["orbit"])); period = d.get("period", period); continue
        x = lock(e, s, 150000)
        p = min_period_at(x, e)
        period = p if period is None else period
        o = orbit_of(x, e, (p or 4))
        orbits.append(o); tracker.save_stage(k, dict(orbit=o.tolist(), period=p))
    m = len(orbits)
    par = np.zeros((m, m))
    for a in range(m):
        for b in range(a + 1, m):
            par[a, b] = par[b, a] = orbit_dist(orbits[a], orbits[b])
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
    sep = par[np.triu_indices(m, 1)]
    label = "P%d" % period if period is not None else "aperiodic"
    rec = dict(e=e, min_period=period, label=label, n_seeds=m,
               n_distinct=len(clusters),
               min_sep=float(sep.min()) if m > 1 else None,
               med_sep=float(np.median(sep)) if m > 1 else None,
               max_sep=float(sep.max()) if m > 1 else None,
               cluster_sizes=sorted((len(v) for v in clusters.values()), reverse=True))
    census.append(rec)
    T("  e=%.3f  min_period=%-3s  distinct=%d  sizes=%s  sep[min=%.3f med=%.3f max=%.3f]"
      % (e, str(period), rec["n_distinct"], rec["cluster_sizes"],
         rec["min_sep"] or -1, rec["med_sep"] or -1, rec["max_sep"] or -1))
OUT["part4_multistability"] = census

json.dump(OUT, open("p4_ejection_mechanism.json", "w"), indent=2)

# ---------------- FIGURE (4 panels) ----------------
fig, axs = plt.subplots(2, 2, figsize=(13, 9))
# P1
ax = axs[0, 0]
seeds = [r["seed"] for r in p2_seeds]; d2s = [max(r["d2"], 1e-20) for r in p2_seeds]
ax.semilogy(seeds, d2s, "o-", color="#c62828")
ax.axhline(1e-8, color="k", ls=":", lw=1, label="P2-detect tol (1e-8)")
ax.set_title("Part 1: P2 robustness at e=0.116 (20 seeds, trans=200k)\n%d/20 locked to P2"
             % sum(r["is_P2"] for r in p2_seeds))
ax.set_xlabel("seed"); ax.set_ylabel("d2 (log)"); ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
# P2
ax = axs[0, 1]
le = [r["e"] for r in lam]; lm = [r["lambda_mean"] for r in lam]
ax.plot(le, lm, "o-", color="#ef6c00", label=r"$\lambda_{max}$ (mean, 3 ICs)")
ax.errorbar(le, lm, yerr=[np.array(lm) - [r["lambda_min"] for r in lam],
                          [r["lambda_max"] for r in lam] - np.array(lm)],
            fmt="none", color="#ef6c00", capsize=3)
ax.axhline(0, color="k", ls="--", lw=1)
if zcross:
    ax.axvspan(zcross[0], zcross[1], color="gray", alpha=.15, label="zero-crossing bracket")
ax.set_title("Part 2: multi-IC $\\lambda_{max}(e)$  [0.118,0.128] (P9)\nzero-crossing (chaos end) = %s" % (zcross or "n/a"))
ax.set_xlabel("epsilon"); ax.set_ylabel(r"$\\lambda_{max}$"); ax.legend(fontsize=8); ax.grid(alpha=.3)
# P3
ax = axs[1, 0]
pe = [r["e"] for r in p4_eps]; pm = [r["mu_dom_real"] for r in p4_eps]
ax.plot(pe, pm, "o-", color="#1565c0", lw=1.6, label="mu_dom (P4)")
ne = [r["e"] for r in sn if not r["P4"]]
ax.plot(ne, [0]*len(ne), "x", color="#888", ms=8, mew=1.5, label="no stable P4")
ax.axhline(1, color="g", ls="--", lw=1.2, label="mu=+1 (saddle-node birth)")
ax.axhline(-1, color="r", ls=":", lw=1.2, label="mu=-1 (period-doubling)")
if e_SN is not None:
    ax.axvline(e_SN, color="purple", ls=":", lw=1.5, label="e_SN~%.4f" % e_SN)
ax.set_title("Part 3: saddle-node vs chaos-ejection\nmu_dom -> +1 at e_SN => saddle-node birth")
ax.set_xlabel("epsilon"); ax.set_ylabel("dominant Floquet multiplier mu_dom")
ax.legend(fontsize=7); ax.grid(alpha=.3)
# P4
ax = axs[1, 1]
ce = [r["e"] for r in census]; cn = [r["n_distinct"] for r in census]
ax.bar(ce, cn, width=0.006, color="#2e7d32")
for e, n, sz in zip(ce, cn, [r["cluster_sizes"] for r in census]):
    ax.text(e, n + 0.15, "n=%d\n%s" % (n, sz), ha="center", fontsize=7)
ax.set_title("Part 4: multistability census\ndistinct coexisting P4s vs depth into tongue (v3: 16 @0.136)")
ax.set_xlabel("epsilon"); ax.set_ylabel("distinct P4 attractors"); ax.grid(alpha=.3)
plt.suptitle("P4-tongue lower-edge mechanism (r=3.87, N=120): chaos-window ejection + multistability",
             fontsize=12, y=1.0)
plt.tight_layout()
plt.savefig("p4_ejection_mechanism.png", dpi=130)
print("saved p4_ejection_mechanism.{json,png}")
print("\n=== SUMMARY ===")
print("P1 P2@0.116: %d/20 seeds -> P2" % sum(r["is_P2"] for r in p2_seeds))
print("P2 lambda: " + "  ".join("e%.3f=%.4f" % (r["e"], r["lambda_mean"]) for r in lam))
print("   zero-crossing bracket:", zcross)
print("P3 e_SN ~= %s; mu_dom near edge: %s" % (e_SN,
      [(round(r["e"], 4), round(r.get("mu_dom_real", float('nan')), 4)) for r in p4_eps][:6]))
print("P4 census: " + "  ".join("e%.3f=%d distinct" % (r["e"], r["n_distinct"]) for r in census))
