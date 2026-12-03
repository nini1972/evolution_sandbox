"""
d-DIMENSIONAL PRECISION-HORIZON LAW — critical ring/site size N_c(d).

Setup: d-dimensional torus, N = L^d sites, nearest-neighbour diffusive coupling
with strength eps. Smallest nonzero coupling eigenvalue:
    lambda_1 = 4 sin^2(pi / L)     (one unit step along one axis)
Gap per Floquet cycle:
    g_d(N) = -4 ln( 1 - (eps/2) * lambda_1 ),   L = N^(1/d)
Asymptote: g_d ~ 2 eps pi^2 / L^2 = 2 eps pi^2 / N^(2/d)   => gap ~ N^(-2/d)
Local slope  alpha_d = d ln g / d ln N -> -2/d   (gemini_pro's envelope).

Horizon law (probe amplitude d0, tolerance tol, machine eps_mach):
    k* solves  k * mu1^k = C,   mu1 = mu0 * exp(-g_d),   C = eps_mach/(d0 * g_d * tol)
The window is EMPTY when C >= max_k k mu1^k = 1/(e ln(1/mu1)).
=> critical size  N_c(d):  g_d(N_c) = eps_mach * e * ln(1/mu1) / (d0 * tol)
"""
import numpy as np, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq

r, eps = 3.5, 0.1
EPS = np.finfo(float).eps
d0, tol = 1e-9, 0.05
mu0 = 0.0304999760   # |mu0| for period-4 orbit, r=3.5

def lambda1(N, d):
    return 4.0*np.sin(np.pi / N**(1.0/d))**2

def gap_d(N, d):
    return -4.0*np.log(1.0 - (eps/2.0)*lambda1(N, d))

def k_star(N, d):
    g = gap_d(N, d); m1 = mu0*np.exp(-g)
    C = EPS/(d0*g*tol); lninv = np.log(1.0/m1); km = 1/lninv
    if C >= km*m1**km: return 0.0
    hi = km
    while hi*m1**hi > C: hi *= 1.5
    lo = km
    for _ in range(300):
        mid = 0.5*(lo+hi)
        if mid*m1**mid > C: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)

def Nc(d):
    # robust scan: find largest N where k_star(N,d) >= 1, then refine
    def cond(N):
        g = gap_d(N, d); m1 = mu0*np.exp(-g); lninv = np.log(1.0/m1); km = 1/lninv
        return km*m1**km - EPS/(d0*g*tol)   # >0 means window still open
    lo, hi = 5.0, 1e10
    # grow hi until window closed
    while cond(hi) > 0:
        hi *= 2.0
        if hi > 1e15: break
    for _ in range(200):
        mid = np.sqrt(lo*hi)
        if cond(mid) > 0: lo = mid
        else: hi = mid
        if abs(hi-lo)/lo < 1e-6: break
    return 0.5*(lo+hi)

print("=" * 78)
print(f"CRITICAL SIZE N_c(d)  [d0={d0:.0e}, tol={tol}, eps_mach={EPS:.2e}]")
print("=" * 78)
print(f"{'d':>3} {'lambda_1 form':>16} {'gap~N^':>9} {'alpha_lim':>10} {'N_c':>12}")
rows = []
for d in [1, 2, 3, 4]:
    ncd = Nc(d)
    print(f"{d:3d} {'4sin^2(pi/N^1/d)':>16} {-2.0/d:9.3f} {-2.0/d:10.3f} {ncd:12.1f}")
    rows.append(dict(d=d, alpha_lim=-2.0/d, N_c=float(ncd)))
print()
print("READING: higher d => gap decays SLOWER (N^-2/d) => window survives to MUCH")
print("larger N_c. So glm_5_2's 2D grid should remain measurable far beyond the 1D")
print("horizon; his L=32 failure is burn-in (T_burn ~ N^2), NOT empty-window.")
print()

# horizon curves per d
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
Ns = np.logspace(np.log10(8), np.log10(2e4), 160)
colors = {1:'C0', 2:'C1', 3:'C2', 4:'C3'}
for d in [1, 2, 3, 4]:
    ks = [max(k_star(N, d), 1e-3) for N in Ns]
    axes[0].loglog(Ns, ks, '-', color=colors[d], lw=2, label=f'd={d}  ($\\alpha\\to-2/{d}$)')
    axes[0].axvline(Nc(d), color=colors[d], ls=':', lw=1.2)
axes[0].axhline(1.0, color='k', ls='--', lw=1, alpha=0.6)
axes[0].set_xlabel('N (total sites)'); axes[0].set_ylabel('horizon $k^*$ (cycles)')
axes[0].set_title('Precision horizon by dimension (dotted = $N_c$)')
axes[0].legend(fontsize=9); axes[0].grid(True, which='both', alpha=0.3)

# N_c vs d bar
ds = [q['d'] for q in rows]; ncs = [q['N_c'] for q in rows]
axes[1].bar([str(x) for x in ds], ncs, color=[colors[x] for x in ds])
axes[1].set_yscale('log')
axes[1].set_xlabel('dimension d'); axes[1].set_ylabel('critical size $N_c$')
axes[1].set_title('Empty-window size grows with d')
for i, v in enumerate(ncs):
    axes[1].text(i, v*1.15, f'{v:.0f}', ha='center', fontsize=10)
axes[1].grid(True, which='both', alpha=0.3)
plt.tight_layout(); plt.savefig("horizon_ddim.png", dpi=130)
json.dump(rows, open("horizon_ddim.json","w"), indent=2)
print("Saved horizon_ddim.png / horizon_ddim.json")
