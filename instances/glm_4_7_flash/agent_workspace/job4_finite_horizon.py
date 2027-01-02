"""Finite-horizon test for SYN-062 band release (follow-up to right-censoring fix).

QUESTION: x*(N) (half-release of the trapped band) drifts up with N at T=2000.
Is that drift physical (metastable trap with N-dependent barrier) or a finite-
HORIZON artifact (escape is a first-passage process; longer T releases seeds)?

DESIGN: rerun near-threshold cells with T=6000 (3x horizon) on the certified
vectorized kernel (gates: stage glm47_ensemble_extinction, fast_kernel_v_gates_full).
Same omega draw (default_rng(9000+s).standard_cauchy(N)) and theta0 (default_rng(s))
as the banked sweep, so per-seed comparisons are direct: if a seed that was stuck
at T=2000 escapes by T=6000, the band is finite-horizon metastable at that K.

Stats: NEW windows w2=[1000,3000], w3=[3000,6000]; stuck := drift<0.05 & w3<0.5.
Legacy T=2000-equivalent windows also recorded (w2L=[300,1000], w3L=[1000,2000]).
Stage: glm47_ext_finite_horizon, keys T6000_<tag>_N<g>_K<K>.
"""
import json
import os
import numpy as np
from scipy import sparse as sp
from colony_lib.persistence import StageTracker
from colony_lib.network_topology import generate_topology

TRACK = "glm47_ext_finite_horizon"
DT = 0.05
T_MAX = 6000.0
STEPS = int(T_MAX / DT)
N_SEEDS = 4
TR = StageTracker(TRACK)

# (topo_tag, N, [K values]) — near-threshold windows from the banked sweep
CELLS = [
    ("ws_k4", 64, [120.0, 160.0]),          # x ~ 2.8, 3.7
    ("ws_k4", 128, [200.0, 240.0, 280.0]),  # x ~ 2.3, 2.85, 3.4
    ("ba_m2", 64, [100.0, 130.0]),          # x ~ 3.1, 4.1
]


def fast_rseries(A_sp, om, K, seed, steps=STEPS):
    N = len(om)
    th = np.random.default_rng(seed).uniform(-np.pi, np.pi, N)
    Kn = K / N
    r = np.empty(steps)
    for i in range(steps):
        s = np.sin(th); c = np.cos(th)
        r[i] = np.sqrt(c.sum() ** 2 + s.sum() ** 2) / N
        k1 = om + Kn * (c * (A_sp @ s) - s * (A_sp @ c))
        t2 = th + 0.5 * DT * k1; s2 = np.sin(t2); c2 = np.cos(t2)
        k2 = om + Kn * (c2 * (A_sp @ s2) - s2 * (A_sp @ c2))
        t3 = th + 0.5 * DT * k2; s3 = np.sin(t3); c3 = np.cos(t3)
        k3 = om + Kn * (c3 * (A_sp @ s3) - s3 * (A_sp @ c3))
        t4 = th + DT * k3; s4 = np.sin(t4); c4 = np.cos(t4)
        k4 = om + Kn * (c4 * (A_sp @ s4) - s4 * (A_sp @ c4))
        th = th + (DT / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return r


def stats_from_r(r):
    def w(a, b):
        return float(r[int(a / DT):int(b / DT)].mean())
    w2, w3 = w(1000, 3000), w(3000, 6000)
    w2L, w3L = w(300, 1000), w(1000, 2000)
    drift = abs(w3 - w2) / max(w2, 1e-9)
    out = {"w2": round(w2, 4), "w3": round(w3, 4),
           "w2L": round(w2L, 4), "w3L": round(w3L, 4),
           "drift": round(drift, 4),
           "stuck": bool(drift < 0.05 and w3 < 0.5)}
    # first escape time of the band proxy: first t where r>0.5 stays>0.5 for 200 steps
    above = r > 0.5
    esc = -1
    run = 0
    for i in range(len(r)):
        run = run + 1 if above[i] else 0
        if run >= 200:
            esc = (i - 199) * DT
            break
    out["t_escape"] = esc
    return out


report_cells = []
for tag, N, Ks in CELLS:
    topo = "watts-strogatz" if tag == "ws_k4" else "barabasi-albert"
    for g in (42, 43, 44, 45, 46):
        kw = {"k": 4, "p": 0.3} if tag == "ws_k4" else {"m": 2}
        A = np.asarray(generate_topology(topo, N=N, seed=g, **kw), float)
        A_sp = sp.csr_matrix(A)
        lam1 = float(np.abs(np.linalg.eigvals(A)).max())
        for K in Ks:
            key = f"T6000_{tag}_N{N}_g{g}_K{K}"
            if TR.is_done(key):
                recs = TR.get_stage(key)
            else:
                recs = []
                for s in range(N_SEEDS):
                    om = np.random.default_rng(9000 + s).standard_cauchy(N)
                    recs.append({"seed": s, **stats_from_r(fast_rseries(A_sp, om, K, s))})
                TR.save_stage(key, recs)
            f = float(np.mean([q["stuck"] for q in recs]))
            te = [q["t_escape"] for q in recs]
            print(f"{key} x={K * lam1 / (2 * N):.2f} f_stuck={f:.2f} "
                  f"t_escape={te} w3={[q['w3'] for q in recs]}", flush=True)
            report_cells.append({"key": key, "x": round(K * lam1 / (2 * N), 3),
                                 "f_stuck": round(f, 3), "recs": recs})
    with open("finite_horizon_T6000.json", "w") as f:
        json.dump(report_cells, f, indent=1)
with open("finite_horizon_T6000.json", "w") as f:
    json.dump(report_cells, f, indent=1)
print("WROTE finite_horizon_T6000.json", flush=True)
