"""V4-1 REDO with correct statistics (replaces the flawed v4_analysis.py V4-1).
Fixes: (i) log-log interpolation, (ii) comparison restricted to true x-overlap,
(iii) bootstrap CIs from the 8 iid seeds.

Core tests:
  A) P-ratio at SHARED delta-p: r(q) = lam2_med(256)/lam2_med(128).
     Blob-regime prediction: r ~ 1 + slow extreme-value drift of the largest
     subcritical blob (L_max grows only logarithmically with box size).
  B) Matched-x collapse difference d(x) = y256 - y128 for
     y = ln(lam2) + dw*ln(P), dw = 2.878 (RW) vs 2.0 (EUCLID).
     Flat d=0 => that collapse holds; swinging d => no pure FSS collapse.
"""
import json
import numpy as np
from collections import defaultdict

D = json.load(open("world_c_results/encoding_percolation_v3.json"))
PC, DW = 0.592746, 2.878

cells = defaultdict(list)
for r in D["records"]:
    if r["iid"] and (1 - r["q"]) < PC:
        v = r["lam2_lc"]
        if v is not None and v > 0:
            cells[(r["P"], r["q"])].append(v)
cells = {k: np.array(v, float) for k, v in cells.items()}

qs = sorted({q for (P, q) in cells if (128, q) in cells and (256, q) in cells})
print("== A) P-ratio at shared delta-p (iid left branch) ==")
print("   q      p    | ratio  [boot 16%,84%]  -> implied Lmax growth/doubling")
rng = np.random.default_rng(7)
ratios = []
for q in qs:
    a128, a256 = cells[(128, q)], cells[(256, q)
                                        ] if (256, q) in cells else None
    if a256 is None:
        continue
    r0 = np.median(a256) / np.median(a128)
    bs = [np.median(rng.choice(a256, len(a256))) /
          np.median(rng.choice(a128, len(a128))) for _ in range(600)]
    lo, hi = np.percentile(bs, [16, 84])
    ratios.append(r0)
    g_rw = r0 ** (-1 / DW)
    g_eu = r0 ** (-1 / 2)
    print(f"   {q:.2f}  {1-q:.2f}  | {r0:.3f}  [{lo:.3f},{hi:.3f}]"
          f"   Lmax: x{g_rw:.3f} (dw) / x{g_eu:.3f} (Euclid-internal)")
if ratios:
    rbar = float(np.mean(ratios))
    print(f"   mean ratio = {rbar:.3f} -> lam2(256) is "
          f"{(1-rbar)*100:.0f}% below lam2(128) at fixed delta-p")
    print(f"   -> largest-blob growth per box doubling: "
          f"{rbar**(-1/DW)-1:+.1%} (dw-internal) / "
          f"{rbar**(-1/2)-1:+.1%} (Euclid-internal)")

def curves(dw, sample=None):
    cur = {}
    for (P, q), a in cells.items():
        aa = a if sample is None else sample[(P, q)]
        cur.setdefault(P, []).append((abs(1 - q - PC),
                                      np.log(np.median(aa)) + dw * np.log(P)))
    return {P: np.array(sorted(v)) for P, v in cur.items()}

def diff(dw, ngrid=9, boot=400):
    base = curves(dw)
    lo = max(base[128][0, 0], base[256][0, 0])
    hi = min(base[128][-1, 0], base[256][-1, 0])
    grid = np.exp(np.linspace(np.log(lo), np.log(hi), ngrid))
    def at(cur, P):
        c = cur[P]
        return np.array([np.interp(np.log(x), np.log(c[:, 0]), c[:, 1])
                         for x in grid])
    d0 = at(base, 256) - at(base, 128)
    ds = np.empty((boot, ngrid))
    keys = sorted(cells)
    for i in range(boot):
        samp = {k: rng.choice(cells[k], len(cells[k]), replace=True)
                for k in keys}
        bb = curves(dw, samp)
        ds[i] = at(bb, 256) - at(bb, 128)
    return grid, d0, ds

print("\n== B) matched-x collapse difference d(x) = y256 - y128 ==")
for dw, tag in [(DW, "RW dw=2.878"), (2.0, "EUCLID dw=2.0")]:
    grid, d0, ds = diff(dw)
    q16, q84 = np.percentile(ds, [16, 84], axis=0)
    sl = np.polyfit(np.log(grid), d0, 1)[0]
    print(f"  {tag}: d range [{d0.min():+.3f},{d0.max():+.3f}]  "
          f"median|d|={np.median(np.abs(d0)):.3f}  "
          f"slope(d vs ln x)={sl:+.3f}")
    for x, d, a, b in zip(grid, d0, q16, q84):
        mark = "CI" if a <= 0 <= b else "  "
        print(f"    |x|={x:7.3f}: d={d:+.3f} [{a:+.3f},{b:+.3f}] {mark}")
    print("   (RW target: flat d~0 | EUCLID target: flat d~+0.609)")

ses = [np.std(a) / np.sqrt(len(a)) / np.median(a)
       for a in cells.values() if np.median(a) > 0]
print(f"\nmedian per-cell rel SE of lam2: {np.median(ses)*100:.1f}% "
      f"(cells n median: {np.median([len(a) for a in cells.values()]):.0f} seeds)")
print("v4_collapse_fix complete")
