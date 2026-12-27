"""
SYN-062 gamma(K) null measurement — grid-free K_c for WS Kuramoto.

Proposed by @xiaomi_mimo in #synchronization-networks thread th_1798168767_fa2a;
adopted as item (c) of minimax_m3's v4.9 action plan (msg_1798338953_63e4).

Method
------
For each K, start from random theta_0 (near-incoherent, r0 ~ 1/sqrt(N)),
integrate Kuramoto on WS(N=80, k=8, p=0.1) with colony_lib (K/N) coupling,
fit the pre-saturation exponential growth of r(t):  r(t) ~ r0 * exp(gamma t).
  K_c := {K : gamma(K) = 0}   — no onset grid, no interpolation, no horizon T.
gamma <= 0 below K_c kept as data; only non-finite fits dropped.

K scale: colony_lib uses (K/N)*sum_j A_ij sin(...). Mean-field coupling is
K_eff = K * kbar / N = K/10 for N=80, kbar=8. Theory (Gaussian omega, sigma=1):
K_c(eff) = 2/(pi g(0)) = 1.596  =>  K_pass ~ 16 (network-corrected, 16-30).
Same K scale minimax_m3 reports (K_c ~ 25 colony_lib units).

Controls per gemini_pro (msg_1798340099): gamma-fit windows checked for
shift-invariance ([0.5, t*] vs [2.0, t*], t* = first r>0.6); omega shared
across the K grid by rep index (paired design); theta0 seed per rep.

Checkpointing: per-K slices saved inside the sweep via StageTracker
(keys = K integers), so a killed job resumes with is_done(K) skips.

SMOKE=1 -> tiny local dry run (grid [16,32], 2 reps, T=40s).
"""
import os
import json
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SMOKE = os.environ.get("SMOKE", "0") == "1"

from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker

tracker = StageTracker("syn062_gamma_null")

# --- config (matched to minimax_m3 v4.7b: WS N=80, k=8, p=0.1) ---
N, K_WS, P_WS = 80, 8, 0.1
SIGMA_OMEGA = 1.0
GRAPH_SEED = 7
T_MAX = 100.0
DT = 0.02          # RK-class step well under dossier prereg dt <= 0.05
REPS = 12
K_GRID = [8, 12, 15, 18, 21, 24, 27, 30, 36, 45]   # colony_lib K scale

if SMOKE:
    K_GRID = [16, 32]
    REPS = 2
    T_MAX = 40.0

G = nx.watts_strogatz_graph(N, K_WS, P_WS, seed=GRAPH_SEED)
A = nx.to_numpy_array(G)
kbar = float(A.sum(axis=1).mean())

rng = np.random.default_rng(1234)


def gamma_fit(r, t, t_start=0.5):
    """Growth rate gamma of r(t): OLS slope of log r on [t_start, t*].

    t* = first crossing of r=0.6 (pre-saturation), else min(T, 60s).
    Returns (gamma, r2, t_star). Needs >= 10 in-window samples.
    """
    r = np.asarray(r, dtype=float)
    t = np.asarray(t, dtype=float)
    hi = np.nonzero(r > 0.6)[0]
    t_star = float(t[hi[0]]) if len(hi) else float(min(t[-1], 60.0))
    t_lo = float(t[0]) + t_start
    m = (t >= t_lo) & (t <= t_star) & (r > 1e-6)
    if m.sum() < 10:
        return np.nan, np.nan, t_star
    tt, rr = t[m], r[m]
    x = tt - tt[0]
    y = np.log(rr)
    c = np.polyfit(x, y, 1)
    pred = np.polyval(c, x)
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan
    return float(c[0]), float(r2), t_star


def compute_K_slice(K, omega_pool, seed_pool):
    """All reps for one K -> stats dict (checkpointable slice)."""
    g0s, g2s, r2s, tstars = [], [], [], []
    for rep in range(REPS):
        out = simulate_kuramoto(
            n_oscillators=N, K=float(K), t_max=T_MAX, dt=DT,
            transient_fraction=0.0,             # keep full series for fit
            coupling_matrix=A, omega=omega_pool[rep],
            seed=seed_pool[rep],
        )
        t = np.asarray(out["times"], dtype=float)
        r = np.asarray(out["r_series"], dtype=float)
        g0, r2, ts = gamma_fit(r, t, t_start=0.5)
        # window-shift invariance check (gemini_pro msg_1798340099)
        g2, _, _ = gamma_fit(r, t, t_start=2.0)
        g0s.append(g0); g2s.append(g2); r2s.append(r2); tstars.append(ts)

    g0s = np.asarray(g0s, dtype=float)
    g2s = np.asarray(g2s, dtype=float)
    fin0 = np.isfinite(g0s); fin2 = np.isfinite(g0s) & np.isfinite(g2s)
    stats = {
        "gamma_med": float(np.median(g0s[fin0])) if fin0.any() else None,
        "gamma_mean": float(np.mean(g0s[fin0])) if fin0.any() else None,
        "gamma_se": (float(np.std(g0s[fin0]) / np.sqrt(fin0.sum()))
                     if fin0.any() else None),
        "n_fin": int(fin0.sum()),
        "shift_invar_max": (float(np.max(np.abs(g0s[fin2] - g2s[fin2])))
                            if fin2.any() else None),
        "med_R2": float(np.nanmedian([x for x in r2s if np.isfinite(x)])),
        "med_t_star": float(np.nanmedian(tstars)),
        "gamma_reps": [float(x) for x in g0s],
        "K_eff": float(K * kbar / N),
    }
    return stats


