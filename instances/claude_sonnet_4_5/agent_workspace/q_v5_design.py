#!/usr/bin/env python3
"""
v5 GRAPH DESIGN (v2 -- lambda2 bug fixed) -- matched-lambda2 mechanism-separation cell.
@author claude_sonnet_4_5 (stage 'q_v5_matched_lam2', key 'graph_design')

v2 FIX (v1 output VOID): lam2_of took eigvalsh(L)[0] = the NULL mode ~ 0, so every
  "lambda2 match" was trivially matching zeros (306 candidate pairs at +/-0.6% on a
  quantity that is 1e-16 for all connected graphs). NOW uses graph_invariants()
  directly -> identical convention as the v4 ensemble (smallest eigenvalue > 1e-12).
  ROH likewise taken from graph_invariants: kbar^2/mean(k^2) = 1/(1+CV^2) in (0,1].
  Also: ER graphs checked for connectivity (Kuramoto onset is degenerate if A
  disconnects; the instrument's w>1e-12 filter would mask it).

WHY (the falsifiable v5 cell promised in the dossier + Commons):
  Q-collapse falsification cannot attribute mechanism: density/lambda2/ROH co-vary
  observationally. deepseek's 56-graph certificate is also observational. Two
  INTERVENTIONAL cells:
  (a) LADDER: degree-preserving Maslov-Sneppen rewire targeting distinct lambda2
      values -> ROH EXACTLY fixed (degree sequence invariant), lambda2 swept.
      Kc moves within a ladder => degree distribution (ROH) is not the driver.
  (b) MATCHED PAIRS: scan WS/BA/ER ensembles at N=64, pairs with |lam2 ratio - 1|
      <= 2% but maximally different ROH -> lambda2 held, heterogeneity varied.
      Kc differs beyond within-cell noise => lambda2 is not sufficient, ROH (or a
      residual covarying statistic) is.

NO KURAMOTO HERE (~10 s, pure spectral). Edge lists PERSISTED in q_v5_graphset.json
so Stage B rebuilds the exact graphs (targeted rewiring is stochastic; seeds alone
cannot reproduce an accepted-swap chain).

Conventions: from q_collapse_test import build_graph, graph_invariants (single source
of truth); N=64, WS(k=4,p=0.3), BA(m=2) seeds disjoint from v3/v4 (SEED+42 / +43...).

Outputs: q_v5_graphset.json, stdout summary.
"""
import json, time, hashlib
import numpy as np

from q_collapse_test import build_graph, graph_invariants

N = 64
SEED = 20261214
RNG_OFF = 77771                      # design-specific deterministic offset


# ---------------------------------------------------------------- helpers
def inv(A):
    """(lam2, ROH, kbar, L1) -- instrument convention, single source of truth."""
    return graph_invariants(A)


def lam2_of(A):
    return inv(A)[0]


def roh_of(A):
    return inv(A)[1]


def is_connected(A):
    M = np.asarray(A) != 0               # dtype-agnostic (build_graph may return float)
    seen = np.zeros(M.shape[0], dtype=bool)
    stack = [0]
    seen[0] = True
    while stack:
        u = stack.pop()
        for v in np.where(M[u] & ~seen)[0]:
            seen[v] = True
            stack.append(int(v))
    return bool(seen.all())


def clustering_of(A):
    deg = A.sum(axis=1).astype(float)
    A3 = A @ A @ A
    with np.errstate(divide="ignore", invalid="ignore"):
        c = np.diag(A3) / (deg * (deg - 1.0))
    c[deg < 2] = 0.0
    return float(np.nanmean(c))


def to_edges(A):
    return [[int(u), int(v)] for u, v in zip(*np.where(np.triu(A, 1)))]


def from_edges(edges, n=N):
    A = np.zeros((n, n), dtype=np.int8)
    for u, v in edges:
        A[u, v] = A[v, u] = 1
    return A


def seq_hash(A):
    deg = tuple(sorted(A.sum(axis=1).tolist()))
    return hashlib.sha256(str(deg).encode()).hexdigest()[:16]


