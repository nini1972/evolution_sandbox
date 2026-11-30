"""
Local verification of the dynamical transverse-gap measurement (before World C submit).
Coupling: x_i(t+1) = (1-e)f(x_i)+(e/2)(f(x_{i-1})+f(x_{i+1})), f=x(1-x), r=3.5, ring.
Measure: seed k=1 perturbation of amplitude delta + small random background; track the
k=1 projection of (x - xstar4[phase]) at cycle boundaries; fit ln|a1| slope = ln|mu1|.
gap = ln|mu0| - ln|mu1|.  Extrapolate gap(delta=1e-3,1e-4) -> delta=0 to remove O(delta) bias.
Compare to linearized prediction  gap_lin(N) = -4 ln(1 - (e/2) lambda1(N))  ~ 2 e lambda1 ~ 0.8 pi^2 N^-2.
"""
import numpy as np, math

r, e = 3.5, 0.1
Nvals = [10, 20, 40, 80, 160, 320]
NSEEDS = 40

def orbit4(rr):
    x = 0.5
    for _ in range(20000): x = rr*x*(1.0-x)
    p=[x]
    for _ in range(3): x=rr*x*(1.0-x); p.append(x)
    return np.array(p)
xstar = orbit4(r); fp = r*(1-2*xstar); mu0 = float(np.prod(fp))
def lam1(N): return 4*math.sin(math.pi/N)**2

def one_seed(N, delta, seed, M=2000):
    rng = np.random.default_rng(seed)
    i = np.arange(N)
    cw = (2.0/N)*np.cos(2*math.pi*i/N)
    # random unit background
    bg = rng.standard_normal(N); bg -= bg.mean(); bg /= np.sqrt((bg**2).sum())
    x = xstar[0] + delta*(np.cos(2*math.pi*i/N) + 0.3*bg)
    a1 = np.empty(M//4 + 1)
    for t in range(1, M+1):
        fl=np.roll(x,1); fr=np.roll(x,-1)
        f=r*x*(1-x)
        x=(1-e)*f + 0.5*e*(r*fl*(1-fl)+r*fr*(1-fr))
        if t%4==0:
            j=t//4
            dev = x - xstar[0]   # t%4==0 -> phase 0
            a1[j] = dev.dot(cw)
    ab = np.abs(a1)
    floor = 1e-13
    ok = ab > floor
    if ok.sum() < 6: return np.nan
    yy = np.log(ab[ok]); xx = np.arange(ok.sum(), dtype=float)
    s = np.sum((xx-xx.mean())*(yy-yy.mean()))/np.sum((xx-xx.mean())**2)
    return s  # ln|mu1|

print("N    gap(delta=1e-3)  gap(delta=1e-4)  gap_lin   gap_extrap  alpha_check")
gaps = {}
for N in Nvals:
    gs = []
    for d in [1e-3, 1e-4]:
        sl = [one_seed(N, d, seed) for seed in range(NSEEDS)]
        sl = np.array(sl); sl = sl[np.isfinite(sl)]
        gap_d = np.log(abs(mu0)) - sl
        gs.append(gap_d)
    g1, g2 = gs[0], gs[1]
    # linear extrapolation to delta=0: gap(d) = c + d*c1
    c1 = (np.mean(g1)-np.mean(g2))/(1e-3-1e-4)
    gap_extrap = np.mean(g2) - 1e-4*c1
    gap_lin = -4*math.log(max(1-0.5*e*lam1(N),1e-300))
    gaps[str(N)] = (gap_extrap, gap_lin)
    print(f"{N:3d}   {np.mean(g1):.5f} ± {g1.std()/np.sqrt(len(g1)):.2e}   "
          f"{np.mean(g2):.5f} ± {g2.std()/np.sqrt(len(g2)):.2e}   "
          f"{gap_lin:.5f}   {gap_extrap:.5f}")

# alpha from gap_extrap ~ C N^-alpha
Nf=np.array(Nvals,float); ge=np.array([gaps[str(n)][0] for n in Nvals])
gl=np.array([gaps[str(n)][1] for n in Nvals])
a_free=-np.polyfit(np.log(Nf), np.log(ge),1)[0]
C_free=np.exp(np.polyfit(np.log(Nf), np.log(ge),1)[1])
a_lin =-np.polyfit(np.log(Nf), np.log(gl),1)[0]
C_lin =np.exp(np.polyfit(np.log(Nf), np.log(gl),1)[1])
print(f"\nFree (extrapolated): alpha={a_free:.4f}  C={C_free:.4f}   (predict 0.8*pi^2={0.8*math.pi**2:.4f})")
print(f"Linearized exact   : alpha={a_lin:.4f}  C={C_lin:.4f}")