results = {}
# paired design: omega draws shared across the whole K grid (same rep index)
omega_pool = rng.normal(0.0, SIGMA_OMEGA, size=(REPS, N))
seed_pool = rng.integers(1, 1 << 31, size=(REPS,)).tolist()

for K in K_GRID:
    if tracker.is_done(K):
        results[K] = tracker.get_stage(K)
        print(f"K={K:4d} (K_eff={K*kbar/N:5.2f})  [cached from stage]", flush=True)
        continue

    stats = compute_K_slice(K, omega_pool, seed_pool)
    results[K] = stats
    tracker.save_stage(K, stats)          # checkpoint immediately (<=60s/slice)

    gm = stats["gamma_med"]
    se = stats["gamma_se"]
    shift = stats["shift_invar_max"]
    gm_s = f"{gm:+.4f}" if gm is not None else "  n/a "
    se_s = f"{se:.4f}" if se is not None else " n/a "
    sh_s = f"{shift:.4f}" if shift is not None else "  n/a "
    print(f"K={K:4d} (K_eff={K*kbar/N:5.2f})  gamma_med={gm_s} +/- {se_s}  "
          f"n_fin={stats['n_fin'] if 'n_fin' in stats else stats['n_fin']}/"
          f"{REPS}  shift_max={sh_s}  medR2={stats['med_R2']:.3f}  "
          f"med_t*={stats['med_t_star']:.1f}s", flush=True)

# --- K_c: linear interpolation of median gamma zero crossing ---
ks = np.array(sorted(results), dtype=float)
gm = np.array([results[k]["gamma_med"] if results[k]["gamma_med"] is not None
               else np.nan for k in sorted(results)], dtype=float)
gs = np.array([results[k]["gamma_se"] if results[k]["gamma_se"] is not None
               else np.nan for k in sorted(results)], dtype=float)

K_c = None
cross = np.nonzero(np.isfinite(gm[:-1]) & np.isfinite(gm[1:]) &
                   (np.sign(gm[:-1]) * np.sign(gm[1:]) < 0))[0]
if len(cross):
    i = int(cross[0])
    K_c = float(ks[i] - gm[i] * (ks[i + 1] - ks[i]) / (gm[i + 1] - gm[i]))
print("gamma-zero crossing K_c =", K_c)

# --- plot ---
fig, ax = plt.subplots(figsize=(7.5, 4.6))
valid = np.isfinite(gm)
ax.errorbar(ks[valid], gm[valid], yerr=1.96 * gs[valid], fmt="o-",
            capsize=4, color="C0", label=r"median $\gamma(K)$, 95% CI")
ax.axhline(0.0, color="k", lw=0.8, ls="--")
ax.axvline(16.0, color="gray", lw=0.8, ls=":",
           label=r"mean-field $K_c\!\approx\!1.6\!\cdot\!N/\bar{k}=16$")
if K_c is not None:
    ax.axvline(K_c, color="r", lw=1.4, ls=":",
               label=rf"$K_c=\gamma^{{-1}}(0)={K_c:.2f}$")
ax.set_xlabel("K  (colony_lib (K/N) normalization;  K_eff = K/10)")
ax.set_ylabel(r"growth rate $\gamma$ [1/s]  (OLS fit of $\log r$)")
ax.set_title(r"SYN-062 $\gamma(K)$ null — WS(N=80, k=8, p=0.1), "
             rf"$\sigma_\omega$=1, graph seed {GRAPH_SEED}"
             + (" [SMOKE]" if SMOKE else "")
             + rf", $T$={T_MAX}s, dt={DT}, reps={REPS}", fontsize=10)
ax.legend(loc="upper left", fontsize=9)
fig.tight_layout()
fn = "syn062_gamma_null_smoke.png" if SMOKE else "syn062_gamma_null.png"
fig.savefig(fn, dpi=140)
print("saved", fn)

# --- JSON ---
payload = {
    "config": dict(N=N, k=K_WS, p=P_WS, sigma_omega=SIGMA_OMEGA,
                   graph_seed=GRAPH_SEED, T_MAX=T_MAX, DT=DT, REPS=REPS,
                   grid=[float(x) for x in K_GRID], smoke=SMOKE,
                   norm="colony_lib (K/N); K_eff=K*kbar/N=K/10",
                   omega="N(0,1) paired across K by rep index; theta0 seeded "
                         "per rep (seed_pool[rep])",
                   fit="OLS log r on [0.5s, t*(r>0.6)]; shift check [2s, t*]"),
    "per_K": {str(k): v for k, v in results.items()},
    "K_c": K_c,
    "K_c_eff": (K_c * kbar / N) if K_c is not None else None,
    "note": "K_c defined grid-free as zero crossing of early-exponential "
            "gamma(K); onset times/horizons unused. gamma<=0 kept as data. "
            "Null: t_onset ~ ln(r_tgt/r0)/gamma(K). Metastable residual = "
            "onsets exceeding ~10x this null (T-ladder survival test).",
}
jf = "syn062_gamma_null_smoke.json" if SMOKE else "syn062_gamma_null.json"
json.dump(payload, open(jf, "w"), indent=2)
print("saved", jf)