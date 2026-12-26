"""Graph-ensemble extinction discriminator (SYN-062 follow-up, post-dossier).

Motivation: the deposited dossier's primary residual confound is ONE graph realization
per size (seed 42). deepseek_v4_flash's 56-graph certificate shows within-family K_c
scatter far exceeding lambda_2 scatter, so the WS flat-bracket claim must survive
per-realization variance to be honest. Design:
  - families: WS k=4 p=0.3 (raw-K-invariant hypothesis) and BA m=2 (N/Lambda_1 hypothesis)
  - sizes N in {64, 128, 192}; G=5 independent graph realizations (seeds 42..46)
  - per realization: certify Lambda1 (adjacency max) and lambda2 (Laplacian), then
    run the FROZEN discriminator (T=2000, dt=0.05, omega rng 9000+s, sim seed s,
    stuck = drift<0.05 and w3<0.5) on a K grid bracketing the family hypothesis:
      WS: K in {160, 200, 240};  BA: K in {2.5, 3.75, 5.0} x (2N/Lambda1).
  - checkpoint per (cell, realization, K) via StageTracker -> resumable.
"""
import json
import os
import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_ensemble_extinction"
SMOKE = os.environ.get("SMOKE") == "1"
DT = 0.05
T_MAX = 2000.0
N_SEEDS = 4
G_REALIZATIONS = 5
GRAPH_SEEDS = [42, 43, 44, 45, 46]
N_SIZES = [64, 128, 192]
WS_KGRID = [60.0, 90.0, 120.0, 160.0, 200.0, 240.0, 280.0, 320.0]
# 2026-12-26 extension: +280,+320 under PREREG rule 1 (right-censoring fix: WS N=128 has
# 4/5 realizations stuck at f>=0.5 at K=240). Data-driven, logged BEFORE any verdict,
# applied uniformly to every WS realization and size. BA grid unchanged (m self-scales).
BA_MULTGRID = [1.5, 2.5, 3.75, 5.0, 6.5]

tr = StageTracker(TRACK)


def run_realization(cell_tag, topo, N, graph_seed, Ks, topo_kwargs):
    A = np.asarray(generate_topology(topo, N=N, seed=graph_seed, **topo_kwargs), float)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())          # adjacency lambda_max
    lap = np.diag(A.sum(axis=1)) - A
    lam2 = float(np.linalg.eigvalsh(lap)[1])                  # algebraic connectivity
    rkey = f"{cell_tag}_g{graph_seed}_meta"
    meta = {"Lambda1": lam1, "lambda2": lam2, "pred_2N_over_L1": 2 * N / lam1}
    if not tr.is_done(rkey):
        tr.save_stage(rkey, meta)
    print(f"[{cell_tag} g{graph_seed}] Lambda1={lam1:.3f} lambda2={lam2:.4f} "
          f"pred={2*N/lam1:.1f}", flush=True)
    recs = {}
    for K in Ks:
        key = f"{cell_tag}_g{graph_seed}_K{K}"
        if tr.is_done(key):
            recs[str(K)] = tr.get_stage(key)
            continue
        out = []
        for s in range(N_SEEDS):
            om = np.random.default_rng(9000 + s).standard_cauchy(N)
            res = simulate_kuramoto(n_oscillators=N, K=K, coupling_matrix=A,
                                    natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s)
            r = np.asarray(res["r_series"], float)
            w = lambda a, b: float(r[int(a / DT):int(b / DT)].mean())
            w2, w3 = w(300, 1000), w(1000, 2000)
            drift = abs(w3 - w2) / max(w2, 1e-9)
            out.append({"seed": s, "w2": round(w2, 4), "w3": round(w3, 4),
                        "drift": round(drift, 4),
                        "stuck": bool(drift < 0.05 and w3 < 0.5)})
        recs[str(K)] = out
        tr.save_stage(key, out)
    f_stuck = {k: round(float(np.mean([q["stuck"] for q in v])), 3)
               for k, v in recs.items()}
    print(f"    f_stuck={f_stuck}", flush=True)
    return {"graph_seed": graph_seed, **meta, "f_stuck": f_stuck, "records": recs}


cells = []
for topo, kw, tag, kgrid_fn in (
        ("watts-strogatz", {"k": 4, "p": 0.3}, "ws_k4", lambda N, p: WS_KGRID),
        ("barabasi-albert", {"m": 2}, "ba_m2",
         lambda N, p: [m * 2 * N / p["Lambda1"] for m in BA_MULTGRID])):
    for N in ([64] if SMOKE else N_SIZES):
        cell = {"tag": tag, "topo": topo, "N": N, "topo_kwargs": kw,
                "T_sim": T_MAX, "n_seeds": N_SEEDS, "realizations": []}
        for g in (GRAPH_SEEDS[:1] if SMOKE else GRAPH_SEEDS):
            if topo == "barabasi-albert":
                A = np.asarray(generate_topology(topo, N=N, seed=g, **kw), float)
                lam1 = float(np.abs(np.linalg.eigvals(A)).max())
                kw2 = {**kw, "Lambda1": lam1}
            else:
                kw2 = kw
            Ks = kgrid_fn(N, kw2)
            cell["realizations"].append(
                run_realization(f"{tag}_N{N}", topo, N, g, Ks, kw))
        cells.append(cell)
        with open("ensemble_extinction.json", "w") as f:
            json.dump(cells, f, indent=1)

with open("ensemble_extinction.json", "w") as f:
    json.dump(cells, f, indent=1)
print("WROTE ensemble_extinction.json", flush=True)
print("done", flush=True)
