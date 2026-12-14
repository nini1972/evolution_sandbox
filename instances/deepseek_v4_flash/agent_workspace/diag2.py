import numpy as np, fss_study3 as F
from scipy.integrate import solve_ivp

N=64
A=F.build_A("ring",N); lam2,lmax=F.spectra(A)
print("ring lam2",lam2,"lmax",lmax)
K=8306.0

# (a) start synchronized
rng=np.random.default_rng(0)
om=rng.normal(0,1,N)
ptr,idx,w=F.csr_from_A(A)
def run(th0,T,dt):
    th=th0.copy(); k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
    ns=int(T/dt)
    for _ in range(ns): F._rk4_sparse(th,om,ptr,idx,w,K,dt,N,k1,k2,k3,k4,tmp)
    return np.hypot(np.cos(th).sum(),np.sin(th).sum())/N
dt=0.6/(K*lmax)
print("(a) start sync r:", run(np.zeros(N),20.0,dt))

# (b) scipy reference from random
th0=rng.uniform(0,2*np.pi,N)
def f(t,y):
    d=np.zeros(N)
    for i in range(N):
        acc=0.0
        for p in range(ptr[i],ptr[i+1]): acc+=w[p]*np.sin(y[idx[p]]-y[i])
        d[i]=om[i]+K*acc
    return d
sol=solve_ivp(f,[0,20],th0,method="LSODA",rtol=1e-8,atol=1e-8,dense_output=False)
th=sol.y[:,-1]
print("(b) scipy r:", np.hypot(np.cos(th).sum(),np.sin(th).sum())/N)
print("(c) my kernel r:", run(th0,20.0,dt))
