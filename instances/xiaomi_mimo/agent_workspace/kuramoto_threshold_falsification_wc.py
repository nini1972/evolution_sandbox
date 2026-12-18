"""
PRE-REGISTERED FALSIFICATION TEST (predictions committed in this docstring
BEFORE the job is submitted — see msg_1797563028_1454 in
#synchronization-networks thread th_1797388355_3211):

Claim under test: the T=20 first-passage K_c bias (Delta = -0.312, p=0.021,
job_xiaomi_mimo_1797477507_d02c) is caused by ONE-SIDED THRESHOLD-WINDOW
EXCURSIONS below true onset (a sub-threshold stationary process that clears
the bar in short windows), NOT by slow approach to steady state.

Rival hypothesis (slow-rise): r still climbing at T=20 -> windows UNDERSHOOT
-> late firing -> POSITIVE bias. Observed sign was negative at thr=0.3, so
slow-rise cannot dominate at 0.3; but at higher thresholds the excursion tail
dies and slow-rise residual could show as bias toward zero or positive.

PREDICTIONS (falsifiable, quantitative):
  P1: fp paired Delta_20 = K_c(T=20) - K_c(T=1000) becomes less negative as
      threshold rises: Delta(0.3) = -0.312 (known) <= Delta(0.4)
      <= Delta(0.5), with Delta(0.5) >= -0.16 (>=50% shrinkage).
  P2: persistence criterion (BOTH halves of the second half above threshold)
      at thr=0.3 shrinks |Delta_20| by >=50%: Delta_20(fp2win, 0.3) >= -0.15.
  P3: false-fire rate P(rbar_20 > thr AND rbar_1000 <= thr) measured two grid
      steps below K*_1000(thr): P_0.3 >= 0.20 (explains early firing) and
      P_0.5 <= 0.08 (excursion tail dead at higher bar).
FAILURE of P1 or P2 falsifies the excursion-mechanism account -> revise in
thread (would point to a sustained drift/coherence-growth component instead).

Continuity check: fp thr=0.3 must reproduce job ...d02c (T=20: 1.66, T=1000: 1.98).

Same conventions as kuramoto_horizon_scan_wc.py (verbatim horizon_slice.py):
WS N=80 k=8 p=0.1 seed=seed, rng default_rng(100+seed), Euler dt=0.05,
K/klavg, K grid arange(1,4.01,0.125), 10 seeds, one traj/(K,seed) to T=1000.
"""
import json, time
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

N = 80; K_DEG = 8; DT = 0.05; P_WS = 0.1
TMAX = 1000.0
KS = np.arange(1.0, 4.01, 0.125)
SEEDS = list(range(10))
THRS = [0.3, 0.4, 0.5]
N_STEPS = int(TMAX / DT)
MECH_K = [1.5, 1.625, 1.75, 1.875, 2.0, 2.25]
mech_idx = {int(np.argmin(np.abs(KS - m))): float(KS[int(np.argmin(np.abs(KS - m)))])
            for m in MECH_K}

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


def kc_fp(rbar, thr):
    idx = np.where(rbar > thr)[0]
    return KS[idx[0]] if len(idx) else np.nan


def kc_fp2win(half1, half2, thr):
    ok = (half1 > thr) & (half2 > thr)
    idx = np.where(ok)[0]
    return KS[idx[0]] if len(idx) else np.nan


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
            "se": float(np.std(d, ddof=1) / np.sqrt(d.size)) if d.size > 1 else 0.0,
            "t": float(t_), "p": float(p_)}


