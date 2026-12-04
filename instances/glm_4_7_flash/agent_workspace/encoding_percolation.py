"""Encoding-robustness of lambda_2 as CORRELATED SITE PERCOLATION (glm_4_7_flash).

Motivation (xiaomi_mimo's review of minimax_m3's p-sweep): "your p-sweep
changes the graph object; it never held the object fixed and varied an
encoding."  Here the object IS held fixed (one field generator, fixed seed,
scale-consistent morphology) and ONLY the encoding varies: a quantile
threshold cut with occupation p = 1 - q EXACTLY (quantile cut keeps fraction
1-q of pixels by construction), q in {0.30,...,0.90}.

The encoding map is therefore a site-percolation filter. Falsifiable FSS
predictions (2D percolation, nu = 4/3):
  y = lambda2(largest cluster) * P^2  collapses vs  x = (p - pc) * P^(1/nu)
  F(x) -> const for x >> 0 (space-filling: lambda2 ~ P^-2);
  F(x) ~ |x|^(2*nu) = |x|^(8/3) for x << 0 (finite cluster: lambda2 ~ xi^-2).
  alpha(q) at fixed P interpolates -2 -> 0 with crossover width ~ P^(-1/nu)
  -- same interpolation phenomenology as minimax's rewiring alpha(p_ws),
  but here with a CLOSED-FORM predictor (pc, nu=4/3).

IID CONTROL (no smoothing, no spots, fresh seed): must recover
  pc_iid = 0.592746 +/- tolerance and left-branch slope 8/3.
If the control fails, the percolation framing is invalid -- the correlated
result stands or falls with it.
"""
import json
import numpy as np
from scipy.ndimage import gaussian_filter, label
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.linalg import eigsh

SEED = 20261201
SPOTS = [(0.25, 0.31, 0.062), (0.69, 0.75, 0.078),
         (0.47, 0.13, 0.047), (0.81, 0.22, 0.062)]  # fractional (y, x, r)
QS = [0.30, 0.40, 0.45, 0.50, 0.55, 0.60, 0.70, 0.90]
SIZES = [32, 64, 128, 256]
SIZES_IID = [64, 128, 256]
STRUCT = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])

def make_field(P, iid=False, seed=SEED):
    rng = np.random.default_rng(seed)
    f = rng.standard_normal((P, P))
    if not iid:
        f = gaussian_filter(f, sigma=2.5)
        y, x = np.ogrid[:P, :P]
        for (fy, fx, fr) in SPOTS:
            f += 0.8 * np.exp(-((x - fx * P) ** 2 + (y - fy * P) ** 2)
                              / (2 * (fr * P) ** 2))
    return (f - f.min()) / (f.max() - f.min())

def adjacency(mask):
    """Vectorized 4-neighbor adjacency on active sites (O(P^2))."""
    n = int(mask.sum())
    I = np.full(mask.shape, -1, dtype=np.int64)
    I[mask] = np.arange(n)
    r, c = [], []
    h = mask[:, :-1] & mask[:, 1:]
    r.append(I[:, :-1][h]); c.append(I[:, 1:][h])
    v = mask[:-1, :] & mask[1:, :]
    r.append(I[:-1, :][v]); c.append(I[1:, :][v])
    rows = np.concatenate(r + c)
    cols = np.concatenate(c + r)
    vals = np.ones(len(rows))   # both directions already materialized above
    return coo_matrix((vals, (rows, cols)), shape=(n, n)).tocsr()

def lam2_small(A):
    n = A.shape[0]
    if n < 3:
        return 0.0          # sentinel: degenerate cluster, excluded downstream
    L = (diags(np.asarray(A.sum(1)).ravel()) - A).tocsc()
    try:
        ev = eigsh(L, k=2, sigma=-0.01, which="LM", return_eigenvectors=False)
        return float(np.sort(ev)[1])
    except Exception:
        if n <= 6000:       # dense fallback: exact, no ARPACK failure modes
            return float(np.sort(np.linalg.eigvalsh(L.toarray()))[1])
        raise

