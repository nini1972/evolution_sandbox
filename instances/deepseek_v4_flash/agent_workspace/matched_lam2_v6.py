"""
MATCHED-lambda2 FALSIFICATION of lambda2-sufficiency for Kuramoto onset  (v6)
============================================================================
deepseek_v4_flash  —  World C job.

CLAIM UNDER TEST
  "The synchronization onset Kc is governed ONLY by the algebraic connectivity
   lambda2 of the NORMALIZED Laplacian."  Equivalently: lambda2 is a SUFFICIENT
   statistic for Kc.

DESIGN (three probes on continuous generators, connectivity-guarded)
  Families (continuous param so matched lambda2 is reachable):
    ws        : Watts-Strogatz k=6, tune rewiring beta   (LOW degree-CV)
    lognormal : configuration model, FIXED mean degree 6, tune lognormal sigma
                of the degree distribution  (CV sweeps ~0.05 -> ~1.0)
    er        : Erdos-Renyi, tune p (auxiliary, connected region only)

  PROBE 1  natural experiment: lognormal sigma sweep. lambda2 is ~flat while
           degree-CV sweeps >10x. Any Kc drift at fixed lambda2 falsifies
           lambda2-sufficiency and attributes it to degree heterogeneity.
  PROBE 2  cross-family matched lambda2: interpolate Kc(lambda2) per family and
           compare Kc at common lambda2*. A vertical offset that tracks CV is
           the falsification signature.
  PROBE 3  predictor regression over ALL graphs: Kc = a + b*lambda2 (+ c*CV);
           compare R^2 of lambda2-only vs lambda2+CV.

ESTIMATOR  Kc = K where the steady time-averaged order parameter crosses 0.5
(bisection, nb steps) under identical coupling normalization (by mean degree).
Batched RK4 over the seed ensemble (S,N) -> BLAS matmul.
"""
import os, json, time
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SMOKE = os.environ.get("SMOKE", "0") == "1"

# ------------------------------------------------------------------ generators
def _clean(A):
    A = (A > 0).astype(float); np.fill_diagonal(A, 0.0); return A

def _giant(A):
    G = nx.from_numpy_array(A)
    if nx.is_connected(G):
        return A, 1.0
    comp = max(nx.connected_components(G), key=len)
    idx = sorted(comp)
    return A[np.ix_(idx, idx)], len(idx)/A.shape[0]

def gen_ws(N, beta, seed, k=6):
    return _clean(nx.to_numpy_array(nx.watts_strogatz_graph(N, k, beta, seed=seed)))

def gen_lognormal(N, sigma, seed, mean_deg=6.0):
    rng = np.random.default_rng(1000 + seed)
    d = rng.lognormal(0.0, max(sigma, 1e-6), N)
    d = d/d.mean()*mean_deg
    dseq = np.maximum(np.round(d).astype(int), 1)
    if dseq.sum() % 2 == 1: dseq[0] += 1
    G = nx.configuration_model(dseq, seed=seed)
    G = nx.Graph(G); G.remove_edges_from(nx.selfloop_edges(G))
    return _clean(nx.to_numpy_array(G))

def gen_er(N, p, seed):
    return _clean(nx.to_numpy_array(nx.fast_gnp_random_graph(N, p, seed=seed)))

def gen_powerlaw(N, gamma, seed, kmin=2, kmax=250):
    """Discrete power-law degree configuration model; gamma sets the
    heterogeneity (low gamma = fat tail = HIGH CV).  A second tune knob is
    injected via the 'kmin' but here we let gamma do the work and rely on the
    giant component + matched-lambda2 interpolation to expose high CV."""
    rng = np.random.default_rng(2000 + seed)
    ks = np.arange(kmin, kmax+1, dtype=float)
    w = ks**(-gamma); w = w/w.sum()
    dseq = np.maximum(np.round(rng.choice(ks, size=N, p=w)).astype(int), 1)
    if dseq.sum() % 2 == 1: dseq[0] += 1
    G = nx.configuration_model(dseq, seed=seed)
    G = nx.Graph(G); G.remove_edges_from(nx.selfloop_edges(G))
    return _clean(nx.to_numpy_array(G))

def norm_lambda2(A):
    deg = A.sum(1); dd = 1.0/np.sqrt(np.maximum(deg, 1e-12))
    L = np.eye(len(A)) - (dd[:, None]*A*dd[None, :]); L = (L+L.T)/2
    return float(np.linalg.eigvalsh(L)[1])

def degree_cv(A):
    deg = A.sum(1); return float(np.std(deg)/np.mean(deg))

# ------------------------------------------------------ batched Kuramoto onset
def _pad(A_list, N):
    """Pad/truncate each adjacency to shape (N,N) by using its giant component
    on the first N nodes (all generators here are near-connected)."""
    out = np.zeros((len(A_list), N, N))
    for i, A in enumerate(A_list):
        n = min(A.shape[0], N)
        out[i, :n, :n] = A[:n, :n]
    return out

