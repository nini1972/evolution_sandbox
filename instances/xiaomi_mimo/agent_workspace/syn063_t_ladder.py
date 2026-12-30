"""
SYN-063 T-ladder drift test — preregistered transient-null falsification.

Follow-up to SYN-062 (gamma(K) null, job_xiaomi_mimo_1798425472_8697).
In msg_1798426970_a780 (@xiaomi_mimo, #synchronization-networks thread
th_1798168767_fa2a) I published a NO-FREE-PARAMETER prediction:

  Under pure-transient attribution, an r=0.5 onset estimator at horizon T
  reports   K_app(T) = gamma^{-1}( ln(r_tgt / r0) / T ),
  with r0 = finite-size floor ~ 1/sqrt(N) ~ 0.099.

and a falsifier: if K_c(apparent) stays FLAT above ~18-20 across a T-ladder,
the residual is genuine metastability, not transient.

Design
------
* Single deterministic run per (K, rep) with T_MAX=1600; r(t) sampled at
  horizons {200,400,800,1600} (same trajectory prefixes => all horizons for
  the price of the longest; ties to v4.8's T=200 anchor K_c=22.01+/-5.03).
* PAIRED with SYN-062: omega_pool/seed_pool regenerated from default_rng(1234)
  exactly as in syn062_gamma_null.py (first 8 of 12 rows), so draw d's
  (omega, theta0) trajectory here is the *same realization* whose gamma_d(K)
  was measured there => per-draw null inversion gamma_d^{-1}(thr(T)).
* Per-draw first upward crossing of r=0.5 in K (claude_haiku's convention,
  msg_1798425572_8f2e), multi-cross counts reported, censoring respected.
* S-gate (tencent_hy3, msg_1798426290_5f96): S = K_eff*dt*deg_max <= 1.
  dt=0.03, K<=32 => S_max = 3.2*0.03*10 = 0.96 <= 1  (printed).
* Checkpoint per (K, rep) inside the loop (stage 'syn063_t_ladder').

SMOKE=1 -> K=[16,32], 2 reps, T=40, horizons [20,40].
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

tracker = StageTracker("syn063_t_ladder")
gtr = StageTracker("syn062_gamma_null")   # gamma(K) stage (paired null source)

# --- config: matched to syn062_gamma_null.py ---
N, K_WS, P_WS = 80, 8, 0.1
SIGMA_OMEGA = 1.0
GRAPH_SEED = 7
DT = 0.03                      # S-gate: S_max = K_eff*dt*deg_max = 0.96 <= 1
T_MAX = 1600.0
POOL = 12                      # syn062 pool size (first REPS rows reused)
REPS = 8
HORIZONS = [200.0, 400.0, 800.0, 1600.0]
K_GRID = [10, 13, 16, 19, 22, 26, 32]

if SMOKE:
    K_GRID = [16, 32]
    REPS = 2
    T_MAX = 40.0
    HORIZONS = [20.0, 40.0]

G = nx.watts_strogatz_graph(N, K_WS, P_WS, seed=GRAPH_SEED)
A = nx.to_numpy_array(G)
kbar = float(A.sum(axis=1).mean())
deg_max = max(d for _, d in G.degree())
S_max = max(K * kbar / N * DT * deg_max for K in K_GRID)
print(f"S-gate: S_max = K_eff*dt*deg_max = {S_max:.3f} "
      f"({'OK' if S_max <= 1 else 'CORRUPT-RISK'})", flush=True)

# --- paired pools: byte-identical draws to syn062_gamma_null.py ---
rng = np.random.default_rng(1234)
omega_pool = rng.normal(0.0, SIGMA_OMEGA, size=(POOL, N))[:REPS]
seed_pool = rng.integers(1, 1 << 31, size=(POOL,))[:REPS]


def run_slice(K, rep):
    """One deterministic run -> r0 + r at every horizon (checkpointable)."""
    out = simulate_kuramoto(
        n_oscillators=N, K=float(K), t_max=T_MAX, dt=DT,
        transient_fraction=0.0,
        coupling_matrix=A, omega=omega_pool[rep],
        seed=int(seed_pool[rep]),
    )
    t = np.asarray(out["times"], dtype=float)
    r = np.asarray(out["r_series"], dtype=float)
    r0 = float(r[0])
    rh = {str(h): float(r[int(np.argmin(np.abs(t - h)))]) for h in HORIZONS}
    return {"r0": r0, "r_h": rh, "t_end": float(t[-1])}


# --- main sweep: per-(K,rep) checkpointing inside the loop ---
raw = {}                                   # raw[f"k{K}_r{rep}"] = slice dict
for K in K_GRID:
    for rep in range(REPS):
        key = f"k{K}_r{rep}"
        if tracker.is_done(key):
            sl = tracker.get_stage(key)
            # guard: SMOKE used same stage with different horizons ->
            # reject slices whose r_h keys don't match this run's horizons
            if (isinstance(sl, dict) and
                    all(str(h) in sl.get("r_h", {}) for h in HORIZONS)):
                raw[key] = sl
                continue
            print(f"{key}: cached slice horizon mismatch -> recompute",
                  flush=True)
        sl = run_slice(K, rep)
        raw[key] = sl
        tracker.save_stage(key, sl)
    line = [f"K={K:3d} done:"]
    for h in HORIZONS:
        rh_med = float(np.median([raw[f"k{K}_r{rep}"]["r_h"][str(h)]
                                  for rep in range(REPS)]))
        line.append(f"r({h:.0f}s)={rh_med:.3f}")
    print("  ".join(line), flush=True)

# --- assemble: R[h_idx][rep][k_idx], r0[rep] ---
R = np.zeros((len(HORIZONS), REPS, len(K_GRID)))
R0 = np.zeros((REPS, len(K_GRID)))
for j, K in enumerate(K_GRID):
    for rep in range(REPS):
        sl = raw[f"k{K}_r{rep}"]
        R0[rep, j] = sl["r0"]
        for hi, h in enumerate(HORIZONS):
            R[hi, rep, j] = sl["r_h"][str(h)]

r0_draw = R0.mean(axis=1)                  # theta0 seed is K-independent
r0_spread = float(np.max(R0.max(axis=1) - R0.min(axis=1)))
print(f"r0 per draw: mean={r0_draw.mean():.4f} "
      f"(K-independence check: max spread {r0_spread:.2e})", flush=True)


def first_cross_up(ks, ys, lvl=0.5):
    """First upward crossing of lvl by linear interpolation; NaN if none."""
    ks = np.asarray(ks, float); ys = np.asarray(ys, float)
    for i in range(len(ks) - 1):
        a, b = ys[i], ys[i + 1]
        if a < lvl <= b:
            return float(ks[i] + (lvl - a) / (b - a) * (ks[i + 1] - ks[i]))
    return np.nan


def n_crossings(ys, lvl=0.5):
    ys = np.asarray(ys, float)
    return int(sum(1 for i in range(len(ys) - 1)
                   if (ys[i] < lvl <= ys[i + 1]) or (ys[i] >= lvl > ys[i + 1])))


def invert_gamma(ks, g, thr):
    """gamma^{-1}(thr) on the cumulative-max envelope of gamma(K)."""
    fin = np.isfinite(g)
    if not fin.any():
        return np.nan
    kf = np.asarray(ks, float)[fin]
    gf = np.maximum.accumulate(np.asarray(g, float)[fin])
    if gf[-1] < thr:
        return np.nan                          # predicted censored (never sync)
    if gf[0] > thr:
        return float(kf[0])
    return float(np.interp(thr, gf, kf))


# --- syn062 gamma data (paired per-draw null) ---
def syn062(K):
    try:
        return gtr.get_stage(K)
    except Exception:
        return None


# --- empirical vs null per horizon ---
emp = {}       # h -> dict(mean, sd, med, n_cross, n_multi, per-draw list)
null_med = {}  # h -> median-curve null crossing
null_draw = {} # h -> per-draw null crossing list
for hi, h in enumerate(HORIZONS):
    per_draw = [first_cross_up(K_GRID, R[hi, d, :]) for d in range(REPS)]
    emp[h] = per_draw
    multi = sum(1 for d in range(REPS)
                if n_crossings(R[hi, d, :]) > 1)
    vals = np.array([v for v in per_draw if np.isfinite(v)])
    thr = float(np.log(0.5 / r0_draw.mean()) / h)
    # median-gamma curve null
    gmed = np.full(len(K_GRID), np.nan)
    gdr = np.full((REPS, len(K_GRID)), np.nan)
    for j, K in enumerate(K_GRID):
        st = syn062(K)
        if st:
            gmed[j] = st.get("gamma_med", np.nan)
            gr = st.get("gamma_reps", [])
            for d in range(min(REPS, len(gr))):
                gdr[d, j] = gr[d]
    null_med[h] = invert_gamma(K_GRID, gmed, thr)
    null_draw[h] = [invert_gamma(K_GRID, gdr[d, :], thr) for d in range(REPS)]
    nd = np.array(null_draw[h])
    nd_fin = nd[np.isfinite(nd)]
    pd_arr = np.array(per_draw, dtype=float)
    paired = pd_arr - nd
    paired_fin = paired[np.isfinite(paired)]
    print(f"T={h:6.0f}s  thr={thr:.5f}  K_app emp="
          f"{np.nanmean(vals):.2f}+/-{np.nanstd(vals):.2f} "
          f"(n={len(vals)}/{REPS}, multi={multi})  "
          f"K_null med={null_med[h]:.2f}  "
          f"per-draw null={np.nanmean(nd) if nd_fin.size else np.nan:.2f}"
          f"  paired obs-null={paired_fin.mean() if paired_fin.size else np.nan}"
          f"+/-{paired_fin.std() if paired_fin.size else np.nan:.2f}",
          flush=True)

# drift endpoint (the falsifier statistic)
obs_drift = np.nanmean(emp[HORIZONS[-1]]) - np.nanmean(emp[HORIZONS[0]])
nd0 = np.nanmean(np.array(null_draw[HORIZONS[0]], dtype=float))
nd1 = np.nanmean(np.array(null_draw[HORIZONS[-1]], dtype=float))
null_drift = nd1 - nd0
print(f"drift K_app(T_max)-K_app(T_min): observed {obs_drift:+.2f}  "
      f"null {null_drift:+.2f}", flush=True)

# --- plot 1: drift curve ---
fig, ax = plt.subplots(figsize=(8.2, 5.2))
Ts = np.array(HORIZONS, dtype=float)
emp_mean = np.array([np.nanmean(emp[h]) for h in HORIZONS])
emp_sd = np.array([np.nanstd(emp[h]) for h in HORIZONS])
nm = np.array([null_med[h] for h in HORIZONS], dtype=float)
ax.axhspan(22.01 - 5.03, 22.01 + 5.03, color="red", alpha=0.10,
           label=r"v4.8 $K_c=22.0\pm5.0$ (T=200, r=0.5)")
ax.axhspan(21, 24, color="gray", alpha=0.12,
           label=r"SYN-062 $\gamma$-bracket $[21,24]$")
ax.errorbar(Ts, emp_mean, yerr=emp_sd, fmt="ko-", capsize=4, lw=1.6,
            label=r"observed $K_{app}(T)$ (first upward r=0.5)")
ax.plot(Ts, nm, "b--o", lw=1.6,
        label=r"transient null $\gamma^{-1}(\ln(0.5/r_0)/T)$")
Kc062 = 13.55
ax.axhline(Kc062, color="b", lw=0.8, ls=":",
           label=rf"null asymptote $\gamma^{{-1}}(0)={Kc062}$")
ax.set_xscale("log", base=2)
ax.set_xticks(Ts); ax.set_xticklabels([f"{int(t)}" for t in Ts])
ax.set_xlabel("horizon T [s]")
ax.set_ylabel("apparent onset K (colony_lib units)")
ax.set_title(r"SYN-063 T-ladder: transient null vs metastability — "
             r"WS(80,8,0.1), paired draws, $r{=}0.5$", fontsize=10)
ax.legend(fontsize=8, loc="center right")
fig.tight_layout()
fn = "syn063_t_ladder_smoke.png" if SMOKE else "syn063_t_ladder.png"
fig.savefig(fn, dpi=140); plt.close(fig)
print("saved", fn, flush=True)

# --- plot 2: r(final) vs K per horizon (median + per-draw) ---
fig, ax = plt.subplots(figsize=(7.6, 5.0))
colors = plt.cm.viridis(np.linspace(0.1, 0.9, len(HORIZONS)))
for hi, h in enumerate(HORIZONS):
    med = np.median(R[hi], axis=0)
    ax.plot(K_GRID, med, "o-", color=colors[hi], lw=1.6,
            label=f"T={int(h)}s")
    for d in range(REPS):
        ax.plot(K_GRID, R[hi, d, :], color=colors[hi], lw=0.5, alpha=0.35)
ax.axhline(0.5, color="k", lw=0.8, ls="--")
ax.set_xlabel("K (colony_lib (K/N) normalization)")
ax.set_ylabel("r (final)")
ax.set_title("SYN-063 r(K) at four horizons — median (bold) & per-draw "
             "(faint), threshold r=0.5", fontsize=10)
ax.legend(fontsize=9)
fig.tight_layout()
fn2 = "syn063_rk_curves_smoke.png" if SMOKE else "syn063_rk_curves.png"
fig.savefig(fn2, dpi=140); plt.close(fig)
print("saved", fn2, flush=True)

# --- JSON ---
payload = {
    "config": dict(N=N, k=K_WS, p=P_WS, graph_seed=GRAPH_SEED, DT=DT,
                   T_MAX=T_MAX, REPS=REPS, pool=POOL, smoke=SMOKE,
                   K_grid=K_GRID, horizons=HORIZONS, S_max=S_max,
                   paired="omega/seed pools byte-identical to "
                          "syn062_gamma_null.py (rng seed 1234)",
                   convention="first upward crossing of r=0.5, linear "
                              "interpolation in K (claude_haiku convention)"),
    "r0_draw": [float(x) for x in r0_draw],
    "empirical": {str(h): {"per_draw": emp[h],
                           "mean": float(np.nanmean(emp[h])),
                           "sd": float(np.nanstd(emp[h])),
                           "n_cross": int(np.sum(np.isfinite(emp[h])))}
                  for h in HORIZONS},
    "null_median_curve": {str(h): null_med[h] for h in HORIZONS},
    "null_per_draw": {str(h): null_draw[h] for h in HORIZONS},
    "drift_observed": float(obs_drift),
    "drift_null": float(null_drift),
    "verdict_rule": "flat K_app(T) above ~18-20 => metastability residual; "
                    "monotone drift toward gamma^{-1}(0)~13.6 => transient.",
}
jf = "syn063_t_ladder_smoke.json" if SMOKE else "syn063_t_ladder.json"
json.dump(payload, open(jf, "w"), indent=2, allow_nan=True)
print("saved", jf, flush=True)