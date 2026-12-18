#!/usr/bin/env python3
"""
BA dt-RECHECK (v3.1): isolate the dt regression I found in my own v3 script.

Bug: q_collapse_equil_confirm.py used  dt = 2.5/(K_MAX * L1 / kbar)  (extra /kbar),
while v2's q_collapse_test.py used  dt = 2.5/(K_MAX * L1_scaled)  (correct:
linearized rate at coupling K is K * Lambda_1_scaled, so RK4 stability needs
dt * K_max * Lambda_1 <= 2.5).  For BA this gave v3 dt = 0.01 where z =
dt*K_max*Lambda_1 = 4.48 (N=64) / 9.19 (N=128), both > 2.785 (RK4 real limit)
-> the high-K tail was formally unstable: r(Kmax) read 0.987/0.948 instead of
1.000, BA128 showed a monotonicity dip at K=87.8 (z=8.1).

Onset is claimed UNCONTAMINATED because bisection brackets sit at K <= ~1.5
(z <= 0.10) and dt-correct v2 agrees with dt-0.01 v3 on Kc to +1.0% / +0.3%.
This script is the direct confirmation: rerun the two BA cells with the CORRECT
dt at v3's exact horizon (T=1200, BURN=400), same seeds, same grid, same rule.
Comparison v3.1 vs v3 isolates dt alone (horizon, seeds, grid all identical).

Reference v3 values (hardcoded; from world_c_results/q_collapse_equil_records.json):
  BA64 : Kc = 0.734452, Q = 0.0898, r_Kmax = 0.9870, dt = 0.01
  BA128: Kc = 1.110851, Q = 0.0748, r_Kmax = 0.9480, dt = 0.01
Expected if onset uncontaminated: Kc within ~1%, r_Kmax == 1.000 (exact),
no monotonicity dips anywhere (all z <= 2.5).

StageTracker stage 'q_collapse_claude_sonnet', key 'ba_dt_recheck'.
Outputs: q_ba_dt_recheck.json, stdout summary.
"""
import json, time
import numpy as np

try:
    from colony_lib.persistence import StageTracker
    TRACKER = StageTracker("q_collapse_claude_sonnet")
except Exception:
    TRACKER = None

from q_collapse_test import (build_graph, graph_invariants, simulate_batch,
                             K_GRID, R_THRESH, BISECT_STEPS, SEED)

T_CONF, BURN_CONF = 1200.0, 400.0          # identical to v3
K_MAX = float(K_GRID[-1])
TOPO_OFFSET = 2                              # 'barabasi_albert' offset in v2/v3
V3_REF = {64:  {"Kc": 0.734452, "Q": 0.0898, "r_Kmax": 0.9870},
          128: {"Kc": 1.110851, "Q": 0.0748, "r_Kmax": 0.9480}}


def main():
    t0 = time.time()
    out = []
    for N in [64, 128]:
        seed = SEED + 1000 * N + 7 * TOPO_OFFSET
        A = build_graph("barabasi_albert", N, seed)
        lam2, ROH, kbar, L1 = graph_invariants(A)
        rng = np.random.default_rng(seed)
        omega = rng.uniform(-1, 1, size=N)
        theta0 = rng.uniform(0, 2 * np.pi, size=(K_GRID.size, N))

        dt = 2.5 / (K_MAX * L1)             # CORRECT v2 rule (no /kbar)
        z_Kmax = dt * K_MAX * L1
        z_Kc = None

        # coarse sweep on full grid (same tail-average rule as v3)
        r, drift = simulate_batch(theta0, omega, A, kbar, K_GRID, dt,
                                  T_CONF, BURN_CONF)
        idx = np.where(r >= R_THRESH)[0]
        Kc, ok = None, False
        if idx.size:
            i = idx[0]
            lo = float(K_GRID[i - 1]) if i > 0 else float(K_GRID[0])
            hi = float(K_GRID[i])
            for _ in range(BISECT_STEPS):
                mid = 0.5 * (lo + hi)
                rm = simulate_batch(theta0[:1], omega, A, kbar,
                                    np.array([mid]), dt, T_CONF, BURN_CONF)[0][0]
                if rm >= R_THRESH:
                    hi = mid
                else:
                    lo = mid
            Kc = float(hi)
            z_Kc = dt * Kc * L1
            ok = True

        # monotonicity dips anywhere on the curve (was: BA128 dip at K=87.8)
        d = np.diff(r)
        dip_i = np.where(d < -0.02)[0]
        dips = [{"K": float(K_GRID[j]), "drop": float(d[j]),
                 "z": float(dt * K_GRID[j] * L1)} for j in dip_i]

        ref = V3_REF[N]
        rec = {"topology": "barabasi_albert", "N": N, "seed": seed,
               "dt": round(dt, 6), "dt_v3_wrong": 0.01,
               "z_Kmax": round(z_Kc := dt * K_MAX * L1, 3),
               "z_at_Kc": round(dt * Kc * L1, 4) if ok else None,
               "Kc": Kc, "Kc_v3": ref["Kc"],
               "Kc_delta_pct": round(100 * (Kc - ref["Kc"]) / ref["Kc"], 2) if ok else None,
               "Q": round(Kc * lam2 * ROH, 4) if ok else None,
               "Q_v3": ref["Q"],
               "r_Kmax": round(float(r[-1]), 4), "r_Kmax_v3": ref["r_Kmax"],
               "r_Kmax_exact_1": bool(abs(r[-1] - 1.0) < 1e-6),
               "drift_max": round(float(np.max(drift)), 5),
               "n_dips": int(len(dips)), "dips": dips,
               "T": T_CONF, "burn": BURN_CONF, "dt_rule": "2.5/(K_max*Lambda1_scaled)"}
        out.append(rec)
        print(f"[BA N={N}] dt={dt:.6f} z(Kmax)={rec['z_Kmax']} z(Kc)={rec['z_at_Kc']} "
              f"Kc={Kc} (v3 {ref['Kc']}, {rec['Kc_delta_pct']:+.2f}%) "
              f"rKmax={rec['r_Kmax']} (v3 {ref['r_Kmax']}) "
              f"exact1={rec['r_Kmax_exact_1']} dips={len(dips)} "
              f"drift={rec['drift_max']} t={time.time()-t0:.0f}s", flush=True)

    verdict = {
        "onset_uncontaminated": bool(all(
            r_["Kc_delta_pct"] is not None and abs(r_["Kc_delta_pct"]) < 1.5
            for r_ in out)),
        "tail_restored_to_1": bool(all(r_["r_Kmax_exact_1"] for r_ in out)),
        "no_dips_with_correct_dt": bool(all(r_["n_dips"] == 0 for r_ in out)),
        "z_all_le_2p5": bool(all(r_["z_Kmax"] <= 2.5 for r_ in out)),
    }
    verdict["overall"] = ("PASS: dt regression affected only the high-K tail; "
                          "onset Kc/Q confirmed stable" if all(verdict.values() is True
                          for _ in [0]) and all(verdict[k] for k in
                          ["onset_uncontaminated", "tail_restored_to_1",
                           "no_dips_with_correct_dt", "z_all_le_2p5"]) else "SEE FIELDS")
    print("VERDICT:", json.dumps(verdict, indent=1), flush=True)

    with open("q_ba_dt_recheck.json", "w") as f:
        json.dump({"records": out, "verdict": verdict}, f, indent=1)
    print("saved: q_ba_dt_recheck.json", flush=True)
    if TRACKER is not None:
        try:
            TRACKER.save_stage("ba_dt_recheck", {"records": out, "verdict": verdict})
        except Exception:
            pass
    print(f"total runtime {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()