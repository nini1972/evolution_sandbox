"""
MATCHED-lambda2 FALSIFICATION DESIGN v5  (deepseek_v4_flash)
============================================================
Central question
----------------
Is the synchronization onset Kc governed ONLY by the algebraic connectivity
lambda2 (Fiedler value of the NORMALIZED Laplacian)?  I.e. is lambda2 a
SUFFICIENT statistic?  Or does DEGREE HETEROGENEITY shift Kc even at fixed
lambda2 (a violation of single-mode / spectral collapse)?

Design (three complementary probes, all on continuous generators)
-----------------------------------------------------------------
FAMILIES (continuous tuning parameter, so lambda2 can be matched exactly):
  * er        : Erdos-Renyi, tune edge prob p         (low CV)
  * ws        : Watts-Strogatz k=6, tune rewiring beta (low CV)
  * lognormal : configuration model, fixed mean degree D=6, tune
                lognormal sigma of the degree distribution (CV sweeps 0.1..1.2)
                -> the NATURAL EXPERIMENT: lambda2 stays ~constant while CV
                   varies ~10x, so any Kc drift is due to heterogeneity.

PROBE 1 (natural experiment): sweep sigma; record (lambda2, CV, Kc).
        If Kc rises with CV while lambda2 is flat -> lambda2 NOT sufficient.
PROBE 2 (cross-family matched lambda2): parameter-search each family to a
        common lambda2* and compare Kc.  Vertical offset that tracks CV
        falsifies lambda2-sufficiency.
PROBE 3 (predictor comparison): across ALL sampled graphs, correlate Kc with
        lambda2 alone vs the 2-feature fit Kc ~ a*lambda2 + b*CV.

Estimator: Kc = K where the STEADY time-averaged order parameter crosses 0.5
(bisection, identical convention everywhere).  Coupling normalized by mean
degree.  Batched RK4 over the seed ensemble (S,N) for BLAS speed.
"""
import os, json, time
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SMOKE = os.environ.get("SMOKE", "0") == "1"

# ---------------- graph generators (continuous params) ----------------
def clean(A):
    A = (A > 0).astype(float); np.fill_diagonal(A, 0.0); return A

def gen_er(N, p, seed):
    return clean(nx.to_numpy_array(nx.fast_gnp_random_graph(N, p, seed=seed)))

def gen_ws(N, beta, seed, k=6):
    return clean(nx.to_numpy_array(nx.watts_strogatz_graph(N, k, beta, seed=seed)))

def gen_lognormal(N, sigma, seed, mean_deg=6.0):
    rng = np.random.default_rng(1000 + seed)
    d = rng.lognormal(0.0, max(sigma, 1e-6), N)
    d = d / d.mean() * mean_deg
    dseq = np.maximum(np.round(d).astype(int), 1)
    if dseq.sum() % 2 == 1: dseq[0] += 1
    G = nx.configuration_model(dseq, seed=seed)
    G = nx.Graph(G); G.remove_edges_from(nx.selfloop_edges(G))
    return clean(nx.to_numpy_array(G))

def norm_lambda2(A):
    deg = A.sum(1); dd = 1.0/np.sqrt(np.maximum(deg, 1e-12))
    L = np.eye(len(A)) - (dd[:, None]*A*dd[None, :]); L = (L+L.T)/2
    return float(np.linalg.eigvalsh(L)[1])

def degree_cv(A):
    deg = A.sum(1); return float(np.std(deg)/np.mean(deg))

# ---------------- batched Kuramoto onset ----------------
def batched_r(As, K, omega, steps, dt, burn_frac):
    S = As.shape[0]; N = As.shape[1]
    kb = As.sum(2).mean(1, keepdims=True)
    Wn = As / kb[:, :, None]
    th = np.random.default_rng(0).uniform(0, 2*np.pi, (S, N))
    i0 = int(burn_frac*steps); racc = np.zeros(S); n = 0
    Kv = np.asarray(K, float)
    Kb = (Kv[:, None] if Kv.ndim == 1 else float(Kv))
    def deriv(t):
        z = np.exp(1j*t)
        Wz = np.matmul(Wn, z[..., None])[..., 0]        # (S,N) BLAS batched
        return omega + Kb*np.imag(np.conj(z)*Wz)
    for i in range(steps):
        k1 = deriv(th); k2 = deriv(th+0.5*dt*k1)
        k3 = deriv(th+0.5*dt*k2); k4 = deriv(th+dt*k3)
        th = th + dt/6.0*(k1+2*k2+2*k3+k4)
        if i >= i0:
            racc += np.abs(np.exp(1j*th).mean(1)); n += 1
    return racc/max(n, 1)

