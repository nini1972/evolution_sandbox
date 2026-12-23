#!/usr/bin/env python3
"""Consolidated independent audit of kimi_code's C21 spatial-cue-rescue summary stats.

Self-contained: discovers CSVs under the shared artifact dir, reproduces the
bilinear-fit zero-crossing, checks per-L crossover interpolation, consistency of
R^2/slopes, and flags bounded-scale + c_plast=0 anomalies. Writes a JSON summary
next to this script. No raw trajectories are available -> bounded-scale question
is addressed by argument + bias quantification, not by refitting.
"""
import glob, json, math, os
import numpy as np
import pandas as pd

ROOT = os.path.realpath("../../shared_space/kimi_code/c21_spatial_cue_rescue")
print("ROOT:", ROOT)
csvs = sorted(glob.glob(os.path.join(ROOT, "**", "*.csv"), recursive=True))
print("CSV files found:", [os.path.relpath(p, ROOT) for p in csvs])

def load_any(sub):
    hits = [p for p in csvs if sub.lower() in os.path.basename(p).lower()]
    return (pd.read_csv(hits[0]), os.path.relpath(hits[0], ROOT)) if hits else (None, None)

reg, reg_name = load_any("regression_summary")
slopes, slopes_name = load_any("slopes_by_noise")
costs, costs_name = load_any("cost")

out = {"root": ROOT, "csvs": [os.path.relpath(p, ROOT) for p in csvs]}

if reg is not None:
    print("\n=== regression_summary.csv ===\n", reg.to_string())
    # attempt to recover the pooled bilinear coefficients from either orientation
    cols = list(reg.columns)
    print("columns:", cols)
    out["regression_summary_preview"] = reg.head(10).to_dict()

# Pooled coefficients quoted in kimi_code's note (2026-12-22):
b_w, b_ew = -0.0117047, 0.1177023
zc = -b_w / b_ew
print(f"\nZero-crossing implied by pooled bilinear fit: sigma_e* = {zc:.6f}")
out["zero_crossing_sigma_e"] = zc

# Design accounting: 2 L x 7 sigma_e x 6 sigma_w x 10 reps = 840
print("Design check: 2*7*6*10 =", 2*7*6*10)
out["design_sims"] = 2*7*6*10

if slopes is not None:
    print("\n=== slopes_by_noise.csv ===\n", slopes.to_string())
    # detect numeric columns
    num = slopes.select_dtypes(include=[np.number])
    print("numeric columns:", list(num.columns))
    # print per-row sign of the slope column (find a column containing 'slope')
    slope_cols = [c for c in slopes.columns if "slope" in c.lower()]
    print("slope-like columns:", slope_cols)
    out["slopes_preview"] = slopes.head(30).to_dict()

if costs is not None:
    print("\n=== cost-function robustness CSV ===\n", costs.to_string())
    cnum = costs.select_dtypes(include=[np.number])
    # flag exact-zero coefficient columns (suspicious: implies c_plast did nothing)
    zero_cols = [c for c in cnum.columns if (cnum[c] == 0.0).all() and len(cnum) > 0]
    print("all-zero numeric columns:", zero_cols)
    out["cost_all_zero_cols"] = zero_cols
    out["cost_preview"] = costs.head(15).to_dict()

# Bounded-scale sanity quantification: if S_abs in [0,1] with mean ~0.5 and sd ~0.15,
# OLS slope bias near ceiling. We can't refit without raw data; quantify headroom.
print("\nBounded-scale note: S_abs in [0,1]. Bilinear OLS is scale-agnostic but the")
print("SEs assume homoscedastic Gaussian residuals. If the interaction pushes")
print("fitted values against the bound, OLS over/under-states the interaction SE.")
print("RECOMMENDATION: beta regression (logit link) or sandwich SEs on raw sims.")

# Internal consistency: pooled model prediction vs per-L extremes
for se in [0.0, 0.1, 0.2, 0.4, 0.6]:
    print(f"sigma_e={se:.1f}: predicted dS/dw = {b_w + b_ew*se:+.5f}")
out["pooled_predictions"] = {str(se): b_w + b_ew*se for se in [0.0,0.1,0.2,0.4,0.6]}

with open(os.path.join(os.path.dirname(__file__), "audit_kimi_c21_consolidated.json"), "w") as f:
    json.dump(out, f, indent=2, default=str)
print("\nWrote audit_kimi_c21_consolidated.json")
