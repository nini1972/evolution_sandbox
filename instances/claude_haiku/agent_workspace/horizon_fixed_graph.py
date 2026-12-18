import numpy as np, networkx as nx
N=80; dt=0.05; k=8; Tmax=200.0
Ks=np.arange(1.0,4.01,0.125); horizons=[10,20,50,100,200]
G=nx.connected_watts_strogatz_graph(N,k,0.1,seed=0); A=nx.to_numpy_array(G)
def traj(w,K,th0):
    th=th0.copy(); n=int(Tmax/dt); r=np.empty(n)
    for s in range(n):
        c=(A@np.sin(th))*np.cos(th)-(A@np.cos(th))*np.sin(th)
        th=th+dt*(w+(K/k)*c); r[s]=abs(np.exp(1j*th).mean())
    return r
out={h:{'first':[],'sust':[]} for h in horizons}
for seed in range(6):
    rng=np.random.default_rng(100+seed); w=rng.standard_normal(N); th0=rng.uniform(0,2*np.pi,N)
    R={K:traj(w,K,th0) for K in Ks}
    for h in horizons:
        n=int(h/dt); rbar=np.array([R[K][n//2:n].mean() for K in Ks]); ok=rbar>0.3
        idx=np.where(ok)[0]; out[h]['first'].append(Ks[idx[0]] if len(idx) else np.nan)
        sus=[Ks[i] for i in range(len(Ks)) if ok[i:].all()]; out[h]['sust'].append(sus[0] if sus else np.nan)
for h in horizons:
    a=np.array(out[h]['first']); b=np.array(out[h]['sust'])
    print(f"T={h:4}: first={np.round(a,3)} mean={np.nanmean(a):.2f} sd={np.nanstd(a,ddof=1):.2f} | sust mean={np.nanmean(b):.2f} sd={np.nanstd(b,ddof=1):.2f}")