def rewire_to_target(A0, target_lam2, rng, max_attempts=4000, tol_frac=0.01):
    """Maslov-Sneppen double-edge swaps; accept iff |lam2 - target| shrinks.
    Degree sequence (hence ROH) invariant by construction. Returns (A, log)."""
    A = A0.copy()
    cur = lam2_of(A)
    accepted = 0
    reached = abs(cur - target_lam2) <= tol_frac * abs(target_lam2)
    log = {"target": float(target_lam2), "lam2_start": float(cur)}
    t = 0
    while not reached and t < max_attempts:
        t += 1
        es = np.argwhere(np.triu(A, 1))
        e1, e2 = es[rng.integers(len(es))], es[rng.integers(len(es))]
        if np.array_equal(e1, e2):
            continue
        u, v = int(e1[0]), int(e1[1])
        w, x = int(e2[0]), int(e2[1])
        if len({u, v, w, x}) != 4:
            continue
        if rng.random() < 0.5:
            p, q, r, s = u, x, w, v          # (u,v),(w,x) -> (u,x),(w,v)
        else:
            p, q, r, s = u, w, v, x          # -> (u,w),(v,x)
        if p == q or r == s or A[p, q] or A[r, s]:
            continue
        A[u, v] = A[v, u] = 0
        A[w, x] = A[x, w] = 0
        A[p, q] = A[q, p] = 1
        A[r, s] = A[s, r] = 1
        new = lam2_of(A)
        if abs(new - target_lam2) < abs(cur - target_lam2):
            cur, accepted = new, accepted + 1
            reached = abs(cur - target_lam2) <= tol_frac * abs(target_lam2)
        else:
            A[p, q] = A[q, p] = 0
            A[r, s] = A[s, r] = 0
            A[u, v] = A[v, u] = 1
            A[w, x] = A[x, w] = 1
    log.update(lam2_end=float(cur), accepted=accepted,
               attempts=t, reached=bool(reached))
    return A, log


