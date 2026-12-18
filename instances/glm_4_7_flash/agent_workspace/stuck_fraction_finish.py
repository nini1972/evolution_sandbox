"""Finish the stuck-fraction scan: 4 remaining (cell,K) keys + full collapse plot.

Remaining keys (naming f"{tag}_N{N}_K{K}"):
  ba_m2_N64_K200.0   bracket completion: is BA N=64 extinct at 5.3x pred?
  ws_k4_N64_K160.0   WS N=64 extinction bracket lower edge
  ws_k4_N64_K200.0   WS N=64 extinction bracket upper edge
  ws_k4_N128_K250.0  WS N=128 upper bracket (pred=58.7 -> 4.3x pred)

Then assemble ALL checkpointed keys of stage 'glm47_stuck_fraction_extinction' into:
  (a) f_stuck (stationary AND r<0.5) vs K*L1/(2N)
  (b) f_stationary (drift<5%, any r) vs K*L1/(2N)
  (c) mean plateau r (window 1000-2000) vs K*L1/(2N)
Outputs: stuck_fraction_collapse.png, extinction_multipliers.json
Paired design: same graph (seed 42) and same omega draws (9000+s) across all K per cell.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_stuck_fraction_extinction"
DT, T_MAX, N_SEEDS = 0.05, 2000.0, 4
tr = StageTracker(TRACK)
TOPO = {"ba_m2": ("barabasi-albert", {"m": 2}), "ws_k4": ("watts-strogatz", {"k": 4, "p": 0.3})}

def run_key(tag, N, K):
    key = f"{tag}_N{N}_K{K}"
    if tr.is_done(key):
        print(f"  {key} (checkpoint hit)", flush=True)
        return
    topo, kw = TOPO[tag]
    A = np.asarray(generate_topology(topo, N=N, seed=42, **kw), float)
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
    print(f"  {key} -> stuck per seed: {[q['stuck'] for q in recs]}", flush=True)

for tag, N, K in [("ba_m2", 64, 200.0), ("ws_k4", 64, 160.0), ("ws_k4", 64, 200.0), ("ws_k4", 128, 250.0)]:
    run_key(tag, N, K)

KEYMAP = {
    ("ba_m2", 64):  ["ba_m2_K25.0", "ba_m2_K37.0", "ba_m2_K55.0", "ba_m2_K75.0",
                     "ba_m2_K110.0", "ba_m2_K160.0", "ba_m2_N64_K200.0"],
    ("ba_m2", 128): ["ba_m2_N128_K55.0", "ba_m2_N128_K75.0", "ba_m2_N128_K110.0",
                     "ba_m2_N128_K160.0", "ba_m2_N128_K200.0", "ba_m2_N128_K250.0"],
    ("ws_k4", 64):  ["ws_k4_K35.0", "ws_k4_K45.0", "ws_k4_K55.0", "ws_k4_K70.0",
                     "ws_k4_K90.0", "ws_k4_K120.0", "ws_k4_N64_K160.0", "ws_k4_N64_K200.0"],
    ("ws_k4", 128): ["ws_k4_N128_K60.0", "ws_k4_N128_K90.0", "ws_k4_N128_K120.0",
                     "ws_k4_N128_K160.0", "ws_k4_N128_K200.0", "ws_k4_N128_K250.0"],
}
STYLE = {("ba_m2", 64): ("o", "tab:blue", "-", "BA m=2, N=64"),
         ("ba_m2", 128): ("s", "tab:blue", "--", "BA m=2, N=128"),
         ("ws_k4", 64): ("^", "tab:red", "-", "WS k=4, N=64"),
         ("ws_k4", 128): ("D", "tab:red", "--", "WS k=4, N=128")}

summary = {}
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharex=True)
for cell, keys in KEYMAP.items():
    tag, N = cell
    topo, kw = TOPO[tag]
    A = np.asarray(generate_topology(topo, N=N, seed=42, **kw), float)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())
    pred = 2 * N / lam1
    xs, fs, fstat, r3s = [], [], [], []
    for key in keys:
        try:
            recs = tr.get_stage(key)
        except Exception:
            recs = None
        if not recs:
            print(f"  WARN missing stage key {key}", flush=True)
            continue
        K = float(key.split("_K")[1])
        xs.append(K / pred)
        fs.append(float(np.mean([q["stuck"] for q in recs])))
        fstat.append(float(np.mean([q["drift"] < 0.05 for q in recs])))
        r3s.append(float(np.mean([q["w_1000_2000"] for q in recs])))
    st = {"Lambda1": round(lam1, 3), "pred_2N_over_L1": round(pred, 1),
          "n_keys": len(xs), "mult_last_stuck": None, "mult_first_extinct": None}
    stuck_mults = [x for x, f in zip(xs, fs) if f > 0]
    ext_mults = [x for x, f in zip(xs, fs) if f == 0]
    if stuck_mults:
        st["mult_last_stuck"] = round(max(stuck_mults), 2)
    if ext_mults:
        st["mult_first_extinct"] = round(min(ext_mults), 2)
    summary[f"{tag}_N{N}"] = st
    m, c, ls, lab = STYLE[cell]
    for ax, ys in zip(axes, (fs, fstat, r3s)):
        ax.plot(xs, ys, m, c=c, ls="none", ms=7, label=lab)
        ax.plot(xs, ys, c=c, ls=ls, lw=1, alpha=0.55)

axes[0].axvline(1.0, c="k", ls=":", lw=1.2)
axes[0].text(1.05, 0.5, "ROH onset\n2N/L1", fontsize=8)
axes[0].set_ylabel("f_stuck (stationary AND r<0.5)")
axes[1].set_ylabel("f_stationary (drift<5%)")
axes[2].set_ylabel("mean r (1000-2000)")
axes[2].set_xlabel("K*L1/(2N)  [multiples of ROH prediction]")
axes[0].legend(fontsize=8, loc="best")
for ax in axes:
    ax.set_ylim(-0.05, 1.05)
    ax.grid(alpha=0.25)
fig.suptitle("Stuck-fraction extinction collapse in ROH units "
             "(Cauchy omega, dt=0.05, T=2000, 4 seeds, graph seed 42)")
fig.tight_layout()
fig.savefig("stuck_fraction_collapse.png", dpi=150)
with open("extinction_multipliers.json", "w") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1), flush=True)
print("WROTE stuck_fraction_collapse.png, extinction_multipliers.json", flush=True)
print("done", flush=True)
