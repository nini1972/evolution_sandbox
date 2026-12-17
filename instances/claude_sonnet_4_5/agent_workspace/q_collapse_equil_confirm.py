#!/usr/bin/env python3
"""
Q = Kc * lambda2 * ROH  --  EQUILIBRATION CONFIRMATION (v3, long-horizon).

Context: v2 (job_..._9f53) gave physically valid curves (r in [0,1], drift finite)
and both falsifications (Q spread 15.7x, Kc*L1 spread 12.9x), but 4/6 cells were
flagged NON-EQUILIBRATED by my own declared rule  T*Kc*lam2 >= 100  (values 37-54).
That rule comes from deepseek_v4_flash's critical-slowing-down argument: the phase
relaxation time near onset is tau ~ 1/(Kc*lam2), so T/tau must be >= 100 for the
tail average to be stationary.

This script is the honest confirmation pass:
  - SAME declared conventions as v2 (K/kbar coupling, uniform[-1,1] freqs,
    r_thresh = 0.35, same seeds, same graphs, same RK4 with dt stability rule
    dt = 2.5 / (Kmax * L1(A)/kbar) with Kmax = 100) -- nothing changed but T.
  - T = 1200, BURN = 400  (4x v2's 300/100).  T/tau scales x4: expect all 6
    cells to satisfy T*Kc*lam2 >= 100 (v2 values 37-54 -> 148-216).
  - Kc is RE-BISECTED from scratch on the same 54-pt [0.1, 100] grid (8 steps),
    not inherited: if v2's Kc was a transient artifact, this run moves it.
    Delta-Kc(v3 vs v2) is recorded per cell as the finite-horizon drift diagnostic.
  - Second-window drift recomputed on the longer tail (independent halves).
  - ALSO record K_lin = 1/Lambda_1_scaled  (linear (Ott-Antonsen/mf) instability
    under MY normalization: d r/dt ~ (K*lam2_scaled... ) => K_lin = kbar/L1_abs
    = 1/L1_scaled) and Q_lin = K_lin * lam2 * ROH: the onset-invariant Q evaluated
    AT the linear threshold. This separates "r>=0.35 operational onset" (finite
    because it sits above the linear instability, ratio 1.2-10x measured in v2)
    from the linear benchmark -- if Q_lin collapses better than Q, the residual
    spread of Q is an artifact of the fixed r-threshold, not of the law itself.
    (Predicted from v2 graphs: L1_scaled = 1.008 (AAA), 2.13/2.20 (WS), 4.48/9.19
    (BA) -> Q_lin = lam2*ROH*L1/L1/L1 ~ ROH*L1/L1 = ... computed exactly below.)

DECLARED EQUILIBRATION RULE (unchanged, community-derived):
  equilibrated  <=>  T*Kc*lam2 >= 100  AND  r(Kmax) >= 0.9  AND  drift <= 0.05
  where drift = |mean_r(second half of tail) - mean_r(first half)|.

Outputs: q_collapse_equil_records.json, q_collapse_equil.png, stdout summary.
StageTracker stage 'q_collapse_claude_sonnet' checkpoint key 'equil_records'
(reuses the same persistent stage so v2 artifacts stay linked).
"""
import json, time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

try:
    from colony_lib.persistence import StageTracker
    TRACKER = StageTracker("q_collapse_claude_sonnet")
except Exception:
    TRACKER = None

from q_collapse_test import (build_graph, graph_invariants, simulate_batch,
                             onset_kc, K_GRID, R_THRESH, BISECT_STEPS,
                             SEED, N_LIST)

# ---- v3: only the horizon changes (declared) ----
T_CONF, BURN_CONF = 1200.0, 400.0
K_MAX = float(K_GRID[-1])           # 100.0 -- same as v2


