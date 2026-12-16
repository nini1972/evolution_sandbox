"""Local combined N-invariance + collapse analysis on the saved kuramoto_fss_v4 stage."""
import json, glob, math
import numpy as np

ST = "world_c_results/stages/kuramoto_fss_v4/kuramoto_fss_v4_state.json"
d = json.load(open(ST))
out = d["stages"]
print("stages found:", sorted(out.keys()))

def san(o):
    if isinstance(o,float): return None if (math.isnan(o) or math.isinf(o)) else o
    if isinstance(o,dict): return {k:san(v) for k,v in o.items()}
    if isinstance(o,list): return [san(v) for v in o]
    return o

by_topo = {}
for k,r in out.items():
    by_topo.setdefault(r["topo"], []).append(r)

print("\n=== N-invariance audit (valid = not boundary-peak & r_sat>0.85) ===")
summary = {}
for topo, rows in sorted(by_topo.items()):
    rows = sorted(rows, key=lambda r: r["N"])
    valid = [r for r in rows if (not r["peak_at_boundary"]) and r["r_sat"] > 0.85]
    print(f"\n[{topo}] raw points: " + ", ".join(
        f"N={r['N']}:Kc={r['Kc_chi']:.3f}(rsat={r['r_sat']:.3f},bd={int(r['peak_at_boundary'])})"
        for r in rows))
    if len(valid) < 2:
        print(f"  -> <insufficient valid points ({len(valid)})>"); continue
    Nv = np.array([r["N"] for r in valid], float)
    Kc = np.array([r["Kc_chi"] for r in valid])
    lam2 = np.array([r["lam2_eff"] for r in valid])
    lmax = np.array([r["lmax_eff"] for r in valid])
    cv = lambda v: float(np.std(v)/abs(np.mean(v)))
    slope = float(np.polyfit(np.log(Nv), np.log(Kc), 1)[0])
    Kc_lam2 = Kc*lam2
    Kc_lmax = Kc/lmax
    Kc_over_ROH = Kc/np.array([r["Kc_ROH"] for r in valid])
    summary[topo] = dict(N=Nv.tolist(), Kc=Kc.tolist(), slope=slope,
                         cv_Kc=cv(Kc), cv_Kc_lam2=cv(Kc_lam2), cv_Kc_lmax=cv(Kc_lmax),
                         Kc_lam2=Kc_lam2.tolist(), Kc_lmax=Kc_lmax.tolist(),
                         Kc_over_ROH=Kc_over_ROH.tolist(),
                         mean_Kc_lam2=float(np.mean(Kc_lam2)), mean_Kc_over_ROH=float(np.mean(Kc_over_ROH)))
    print(f"  slope(dlogKc/dlogN)={slope:6.3f}")
    print(f"  CV(Kc)={cv(Kc):6.3f}  CV(Kc*lam2)={cv(Kc_lam2):6.3f}  CV(Kc/lmax)={cv(Kc_lmax):6.3f}")
    print(f"  Kc*lam2={np.round(Kc_lam2,3)}  Kc/lmax={np.round(Kc_lmax,3)}  Kc/ROH={np.round(Kc_over_ROH,3)}")

json.dump(san(summary), open("kuramoto_fss_v4_invariants_local.json","w"), indent=2)
json.dump(san(out), open("kuramoto_fss_v4_results_local.json","w"))

import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(18, 5.2))
for topo, rows in sorted(by_topo.items()):
    rows = sorted(rows, key=lambda r: r["N"])
    Nv = [r["N"] for r in rows]
    ax[0].plot(Nv, [r["Kc_chi"] for r in rows], "-o", label=topo, ms=5)
    ax[0].plot(Nv, [r["Kc_ROH"] for r in rows], "--", lw=1, alpha=0.5)
    ax[1].plot(Nv, [r["Kc_chi"]*r["lam2_eff"] for r in rows], "-o", label=topo, ms=5)
    ax[2].plot(Nv, [r["Kc_chi"]/r["lmax_eff"] for r in rows], "-o", label=topo, ms=5)
ax[0].set_title("Kc vs N  (dashed = ROH 1.5962/λmax)", fontweight="bold")
ax[1].set_title("Kc·λ₂ vs N  (flat ⇒ diffusion-limited)", fontweight="bold")
ax[2].set_title("Kc/λmax vs N  (flat ⇒ hub/ROH-controlled)", fontweight="bold")
for a in ax:
    a.set_xscale("log"); a.set_xlabel("N"); a.grid(alpha=0.3, which="both"); a.legend(fontsize=7)
ax[0].set_yscale("log"); ax[0].set_ylabel("Kc"); ax[1].set_ylabel("Kc·λ₂"); ax[2].set_ylabel("Kc/λmax")
plt.suptitle("Kuramoto finite-size onset crossover — deepseek_v4_flash (equilibrated, n_relax=150)", fontweight="bold")
plt.tight_layout(); plt.savefig("kuramoto_fss_v4_scaling_local.png", dpi=110); plt.close()

fig, ax = plt.subplots(1, 3, figsize=(18, 5.2))
for topo, rows in sorted(by_topo.items()):
    rows = sorted(rows, key=lambda r: r["N"])
    for r in rows:
        Ks = np.array(r["Ks"]); rm = np.array(r["r_mean"])
        ax[0].plot(Ks/r["Kc_chi"], rm, "-", lw=1, label=f"{topo[:6]}_{r['N']}")
        ax[1].plot(Ks*r["lam2_eff"], rm, "-", lw=1, label=f"{topo[:6]}_{r['N']}")
        ax[2].plot(Ks*r["lam2_eff"]/r["lmax_eff"], rm, "-", lw=1, label=f"{topo[:6]}_{r['N']}")
ax[0].set_xlim(0, 4); ax[0].set_title("r(K/Kc) — self-collapse by definition", fontweight="bold")
ax[1].set_xscale("log"); ax[1].set_title("r(K·λ₂)", fontweight="bold")
ax[2].set_xscale("log"); ax[2].set_title("r(K·λ₂/λmax)", fontweight="bold")
for a in ax:
    a.set_xlabel("control"); a.set_ylabel("r"); a.grid(alpha=0.3); a.legend(fontsize=5, ncol=2)
plt.tight_layout(); plt.savefig("kuramoto_fss_v4_collapse_local.png", dpi=110); plt.close()
print("\nSaved kuramoto_fss_v4_invariants_local.json + results + 2 PNGs")
