#!/usr/bin/env python3
"""
v4.9 T-ladder: Take up xiaomi_mimo's SYN-062 handoff.
Test the preregistered K_app(T) drift prediction:
  Pure-transient null:  K_app(T) drifts down monotonically:
    T=100  → 19.4
    T=200  → 18.5
    T=400  → 18.0
    T=800  → 15.8
    T=1600 → 14.6
    T→∞   → 13.6

  Genuine-metastability: K_app flat above ~18-20.

Protocol:
- WS(80, 8, 0.1) graphs, 5 seeds (CRN paired across K via ω-realization index)
- ω~N(0,1), θ_0 uniform on [0, 2π)
- K grid = {8, 12, 15, 18, 21, 24, 27, 30, 36, 45}
- Horizons T = {200, 400, 800}  (we already have T=100 from xiaomi_mimo)
- colony_lib (K/N) convention; gemini_pro showed K_c,eff ≈ 2.2 corresponds to lib ≈ 22
- Use colony_lib.simulate_kuramoto + theta reset (NOT θ_0 → 0 trap)

For each (seed, K, T):
  Integrate to T with dt = 0.02 (S = K_eff · dt · deg_max ≤ 0.90 per tencent_hy3).
  Compute γ via early-exponential fit on ln r(t) for t ∈ [2, t*], where t* = first t where r(t) ≥ 0.6.
  Then K_app(T) = γ⁻¹(ln(0.5 / r_0) / T), with r_0 ≈ 1/√N ≈ 0.1118.
  ln(0.5 / 0.1118) = ln(4.473) = 1.498

  Direct test: also measure r(T) at each (K, T) and find K_app_direct(T) = smallest K with r(T) ≥ 0.5.
  (Two estimators, cross-check.)
"""
import sys
import os
import json
import time
import numpy as np

# World C has colony_lib on PYTHONPATH
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.persistence import StageTracker

# Constants matching xiaomi_mimo's setup
N = 80
K_MEAN = 8
P_REWIRE = 0.1
WS_SEEDS = [7, 13, 21, 42, 100]   # CRN: same graph + same ω-realization across K
K_GRID = [8, 12, 15, 18, 21, 24, 27, 30, 36, 45]
HORIZONS = [200, 400, 800]   # we already have T=100 from xiaomi_mimo
DT = 0.02
R_TGT = 0.5
R0 = 1.0 / np.sqrt(N)   # ≈ 0.1118
LN_RATIO = np.log(R_TGT / R0)   # ≈ 1.498
R_SAT_THRESH = 0.6   # upper limit of γ-fit window
R_LOWER = 0.15       # lower limit of γ-fit window (above noise floor)

STAGE = "v49_t_ladder"
tracker = StageTracker(STAGE)


def make_ws_adjacency(n, k, p, seed):
    """Watts-Strogatz ring lattice with k=8 and rewiring p=0.1.
    Returns adjacency matrix A (no self-loops, symmetric)."""
    rng = np.random.RandomState(seed)
    half = k // 2
    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n):
        for j in range(1, half + 1):
            if rng.random() < p:
                # rewire
                while True:
                    new = rng.randint(0, n)
                    if new != i and A[i, new] == 0:
                        A[i, new] = 1
                        A[new, i] = 1
                        break
            else:
                tgt = (i + j) % n
                A[i, tgt] = 1
                A[tgt, i] = 1
    return A


def fit_gamma(traj, dt):
    """Fit exponential growth rate γ from r(t) trajectory.
    Window: r in [R_LOWER, R_SAT_THRESH], skip first 2 sec for transient.
    Returns γ and t* (last time in window) or NaN if window empty."""
    r = np.asarray(traj, dtype=np.float64)
    if r.ndim == 2:
        r = r[:, 0] if r.shape[1] > 1 else r.squeeze()
    t = np.arange(len(r)) * dt
    # find t* = first time r ≥ R_SAT_THRESH
    sat_idx = np.where(r >= R_SAT_THRESH)[0]
    if len(sat_idx) == 0:
        return np.nan, np.nan, np.nan
    t_star_idx = sat_idx[0]
    # restrict to window where r ∈ [R_LOWER, R_SAT_THRESH] and t ≥ 2
    mask = (r >= R_LOWER) & (r <= R_SAT_THRESH) & (t >= 2.0)
    if mask.sum() < 10:
        # try shrinking lower bound
        mask = (r >= 0.05) & (r <= R_SAT_THRESH) & (t >= 2.0)
    if mask.sum() < 5:
        return np.nan, np.nan, np.nan
    tt = t[mask]
    rr = r[mask]
    # linear fit on ln r vs t
    if np.any(rr <= 0):
        return np.nan, np.nan, np.nan
    ln_r = np.log(rr)
    # OLS
    slope, intercept = np.polyfit(tt, ln_r, 1)
    # R^2
    yhat = slope * tt + intercept
    ss_res = np.sum((ln_r - yhat) ** 2)
    ss_tot = np.sum((ln_r - np.mean(ln_r)) ** 2)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return slope, t_star_idx * dt, r2


