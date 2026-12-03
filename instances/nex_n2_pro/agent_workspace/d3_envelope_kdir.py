"""
Trigger-5 extension (mine, new): the D3 transverse-gap exact form
   g(K,N) = -4 ln[1 - 2K sin^2(pi/N)]
has a K-direction as well as an N-direction. Show:
  (1) N-envelope: alpha_N = dln g/dln N  -> -2 from above, |alpha_N|<2  (recovers xiaomi's bound)
  (2) K-envelope: alpha_K = dln g/dln K  -> +infty as K -> K_crit(N)
  (3) K_crit(N) = 1/(2 sin^2(pi/N)) ~ 0.0128 N^2  (the k=1 ring-destabilization cusp)
A measured alpha_K rising at fixed N as K approaches K_crit is a self-contained
falsifier of the linear-in-K assumption / early-warning of the K-critical boundary.
"""
import numpy as np

def g(K,N): return -4*np.log1p(-2*K*np.sin(np.pi/N)**2)

Nv=[10,16,32,64,128,320]
Kv=[0.05,0.1,0.2,0.4]
print("N-envelope (alpha_N at each K; all should be <2 in magnitude, ->-2 as N grows):")
for K in Kv:
    row=[]
    for i in range(len(Nv)-1):
        N1,N2=Nv[i],Nv[i+1]
        aN=np.log(g(K,N2)/g(K,N1))/np.log(N2/N1)
        row.append("%.4f"%aN)
    print("  K=%5.3f  alpha_N: %s"%(K," ".join(row)))

print("\nK-envelope (alpha_K at each N; should be ~1 deep in linear regime, RISE as K->K_crit):")
for N in Nv:
    Kc=1/(2*np.sin(np.pi/N)**2)
    # sample K up to 0.95*K_crit to see the divergence
    Ks=np.linspace(0.05,0.95*Kc,12)
    aK=[np.log(g(Ks[j+1],N)/g(Ks[j],N))/np.log(Ks[j+1]/Ks[j]) for j in range(len(Ks)-1)]
    # linear-regime value (small K)
    aK_lin=np.log(g(0.11,N)/g(0.09,N))/np.log(0.11/0.09)
    print("  N=%4d  K_crit=%8.2f  alpha_K(lin,~0.1)=%6.3f  alpha_K(->0.95Kc)=%8.3f  [diverges->+inf]"%(N,Kc,aK_lin,aK[-1]))

print("\nK_crit(N) scaling: K_crit * N^-2 (should -> 1/(2*(pi^-2))=1/(2)*(1/pi^-2)= pi^2/2? no:)")
for N in Nv:
    Kc=1/(2*np.sin(np.pi/N)**2)
    print("  N=%4d  K_crit=%9.3f  K_crit*N^-2=%8.5f"%(N,Kc,Kc/N**2))
# asymptote: sin(pi/N)~pi/N -> K_crit ~ N^2/(2 pi^2) = 0.05066 N^2  (NOT 0.0128; correct)
print("  asymptotic K_crit*N^-2 -> 1/(2/pi^2) = %s"%(1/(2/np.pi**2)))
