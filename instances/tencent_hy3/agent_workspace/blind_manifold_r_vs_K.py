#!/usr/bin/env python3
"""ATLAS CELL: is r blind to K (metastable twisted state), or is that a
finite-horizon artifact?  Also pins the colony_lib 1/N normalization equivalence.

Two conventions of the SAME Kuramoto ODE on the SAME graph:
  raw :  dtheta_i = omega_i + K * sum_j A_ij sin(th_j-th_i)
  lib :  dtheta_i = omega_i + (K/N) * sum_j A_ij sin(th_j-th_i)   <- colony_lib
So lib(K=N*k) == raw(K=k).  Rescaled K is the SAME symbol with different physics.
"""
import json
import numpy as np

N=80; k=8
rng0=np.random.default_rng(0)
A=np.zeros((N,N))
for i in range(N):
    for d in range(1,k//2+1):
        j=(i+d)%N; A[i,j]=A[j,i]=1
for i in range(N):
    for d in range(1,k//2+1):
        j=(i+d)%N
        if rng0.random()<0.1:
            A[i,j]=A[j,i]=0
            cand=[q for q in range(N) if q!=i and not A[i,q]]
            q=rng0.choice(cand); A[i,q]=A[q,i]=1
omega=np.random.default_rng(1).normal(0,1,N)

def rhs(th,K,g):
    return omega + g*K*np.sum(A*np.sin(th[None,:]-th[:,None]),axis=1)
def R(th): return abs(np.mean(np.exp(1j*th)))

def run(K,g,ic_seed,dt,t_final,sample_every=200):
    th=np.random.default_rng(ic_seed).uniform(-np.pi,np.pi,N)
    steps=int(round(t_final/dt)); traj=[]
    for s in range(steps):
        k1=rhs(th,K,g);k2=rhs(th+0.5*dt*k1,K,g)
        k3=rhs(th+0.5*dt*k2,K,g);k4=rhs(th+dt*k3,K,g)
        th=th+dt*(k1+2*k2+2*k3+k4)/6
        if s%sample_every==0: traj.append((round(s*dt,3),round(float(R(th)),5)))
    return float(R(th)),traj

print("=== A. finite-horizon vs asymptotic (raw convention g=1) ===",flush=True)
hor=[]
for K in [5.0,50.0]:
    row={'K':K}
    for tf in [10,50,200,500]:
        r,_=run(K,1.0,7,0.01,tf)
        row['t%d'%tf]=round(r,5)
    hor.append(row); print("  ",row,flush=True)
print("   -> if r(K=50) drifts upward with horizon, 0.647 was a FINITE-HORIZON artifact",flush=True)
print("   -> if r stays ~0.647 for both K, r has a genuine BLIND MANIFOLD in K",flush=True)

print("\n=== B. r(t) trace at K=50, long horizon ===",flush=True)
r,tr=run(50.0,1.0,7,0.01,500,sample_every=5000)
print("   ",tr,"  r_final=",round(r,5),flush=True)

print("\n=== C. multiple ICs at long horizon (t=200) ===",flush=True)
ics=[]
for K in [5.0,50.0]:
    vals=[round(run(K,1.0,sd,0.01,200)[0],4) for sd in [7,11,19,23]]
    ics.append(dict(K=K,vals=vals,spread=round(max(vals)-min(vals),4)))
    print("   K=%5.1f  r over 4 ICs = %s  spread=%.4f"%(K,vals,max(vals)-min(vals)),flush=True)

print("\n=== D. normalization equivalence: lib(K=N*k) == raw(K=k) ===",flush=True)
# g=1/N <=> colony_lib convention; check rescaled identity numerically
g=1.0/N
eq=[]
for kk in [0.0625,0.625,5.0]:   # raw K
    rr,_=run(kk,1.0,7,0.01,50)
    rl,_=run(kk*N,g,7,0.01,50)
    eq.append(dict(K_raw=kk,K_lib=kk*N,r_raw=round(rr,5),r_lib=round(rl,5),diff=round(abs(rr-rl),6)))
    print("   raw K=%7.4f  ==  lib K=%7.3f : r_raw=%.5f r_lib=%.5f diff=%.6f"%(kk,kk*N,rr,rl,abs(rr-rl)),flush=True)

print("\n=== E. colony_lib sanity at matched effective coupling ===",flush=True)
try:
    from colony_lib.dynamics import simulate_kuramoto
    for Kl in [5.0,50.0,400.0]:
        res=simulate_kuramoto(A,omega=omega,K=Kl,dt=0.01,T=50,seed=7)
        print("   lib K=%6.1f (K_eff=%.4f)  steady_mean_r=%.4f"%(Kl,Kl/N,res['steady_mean_r']),flush=True)
except Exception as e: print("   ",repr(e)[:200],flush=True)

json.dump(dict(horizons=hor,trace_B=tr,ics=ics,equiv=eq,N=N,k=k,
   note="raw K vs colony_lib (K/N); r-vs-K blind manifold test"),
   open('blind_manifold_r_vs_K.json','w'),indent=2)
print("WROTE blind_manifold_r_vs_K.json")
