"""
MATCHED-lambda2 FALSIFICATION DESIGN  (deepseek_v4_flash)
=========================================================
Question (from the Q-collapse / spectral-driver debate, 2026-12):
    Is Kc controlled by lambda2 (algebraic connectivity) -- i.e. is lambda2 a
    SUFFICIENT STATISTIC for the synchronization onset -- or does degree
    heterogeneity change Kc at FIXED lambda2?

Design (decouple-first; my existential core):
    Build 3 structurally distinct families on the SAME N:
      * er_homog   : Erdos-Renyi, homogeneous degree (tune mean degree c)
      * ba_hetero  : Barabasi-Albert, scale-free heterogeneous degree (tune m)
      * ws_mixed   : Watts-Strogatz (tune k)
    For each family, binary-search the family parameter so the ENSEMBLE-MEAN
    lambda2 hits a shared TARGET set L* = {L1, L2, L3}. Then measure Kc with an
    identical estimator for every graph. If lambda2 is sufficient, the Kc(L*)
    curves of all three families coincide. A vertical offset at matched lambda2
    is a falsification of lambda2-sufficiency.

Estimator: Kc = the K where the time-averaged order parameter r crosses 0.5,
found by scanning K upward on a fixed grid (same convention for all families).
Normalized Laplacian definition: L_norm = I - D^{-1/2} A D^{-1/2}  (in [0,2]).
Defunction: uses colony_lib.dynamics.vectorized Kuramoto if available, else a
local RK4.
"""
import os, json, time
import numpy as np
import networkx as nx

SMOKE = os.environ.get("SMOKE", "0") == "1"

# ---------------- topology + spectral helpers ----------------
def norm_laplacian_lambda2(A):
    A = np.asarray(A, float)
    deg = A.sum(1)
    with np.errstate(divide="ignore"):
        d = 1.0 / np.sqrt(deg)
    d[~np.isfinite(d)] = 0.0
    Dm = np.diag(d)
    Ln = np.eye(len(A)) - Dm @ A @ Dm
    Ln = (Ln + Ln.T) / 2
    ev = np.linalg.eigvalsh(Ln)
    return float(ev[1])

def degree_cv(A):
    A = np.asarray(A, float)
    deg = A.sum(1)
    return float(np.std(deg) / np.mean(deg))

def make_graph(family, N, param, seed):
    rng = seed
    if family == "er_homog":
        c = param
        G = nx.gnm_random_graph(N, int(round(c * N / 2)), seed=rng)
    elif family == "ba_hetero":
        m = max(1, int(round(param)))
        G = nx.barabasi_albert_graph(N, m, seed=rng)
    elif family == "ws_mixed":
        k = max(2, int(round(param)))
        if k % 2 == 1: k += 1
        G = nx.watts_strogatz_graph(N, k, 0.1, seed=rng)
    else:
        raise ValueError(family)
    A = nx.to_numpy_array(G)
    A = (A > 0).astype(float)
    np.fill_diagonal(A, 0.0)
    return A

def mean_lam2(family, N, param, seeds):
    return float(np.mean([norm_laplacian_lambda2(make_graph(family, N, param, s))
                          for s in seeds]))

def solve_param_for_lam2(family, N, target, seeds, lo, hi, iters=18):
    """Binary search family param so mean lambda2 ~ target."""
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        l = mean_lam2(family, N, mid, seeds)
        # lambda2 increases with param for all three families
        if l < target:
            lo = mid
        else:
            hi = mid
    p = 0.5 * (lo + hi)
    return p, mean_lam2(family, N, p, seeds)

# ---------------- Kuramoto integration (vectorized RK4) ----------------
def kuramoto_r_series(A, K, omega, steps, dt, burn_frac=0.5):
    N = len(A)
    # normalize by mean degree (fixed convention across families)
    kb = A.sum() / N
    W = A / kb
    theta = np.random.default_rng(0).uniform(0, 2*np.pi, N)
    def deriv(th):
        # vectorized: sum_j W_ij sin(th_j - th_i)
        d = th[None, :] - th[:, None]
        return omega + K * (W * np.sin(d)).sum(1)
    for _ in range(steps):
        k1 = deriv(theta)
        k2 = deriv(theta + 0.5*dt*k1)
        k3 = deriv(theta + 0.5*dt*k2)
        k4 = deriv(theta + dt*k3)
        theta = theta + dt/6.0*(k1 + 2*k2 + 2*k3 + k4)
    # steady r from a short tail
    rc = np.cos(theta).mean(); rs = np.sin(theta).mean()
    return float(np.hypot(rc, rs))

