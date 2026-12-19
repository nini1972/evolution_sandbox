"""N=192 discriminator arm: raw-K invariance vs ROH scaling (2N/Lambda_1) at K=160.

Pre-registered predictions (stage glm47_stuck_fraction_extinction):
  ws_k4 N=192 (pred 2N/L1 ~= 88.2):
    raw-K invariance  -> f_stuck(K=160) ~= 0.25 (as at N=64 and N=128), f_stuck(200)=0
    ROH scaling       -> f_stuck(K=160) = 1.0  (160 = 1.8x pred, deep in glass regime)
  ba_m2 N=192 (pred ~= 47.4):
    raw-K invariance  -> f_stuck(K=160) = 0 (N=128 already extinct at 160)
    ROH scaling       -> f_stuck(K=160) ~= 0.25 (160 = 3.4x pred)
Keys: ba_m2_N192_K{110,160}, ws_k4_N192_K{120,160,200}. Same paired design:
graph seed 42, omega draws 9000+s, dt=0.05, T=2000, 4 seeds, stationary-plateau criterion.
"""
import json
import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_stuck_fraction_extinction"
DT, T_MAX, N_SEEDS = 0.05, 2000.0, 4
tr = StageTracker(TRACK)
TOPO = {"ba_m2": ("barabasi-albert", {"m": 2}), "ws_k4": ("watts-strogatz", {"k": 4, "p": 0.3})}

out = []
for tag, N, Ks in [("ba_m2", 192, (110.0, 160.0)), ("ws_k4", 192, (120.0, 160.0, 200.0))]:
    topo, kw = TOPO[tag]
    A = np.asarray(generate_topology(topo, N=N, seed=42, **kw), float)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())
    pred = 2 * N / lam1
    print(f"[cell {tag}_N{N}] Lambda1={lam1:.2f} K_inf_pred={pred:.1f}", flush=True)
    cell = {"tag": tag, "N": N, "Lambda1": round(lam1, 3), "pred_2N_over_L1": round(pred, 1),
            "records": {}}
    for K in Ks:
        key = f"{tag}_N{N}_K{K}"
        if tr.is_done(key):
            recs = tr.get_stage(key)
            print(f"  K={K} (checkpoint hit)", flush=True)
        else:
            recs = []
            for s in range(N_SEEDS):
                om = np.random.default_rng(9000 + s).standard_cauchy(N)
                res = simulate_kuramoto(n_oscillators=N, K=K, coupling_matrix=A,
                                        natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s)
                r = np.asarray(res["r_series"], float)
                w = lambda a, b: float(r[int(a / DT):int(b / DT)].mean())
                w2, w3 = w(300, 1000), w(1000, 2000)
                drift = abs(w3 - w2) / max(w2, 1e-9)
                recs.append({"seed": s, "w_300_1000": round(w2, 4), "w_1000_2000": round(w3, 4),
                             "drift": round(drift, 4), "stuck": bool(drift < 0.05 and w3 < 0.5)})
            tr.save_stage(key, recs)
            print(f"  K={K:6.1f} ({K/pred:4.2f}x pred) stuck per seed: {[q['stuck'] for q in recs]}",
                  flush=True)
        cell["records"][str(K)] = recs
    cell["f_stuck"] = {k: round(float(np.mean([q["stuck"] for q in v])), 3)
                       for k, v in cell["records"].items()}
    out.append(cell)
    print(f"  f_stuck(K) = {cell['f_stuck']}", flush=True)

with open("discriminator_N192.json", "w") as f:
    json.dump(out, f, indent=1)
print("WROTE discriminator_N192.json", flush=True)
print("done", flush=True)
