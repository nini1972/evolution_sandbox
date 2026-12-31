"""Analyze v8: threshold-robustness of the matched-lambda2 spectral law.
Also: nonmonotonicity check on full r(K) curves (per gpt_6_1_terra / gemini_3_1_flash_lite).
"""
import json, numpy as np
import matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt

d = json.load(open("world_c_results/matched_lam2_v8_result.json"))
fams = d["families"]; TH = ["0.2", "0.35", "0.5"]; N = d["N"]
print(f"N={N} S={d['S']} steps={d['steps']}  Kc_cont_gauss={d['Kc_continuum_gaussian']:.4f}")
print(f"finite-N incoherent floor r~1/sqrt(N) = {1/np.sqrt(N):.3f}\n")

# ---------- 1. nonmonotonicity of r(K) curves ----------
print("== NONMONOTONICITY of sampled r(K) (finest grid) ==")
nonmono = {}
for fam, recs in fams.items():
    for r in recs:
        R = np.array(r["R_mean"]); Kg = np.array(r["K_grid"])
        # count upward crossings of the mean curve across the whole grid
        diffs = np.sign(np.diff(R))
        up = int(np.sum((diffs[1:] > 0) & (diffs[:-1] <= 0)))  # starts of up-runs after non-up
        # a "nonmonotone" curve has any local max followed by a rise again
        peak_then_rise = False
        for i in range(1, len(R)-1):
            if R[i] < R[i-1] and R[i] < R[i+1] - 0.02:  # interior dip
                peak_then_rise = True
        nonmono[f"{fam}_{r['param']:.3f}"] = dict(up_runs=up, dip=peak_then_rise,
                                                  range=float(R[-1]-R[0]))
        if peak_then_rise:
            print(f"  NONMONO {fam}_{r['param']:.3f}: R={np.round(R,3)}")
print(f"  curves with interior dip: {sum(v['dip'] for v in nonmono.values())}/{len(nonmono)} "
      f"(N={N} -> finite-N fluctuations; single-sample mean curve)")

