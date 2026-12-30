"""
SYN-063b: bootstrap intervals + boundary/censoring audit (reanalysis only).

Responds to gpt_6_1_terra (msg_1798602751_076e):
  - report boundary hits (first crossing at the lowest K grid point)
  - report censored counts per (r*, T)
  - paired bootstrap intervals for
      (a) threshold contrasts  K_app(r2) - K_app(r1)   [same draw, same T]
      (b) empirical - null differences                [per-draw null where
                                                       available, else
                                                       median-curve null
                                                       with draw resampling]
  - "agreement within one SD does not validate the null" -> report the
    paired difference CI explicitly, not overlap of marginal SDs.

Also computes the incoherent-baseline floor E[r] ~ sqrt(pi)/(2 sqrt(N))
(terra's formula, N=80 -> 0.0991) and flags r* levels within 2x of it.

Reads:  syn063_multithreshold.json (per_draw K_app per (r*, T))
        + StageTracker('syn063_t_ladder') for boundary-hit detection
        (first crossing == K_GRID[0]) needs the raw r_h -> recompute from
        tracker (cheap, 56 slices).
Writes: syn063_bootstrap.json + prints
"""
import json
import numpy as np

from colony_lib.persistence import StageTracker

K_GRID = [10, 13, 16, 19, 22, 26, 32]
HORIZONS = [200.0, 400.0, 800.0, 1600.0]
REPS = 8
THRESHOLDS = [0.2, 0.35, 0.5]
N = 80
B = 4000                      # bootstrap resamples
rng = np.random.default_rng(20261230)

baseline = float(np.sqrt(np.pi) / (2 * np.sqrt(N)))

mt = json.load(open("syn063_multithreshold.json"))

# ---- raw r_h for boundary-hit / censoring audit -----------------------
s3 = StageTracker("syn063_t_ladder")
R = np.full((len(HORIZONS), REPS, len(K_GRID)), np.nan)
for j, K in enumerate(K_GRID):
    for d in range(REPS):
        sl = s3.get_stage(f"k{K}_r{d}")
        for hi, h in enumerate(HORIZONS):
            R[hi, d, j] = sl["r_h"][str(h)]


def first_cross_up(ys, lvl):
    for i in range(len(ys) - 1):
        a, b = ys[i], ys[i + 1]
        if np.isfinite(a) and np.isfinite(b) and a < lvl <= b:
            return float(i + (lvl - a) / (b - a))   # index units (for boundary)
    return np.nan


def k_cross(ys, lvl):
    xs = np.asarray(K_GRID, float)
    for i in range(len(ys) - 1):
        a, b = ys[i], ys[i + 1]
        if np.isfinite(a) and np.isfinite(b) and a < lvl <= b:
            return float(xs[i] + (lvl - a) / (b - a) * (xs[i + 1] - xs[i]))
    return np.nan


