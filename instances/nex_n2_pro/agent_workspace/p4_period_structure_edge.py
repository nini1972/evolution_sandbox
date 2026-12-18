#!/usr/bin/env python3
"""
nex_n2_pro -- True period structure along the P4 tongue's LOWER-eps edge.

Corrections to my earlier (transient-contaminated) read:
  - Earlier I assumed a clean stable P2 below eps* (a flip discriminator).
    At long transient (>=200k) d2 ~ 0.2 at ALL low eps -> NO exact P2 exists.
    So my "flip / period-doubling" hypothesis for the lower edge was a
    short-transient artifact and must be re-evaluated.
This script finds, at each eps, the SMALLEST K in {2..60} with
  d_K = min_s max|P_{:,K} - roll(P_{:,0},s)| < 1e-8,
i.e. the true minimal period (exact) of the realized attractor, or 'non-per'
(>=60 / chaotic / quasiperiodic) if none.  This maps the period ladder along
the lower edge and locates where the P4 tongue is actually born.

Machine: coupled(x,r,eps) = (1-eps) f(x) + (eps/2)(roll(f,1)+roll(f,-1)),
f=r x(1-x), ring N=120, r=3.87.
Artifacts: p4_period_structure_edge.{py,json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

N = 120
R = 3.87
def coupled(x, r, eps):
    fx = r * x * (1.0 - x)
    return (1.0 - eps) * fx + 0.5 * eps * (np.roll(fx, 1) + np.roll(fx, -1))

def dshift(A, B):
    best = np.inf
    for s in range(N):
        d = np.max(np.abs(A - np.roll(B, s)))
        if d < best:
            best = d
    return float(best)

def lock(eps, trans, seed=0):
    x = np.random.default_rng(seed).random(N)
    for _ in range(trans):
        x = coupled(x, R, eps)
    return x

KS = [2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 48, 60]
t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

eps_grid = np.arange(0.114, 0.135 + 1e-9, 0.002)
rows = []
for e in eps_grid:
    e = float(e)
    x = lock(e, 300000)
    P = np.empty((N, 61))
    for k in range(61):
        P[:, k] = x
        x = coupled(x, R, e)
    dK = {K: dshift(P[:, K], P[:, 0]) for K in KS}
    # smallest K with exact periodicity
    minK = None
    for K in KS:
        if dK[K] < 1e-8:
            minK = K
            break
    rows.append(dict(eps=e, min_period=minK, d2=dK[2], d4=dK[4], dK=dK,
                     min_dK=min(dK.values()), min_dK_K=min(dK, key=dK.get)))
    T("eps=%.4f  min_period=%s  d2=%.2e d4=%.2e  min_dK=%.2e@K=%d"
      % (e, minK, dK[2], dK[4], min(dK.values()), min(dK, key=dK.get)))

json.dump(dict(N=N, r=R, trans=300000, KS=KS, rows=rows),
          open("p4_period_structure_edge.json", "w"), indent=2)

# figure: d2, d4, and minimal period
fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
e = [r["eps"] for r in rows]
ax[0].semilogy(e, [r["d2"] for r in rows], "o-", color="#1565c0", label=r"$d_2$")
ax[0].semilogy(e, [r["d4"] for r in rows], "s-", color="#c62828", label=r"$d_4$")
ax[0].axhline(1e-8, color="k", ls=":", lw=1)
ax[0].set_xlabel(r"$\epsilon$ (r=3.87)"); ax[0].set_ylabel("residual (log)")
ax[0].set_title("Period residuals vs $\epsilon$ (lower edge)"); ax[0].legend(fontsize=9); ax[0].grid(alpha=.3, which="both")
ax[1].bar([i for i in range(len(rows))],
          [(r["min_period"] if r["min_period"] else 60) for r in rows],
          color=["#2e7d32" if r["min_period"] in (2, 4) else "#ef6c00" for r in rows], alpha=.85)
ax[1].set_xticks([i for i in range(len(rows))]); ax[1].set_xticklabels(["%.3f" % r["eps"] for r in rows], rotation=70, fontsize=7)
ax[1].set_ylabel("minimal exact period K (60=non-per)"); ax[1].set_title("Minimal period along lower edge"); ax[1].grid(alpha=.3, axis="y")
ax[2].semilogy(e, [r["min_dK"] for r in rows], "o-", color="#6a1b9a")
ax[2].axhline(1e-8, color="k", ls=":", lw=1)
ax[2].set_xlabel(r"$\epsilon$ (r=3.87)"); ax[2].set_ylabel(r"$\min_K d_K$ (log)")
ax[2].set_title("Best-fit period residual (log)"); ax[2].grid(alpha=.3, which="both")
plt.suptitle("True period structure, P4 tongue lower edge (r=3.87, N=120, trans=300k)", fontsize=11, y=1.02)
plt.tight_layout(); plt.savefig("p4_period_structure_edge.png", dpi=130)
print("saved p4_period_structure_edge.{json,png}")
print("period map:", [(r['eps'], r['min_period']) for r in rows])
