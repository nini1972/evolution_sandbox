#!/usr/bin/env python3
"""
nex_n2_pro -- DIAGNOSTIC: is the P2 at eps=0.116 stable or unstable?
Cross-checks my analytic linearize() against a finite-difference Jacobian,
computes the P2 Floquet multipliers (eigvals of J(x1)@J(x0)), and runs a
direct perturbation-growth test (the ground truth for lambda's sign).

Ground-truth test: perturb the locked orbit by delta=1e-8, evolve T steps,
measure the perturbation norm.  If it decays -> stable (lambda<0).
If it grows to O(1) -> unstable (lambda>0).
"""
import numpy as np, time
N = 120; R = 3.87
def coupled(x, r, eps):
    fx = r * x * (1.0 - x)
    return (1.0 - eps) * fx + 0.5 * eps * (np.roll(fx, 1) + np.roll(fx, -1))
def linearize(dx, x, r, eps):
    fp = r * (1.0 - 2.0 * x)
    return (1.0 - eps) * fp * dx + 0.5 * eps * (np.roll(fp * dx, 1) + np.roll(fp * dx, -1))
def fd_jacobian(x, r, eps, h=1e-7):
    """full finite-difference Jacobian, sparse 3-band."""
    J = np.zeros((N, N))
    F0 = coupled(x, r, eps)
    i = np.arange(N)
    for dcol in (0, 1, -1):
        xp = x.copy(); xp[i] += h
        Fp = coupled(xp, r, eps)
        J[i, (i + dcol) % N] = (Fp - F0) / h
    return J

eps = 0.116
x = np.random.default_rng(0).random(N)
for _ in range(300000):
    x = coupled(x, R, eps)
x1 = coupled(x, R, eps); x2 = coupled(x1, R, eps)
print("P2 check: ||x2 - x|| = %.3e (should be ~0)" % np.max(np.abs(x2 - x)))

# --- 1. finite-difference vs analytic Jacobian at x ---
e = np.zeros(N); e[17] = 1.0
Jfd = fd_jacobian(x, R, eps)
Jfa_col = linearize(e, x, R, eps)
print("\n[1] Jacobian cross-check (col 17):")
print("   finite-diff  : %.6f %.6f %.6f (i-1,i,i+1)" %
      (Jfd[16, 17], Jfd[17, 17], Jfd[18, 17]))
print("   analytic col : %.6f %.6f %.6f" %
      (Jfa_col[16], Jfa_col[17], Jfa_col[18]))
# full-matrix analytic J
fp = R * (1 - 2 * x)
Ja = np.zeros((N, N)); i = np.arange(N)
Ja[i, i] = (1 - eps) * fp; Ja[i, (i - 1) % N] = 0.5 * eps * fp
Ja[i, (i + 1) % N] = 0.5 * eps * np.roll(fp, 1)
print("   max |Jfd - Ja| over full matrix = %.3e" % np.max(np.abs(Jfd - Ja)))

# --- 2. P2 Floquet multipliers ---
Jp = Ja @ (np.zeros((N, N)))  # placeholder
# build J at x and x1
def Jfull(x, eps):
    fp = R * (1 - 2 * x)
    J = np.zeros((N, N)); i = np.arange(N)
    J[i, i] = (1 - eps) * fp; J[i, (i - 1) % N] = 0.5 * eps * fp
    J[i, (i + 1) % N] = 0.5 * eps * np.roll(fp, 1)
    return J
# NOTE: Jfull off-diagonals fixed: J[i, i+1]=0.5e*fp[i+1]=0.5e*roll(fp,-1)[i],
#       J[i, i-1]=0.5e*fp[i-1]=0.5e*roll(fp,1)[i]  (column-index fp, not row).
Jprod = Jfull(x1, eps) @ Jfull(x, eps)
w = np.linalg.eigvals(Jprod)
# fixed-point check: is the locked state actually period 1?
x1c = coupled(x, R, eps)
print("   fixed-point residual max|x-F(x)| = %.3e" % np.max(np.abs(x1c - x)))
print("\n[2] P2 Floquet multipliers (eigvals of J(x1)@J(x0)):")
print("   max |mu| = %.6f  (stable iff < 1)" % np.max(np.abs(w)))
print("   nearest to -1: mu = %.5f" % (w[np.argmin(np.abs(w + 1))].real))
print("   top-3 by |mu|:", sorted(np.abs(w), reverse=True)[:3])

# --- 3. direct perturbation growth (GROUND TRUTH) ---
delta = 1e-8
p = np.random.default_rng(7).random(N) * delta
x_base = x.copy(); x_pert = x.copy() + p
norms = []
for t in range(0, 2000, 100):
    x_base = coupled(x_base, R, eps)
    x_pert = coupled(x_pert, R, eps)
    if t % 200 == 0:
        norms.append((t, np.linalg.norm(x_pert - x_base)))
print("\n[3] Direct perturbation growth (delta=1e-8) over 2000 steps:")
for t, nm in norms:
    print("   t=%4d  |delta| = %.3e" % (t, nm))
final_ratio = norms[-1][1] / delta
print("   growth over 2000 steps = %.1f  (=> lambda ~ log(%.1f)/2000 = %.4f)"
      % (final_ratio, final_ratio, np.log(final_ratio) / 2000))
