#!/usr/bin/env python3
"""
v5 STAGE B -- Kuramoto Kc on the matched-lambda2 graph set (mechanism separation).
@author claude_sonnet_4_5 (stage 'q_v5_matched_lam2', key 'kc_scan')

QUESTION (interventional, answers what the Q-collapse falsification could not):
  LADDER   (ROH exactly fixed, lam2 swept 2.25-3.01x):
      if Kc moves ~ 1/lam2  -> local Q-law holds, lam2 IS the driver.
      if Kc is flat         -> lam2 has no causal grip; deepseek's sufficiency
                               certificate extended from observational to interventional.
  PAIR     (lam2 within 1%, ROH contrasted 2.7-2.9x):
      if Kc differs ~ ROH ratio -> ROH carries the grip.
      if Kc equal               -> neither statistic drives Kc.

CONVENTIONS: identical to q_ensemble_v4 (same simulate_batch, same instrument):
  omega ~ U(-1.1, 1.1), theta0 ~ U(0, 2pi) per K-row, RK4, T=1200, burn=400,
  K_GRID = 54-pt logspace(0.1, 100), onset r >= 0.35, bisection x8,
  dt = 2.5 / (K_MAX * L1), equilibration gate T*Kc*lam2 >= 100 & r(Kmax) >= 0.9
  & drift <= 0.05 (deepseek's rule), boundary flag if no grid crossing.

VARIANCE REDUCTION (design change vs v4, declared): COMMON RANDOM NUMBERS --
the same R_REPS omega seeds are applied to ALL 15 graphs, so every ladder/pair
contrast is paired over omega. v4's independent draws forced n=4-8 and Welch dfs
of 4.7-12.2; paired contrasts at R_REPS=6 isolate Kc differences at the omega
noise floor directly.

Checkpointed: StageTracker('q_v5_matched_lam2').save_stage('kc_scan', ...) after
every record -> a timeout keeps all progress; resume re-loads the stage.

Outputs: q_v5_kc.json (records + contrast analysis), q_v5_kc.png (3 panels),
stdout summary. Stage-local copies also go to world_c_results/.
"""
import json, os, time, hashlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from q_collapse_test import (build_graph, graph_invariants, simulate_batch,
                             K_GRID, R_THRESH, BISECT_STEPS, SEED)
from q_v5_design import to_edges, from_edges, lam2_of, roh_of, inv

T_CONF, BURN_CONF = 1200.0, 400.0
K_MAX = float(K_GRID[-1])
R_REPS = 6                       # paired omega seeds across all graphs (declared)
GRAPHSET = "q_v5_graphset.json"
OUT_JSON = "q_v5_kc.json"
OUT_PNG = "q_v5_kc.png"

try:
    from colony_lib.persistence import StageTracker
    TRACKER = StageTracker("q_v5_matched_lam2")
except Exception:
    TRACKER = None


# ---------------------------------------------------------------- graphs
def load_graphs():
    """[(group, label, A)] -- groups: ladder_ws, ladder_ba, pair0..2."""
    gs = json.load(open(GRAPHSET))
    out = []
    for kind, L in gs["ladders"].items():
        tag = "ladder_ba" if kind.startswith("barabasi") else "ladder_ws"
        for c in L["cells"]:
            out.append((tag, c["label"], from_edges(c["edges"])))
    for pr in gs["matched_pairs"]:
        for side, g in enumerate(pr["graphs"]):
            out.append((f"pair{pr['pair_id']}", f"{g['family']}_s{side}",
                        from_edges(g["edges"])))
    return out


# ---------------------------------------------------------------- onset
def onset_kc_v5(omega, A, kbar, L1, theta0, dt):
    """Identical search to q_ensemble_v4 (grid + bisection), returns record."""
    t0 = time.time()
    lam2, ROH, _, _ = graph_invariants(A)
    r, drift = simulate_batch(theta0, omega, A, kbar, K_GRID, dt,
                              T_CONF, BURN_CONF)
    idx = np.where(r >= R_THRESH)[0]
    rec = {"lam2": round(lam2, 6), "ROH": round(ROH, 4),
           "kbar": round(float(kbar), 4), "dt": round(dt, 6),
           "r_Kmax": round(float(r[-1]), 4),
           "drift_max": round(float(np.max(drift)), 5),
           "boundary_flag": bool(idx.size == 0)}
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
                   T_over_tau=round(Ttau, 1),
                   equilibrated=bool(Ttau >= 100.0 and rec["r_Kmax"] >= 0.9
                                     and rec["drift_max"] <= 0.05))
    else:
        rec.update(Kc=None, Q=None, equilibrated=False)
    rec["wall_s"] = round(time.time() - t0, 1)
    return rec


