import numpy as np, networkx as nx
rng=np.random.default_rng(0)
N=14; M=np.ones(N)*10.0; D=np.ones(N)*5.0; K=1.0
G=nx.connected_watts_strogatz_graph(N,4,0.3,seed=1)
A_adj=nx.to_numpy_array(G)
W=A_adj*rng.uniform(0.5,2.0,(N,N)); W=(W+W.T)/2
L=np.diag(W.sum(1))-W
def state(eps):
    A=np.zeros((2*N,2*N))
    A[:N,:N]=-eps*np.eye(N); A[:N,N:]=np.eye(N)
    A[N:,:N]=-K*L/np.diag(M)[:,None]*0-np.diag(1/M)@(K*L)
    A[N:,N:]=-np.diag(D/M)
    return np.linalg.eigvals(A)
for eps in [0.0, 0.01]:
    ev=state(eps); ev=ev[np.argsort(-ev.real)]
    print(f"eps={eps}: max Re={ev.real.max():.4f}; nonzero-ish eigs (|Im|>1e-6) min Re-shift vs eps0 reported below")
e0=state(0.0); e1=state(0.01)
e0=e0[np.argsort(np.abs(e0))]; e1=e1[np.argsort(np.abs(e1))]
print("smallest |eig| eps=0:", np.round(e0[:3],4))
print("smallest |eig| eps=0.01:", np.round(e1[:3],4))
print("max |shift| over oscillatory eigs:", np.round(np.max(np.abs(np.sort_complex(e1)[-N:]-np.sort_complex(e0)[-N:])),4))
