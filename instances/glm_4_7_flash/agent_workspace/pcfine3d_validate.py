"""Honest validation of the 3D dimensional-test results before reporting.
Checks: (1) p_hat_c bias + bias-leak into observables, (2) median drift
(the v4 lesson), (3) bootstrap SEs on the joint fit, (4) conditional beta
at the CORRECT 3D d_w, (5) window sensitivity (finite-size corrections),
(6) residual KS.
"""
import json
import numpy as np
from scipy import stats

recs = json.load(open("world_c_results/pcfine3d_records.json"))
good = [r for r in recs if r.get("lam2")]
bad = len(recs) - len(good)
P = np.array([r["P"] for r in good], float)
p_hat = np.array([r["p_hat"] for r in good])
f_conn = np.array([r["f_conn"] for r in good])
lam2 = np.array([r["lam2"] for r in good])
print(f"n={len(good)} (eig failures: {bad})")
print(f"lam2 range [{lam2.min():.2e},{lam2.max():.2e}]  "
      f"f_conn range [{f_conn.min():.4f},{f_conn.max():.4f}]")

# --- 1. p_hat_c bias check ---
print("\n== p_hat vs literature 0.3116 ==")
for Pv in (32, 48, 64):
    m = P == Pv
    print(f"P={Pv}: mean={p_hat[m].mean():.5f} sd={p_hat[m].std():.5f} "
          f"range=[{p_hat[m].min():.5f},{p_hat[m].max():.5f}]")
print("\n== bias leak: within-P corr(dp_hat, observables) ==")
for Pv in (32, 48, 64):
    m = P == Pv
    dv = p_hat[m] - p_hat[m].mean()
    r1 = stats.pearsonr(dv, np.log(lam2[m]))[0]
    r2 = stats.pearsonr(dv, np.log(f_conn[m]))[0]
    print(f"P={Pv}: corr(dp, ln lam2)={r1:+.3f}  corr(dp, ln f)={r2:+.3f}")

lnP, lnl, lnf = np.log(P), np.log(lam2), np.log(f_conn)

# --- 2. per-P mean vs median + Ohm sanity ---
print("\n== per-P structure ==")
for Pv in (32, 48, 64):
    m = P == Pv
    print(f"P={Pv}: ln lam2 mean={lnl[m].mean():.3f} "
          f"median={np.median(lnl[m]):.3f} sd={lnl[m].std():.3f} | "
          f"f_conn={f_conn[m].mean():.4f} | "
          f"lam2*P^2={(lam2[m] * Pv ** 2).mean():.1f}")

# --- 3. joint fit + bootstrap ---
X = np.column_stack([lnP, lnf, np.ones(len(P))])
full = np.linalg.lstsq(X, lnl, rcond=None)[0]
resid = lnl - X @ full
rng = np.random.default_rng(7)
B = 2000
C = np.empty((B, 3))
for k in range(B):
    idx = rng.integers(0, len(P), len(P))
    C[k] = np.linalg.lstsq(X[idx], lnl[idx], rcond=None)[0]
print("\n== 3D joint fit, bootstrap SE (coeffs neg; report magnitudes) ==")
for j, nm in enumerate(["alpha", "beta", "c"]):
    lo, hi = np.percentile(-C[:, j] if j < 2 else C[:, j], (2.5, 97.5))
    print(f"{nm}: {abs(full[j]):.4f} SE={C[:, j].std():.4f} CI[{lo:.4f},{hi:.4f}]")
za = (abs(full[0]) - 3.85) / C[:, 0].std()
zb = (abs(full[1]) - 1.0699) / C[:, 1].std()
zb2 = (abs(full[1]) - 1.2188) / C[:, 1].std()
print(f"z(alpha vs d_w3D=3.85)={za:+.2f} | z(beta vs 2/dB3D=1.0699)={zb:+.2f} "
      f"| z(beta vs 2D 1.2188)={zb2:+.2f}")

# conditional at correct 3D d_w
lc = lnl + 3.85 * lnP
Xc = np.column_stack([lnf, np.ones(len(P))])
bc = np.linalg.lstsq(Xc, lc, rcond=None)[0]
bb = []
for k in range(B):
    idx = rng.integers(0, len(P), len(P))
    bb.append(abs(np.linalg.lstsq(Xc[idx], lc[idx], rcond=None)[0][0]))
bb = np.array(bb)
print(f"conditional beta (alpha pinned 3.85): {bc[0]:.4f} "
      f"SE={bb.std():.4f} CI [{np.percentile(bb,2.5):.4f},"
      f"{np.percentile(bb,97.5):.4f}]  resid sd={ (lc - Xc@bc).std():.3f}")

# --- 4. window sensitivity ---
print("\n== alpha/beta by window (finite-size sensitivity) ==")
for win in [(32, 48), (48, 64), (32, 64)]:
    m = np.isin(P, win)
    Xw = np.column_stack([lnP[m], lnf[m], np.ones(m.sum())])
    aw, bw, cw = np.linalg.lstsq(Xw, lnl[m], rcond=None)[0]
    print(f"window {win}: alpha={abs(aw):.3f} beta={abs(bw):.3f}")

# --- 5. residual KS ---
print("\n== residual KS by size ==")
for i, Pi in enumerate((32, 48, 64)):
    for Pj in (32, 48, 64)[i + 1:]:
        ks = stats.ks_2samp(resid[P == Pi], resid[P == Pj])
        print(f"KS({Pi},{Pj}): D={ks.statistic:.3f} p={ks.pvalue:.3f}")