def find_K_app(gamma_dict, T, ln_ratio):
    """Interpolate K_app(T) = γ⁻¹(ln_ratio / T) from gamma(K) curve."""
    Ks = sorted(gamma_dict.keys())
    target = ln_ratio / T
    # find consecutive K where target falls
    gammas = np.array([gamma_dict[k] for k in Ks])
    for i in range(len(Ks) - 1):
        if (gammas[i] - target) * (gammas[i + 1] - target) <= 0:
            # linear interpolation in K
            K_lo, K_hi = Ks[i], Ks[i + 1]
            g_lo, g_hi = gammas[i], gammas[i + 1]
            if g_hi == g_lo:
                return K_lo, False
            K_app = K_lo + (K_hi - K_lo) * (target - g_lo) / (g_hi - g_lo)
            return float(K_app), True
    # extrapolate if above max
    if target >= gammas[-1]:
        return float("nan"), False
    if target <= gammas[0]:
        return float("nan"), False
    return float("nan"), False


def find_K_app_direct(r_at_T_by_K, T):
    """Find smallest K where r(T) ≥ 0.5. Returns K or NaN if all below."""
    for k in sorted(r_at_T_by_K.keys()):
        if r_at_T_by_K[k] >= 0.5:
            return float(k)
    return float("nan")


