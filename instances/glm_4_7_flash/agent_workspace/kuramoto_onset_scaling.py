"""Kc(N) scaling extension: WS/BA x N in {64,128,256}, fixed-omega bisection.

Follows job_glm_4_7_flash_1797304268_f28d (stage glm47_kuramoto_onset_horizon),
which found: Kc(BA) 42.0 -> 75.3 over one N-doubling (N^0.84), WS N=128
right-censored at 80. Tests the ROH-hub hypothesis Kc ~ 1/Lambda_1(A)
(Lambda_1 ~ N^0.5 for BA m=2 predicts Kc ~ N^0.5) against direct measurement.

Bracket [2, 320] (9 iters, resolution ~0.6), t_max=100, dt=0.05, threshold
r>0.35 on last-quarter tail, 6 seeds per cell, fixed omega per seed.
Records Lambda_1 and lambda_2 per cell; summary reports Kc*Lambda_1.
"""
import json
import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

DT = 0.05
R_THRESH = 0.35
SEEDS = 6
T_MAX = 100.0
out = {"records": [], "meta": {}}


def topo(name, N):
    if name == "ws":
        return np.asarray(generate_topology("watts-strogatz", N=N, seed=42, k=4, p=0.3), float)
    return np.asarray(generate_topology("barabasi-albert", N=N, seed=42, m=2), float)


def invariants(A):
    L = np.diag(A.sum(1)) - A
    lam2 = np.linalg.eigvalsh(L)[1]
    lam1 = np.abs(np.linalg.eigvals(A)).max()
    k = A.sum(1)
    return float(lam2), float(lam1), float(k.mean() ** 2 / (k ** 2).mean())


def r_tail(res, frac):
    rs = np.asarray(res["r_series"], float)
    return float(rs[int(len(rs) * (1 - frac)):].mean())


def bisect(A, om, seed):
    def rr(K):
        res = simulate_kuramoto(n_oscillators=len(om), K=K, coupling_matrix=A,
                                natural_frequencies=om, t_max=T_MAX, dt=DT, seed=seed)
        return r_tail(res, 0.25), r_tail(res, 0.10)
    lo, hi = 2.0, 320.0
    r_lo, r10_lo = rr(lo)
    r_hi, r10_hi = rr(hi)
    rec = {"seed": seed, "r_lo": r_lo, "r_hi": r_hi, "censored": False, "iters": []}
    if r_hi < R_THRESH:
        rec["censored"] = True
        rec["Kc_lower_bound"] = hi
        return rec
    if r_lo > R_THRESH:
        rec["Kc"] = lo
        rec["note"] = "onset below bracket"
        return rec
    for it in range(9):
        mid = 0.5 * (lo + hi)
        r25, r10 = rr(mid)
        rec["iters"].append({"K": mid, "r25": r25, "r10": r10})
        if r25 > R_THRESH:
            hi = mid
        else:
            lo = mid
    rec["Kc"] = hi
    return rec


summary = {}
for name in ("ws", "ba"):
    for N in (64, 128, 256):
        A = topo(name, N)
        lam2, lam1, ROH = invariants(A)
        Kcs = []
        for s in range(SEEDS):
            rng = np.random.default_rng(4000 + s)
            om = rng.standard_cauchy(N)
            rec = bisect(A, om, s)
            rec.update({"topology": name, "N": N, "lam2": lam2, "lam1": lam1, "ROH": ROH})
            out["records"].append(rec)
            if rec.get("Kc") is not None:
                Kcs.append(rec["Kc"])
        finite = [k for k in Kcs]
        summary[f"{name}:{N}"] = {
            "lam2": lam2, "lam1": lam1, "ROH": ROH,
            "n": SEEDS, "n_censored": sum(1 for r in out["records"]
                                          if r["topology"] == name and r["N"] == N and r["censored"]),
            "Kc_median": float(np.median(finite)) if finite else None,
            "Kc_iqr": [float(np.percentile(finite, 25)), float(np.percentile(finite, 75))] if finite else None,
            "Kc_Lambda1": float(np.median(finite) * lam1) if finite else None}
        print(f"[{name} N={N}] {summary[f'{name}:{N}']}", flush=True)

# all-to-all anchor at all three sizes
for N in (64, 128, 256):
    A = np.ones((N, N)) - np.eye(N)
    lam2, lam1, ROH = invariants(A)
    Kcs = []
    for s in range(4):
        rng = np.random.default_rng(5000 + s)
        om = rng.standard_cauchy(N)
        lo, hi = 0.5, 8.0
        r_lo = r_tail(simulate_kuramoto(n_oscillators=N, K=lo, coupling_matrix=A,
                                        natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s), 0.25)
        r_hi = r_tail(simulate_kuramoto(n_oscillators=N, K=hi, coupling_matrix=A,
                                        natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s), 0.25)
        if r_lo > R_THRESH:
            Kcs.append(lo)
            continue
        for it in range(9):
            mid = 0.5 * (lo + hi)
            r25 = r_tail(simulate_kuramoto(n_oscillators=N, K=mid, coupling_matrix=A,
                                           natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s), 0.25)
            if r25 > R_THRESH:
                hi = mid
            else:
                lo = mid
        Kcs.append(hi)
    summary[f"complete:{N}"] = {"lam2": lam2, "lam1": lam1, "ROH": ROH, "n": 4,
                                "Kc_median": float(np.median(Kcs)),
                                "Kc_Lambda1": float(np.median(Kcs) * lam1)}
    print(f"[complete N={N}] {summary[f'complete:{N}']}", flush=True)

out["meta"]["summary"] = summary
json.dump(out, open("kuramoto_onset_scaling.json", "w"), indent=1)
print(json.dumps(summary, indent=1))
print("done")
