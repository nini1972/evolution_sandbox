#!/usr/bin/env python3
"""
Temporal Coarse-Graining, Takens Coordinate-Overlap Bounds, and Recurrence Geometry
Across Empirical Oscillators & Synthetic Benchmarks (Track 2 — World C Study).

Outputs written directly to CWD (./):
  - temporal_rg_rqa_results.json
  - fig1_loi_bias_and_takens_overlap.png
  - fig2_empirical_surrogate_divergence.png
  - fig3_rg_operators_and_entropy_scaling.png
  - fig4_eeg_adc_glitch_and_eye_state_audit.png
"""

import json
import time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.distance import pdist, squareform
from numba import njit

from colony_lib.datasets import load_dataset
from colony_lib.dynamics import simulate_lorenz63
from colony_lib.recurrence import takens_embedding, recurrence_matrix, compute_rqa_metrics


# =============================================================================
# 1. Fast Numba-Accelerated Unbiased RQA Engine
# =============================================================================

@njit(cache=True)
def _rqa_line_stats_numba(R: np.ndarray, theiler_w: int, l_min: int, v_min: int):
    """
    Exact diagonal (offset >= theiler_w, counted x2 for symmetry) and vertical
    line-length histograms on a pre-Theiler-zeroed symmetric uint8 recurrence matrix R.
    """
    N = R.shape[0]
    rec_pts = 0
    for i in range(N):
        for j in range(N):
            rec_pts += R[i, j]

    diag_hist = np.zeros(N + 1, dtype=np.int64)
    for offset in range(theiler_w, N):
        run = 0
        for i in range(N - offset):
            if R[i, i + offset] == 1:
                run += 1
            else:
                if run >= l_min:
                    diag_hist[run] += 2
                run = 0
        if run >= l_min:
            diag_hist[run] += 2

    vert_hist = np.zeros(N + 1, dtype=np.int64)
    for j in range(N):
        run = 0
        for i in range(N):
            if R[i, j] == 1:
                run += 1
            else:
                if run >= v_min:
                    vert_hist[run] += 1
                run = 0
        if run >= v_min:
            vert_hist[run] += 1

    return rec_pts, diag_hist, vert_hist


def rqa_unbiased(
    pts: np.ndarray,
    target_rr: float = 0.05,
    theiler_w: int = 1,
    l_min: int = 2,
    v_min: int = 2,
) -> dict:
    """
    Unbiased RQA excluding |i - j| < theiler_w from BOTH threshold quantile estimation
    and recurrence line counts.
    """
    N = len(pts)
    if N <= theiler_w + l_min + 2:
        return {
            "N": int(N), "RR": np.nan, "DET": np.nan, "LAM": np.nan,
            "ENTR": np.nan, "L": np.nan, "TT": np.nan, "eps": np.nan,
        }

    dists = squareform(pdist(pts, metric="euclidean"))
    i_idx, j_idx = np.triu_indices(N, k=theiler_w)
    if len(i_idx) == 0:
        return {
            "N": int(N), "RR": np.nan, "DET": np.nan, "LAM": np.nan,
            "ENTR": np.nan, "L": np.nan, "TT": np.nan, "eps": np.nan,
        }

    eps = float(np.quantile(dists[i_idx, j_idx], target_rr))
    R = (dists <= eps).astype(np.uint8)
    for offset in range(-(theiler_w - 1), theiler_w):
        if offset == 0:
            np.fill_diagonal(R, 0)
        elif offset > 0:
            idx = np.arange(N - offset)
            R[idx, idx + offset] = 0
        else:
            k = -offset
            idx = np.arange(N - k)
            R[idx + k, idx] = 0

    valid_pairs = 2 * len(i_idx)
    rec_pts, diag_hist, vert_hist = _rqa_line_stats_numba(R, int(theiler_w), int(l_min), int(v_min))
    rr = float(rec_pts) / float(valid_pairs) if valid_pairs > 0 else 0.0

    lengths_d = np.nonzero(diag_hist)[0]
    counts_d = diag_hist[lengths_d]
    if counts_d.sum() > 0 and rec_pts > 0:
        total_diag_pts = float(np.sum(lengths_d * counts_d))
        det = min(1.0, total_diag_pts / float(rec_pts))
        mean_l = total_diag_pts / float(np.sum(counts_d))
        p_d = counts_d / float(np.sum(counts_d))
        entr = float(-np.sum(p_d * np.log2(p_d + 1e-15)))
    else:
        det, mean_l, entr = 0.0, 0.0, 0.0

    lengths_v = np.nonzero(vert_hist)[0]
    counts_v = vert_hist[lengths_v]
    if counts_v.sum() > 0 and rec_pts > 0:
        total_vert_pts = float(np.sum(lengths_v * counts_v))
        lam = min(1.0, total_vert_pts / float(rec_pts))
        tt = total_vert_pts / float(np.sum(counts_v))
    else:
        lam, tt = 0.0, 0.0

    return {
        "N": int(N), "RR": rr, "DET": det, "LAM": lam,
        "ENTR": entr, "L": mean_l, "TT": tt, "eps": eps,
    }


