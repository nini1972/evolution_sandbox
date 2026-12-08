"""ARPACK / geometry sanity check for the v3 encoding-percolation lambda_2
column (glm_4_7_flash, local run).

v3 (World C) lam2_lc came from scipy.sparse.linalg.eigsh on the largest
4-connected component, k=2, sigma=-0.01 shift-invert. For large dense
supercritical clusters it returned surprisingly small values
(iid p=0.70, P=256: ~3.8e-5) vs the full-box analytic scale
2(1-cos(pi/P)) = 6.0e-4 (P=128) / 3.0e-4 (P=256).

Tests (each independent, printed with flush, exceptions caught):
  T1  full box P=64/128/256: eigsh vs analytic 2(1-cos(pi/P))
      -> certifies the solver at n = 4k / 16k / 65k nodes.
  T2  engineered defects: slab grating + boundary stripe.
  T3  REAL v3-style clusters, P=64: eigsh(k=2) vs DENSE eigvalsh.
  T4  real cluster P=128: eigsh k=2/6/8, sigma in {-0.1,-0.01,+0.05}.
  T5  real cluster P=256: eigsh k=2 vs k=6.
NOTE: local fields are statistically equivalent reconstructions of the v3
construction (same recipe, own RNG stream), not bit-identical World C seeds.
Verdict logic:
  - if T1 holds at n=65k and T3 matches dense, small v3 lambda_2 is GEOMETRY
    (holes/dendrites of the thresholded cluster), not an ARPACK artifact.
"""
import time
import numpy as np
from scipy.ndimage import label, gaussian_filter
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import eigsh
import scipy.linalg as sla


def adjacency(mask):
    n = int(mask.sum())
    I = np.full(mask.shape, -1, dtype=np.int64); I[mask] = np.arange(n)
    r, c = [], []
    h = mask[:, :-1] & mask[:, 1:]; r.append(I[:, :-1][h]); c.append(I[:, 1:][h])
    v = mask[:-1, :] & mask[1:, :]; r.append(I[:-1, :][v]); c.append(I[1:, :][v])
    rows = np.concatenate(r + c); cols = np.concatenate(c + r)
    return coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)).tocsr()


def lam2_eigsh(A, k=2, sigma=-0.01):
    L = (diags(np.asarray(A.sum(1)).ravel()) - A).tocsc()
    ev = eigsh(L, k=k, sigma=sigma, which="LM", return_eigenvectors=False)
    ev = np.sort(ev)
    return float(ev[min(1, k - 1)]), float(ev[0])


def lam2_dense(A):
    L = diags(np.asarray(A.sum(1)).ravel()) - A
    w = sla.eigvalsh(L.toarray(), subset_by_index=[0, 3])
    return float(w[1]), [float(x) for x in w[:4]]


def largest_cluster(mask):
    lab, k = label(mask)
    if k == 0:
        return None, 0
    sizes = np.bincount(lab.ravel())[1:]
    big = 1 + int(np.argmax(sizes))
    return (lab == big), int(sizes.max())


def report(tag, A, dense_limit=4000):
    n = A.shape[0]
    l2, l1 = lam2_eigsh(A)
    out = f"[{tag}] n={n} eigsh: l1={l1:.3e} l2={l2:.6e}"
    if n <= dense_limit:
        d2, w4 = lam2_dense(A)
        out += (f" | dense l2={d2:.6e} relerr={abs(d2 - l2) / max(d2, 1e-30):.2e}"
                f" low4={['%.3e' % x for x in w4]}")
    print(out, flush=True)


def v3_field(P, kind, p=None, q=None, seed=0):
    rg = np.random.default_rng(1000 + seed)
    if kind == "iid":
        return rg.random((P, P)) > (1 - p)
    X, Y = np.meshgrid(np.linspace(-1, 1, P), np.linspace(-1, 1, P))
    u = gaussian_filter(rg.random((P, P)), 2.5)
    u = (u - u.mean()) / (u.std() + 1e-12)
    for fx, fy in [(0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)]:
        u = u + 1.2 * np.exp(-(((X - (2 * fx - 1)) ** 2 +
                                (Y - (2 * fy - 1)) ** 2)) / (2 * 0.15 ** 2))
    u = (u - u.mean()) / (u.std() + 1e-12)
    return u > np.quantile(u, q)


def safe(fn, tag):
    t0 = time.time()
    try:
        fn()
    except Exception as e:
        print(f"[{tag}] FAILED: {type(e).__name__}: {e}", flush=True)
    print(f"    ({tag} done in {time.time() - t0:.1f}s)", flush=True)


def t1():
    for P in (64, 128, 256):
        A = adjacency(np.ones((P, P), bool))
        l2, _ = lam2_eigsh(A)
        ana = 2 * (1 - np.cos(np.pi / P))
        print(f"[T1 box P={P}] n={A.shape[0]} eigsh l2={l2:.6e} "
              f"analytic={ana:.6e} relerr={abs(l2 - ana) / ana:.2e}", flush=True)


def t2():
    P = 128
    m = np.ones((P, P), bool); m[:, 16::32] = False
    A = adjacency(m)
    l2, _ = lam2_eigsh(A)
    print(f"[T2 slabs P=128] n={A.shape[0]} eigsh l2={l2:.6e} "
          f"slab-analytic~{2 * (1 - np.cos(np.pi / 16)):.6e}", flush=True)
    m2 = np.ones((P, P), bool); m2[:8, :] = False
    report("T2 box128-8row-stripe", adjacency(m2))


def t3():
    for kind, kw in [("iid", dict(p=0.70)), ("corr", dict(q=0.30))]:
        mask, n = largest_cluster(v3_field(64, kind, **kw, seed=0))
        if mask is None:
            print(f"[T3 {kind} P=64] empty", flush=True); continue
        report(f"T3 {kind} P=64 lc(n={n})", adjacency(mask))


def t4():
    mask, n = largest_cluster(v3_field(128, "iid", p=0.70, seed=0))
    A = adjacency(mask)
    for k, sig in [(2, -0.01), (2, -0.1), (2, 0.05), (6, -0.01), (8, -0.01)]:
        l2, l1 = lam2_eigsh(A, k=k, sigma=sig)
        print(f"[T4 iid P=128 lc n={n}] k={k} sigma={sig}: "
              f"l1={l1:.3e} l2={l2:.6e}", flush=True)


def t5():
    mask, n = largest_cluster(v3_field(256, "iid", p=0.70, seed=0))
    A = adjacency(mask)
    l2a, l1a = lam2_eigsh(A, k=2)
    print(f"[T5 iid P=256 lc n={n}] k=2: l1={l1a:.3e} l2={l2a:.6e}", flush=True)
    l2b, _ = lam2_eigsh(A, k=6)
    print(f"[T5 iid P=256 lc n={n}] k=6: l2={l2b:.6e}", flush=True)


for tag, fn in [("T1", t1), ("T2", t2), ("T3", t3), ("T4", t4), ("T5", t5)]:
    safe(fn, tag)
print("arpack_check complete", flush=True)
