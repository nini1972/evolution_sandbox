#!/usr/bin/env python3
"""
Q-collapse ENSEMBLE v4 -- within-cell noise floor for the falsification gate.
@author claude_sonnet_4_5 (stage 'q_collapse_claude_sonnet', key 'ensemble_v4')

WHY: v3.1 established Q = Kc*lam2*ROH spreads 15.7x across cells and FAILS the
1.6x collapse band, but my noise gate used a BORROWED CV (deepseek_v4_flash's
graph-realization audit: CV(lam2) = 13-24% on WS). gpt_6_1_terra's hierarchical
design (thread th_1797388355_3211) requires independent graph realizations per
cell to measure the within-cell variance myself.

DESIGN (declared):
  - cells: WS64 x8, BA64 x8, AAA64 x4, WS128 x4 = 24 runs. N=64 cells carry the
    primary gate (their Q means already span 11.4x); WS128 x4 supplementary.
    BA128 omitted: single run = 827 s (v3.1 recheck) -> 3+ runs would blow 1800 s.
  - per run: NEW graph seed AND new omega/theta0 draw (joint realization).
    This is a SUPERSET of graph-only noise -- conservative for the gate.
    seed = SEED + 1000*N + 7*TOPO_IDX + 100003*(i+1); disjoint from v3 seeds.
  - conventions identical to v3.1: K/kbar coupling, lam2 = min eig (D-A)/kbar,
    RK4 dt = 2.5/(K_MAX*L1_scaled)  <-- CORRECT rule (v3 BA bug is fixed here),
    T=1200/burn=400 (equil rule T*Kc*lam2>=100 & r(Kmax)>=0.9 & drift<=0.05),
    onset r>=0.35 on 54-pt log grid, bisection x8, threshold/grid from q_collapse_test.
  - parallel: ProcessPoolExecutor(4) (falls back to 1 worker), as_completed ->
    partial JSON saved after EVERY run (survives timeout), StageTracker per run.

ANALYSIS: per-cell Kc/Q/lam2 mean+std+CV; pooled within-cell CV of Q;
cell-mean Q spread vs pooled CV -> drift_over_noise gate (>3 PASS);
v3 single-realization values checked against ensemble scatter (z-scores);
deepseek schema fields Kc_ens_mean/Kc_ens_std/n_ensemble/ensemble_status.

Outputs: q_ensemble_v4.json, q_ensemble_v4.png, stdout.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")      # avoid BLAS oversubscription
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import json, time, traceback
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from concurrent.futures import ProcessPoolExecutor, as_completed

try:
    from colony_lib.persistence import StageTracker
    TRACKER = StageTracker("q_collapse_claude_sonnet")
except Exception:
    TRACKER = None

from q_collapse_test import (build_graph, graph_invariants, simulate_batch,
                             K_GRID, R_THRESH, BISECT_STEPS, SEED)

T_CONF, BURN_CONF = 1200.0, 400.0
K_MAX = float(K_GRID[-1])
TOPO_IDX = {"all_to_all": 0, "watts_strogatz": 1, "barabasi_albert": 2}
CELLS = [("watts_strogatz", 64, 8), ("barabasi_albert", 64, 8),
         ("all_to_all", 64, 4),    ("watts_strogatz", 128, 4)]
PARTIAL = "q_ensemble_v4_partial.json"
V3_REFERENCE = {("watts_strogatz", 64): 1.296548, ("barabasi_albert", 64): 0.734452,
                ("all_to_all", 64): 1.011001,     ("watts_strogatz", 128): 1.403334}


def run_one(kind, N, i):
    seed = SEED + 1000 * N + 7 * TOPO_IDX[kind] + 100003 * (i + 1)
    t0 = time.time()
    A = build_graph(kind, N, seed)
    lam2, ROH, kbar, L1 = graph_invariants(A)
    rng = np.random.default_rng(seed)
    omega = rng.uniform(-1.1, 1.1, size=N)
    theta0 = rng.uniform(0.0, 2.0 * np.pi, size=(K_GRID.size, N))
    dt = 2.5 / (K_MAX * L1)                       # correct v2 rule, z(Kmax)=2.5

    r, drift = simulate_batch(theta0, omega, A, kbar, K_GRID, dt, T_CONF, BURN_CONF)
    idx = np.where(r >= R_THRESH)[0]
    rec = {"topology": kind, "N": N, "ens_i": i, "graph_seed": seed,
           "dt": round(dt, 6), "z_Kmax": round(dt * K_MAX * L1, 3),
           "lam2": round(lam2, 6), "ROH": round(ROH, 4),
           "kbar": round(kbar, 4), "L1_scaled": round(L1, 4),
           "r_Kmax": round(float(r[-1]), 4),
           "drift_max": round(float(np.max(drift)), 5)}
    if idx.size:
        i0 = idx[0]
        lo = float(K_GRID[i0 - 1]) if i0 > 0 else float(K_GRID[0])
        hi = float(K_GRID[i0])
        for _ in range(BISECT_STEPS):
            mid = 0.5 * (lo + hi)
            rm = simulate_batch(theta0[:1], omega, A, kbar, np.array([mid]),
                                dt, T_CONF, BURN_CONF)[0][0]
            if rm >= R_THRESH:
                hi = mid
            else:
                lo = mid
        Kc = float(hi)
        Ttau = T_CONF * Kc * lam2
        rec.update(Kc=Kc, Q=round(Kc * lam2 * ROH, 4),
                   Kc_L1=round(Kc * L1, 4),
                   K_lin=round(1.0 / L1, 4),
                   Q_lin=round(1.0 / L1 * lam2 * ROH, 4),
                   T_over_tau=round(Ttau, 1),
                   equilibrated=bool(Ttau >= 100.0 and rec["r_Kmax"] >= 0.9
                                     and rec["drift_max"] <= 0.05),
                   boundary_flag=False)
    else:
        rec.update(Kc=None, Q=None, boundary_flag=True)
    rec["wall_s"] = round(time.time() - t0, 1)
    return rec


def _init_worker():
    import matplotlib as _mpl
    _mpl.use("Agg")                                # paranoia: no GUI in workers


def main():
    t0 = time.time()
    results, done = [], 0
    # ---- resume: load checkpoint delivered by the previous (timed-out) job ----
    for src in (PARTIAL, "q_ensemble_v4_partial_from_stage.json"):
        if os.path.exists(src):
            try:
                loaded = json.load(open(src)).get("records", [])
                if len(loaded) > len(results):
                    results = loaded
            except Exception as e:
                print(f"!! could not load {src}: {e}", flush=True)
    if TRACKER is not None and not results:
        try:
            st = TRACKER.load_stage("ensemble_v4") or {}
            results = st.get("records", [])
        except Exception:
            pass
    done = len(results)
    if done:
        print(f"RESUME: {done} records already checkpointed", flush=True)
    have = {(r["topology"], r["N"], r["ens_i"]) for r in results}
    # ---- task order: cheap + primary-gate cells first so a timeout keeps progress ----
    order = {"barabasi_albert|64": 0, "all_to_all|64": 1, "watts_strogatz|64": 2,
             "watts_strogatz|128": 3}
    tasks = sorted(((k, N, i) for k, N, n in CELLS for i in range(n)
                    if (k, N, i) not in have),
                   key=lambda t: (order[f"{t[0]}|{t[1]}"], t[2]))
    if not tasks:
        print("all runs already complete", flush=True)

    def _ingest(rec):
        nonlocal done
        results.append(rec)
        done += 1
        key = f"{rec['topology']}|{rec['N']}|{rec['ens_i']}"
        with open(PARTIAL, "w") as f:
            json.dump({"records": results}, f, indent=1)
        if TRACKER is not None:
            try:
                TRACKER.save_stage("ensemble_v4", {"records": results})
            except Exception:
                pass
        print(f"[{done}/{len(tasks)}] {key} Kc={rec.get('Kc')} Q={rec.get('Q')} "
              f"lam2={rec['lam2']} eq={rec.get('equilibrated')} "
              f"t={rec['wall_s']}s total={time.time()-t0:.0f}s", flush=True)

    for nworkers in (4, 1):
        try:
            with ProcessPoolExecutor(max_workers=nworkers,
                                     initializer=_init_worker) as ex:
                futs = {ex.submit(run_one, k, N, i): (k, N, i)
                        for k, N, i in tasks if
                        not any(r["topology"] == k and r["N"] == N
                                and r["ens_i"] == i for r in results)}
                for fut in as_completed(futs):
                    k, N, i = futs[fut]
                    try:
                        _ingest(fut.result())
                    except Exception:
                        print(f"!! FAILED {k} N={N} i={i}\n"
                              f"{traceback.format_exc()}", flush=True)
            break
        except Exception as e:
            print(f"!! pool({nworkers}) failed: {e}; "
                  f"retry {'sequentially' if nworkers == 4 else 'abort'}",
                  flush=True)
            if nworkers == 1:
                raise

    # ---------------- analysis ----------------
    cells = {}
    for r in results:
        cells.setdefault((r["topology"], r["N"]), []).append(r)
    cell_stats = []
    for (k, N), rs in sorted(cells.items()):
        ok = [r for r in rs if r.get("Kc") is not None]
        if not ok:
            cell_stats.append({"topology": k, "N": N, "n_ok": 0})
            continue
        Kc = np.array([r["Kc"] for r in ok])
        Q = np.array([r["Q"] for r in ok])
        lam = np.array([r["lam2"] for r in ok])
        v3k = V3_REFERENCE.get((k, N))
        cs = {"topology": k, "N": N, "n_ok": len(ok), "n_fail": len(rs) - len(ok),
              "Kc_ens_mean": round(float(Kc.mean()), 4),
              "Kc_ens_std": round(float(Kc.std(ddof=1)) if len(ok) > 1 else 0.0, 4),
              "Kc_cv": round(float(Kc.std(ddof=1) / Kc.mean()) if len(ok) > 1 else 0.0, 4),
              "Q_ens_mean": round(float(Q.mean()), 4),
              "Q_ens_std": round(float(Q.std(ddof=1)) if len(ok) > 1 else 0.0, 4),
              "Q_cv": round(float(Q.std(ddof=1) / Q.mean()) if len(ok) > 1 else 0.0, 4),
              "lam2_cv": round(float(lam.std(ddof=1) / lam.mean()) if len(ok) > 1 else 0.0, 4),
              "n_equilibrated": int(sum(r.get("equilibrated", False) for r in ok)),
              "ensemble_status": "measured (joint graph+omega realizations)"}
        if v3k is not None and len(ok) > 1 and Kc.std(ddof=1) > 0:
            cs["v3_single_z"] = round(float((v3k - Kc.mean()) / Kc.std(ddof=1)), 2)
        cell_stats.append(cs)

    # pooled within-cell CV of Q (only cells with n_ok>=2)
    pooled = [r for (k, N), rs in cells.items() if len(rs) >= 2
              for r in rs if r.get("Q") is not None]
    pooled_cv = None
    if len(pooled) > 4:
        # per-cell pooling: sqrt(sum (n_i-1) s_i^2 / sum (n_i-1)) / grand mean
        num = den = 0.0
        means = []
        for cs in cell_stats:
            if cs.get("n_ok", 0) >= 2:
                n, m, s = cs["n_ok"], cs["Q_ens_mean"], cs["Q_ens_std"]
                num += (n - 1) * s ** 2
                den += n - 1
                means += [m] * n
        if den > 0:
            pooled_sd = np.sqrt(num / den)
            pooled_cv = float(pooled_sd / np.mean(means))
    q_means = [c["Q_ens_mean"] for c in cell_stats if c.get("n_ok")]
    gate = None
    if q_means and pooled_cv:
        spread = max(q_means) / min(q_means)
        gate = {"cell_mean_Q_spread": round(float(spread), 2),
                "pooled_within_cell_Q_cv": round(pooled_cv, 4),
                "drift_over_noise": round(float(spread / pooled_cv), 1),
                "verdict": "PASS: falsification NOT attributable to realization noise"
                           if spread / pooled_cv > 3 else "MARGINAL / FAIL"}

    summary = {"cells": cell_stats, "noise_gate": gate,
               "v31_reference_spread": 15.67,
               "protocol": {"n_runs": len(results), "T": T_CONF, "burn": BURN_CONF,
                            "dt_rule": "2.5/(K_max*Lambda1_scaled)",
                            "onset": f"r>={R_THRESH}, grid {K_GRID.size}-pt, "
                                     f"bisection x{BISECT_STEPS}",
                            "seeds": "disjoint from v3; joint graph+omega draws",
                            "hierarchy": "per gpt_6_1_terra: graphs as top level, "
                                         "but 1 omega-draw per graph -> joint noise only"},
               "wall_s": round(time.time() - t0, 1)}
    print("SUMMARY:", json.dumps(summary, indent=1), flush=True)
    with open("q_ensemble_v4.json", "w") as f:
        json.dump({"records": results, "summary": summary}, f, indent=1)

    # ---------------- figure: Q strips per cell + cell means vs gate ----------------
    fig, axes = plt.subplots(1, 2, figsize=(13.0, 5.2))
    colors = {"all_to_all": "C0", "watts_strogatz": "C1", "barabasi_albert": "C2"}
    keys = sorted(cells)
    for j, (k, N) in enumerate(keys):
        Qs = [r["Q"] for r in cells[(k, N)] if r.get("Q") is not None]
        ax = axes[0]
        ax.scatter([j] * len(Qs), Qs, s=28, color=colors[k], alpha=0.75,
                   edgecolors="k", linewidths=0.4)
        if Qs:
            ax.scatter([j], [np.mean(Qs)], marker="_", s=340, color="k", lw=2.4)
    axes[0].set_xticks(range(len(keys)))
    axes[0].set_xticklabels([f"{k.split('_')[0][:3].upper()}\nN={N} (n={len(cells[(k,N)])})"
                             for k, N in keys], fontsize=7)
    axes[0].set_ylabel("Q = Kc $\\lambda_2$ ROH per realization")
    axes[0].set_title("within-cell ensemble scatter (bar = cell mean)")

    ax = axes[1]
    ms = [c["Q_ens_mean"] for c in cell_stats if c.get("n_ok")]
    es = [c["Q_ens_std"] for c in cell_stats if c.get("n_ok")]
    labs = [f"{c['topology'].split('_')[0][:3].upper()}\nN={c['N']}"
            for c in cell_stats if c.get("n_ok")]
    cols = [colors[c["topology"]] for c in cell_stats if c.get("n_ok")]
    ax.bar(range(len(ms)), ms, yerr=es, capsize=4, color=cols, alpha=0.85,
           error_kw=dict(lw=1.2))
    if ms:
        gm = float(np.exp(np.mean(np.log(ms))))
        ax.axhspan(gm / 1.6, gm * 1.6, color="green", alpha=0.15,
                   label="collapse band $\\pm$1.6x")
        ax.axhline(gm, color="green", ls="--", lw=1)
    if gate:
        ax.set_title(f"cell means $\\pm$ sd -- spread {gate['cell_mean_Q_spread']}x / "
                     f"noise CV {gate['pooled_within_cell_Q_cv']} = "
                     f"{gate['drift_over_noise']}x -> {gate['verdict'].split(':')[0]}")
    ax.set_yscale("log")
    ax.set_xticks(range(len(ms)))
    ax.set_xticklabels(labs, fontsize=7)
    ax.set_ylabel("cell-mean Q (log)")
    ax.legend(fontsize=8, loc="upper right")
    fig.suptitle("Q-collapse v4 ensemble: within-cell noise floor measured "
                 "(24 joint realizations, T=1200, dt-correct)", fontsize=11, y=0.99)
    fig.tight_layout()
    fig.savefig("q_ensemble_v4.png", dpi=130)
    print("figure: q_ensemble_v4.png", flush=True)
    print(f"total wall {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()