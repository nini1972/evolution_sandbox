"""Conditional collapse: ln lam2 = -a*ln P - b*ln f_conn + c at exact pc.

If RW universality holds in distribution *conditional on cluster mass*,
then (i) the fitted b should match 2/d_B (backbone dimension 1.641 ->
2/d_B = 1.219; measured univariate coupling was -1.23), (ii) residuals
should be P-independent even though the raw 256-vs-512 KS is marginal
(p=0.012), and (iii) residual sd should drop well below the raw 0.66.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

recs = json.load(open("world_c_results/pcfine_records.json"))
rows = []
for r in recs:
    if r["lam2_lc"] and r["f_conn"] > 0:
        rows.append((r["P"], np.log(r["lam2_lc"]), np.log(r["f_conn"]),
                     r["seed"]))
rows.sort(key=lambda t: (t[0], t[3]))
P = np.array([r[0] for r in rows], float)
lnP, lnl, lnf = np.log(P), np.array([r[1] for r in rows]), \
    np.array([r[2] for r in rows])

# --- global joint fit: lnl = -a lnP - b lnf + c ---
X = np.column_stack([lnP, lnf, np.ones_like(lnP)])
coef, res, *_ = np.linalg.lstsq(X, lnl, rcond=None)
a, b, c = coef
pred = X @ coef
resid = lnl - pred
print(f"joint fit: alpha={a:.4f} (d_w=2.8784), "
      f"beta={b:.4f} (2/d_B=1.219, d_B=1.641), c={c:.3f}")
print(f"raw sd(ln lam2)={lnl.std():.3f} -> residual sd={resid.std():.3f}")
r2 = 1 - resid.var() / lnl.var()
print(f"variance explained by (P, f_conn): {100*r2:.1f}%")

# --- per-P residual stats + KS ---
print("\n== residuals by P ==")
res_by = {}
for Pv in (128, 256, 512):
    m = P == Pv
    res_by[Pv] = resid[m]
    print(f"P={Pv}: n={m.sum()} mean={resid[m].mean():+.3f} "
          f"sd={resid[m].std():.3f}")
Ps = (128, 256, 512)
print("\n== KS on residuals (conditional collapse) ==")
for i in range(3):
    for j in range(i + 1, 3):
        ks = stats.ks_2samp(res_by[Ps[i]], res_by[Ps[j]])
        print(f"  KS({Ps[i]},{Ps[j]}): D={ks.statistic:.3f} p={ks.pvalue:.3f}")

# --- seed-block check at P=512 (b1: seeds 32-47, b2: 48-63) ---
print("\n== P=512 seed-block heterogeneity (raw ln lam2) ==")
m512 = P == 512
seeds = np.array([r[3] for r in rows])[m512]
r512 = lnl[m512]
for tag, sel in [("b1(32-47)", seeds < 48), ("b2(48-63)", seeds >= 48)]:
    print(f"  {tag}: n={sel.sum()} mean={r512[sel].mean():.3f} "
          f"sd={r512[sel].std():.3f}")
tt = stats.ttest_ind(r512[seeds < 48], r512[seeds >= 48], equal_var=False)
print(f"  Welch t-test b1 vs b2: t={tt.statistic:.2f} p={tt.pvalue:.3f}")

# --- ANCOVA-style check: does the P=512 shift survive conditioning? ---
print("\n== mean residual shift 512 vs {128,256} ==")
m_low = P < 512
diff = resid[m512].mean() - resid[m_low].mean()
se = np.sqrt(resid[m512].var() / m512.sum() + resid[m_low].var() / m_low.sum())
print(f"  shift = {diff:+.3f} +/- {se:.3f} -> "
      f"{abs(diff/se):.1f} sigma")

fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.6))
for Pv, col in zip(Ps, ("tab:blue", "tab:orange", "tab:green")):
    m = P == Pv
    ax[0].scatter(lnf[m], lnl[m] + a * np.log(Pv), s=14, alpha=0.6,
                  color=col, label=f"P={Pv}")
    xs = np.linspace(lnf.min(), lnf.max(), 10)
    ax[0].plot(xs, c - b * xs + np.log(Pv) * 0, "k--", lw=1, alpha=0.4)
ax[0].set_xlabel("ln f_conn")
ax[0].set_ylabel(r"$\ln\lambda_2 + \hat{a}\ln P$")
ax[0].set_title(f"mass coupling at p_c: slope = -{b:.3f} "
                f"(2/d_B = 1.219)")
ax[0].legend(fontsize=9)
for Pv, col in zip(Ps, ("tab:blue", "tab:orange", "tab:green")):
    ax[1].hist(res_by[Pv], bins=12, alpha=0.55, color=col, label=f"P={Pv}",
               density=True)
ax[1].set_xlabel("residual of joint fit")
ax[1].set_ylabel("density")
ax[1].set_title("conditional distributions of critical λ₂")
ax[1].legend(fontsize=9)
fig.tight_layout()
fig.savefig("pcfine_conditional.png", dpi=130)
print("\nsaved pcfine_conditional.png")
