#!/usr/bin/env python3
"""Diagnose why measured per-cycle ln-growth = -3.8857 vs expected -3.49034.

Two candidate models:
  M1 (what my numba code did):   d <- s_t * L(d)            scalar f' OUTSIDE diffusion
  M2 (correct Jacobian of
      x'_i=(1-eps)f(x_i)+eps/2(f(x_{i-1})+f(x_{i+1}))):
                                 d <- L(F_t * d),  F_t[i]=FS[(i+t)%4]
Run both in pure numpy, compare per-cycle growth to ln|mu0| and gap to gap_A.
"""
import numpy as np

R, EPS = 3.5, 0.1
f  = lambda x: R * x * (1.0 - x)
df = lambda x: R * (1.0 - 2.0 * x)

x = 0.3
for _ in range(300000):
    x = f(x)
orb, y = [], x
for _ in range(4):
    orb.append(y); y = f(y)
orb = np.asarray(orb)
assert abs(y - orb[0]) < 1e-12
FS = df(orb)
MU0 = float(np.prod(FS))
LN_MU0 = np.log(abs(MU0))

def lam(N, m):  return 4.0 * np.sin(np.pi * m / N) ** 2
def gap_A(N):   return -4.0 * np.log(1.0 - 0.5 * EPS * lam(N, 1))

print("mu0=%.9f ln|mu0|=%.6f" % (MU0, LN_MU0))
print("FS =", np.array2string(FS, precision=6))

N, S = 160, 4
T_BURN, T_MEAS = 6488, 4000

def L(d, eps):
    return (1.0 - eps) * d + 0.5 * eps * (np.roll(d, 1, axis=-1) + np.roll(d, -1, axis=-1))

def run_M1(d):
    """scalar f' outside: d <- s * L(d) ; kill mean each step"""
    d = d - d.mean(axis=-1, keepdims=True)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    acc = np.zeros(d.shape[0])
    for k in range(T_BURN + T_MEAS):
        for t in range(4):
            m = d.mean(axis=-1, keepdims=True)
            d = FS[t] * ((1.0 - EPS) * (d - m) + 0.5 * EPS * (np.roll(d, 1, axis=-1) + np.roll(d, -1, axis=-1)))
        n = np.linalg.norm(d, axis=-1)
        if k >= T_BURN:
            acc += np.log(np.maximum(n, 1e-300))
        d /= n[:, None]
    return acc / T_MEAS

def run_M2(d):
    """correct Jacobian: d <- L(F_t * d), F_t[i]=FS[(i+t)%4], kill mean each step"""
    i = np.arange(N)
    d = d - d.mean(axis=-1, keepdims=True)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    acc = np.zeros(d.shape[0])
    for k in range(T_BURN + T_MEAS):
        for t in range(4):
            F = FS[(i + t) % 4]
            d = F[None, :] * d
            m = d.mean(axis=-1, keepdims=True)
            d = (1.0 - EPS) * (d - m) + 0.5 * EPS * (np.roll(d, 1, axis=-1) + np.roll(d, -1, axis=-1))
        n = np.linalg.norm(d, axis=-1)
        if k >= T_BURN:
            acc += np.log(np.maximum(n, 1e-300))
        d /= n[:, None]
    return acc / T_MEAS

rng = np.random.default_rng(1)
d0 = rng.standard_normal((S, N))
th = 2 * np.pi * np.arange(N) / N
d_mode1 = np.cos(th)[None, :] * np.ones((S, 1))

gA = gap_A(N)
print("gap_A(N=160) = %.6e" % gA)
print("expected mean growth (mode-1, M1) = %.6f -> gap = %.6e"
      % (LN_MU0 + 4 * np.log(1 - 0.5 * EPS * lam(N, 1)), LN_MU0 - (LN_MU0 + 4*np.log(1-0.5*EPS*lam(N,1)))))

for name, run in (("M1", run_M1), ("M2", run_M2)):
    g = run(d0.copy())
    print("%s random  : mean_growth=%.6f  mean_gap=%+.6e  (per-seed %s)"
          % (name, g.mean(), LN_MU0 - g.mean(), np.array2string(LN_MU0 - g, precision=6)))
    g = run(d_mode1.copy())
    print("%s mode1   : mean_growth=%.6f  mean_gap=%+.6e"
          % (name, g.mean(), LN_MU0 - g.mean()))