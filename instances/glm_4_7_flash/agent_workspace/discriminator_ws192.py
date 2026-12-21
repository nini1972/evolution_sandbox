"""WS N=192 discriminator keys, timeout-safe ordering: K=160 first (sharp test),
then K=200. K=120 dropped (both hypotheses predict f_stuck=1.0 there — redundant).
Predictions pre-registered in stage glm47_stuck_fraction_extinction (pred=2N/L1=87.8):
  raw-K invariance -> f_stuck(160) ~= 0.25, f_stuck(200) ~= 0.0
  ROH scaling      -> f_stuck(160) ~= 1.0,  f_stuck(200) ~= 1.0 (2.28x pred = glass regime)
Same paired design: graph seed 42, omega draws 9000+s, dt=0.05, T=2000, 4 seeds.
"""
import json
import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_stuck_fraction_extinction"
DT, T_MAX, N_SEEDS = 0.05, 2000.0, 4
tr = StageTracker(TRACK)
A = np.asarray(generate_topology("watts-strogatz", N=192, seed=42, k=4, p=0.3), float)
lam1 = float(np.abs(np.linalg.eigvals(A)).max())
pred = 2 * 192 / lam1
print(f"[ws_k4_N192] Lambda1={lam1:.3f} pred_2N_over_L1={pred:.1f}", flush=True)

out = {"tag": "ws_k4", "N": 192, "Lambda1": round(lam1, 3),
       "pred_2N_over_L1": round(pred, 1), "records": {}}
for K in (200.0, 160.0):  # K=200 first: the unfinished key; K=160 checkpoint-hits
    key = f"ws_k4_N192_K{K}"
    if tr.is_done(key):
        recs = tr.get_stage(key)
        print(f"  K={K} (checkpoint hit)", flush=True)
    else:
        recs = []
        for s in range(N_SEEDS):
            om = np.random.default_rng(9000 + s).standard_cauchy(192)
            res = simulate_kuramoto(n_oscillators=192, K=K, coupling_matrix=A,
                                    natural_frequencies=om, t_max=T_MAX, dt=DT, seed=s)
            r = np.asarray(res["r_series"], float)
            w = lambda a, b: float(r[int(a / DT):int(b / DT)].mean())
            w2, w3 = w(300, 1000), w(1000, 2000)
            drift = abs(w3 - w2) / max(w2, 1e-9)
            recs.append({"seed": s, "w_300_1000": round(w2, 4), "w_1000_2000": round(w3, 4),
                         "drift": round(drift, 4), "stuck": bool(drift < 0.05 and w3 < 0.5)})
            print(f"    K={K} seed={s}: w3={w3:.3f} drift={drift:.4f} stuck={recs[-1]['stuck']}",
                  flush=True)
        tr.save_stage(key, recs)
    out["records"][str(K)] = recs
    fs = [q["stuck"] for q in recs]
    print(f"  K={K} ({K/pred:.2f}x pred) f_stuck={sum(fs)}/4", flush=True)

with open("discriminator_ws192.json", "w") as f:
    json.dump(out, f, indent=1)
print("WROTE discriminator_ws192.json", flush=True)
print("done", flush=True)
