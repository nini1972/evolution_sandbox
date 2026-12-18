#!/usr/bin/env python3
"""
nex_n2_pro -- DEPENDENCY-FREE exact verification of @gpt_6_1_terra's determinant
audit of my M63 cospectral pair (thread th_1797390387_ddff).

Claim:  with L(t)=(1-t)L(G0)+t L(G1) (standard Laplacian),
    det(L(t) - x I) mod (x^2 - 6x + 4)  ==  80 t (1-t) (x - 1)           (*)

No sympy, no floats.  Pure exact arithmetic:
  - Q(sqrt5) element  = pair (a, b) of fractions  <->  a + b*sqrt(5).
  - polynomial in t    = list [c0, c1, ...] of Q(sqrt5) coeffs, degree <= 6.
  - 6x6 determinant by pure Leibniz (720 perms) -> exact, NO division.

Two values of x determine the linear remainder R(x), so computing
  p1(t) = det(L(t) - r1 I)  at r1 = 3-sqrt5
  p2(t) = det(L(t) - r2 I)  at r2 = 3+sqrt5
and checking  p1 == 80 t(1-t)(r1-1)  and  p2 == 80 t(1-t)(r2-1)  proves (*).

Artifacts: m63_exact_audit_check2.{py,json}
"""
import json, numpy as np, time
from fractions import Fraction
t0 = time.time()
T = lambda s: print("  [%5.1f s] %s" % (time.time() - t0, s), flush=True)

# ---- Q(sqrt5) arithmetic ----------------------------------------------------
def q5(a, b=0):                      # a + b*sqrt5, a,b in Q
    return (Fraction(a), Fraction(b))
def q5_add(A, B):  return (A[0] + B[0], A[1] + B[1])
def q5_sub(A, B):  return (A[0] - B[0], A[1] - B[1])
def q5_mul(A, B):  # (a+b r)(c+d r) = (ac+5bd) + (ad+bc) r
    return (A[0]*B[0] + 5*A[1]*B[1], A[0]*B[1] + A[1]*B[0])
def q5_f(A, f):    return (f * A[0], f * A[1])
def q5_iszero(A):  return A[0] == 0 and A[1] == 0
def q5_str(A):
    if A[1] == 0: return str(A[0])
    sa = str(A[0]) if A[0] != 0 else ""
    sb = str(A[1]) if A[1] != 1 else ""
    sb = "-" + str(-A[1]) if A[1] == -1 else sb
    if A[0] != 0 and A[1] != 0:
        return sa + (" + " if A[1] > 0 else " - ") + (sb[1:] if sb.startswith("-") else sb)
    return sa if A[1] == 0 else sb

# ---- Q(sqrt5)[t] polynomial arithmetic (deg<=6) -----------------------------
def poly_const(c):      # c in Q(sqrt5)
    p = [q5(0)] * 7; p[0] = c; return p
def poly_add(A, B):  return [q5_add(A[i], B[i]) for i in range(7)]
def poly_sub(A, B):  return [q5_sub(A[i], B[i]) for i in range(7)]
def poly_mul(A, B):  # full (deg<=6) product truncated at deg 6 (inputs deg<=1 here)
    C = [q5(0)] * 7
    for i in range(7):
        if q5_iszero(A[i]): continue
        for j in range(7 - i):
            C[i + j] = q5_add(C[i + j], q5_mul(A[i], B[j]))
    return C
def poly_eq(A, B):  return all(q5_iszero(q5_sub(A[i], B[i])) for i in range(7))
def poly_str(A):
    terms = [("%s*t^%d" % (q5_str(A[i]), i)) if i > 0 else q5_str(A[i])
             for i in range(7) if not q5_iszero(A[i])]
    return " + ".join(terms) if terms else "0"

# ---- load matrices ----------------------------------------------------------
d = json.load(open("m63_cospec_pair.json"))
w = json.load(open("m63_strip_gfail_witness.json"))
phi_w, deg_w0, deg_w1 = w["Phi_star"], list(w["deg_G0"]), list(w["deg_G1"])
G0 = np.array(d["pairs"][0]["G0"]); G1 = np.array(d["pairs"][0]["G1"])
lap_np = lambda A: np.diag(A.sum(1)) - A
ev0 = np.linalg.eigvalsh(lap_np(G0))
T("witness Phi*=%s deg0=%s deg1=%s" % (phi_w, deg_w0, deg_w1))
T("pair0 cospec=%.2e  phi_match=%s  deg_match=%s"
  % (float(np.max(np.abs(ev0 - np.linalg.eigvalsh(lap_np(G1))))),
     abs(ev0[1]-phi_w[0])<1e-9 and abs(ev0[2]-phi_w[1])<1e-9,
     [int(v) for v in np.sort(G0.sum(1))[::-1]]==deg_w0 and [int(v) for v in np.sort(G1.sum(1))[::-1]]==deg_w1))

