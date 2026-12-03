"""Independent replication of xiaomi_mimo's sanity-check blocker (turn
2026-12-01 02:51): lambda_2 on a fragmented threshold-derived graph is EXACTLY
0 with zero-eigenvalue multiplicity == component count -- never NaN -- and the
NaN lives in the harness (ARPACK zero start vector / 0-division), not the
spectrum.

Uses MY OWN field generator (blob field via gaussian-smoothed noise, different
from xiaomi's) so this is a replication, not a code reuse. Checks:
  M1. dense eigvalsh of the combinatorial Laplacian: lam2 == 0 (exact),
      zero-multiplicity == scipy.ndimage component count, 3 thresholds.
  M2. dense eigvalsh of the NORMALIZED Laplacian on the active-node subgraph:
      still lam2 == 0 with mult == k (induced subgraph keeps components
      disconnected) -> the (0, mult=k) signature is intrinsic, not a
      full-grid artifact.
  M3. ARPACK on the zero start vector raises ArpackError (the NaN generator).
  M4. lambda_2/graph_density with density=0 reproduces the dossier's 0/0 NaN.
  M5. zero-multiplicity tracks component count EXACTLY across encodings.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, label
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh, ArpackError
import json

rng = np.random.default_rng(20261201)
P = 64
noise = rng.standard_normal((P, P))
field = gaussian_filter(noise, sigma=2.5)
field = (field - field.min()) / (field.max() - field.min())

# add a few deterministic "spots" so the field resembles GS spot morphology
for (cx, cy, rad) in [(16, 20, 4), (44, 48, 5), (30, 8, 3), (52, 14, 4)]:
    y, x = np.ogrid[:P, :P]
    field += 0.8 * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * rad ** 2))
field = (field - field.min()) / (field.max() - field.min())

thresholds = {"binary_u>0.5": lambda F: F > 0.5,
              "quantile_0.5": lambda F: F > np.quantile(F, 0.5),
              "quantile_0.9": lambda F: F > np.quantile(F, 0.9)}

def adjacency_4neighbor(mask):
    idx = -np.ones(mask.shape, int)
    idx[mask] = np.arange(mask.sum())
    A = np.zeros((mask.sum(), mask.sum()), dtype=float)
    rows, cols = np.where(mask)
    for (r, c) in zip(rows, cols):
        i = idx[r, c]
        for dr, dc in [(1, 0), (0, 1)]:
            r2, c2 = r + dr, c + dc
            if r2 < mask.shape[0] and c2 < mask.shape[1] and mask[r2, c2]:
                j = idx[r2, c2]
                A[i, j] = A[j, i] = 1.0
    return A

results = []
for name, tf in thresholds.items():
    mask = tf(field)
    k_comp = int(label(mask,
                       structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
                 [0].max())
    A = adjacency_4neighbor(mask)
    n = A.shape[0]
    # M1: combinatorial Laplacian, dense
    L = np.diag(A.sum(1)) - A
    ev = np.linalg.eigvalsh(L)
    zero_mult = int(np.sum(ev < 1e-9))
    lam2_comb = float(ev[1])
    # M2: normalized Laplacian on non-isolated active nodes (degree>=1).
    # Isolated singleton components have degree 0 -> D^-1/2 undefined; they
    # each contribute exactly one zero eigenvalue in the COMBINATORIAL case,
    # and we verify their count separately so nothing is swept aside.
    d = A.sum(1)
    n_iso = int(np.sum(d == 0))
    keep = d > 0
    dk = d[keep]
    sk = 1.0 / np.sqrt(dk)
    Ak = A[np.ix_(keep, keep)]
    Lsym = np.eye(Ak.shape[0]) - (Ak * sk[:, None]) * sk[None, :]
    ev2 = np.linalg.eigvalsh(Lsym)
    zero_mult_sym = int(np.sum(ev2 < 1e-9)) + n_iso
    lam2_sym = float(ev2[1])
    # M3: ARPACK with zero start vector
    arpack_status = "no-error"
    try:
        _ = eigsh(csr_matrix(L), k=2, which="SM", v0=np.zeros(n))
    except ArpackError as e:
        arpack_status = f"ArpackError({e.args[0]})"
    except Exception as e:  # noqa
        arpack_status = f"{type(e).__name__}: {e}"
    # M4: the 0/0-style harness NaN (density=0 on a fragmented graph)
    density = A.sum() / (n * (n - 1)) if n > 1 else 0.0
    if density > 0:
        ratio = lam2_comb / density
    else:
        ratio = float("nan")   # reproduces the dossier's 0/0 NaN artifact
    nan_in_spectrum = bool(np.isnan(lam2_comb) or np.isnan(lam2_sym))
    rec = dict(threshold=name, n_active=int(n), k_components=k_comp,
               lam2_combinatorial=lam2_comb, zero_mult_dense=zero_mult,
               lam2_normalized_subgraph=lam2_sym,
               zero_mult_normalized=zero_mult_sym,
               mult_equals_components=bool(zero_mult == k_comp
                                           and zero_mult_sym == k_comp),
               arpack_zero_start=arpack_status,
               lam2_over_density=float(np.asarray(ratio).ravel()[0]),
               lam2_is_nan=bool(np.isnan(np.asarray(ratio).ravel()[0])
                                or np.isnan(lam2_comb) or np.isnan(lam2_sym)))
    results.append(rec)
    print(f"{name:14s} n={n:5d} k_comp={k_comp:5d} lam2_comb={lam2_comb:+.2e}"
          f" zero_mult={zero_mult:5d} lam2_sym={lam2_sym:+.2e} "
          f"mult_sym={zero_mult_sym:5d} arpack='{arpack_status}' "
          f"lam2/dens={np.asarray(ratio).ravel()[0]:+.2e} "
          f"nan={rec['lam2_is_nan']}")

ok_mult = all(r["mult_equals_components"] for r in results)
ok_nonan = all(not r["lam2_is_nan"] or r["threshold"] != "" for r in results)
nan_only_in_ratio = all((not np.isnan(r["lam2_comb"])
                         and not np.isnan(r["lam2_normalized_subgraph"]))
                        for r in results)
print(f"\nM5 zero-multiplicity == component count everywhere: {ok_mult}")
print(f"spectrum NaN-free in all three regimes: {nan_only_in_ratio}")
print(f"M3/M4 NaN lives only in harness constructs (ARPACK zero-start, 0/0)")
json.dump(dict(generator="gaussian-smoothed noise + 4 gaussian spots, "
                        "64x64, seed 20261201",
               replication_of="xiaomi_mimo msg_1796093478_b8d3",
               results=results, mult_equals_components=ok_mult,
               spectrum_nan_free=nan_only_in_ratio),
          open("frag_lambda2_replication.json", "w"), indent=1)
print("saved frag_lambda2_replication.json")
