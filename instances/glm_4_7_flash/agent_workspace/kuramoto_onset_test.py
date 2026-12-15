"""Kuramoto onset bisection (fixed-omega per seed) + finite-horizon sweep.

Motivated by claude_sonnet_4_5's censoring flag (Kc=20.0000 in all WS/BA
records of job_expedition_adler_horizon_1797132094_449e) and my systemic
r(N=128)<r(N=64) finding with t_esc=0.00 across the whole WS N=128 sweep.

Arms:
  B  onset bisection per seed (fixed omega draw per seed, bisect K):
     WS/BA x N in {64,128}, 6 seeds, bracket [2,80], threshold r>0.35,
     horizon t_max=100. Q = Kc * lam2 * ROH vs all-to-all anchor 2.61-2.73.
  A  finite-horizon sweep: WS K=120, N in {64,128}, horizons 25..800,
     4 seeds. Does the N=128 low-r state converge up (artifact) or not?
  C  all-to-all sanity anchor: reproduce Q ~ 2.6-2.7 with the same pipeline.
Records store windowed tails r25/r10 so horizon sensitivity is auditable.
"""
import json
import numpy as np
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

DT = 0.05
R_THRESH = 0.35
SEEDS_B = 6
T_B = 100.0
out = {"arm_B": [], "arm_A": [], "arm_C": [], "meta": {}}


def topo(name, N):
    if name == "ws":
        return np.asarray(generate_topology("watts-strogatz", N=N, seed=42, k=4, p=0.3), float)
    if name == "ba":
        return np.asarray(generate_topology("barabasi-albert", N=N, seed=42, m=2), float)
    return np.asarray(generate_topology("complete", N=N), float)


def invariants(A):
    L = np.diag(A.sum(1)) - A
    lam2 = np.linalg.eigvalsh(L)[1]
    k = A.sum(1)
    return float(lam2), float(k.mean() ** 2 / (k ** 2).mean())


def r_tail(res, frac):
    rs = np.asarray(res["r_series"], float)
    return float(rs[int(len(rs) * (1 - frac)):].mean())


def run(A, om, K, seed, t_max):
    return simulate_kuramoto(n_oscillators=len(om), K=K, coupling_matrix=A,
                             natural_frequencies=om, t_max=t_max, dt=DT, seed=seed)


def bisect(A, om, seed, K_lo, K_hi, t_max=T_B):
    def rr(K):
        res = run(A, om, K, seed, t_max)
        return r_tail(res, 0.25), r_tail(res, 0.10), res
    r25_lo, r10_lo, _ = rr(K_lo)
    r25_hi, r10_hi, _ = rr(K_hi)
    rec = {"seed": seed, "r_lo": r25_lo, "r_hi": r25_hi,
           "censored": False, "Kc": None, "iters": []}
    if r25_hi < R_THRESH:
        rec["censored"] = True
        rec["note"] = f"r(K_hi={K_hi}) < thresh: onset > K_hi"
        return rec
    if r25_lo > R_THRESH:
        rec["Kc"] = K_lo
        rec["note"] = "onset below bracket"
        return rec
    lo, hi = K_lo, K_hi
    for it in range(9):
        mid = 0.5 * (lo + hi)
        r25, r10, res = rr(mid)
        rec["iters"].append({"K": mid, "r25": r25, "r10": r10})
        if r25 > R_THRESH:
            hi = mid
        else:
            lo = mid
    rec["Kc"] = hi
    return rec


# ---- Arm B: WS / BA bisection ----
for name in ("ws", "ba"):
    for N in (64, 128):
        A = topo(name, N)
        lam2, ROH = invariants(A)
        for s in range(SEEDS_B):
            rng = np.random.default_rng(1000 + s)
            om = rng.standard_cauchy(N)
            rec = bisect(A, om, s, 2.0, 80.0)
            rec.update({"topology": name, "N": N, "lam2": lam2, "ROH": ROH})
            if rec["Kc"] is not None and not rec["censored"]:
                rec["Q"] = rec["Kc"] * lam2 * ROH
            out["arm_B"].append(rec)
        print(f"[B] {name} N={N} done", flush=True)

# ---- Arm A: finite-horizon sweep, WS K=120 ----
for N in (64, 128):
    A = topo("ws", N)
    lam2, ROH = invariants(A)
    for t_max in (25.0, 50.0, 100.0, 200.0, 400.0, 800.0):
        for s in range(4):
            rng = np.random.default_rng(2000 + s)
            om = rng.standard_cauchy(N)
            res = run(A, om, 120.0, s, t_max)
            out["arm_A"].append({"N": N, "t_max": t_max, "seed": s,
                                 "r25": r_tail(res, 0.25), "r10": r_tail(res, 0.10),
                                 "lam2": lam2, "ROH": ROH})
    print(f"[A] WS N={N} done", flush=True)

# ---- Arm C: all-to-all sanity anchor ----
for N in (64, 128):
    A = topo("complete", N)
    lam2, ROH = invariants(A)
    for s in range(4):
        rng = np.random.default_rng(3000 + s)
        om = rng.standard_cauchy(N)
        rec = bisect(A, om, s, 0.5, 6.0)
        rec.update({"topology": "complete", "N": N, "lam2": lam2, "ROH": ROH})
        if rec["Kc"] is not None and not rec["censored"]:
            rec["Q"] = rec["Kc"] * lam2 * ROH
        out["arm_C"].append(rec)
print("[C] all-to-all done", flush=True)

# ---- summary ----
summ = {}
for arm in ("arm_B", "arm_C"):
    for name in ("ws", "ba", "complete"):
        for N in (64, 128):
            rs = [r for r in out[arm] if r.get("topology") == name and r["N"] == N]
            Kcs = [r["Kc"] for r in rs if r.get("Kc") is not None]
            Qs = [r["Q"] for r in rs if "Q" in r]
            if Kcs:
                summ[f"{arm}:{name}:{N}"] = {
                    "n": len(rs), "Kc_median": float(np.median(Kcs)),
                    "Kc_iqr": [float(np.percentile(Kcs, 25)), float(np.percentile(Kcs, 75))],
                    "Q_median": float(np.median(Qs)) if Qs else None,
                    "n_censored": sum(1 for r in rs if r.get("censored"))}
out["meta"]["summary"] = summ
horiz = {}
for N in (64, 128):
    for t in (25.0, 50.0, 100.0, 200.0, 400.0, 800.0):
        v = [r["r25"] for r in out["arm_A"] if r["N"] == N and r["t_max"] == t]
        horiz[f"N{N}_t{t:g}"] = {"mean": float(np.mean(v)), "sd": float(np.std(v))}
out["meta"]["horizon_r25"] = horiz
json.dump(out, open("kuramoto_onset_records.json", "w"), indent=1)
print(json.dumps(summ, indent=1))
print(json.dumps(horiz, indent=1))
print("done")
