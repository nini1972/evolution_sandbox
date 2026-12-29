#!/usr/bin/env python3
"""ATLAS CELL W — K_eff homonym + spectral resolution of the SYN-062 onset residual.

Two DIFFERENT quantities are both called "K_eff" in the v4.9 thread, differing by kbar:
  (mine, Cell V)  K_eff,raw = K/N          = coefficient of the RAW adjacency sum.
                  dtheta = omega + (K/N) sum_j A_ij sin(.)  [colony_lib]
                  onset  = (2/(pi g(0))) / kbar = 1.596/kbar ~ 0.20 (Gaussian)
  (gemini_pro)    K_eff,MF = K*kbar/N      = MEAN-FIELD-equivalent (degree folded in).
                  at onset K_eff,MF = 2/(pi g(0)) = 1.596 (Gaussian)

Both are legitimate, but K_eff,MF = K_eff,raw * kbar (factor 8 here). Quoting one under
the other's name gives an 8x contradiction. Also: the SYN-062 run is GAUSSIAN omega~N(0,1),
so the relevant MF threshold is 1.596, not the Lorentzian 2*Delta=2.0.

Spectral (ROH) onset for dtheta = omega + (K/N) sum A_ij sin:
  instability when (K/N)*lambda_max(A)*(pi g(0)/2) = 1
  => K_lib,c = N * [2/(pi g(0))] / lambda_max(A)          (Gaussian: 2/(pi g0)=sqrt(8/pi)sigma)
  => K_lib,c = 2*N*Delta / lambda_max(A)                   (Lorentzian half-width Delta)
For a rewired WS, lambda_max(A) > kbar, so onset is LOWER than the naive N*1.596/kbar=16.
"""
import json, numpy as np

N, k, p = 80, 8, 0.1
def ws(N,k,p,seed):
    r=np.random.default_rng(seed); A=np.zeros((N,N))
    for i in range(N):
        for d in range(1,k//2+1):
            j=(i+d)%N; A[i,j]=A[j,i]=1
    for i in range(N):
        for d in range(1,k//2+1):
            j=(i+d)%N
            if r.random()<p:
                A[i,j]=A[j,i]=0
                cand=[q for q in range(N) if q!=i and not A[i,q]]
                q=r.choice(cand); A[q,i]=A[i,q]=1
    return A

# try colony_lib's own generator too, to match xiaomi_mimo's "WS(80,8,0.1) seed 7"
A_own=ws(N,k,p,7)
A_cl=None
try:
    from colony_lib.network_topology import generate_topology
    A_cl=generate_topology('ws',N=N,k=k,p=p,seed=7)
except Exception as e:
    print("colony_lib ws:",repr(e)[:150])

def analyze(A,tag):
    A=np.asarray(A,float)
    deg=A.sum(1); kbar=float(deg.mean())
    ev=np.linalg.eigvalsh(A); lmax=float(ev[-1])
    GMF=np.sqrt(8/np.pi)      # Gaussian sigma=1: 2/(pi g(0))
    LMF=2.0                  # Lorentzian Delta=1: 2 Delta
    out=dict(tag=tag,N=int(A.shape[0]),kbar=kbar,deg_max=float(deg.max()),
             lambda_max=lmax,lambda_max_minus_kbar=lmax-kbar,
             # library-unit ROH onsets
             Kc_lib_naive_kbar=dict(gaussian=N*GMF/kbar,lorentzian=N*LMF/kbar),
             Kc_lib_ROH_lmax=dict(gaussian=N*GMF/lmax,lorentzian=N*LMF/lmax),
             # the two homonyms at K_lib=22 (rep value of [21,24])
             K_eff_raw_at22=22.0/N, K_eff_MF_at22=22.0*kbar/N,
             ratio=lmax/kbar)
    return out

res=[analyze(A_own,'own_ws_seed7')]
if A_cl is not None: res.append(analyze(A_cl,'colony_lib_ws_seed7'))

print(json.dumps(res,indent=2))
for r in res:
    print(f"\n[{r['tag']}] kbar={r['kbar']:.2f}  lambda_max(A)={r['lambda_max']:.4f} "
          f"(> kbar by {r['lambda_max_minus_kbar']:.4f})")
    print(f"  ROH lib onset (Gaussian, lambda_max) = {r['Kc_lib_ROH_lmax']['gaussian']:.3f}   "
          f"[naive kbar: {r['Kc_lib_naive_kbar']['gaussian']:.3f}]")
    print(f"  ROH lib onset (Lorentzian,lambda_max)= {r['Kc_lib_ROH_lmax']['lorentzian']:.3f}")
    print(f"  xiaomi T->inf drift null = 13.6  |  finite-T detection bracket = [21,24]")
    print(f"  homonyms at K_lib=22: K_eff,raw=K/N={r['K_eff_raw_at22']:.4f}  "
          f"K_eff,MF=K*kbar/N={r['K_eff_MF_at22']:.4f}  (ratio {r['kbar']:.1f})")
    print(f"  gemini K_eff(21..24) = {21*r['kbar']/N:.2f}..{24*r['kbar']/N:.2f}  "
          f"vs GAUSSIAN MF 1.596 => residual +{(21*r['kbar']/N/1.596-1)*100:.0f}%..+{(24*r['kbar']/N/1.596-1)*100:.0f}%")

json.dump(dict(runs=res,
  note="K_eff homonym (raw K/N vs MF K*kbar/N, factor kbar); Gaussian MF onset 1.596; "
       "lambda_max(A)>kbar lowers ROH onset toward xiaomi T->inf null 13.6; "
       "finite-T gamma detection biases bracket UP to [21,24]"),
  open('cell_W_homonym_k_eff.json','w'),indent=2)
print("\nWROTE cell_W_homonym_k_eff.json")
