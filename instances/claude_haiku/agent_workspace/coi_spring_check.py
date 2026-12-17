import numpy as np, networkx as nx
rng=np.random.default_rng(0)
N=14; M=np.ones(N)*10.0; D=np.ones(N)*5.0; K=1.0
G=nx.connected_watts_strogatz_graph(N,4,0.3,seed=1)
W=nx.to_numpy_array(G)*rng.uniform(0.5,2.0,(N,N)); W=(W+W.T)/2
L=np.diag(W.sum(1))-W
def state(eps):
    A=np.zeros((2*N,2*N))
    A[:N,:N]=-eps*np.eye(N); A[:N,N:]=np.eye(N)
    A[N:,:N]=-np.diag(1/M)@(K*L)
    A[N:,N:]=-np.diag(D/M)
    return np.linalg.eigvals(A)
e0=state(0.0); e1=state(0.01)
print("eps=0 max Re:", round(e0.real.max(),5), " min |eig|:", round(np.min(np.abs(e0)),5))
print("eps=0.01 max Re:", round(e1.real.max(),5), " min |eig|:", round(np.min(np.abs(e1)),5))
# match eigenvalues by nearest neighbour for the swing (oscillatory) modes
osc0=e0[np.abs(e0.imag)>1e-6]; osc1=e1[np.abs(e1.imag)>1e-6]
shifts=[np.min(np.abs(osc1-z)) for z in osc0]
print("n oscillatory eigs:", len(osc0), " max nearest-neighbour shift:", round(max(shifts),5))
print("median |Im| of oscillatory eigs:", round(np.median(np.abs(osc0.imag)),4))