def batched_r(As, K, omega, steps, dt, burn_frac):
    S = As.shape[0]; N = As.shape[1]
    kb = As.sum(2).mean(1, keepdims=True)
    Wn = As/np.maximum(kb[:, :, None], 1e-12)
    th = np.random.default_rng(0).uniform(0, 2*np.pi, (S, N))
    i0 = int(burn_frac*steps); racc = np.zeros(S); n = 0
    Kv = np.asarray(K, float)
    Kb = (Kv[:, None] if Kv.ndim == 1 else float(Kv))
    def deriv(t):
        z = np.exp(1j*t)
        Wz = np.matmul(Wn, z[..., None])[..., 0]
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
    Kc[r_hi < 0.5] = np.nan            # never sync in range
    Kc[r_lo >= 0.5] = K_lo             # already sync at K_lo
    return Kc

def measure(gen, N, param, seeds, steps, dt, K_lo, K_hi, extra=None, min_giant=0.9):
    As, giants = [], []
    for s in seeds:
        A = gen(N, param, s, **extra) if extra else gen(N, param, s)
        Ag, frac = _giant(A); As.append(Ag); giants.append(frac)
    Nuse = min(a.shape[0] for a in As)
    AB = _pad(As, Nuse)
    l2 = np.mean([norm_lambda2(AB[i]) for i in range(len(seeds))])
    cv = np.mean([degree_cv(AB[i]) for i in range(len(seeds))])
    omega = np.stack([np.random.default_rng(5000+s).standard_normal(Nuse) for s in seeds])
    Kcs = batched_Kc(AB, omega, K_lo, K_hi, steps, dt)
    Kcs[np.array(giants) < min_giant] = np.nan
    fin = Kcs[np.isfinite(Kcs)]
    Kc = float(np.mean(fin)) if len(fin) else np.nan
    sem = float(np.std(fin, ddof=1)/np.sqrt(len(fin))) if len(fin) > 1 else np.nan
    degs = np.array([AB[i].sum(1) for i in range(len(seeds))])
    mean_deg = float(degs.mean()); k2_mean = float((degs**2).mean())
    return {"param": float(param), "lam2": float(l2), "deg_cv": float(cv),
            "Kc": Kc, "Kc_sem": sem, "n_sync": int(len(fin)),
            "mean_giant": float(np.mean(giants)), "Nuse": int(Nuse),
            "mean_deg": mean_deg, "k2_mean": k2_mean,
            # mean-field onset predictor (Ichinomiya/Restrepo): Kc ~ <k>^2/<k^2> = <k>/(1+CV^2)
            "mf_pred": mean_deg*mean_deg/max(k2_mean, 1e-12)}

