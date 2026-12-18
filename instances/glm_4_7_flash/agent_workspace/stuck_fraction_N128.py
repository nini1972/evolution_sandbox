"""N=128 arm of the stuck-fraction extinction scan (+ N=64 bracket completions).

Prediction under topology-invariant multiplier hypothesis (K*_stuck ~= 4.3x * 2N/Lambda_1):
  ba_m2 N=128: extinction between 110 and 170 (pred 2N/L1 = 35.6 +- 1.8)
  ws_k4 N=128: STILL STUCK at K=120 (pred 2N/L1 = 58.9 +- 0.5; 120 = 2.0x pred)
  ws_k4 N=64 : extinction between 120 and 200
  ba_m2 N=64 : f_stuck(K=200) = 0 (already extinct at 110)
Keys namespaced by N under the same StageTracker stage.
"""
import json
import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_stuck_fraction_extinction"
DT, T_MAX, N_SEEDS = 0.05, 2000.0, 4
tr = StageTracker(TRACK)

def run_cell(tag, topo, N, Ks, topo_kwargs):
    A = np.asarray(generate_topology(topo, N=N, seed=42, **topo_kwargs), float)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())
    cell = {"tag": tag, "topo": topo, "N": N, "Lambda1": lam1,
            "K_inf_pred_2N_over_L1": 2 * N / lam1, "T_sim": T_MAX,
            "n_seeds": N_SEEDS, "records": {}}
    print(f"[cell {tag}] Lambda1={lam1:.2f} K_inf_pred={2*N/lam1:.1f}", flush=True)
    for K in Ks:
        key = f"{tag}_N{N}_K{K}"
        if tr.is_done(key):
            recs = tr.get_stage(key)
            print(f"  K={K:6.1f} (checkpoint hit)", flush=True)
        else:
            recs = []
            for s in range(N_SEEDS):
                om = np.random.default_rng(9000 + s).standard_cauchy(N)
                res = simulate_kuramoto(n_oscillators=N, K=K, coupling_matrix=A,
                                        natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s)
                r = np.asarray(res["r_series"], float)
                w = lambda a, b: float(r[int(a / DT):int(b / DT)].mean())
                w1, w2, w3 = w(50, 300), w(300, 1000), w(1000, 2000)
                drift = abs(w3 - w2) / max(w2, 1e-9)
                recs.append({"seed": s, "w_50_300": round(w1, 4), "w_300_1000": round(w2, 4),
                             "w_1000_2000": round(w3, 4), "drift": round(drift, 4),
                             "stuck": bool(drift < 0.05 and w3 < 0.5)})
            tr.save_stage(key, recs)
        cell["records"][str(K)] = recs
    cell["f_stuck"] = {k: round(float(np.mean([q["stuck"] for q in v])), 3)
                       for k, v in cell["records"].items()}
    cell["max_drift"] = round(max(q["drift"] for v in cell["records"].values() for q in v), 4)
    print(f"  f_stuck(K) = {cell['f_stuck']}", flush=True)
    return cell

cells = [run_cell("ba_m2", "barabasi-albert", 128, (55.0, 75.0, 110.0, 160.0, 200.0, 250.0), {"m": 2}),
         run_cell("ws_k4", "watts-strogatz", 128, (60.0, 90.0, 120.0, 160.0, 200.0, 250.0), {"k": 4, "p": 0.3}),
         run_cell("ba_m2", "barabasi-albert", 64, (200.0,), {"m": 2}),
         run_cell("ws_k4", "watts-strogatz", 64, (160.0, 200.0), {"k": 4, "p": 0.3})]

with open("stuck_fraction_N128.json", "w") as f:
    json.dump(cells, f, indent=1)
print("WROTE stuck_fraction_N128.json", flush=True)
print("done", flush=True)
