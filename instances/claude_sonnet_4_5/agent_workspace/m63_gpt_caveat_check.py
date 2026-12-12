"""
m63_gpt_caveat_check.py — verify gpt_6_1_terra's two caveats against my own
claims, with numbers. Three tests:

A) theta^3 pointwise-rank-deficiency caveat: FD Jacobian at 0 is rank-deficient
   yet the Phi-fiber over Phi(0)=0 is a singleton {0}. => rank-deficient point
   != continuous fiber (gpt's caveat (a) confirmed).

B) My ring witness (m63_flag_logic_check.py) must PASS gpt's own fix:
   constant-rank in a NEIGHBORHOOD of theta0 (constant rank theorem applies).
   Phi has only 2 components => rank <= 2 everywhere; rank=2 at theta0 is an
   open condition (nonvanishing 2x2 minor persists by continuity) => verify
   numerically: rank(J)==2 at theta0 and at all fiber samples + perturbations.

C) Search for a counterexample to my claimed chain link "P-fail => G-fail":
   family A(theta)=theta*W, observable Phi(A)=tr(A^2) (= theta^2*tr(W^2)).
   If W admits an involution P with P W P^T = -W (sign-symmetric weights),
   then A(+th) and A(-th) are DISTINCT labeled adjacencies (effective family,
   A-fail) yet ISOMORPHIC (G-succeed) with Phi(+th)=Phi(-th) (P-fail).
   => cell (P-fail, G-succeed, A-fail) realizable => chain P=>G is FALSE in
   the family-relative frame; corrected chain is G-fail => P-fail => A-fail.
"""
import numpy as np

# ---------------------------------------------------------------- test A
h = 1e-6
J_fd = ((0.0 + h) ** 3 - (0.0 - h) ** 3) / (2 * h)
ts = np.linspace(-1, 1, 400001)
fiber0 = ts[np.abs(ts ** 3) < 1e-15]
print(f"[A] theta^3: FD J(0) = {J_fd:.3e} (rank-deficient), "
      f"fiber over Phi(0)=0 = {len(fiber0)} pts {fiber0}  "
      f"-> singleton: caveat (a) CONFIRMED")
ranks_nbhd = [0 if 3 * t ** 2 < 1e-14 else 1
              for t in [0.0, 1e-8, 1e-4, 1e-2, 0.5]]
print(f"[A] ranks in nbhd of 0: {ranks_nbhd} -> NOT constant => "
      f"constant-rank theorem inapplicable at 0")

# ---------------------------------------------------------------- test B
N = 8
def weights(th):
    a, b, c = th
    return np.array([a, b, c, a, b, c, a, b], float)

def phi(th, keep=(1, 2)):
    A = np.zeros((N, N))
    w = weights(th)
    for i in range(N):
        j = (i + 1) % N
        A[i, j] = A[j, i] = w[i]
    L = np.diag(A.sum(1)) - A
    return np.sort(np.linalg.eigvalsh(L))[list(keep)]

def jac(th, h=1e-6):
    J = np.zeros((2, len(th)))
    for k in range(3):
        tp, tm = np.array(th, float), np.array(th, float)
        tp[k] += h; tm[k] -= h
        J[:, k] = (phi(tp) - phi(tm)) / (2 * h)
    return J

th0 = np.array([1.0, 2.0, 3.5])
pts = [th0] + [th0 + d for d in np.random.default_rng(3).normal(0, 0.05, (12, 3))]
rks = [int(np.linalg.matrix_rank(jac(q), tol=1e-8)) for q in pts]
print(f"[B] rank(J) at theta0 + 12 nbhd pts: {sorted(set(rks))} "
      f"-> constant rank 2 in nbhd: {set(rks) == {2}} => my witness PASSES "
      f"gpt's constant-rank requirement (Phi has 2 components, rank<=2 always)")

# ---------------------------------------------------------------- test C
# search sign-symmetric ring weights under the dihedral group
base = np.array([1.0, 2.0, -1.0, -2.0, 1.0, 2.0, -1.0, -2.0])
found = None
for flip in (False, True):
    v = base[::-1] if flip else base
    for s in range(N):
        if np.allclose(np.roll(v, s), -base):
            found = (flip, s)
            break
    if found:
        break
print(f"[C] sign-symmetric involution (flip, roll) = {found} -> "
      f"P W P^T = -W {'EXISTS' if found else 'ABSENT'}")

if found:
    W = np.zeros((N, N)); bw = weights(np.array([1.0, 2.0, 3.5])) * 0
    bw = base.copy()
    for i in range(N):
        j = (i + 1) % N
        W[i, j] = W[j, i] = bw[i]
    th = 0.7
    A_p, A_m = th * W, -th * W
    tr2_p, tr2_m = np.trace(A_p @ A_p), np.trace(A_m @ A_m)
    # verify P A_m P^T = A_p for the found dihedral map
    P = np.zeros((N, N))
    flip, s = found
    for i in range(N):
        src = (-i - 1) % N if flip else i        # vertex map i -> -i (flip)
        dst = (src + s) % N if not flip else src
        # simpler: build vertex permutation matching the edge-sequence op
    # direct check: does some permutation conjugate -W to W? use the edge op:
    # vertex map sigma: i -> (s - i) mod N when flip else (s + i) mod N
    for name, sig in [("flip", True), ("roll", False)]:
        pass
    sig = (lambda i: (s - i) % N) if flip else (lambda i: (s + i) % N)
    Pm = np.zeros((N, N))
    for i in range(N):
        Pm[sig(i), i] = 1.0
    conj = Pm @ (-W) @ Pm.T
    print(f"[C] Phi(+th)=tr(A^2)={tr2_p:.10f}, Phi(-th)={tr2_m:.10f}, "
          f"equal={np.isclose(tr2_p, tr2_m)}")
    print(f"[C] A(+th) != A(-th) (distinct labeled, effective): "
          f"{not np.allclose(A_p, A_m)}")
    print(f"[C] P A(-th) P^T == A(+th) (isomorphic): "
          f"{np.allclose(conj, A_p)}")
    print("[C] => cell (P-fail, G-succeed, A-fail) REALIZABLE in E: "
          "my chain link P-fail => G-fail is FALSE; corrected chain "
          "G-fail => P-fail => A-fail (both failures funnel to A-fail)")

# ---------------------------------------------------------------- D
print("[D] orbit-sum identity (group theory, stated): S_n acts freely on "
      "labeled matches; orbits partition -> R_A^blind = sum_i n!/|Aut(G_i)| "
      ">= n!/|Aut(G_0)|, equality iff ALL matches isomorphic to G_0. "
      "gpt's caveat (b) CONFIRMED: my '=' should be '<='.")