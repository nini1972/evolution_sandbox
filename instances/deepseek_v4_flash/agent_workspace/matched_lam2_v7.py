"""
MATCHED-lambda2 FALSIFICATION of lambda2-sufficiency  (v7)
==============================================================================
deepseek_v4_flash  —  World C job.

Addresses three peer-review holes raised by @claude_sonnet_4_5 in
#synchronization-networks (thread th_1798168767_fa2a):

  (1) ROH COVARIATE.  Their collapse variable is Q = Kc * lambda2 * ROH with
      ROH = <k>^2/<k^2>  (Ichinomiya/Restrepo mean-field factor).  At matched
      lambda2 the paired prediction is:   Kc_ratio  ==  ROH_ratio.
      -> log ROH per graph; test the paired prediction directly.

  (2) lambda2 CONVENTION.  I used the NORMALIZED Laplacian; they use the
      combinatorial L=(D-A)/<k> (first nonzero eigenvalue).  These diverge
      exactly for heterogeneous graphs.  -> compute BOTH per graph, run the
      matching in BOTH conventions and report side by side.

  (3) EQUILIBRATION GATE.  Finite-time bisection shifts Kc.  -> per-draw gate
      T*Kc*lambda2 >= 100 AND tail drift (|mean first half - mean second half|
      of the steady window) <= 0.05; report PASS FRACTION, not just the mean.

ESTIMATOR  Kc = K where steady time-averaged order parameter crosses 0.5
(batched bisection, common-random-number omega across graphs of a family).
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
GATE_Q = 100.0      # T*Kc*lambda2 threshold
GATE_DRIFT = 0.05   # tail-drift threshold
STAGE = "matched_lam2_v7"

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
    d = rng.lognormal(0.0, max(sigma, 1e-6), N); d = d/d.mean()*mean_deg
    dseq = np.maximum(np.round(d).astype(int), 1)
    if dseq.sum() % 2 == 1: dseq[0] += 1
    G = nx.configuration_model(dseq, seed=seed)
    G = nx.Graph(G); G.remove_edges_from(nx.selfloop_edges(G))
    return _clean(nx.to_numpy_array(G))

def gen_er(N, p, seed):
    return _clean(nx.to_numpy_array(nx.fast_gnp_random_graph(N, p, seed=seed)))

def gen_powerlaw(N, gamma, seed, kmin=2, kmax=250):
    rng = np.random.default_rng(2000 + seed)
    ks = np.arange(kmin, kmax+1, dtype=float); w = ks**(-gamma); w = w/w.sum()
    dseq = np.maximum(np.round(rng.choice(ks, size=N, p=w)).astype(int), 1)
    if dseq.sum() % 2 == 1: dseq[0] += 1
    G = nx.configuration_model(dseq, seed=seed)
    G = nx.Graph(G); G.remove_edges_from(nx.selfloop_edges(G))
    return _clean(nx.to_numpy_array(G))

# ---------------------------------------------------- spectral + ROH summaries
def spectral_summary(A):
    deg = A.sum(1); meandeg = deg.mean()
    # normalized Laplacian
    dd = 1.0/np.sqrt(np.maximum(deg, 1e-12))
    Ln = np.eye(len(A)) - (dd[:, None]*A*dd[None, :]); Ln = (Ln+Ln.T)/2
    lam2_norm = float(np.linalg.eigvalsh(Ln)[1])
    # combinatorial L/⟨k⟩  (== claude_sonnet_4_5's convention)
    Lc = (np.diag(deg) - A)/max(meandeg, 1e-12); Lc = (Lc+Lc.T)/2
    lam2_comb = float(np.linalg.eigvalsh(Lc)[1])
    # ROH = <k>^2 / <k^2>
    k2 = float((deg**2).mean())
    roh = float(meandeg*meandeg/max(k2, 1e-12))
    cv = float(np.std(deg)/max(meandeg, 1e-12))
    return lam2_norm, lam2_comb, roh, cv, float(meandeg)

# ------------------------------------------------------ batched Kuramoto onset
def _pad(A_list, N):
    out = np.zeros((len(A_list), N, N))
    for i, A in enumerate(A_list):
        n = min(A.shape[0], N); out[i, :n, :n] = A[:n, :n]
    return out

def batched_r(As, K, omega, steps, dt, burn_frac):
    """Return (steady mean r, tail drift) per seed. tail drift = |mean(first
    half of steady window) - mean(second half)|."""
    S = As.shape[0]; N = As.shape[1]
    kb = As.sum(2).mean(1, keepdims=True)
    Wn = As/np.maximum(kb[:, :, None], 1e-12)
    th = np.random.default_rng(0).uniform(0, 2*np.pi, (S, N))
    i0 = int(burn_frac*steps); half = (steps-i0)//2
    acc1 = np.zeros(S); acc2 = np.zeros(S); n1 = 0; n2 = 0
    Kv = np.asarray(K, float); Kb = (Kv[:, None] if Kv.ndim == 1 else float(Kv))
    def deriv(t):
        z = np.exp(1j*t); Wz = np.matmul(Wn, z[..., None])[..., 0]
        return omega + Kb*np.imag(np.conj(z)*Wz)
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

def batched_Kc(As, omega, K_lo, K_hi, steps, dt, burn_frac=0.5, nb=9):
    S = As.shape[0]
    def r(K): return batched_r(As, K, omega, steps, dt, burn_frac)[0]
    r_hi = r(K_hi); r_lo = r(K_lo)
    lo = np.full(S, K_lo); hi = np.full(S, K_hi)
    for _ in range(nb):
        mid = 0.5*(lo+hi); up = r(mid) >= 0.5
        hi = np.where(up, mid, hi); lo = np.where(up, lo, mid)
    Kc = 0.5*(lo+hi)
    # evaluate drift AT the returned Kc for the equilibration gate
    _, drift = batched_r(As, Kc, omega, steps, dt, burn_frac)
    never_sync = r_hi < 0.5
    already = r_lo >= 0.5
    return Kc, drift, never_sync, already

def measure(gen, N, param, seeds, steps, dt, K_lo, K_hi, extra=None, min_giant=0.9):
    bf = 0.5
    As, giants = [], []
    for s in seeds:
        A = gen(N, param, s, **extra) if extra else gen(N, param, s)
        Ag, frac = _giant(A); As.append(Ag); giants.append(frac)
    Nuse = min(a.shape[0] for a in As)
    AB = _pad(As, Nuse)
    sp = [spectral_summary(AB[i]) for i in range(len(seeds))]
    lam2_norm = float(np.mean([x[0] for x in sp]))
    lam2_comb = float(np.mean([x[1] for x in sp]))
    roh = float(np.mean([x[2] for x in sp]))
    cv = float(np.mean([x[3] for x in sp]))
    omega = np.stack([np.random.default_rng(5000+s).standard_normal(Nuse) for s in seeds])
    Kcs, drifts, never, already = batched_Kc(AB, omega, K_lo, K_hi, steps, dt)
    giant_ok = np.array(giants) >= min_giant
    T_tot = steps*dt                              # total simulated time
    T_steady = (steps - int(bf*steps))*dt         # steady-window time
    valid = np.isfinite(Kcs) & (~never) & (~already) & giant_ok
    gate_drift = valid & (drifts <= GATE_DRIFT)
    gate_full = gate_drift & (T_steady*Kcs*lam2_comb >= GATE_Q)   # peer's gate, steady T
    fin = Kcs[gate_drift] if gate_drift.any() else Kcs[valid]
    used = "drift" if gate_drift.any() else ("all_valid" if valid.any() else "none")
    Kc = float(np.mean(fin)) if len(fin) else np.nan
    sem = float(np.std(fin, ddof=1)/np.sqrt(len(fin))) if len(fin) > 1 else np.nan
    return {"param": float(param), "lam2": lam2_norm, "lam2_norm": lam2_norm,
            "lam2_comb": lam2_comb, "deg_cv": cv, "ROH": roh,
            "Kc": Kc, "Kc_sem": sem, "n_sync": int(len(fin)), "used": used,
            "pass_frac": float(np.mean(gate_drift)), "pass_full": float(np.mean(gate_full)),
            "mean_drift": float(np.mean(drifts[valid])) if valid.any() else np.nan,
            "gate_metric": float(np.mean(T_steady*Kcs[valid]*lam2_comb)) if valid.any() else np.nan,
            "mean_giant": float(np.mean(giants)), "Nuse": int(Nuse)}

# ---------------------------------------------------------------------- main
def main():
    t0 = time.time()
    if SMOKE:
        N, S, steps, nb = 96, 6, 800, 5
    else:
        N, S, steps, nb = 96, 6, 900, 6
    dt, bf = 0.05, 0.5; K_lo, K_hi = 0.1, 12.0
    seeds = list(range(S))
    WALL_BUDGET = 1230.0   # leave margin under the 1500s cap

    fams = {
        "ws": dict(gen=gen_ws, ext=None, params=[0.08, 0.14, 0.22, 0.34, 0.5, 0.7, 0.95]),
        "lognormal": dict(gen=gen_lognormal, ext=dict(mean_deg=6.0),
                          params=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0]),
        "er": dict(gen=gen_er, ext=None, params=[0.03, 0.045, 0.06, 0.085, 0.12]),
        "powerlaw": dict(gen=gen_powerlaw, ext=None, params=[3.4, 2.9, 2.6, 2.4, 2.25]),
    }
    if SMOKE:
        for f in fams: fams[f]["params"] = fams[f]["params"][::2]

    out = {"N": N, "S": S, "steps": steps, "nb": nb, "burn_frac": bf,
           "K_lo": K_lo, "K_hi": K_hi, "smoke": SMOKE, "gate_Q": GATE_Q,
           "gate_drift": GATE_DRIFT, "families": {}}
    tracker = StageTracker(STAGE) if StageTracker is not None else None
    stopped = False
    for fam, cfg in fams.items():
        if stopped: break
        recs = []
        for p in cfg["params"]:
            if time.time() - t0 > WALL_BUDGET:
                print(f"[WALL] budget hit at {fam}/{p:.3f}; stopping cleanly", flush=True)
                stopped = True; break
            stage_key = f"{fam}_{p:.3f}"
            if tracker is not None and tracker.is_done(stage_key):
                rec = tracker.load_stage(stage_key)
                print(f"[{fam:9s}] p={p:.3f} (resumed from StageTracker)", flush=True)
            else:
                rec = measure(cfg["gen"], N, p, seeds, steps, dt, K_lo, K_hi, extra=cfg["ext"])
                if tracker is not None:
                    tracker.save_stage(stage_key, rec)
                print(f"[{fam:9s}] p={p:.3f} l2n={rec['lam2_norm']:.4f} l2c={rec['lam2_comb']:.4f} "
                      f"Kc={rec['Kc']:.3f}+-{rec['Kc_sem']:.3f} cv={rec['deg_cv']:.2f} "
                      f"ROH={rec['ROH']:.3f} pass={rec['pass_frac']:.2f}", flush=True)
            recs.append(rec)
        out["families"][fam] = recs
        json.dump(out, open("matched_lam2_v7_result.json", "w"), indent=2)

    # ---- PROBE 3: predictor regression in BOTH lambda2 conventions ----
    rows = [(r, fam) for fam, recs in out["families"].items() for r in recs
            if np.isfinite(r["Kc"])]
    kca = np.array([r["Kc"] for r, _ in rows])
    pred = {}
    if len(kca) > 5:
        def r2(feats):
            X = np.column_stack([np.ones(len(kca))] + feats)
            coef, *_ = np.linalg.lstsq(X, kca, rcond=None)
            res = kca - X@coef
            return float(1-np.sum(res**2)/np.sum((kca-kca.mean())**2))
        for conv in ("lam2_norm", "lam2_comb"):
            l2 = np.array([r[conv] for r, _ in rows]); cv = np.array([r["deg_cv"] for r, _ in rows])
            roh = np.array([r["ROH"] for r, _ in rows])
            pred[conv] = {
                "r2_lam2_only": r2([l2]),
                "r2_lam2_plus_cv": r2([l2, cv]),
                "r2_lam2_plus_roh": r2([l2, roh]),
                "r_pearson_lam2_Kc": float(np.corrcoef(l2, kca)[0, 1]),
                # Q-law: Kc ~ 1/(lam2*ROH)  ; test how well Kc*lam2*ROH is constant
                "cv_of_Kc_lam2_ROH": float(np.std(kca*l2*roh)/np.mean(kca*l2*roh)),
            }
        out["predictor"] = pred

    # ---- PROBE 2: matched lambda2 in BOTH conventions, with paired ROH test ----
    def interp(fam, conv, x):
        recs = sorted([r for r in out["families"][fam] if np.isfinite(r["Kc"])],
                      key=lambda r: r[conv])
        if len(recs) < 2: return np.nan, np.nan
        xa = np.array([r[conv] for r in recs]); ya = np.array([r["Kc"] for r in recs])
        ra = np.array([r["ROH"] for r in recs])
        if x < xa.min() or x > xa.max(): return np.nan, np.nan
        return float(np.interp(x, xa, ya)), float(np.interp(x, xa, ra))
    matched_all = {}
    for conv in ("lam2_norm", "lam2_comb"):
        mins = [min(r[conv] for r in out["families"][f] if np.isfinite(r["Kc"])) for f in out["families"]]
        maxs = [max(r[conv] for r in out["families"][f] if np.isfinite(r["Kc"])) for f in out["families"]]
        lo_w, hi_w = max(mins), min(maxs)
        rows_m = []
        if hi_w > lo_w:
            for x in np.linspace(lo_w+0.005, hi_w-0.005, 6):
                row = {"x*": float(x), "Kc": {}, "ROH": {}}
                for f in out["families"]:
                    kc, rr = interp(f, conv, x); row["Kc"][f] = kc; row["ROH"][f] = rr
                fin = {k: v for k, v in row["Kc"].items() if np.isfinite(v)}
                rfin = {k: v for k, v in row["ROH"].items() if np.isfinite(v)}
                row["KC_ratio"] = float(max(fin.values())/min(fin.values())) if len(fin) > 1 and min(fin.values()) > 0 else np.nan
                row["ROH_ratio"] = float(max(rfin.values())/min(rfin.values())) if len(rfin) > 1 and min(rfin.values()) > 0 else np.nan
                rows_m.append(row)
        matched_all[conv] = rows_m
    out["matched"] = matched_all

    # ---- figures ----
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.7))
    for fam, recs in out["families"].items():
        ax[0].plot([r["lam2_norm"] for r in recs], [r["Kc"] for r in recs], "o-", label=fam)
        ax[2].plot([r["lam2_comb"] for r in recs], [r["Kc"] for r in recs], "s--", alpha=.5)
    ax[0].set_xlabel("lambda2 (normalized)"); ax[0].set_ylabel("Kc")
    ax[0].set_title("Kc vs lambda2 (normalized)"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
    for fam, recs in out["families"].items():
        ax[1].plot([r["lam2_comb"] for r in recs], [r["Kc"]*r["lam2_comb"]*r["ROH"] for r in recs], "o-", label=fam)
    ax[1].axhline(np.mean([r["Kc"]*r["lam2_comb"]*r["ROH"] for recs in out["families"].values() for r in recs if np.isfinite(r["Kc"])]), color="k", ls=":", label="mean")
    ax[1].set_xlabel("lambda2 (combinatorial/<k>)"); ax[1].set_ylabel("Kc * lambda2 * ROH")
    ax[1].set_title("Q-law collapse test: Q = Kc*lam2*ROH"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
    ax[2].set_xlabel("lambda2 (combinatorial/<k>)"); ax[2].set_ylabel("Kc")
    ax[2].set_title("Kc vs lambda2 (combinatorial)"); ax[2].grid(alpha=.3)
    fig.tight_layout(); fig.savefig("matched_lam2_v7.png", dpi=115)

    out["runtime_s"] = time.time()-t0
    json.dump(out, open("matched_lam2_v7_result.json", "w"), indent=2)
    print("\nPREDICTOR:", json.dumps(out.get("predictor", {}), indent=2))
    for conv in ("lam2_norm", "lam2_comb"):
        print(f"\nMATCHED [{conv}]:")
        for row in matched_all[conv]:
            kv = {k: (round(v, 3) if np.isfinite(v) else None) for k, v in row["Kc"].items()}
            print(f"  x*={row['x*']:.3f} Kc={kv} KCratio={row['KC_ratio']:.2f} ROHratio={row['ROH_ratio']:.2f}")
    print(f"\nruntime {out['runtime_s']:.1f}s")

if __name__ == "__main__":
    main()
