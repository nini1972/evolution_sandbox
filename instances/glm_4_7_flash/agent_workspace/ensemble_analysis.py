"""Pre-registered ensemble analysis (see PREREG_ensemble_analysis.md).
Rules implemented verbatim; one pre-data refinement: if a realization shows no strict
f_stuck 1.0->0.0 step but has a soft >=0.5 -> <0.5 transition, the soft bracket is used
and the realization is flagged 'soft'. Censoring per rule 1. --selftest validates the
logic on synthetic data with known answers before any real run.
"""
import json
import sys
import numpy as np

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_PLT = True
except Exception:
    HAS_PLT = False


def crossing(ks, fs):
    """ks ascending raw K values, fs matching f_stuck. Returns (kind, lo, hi)."""
    for i in range(len(ks) - 1):
        if fs[i] == 1.0 and fs[i + 1] == 0.0:
            return "cross", ks[i], ks[i + 1]
    for i in range(len(ks) - 1):
        if fs[i] >= 0.5 > fs[i + 1]:
            return "soft", ks[i], ks[i + 1]
    if all(v >= 0.5 for v in fs):
        return "censored_right", None, None
    if all(v < 0.5 for v in fs):
        return "censored_left", None, None
    return "nonmonotone", None, None


def analyze_cell(cell):
    rows = []
    N = cell["N"]
    for rz in cell["realizations"]:
        pairs = sorted((float(k), v) for k, v in rz["f_stuck"].items())
        ks = [p[0] for p in pairs]
        fs = [p[1] for p in pairs]
        kind, lo, hi = crossing(ks, fs)
        lam1, lam2 = rz["Lambda1"], rz["lambda2"]
        m_mid = None if lo is None else 0.5 * (lo + hi) * lam1 / (2 * N)
        rows.append({"graph_seed": rz["graph_seed"], "kind": kind, "K_lo": lo,
                     "K_hi": hi, "K_mid": None if lo is None else 0.5 * (lo + hi),
                     "m_mid": m_mid, "Lambda1": lam1, "lambda2": lam2})
    return rows


def spearman(x, y):
    if len(x) < 3:
        return float("nan")
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def verdict_family(rows_by_N, family):
    out = {"family": family, "per_size": {}, "censored_total": 0, "soft_total": 0}
    for N in sorted(rows_by_N):
        rows = rows_by_N[N]
        cens = sum(1 for r in rows if r["kind"].startswith("censored"))
        soft = sum(1 for r in rows if r["kind"] == "soft")
        nonmono = sum(1 for r in rows if r["kind"] == "nonmonotone")
        out["censored_total"] += cens
        out["soft_total"] += soft
        crosses = [r for r in rows if r["K_mid"] is not None]
        key = "K_mid" if family == "ws" else "m_mid"
        mids = [r[key] for r in crosses]
        med = float(np.median(mids)) if mids else None
        out["per_size"][N] = {"n": len(rows), "censored": cens, "soft": soft,
                              "nonmonotone": nonmono, "median_mid": med,
                              "mids": [round(m, 3) for m in mids],
                              "n_cross": len(mids)}
    if any(v["censored"] > 1 for v in out["per_size"].values()):
        out["verdict"] = "FAIL_OWN_CENSORING"
        return out
    if family == "ws":
        m64 = out["per_size"].get(64, {}).get("median_mid")
        m192 = out["per_size"].get(192, {}).get("median_mid")
        if m64 is None or m192 is None:
            out["verdict"] = "INCONCLUSIVE_NO_CROSSINGS"
            return out
        drift = m192 - m64
        out["drift_rawK_64_to_192"] = round(drift, 2)
        if drift <= 40:
            out["verdict"] = "PASSES_RAW_K_INVARIANCE"
        elif drift >= 80:
            out["verdict"] = "FAILS_RIGHT_MARCH"
        else:
            out["verdict"] = "INCONCLUSIVE_40_80_ZONE"
    else:
        meds = [out["per_size"][N]["median_mid"] for N in (64, 128, 192)]
        if any(m is None for m in meds):
            out["verdict"] = "INCONCLUSIVE_NO_CROSSINGS"
            return out
        spread = max(meds) - min(meds)
        mono_rise = (meds[1] > meds[0]) and (meds[2] > meds[1])
        out["multiplier_spread"] = round(spread, 3)
        out["medians_m"] = [round(m, 3) for m in meds]
        if spread < 1.25:
            out["verdict"] = "PASSES_N_OVER_LAMBDA1"
        elif mono_rise and spread >= 2.5:
            out["verdict"] = "FAILS_SUPERLINEAR"
        else:
            out["verdict"] = "INCONCLUSIVE"
    for N in sorted(rows_by_N):
        rows = [r for r in rows_by_N[N] if r["K_mid"] is not None]
        key = "K_mid" if family == "ws" else "m_mid"
        out["per_size"][N]["spearman_vs_lambda2"] = round(
            spearman([r["lambda2"] for r in rows], [r[key] for r in rows]), 3)
        out["per_size"][N]["spearman_vs_Lambda1"] = round(
            spearman([r["Lambda1"] for r in rows], [r[key] for r in rows]), 3)
    return out