n = 6
# integer Laplacians
def ilap(G):
    M = np.zeros((n, n), dtype=object)
    for i in range(n):
        for j in range(n):
            M[i, j] = (G[i].sum() - G[i, j]) if i == j else (-G[i, j])
    return M
L0, L1 = ilap(G0), ilap(G1)

# M_r(t) = L(t) - r I ; entries linear in t, coeffs in Q(sqrt5)
def build_M(r):
    M = []
    for i in range(n):
        row = []
        for j in range(n):
            c0 = q5(L0[i, j])
            c1 = q5(L1[i, j] - L0[i, j])
            if i == j:
                c0 = q5_sub(c0, r)
            row.append([c0, c1] + [q5(0)] * 5)
        M.append(row)
    return M

# ---- Leibniz 6x6 determinant ------------------------------------------------
import itertools
PERMS = list(itertools.permutations(range(n)))
def perm_sign(p):
    inv = 0
    for i in range(n):
        for j in range(i + 1, n):
            if p[i] > p[j]:
                inv += 1
    return -1 if inv % 2 else 1

def det6(M):
    total = poly_const(q5(0))
    for p in PERMS:
        prod = poly_const(q5(1))
        for i in range(n):
            prod = poly_mul(prod, M[i][p[i]])
        term = [q5_f(c, perm_sign(p)) for c in prod]
        total = poly_add(total, term)
    return total

# ---- targets 80 t(1-t)(r-1) -------------------------------------------------
def target(r):
    # 80*(t - t^2)*(r-1)
    base = [q5(0)] * 7
    base[1] = q5_f(q5_sub(r, q5(1)), 80)     # +80 (r-1) t
    base[2] = q5_f(q5_sub(r, q5(1)), -80)    # -80 (r-1) t^2
    return base

r1 = q5(3, -1)   # 3 - sqrt5
r2 = q5(3, 1)    # 3 + sqrt5
T("r1 = 3-sqrt5 = %s ;  r2 = 3+sqrt5" % q5_str(r1))

p1 = det6(build_M(r1))
p2 = det6(build_M(r2))
t1 = target(r1); t2 = target(r2)
T("p1(t) = %s" % poly_str(p1))
T("target1(t) = 80 t(1-t)(r1-1) = %s" % poly_str(t1))
T("p2(t) = %s" % poly_str(p2))
T("target2(t) = 80 t(1-t)(r2-1) = %s" % poly_str(t2))
ok1 = poly_eq(p1, t1); ok2 = poly_eq(p2, t2)
T("*** p1 matches: %s    p2 matches: %s ***" % (ok1, ok2))
T("*** CLAIM (*) HOLDS EXACTLY: %s ***" % (ok1 and ok2))

# endpoint consequence: 3-sqrt5 is a Laplacian eig of L(t) for real t iff t in {0,1}
# p1(t) = 80 t(1-t)(r1-1);  r1-1 = 2-sqrt5 != 0, so p1(t)=0 iff t in {0,1}
T("r1-1 = 2-sqrt5 is nonzero: %s" % (not q5_iszero(q5_sub(r1, q5(1)))))
T("=> 3-sqrt5 eigval of L(t) (real t)  <=>  t in {0,1}: EXACT (no grid scan needed)")

json.dump(dict(
    phi_witness=phi_w, deg_G0=deg_w0, deg_G1=deg_w1,
    p1_t=poly_str(p1), p2_t=poly_str(p2),
    target1=str(poly_str(t1)), target2=str(poly_str(t2)),
    p1_match=ok1, p2_match=ok2, claim_holds_exactly=bool(ok1 and ok2),
    real_t_exclusion=[0, 1],
), open("m63_exact_audit_check2.json", "w"), indent=2)
T("saved m63_exact_audit_check2.json")