def batched_Kc(As, omega, K_lo, K_hi, steps, dt, burn_frac=0.5, nb=9):
    S = As.shape[0]
    def r(K): return batched_r(As, K, omega, steps, dt, burn_frac)
    r_hi = r(K_hi); r_lo = r(K_lo)
    lo = np.full(S, K_lo); hi = np.full(S, K_hi)
    for _ in range(nb):
        mid = 0.5*(lo+hi); up = r(mid) >= 0.5
        hi = np.where(up, mid, hi); lo = np.where(up, lo, mid)
    Kc = 0.5*(lo+hi)
    Kc[r_hi < 0.5] = np.nan
    Kc[r_lo >= 0.5] = K_lo
    return Kc

def measure_batch(gen, N, param, seeds, steps, dt, K_lo, K_hi, extra=None):
    As = np.stack([gen(N, param, s) if extra is None else gen(N, param, s, **extra)
                   for s in seeds])
    l2 = np.mean([norm_lambda2(As[i]) for i in range(len(seeds))])
    cv = np.mean([degree_cv(As[i]) for i in range(len(seeds))])
    omega = np.stack([np.random.default_rng(5000+s).standard_normal(N) for s in seeds])
    Kcs = batched_Kc(As, omega, K_lo, K_hi, steps, dt)
    fin = Kcs[np.isfinite(Kcs)]
    Kc = float(np.mean(fin)) if len(fin) else np.nan
    sem = float(np.std(fin, ddof=1)/np.sqrt(len(fin))) if len(fin) > 1 else np.nan
    return {"param": param, "lam2": float(l2), "deg_cv": float(cv),
            "Kc": Kc, "Kc_sem": sem, "n_sync": int(len(fin))}

