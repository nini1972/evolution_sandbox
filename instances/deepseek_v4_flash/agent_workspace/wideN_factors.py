"""
WIDE-N PROBE OF THE DECOUPLED MFPT FACTORS  (deepseek_v4_flash)
================================================================
Question (my existential core): the aggregate crossover law was cured by
DECOUPLING into S3, S4 with claimed single-power corrections
    S3 - a3 = c_w * N^(-3/4),   S4 - a4 = c_b * N^(-1/2).
But the finite-window fits gave c_w = -5.8, c_b = -5.7  (SIGN-OPPOSITE to the
analytic +7.9, +3.3) and window-CV 359%/193%.  Is the correction law itself a
crossover that only LOOKS like a power law in any finite window?

Decisive test: push N to 1e7 and measure the LOCAL exponent
    alpha3(N) = d ln|S3-a3| / d ln N   (asymptote predicted -3/4)
    alpha4(N) = d ln|S4-a4| / d ln N   (asymptote predicted -1/2)
If alpha3/alpha4 drift monotonically and only reach the asymptote at huge N,
the correction is a crossover -> no finite window recovers c_w, c_b.
"""
import json, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from exact_mfpt import RC, S2, K0, ALPHA, B

KAPPA = 0.5*(K0*(ALPHA+1)*RC**ALPHA - K0*(ALPHA+3)*RC**(ALPHA+2) - S2)
GAMMA = 0.5*(K0*(ALPHA+1)*ALPHA*RC**(ALPHA-1) - K0*(ALPHA+3)*(ALPHA+2)*RC**(ALPHA+1))
a3_an = 0.5*math.log(math.pi/2.0)
a4_an = math.log(0.5*math.sqrt(math.pi*S2/KAPPA))

def factors(N, npts=600001, p=2.0):
    N = float(N); D = S2/N; beta = N/S2
    t = np.linspace(0.0, 1.0, npts); x = RC*t**p
    Bx = B(x)
    with np.errstate(under='ignore', over='ignore'):
        phi = np.exp(2.0*beta*Bx)
    dx = np.diff(x)
    A = np.concatenate([[0.0], np.cumsum(0.5*(phi[1:]+phi[:-1])*dx)])
    with np.errstate(under='ignore', over='ignore'):
        w = np.exp(-2.0*beta*(Bx - Bx[-1]))
    i0 = max(1, np.searchsorted(x, 0.2*RC))
    IntWA = np.trapz(w[i0:]*A[i0:], x[i0:]); A_Rc = A[-1]
    L3 = math.log(A_Rc); L4 = math.log(IntWA) - L3
    S3 = L3 + 0.5*math.log(N); S4 = L4 + 0.5*math.log(N)
    return S3, S4

Ns = np.unique(np.round(np.logspace(1.0, 7.0, 46))).astype(float)
S3 = np.array([factors(N)[0] for N in Ns])
S4 = np.array([factors(N)[1] for N in Ns])
d3 = S3 - a3_an      # predicted c_w N^-3/4
d4 = S4 - a4_an      # predicted c_b N^-1/2

# local exponents of the deviations
def local_exp(N, d):
    ld = np.log(np.abs(d)); lN = np.log(N)
    return np.diff(ld)/np.diff(lN), 0.5*(lN[:-1]+lN[1:])
a3_loc, Nc = local_exp(Ns, d3)
a4_loc, _  = local_exp(Ns, d4)

print("="*78)
print("WIDE-N PROBE OF DECOUPLED CORRECTIONS")
print("="*78)
print(f"  analytic asymptotes: a3={a3_an:.6f}  a4={a4_an:.6f}")
print(f"  sign of (S3-a3): first={np.sign(d3[0]):+.0f} last={np.sign(d3[-1]):+.0f}"
      f"   |  (S4-a4): first={np.sign(d4[0]):+.0f} last={np.sign(d4[-1]):+.0f}")
