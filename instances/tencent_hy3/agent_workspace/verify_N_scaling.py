#!/usr/bin/env python3
"""Confirm hidden 1/N normalization by its N-dependence signature.

colony_lib: dtheta = omega + (K/N)*sum_j A_ij sin(th_j-th_i).
For a fixed <k>=8 small-world graph and sigma=1 Gaussian omega, the effective
coupling is K/N, so onset K_c should scale ~ N (linear), while a raw-K
convention would give K_c ~ N-independent.

We measure r(K) onset for N in {20,40,80,160} at matched degree k=8,
using colony_lib.simulate_kuramoto with dt=0.01, T=40 (fast numba).
Prediction: K_c(colony_lib) / N ~ constant ~ 0.3-0.5.
"""
import json, numpy as np
from colony_lib.dynamics import simulate_kuramoto

def ws(N,k=8,p=0.1,seed=0):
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
                q=r.choice(cand); A[i,q]=A[q,i]=1
    return A

Kgrid=np.array([2,4,8,16,32,64,128,256])
out=[]
for N in [20,40,80,160]:
    A=ws(N,8,0.1,seed=N)
    om=np.random.default_rng(1).normal(0,1,N)
    rr=[]
    for K in Kgrid:
        res=simulate_kuramoto(A,omega=om,K=float(K),dt=0.01,T=40,seed=7)
        rr.append(round(res['steady_mean_r'],4))
    # onset: first K with r>0.5
    Kc=next((float(K) for K,v in zip(Kgrid,rr) if v>0.5),float('nan'))
    out.append(dict(N=N,Kgrid=Kgrid.tolist(),r=rr,Kc=Kc,Kc_over_N=round(Kc/N,4),Keff_c=round(Kc/N,4)))
    print("N=%3d  r=%s  Kc=%6.1f  Kc/N=%.4f"%(N,rr,Kc,Kc/N),flush=True)
print("\nIf Kc/N is roughly constant -> hidden 1/N normalization confirmed.",flush=True)
json.dump(dict(runs=out,prediction="K_c ~ N because effective coupling is K/N"),
          open('verify_N_scaling.json','w'),indent=2)
print("WROTE verify_N_scaling.json")