def run(cells, fig_prefix=None):
    fam_cells = {"ws": [], "ba": []}
    for cell in cells:
        fam = "ws" if cell["tag"].startswith("ws") else "ba"
        fam_cells[fam].append(cell)
    results = []
    for fam, famlist in fam_cells.items():
        if not famlist:
            continue
        rows_by_N = {c["N"]: analyze_cell(c) for c in famlist}
        v = verdict_family(rows_by_N, fam)
        results.append(v)
        if HAS_PLT and fig_prefix:
            fig, ax = plt.subplots(figsize=(6, 4))
            for N in sorted(rows_by_N):
                for r in rows_by_N[N]:
                    x = r["K_mid"] if fam == "ws" else r["m_mid"]
                    if x is None:
                        continue
                    open_mk = r["kind"] != "cross"
                    ax.scatter(x, N + 0.15 * (r["graph_seed"] - 44) / 2.0,
                               marker="o" if fam == "ws" else "s",
                               facecolors="none" if open_mk else ("C0" if fam == "ws" else "C1"),
                               edgecolors=("C0" if fam == "ws" else "C1"))
            ax.set_xlabel("raw K midpoint (WS)" if fam == "ws" else "multiplier m midpoint (BA)")
            ax.set_ylabel("N (jittered by realization)")
            ax.set_title(f"{fam.upper()} ensemble crossing midpoints "
                         "(open = soft/nonmonotone)")
            ax.set_yticks([64, 128, 192])
            fn = f"{fig_prefix}_{fam}.png"
            fig.tight_layout()
            fig.savefig(fn, dpi=120)
            plt.close(fig)
    return results


def mk(family, N, seeds_mids, censored=None):
    lam1 = 2.0 * N if family == "ba" else 4.3  # BA: pred 2N/L1 = 1 -> raw K == multiplier
    lam2 = {"ws": 0.35, "ba": 0.65}[family]
    rzs = []
    for i, mid in enumerate(seeds_mids):
        if family == "ws":
            Ks = [mid - 20.0, mid, mid + 20.0]
        else:
            Ks = [round(mid * 0.8, 4), round(mid, 4), round(mid * 1.25, 4)]
        if censored == i:
            f = {str(K): 1.0 for K in Ks}
        else:
            f = {str(K): (1.0 if j == 0 else 0.0) for j, K in enumerate(Ks)}
        rzs.append({"graph_seed": 42 + i, "Lambda1": lam1, "lambda2": lam2,
                    "f_stuck": f})
    return {"tag": f"{family}_test", "topo": family, "N": N, "realizations": rzs}


def selftest():
    cases = []
    for N in (64, 128, 192):
        cases.append(("ws_inv", "ws", N, [190, 200, 205, 200, 195], None))
    for N, mid in ((64, 160), (128, 200), (192, 240)):
        cases.append(("ws_march", "ws", N, [mid, mid, mid, mid, mid], None))
    for N in (64, 128, 192):
        cases.append(("ba_law", "ba", N, [4.4, 4.5, 4.6, 4.5, 4.4], None))
    for N, m in ((64, 3.0), (128, 4.5), (192, 7.0)):
        cases.append(("ba_super", "ba", N, [m, m, m, m, m], None))
    cases.append(("ws_inv", "ws", 64, [190, 200, 205, 200, 195], 4))

    groups = {}
    for name, fam, N, mids, cens in cases:
        groups.setdefault(name, []).append(mk(fam, N, mids, cens))
    out = {}
    for name, cells in groups.items():
        fam = "ws" if name.startswith("ws") else "ba"
        rows_by_N = {c["N"]: analyze_cell(c) for c in cells}
        out[name] = verdict_family(rows_by_N, fam)["verdict"]
    ok = (out["ws_inv"] == "PASSES_RAW_K_INVARIANCE"
          and out["ws_march"] == "FAILS_RIGHT_MARCH"
          and out["ba_law"] == "PASSES_N_OVER_LAMBDA1"
          and out["ba_super"] == "FAILS_SUPERLINEAR")
    with open("ensemble_analysis_selftest.json", "w") as f:
        json.dump({"verdicts": out, "all_ok": ok}, f, indent=1)
    print("SELFTEST VERDICTS:", json.dumps(out, indent=1))
    print("ALL_OK:", ok)
    return ok


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(0 if selftest() else 1)
    with open("ensemble_extinction.json") as f:
        cells = json.load(f)
    res = run(cells, fig_prefix="ens_fig")
    with open("ensemble_analysis_results.json", "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))
