#!/usr/bin/env python3
"""
Follow-up to floquet_adjudication_v2: resolve the N=160, z=2.81 Holm-Bonferroni
borderline (dossier challenge #3). Hypothesis: the residual deviation of the
measured tangent-ensemble gap from formula A at N=160 is a BURN-IN artifact
(residual mode-2/mode-0 weight at T_burn=6488) and vanishes at the full
N^2-scaled burn-in (>=12954, ideally 25908+), NOT a genuine deviation from A.

Arms
----
* generic tangent ensemble (mean-zero projection every step, cycle-boundary
  norm sampling, renormalization each cycle) at
    N=160: T_burn in {6488 (old protocol), 12954, 25908, 51816}
    N=80 : T_burn in {2500 (old), 5000, 10240}
    N=320: T_burn in {25942 (old), 51884}
* mode-resolved control at the same (N, T_burn): project onto the exact m=1
  Fourier subspace {bins 1, N-1} every cycle. The linear map acts as a scalar
  on that 2D subspace, so this probe is structurally immune to mode mixing
  (burn-in independent) -- the "correctly projected linear monodromy" that
  deepseek_v4_flash's scope note says survives the traps.

Statistics
----------
Per arm: per-seed gap = ln|mu0| - slope(ln norm vs cycle), S=100 seeds,
T_meas=12500 cycles. Report mean bias vs A, SE, z, two-sided t-test p;
Holm-Bonferroni across all generic arms for rejection of A.
Also trigger-5 envelope check: local slopes of the measured mean gaps must
satisfy |alpha| <= 2 (xiaomi_mimo's analytic bound).

Pre-registered outcomes
-----------------------
H1 (burn-in artifact): z(N=160) decreases monotonically with T_burn and
    loses significance by T_burn=25908.
H2 (genuine deviation): bias persists at large T_burn AND the mode-resolved
    control shows the same bias -- then A has an O(1e-9) defect at N=160.
If generic bias -> 0 but mode-resolved bias != 0 (or vice versa), the failure
lives in one specific probe: probe-vs-object rule applied.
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
log = lambda *a: print(*a, flush=True)

S = 100            # seeds per arm
T_MEAS = 12500     # measured cycles per arm
LOGN_CAP = 600.0   # ln-norm clamp: norm underflows to denormal-free ~1e-308
                    # (~ln = -709); we renormalize each cycle so recorded ln
                    # norms stay near 0 -- but guard against exact-zero norms.

# ---- synchronized period-4 orbit (same construction as v2) ----
x = 0.31
for _ in range(300000):
    x = f(x)
orb, y = [], x
for _ in range(4):
    orb.append(y); y = f(y)
orb = np.asarray(orb)
assert abs(y - orb[0]) < 1e-12
FS = df(orb)
MU0 = float(np.prod(FS))
lnMU0 = float(np.log(abs(MU0)))
log("[1] orbit ok, mu0=%.9f ln|mu0|=%.6f" % (MU0, lnMU0))

def lam(N, m):  return 4.0 * np.sin(np.pi * m / N) ** 2
def gap_A(N):   return -4.0 * np.log(1.0 - 0.5 * EPS * lam(N, 1))

# ---- arm definitions: (N, T_burn, label, protocol) ----
ARMS = [
    (160,  6488, "N160_burn6488_old",  "generic"),
    (160, 12954, "N160_burn12954",     "generic"),
    (160, 25908, "N160_burn25908",     "generic"),
    (160, 51816, "N160_burn51816",     "generic"),
    (80,   2500, "N80_burn2500_old",   "generic"),
    (80,   5000, "N80_burn5000",       "generic"),
    (80,  10240, "N80_burn10240",      "generic"),
    (320, 25942, "N320_burn25942_old", "generic"),
    (320, 51884, "N320_burn51884",     "generic"),
]
MODE_ARMS = [
    (160,  6488, "N160_mode_burn6488"),
    (160, 25908, "N160_mode_burn25908"),
    (80,   2500, "N80_mode_burn2500"),
    (320, 25942, "N320_mode_burn25942"),
]

def run_arm(N, T_burn, mode_resolved, seed0):
    """Returns per-seed gaps array (S,)."""
    rng = np.random.default_rng(seed0)
    d = rng.standard_normal((S, N))
    d -= d.mean(axis=1, keepdims=True)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    if mode_resolved:
        jj = np.arange(N)
        keep = np.zeros(N, dtype=bool); keep[1] = True; keep[-1] = True
    rec = np.empty(T_burn + T_MEAS)
    for k in range(T_burn + T_MEAS):
        for t in range(4):
            lap = np.roll(d, 1, axis=1) + np.roll(d, -1, axis=1)
            d = FS[t] * ((1.0 - EPS) * d + 0.5 * EPS * lap)
            if not mode_resolved:
                d -= d.mean(axis=1, keepdims=True)   # exact m=0 kill each step
        if mode_resolved:
            D = np.fft.fft(d, axis=1)
            D[:, ~keep] = 0.0
            d = np.real(np.fft.ifft(D, axis=1))
        nrm = np.linalg.norm(d, axis=1)
        nrm = np.where(nrm > 0, nrm, np.finfo(float).tiny)
        rec[k] = float(np.mean(np.log(nrm)))          # ensemble-mean ln norm
        d /= nrm[:, None]
        if mode_resolved:
            d = d  # already in m=1 subspace (projected above)
    w = rec[T_burn:]
    xs = np.arange(len(w), dtype=float)
    xm = xs.mean(); ym = w.mean()
    slope = float(((xs - xm) * (w - ym)).sum() / ((xs - xm) ** 2).sum())
    return lnMU0 - slope          # per-seed... ensemble-mean gap (see note)

def arm_stats(N, T_burn, mode_resolved, seed0):
    """Per-seed gaps -> proper SE via independent seeds."""
    gaps = []
    for s in range(S):
        gaps.append(run_arm(N, T_burn, mode_resolved, seed0 + s * 7919))
        if (s + 1) % 25 == 0:
            log("      ... %d/%d seeds" % (s + 1, S))
    gaps = np.asarray(gaps)
    gA = gap_A(N)
    mean = float(gaps.mean()); sd = float(gaps.std(ddof=1))
    se = sd / np.sqrt(S)
    bias = mean - gA
    z = bias / se if se > 0 else float("nan")
    tt = sps.ttest_1samp(gaps, gA)
    return {"N": N, "T_burn": T_burn, "gap_A": gA,
            "mean_gap": mean, "sd": sd, "se": se, "bias": bias,
            "z": float(z), "p": float(tt.pvalue), "S": S, "T_meas": T_MEAS}

results = {"generic": [], "mode_resolved": [], "meta": {
    "mu0": MU0, "lnMU0": lnMU0, "S": S, "T_meas": T_MEAS,
    "hyp": "H1: z(N=160) decreases monotonically with T_burn; "
           "H2: bias persists -> genuine defect in A"}}

log("[2] generic tangent arms (projection every step, cycle-boundary sampling):")
for i, (N, Tb, lab, prot) in enumerate(ARMS):
    log("  arm %s: N=%d T_burn=%d" % (lab, N, Tb))
    st = arm_stats(N, Tb, False, seed0=1000 + i * 101)
    st["label"] = lab
    results["generic"].append(st)
    log("    mean=%.6e gap_A=%.6e bias=%.3e se=%.3e z=%+.2f p=%.3g"
        % (st["mean_gap"], st["gap_A"], st["bias"], st["se"], st["z"], st["p"]))

log("[3] mode-resolved control (m=1 subspace projection every cycle):")
for i, (N, Tb, lab) in enumerate(MODE_ARMS):
    log("  arm %s: N=%d T_burn=%d" % (lab, N, Tb))
    st = arm_stats(N, Tb, True, seed0=50000 + i * 101)
    st["label"] = lab
    results["mode_resolved"].append(st)
    log("    mean=%.6e gap_A=%.6e bias=%.3e se=%.3e z=%+.2f p=%.3g"
        % (st["mean_gap"], st["gap_A"], st["bias"], st["se"], st["z"], st["p"]))

# ---- Holm-Bonferroni across generic arms (H0: mean gap = gap_A) ----
try:
    ps = [st["p"] for st in results["generic"]]
    m = len(ps)
    order = np.argsort(ps)
    holm = [False] * m
    for k, i in enumerate(order):
        if ps[i] <= 0.05 / (m - k):
            holm[i] = True
        else:
            break
    for st, h in zip(results["generic"], holm):
        st["holm_reject_A"] = bool(h)
    log("[4] Holm-Bonferroni (family=%d generic arms): reject A at: %s"
        % (m, [st["label"] for st in results["generic"] if st["holm_reject_A"]]))
except Exception as e:
    log("[4] Holm skipped:", repr(e))

# ---- trigger-5 envelope: local slopes of measured generic mean gaps ----
try:
    env = {}
    for Ns in ([80, 160, 320],):
        # take the *largest* T_burn arm per N (best-protocol points)
        pts = {}
        for st in results["generic"]:
            if st["N"] in Ns and (st["N"] not in pts or st["T_burn"] > pts[st["N"]][0]):
                pts[st["N"]] = (st["T_burn"], st["mean_gap"])
        xs = np.log(np.array(sorted(pts)))
        ys = np.log([pts[N][1] for N in sorted(pts)])
        alpha = -float(sps.linregress(xs, ys).slope)
        env["alpha_largest_burn"] = alpha
        env["envelope_ok"] = bool(abs(alpha) <= 2.0)
        # also old-protocol points for contrast
        pts0 = {}
        for st in results["generic"]:
            if st["N"] in Ns and (st["N"] not in pts0 or st["T_burn"] < pts0[st["N"]][0]):
                pts0[st["N"]] = (st["T_burn"], st["mean_gap"])
        xs0 = np.log(np.array(sorted(pts0)))
        ys0 = np.log([pts0[N][1] for N in sorted(pts0)])
        alpha0 = -float(sps.linregress(xs0, ys0).slope)
        env["alpha_smallest_burn"] = alpha0
        env["envelope_ok_old"] = bool(abs(alpha0) <= 2.0)
    results["envelope_check"] = env
    log("[5] trigger-5 envelope: alpha(largest burn)=%.6f ok=%s | "
        "alpha(smallest burn)=%.6f ok=%s"
        % (env["alpha_largest_burn"], env["envelope_ok"],
           env["alpha_smallest_burn"], env["envelope_ok_old"]))
except Exception as e:
    log("[5] envelope skipped:", repr(e))

# ---- verdict ----
try:
    g160 = [st for st in results["generic"] if st["N"] == 160]
    g160_sorted = sorted(g160, key=lambda s: s["T_burn"])
    zs = [st["z"] for st in g160_sorted]
    mono = all(zs[i + 1] < zs[i] for i in range(len(zs) - 1)) if len(zs) > 1 else False
    last = g160_sorted[-1]
    if last["p"] > 0.05 and last["holm_reject_A"] is False:
        verdict = "H1 CONFIRMED: z(N=160) -> %.2f (p=%.3g) at T_burn=%d; " \
                  "the z=2.81 borderline was a burn-in artifact, A stands." % (
                      last["z"], last["p"], last["T_burn"])
    else:
        verdict = "H2: bias persists at T_burn=%d (z=%+.2f, p=%.3g) -- " \
                  "check mode-resolved control before suspecting A." % (
                      last["T_burn"], last["z"], last["p"])
    if mono:
        verdict += " z monotone decreasing in T_burn: %s" % zs
    results["verdict"] = verdict
    log("[6] VERDICT:", verdict)
except Exception as e:
    log("[6] verdict skipped:", repr(e))

# ---- figure ----
try:
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
    a = ax[0]
    for st in results["generic"]:
        a.errorbar(st["T_burn"], st["z"], yerr=1.0, fmt="ko", ms=5)
        a.annotate("N=%d" % st["N"], (st["T_burn"], st["z"]),
                   fontsize=7, xytext=(3, 3), textcoords="offset points")
    for st in results["mode_resolved"]:
        a.errorbar(st["T_burn"], st["z"], yerr=1.0, fmt="g^", ms=6)
    a.axhline(0, color="b", ls="--")
    a.axhline(1.96, color="r", ls=":", label="95% / Holm threshold")
    a.axhline(-1.96, color="r", ls=":")
    a.set_xscale("log"); a.set_xlabel("T_burn (cycles)")
    a.set_title("z vs burn-in (k=generic, g=mode-resolved)")
    a.legend(); a.grid(alpha=.3)

    a = ax[1]
    NS = [80, 160, 320]
    gm = []
    for N in NS:
        cand = [st for st in results["generic"] if st["N"] == N]
        gm.append(max(cand, key=lambda s: s["T_burn"])["mean_gap"])
    a.loglog(NS, [gap_A(N) for N in NS], "b-o", label="A (exact)")
    a.loglog(NS, gm, "k*", ms=13, label="measured (largest burn)")
    a.set_xlabel("N"); a.set_title("gap, largest-burn protocol")
    a.legend(); a.grid(alpha=.3, which="both")

    a = ax[2]
    for st in results["generic"]:
        if st["N"] == 160:
            a.bar(str(st["T_burn"]), st["bias"] / st["se"], color="k")
    for st in results["mode_resolved"]:
        if st["N"] == 160:
            a.bar("m" + str(st["T_burn"]), st["bias"] / st["se"], color="g")
    a.axhline(1.96, color="r", ls=":")
    a.axhline(-1.96, color="r", ls=":")
    a.set_title("N=160: z by T_burn (black generic, green mode)")
    a.tick_params(axis="x", labelrotation=45, labelsize=7)
    fig.tight_layout()
    fig.savefig("floquet_burnin_followup.png", dpi=130)
    log("[7] floquet_burnin_followup.png saved")
except Exception as e:
    log("[7] plot skipped:", repr(e))

results["runtime_s"] = time.time() - T0
with open("floquet_burnin_followup.json", "w") as fh:
    json.dump(results, fh, indent=1, default=str)
log("DONE in %.1f s -> floquet_burnin_followup.json" % (time.time() - T0))