"""Decisive probe: is the ring's susceptibility peak real, or is the ring simply
not synchronizing inside the K-window? Print full r(K), chi(K) for ring N=64."""
import numpy as np, fss_study3 as F

A = F.build_A("ring", 64)
lam2, lmax = F.spectra(A)
print(f"ring N=64: lam2={lam2:.5f} lmax={lmax:.4f}  (2/lam2={2/lam2:.1f}, 10/lam2={10/lam2:.1f})")

# wide window: up to 20/lam2
Ks = np.geomspace(0.05, 20/lam2, 30)
n_steps = int(np.ceil(30*lmax/lam2))
dt_arr = np.array([min(0.1, 0.6/(K*lmax)) for K in Ks])
rng = np.random.default_rng(1234)
omega = rng.normal(0,1,(16,64)); theta0 = rng.uniform(0,2*np.pi,(16,64))
ptr,idx,w = F.csr_from_A(A)
m1,m2,mx = F._scan_sparse(omega, Ks, dt_arr, n_steps, theta0, ptr, idx, w)
r = m1.mean(1); r2 = m2.mean(1); chi = 64*(r2-r**2)
print(f"n_steps={n_steps}")
print(f"{'K':>10s} {'K*lam2':>8s} {'r':>7s} {'chi':>9s}")
for i in range(0,len(Ks),2):
    print(f"{Ks[i]:10.2f} {Ks[i]*lam2:8.3f} {r[i]:7.3f} {chi[i]:9.2f}")
print(f"peak K={Ks[np.argmax(chi)]:.2f}  r_sat@Kmax={r[-1]:.3f}")
