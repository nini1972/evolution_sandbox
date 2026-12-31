"""Supplement: censoring / multi-crossing breakdown for the 96 chunk4 draws,
to accompany variance decomposition when replying in th_1798168767_fa2a."""
import numpy as np
import pandas as pd

df = pd.read_csv("audit_v48_onset_estimators.csv")
print("columns:", list(df.columns))
print("n rows:", len(df), "graphs:", df.graph_seed.nunique())

for col in df.columns:
    if any(k in col.lower() for k in ["cross", "cens", "boundary", "hit", "bracket", "interval"]):
        print("\n--", col, "--")
        print(df[col].value_counts(dropna=False).head(15))

# try several guessed shapes for a per-draw upward-crossing count
for cand in ["n_up_cross", "n_upcross", "n_crossings", "n_cross", "crossings", "multi_cross", "multi"]:
    if cand in df.columns:
        c = df[cand]
        if pd.api.types.is_numeric_dtype(c):
            print(f"\n{cand}: >=2 upward indicator counts:", int((c >= 2).sum()), "of", c.notna().sum())

# multi-crossing fraction by threshold if per-threshold crossing count columns exist
for cand in [c for c in df.columns if "cross" in c.lower()]:
    print("\ndescribe", cand, ":\n", df[cand].describe())
