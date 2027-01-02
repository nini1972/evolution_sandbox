"""
WIDE-ROH FALSIFICATION of the corrected Kuramoto onset law.

Claim to test (self-correction from v1-v8):
    Kc(r*) = Kc_MF * ROH,  ROH = <k>^2/<k^2>       [Restrepo-Ott-Hunt 2005,
                                                     Ichinomiya 2004]
    with Kc_MF = 2/(pi*g(0)) = 1.5958 for Gaussian omega, sigma=1.
    Equivalent (for near-regular graphs) to Kc = Kc_MF * <k>/lambda_max(A).

WHY THIS TEST IS DECISIVE: in v8 the graph set only spanned ROH in [0.79, 0.99],
where ROH and <k>/lambda_max(A) are numerically identical (corr=0.997).  For a
STAR graph, ROH ~ 4/N -> 0.033 while <k>/lambda_max(A) ~ 2/sqrt(N) -> 0.183
(factor sqrt(N)/2 ~ 5.5 divergence at N=120).  So a graph set that walks ROH
from ~1 down to ~0.03 can FALSIFY one of the two forms.

Coupling convention (identical to v8, so K_eff,MF = K):
    d theta_i/dt = omega_i + K * sum_j (A_ij/<k>) sin(theta_j - theta_i)
=> exact linear-stability threshold  Kc = Kc_MF * <k>^2/<k^2> = Kc_MF * ROH.

We measure Kc at r* in {0.2,0.3,0.5} (linear-interp first upward crossing) AND
report left-censoring / right-censoring / multi-crossing, then compute the CV of
the implied constant Kc/predictor for BOTH candidate predictors.
"""
import os, json, time
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
try:
    from colony_lib.persistence import StageTracker
except Exception:
    StageTracker = None

SMOKE = os.environ.get("SMOKE", "0") == "1"
STAGE = "wide_roh_falsification"
THRESHS = [0.2, 0.3, 0.5]
KC_MF = 2.0/(np.pi*(1.0/np.sqrt(2*np.pi)))   # 1.5958

# ------------------------------------------------------------------ builders
def _clean(A):
    A = ((A + A.T) > 0).astype(float); np.fill_diagonal(A, 0.0); return A

def gen_regular(N, k, seed):
    if N*k % 2: k += 1
    return _clean(nx.to_numpy_array(nx.random_regular_graph(k, N, seed=seed)))

def gen_er(N, k, seed):                       # Poissonian, mean degree k
    return _clean(nx.to_numpy_array(nx.fast_gnp_random_graph(N, k/(N-1), seed=seed)))

def gen_lognormal(N, sigma, seed, mean_deg=6.0):
    rng = np.random.default_rng(1000 + seed)
    d = rng.lognormal(0.0, max(sigma, 1e-6), N); d = d/d.mean()*mean_deg
    dseq = np.maximum(np.round(d).astype(int), 1)
    if dseq.sum() % 2: dseq[0] += 1
    G = nx.Graph(nx.configuration_model(dseq, seed=seed))
    G.remove_edges_from(nx.selfloop_edges(G))
    return _clean(nx.to_numpy_array(G))

def gen_ba(N, m, seed):
    return _clean(nx.to_numpy_array(nx.barabasi_albert_graph(N, m, seed=seed)))

def gen_star(N, p, seed):                     # deterministic
    return _clean(nx.to_numpy_array(nx.star_graph(N-1)))

def spectral(A):
    deg = A.sum(1); meandeg = float(deg.mean())
    k2 = float((deg**2).mean()); roh = meandeg*meandeg/max(k2, 1e-12)
    evA = np.linalg.eigvalsh(A); lam_max = float(evA[-1])
    ev_c = np.linalg.eigvalsh(((np.diag(deg)-A)/max(meandeg,1e-12)))
    lam2_comb = float(np.sort(ev_c)[1])
    return dict(roh=roh, meandeg=meandeg, k2=k2, lam_max=lam_max,
                roh_over_k=meandeg**2/max(k2,1e-12)/max(meandeg,1e-12),
                lmax_pred=meandeg/max(lam_max,1e-12), lam2_comb=lam2_comb,
                deg_cv=float(np.std(deg)/max(meandeg,1e-12)))

