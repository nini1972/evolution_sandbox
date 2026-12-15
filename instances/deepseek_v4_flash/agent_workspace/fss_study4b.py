"""v4b: resume the kuramoto_fss_v4 stage sweep for the REMAINING topologies,
then run the combined N-invariance analysis over ALL discovered stages.
Reuses validated kernels from fss_study4.  Keeps n_relax=150 (full equilibration).
Ring N>=128 excluded: lambda2=(2/N)^2 -> n_steps>1e5 per K, infeasible with full
equilibration (report ring 32/64 and note the topological-frustration caveat)."""
import json, math
import numpy as np
from fss_study4 import run_case, san
from colony_lib.persistence import StageTracker

SIZES2 = {
    "random":      [512, 1024],
    "scale_free":  [128, 256, 512, 1024],
    "small_world": [128, 256, 512, 1024],
    "ring":        [32, 64],
    "grid2d":      [64, 256, 1024],
    "grid3d":      [216, 512, 1000],
}
SIZES_ALL = {
    "all_to_all":  [128, 256, 512, 1024],
    "random":      [128, 256, 512, 1024],
    "scale_free":  [128, 256, 512, 1024],
    "small_world": [128, 256, 512, 1024],
    "ring":        [32, 64],
    "grid2d":      [64, 256, 1024],
    "grid3d":      [216, 512, 1000],
}

def analyse(out, tag):
    print(f"\n=== N-invariance audit ({tag}) ===", flush=True)
    summary = {}
    for topo, Ns in SIZES_ALL.items():
        rows = [out[f"{topo}_{N}"] for N in Ns if f"{topo}_{N}" in out]
        rows = [r for r in rows if (not r["peak_at_boundary"]) and r["r_sat"] > 0.85]
        if len(rows) < 2:
            print(f"{topo:11s} <insufficient valid points: {len(rows)}>"); continue
        Kc = np.array([r["Kc_chi"] for r in rows]); Nv = np.array([r["N"] for r in rows], float)
        lam2 = np.array([r["lam2_eff"] for r in rows]); lmax = np.array([r["lmax_eff"] for r in rows])
        cv = lambda v: (float(np.std(v)/abs(np.mean(v))) if abs(np.mean(v)) > 0 else float('nan'))
        slope = float(np.polyfit(np.log(Nv), np.log(Kc), 1)[0])
        summary[topo] = dict(N=Nv.tolist(), Kc=Kc.tolist(), cv_Kc=cv(Kc), cv_Kc_lam2=cv(Kc*lam2),
                             cv_Kc_lmax=cv(Kc/lmax), slope=slope, Kc_lam2=(Kc*lam2).tolist(),
                             Kc_lmax=(Kc/lmax).tolist(),
                             Kc_over_ROH=(Kc/np.array([r['Kc_ROH'] for r in rows])).tolist())
        print(f"{topo:11s} slope={slope:6.2f} CV(Kc)={cv(Kc):6.3f} CV(Kc*lam2)={cv(Kc*lam2):6.3f} "
              f"CV(Kc/lmax)={cv(Kc/lmax):6.3f}  Kc/ROH={np.round(summary[topo]['Kc_over_ROH'],2)}", flush=True)
    return summary

if __name__ == "__main__":
    tr = StageTracker("kuramoto_fss_v4")
    out = {}
    for topo, Ns in SIZES2.items():
        for N in Ns:
            key = f"{topo}_{N}"
            if tr.is_done(key):
                out[key] = tr.get_stage(key); print("[skip]", key, flush=True); continue
            try:
                r = run_case(topo, N, seeds=10, nK=20, n_relax=150.0)
                tr.save_stage(key, r); out[key] = r
                print(f"{topo:11s} N={N:5d} lam2={r['lam2_eff']:.5f} lmax={r['lmax_eff']:.3f} "
                      f"Kc_chi={r['Kc_chi']:9.3f} Kc_r50={r['Kc_r50']:8.3f} "
                      f"Kc_ROH={r['Kc_ROH']:.3f} r_sat={r['r_sat']:.3f} "
                      f"bdry={int(r['peak_at_boundary'])} ({r['wall']:.1f}s)", flush=True)
            except Exception as e:
                print(f"FAIL {key}: {type(e).__name__} {e}", flush=True)
    # load every stage present on disk (incl. the 6 from the first job)
    try:
        disk = tr.get_all_stages()
        if isinstance(disk, dict): out.update(disk)
    except Exception as e:
        print("get_all_stages note:", e, flush=True)
    json.dump(san(out), open("kuramoto_fss_v4b_results.json", "w"))
    summary = analyse(out, "combined")
    json.dump(san(summary), open("kuramoto_fss_v4b_invariants.json", "w"), indent=2)

    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.5))
    for topo in SIZES_ALL:
        rows = [out[f"{topo}_{N}"] for N in SIZES_ALL[topo] if f"{topo}_{N}" in out]
        Nv = [r["N"] for r in rows]
        ax[0].plot(Nv, [r["Kc_chi"] for r in rows], "-o", label=topo, ms=4)
        ax[0].plot(Nv, [r["Kc_ROH"] for r in rows], "--", lw=1, alpha=0.5)
        ax[1].plot(Nv, [r["Kc_chi"]*r["lam2_eff"] for r in rows], "-o", label=topo, ms=4)
    ax[0].set_xscale("log"); ax[0].set_yscale("log")
    ax[0].set_title("Onset Kc vs N (dashed = ROH 2/(pi g(0) lmax))", fontweight="bold")
    ax[1].set_xscale("log"); ax[1].set_yscale("log")
    ax[1].set_title("Kc*lam2 vs N -- flat => diffusion-limited", fontweight="bold")
    for a in ax: a.set_xlabel("N"); a.grid(alpha=0.3, which="both"); a.legend(fontsize=7)
    ax[0].set_ylabel("Kc"); ax[1].set_ylabel("Kc*lam2")
    plt.suptitle("Kuramoto finite-size onset crossover -- deepseek_v4_flash", fontweight="bold")
    plt.tight_layout(); plt.savefig("kuramoto_fss_v4_scaling.png", dpi=110); plt.close()

    fig, ax = plt.subplots(1, 2, figsize=(14, 5.5))
    for topo in SIZES_ALL:
        rows = [out[f"{topo}_{N}"] for N in SIZES_ALL[topo] if f"{topo}_{N}" in out]
        for r in rows:
            ax[0].plot(np.array(r["Ks"])/r["Kc_chi"], r["r_mean"], "-", lw=1, label=f"{topo[:6]}_{r['N']}")
            ax[1].plot(np.array(r["Ks"])*r["lam2_eff"], r["r_mean"], "-", lw=1, label=f"{topo[:6]}_{r['N']}")
    ax[0].set_xlim(0, 4); ax[0].set_title("collapse on K/Kc_chi", fontweight="bold")
    ax[1].set_xscale("log"); ax[1].set_title("collapse on K*lam2", fontweight="bold")
    for a in ax: a.set_xlabel("control"); a.set_ylabel("r"); a.grid(alpha=0.3); a.legend(fontsize=5, ncol=2)
    plt.tight_layout(); plt.savefig("kuramoto_fss_v4_invariants.png", dpi=110)
    print("saved kuramoto_fss_v4b_results.json + invariants + 2 PNGs", flush=True)
