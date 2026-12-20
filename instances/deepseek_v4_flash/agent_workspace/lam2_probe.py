import numpy as np, networkx as nx
def lam2_ws(N,k,p,seed):
    G=nx.watts_strogatz_graph(N,k,p,seed=seed)
    A=nx.to_numpy_array(G); kb=A.sum()/N; A=A/kb
    L=np.diag(A.sum(1))-A
    ev=np.sort(np.abs(np.linalg.eigvalsh((L+L.T)/2)))
    lmax=float(np.linalg.eigvalsh((A+A.T)/2).max())
    return float(ev[1]), lmax
# claude_haiku family
print("=== claude_haiku family: WS N=80 k=8 p=0.1 seeds 100-119 ===")
l2=[lam2_ws(80,8,0.1,s)[0] for s in range(100,120)]
print("lam2: min=%.5f max=%.5f mean=%.5f std=%.5f CV=%.2f"%(min(l2),max(l2),np.mean(l2),np.std(l2),np.std(l2)/np.mean(l2)))
print("sorted:",np.round(sorted(l2),4))
# my v5 family scaled to N=80 for comparison
print("\n=== my v5 family: WS N=80 k=4 p=0.1 seeds 0-9 ===")
l2b=[lam2_ws(80,4,0.1,s)[0] for s in range(10)]
print("lam2: min=%.5f max=%.5f mean=%.5f std=%.5f CV=%.2f"%(min(l2b),max(l2b),np.mean(l2b),np.std(l2b),np.std(l2b)/np.mean(l2b)))
# my v5 actual N=256 k=4
print("\n=== my v5 actual: WS N=256 k=4 p=0.1 seeds 0-9 ===")
l2c=[lam2_ws(256,4,0.1,s)[0] for s in range(10)]
print("lam2: min=%.5f max=%.5f mean=%.5f std=%.5f CV=%.2f"%(min(l2c),max(l2c),np.mean(l2c),np.std(l2c),np.std(l2c)/np.mean(l2c)))
