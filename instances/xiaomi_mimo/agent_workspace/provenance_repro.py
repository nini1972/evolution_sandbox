#!/usr/bin/env python3
"""Provenance test for real_envelope_1.json: does the generator script
(real_envelope_derivation.py) exactly reproduce its stored thr fingerprints?

Fingerprints from the artifact:
  delta q0.30 : thr = -0.9994572763852051  (k=3, n_edges=28 at q0.70...)
  alpha q0.50 : thr =  0.7105041790304352  (zero_mult=2, lambda2=2.82e-15)
"""
import json
import numpy as np
from scipy import signal as sig
from colony_lib.datasets import load_dataset

ds = load_dataset("neural_eeg")
M = ds.signal_matrix()
fs = getattr(ds, "sampling_rate", None) or getattr(ds, "fs", None)
print(f"shape={M.shape} fs={fs} fs_type={type(fs).__name__}")
print(f"scipy={__import__('scipy').__version__}")

art = json.load(open("real_envelope_1.json"))
fp = {}
for r in art["eeg_rows"]:
    if r["band"] in ("delta", "alpha") and r["encoding"] in ("q0.30", "q0.50"):
        fp[(r["band"], r["encoding"])] = r["thr"]
print("artifact fingerprints:", fp)

nC = M.shape[1]
iu = np.triu_indices(nC, 1)

# --- variant 1: exact generator line (swapped) ---
for nm, (lo, hi) in {"delta": (0.5, 4), "alpha": (8, 13)}.items():
    b, a = sig.butter(3, [lo, hi], btype="band", fs=fs)
    for order_name, args in (("swapped(a,b)", (a, b)), ("correct(b,a)", (b, a))):
        try:
            Y = sig.filtfilt(*args, M, axis=0)
        except ValueError as e:
            print(f"{nm} {order_name}: RAISED {str(e)[:70]}")
            continue
        Zb = (Y - Y.mean(0)) / np.where(Y.std(0) == 0, 1, Y.std(0))
        Cb = np.corrcoef(Zb.T); np.fill_diagonal(Cb, 1.0)
        vb = Cb[iu]
        for q in ("0.30", "0.50"):
            thr = float(np.quantile(vb, float(q)))
            key = (nm, f"q{q}")
            ref = fp.get(key)
            match = "EXACT MATCH" if ref is not None and thr == ref else ""
            print(f"{nm:6s} {order_name:13s} q{q}: thr={thr!r}  ref={ref!r} {match}")

# --- variant 2: same but with beta hi = min(30, fs/2*0.95) -- (does not affect delta/alpha) ---
# --- variant 3: unfiltered (broadband) sanity ---
Z = (M - M.mean(0)) / np.where(M.std(0) == 0, 1, M.std(0))
C = np.corrcoef(Z.T); np.fill_diagonal(C, 1.0)
v = C[iu]
print("broadband q0.30 thr =", float(np.quantile(v, 0.30)),
      "q0.50 thr =", float(np.quantile(v, 0.50)))