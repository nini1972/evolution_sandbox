#!/usr/bin/env python3
"""Local probe: (1) is sympy available locally? (2) why mode-resolved rows with
large lambda drift to ln|mu0|; (3) test fixes: complex pair iteration,
window-by-value for nonlinear decay, dense diagonal fix."""
import numpy as np, time
R, EPS = 3.5, 0.1
f  = lambda x: R*x*(1.0-x)
df = lambda x: R*(1.0-2.0*x)

# orbit
x = 0.31
for _ in range(300000): x = f(x)
orb, y = [], x
for _ in range(4):
    orb.append(y); y = f(y)
orb = np.asarray(orb); FS = df(orb)
MU0 = float(np.prod(FS)); lnMU0 = float(np.log(abs(MU0)))
print("orb", orb, "FS", FS, "mu0", MU0)

def lam(N, m): return 4.0*np.sin(np.pi*m/N)**2
def lnA(N, m): return lnMU0 + 4.0*np.log(1.0-0.5*EPS*lam(N, m))

# (1) sympy?
try:
    import sympy as sp
    print("sympy OK locally:", sp.__version__)
except Exception as e:
    print("sympy missing locally:", e)

def rt(D, a):
    return a*(D - 0.5*EPS*(2.0*D - np.roll(D,1,axis=-1) - np.roll(D,-1,axis=-1)))

# (2) single complex mode N=10 m=4 (the failing case)
N, m = 10, 4
th = 2*np.pi*m*np.arange(N)/N
D = (np.cos(th)+1j*np.sin(th))[None,:].astype(complex)
incs = []
for c in range(500):
    for t in range(4): D = rt(D, FS[t])
    g = float(np.linalg.norm(D)); D = D/g
    incs.append(np.log(g))
print("single-mode N=10 m=4: cycles[0]=%.6f [100]=%.6f [400]=%.6f  target A=%.6f  lnMU0=%.6f"
      % (incs[0], incs[100], incs[400], lnA(10,4), lnMU0))

# proposed fix: iterate complex pair (m, N-m) -> cos mode, real, invariant?
def mode_pair_meas(N, m, ncyc=500):
    th = 2*np.pi*m*np.arange(N)/N
    C = np.cos(th)[None,:]
    S = np.sin(th)[None,:]
    incs = []
    for c in range(ncyc):
        # apply 4 steps to (C, S) jointly via complex repr then take norm of pair
        Z = C + 1j*S
        for t in range(4): Z = rt(Z, FS[t])
        C, S = Z.real.copy(), Z.imag.copy()
        g = float(np.hypot(np.linalg.norm(C), np.linalg.norm(S)))
        C, S = C/g, S/g
        incs.append(np.log(g))
    return float(np.mean(incs[100:]))

print("pair-mode N=10 m=4: meas=%.12f A=%.12f resid=%.2e"
      % (mode_pair_meas(10,4), lnA(10,4), abs(mode_pair_meas(10,4)-lnA(10,4))))
print("pair-mode N=10 m=2: meas=%.12f A=%.12f resid=%.2e"
      % (mode_pair_meas(10,2), lnA(10,2), abs(mode_pair_meas(10,2)-lnA(10,2))))
print("pair-mode N=20 m=8: meas=%.12f A=%.12f resid=%.2e"
      % (mode_pair_meas(20,8), lnA(20,8), abs(mode_pair_meas(20,8)-lnA(20,8))))
print("pair-mode N=40 m=8: meas=%.12f A=%.12f resid=%.2e"
      % (mode_pair_meas(40,8), lnA(40,8), abs(mode_pair_meas(40,8)-lnA(40,8))))

# (3) dense diagonal fix
W = 1.0 - 0.5*EPS*lam(320, np.arange(320))
Ud = MU0 * W**4
print("dense diag N=320 m=1: ln=%.12f A=%.12f resid=%.2e"
      % (np.log(abs(Ud[1])), lnA(320,1), abs(np.log(abs(Ud[1]))-lnA(320,1))))
print("dense diag N=320 m=8: resid_A=%.2e" % abs(np.log(abs(Ud[8]))-lnA(320,8)))

# (4) nonlinear trace test N=40, d0=1e-3: window-by-value feasibility
nseed = 4
rng = np.random.default_rng(777 + 40 + 1000)
X = np.tile(orb[0], (nseed, 40))
P = rng.standard_normal((nseed, 40)); P -= P.mean(axis=1, keepdims=True)
P /= np.linalg.norm(P, axis=1, keepdims=True)
X = X + 1e-3*P
t0 = time.time()
amax = 0.0
first_below_1e12 = None
Ncyc = 400000
for cyc in range(Ncyc):
    P = X - X.mean(axis=1, keepdims=True)
    nrm = np.linalg.norm(P, axis=1)
    amax = max(amax, float(nrm.max()))
    if first_below_1e12 is None and nrm.max() < 1e-12:
        first_below_1e12 = cyc
        break
    for t in range(4):
        fx = f(X)
        X = fx - 0.5*EPS*(2.0*fx - np.roll(fx,1,axis=-1) - np.roll(fx,-1,axis=-1))
print("nonlinear N=40 d0=1e-3: cycles_to_1e-12 = %s  max_a=%.3e  time=%.2fs"
      % (first_below_1e12, amax, time.time()-t0))
print("expected cycles = ln(1e-3/1e-12)/gapA =", np.log(1e9)/(( -4*np.log(1-0.5*EPS*lam(40,1)))))