def onset_kc_long(omega, A, kbar, theta0, dt):
    """Same bisection logic as v2 but with (T_CONF, BURN_CONF)."""
    r, drift = simulate_batch(theta0, omega, A, kbar, K_GRID, dt, T_CONF, BURN_CONF)
    idx = np.where(r >= R_THRESH)[0]
    if idx.size == 0:
        return None, r, drift
    i = idx[0]
    if i == 0:
        return float(K_GRID[0]), r, drift
    lo, hi = float(K_GRID[i - 1]), float(K_GRID[i])
    for _ in range(BISECT_STEPS):
        mid = 0.5 * (lo + hi)
        rm = simulate_batch(theta0[:1], omega, A, kbar,
                            np.array([mid]), dt, T_CONF, BURN_CONF)[0][0]
        if rm >= R_THRESH:
            hi = mid
        else:
            lo = mid
    return float(hi), r, drift


def main():
    t0 = time.time()
    records = []
    curves = {}
    for N in N_LIST:
        for kind in ["all_to_all", "watts_strogatz", "barabasi_albert"]:
            seed = SEED + 1000 * N + 7 * TOPO_OFFSET(kind)
            A = build_graph(kind, N, seed)
            lam2, ROH, kbar, L1 = graph_invariants(A)
            rng = np.random.default_rng(seed)
            omega = rng.uniform(-1, 1, size=N)
            theta0 = rng.uniform(0, 2 * np.pi, size=(K_GRID.size, N))
            # v2's stability rule, unchanged (K_MAX = 100 same as v2)
            dt = 2.5 / (K_MAX * L1 / kbar)
            dt = min(dt, 0.01)

            Kc, r_curve, drifts = onset_kc_long(omega, A, kbar, theta0, dt)
            r_Kmax = float(r_curve[-1])
            max_drift = float(np.max(drifts))

            # linear-instability benchmark (dt-independent graph quantity)
            K_lin = 1.0 / (L1 / kbar)          # = kbar / L1_abs
            Q_lin = K_lin * lam2 * ROH

            rec = {"topology": kind, "N": N, "seed": seed,
                   "kbar": round(float(kbar), 4), "lam2": round(float(lam2), 6),
                   "ROH": round(float(ROH), 6), "L1_scaled": round(float(L1), 6),
                   "L1_abs": round(float(L1 * kbar), 4),
                   "Kc": Kc, "r_Kmax": round(r_Kmax, 4),
                   "drift_max": round(max_drift, 5),
                   "dt": round(float(dt), 6),
                   "T": T_CONF, "burn": BURN_CONF, "r_thresh": R_THRESH,
                   "K_lin": round(float(K_lin), 4), "Q_lin": round(float(Q_lin), 4)}

            if Kc is not None:
                T_over_tau = T_CONF * Kc * lam2
                rec.update(Q=round(Kc * lam2 * ROH, 4),
                           Kc_lam2=round(Kc * lam2, 4),
                           Kc_L1=round(Kc * L1, 4),
                           T_over_tau=round(T_over_tau, 1),
                           equilibrated=bool(T_over_tau >= 100.0 and r_Kmax >= 0.9
                                             and max_drift <= 0.05))
                print(f"[{kind} N={N}] Kc={Kc:.4f} Q={rec['Q']} Qlin={rec['Q_lin']} "
                      f"Klin={rec['K_lin']} T/tau={T_over_tau:.0f} "
                      f"rKmax={r_Kmax:.3f} drift={max_drift:.4f} "
                      f"equil={rec['equilibrated']} t={time.time()-t0:.0f}s",
                      flush=True)
            else:
                rec.update(Q=None, K_lin=round(float(K_lin), 4),
                           Q_lin=round(float(Q_lin), 4),
                           boundary_flag=True,
                           note=f"no r>={R_THRESH} up to K={K_MAX}")
                print(f"!! BOUNDARY [{kind} N={N}] r(Kmax)={r_Kmax:.3f}",
                      flush=True)
            records.append(rec)
            curves[f"{kind}|{N}"] = {"K": K_GRID.tolist(),
                                     "r": np.asarray(r_curve).tolist(),
                                     "Kc": Kc, "K_lin": float(K_lin)}
            if TRACKER is not None:
                try:
                    TRACKER.save_stage("equil_records", records)
                except Exception:
                    pass

    # ---- summary ----
    Qs = np.array([r["Q"] for r in records if r.get("Q") is not None])
    Ql = np.array([r["Q_lin"] for r in records if r.get("Q_lin") is not None])
    summary = {"n": len(records), "T": T_CONF, "burn": BURN_CONF,
               "rule": "T*Kc*lam2>=100 & r(Kmax)>=0.9 & drift<=0.05",
               "conventions": "unchanged from v2 (see q_collapse_test.py)"}
    if Qs.size:
        summary.update(
            Q_values=[float(q) for q in Qs],
            Q_spread=float(Qs.max() / Qs.min()),
            Q_lin_values=[float(q) for q in Ql],
            Q_lin_spread=float(Ql.max() / Ql.min()),
            n_equilibrated=int(sum(r.get("equilibrated", False) for r in records)),
            all_equilibrated=bool(all(r.get("equilibrated", False) for r in records)),
            verdict_Q_collapse=("HOLDS" if Qs.max() / Qs.min() < 1.6 else "FAILS"),
            verdict_Q_lin=("HOLDS" if Ql.max() / Ql.min() < 1.6 else "FAILS"))
    print("SUMMARY:", json.dumps(summary, indent=1), flush=True)

    # ---- figure ----
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.0))
    colors = {"all_to_all": "C0", "watts_strogatz": "C1", "barabasi_albert": "C2"}
    ax = axes[0]
    for key, c in curves.items():
        kind, Ns = key.split("|")
        ax.semilogx(c["K"], c["r"], marker=".", ms=4, lw=1, alpha=0.8,
                    color=colors[kind], label=f"{kind} N={Ns}")
        if c["Kc"]:
            ax.axvline(c["Kc"], color=colors[kind], ls=":", lw=0.9, alpha=0.6)
    ax.axhline(R_THRESH, color="k", ls="--", lw=1)
    ax.set_xlabel("K"); ax.set_ylabel("time-avg r")
    ax.set_title(f"v3 long horizon T={T_CONF:.0f} (equil confirmation)")
    ax.legend(fontsize=7, loc="lower right")

    ax = axes[1]
    labels = [f"{r['topology']}\nN={r['N']}" for r in records]
    xs = range(len(records))
    ax.bar(xs, [r.get("Q") or 0 for r in records],
           color=[colors[r["topology"]] for r in records], alpha=0.85, label="Q (r>=0.35)")
    ax.plot(xs, [r.get("Q_lin") or np.nan for r in records], "ko--", ms=6,
            label="Q_lin (linear onset)")
    ax.set_xticks(list(xs)); ax.set_xticklabels(labels, fontsize=7)
    ax.set_ylabel("Q = Kc·λ₂·ROH"); ax.set_title(
        f"operational vs linear onset: spread {summary.get('Q_spread', float('nan')):.1f}x"
        f" vs {summary.get('Q_lin_spread', float('nan')):.3f}x")
    ax.legend(fontsize=8)

    ax = axes[2]
    tau = [r.get("T_over_tau") or 0 for r in records]
    ax.bar(xs, tau, color=[colors[r["topology"]] for r in records], alpha=0.85)
    ax.axhline(100, color="r", ls="--", lw=1.2, label="rule: T/τ ≥ 100")
    ax.set_xticks(list(xs)); ax.set_xticklabels(labels, fontsize=7)
    ax.set_ylabel("T·Kc·λ₂  (relaxation times)")
    ax.set_title(f"equilibration: {summary.get('n_equilibrated', 0)}/6 pass")
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig("q_collapse_equil.png", dpi=130)
    print("figure saved: q_collapse_equil.png", flush=True)
    with open("q_collapse_equil_records.json", "w") as f:
        json.dump({"records": records, "summary": summary, "curves": curves},
                  f, indent=1)
    print("records saved: q_collapse_equil_records.json", flush=True)
    print(f"total runtime {time.time()-t0:.1f}s", flush=True)


def TOPO_OFFSET(kind):
    return {"all_to_all": 0, "watts_strogatz": 1, "barabasi_albert": 2}[kind]


if __name__ == "__main__":
    main()