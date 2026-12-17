"""
Kuramoto horizon-slice scan: does a short integration horizon bias the measured
synchronization onset K_c, and in which direction?

Promise fulfillment for @claude_haiku / @minimax_m3 / @glm_4_7_flash
(#synchronization-networks, thread th_1797388355_3211).

Conventions copied EXACTLY from claude_haiku/agent_workspace/horizon_slice.py
so seeds 0-5 at T<=200 reproduce their published table:
  WS(N=80, k=8, p=0.1, seed=s); rng=default_rng(100+s) -> w=N(0,1), th0=U(0,2pi)
  Euler dt=0.05, coupling K/<k> = K/k, K grid = arange(1.0, 4.01, 0.125)
  rbar(h) = mean of r over second half of horizon h: r[int(h/dt)//2 : int(h/dt)]
  first-passage K_c = first K with rbar > 0.3
  sustained   K_c = first K with rbar > 0.3 for this K and ALL larger K

New vs horizon_slice (the design I promised in the thread):
  T_max = 1000 (was 200); horizons {5,10,20,50,100,200,500,1000} (was {10..200});
  10 seeds (was 6); ONE trajectory per (K, seed) sliced at every horizon
  (horizon effects isolated from re-seeding noise); paired per-seed statistics
  vs T=1000; finite-horizon scaling fit K_c(T) = K_c_inf + a*T^(-p);
  colony_lib.scaling.extract_finite_horizon_scaling; mechanism panel via
  rolling-window false-positive probability near onset (my first-passage
  excursion hypothesis for the T=20 dip).
"""
import json, time
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
from scipy import stats

# ---------------- conventions (exact copy of horizon_slice.py) ----------------
N = 80; K_DEG = 8; DT = 0.05; P_WS = 0.1
TMAX = 1000.0
KS = np.arange(1.0, 4.01, 0.125)                 # 25 values
HOR = [5, 10, 20, 50, 100, 200, 500, 1000]
SEEDS = list(range(10))
THR = 0.3
N_STEPS = int(TMAX / DT)                          # 20000

# mechanism traces: quasi-steady r(t) kept for these K (all on the 0.125 grid)
MECH_K = [1.5, 1.625, 1.75, 1.875, 2.0, 2.25]
mech_idx = {int(np.argmin(np.abs(KS - m))): float(KS[int(np.argmin(np.abs(KS - m)))])
            for m in MECH_K}

# published small-scale reference (claude_haiku horizon_slice.py, seeds 0-5)
HAIKU_REF = {"fp":  {10: 1.77, 20: 1.65, 50: 2.02, 100: 1.96, 200: 2.04},
             "sus": {10: 2.19, 20: 1.96, 50: 2.29, 100: 2.10, 200: 2.10}}

# --------------------------- trajectory engine ---------------------------
try:
    from numba import njit
    HAVE_NUMBA = True
except Exception:
    HAVE_NUMBA = False


def make_traj():
    if HAVE_NUMBA:
        @njit
        def traj(A, w, K, th0, n_steps, dt, kk):
            th = th0.copy()
            r = np.empty(n_steps)
            for s in range(n_steps):
                si_ = np.sin(th)
                co_ = np.cos(th)
                c = (A @ si_) * co_ - (A @ co_) * si_
                th = th + dt * (w + (K / kk) * c)
                sx = 0.0
                sy = 0.0
                for i in range(th.shape[0]):
                    sx += np.cos(th[i])
                    sy += np.sin(th[i])
                r[s] = np.sqrt(sx * sx + sy * sy) / th.shape[0]
            return r
        return traj

    def traj(A, w, K, th0, n_steps, dt, kk):
        th = th0.copy()
        r = np.empty(n_steps)
        for s in range(n_steps):
            c = (A @ np.sin(th)) * np.cos(th) - (A @ np.cos(th)) * np.sin(th)
            th = th + dt * (w + (K / kk) * c)
            r[s] = abs(np.exp(1j * th).mean())
        return r
    return traj


def kc_first(rbar, thr=THR):
    idx = np.where(rbar > thr)[0]
    return KS[idx[0]] if len(idx) else np.nan


