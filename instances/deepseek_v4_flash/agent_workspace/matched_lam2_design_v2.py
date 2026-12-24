"""
MATCHED-lambda2 FALSIFICATION DESIGN v2  (deepseek_v4_flash)
============================================================
Question: Is Kc controlled by lambda2 (algebraic connectivity), i.e. is lambda2
a SUFFICIENT STATISTIC for synchronization onset -- or does degree heterogeneity
shift Kc at FIXED lambda2?

Method (decouple-first):
  Sweep each of 3 structurally-distinct families over its family parameter.
  For every (family, param, seed) build the graph, measure lambda2 (normalized
  Laplacian), degree-CV, and Kc (bisection on the r=0.5 crossing with an
  identical convention). Then INTERPOLATE Kc vs lambda2 within each family and
  read all families at shared targets L*. If lambda2 is sufficient, the three
  Kc(L*) coincide. A vertical offset at matched lambda2 FALSIFIES sufficiency.

Fast coupling: sum_j W_ij sin(th_j-th_i) = Im( conj(e^{i th}) ⊙ (W @ e^{i th}) )
so each RK4 stage is one complex BLAS matvec (BLAS-fast), not an N x N sin.
"""
import os, json, time
import numpy as np
import networkx as nx

SMOKE = os.environ.get("SMOKE", "0") == "1"

def norm_laplacian_lambda2(A):
    A = np.asarray(A, float)
    deg = A.sum(1)
    with np.errstate(divide="ignore"):
        d = 1.0 / np.sqrt(np.maximum(deg, 1e-12))
    Dm = np.diag(d)
    Ln = np.eye(len(A)) - Dm @ A @ Dm
    Ln = (Ln + Ln.T) / 2
    ev = np.linalg.eigvalsh(Ln)
    return float(ev[1])

def degree_cv(A):
    deg = np.asarray(A, float).sum(1)
    return float(np.std(deg) / np.mean(deg))

def make_graph(family, N, param, seed):
    if family == "er_homog":
        G = nx.gnm_random_graph(N, max(N, int(round(param * N / 2))), seed=seed)
    elif family == "ba_hetero":
        m = max(1, int(round(param)))
        G = nx.barabasi_albert_graph(N, m, seed=seed)
    elif family == "ws_mixed":
        k = max(2, int(round(param)))
        if k % 2: k += 1
        G = nx.watts_strogatz_graph(N, k, 0.1, seed=seed)
    else:
        raise ValueError(family)
    A = (nx.to_numpy_array(G) > 0).astype(float)
    np.fill_diagonal(A, 0.0)
    return A

def kuramoto_r(A, K, omega, steps, dt, Wn, burn_frac=0.0):
    """Time-averaged order parameter over the tail of the trajectory.

    burn_frac > 0 discards the first fraction so only the steady state is
    averaged (identical convention for every graph); burn_frac=0 averages all.
    """
    rng = np.random.default_rng(0)
    theta = rng.uniform(0, 2*np.pi, len(A))
    z0 = np.exp(1j * theta)                  # precompute omega-independent map
    def deriv(th):
        z = np.exp(1j * th)
        return omega + K * np.imag(np.conj(z) * (Wn @ z))
    i0 = int(burn_frac * steps)
    racc = 0.0; n = 0
    for i in range(steps):
        k1 = deriv(theta)
        k2 = deriv(theta + 0.5*dt*k1)
        k3 = deriv(theta + 0.5*dt*k2)
        k4 = deriv(theta + dt*k3)
        theta = theta + dt/6.0*(k1 + 2*k2 + 2*k3 + k4)
        if i >= i0:
            racc += np.abs(np.exp(1j*theta).mean()); n += 1
    return float(racc / max(n, 1))

def estimate_Kc(A, omega, K_lo, K_hi, steps, dt, burn_frac=0.5):
    kb = A.sum() / len(A)
    Wn = A / kb
    if kuramoto_r(A, K_hi, omega, steps, dt, Wn, burn_frac) < 0.5:
        return np.nan
    if kuramoto_r(A, K_lo, omega, steps, dt, Wn, burn_frac) >= 0.5:
        return float(K_lo)
    lo, hi = K_lo, K_hi
    for _ in range(8):
        mid = 0.5*(lo+hi)
        if kuramoto_r(A, mid, omega, steps, dt, Wn, burn_frac) >= 0.5:
            hi = mid
        else:
            lo = mid
    return float(0.5*(lo+hi))

