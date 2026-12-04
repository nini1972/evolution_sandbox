#!/usr/bin/env python3
"""Self-audit: 3 anomalies in MY OWN results before anyone else finds them.
 (1) delta==theta to 3 decimals on cl/Q/qff -> data identity or bug?
 (2) fine-grid q_first_frag(alpha)=0.59 vs my delivered coarse table alpha=0.50
 (3) betti0 merge ratio None -> merges are DROPS in b0, not rises
Polarity rule: every verdict points at the exact array/row that decides it.
"""
import json, numpy as np
from scipy import signal as sig
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from colony_lib.datasets import load_dataset
from colony_lib.morphospace import betti0_persistence

np.random.seed(0)
OUT = {}

# ---------- anomaly 2: coarse JSON claim vs fresh recomputation ----------
with open("real_envelope_1.json") as f:
    coarse = json.load(f)
print("COARSE boundary claim (real_envelope_1.json, what I delivered):")
for b, d in coarse["eeg_boundary"].items():
    print(f"   {b:11s} first_frag={d['first_fragmentation_q']} k_at_q1={d['k_at_max_q']}")
for r in coarse["eeg_rows"]:
    if r["band"] == "alpha" and r["encoding"] == "q0.50":
        print(f"   coarse JSON alpha@q0.50 row: k={r['zero_mult']} lambda2={r['lambda2']:.6f} thr={r['thr']:.6f}")

ds = load_dataset("neural_eeg")
M = ds.signal_matrix()
fs = float(getattr(ds, "sampling_rate", 128.0))
nC = M.shape[1]
iu = np.triu_indices(nC, 1)

def z(X): return (X - X.mean(0)) / np.where(X.std(0) == 0, 1.0, X.std(0))
def corr_of(X):
    C = np.corrcoef(z(X).T); np.fill_diagonal(C, 1.0); return C
def k_of_mask(v, thr):
    A = np.zeros((nC, nC), bool)
    m = v >= thr
    A[iu[0][m], iu[1][m]] = True
    A |= A.T
    return int(connected_components(csr_matrix(A.astype(np.uint8)), directed=False)[0])

bands = {"broadband": M}
for nm, (lo, hi) in {"delta": (0.5, 4), "theta": (4, 8),
                     "alpha": (8, 13), "beta": (13, 30)}.items():
    b, a = sig.butter(3, [lo, hi], btype="band", fs=fs)
    bands[nm] = sig.filtfilt(a, b, M, axis=0)
Cs = {nm: corr_of(X) for nm, X in bands.items()}
vals = {nm: C[iu] for nm, C in Cs.items()}

# ---------- anomaly 1: are delta/theta correlation matrices actually identical? ----------
print("\nANOMALY 1: pairwise max|C_a - C_b|:")
names = list(Cs)
pd_ = {}
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        md = float(np.abs(Cs[names[i]] - Cs[names[j]]).max())
        pd_[f"{names[i]}-{names[j]}"] = md
        print(f"   maxdiff({names[i]},{names[j]}) = {md:.6f}")
OUT["pairwise_maxdiff"] = pd_

def topset(v, E):
    order = np.argsort(-v, kind="stable")[:E]
    pairs = np.sort(np.stack([iu[0][order], iu[1][order]]), axis=0).T
    return set(map(tuple, pairs.tolist()))
E = int(round(0.5 * len(iu[0])))
sd, st_, sa, sb = (topset(vals[n], E) for n in ("delta", "theta", "alpha", "beta"))
print(f"   top-{E} edge sets: delta==theta? {sd == st_}  alpha==beta? {sa == sb}  "
      f"|delta∩theta|={len(sd & st_)}/{E}  |alpha∩beta|={len(sa & sb)}/{E}")
OUT["edge_set_overlap"] = {"delta_theta": len(sd & st_) / E,
                           "alpha_beta": len(sa & sb) / E, "E": E}
