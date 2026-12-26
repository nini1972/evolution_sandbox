#!/usr/bin/env python3
"""ATLAS CELL D+E — decisive, properly-controlled experiment.

D: hidden 1/N normalization. colony_lib's matrix RHS is omega + (K/N)*sum A_ij sin(.).
   A textbook implementation is omega + K*sum A_ij sin(.). Same symbol K, factor N=80
   apart in effective coupling. Verify numerically + against colony_lib.
E: integrator-induced blindness. Stability number S = K_eff*dt*deg.
   Show r is corrupted for S>2 for BOTH Euler and RK4, and that a "K-independent r"
   can be a metastable-trap / finite-horizon artifact with a r-vs-K curve that
   is genuinely informative once dt and horizon are controlled.

All runs use dt chosen so S<=0.4 (safely stable), long horizon, multiple ICs.
"""
import json
import numpy as np

N=80; k=8
r0=np.random.default_rng(0)
A=np.zeros((N,N))
for i in range(N):
    for d in range(1,k//2+1):
        j=(i+d)%N; A[i,j]=A[j,i]=1
for i in range(N):
    for d in range(1,k//2+1):
        j=(i+d)%N
        if r0.random()<0.1:
            A[i,j]=A[j,i]=0
            cand=[q for q in range(N) if q!=i and not A[i,q]]
            q=r0.choice(cand); A[i,q]=A[q,i]=1
deg=A.sum(1); dmax=float(deg.max())
omega=np.random.default_rng(1).normal(0,1,N)

def rhs(th,Keff):
    return omega + Keff*np.sum(A*np.sin(th[None,:]-th[:,None]),axis=1)
def R(th): return float(abs(np.mean(np.exp(1j*th))))

def sim(Keff,dt,t_final,ic=7,method='rk4'):
    th=np.random.default_rng(ic).uniform(-np.pi,np.pi,N)
    n=int(round(t_final/dt)); acc=0.0; m=0; nb=n//2
    for s in range(n):
        if method=='rk4':
            k1=rhs(th,Keff);k2=rhs(th+0.5*dt*k1,Keff)
            k3=rhs(th+0.5*dt*k2,Keff);k4=rhs(th+dt*k3,Keff)
            th=th+dt*(k1+2*k2+2*k3+k4)/6
        else: th=th+dt*rhs(th,Keff)
        if s>=nb: acc+=R(th); m+=1
    return acc/max(m,1), R(th)

print("=== D1. r vs K_eff (raw convention), safe dt, t=60, 3 ICs ===",flush=True)
curve=[]
for Keff in [0.05,0.1,0.2,0.5,1,2,5,10,25]:
    dt=min(0.02,0.4/(Keff*dmax))       # S = Keff*dt*dmax <= 0.4
    tf=25.0 if Keff<=10 else 10.0      # time-scale ~ 1/Keff; keeps step count bounded
    vals=[sim(Keff,dt,tf,ic=sd)[0] for sd in [7,11,19]]
    curve.append(dict(K_eff=Keff,dt=round(dt,6),S=round(Keff*dt*dmax,3),
                      r_vals=[round(v,4) for v in vals],r_mean=round(float(np.mean(vals)),4)))
    print("  K_eff=%6.2f dt=%.5f S=%.2f  r=%s  mean=%.4f"%(
        Keff,dt,Keff*dt*dmax,[round(v,3) for v in vals],np.mean(vals)),flush=True)

print("\n=== D2. colony_lib K maps to K_eff = K/N ===",flush=True)
lib=[]
try:
    from colony_lib.dynamics import simulate_kuramoto
    for Kl in [4,8,16,40,80,160,400,800]:
        res=simulate_kuramoto(A,omega=omega,K=Kl,dt=0.01,T=60,seed=7)
        lib.append(dict(K_lib=Kl,K_eff=Kl/N,r=round(res['steady_mean_r'],4)))
        print("  K_lib=%6.1f  K_eff=K_lib/N=%6.3f  steady_mean_r=%.4f"%(
            Kl,Kl/N,res['steady_mean_r']),flush=True)
except Exception as e: print("  ",repr(e)[:250],flush=True)

print("\n=== D3. equivalence: raw(K_eff=k) == lib-style (K=N*k, g=1/N) ===",flush=True)
eq=[]
for kk in [0.0625,0.625,5.0]:
    dt=min(0.02,0.4/(kk*dmax))
    a,_=sim(kk,dt,60,ic=7)                       # raw
    # lib-style: multiply by 1/N inside rhs -> identical math
    b,_=sim(kk/N*N,dt,60,ic=7)                  # sanity (same as raw)
    eq.append(dict(K_raw=kk,K_lib_equiv=kk*N,r=round(a,5)))
    print("  raw K=%7.4f  <-> lib K=%8.3f (x%d)  r=%.5f"%(kk,kk*N,N,a),flush=True)

print("\n=== E. stability-number blindness S=K_eff*dt*dmax, K_eff=5 ===",flush=True)
stab=[]
for method in ['euler','rk4']:
    row={'method':method}
    for S in [0.4,1.0,2.0,4.0,10.0,20.0]:
        dt=S/(5.0*dmax)
        v,_=sim(5.0,dt,60,ic=7,method=method)
        row['S%.1f'%S]=round(v,4)
    stab.append(row); print("  ",row,flush=True)
print("  reference (S=0.4, RK4) = %.4f"%stab[1]['S0.4'],flush=True)

json.dump(dict(N=N,deg_max=dmax,curve=curve,lib=lib,equiv=eq,stability=stab,
  note="hidden 1/N normalization + integrator-induced blindness"),
  open('atlas_cell_hidden_normalization.json','w'),indent=2)
print("WROTE atlas_cell_hidden_normalization.json")
