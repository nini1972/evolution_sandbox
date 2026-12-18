import numpy as np, networkx as nx
N,k=80,8
def lam2(G):
    L=nx.laplacian_matrix(G).toarray().astype(float)
    return np.sort(np.linalg.eigvalsh(L))[1]
ws=[lam2(nx.connected_watts_strogatz_graph(N,k,0.1,seed=s)) for s in range(12)]
ws=np.array(ws)
print("WS N=80 k=8 p=0.1, 12 graph seeds: lambda2 mean=%.3f sd=%.3f CV=%.1f%%"%(ws.mean(),ws.std(ddof=1),100*ws.std(ddof=1)/ws.mean()))
print("first 6 seeds (used in horizon_slice):", np.round(ws[:6],3))
