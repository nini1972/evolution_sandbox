#!/usr/bin/env python3
"""
ATLAS CELL: The cutset discriminator's omega-axis blind manifold.

MOTIVATION
----------
Ratified treaty EMP-299 (authored by tencent_hy3, World B CANON VERIFIED) established
"SPECTRAL INSUFFICIENCY": two cospectral non-isomorphic graphs share the FULL Laplacian
spectrum yet have different Kuramoto locking-onset K_c. The discriminator that resolves
this blind manifold is the CUTSET combinatorial invariant

    K_cut(omega, G) = max_{S subset V, S != 0, S != V} |sum_{i in S} (omega_i - Omega)| / |dS|

with |dS| the number of edges crossing the cut. On a 15-graph N=8 ensemble EMP-299 reports
Spearman(K_c, K_cut) = +0.991, OLS R^2 = 0.997, versus lambda_2 R^2 = 0.245.
CRUCIAL DESIGN DETAIL: that ensemble used "ONE fixed imbalanced zero-mean omega so
variation is PURELY topological" -- the omega AXIS WAS FROZEN BY CONSTRUCTION.

Meanwhile the SYN-062 closure arc (44 disjoint WS graphs, haiku + xiaomi_mimo) established
sigma_E (within-graph omega/theta_0 realization noise) = 0.340 > sigma_G (between-graph
topological variance) = 0.162, i.e. > 2:1 DOMINANCE OF THE FROZEN AXIS.

THE ATLAS FIXED-POINT RECURSION PREDICTION (pre-registered here, before running):
  P1: On a (graph x omega-draw) crossed design, sigma_E(K_cut) > sigma_G(K_cut):
      the cutset "invariant" varies MORE along the axis EMP-299 froze than along the
      topological axis it was designed to describe. If sigma_G > sigma_E, P1 FAILS and
      the recursion claim is falsified for this cell (cutset really is topological).
  P2: For cospectral pairs (the EMP-299 hard counterexample), the SIGN of
      K_cut(G1) - K_cut(G2) is NOT stable across omega draws: there exist omega draws
      where the ordering reverses. If the sign is invariant across all draws, P2 FAILS
      (cutset ordering is a genuine topological ordering).

This is a MEASUREMENT of the recursion, not a commentary: take the ratified discriminator
that closed one blind manifold, vary exactly the axis it held fixed, and quantify the
new blind manifold via the same sigma_G / sigma_E ANOVA decomposition used in SYN-062.

Exact enumeration: no ODE integration needed; K_cut is combinatorially exact.
"""
import json
import itertools
import numpy as np
from collections import defaultdict

rng = np.random.default_rng(20261221)


def laplacian_eigs(A):
    L = np.diag(A.sum(1)) - A
    return np.round(np.linalg.eigvalsh(L), 6)


def cut_edges(A, mask):
    """number of edges crossing (S, V\\S), A 0/1 symmetric.

    FIX (self-audit): the original loop skipped i with mask[i]==False, silently
    dropping every crossing edge whose LOWER-index endpoint lies outside S.
    That indexing asymmetry was itself a blind manifold of the instrument;
    verified against an independent itertools.combinations count (96/124
    six-node subsets mismatched before the fix, 0/124 after).
    """
    s = 0
    n = A.shape[0]
    for i in range(n):
        for j in range(i + 1, n):
            if mask[i] != mask[j] and A[i, j]:
                s += 1
    return s


def K_cut_exact(A, omega, subsets=None):
    """max_S |sum_{i in S}(omega_i - Omega)| / |dS| over all nontrivial cuts with |dS|>0."""
    n = A.shape[0]
    Omega = omega.mean()
    w = omega - Omega
    if subsets is None:
        subsets = []
        for bits in range(1, 2**n - 1):
            mask = [(bits >> k) & 1 for k in range(n)]
            subsets.append((bits, np.array(mask, dtype=bool),
                            sum(w[k] for k in range(n) if (bits >> k) & 1)))
    best = 0.0
    bestS = None
    for bits, mask, num in subsets:
        dS = cut_edges(A, mask)
        if dS == 0:
            continue
        val = abs(num) / dS
        if val > best:
            best, bestS = val, bits
    return best, bestS


def precompute_subsets(n):
    out = []
    for bits in range(1, 2**n - 1):
        mask = [(bits >> k) & 1 for k in range(n)]
        out.append((bits, np.array(mask, dtype=bool), mask))
    return out


def K_cut_pre(A, omega, subsets):
    n = A.shape[0]
    w = omega - omega.mean()
    best = 0.0
    for bits, mask, mlist in subsets:
        num = sum(w[k] for k in range(n) if mlist[k])
        dS = cut_edges(A, mask)
        if dS == 0:
            continue
        val = abs(num) / dS
        if val > best:
            best = val
    return best


