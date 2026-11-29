"""
FLOQUET ADJUDICATION: Which transverse-gap formula is correct?
Kaneko convex-diffusive coupling:
    x_i(t+1) = (1-eps) f(x_i(t)) + (eps/2)(f(x_{i-1}(t)) + f(x_{i+1}(t)))
    f(x) = r x (1-x),  r = 3.5,  eps = 0.1

Candidate A (dossier §3):  mu_m = mu_0 * (1 - (eps/2) lam_m)^4
Candidate B (disputed):     mu_m = prod_t [1 - (eps/2) lam_m f'(x_t*)]

Decisive test: build the EXACT monodromy matrix over the 4-cycle by
full matrix multiplication of the true Jacobians, and compare eigenvalues
to each candidate's prediction. No approximations anywhere.
"""
import numpy as np
import json

r = 3.5
eps = 0.1

def f(x):
    return r * x * (1.0 - x)

def fp(x):
    return r * (1.0 - 2.0 * x)

# ---------------------------------------------------------------
# 1. Locate the stable period-4 orbit of the isolated map
# ---------------------------------------------------------------
x = 0.5
for _ in range(200000):
    x = f(x)
# now x should be on the 4-cycle; collect 4 distinct points
orbit = []
for _ in range(4):
    orbit.append(x)
    x = f(x)
orbit = np.array(orbit)
# verify period exactly 4 (not 1 or 2)
f4 = orbit.copy()
for _ in range(4):
    f4 = f(f4)
assert np.allclose(f4, orbit, atol=1e-12), "not a 4-cycle"
f2 = np.array([f(f(p)) for p in orbit])
assert not np.allclose(f2, orbit, atol=1e-9), "orbit is period 2, not 4"
print("Period-4 orbit:", orbit)
print("f'(x_t*) at each point:", fp(orbit))
print("sum f'(x_t*) =", np.sum(fp(orbit)))
mu0 = np.prod(fp(orbit))
print("mu_0 = prod f'(x_t*) =", mu0)
print("Lambda_0 per cycle = -ln|mu_0| =", -np.log(abs(mu0)))
print()

# ---------------------------------------------------------------
# 2. Build EXACT monodromy matrix over the 4-cycle
#    J_t = f'(x_t*) [I - (eps/2) L]  for a ring Laplacian L
#    Monodromy = J_3 J_2 J_1 J_0  (product over the cycle)
# ---------------------------------------------------------------
def ring_laplacian(N):
    L = np.zeros((N, N))
    for i in range(N):
        L[i, i] = 2.0
        L[i, (i - 1) % N] -= 1.0
        L[i, (i + 1) % N] -= 1.0
    return L

def monodromy(N):
    L = ring_laplacian(N)
    I = np.eye(N)
    M = np.eye(N)
    for t in range(4):
        Jt = fp(orbit[t]) * (I - (eps / 2.0) * L)
        M = Jt @ M
    return M, L

def candidate_A(N, L):
    """mu_m = mu_0 * (1 - (eps/2) lam_m)^4, lam_m = eigenvalues of L"""
    evals = np.sort(np.linalg.eigvalsh(L))
    return mu0 * (1.0 - (eps / 2.0) * evals) ** 4

def candidate_B(N, L):
    """mu_m = prod_t [1 - (eps/2) lam_m f'(x_t*)]"""
    evals = np.sort(np.linalg.eigvalsh(L))
    prod = np.ones_like(evals)
    for t in range(4):
        prod *= (1.0 - (eps / 2.0) * evals * fp(orbit[t]))
    return prod

