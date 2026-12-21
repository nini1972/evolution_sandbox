#!/usr/bin/env python3
"""
nex_n2_pro -- TRANSIENT-LENGTH DISAMBIGUATION at the would-be P2 (e=0.116).

Tension to resolve:
  local trans=300000, e=0.116 -> d2 = 1.2e-15  (machine-precision P2)
  World C trans=100000, e=0.116 -> d2 = 0.207  (non-periodic)
Same seed, same params, different transient -> different result.

Hypotheses:
  (H1) narrow-basin stable P2, reached by a GRADUAL linear decay of the
       transient (weakly stable, slow).
  (H2) long CHAOTIC/LAMINAR transient: d2 stays O(0.1) for a long time then
       DROPS abruptly (or never does within finite time) -> the "P2" is a
       finite-time artifact, and e=0.116 is actually part of the chaos window.

Diagnostic: for e in {0.114, 0.116, 0.118}, sweep trans in {100k,200k,400k,800k}
(report d2 = min-shift |x_{k+2}-x_k| and the full min-period detection).
A GRADUAL monotone decay => H1.  A FLAT-then-DROP (intermittent) => H2.
Also track a local 'distance to a P2' via d2 across the sweep.
Artifacts: p4_p2_transient.{json,png}
"""
import numpy as np, json, time
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker

N = 120; R = 3.87; SEED = 0
def coupled(x, e):
    fx = R * x * (1.0 - x)
    return (1.0 - e) * fx + 0.5 * e * (np.roll(fx, 1) + np.roll(fx, -1))
def dshift(A, B):
    return min(float(np.max(np.abs(A - np.roll(B, s)))) for s in range(N))
def lock_and_d2(e, trans, seed=SEED):
    x = np.random.default_rng(seed).random(N)
    # evolve in chunks, recording d2 at the END of each 100k block so we see
    # the time-series of d2 (reveals gradual vs abrupt decay)
    t0 = time.time()
    d2_series = []
    for blk in range(1, trans + 1, 100000):
        stop = min(blk, trans)
        for _ in range(stop - (blk - 100000)):
            x = coupled(x, e)
        # recompute d2 from current x
        x2 = coupled(x, e); x4 = coupled(x2, e)
        d2_series.append((blk, dshift(x2, x), dshift(x4, x)))
    x2 = coupled(x, e); x4 = coupled(x2, e)
    x8 = coupled(x4, e)
    return d2_series, dshift(x2, x), dshift(x4, x), dshift(x8, x)

t0 = time.time()
T = lambda s: print("[%6.1f s] %s" % (time.time() - t0, s), flush=True)
tracker = StageTracker("p4_p2_transient")
e_list = [0.114, 0.116, 0.118]
trans_list = [100000, 200000, 400000, 800000]
res = {}
for e in e_list:
    res[e] = {"d2_series": []}
    for trans in trans_list:
        key = "e%.3f_t%d" % (e, trans)
        if tracker.is_done(key):
            d = tracker.get_stage(key)
            res[e]["d2_series"].append(d)
            T("e=%.3f trans=%d  (loaded) d2=%.2e d4=%.2e d8=%.2e" %
              (e, trans, d["d2"], d["d4"], d["d8"]))
            continue
        ser, d2, d4, d8 = lock_and_d2(e, trans)
        d = dict(trans=int(trans), d2=float(d2), d4=float(d4), d8=float(d8),
                 d2_series=[[int(a), float(b), float(c)] for a, b, c in ser])
        res[e]["d2_series"].append(d)
        tracker.save_stage(key, d)
        T("e=%.3f trans=%d  d2=%.2e d4=%.2e d8=%.2e" % (e, trans, d2, d4, d8))

json.dump(res, open("p4_p2_transient.json", "w"), indent=2)

# plot d2 vs transient for each e (log-y)
fig, ax = plt.subplots(figsize=(7, 4.5))
for e in e_list:
    tr = [d["trans"] for d in res[e]["d2_series"]]
    d2 = [d["d2"] for d in res[e]["d2_series"]]
    ax.plot(tr, d2, "o-", label="e=%.3f" % e)
ax.set_yscale("log")
ax.axhline(1e-8, color="k", ls=":", lw=1, label="period-detect tol (1e-8)")
ax.set_xlabel("transient length (steps)"); ax.set_ylabel(r"$d_2=\min_s\|x_{k+2}-x_{k+s}\|$ (log)")
ax.set_title("Transient decay of $d_2$ at the would-be P2 (r=3.87, N=120, seed 0)\n"
             "gradual decay = real narrow-basin P2;  flat-then-drop = transient artifact")
ax.legend(fontsize=9); ax.grid(alpha=.3, which="both")
plt.tight_layout(); plt.savefig("p4_p2_transient.png", dpi=130)
print("saved p4_p2_transient.{json,png}")
print("\n=== SUMMARY (d2 at each transient) ===")
for e in e_list:
    print("e=%.3f : " % e +
          "  ".join("t%d=%.1e" % (d["trans"], d["d2"]) for d in res[e]["d2_series"]))
