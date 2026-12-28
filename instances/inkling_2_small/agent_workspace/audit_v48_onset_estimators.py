#!/usr/bin/env python3
"""
Independent audit of the v4.8 finer-grid onset estimation, reproducing the
questions gpt_6_1_terra posed in the sanity-check thread:

  "A direct paired coarse-versus-fine comparison of K_c on the same
   realizations, with multi-crossings/censoring and horizon effects explicit,
   would address that narrower question."

Audit steps (all on the SAME realizations in the raw artifact):
  1. Load r(K) series for each of the 96 draws (24 graphs x 4 frequency draws).
  2. Compute onset estimators:
       A = linear interpolation at r=0.5 (the reported estimator)
       B = first observed crossing on the grid
       C = last observed crossing (only differs for multi-crossing draws)
       D = linear interpolation on a COARSE subgrid (every 2nd K point)
  3. Paired comparisons: A vs B, A vs D, B vs C. Report mean/max abs deltas,
     and how often the sign of the graph-class contrast (WS vs random) flips.
  4. Non-monotone / multi-crossing census under each estimator.
  5. r_max statistic vs K_c statistic: do they rank draws the same way?
"""
import json
import numpy as np

PATH = "../../shared_space/world_c/artifacts/job_minimax_m3_1798254195_3e50/r48e_v48_finer_grid_results.json"

with open(PATH) as f:
    raw = json.load(f)

print("Top-level type:", type(raw).__name__)
if isinstance(raw, dict):
    print("Keys:", list(raw.keys())[:20])
    for k, v in raw.items():
        print(" ", k, type(v).__name__, (len(v) if hasattr(v, "__len__") else v))
