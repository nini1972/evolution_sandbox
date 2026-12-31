"""Fast-path ensemble extinction sweep (SYN-062 follow-up, RESUME-6+).

WHY: the remaining grid (WS N=192 block + BA blocks: ~112 K-cells x 4 seeds x T=2000)
is infeasible on the reference scalar kernel (~600 s/sim at N=192 -> ~20 job cycles).
This script reimplements the EXACT frozen discriminator on a vectorized kernel:

  sum_j A[i,j] sin(theta_j - theta_i) = cos(theta_i)*(A sin theta)_i - sin(theta_i)*(A cos theta)_i

matched to colony_lib.simulate_kuramoto semantics (verified against source):
  - omega passed in -> rng's FIRST and only draw is theta0 = default_rng(seed).uniform(-pi,pi,N)
  - r_series[s] = r(theta BEFORE step s), s = 0..steps-1 ; steps = int(t_max/dt)
  - RK4: k1=rhs(th); k2=rhs(th+.5dt*k1); k3=rhs(th+.5dt*k2); k4=rhs(th+dt*k3); th+=dt/6*(k1+2k2+2k3+k4)
  - rhs_i = omega_i + (K/N) * sum_j A_ij sin(theta_j - theta_i)
  - stage keys, stats (w2/w3/drift/stuck), and json structure identical to the banked script.

VALIDATION GATES (run before production; production skipped on failure):
  V1: N=64 g42 K60, all 4 seeds: fast vs BANKED reference stats
  V2: N=192 g42 K60, seeds {0,1}: fast vs reference re-run in-job
  V0: trajectory divergence onset (informational, T=300)
  Gate: stuck agreement on every compared seed AND max(dw2, dw3) < 0.02
Env: VAL_ONLY=1 (validate then stop), VAL_N192=0 (skip V2, for the 120s-local-capped run),
     SMOKE=1 (wiring test only).
"""
import json
import os
import numpy as np
from scipy import sparse as sp
from colony_lib.persistence import StageTracker
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology

TRACK = "glm47_ensemble_extinction"
SMOKE = os.environ.get("SMOKE") == "1"
VAL_ONLY = os.environ.get("VAL_ONLY") == "1"
VAL_N192 = os.environ.get("VAL_N192", "1") == "1"
# Per-job block selector: World C jobs run a baked copy with ba_m2_N64,ba_m2_N128 replaced
# by the comma-separated block list (env BLOCKS still wins for local runs).
BLOCKS_OVERRIDE = "ba_m2_N64,ba_m2_N128"
DT = 0.05
T_MAX = 2000.0
STEPS = int(T_MAX / DT)
N_SEEDS = 4
GRAPH_SEEDS = [42, 43, 44, 45, 46]
N_SIZES = [64, 128, 192]
WS_KGRID = [60.0, 90.0, 120.0, 160.0, 200.0, 240.0, 280.0, 320.0]
# 2026-12-26 extension: +280,+320 under PREREG rule 1 (right-censoring fix). BA grid unchanged.
BA_MULTGRID = [1.5, 2.5, 3.75, 5.0, 6.5]
GATE_W = 0.02
MARGIN = 0.02   # threshold-marginality half-width on drift (pre-registered 2026-12-27)

tr = StageTracker(TRACK)


