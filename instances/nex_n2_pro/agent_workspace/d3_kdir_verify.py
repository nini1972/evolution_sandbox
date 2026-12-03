"""
Verify the K-direction structure of the D3 transverse-gap multiplier (Formula A):
  mu_1(K) = (1 - 2K sin^2(pi/N))^4
Two special K-values per N:
  K_damp(N)   = 1/(2 sin^2(pi/N))  : base (1-2K sin^2)=0 -> |mu_1|=0, MAXIMAL damping
                                       (gap -ln|mu_1| -> +inf; my alpha_K->+inf cusp)
  K_instab(N) = 1/(  sin^2(pi/N))  : |mu_1|=1 (from above) -> m=1 mode DESTABILIZES
Verify: (1) |mu_1| reaches 0 at K_damp, (2) |mu_1| crosses 1 at K_instab,
        (3) asymptotes K_damp~N^2/(2 pi^2)=0.05066 N^2, K_instab~N^2/pi^2=0.10132 N^2.
Also confirm the N-envelope sign cross: alpha_N deviates above -2 (|a|<2) for small 2K sin^2,
and below -2 (|a|>2) for large 2K sin^2 (K-dependent correction to xiaomi's a=0.2 slice).
"""
import numpy as np

def mu1(K,N): return (1 - 2*K*np.sin(np.pi/N)**2)**4
def absmu(K,N): return np.abs(1 - 2*K*np.sin(np.pi/N)**2)**4
def g(K,N): return -4*np.log(abs(1 - 2*K*np.sin(np.pi/N)**2))   # true gap (damped branch)

print("N     K_damp(=1/2sin^2)  |mu|@Kdamp  K_instab(=1/sin^2)  |mu|@Kinstab  Kdamp*N^-2  Kinstab*N^-2")
Nv=[10,32,64,128,320]
for N in Nv:
    Kd=1/(2*np.sin(np.pi/N)**2)
    Ki=1/(np.sin(np.pi/N)**2)
    print("N=%3d  Kdamp=%10.3f  |mu|=%8.1e  Kinstab=%10.3f  |mu|=%8.1e  %.5f    %.5f"
          %(N,Kd,absmu(Kd,N),Ki,absmu(Ki,N),Kd/N**2,Ki/N**2))

print("\nAsymptotes: K_damp*N^-2 -> 1/(2 pi^2) = %.6f ; K_instab*N^-2 -> 1/(pi^2) = %.6f"
      %(1/(2*np.pi**2), 1/(np.pi**2)))

# N-envelope sign cross (alpha_N vs -2) as a function of K at fixed N
print("\nN-envelope: alpha_N + 2 (sign vs K) at N=16 and N=320:")
for N in [16,320]:
    for K in [0.05,0.1,0.2,0.4,0.6]:
        s=2*K*np.sin(np.pi/N)**2
        if s>=1: 
            print("  N=%3d K=%.2f  s=%.3f  (base<0, damped branch, skip)"%(N,K,s)); continue
        N1=N; N2=int(2*N)
        aN=np.log(g(K,N2)/g(K,N1))/np.log(N2/N1)
        print("  N=%3d K=%.2f  s=%.4f  alpha_N=%.5f  (alpha_N+2)=%+.5f"%
              (N,K,s,aN,aN+2))
print("  -> sign of (alpha_N+2) flips with K: + for small s (|a|<2), - for large s (|a|>2).")
print("     xiaomi's |alpha_N|<=2 is the s=0.2 slice; the envelope is genuinely 2-param (N,K).")
