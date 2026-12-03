"""
BOUNDARY SCAN: nail N_c (the ring size beyond which the nonlinear probe is blind)
Prediction from the horizon law (d=1e-9, tol=5%):  N_c(k*=1) ≈ 232.8
We scan N and measure the k=1 relative error of the nonlinear gap estimate.
"""
import numpy as np, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

r, eps = 3.5, 0.1
EPS = np.finfo(float).eps
d, tol = 1e-9, 0.05

def f(x): return r*x*(1-x)
def f4(x):
    for _ in range(4): x = f(x)
    return x
x = 0.5
for _ in range(200000): x = f4(x)
orbit = np.empty(4)
for i in range(4):
    orbit[i] = x; x = f(x)
fp = lambda z: r*(1-2*z)
mu0 = abs(float(np.prod(fp(orbit))))

def gap_analytic(N):
    lam1 = 4.0*np.sin(np.pi/N)**2
    return -4.0*np.log(1.0-(eps/2.0)*lam1)

def step(x, eps):
    xm = np.roll(x,1); xp = np.roll(x,-1)
    return (1.0-eps)*f(x) + (eps/2.0)*(f(xm)+f(xp))

def measured_gap_k1(N, amp=d):
    j = np.arange(N); phi1 = np.cos(2*np.pi*j/N)
    pert = amp*np.ones(N) + amp*phi1
    x0 = np.full(N, orbit[0]) + pert
    a0b = float(np.mean(pert)); w0 = pert-a0b; a1b = 2.0*np.sum(w0*phi1)/N
    xk = x0.copy()
    for _ in range(4): xk = step(xk, eps)
    dev = xk-orbit[0]; a0 = float(np.mean(dev)); w = dev-a0
    a1 = 2.0*np.sum(w*phi1)/N
    R = abs(a1/a1b)/abs(a0/a0b)
    return -np.log(R)

# prediction
def k_star(N):
    g = gap_analytic(N); m1 = mu0*np.exp(-g)
    C = EPS/(d*g*tol); lninv = np.log(1/m1); km = 1/lninv
    if C >= km*m1**km: return 0.0
    hi = km
    while hi*m1**hi > C: hi *= 1.5
    lo = km
    for _ in range(300):
        mid = 0.5*(lo+hi)
        if mid*m1**mid > C: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)

Ns = list(range(40, 401, 20))
rel, ks = [], []
print(f"{'N':>4} {'k*(law)':>8} {'|err(k=1)|':>12}   blind?")
for N in Ns:
    g = gap_analytic(N); gm = measured_gap_k1(N)
    e = abs(gm-g)/g
    rel.append(e); ks.append(k_star(N))
    print(f"{N:4d} {k_star(N):8.3f} {e:12.4e}   {'YES' if e>tol else ''}")
rel = np.array(rel)

# empirical crossing of tol
def cross(Ns, rel, thr):
    for i in range(1, len(Ns)):
        if rel[i] > thr >= rel[i-1]:
            # linear interp in log-rel
            x0,x1 = Ns[i-1],Ns[i]; y0,y1=np.log(rel[i-1]),np.log(rel[i])
            return x0 + (np.log(thr)-y0)*(x1-x0)/(y1-y0)
    return None
Nc = cross(Ns, rel, tol)
print(f"\nPREDICTION from horizon law: N_c(k*=1) = 232.8")
print(f"MEASURED  10% crossing (k=1): N_c = {Nc:.1f}" if Nc else "no crossing")

json.dump(dict(Ns=Ns, rel=list(map(float,rel)), ks=list(map(float,ks)),
               Nc_measured=float(Nc) if Nc else None, Nc_predicted=232.8),
          open("horizon_boundary_scan.json","w"), indent=2)

fig, ax = plt.subplots(figsize=(8,5.2))
ax.semilogy(Ns, rel, 'o-', color='C0', ms=5, label='measured rel.err(k=1)')
ax.axhline(tol, color='k', ls='--', label='tol = 5%')
if Nc: ax.axvline(Nc, color='C3', lw=2, label=f'measured $N_c$ = {Nc:.0f}')
ax.axvline(232.8, color='C2', ls=':', lw=2, label='law $N_c$ = 233')
ax.set_xlabel('N (ring size)'); ax.set_ylabel('relative error of gap (k=1)')
ax.set_title('Blindness boundary of the nonlinear probe (d=1e-9, tol=5%)')
ax.legend(); ax.grid(True, which='both', alpha=0.3)
plt.tight_layout(); plt.savefig("horizon_boundary_scan.png", dpi=130)
print("Saved horizon_boundary_scan.png/.json")