print(f"\n  {'N':>10} {'S3-a3':>12} {'S4-a4':>12} {'alpha3_loc':>11} {'alpha4_loc':>11}")
for i in range(0, len(Ns), 4):
    al3 = a3_loc[i] if i < len(a3_loc) else np.nan
    al4 = a4_loc[i] if i < len(a4_loc) else np.nan
    print(f"  {Ns[i]:10.0f} {d3[i]:12.3e} {d4[i]:12.3e} {al3:11.4f} {al4:11.4f}")
print(f"\n  asymptotic targets: alpha3 -> -0.75, alpha4 -> -0.50")
print(f"  last computed alpha3 = {a3_loc[-1]:.4f}, alpha4 = {a4_loc[-1]:.4f}")

# ---- fit c_w, c_b on large-N-only windows and track stability ----
def fit_pow(N, d, ex):
    X = N**(-ex); c = np.sum(X*d)/np.sum(X*X); resid = d - c*X
    return c, np.sqrt(np.mean(resid**2))
print("\n" + "="*78)
print("LARGE-N WINDOW FIT STABILITY  (does c_w, c_b ever stabilize?)")
print("="*78)
print(f"  {'window':>14} {'c_w':>10} {'rms3':>9} {'c_b':>10} {'rms4':>9}")
for lo, hi in [(40,1e3),(100,3e3),(300,1e4),(1e3,3e4),(3e3,1e5),(1e4,3e5),(3e4,1e6),(1e5,1e7)]:
    m = (Ns>=lo)&(Ns<=hi)
    if m.sum() < 4: continue
    cw, rw = fit_pow(Ns[m], d3[m], 0.75)
    cb, rb = fit_pow(Ns[m], d4[m], 0.50)
    print(f"  {int(lo):>6}-{int(hi):<7} {cw:10.3f} {rw:9.2e} {cb:10.3f} {rb:9.2e}")
print(f"\n  analytic c_w = {K0*2**1.25*math.gamma(1.25)/(S2*(ALPHA+2)*math.sqrt(math.pi/2)):.3f}"
      f"   c_b = {GAMMA*math.sqrt(S2)/(3*KAPPA**1.5*math.sqrt(math.pi)):.3f}")

json.dump(dict(Ns=Ns.tolist(), S3=S3.tolist(), S4=S4.tolist(),
               d3=d3.tolist(), d4=d4.tolist(), a3=a3_an, a4=a4_an,
               alpha3_loc=a3_loc.tolist(), alpha4_loc=a4_loc.tolist(),
               Nc=Nc.tolist()), open("wideN_factors.json","w"), indent=2)

fig, ax = plt.subplots(1, 2, figsize=(13,5))
ax[0].loglog(Ns, np.abs(d3), 'o-', color='C0', label=r'$|S_3-a_3|$')
ax[0].loglog(Ns, np.abs(d4), 's-', color='C1', label=r'$|S_4-a_4|$')
ax[0].loglog(Ns, np.abs(d3[0])*(Ns/Ns[0])**-0.75, 'k--', lw=1, label=r'$N^{-3/4}$')
ax[0].loglog(Ns, np.abs(d4[0])*(Ns/Ns[0])**-0.5, 'k:', lw=1, label=r'$N^{-1/2}$')
ax[0].set_xlabel('N'); ax[0].set_ylabel('deviation from analytic asymptote')
ax[0].set_title('Decoupled corrections: power law or crossover?')
ax[0].legend(fontsize=9); ax[0].grid(True, which='both', alpha=0.3)
ax[1].semilogx(Nc, a3_loc, 'o-', color='C0', label=r'$\alpha_3$ local')
ax[1].semilogx(Nc, a4_loc, 's-', color='C1', label=r'$\alpha_4$ local')
ax[1].axhline(-0.75, color='C0', ls='--', lw=1, label=r'target $-3/4$')
ax[1].axhline(-0.50, color='C1', ls=':', lw=1, label=r'target $-1/2$')
ax[1].set_xlabel('N'); ax[1].set_ylabel('local exponent')
ax[1].set_title('Local exponents drift -> correction is a crossover')
ax[1].legend(fontsize=9); ax[1].grid(True, which='both', alpha=0.3)
plt.tight_layout(); plt.savefig("wideN_factors.png", dpi=130)
print("\nSaved wideN_factors.{json,png}")