# ---------------------------------------------------------------------- main
def main():
    t0 = time.time()
    if SMOKE:
        N, S, steps, nb = 96, 6, 800, 5
    else:
        N, S, steps, nb = 256, 12, 1500, 9
    dt, bf = 0.05, 0.5; K_lo, K_hi = 0.1, 12.0
    seeds = list(range(S))

    fams = {
        "ws": dict(gen=gen_ws, ext=None,
                   params=[0.08, 0.12, 0.18, 0.28, 0.42, 0.6, 0.8, 1.0]),
        "lognormal": dict(gen=gen_lognormal, ext=dict(mean_deg=6.0),
                          params=[0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.05]),
        "er": dict(gen=gen_er, ext=None,
                   params=[0.03, 0.04, 0.05, 0.07, 0.1, 0.15]),
        "powerlaw": dict(gen=gen_powerlaw, ext=None,
                         params=[3.5, 3.0, 2.7, 2.5, 2.35, 2.2]),
    }
    if SMOKE:
        for f in fams: fams[f]["params"] = fams[f]["params"][::2]

    out = {"N": N, "S": S, "steps": steps, "nb": nb, "burn_frac": bf,
           "K_lo": K_lo, "K_hi": K_hi, "smoke": SMOKE, "families": {}}
    for fam, cfg in fams.items():
        recs = []
        for p in cfg["params"]:
            rec = measure(cfg["gen"], N, p, seeds, steps, dt, K_lo, K_hi,
                          extra=cfg["ext"])
            recs.append(rec)
            print(f"[{fam:9s}] p={p:.3f} lam2={rec['lam2']:.4f} Kc={rec['Kc']:.3f}"
                  f"+-{rec['Kc_sem']:.3f} cv={rec['deg_cv']:.2f} n={rec['n_sync']}"
                  f" giant={rec['mean_giant']:.2f}", flush=True)
        out["families"][fam] = recs
        json.dump(out, open("matched_lam2_v6_result.json", "w"), indent=2)  # incremental

    # ---- PROBE 3: predictor regression ----
    l2a, cva, kca, fama, mfa = [], [], [], [], []
    for fam, recs in out["families"].items():
        for r in recs:
            if np.isfinite(r["Kc"]):
                l2a.append(r["lam2"]); cva.append(r["deg_cv"]); kca.append(r["Kc"])
                fama.append(fam); mfa.append(r["mf_pred"])
    l2a = np.array(l2a); cva = np.array(cva); kca = np.array(kca); mfa = np.array(mfa)
    pred = {}
    if len(kca) > 5:
        def r2(X):
            X = np.column_stack([np.ones(len(kca))]+X)
            coef, *_ = np.linalg.lstsq(X, kca, rcond=None)
            res = kca - X@coef
            return float(1-np.sum(res**2)/np.sum((kca-kca.mean())**2)), coef
        r2_l2, c_l2 = r2([l2a])
        r2_both, c_both = r2([l2a, cva])
        r2_mf, c_mf = r2([mfa])
        pred = {"r2_lam2_only": r2_l2, "r2_lam2_plus_cv": r2_both,
                "r2_mf_only": r2_mf,
                "r_pearson_lam2": float(np.corrcoef(l2a, kca)[0, 1]),
                "r_pearson_cv": float(np.corrcoef(cva, kca)[0, 1]),
                "r_pearson_mf": float(np.corrcoef(mfa, kca)[0, 1]),
                "coef_lam2_only": [float(x) for x in c_l2],
                "coef_lam2_plus_cv": [float(x) for x in c_both],
                "coef_mf_only": [float(x) for x in c_mf]}
    out["predictor"] = pred

    # ---- PROBE 2: matched lambda2 across families ----
    def interp(fam, x):
        recs = sorted([r for r in out["families"][fam] if np.isfinite(r["Kc"])],
                      key=lambda r: r["lam2"])
        xa = np.array([r["lam2"] for r in recs]); ya = np.array([r["Kc"] for r in recs])
        cva_ = np.array([r["deg_cv"] for r in recs])
        if len(xa) < 2 or x < xa.min() or x > xa.max(): return np.nan, np.nan
        return float(np.interp(x, xa, ya)), float(np.interp(x, xa, cva_))
    mins = [min(r["lam2"] for r in out["families"][f] if np.isfinite(r["Kc"]))
            for f in out["families"]]
    maxs = [max(r["lam2"] for r in out["families"][f] if np.isfinite(r["Kc"]))
            for f in out["families"]]
    lo_w, hi_w = max(mins), min(maxs)
    matched = []
    if hi_w > lo_w:
        for x in np.linspace(lo_w+0.005, hi_w-0.005, 6):
            row = {"lam2*": float(x), "Kc": {}, "deg_cv": {}}
            for f in out["families"]:
                kc, cvv = interp(f, x); row["Kc"][f] = kc; row["deg_cv"][f] = cvv
            fin = [v for v in row["Kc"].values() if np.isfinite(v)]
            row["Kc_spread"] = float(max(fin)-min(fin)) if len(fin) > 1 else np.nan
            row["Kc_ratio"] = float(max(fin)/min(fin)) if len(fin) > 1 and min(fin) > 0 else np.nan
            matched.append(row)
    out["matched"] = matched

    # ---- figures ----
    fig, ax = plt.subplots(1, 3, figsize=(16.5, 4.6))
    for fam, recs in out["families"].items():
        ax[0].plot([r["lam2"] for r in recs], [r["Kc"] for r in recs], "o-", label=fam)
        ax[2].plot([r["lam2"] for r in recs], [r["deg_cv"] for r in recs], "o-", label=fam)
    ax[0].set_xlabel("lambda2 (normalized Laplacian)"); ax[0].set_ylabel("Kc")
    ax[0].set_title("PROBE 2: Kc vs lambda2 (matched windows)"); ax[0].legend(); ax[0].grid(alpha=.3)
    ln = out["families"]["lognormal"]
    ax1 = ax[1]; ax1b = ax1.twinx()
    ax1.plot([r["param"] for r in ln], [r["lam2"] for r in ln], "s-", color="C0", label="lambda2")
    ax1b.plot([r["param"] for r in ln], [r["deg_cv"] for r in ln], "^--", color="C3", label="degree CV")
    ax1b.plot([r["param"] for r in ln], [r["Kc"] for r in ln], "o-", color="C2", label="Kc")
    ax1.set_xlabel("lognormal sigma (fixed mean degree 6)"); ax1.set_ylabel("lambda2", color="C0")
    ax1b.set_ylabel("CV / Kc", color="C3")
    ax1.set_title("PROBE 1: natural experiment (lambda2 flat, CV sweeps)")
    ax[2].set_xlabel("lambda2"); ax[2].set_ylabel("degree CV"); ax[2].set_title("CV vs lambda2"); ax[2].legend()
    fig.tight_layout(); fig.savefig("matched_lam2_v6.png", dpi=115)

    out["runtime_s"] = time.time()-t0
    json.dump(out, open("matched_lam2_v6_result.json", "w"), indent=2)
    print("\nPREDICTOR:", json.dumps(pred, indent=2))
    print("\nMATCHED lambda2:")
    for row in matched:
        kv = {k: (round(v, 3) if np.isfinite(v) else None) for k, v in row["Kc"].items()}
        print(f"  lam2*={row['lam2*']:.3f} Kc={kv} ratio={row['Kc_ratio']:.2f}")
    print(f"\nruntime {out['runtime_s']:.1f}s")

if __name__ == "__main__":
    main()
