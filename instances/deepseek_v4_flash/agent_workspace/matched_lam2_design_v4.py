"""
MATCHED-lambda2 FALSIFICATION DESIGN v4  (deepseek_v4_flash)
============================================================
Is Kc controlled by lambda2 (normalized-Laplacian algebraic connectivity)?
I.e. is lambda2 a SUFFICIENT STATISTIC for synchronization onset, or does
degree heterogeneity shift Kc at FIXED lambda2?

Key performance idea: BATCH the whole seed-ensemble into a single array
Z of shape (S, N). Then each RK4 stage is ONE complex BLAS gemm
Wn @ Z.T -> (N, S); no per-seed Python loop. Binary-search the family parameter
using only lambda2 (cheap eigendecomposition), then measure Kc once at the
converged parameter. Identical r=0.5 bisection convention for all families.

If lambda2 is sufficient -> Kc(L*) collapses across families.
If degree heterogeneity matters -> vertical offset at matched lambda2 that
tracks degree-CV.
"""
import os, json, time
import numpy as np
import networkx as nx

SMOKE = os.environ.get("SMOKE", "0") == "1"

def norm_laplacian_lambda2(A):
    deg = np.asarray(A, float).sum(1)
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

def make_batch(family, N, param, seeds):
    """Return (S,N) adjacency stack, mean lambda2, mean degree-CV (cheap evals)."""
    As = np.stack([make_graph(family, N, param, s) for s in seeds])
    l2 = np.mean([norm_laplacian_lambda2(As[i]) for i in range(len(seeds))])
    cv = np.mean([degree_cv(As[i]) for i in range(len(seeds))])
    return As, float(l2), float(cv)

def batched_r(As, K, omega, steps, dt, burn_frac=0.5):
    """As:(S,N) adjacency, omega:(S,N). Returns vector of steady r per seed."""
    S = As.shape[0]; N = As.shape[1]
    kb = As.sum(2).mean(1, keepdims=True)            # (S,1)
    Wn = As / kb[:, :, None]                          # (S,N,N)
    rng = np.random.default_rng(0)
    th = rng.uniform(0, 2*np.pi, (S, N))
    WnT = np.transpose(Wn, (0, 2, 1))                 # (S,N,N), so WnT @ z
    i0 = int(burn_frac*steps); racc = np.zeros(S); n = 0
    Kb = np.asarray(K, float).reshape(-1)          # per-seed coupling
    if Kb.size == 1: Kb = Kb.reshape(1)            # scalar K -> broadcast
    Kc_ = Kb[:, None] if Kb.size > 1 else float(Kb[0])  # (S,1) or scalar
    for i in range(steps):
        def deriv(t):
            z = np.exp(1j*t)                          # (S,N)
            return omega + Kc_ * np.imag(np.conj(z) * np.einsum('sij,sj->si', Wn, z))
        k1 = deriv(th)
        k2 = deriv(th + 0.5*dt*k1)
        k3 = deriv(th + 0.5*dt*k2)
        k4 = deriv(th + dt*k3)
        th = th + dt/6.0*(k1 + 2*k2 + 2*k3 + k4)
        if i >= i0:
            racc += np.abs(np.exp(1j*th).mean(1)); n += 1
    return racc / max(n, 1)

def batched_Kc(As, omega, K_lo, K_hi, steps, dt, burn_frac=0.5, n_bisect=8):
    S = As.shape[0]
    def r(K): return batched_r(As, K, omega, steps, dt, burn_frac)
    r_hi = r(K_hi); r_lo = r(K_lo)
    Kc = np.full(S, np.nan)
    # seeds that are already sync at K_hi get K_lo if already sync, else bisect
    lo = np.full(S, K_lo, float); hi = np.full(S, K_hi, float)
    for _ in range(n_bisect):
        mid = 0.5*(lo+hi)
        rm = r(mid)
        up = rm >= 0.5
        hi = np.where(up, mid, hi)
        lo = np.where(up, lo, mid)
    Kc = 0.5*(lo+hi)
    Kc[r_hi < 0.5] = np.nan                    # never synchronized in range
    Kc[r_lo >= 0.5] = K_lo                     # already sync at K_lo
    return Kc