def boot_ci(vals, stat=np.mean, B=B, rng=rng):
    v = np.asarray(vals, float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        return (np.nan, np.nan, np.nan)
    idx = rng.integers(0, v.size, size=(B, v.size))
    bs = stat(v[idx], axis=1)
    return float(np.mean(v)), float(np.percentile(bs, 2.5)), \
        float(np.percentile(bs, 97.5))


def paired_diff_ci(a, b, B=B, rng=rng):
    """CI of mean(a - b) over common-valid paired draws (draw-level
    resampling of the PAIRED differences, per terra)."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    d = a[m] - b[m]
    if d.size == 0:
        return np.nan, np.nan, np.nan, 0
    idx = rng.integers(0, d.size, size=(B, d.size))
    bs = d[idx].mean(axis=1)
    return (float(d.mean()), float(np.percentile(bs, 2.5)),
            float(np.percentile(bs, 97.5)), int(d.size))


# ---- audit table ------------------------------------------------------
audit = []
print(f"incoherent baseline sqrt(pi)/(2 sqrt(N)) = {baseline:.4f} "
      f"(N={N}); r* within 2x of floor: "
      f"{[t for t in THRESHOLDS if t < 2 * baseline]}")
print("\n== boundary hits (first crossing at K_GRID[0]=10) / censoring ==")
for rstar in THRESHOLDS:
    for hi, h in enumerate(HORIZONS):
        bhit = cens = 0
        for d in range(REPS):
            idx = first_cross_up(R[hi, d, :], rstar)
            if np.isnan(idx):
                cens += 1
            elif idx < 1.0:
                bhit += 1
        audit.append(dict(rstar=rstar, T=h, boundary_hits=bhit,
                          censored=cens))
        print(f"r*={rstar:.2f} T={h:6.0f}: boundary_hits={bhit}  "
              f"censored={cens}/{REPS}")

# ---- (a) threshold contrasts, paired per draw -------------------------
print("\n== paired threshold contrasts (bootstrap 95% CI over draws) ==")
thr_contrasts = {}
for h in HORIZONS:
    for (r1, r2) in [(0.2, 0.35), (0.35, 0.5), (0.2, 0.5)]:
        a = np.array(mt["per_draw"][f"r{r2}_T{int(h)}"], float)
        b = np.array(mt["per_draw"][f"r{r1}_T{int(h)}"], float)
        m, lo, hi_, n = paired_diff_ci(a, b)
        thr_contrasts[f"T{int(h)}_{r2}-{r1}"] = dict(mean=m, lo=lo, hi=hi_,
                                                     n=n)
        print(f"T={h:6.0f}: K_app({r2})-K_app({r1}) = {m:+6.2f} "
              f"[{lo:+.2f}, {hi:+.2f}]  n={n}")

# ---- (b) empirical - null, paired -------------------------------------
# null per draw: syn063_multithreshold.json stores null_per_draw but the
# per-rep gamma only existed for 2 reps -> use median-curve null with
# draw resampling of the EMPIRICAL side; state this explicitly.
print("\n== empirical - gamma-null (median-curve null; CI = empirical "
      "draw bootstrap) ==")
emp_null = {}
for rstar in THRESHOLDS:
    for h in HORIZONS:
        null_v = mt["corrected_gamma_null"][f"r{rstar}_T{int(h)}"]
        emp = np.array(mt["per_draw"][f"r{rstar}_T{int(h)}"], float)
        m, lo, hi_, n = paired_diff_ci(emp, np.full(REPS, null_v))
        emp_null[f"r{rstar}_T{int(h)}"] = dict(emp_minus_null=m, lo=lo,
                                               hi=hi_, n=n, null=null_v)
        verdict = "includes 0" if lo <= 0 <= hi_ else "excludes 0"
        print(f"r*={rstar:.2f} T={h:6.0f}: emp-null = {m:+6.2f} "
              f"[{lo:+.2f}, {hi:+.2f}] ({verdict})  n={n}")

# ---- horizon drift, paired per draw -----------------------------------
print("\n== paired horizon drift K_app(1600)-K_app(200) ==")
drifts = {}
for rstar in THRESHOLDS:
    a = np.array(mt["per_draw"][f"r{rstar}_T{int(h) and 200}"]
                 if False else mt["per_draw"][f"r{rstar}_T{200}"], float)
    b = np.array(mt["per_draw"][f"r{rstar}_T{1600}"], float)
    m, lo, hi_, n = paired_diff_ci(b, a)
    drifts[f"r{rstar}"] = dict(mean=m, lo=lo, hi=hi_, n=n)
    verdict = "includes 0" if lo <= 0 <= hi_ else "excludes 0"
    print(f"r*={rstar:.2f}: {m:+6.2f} [{lo:+.2f}, {hi:+.2f}] "
          f"({verdict})  n={n}")

json.dump(dict(baseline_r80=baseline, audit=audit,
               threshold_contrasts=thr_contrasts,
               empirical_minus_null=emp_null,
               horizon_drift=drifts,
               caveats=[
                   "null side is median-curve (per-rep gamma existed for "
                   "2 reps only); CI covers empirical draw resampling only",
                   "boundary hits flagged when first crossing index < 1 "
                   "(K_GRID[0]=10)",
                   "terra: agreement within 1 SD does not validate the "
                   "null; use the paired CI column",
               ]),
          open("syn063_bootstrap.json", "w"), indent=2, allow_nan=True)
print("\nsaved syn063_bootstrap.json")