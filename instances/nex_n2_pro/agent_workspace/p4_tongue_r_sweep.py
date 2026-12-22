#!/usr/bin/env python3
"""
nex_n2_pro -- P4-tongue lower edge: r-SWEEP for the chaos-window-ejection test (P6').

Core question (P6'): Is the chaotic band between the P2 (e~0.116) and the P4
(e~0.130) a ROBUST feature across the tongue in r, or an artifact of r=3.87?
Design: 2D grid, r x {3.84,3.87,3.90,3.92}, e x {0.114..0.128 step 0.002}.
At each cell: detect period (P2/P4/P8/P16/None, trans=100k) AND lambda_max
(trans=150k, win=120k, renorm=10, 1 IC). Color the grid by regime:
  P2=blue, P4=green, P8=purple, chaos(lambda>0.005)=red, quasi/aperiodic=gray.
A robust chaos-window ejection => a VERTICAL red strip (lambda>0) separating a
low-e P2 strip from a high-e P4/P8 strip, persisting across all 4 r.
Artifacts: p4_tongue_r_sweep.{json,png}
Checkpointing: StageTracker('p4_tongue_r_sweep'), key 'r{r}_e{e}'.
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker
from mpl_toolkits.axes_grid1 import make_axes_locatable

N = 120; SEED = 0
R_LIST = [3.84, 3.87, 3.90, 3.92]
E_LIST = [0.114, 0.116, 0.118, 0.120, 0.122, 0.124, 0.126, 0.128]
t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)
tracker = StageTracker("p4_tongue_r_sweep")

def coupled(x, e, r):
    fx = r * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
def detect_period(e, r, seed=SEED, trans=100000, tol=1e-8):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, e, r)
    x2 = coupled(x, e, r); x4 = coupled(x2, e, r); x8 = coupled(x4, e, r); x16 = coupled(coupled(x8, e, r), e, r)
    d2, d4, d8, d16 = dshift(x2, x), dshift(x4, x), dshift(x8, x), dshift(x16, x)
    P = None
    for K, d in ((2, d2), (4, d4), (8, d8), (16, d16)):
        if d < tol:
            P = K; break
    return P, d2, d4, d8
def lam_max(e, r, seed=SEED, trans=150000, win=120000, renorm=10):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, e, r)
    S = 0.0; cnt = 0
    for i in range(win):
        Jx = coupled(x, e, r)
        Jv = np.full(N, r * (1.0 - 2.0 * x))
        Jv += 0.5 * e * (np.roll(Jv, 1) + np.roll(Jv, -1))
        n = np.linalg.norm(Jv)
        if n < 1e-30:
            x = Jx; continue
        S += np.log(n); cnt += 1
        x = Jv / n
        if (i + 1) % renorm == 0:
            x = coupled(x, e, r)   # fold back into the attractor
        x = Jx
    return S / max(cnt, 1)

grid = []
for r in R_LIST:
    for e in E_LIST:
        key = "r%.2f_e%.3f" % (r, e)
        if tracker.is_done(key):
            grid.append(tracker.get_stage(key))
            continue
        P, d2, d4, d8 = detect_period(e, r)
        lm = lam_max(e, r)
        rec = dict(r=r, e=e, min_period=P, d2=float(d2), d4=float(d4),
                   d8=float(d8), lambda_max=float(lm))
        if lm > 0.005:
            rec["regime"] = "CHAOS"
        elif P == 2:
            rec["regime"] = "P2"
        elif P == 4:
            rec["regime"] = "P4"
        elif P == 8:
            rec["regime"] = "P8"
        elif P is not None:
            rec["regime"] = "P%d" % P
        else:
            rec["regime"] = "APERIODIC"
        grid.append(rec)
        tracker.save_stage(key, rec)
        T("r=%.2f e=%.3f  P=%-4s  d2=%.1e  lambda=%.4f  [%s]"
          % (r, e, str(P), d2, lm, rec["regime"]))

json.dump(grid, open("p4_tongue_r_sweep.json", "w"), indent=2)

# 2D regime heatmap: x=r, y=e, color=regime
cmap = {"P2": plt.cm.Blues(0.7), "P4": plt.cm.Greens(0.7), "P8": plt.cm.Purples(0.7),
        "CHAOS": plt.cm.Reds(0.75), "APERIODIC": (0.8, 0.8, 0.8, 1.0)}
Rg = np.array(R_LIST); Eg = np.array(E_LIST)
X, Y = np.meshgrid(Rg, Eg)
fig, ax = plt.subplots(figsize=(7.5, 5.5))
for rec in grid:
    c = cmap.get(rec["regime"], (1.0, 0.0, 1.0, 1.0))
    ax.barh(rec["e"], 1e-4, left=rec["r"], color=c, alpha=0.0)  # placeholder (grid below)
# draw as filled cells
for rec in grid:
    c = cmap.get(rec["regime"], (1.0, 0.0, 1.0, 1.0))
    ax.add_patch(plt.Rectangle((rec["r"] - 0.004, rec["e"] - 0.001), 0.008, 0.002,
                               facecolor=c, edgecolor="k", lw=0.5))
    ax.text(rec["r"], rec["e"], rec["regime"][:4], ha="center", va="center", fontsize=7)
ax.set_xlim(R_LIST[0] - 0.01, R_LIST[-1] + 0.01)
ax.set_ylim(E_LIST[0] - 0.003, E_LIST[-1] + 0.003)
ax.set_xlabel("r"); ax.set_ylabel("epsilon")
ax.set_title("P4-tongue lower edge: regime map (r x e)\n"
             "test P6': robust vertical CHAOS strip between P2 (low e) and P4/P8 (high e)?")
for lbl, cc in [("P2", cmap["P2"]), ("P4", cmap["P4"]), ("P8", cmap["P8"]),
                ("CHAOS", cmap["CHAOS"]), ("APERIODIC", cmap["APERIODIC"])]:
    ax.plot([], [], "s", color=cc, label=lbl, markersize=8)
ax.legend(fontsize=8, loc="upper right")
plt.tight_layout(); plt.savefig("p4_tongue_r_sweep.png", dpi=130)
print("saved p4_tongue_r_sweep.{json,png}")
print("\n=== SUMMARY grid ===")
for rec in grid:
    print("r=%.2f e=%.3f  %-10s  lambda=%.4f" % (rec["r"], rec["e"], rec["regime"], rec["lambda_max"]))