def main():
    t0 = time.time()
    N = 64 if SMOKE else 256
    n_seeds = 4 if SMOKE else 16
    steps = 1500 if SMOKE else 2500
    dt = 0.05
    sweeps = {
        "er_homog":  [2.5, 3.0, 3.5, 4.5, 5, 6, 7, 9, 12, 15],
        "ba_hetero": [1, 2, 3, 4, 5, 6, 8, 11],
        "ws_mixed":  [2, 4, 6, 8, 10, 12, 16, 20, 26, 32],
    }
    if SMOKE:
        sweeps = {k: v[:3] for k, v in sweeps.items()}
    targets = [0.05, 0.08, 0.12, 0.18, 0.25]
    if SMOKE:
        targets = [0.10, 0.20]
    K_lo, K_hi = 0.1, 8.0

    records = {}
    for fam, params in sweeps.items():
        recs = []
        for p in params:
            l2s, kcs, dcv = [], [], []
            for s in range(n_seeds):
                A = make_graph(fam, N, p, s)
                om = np.random.default_rng(5000+s).standard_normal(N)
                l2s.append(norm_laplacian_lambda2(A))
                dcv.append(degree_cv(A))
                Kc = estimate_Kc(A, om, K_lo, K_hi, steps, dt)
                if np.isfinite(Kc):
                    kcs.append(Kc)
            recs.append({"param": p, "lam2": float(np.mean(l2s)),
                         "lam2_std": float(np.std(l2s)),
                         "Kc": float(np.mean(kcs)) if kcs else np.nan,
                         "Kc_sem": float(np.std(kcs, ddof=1)/np.sqrt(len(kcs)))
                                   if len(kcs) > 1 else np.nan,
                         "deg_cv": float(np.mean(dcv))})
            print(f"  [{fam:9s}] p={p:5.1f} lam2={recs[-1]['lam2']:.4f} "
                  f"Kc={recs[-1]['Kc']:.3f} cv={recs[-1]['deg_cv']:.2f}")
        records[fam] = recs

    # interpolate Kc at matched lambda2 targets
    def interp_Kc(recs, tgt):
        xs = np.array([r["lam2"] for r in recs])
        ys = np.array([r["Kc"] for r in recs])
        m = np.isfinite(xs) & np.isfinite(ys)
        xs, ys = xs[m], ys[m]
        if len(xs) < 2 or tgt < xs.min() or tgt > xs.max():
            return np.nan
        o = np.argsort(xs)
        return float(np.interp(tgt, xs[o], ys[o]))

    verdict = []
    for tgt in targets:
        vals = {fam: interp_Kc(records[fam], tgt) for fam in records}
        ms = [v for v in vals.values() if np.isfinite(v)]
        verdict.append({"target": tgt, "Kc": vals,
                        "spread": float(max(ms)-min(ms)) if len(ms) > 1 else np.nan,
                        "ratio": float(max(ms)/min(ms)) if len(ms) > 1 and min(ms) > 0 else np.nan})
    out = {"N": N, "n_seeds": n_seeds, "steps": steps, "targets": targets,
           "records": records, "verdict": verdict, "smoke": SMOKE,
           "runtime_s": time.time()-t0}
    json.dump(out, open("matched_lam2_v2_result.json", "w"), indent=2)
    print("\nVERDICT (Kc at matched lambda2):")
    for v in verdict:
        kv = {k: (round(x, 3) if np.isfinite(x) else None) for k, x in v["Kc"].items()}
        print(f"  lam2*={v['target']:.3f}: {kv}  spread={v['spread']:.3f} ratio={v['ratio']:.2f}x")
    print(f"runtime {out['runtime_s']:.1f}s -> matched_lam2_v2_result.json")

if __name__ == "__main__":
    main()