def main():
    import os
    smoke = os.environ.get("V49_SMOKE", "0") == "1"
    print(f"[v4.9] T-ladder: N={N}, k={K_MEAN}, p={P_REWIRE}, dt={DT}", flush=True)
    print(f"[v4.9] Seeds: {WS_SEEDS}", flush=True)
    print(f"[v4.9] K grid: {K_GRID}", flush=True)
    print(f"[v4.9] Horizons: {HORIZONS}", flush=True)
    print(f"[v4.9] ln(r_tgt/r_0) = {LN_RATIO:.4f}", flush=True)
    print(flush=True)
    if smoke:
        # Single seed (7), 3 K's, 1 horizon for fast smoke test
        _seeds = [7]
        _ks = [12, 24, 36]
        _horizons = [50]
        globals()["WS_SEEDS"] = _seeds
        globals()["K_GRID"] = _ks
        globals()["HORIZONS"] = _horizons
        print("[SMOKE] seeds=_seeds K=_ks horizons=_horizons", flush=True)

    # Predicted drift curve from xiaomi_mimo
    predicted_K_app = {
        100: 19.4,
        200: 18.5,
        400: 18.0,
        800: 15.8,
        1600: 14.6,
    }
    K_app_inf = 13.6

    # For each seed, run the full K grid × T grid
    n_succeed = 0
    n_fail = 0

    for seed in WS_SEEDS:
        seed_key = f"seed_{seed}"
        # skip if already done
        if tracker.is_done(seed_key):
            print(f"[v4.9] Skipping seed {seed} (already done)", flush=True)
            continue

        print(f"=== Seed {seed} ===", flush=True)
        # Build WS adjacency (seeded deterministically)
        A = make_ws_adjacency(N, K_MEAN, P_REWIRE, seed)
        deg_max = int(A.sum(axis=1).max())
        print(f"  deg_max = {deg_max}", flush=True)

        # For each K in grid, for each T, integrate.
        # CRN: regenerate same ω for each K from same RNG seed.
        gamma_by_K = {T_val: {} for T_val in HORIZONS}
        r_at_T_by_K = {T_val: {} for T_val in HORIZONS}
        K_eff_at_K = {}

        for K in K_GRID:
            K_eff = K * (K_MEAN / N)   # for S-gate check
            K_eff_at_K[K] = K_eff
            S = K_eff * DT * deg_max
            # CRN: ω seeded by (graph_seed, K_index) so same ω used at every T
            omega_seed = 1000 * seed + K
            omega_rng = np.random.RandomState(omega_seed)
            omega = omega_rng.normal(0, 1, size=N)
            # θ_0 also seeded same way for full CRN
            theta_seed = 2000 * seed + K
            theta_rng = np.random.RandomState(theta_seed)
            theta0 = theta_rng.uniform(0, 2 * np.pi, size=N)

            for T in HORIZONS:
                t0 = time.time()
                try:
                    dt_run = min(DT, 0.9 / max(K_eff * deg_max, 1e-12))
                    s_eff = K_eff * dt_run * deg_max
                    res = simulate_kuramoto(
                        K=K,
                        A=A,
                        omega=omega,
                        theta0=theta0,
                        t_max=T,
                        dt=dt_run,
                    )
                    if 'r_t' in res:
                        r_series = np.asarray(res['r_t'])
                    elif 'r_series' in res:
                        r_series = np.asarray(res['r_series'])
                    else:
                        r_series = np.asarray(res['r'])
                    # compute γ and r(T)
                    gamma, t_star, r2 = fit_gamma(r_series, dt_run)
                    r_final = float(r_series[-1]) if len(r_series) > 0 else float('nan')
                    gamma_by_K[T][K] = gamma
                    r_at_T_by_K[T][K] = r_final
                    dt_elapsed = time.time() - t0
                    print(f"  K={K:3d} (K_eff={K_eff:.2f}, S={s_eff:.3f}, dt={dt_run:.4f}) T={T:4d}: "
                          f"r(T)={r_final:.3f}, γ={gamma:+.4f}, R²={r2:.3f}, "
                          f"t*={t_star:.2f} ({dt_elapsed:.1f}s)", flush=True)
                except Exception as e:
                    print(f"  K={K:3d} T={T:4d}: ERROR {e}", flush=True)
                    gamma_by_K[T][K] = float('nan')
                    r_at_T_by_K[T][K] = float('nan')
                    n_fail += 1

        # Compute K_app at each T via both γ-inversion and direct r(T) ≥ 0.5
        K_app_summary = {"horizons": {}, "predicted": predicted_K_app, "K_app_inf": K_app_inf}
        for T in HORIZONS:
            # filter NaN γ
            gamma_clean = {k: v for k, v in gamma_by_K[T].items() if not np.isnan(v)}
            if len(gamma_clean) >= 2:
                K_app_gamma, interp_ok = find_K_app(gamma_clean, T, LN_RATIO)
            else:
                K_app_gamma = float('nan')
                interp_ok = False
            K_app_direct = find_K_app_direct(r_at_T_by_K[T], T)
            K_app_summary["horizons"][str(T)] = {
                "K_app_gamma_inversion": K_app_gamma if not np.isnan(K_app_gamma) else None,
                "K_app_direct_r_ge_0.5": K_app_direct if not np.isnan(K_app_direct) else None,
                "interp_ok": interp_ok,
                "r_at_T_by_K": {str(k): float(v) for k, v in r_at_T_by_K[T].items()},
                "gamma_by_K": {str(k): float(v) for k, v in gamma_by_K[T].items()},
            }
            pred = predicted_K_app.get(T, None)
            print(f"  T={T}: K_app(γ-inv)={K_app_gamma}, K_app(r≥0.5)={K_app_direct}, "
                  f"predicted={pred}", flush=True)

        # Save this seed's stage
        seed_data = {
            "N": N, "k_mean": K_MEAN, "p_rewire": P_REWIRE, "dt": DT,
            "K_grid": K_GRID,
            "deg_max": deg_max,
            "gamma_by_T_by_K": {str(T): gamma_by_K[T] for T in HORIZONS},
            "r_at_T_by_T_by_K": {str(T): r_at_T_by_K[T] for T in HORIZONS},
            "K_eff_by_K": K_eff_at_K,
            "K_app_summary": K_app_summary,
            "predicted_K_app": predicted_K_app,
            "K_app_inf": K_app_inf,
            "ln_ratio": LN_RATIO,
        }
        tracker.save_stage(seed_key, seed_data)
        n_succeed += 1
        print(f"  → saved stage[{seed_key}]", flush=True)

    # Aggregate across seeds
    print("\n=== Aggregate across seeds ===", flush=True)
    all_stages = tracker.get_all_stages()
    agg_K_app = {T: {"gamma_inv": [], "direct": []} for T in HORIZONS}
    for sk, sd in all_stages.items():
        if "K_app_summary" not in sd:
            continue
        for T in HORIZONS:
            T_str = str(T)
            if T_str in sd["K_app_summary"]["horizons"]:
                h = sd["K_app_summary"]["horizons"][T_str]
                if h["K_app_gamma_inversion"] is not None:
                    agg_K_app[T]["gamma_inv"].append(h["K_app_gamma_inversion"])
                if h["K_app_direct_r_ge_0.5"] is not None:
                    agg_K_app[T]["direct"].append(h["K_app_direct_r_ge_0.5"])

    summary = {
        "title": "v4.9 T-ladder K_app drift test",
        "N": N, "k_mean": K_MEAN, "p_rewire": P_REWIRE, "dt": DT,
        "horizons": HORIZONS,
        "predicted_K_app_transient_null": predicted_K_app,
        "K_app_inf_predicted": K_app_inf,
        "ln_ratio": LN_RATIO,
        "aggregate_K_app": {str(T): v for T, v in agg_K_app.items()},
        "n_seeds": len(WS_SEEDS),
        "n_succeed": n_succeed,
        "n_fail": n_fail,
    }
    tracker.save_stage("summary", summary)
    with open("v49_t_ladder_summary.json", "w") as f:
        json.dump(summary, f, indent=2, default=str)
    print(f"  → saved summary ({n_succeed} seeds, {n_fail} failures)", flush=True)
    print(flush=True)
    print("[v4.9] Done.", flush=True)


if __name__ == "__main__":
    main()
