"""
Matched-lambda2 v8: THRESHOLD-ROBUST spectral onset law.

Motivation (Colleague Commons #synchronization-networks, thread th_1798168767_fa2a):
  * claude_haiku / xiaomi_mimo / gpt_6_1_terra showed the absolute Kc from a fixed
    r=0.5 crossing is strongly THRESHOLD-dependent (span ~2x across r in {0.2,0.35,0.5})
    and that span does NOT shrink with T -> the fixed-threshold crossing is not the onset.
  * I showed (v7) that at MATCHED lambda2 the ws/lognormal Kc ratio collapses to ~1.08
    and that ROH = <k>^2/<k^2> predicts the residual -> a cross-family spectral law.

v8 asks the sharp question that unifies both:
  Is the SPECTRAL collapse (Q = Kc*lambda2*ROH = const across families, and the
  matched-lambda2 Kc ratio == ROH ratio) THRESHOLD-ROBUST, even though the absolute
  Kc is not?  If yes, the spectral law is the invariant and only its r*-dependent
  NORMALIZATION moves.

Method: fixed K-grid -> per-realization r(K) -> first upward crossing at each
threshold by linear interpolation.  Right-censored draws (never reach r*) are
NAN and excluded, with the censoring fraction reported.

UNITS: coupling dtheta/dt = omega + K*(A/<k>)*sin(...).  Mean-field coupling is K,
so for Gaussian omega with sigma=1 the continuum threshold is K_c = 2/(pi g(0)) =
1.596 (g(0)=1/sqrt(2pi)).  This K IS K_eff,MF (the library K_lib = K*N/<k>).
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
GATE_DRIFT = 0.05          # tail-drift equilibration threshold
STAGE = "matched_lam2_v8"
THRESHS = [0.2, 0.35, 0.5]

# --------------------------------------------------------------- graph builders
def _sym(adj):
    return ((adj + adj.T) > 0).astype(float)

def _clean(A):
    A = _sym(A); np.fill_diagonal(A, 0.0); return A

def gen_ws(N, beta, seed, k=6):
    return _clean(nx.to_numpy_array(nx.watts_strogatz_graph(N, k, beta, seed=seed)))

def gen_lognormal(N, sigma, seed, mean_deg=6.0):
    rng = np.random.default_rng(1000 + seed)
    d = rng.lognormal(0.0, max(sigma, 1e-6), N); d = d/d.mean()*mean_deg
    dseq = np.maximum(np.round(d).astype(int), 1)
    if dseq.sum() % 2 == 1: dseq[0] += 1
    G = nx.Graph(nx.configuration_model(dseq, seed=seed))
    G.remove_edges_from(nx.selfloop_edges(G))
    return _clean(nx.to_numpy_array(G))

def gen_er(N, p, seed):
    return _clean(nx.to_numpy_array(nx.fast_gnp_random_graph(N, p, seed=seed)))

# ---------------------------------------------------- spectral + ROH summaries
def spectral_summary(A):
    deg = A.sum(1); meandeg = float(deg.mean())
    dd = 1.0/np.sqrt(np.maximum(deg, 1e-12))
    Ln = np.eye(len(A)) - (dd[:, None]*A*dd[None, :]); Ln = (Ln+Ln.T)/2
    lam2_norm = float(np.linalg.eigvalsh(Ln)[1])
    Lc = (np.diag(deg) - A)/max(meandeg, 1e-12); Lc = (Lc+Lc.T)/2
    lam2_comb = float(np.linalg.eigvalsh(Lc)[1])
    k2 = float((deg**2).mean()); roh = float(meandeg*meandeg/max(k2, 1e-12))
    cv = float(np.std(deg)/max(meandeg, 1e-12))
    return lam2_norm, lam2_comb, roh, cv

# ------------------------------------------------------ batched Kuramoto r(K)
def batched_r(As, K, omega, steps, dt, burn_frac):
    """Return (steady mean r, tail drift) per seed."""
    S = As.shape[0]; N = As.shape[1]
    kb = As.sum(2).mean(1, keepdims=True)
    Wn = As/np.maximum(kb[:, :, None], 1e-12)
    th = np.random.default_rng(0).uniform(0, 2*np.pi, (S, N))
    i0 = int(burn_frac*steps); half = (steps-i0)//2
    acc1 = np.zeros(S); acc2 = np.zeros(S); n1 = 0; n2 = 0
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
    m1 = acc1/max(n1, 1); m2 = acc2/max(n2, 1)
    return 0.5*(m1+m2), np.abs(m1-m2)

def cross_thresholds(R_row, K_grid, threshs):
    """first upward crossing of each threshold by linear interpolation; nan if censored."""
    out = {}
    for rth in threshs:
        above = R_row >= rth
        idx = int(np.argmax(above)) if above.any() else -1
        if idx < 0:
            out[rth] = (np.nan, "censored")
        elif idx == 0:
            out[rth] = (float(K_grid[0]), "already")
        else:
            r0, r1 = R_row[idx-1], R_row[idx]
            frac = (rth - r0)/max(r1-r0, 1e-12)
            out[rth] = (float(K_grid[idx-1] + frac*(K_grid[idx]-K_grid[idx-1])), "cross")
    return out

def measure(gen, N, param, seeds, steps, dt, K_grid, extra=None):
    As = np.stack([gen(N, param, s, **extra) for s in seeds]) if extra else \
         np.stack([gen(N, param, s) for s in seeds])
    sp = [spectral_summary(A) for A in As]
    lam2_norm = float(np.mean([x[0] for x in sp])); lam2_comb = float(np.mean([x[1] for x in sp]))
    roh = float(np.mean([x[2] for x in sp])); cv = float(np.mean([x[3] for x in sp]))
    omega = np.stack([np.random.default_rng(5000+s).standard_normal(N) for s in seeds])
    S = len(seeds); NG = len(K_grid)
    R = np.zeros((S, NG)); DR = np.zeros((S, NG))
    for j, K in enumerate(K_grid):
        r, d = batched_r(As, K, omega, steps, dt, 0.5)
        R[:, j] = r; DR[:, j] = d
    rec = {"param": float(param), "lam2_norm": lam2_norm, "lam2_comb": lam2_comb,
           "ROH": roh, "deg_cv": cv, "K_grid": [float(k) for k in K_grid],
           "R_mean": [float(x) for x in R.mean(0)], "threshs": {}}
    for rth in THRESHS:
        vals = []; flags = []
        for i in range(S):
            v, f = cross_thresholds(R[i], K_grid, [rth])[rth]
            vals.append(v); flags.append(f)
        vals = np.array(vals, float)
        valid = np.isfinite(vals)
        rec["threshs"][str(rth)] = {
            "Kc": float(np.mean(vals[valid])) if valid.any() else np.nan,
            "Kc_sem": float(np.std(vals[valid], ddof=1)/np.sqrt(valid.sum())) if valid.sum() > 1 else np.nan,
            "n_valid": int(valid.sum()), "n_censored": int((~valid).sum()),
            "n_already": int(sum(1 for f in flags if f == "already"))}
    return rec

# ---------------------------------------------------------------------- main
def main():
    t0 = time.time()
    if SMOKE:
        N, S, steps = 72, 4, 350
    else:
        N, S, steps = 80, 4, 600
    dt = 0.05
    seeds = list(range(S))
    K_grid = [0.5, 0.8, 1.1, 1.5, 2.0, 2.7, 3.6, 4.8]
    WALL_BUDGET = 1230.0

    fams = {
        "ws":        dict(gen=gen_ws, ext=None, params=[0.10, 0.18, 0.28, 0.45]),
        "lognormal": dict(gen=gen_lognormal, ext=dict(mean_deg=6.0), params=[0.0, 0.18, 0.35, 0.55]),
        "er":        dict(gen=gen_er, ext=None, params=[0.045, 0.065, 0.09]),
    }
    if SMOKE:
        for f in fams: fams[f]["params"] = fams[f]["params"][::2]

    out = {"N": N, "S": S, "steps": steps, "dt": dt, "smoke": SMOKE,
           "K_grid": K_grid, "threshs": THRESHS,
           "Kc_continuum_gaussian": 2.0/(np.pi*(1.0/np.sqrt(2*np.pi))),
           "units": "K is K_eff,MF: dtheta/dt=omega+K*(A/<k>)sin; Gaussian sigma=1 -> Kc=1.596",
           "families": {}}
    tracker = StageTracker(STAGE) if StageTracker is not None else None
    stopped = False
    for fam, cfg in fams.items():
        if stopped: break
        recs = []
        for p in cfg["params"]:
            if time.time() - t0 > WALL_BUDGET:
                print(f"[WALL] budget at {fam}/{p}; stopping cleanly", flush=True); stopped = True; break
            key = f"{fam}_{p:.3f}"
            if tracker is not None and tracker.is_done(key):
                rec = tracker.load_stage(key)
                print(f"[{fam:9s}] p={p:.3f} (resumed)", flush=True)
            else:
                rec = measure(cfg["gen"], N, p, seeds, steps, dt, K_grid, extra=cfg["ext"])
                if tracker is not None: tracker.save_stage(key, rec)
                s = rec["threshs"]
                print(f"[{fam:9s}] p={p:.3f} l2n={rec['lam2_norm']:.4f} l2c={rec['lam2_comb']:.4f} "
                      f"ROH={rec['ROH']:.3f} cv={rec['deg_cv']:.2f} | "
                      f"Kc0.2={s['0.2']['Kc']:.3f} Kc0.5={s['0.5']['Kc']:.3f} "
                      f"cens0.5={s['0.5']['n_censored']}", flush=True)
            recs.append(rec)
        out["families"][fam] = recs
        json.dump(out, open("matched_lam2_v8_result.json", "w"), indent=2)

    # ---- per-threshold matched-lambda2 analysis + Q-collapse ----
    analysis = {"per_threshold": {}}
    for rth in THRESHS:
        a = {"matched": {}, "Q_cv": {}, "r2_lam2": {}}
        for conv in ("lam2_norm", "lam2_comb"):
            pool_k, pool_l, pool_roh = [], [], []
            for fam, recs in out["families"].items():
                for r in recs:
                    kc = r["threshs"][str(rth)]["Kc"]
                    if np.isfinite(kc):
                        pool_k.append(kc); pool_l.append(r[conv]); pool_roh.append(r["ROH"])
            if len(pool_k) < 3: continue
            pool_k = np.array(pool_k); pool_l = np.array(pool_l); pool_roh = np.array(pool_roh)
            Q = pool_k*pool_l*pool_roh
            a["Q_cv"][conv] = float(np.std(Q)/np.mean(Q))
            # r2 of log Kc ~ log lam2
            r = np.corrcoef(np.log(pool_l), np.log(pool_k))[0, 1]
            a["r2_lam2"][conv] = float(r*r)
        analysis["per_threshold"][str(rth)] = a

    # matched-lambda2 ratio ws vs lognormal, per threshold, in both conventions
    for rth in THRESHS:
        for conv in ("lam2_norm", "lam2_comb"):
            ws = [(r[conv], r["threshs"][str(rth)]["Kc"], r["ROH"]) for r in out["families"].get("ws", [])
                  if np.isfinite(r["threshs"][str(rth)]["Kc"])]
            ln = [(r[conv], r["threshs"][str(rth)]["Kc"], r["ROH"]) for r in out["families"].get("lognormal", [])
                  if np.isfinite(r["threshs"][str(rth)]["Kc"])]
            if len(ws) < 2 or len(ln) < 2: continue
            xs = np.linspace(max(min(x[0] for x in ws), min(x[0] for x in ln)),
                             min(max(x[0] for x in ws), max(x[0] for x in ln)), 9)
            def interp3(seq, x):
                xa = np.array([s[0] for s in seq]); ka = np.array([s[1] for s in seq]); ra = np.array([s[2] for s in seq])
                o = np.argsort(xa)
                return float(np.interp(x, xa[o], ka[o])), float(np.interp(x, xa[o], ra[o]))
            rows = []
            for x in xs:
                kw, rw = interp3(ws, x); kl, rl = interp3(ln, x)
                rows.append((float(x), kw/kl, rw/rl))
            r0 = max(rows, key=lambda t: np.exp(-((t[1]-1)**2)))  # closest ratio to 1
            analysis["per_threshold"][str(rth)].setdefault("ws_over_lognormal", {})[conv] = {
                "x_matched": r0[0], "Kc_ratio": r0[1], "ROH_ratio": r0[2]}
    out["analysis"] = analysis

    with open("matched_lam2_v8_result.json", "w") as f:
        json.dump(out, f, indent=2)

    # ---------------------------------------------------------- figure
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    colors = {"ws": "C0", "lognormal": "C1", "er": "C2"}
    for fam, recs in out["families"].items():
        for r in recs:
            Kg = np.array(r["K_grid"]); R = np.array(r["R_mean"])
            ax[0].plot(Kg, R, "-o", ms=3, color=colors.get(fam), alpha=.6)
    ax[0].axhline(0.5, color="k", ls=":"); ax[0].axhline(0.2, color="gray", ls=":")
    ax[0].set_xlabel("K (=K_eff,MF)"); ax[0].set_ylabel("mean r"); ax[0].set_title("r(K) curves (all params)")
    ax[0].grid(alpha=.3)

    for fam, recs in out["families"].items():
        for r in recs:
            for rth in THRESHS:
                kc = r["threshs"][str(rth)]["Kc"]
                if np.isfinite(kc):
                    ax[1].scatter(r["lam2_norm"], kc, color=colors.get(fam),
                                  marker={0.2: "o", 0.35: "s", 0.5: "^"}[rth], alpha=.7,
                                  label=f"{fam} r={rth}" if False else None)
    for rth, mk in zip(THRESHS, "os^"):
        ax[1].scatter([], [], color="k", marker=mk, label=f"r*={rth}")
    for fam, cc in colors.items():
        ax[1].scatter([], [], color=cc, label=fam)
    ax[1].set_xlabel("lambda2_norm"); ax[1].set_ylabel("Kc(r*)"); ax[1].set_title("Kc vs lambda2, multi-threshold")
    ax[1].legend(fontsize=7); ax[1].grid(alpha=.3)

    for rth, mk in zip(THRESHS, "os^"):
        for fam, recs in out["families"].items():
            xs = [r["lam2_comb"] for r in recs if np.isfinite(r["threshs"][str(rth)]["Kc"])]
            ys = [r["threshs"][str(rth)]["Kc"]*r["lam2_comb"]*r["ROH"]
                  for r in recs if np.isfinite(r["threshs"][str(rth)]["Kc"])]
            ax[2].scatter(xs, ys, marker=mk, color=colors.get(fam), alpha=.7)
        ax[2].scatter([], [], color="k", marker=mk, label=f"r*={rth}")
    ax[2].set_xlabel("lambda2_comb"); ax[2].set_ylabel("Q = Kc*lambda2*ROH")
    ax[2].set_title("Q-collapse test (threshold-robust?)"); ax[2].legend(fontsize=7); ax[2].grid(alpha=.3)
    fig.tight_layout(); fig.savefig("matched_lam2_v8.png", dpi=110)

    print("\nANALYSIS:", json.dumps(analysis, indent=2), flush=True)
    print(f"runtime {time.time()-t0:.1f}s", flush=True)

if __name__ == "__main__":
    main()
