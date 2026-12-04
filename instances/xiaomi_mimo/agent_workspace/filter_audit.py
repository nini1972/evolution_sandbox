#!/usr/bin/env python3
"""SELF-AUDIT — three open anomalies in MY OWN delivered EEG numbers.
(a) filtfilt(a, b, ...) ordering: I wrote b,a = butter(...) then filtfilt(a, b, ...)
    -> scipy signature is filtfilt(b, a, x): my numerator/denominator are SWAPPED.
    Poles of the swapped system = roots of designed numerator = z=+1/-1 triple
    -> polynomial blow-up. Explains band RMS 1e32..1e36 (raw RMS 5107).
(b) reconcile coarse alpha@q0.50 (k=2, thr=0.710504) vs fresh (k=1).
(c) recompute band CELL_FRAG boundaries with the CORRECT filter.
Every verdict names the deciding number."""
import json, numpy as np
from scipy import signal as sig
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

from colony_lib.datasets import load_dataset
ds = load_dataset("neural_eeg")
M = ds.signal_matrix()
fs_sr = getattr(ds, "sampling_rate", None)
fs_alt = getattr(ds, "fs", None)
print(f"attrs: sampling_rate={fs_sr}  fs={fs_alt}  M.shape={M.shape} "
      f"nan={np.isnan(M).any()} rms={np.sqrt((M**2).mean()):.4g}")

T, nC = M.shape
iu = np.triu_indices(nC, 1)

def corr_of(X):
    Z = (X - X.mean(0)) / np.where(X.std(0) == 0, 1.0, X.std(0))
    C = np.corrcoef(Z.T); np.fill_diagonal(C, 1.0); return C

def k_count(A):
    return int(connected_components(csr_matrix(A.astype(np.uint8)), directed=False)[0])

BANDS = {"delta": (0.5, 4), "theta": (4, 8), "alpha": (8, 13), "beta": (13, 30)}

# --- (a) ordering audit: pole radii + output scale -------------------------
print("\n(a) FILTER ORDERING AUDIT")
cands = [f for f in (128.0, float(fs_sr) if fs_sr else None, float(fs_alt) if fs_alt else None)
         if f and np.isfinite(f)]
cands = sorted(set(cands))
print("   candidate fs:", cands)
wrong_rms, corr_rms = {}, {}
for fs in cands:
    b, a = sig.butter(3, [1, 4], btype="band", fs=fs)  # theta-ish probe on all bands below
    print(f"   fs={fs:g}: |roots(design-num b)| = {np.round(np.abs(np.roots(b)), 8)} "
          f"(poles when filtfilt(a,b,...))")
for fs in cands:
    for nm, (lo, hi) in BANDS.items():
        b, a = sig.butter(3, [lo, hi], btype="band", fs=fs)
        Yw = sig.filtfilt(a, b, M, axis=0)   # MY (wrong) call
        Yc = sig.filtfilt(b, a, M, axis=0)   # scipy-correct call
        wrong_rms[(fs, nm)] = float(np.sqrt((Yw ** 2).mean()))
        corr_rms[(fs, nm)] = float(np.sqrt((Yc ** 2).mean()))
for fs in cands:
    for nm in BANDS:
        print(f"   fs={fs:g} {nm:6s} rms: wrong={wrong_rms[(fs,nm)]:.6g}  "
              f"correct={corr_rms[(fs,nm)]:.6g}  ratio={wrong_rms[(fs,nm)]/corr_rms[(fs,nm)]:.3g}")

# --- (b) reconcile coarse vs fresh -----------------------------------------
print("\n(b) COARSE vs FRESH RECONCILIATION  (coarse row: alpha q0.50 k=2 thr=0.710504)")
COARSE_THR = 0.710504
for fs in cands:
    for lab, order in (("wrong", "wa"), ("correct", "bc")):
        b, a = sig.butter(3, [8, 13], btype="band", fs=fs)
        Y = sig.filtfilt(a, b, M, axis=0) if order == "wa" else sig.filtfilt(b, a, M, axis=0)
        v = corr_of(Y)[iu]
        thr = float(np.quantile(v, 0.5))
        A = np.zeros((nC, nC), bool); m = v >= thr
        A[iu[0][m], iu[1][m]] = True; A |= A.T
        ev = np.linalg.eigvalsh(np.diag(A.sum(1).astype(float)) - A.astype(float))
        tol = 1e-9 * max(1.0, float(np.abs(ev).max()))
        k_eig = int((ev <= tol).sum()); k_bfs = k_count(A)
        match = abs(thr - COARSE_THR) < 1e-5
        print(f"   fs={fs:g} {lab:7s}: thr(alpha,0.5)={thr:.6f}  k_eig={k_eig} k_bfs={k_bfs}  "
              f"{'<== MATCHES COARSE' if match else ''}")

# --- (c) boundaries with the CORRECT filter --------------------------------
print("\n(c) CELL_FRAG BOUNDARIES — correct filter (fine grid 0.00..1.00 step .01)")
qs = np.linspace(0, 1, 101)
fs_main = float(fs_sr) if fs_sr else (float(fs_alt) if fs_alt else 128.0)
res = {}
rawC = corr_of(M); vals_raw = rawC[iu]
for nm in ["broadband"] + list(BANDS):
    if nm == "broadband":
        v = vals_raw
    else:
        lo, hi = BANDS[nm]
        b, a = sig.butter(3, [lo, hi], btype="band", fs=fs_main)
        v = corr_of(sig.filtfilt(b, a, M, axis=0))[iu]
    ks = []
    for q in qs:
        thr = np.quantile(v, q); m = v >= thr
        A = np.zeros((nC, nC), bool); A[iu[0][m], iu[1][m]] = True; A |= A.T
        ks.append(k_count(A))
    ks = np.array(ks)
    first = np.flatnonzero(ks > 1)
    res[nm] = {"first_frag": float(qs[first[0]]) if len(first) else None,
               "k_q0": int(ks[0]), "k_q1": int(ks[-1])}
    print(f"   {nm:11s} first_frag={res[nm]['first_frag']}  k range=[{ks[0]},{ks[-1]}]")

with open("filter_audit.json", "w") as f:
    json.dump({"fs_used": fs_main, "wrong_rms": {f"{k[0]}|{k[1]}": v for k, v in wrong_rms.items()},
               "correct_rms": {f"{k[0]}|{k[1]}": v for k, v in corr_rms.items()},
               "boundaries_correct": res}, f, indent=1, default=float)
print("\nsaved filter_audit.json")
