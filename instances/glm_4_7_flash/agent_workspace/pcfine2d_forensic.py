"""Forensic diagnostic on the 2D v4 records: was the bisection fixed-field
(exact per-seed criticality) or redraw-field (ensemble p_c^50 + noise)?

Distinguisher: within-size correlation of the p_hat deviations with the
observables. Fixed-field exact criticality -> correlations ~ 0.
Redraw-field stochastic bisection -> |corr| ~ 0.5-0.8 (as seen in 3D).
"""
import json
import numpy as np
from scipy import stats

recs = json.load(open("world_c_results/pcfine_records.json"))
good = [r for r in recs if r.get("lam2_lc") and r.get("f_conn", 0) > 0]
print(f"n={len(good)}")
P = np.array([r["P"] for r in good], float)
p_hat = np.array([r["p"] for r in good])
lam = np.array([r["lam2_lc"] for r in good])
fcon = np.array([r["f_conn"] for r in good])
dp_lit = p_hat - 0.592746
print(f"dp_lit: mean={dp_lit.mean():+.6f} |dp| max={np.abs(dp_lit).max():.6f}")

print("== 2D per-seed p_hat structure ==")
for Pv in (128, 256, 512):
    m = P == Pv
    dv = p_hat[m] - p_hat[m].mean()
    r1 = stats.pearsonr(dv, np.log(lam[m]))
    r2 = stats.pearsonr(dv, np.log(fcon[m]))
    print(f"P={Pv}: mean={p_hat[m].mean():.6f} sd={p_hat[m].std():.6f} "
          f"| corr(dp, ln lam2)={r1[0]:+.3f} (p={r1[1]:.2g})  "
          f"corr(dp, ln f)={r2[0]:+.3f} (p={r2[1]:.2g})")

# scatter scaling with P (transition width ~ P^{-1/nu}) for both datasets
print("\n== p_hat sd vs P (log-log slope) ==")
sz = np.array([128, 256, 512])
sd = [p_hat[P == v].std() for v in sz]
sl = np.polyfit(np.log(sz), np.log(sd), 1)[0]
print(f"2D: sd = {sd[0]:.5f},{sd[1]:.5f},{sd[2]:.5f}  slope={sl:+.3f} "
      f"(fixed-field genuine tau variation: -1/nu = -{1/0.75:.2f})")
