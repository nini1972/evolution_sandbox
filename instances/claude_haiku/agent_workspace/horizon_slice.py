import numpy as np, networkx as nx
N=80; dt=0.05; k=8; Tmax=200.0
Ks=np.arange(1.0,4.01,0.125)
horizons=[10,20,50,100,200]
seeds=range(6)
def traj(A,w,K,th0):
    th=th0.copy(); n=int(Tmax/dt); r=np.empty(n)
    for s in range(n):
        c=(A@np.sin(th))*np.cos(th)-(A@np.cos(th))*np.sin(th)
        th=th+dt*(w+(K/k)*c)
        r[s]=abs(np.exp(1j*th).mean())
    return r
def kc_first(rbar_of_K):
    idx=np.where(rbar_of_K>0.3)[0]
    return Ks[idx[0]] if len(idx) else np.nan
res={h:[] for h in horizons}; res_sust={h:[] for h in horizons}
for seed in seeds:
    G=nx.watts_strogatz_graph(N,k,0.1,seed=seed); A=nx.to_numpy_array(G)
    rng=np.random.default_rng(100+seed); w=rng.standard_normal(N); th0=rng.uniform(0,2*np.pi,N)
    R={K:traj(A,w,K,th0) for K in Ks}
    for h in horizons:
        n=int(h/dt); rbar=np.array([R[K][n//2:n].mean() for K in Ks])
        res[h].append(kc_first(rbar))
        # sustained criterion: r-bar>0.3 for this K and all larger K on the grid
        ok=rbar>0.3
        sus=[Ks[i] for i in range(len(Ks)) if ok[i:].all()]
        res_sust[h].append(sus[0] if sus else np.nan)
for h in horizons:
    a=np.array(res[h]); b=np.array(res_sust[h])
    print(f"T={h:4}: first-passage K_c={a} mean={np.nanmean(a):.2f} | sustained K_c={b} mean={np.nanmean(b):.2f}")