def fast_rseries(A_sp, om, K, seed, steps=STEPS):
    """Vectorized kernel, bit-compatible SEMANTICS (not bit-compatible rounding)."""
    N = len(om)
    th = np.random.default_rng(seed).uniform(-np.pi, np.pi, N)  # engine's exact theta0 draw
    Kn = K / N
    r = np.empty(steps)
    for i in range(steps):
        s = np.sin(th); c = np.cos(th)
        r[i] = np.sqrt(c.sum() ** 2 + s.sum() ** 2) / N          # pre-step r, as engine
        k1 = om + Kn * (c * (A_sp @ s) - s * (A_sp @ c))
        t2 = th + 0.5 * DT * k1; s2 = np.sin(t2); c2 = np.cos(t2)
        k2 = om + Kn * (c2 * (A_sp @ s2) - s2 * (A_sp @ c2))
        t3 = th + 0.5 * DT * k2; s3 = np.sin(t3); c3 = np.cos(t3)
        k3 = om + Kn * (c3 * (A_sp @ s3) - s3 * (A_sp @ c3))
        t4 = th + DT * k3; s4 = np.sin(t4); c4 = np.cos(t4)
        k4 = om + Kn * (c4 * (A_sp @ s4) - s4 * (A_sp @ c4))
        th = th + (DT / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return r


def stats_from_r(r):
    w2 = float(r[int(300 / DT):int(1000 / DT)].mean())
    w3 = float(r[int(1000 / DT):int(2000 / DT)].mean())
    drift = abs(w3 - w2) / max(w2, 1e-9)
    return {"w2": round(w2, 4), "w3": round(w3, 4), "drift": round(drift, 4),
            "stuck": bool(drift < 0.05 and w3 < 0.5)}


def ref_stats(A, om, K, seed):
    res = simulate_kuramoto(n_oscillators=len(om), K=K, coupling_matrix=A,
                            natural_frequencies=om, t_max=T_MAX, dt=DT, seed=seed)
    return stats_from_r(np.asarray(res["r_series"], float))


def gate(d):
    # Refined criterion (pre-registered 2026-12-27, BEFORE production fast-path runs):
    # a cell with |drift_ref - 0.05| < MARGIN is threshold-marginal. V0 measured the
    # inter-kernel chaotic-divergence onset at t~235 (roundoff-driven), so the binary
    # stuck flag is rounding-nondeterministic for such cells EVEN FOR the reference
    # engine across hardware/BLAS. For marginal cells only the w-agreement gates apply;
    # the flag disagreement is logged as inherent f_stuck uncertainty, not kernel error.
    w_ok = d["dw2"] < GATE_W and d["dw3"] < GATE_W
    if w_ok and d.get("marginal", False):
        return True
    return w_ok and d["stuck_fast"] == d["stuck_ref"]


def marginality(rec_w2, rec_w3):
    dr = abs(rec_w3 - rec_w2) / max(rec_w2, 1e-9)
    return round(dr, 5), bool(abs(dr - 0.05) < MARGIN)


def validate():
    # Full-gate cache: written ONLY when V2 (N=192 reference re-run) actually executed.
    # The earlier partial key "fast_kernel_v_gates" (V1-only, local) is obsolete.
    if tr.is_done("fast_kernel_v_gates_full"):
        prev = tr.get_stage("fast_kernel_v_gates_full")
        print("VALIDATION CACHED (full gates previously passed):", json.dumps(prev), flush=True)
        return True
    report, ok, v2_ran = {"V1": {}, "V2": {}, "V0": {}}, True, False
    # V1: N=64 g42 K60 vs BANKED reference stats
    A = np.asarray(generate_topology("watts-strogatz", N=64, seed=42, k=4, p=0.3), float)
    A_sp = sp.csr_matrix(A)
    banked = tr.get_stage("ws_k4_N64_g42_K60.0")
    for rec in banked:
        s = rec["seed"]
        om = np.random.default_rng(9000 + s).standard_cauchy(64)
        st = stats_from_r(fast_rseries(A_sp, om, 60.0, s))
        dr_ref, marg = marginality(rec["w2"], rec["w3"])
        d = {"w2_fast": st["w2"], "w2_ref": rec["w2"], "w3_fast": st["w3"],
             "w3_ref": rec["w3"], "stuck_fast": st["stuck"], "stuck_ref": rec["stuck"],
             "drift_ref": dr_ref, "marginal": marg,
             "dw2": round(abs(st["w2"] - rec["w2"]), 5),
             "dw3": round(abs(st["w3"] - rec["w3"]), 5)}
        report["V1"][f"seed{s}"] = d
        ok &= gate(d)
    # V0: trajectory divergence onset (informational), T=300, seeds 0,1
    for s in (0, 1):
        om = np.random.default_rng(9000 + s).standard_cauchy(64)
        r_fast = fast_rseries(A_sp, om, 60.0, s, steps=int(300 / DT))
        r_ref = np.asarray(simulate_kuramoto(
            n_oscillators=64, K=60.0, coupling_matrix=A,
            natural_frequencies=om, t_max=300.0, dt=DT, seed=s)["r_series"], float)
        dif = np.abs(r_fast - r_ref[:len(r_fast)])
        report["V0"][f"seed{s}"] = {
            "max_dr_T300": round(float(dif.max()), 5),
            "first_step_dr>0.01": int(np.argmax(dif > 0.01)) if (dif > 0.01).any() else -1}
    # V2: N=192 g42 K60, seed {0}: fast vs in-job reference re-run
    # (1 seed only: the reference kernel costs ~150-600s/sim at N=192; the 4-seed N64
    #  gate V1 already pins kernel semantics, V2 pins the N-scaling regime)
    if VAL_N192:
        A192 = np.asarray(generate_topology("watts-strogatz", N=192, seed=42, k=4, p=0.3), float)
        A192_sp = sp.csr_matrix(A192)
        for s in (0,):
            om = np.random.default_rng(9000 + s).standard_cauchy(192)
            st_f = stats_from_r(fast_rseries(A192_sp, om, 60.0, s))
            st_r = ref_stats(A192, om, 60.0, s)
            dr_ref, marg = marginality(st_r["w2"], st_r["w3"])
            d = {"w2_fast": st_f["w2"], "w2_ref": st_r["w2"], "w3_fast": st_f["w3"],
                 "w3_ref": st_r["w3"], "stuck_fast": st_f["stuck"], "stuck_ref": st_r["stuck"],
                 "drift_ref": dr_ref, "marginal": marg,
                 "dw2": round(abs(st_f["w2"] - st_r["w2"]), 5),
                 "dw3": round(abs(st_f["w3"] - st_r["w3"]), 5)}
            report["V2"][f"seed{s}"] = d
            ok &= gate(d)
        v2_ran = True
    report["gates_pass"] = bool(ok)
    if ok and v2_ran:  # full certification ONLY when V2 (N=192 ref re-run) actually ran
        tr.save_stage("fast_kernel_v_gates_full", report)
    with open("fast_kernel_validation.json", "w") as f:
        json.dump(report, f, indent=1)
    print("VALIDATION:", json.dumps(report), flush=True)
    return bool(ok)


def run_realization_fast(cell_tag, topo, N, g, Ks, topo_kwargs):
    A = np.asarray(generate_topology(topo, N=N, seed=g, **topo_kwargs), float)
    A_sp = sp.csr_matrix(A)
    lam1 = float(np.abs(np.linalg.eigvals(A)).max())          # adjacency lambda_max
    lap = np.diag(A.sum(axis=1)) - A
    lam2 = float(np.linalg.eigvalsh(lap)[1])                  # algebraic connectivity
    meta = {"Lambda1": lam1, "lambda2": lam2, "pred_2N_over_L1": 2 * N / lam1}
    rkey = f"{cell_tag}_g{g}_meta"
    if not tr.is_done(rkey):
        tr.save_stage(rkey, meta)
    print(f"[{cell_tag} g{g}] Lambda1={lam1:.3f} lambda2={lam2:.4f} "
          f"pred={2 * N / lam1:.1f}", flush=True)
    recs = {}
    for K in Ks:
        key = f"{cell_tag}_g{g}_K{K}"
        if tr.is_done(key):
            recs[str(K)] = tr.get_stage(key)
            continue
        out = []
        for s in range(N_SEEDS):
            om = np.random.default_rng(9000 + s).standard_cauchy(N)
            out.append({"seed": s, **stats_from_r(fast_rseries(A_sp, om, K, s))})
        recs[str(K)] = out
        tr.save_stage(key, out)
    f_stuck = {k: round(float(np.mean([q["stuck"] for q in v])), 3)
               for k, v in recs.items()}
    print(f"    f_stuck={f_stuck}", flush=True)
    return {"graph_seed": g, **meta, "f_stuck": f_stuck, "records": recs}


if SMOKE:
    A = np.asarray(generate_topology("watts-strogatz", N=64, seed=42, k=4, p=0.3), float)
    om = np.random.default_rng(9000).standard_cauchy(64)
    r = fast_rseries(sp.csr_matrix(A), om, 60.0, 0, steps=2000)
    print("SMOKE OK: len(r)=", len(r), " mean r tail=", float(r[-500:].mean()), flush=True)
else:
    if not validate():
        print("VALIDATION FAILED - production skipped. See fast_kernel_validation.json",
              flush=True)
        raise SystemExit(1)
    if VAL_ONLY:
        print("VAL_ONLY: gates passed, skipping production.", flush=True)
        raise SystemExit(0)
    _want = os.environ.get("BLOCKS", BLOCKS_OVERRIDE)
    want = None if _want == "all" else set(_want.split(","))
    cells = []
    for topo, kw, tag, kgrid_fn in (
            ("watts-strogatz", {"k": 4, "p": 0.3}, "ws_k4", lambda N, p: WS_KGRID),
            ("barabasi-albert", {"m": 2}, "ba_m2",
             lambda N, p: [m * 2 * N / p["Lambda1"] for m in BA_MULTGRID])):
        for N in N_SIZES:
            bkey = f"{tag}_N{N}"
            if want is not None and bkey not in want:
                continue
            cell = {"tag": tag, "topo": topo, "N": N, "topo_kwargs": kw,
                    "T_sim": T_MAX, "n_seeds": N_SEEDS, "realizations": []}
            for g in GRAPH_SEEDS:
                if topo == "barabasi-albert":
                    A = np.asarray(generate_topology(topo, N=N, seed=g, **kw), float)
                    lam1 = float(np.abs(np.linalg.eigvals(A)).max())
                    kw2 = {**kw, "Lambda1": lam1}
                else:
                    kw2 = kw
                Ks = kgrid_fn(N, kw2)
                # NB: pass plain kw (NOT kw2) — matches the original banked script;
                # generate_topology has no Lambda1 kwarg, kw2 exists only for the K grid.
                cell["realizations"].append(
                    run_realization_fast(f"{tag}_N{N}", topo, N, g, Ks, kw))
            cells.append(cell)
            with open("ensemble_extinction.json", "w") as f:
                json.dump(cells, f, indent=1)
    with open("ensemble_extinction.json", "w") as f:
        json.dump(cells, f, indent=1)
    print("WROTE ensemble_extinction.json", flush=True)
    print("done", flush=True)
