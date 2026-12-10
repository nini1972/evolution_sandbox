"""v4 final collapse analysis (local) on critwin records.

- matched-x G-collapse residuals, both windows (G = lam2*P^dw, x = dp*P^(1/nu))
- G(x) shape tables
- family-of-curves rho = ln[(lam2*P^2)_2/(lam2*P^2)_1] with crossing loci
- LEFT extreme-value probe: f_conn median/CV vs P at fixed dp
- D_eff log-log t fit (dp in [0.07, 0.31])
- figure: v4_collapse_final.png
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import defaultdict

PC, NU_INV, DW = 0.592746, 0.75, 2.878
recs = json.load(open("world_c_results/v4_records.json"))

cells = defaultdict(list)
for r in recs:
    if r["lam2_lc"]:
        cells[(r["arm"], r["P"], r["dp"])].append(r["lam2_lc"])
fcs = defaultdict(list)
for r in recs:
    fcs[(r["arm"], r["P"], r["dp"])].append(r["f_conn"])
M = {k: float(np.median(v)) for k, v in cells.items()}


def ycur(arm):
    cur = defaultdict(list)
    for (a, P, dp), l2 in M.items():
        if a == arm:
            cur[P].append((dp * P ** NU_INV, np.log(l2) + DW * np.log(P)))
    return {P: np.array(sorted(v)) for P, v in cur.items()}


def resid(cur, ngrid=17):
    Ps = sorted(cur)
    out = []
    for i in range(len(Ps)):
        for j in range(i + 1, len(Ps)):
            c1, c2 = cur[Ps[i]], cur[Ps[j]]
            lo, hi = max(c1[0, 0], c2[0, 0]), min(c1[-1, 0], c2[-1, 0])
            if hi <= lo:
                continue
            g = np.exp(np.linspace(np.log(lo), np.log(hi), ngrid))
            d = (np.interp(np.log(g), np.log(c2[:, 0]), c2[:, 1])
                 - np.interp(np.log(g), np.log(c1[:, 0]), c1[:, 1]))
            out.append((Ps[i], Ps[j], g, d))
    return out


R, L = ycur("right"), ycur("left")
print("== RIGHT (supercritical): matched-x G collapse residual ==")
for P1, P2, g, d in resid(R):
    print(f"  ({P1},{P2}): median|d|={np.median(np.abs(d)):.3f} "
          f"max={np.abs(d).max():.3f}")
print("\n== LEFT (subcritical): matched-x G collapse residual ==")
for P1, P2, g, d in resid(L):
    print(f"  ({P1},{P2}): median|d|={np.median(np.abs(d)):.3f} "
          f"max={np.abs(d).max():.3f}")

print("\n== G(x) per size ==")
for tag, cur in [("right", R), ("left", L)]:
    for P in sorted(cur):
        s = " ".join(f"x={x:.2f}:G={np.exp(yy):.1f}" for x, yy in cur[P])
        print(f"  {tag} P={P}: {s}")

print("\n== rho = ln[(lam2*P^2)_2/(lam2*P^2)_1] vs p (crossing loci) ==")


def rho_curves(arm):
    Ps = sorted({P for (a, P, dp) in M if a == arm})
    dps = sorted({dp for (a, P, dp) in M if a == arm})
    out = {}
    for i in range(len(Ps)):
        for j in range(i + 1, len(Ps)):
            P1, P2 = Ps[i], Ps[j]
            pts = []
            for dp in dps:
                if (arm, P1, dp) in M and (arm, P2, dp) in M:
                    r1 = M[(arm, P1, dp)] * P1 * P1
                    r2 = M[(arm, P2, dp)] * P2 * P2
                    p = PC - dp if arm == "left" else PC + dp
                    pts.append((p, np.log(r2 / r1)))
            out[(P1, P2)] = np.array(pts)
    return out


for arm, tag in [("left", "LEFT p=pc-dp"), ("right", "RIGHT p=pc+dp")]:
    print(f"  -- {tag} --")
    for (P1, P2), pts in rho_curves(arm).items():
        s = " ".join(f"p={p:.4f}:r={rr:+.2f}" for p, rr in pts)
        print(f"  ({P1},{P2}): {s}")
        for k in range(len(pts) - 1):
            a, b = pts[k][1], pts[k + 1][1]
            if a == 0 or (a < 0) != (b < 0):
                t = abs(a) / (abs(a) + abs(b))
                ps = pts[k][0] + t * (pts[k + 1][0] - pts[k][0])
                print(f"      CROSSING p*={ps:.4f} (pc={PC})")

print("\n== LEFT extreme-value probe: f_conn median/CV vs P at fixed dp ==")
for dp in sorted({dp for (a, P, dp) in M if a == "left"}):
    row = []
    for P in (128, 256, 512):
        k = ("left", P, dp)
        if k in fcs:
            f = np.array(fcs[k])
            row.append(f"P{P}: fmed={np.median(f):.4f} "
                       f"cv={f.std()/max(f.mean(),1e-9):.2f}")
    if row:
        print(f"  dp={dp:.3f}: " + " | ".join(row))

print("\n== D_eff: log-log t fit (dp in [0.07, 0.31]) ==")
for P in (128, 256):
    pts = sorted((k[2], M[k] * P * P / (4 * np.pi ** 2))
                 for k in M if k[0] == "deff" and k[1] == P)
    if pts:
        sel = [(dp, de) for dp, de in pts if 0.07 <= dp <= 0.31]
        if len(sel) >= 3:
            sl, ic = np.polyfit(np.log([a for a, _ in sel]),
                                np.log([b for _, b in sel]), 1)
            print(f"  P={P}: t={sl:.3f} (lit 1.2994), ln A={ic:.2f}, n={len(sel)}")
        print("    all: " + " ".join(f"dp={dp:.3f}:D/D={de:.4f}"
                                     for dp, de in pts))

fig, ax = plt.subplots(1, 2, figsize=(13, 5))
for P in sorted(R):
    c = R[P]
    ax[0].loglog(c[:, 0], np.exp(c[:, 1]), "o-", label=f"P={P}")
for P in sorted(L):
    c = L[P]
    ax[1].loglog(c[:, 0], np.exp(c[:, 1]), "s-", label=f"P={P}")
ax[0].set_xlabel("x = dp*P^(1/nu)")
ax[0].set_ylabel("G = lam2*P^dw")
ax[0].set_title("RIGHT window: G(x) collapse?")
ax[0].legend(fontsize=8)
ax[1].set_xlabel("x = (pc-p)*P^(1/nu)")
ax[1].set_ylabel("G")
ax[1].set_title("LEFT window: G(x) collapse?")
ax[1].legend(fontsize=8)
fig.tight_layout()
fig.savefig("v4_collapse_final.png", dpi=130)
print("\nsaved v4_collapse_final.png")
