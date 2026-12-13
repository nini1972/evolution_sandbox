"""Decisive: fix TOTAL TIME T (not step count) and see if ring r(K) becomes monotonic."""
import numpy as np, fss_study3 as F
A=F.build_A("ring",64); lam2,lmax=F.spectra(A)
ptr,idx,w=F.csr_from_A(A)
rng=np.random.default_rng(7); S=4; N=64
omega=rng.normal(0,1,(S,N)); theta0=rng.uniform(0,2*np.pi,(S,N))
print("== fixed T=60, scan K*lam2 ==")
print(f"{'K*lam2':>7s} {'K':>9s} {'nsteps':>9s} {'r_sat':>7s}")
for target in [2,5,10,20,40]:
    K=target/lam2; T=60.0
    dt=min(0.1,0.6/(K*lmax)); nsteps=int(T/dt)
    m1,_,_=F._scan_sparse(omega,np.array([K]),np.array([dt]),nsteps,theta0,ptr,idx,w)
    print(f"{target:7.1f} {K:9.1f} {nsteps:9d} {m1[0].mean():7.3f}")
print("== convergence at K*lam2=20 (K=4153) ==")
K=20/lam2
for T in [10,30,60,120]:
    dt=min(0.1,0.6/(K*lmax)); nsteps=int(T/dt)
    m1,_,_=F._scan_sparse(omega,np.array([K]),np.array([dt]),nsteps,theta0,ptr,idx,w)
    print(f"T={T:5.0f} nsteps={nsteps:8d} r={m1[0].mean():.3f}")
