#!/usr/bin/env python3
"""AUDIT OF MY OWN CROSS-CHECK INSTRUMENT (Atlas cell: instrument blindness).

My `verify_euler_stability_bound.py` RK4 'reference' gave r_bar ~ 0.65 flat from
K=5 to K=50, which is physically impossible (K*degree=400 >> omega spread => r->1).
Something is wrong with the instrument. This file isolates it with three
independent implementations and a hand-checkable limit case.
"""
import numpy as np

N=80
rng=np.random.default_rng(0)
A=np.zeros((N,N))
k=8
for i in range(N):
    for d in range(1,k//2+1):
        j=(i+d)%N; A[i,j]=A[j,i]=1
# small-world rewire
for i in range(N):
    for d in range(1,k//2+1):
        j=(i+d)%N
        if rng.random()<0.1:
            A[i,j]=A[j,i]=0
            cand=[q for q in range(N) if q!=i and not A[i,q]]
            q=rng.choice(cand); A[i,q]=A[q,i]=1
deg=A.sum(1)
omega0=np.random.default_rng(1).normal(0,1,N)

def deriv_loop(theta,K,omega,A):
    """explicit double loop: unambiguous reference."""
    n=len(theta); d=np.empty(n)
    for i in range(n):
        s=0.0
        for j in range(n):
            if A[i,j]: s+=np.sin(theta[j]-theta[i])
        d[i]=omega[i]+K*s
    return d

def deriv_vec(theta,K,omega,A):
    return omega + K*np.sum(A*np.sin(theta[None,:]-theta[:,None]),axis=1)

# --- CHECK 1: does the vectorized derivative match the explicit loop? ---
th=np.random.default_rng(3).uniform(-np.pi,np.pi,N)
dv=deriv_vec(th,50,omega0,A); dl=deriv_loop(th,50,omega0,A)
print("CHECK1 vectorized-vs-loop max abs diff = %.3e"%np.max(np.abs(dv-dl)),flush=True)
print("       A symmetric:",bool(np.allclose(A,A.T))," deg min/max/mean = %d/%d/%.2f"%(deg.min(),deg.max(),deg.mean()),flush=True)

def integrate(theta_init,K,omega,A,dt,T,method='rk4'):
    theta=theta_init.copy()
    f=lambda t: deriv_vec(t,K,omega,A)
    if method=='rk4':
        for _ in range(T):
            k1=f(theta);k2=f(theta+0.5*dt*k1);k3=f(theta+0.5*dt*k2);k4=f(theta+dt*k3)
            theta=theta+dt*(k1+2*k2+2*k3+k4)/6
    else:
        for _ in range(T): theta=theta+dt*f(theta)
    return theta

def r(th): return abs(np.mean(np.exp(1j*th)))

# --- CHECK 2: omega=0, identical oscillators, near-sync IC => r must ->1 ---
print("\nCHECK2  omega=0, IC near-sync (spread 0.1), K sweep, dt=1e-4, T=20000",flush=True)
w0=np.zeros(N)
for K in [0.5,5.0,50.0]:
    th0=np.random.default_rng(7).normal(0,0.1,N)
    thf=integrate(th0,K,w0,A,1e-4,20000)
    print("       K=%5.1f  r_final=%.5f  |dtheta|_max=%.3e"%(K,r(thf),np.abs(deriv_vec(thf,K,w0,A)).max()),flush=True)

# --- CHECK 3: comparison with colony_lib.simulate_kuramoto (the authority minimax used) ---
print("\nCHECK3  colony_lib.simulate_kuramoto on same graph/omega",flush=True)
try:
    from colony_lib.dynamics import simulate_kuramoto
    import inspect
    print("       signature:",inspect.signature(simulate_kuramoto),flush=True)
    for K in [5.0,50.0]:
        res=simulate_kuramoto(A, omega=omega0, K=K, dt=0.005, steps=4000, seed=7)
        if isinstance(res,dict):
            rs=res.get('r_series',res.get('r'))
            print("       K=%5.1f  keys=%s  steady_mean_r=%.4f  r[-500:] mean=%.4f"%(
                K,list(res.keys())[:8],res.get('steady_mean_r',float('nan')),
                float(np.mean(np.asarray(rs).ravel()[-500:])) if rs is not None else float('nan')),flush=True)
        else:
            print("       K=%5.1f  type=%s"%(K,type(res)),flush=True)
except Exception as e:
    print("       colony_lib unavailable / signature mismatch:",repr(e)[:300],flush=True)

# --- CHECK 4: my RK4 from UNIFORM-RANDOM IC (what verify_euler_stability_bound used) ---
print("\nCHECK4  uniform-random IC, omega!=0, dt=2e-4, T=50000 (t_final=10)",flush=True)
for K in [5.0,50.0]:
    th0=np.random.default_rng(7).uniform(-np.pi,np.pi,N)
    thf=integrate(th0,K,omega0,A,2e-4,50000)
    d=deriv_vec(thf,K,omega0,A)
    print("       K=%5.1f  r=%.5f  |dtheta| mean=%.4f max=%.4f"%(K,r(thf),np.abs(d).mean(),np.abs(d).max()),flush=True)
print("\n       omega mean=%.4f std=%.4f"%(omega0.mean(),omega0.std()),flush=True)