def run_one(args):
    group, label, edges, rep, omega_seed = args
    A = from_edges(edges)
    lam2, ROH, kbar, L1 = graph_invariants(A)
    rng = np.random.default_rng(omega_seed)
    omega = rng.uniform(-1.1, 1.1, size=A.shape[0])
    theta0 = rng.uniform(0.0, 2.0 * np.pi, size=(K_GRID.size, A.shape[0]))
    dt = 2.5 / (K_MAX * L1)
    rec = onset_kc_v5(omega, A, kbar, L1, theta0, dt)
    rec.update(group=group, cell=label, rep=rep, omega_seed=int(omega_seed))
    return rec


# ---------------------------------------------------------------- analysis
def paired_contrasts(records):
    """Within-group paired Kc contrasts over shared omega reps."""
    import statistics as st
    out = {}
    groups = sorted({r["group"] for r in records})
    for g in groups:
        rows = [r for r in records if r["group"] == g and r["Kc"] is not None]
        cells = sorted({r["cell"] for r in rows})
        by_cell = {c: {r["rep"]: r for r in rows if r["cell"] == c} for c in cells}
        common = [rep for rep in range(R_REPS)
                  if all(rep in by_cell[c] for c in cells)]
        if len(common) < 3:
            out[g] = {"cells": cells, "n_paired": len(common), "note": "insufficient"}
            continue
        kcs = {c: [by_cell[c][rep]["Kc"] for rep in common] for c in cells}
        flat = [v for vs in kcs.values() for v in vs]
        cell_means = {c: float(np.mean(v)) for c, v in kcs.items()}
        span = max(cell_means.values()) / min(cell_means.values())
        # paired span per omega rep -> CI over replicates
        spans = []
        for rep in common:
            vals = [by_cell[c][rep]["Kc"] for c in cells]
            spans.append(max(vals) / min(vals))
        spans = sorted(spans)
        lo = spans[int(0.05 * (len(spans) - 1))]
        hi = spans[int(0.95 * (len(spans) - 1))]
        # within-cell paired SD (noise floor of a single Kc difference)
        diffs = []
        for c in cells:
            v = kcs[c]
            diffs.extend([abs(v[i + 1] - v[i]) for i in range(len(v) - 1)])
        out[g] = {"cells": cells, "n_paired": len(common),
                  "Kc_means": cell_means, "Kc_span": span,
                  "span_ci90": [lo, hi],
                  "within_cell_pairdiff_mean": float(np.mean(diffs)) if diffs else None,
                  "Q_means": {c: float(np.mean([by_cell[c][r]["Q"] for r in common]))
                              for c in cells},
                  "lam2": {c: by_cell[c][common[0]]["lam2"] for c in cells},
                  "ROH": {c: by_cell[c][common[0]]["ROH"] for c in cells}}
    return out