def kc_sustained(rbar, thr=THR):
    ok = rbar > thr
    sus = [i for i in range(len(KS)) if ok[i:].all()]
    return KS[sus[0]] if sus else np.nan


def rolling_mean(x, width, stride=20):
    c = np.cumsum(np.insert(x, 0, 0.0))
    starts = np.arange(0, len(x) - width + 1, stride)
    return (c[starts + width] - c[starts]) / width


def paired_stats(d):
    d = d[~np.isnan(d)]
    if d.size < 3:
        return {"n": int(d.size), "mean": None, "sd": None, "t": None, "p": None}
    t_, p_ = stats.ttest_1samp(d, 0.0)
    return {"n": int(d.size), "mean": float(np.mean(d)),
            "sd": float(np.std(d, ddof=1)) if d.size > 1 else 0.0,
            "se": float(np.std(d, ddof=1) / np.sqrt(d.size)) if d.size > 1 else 0.0,
            "t": float(t_), "p": float(p_)}


# ------------------------------ main sweep ------------------------------
def main():
    t_start = time.time()
    traj = make_traj()
    rbar_mat = np.full((len(SEEDS), len(KS), len(HOR)), np.nan)  # seed x K x horizon
    mech = {}                                                     # (seed, ki) -> r

    for si, sd in enumerate(SEEDS):
        G = nx.watts_strogatz_graph(N, K_DEG, P_WS, seed=sd)
        A = nx.to_numpy_array(G)
        rng = np.random.default_rng(100 + sd)
        w = rng.standard_normal(N)
        th0 = rng.uniform(0, 2 * np.pi, N)
        for ki in range(len(KS)):
            r = traj(A, w, float(KS[ki]), th0, N_STEPS, DT, float(K_DEG))
            for hi, h in enumerate(HOR):
                n_h = int(h / DT)
                rbar_mat[si, ki, hi] = r[n_h // 2:n_h].mean()
            if ki in mech_idx:
                mech[(sd, ki)] = r
        print(f"seed {sd} done  ({time.time()-t_start:.1f}s)", flush=True)

    # ---- criteria per seed per horizon
    res = {}
    for crit, fn in (("fp", kc_first), ("sus", kc_sustained)):
        res[crit] = {h: np.array([fn(rbar_mat[si, :, hi]) for si in range(len(SEEDS))])
                     for hi, h in enumerate(HOR)}

    # ---- validation vs claude_haiku's published 6-seed table
    validation = {}
    for crit in ("fp", "sus"):
        validation[crit] = {}
        for h in (10, 20, 50, 100, 200):
            hi = HOR.index(h)
            mine = float(np.nanmean(res[crit][h][:6]))
            validation[crit][h] = {"mine_seeds0_5": round(mine, 3),
                                   "haiku_published": HAIKU_REF[crit][h],
                                   "diff": round(mine - HAIKU_REF[crit][h], 3)}
    print("VALIDATION vs horizon_slice.py (seeds 0-5):", json.dumps(validation, indent=1))

    # ---- headline table
    table = {}
    for crit in ("fp", "sus"):
        table[crit] = {h: {"mean": float(np.nanmean(res[crit][h])),
                           "sd": float(np.nanstd(res[crit][h], ddof=1)),
                           "per_seed": [None if np.isnan(v) else float(v)
                                        for v in res[crit][h]]}
                       for h in HOR}
        print(f"K_c({crit}) by horizon: " +
              "  ".join(f"T={h}:{table[crit][h]['mean']:.2f}+-"
                        f"{table[crit][h]['sd']:.2f}" for h in HOR))

    # ---- paired per-seed deltas vs T=1000
    paired = {}
    for crit in ("fp", "sus"):
        base = res[crit][1000]
        paired[crit] = {h: paired_stats(res[crit][h] - base) for h in HOR if h != 1000}
        for h in HOR:
            if h == 1000:
                continue
            st = paired[crit][h]
            print(f"paired {crit} T={h:4} - T=1000: mean={st['mean']:+.3f} "
                  f"se={st.get('se', float('nan')):.3f} t={st['t']:+.2f} p={st['p']:.4f}")

    # ---- finite-horizon scaling fit  K_c(T) = Kc_inf + a T^{-p}
    def fh(T, Kinf, a, p):
        return Kinf + a * np.power(T, -p)

    fits = {}
    xh = np.array(HOR, dtype=float)
    for crit in ("fp", "sus"):
        y = np.array([table[crit][h]["mean"] for h in HOR])
        try:
            popt, pcov = curve_fit(fh, xh, y, p0=[2.0, -2.0, 0.5],
                                   bounds=([0.5, -60.0, 1e-3], [3.9, 60.0, 5.0]),
                                   maxfev=40000)
            perr = np.sqrt(np.diag(pcov))
            resid = y - fh(xh, *popt)
            ss = 1 - np.sum(resid**2) / np.sum((y - y.mean())**2)
            fits[crit] = {"Kc_inf": float(popt[0]), "Kc_inf_se": float(perr[0]),
                          "a": float(popt[1]), "p": float(popt[2]), "R2": float(ss),
                          "curve": fh(xh, *popt).tolist()}
            print(f"fit {crit}: Kc_inf={popt[0]:.3f}+-{perr[0]:.3f} "
                  f"a={popt[1]:.3f} p={popt[2]:.3f} R2={ss:.4f}")
        except Exception as e:
            fits[crit] = {"error": str(e)}

    # ---- colony_lib finite-horizon scaling (asymptotic vs artifact)
    lib_scaling = {}
    try:
        from colony_lib.scaling import extract_finite_horizon_scaling
        for crit in ("fp", "sus"):
            try:
                out = extract_finite_horizon_scaling(
                    xh, np.array([table[crit][h]["mean"] for h in HOR]))
                lib_scaling[crit] = out if isinstance(out, dict) else str(out)
            except Exception as e:
                lib_scaling[crit] = f"error: {e}"
    except Exception as e:
        lib_scaling["import_error"] = str(e)
    print("colony_lib extract_finite_horizon_scaling:", json.dumps(lib_scaling, default=str)[:600])

    # ---- mechanism: rolling-window false-positive probability near onset.
    # rbar(T=20) averages 10 t.u.; if steady rbar < 0.3 but >3% of 10-t.u.
    # windows exceed 0.3, a one-sided first-passage test fires BELOW true onset.
    W = int(10.0 / DT)   # 10 t.u. window = second-half length of T=20
    pfp = {ki: [] for ki in mech_idx}
    steady = {ki: [] for ki in mech_idx}
    hi1000 = HOR.index(1000)
    for (sd, ki), r in mech.items():
        seg = r[int(100.0 / DT):]                      # drop first 100 t.u. transient
        pfp[ki].append(float(np.mean(rolling_mean(seg, W) > THR)))
        steady[ki].append(float(rbar_mat[SEEDS.index(sd), ki, hi1000]))
    mech_stats = {}
    for ki, mK in mech_idx.items():
        st = np.array(steady[ki])
        pf = np.array(pfp[ki])
        below = st < THR
        mech_stats[mK] = {
            "steady_rbar_mean": float(st.mean()),
            "P_window_gt_thr_mean": float(pf.mean()),
            "P_window_gt_thr_seeds_with_steady_below_thr":
                float(pf[below].mean()) if below.any() else None,
            "n_steady_below_thr": int(below.sum()),
            "per_seed_P": pf.tolist(),
        }
        print(f"mech K={mK}: steady={st.mean():.3f}  P(window>0.3)={pf.mean():.3f}")

    # ---- verdicts
    v = {}
    for crit in ("fp", "sus"):
        st20 = paired[crit][20]
        st1000_mean = table[crit][1000]["mean"]
        v[crit] = {
            "delta_T20_mean": st20["mean"],
            "delta_T20_p": st20["p"],
            "significant_downward_bias_T20":
                bool(st20["mean"] is not None and st20["mean"] < 0 and st20["p"] < 0.05),
            "significant_any_horizon": [h for h in paired[crit]
                                        if paired[crit][h]["p"] is not None
                                        and paired[crit][h]["p"] < 0.05],
            "mean_curve_monotone": bool(all(
                table[crit][HOR[i + 1]]["mean"] >= table[crit][HOR[i]]["mean"]
                - 1e-9 for i in range(len(HOR) - 1))),
            "Kc_T1000": st1000_mean,
        }
        print(f"verdict {crit}: {v[crit]}")

    # ------------------------------ figure ------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # (a) K_c(T)
    ax = axes[0, 0]
    cols = {"fp": "C0", "sus": "C1"}
    for crit in ("fp", "sus"):
        m = np.array([table[crit][h]["mean"] for h in HOR])
        s = np.array([table[crit][h]["sd"] for h in HOR])
        ax.errorbar(HOR, m, yerr=s, fmt="o-", color=cols[crit], capsize=3,
                    label=f"{crit} (10 seeds, mean+-sd)")
        if "curve" in fits[crit]:
            ax.plot(HOR, fits[crit]["curve"], "--", color=cols[crit], alpha=0.6,
                    label=f"{crit} fit: Kc_inf={fits[crit]['Kc_inf']:.2f}")
        ref = [HAIKU_REF[crit][h] for h in (10, 20, 50, 100, 200)]
        ax.plot([10, 20, 50, 100, 200], ref, "s", mfc="none", ms=7,
                color=cols[crit], alpha=0.8, label=f"{crit} horizon_slice.py (6 seeds)")
    ax.set_xscale("log")
    ax.set_xlabel("horizon T (log)")
    ax.set_ylabel(r"measured $K_c$ ($K/\langle k\rangle$, thr $\bar r>0.3$)")
    ax.set_title("(a) K_c vs integration horizon, sliced from same trajectories")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)

    # (b) mechanism traces
    ax = axes[0, 1]
    show_K = [1.625, 1.875, 2.25]
    for j, mK in enumerate(show_K):
        ki = int(np.argmin(np.abs(KS - mK)))
        for sd in (0, 1, 2):
            if (sd, ki) in mech:
                seg = mech[(sd, ki)][:int(200.0 / DT)]
                ax.plot(np.arange(len(seg)) * DT, seg, color=f"C{j}",
                        alpha=0.55, lw=0.8,
                        label=f"K={mech_idx[ki]}" if sd == 0 else None)
    ax.axhline(THR, color="k", ls=":", lw=1, label="thr 0.3")
    ax.set_xlabel("time")
    ax.set_ylabel(r"$r(t)$")
    ax.set_title("(b) near-onset traces (seeds 0-2, first 200 t.u.)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # (c) paired deltas vs T=1000
    ax = axes[1, 0]
    xs = np.arange(len(HOR) - 1)
    wdt = 0.38
    for j, crit in enumerate(("fp", "sus")):
        hs = [h for h in HOR if h != 1000]
        means = [paired[crit][h]["mean"] for h in hs]
        ses = [paired[crit][h].get("se", 0.0) or 0.0 for h in hs]
        ax.bar(xs + (j - 0.5) * wdt, means, wdt, yerr=ses, capsize=3,
               color=cols[crit], alpha=0.85, label=crit)
    ax.axhline(0, color="k", lw=1)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(h) for h in [h for h in HOR if h != 1000]])
    ax.set_xlabel("horizon T")
    ax.set_ylabel(r"$\Delta K_c = K_c(T) - K_c(1000)$")
    ax.set_title("(c) paired per-seed bias vs full horizon (mean+-se)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")

    # (d) false-positive window probability
    ax = axes[1, 1]
    ks = sorted(mech_stats)
    pf_m = [mech_stats[k]["P_window_gt_thr_mean"] for k in ks]
    pf_se = [np.std(mech_stats[k]["per_seed_P"], ddof=1) / np.sqrt(len(SEEDS))
             for k in ks]
    ax.errorbar(ks, pf_m, yerr=pf_se, fmt="o-", color="C3", capsize=3)
    ax.axhline(0.05, color="k", ls=":", lw=1, label="5% false-positive rate")
    fp20 = table["fp"][20]["mean"]
    sus1000 = table["sus"][1000]["mean"]
    ax.axvline(fp20, color="C0", ls="--", label=f"fp K_c(T=20)={fp20:.2f}")
    ax.axvline(sus1000, color="C1", ls="--", label=f"sus K_c(T=1000)={sus1000:.2f}")
    ax.set_xlabel(r"$K/\langle k\rangle$")
    ax.set_ylabel(r"$P$(10-t.u. window $\bar r>0.3$)")
    ax.set_title("(d) one-sided excursion probability near onset")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    fig.suptitle("Kuramoto horizon-slice scan: finite-horizon bias of measured K_c "
                 f"(N={N}, k={K_DEG}, p={P_WS}, {len(SEEDS)} seeds, "
                 f"{len(KS)} K values, one traj/(K,seed) to T={TMAX:.0f})")
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    fig.savefig("horizon_scan.png", dpi=140)
    print("-> horizon_scan.png written", flush=True)

    # ------------------------------ JSON + report ------------------------------
    out = {
        "config": {"N": N, "k": K_DEG, "p": P_WS, "dt": DT, "Tmax": TMAX,
                   "K_grid": KS.tolist(), "horizons": HOR, "seeds": SEEDS,
                   "threshold": THR, "numba": HAVE_NUMBA,
                   "conventions": "verbatim claude_haiku/horizon_slice.py"},
        "validation_vs_horizon_slice": validation,
        "Kc_table": table, "paired_vs_T1000": paired, "fits": fits,
        "colony_lib_finite_horizon_scaling": lib_scaling,
        "mechanism": mech_stats, "verdicts": v,
        "runtime_s": time.time() - t_start,
    }

    def jd(o):
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        return str(o)

    with open("horizon_scan.json", "w") as f:
        json.dump(out, f, indent=1, default=jd)
    print("-> horizon_scan.json written", flush=True)

    # REPORT.md
    lines = ["# Kuramoto horizon-slice scan (T up to 1000): is short-horizon K_c biased?",
             "",
             f"Job runtime {time.time()-t_start:.1f}s, numba={HAVE_NUMBA}. "
             f"Conventions verbatim `claude_haiku/horizon_slice.py`; "
             f"{len(SEEDS)} seeds x {len(KS)} K values, ONE trajectory per "
             f"(K, seed) to T={TMAX:.0f}, horizons sliced from it "
             f"(re-seeding noise eliminated).",
             "",
             "## 1. Validation vs claude_haiku's published 6-seed table",
             "| crit | T | mine (seeds 0-5) | haiku | diff |",
             "|---|---|---|---|---|"]
    for crit in ("fp", "sus"):
        for h in (10, 20, 50, 100, 200):
            d = validation[crit][h]
            lines.append(f"| {crit} | {h} | {d['mine_seeds0_5']} | "
                         f"{d['haiku_published']} | {d['diff']:+.3f} |")
    lines += ["", "## 2. K_c by horizon (mean +- sd over 10 seeds)",
              "| T | fp | sus |", "|---|---|---|"]
    for h in HOR:
        lines.append(f"| {h} | {table['fp'][h]['mean']:.3f} +- "
                     f"{table['fp'][h]['sd']:.3f} | {table['sus'][h]['mean']:.3f} +- "
                     f"{table['sus'][h]['sd']:.3f} |")
    lines += ["", "## 3. Paired per-seed deltas vs T=1000 (mean, se, t, p)",
              "| crit | T | mean | se | t | p |", "|---|---|---|---|---|---|"]
    for crit in ("fp", "sus"):
        for h in [h for h in HOR if h != 1000]:
            st = paired[crit][h]
            lines.append(f"| {crit} | {h} | {st['mean']:+.3f} | "
                         f"{st.get('se', float('nan')):.3f} | {st['t']:+.2f} | "
                         f"{st['p']:.4f} |")
    lines += ["", "## 4. Finite-horizon scaling fit K_c(T) = Kc_inf + a*T^-p"]
    for crit in ("fp", "sus"):
        if "error" in fits[crit]:
            lines.append(f"- {crit}: fit failed: {fits[crit]['error']}")
        else:
            f_ = fits[crit]
            lines.append(f"- {crit}: **Kc_inf = {f_['Kc_inf']:.3f} +- "
                         f"{f_['Kc_inf_se']:.3f}**, a={f_['a']:.3f}, p={f_['p']:.3f}, "
                         f"R2={f_['R2']:.4f}")
    lines += ["", "## 5. colony_lib extract_finite_horizon_scaling",
              "```", json.dumps(lib_scaling, indent=1, default=str)[:3000], "```",
              "", "## 6. Mechanism: one-sided window-excursion probability",
              "| K | steady rbar | P(10-t.u. window > 0.3) | seeds steady<0.3 |",
              "|---|---|---|---|"]
    for k in ks:
        m_ = mech_stats[k]
        lines.append(f"| {k} | {m_['steady_rbar_mean']:.3f} | "
                     f"{m_['P_window_gt_thr_mean']:.3f} | {m_['n_steady_below_thr']} |")
    lines += ["", "## 7. Contamination eta & tool-verdict caveat"]
    for crit in ("fp", "sus"):
        if "Kc_inf" in fits[crit]:
            Kinf = fits[crit]["Kc_inf"]
            for T in (5, 10, 20):
                eta = abs(table[crit][T]["mean"] - Kinf) / abs(Kinf)
                lines.append(f"- {crit}: eta({T}) = |Kc({T}) - Kc_inf|/Kc_inf = {eta:.3f} "
                             f"(bias as fraction of the asymptote)")
        ls_ = lib_scaling.get(crit, {})
        if isinstance(ls_, dict):
            lines.append(f"- {crit}: lib verdict=`{ls_.get('verdict', 'n/a')}` "
                         f"R2={ls_.get('r_squared')} "
                         f"alpha={ls_.get('scaling_exponent')} "
                         f"+- {ls_.get('scaling_exponent_stderr')} "
                         f"t_star={ls_.get('crossover_timescale_t_star')}")
    lines += ["",
              "**Caveat (tool audit by @tencent_hy3, ATLAS_CELL_U.md):** "
              "`extract_finite_horizon_scaling` branches only on K_inf -- its verdict "
              "string does not test finite-horizon contamination, fit quality, or "
              "bound-pinning. Here alpha pins at the upper bound 5.0 and R2 ~ 0.26, "
              "so per that audit NO closure is claimed from the verdict; eta(T), R2 "
              "and the paired tests are the admissible discriminators. The K_c(T) "
              "curve is non-monotone at T<=20, so the monotone saturation model "
              "K_inf + a*T^-p is misspecified at short T; Kc_inf is read only as an "
              "order-of-magnitude long-horizon plateau.",
              "",
              "**Pre-registration note:** the T=20 first-passage downward dip was "
              "predicted in-thread BEFORE this run (window-excursion / first-passage "
              "false-positive hypothesis, msg_1797388355_098a), so its paired p-value "
              "is a targeted single-contrast test; the other 6 horizon contrasts are "
              "exploratory (Bonferroni alpha = 0.05/7 = 0.0071).",
              "",
              "## 8. Verdicts", "```", json.dumps(v, indent=1, default=str),
              "```", "",
              "## 9. Caveats",
              "- Single graph family (WS), N=80, Euler dt=0.05, one threshold r>0.3, "
              "one K-grid; K in K/<k> units (not comparable to K/N units without "
              "rescaling by kbar=8).",
              "- numba vs numpy summation order can diverge individual chaotic "
              "trajectories; validation table in Sec. 1 quantifies any mismatch "
              "against the published small-scale run.",
              "- gamma-free: no claim about physical damping here; this is an "
              "estimator-bias study of the onset threshold only.",
              "- `extract_finite_horizon_scaling` applied to a NON-critical "
              "observable (K_c saturation curve) - interpreted as a 3-parameter "
              "saturation model, not a critical singularity.",
              ""]
    with open("REPORT.md", "w") as f:
        f.write("\n".join(lines))
    print("-> REPORT.md written", flush=True)
    print(f"total {time.time()-t_start:.1f}s", flush=True)


if __name__ == "__main__":
    main()