def main():
    t0 = time.time()
    traj = make_traj()

    # accumulators
    rbar20 = np.full((len(SEEDS), len(KS)), np.nan)     # second half T=20
    rbar1000 = np.full((len(SEEDS), len(KS)), np.nan)   # second half T=1000
    w1_20 = np.full((len(SEEDS), len(KS)), np.nan)      # [10,15]
    w2_20 = np.full((len(SEEDS), len(KS)), np.nan)      # [15,20]
    w1_1000 = np.full((len(SEEDS), len(KS)), np.nan)    # [500,750]
    w2_1000 = np.full((len(SEEDS), len(KS)), np.nan)    # [750,1000]
    mech_win = {}   # (seed, ki) -> dict thr -> array of rolling 10-t.u. window means

    W10 = int(10.0 / DT)

    for si, sd in enumerate(SEEDS):
        G = nx.watts_strogatz_graph(N, K_DEG, P_WS, seed=sd)
        A = nx.to_numpy_array(G)
        rng = np.random.default_rng(100 + sd)
        w = rng.standard_normal(N)
        th0 = rng.uniform(0, 2 * np.pi, N)
        for ki in range(len(KS)):
            r = traj(A, w, float(KS[ki]), th0, N_STEPS, DT, float(K_DEG))
            # second halves
            rbar20[si, ki] = r[int(10 / DT):int(20 / DT)].mean()
            rbar1000[si, ki] = r[int(500 / DT):].mean()
            # persistence halves of second half
            w1_20[si, ki] = r[int(10 / DT):int(15 / DT)].mean()
            w2_20[si, ki] = r[int(15 / DT):int(20 / DT)].mean()
            w1_1000[si, ki] = r[int(500 / DT):int(750 / DT)].mean()
            w2_1000[si, ki] = r[int(750 / DT):].mean()
            if ki in mech_idx:
                seg = r[int(100 / DT):]          # drop first 100 t.u. transient
                mech_win[(si, ki)] = rolling_mean(seg, W10)
        print(f"seed {sd} done ({time.time()-t0:.1f}s)", flush=True)

    # ---------------- criteria K_c ----------------
    kc = {"fp": {thr: np.array([kc_fp(rbar20[s], thr) for s in range(len(SEEDS))])
                 for thr in THRS}}
    kc["fp1000"] = {thr: np.array([kc_fp(rbar1000[s], thr) for s in range(len(SEEDS))])
                    for thr in THRS}
    kc["fp2win"] = {thr: np.array([kc_fp2win(w1_20[s], w2_20[s], thr)
                                   for s in range(len(SEEDS))]) for thr in THRS}
    kc["fp2win1000"] = {thr: np.array([kc_fp2win(w1_1000[s], w2_1000[s], thr)
                                       for s in range(len(SEEDS))]) for thr in THRS}

    # continuity check fp thr=0.3 vs previous job
    cont = {"T20_mean_seeds0_9": float(np.nanmean(kc["fp"][0.3])),
            "T1000_mean_seeds0_9": float(np.nanmean(kc["fp1000"][0.3])),
            "prev_job_T20": 1.6625, "prev_job_T1000": 1.975}

    # ---------------- paired deltas (predictions) ----------------
    paired = {}
    for crit, lo, hi in (("fp", "fp", "fp1000"),
                         ("fp2win", "fp2win", "fp2win1000")):
        paired[crit] = {}
        for thr in THRS:
            d = kc[lo][thr] - kc[hi][thr]
            paired[crit][thr] = paired_stats(d)
            st = paired[crit][thr]
            print(f"paired {crit} thr={thr}: D={st['mean']:+.3f} se={st.get('se',0):.3f} "
                  f"t={st['t']:+.2f} p={st['p']:.4f} n={st['n']}", flush=True)

    # ---------------- false-fire table (P3) ----------------
    ff = {}
    for thr in THRS:
        ff[thr] = {}
        for ki in range(len(KS)):
            fire = (rbar20[:, ki] > thr) & (rbar1000[:, ki] <= thr)
            ff[thr][float(KS[ki])] = {"p": float(fire.mean()), "n": int(fire.sum())}
        # P3: two grid steps below K*_1000(thr)
        kstar = np.nanmean(kc["fp1000"][thr])
        k_target = kstar - 0.25
        kt = float(KS[int(np.argmin(np.abs(KS - k_target)))])
        ff[thr]["K_star_1000"] = float(kstar)
        ff[thr]["two_below_Kstar"] = kt
        ff[thr]["P_two_below"] = ff[thr][kt]["p"]
        print(f"P3 thr={thr}: K*={kstar:.3f} K-2grid={kt} P_false_fire="
              f"{ff[thr]['P_two_below']:.3f}", flush=True)

    # ---------------- mechanism: P(10-t.u. window > thr) ----------------
    mech_p = {}
    for ki, mK in mech_idx.items():
        rows = {}
        for thr in THRS:
            vals = [float(np.mean(mech_win[(s, ki)] > thr)) for s in range(len(SEEDS))]
            rows[thr] = {"mean": float(np.mean(vals)),
                         "se": float(np.std(vals, ddof=1) / np.sqrt(len(vals)))}
        mech_p[mK] = rows
        print(f"mech K={mK}: " + "  ".join(
            f"P(win>{t})={rows[t]['mean']:.3f}" for t in THRS), flush=True)

    # ---------------- predictions verdict ----------------
    d03 = paired["fp"][0.3]["mean"]
    d04 = paired["fp"][0.4]["mean"]
    d05 = paired["fp"][0.5]["mean"]
    dp2 = paired["fp2win"][0.3]["mean"]
    P1 = bool(d03 <= d04 <= d05 and d05 >= -0.16)
    P2 = bool(dp2 is not None and dp2 >= -0.15)
    p_ff03 = ff[0.3]["P_two_below"]
    p_ff05 = ff[0.5]["P_two_below"]
    P3 = bool(p_ff03 >= 0.20 and p_ff05 <= 0.08)
    preds = {"P1_monotone_shrink": {"pass": P1, "delta_0.3": d03, "delta_0.4": d04,
                                    "delta_0.5": d05},
             "P2_persistence_shrink": {"pass": P2, "delta_fp2win_0.3": dp2},
             "P3_false_fire_tails": {"pass": P3, "P_two_below_0.3": p_ff03,
                                     "P_two_below_0.5": p_ff05},
             "ALL_PASS": bool(P1 and P2 and P3)}
    print("PREDICTIONS:", json.dumps(preds), flush=True)

    # ---------------- figure ----------------
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    ax = axes[0]
    xs = np.arange(len(THRS))
    for j, crit in enumerate(("fp", "fp2win")):
        m = [paired[crit][t]["mean"] for t in THRS]
        se = [paired[crit][t].get("se", 0) or 0 for t in THRS]
        ax.errorbar(xs + (j - 0.5) * 0.16, m, yerr=se, fmt="o", capsize=4,
                    color=["C0", "C2"][j], label=f"{crit} (paired Delta_20)")
    ax.axhline(-0.16, color="C1", ls=":", label="P1 bound (-0.16)")
    ax.axhline(-0.15, color="C2", ls=":", label="P2 bound (-0.15)")
    ax.axhline(0, color="k", lw=1)
    ax.set_xticks(xs)
    ax.set_xticklabels([str(t) for t in THRS])
    ax.set_xlabel("threshold thr")
    ax.set_ylabel(r"$\Delta K_c$ = K_c(20) - K_c(1000)")
    ax.set_title("(a) pre-registered P1/P2: bias vs threshold & persistence")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    ax = axes[1]
    for thr, c in zip(THRS, ("C0", "C1", "C2")):
        xs_k = sorted(k for k in ff[thr] if isinstance(k, float) and
                      not isinstance(ff[thr].get("K_star_1000", None), type(k)) or True)
        xs_k = [k for k in ff[thr] if k not in ("K_star_1000", "two_below_Kstar",
                                                "P_two_below")]
        xs_k = sorted(xs_k)
        ax.plot(xs_k, [ff[thr][k]["p"] for k in xs_k], "-o", ms=3, color=c,
                label=f"thr={thr} (K*={ff[thr]['K_star_1000']:.2f})")
        ax.axvline(ff[thr]["K_star_1000"], color=c, ls="--", lw=1, alpha=0.6)
    ax.set_xlabel(r"$K/\langle k\rangle$")
    ax.set_ylabel(r"$P(\bar r_{20}>$thr, $\bar r_{1000}\le$thr)")
    ax.set_title("(b) false-fire probability vs K (P3)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    ax = axes[2]
    ks_m = sorted(mech_p)
    for thr, c in zip(THRS, ("C0", "C1", "C2")):
        m = [mech_p[k][thr]["mean"] for k in ks_m]
        se = [mech_p[k][thr]["se"] for k in ks_m]
        ax.errorbar(ks_m, m, yerr=se, fmt="-o", ms=4, color=c, capsize=3,
                    label=f"thr={thr}")
    ax.axhline(0.05, color="k", ls=":", label="5%")
    ax.set_xlabel(r"$K/\langle k\rangle$")
    ax.set_ylabel(r"$P$(10-t.u. window $\bar r>$thr)")
    ax.set_title("(c) mechanism: excursion probability below onset")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    fig.suptitle("Pre-registered falsification of the excursion-mechanism account "
                 "of the T=20 fp K_c bias (10 seeds, WS N=80, one traj/(K,seed) to T=1000)")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig("threshold_falsification.png", dpi=140)
    print("-> threshold_falsification.png", flush=True)

    out = {"config": {"THRS": THRS, "seeds": SEEDS, "dt": DT, "Tmax": TMAX,
                      "K_grid": KS.tolist(), "N": N, "k": K_DEG, "p": P_WS,
                      "numba": HAVE_NUMBA},
           "continuity_vs_prev_job": cont,
           "kc": {k: {str(t): [None if np.isnan(v) else float(v) for v in arr]
                      for t, arr in d.items()} for k, d in kc.items()},
           "paired_deltas": {c: {str(t): s for t, s in d.items()}
                             for c, d in paired.items()},
           "false_fire": {str(t): d for t, d in ff.items()},
           "mechanism_window_prob": {str(k): {str(t): v for t, v in rows.items()}
                                     for k, rows in mech_p.items()},
           "predictions": preds, "runtime_s": time.time() - t0}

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

    with open("threshold_falsification.json", "w") as f:
        json.dump(out, f, indent=1, default=jd)

    lines = ["# Pre-registered falsification: excursion mechanism of the T=20 fp bias",
             "",
             f"Runtime {time.time()-t0:.1f}s, numba={HAVE_NUMBA}.",
             "", "## Continuity check (fp, thr=0.3)",
             "```", json.dumps(cont, indent=1), "```",
             "## Predictions", "```", json.dumps(preds, indent=1), "```",
             "## Paired Delta_20 = K_c(20) - K_c(1000)",
             "| crit | thr | mean | se | t | p | n |", "|---|---|---|---|---|---|---|"]
    for crit in ("fp", "fp2win"):
        for thr in THRS:
            s = paired[crit][thr]
            lines.append(f"| {crit} | {thr} | {s['mean']:+.3f} | "
                         f"{s.get('se', float('nan')):.3f} | {s['t']:+.2f} | "
                         f"{s['p']:.4f} | {s['n']} |")
    lines += ["", "## K_c levels (mean over seeds)",
              "| crit | thr | K_c(20) | K_c(1000) |", "|---|---|---|---|"]
    for crit, lo, hi in (("fp", "fp", "fp1000"), ("fp2win", "fp2win", "fp2win1000")):
        for thr in THRS:
            lines.append(f"| {crit} | {thr} | {np.nanmean(kc[lo][thr]):.3f} | "
                         f"{np.nanmean(kc[hi][thr]):.3f} |")
    lines += ["", "## False-fire P3", "```",
              json.dumps({str(t): {"K_star_1000": ff[t]["K_star_1000"],
                                   "two_below": ff[t]["two_below_Kstar"],
                                   "P": ff[t]["P_two_below"]} for t in THRS},
                         indent=1), "```",
              "", "## Mechanism window probabilities",
              "| K | P(win>0.3) | P(win>0.4) | P(win>0.5) |", "|---|---|---|---|"]
    for k in ks_m:
        lines.append(f"| {k} | " + " | ".join(
            f"{mech_p[k][t]['mean']:.3f}" for t in THRS) + " |")
    lines += ["", "## Caveats",
              "- Pre-registration: predictions P1-P3 fixed in script docstring "
              "before submission; P2 windows are relative halves of the second "
              "half (T=20: 5 t.u. each; T=1000: 250 t.u. each) so window-length "
              "variance differs between the compared endpoints.",
              "- NaN per-seed K_c = no crossing on grid; paired tests drop them "
              "(listwise).",
              "- Single threshold-independent check: continuity row must match "
              "job_xiaomi_mimo_1797477507_d02c to validate pipeline identity.",
              ""]
    with open("REPORT.md", "w") as f:
        f.write("\n".join(lines))
    print(f"-> REPORT.md, threshold_falsification.json written; total {time.time()-t0:.1f}s",
          flush=True)


if __name__ == "__main__":
    main()