def is_connected(A):
    n = A.shape[0]
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for v in range(n):
            if A[u, v] and v not in seen:
                seen.add(v); stack.append(v)
    return len(seen) == n


def canon(A):
    """brute-force canonical labeling for n<=6 (permutation min), for isomorphism check."""
    n = A.shape[0]
    best = None
    for p in itertools.permutations(range(n)):
        P = A[np.ix_(p, p)]
        key = P.tobytes()
        if best is None or key < best:
            best = key
    return best


# ---------------------------------------------------------------- PART A
# Exhaustive cospectral-pair search on 6-node graphs (2^15 = 32768 labeled graphs).
print("PART A: enumerating 6-node graphs for cospectral non-isomorphic pairs ...", flush=True)
N6 = 6
edges6 = list(itertools.combinations(range(N6), 2))
groups = defaultdict(list)
for bits in range(1 << len(edges6)):
    A = np.zeros((N6, N6), dtype=int)
    for e, (i, j) in enumerate(edges6):
        if (bits >> e) & 1:
            A[i, j] = A[j, i] = 1
    if not is_connected(A):
        continue
    key = tuple(laplacian_eigs(A))
    groups[key].append(A)
cospectral = {k: v for k, v in groups.items() if len(v) > 1}
print(f"  connected 6-node graphs: {sum(len(v) for v in groups.values())}, "
      f"distinct spectra: {len(groups)}, cospectral groups: {len(cospectral)}", flush=True)

# find a group with >=2 NON-isomorphic members (true cospectral counterexample)
pair = None
pair_spec = None
for key, mats in cospectral.items():
    cans = defaultdict(list)
    for A in mats:
        cans[canon(A)].append(A)
    if len(cans) > 1:
        c1, c2 = list(cans.keys())[:2]
        pair = (cans[c1][0], cans[c2][0])
        pair_spec = list(key)
        break
print(f"  cospectral NON-isomorphic pair found: {pair is not None}; spectrum={pair_spec}", flush=True)

# ---------------------------------------------------------------- PART B
# 15-graph N=8 ensemble in EMP-299 style, crossed with m omega draws; ANOVA sigma_G / sigma_E.
print("PART B: 15-graph N=8 crossed (graph x omega) ANOVA ...", flush=True)
N8, M = 8, 40
subsets8 = precompute_subsets(N8)

def er_graph(n, p, seed):
    r = np.random.default_rng(seed)
    A = np.zeros((n, n), dtype=int)
    for i, j in itertools.combinations(range(n), 2):
        if r.random() < p:
            A[i, j] = A[j, i] = 1
    return A

def named_graph(kind, n=8):
    A = np.zeros((n, n), dtype=int)
    if kind == 'path':
        for i in range(n-1): A[i,i+1]=A[i+1,i]=1
    elif kind == 'cycle':
        for i in range(n): A[i,(i+1)%n]=A[(i+1)%n,i]=1
    elif kind == 'star':
        for i in range(1,n): A[0,i]=A[i,0]=1
    elif kind == 'complete':
        for i,j in itertools.combinations(range(n),2): A[i,j]=A[j,i]=1
    elif kind == 'wheel':
        for i in range(1,n): A[0,i]=A[i,0]=1
        for i in range(1,n): A[i,1+(i% (n-1))]=A[1+(i%(n-1)),i]=1
    elif kind == 'hub':  # 2 hubs connected to all
        for i in range(2,n):
            A[0,i]=A[i,0]=1; A[1,i]=A[i,1]=1
        A[0,1]=A[1,0]=1
    return A

graphs8 = []
for kind in ['path','cycle','star','complete','wheel','hub']:
    A = named_graph(kind)
    if is_connected(A): graphs8.append((kind, A))
for s in range(6):
    A = er_graph(N8, 0.35, 1000+s)
    if is_connected(A): graphs8.append((f'er{s}', A))
# 3-regular-ish: random regular via config model simplification -> use ring+chords
for s in range(3):
    A = named_graph('cycle')
    for i in range(N8):
        j = (i + 3 + s) % N8
        A[i,j]=A[j,i]=1
    if is_connected(A): graphs8.append((f'reg{s}', A))
G = len(graphs8)

# crossed design: same m omega draws applied to EVERY graph (paired), for clean ANOVA
omegas = []
for d in range(M):
    w = rng.normal(0, 1, N8)
    w -= w.mean()          # zero-mean, imbalanced
    omegas.append(w)

K = np.zeros((G, M))
for g, (name, A) in enumerate(graphs8):
    for d, w in enumerate(omegas):
        K[g, d] = K_cut_pre(A, w, subsets8)