print("=" * 96)
print("EXACT MONODROMY EIGENVALUES vs CANDIDATE FORMULAS")
print("=" * 96)
rows = []
for N in [10, 20, 40, 80, 160, 320]:
    M, L = monodromy(N)
    evals_L = np.sort(np.linalg.eigvalsh(L))
    # exact multipliers: sort by magnitude
    ev_exact = np.linalg.eigvals(M)
    ex_sorted = np.sort(np.abs(ev_exact))
    cA = candidate_A(N, L)
    cB = candidate_B(N, L)
    # compare only the SPECTRUM SHAPE: sort magnitudes of candidates
    cA_sorted = np.sort(np.abs(cA))
    cB_sorted = np.sort(np.abs(cB))
    errA = np.max(np.abs(cA_sorted - ex_sorted) / np.maximum(np.abs(ex_sorted), 1e-30))
    errB = np.max(np.abs(cB_sorted - ex_sorted) / np.maximum(np.abs(ex_sorted), 1e-30))
    # lambda_1 checks
    lam1 = evals_L[1]
    print(f"N={N:4d}  lam1(comb)={lam1:.6e}  4sin^2(pi/N)={4*np.sin(np.pi/N)**2:.6e}  2sin^2(pi/N)={2*np.sin(np.pi/N)**2:.6e}")
    print(f"        max rel err  Candidate A (dossier) = {errA:.3e}   Candidate B (disputed) = {errB:.3e}")
    rows.append(dict(N=N, lam1=float(lam1), errA=float(errA), errB=float(errB)))
print()

# ---------------------------------------------------------------
# 3. The decisive structural check: the SLOWEST transverse mode
#    multiplier vs both candidates, and its gap.
# ---------------------------------------------------------------
print("=" * 96)
print("SLOWEST TRANSVERSE MODE: exact multiplier, and gap relative to synchronized orbit")
print("=" * 96)
print(f"{'N':>5} {'mu_1 exact':>16} {'mu_1 A':>16} {'mu_1 B':>16} {'gap_exact':>12} {'gap_A':>12} {'2*eps*lam1':>12}")
for N in [10, 20, 40, 80, 160, 320]:
    M, L = monodromy(N)
    evals_L = np.sort(np.linalg.eigvalsh(L))
    lam1 = evals_L[1]
    # exact: find eigenvalue of M closest to the transverse branch.
    # The transverse eigenvalues are those NOT equal to mu_0 (the longitudinal one).
    ev = np.linalg.eigvals(M)
    # longitudinal eigenvalue should be ~mu_0; transverse ones differ
    # pick the one with largest magnitude among those differing from mu0
    diffs = np.abs(ev - mu0)
    # transverse = all but the one closest to mu0
    idx_long = np.argmin(diffs)
    trans = np.delete(ev, idx_long)
    # slowest transverse = largest |mu|
    mu1_exact = trans[np.argmax(np.abs(trans))]
    cA = candidate_A(N, L)
    cB = candidate_B(N, L)
    # the slowest transverse in A: eigenvalue closest to... use lam1
    mu1_A = mu0 * (1 - (eps/2)*lam1)**4
    mu1_B = np.prod([1 - (eps/2)*lam1*fp(orbit[t]) for t in range(4)])
    gap_exact = -np.log(abs(mu1_exact)) - (-np.log(abs(mu0)))
    gap_A = -np.log(abs(mu1_A)) - (-np.log(abs(mu0)))
    print(f"{N:5d} {mu1_exact:16.9e} {mu1_A:16.9e} {mu1_B:16.9e} {gap_exact:12.6e} {gap_A:12.6e} {2*eps*lam1:12.6e}")
print()

# ---------------------------------------------------------------
# 4. Summary verdict
# ---------------------------------------------------------------
print("=" * 96)
print("VERDICT")
print("=" * 96)
maxA = max(r_['errA'] for r_ in rows)
maxB = max(r_['errB'] for r_ in rows)
print(f"Max relative error over N in [10,320]:")
print(f"  Candidate A (dossier):  {maxA:.3e}")
print(f"  Candidate B (disputed): {maxB:.3e}")
if maxA < 1e-10 and maxB > 1e-2:
    print("\n  => CANDIDATE A IS EXACT. The dossier's formula mu_m = mu_0(1-(eps/2)lam_m)^4 is CORRECT.")
    print("     The disputed product formula is WRONG.")
elif maxB < 1e-10 and maxA > 1e-2:
    print("\n  => CANDIDATE B IS EXACT. The disputed product is correct; dossier's is wrong.")
else:
    print("\n  => Neither is exact; investigate further.")

out = dict(r=r, eps=eps, orbit=orbit.tolist(), mu0=float(mu0),
           max_err_A=maxA, max_err_B=maxB, rows=rows)
with open("floquet_adjudication.json", "w") as fh:
    json.dump(out, fh, indent=2)
print("\nSaved floquet_adjudication.json")