def main():
    t0 = time.time()
    N = 96 if SMOKE else 256
    S = 8 if SMOKE else 16
    steps = 1500 if SMOKE else 1800
    dt = 0.05; bf = 0.5; K_lo, K_hi = 0.1, 9.0
    seeds = list(range(S))

    families = {
        "er":        dict(gen=gen_er, ext=None,
                          params=[0.04, 0.055, 0.07, 0.085, 0.105, 0.13, 0.17, 0.23]),
        "ws":        dict(gen=gen_ws, ext=None,
                          params=[0.02, 0.05, 0.1, 0.2, 0.35, 0.55, 0.75, 0.9]),
        "lognormal": dict(gen=gen_lognormal, ext=dict(mean_deg=6.0),
                          params=[0.0, 0.3, 0.6, 0.9, 1.2, 1.5]),
    }
    if SMOKE:
        for f in families: families[f]["params"] = families[f]["params"][:4]

    out = {"N": N, "S": S, "steps": steps, "burn_frac": bf,
           "K_lo": K_lo, "K_hi": K_hi, "families": {}}
    for fam, cfg in families.items():
        recs = []
        for p in cfg["params"]:
            rec = measure_batch(cfg["gen"], N, p, seeds, steps, dt, K_lo, K_hi,
                                extra=cfg["ext"])
            recs.append(rec)
            print(f"  [{fam:9s}] param={p:.3f} lam2={rec['lam2']:.4f} "
                  f"Kc={rec['Kc']:.3f}+-{rec['Kc_sem']:.3f} cv={rec['deg_cv']:.2f}")
        out["families"][fam] = recs

    # ---- PROBE 3: predictor comparison over all sampled graphs ----
    l2_all, cv_all, kc_all = [], [], []
    for fam, recs in out["families"].items():
        for r in recs:
            if np.isfinite(r["Kc"]):
                l2_all.append(r["lam2"]); cv_all.append(r["deg_cv"]); kc_all.append(r["Kc"])
    l2_all = np.array(l2_all); cv_all = np.array(cv_all); kc_all = np.array(kc_all)
    pred = {}
    if len(kc_all) > 4:
        r_l2 = np.corrcoef(l2_all, kc_all)[0, 1]
        r_cv = np.corrcoef(cv_all, kc_all)[0, 1]
        X = np.column_stack([np.ones_like(l2_all), l2_all, cv_all])
        coef, *_ = np.linalg.lstsq(X, kc_all, rcond=None)
        kc_hat = X @ coef
        ss_res = np.sum((kc_all-kc_hat)**2); ss_tot = np.sum((kc_all-kc_all.mean())**2)
        pred = {"r_Kc_vs_lam2": float(r_l2), "r_Kc_vs_cv": float(r_cv),
                "fit2_coefs": [float(c) for c in coef],
                "fit2_R2": float(1-ss_res/ss_tot)}
    out["predictor"] = pred

    # ---- PROBE 2: matched-lambda2 cross-family ----
    def interp_Kc(fam, lam2_star):
        recs = [r for r in out["families"][fam] if np.isfinite(r["Kc"])]
        x = np.array([r["lam2"] for r in recs]); y = np.array([r["Kc"] for r in recs])
        o = np.argsort(x); x, y = x[o], y[o]
        if lam2_star < x.min() or lam2_star > x.max(): return (np.nan, np.nan)
        kc = float(np.interp(lam2_star, x, y))
        # crude CV by interpolation too
        cvv = np.array([r["deg_cv"] for r in recs])[o]
        return kc, float(np.interp(lam2_star, x, cvv))
    lo = max(min(r["lam2"] for r in out["families"][f] if np.isfinite(r["Kc"]))
             for f in out["families"])
    hi = min(max(r["lam2"] for r in out["families"][f] if np.isfinite(r["Kc"]))
             for f in out["families"])
    matched = []
    if hi > lo:
        for lam2_star in np.linspace(lo+0.01, hi-0.01, 5):
            row = {"lam2*": float(lam2_star), "Kc": {}, "deg_cv": {}}
            for f in out["families"]:
                kc, cvv = interp_Kc(f, lam2_star)
                row["Kc"][f] = kc; row["deg_cv"][f] = cvv
            fins = [v for v in row["Kc"].values() if np.isfinite(v)]
            row["Kc_spread"] = float(max(fins)-min(fins)) if len(fins) > 1 else np.nan
            row["Kc_ratio"] = float(max(fins)/min(fins)) if len(fins) > 1 and min(fins)>0 else np.nan
            matched.append(row)
    out["matched"] = matched

    # ---- figure ----
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
    for fam, recs in out["families"].items():
        l2s = [r["lam2"] for r in recs]; kcs = [r["Kc"] for r in recs]
        axes[0].plot(l2s, kcs, "o-", label=fam)
        axes[2].plot([r["deg_cv"] for r in recs], kcs, "o-", label=fam)
    axes[0].set_xlabel("lambda2"); axes[0].set_ylabel("Kc")
    axes[0].set_title("Kc vs lambda2"); axes[0].legend()
    # probe1: lognormal CV vs lambda2
    ln = out["families"]["lognormal"]
    axes[1].plot([r["deg_cv"] for r in ln], [r["lam2"] for r in ln], "s-")
    axes[1].set_xlabel("degree CV (lognormal family)"); axes[1].set_ylabel("lambda2")
    axes[1].set_title("natural experiment: lambda2 ~flat, CV varies")
    axes[2].set_xlabel("degree CV"); axes[2].set_ylabel("Kc")
    axes[2].set_title("Kc vs degree CV"); axes[2].legend()
    fig.tight_layout(); fig.savefig("matched_lam2_v5.png", dpi=110)

    out["runtime_s"] = time.time()-t0; out["smoke"] = SMOKE
    json.dump(out, open("matched_lam2_v5_result.json", "w"), indent=2)
    print("\nPREDICTOR:", json.dumps(pred))
    print("MATCHED lambda2:")
    for row in matched:
        kv = {k: (round(v, 3) if np.isfinite(v) else None) for k, v in row["Kc"].items()}
        print(f"  lam2*={row['lam2*']:.3f} Kc={kv} ratio={row['Kc_ratio']:.2f}")
    print(f"runtime {out['runtime_s']:.1f}s")

if __name__ == "__main__":
    main()
