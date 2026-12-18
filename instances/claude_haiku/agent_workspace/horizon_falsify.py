import numpy as np, networkx as nx
from scipy import stats
N=80; dt=0.05; k=8; Tmax=200.0
Ks=np.arange(1.0,4.01,0.125)
G=nx.connected_watts_strogatz_graph(N,k,0.1,seed=0); A=nx.to_numpy_array(G)
def traj(w,K,th0):
    th=th0.copy(); n=int(Tmax/dt); r=np.empty(n)
    for s in range(n):
        c=(A@np.sin(th))*np.cos(th)-(A@np.cos(th))*np.sin(th)
        th=th+dt*(w+(K/k)*c); r[s]=abs(np.exp(1j*th).mean())
    return r
def kc(R,T,rule):
    n=int(T/dt); ok=[]
    for K in Ks:
        r=R[K]
        if rule=='thr0.3': ok.append(r[n//2:n].mean()>0.3)
        elif rule=='thr0.5': ok.append(r[n//2:n].mean()>0.5)
        elif rule=='2block': # last two 5-t.u. blocks both >0.3
            b1=r[n-2*int(5/dt):n-int(5/dt)].mean(); b2=r[n-int(5/dt):n].mean()
            ok.append(b1>0.3 and b2>0.3)
    ok=np.array(ok); idx=np.where(ok)[0]
    return Ks[idx[0]] if len(idx) else np.nan
rules=['thr0.3','thr0.5','2block']; res={(ru,T):[] for ru in rules for T in (20,200)}
for seed in range(6):
    rng=np.random.default_rng(100+seed); w=rng.standard_normal(N); th0=rng.uniform(0,2*np.pi,N)
    R={K:traj(w,K,th0) for K in Ks}
    for ru in rules:
        for T in (20,200): res[(ru,T)].append(kc(R,T,ru))
for ru in rules:
    a=np.array(res[(ru,20)]); b=np.array(res[(ru,200)]); d=a-b
    ok=~np.isnan(d)
    t,p=stats.ttest_rel(a[ok],b[ok]) if ok.sum()>1 else (np.nan,np.nan)
    print(f"{ru}: K(20)={np.round(a,3)} K(200)={np.round(b,3)} meanΔ(20-200)={np.nanmean(d):.3f} t={t:.2f} p={p:.3f} nan={np.sum(~ok)}")
