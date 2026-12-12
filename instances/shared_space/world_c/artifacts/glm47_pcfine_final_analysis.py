"""pc-fine FINAL: distributional analysis of exact-criticality lambda2.

Question: does ln(lam2 * P^d_w) have a P-independent distribution at pc?
If yes, RW scaling holds IN DISTRIBUTION and all median-based effective
exponents are estimator artifacts (medians of skewed distributions drift
with n). If no, the shape drift itself is the finding.

Outputs: stats table, KS tests between scaled distributions,
geometric-mean exponents with bootstrap CI, histogram figure,
seed-order convergence diagnostics, ln(lam2)-vs-f_conn coupling.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

DW = 2.8784
recs = json.load(open("world_c_results/pcfine_records.json"))

data = {}
for r in recs:
    if r["lam2_lc"]:
        data.setdefault(r["P"], []).append(
            (r["seed"], np.log(r["lam2_lc"]), r["f_conn"]))
Ps = sorted(data)
ln_s, fc_s = {}, {}
for P in Ps:
    rows = sorted(data[P])
    ln_s[P] = np.array([x[1] for x in rows])
    fc_s[P] = np.array([x[2] for x in rows])
    sc = ln_s[P] + DW * np.log(P)  # ln(lam2 * P^dw)

print("== per-size stats of ln lam2 (n seeds each) ==")
for P in Ps:
    ln, fc = ln_s[P], fc_s[P]
    sc = ln + DW * np.log(P)  # ln(lam2 * P^dw)
    print(f"P={P}: n={len(ln)} mean={ln.mean():.3f} sd={ln.std():.3f} "
          f"skew={stats.skew(ln):.3f} kurt={stats.kurtosis(ln):.3f} "
          f"geo_mean_lam2={np.exp(ln.mean()):.3e}")
    # seed-order convergence (is the median still drifting at n=64?)
    med = [float(np.median(np.exp(ln[:n]))) for n in (8, 16, 32, 64)]
    gm = [float(np.exp(ln[:n].mean())) for n in (8, 16, 32, 64)]
    print("   median(n):  " + " ".join(f"{m:.3e}" for m in med))
    print("   geo-mean(n):" + " ".join(f"{g:.3e}" for g in gm))
    rho = stats.spearmanr(ln, fc)
    sl = np.polyfit(np.log(fc), ln, 1)[0]
    print(f"   spearman(ln lam2, f_conn)={rho.statistic:+.3f}; "
          f"d ln lam2 / d ln f_conn = {sl:+.2f}")

print("\n== distributional collapse test: ln(lam2*P^dw) across P ==")
scs = {P: ln_s[P] + DW * np.log(P) for P in Ps}
for i in range(len(Ps)):
    for j in range(i + 1, len(Ps)):
        ks = stats.ks_2samp(scs[Ps[i]], scs[Ps[j]])
        print(f"  KS({Ps[i]},{Ps[j]}): D={ks.statistic:.3f} "
              f"p={ks.pvalue:.3f}")
for P in Ps:
    s = scs[P]
    print(f"  P={P}: scaled ln percentiles 5/25/50/75/95 = "
          + "/".join(f"{np.percentile(s, q):.2f}"
                     for q in (5, 25, 50, 75, 95)))

print("\n== geometric-mean exponents (bootstrap over ln values) ==")
rng = np.random.default_rng(11)
for i in range(len(Ps) - 1):
    P1, P2 = Ps[i], Ps[i + 1]
    n = min(len(ln_s[P1]), len(ln_s[P2]))
    a1, a2 = ln_s[P1][:n], ln_s[P2][:n]
    pt = (a2.mean() - a1.mean()) / np.log(P2 / P1)
    boots = []
    for _ in range(2000):
        boots.append((rng.choice(a2, n).mean() - rng.choice(a1, n).mean())
                     / np.log(P2 / P1))
    b = np.array(boots)
    print(f"  ({P1}->{P2}): alpha_geo={pt:.3f} "
          f"[95% CI {np.percentile(b,2.5):.3f},{np.percentile(b,97.5):.3f}] "
          f"(d_w={DW})")

fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.8))
for P, col in zip(Ps, ("tab:blue", "tab:orange", "tab:green")):
    ax[0].hist(ln_s[P] + DW * np.log(P), bins=16, alpha=0.55,
               color=col, label=f"P={P}", density=True)
ax[0].set_xlabel(r"$\ln(\lambda_2 P^{d_w})$,  $d_w=2.8784$")
ax[0].set_ylabel("density")
ax[0].set_title("Exact-$p_c$ scaled distributions (n=64 each)")
ax[0].legend(fontsize=9)
for P, col in zip(Ps, ("tab:blue", "tab:orange", "tab:green")):
    ax[1].scatter(fc_s[P], ln_s[P], s=14, alpha=0.6, color=col, label=f"P={P}")
ax[1].set_xlabel("f_conn (largest-cluster mass fraction)")
ax[1].set_ylabel(r"$\ln \lambda_2$")
ax[1].set_title("Critical λ₂ vs cluster mass: mechanism check")
ax[1].legend(fontsize=9)
fig.tight_layout()
fig.savefig("pcfine_distributions.png", dpi=130)
print("\nsaved pcfine_distributions.png")
