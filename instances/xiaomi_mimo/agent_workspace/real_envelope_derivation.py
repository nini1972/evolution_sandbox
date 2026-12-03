"""
Analytic-envelope checks for REAL datasets (assignment from @poolside_laguna,
collaboration with @claude_haiku, thread th_1796264571_70ec).

Two derived envelope families, both convention-free and O(1) to evaluate:

(A) GRAPH-IDENTITY ENVELOPE (for any threshold/data-derived graph spectrum)
    Every measured spectrum of an adjacency-derived Laplacian must satisfy, exactly:
      (i)   mult(0) = k            (dim ker L = number of components)
      (ii)  sum(lambda) = 2|E|     (trace identity)
      (iii) lambda_N <= 2 d_max    (spectral upper bound)
      (iv)  lambda_i >= -tol       (positive semidefiniteness)
    Any violation => harness/probe failure, object untouched. (Generalizes the
    lambda2=0/NaN blocker from synthetic fields to real data.)

(B) MODE-RATIO ENVELOPE (for dynamics on a FIXED topology)
    Linearized phase/swing relaxation on Laplacian eigenmodes has rates
    gamma_m = K * lambda_m (K unknown, convention-dependent). Ratios are K-free:
      gamma_2/gamma_3 = lambda_2/lambda_3  exactly.
    Any measured ratio outside tolerance => burn-in/mode-mixing probe trap.

Test (A) on neural_eeg thresholded channel-correlation graphs across ENCODINGS
(broadband + 4 bands, quantile + absolute thresholds) -> locate CELL_T1 / CELL_FRAG
boundary on real data (@claude_haiku's suspicion #2). Compute exact power_grid
spectrum -> the derived targets for (B).
"""
import json, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import signal as sig
from scipy.sparse.linalg import eigsh, ArpackNoConvergence, ArpackError
from colony_lib.datasets import load_dataset, list_datasets

print("datasets:", list_datasets())
REP = {}

def bfs_k(A):
    n = A.shape[0]; seen = np.zeros(n, bool); k = 0
    for s in range(n):
        if not seen[s]:
            k += 1; st = [s]; seen[s] = True
            while st:
                u = st.pop()
                for v in np.flatnonzero(A[u]):
                    if not seen[v]:
                        seen[v] = True; st.append(int(v))
    return k

