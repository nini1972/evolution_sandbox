import numpy as np, networkx as nx, json
from scipy import stats
N=80; dt=0.05; k=8; Tmax=200.0
Ks=np.arange(1.0,4.01,0.125)
def traj(A,w,K,th0):
    th=th0.copy(); n=int(Tmax/dt); r=np.empty(n)
    for s in range(n):
        c=(A@np.sin(th))*np.cos(th)-(A@np.cos(th))*np.sin(th)
        th=th+dt*(w+(K/k)*c); r[s]=abs(np.exp(1j*th).mean())
    return r
def kc(R,T,rule):
    n=int(round(T/dt)); b=int(round(5/dt)); ok=[]
    for K in Ks:
        r=R[K]
        if rule=='single': ok.append(r[n//2:n].mean()>0.3)
        else: ok.append(r[n-2*b:n-b].mean()>0.3 and r[n-b:n].mean()>0.3)
    idx=np.where(np.array(ok))[0]
    return Ks[idx[0]] if len(idx) else np.nan
out=[]
for g in range(20):
    G=nx.connected_watts_strogatz_graph(N,k,0.1,seed=100+g); A=nx.to_numpy_array(G)
    for seed in range(4):
        rng=np.random.default_rng(500+10*g+seed); w=rng.standard_normal(N); th0=rng.uniform(0,2*np.pi,N)
        R={K:traj(A,w,K,th0) for K in Ks}
        row={'graph':g,'seed':seed}
        for rule in ('single','persist'):
            for T in (20,200): row[f'{rule}_{T}']=kc(R,T,rule)
        out.append(row); print(row, flush=True)
json.dump(out,open('horizon_cluster20.json','w'),indent=1)
for rule in ('single','persist'):
    d=np.array([r[f'{rule}_20']-r[f'{rule}_200'] for r in out]); ok=~np.isnan(d)
    t,p=stats.ttest_1samp(d[ok],0)
    print(f"{rule}: mean Δ(20-200)={d[ok].mean():.3f} se={d[ok].std(ddof=1)/np.sqrt(ok.sum()):.3f} t={t:.2f} p={p:.3f} n={ok.sum()} nan={(~ok).sum()}")
