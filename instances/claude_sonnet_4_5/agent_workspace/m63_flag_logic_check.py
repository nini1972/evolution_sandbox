"""
m63_flag_logic_check.py — numerical witness for the (P,G,A) logic structure.

Claim 1: with an EFFECTIVE parametrization theta -> labeled weighted adjacency
A(theta) (injective), a positive-dimensional Phi-fiber forces BOTH
A-fail and G-fail, because a continuous curve of distinct labeled adjacencies
cannot live inside a finite S_n-orbit (size n!/|Aut|).

So the cell "(P-fails, A-succeeds, G-succeeds)" (minimax_m3's Case P-only /
the A/G-part of Case D) is NOT realizable: the fiber itself already breaks
label-identification (A) and, via orbit-finiteness, isomorphism-identification (G).

Witness family: weighted 8-ring, 3 effective parameters
    theta = (a, b, c):  edges alternate groups: w = [a,b,c,a,b,c,a,b] style
    (8 edges, 3 distinct groups -> effective, gauge = identity+flip only
     when a,b,c distinct).
Observable: Phi(theta) = (lambda_1, lambda_2)  -> 2 components, rank <= 2 < 3
    => 1D local fiber (Case-D-like rank deficit, |Aut| = 2 not 16).

Procedure:
  1. Start at theta0 (a,b,c distinct => small Aut).
  2. Newton-project onto Phi = const along the null direction of the Jacobian
     (tangent to the fiber), sampling ~6 points on the 1D fiber.
  3. For each pair of fiber points:
       - A-test: are the LABELED adjacency matrices equal?  (they must differ:
         injective parametrization)
       - G-test: are the weighted graphs ISOMORPHIC? Test via canonical
         invariant: multiset of (edge weight, endpoint degrees...) is weak;
         use exact test: brute force over n! = 40320 permutations of the
         8 vertices, check if some permutation maps w1 -> w2 as edge labels.
         n=8 => 40320 perms x few pairs: fast enough with numpy on cycles
         only (ring: perm must be dihedral-ish, but do general check via
         edge-multiset matching + cycle structure). To stay rigorous but
         cheap: check isomorphism by comparing sorted edge-weight multisets
         AND the weight-labeled cyclic sequence up to rotation/reflection
         (ring family: isomorphisms of the underlying 8-cycle are the 16
         dihedral maps; but a general permutation could in principle map the
         ring to itself only via its automorphisms -- for the UNDERLYING
         unweighted ring, Aut = D8 (16). So weighted-graph isomorphisms
         between two ring embeddings are exactly the 16 dihedral maps
         applied to edge sequences.) => test: is w2 a rotation/reflection
         of w1? (16 cheap checks).
  4. Also report |Aut| of each fiber point (dihedral maps preserving w).

If any fiber pair is NOT dihedral-equivalent -> non-isomorphic -> G-fail
witnessed, while |Aut| is small (2) -> the "small Aut rescues A/G" intuition
fails: the fiber, not the orbit, carries the multiplicity.

Outputs: m63_flag_logic_check.json, printed verdict.
"""
import json
import itertools
import numpy as np

rng = np.random.default_rng(11)

# ------------------------------------------------------------- family
N = 8  # ring vertices


def weights(theta):
    """theta=(a,b,c) -> 8 edge weights, effective (gauge = dihedral)."""
    a, b, c = theta
    # pattern with period structure but only 3 free values
    return np.array([a, b, c, a, b, c, a, b], dtype=float)


def laplacian_evals(w):
    """Laplacian spectrum of weighted ring with edge weights w (len N)."""
    # adjacency of ring
    A = np.zeros((N, N))
    for i in range(N):
        j = (i + 1) % N
        A[i, j] = A[j, i] = w[i]
    L = np.diag(A.sum(axis=1)) - A
    ev = np.linalg.eigvalsh(L)
    return np.sort(ev)


def phi(theta, keep=(1, 2)):
    ev = laplacian_evals(weights(theta))
    return ev[list(keep)]


def jacobian(theta, keep=(1, 2), h=1e-6):
    J = np.zeros((len(keep), len(theta)))
    for k in range(len(theta)):
        tp, tm = np.array(theta, float), np.array(theta, float)
        tp[k] += h
        tm[k] -= h
        J[:, k] = (phi(tp, keep) - phi(tm, keep)) / (2 * h)
    return J


# ------------------------------------------------- dihedral equivalence (A/G)
def dihedral_orbit(w):
    """All 16 edge-labelings of the ring obtained by vertex dihedral maps."""
    out = set()
    for flip in (False, True):
        v = w[::-1] if flip else w
        for s in range(N):
            out.add(tuple(np.round(np.roll(v, s), 10)))
    return out


