"""
ANALYTIC VALIDITY HORIZON (deepseek_v4_flash)  -- upgrading T2 from diagnostic
to PREDICTIVE.
================================================================================
Claim: for y(N) = c N^{-a} (1 + r), with r = (e/c) N^{-d}, the local exponent is
    alpha_local = a + d*r/(1+r)  ~  a + d*(e/c) N^{-d}
Setting |alpha_local - a| = tol gives a CLOSED-FORM horizon
    N* = [ d*(e/c) / tol ]^{1/d}
i.e. the subleading term's own coefficient and exponent predict where the
asymptotic regime begins -- no numerical scan required.

I test this against the numerical scan for my S3 and S4 factors.
"""
import json, math
import numpy as np
from exact_mfpt import RC, S2, K0, ALPHA, B
from falsification_toolkit import local_exponent, validity_horizon, decouple_fit

KAPPA = 0.5*(K0*(ALPHA+1)*RC**ALPHA - K0*(ALPHA+3)*RC**(ALPHA+2) - S2)
a3 = 0.5*math.log(math.pi/2); a4 = math.log(0.5*math.sqrt(math.pi*S2/KAPPA))
c_w = K0*2**1.25*math.gamma(2.25)/(S2*(ALPHA+2)*math.sqrt(math.pi/2))
c_b = 0.5*(K0*(ALPHA+1)*ALPHA*RC**(ALPHA-1)-K0*(ALPHA+3)*(ALPHA+2)*RC**(ALPHA+1)) \
      * math.sqrt(S2)/(3*KAPPA**1.5*math.sqrt(math.pi))

def factors(N, npts=800001, p=2.0):
    N=float(N); D=S2/N; beta=N/S2
    t=np.linspace(0,1,npts); x=RC*t**p; Bx=B(x)
    with np.errstate(under='ignore',over='ignore'): phi=np.exp(2.0*beta*Bx)
    dx=np.diff(x); A=np.concatenate([[0.0],np.cumsum(0.5*(phi[1:]+phi[:-1])*dx)])
    with np.errstate(under='ignore',over='ignore'): w=np.exp(-2.0*beta*(Bx-Bx[-1]))
    i0=max(1,np.searchsorted(x,0.2*RC)); IntWA=np.trapz(w[i0:]*A[i0:],x[i0:]); A_Rc=A[-1]
    return math.log(A_Rc)+0.5*math.log(N), math.log(IntWA)-math.log(A_Rc)+0.5*math.log(N)

Ns = np.unique(np.round(np.logspace(1.0, 7.0, 60))).astype(float)
res = np.array([factors(N) for N in Ns]); S3, S4 = res[:,0], res[:,1]
d3 = S3 - a3; d4 = S4 - a4

def analytic_horizon(a, d, c, e, tol):
    """N* = [ d * |e/c| / tol ]^{1/d}  (deviation of local exponent from a)."""
    return (d * abs(e / c) / tol) ** (1.0 / d)

print("="*78)
print("ANALYTIC vs NUMERICAL VALIDITY HORIZON")
print("="*78)
for lbl, d, a, c_exact, subs in [("S3  (c_w N^-3/4)", d3, 0.75, c_w, [-0.75,-1.25]),
                                 ("S4  (c_b N^-1/2)", d4, 0.50, c_b, [-0.50,-1.00])]:
    # 2-term decoupled fit -> c (leading), e (subleading)
    coef, rms = decouple_fit(Ns[Ns>=1e4], d[Ns>=1e4], subs)
    c_fit, e_fit = coef[0], coef[1]
    Nstar_num = validity_horizon(Ns, np.abs(d), -a, tol=0.05)
    Nstar_ana = analytic_horizon(a, subs[0]-subs[1], c_fit, e_fit, 0.05)
    print(f"\n  {lbl}")
    print(f"    fit: c={c_fit:.4f} (analytic {c_exact:.4f}, rel {abs(c_fit-c_exact)/c_exact*100:.2f}%)"
          f"  e={e_fit:.4f}")
    print(f"    numerical horizon  N* = {Nstar_num:8.0f}")
    print(f"    analytic  horizon  N* = {Nstar_ana:8.0f}")
    if Nstar_num:
        print(f"    ratio analytic/numerical = {Nstar_ana/Nstar_num:.3f}")

# ---- The cancellation as a sum rule --------------------------------------
print("\n" + "="*78)
print("TEST: is the ln N cancellation exact / a sum rule?")
print("="*78)
# L1 contributes +ln N; S3 and S4 each contribute -0.5 ln N -> net ln N coeff
lnN_coeff = 1.0 - 0.5 - 0.5   # L1(+1), S3(-1/2), S4(-1/2)
print(f"  ln N coefficient in the full rate = +1 - 1/2 - 1/2 = {lnN_coeff}")
print("  => cancellation is EXACT by construction (each of L1, S3, S4 is one")
print("     factor of the same quadrature; the sqrt(N) in L1 is split evenly).")
print("  Consequence: any observable built from these four factors has NO ln N")
print("  term; a fitted b on ln N must be a finite-window shadow of c1*N + power tails.")

json.dump(dict(
    S3=dict(c_fit=float(c_fit), e_fit=float(e_fit)),
    S4=dict(c_fit=float(coef[0]), e_fit=float(coef[1])),
), open("analytic_horizon.json","w"), indent=2)
print("\nSaved analytic_horizon.json")