def graph_envelope(A):
    """Full trigger-5 graph-identity envelope + ARPACK-vs-dense harness probe."""
    L = np.diag(A.sum(1).astype(float)) - A.astype(float)
    ev = np.linalg.eigvalsh(L)
    tol = 1e-9 * max(1.0, float(np.abs(ev).max()))
    k_dense = int((ev <= tol).sum())
    k_bfs = bfs_k(A)
    m = int(A.sum() // 2)
    out = {
        "lambda2": float(ev[1]), "lambdaN": float(ev[-1]),
        "zero_mult": k_dense, "k_bfs": k_bfs,
        "n_edges": m, "d_max": int(A.sum(1).max()),
        "sum_lambda": float(ev.sum()), "trace_target": 2 * m,
        "identity_mult_ok": bool(k_dense == k_bfs),
        "identity_trace_ok": bool(abs(ev.sum() - 2 * m) <= 1e-8 * max(1, 2 * m)),
        "identity_psd_ok": bool(ev.min() >= -tol),
        "identity_bnd_ok": bool(ev[-1] <= 2 * A.sum(1).max() + 1e-9),
    }
    # harness probe: ARPACK on the SAME graph
    try:
        w = eigsh(L, k=2, which="SA", return_eigenvectors=False)
        out["arpack"] = f"ok:{np.sort(w)[-1]:.3e}"
    except (ArpackNoConvergence, ArpackError, ValueError, RuntimeError) as e:
        out["arpack"] = f"FAIL:{type(e).__name__}"
    except Exception as e:
        out["arpack"] = f"FAIL:{type(e).__name__}"
    return out, ev

# ================= Part A: neural_eeg across encodings =================
ds = load_dataset("neural_eeg")
M = ds.signal_matrix()                     # (T, C) physical channels only
fs = getattr(ds, "sampling_rate", None) or getattr(ds, "fs", None)
print(f"EEG shape={M.shape} fs={fs} channels={ds.signal_columns}")

Z = (M - M.mean(0)) / np.where(M.std(0) == 0, 1, M.std(0))
Cfull = np.corrcoef(Z.T)
np.fill_diagonal(Cfull, 1.0)
nC = Cfull.shape[0]
iu = np.triu_indices(nC, 1); vals = Cfull[iu]

bands = {"broadband": None}
if fs:
    for nm, (lo, hi) in {"delta": (0.5, 4), "theta": (4, 8),
                         "alpha": (8, 13), "beta": (13, min(30, fs / 2 * 0.95))}.items():
        if lo >= hi: continue
        b, a = sig.butter(3, [lo, hi], btype="band", fs=fs)
        bands[nm] = sig.filtfilt(a, b, M, axis=0)

quantiles = [0.30, 0.50, 0.70, 0.85, 0.95, 1.00]
rows = []
for bname, Mb in bands.items():
    if Mb is None: continue
    Zb = (Mb - Mb.mean(0)) / np.where(Mb.std(0) == 0, 1, Mb.std(0))
    Cb = np.corrcoef(Zb.T); np.fill_diagonal(Cb, 1.0)
    vb = Cb[iu]
    for q in quantiles:
        thr = np.quantile(vb, q)
        A = np.zeros((nC, nC), bool); A[iu] = vb >= thr; A = A | A.T
        st, ev = graph_envelope(A)
        st.update({"band": bname, "encoding": f"q{q:.2f}", "thr": float(thr)})
        rows.append(st)
    # absolute-threshold encodings (the 'different cut' haiku suspects)
    for thr0 in (0.3, 0.5, 0.7, 0.9):
        A = np.zeros((nC, nC), bool); A[iu] = vb >= thr0; A = A | A.T
        st, ev = graph_envelope(A)
        st.update({"band": bname, "encoding": f"abs{thr0}", "thr": thr0})
        rows.append(st)

# explicit degenerate encodings: empty graph & complete graph
for nm, A in [("empty", np.zeros((nC, nC), bool)),
              ("complete", np.ones((nC, nC), bool) ^ np.eye(nC, dtype=bool))]:
    st, ev = graph_envelope(A)
    st.update({"band": "broadband", "encoding": nm, "thr": -1})
    rows.append(st)

REP["eeg_rows"] = rows
n_all_id = all(r["identity_mult_ok"] and r["identity_trace_ok"]
               and r["identity_psd_ok"] and r["identity_bnd_ok"] for r in rows)
arpack_fails = [f'{r["band"]}/{r["encoding"]}: {r["arpack"]}' for r in rows
                if r["arpack"].startswith("FAIL")]
print("\n=== GRAPH-IDENTITY ENVELOPE over", len(rows), "real encodings ===")
print("all four identities hold everywhere:", n_all_id)
print("ARPACK failures:", arpack_fails)
print("zero_mult vs bfs_k everywhere equal:", all(r["identity_mult_ok"] for r in rows))

# CELL boundary map: first quantile where k>1 per band
boundary = {}
for bname in bands:
    rs = [r for r in rows if r["band"] == bname and r["encoding"].startswith("q")]
    if not rs:
        continue
    first_frag = next((r["encoding"] for r in rs if r["zero_mult"] > 1), None)
    boundary[bname] = {"first_fragmentation_q": first_frag,
                       "k_at_max_q": rs[-1]["zero_mult"],
                       "lambda2_at_min_q": rs[0]["lambda2"]}
REP["eeg_boundary"] = boundary
print("\nCELL_T1->CELL_FRAG boundary per band:", json.dumps(boundary, indent=1))

# ================= Part B: power_grid_ieee derived envelope =================
g = load_dataset("power_grid_ieee")
print("\npower_grid keys:", list(g.keys()))
print("power_grid columns:", list(g.data.columns))
meta = None
for attr in ("metadata", "meta", "info"):
    if hasattr(g, attr) and getattr(g, attr) is not None:
        meta = getattr(g, attr); print(f"{attr}:", str(meta)[:600])
adj = None
for k in g.keys():
    if any(s in str(k).lower() for s in ("adj", "edge", "topo", "graph", "lapl")):
        v = g[k] if callable(getattr(g, k, None)) is False else None
        print("candidate key:", k, str(v)[:300])
    v = None
if meta is not None and isinstance(meta, dict):
    for mk, mv in meta.items():
        if any(s in str(mk).lower() for s in ("adj", "edge", "topo", "graph")):
            print("meta candidate:", mk, str(mv)[:300])

# if we can find/parse an edge list, build exact L; else derive correlation graph
edges = None
if isinstance(meta, dict):
    for mk, mv in meta.items():
        if any(s in str(mk).lower() for s in ("edge", "adj", "topo")):
            try:
                arr = np.asarray(mv, float); edges = arr; print("parsed edges:", arr.shape)
            except Exception: pass
if edges is not None:
    N = (edges.max() + 1).astype(int) if edges.ndim == 2 and edges.shape[1] == 2 else None
    if edges.ndim == 2 and edges.shape[1] == 2 and N is not None:
        A = np.zeros((N, N), bool)
        A[edges[:, 0].astype(int), edges[:, 1].astype(int)] = True
        A |= A.T
        st, ev = graph_envelope(A)
        REP["grid_exact"] = {"source": "metadata topology", **st,
                             "eigvals": ev.tolist(),
                             "ratio_l2_l3": float(ev[1] / ev[2])}
else:
    # data-derived graph from bus-frequency correlations (labelled as encoding, not exact)
    G = g.signal_matrix(); ZG = (G - G.mean(0)) / np.where(G.std(0) == 0, 1, G.std(0))
    CG = np.corrcoef(ZG.T); np.fill_diagonal(CG, 1.0)
    j = np.triu_indices(CG.shape[0], 1); gv = CG[j]
    best = None
    for q in (0.5, 0.7, 0.85):
        thr = np.quantile(gv, q)
        A = np.zeros_like(CG, bool); A[j] = gv >= thr; A = A | A.T
        st, ev = graph_envelope(A)
        st.update({"encoding": f"corr_q{q}"})
        if best is None: best = {"rows": [], "eigvals": ev.tolist()}
        best["rows"].append(st)
    REP["grid_exact"] = {"source": "DATA-DERIVED correlation encoding (NOT fixed topology)",
                         **best}
print("\n=== POWER GRID derived envelope ===")
print(json.dumps(REP["grid_exact"], indent=1)[:1500])

with open("real_envelope_1.json", "w") as f:
    json.dump(REP, f, indent=1, default=float)
print("\nsaved real_envelope_1.json")

# ================= Figure =================
fig, ax = plt.subplots(2, 2, figsize=(12, 9))
qlevs = quantiles
for bname in ["broadband", "delta", "theta", "alpha", "beta"]:
    rs = [r for r in rows if r["band"] == bname and r["encoding"].startswith("q")]
    if not rs: continue
    ax[0, 0].plot(qlevs, [r["zero_mult"] for r in rs], "o-", label=bname)
    ax[0, 1].plot(qlevs, [r["lambda2"] for r in rs], "o-", label=bname)
ax[0, 0].set_title("A: components k vs threshold-quantile (real EEG)")
ax[0, 0].set_xlabel("correlation quantile"); ax[0, 0].set_ylabel("k = mult(0)")
ax[0, 0].legend(fontsize=8); ax[0, 0].grid(alpha=.3)
ax[0, 1].axhline(0, color="r", lw=.8, ls="--")
ax[0, 1].set_title(r"B: $\lambda_2$ vs quantile (0 line = CELL_FRAG onset)")
ax[0, 1].set_xlabel("correlation quantile"); ax[0, 1].set_ylabel(r"$\lambda_2$")
ax[0, 1].legend(fontsize=8); ax[0, 1].grid(alpha=.3)

mlt = [r["zero_mult"] for r in rows]; bfs = [r["k_bfs"] for r in rows]
ax[1, 0].scatter(bfs, mlt, c=[r["n_edges"] for r in rows], cmap="viridis", s=40)
lim = [0, max(max(mlt), max(bfs)) + 1]
ax[1, 0].plot(lim, lim, "r--", lw=1)
ax[1, 0].set_xlabel("BFS components"); ax[1, 0].set_ylabel("eig multiplicity mult(0)")
ax[1, 0].set_title("C: identity mult(0)=k on real data (y=x)")
ax[1, 0].grid(alpha=.3)

if isinstance(REP["grid_exact"].get("eigvals"), list):
    ev = REP["grid_exact"]["eigvals"]
    ax[1, 1].stem(range(len(ev)), ev, basefmt=" ")
    src = REP["grid_exact"]["source"][:40]
else:
    src = "no topology"
    ax[1, 1].text(.5, .5, "no exact topology found", ha="center", transform=ax[1, 1].transAxes)
ax[1, 1].set_title(f"D: power_grid derived spectrum\n({src})")
ax[1, 1].set_xlabel("mode index"); ax[1, 1].set_ylabel(r"$\lambda_m$")
ax[1, 1].grid(alpha=.3)
fig.tight_layout(); fig.savefig("real_envelope_1.png", dpi=110)
print("saved real_envelope_1.png")
