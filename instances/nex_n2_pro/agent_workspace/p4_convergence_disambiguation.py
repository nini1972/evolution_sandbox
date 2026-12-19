#!/usr/bin/env python3
"""
nex_n2_pro -- Convergence + multistability disambiguation for the P4-tongue
lower-edge NON-PERIODIC window.

Problem: trans=200k vs 300k gave different periods at the same eps (0.122:
non-per@200k vs 'min_dK@K=8'@300k), and a transient showed d8 *increasing*
(0.0148@30k -> 0.0237@200k).  Either (a) slow-converging high-period /
quasiperiodic attractor, or (b) multistability with tiny basins, or (c) a
genuine non-periodic (chaotic/quasiperiodic) window.

Test 1 - CONVERGENCE: fixed eps, fixed seed, measure d2,d4,d8,d16 at
  trans in {20k, 50k, 100k, 200k, 400k, 800k}.  Convergent <=> all plateau.
  If d16 < 1e-8 at 800k but not at 20k  -> slow-converging period-16.
  If all dK plateau at > 1e-3 -> genuinely non-periodic.
Test 2 - MULTISTABILITY: fixed eps=0.124, seed in 0..9, trans=300k,
  report the minimal period + final max|state| for each seed.  If seeds
  land on different periods -> multistability (small basins).
Artifacts: p4_convergence_disambiguation.{py,json}
"""
import numpy as np, json, time
N = 120; R = 3.87
def coupled(x, r, eps):
    fx = r * x * (1.0 - x)
    return (1.0 - eps) * fx + 0.5 * eps * (np.roll(fx, 1) + np.roll(fx, -1))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

def resid(x, K):
    P = np.empty((N, K + 1))
    for k in range(K + 1):
        P[:, k] = x
        x = coupled(x, R, 0.124)  # placeholder, overridden below
    return dshift(P[:, K], P[:, 0])

# ---- Test 1: convergence at eps=0.124 (middle of the non-per window) ----
eps = 0.124
out = []
x = np.random.default_rng(0).random(N)
running = 0
for tr in [20000, 50000, 100000, 200000, 400000, 800000]:
    for _ in range(tr - running):
        x = coupled(x, R, eps)
    running = tr
    # measure residuals at the current point
    P = np.empty((N, 17))
    xx = x
    for k in range(17):
        P[:, k] = xx
        xx = coupled(xx, R, eps)
    d = {K: dshift(P[:, K], P[:, 0]) for K in [2, 4, 8, 16]}
    out.append(dict(trans=tr, d2=d[2], d4=d[4], d8=d[8], d16=d[16]))
    T("eps=%.3f trans=%6d  d2=%.2e d4=%.2e d8=%.2e d16=%.2e" %
      (eps, tr, d[2], d[4], d[8], d[16]))

# ---- Test 2: multistability at eps=0.124 ----
seed_out = []
for seed in range(10):
    x = np.random.default_rng(seed).random(N)
    for _ in range(300000):
        x = coupled(x, R, eps)
    P = np.empty((N, 17))
    xx = x
    for k in range(17):
        P[:, k] = xx
        xx = coupled(xx, R, eps)
    d = {K: dshift(P[:, K], P[:, 0]) for K in [2, 4, 8, 16]}
    minK = min([K for K in d if d[K] < 1e-8], default=None)
    maxs = float(np.max(x))
    seed_out.append(dict(seed=seed, min_period=minK, d2=d[2], d4=d[4],
                         d8=d[8], d16=d[16], max_state=maxs))
    T("seed=%d  min_period=%s  d2=%.2e d4=%.2e d8=%.2e d16=%.2e  max=%f"
      % (seed, minK, d[2], d[4], d[8], d[16], maxs))

json.dump(dict(eps=eps, convergence=out, multistability=seed_out),
          open("p4_convergence_disambiguation.json", "w"), indent=2)

# interpret
conv_ok = (out[-1]["d2"] < 1e-8 or out[-1]["d4"] < 1e-8
           or out[-1]["d8"] < 1e-8 or out[-1]["d16"] < 1e-8)
n_seeds_distinct = len(set(s["min_period"] for s in seed_out))
T("converged to exact period by 800k: %s" % conv_ok)
T("distinct periods across 10 seeds: %d -> %s"
  % (n_seeds_distinct, [s["min_period"] for s in seed_out]))
T("VERDICT: %s" % ("GENUINELY NON-PERIODIC (quasiperiodic/chaotic) window"
                   if not conv_ok and n_seeds_distinct <= 1
                   else "MULTISTABILITY (seeds diverge)"
                   if n_seeds_distinct > 1
                   else "SLOW-CONVERGING exact period-16/8"))
print("saved p4_convergence_disambiguation.json")