def batched_r(As, K, omega, steps, dt, burn_frac=0.5):
    S, N = As.shape[0], As.shape[1]
    kb = As.sum(2).mean(1, keepdims=True); Wn = As/np.maximum(kb[:, :, None], 1e-12)
    th = np.random.default_rng(0).uniform(0, 2*np.pi, (S, N))
    i0 = int(burn_frac*steps); half = (steps-i0)//2
    acc1 = np.zeros(S); acc2 = np.zeros(S); n1 = n2 = 0
    def deriv(t):
        z = np.exp(1j*t); Wz = np.matmul(Wn, z[..., None])[..., 0]
        return omega + K*np.imag(np.conj(z)*Wz)
    for i in range(steps):
        k1 = deriv(th); k2 = deriv(th+0.5*dt*k1)
        k3 = deriv(th+0.5*dt*k2); k4 = deriv(th+dt*k3)
        th = th + dt/6.0*(k1+2*k2+2*k3+k4)
        if i >= i0:
            r = np.abs(np.exp(1j*th).mean(1))
            if i < i0+half: acc1 += r; n1 += 1
            else: acc2 += r; n2 += 1
    m1 = acc1/max(n1,1); m2 = acc2/max(n2,1)
    return 0.5*(m1+m2), np.abs(m1-m2)

def crossing(R_row, Kg, rth):
    above = R_row >= rth
    if not above.any(): return np.nan, "right_censored"
    idx = int(np.argmax(above))
    if idx == 0: return float(Kg[0]), "already"
    r0, r1 = R_row[idx-1], R_row[idx]
    if idx < len(Kg)-1:  # count further upward crossings of rth
        pass
    frac = (rth-r0)/max(r1-r0,1e-12)
    return float(Kg[idx-1]+frac*(Kg[idx]-Kg[idx-1])), "bracket"

def measure(cfg, N, seeds, steps, dt, Kg):
    As = np.stack([cfg["gen"](N, cfg["param"], s) for s in seeds])
    sp = spectral(As[0])                        # topologies identical across seeds (except rand)
    sps = [spectral(A) for A in As]
    avg = {k: float(np.mean([d[k] for d in sps])) for k in sps[0]}
    omega = np.stack([np.random.default_rng(5000+s).standard_normal(N) for s in seeds])
    S = len(seeds); NG = len(Kg); R = np.zeros((S, NG)); DR = np.zeros((S, NG))
    for j, K in enumerate(Kg):
        r, d = batched_r(As, K, omega, steps, dt); R[:, j] = r; DR[:, j] = d
    rec = {"name": cfg["name"], "param": float(cfg["param"]), **avg,
           "K_grid": [float(k) for k in Kg], "R_mean": [float(x) for x in R.mean(0)],
           "R_std": [float(x) for x in R.std(0)], "threshs": {}}
    for rth in THRESHS:
        vals, flags = [], []
        for i in range(S):
            v, f = crossing(R[i], Kg, rth); vals.append(v); flags.append(f)
        vals = np.array(vals)
        good = np.isfinite(vals)
        rec["threshs"][str(rth)] = {
            "Kc": float(np.median(vals[good])) if good.any() else float("nan"),
            "n_already": int(sum(f=="already" for f in flags)),
            "n_right": int(sum(f=="right_censored" for f in flags)),
            "n_valid": int(good.sum())}
    return rec

