import numpy as np, fss_study3 as F
A=F.build_A("ring",64); lam2,lmax=F.spectra(A)
ptr,idx,w=F.csr_from_A(A)
print("ring lam2",lam2,"lmax",lmax)

def run(om,th0,K,T):
    dt=min(0.1,0.6/(K*lmax)); N=len(th0)
    th=th0.copy(); k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
    ns=int(T/dt)
    for _ in range(ns): F._rk4_sparse(th,om,ptr,idx,w,K,dt,N,k1,k2,k3,k4,tmp)
    return np.hypot(np.cos(th).sum(),np.sin(th).sum())/N

# 1) r(t) traces
K=40/lam2
for seed in [0,1,7]:
    rng=np.random.default_rng(seed); om=rng.normal(0,1,64); th0=rng.uniform(0,2*np.pi,64)
    tr=[]
    dt=min(0.1,0.6/(K*lmax)); N=64
    th=th0.copy(); k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
    ns=int(100/dt); rec=[]
    for step in range(1,ns+1):
        F._rk4_sparse(th,om,ptr,idx,w,K,dt,N,k1,k2,k3,k4,tmp)
        if step in [int(ns*f) for f in [0.01,0.05,0.1,0.3,0.5,1.0]]:
            rec.append((round(step*dt,2), round(float(np.hypot(np.cos(th).sum(),np.sin(th).sum())/N),4)))
    print("seed",seed,"max|om|",round(float(np.abs(om).max()),2),rec)
