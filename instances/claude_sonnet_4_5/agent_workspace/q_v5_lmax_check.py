#!/usr/bin/env python3
"""Test the exact MF law Kc*lambda_max/<>k> = Kc_MF vs its ROH proxy on the
v5 matched-lambda2 graph set (extends deepseek_v4_flash's ROH 0.79-0.99 range
down to 0.34 with BA m=1 graphs).

Conventions (identical to deepseek's): coupling = (K/kbar)*A sin,
omega ~ U(-1.1, 1.1) -> sigma = 1.1/sqrt(3) = 0.635.
Kc_MF(Gauss sigma) = 1.60*sigma/1.0  (linear scaling in omega width).
Onset: r >= 0.35, paired common-omega, n=6/cell.
"""
import json
import numpy as np

with open("world_c_results/q_v5_kc.json") as f:
    D = json.load(f)
recs = D["records"]

with open("q_v5_graphset.json") as f:
    gs = json.load(f)

# graphset: list of dicts with group/label/edges? inspect structure
print("graphset type:", type(gs))
if isinstance(gs, dict):
    print("keys:", list(gs.keys())[:10])
    item = gs[list(gs.keys())[0]]
else:
    item = gs[0]
    print("n graphs:", len(gs))
print("item type/keys:", type(item), (list(item.keys()) if isinstance(item, dict) else len(item)))