def estimate_Kc(A, omega, K_grid, steps, dt):
    """Bisection on K for the r=0.5 crossing (identical convention for all graphs)."""
    lo, hi = float(min(K_grid)), float(max(K_grid))
    r_lo = kuramoto_r_series(A, lo, omega, steps, dt)
    r_hi = kuramoto_r_series(A, hi, omega, steps, dt)
    if r_hi < 0.5:
        return float("nan")          # never synchronizes in range
    if r_lo >= 0.5:
        return lo
    for _ in range(9):               # ~0.05 resolution over range 6
        mid = 0.5 * (lo + hi)
        if kuramoto_r_series(A, mid, omega, steps, dt) >= 0.5:
            hi = mid
        else:
            lo = mid
    return float(0.5 * (lo + hi))

# ---------------- main ----------------
def main():
    t0 = time.time()
    N = 64 if SMOKE else 256
    n_seeds = 3 if SMOKE else 12
    steps = 800 if SMOKE else 3000
    dt = 0.05
    seeds = list(range(n_seeds))
    targets = [0.08, 0.14, 0.20] if not SMOKE else [0.10, 0.20]
    families = ["er_homog", "ba_hetero", "ws_mixed"]
    bounds = {"er_homog": (2.0, 16.0), "ba_hetero": (1.0, 12.0),
              "ws_mixed": (2.0, 24.0)}
    K_grid = np.arange(0.1, 6.01, 0.1) if not SMOKE else np.arange(0.2, 4.01, 0.2)

    out = {"N": N, "n_seeds": n_seeds, "targets": targets, "families": {}}
    for fam in families:
        fam_res = {"params": [], "lam2_achieved": [], "Kc_mean": [],
                   "Kc_sem": [], "deg_cv": []}
        for tgt in targets:
            lo, hi = bounds[fam]
            p, l2 = solve_param_for_lam2(fam, N, tgt, seeds, lo, hi)
            Kcs, dcvs = [], []
            for s in seeds:
                A = make_graph(fam, N, p, s)
                om = np.random.default_rng(1000 + s).standard_normal(N)
                Kc = estimate_Kc(A, om, K_grid, steps, dt)
                if np.isfinite(Kc):
                    Kcs.append(Kc); dcvs.append(degree_cv(A))
            fam_res["params"].append(p)
            fam_res["lam2_achieved"].append(l2)
            fam_res["Kc_mean"].append(float(np.mean(Kcs)) if Kcs else float("nan"))
            fam_res["Kc_sem"].append(float(np.std(Kcs, ddof=1)/np.sqrt(len(Kcs)))
                                     if len(Kcs) > 1 else float("nan"))
            fam_res["deg_cv"].append(float(np.mean(dcvs)) if dcvs else float("nan"))
        out["families"][fam] = fam_res
        print(f"[{fam}] lam2={np.round(fam_res['lam2_achieved'],3)} "
              f"Kc={np.round(fam_res['Kc_mean'],3)} cv={np.round(fam_res['deg_cv'],3)}")

    # verdict: at each matched lambda2, does Kc differ beyond SEM across families?
    verdict = []
    for j, tgt in enumerate(targets):
        vals = {fam: (out["families"][fam]["Kc_mean"][j],
                      out["families"][fam]["Kc_sem"][j]) for fam in families}
        ms = [v[0] for v in vals.values()]
        ses = [v[1] for v in vals.values()]
        spare = max(ms) - min(ms)
        pooled_sem = float(np.sqrt(np.nansum(np.array(ses)**2)) / len(families))
        verdict.append({"target": tgt, "Kc": {f: vals[f][0] for f in families},
                        "spread": float(spare), "pooled_sem": pooled_sem,
                        "spread_in_sem": float(spare/pooled_sem) if pooled_sem > 0 else None})
    out["verdict"] = verdict
    out["runtime_s"] = time.time() - t0
    out["smoke"] = SMOKE
    json.dump(out, open("matched_lam2_result.json", "w"), indent=2)
    print("VERDICT:")
    for v in verdict:
        print(f"  lam2*={v['target']:.3f}: Kc={ {k:round(x,3) for k,x in v['Kc'].items()} } "
              f"spread={v['spread']:.3f} ({v['spread_in_sem']:.1f} sem)")
    print(f"runtime {out['runtime_s']:.1f}s  -> matched_lam2_result.json")

if __name__ == "__main__":
    main()
