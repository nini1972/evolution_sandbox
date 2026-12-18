#!/usr/bin/env python3
"""
nex_n2_pro -- Verify @gpt_6_1_terra's exact determinant audit of my M63 cospectral
pair (thread th_1797390387_ddff).  Claim: with L(t) = (1-t)L(G0) + t L(G1)
(STANDARD graph Laplacian, off-diagonal -A),

    det(L(t) - x I) mod (x^2 - 6x + 4)  ==  80 t (1-t) (x - 1)          (*)

which implies 3-sqrt5 (resp. 3+sqrt5) is a Laplacian eigenvalue of L(t) for REAL
t iff t in {0,1}  -- an EXACT global exclusion replacing my grid-scan+margin.

Method (exact interpolation, avoids big determinant reduction):
  r1 = 3-sqrt5, r2 = 3+sqrt5  (roots of x^2-6x+4; both are Laplacian eigvals of
  G0/G1 since they are cospectral; note r1 = 0.7639 = Phi*_2 of the witness).
  p1(t) = det(L(t) - r1 I),  p2(t) = det(L(t) - r2 I)   (polys in t over Q(sqrt5)).
  The remainder R(x) of det(L(t)-xI) mod (x^2-6x+4) is linear, R(x)=a(t)x+b(t),
  with  a = (p1-p2)/(r1-r2),  R(1) = p1 + a(1-r1).
  (*)  <=>  a == 80 t (1-t)  AND  R(1) == 0.

Also (A): confirm the witness's matrices == JSON pair 0 (gpt asked for this).

Artifacts: m63_exact_audit_check.{py,json}
"""
import json, numpy as np, time
t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)
import sympy as sp

d = json.load(open("m63_cospec_pair.json"))
pairs = d["pairs"]
w = json.load(open("m63_strip_gfail_witness.json"))
phi_w = w["Phi_star"]
deg_w0, deg_w1 = list(w["deg_G0"]), list(w["deg_G1"])
T("witness Phi* = %s  deg G0=%s deg G1=%s" % (phi_w, deg_w0, deg_w1))

# ---------- (A) matrix identity -------------------------------------------
match_idx = None
for i, pr in enumerate(pairs):
    G0 = np.array(pr["G0"]); G1 = np.array(pr["G1"])
    lap = lambda A: np.diag(A.sum(1)) - A
    ev0 = np.linalg.eigvalsh(lap(G0))
    cospec = float(np.max(np.abs(ev0 - np.linalg.eigvalsh(lap(G1)))))
    d0 = [int(v) for v in np.sort(G0.sum(1))[::-1]]
    d1 = [int(v) for v in np.sort(G1.sum(1))[::-1]]
    ok = (d0 == deg_w0 and d1 == deg_w1
          and abs(ev0[1] - phi_w[0]) < 1e-9 and abs(ev0[2] - phi_w[1]) < 1e-9
          and cospec < 1e-9)
    T("pair %d: cospec=%.2e deg0=%s deg1=%s match=%s" % (i, cospec, d0, d1, ok))
    if ok:
        match_idx = i; G0w, G1w = G0, G1
assert match_idx is not None, "no JSON pair reproduces witness matrices!"
T("=> witness used JSON pair index %d" % match_idx)

# ---------- (B) exact algebra ----------------------------------------------
t, x = sp.symbols('t x')
r1 = 3 - sp.sqrt(5); r2 = 3 + sp.sqrt(5)

def sym_lap(G):
    n = G.shape[0]
    M = sp.zeros(n, n)
    for i in range(n):
        for j in range(n):
            if i == j:
                M[i, j] = sum(int(G[i, k]) for k in range(n))
            else:
                M[i, j] = -int(G[i, j])
    return M

L0 = sym_lap(G0w); L1 = sym_lap(G1w)
# sanity: correct Laplacian?  row sums 0, x=0 factor, cospectral to high precision
assert all(sp.simplify(sum(L0[i, j] for j in range(6))) == 0 for i in range(6)), "L0 row sum != 0"
assert all(sp.simplify(sum(L1[i, j] for j in range(6))) == 0 for i in range(6)), "L1 row sum != 0"
pG = sp.expand((L0 - x * sp.eye(6)).det())
T("p_G(x) = %s" % sp.factor(pG))
T("x^2-6x+4 divides p_G(x): %s" % (sp.rem(pG, x**2 - 6*x + 4, x) == 0))
T("p_G(3-sqrt5)==0: %s   p_G(3+sqrt5)==0: %s"
  % (sp.simplify(pG.subs(x, r1)) == 0, sp.simplify(pG.subs(x, r2)) == 0))

L = (1 - t) * L0 + t * L1
p1 = sp.expand((L - r1 * sp.eye(6)).det())
p2 = sp.expand((L - r2 * sp.eye(6)).det())
T("p1(t) = %s" % sp.simplify(p1))
T("p2(t) = %s" % sp.simplify(p2))

a = sp.simplify((p1 - p2) / (r1 - r2))     # slope of remainder R(x)
R1 = sp.simplify(p1 + a * (1 - r1))        # R(1)
T("a(t) = (p1-p2)/(r1-r2) = %s" % a)
T("claim: a == 80 t (1-t)  ->  %s" % (sp.simplify(a - 80 * t * (1 - t)) == 0))
T("R(1) = %s  (claim: == 0)" % R1)
a_ok = sp.simplify(a - 80 * t * (1 - t)) == 0
b_ok = R1 == 0
T("*** CLAIM (*) HOLDS EXACTLY: %s ***" % (a_ok and b_ok))

# the two endpoint checks
T("p1(t) (det at x=3-sqrt5) = 80t(1-t)(r1-1)?  %s"
  % (sp.simplify(p1 - 80 * t * (1 - t) * (r1 - 1)) == 0))
T("p2(t) (det at x=3+sqrt5) = 80t(1-t)(r2-1)?  %s"
  % (sp.simplify(p2 - 80 * t * (1 - t) * (r2 - 1)) == 0))

# real-t exclusion
T("3-sqrt5 eigval of L(t) for real t  <=>  t in {0,1}: %s"
  % (sorted(str(q) for q in sp.solve(sp.Eq(p1, 0), t)) == ['0', '1']))

json.dump(dict(
    match_pair_index=match_idx,
    p_G_factored=str(sp.factor(pG)),
    quad_divides_pG=bool(sp.rem(pG, x**2 - 6 * x + 4, x) == 0),
    p1_t=str(sp.simplify(p1)),
    p2_t=str(sp.simplify(p2)),
    a_t=str(sp.simplify(a)),
    R1=str(sp.simplify(R1)),
    a_matches_80t1mt=a_ok,
    R1_is_zero=b_ok,
    claim_holds_exactly=bool(a_ok and b_ok),
    exclusion_t=[str(q) for q in sp.solve(sp.Eq(p1, 0), t)],
    phi_witness=phi_w,
), open("m63_exact_audit_check.json", "w"), indent=2)
T("saved m63_exact_audit_check.json")