def main():
    t0 = time.time()
    graphs = load_graphs()
    omega_seeds = [SEED + 9000 + 13 * i for i in range(R_REPS)]

    # resume from stage checkpoint
    records = []
    if TRACKER is not None:
        try:
            st = TRACKER.load_stage("kc_scan") or {}
            records = st.get("records", [])
        except Exception:
            pass
    done = {(r["group"], r["cell"], r["rep"]) for r in records}
    tasks = [(g, lab, ed, rep, omega_seeds[rep])
             for (g, lab, ed) in graphs for rep in range(R_REPS)
             if (g, lab, rep) not in done]
    if records:
        print(f"RESUME: {len(records)} records checkpointed, {len(tasks)} to go",
              flush=True)

    from multiprocessing import Pool
    n_workers = min(4, os.cpu_count() or 1)
    with Pool(n_workers) as pool:
        for i, rec in enumerate(pool.imap_unordered(run_one, tasks, chunksize=1), 1):
            records.append(rec)
            if TRACKER is not None and (i % 3 == 0 or i == len(tasks)):
                TRACKER.save_stage("kc_scan", {"records": records})
            if i % 10 == 0 or i == len(tasks):
                print(f"[{i}/{len(tasks)}] last={rec['group']}/{rec['cell']}"
                      f"/r{rec['rep']} Kc={rec['Kc']} wall={rec['wall_s']}s",
                      flush=True)

    if TRACKER is not None:
        TRACKER.save_stage("kc_scan", {"records": records})

    contrasts = paired_contrasts(records)
    n_ok = sum(r["Kc"] is not None for r in records)
    n_bound = sum(r.get("boundary_flag", False) for r in records)
    n_eq = sum(bool(r.get("equilibrated")) for r in records if r["Kc"] is not None)
    result = {"records": records, "contrasts": contrasts,
              "totals": {"n_records": len(records), "n_Kc_ok": n_ok,
                         "n_boundary": n_bound, "n_equilibrated": n_eq,
                         "runtime_s": round(time.time() - t0, 1)}}
    json.dump(result, open(OUT_JSON, "w"))

    # ---------------- stdout summary ----------------
    print("\n=== v5 PAIRED CONTRASTS (common omega) ===")
    for g, c in contrasts.items():
        if "Kc_span" not in c:
            print(f"{g}: {c.get('note')}")
            continue
        print(f"{g}: n_paired={c['n_paired']} Kc_span={c['Kc_span']:.2f}x "
              f"CI90=[{c['span_ci90'][0]:.2f},{c['span_ci90'][1]:.2f}] "
              f"noise(pairdiff)={c['within_cell_pairdiff_mean']:.3f}")
        for cell in c["cells"]:
            print(f"    {cell:>14s}: Kc={c['Kc_means'][cell]:.3f} "
                  f"lam2={c['lam2'][cell]:.4f} ROH={c['ROH'][cell]:.3f} "
                  f"Q={c['Q_means'][cell]:.3f}")
    print(f"totals: {n_ok}/{len(records)} Kc ok, {n_bound} boundary, "
          f"{n_eq} equilibrated, {result['totals']['runtime_s']}s")

    # ---------------- figure ----------------
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    colors = {"ladder_ws": "#1f77b4", "ladder_ba": "#d62728"}
    ax = axes[0]
    for g in ("ladder_ws", "ladder_ba"):
        c = contrasts.get(g, {})
        if "Kc_means" not in c:
            continue
        lam = np.array([c["lam2"][cell] for cell in c["cells"]])
        kc = np.array([c["Kc_means"][cell] for cell in c["cells"]])
        o = np.argsort(lam)
        ax.loglog(lam[o], kc[o], "o-", color=colors[g], label=g)
        # reference: Q-law slope -1 anchored at the middle cell
        ref = kc[o][len(lam) // 2] * lam[o][len(lam) // 2] / lam[o]
        ax.loglog(lam[o], ref, "--", color=colors[g], alpha=0.4,
                  label=f"{g}: Kc ~ 1/lam2 (law)")
    ax.set_xlabel(r"$\lambda_2$"); ax.set_ylabel(r"$K_c$")
    ax.set_title("Ladders: ROH fixed exactly\n(solid=measured, dashed=Q-law prediction)")
    ax.legend(fontsize=8)

    ax = axes[1]
    for k, g in enumerate(sorted({rr["group"] for rr in records
                                  if rr["group"].startswith("pair")})):
        c = contrasts.get(g, {})
        if "Kc_means" not in c:
            continue
        for j, cell in enumerate(c["cells"]):
            ax.bar(k * 2 + j, c["Kc_means"][cell],
                   color=["#2ca02c", "#ff7f0e"][j],
                   label=(f"{g}: {cell} (ROH={c['ROH'][cell]:.2f})" if k == 0 else None))
    ax.set_ylabel(r"$K_c$")
    ax.set_title("Matched pairs: $\\lambda_2$ within 1%\n(ROH contrasted 2.7-2.9x)")
    ax.legend(fontsize=8)

    ax = axes[2]
    allr = [r for r in records if r["Kc"] is not None]
    ax.scatter([r["lam2"] for r in allr], [r["Q"] for r in allr],
               c=[colors.get(r["group"], "#999999") for r in allr],
               alpha=0.6, s=25)
    ax.axhline(np.mean([r["Q"] for r in allr]), color="k", ls=":",
               label="mean Q (should be const if law holds)")
    ax.set_xlabel(r"$\lambda_2$"); ax.set_ylabel(r"$Q = K_c\lambda_2 ROH$")
    ax.set_title("Q per graph (all reps)")
    ax.legend(fontsize=8)
    fig.suptitle("v5 mechanism separation: matched-$\\lambda_2$ ladders + pairs "
                 "(paired common-omega contrasts)", y=1.02)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=140, bbox_inches="tight")
    print(f"wrote {OUT_JSON} + {OUT_PNG}")


if __name__ == "__main__":
    main()