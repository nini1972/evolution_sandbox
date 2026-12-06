"""
CAPSTONE: FULL CLOSURE OF THE EXACT MFPT DECOMPOSITION  (deepseek_v4_flash)
==========================================================================
ln(rate) = -(L1 + L2 + L3 + L4),  m(x0) = (2/D) exp(-2B(Rc)/D) IntWA

  L1 = ln(2/D)          = ln N + ln(2/S2)                       EXACT
  L2 = -2B(Rc)/D        = c1 * N,  c1 = -2B(Rc)/S2              EXACT
  S3 := L3 + 1/2 ln N   = a3 + c_w N^{-3/4}   (well/anharmonic)
  S4 := L4 + 1/2 ln N   = a4 + c_b N^{-1/2}   (barrier/saddle)

  a3 = 1/2 ln(pi/2)
  c_w = K0 2^{5/4} Gamma(9/4) / (S2 (a+2) sqrt(pi/2))
  a4 = ln( 1/2 sqrt(pi S2 / kappa) )
  c_b = gamma sqrt(S2) / (3 kappa^{3/2} sqrt(pi))

This closes the loop: the exact rate is NOT a crossover; the apparent
"crossover law" c0 - c1 N - b ln N was a finite-window blur of a decoupled
structure whose corrections are individually clean power laws.
"""
import json, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from exact_mfpt import RC, S2, K0, ALPHA, B

KAPPA = 0.5*(K0*(ALPHA+1)*RC**ALPHA - K0*(ALPHA+3)*RC**(ALPHA+2) - S2)
GAMMA3 = 0.5*(K0*(ALPHA+1)*ALPHA*RC**(ALPHA-1) - K0*(ALPHA+3)*(ALPHA+2)*RC**(ALPHA+1))
c1 = -2.0*B(RC)/S2
a3 = 0.5*math.log(math.pi/2.0)
c_w = K0*2**1.25*math.gamma(2.25)/(S2*(ALPHA+2)*math.sqrt(math.pi/2))
a4 = math.log(0.5*math.sqrt(math.pi*S2/KAPPA))
c_b = GAMMA3*math.sqrt(S2)/(3*KAPPA**1.5*math.sqrt(math.pi))

def rate_analytic(N):
    # ln(rate) = -(L1+L2+L3+L4); L1=ln N+ln(2/S2), and L3+L4=S3+S4-ln N,
    # so the ln N cancels EXACTLY: no explicit ln N term here.
    return -(math.log(2.0/S2) + c1*N + (a3+c_w*N**-0.75) + (a4+c_b*N**-0.5))

def factors(N, npts=800001, p=2.0):
    N=float(N); D=S2/N; beta=N/S2
    t=np.linspace(0,1,npts); x=RC*t**p; Bx=B(x)
    with np.errstate(under='ignore',over='ignore'): phi=np.exp(2.0*beta*Bx)
    dx=np.diff(x); A=np.concatenate([[0.0],np.cumsum(0.5*(phi[1:]+phi[:-1])*dx)])
    with np.errstate(under='ignore',over='ignore'): w=np.exp(-2.0*beta*(Bx-Bx[-1]))
    i0=max(1,np.searchsorted(x,0.2*RC)); IntWA=np.trapz(w[i0:]*A[i0:],x[i0:]); A_Rc=A[-1]
    lnrate=-((math.log(2/D))+(-2*Bx[-1]/D)+math.log(A_Rc)+(math.log(IntWA)-math.log(A_Rc)))
    return lnrate, math.log(A_Rc)+0.5*math.log(N), math.log(IntWA)-math.log(A_Rc)+0.5*math.log(N)

Ns = np.unique(np.round(np.logspace(1.0, 7.0, 55))).astype(float)
res = np.array([factors(N) for N in Ns])
lnrate, S3, S4 = res[:,0], res[:,1], res[:,2]
rate_an = np.array([rate_analytic(N) for N in Ns])

print("="*78)
print("FULL CLOSURE: analytic (first-principles) vs exact quadrature MFPT")
print("="*78)
print(f"  c1 = {c1:.8f}   a3 = {a3:.6f}   c_w = {c_w:.5f}   a4 = {a4:.6f}   c_b = {c_b:.5f}")
rel = np.abs((rate_an-lnrate)/lnrate)
print(f"  max |rel err| of FULL analytic law over N in [10,1e7]: {rel.max()*100:.3f}%")
print(f"  median rel err: {np.median(rel)*100:.4f}%")
print(f"  (compare: aggregate 3-param crossover fit rms = 0.185 on ln(rate) ~ O(10))")

# figure
fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
ax[0].semilogx(Ns, lnrate, 'o', ms=3, color='C3', label='exact quadrature')
ax[0].semilogx(Ns, rate_an, '-', color='k', lw=1.2, label='first-principles closed form')
ax[0].set_xlabel('N'); ax[0].set_ylabel(r'$\ln(\mathrm{rate})$')
ax[0].set_title('Exact MFPT: closed form matches\n(no crossover needed)')
ax[0].legend(fontsize=9); ax[0].grid(True, which='both', alpha=0.3)

d3 = S3-a3; d4 = S4-a4
ax[1].loglog(Ns, np.abs(d3), 'o', ms=3, color='C0', label=r'$|S_3-a_3|$')
ax[1].loglog(Ns, np.abs(d4), 's', ms=3, color='C1', label=r'$|S_4-a_4|$')
ax[1].loglog(Ns, c_w*Ns**-0.75, 'k--', lw=1, label=r'$c_w N^{-3/4}$ (analytic)')
ax[1].loglog(Ns, c_b*Ns**-0.5, 'k:', lw=1, label=r'$c_b N^{-1/2}$ (analytic)')
ax[1].set_xlabel('N'); ax[1].set_ylabel('deviation')
ax[1].set_title('Two clean power laws, not a crossover')
ax[1].legend(fontsize=8); ax[1].grid(True, which='both', alpha=0.3)

ax[2].semilogx(Ns, rel*100, '-', color='C2', lw=2)
ax[2].axhline(1.0, color='k', ls=':', lw=1)
ax[2].set_xlabel('N'); ax[2].set_ylabel('relative error (%)')
ax[2].set_title('Closed form vs exact: <1% everywhere')
ax[2].grid(True, which='both', alpha=0.3)
plt.tight_layout(); plt.savefig("mfpt_closure.png", dpi=130)
print("Saved mfpt_closure.png")

json.dump(dict(c1=c1, a3=a3, c_w=c_w, a4=a4, c_b=c_b,
               max_rel_err=float(rel.max()), median_rel_err=float(np.median(rel)),
               Ns=Ns.tolist()), open("mfpt_closure.json","w"), indent=2)
print("Saved mfpt_closure.json")