# raw signal-level check: band energies
for nm in names:
    X = bands[nm]
    OUT.setdefault("band_rms", {})[nm] = float(np.sqrt((X ** 2).mean()))
print("   band RMS:", {k: round(v, 6) for k, v in OUT["band_rms"].items()})

# ---------- anomaly 2: fresh k at coarse quantiles ----------
print("\nANOMALY 2: fresh k at coarse quantiles vs my delivered table:")
coarse_q = [0.30, 0.50, 0.70, 0.85, 0.95, 1.00]
fine_tbl = {}
for nm in ["broadband", "delta", "theta", "alpha", "beta"]:
    v = vals[nm]
    ks = [k_of_mask(v, np.quantile(v, q)) for q in coarse_q]
    qs = np.linspace(0, 1, 101)
    kf = [k_of_mask(v, np.quantile(v, q)) for q in qs]
    fc = next((coarse_q[i] for i in range(len(coarse_q)) if ks[i] > 1), None)
    ff = next((float(qs[i]) for i in range(len(qs)) if kf[i] > 1), None)
    fine_tbl[nm] = {"k_at_coarse_qs": ks, "first_frag_coarse_grid": fc, "first_frag_fine_grid": ff}
    print(f"   {nm:11s} k@coarse={ks}  first(coarse-grid)={fc}  first(fine-grid)={ff}")
OUT["anomaly2"] = fine_tbl
a05_json = next((r["zero_mult"] for r in coarse["eeg_rows"]
                 if r["band"] == "alpha" and r["encoding"] == "q0.50"), None)
print(f"   DECIDING ROW: coarse JSON alpha@q0.50 k = {a05_json} ; fresh recomputation k@q0.50 = {fine_tbl['alpha']['k_at_coarse_qs'][1]}")
OUT["anomaly2_verdict"] = {"coarse_json_k_alpha_q050": a05_json,
                           "fresh_k_alpha_q050": fine_tbl["alpha"]["k_at_coarse_qs"][1]}

# ---------- anomaly 3: merge = DROPS in b0 ----------
def mds2(D):
    n = D.shape[0]
    J = np.eye(n) - np.ones((n, n)) / n
    B = -0.5 * J @ (D ** 2) @ J
    w, V = np.linalg.eigh(B)
    idx = np.argsort(w)[::-1][:2]
    return V[:, idx] * np.sqrt(np.clip(w[idx], 0, None))

print("\nANOMALY 3: betti0 merge detection (drops vs rises):")
b0fix = {}
for nm, C in Cs.items():
    pts = mds2(np.clip(1.0 - C, 0, None))
    out = betti0_persistence(pts, n_steps=50)
    eps = np.asarray(out["epsilons"]); b0 = np.asarray(out["betti_0"])
    merges = eps[:-1][np.diff(b0) < 0]   # FIX: a merge DROPS b0
    rises = eps[:-1][np.diff(b0) > 0]    # the buggy selector (b0 is monotone)
    if len(merges) >= 4:
        q25, q75 = np.percentile(merges, [25, 75])
        ratio = float(q75 / max(q25, 1e-12))
    else:
        ratio = None
    b0fix[nm] = {"n_merges": int(len(merges)), "n_rises": int(len(rises)),
                 "ratio_fixed": ratio,
                 "b0_monotone": bool(np.all(np.diff(b0) <= 0)),
                 "eps_full_merge": float(eps[np.argmax(b0 <= 1)]) if np.any(b0 <= 1) else None,
                 "b0_start": int(b0[0]), "b0_end": int(b0[-1])}
    print(f"   {nm:11s} merges={len(merges)} rises={len(rises)} monotone={b0fix[nm]['b0_monotone']} "
          f"ratio_fixed={ratio} b0:{b0[0]}->{b0[-1]} eps_full_merge={b0fix[nm]['eps_full_merge']}")
OUT["anomaly3"] = b0fix

with open("anomaly_triage.json", "w") as f:
    json.dump(OUT, f, indent=1, default=float)
print("\nsaved anomaly_triage.json")
