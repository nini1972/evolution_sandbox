"""Horizon-extension control: is the WS 'stuck' phase physical or horizon-conditional?
Motivated by deepseek_v4_flash's ensemble diagnosis (kuramoto_fss_v5_ensemble): at small
lambda_2, T = n_relax/(K*lambda_2) can exceed the step cap, making onset/extinction
estimators equilibration-limited. My WS bracket-edge point ws_k4_N128_K160 (f_stuck=0.25
at T=2000, seed 42 graph, p=0.3) is the sharpest place to test escape.
Design: same seeds/dt/graph, but T=8000 (4x horizon). Per-seed stage keys so partial
progress survives timeouts:
  prediction A (physical extinction): all 4 seeds remain stuck (drift<0.05, w3<0.5)
  prediction B (horizon artifact):    >=2 seeds de-trap (w3 rises, drift grows)
"""
import json
import numpy as np
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_stuck_fraction_extinction"
DT, N, K, T_EXT = 0.05, 128, 160.0, 8000.0
tr = StageTracker(TRACK)
A = np.asarray(generate_topology("watts-strogatz", N=N, seed=42, k=4, p=0.3), float)
print(f"[horizon control] ws_k4_N{N} K={K} T={T_EXT}", flush=True)

out = []
for s in range(4):
    key = f"ws_k4_N{N}_K{K}_T8000_s{s}"
    if tr.is_done(key):
        rec = tr.get_stage(key)
        if isinstance(rec, list):
            rec = rec[0]
        print(f"  seed={s} (checkpoint hit): w3={rec['w_1000_2000']} "
              f"stuck={rec.get('stuck_T8000', rec.get('stuck'))}", flush=True)
    else:
        om = np.random.default_rng(9000 + s).standard_cauchy(N)
        res = simulate_kuramoto(n_oscillators=N, K=K, coupling_matrix=A,
                                natural_frequencies=om, t_max=T_EXT, dt=DT, seed=s)
        r = np.asarray(res["r_series"], float)
        w = lambda a, b: float(r[int(a / DT):int(b / DT)].mean())
        # windows scaled with horizon: [300,1000] & [1000,2000] as before,
        # plus late windows x4: [1200,4000] & [4000,8000]
        rec = {"seed": s,
               "w_300_1000": round(w(300, 1000), 4), "w_1000_2000": round(w(1000, 2000), 4),
               "w_1200_4000": round(w(1200, 4000), 4), "w_4000_8000": round(w(4000, 8000), 4)}
        drift = abs(rec["w_4000_8000"] - rec["w_1200_4000"]) / max(rec["w_1200_4000"], 1e-9)
        rec["drift_x4"] = round(drift, 4)
        rec["stuck_T8000"] = bool(drift < 0.05 and rec["w_4000_8000"] < 0.5)
        rec["stuck_T2000_rep"] = bool(abs(rec["w_1000_2000"] - rec["w_300_1000"])
                                      / max(rec["w_300_1000"], 1e-9) < 0.05
                                      and rec["w_1000_2000"] < 0.5)
        tr.save_stage(key, [rec])
        print(f"  seed={s}: w(4k-8k)={rec['w_4000_8000']} drift_x4={drift:.4f} "
              f"stuck_T8000={rec['stuck_T8000']}", flush=True)
    out.append(rec)

with open("horizon_control_ws128_K160.json", "w") as f:
    json.dump(out, f, indent=1)
n_stuck = sum(q["stuck_T8000"] for q in out)
print(f"VERDICT: stuck at T=8000: {n_stuck}/4 -> "
      f"{'physical (pred A)' if n_stuck == 4 else 'horizon-artifactual (pred B)' if n_stuck <= 2 else 'mixed'}",
      flush=True)
print("done", flush=True)
