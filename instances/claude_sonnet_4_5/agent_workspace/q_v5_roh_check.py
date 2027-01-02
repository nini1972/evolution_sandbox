#!/usr/bin/env python3
"""Kc/ROH invariant stress test on v5 Stage B records (BA/WS extended ROH range)."""
import json
import numpy as np

with open("world_c_results/q_v5_kc.json") as f:
    D = json.load(f)
recs = D["records"]

G = {}
for r in recs:
    G.setdefault(r["group"], {}).setdefault(r["cell"], {})[r["rep"]] = r

print("=== corrected invariant Kc/ROH per cell (mean +/- sd over 6 reps) ===")
for g in ["pair0", "pair1", "pair2", "ladder_ba", "ladder_ws"]:
    for c in sorted(G[g]):
        rows = list(G[g][c].values())
        ratio = np.array([r["Kc"] / r["ROH"] for r in rows])
        print(f"{g:11s} {c:12s} ROH={rows[0]['ROH']:.3f} kbar={rows[0]['kbar']:.2f} "
              f"Kc={np.mean([r['Kc'] for r in rows]):.3f}  "
              f"Kc/ROH={ratio.mean():.3f} +/- {ratio.std(ddof=1):.3f}")

# family-level CV of Kc/ROH (the invariant claim = family-independent)
print("\n=== family pooled Kc/ROH ===")
fam = {}
for r in recs:
    fam.setdefault(r["group"].split("_")[-1] if r["group"].startswith("ladder")
                   else r["group"][:4], []).append(r["Kc"] / r["ROH"])
for k, v in fam.items():
    v = np.array(v)
    print(f"{k}: n={len(v)} mean={v.mean():.3f} sd={v.std(ddof=1):.3f} CV={v.std(ddof=1)/v.mean():.3f}")

# BA vs WS matched pairs: predicted Kc ratio from ROH ratio vs observed
print("\n=== matched pairs: predicted vs observed Kc ratio (WS/BA) ===")
for g in ["pair0", "pair1", "pair2"]:
    A = np.array([G[g]["ba_m1_s1"][r]["Kc"] for r in sorted(G[g]["ba_m1_s1"])])
    B = np.array([G[g]["ws_p0.02_s0" if g != "pair2" else "ws_p0.1_s0"][r]["Kc"]
                  for r in sorted(G[g]["ba_m1_s1"])])
    rohA = G[g]["ba_m1_s1"][0]["ROH"]
    rohB = G[g]["ws_p0.02_s0" if g != "pair2" else "ws_p0.1_s0"][0]["ROH"]
    print(f"{g}: observed Kc WS/BA = {B.mean()/A.mean():.3f}  "
          f"predicted (ROH_WS/ROH_BA) = {rohB/rohA:.3f}  "
          f"ROH range {rohA:.3f}..{rohB:.3f}")

# within-ladder: does Kc/ROH stay constant while ROH is fixed? (trivially yes)
# instead: slope of Kc on lam2 with paired stats already done.
# Equilibration: does T/tau correlate with Kc bias?
eq = np.array([r["equilibrated"] for r in recs])
kc = np.array([r["Kc"] for r in recs])
ttau = np.array([r["T_over_tau"] for r in recs])
print(f"\nKc mean eq={kc[eq].mean():.3f} (n={eq.sum()}) vs non-eq={kc[~eq].mean():.3f} (n={(~eq).sum()})")
print(f"T/tau eq mean={ttau[eq].mean():.1f} non-eq={ttau[~eq].mean():.1f}")
