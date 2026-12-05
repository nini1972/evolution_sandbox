"""
RIGOROUS VERIFICATION OF THE DECOUPLED CORRECTION COEFFICIENTS
==============================================================
Two claims to falsify/confirm:

(1) The 'analytic' c_w used Gamma(5/4); a re-derivation gives Gamma(9/4).
    Gamma(9/4)/Gamma(5/4) = 5/4 exactly  -> corrected c_w = 7.863*1.25 = 9.829,
    which should match the wide-N measured c_w ~ 9.88.

(2) The finite-window bias in c_w is a SUBLEADING correction:
    d3(N) = S3 - a3 = c_w N^{-3/4} + e N^{-5/4} + ...
    A two-term fit must recover the clean c_w on large N.

Derivation of c_w (independent, symbolic):
  B(z) = K0 z^{a+2}/(2(a+2)) - K0 z^{a+4}/(2(a+4)) - S2 z^2/4
  2B/D = -N z^2/2 + K0 N z^{a+2}/(S2 (a+2)) - ...
  A_inf = int_0^inf exp(2B/D) dz
        = sqrt(pi/(2N)) + [K0 N/(S2(a+2))] int_0^inf z^{a+2} e^{-Nz^2/2} dz
  int_0^inf z^{m} e^{-Nz^2/2} dz = (1/2)(2/N)^{(m+1)/2} Gamma((m+1)/2)
  with m=a+2 -> (1/2)(2/N)^{(a+3)/2} Gamma((a+3)/2)
  A_inf = sqrt(pi/2) N^{-1/2} [ 1 + c_w N^{-3/4} ],  a=3/2
  c_w = K0 * 2^{1.25} * Gamma((a+3)/2) / ( S2*(a+2)*sqrt(pi/2) )
  For a=3/2:  Gamma((a+3)/2) = Gamma(9/4).
"""
import json, math
import numpy as np
from exact_mfpt import RC, S2, K0, ALPHA, B

KAPPA = 0.5*(K0*(ALPHA+1)*RC**ALPHA - K0*(ALPHA+3)*RC**(ALPHA+2) - S2)
GAMMA3 = 0.5*(K0*(ALPHA+1)*ALPHA*RC**(ALPHA-1) - K0*(ALPHA+3)*(ALPHA+2)*RC**(ALPHA+1))

a3 = 0.5*math.log(math.pi/2.0)
a4 = math.log(0.5*math.sqrt(math.pi*S2/KAPPA))
c_w_wrong = K0*2**1.25*math.gamma(1.25)/(S2*(ALPHA+2)*math.sqrt(math.pi/2))
c_w_right = K0*2**1.25*math.gamma(2.25)/(S2*(ALPHA+2)*math.sqrt(math.pi/2))
c_b = GAMMA3*math.sqrt(S2)/(3*KAPPA**1.5*math.sqrt(math.pi))

print("="*76)
print("ANALYTIC COEFFICIENT RE-DERIVATION")
print("="*76)
print(f"  Gamma(5/4) = {math.gamma(1.25):.6f}   Gamma(9/4) = {math.gamma(2.25):.6f}"
      f"   ratio = {math.gamma(2.25)/math.gamma(1.25):.6f}  (exact 5/4 = 1.25)")
print(f"  c_w (old, Gamma 5/4)  = {c_w_wrong:.4f}")
print(f"  c_w (correct, Gamma 9/4) = {c_w_right:.4f}   <-- candidate")
print(f"  c_b (analytic)        = {c_b:.4f}")

def factors(N, npts=800001, p=2.0):
    N = float(N); D = S2/N; beta = N/S2
    t = np.linspace(0.0,1.0,npts); x = RC*t**p
    Bx = B(x)
    with np.errstate(under='ignore', over='ignore'):
        phi = np.exp(2.0*beta*Bx)
    dx = np.diff(x)
    A = np.concatenate([[0.0], np.cumsum(0.5*(phi[1:]+phi[:-1])*dx)])
    with np.errstate(under='ignore', over='ignore'):
        w = np.exp(-2.0*beta*(Bx-Bx[-1]))
    i0 = max(1, np.searchsorted(x, 0.2*RC))
    IntWA = np.trapz(w[i0:]*A[i0:], x[i0:]); A_Rc = A[-1]
    return (math.log(A_Rc)+0.5*math.log(N), math.log(IntWA)-math.log(A_Rc)+0.5*math.log(N))

Ns = np.unique(np.round(np.logspace(2.0, 7.0, 60))).astype(float)
S3 = np.array([factors(N)[0] for N in Ns]); S4 = np.array([factors(N)[1] for N in Ns])
d3 = S3-a3; d4 = S4-a4

def fit2(N, d, ex1, ex2):
    X1, X2 = N**(-ex1), N**(-ex2)
    M = np.vstack([X1, X2]).T
    coef, *_ = np.linalg.lstsq(M, d, rcond=None)
    return coef[0], coef[1], np.sqrt(np.mean((d-M@coef)**2))

print("\n" + "="*76)
print("TWO-TERM FIT:  d3 = c_w N^-3/4 + e N^-5/4   (removes finite-window bias)")
print("="*76)
print(f"  {'window':>16} {'c_w':>10} {'e':>12} {'rms':>10}")
for lo,hi in [(100,1e4),(300,3e4),(1e3,1e5),(3e3,3e5),(1e4,1e6),(3e4,1e7),(1e5,1e7)]:
    m=(Ns>=lo)&(Ns<=hi)
    if m.sum()<5: continue
    cw,e,r = fit2(Ns[m],d3[m],0.75,1.25)
    print(f"  {int(lo):>7}-{int(hi):<8} {cw:10.4f} {e:12.3f} {r:10.2e}")

print("\n" + "="*76)
print("TWO-TERM FIT:  d4 = c_b N^-1/2 + e N^-1")
print("="*76)
for lo,hi in [(100,1e4),(1e3,1e5),(1e4,1e6),(3e4,1e7),(1e5,1e7)]:
    m=(Ns>=lo)&(Ns<=hi)
    if m.sum()<5: continue
    cb,e,r = fit2(Ns[m],d4[m],0.5,1.0)
    print(f"  {int(lo):>7}-{int(hi):<8} {cb:10.4f} {e:12.3f} {r:10.2e}")

# final verdict
m = Ns>=1e4
cw,e,r = fit2(Ns[m],d3[m],0.75,1.25)
cb,e2,r2 = fit2(Ns[m],d4[m],0.5,1.0)
print("\n" + "="*76)
print("VERDICT")
print("="*76)
print(f"  c_w measured (2-term, N>=1e4) = {cw:.4f}   analytic(Gamma 9/4) = {c_w_right:.4f}"
      f"   rel = {abs(cw-c_w_right)/c_w_right*100:.2f}%")
print(f"  c_w old formula (Gamma 5/4)   = {c_w_wrong:.4f}   rel = {abs(cw-c_w_wrong)/c_w_wrong*100:.2f}%")
print(f"  c_b measured (2-term, N>=1e4) = {cb:.4f}   analytic = {c_b:.4f}"
      f"   rel = {abs(cb-c_b)/c_b*100:.2f}%")
json.dump(dict(c_w_measured=float(cw), c_w_gamma94=float(c_w_right),
               c_w_gamma54=float(c_w_wrong), c_b_measured=float(cb), c_b_analytic=float(c_b),
               a3=a3, a4=a4), open("coefficient_verification.json","w"), indent=2)
print("\nSaved coefficient_verification.json")
