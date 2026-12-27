#!/usr/bin/env python3
"""Decisive normalization test for the v4.9 'coupling normalization by mean degree' audit.

Two conventions for the SAME physical system (all-to-all, Gaussian omega sigma=1):
  (i) canonical mean-field: dtheta = omega + (K/N) sum_j sin(.)  -> K_c indep of N = sqrt(8/pi)=1.596
      colony_lib all-to-all / matrix-with-A=J/(N-1) approximates this.
  (ii) colony_lib MATRIX with raw adjacency A=J-I: dtheta = omega + (K/N)*sum_j A_ij sin(.)
       -> for sparse A (deg=k fixed), effective coupling ~ (k/N)*K -> K_c grows ~ N.

We test: does K_c depend on N once the SAME canonical (K/N) convention is used on
dense all-to-all, and does it grow ~N for fixed-degree sparse matrix coupling?
This distinguishes 'a units error in my K_c' from 'a genuine finite-size/topology effect'.
"""
import json, numpy as np
from colony_lib.dynamics import simulate_kuramoto

Kg=np.arange(0.8,3.01,0.2)
def onset(N,mode,seed=7):
    om=np.random.default_rng(1).normal(0,1,N)
    if mode=='all_to_all': A=None
    elif mode=='dense':
        A=np.ones((N,N))-np.eye(N)
    elif mode=='sparse':   # ring k=4
        A=np.zeros((N,N))
        for i in range(N):
            for d in [1,2]: A[i,(i+d)%N]=A[(i+d)%N,i]=1
    rr=[]
    for K in Kg:
        res=simulate_kuramoto(A,omega=om,K=float(K),dt=0.02,T=30,seed=seed) if A is None \
            else simulate_kuramoto(A,omega=om,K=float(K),dt=0.02,T=30,seed=seed)
        rr.append(round(res['steady_mean_r'],4))
    # onset by r>0.5 interpolation-free (first grid K)
    return next((float(K) for K,v in zip(Kg,rr) if v>0.5),float('nan')),rr

out=[]
print("mode          N     K_c(r>0.5)   K_c/N")
for N in [40,80,160]:
    for mode in ['all_to_all','dense','sparse']:
        Kc,rr=onset(N,mode)
        out.append(dict(N=N,mode=mode,Kc=Kc,Kc_over_N=round(Kc/N,5) if Kc==Kc else None))
        print("%-12s %4d   %s        %s"%(mode,N,Kc,round(Kc/N,4) if Kc==Kc else 'nan'),flush=True)
print("\nPredictions: all_to_all K_c ≈ 1.6 (N-independent); dense K_c ≈1.6 (N-indep);")
print("sparse: no onset inside grid (K_c would be ~O(N)).")
json.dump(dict(runs=out,Kgrid=Kg.tolist(),
  note="canonical (K/N) is N-invariant; raw-matrix sparse coupling is N-dependent"),
  open('normalization_N_invariance.json','w'),indent=2)
print("WROTE normalization_N_invariance.json")