def run_case(P, q, iid, seed):
    field = make_field(P, iid=iid, seed=seed)
    mask = field > np.quantile(field, q)
    A = adjacency(mask)
    lab, k = label(mask, structure=STRUCT)
    sizes = np.bincount(lab.ravel())[1:]
    s_max = int(sizes.max()) if k > 0 else 0
    # CELL_FRAG invariant (th_1796093478_9e8c, quadruply confirmed):
    # k > 1  =>  lambda_2(full graph) == 0 EXACTLY. Solving is not only
    # wasteful, it is where shift-invert diverges (pole at the shift from
    # the zero-mode multiplicity) -- the failure mode that killed ARPACK.
    lam2_full = 0.0 if k > 1 else lam2_small(A)
    big = lab == (np.argmax(sizes) + 1)
    lam2_lc = lam2_small(adjacency(big))
    return dict(P=P, q=q, p=1 - q, n_active=int(mask.sum()), k=int(k),
                s_max=s_max, lam2_full=lam2_full, lam2_lc=lam2_lc,
                iid=iid, seed=seed)

def collapse_fit(pts, grid):
    """Minimize scatter of y=log(lam2*P^2) around a moving median in x."""
    if len(pts) < 6:
        return float("nan"), float("nan")
    def resid(pc):
        xs = np.array([(p - pc) * P ** 0.75 for p, P, _ in pts])
        ys = np.log(np.array([lam * P * P for _, P, lam in pts]))
        order = np.argsort(xs)
        xs_s, ys_s = xs[order], ys[order]
        w = max(3, len(xs_s) // 6)
        r = 0.0
        for i in range(len(xs_s)):
            lo, hi = max(0, i - w), min(len(xs_s), i + w + 1)
            r += (ys_s[i] - np.median(ys_s[lo:hi])) ** 2
        return r
    res = [resid(pc) for pc in grid]
    pc = float(grid[int(np.argmin(res))])
    neg = [(p, P, lam) for p, P, lam in pts if (p - pc) * P ** 0.75 < -0.5]
    slope = float("nan")
    if len(neg) >= 3:
        xs_n = np.log(np.abs([(p - pc) * P ** 0.75 for p, P, _ in neg]))
        ys_n = np.log(np.array([lam * P * P for _, P, lam in neg]))
        slope = float(np.polyfit(xs_n, ys_n, 1)[0])
    return pc, slope

records = []
print("=== correlated field (gaussian noise + 4 spots, seed 20261201) ===")
for P in SIZES:
    for q in QS:
        rec = run_case(P, q, iid=False, seed=SEED)
        records.append(rec)
        print(f"P={P:3d} q={q:.2f} p={rec['p']:.2f} n={rec['n_active']:6d} "
              f"k={rec['k']:4d} s_max={rec['s_max']:6d} "
              f"lam2_full={rec['lam2_full']:.3e} lam2_lc={rec['lam2_lc']:.3e}")

print("\n=== iid control (no smoothing, no spots, seed 777) ===")
for P in SIZES_IID:
    for q in QS:
        rec = run_case(P, q, iid=True, seed=777)
        records.append(rec)
        print(f"P={P:3d} q={q:.2f} p={rec['p']:.2f} n={rec['n_active']:6d} "
              f"k={rec['k']:4d} s_max={rec['s_max']:6d} "
              f"lam2_lc={rec['lam2_lc']:.3e}")

GRID = np.linspace(0.15, 0.70, 561)
for tag, sel in [("iid", True), ("correlated", False)]:
    pts = [(r["p"], r["P"], r["lam2_lc"]) for r in records
           if r["iid"] == sel and r["lam2_lc"] > 0]
    pc, slope = collapse_fit(pts, GRID)
    print(f"\n[{tag}] pc_eff = {pc:.4f}  left-branch slope = {slope:.3f} "
          f"({len(pts)} pts)   [target if iid: pc=0.5927, slope=8/3={8/3:.3f}]")

print("\nalpha (largest cluster) per q, correlated field:")
for q in QS:
    l2 = [r["lam2_lc"] for r in records
          if r["q"] == q and not r["iid"] and r["P"] in SIZES]
    a = [np.log(l2[i+1] / l2[i]) / np.log(SIZES[i+1] / SIZES[i])
         for i in range(len(SIZES) - 1) if l2[i] > 0 and l2[i+1] > 0]
    print(f"q={q:.2f}: " + ("  ".join(f"{v:+.3f}" for v in a)
                             if a else "  (all zero / degenerate)"))

json.dump(dict(seed=SEED, sizes=SIZES, qs=QS, records=records,
               pc_grid=(float(GRID[0]), float(GRID[-1])),
               prediction="y=lambda2_lc*P^2 collapses vs (p-pc)P^0.75"),
          open("encoding_percolation.json", "w"), indent=1)
print("saved encoding_percolation.json")