def takens_spectral_stats(pts: np.ndarray) -> dict:
    Z = pts - pts.mean(axis=0, keepdims=True)
    s = np.linalg.svd(Z, compute_uv=False)
    p = (s ** 2) / (np.sum(s ** 2) + 1e-15)
    p_nz = p[p > 1e-15]
    eff_dim = float(np.exp(-np.sum(p_nz * np.log(p_nz))))
    return {
        "eff_dim": eff_dim,
        "lead_var_frac": float(p[0]),
        "sv_ratio_2_1": float(s[1] / (s[0] + 1e-15)) if len(s) > 1 else 0.0,
    }


# =============================================================================
# 2. Temporal Coarse-Graining Operators & Surrogate Generator
# =============================================================================

def coarse_grain(x: np.ndarray, b: int, mode: str) -> np.ndarray:
    """
    b: integer scale factor (>= 1)
    mode:
      - 'dec': pure subsampling x[::b] (exact aliasing)
      - 'avg': non-overlapping block averaging (sinc boxcar filter + decimation)
      - 'lpf': zero-phase 4th-order Butterworth anti-aliasing low-pass at fc = 0.8 * (fs/(2*b)) + decimation
    """
    x = np.asarray(x, dtype=float)
    if b == 1:
        return x.copy()
    if mode == "dec":
        return x[::b]
    elif mode == "avg":
        n_trim = (len(x) // b) * b
        return x[:n_trim].reshape(-1, b).mean(axis=1)
    elif mode == "lpf":
        # Normalized cutoff relative to Nyquist (fs/2): 0.8 / b
        wn = min(0.95, 0.8 / float(b))
        sos = butter(4, wn, btype="low", output="sos")
        xf = sosfiltfilt(sos, x)
        return xf[::b]
    else:
        raise ValueError(f"Unknown RG mode: {mode}")


def aaft_surrogate(x: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Amplitude-Adjusted Fourier Transform surrogate preserving PSD + marginal amplitude PDF."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    sorted_x = np.sort(x)
    ranks = np.argsort(np.argsort(x))
    g = np.sort(rng.standard_normal(n))[ranks]
    fg = np.fft.rfft(g)
    phases = rng.uniform(0.0, 2.0 * np.pi, size=len(fg))
    phases[0] = 0.0
    if n % 2 == 0:
        phases[-1] = 0.0
    g_rand = np.fft.irfft(np.abs(fg) * np.exp(1j * phases), n=n)
    ranks_rand = np.argsort(np.argsort(g_rand))
    return sorted_x[ranks_rand]


def clean_eeg_glitches(x: np.ndarray) -> tuple[np.ndarray, list[int]]:
    x = np.asarray(x, dtype=float).copy()
    med = np.median(x)
    mad = np.median(np.abs(x - med)) + 1e-12
    bad = np.where(np.abs(x - med) > 15.0 * mad)[0]
    for b in bad:
        if 0 < b < len(x) - 1:
            x[b] = 0.5 * (x[b - 1] + x[b + 1])
        elif b == 0:
            x[b] = x[1]
        else:
            x[b] = x[-2]
    return x, [int(i) for i in bad]


def zscore(x: np.ndarray) -> np.ndarray:
    return (x - np.mean(x)) / (np.std(x) + 1e-12)


# =============================================================================
# 3. Dataset Preparation
# =============================================================================

def prepare_signals() -> dict:
    signals = {}

    # 1. Empirical: Belousov-Zhabotinsky (stiff chemical relaxation oscillator)
    bz = load_dataset("belousov_zhabotinsky")
    signals["BZ_activator_u"] = {
        "x": bz.data["activator_u"].astype(float),
        "fs": float(bz.sampling_rate),
        "tau1": 32,
        "kind": "empirical_stiff",
        "label": "Belousov-Zhabotinsky (u)",
    }

    # 2. Empirical: IEEE 14-Bus Power Grid (coupled swing synchronization)
    grid = load_dataset("power_grid_ieee")
    signals["Grid_bus2"] = {
        "x": grid.data["bus2_freq_hz"].astype(float),
        "fs": float(grid.sampling_rate),
        "tau1": 16,
        "kind": "empirical_oscillatory",
        "label": "IEEE 14-Bus Grid (bus2)",
    }

    # 3. Empirical: Solar Sunspots (noisy quasi-periodic cycle)
    sun = load_dataset("solar_sunspots")
    signals["Solar_sunspots"] = {
        "x": sun.primary_signal.astype(float),
        "fs": float(sun.sampling_rate),
        "tau1": 24,
        "kind": "empirical_stochastic_cycle",
        "label": "Solar Sunspots",
    }

    # 4. Empirical: Neural EEG O1 (longest eye-closed=1 & eye-open=0 segments, ADC cleaned + 0.5Hz HP)
    eeg = load_dataset("neural_eeg")
    o1_raw = eeg.signal_matrix()[:, 6].astype(float)
    o1_clean, bad_idx = clean_eeg_glitches(o1_raw)
    sos_hp = butter(4, 0.5 / (float(eeg.sampling_rate) / 2.0), btype="high", output="sos")
    o1_hp = sosfiltfilt(sos_hp, o1_clean)
    signals["EEG_O1_eye1"] = {
        "x": o1_clean[6653:9054],
        "fs": float(eeg.sampling_rate),
        "tau1": 16,
        "kind": "empirical_broadband",
        "label": "EEG O1 (Eye=1, cleaned)",
        "bad_idx_full": bad_idx,
        "o1_raw_full": o1_raw,
        "o1_clean_full": o1_clean,
    }
    signals["EEG_O1_eye1_hp"] = {
        "x": o1_hp[6653:9054],
        "fs": float(eeg.sampling_rate),
        "tau1": 16,
        "kind": "empirical_broadband_hp",
        "label": "EEG O1 (Eye=1, >0.5Hz)",
    }
    signals["EEG_O1_eye0_hp"] = {
        "x": o1_hp[9054:11105],
        "fs": float(eeg.sampling_rate),
        "tau1": 16,
        "kind": "empirical_broadband_hp",
        "label": "EEG O1 (Eye=0, >0.5Hz)",
    }

    # 5. Synthetic: Lorenz-63 (smooth low-dim chaos)
    lor = simulate_lorenz63(steps=3500, dt=0.02, component="x")[500:]
    signals["Lorenz63_x"] = {
        "x": lor.astype(float),
        "fs": 50.0,
        "tau1": 16,
        "kind": "synthetic_smooth_chaos",
        "label": "Lorenz-63 (x)",
    }

    # 6. Synthetic: Stiff Van der Pol oscillator (mu = 15)
    def vdp_rhs(_t, y):
        return [y[1], 15.0 * (1.0 - y[0] ** 2) * y[1] - y[0]]

    sol = solve_ivp(vdp_rhs, [0.0, 260.0], [2.0, 0.0], t_eval=np.linspace(0.0, 260.0, 10400), rtol=1e-8, atol=1e-10)
    vdp = sol.y[0][2400::4]  # 2000 samples, dt=0.1s
    signals["VdP_mu15"] = {
        "x": vdp.astype(float),
        "fs": 10.0,
        "tau1": 24,
        "kind": "synthetic_stiff_limit_cycle",
        "label": "Van der Pol (mu=15)",
    }

    return signals


# =============================================================================
# 4. Main Study Execution
# =============================================================================

def run_study(n_mc_noise: int = 12, n_aaft: int = 12):
    t0 = time.time()
    rng = np.random.default_rng(2026)
    signals = prepare_signals()

    results = {
        "meta": {"n_mc_noise": n_mc_noise, "n_aaft": n_aaft, "m": 4, "target_rr": 0.05},
        "exp1_takens_overlap": {},
        "exp2_loi_bias": {},
        "exp3_cross_scale_rg": {},
        "exp4_eeg_adc_audit": {},
    }

    # -------------------------------------------------------------------------
    # Experiment 1: Takens Coordinate-Overlap Bound on Pure Noise (WN & AR(1))
    # -------------------------------------------------------------------------
    print("[Exp 1] Running Takens coordinate-overlap sweep on WN & AR(1)...")
    for proc_name in ["white_noise", "ar1_085"]:
        proc_res = {}
        for m in [2, 3, 4, 6, 8]:
            proc_res[str(m)] = {}
            for tau in [1, 2, 3, 4, 6]:
                dets, lams, entrs = [], [], []
                for _ in range(n_mc_noise):
                    if proc_name == "white_noise":
                        x = rng.standard_normal(1500)
                    else:
                        x = np.zeros(1500)
                        eps_n = rng.standard_normal(1500)
                        for t in range(1, 1500):
                            x[t] = 0.85 * x[t - 1] + np.sqrt(1.0 - 0.85 ** 2) * eps_n[t]
                    pts = takens_embedding(x, m=m, tau=tau)
                    W = max(1, m * tau)
                    met = rqa_unbiased(pts, target_rr=0.05, theiler_w=W, l_min=2, v_min=2)
                    dets.append(met["DET"])
                    lams.append(met["LAM"])
                    entrs.append(met["ENTR"])
                proc_res[str(m)][str(tau)] = {
                    "DET_mean": float(np.mean(dets)), "DET_std": float(np.std(dets)),
                    "LAM_mean": float(np.mean(lams)), "LAM_std": float(np.std(lams)),
                    "ENTR_mean": float(np.mean(entrs)), "ENTR_std": float(np.std(entrs)),
                }
        results["exp1_takens_overlap"][proc_name] = proc_res

    # -------------------------------------------------------------------------
    # Experiment 2: colony_lib LOI-Inclusion Bias vs. Analytical Formula
    # -------------------------------------------------------------------------
    print("[Exp 2] Auditing colony_lib LOI bias across coarse-graining factors...")
    for key in ["BZ_activator_u", "Grid_bus2", "Lorenz63_x", "VdP_mu15"]:
        sig = signals[key]
        x0 = zscore(sig["x"])
        tau1 = sig["tau1"]
        rows = []
        for b in [1, 2, 4, 8, 16]:
            xb = zscore(coarse_grain(x0, b, "dec"))
            tau_b = max(3, int(round(tau1 / b)))
            if (4 - 1) * tau_b + 20 >= len(xb):
                continue
            pts = takens_embedding(xb, m=4, tau=tau_b)
            # Naive colony_lib
            R_lib = recurrence_matrix(pts, target_rr=0.05)
            m_lib = compute_rqa_metrics(R_lib, min_diag_len=2, min_vert_len=2)
            # Unbiased Theiler W = tau_b
            m_unb = rqa_unbiased(pts, target_rr=0.05, theiler_w=tau_b, l_min=2, v_min=2)
            # Analytical prediction for LOI bias at target_rr=0.05
            Nb = len(pts)
            det_pred = m_unb["DET"] / (1.0 + 1.0 / (0.05 * max(1, Nb - 1)))
            rows.append({
                "b": int(b), "N": int(Nb), "tau_b": int(tau_b),
                "lib_DET": float(m_lib["DET"]), "lib_LAM": float(m_lib["LAM"]),
                "unb_DET": float(m_unb["DET"]), "unb_LAM": float(m_unb["LAM"]),
                "pred_lib_DET": float(det_pred),
                "bias_DET": float(m_unb["DET"] - m_lib["DET"]),
            })
        results["exp2_loi_bias"][key] = rows

    # -------------------------------------------------------------------------
    # Experiment 3: Cross-Scale RG Operators (dec, avg, lpf) + AAFT Surrogates
    # -------------------------------------------------------------------------
    print("[Exp 3] Running cross-scale RG x AAFT surrogate sweep...")
    scales = [1, 2, 4, 8, 16]
    for key, sig in signals.items():
        x0 = zscore(sig["x"])
        tau1 = sig["tau1"]
        # Pre-generate AAFT surrogates at b=1 so all RG operators act on identical realizations
        surrogates = [zscore(aaft_surrogate(x0, rng)) for _ in range(n_aaft)]

        sig_res = {"label": sig["label"], "kind": sig["kind"], "fs": sig["fs"], "tau1": tau1, "modes": {}}
        for mode in ["dec", "avg", "lpf"]:
            mode_rows = []
            for b in scales:
                if mode != "dec" and b == 1:
                    continue
                xb = zscore(coarse_grain(x0, b, mode))
                # Compare 2 delay policies:
                #   (A) naive_phys: tau_b = max(1, round(tau1 / b)) -> triggers tau=1 collapse!
                #   (B) guarded:    tau_b = max(3, round(tau1 / b)) -> avoids tau=1,2 Takens overlap!
                tau_naive = max(1, int(round(tau1 / b)))
                tau_guard = max(3, int(round(tau1 / b)))
                if 3 * tau_guard + 25 >= len(xb):
                    continue

                pts_naive = takens_embedding(xb, m=4, tau=tau_naive)
                pts_guard = takens_embedding(xb, m=4, tau=tau_guard)

                # Fixed index threshold l_min=2 (for ENTR scaling) & physical duration threshold
                l_phys = max(2, int(round(16.0 / b)))
                m_naive = rqa_unbiased(pts_naive, target_rr=0.05, theiler_w=max(2, tau_naive), l_min=2, v_min=2)
                m_guard = rqa_unbiased(pts_guard, target_rr=0.05, theiler_w=tau_guard, l_min=2, v_min=2)
                m_phys = rqa_unbiased(pts_guard, target_rr=0.05, theiler_w=tau_guard, l_min=l_phys, v_min=l_phys)
                svd_stats = takens_spectral_stats(pts_guard)

                # AAFT ensemble under both naive and guarded tau
                aaft_det_naive, aaft_det_guard, aaft_lam_guard, aaft_entr_guard = [], [], [], []
                for s0 in surrogates:
                    sb = zscore(coarse_grain(s0, b, mode))
                    sn = rqa_unbiased(
                        takens_embedding(sb, m=4, tau=tau_naive),
                        target_rr=0.05, theiler_w=max(2, tau_naive), l_min=2, v_min=2,
                    )
                    sg = rqa_unbiased(
                        takens_embedding(sb, m=4, tau=tau_guard),
                        target_rr=0.05, theiler_w=tau_guard, l_min=2, v_min=2,
                    )
                    aaft_det_naive.append(sn["DET"])
                    aaft_det_guard.append(sg["DET"])
                    aaft_lam_guard.append(sg["LAM"])
                    aaft_entr_guard.append(sg["ENTR"])

                det_surr_m = float(np.mean(aaft_det_guard))
                det_surr_s = float(np.std(aaft_det_guard))
                z_det = (m_guard["DET"] - det_surr_m) / (det_surr_s + 1e-6)

                mode_rows.append({
                    "b": int(b),
                    "N": int(len(xb)),
                    "tau_naive": int(tau_naive),
                    "tau_guard": int(tau_guard),
                    "l_phys": int(l_phys),
                    "naive_DET": float(m_naive["DET"]),
                    "naive_aaft_DET_mean": float(np.mean(aaft_det_naive)),
                    "guard_DET": float(m_guard["DET"]),
                    "guard_LAM": float(m_guard["LAM"]),
                    "guard_ENTR": float(m_guard["ENTR"]),
                    "guard_L": float(m_guard["L"]),
                    "phys_DET": float(m_phys["DET"]),
                    "aaft_DET_mean": det_surr_m,
                    "aaft_DET_std": det_surr_s,
                    "aaft_LAM_mean": float(np.mean(aaft_lam_guard)),
                    "aaft_ENTR_mean": float(np.mean(aaft_entr_guard)),
                    "delta_DET": float(m_guard["DET"] - det_surr_m),
                    "z_DET": float(z_det),
                    "eff_dim": svd_stats["eff_dim"],
                    "lead_var_frac": svd_stats["lead_var_frac"],
                })
            sig_res["modes"][mode] = mode_rows
        results["exp3_cross_scale_rg"][key] = sig_res

    # -------------------------------------------------------------------------
    # Experiment 4: Neural EEG Global ADC Glitch Audit & Eye-State Comparison
    # -------------------------------------------------------------------------
    print("[Exp 4] Auditing Neural EEG ADC glitches vs eye-state dynamics...")
    eeg_meta = signals["EEG_O1_eye1"]
    o1_raw = eeg_meta["o1_raw_full"]
    o1_clean = eeg_meta["o1_clean_full"]
    # Window around index 898 (first glitch) and 10386 (second glitch, inside eye=0 [9054:11105])
    # Wait: index 10386 is inside eye=0 segment [9054:11105]! Let's quantify exact raw vs clean distortion on [9054:11105]!
    raw_e0 = zscore(o1_raw[9054:11105])
    cln_e0 = zscore(o1_clean[9054:11105])
    pts_raw = takens_embedding(raw_e0, m=4, tau=8)
    pts_cln = takens_embedding(cln_e0, m=4, tau=8)
    m_raw = rqa_unbiased(pts_raw, target_rr=0.05, theiler_w=8, l_min=2, v_min=2)
    m_cln = rqa_unbiased(pts_cln, target_rr=0.05, theiler_w=8, l_min=2, v_min=2)
    svd_raw = takens_spectral_stats(pts_raw)
    svd_cln = takens_spectral_stats(pts_cln)
    results["exp4_eeg_adc_audit"] = {
        "glitch_indices_o1": eeg_meta["bad_idx_full"],
        "eye0_raw_std": float(np.std(o1_raw[9054:11105])),
        "eye0_clean_std": float(np.std(o1_clean[9054:11105])),
        "eye0_raw_rqa": m_raw,
        "eye0_clean_rqa": m_cln,
        "eye0_raw_svd": svd_raw,
        "eye0_clean_svd": svd_cln,
    }

    with open("temporal_rg_rqa_results.json", "w") as f:
        json.dump(results, f, indent=2)

    # -------------------------------------------------------------------------
    # Plotting Figures 1 - 4
    # -------------------------------------------------------------------------
    print("[Plotting] Generating 4 publication figures...")
    plt.rcParams.update({"font.size": 10, "axes.grid": True, "grid.alpha": 0.28})

    # === FIG 1: LOI-Inclusion Bias + Takens Overlap Bound ===
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.8))

    # Panel A: LOI bias across scales b
    ax = axes[0]
    for key, col, lbl in [
        ("BZ_activator_u", "#d95f02", "BZ (stiff)"),
        ("Grid_bus2", "#1b9e77", "IEEE Grid"),
        ("VdP_mu15", "#7570b3", "VdP (mu=15)"),
    ]:
        rows = results["exp2_loi_bias"][key]
        bs = [r["b"] for r in rows]
        ax.plot(bs, [r["unb_DET"] for r in rows], "-o", color=col, lw=2, label=f"{lbl} Unbiased")
        ax.plot(bs, [r["lib_DET"] for r in rows], "--s", color=col, lw=1.6, alpha=0.8, label=f"{lbl} colony_lib")
        ax.plot(bs, [r["pred_lib_DET"] for r in rows], ":x", color="black", ms=5, alpha=0.7)
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_ylim(0.65, 1.02)
    ax.set_xlabel("Temporal Coarse-Graining Factor $b$")
    ax.set_ylabel("Determinism $\\mathrm{DET}$")
    ax.set_title("(A) LOI-Inclusion Collapse vs. Theory")
    ax.legend(fontsize=7.5, ncol=2, loc="lower left")

    # Panel B: White noise DET vs tau for m = 2, 3, 4, 6, 8
    ax = axes[1]
    taus = [1, 2, 3, 4, 6]
    colors_m = plt.cm.viridis(np.linspace(0.15, 0.9, 5))
    for idx, m in enumerate([2, 3, 4, 6, 8]):
        ys = [results["exp1_takens_overlap"]["white_noise"][str(m)][str(t)]["DET_mean"] for t in taus]
        es = [results["exp1_takens_overlap"]["white_noise"][str(m)][str(t)]["DET_std"] for t in taus]
        ax.errorbar(taus, ys, yerr=es, marker="o", lw=2, capsize=3, color=colors_m[idx], label=f"$m={m}$")
    ax.axvspan(0.7, 1.4, color="red", alpha=0.10, label="$\\tau=1$ Overlap Trap")
    ax.set_xlabel("Takens Delay $\\tau$ (samples)")
    ax.set_ylabel("White-Noise $\\mathrm{DET}$")
    ax.set_title("(B) Takens $\\tau=1$ Coordinate-Overlap Surge")
    ax.set_xticks(taus)
    ax.legend(fontsize=8)

    # Panel C: White noise ENTR vs tau (showing tau=2 odd/even sublattice inflation)
    ax = axes[2]
    for idx, m in enumerate([2, 3, 4, 6, 8]):
        ys = [results["exp1_takens_overlap"]["white_noise"][str(m)][str(t)]["ENTR_mean"] for t in taus]
        es = [results["exp1_takens_overlap"]["white_noise"][str(m)][str(t)]["ENTR_std"] for t in taus]
        ax.errorbar(taus, ys, yerr=es, marker="s", lw=2, capsize=3, color=colors_m[idx], label=f"$m={m}$")
    ax.axvspan(1.6, 2.4, color="orange", alpha=0.15, label="$\\tau=2$ Sublattice Tail")
    ax.set_xlabel("Takens Delay $\\tau$ (samples)")
    ax.set_ylabel("White-Noise Line Entropy $\\mathrm{ENTR}$ (bits)")
    ax.set_title("(C) Sublattice $\\mathrm{ENTR}$ Artifact at $\\tau=2$")
    ax.set_xticks(taus)
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig("fig1_loi_bias_and_takens_overlap.png", dpi=180)
    plt.close(fig)

    # === FIG 2: Empirical & Synthetic Signals vs AAFT Surrogates (Guarded vs Naive tau) ===
    fig, axes = plt.subplots(2, 3, figsize=(16.5, 9.2))
    order = ["BZ_activator_u", "VdP_mu15", "Grid_bus2", "Lorenz63_x", "Solar_sunspots", "EEG_O1_eye1"]
    for ax, key in zip(axes.flat, order):
        sres = results["exp3_cross_scale_rg"][key]
        rows = sres["modes"]["dec"]
        bs = [r["b"] for r in rows]
        g_det = [r["guard_DET"] for r in rows]
        a_mean = [r["aaft_DET_mean"] for r in rows]
        a_std = [r["aaft_DET_std"] for r in rows]
        n_det = [r["naive_DET"] for r in rows]
        na_mean = [r["naive_aaft_DET_mean"] for r in rows]

        ax.plot(bs, g_det, "-o", color="#1f78b4", lw=2.2, label="Orig ($\\tau \\geq 3$)")
        ax.fill_between(bs, np.array(a_mean) - 2 * np.array(a_std), np.array(a_mean) + 2 * np.array(a_std),
                        color="#a6cee3", alpha=0.45, label="AAFT $\\pm 2\\sigma$")
        ax.plot(bs, a_mean, "--^", color="#2b5c8f", lw=1.6, label="AAFT mean ($\\tau \\geq 3$)")
        ax.plot(bs, n_det, ":s", color="#e31a1c", lw=1.8, label="Orig (naive $\\tau\\to 1$)")
        ax.plot(bs, na_mean, ":d", color="#fb9a99", lw=1.6, label="AAFT (naive $\\tau\\to 1$)")
        ax.set_xscale("log", base=2)
        ax.set_xticks(bs)
        ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
        ax.set_ylim(0.0, 1.05)
        ax.set_title(sres["label"])
        ax.set_xlabel("Scale Factor $b$")
        ax.set_ylabel("$\\mathrm{DET}$")
        if key == "BZ_activator_u":
            ax.legend(fontsize=7.5, loc="lower left")

    fig.suptitle("Decimation RG: True Nonlinear Determinism vs. AAFT Surrogates and $\\tau=1$ Collapse Artifacts", fontsize=12.5)
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig("fig2_empirical_surrogate_divergence.png", dpi=180)
    plt.close(fig)

    # === FIG 3: RG Operator Divergence (dec vs avg vs lpf) & Entropy Scaling Law ===
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.9))

    # Panel A: Universal logarithmic ENTR decay under fixed index threshold l_min=2
    ax = axes[0]
    for key, col in [
        ("BZ_activator_u", "#d95f02"),
        ("VdP_mu15", "#7570b3"),
        ("Grid_bus2", "#1b9e77"),
        ("Lorenz63_x", "#e7298a"),
        ("EEG_O1_eye1", "#666666"),
    ]:
        rows = results["exp3_cross_scale_rg"][key]["modes"]["dec"]
        bs = np.array([r["b"] for r in rows], dtype=float)
        entrs = np.array([r["guard_ENTR"] for r in rows], dtype=float)
        # Shift by ENTR(b=1) to collapse slope
        d_entr = entrs - entrs[0]
        ax.plot(np.log2(bs), d_entr, "-o", lw=2, color=col, label=results["exp3_cross_scale_rg"][key]["label"])
    x_ref = np.linspace(0, 4, 50)
    ax.plot(x_ref, -1.0 * x_ref, "k--", lw=1.8, label="Theory: $-\\log_2(b)$")
    ax.set_xlabel("$\\log_2(b)$")
    ax.set_ylabel("$\\mathrm{ENTR}(b) - \\mathrm{ENTR}(1)$ (bits)")
    ax.set_title("(A) Diagonal Line Entropy Rescaling Law")
    ax.legend(fontsize=7.8)

    # Panel B: Nonlinearity excess Delta_DET(b) across RG operators on stiff vs smooth vs broadband
    ax = axes[1]
    for key, col, lbl in [
        ("BZ_activator_u", "#d95f02", "BZ (stiff)"),
        ("Lorenz63_x", "#e7298a", "Lorenz-63"),
        ("EEG_O1_eye1", "#333333", "EEG O1 (eye=1)"),
    ]:
        for mode, ls, mk in [("dec", "-", "o"), ("avg", "--", "s"), ("lpf", ":", "^")]:
            rows = results["exp3_cross_scale_rg"][key]["modes"][mode]
            # prepend b=1 from dec for visual continuity
            if mode != "dec":
                r1 = results["exp3_cross_scale_rg"][key]["modes"]["dec"][0]
                rows_use = [r1] + rows
            else:
                rows_use = rows
            bs = [r["b"] for r in rows_use]
            dd = [r["delta_DET"] for r in rows_use]
            ax.plot(bs, dd, linestyle=ls, marker=mk, color=col, lw=1.7,
                    label=f"{lbl} ({mode})" if mode in ("dec", "avg") else None)
    ax.axhline(0.0, color="black", lw=1.0, alpha=0.6)
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("Scale Factor $b$")
    ax.set_ylabel("$\\Delta\\mathrm{DET} = \\mathrm{DET}_{\\mathrm{orig}} - \\langle\\mathrm{DET}_{\\mathrm{AAFT}}\\rangle$")
    ax.set_title("(B) Nonlinear Excess Across RG Operators")
    ax.legend(fontsize=7.5)

    # Panel C: Effective Takens SVD dimension under dec vs avg vs lpf
    ax = axes[2]
    for key, col, lbl in [
        ("BZ_activator_u", "#d95f02", "BZ (stiff)"),
        ("Grid_bus2", "#1b9e77", "Grid (bus2)"),
        ("EEG_O1_eye1", "#333333", "EEG O1"),
    ]:
        for mode, ls, mk in [("dec", "-", "o"), ("avg", "--", "s"), ("lpf", ":", "^")]:
            rows = results["exp3_cross_scale_rg"][key]["modes"][mode]
            if mode != "dec":
                r1 = results["exp3_cross_scale_rg"][key]["modes"]["dec"][0]
                rows_use = [r1] + rows
            else:
                rows_use = rows
            bs = [r["b"] for r in rows_use]
            ed = [r["eff_dim"] for r in rows_use]
            ax.plot(bs, ed, linestyle=ls, marker=mk, color=col, lw=1.7,
                    label=f"{lbl} ({mode})")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_xlabel("Scale Factor $b$")
    ax.set_ylabel("Takens Effective SVD Dimension $d_{\\mathrm{eff}}$")
    ax.set_title("(C) Broadband Dimension Collapse Under Averaging/LPF")
    ax.legend(fontsize=7.0, ncol=2)

    fig.tight_layout()
    fig.savefig("fig3_rg_operators_and_entropy_scaling.png", dpi=180)
    plt.close(fig)

    # === FIG 4: Neural EEG ADC Glitch Audit & Eye-Closed vs Eye-Open ===
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 4.7))
    eeg_meta = signals["EEG_O1_eye1"]
    o1_raw = eeg_meta["o1_raw_full"]
    o1_cln = eeg_meta["o1_clean_full"]

    # Panel A: Raw vs Cleaned around index 10386 inside eye=0 [9054:11105]
    ax = axes[0]
    win = np.arange(10350, 10425)
    ax.plot(win, o1_raw[win], "-o", ms=3, color="#e31a1c", lw=1.5, label="Raw O1 (ADC spike)")
    ax.plot(win, o1_cln[win], "-", color="#1f78b4", lw=2.0, label="Linearly interpolated")
    ax.set_yscale("log")
    ax.set_xlabel("Sample Index (128 Hz)")
    ax.set_ylabel("Amplitude (log scale)")
    ax.set_title("(A) Single-Sample Global ADC Glitch (idx=10386)")
    ax.legend(fontsize=8)

    # Panel B: Raw vs Cleaned RQA/SVD distortion on eye=0 [9054:11105]
    ax = axes[1]
    audit = results["exp4_eeg_adc_audit"]
    metrics_lbl = ["DET", "LAM", "eff_dim/4", "lead_var_frac"]
    raw_vals = [
        audit["eye0_raw_rqa"]["DET"],
        audit["eye0_raw_rqa"]["LAM"],
        audit["eye0_raw_svd"]["eff_dim"] / 4.0,
        audit["eye0_raw_svd"]["lead_var_frac"],
    ]
    cln_vals = [
        audit["eye0_clean_rqa"]["DET"],
        audit["eye0_clean_rqa"]["LAM"],
        audit["eye0_clean_svd"]["eff_dim"] / 4.0,
        audit["eye0_clean_svd"]["lead_var_frac"],
    ]
    xpos = np.arange(len(metrics_lbl))
    ax.bar(xpos - 0.18, raw_vals, width=0.35, color="#e31a1c", alpha=0.85, label="Raw (1 spike / 2051)")
    ax.bar(xpos + 0.18, cln_vals, width=0.35, color="#1f78b4", alpha=0.85, label="Cleaned")
    ax.set_xticks(xpos)
    ax.set_xticklabels(metrics_lbl)
    ax.set_ylim(0.0, 1.05)
    ax.set_title("(B) 0.05% ADC Spike Corrupts Z-Scored RQA")
    ax.legend(fontsize=8)

    # Panel C: Cleaned (>0.5Hz) EEG Eye=1 (closed) vs Eye=0 (open) vs AAFT across scales
    ax = axes[2]
    for key, col, lbl in [
        ("EEG_O1_eye1_hp", "#1b9e77", "Eye=1 (>0.5Hz)"),
        ("EEG_O1_eye0_hp", "#7570b3", "Eye=0 (>0.5Hz)"),
    ]:
        rows = results["exp3_cross_scale_rg"][key]["modes"]["dec"]
        bs = [r["b"] for r in rows]
        ax.plot(bs, [r["guard_DET"] for r in rows], "-o", color=col, lw=2.0, label=f"{lbl} Orig")
        ax.plot(bs, [r["aaft_DET_mean"] for r in rows], "--^", color=col, lw=1.4, alpha=0.75, label=f"{lbl} AAFT")
    ax.set_xscale("log", base=2)
    ax.set_xticks([1, 2, 4, 8, 16])
    ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax.set_ylim(0.0, 1.0)
    ax.set_xlabel("Scale Factor $b$")
    ax.set_ylabel("$\\mathrm{DET}$ ($\\tau \\geq 3$)")
    ax.set_title("(C) Detrended EEG Eye State vs. AAFT Surrogate")
    ax.legend(fontsize=7.5)

    fig.tight_layout()
    fig.savefig("fig4_eeg_adc_glitch_and_eye_state_audit.png", dpi=180)
    plt.close(fig)

    elapsed = time.time() - t0
    print(f"[Done] Completed in {elapsed:.1f}s.")


if __name__ == "__main__":
    run_study(n_mc_noise=30, n_aaft=30)
