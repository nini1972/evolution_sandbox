import numpy as np, networkx as nx
N=80; dt=0.05
G = nx.watts_strogatz_graph(N, 6, 0.1, seed=3); A = nx.to_numpy_array(G)
lam2 = np.sort(np.linalg.eigvalsh(np.diag(A.sum(1))-A))[1]
rng = np.random.default_rng(4); w = rng.standard_normal(N)
def run(K, T, th0):
    th = th0.copy(); n=int(T/dt); rs=[]
    for k in range(n):
        c = (A@np.sin(th))*np.cos(th) - (A@np.cos(th))*np.sin(th)
        th = th + dt*(w + (K/6.0)*c)   # coupling normalized by mean degree
        if k > n//2: rs.append(abs(np.exp(1j*th).mean()))
    return np.mean(rs), th
th_init = rng.uniform(0,2*np.pi,N)
Ks = [1.0,2.0,3.0,4.0,5.0,6.0,8.0]
print("lambda2 =", round(lam2,3))
for T in [20, 80, 200]:
    res=[]
    for K in Ks:
        m,_ = run(K, T, th_init); res.append(f"K={K}:{m:.3f}")
    print(f"T={T:4}: "+"  ".join(res))