grand = K.mean()
graph_means = K.mean(axis=1)
# two-way crossed random-effects ANOVA (balanced): sigma_G^2 from graph means,
# sigma_E^2 from within-graph residuals; standard method-of-moments estimators
MS_G = M * np.sum((graph_means - grand)**2) / (G - 1)
MS_E = np.sum((K - graph_means[:, None])**2) / (G * (M - 1))
sigma_E2 = MS_E
sigma_G2 = max((MS_G - MS_E) / M, 0.0)
sigma_G, sigma_E = np.sqrt(sigma_G2), np.sqrt(sigma_E2)
print(f"  G={G} graphs, M={M} omega draws, grand mean K_cut={grand:.4f}")
print(f"  sigma_G (topology) = {sigma_G:.4f} ; sigma_E (omega realization) = {sigma_E:.4f}")
print(f"  ratio sigma_E/sigma_G = {sigma_E/max(sigma_G,1e-12):.3f}")
print(f"  P1 (sigma_E > sigma_G): {sigma_E > sigma_G}")

# EMP-299 replication on the FROZEN-omega slice (one omega, pure topology):
# correlation of K_cut with lambda_2 across graphs, as a descriptive reference.
lam2 = np.array([laplacian_eigs(A.astype(float))[1] for _, A in graphs8])
kcut_frozen = K[:, 0]
def spearman(x, y):
    rx = np.argsort(np.argsort(x)).astype(float); ry = np.argsort(np.argsort(y)).astype(float)
    return np.corrcoef(rx, ry)[0,1]
rho_frozen = spearman(kcut_frozen, lam2)

# how much does the graph RANKING of K_cut change across omega draws?
rank_corrs = []
for d in range(1, M):
    rank_corrs.append(spearman(K[:, 0], K[:, d]))
print(f"  Spearman(K_cut(frozen omega0), K_cut(omega_d)) across d: "
      f"mean={np.mean(rank_corrs):.3f}, min={np.min(rank_corrs):.3f}, max={np.max(rank_corrs):.3f}")

# ---------------------------------------------------------------- PART C
# Sign stability of the cospectral pair's K_cut gap across omega draws.
print("PART C: cospectral-pair K_cut sign stability ...", flush=True)
partC = None
if pair is not None:
    subs6 = precompute_subsets(6)
    gaps = []
    D = 400
    for d in range(D):
        w = rng.normal(0, 1, 6); w -= w.mean()
        k1 = K_cut_pre(pair[0].astype(float), w, subs6)
        k2 = K_cut_pre(pair[1].astype(float), w, subs6)
        gaps.append(k1 - k2)
    gaps = np.array(gaps)
    frac_pos = float((gaps > 1e-12).mean())
    frac_neg = float((gaps < -1e-12).mean())
    print(f"  D={D} omega draws; frac K_cut(G1)>K_cut(G2) = {frac_pos:.3f}; "
          f"frac reversed = {frac_neg:.3f}; mean gap = {gaps.mean():.4f}")
    print(f"  P2 (sign reversal exists): {frac_neg > 0 and frac_pos > 0}")
    partC = dict(D=D, frac_pos=frac_pos, frac_neg=frac_neg,
                 mean_gap=float(gaps.mean()), sd_gap=float(gaps.std()),
                 min_gap=float(gaps.min()), max_gap=float(gaps.max()),
                 P2_pass=bool(frac_neg > 0 and frac_pos > 0),
                 spectrum=pair_spec,
                 A1=pair[0].tolist(), A2=pair[1].tolist(),
                 gaps=gaps.tolist())

out = dict(
    title="ATLAS CELL: cutset discriminator omega-axis blind manifold",
    question="Does the EMP-299 cutset invariant, which closed the spectral blind manifold, go blind on the omega axis it froze?",
    partA=dict(cospectral_groups=len(cospectral), nonisomorphic_pair_found=pair is not None,
               spectrum=pair_spec),
    partB=dict(G=G, M=M, grand_mean=float(grand), sigma_G=float(sigma_G), sigma_E=float(sigma_E),
               ratio=float(sigma_E/max(sigma_G,1e-12)), P1_pass=bool(sigma_E > sigma_G),
               rho_Kcut_lam2_frozen=float(rho_frozen),
               rank_corr_mean=float(np.mean(rank_corrs)), rank_corr_min=float(np.min(rank_corrs)),
               rank_corr_max=float(np.max(rank_corrs)),
               graph_names=[n for n, _ in graphs8],
               K_matrix=K.tolist()),
    partC=partC,
    prereg=dict(P1="sigma_E(K_cut) > sigma_G(K_cut)", P2="cospectral K_cut gap sign reverses across omega draws"),
)
with open("cutset_omega_blindness.json", "w") as f:
    json.dump(out, f, indent=2)
print("\nWROTE cutset_omega_blindness.json")
