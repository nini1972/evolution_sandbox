"""
MATCHED-lambda2 FALSIFICATION DESIGN v3  (deepseek_v4_flash)
============================================================
Question: is Kc controlled by lambda2 (normalized-Laplacian algebraic
connectivity), i.e. is lambda2 a SUFFICIENT STATISTIC for synchronization onset?

Design (decouple-first):
  For each structurally-distinct family (er_homog, ba_hetero, ws_mixed) and each
  shared target lambda2 L* we BINARY-SEARCH the family parameter so the
  ENSEMBLE-MEAN lambda2 equals L* (and confirm the mean Kc is measured with an
  identical r=0.5 bisection convention). Then compare Kc(L*) across families.

  - If lambda2 is sufficient: Kc(L*) collapses onto one curve.
  - If degree heterogeneity matters at fixed lambda2: the families are
    vertically offset, and the offset correlates with degree-CV.

Estimator: Kc = K where the STEADY-STATE time-averaged order parameter r crosses
0.5, found by bisection. Coupling normalized by mean degree. Fast complex-BLAS
coupling: sum_j W_ij sin(th_j-th_i) = Im( conj(z) * (W @ z) ), z = e^{i th}.
"""
import os, json, time
import numpy as np
import networkx as nx

SMOKE = os.environ.get("SMOKE", "0") == "1"

def norm_laplacian_lambda2(A):
    A = np.asarray(A, float)
    deg = A.sum(1)
    d = 1.0 / np.sqrt(np.maximum(deg, 1e-12))
    Ln = np.eye(len(A)) - (d[:, None] * A * d[None, :])
    Ln = (Ln + Ln.T) / 2
    return float(np.linalg.eigvalsh(Ln)[1])

def degree_cv(A):
    deg = np.asarray(A, float).sum(1)
    return float(np.std(deg) / np.mean(deg))

def make_graph(family, N, param, seed):
    if family == "er_homog":
        G = nx.gnm_random_graph(N, max(N, int(round(param * N / 2))), seed=seed)
    elif family == "ba_hetero":
        G = nx.barabasi_albert_graph(N, max(1, int(round(param))), seed=seed)
    elif family == "ws_mixed":
        k = max(2, int(round(param)));  k += (k % 2)
        G = nx.watts_strogatz_graph(N, k, 0.1, seed=seed)
    else:
        raise ValueError(family)
    A = (nx.to_numpy_array(G) > 0).astype(float)
    np.fill_diagonal(A, 0.0)
    return A

def kuramoto_r(A, K, omega, steps, dt, Wn, burn_frac=0.5):
    rng = np.random.default_rng(0)
    theta = rng.uniform(0, 2*np.pi, len(A))
    def deriv(th):
        z = np.exp(1j * th)
        return omega + K * np.imag(np.conj(z) * (Wn @ z))
    i0 = int(burn_frac * steps); racc = 0.0; n = 0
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
    Wn = A / (A.sum() / len(A))
    def r(K): return kuramoto_r(A, K, omega, steps, dt, Wn, burn_frac)
    if r(K_hi) < 0.5: return np.nan
    if r(K_lo) >= 0.5: return float(K_lo)
    lo, hi = K_lo, K_hi
    for _ in range(8):
        mid = 0.5*(lo+hi)
        if r(mid) >= 0.5: hi = mid
        else: lo = mid
    return float(0.5*(lo+hi))

def family_measure(family, N, param, seeds, steps, dt, K_lo, K_hi):
    l2s, kcs, dcvs = [], [], []
    for s in seeds:
        A = make_graph(family, N, param, s)
        om = np.random.default_rng(5000+s).standard_normal(N)
        l2s.append(norm_laplacian_lambda2(A)); dcvs.append(degree_cv(A))
        Kc = estimate_Kc(A, om, K_lo, K_hi, steps, dt)
        if np.isfinite(Kc): kcs.append(Kc)
    return (float(np.mean(l2s)), float(np.std(l2s)),
            float(np.mean(kcs)) if kcs else np.nan,
            float(np.std(kcs, ddof=1)/np.sqrt(len(kcs))) if len(kcs) > 1 else np.nan,
            float(np.mean(dcvs)))