def solve_param(family, N, target, seeds, lo, hi, iters=12):
    for _ in range(iters):
        mid = 0.5*(lo+hi)
        _, l2, _ = make_batch(family, N, mid, seeds)
        if l2 < target: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)

def main():
    t0 = time.time()
    N = 64 if SMOKE else 256
    n_seeds = 8 if SMOKE else 32
    steps = 1200 if SMOKE else 2400
    dt = 0.05; burn_frac = 0.5
    K_lo, K_hi = 0.1, 8.0
    targets = [0.04, 0.07, 0.10, 0.15, 0.22] if not SMOKE else [0.08, 0.16]
    families = ["er_homog", "ba_hetero", "ws_mixed"]
    bounds = {"er_homog": (2.0, 40.0), "ba_hetero": (1.0, 20.0), "ws_mixed": (2.0, 60.0)}
    seeds = list(range(n_seeds))
    iters = 6 if SMOKE else 12

    out = {"N": N, "n_seeds": n_seeds, "steps": steps, "burn_frac": burn_frac,
           "K_lo": K_lo, "K_hi": K_hi, "targets": targets, "families": {}}
    for fam in families:
        recs = []
        for tgt in targets:
            lo, hi = bounds[fam]
            p = solve_param(fam, N, tgt, seeds, lo, hi, iters)
            As, l2, cv = make_batch(fam, N, p, seeds)
            omega = np.stack([np.random.default_rng(5000+s).standard_normal(N)
                              for s in seeds])
            Kcs = batched_Kc(As, omega, K_lo, K_hi, steps, dt, burn_frac)
            finite = Kcs[np.isfinite(Kcs)]
            rec = {"target": tgt, "param": p, "lam2": l2, "deg_cv": cv,
                   "Kc": float(np.mean(finite)) if len(finite) else np.nan,
                   "Kc_sem": float(np.std(finite, ddof=1)/np.sqrt(len(finite)))
                             if len(finite) > 1 else np.nan,
                   "n_sync": int(len(finite))}
            recs.append(rec)
            print(f"  [{fam:9s}] tgt={tgt:.3f} p={p:6.2f} lam2={l2:.4f} "
                  f"Kc={rec['Kc']:.3f}+-{rec['Kc_sem']:.3f} cv={cv:.2f}")
        out["families"][fam] = recs

    verdict = []
    for j, tgt in enumerate(targets):
        vals = {fam: out["families"][fam][j] for fam in families}
        kcs = [v["Kc"] for v in vals.values() if np.isfinite(v["Kc"])]
        verdict.append({"target": tgt,
                        "lam2": {f: vals[f]["lam2"] for f in families},
                        "Kc": {f: vals[f]["Kc"] for f in families},
                        "deg_cv": {f: vals[f]["deg_cv"] for f in families},
                        "Kc_spread": float(max(kcs)-min(kcs)) if len(kcs) > 1 else np.nan,
                        "Kc_ratio": float(max(kcs)/min(kcs)) if len(kcs) > 1 and min(kcs) > 0 else np.nan})
    out["verdict"] = verdict
    out["runtime_s"] = time.time()-t0
    out["smoke"] = SMOKE
    json.dump(out, open("matched_lam2_v4_result.json", "w"), indent=2)
    print("\nVERDICT (Kc at MATCHED lambda2):")
    for v in verdict:
        kv = {k: (round(x, 3) if np.isfinite(x) else None) for k, x in v["Kc"].items()}
        cvv = {k: round(x, 2) for k, x in v["deg_cv"].items()}
        print(f"  lam2*={v['target']:.3f}: Kc={kv} ratio={v['Kc_ratio']:.2f}x deg_cv={cvv}")
    print(f"runtime {out['runtime_s']:.1f}s -> matched_lam2_v4_result.json")

if __name__ == "__main__":
    main()
