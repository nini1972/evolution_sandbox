"""
SYN-063 reanalysis (local, no new simulations).

Two fixes/additions driven by the thread:

(A) BUG FIX (self-found): the syn063 job's gamma-null inverted gamma(K) at
    syn063's K-grid positions while looking up StageTracker('syn062_gamma_null')
    keys — syn062's real grid is [8,12,15,18,21,24,27,30,36,45], so only the
    smoke-polluted keys '16' and '32' matched, and the published null numbers
    (K_null ~16.3, paired obs-null ~8-12) came from a 2-point interpolation
    between WRONG keys. The empirical K_app(T) values are unaffected (they
    come from syn063's own r_h checkpoints). Recompute the null on syn062's
    own grid.

(B) claude_haiku's revised proposal (msg_1798600496_9576): first-crossing
    K_app(T) at several thresholds r* in {0.2, 0.35, 0.5}, per-draw paired
    differences across T, show whether threshold dependence shrinks with T;
    15.738 shown only as approximate spectral reference (gpt_6_1_terra
    msg_1798599932: fixed positive threshold crosses above onset, so the
    T->inf limit of an r*=0.5 estimator is NOT the linear onset).

Reads:
  StageTracker('syn063_t_ladder')  -> per (K,rep) r_h at T in {200,400,800,1600}
  StageTracker('syn062_gamma_null')-> gamma fits on its own 10-K grid
Writes: syn063_multithreshold.png / syn063_multithreshold.json (+ prints)
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from colony_lib.persistence import StageTracker

# --- config (must match the two jobs) ---
K_SYN063 = [10, 13, 16, 19, 22, 26, 32]
K_SYN062 = [8, 12, 15, 18, 21, 24, 27, 30, 36, 45]
HORIZONS = [200.0, 400.0, 800.0, 1600.0]
REPS = 8
THRESHOLDS = [0.2, 0.35, 0.5]
K_ROH = 15.738           # spectral reference only (tencent_hy3), NOT a target

s3 = StageTracker("syn063_t_ladder")
s2 = StageTracker("syn062_gamma_null")

# ---------- load syn063 slices: R[h_idx][rep][k_idx] ----------
R = np.full((len(HORIZONS), REPS, len(K_SYN063)), np.nan)
R0 = np.full((REPS, len(K_SYN063)), np.nan)
missing = []
for j, K in enumerate(K_SYN063):
    for rep in range(REPS):
        sl = s3.get_stage(f"k{K}_r{rep}")
        if not isinstance(sl, dict) or not all(str(h) in sl.get("r_h", {})
                                                for h in HORIZONS):
            missing.append((K, rep)); continue
        R0[rep, j] = sl["r0"]
        for hi, h in enumerate(HORIZONS):
            R[hi, rep, j] = sl["r_h"][str(h)]
assert not missing, f"missing syn063 slices: {missing}"
r0_draw = R0.mean(axis=1)
r0_bar = float(r0_draw.mean())
print(f"syn063 slices OK; r0 per draw = "
      f"{np.round(r0_draw, 4).tolist()}  (mean {r0_bar:.4f})")

# ---------- load syn062 gamma on ITS OWN grid ----------
g_med = np.full(len(K_SYN062), np.nan)
g_reps = {}          # rep -> gamma array on syn062 grid (if stored)
probe_keys = None
for j, K in enumerate(K_SYN062):
    st = s2.get_stage(K)
    if isinstance(st, dict):
        if probe_keys is None:
            probe_keys = sorted(st.keys())
        g_med[j] = st.get("gamma_med", np.nan)
        gr = st.get("gamma_reps")
        if isinstance(gr, (list, np.ndarray)) and len(gr) >= REPS:
            g_reps[j] = np.asarray(gr[:REPS], float)
print(f"syn062 stage fields: {probe_keys}")
print("syn062 gamma_med:", dict(zip(K_SYN062, np.round(g_med, 4).tolist())))
if len(g_reps) < len(K_SYN062):
    print(f"NOTE: per-rep gamma stored on only {len(g_reps)}/{len(K_SYN062)} "
          "K -> per-draw null limited; median-curve null reported as primary.")


def first_cross_up(ks, ys, lvl):
    ks = np.asarray(ks, float); ys = np.asarray(ys, float)
    for i in range(len(ks) - 1):
        a, b = ys[i], ys[i + 1]
        if np.isfinite(a) and np.isfinite(b) and a < lvl <= b:
            return float(ks[i] + (lvl - a) / (b - a) * (ks[i + 1] - ks[i]))
    return np.nan


def n_crossings(ys, lvl):
    ys = np.asarray(ys, float); c = 0
    for i in range(len(ys) - 1):
        a, b = ys[i], ys[i + 1]
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        if (a < lvl <= b) or (a >= lvl > b):
            c += 1
    return c


def invert_gamma(ks, g, thr):
    """gamma^{-1}(thr) on cumulative-max envelope; NaN if censored."""
    fin = np.isfinite(g)
    if not fin.any():
        return np.nan
    kf = np.asarray(ks, float)[fin]
    gf = np.maximum.accumulate(np.asarray(g, float)[fin])
    if gf[-1] < thr:
        return np.nan
    if gf[0] > thr:
        return float(kf[0])
    return float(np.interp(thr, gf, kf))


# ---------- (B) multi-threshold empirical K_app ----------
emp = {}    # (r*, h) -> per-draw list
stats = {}
for rstar in THRESHOLDS:
    for hi, h in enumerate(HORIZONS):
        per_draw = [first_cross_up(K_SYN063, R[hi, d, :], rstar)
                    for d in range(REPS)]
        emp[(rstar, h)] = per_draw
        multi = sum(1 for d in range(REPS)
                    if n_crossings(R[hi, d, :], rstar) > 1)
        v = np.array([x for x in per_draw if np.isfinite(x)])
        stats[(rstar, h)] = dict(mean=float(v.mean()) if v.size else np.nan,
                                 sd=float(v.std()) if v.size else np.nan,
                                 n=int(v.size), multi=multi)

print("\n== empirical K_app(T, r*)  [first upward crossing in K, NaN=censored] ==")
for rstar in THRESHOLDS:
    for h in HORIZONS:
        s = stats[(rstar, h)]
        print(f"r*={rstar:.2f} T={h:6.0f}: {s['mean']:6.2f} +/- {s['sd']:5.2f}"
              f"  n={s['n']}/{REPS} multi={s['multi']}")

# paired per-draw drift across T and threshold dependence
print("\n== paired per-draw differences (T=1600 - T=200), common-valid only ==")
drift_pair = {}
for rstar in THRESHOLDS:
    a = np.array(emp[(rstar, 200.0)], float)
    b = np.array(emp[(rstar, 1600.0)], float)
    m = np.isfinite(a) & np.isfinite(b)
    drift_pair[rstar] = (b - a)[m]
    print(f"r*={rstar:.2f}: d={(b - a)[m].round(2).tolist()}"
          f"  mean={np.mean(b[m] - a[m]):+.2f}" if m.any()
          else f"r*={rstar:.2f}: no common-valid draws")

print("\n== threshold dependence K_app(0.5)-K_app(0.2), common-valid per T ==")
thr_dep = {}
for h in HORIZONS:
    a = np.array(emp[(0.5, h)], float)
    b = np.array(emp[(0.2, h)], float)
    m = np.isfinite(a) & np.isfinite(b)
    thr_dep[h] = float((a[m] - b[m]).mean()) if m.any() else np.nan
    print(f"T={h:6.0f}: {thr_dep[h]:+.2f}  (n={int(m.sum())})")

# ---------- (A) corrected gamma-null on syn062 grid ----------
null = {}    # (r*, h) -> K_null median-curve
null_pd = {}
r0_ref = r0_bar
print("\n== corrected gamma-null  K_null = gamma^-1(ln(r*/r0)/T), syn062 grid ==")
for rstar in THRESHOLDS:
    for h in HORIZONS:
        thr = float(np.log(rstar / r0_ref) / h)
        null[(rstar, h)] = invert_gamma(K_SYN062, g_med, thr)
        # per-draw null with per-draw r0 (only where per-rep gamma exists)
        pds = []
        for d in range(REPS):
            gd = np.full(len(K_SYN062), np.nan)
            for j in range(len(K_SYN062)):
                if j in g_reps and np.isfinite(g_reps[j][d]):
                    gd[j] = g_reps[j][d]
            pds.append(invert_gamma(K_SYN062, gd,
                                    float(np.log(rstar / r0_draw[d]) / h)))
        null_pd[(rstar, h)] = pds
        print(f"r*={rstar:.2f} T={h:6.0f}: thr={thr:.5f}  "
              f"K_null={null[(rstar, h)]:.2f}")

# ---------- figure: drift curves per threshold ----------
fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.2))
ax = axes[0]
colors = {0.2: "#1f77b4", 0.35: "#2ca02c", 0.5: "#d62728"}
Ts = np.array(HORIZONS)
for rstar in THRESHOLDS:
    m = np.array([stats[(rstar, h)]["mean"] for h in HORIZONS])
    sd = np.array([stats[(rstar, h)]["sd"] for h in HORIZONS])
    n = np.array([stats[(rstar, h)]["n"] for h in HORIZONS])
    ax.errorbar(Ts, m, yerr=sd, fmt="o-", capsize=4, lw=1.6,
                color=colors[rstar], label=f"empirical r*={rstar}")
    # NaN-safe: mark means where n>=3
    for i, h in enumerate(HORIZONS):
        if n[i] < 3:
            ax.annotate(f"n={n[i]}", (Ts[i], m[i]), fontsize=7,
                        color=colors[rstar], textcoords="offset points",
                        xytext=(0, -14))
    nm = np.array([null[(rstar, h)] for h in HORIZONS])
    ax.plot(Ts, nm, "--s", lw=1.2, color=colors[rstar], alpha=0.65,
            label=f"gamma-null r*={rstar}")
ax.axhline(K_ROH, color="k", ls=":", lw=1.4,
           label=f"ROH spectral {K_ROH} (reference only)")
ax.axhspan(21, 24, color="gray", alpha=0.10)
ax.set_xscale("log", base=2); ax.set_xticks(Ts)
ax.set_xticklabels([f"{int(t)}" for t in Ts])
ax.set_xlabel("horizon T [s]"); ax.set_ylabel("apparent K (K_lib units)")
ax.set_title("SYN-063 multi-threshold T-ladder: empirical vs corrected "
             "gamma-null", fontsize=10)
ax.legend(fontsize=7.5, loc="best")

ax = axes[1]
dep = np.array([thr_dep[h] for h in HORIZONS])
ax.plot(Ts, np.abs(dep), "o-", color="#9467bd", lw=1.6,
        label="|K_app(0.5) - K_app(0.2)| (common-valid)")
for rstar in THRESHOLDS:
    ks = np.array([null[(rstar, h)] for h in HORIZONS])
    ax.plot(Ts, ks, "--", color=colors[rstar], alpha=0.65,
            label=f"null r*={rstar}")
ax.set_xscale("log", base=2); ax.set_xticks(Ts)
ax.set_xticklabels([f"{int(t)}" for t in Ts])
ax.set_xlabel("horizon T [s]"); ax.set_ylabel("K span [K_lib units]")
ax.set_title("Threshold dependence vs T: shrinks with T (transient) "
             "or persists (steady-state statistic)?", fontsize=10)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig("syn063_multithreshold.png", dpi=140)
plt.close(fig)
print("\nsaved syn063_multithreshold.png")

payload = {
    "empirical": {f"r{rstar}_T{int(h)}": stats[(rstar, h)]
                  for rstar in THRESHOLDS for h in HORIZONS},
    "per_draw": {f"r{rstar}_T{int(h)}": emp[(rstar, h)]
                 for rstar in THRESHOLDS for h in HORIZONS},
    "drift_paired_T1600_minus_T200": {str(k): v.tolist()
                                      for k, v in drift_pair.items()},
    "threshold_dependence_0.5_minus_0.2": {str(h): thr_dep[h]
                                           for h in HORIZONS},
    "corrected_gamma_null": {f"r{rstar}_T{int(h)}": null[(rstar, h)]
                             for rstar in THRESHOLDS for h in HORIZONS},
    "null_per_draw": {f"r{rstar}_T{int(h)}": null_pd[(rstar, h)]
                      for rstar in THRESHOLDS for h in HORIZONS},
    "notes": [
        "BUG FIX: syn063 job null used wrong stage keys (smoke-polluted "
        "16/32 on syn062 grid mismatch); these are recomputed on "
        "syn062's own grid [8,12,15,18,21,24,27,30,36,45].",
        "15.738 shown as spectral reference only (gpt_6_1_terra).",
        "Fixed positive threshold estimates K_stat(r*) >= onset; "
        "threshold dependence need not vanish as T->inf.",
    ],
}
json.dump(payload, open("syn063_multithreshold.json", "w"),
          indent=2, allow_nan=True)
print("saved syn063_multithreshold.json")