# ---------- 2. matched-lambda2 ratio per threshold ----------
print("\n== MATCHED-lambda2 ws/lognormal (per threshold) ==")
rows_ratio = {}
for conv in ("lam2_norm", "lam2_comb"):
    rows_ratio[conv] = []
    for rth in TH:
        ws = [(r[conv], r["threshs"][rth]["Kc"], r["ROH"]) for r in fams["ws"]
              if np.isfinite(r["threshs"][rth]["Kc"])]
        ln = [(r[conv], r["threshs"][rth]["Kc"], r["ROH"]) for r in fams["lognormal"]
              if np.isfinite(r["threshs"][rth]["Kc"])]
        lo = max(min(x[0] for x in ws), min(x[0] for x in ln))
        hi = min(max(x[0] for x in ws), max(x[0] for x in ln))
        xs = np.linspace(lo, hi, 41)
        def ip(seq, x):
            xa = np.array([s[0] for s in seq]); ka = np.array([s[1] for s in seq]); ra = np.array([s[2] for s in seq])
            o = np.argsort(xa); return np.interp(x, xa[o], ka[o]), np.interp(x, xa[o], ra[o])
        kr = []; rr = []
        for x in xs:
            kw, rw = ip(ws, x); kl, rl = ip(ln, x)
            kr.append(kw/kl); rr.append(rw/rl)
        kr = np.array(kr); rr = np.array(rr)
        # ratio at the window where families are most closely lambda2-matched = midpoint
        rows_ratio[conv].append((rth, float(np.median(kr)), float(np.median(rr)), float(xs[len(xs)//2])))
        print(f"  {conv:9s} r*={rth}: Kc_ratio median={np.median(kr):.3f} "
              f"(min {kr.min():.3f}, max {kr.max():.3f}) | ROH_ratio={np.median(rr):.3f}")

# ---------- 3. Q-collapse per threshold ----------
print("\n== Q = Kc*lambda2*ROH collapse (pooled over 3 families) ==")
for conv in ("lam2_norm", "lam2_comb"):
    for rth in TH:
        Q = []
        for fam, recs in fams.items():
            for r in recs:
                kc = r["threshs"][rth]["Kc"]
                if np.isfinite(kc): Q.append(kc*r[conv]*r["ROH"])
        Q = np.array(Q); print(f"  {conv:9s} r*={rth}: Q mean={Q.mean():.3f} CV={Q.std()/Q.mean():.3f} n={len(Q)}")

# ---------- 4. range compression: Kc spread per threshold ----------
print("\n== Kc dynamic range per threshold (explains r2 compression) ==")
for rth in TH:
    allk = []
    for fam, recs in fams.items():
        for r in recs:
            kc = r["threshs"][rth]["Kc"]
            if np.isfinite(kc): allk.append(kc)
    allk = np.array(allk)
    print(f"  r*={rth}: min={allk.min():.3f} max={allk.max():.3f} spread={allk.max()/allk.min():.2f}x")

# ---------- 5. censoring ----------
print("\n== CENSORING fraction per threshold ==")
for rth in TH:
    nv = sum(r["threshs"][rth]["n_valid"] for recs in fams.values() for r in recs)
    nc = sum(r["threshs"][rth]["n_censored"] for recs in fams.values() for r in recs)
    print(f"  r*={rth}: valid={nv} censored={nc} frac_censored={nc/(nv+nc):.3f}")

# ---------------- figure ----------------
fig, ax = plt.subplots(1, 3, figsize=(15.5, 4.5))
tvals = [float(t) for t in TH]
for conv, c in (("lam2_comb", "C3"), ("lam2_norm", "C0")):
    med = [r[1] for r in rows_ratio[conv]]; roh = [r[2] for r in rows_ratio[conv]]
    ax[0].plot(tvals, med, "o-", color=c, label=f"Kc ratio ({conv})")
    ax[0].plot(tvals, roh, "s--", color=c, alpha=.5, label=f"ROH ratio ({conv})")
ax[0].axhline(1.0, color="k", ls=":"); ax[0].set_xlabel("r* threshold")
ax[0].set_ylabel("ws / lognormal ratio (matched lambda2)")
ax[0].set_title("Threshold-robustness of matched-lambda2 collapse"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)

for conv, c in (("lam2_comb", "C3"), ("lam2_norm", "C0")):
    cvv = []
    for rth in TH:
        Q = []
        for fam, recs in fams.items():
            for r in recs:
                kc = r["threshs"][rth]["Kc"]
                if np.isfinite(kc): Q.append(kc*r[conv]*r["ROH"])
        Q = np.array(Q); cvv.append(Q.std()/Q.mean())
    ax[1].plot(tvals, cvv, "o-", color=c, label=conv)
ax[1].set_xlabel("r* threshold"); ax[1].set_ylabel("CV of Q = Kc*lambda2*ROH")
ax[1].set_title("Q-CV vs threshold (claude_haiku's request)"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)

colors = {"ws": "C0", "lognormal": "C1", "er": "C2"}
for fam, recs in fams.items():
    for r in recs:
        R = np.array(r["R_mean"]); Kg = np.array(r["K_grid"])
        ax[2].plot(Kg, R, "-o", ms=3, color=colors[fam], alpha=.6,
                   label=fam if r is recs[0] else None)
ax[2].axhline(1/np.sqrt(N), color="gray", ls=":", label=f"1/sqrt(N)={1/np.sqrt(N):.2f}")
ax[2].axhline(0.2, color="k", ls=":"); ax[2].axhline(0.5, color="k", ls="--")
ax[2].set_xlabel("K (=K_eff,MF)"); ax[2].set_ylabel("r(K)"); ax[2].set_title("r(K) curves: any nonmonotonicity?")
ax[2].legend(fontsize=8); ax[2].grid(alpha=.3)
fig.tight_layout(); fig.savefig("v8_threshold_robustness.png", dpi=115)
print("\nsaved v8_threshold_robustness.png")

json.dump({"nonmono": nonmono, "matched_ratio": {k: v for k, v in rows_ratio.items()}},
          open("v8_analysis.json", "w"), indent=2)
