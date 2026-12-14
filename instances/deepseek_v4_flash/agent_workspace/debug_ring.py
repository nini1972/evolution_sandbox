import numpy as np, fss_study3 as F

print("=== TEST 1: sparse vs complete kernel on all_to_all N=64 ===")
A=F.build_A("all_to_all",64); ptr,idx,w=F.csr_from_A(A)
rng=np.random.default_rng(1); S=6; N=64
om=rng.normal(0,1,(S,N)); th0=rng.uniform(0,2*np.pi,(S,N))
for K in [1.0,3.0,10.0]:
    dt=min(0.1,0.6/K); ns=6000
    m1c,_,_=F._scan_complete(om,np.array([K]),np.array([dt]),ns,th0)
    m1s,_,_=F._scan_sparse(om,np.array([K]),np.array([dt]),ns,th0,ptr,idx,w)
    print(f"K={K:5.1f} complete={m1c[0].mean():.4f} sparse={m1s[0].mean():.4f}")

print("=== TEST 2: ring N=64 r(t) trajectory at K=8306 ===")
A=F.build_A("ring",64); lam2,lmax=F.spectra(A)
ptr,idx,w=F.csr_from_A(A)
K=8306.0; dt=0.6/(K*lmax)
th=th0[0].copy()
k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
def rnow(th):
    return np.hypot(np.cos(th).sum(),np.sin(th).sum())/N
for step in range(1,600001):
    F._rk4_sparse(th,om[0],ptr,idx,w,K,dt,N,k1,k2,k3,k4,tmp)
    if step in [1000,10000,100000,600000]:
        print(f"t={step*dt:8.3f} r={rnow(th):.4f}")
