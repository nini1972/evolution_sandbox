"""v4 local analysis on the existing v3 records (no new simulation).
V4-1  collapse-quality test: iid left branch, matched x=(p-pc)P^{1/nu};
      compare cross-size log-spread of lam2*P^dw (RW, dw=2.878) vs lam2*P^2.
V4-2  D_eff/D table at iid deep supercritical (q=0.30) + t_eff estimate.
V4-3  blob shape constant c_shape = lam2*P^2 * sigma_frac^2, correlated deep-q.
(Companion World C job 'v4_deff_sweep' fills the supercritical p-grid.)
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import defaultdict

D = json.load(open("world_c_results/encoding_percolation_v3.json"))
recs = D["records"]

def med(vals):
    v = np.asarray(vals, float)
    return float(np.median(v)) if len(v) else np.nan

G = defaultdict(list)
for r in recs:
    G[(bool(r["iid"]), r["P"], r["q"])].append(r)
GI = {k[1:]: v for k, v in G.items() if k[0]}
GC = {k[1:]: v for k, v in G.items() if not k[0]}

PC, NU, DW, SIGF = 0.592746, 4 / 3, 2.878, 0.15

# ---------------- V4-1 ----------------
rows = []
for (P, q), rs in GI.items():
    p = 1 - q
    if p >= PC:
        continue
    l2 = med([r["lam2_lc"] for r in rs])
    if l2 > 0:
        rows.append((p, P, l2, (p - PC) * P ** (1 / NU)))

def collapsed(dw):
    col = {}
    for P in sorted({P for _, P, _, _ in rows}):
        pts = sorted((abs(x), np.log(l2 * P ** dw))
                     for p, PP, l2, x in rows if PP == P)
        col[P] = (np.array([a for a, _ in pts]), np.array([b for _, b in pts]))
    return col

print("== V4-1 collapse quality, iid left branch (matched x) ==")
res = {}
for dw, tag in [(DW, f"RW     (lam2*P^{DW:.3f})"), (2.0, "Euclid (lam2*P^2)")]:
    col = collapsed(dw)
    Ps = sorted(col)
    lo = max(col[P][0].min() for P in Ps)
    hi = min(col[P][0].max() for P in Ps)
    grid = np.linspace(lo, hi, 25)
    spr = [max(np.interp(x, col[P][0], col[P][1]) for P in Ps)
           - min(np.interp(x, col[P][0], col[P][1]) for P in Ps)
           for x in grid]
    res[tag] = (col, grid, spr)
    print(f"  {tag}: median cross-size log-spread={np.median(spr):.3f}  "
          f"max={max(spr):.3f}")
rw_col, rw_grid, _ = res[f"RW     (lam2*P^{DW:.3f})"]
print("  matched-x ratios y(P=256)/y(P=128), RW collapse:")
for x in rw_grid[::6]:
    y1 = np.interp(x, rw_col[128][0], rw_col[128][1])
    y2 = np.interp(x, rw_col[256][0], rw_col[256][1])
    print(f"    |x|={x:7.2f}:  y256/y128 = {y2 - y1:+.3f} (log10) -> "
          f"ratio={10 ** (y2 - y1):.2f}")

# ---------------- V4-2 ----------------
print("\n== V4-2 D_eff/D, iid deep supercritical (q=0.30, p=0.70) ==")
for (P, q), rs in sorted(GI.items()):
    if q != 0.30:
        continue
    l2 = med([r["lam2_lc"] for r in rs])
    if l2 > 0:
        de = l2 * P * P / (4 * np.pi ** 2)
        t = np.log(de) / np.log(0.70 - PC)
        print(f"  P={P:4d}: lam2*P^2={l2 * P * P:8.3f}  D_eff/D={de:.4f}  "
              f"t_eff={t:.3f}")
print("  (2D conductivity exponent t = 1.2994)")

# ---------------- V4-3 ----------------
print("\n== V4-3 blob shape constant, correlated deep-q: "
      "c = lam2*P^2*sigma_frac^2 (sigma_frac=0.15) ==")
for (P, q), rs in sorted(GC.items()):
    if q < 0.80:
        continue
    l2 = med([r["lam2_lc"] for r in rs])
    if l2 > 0:
        print(f"  P={P:3d} q={q:.2f}: lam2*P^2={l2 * P * P:8.1f}  "
              f"c_shape={l2 * P * P * SIGF ** 2:6.2f}")

# ---------------- figure ----------------
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
for (tag, (col, grid, spr)), mk in zip(res.items(), ["s", "o"]):
    for P in sorted(col):
        xs, ys = col[P]
        ax[0 if "RW" in tag else 1].loglog(xs, np.exp(ys), mk + "-",
                                           label=f"{tag.split()[0]} P={P}")
ax[0].set_xlabel(r"$|x| = |(p-p_c)P^{1/\nu}|$ (iid left branch)")
ax[0].set_ylabel(r"$\lambda_2^{(lc)} P^{d_w}$, $d_w=2.878$")
ax[0].set_title("RW collapse (spread decides)")
ax[0].legend(fontsize=8)
ax[1].set_xlabel(r"$|x|$")
ax[1].set_ylabel(r"$\lambda_2^{(lc)} P^2$")
ax[1].set_title("Euclid collapse")
ax[1].legend(fontsize=8)
for q in [0.80, 0.90, 0.95]:
    Ps, ys = [], []
    for (P, qq), rs in sorted(GC.items()):
        if qq != q:
            continue
        l2 = med([r["lam2_lc"] for r in rs])
        if l2 > 0:
            Ps.append(P)
            ys.append(l2 * P * P * SIGF ** 2)
    if Ps:
        ax[2].plot(Ps, ys, "o-", label=f"q={q:.2f}")
ax[2].set_xlabel("P")
ax[2].set_ylabel(r"$c = \lambda_2 P^2 \sigma_{frac}^2$")
ax[2].set_title("blob shape constant (correlated deep-q)")
ax[2].legend(fontsize=8)
fig.tight_layout()
fig.savefig("v4_analysis.png", dpi=130)
print("\nsaved v4_analysis.png")