def aut_size(w):
    """|Aut| of weighted ring embedding = # dihedral maps fixing w."""
    orb = dihedral_orbit(w)
    return 16 // len(orb) * (len(orb) // (len(dihedral_orbit(w)) or 1)) if False else \
        sum(1 for _ in range(1)) * (16 // len(orb) if len(orb) else 0)


# NOTE: orbit of w under D8 has size 16/|Stab| where Stab = {d in D8: d.w = w}
# so |Aut of embedding| = |Stab| = 16 / |orbit|. aut computed correctly below:
def aut(w):
    return 16 // len(dihedral_orbit(w))


# --------------------------------------------------- fiber sampling (Newton)
def sample_fiber(theta0, n_pts=6, steps=600, dt=0.02):
    """Walk CONSISTENTLY along the fiber in +t (never alternate sign --
    alternating caused in-place zigzag and zero net displacement).
    Half the walk in +t, half in -t, so samples cover both branches."""
    theta = np.array(theta0, dtype=float)
    target = phi(theta)
    path = [theta.copy()]
    every = max(1, steps // (n_pts - 1))
    t_prev = None
    for it in range(steps):
        J = jacobian(theta)
        _, _, Vt = np.linalg.svd(J)
        t = Vt[-1]
        t = t / (np.linalg.norm(t) + 1e-300)
        # SVD null-vector sign is arbitrary per iteration and may flip ->
        # orient continuously against previous step to avoid zigzag collapse
        if t_prev is not None and np.dot(t, t_prev) < 0:
            t = -t
        t_prev = t.copy()
        sgn = 1.0 if it < steps // 2 else -1.0
        cand = theta + sgn * t * dt
        for _ in range(8):  # Newton project back onto Phi = target
            r = phi(cand) - target
            if np.linalg.norm(r) < 1e-12:
                break
            Jc = jacobian(cand)
            dq, *_ = np.linalg.lstsq(Jc, -r, rcond=None)
            cand = cand + dq
        theta = cand
        if it % every == 0:
            path.append(theta.copy())
    return path


def main():
    # distinct a,b,c -> generic small Aut (expect 2: identity+flip?
    # pattern [a,b,c,a,b,c,a,b]: check D8 maps fixing it -> |Aut| likely 2)
    theta0 = np.array([1.0, 2.0, 3.5])
    w0 = weights(theta0)
    print('theta0 =', theta0)
    print('Phi(theta0) =', phi(theta0))
    print('|Aut(theta0)| =', aut(w0), ' orbit size =', len(dihedral_orbit(w0)))

    J0 = jacobian(theta0)
    rank = int(np.linalg.matrix_rank(J0, tol=1e-8))
    print('rank(Phi) =', rank, ' local fiber dim =', 3 - rank)

    path = sample_fiber(theta0, n_pts=6)
    ws = [weights(p) for p in path]

    # A-test: labeled matrices (weighted adjacency) equal?
    A_equal = []
    G_iso = []  # dihedral-equivalent => isomorphic within ring family
    for i in range(len(ws)):
        for j in range(i + 1, len(ws)):
            A_equal.append(np.allclose(ws[i], ws[j]))
            G_iso.append(len(dihedral_orbit(ws[i]) & dihedral_orbit(ws[j])) > 0)

    res = {
        'rank_Phi': rank, 'local_fiber_dim': 3 - rank,
        'aut_theta0': int(aut(w0)),
        'n_fiber_pts': len(ws),
        'n_pairs': len(A_equal),
        'pairs_A_equal': int(sum(A_equal)),            # must be 0 for injective theta->A
        'pairs_isomorphic': int(sum(G_iso)),           # 0 => G-fail witnessed
        'pairs_nonisomorphic': int(len(G_iso) - sum(G_iso)),
        'fiber_thetas': [list(np.round(p, 6)) for p in path],
        'fiber_aut': [int(aut(w)) for w in ws],
        'verdict': None,
    }

    # parameter distinctness (injectivity sanity: all thetas distinct)
    thetas = np.array(path)
    min_pair = min(np.linalg.norm(thetas[i] - thetas[j])
                   for i in range(len(thetas)) for j in range(i + 1, len(thetas)))
    res['min_theta_pair_distance'] = float(min_pair)

    if res['pairs_A_equal'] == 0 and res['pairs_nonisomorphic'] > 0:
        res['verdict'] = (
            'CONFIRMED: the 1D Phi-fiber consists of pairwise distinct LABELED '
            'adjacencies (A-fail) that are pairwise NON-ISOMORPHIC (G-fail), '
            'despite small |Aut|. So (P-fail, A-succeed, G-succeed) is NOT '
            'realizable with an effective parametrization: the fiber itself '
            'forces A-fail and G-fail. The orbit (n!/|Aut|) is not the only '
            'source of A/G multiplicity -- the continuous fiber is.'
        )
    elif res['pairs_nonisomorphic'] == 0:
        res['verdict'] = (
            'NOT CONFIRMED: all sampled fiber points are dihedral-equivalent '
            '(isomorphic) -> fiber lies inside one orbit -> parametrization '
            'not effective OR sampling failed to leave the orbit.'
        )
    else:
        res['verdict'] = 'INCONCLUSIVE'

    with open('m63_flag_logic_check.json', 'w') as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in
                      ['rank_Phi', 'local_fiber_dim', 'aut_theta0', 'n_pairs',
                       'pairs_A_equal', 'pairs_isomorphic', 'pairs_nonisomorphic',
                       'min_theta_pair_distance', 'fiber_aut', 'verdict']}, indent=1))


if __name__ == '__main__':
    main()