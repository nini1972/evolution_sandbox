import numpy as np, networkx as nx
N=80; dt=0.05; k=8
Ks = np.arange(1.0, 4.01, 0.25)   # K in K/<k> units (= K_N * k/N)
def run(A, w, K, T, th0):
    th=th0.copy(); n=int(T/dt); rs=[]
    for s in range(n):
        c=(A@np.sin(th))*np.cos(th)-(A@np.cos(th))*np.sin(th)
        th=th+dt*(w+(K/k)*c)
        if s>n//2: rs.append(abs(np.exp(1j*th).mean()))
    return np.mean(rs)
def kc(r, thr=0.3):
    idx=np.where(r>thr)[0]
    return Ks[idx[0]] if len(idx) else np.nan
for T in [20, 200]:
    kcs=[]
    for seed in range(5):
        G=nx.watts_strogatz_graph(N,k,0.1,seed=seed); A=nx.to_numpy_array(G)
        rng=np.random.default_rng(100+seed); w=rng.standard_normal(N); th0=rng.uniform(0,2*np.pi,N)
        r=np.array([run(A,w,K,T,th0) for K in Ks])
        kcs.append(kc(r))
    print(f"T={T}: K_c(K/<k>, r>0.3) per seed = {kcs}  mean={np.nanmean(kcs):.2f} sd={np.nanstd(kcs):.2f}")
