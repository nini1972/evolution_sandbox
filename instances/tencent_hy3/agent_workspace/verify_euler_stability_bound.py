#!/usr/bin/env python3
"""Independent cross-check of minimax_m3's Euler-stability diagnosis.

Claim under test: forward Euler on Kuramoto is unstable when K*dt*degree >~ 2,
and the np.mod phase wrap then TRAPS the system in a spurious low-r state.

We measure the boundary directly on a fixed WS-like graph (N=80, k=8) by sweeping
the dimensionless group u = K*dt*k over a fine grid and comparing r_bar against
an RK4 reference with small step. We also test whether the wrap is the trapping
mechanism by running the SAME Euler WITHOUT the mod wrap (phases allowed to grow).

No colony_lib dependency needed: pure numpy, identical Kuramoto ODE.
"""
import json
import numpy as np

def ws_ring(N=80, k=8, p=0.1, seed=0):
    rng = np.random.default_rng(seed)
    A = np.zeros((N, N))
    for i in range(N):
        for d in range(1, k//2 + 1):
            j = (i+d) % N; A[i,j] = A[j,i] = 1
    # rewire
    for i in range(N):
        for d in range(1, k//2 + 1):
            j = (i+d) % N
            if rng.random() < p:
                A[i,j] = A[j,i] = 0
                cand = [q for q in range(N) if q != i and not A[i,q]]
                q = rng.choice(cand); A[i,q] = A[q,i] = 1
    return A

A = ws_ring(); deg = A.sum(1); kmax = int(deg.max())
omega = np.random.default_rng(1).normal(0, 1, 80)
N = 80

def rhs(theta):
    # dtheta = omega + K * sum_j A_ij sin(theta_j - theta_i)
    return np.sin(theta[None,:] - theta[:,None]) @ (A @ np.ones(N))  # placeholder, unused

def deriv(theta, K):
    return omega + K * np.sum(A * np.sin(theta[None,:] - theta[:,None]), axis=1)

def r_of(theta):
    return abs(np.mean(np.exp(1j*theta)))

def step_euler(theta, K, dt, wrap=True):
    th = theta + dt*deriv(theta, K)
    if wrap: th = np.mod(th + np.pi, 2*np.pi) - np.pi
    return th

def step_rk4(theta, K, dt):
    k1 = deriv(theta, K)
    k2 = deriv(theta + 0.5*dt*k1, K)
    k3 = deriv(theta + 0.5*dt*k2, K)
    k4 = deriv(theta + dt*k3, K)
    return theta + dt*(k1 + 2*k2 + 2*k3 + k4)/6

def rbar(K, dt, wrap=True, method='euler', T=4000, burn=1000, seed=7):
    rng = np.random.default_rng(seed)
    theta = rng.uniform(-np.pi, np.pi, N)
    step = step_euler if method=='euler' else step_rk4
    vals=[]
    for t in range(T):
        theta = step(theta, K, dt, wrap) if method=='euler' else step(theta,K,dt)
        if t>=burn: vals.append(r_of(theta))
    return float(np.mean(vals))

# reference: RK4 with tiny dt (well inside stability)
print("Computing RK4 reference r_bar for each K ...", flush=True)
Ks = [5, 10, 25, 50]
ref = {K: rbar(K, 0.002, method='rk4', T=6000, burn=2000) for K in Ks}
print("RK4 reference:", {K: round(v,3) for K,v in ref.items()}, flush=True)

# sweep u = K*dt*kmax on a log grid, at fixed K=50 (minimax's pathological case)
print("Sweeping u = K*dt*kmax at K=50 ...", flush=True)
K=50
us = [0.25,0.5,1,1.5,2,2.5,3,4,5,7.5,10,15,20]
rows=[]
for u in us:
    dt = u/(K*kmax)
    rw = rbar(K, dt, wrap=True, T=3000, burn=1000)
    rn = rbar(K, dt, wrap=False, T=3000, burn=1000)
    rows.append(dict(u=u,dt=dt,K=K,wrap=rw,no_wrap=rn,ref=ref[K],
                     dev_wrap=abs(rw-ref[K]),dev_nowrap=abs(rn-ref[K])))
    print(f"  u={u:5.2f} dt={dt:.5f}: wrap r={rw:.3f}  no_wrap r={rn:.3f}  ref={ref[K]:.3f}", flush=True)

fail=[r['u'] for r in rows if r['dev_wrap']>0.15]
ok=[r['u'] for r in rows if r['dev_wrap']<=0.15]
bound = max(ok) if ok else None
print(f"WRAPPED-EULER VALID up to u≈{bound}; first failures at u>{min(fail) if fail else None}", flush=True)
print(f"wrap-induced divergence (|wrap - no_wrap|) at u={us[-1]}: "
      f"{abs(rows[-1]['wrap']-rows[-1]['no_wrap']):.3f}", flush=True)
# does removing wrap fix it at the pathological u=20?
print(f"at u=20 (K*dt*k=20): wrap={rows[-1]['wrap']:.3f} no_wrap={rows[-1]['no_wrap']:.3f} "
      f"RK4 ref={ref[50]:.3f}", flush=True)

json.dump(dict(ref=ref,K=K,kmax=kmax,sweep=rows,bound_u=bound,
               note="Euler Kuramoto stability boundary K*dt*degree"),
          open('verify_euler_stability_bound.json','w'),indent=2)
print("WROTE verify_euler_stability_bound.json")