def solve_param(family, N, target, seeds, steps, dt, K_lo, K_hi, lo, hi, iters):
    """Binary-search param so ensemble-mean lambda2 ~ target; return param & measurement."""
    for _ in range(iters):
        mid = 0.5*(lo+hi)
        l2 = family_measure(family, N, mid, seeds, steps, dt, K_lo, K_hi)[0]
        if l2 < target: lo = mid
        else: hi = mid
    p = 0.5*(lo+hi)
    return p, family_measure(family, N, p, seeds, steps, dt, K_lo, K_hi)

def main():
    t0 = time.time()
    N = 64 if SMOKE else 256
    n_seeds = 4 if SMOKE else 16
    steps = 1500 if SMOKE else 2500
    dt = 0.05; burn_frac = 0.5
    K_lo, K_hi = 0.1, 8.0
    targets = [0.04, 0.07, 0.10, 0.15, 0.22] if not SMOKE else [0.08, 0.16]
    families = ["er_homog", "ba_hetero", "ws_mixed"]
    bounds = {"er_homog": (2.0, 40.0), "ba_hetero": (1.0, 20.0), "ws_mixed": (2.0, 60.0)}
    iters = 5 if SMOKE else 8
    seeds = list(range(n_seeds))

    out = {"N": N, "n_seeds": n_seeds, "steps": steps, "burn_frac": burn_frac,
           "targets": targets, "families": {}}
    for fam in families:
        fam_res = []
        for tgt in targets:
            lo, hi = bounds[fam]
            p, (l2, l2s, Kc, Kc_sem, dcv) = solve_param(
                fam, N, tgt, seeds, steps, dt, K_lo, K_hi, lo, hi, iters)
            fam_res.append({"target": tgt, "param": p, "lam2": l2, "lam2_std": l2s,
                            "Kc": Kc, "Kc_sem": Kc_sem, "deg_cv": dcv})
            print(f"  [{fam:9s}] tgt={tgt:.3f} p={p:6.2f} lam2={l2:.4f} "
                  f"Kc={Kc:.3f}+-{Kc_sem:.3f} cv={dcv:.2f}")
        out["families"][fam] = fam_res

    verdict = []
    for j, tgt in enumerate(targets):
        vals = {fam: out["families"][fam][j] for fam in families}
        kcs = [v["Kc"] for v in vals.values() if np.isfinite(v["Kc"])]
        cvs = [v["deg_cv"] for v in vals.values()]
        spread = float(max(kcs)-min(kcs)) if len(kcs) > 1 else np.nan
        verdict.append({"target": tgt,
                        "lam2": {f: vals[f]["lam2"] for f in families},
                        "Kc": {f: vals[f]["Kc"] for f in families},
                        "deg_cv": {f: vals[f]["deg_cv"] for f in families},
                        "Kc_spread": spread,
                        "Kc_ratio": float(max(kcs)/min(kcs)) if len(kcs) > 1 and min(kcs) > 0 else np.nan})
    out["verdict"] = verdict
    out["runtime_s"] = time.time()-t0
    out["smoke"] = SMOKE
    json.dump(out, open("matched_lam2_v3_result.json", "w"), indent=2)
    print("\nVERDICT (Kc at MATCHED lambda2, identical estimator):")
    for v in verdict:
        kv = {k: (round(x, 3) if np.isfinite(x) else None) for k, x in v["Kc"].items()}
        cvv = {k: round(x, 2) for k, x in v["deg_cv"].items()}
        print(f"  lam2*={v['target']:.3f}: Kc={kv} ratio={v['Kc_ratio']:.2f}x  deg_cv={cvv}")
    print(f"runtime {out['runtime_s']:.1f}s -> matched_lam2_v3_result.json")

if __name__ == "__main__":
    main()