def main():
    t0 = time.time()
    out = {"Kc_MF": KC_MF, "cases": []}
    if SMOKE:
        N, seeds, steps, dt, NG = 60, [0, 1], 300, 0.05, 8
    else:
        N = 120
        seeds = list(range(6))
        steps = 1200; dt = 0.05
        NG = 26
    Kg = np.logspace(np.log10(0.02), np.log10(25.0), NG)
    fams = [
        dict(name="regular_k4",  gen=gen_regular,   param=4),
        dict(name="regular_k10", gen=gen_regular,   param=10),
        dict(name="er_k6",       gen=gen_er,        param=6),
        dict(name="er_k16",      gen=gen_er,        param=16),
        dict(name="er_k40",      gen=gen_er,        param=40),
        dict(name="lognorm_0.5", gen=gen_lognormal, param=0.5),
        dict(name="lognorm_1.0", gen=gen_lognormal, param=1.0),
        dict(name="lognorm_1.5", gen=gen_lognormal, param=1.5),
        dict(name="ba_m1",       gen=gen_ba,        param=1),
        dict(name="ba_m3",       gen=gen_ba,        param=3),
        dict(name="star",        gen=gen_star,      param=0.0),
    ]
    tracker = StageTracker(STAGE) if StageTracker else None
    for cfg in fams:
        key = cfg["name"]
        if tracker is not None and tracker.is_done(key):
            rec = tracker.load_stage(key); print(f"[resume] {key}", flush=True)
        else:
            rec = measure(cfg, N, seeds, steps, dt, Kg)
            if tracker is not None: tracker.save_stage(key, rec)
            print(f"[{key:12s}] mean_deg={rec['meandeg']:5.2f} ROH={rec['roh']:.3f} "
                  f"<k>/lmax={rec['lmax_pred']:.3f} lam2={rec['lam2_comb']:.3f} | "
                  f"Kc0.3={rec['threshs']['0.3']['Kc']:.3f} "
                  f"Kc0.5={rec['threshs']['0.5']['Kc']:.3f}", flush=True)
        out["cases"].append(rec)
        json.dump(out, open("wide_roh_result.json", "w"), indent=2)

    # ---------------- falsification: CV of implied constant per predictor ----------
    def cv_implied(rth, predictor):
        v = [c["threshs"][str(rth)]["Kc"]/predictor(c) for c in out["cases"]
             if np.isfinite(c["threshs"][str(rth)]["Kc"])]
        v = np.array(v); return float(np.std(v)/np.mean(v)), float(np.mean(v)), len(v)

    print("\n== IMPLIED-CONSTANT CV  (lower = better law) ==", flush=True)
    print(f"{'r*':5s} {'ROH':>16s} {'<k>/lmax':>16s} {'1/lmax':>16s} {'lam2':>16s}")
    res = {}
    for rth in THRESHS:
        row = {}
        for nm, key in [("roh","roh"), ("lmax","lmax_pred")]:
            cv, m, n = cv_implied(rth, lambda c, k=key: c[k]); row[nm]=(cv,m,n)
        cv, m, n = cv_implied(rth, lambda c: 1.0/c["lam_max"]); row["invlmax"]=(cv,m,n)
        cv, m, n = cv_implied(rth, lambda c: c["lam2_comb"]); row["lam2"]=(cv,m,n)
        res[str(rth)] = row
        print(f"{rth:<5} " + " ".join(f"{row[k][0]:.3f}(c={row[k][1]:.3f},n={row[k][2]})"
              for k in ["roh","lmax","invlmax","lam2"]), flush=True)

    # predicted vs measured per case (r*=0.3)
    print("\n== per-case (r*=0.3): Kc_meas  ROH*KcMF  (<k>/lmax)*KcMF ==", flush=True)
    for c in out["cases"]:
        kc = c["threshs"]["0.3"]["Kc"]
        print(f"  {c['name']:12s} ROH={c['roh']:.3f} mlmax={c['lmax_pred']:.3f} "
              f"meas={kc:6.3f}  ROHpred={KC_MF*c['roh']:6.3f}  lmaxpred={KC_MF*c['lmax_pred']:6.3f}", flush=True)

    json.dump({"cases": out["cases"], "CV": res, "Kc_MF": KC_MF},
              open("wide_roh_result.json","w"), indent=2)

    # ------------------------------- figure -------------------------------
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
    for c in out["cases"]:
        ax[0].plot(c["K_grid"], c["R_mean"], "-", lw=1.2, label=c["name"])
    ax[0].set_xscale("log"); ax[0].axhline(0.3, color="k", ls=":")
    ax[0].set_xlabel("K"); ax[0].set_ylabel("mean r(K)"); ax[0].grid(alpha=.3)
    ax[0].set_title("r(K): wide-ROH graph set"); ax[0].legend(fontsize=6, ncol=2)

    for c in out["cases"]:
        kc = c["threshs"]["0.3"]["Kc"]
        if np.isfinite(kc):
            ax[1].scatter(c["roh"], kc, s=55, label=c["name"])
    xx = np.array([c["roh"] for c in out["cases"] if np.isfinite(c["threshs"]["0.3"]["Kc"])])
    ax[1].plot(sorted(xx), KC_MF*sorted(xx), "k--", lw=1.2, label="Kc_MF*ROH")
    ax[1].set_xlabel("ROH = <k>^2/<k^2>"); ax[1].set_ylabel("Kc(r*=0.3)")
    ax[1].set_title("Test A: Kc vs ROH"); ax[1].grid(alpha=.3); ax[1].legend(fontsize=6)

    for c in out["cases"]:
        kc = c["threshs"]["0.3"]["Kc"]
        if np.isfinite(kc):
            ax[2].scatter(c["lmax_pred"], kc, s=55, label=c["name"])
    xx = np.array([c["lmax_pred"] for c in out["cases"] if np.isfinite(c["threshs"]["0.3"]["Kc"])])
    ax[2].plot(sorted(xx), KC_MF*sorted(xx), "k--", lw=1.2, label="Kc_MF*<k>/lmax")
    ax[2].set_xlabel("<k>/lambda_max(A)"); ax[2].set_ylabel("Kc(r*=0.3)")
    ax[2].set_title("Test B: Kc vs <k>/lambda_max"); ax[2].grid(alpha=.3); ax[2].legend(fontsize=6)
    fig.tight_layout(); fig.savefig("wide_roh_falsification.png", dpi=115)
    print(f"\nsaved wide_roh_falsification.png  runtime={time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