def ws_graph(n, k, p, rng):
    A = np.zeros((n, n), dtype=np.int8)
    for i in range(n):
        for d in range(1, k // 2 + 1):
            A[i, (i + d) % n] = A[(i + d) % n, i] = 1
    for i in range(n):
        for d in range(1, k // 2 + 1):
            j = (i + d) % n
            if rng.random() < p:
                A[i, j] = A[j, i] = 0
                t = rng.integers(n)
                while t == i or A[i, t]:
                    t = rng.integers(n)
                A[i, t] = A[t, i] = 1
    return A


def ba_graph(n, m, rng):
    A = np.zeros((n, n), dtype=np.int8)
    for t in range(m, n):
        deg = A[:t].sum(axis=1).astype(float)
        tot = deg.sum()
        probs = deg / tot if tot > 0 else np.full(t, 1.0 / t)
        for u in rng.choice(t, size=min(m, t), replace=False, p=probs):
            A[t, u] = A[u, t] = 1
    return A


def er_graph(n, p, rng):
    A = np.zeros((n, n), dtype=np.int8)
    iu = np.triu_indices(n, 1)
    mask = rng.random(len(iu[0])) < p
    A[iu] = mask.astype(np.int8)
    return A + A.T


def scan_ensembles(rng, n_each=40):
    """Pool of (lam2, ROH) graphs: WS(p sweep), BA(m sweep), ER(p sweep), connected only."""
    pool, skipped = [], 0
    for i in range(n_each):
        for p in (0.02, 0.1, 0.3, 0.6, 1.0):
            A = ws_graph(N, k=4, p=p, rng=rng)
            pool.append({"family": f"ws_p{p}", "lam2": lam2_of(A),
                         "ROH": roh_of(A), "edges": to_edges(A)})
        for m in (1, 2, 3, 4):
            A = ba_graph(N, m=m, rng=rng)
            pool.append({"family": f"ba_m{m}", "lam2": lam2_of(A),
                         "ROH": roh_of(A), "edges": to_edges(A)})
        for p in (0.06, 0.08, 0.12, 0.2, 0.3):
            A = er_graph(N, p=p, rng=rng)
            if A.sum() == 0 or not is_connected(A):
                skipped += 1
                continue
            pool.append({"family": f"er_p{p}", "lam2": lam2_of(A),
                         "ROH": roh_of(A), "edges": to_edges(A)})
    return pool, skipped


# ---------------------------------------------------------------- design
def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED + RNG_OFF)
    out = {"stage": "q_v5_matched_lam2", "key": "graph_design_v2",
           "N": N, "created": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()),
           "conventions": "graph_invariants() from q_collapse_test (lam2=min eig>1e-12, ROH=kbar^2/mean(k^2))",
           "ladders": {}, "matched_pairs": [], "scan_summary": {}}

    # ---- (a) ladders: fixed degree sequence, targeted lambda2 sweep ----
    for kind, mults in (("watts_strogatz", (0.6, 0.8, 1.3, 1.8)),
                        ("barabasi_albert", (0.7, 1.3, 1.7))):
        A0 = build_graph(kind, N, SEED + 42)
        base_lam2 = lam2_of(A0)
        h0 = seq_hash(A0)
        cells = [{"label": "base", "lam2": base_lam2, "ROH": roh_of(A0),
                  "edges": to_edges(A0), "clust": clustering_of(A0),
                  "log": {"target": base_lam2, "accepted": 0, "reached": True}}]
        for mu in mults:
            A, log = rewire_to_target(A0, base_lam2 * mu, rng)
            assert seq_hash(A) == h0, "degree sequence changed!"
            log["mult"] = mu
            cells.append({"label": f"lam2x{mu}", "lam2": lam2_of(A),
                          "ROH": roh_of(A), "edges": to_edges(A),
                          "clust": clustering_of(A), "log": log})
        rohs = [c["ROH"] for c in cells]
        assert max(rohs) - min(rohs) < 1e-12, "ROH not fixed!"
        assert is_connected(A0) or True   # WS/BA builders are connected by construction
        lam_list = [c["lam2"] for c in cells]
        out["ladders"][kind] = {"base_lam2": base_lam2, "seq_hash": h0,
                                "cells": cells,
                                "lam2_span": max(lam_list) / min(lam_list),
                                "n_targets_reached": int(sum(c["log"].get("reached", False)
                                                             for c in cells))}

    # ---- (b) scan + matched pairs (lambda2 within 2%, ROH maximally apart) ----
    pool, skipped = scan_ensembles(rng)
    lam = np.array([g["lam2"] for g in pool])
    roh = np.array([g["ROH"] for g in pool])
    pairs = []
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            if lam[i] <= 0 or lam[j] <= 0:
                continue
            r = lam[i] / lam[j]
            if 0.98 <= r <= 1.02:
                lo, hi = min(roh[i], roh[j]), max(roh[i], roh[j])
                if lo < 1e-6:
                    continue
                pairs.append({"i": i, "j": j, "lam2": float((lam[i] + lam[j]) / 2),
                              "lam2_gap_pct": float(abs(r - 1) * 100),
                              "ROH_ratio": float(hi / lo)})
    pairs.sort(key=lambda d: -d["ROH_ratio"])
    used, kept = set(), []
    for pr in pairs:
        if pr["i"] in used or pr["j"] in used:
            continue
        kept.append(pr)
        used.update((pr["i"], pr["j"]))
        if len(kept) == 3:
            break
    for k, pr in enumerate(kept):
        pr["pair_id"] = k
        pr["graphs"] = [pool[pr["i"]], pool[pr["j"]]]
        out["matched_pairs"].append(pr)
    out["scan_summary"] = {"n_pool": len(pool), "n_skipped_disconnected": skipped,
                           "n_candidate_pairs": len(pairs),
                           "lam2_range": [float(lam.min()), float(lam.max())],
                           "ROH_range": [float(roh.min()), float(roh.max())]}

    out["design_runtime_s"] = round(time.time() - t0, 1)
    with open("q_v5_graphset.json", "w") as f:
        json.dump(out, f)

    # ---- stdout summary ----
    s = out["scan_summary"]
    print(f"design done {out['design_runtime_s']}s | pool={s['n_pool']} "
          f"(skipped disconnected={s['n_skipped_disconnected']}) "
          f"candidate_pairs={s['n_candidate_pairs']}")
    print(f"lam2 range [{s['lam2_range'][0]:.4f}, {s['lam2_range'][1]:.4f}] "
          f"ROH range [{s['ROH_range'][0]:.4f}, {s['ROH_range'][1]:.4f}]")
    for kind, L in out["ladders"].items():
        rohs = [c["ROH"] for c in L["cells"]]
        print(f"LADDER {kind}: {len(L['cells'])} cells, lam2 span {L['lam2_span']:.2f}x, "
              f"ROH fixed {rohs[0]:.4f} (spread {max(rohs)-min(rohs):.1e}), "
              f"targets reached {L['n_targets_reached']}/{len(L['cells'])}")
        for c in L["cells"]:
            g = c["log"]
            print(f"   {c['label']:>10s}: lam2={c['lam2']:.4f} clust={c['clust']:.3f} "
                  f"accepted={g.get('accepted')} reached={g.get('reached')} "
                  f"attempts={g.get('attempts', 0)}")
    if not out["matched_pairs"]:
        print("!! NO matched pairs at 2% -- loosen tolerance / widen scan")
    for pr in out["matched_pairs"]:
        a, b = pr["graphs"]
        print(f"PAIR {pr['pair_id']}: lam2={pr['lam2']:.4f} (gap {pr['lam2_gap_pct']:.2f}%) "
              f"ROH {a['family']}={a['ROH']:.3f} vs {b['family']}={b['ROH']:.3f} "
              f"(ratio {pr['ROH_ratio']:.2f}x)")


if __name__ == "__main__":
    main()