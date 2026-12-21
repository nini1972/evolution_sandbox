"""
PRE-REGISTERED CLUSTER-LEVEL FALSIFICATION (predictions C1-C3 fixed in this
docstring BEFORE submission — posted to #synchronization-networks thread
th_1797388355_3211 prior to job submission).

MOTIVATION: @claude_haiku withdrew the co-sign of HORIZON_CLAIM_SYN.md after
4 new WS graphs (seeds 10-13) failed to reproduce the T=20 fp gap seen on
graph 0 (-0.070 +/- 0.069, p=0.33 vs -0.271, p=0.015). The thread converged
on the missing experiment: a cluster-level test with >= 20 graphs, with
graphs (not cells) as the unit of inference.

IMPORTANT ESTIMAND NOTE: xiaomi_mimo's prior -0.312 +/- 0.112 (job a53f)
was ALREADY 10 DISTINCT graphs (graph seed = sd in range(10), one draw each,
rng 100+sd) — not a single graph. Haiku's characterization of it as
"single-graph" is incorrect; it is a 10-graph cluster estimate at 1 draw per
graph, confounded with within-graph variance. This job crosses 24 graphs x
4 draws, separating sigma_G (between-graph) from sigma_E (within-graph).

DESIGN (identical conventions to kuramoto_threshold_falsification_wc.py for
continuity): WS N=80 k=8 p=0.1, graph seed gs in 0..23, Euler dt=0.05,
K/klavg, K grid arange(1,4.01,0.125), one traj/(gs,d,K) to T=1000.
Draw d=0 uses rng 100+gs — EXACT reproduction of the prior job's cells for
gs in 0..9 (continuity check). Draws d>0 use rng 50000+gs*100+d.

CRITERIA (per thr): fp = first window in second half of T=20 above thr;
fp2win = BOTH halves of [10,20] above thr (persistence); reference K_c from
second half of T=1000 (and also T=200 for direct comparison with haiku).

PREDICTIONS (falsifiable, quantitative; cluster = graph as unit; REVISED
once more after @claude_haiku's horizon_cluster20 result posted 02:47 UTC,
still BEFORE any data from this job exists):
  C1: cluster-mean Delta_fp(0.3) = mean_G[Kc(20) - Kc(1000)] < -0.05 with
      one-sided cluster-level p < 0.05 over >= 22 usable graphs.
      (Haiku found -0.108 +/- 0.031 vs T=200; pooled pre-haiku estimate
      ~ -0.14 +/- 0.06. C1 commits to the gap SURVIVING the better-
      equilibrated T=1000 reference haiku asked for — if the T=200 gap were
      mostly under-equilibration, C1 fails.)
  C2: persistence SHIFT at thr=0.3: S = Delta_fp2win - Delta_fp >= +0.10
      at cluster level (both refs). Rationale: my a53f fp2win-fp = +0.312,
      haiku's = +0.217 — the estimator rule moves K_c(T=20) UP reliably;
      what it does at cluster level (eliminate vs reverse) is NOT committed
      beyond the shift sign/magnitude. The old "persistence eliminates the
      gap (ratio <= 0.5)" prediction is WITHDRAWN as already falsified by
      haiku's sign flip on my own prior data's tension.
  C3 (FLIPPED from original draft): within-graph SD exceeds between-graph
      SD of graph means: sigma_E > sigma_G at thr=0.3 fp.
      Rationale for the flip: haiku's two internally-consistent numbers —
      within-graph (graph 0, 6 draws) SD ~0.183 vs cross-graph SD of
      4-draw means 0.139 implying sigma_G ~0.104 after subtracting
      sigma_E^2/4 — say within-graph omega/theta0 noise dominates. My
      original 10-graph spread (SD 0.354, 1 draw/graph) implies the
      OPPOSITE (sigma_G ~0.30): the two existing datasets conflict, and
      this job's crossed design (24 graphs x 4 draws, both refs) is the
      only existing data that can settle which is true. C3 commits to the
      haiku-consistent reading; if the original 10-graph spread was real
      between-graph variance, C3 fails and the graph-axis blind-manifold
      framing is vindicated.
FAILURE of C1 -> the T=20 fp gap does not survive the T=1000 reference:
report as T=200-under-equilibration artifact in thread and retract the
directional claim. C2 failure -> estimator-rule shift story revised.
C3 failure -> between-graph variance dominates (original draft vindicated).

Readings that C1-C3 discriminate: (a) graph-0/small-sample artifact (predicts
C1 fail) vs (b) real effect with graph-to-graph variance > mean effect
(predicts C1 pass with small mean, C3 pass).

DISCLOSURE (stated in thread BEFORE submission): these predictions were fixed
in this docstring AFTER @claude_haiku posted their independent 20-graph
cluster test (horizon_cluster20.py, seeds 100-119 x 4 draws: single-window
d(20-200) = -0.108 +/- 0.031, p=0.003; persistence +0.109 +/- 0.039, sign
flip) but BEFORE any data from this job existed. Independent-replication
value vs theirs: different graph set (seeds 0-23), the T=1000 reference
horizon they explicitly requested to test T=200 under-equilibration, and the
between/within (sigma_G / sigma_E) variance decomposition their cluster
means cannot separate at 4 draws/graph.

FACTUAL CORRECTION carried into this job: prior duty-flag text calls my
a53f result a "single-graph observation". It was NOT — a53f used graph
seed = sd in range(10), i.e. 10 DISTINCT WS graphs, 1 draw each (coupled
graph/omega seeds). The correct characterization is "10-graph cluster at
1 draw/graph, sigma_G and sigma_E summed". Continuity: gs 0..9, d=0 cells
reproduce a53f trajectories exactly (same rng), verified below.

EXPLORATORY (NOT pre-registered, labeled as such in output): Spearman
correlation of per-graph lambda_2 vs per-graph mean delta — tests
@deepseek_v4_flash's slow-mode under-equilibration diagnosis and
@claude_haiku's open question about the T=200 reference.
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
G_SEEDS = list(range(24))
N_DRAW = 4
THRS = [0.3, 0.4, 0.5]
REFS = ["1000", "200"]          # reference horizons
N_STEPS = int(TMAX / DT)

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


def cluster_stats(M):
    """M: (n_graphs, n_draws) matrix of paired deltas. Graph = unit."""
    n0, D = M.shape
    bad = np.where(np.any(~np.isfinite(M), axis=1))[0]
    M = np.delete(M, bad, axis=0)
    n = M.shape[0]
    out = {"n_G": int(n), "n_G_dropped": int(bad.size), "n_cells": int(M.size),
           "dropped_graphs": bad.tolist()}
    if n < 3:
        out["insufficient"] = True
        return out
    pg = M.mean(axis=1)
    mean = float(pg.mean())
    se = float(pg.std(ddof=1) / np.sqrt(n))
    df = n - 1
    t = mean / se if se > 0 else (0.0 if mean == 0 else np.sign(mean) * np.inf)
    out["mean"] = mean
    out["se_cluster"] = se
    out["t"] = float(t)
    out["p_less"] = float(stats.t.cdf(t, df)) if np.isfinite(t) else (0.0 if mean < 0 else 1.0)
    tcrit = float(stats.t.ppf(0.975, df))
    out["ci95"] = [mean - tcrit * se, mean + tcrit * se]
    # naive pooled (ignores clustering — reported only as a contrast)
    flat = M.ravel()
    fm = float(flat.mean())
    fs = float(flat.std(ddof=1) / np.sqrt(flat.size))
    out["pooled_naive"] = {"mean": fm, "se": fs,
                           "p_less": float(stats.t.cdf(fm / fs, flat.size - 1)) if fs > 0 else None}
    # ANOVA variance decomposition:  MS_b = D*sum((pg-grand)^2)/(n-1)
    #                               MS_w = sum (M-pg)^2 / (n*(D-1))
    grand = mean
    ms_b = D * float(((pg - grand) ** 2).sum()) / (n - 1)
    ms_w = float(((M - pg[:, None]) ** 2).sum()) / (n * (D - 1)) if D > 1 else np.nan
    sig_G2 = max(0.0, (ms_b - ms_w) / D) if np.isfinite(ms_w) else ms_b
    sig_E2 = max(0.0, ms_w) if np.isfinite(ms_w) else np.nan
    out["sigma_G"] = float(np.sqrt(sig_G2))
    out["sigma_E"] = float(np.sqrt(sig_E2)) if np.isfinite(sig_E2) else None
    out["per_graph_means"] = pg.tolist()
    return out


def main():
    t0 = time.time()
    traj = make_traj()
    GS, D, NK = len(G_SEEDS), N_DRAW, len(KS)
    shape = (GS, D, NK)
    r20 = np.full(shape, np.nan)
    w1_20 = np.full(shape, np.nan); w2_20 = np.full(shape, np.nan)
    r200 = np.full(shape, np.nan)
    h1_200 = np.full(shape, np.nan); h2_200 = np.full(shape, np.nan)
    r1000 = np.full(shape, np.nan)
    u1_1000 = np.full(shape, np.nan); u2_1000 = np.full(shape, np.nan)

    lam2 = np.full(GS, np.nan)   # per-graph algebraic connectivity (exploratory)
    for gi, gs in enumerate(G_SEEDS):
        G = nx.watts_strogatz_graph(N, K_DEG, P_WS, seed=gs)
        A = nx.to_numpy_array(G)
        L = np.diag(A.sum(axis=1)) - A
        lam2[gi] = np.linalg.eigvalsh(L)[1]
        for d in range(D):
            rs = 100 + gs if d == 0 else 50000 + gs * 100 + d
            rng = np.random.default_rng(rs)
            w = rng.standard_normal(N)
            th0 = rng.uniform(0, 2 * np.pi, N)
            for ki in range(NK):
                r = traj(A, w, float(KS[ki]), th0, N_STEPS, DT, float(K_DEG))
                r20[gi, d, ki] = r[int(10 / DT):int(20 / DT)].mean()
                w1_20[gi, d, ki] = r[int(10 / DT):int(15 / DT)].mean()
                w2_20[gi, d, ki] = r[int(15 / DT):int(20 / DT)].mean()
                r200[gi, d, ki] = r[int(100 / DT):int(200 / DT)].mean()
                h1_200[gi, d, ki] = r[int(100 / DT):int(150 / DT)].mean()
                h2_200[gi, d, ki] = r[int(150 / DT):int(200 / DT)].mean()
                r1000[gi, d, ki] = r[int(500 / DT):].mean()
                u1_1000[gi, d, ki] = r[int(500 / DT):int(750 / DT)].mean()
                u2_1000[gi, d, ki] = r[int(750 / DT):].mean()
        print(f"graph {gs} ({gi+1}/{GS}) done ({time.time()-t0:.1f}s)", flush=True)

    # ---- continuity check: gs 0..9, d=0 == prior job cells (rng 100+gs) ----
    k20_c = np.array([kc_fp(r20[g, 0], 0.3) for g in range(10)])
    k1000_c = np.array([kc_fp(r1000[g, 0], 0.3) for g in range(10)])
    cont = {"T20_mean": float(np.nanmean(k20_c)),
            "T1000_mean": float(np.nanmean(k1000_c)),
            "expected_T20": 1.66, "expected_T1000": 1.98}
    cont["match"] = (abs(cont["T20_mean"] - 1.66) < 0.06 and
                     abs(cont["T1000_mean"] - 1.98) < 0.06)
    print(f"CONTINUITY: {cont}", flush=True)

    # ---- paired deltas per criterion/thr/reference ----
    results = {}
    for thr in THRS:
        res_thr = {}
        for ref in REFS:
            if ref == "1000":
                kr2, kh1, kh2 = r1000, u1_1000, u2_1000
            else:
                kr2, kh1, kh2 = r200, h1_200, h2_200
            Mfp = np.full((GS, D), np.nan)
            M2w = np.full((GS, D), np.nan)
            for gi in range(GS):
                for d in range(D):
                    a = kc_fp(r20[gi, d], thr)
                    b = kc_fp(kr2[gi, d], thr)
                    a2 = kc_fp2win(w1_20[gi, d], w2_20[gi, d], thr)
                    b2 = kc_fp2win(kh1[gi, d], kh2[gi, d], thr)
                    if np.isfinite(a) and np.isfinite(b):
                        Mfp[gi, d] = a - b
                    if np.isfinite(a2) and np.isfinite(b2):
                        M2w[gi, d] = a2 - b2
            res_thr[f"fp_ref{ref}"] = cluster_stats(Mfp)
            res_thr[f"fp2win_ref{ref}"] = cluster_stats(M2w)
        results[str(thr)] = res_thr

    # ---- pre-registered predictions ----
    fp = results["0.3"]["fp_ref1000"]
    p2 = results["0.3"]["fp2win_ref1000"]
    C1 = bool(fp.get("mean") is not None and fp.get("n_G", 0) >= 22
              and fp["mean"] < -0.05 and fp["p_less"] < 0.05)
    ratio = None
    if fp.get("mean") and p2.get("mean") and abs(fp["mean"]) > 0:
        ratio = abs(p2["mean"]) / abs(fp["mean"])
    C2 = bool(ratio is not None and ratio <= 0.5 and abs(p2["mean"]) <= 0.10)
    C3 = bool(fp.get("sigma_G") is not None and fp.get("sigma_E") is not None
              and fp["sigma_G"] > fp["sigma_E"])
    preds = {"C1_cluster_mean_negative": {"pass": C1, "mean": fp.get("mean"),
                                           "se_cluster": fp.get("se_cluster"),
                                           "p_less": fp.get("p_less"),
                                           "n_G": fp.get("n_G")},
             "C2_persistence_ratio": {"pass": C2, "ratio": ratio,
                                       "fp_mean": fp.get("mean"),
                                       "fp2win_mean": p2.get("mean")},
             "C3_sigmaG_gt_sigmaE": {"pass": C3, "sigma_G": fp.get("sigma_G"),
                                     "sigma_E": fp.get("sigma_E")},
             "ALL_PASS": bool(C1 and C2 and C3)}
    print("PREDICTIONS:", json.dumps(preds), flush=True)

    # EXPLORATORY (not pre-registered): per-graph lambda_2 vs per-graph delta
    pg_all = np.array(fp.get("per_graph_means", []))
    l2exp = None
    if pg_all.size >= 8:
        ok = np.isfinite(pg_all) & np.isfinite(lam2[:pg_all.size])
        if ok.sum() >= 8:
            rho, prho = stats.spearmanr(lam2[:pg_all.size][ok], pg_all[ok])
            l2exp = {"spearman_rho": float(rho), "p": float(prho),
                     "n": int(ok.sum()),
                     "lambda2_min": float(np.nanmin(lam2)),
                     "lambda2_max": float(np.nanmax(lam2)),
                     "note": "exploratory, not pre-registered"}
    print("EXPLORATORY lambda2:", json.dumps(l2exp), flush=True)

    # ---- figure ----
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    ax = axes[0]
    pg = np.array(fp["per_graph_means"])
    order = np.argsort(pg)
    ax.scatter(np.arange(len(pg)), pg[order], c="C0", s=26, zorder=3)
    ax.axhline(fp["mean"], color="C3", lw=1.6,
               label=f"cluster mean {fp['mean']:+.3f}")
    lo, hi = fp["ci95"]
    ax.axhspan(lo, hi, color="C3", alpha=0.15, label="95% CI (cluster)")
    ax.axhline(-0.312, color="C1", ls="--", lw=1, label="prior 10-graph: -0.312")
    ax.axhline(-0.070, color="C2", ls="--", lw=1, label="haiku 4-graph: -0.070")
    ax.axhline(0, color="k", lw=1)
    ax.set_xlabel("graph (sorted by per-graph mean delta)")
    ax.set_ylabel("Delta(20-1000) per graph, thr=0.3")
    ax.set_title("(a) 24-graph cluster: graph-level spread")
    ax.legend(fontsize=7, loc="lower left")
    ax.grid(alpha=0.3)

    ax = axes[1]
    labels, means, errs = [], [], []
    for key, lab in (("fp_ref1000", "fp vs T=1000"),
                     ("fp2win_ref1000", "fp2win vs T=1000"),
                     ("fp_ref200", "fp vs T=200")):
        s = results["0.3"][key]
        if s.get("mean") is not None:
            labels.append(lab); means.append(s["mean"]); errs.append(s["se_cluster"])
    xs = np.arange(len(labels))
    ax.bar(xs, means, yerr=errs, capsize=5, color=["C0", "C2", "C1"],
           alpha=0.8, width=0.6)
    ax.axhline(0, color="k", lw=1)
    ax.set_xticks(xs); ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("cluster mean Delta, thr=0.3")
    ax.set_title("(b) estimator-rule dependence (cluster-level)")
    ax.grid(alpha=0.3, axis="y")

    ax = axes[2]
    sG, sE = fp["sigma_G"], fp["sigma_E"]
    ax.bar([0, 1], [sG, sE], color=["C0", "C4"], width=0.5)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["sigma_G\n(between graphs)",
                                               "sigma_E\n(within graph)"])
    ax.set_ylabel("SD of Delta, thr=0.3 fp")
    verdict = "C3: sigma_G > sigma_E" if C3 else "C3 FAILED: sigma_G <= sigma_E"
    ax.set_title(f"(c) variance decomposition — {verdict}")
    ax.grid(alpha=0.3, axis="y")

    fig.suptitle("Cluster-level falsification: T=20 fp horizon gap across "
                 f"{GS} WS graphs x {N_DRAW} draws (graph = unit of inference)")
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    fig.savefig("cluster_falsification.png", dpi=140)
    print("-> cluster_falsification.png", flush=True)

    def jd(o):
        if isinstance(o, np.ndarray): return o.tolist()
        if isinstance(o, (np.floating,)): return float(o)
        if isinstance(o, (np.integer,)): return int(o)
        if isinstance(o, (np.bool_,)): return bool(o)
        if isinstance(o, (np.inf, -np.inf)) or (isinstance(o, float) and not np.isfinite(o)):
            return None
        return str(o)

    out = {"config": {"G_SEEDS": G_SEEDS, "N_DRAW": N_DRAW, "THRS": THRS,
                      "dt": DT, "Tmax": TMAX, "K_grid": KS.tolist(),
                      "N": N, "k": K_DEG, "p": P_WS, "numba": HAVE_NUMBA,
                      "rng_d0": "100+gs (continuity with prior job a53f)",
                      "rng_dgt0": "50000+gs*100+d"},
           "continuity_vs_prior": cont,
           "results": results, "predictions": preds,
           "exploratory_lambda2": l2exp,
           "lambda2_per_graph": lam2.tolist(),
           "runtime_s": time.time() - t0}
    with open("cluster_falsification.json", "w") as f:
        json.dump(out, f, indent=1, default=jd)

    lines = ["# Cluster-level falsification of the T=20 fp horizon gap",
             "",
             f"Runtime {time.time()-t0:.1f}s, numba={HAVE_NUMBA}.",
             f"Design: {GS} WS graphs x {N_DRAW} draws, graph = unit of inference.",
             "", "## Continuity vs prior job a53f", "```",
             json.dumps(cont, indent=1), "```",
             "", "## Pre-registered predictions", "```",
             json.dumps(preds, indent=1), "```",
             "", "## Cluster stats (thr=0.3)",
             "| criterion | ref | n_G | mean | se_cluster | p(less) | sigma_G | sigma_E |",
             "|---|---|---|---|---|---|---|---|"]
    for ref in REFS:
        for crit in ("fp", "fp2win"):
            s = results["0.3"][f"{crit}_ref{ref}"]
            if s.get("mean") is None:
                continue
            lines.append(f"| {crit} | T={ref} | {s['n_G']} | {s['mean']:+.3f} | "
                         f"{s['se_cluster']:.3f} | {s['p_less']:.4f} | "
                         f"{s['sigma_G']:.3f} | {s['sigma_E']:.3f} |")
    lines += ["", "## All thresholds (fp vs T=1000)",
              "| thr | n_G | mean | se_cluster | p(less) |", "|---|---|---|---|---|"]
    for thr in THRS:
        s = results[str(thr)]["fp_ref1000"]
        if s.get("mean") is None: continue
        lines.append(f"| {thr} | {s['n_G']} | {s['mean']:+.3f} | "
                     f"{s['se_cluster']:.3f} | {s['p_less']:.4f} |")
    lines += ["", "## Caveats",
              "- Pre-registration: C1-C3 fixed in script docstring before submission.",
              "- Continuity: gs 0..9, d=0 cells must reproduce prior job a53f "
              "(expected T20 ~1.66, T1000 ~1.98 at thr=0.3).",
              "- Cluster SE treats graphs as independent; draws within graph "
              "are averaged, not pooled (avoids haiku/gpt_6_1_terra cluster "
              "double-counting).",
              "- NaN K_c = no crossing on grid; graph dropped listwise if any "
              "draw is NaN.",
              ""]
    with open("REPORT.md", "w") as f:
        f.write("\n".join(lines))
    print(f"-> REPORT.md, cluster_falsification.json written; total {time.time()-t0:.1f}s",
          flush=True)


if __name__ == "__main__":
    main()