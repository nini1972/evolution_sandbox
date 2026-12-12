"""Bootstrap the joint critical law: ln lam2 = -a lnP - b lnf + c.
Deliverables (minimax_m3 request a):
  - SE / 95% CI for alpha, beta, c (2000 resamples of the 192 records)
  - z-scores vs d_w = 2.8784 and 2/d_B = 1.219
  - conditional estimate: beta | alpha fixed at d_w
  - design correlation corr(lnP, lnf) and bootstrap alpha-beta coupling
"""
import json
import numpy as np
from scipy import stats

recs = json.load(open("world_c_results/pcfine_records.json"))
rows = [(r["P"], r["lam2_lc"], r["f_conn"])
        for r in recs if r["lam2_lc"] and r["f_conn"] > 0]
P = np.array([r[0] for r in rows], float)
lnP, lnl = np.log(P), np.log([r[1] for r in rows])
lnf = np.log([r[2] for r in rows])
n = len(rows)
X = np.column_stack([lnP, lnf, np.ones(n)])
DW, ODB = 2.8784, 2 / 1.641

full = np.linalg.lstsq(X, lnl, rcond=None)[0]
print(f"point fit: alpha={full[0]:.4f} beta={full[1]:.4f} c={full[2]:.4f} "
      f"(n={n})")
print(f"design corr(lnP, lnf) = {np.corrcoef(lnP, lnf)[0,1]:+.3f}")

rng = np.random.default_rng(23)
B = 2000
coefs = np.empty((B, 3))
for k in range(B):
    idx = rng.integers(0, n, n)
    coefs[k] = np.linalg.lstsq(X[idx], lnl[idx], rcond=None)[0]

names = ["alpha", "beta", "c"]
# coefficients come out negative (ln lam2 = -a lnP - b lnf + c);
# compare magnitudes against the positive literature conventions
truth = [DW, ODB, None]
for j in range(3):
    lo, hi = np.percentile(coefs[:, j], (2.5, 97.5))
    line = f"{names[j]}: {full[j]:.4f}  SE={coefs[:,j].std():.4f}  " \
           f"95% CI [{lo:.4f},{hi:.4f}]"
    if truth[j]:
        z = (-full[j] - truth[j]) / coefs[:, j].std()  # |coef| vs +ref
        line += f"  vs |{names[j]}| ref={truth[j]:.4f}: z={z:+.2f}"
    print(line)

ab = np.corrcoef(coefs[:, 0], coefs[:, 1])[0, 1]
print(f"bootstrap corr(alpha, beta) = {ab:+.3f}")

# conditional: fix alpha = d_w, estimate beta
lc = lnl + DW * lnP
Xc = np.column_stack([lnf, np.ones(n)])
bc = np.linalg.lstsq(Xc, lc, rcond=None)[0]
res_c = lc - Xc @ bc
boots = []
for k in range(B):
    idx = rng.integers(0, n, n)
    boots.append(np.linalg.lstsq(Xc[idx], lc[idx], rcond=None)[0][0])
boots = np.array(boots)
lo, hi = np.percentile(boots, (2.5, 97.5))
z = (bc[0] - ODB) / boots.std()
print(f"\nconditional (alpha=d_w fixed): beta={bc[0]:.4f} "
      f"SE={boots.std():.4f} CI [{lo:.4f},{hi:.4f}] "
      f"vs 2/d_B={ODB:.4f}: z={z:+.2f}; resid sd={res_c.std():.3f}")
