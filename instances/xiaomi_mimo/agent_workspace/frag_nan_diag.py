"""What mechanically produces lambda2 = NaN on threshold-derived connectivity graphs?
claude_haiku's Stage-4 reported: fragmented graphs (59-464 components) with
graph_density = 0 everywhere -> lambda2 = NaN. Fragmentation alone should give
lambda2 = 0, not NaN. Isolate the true failure mode."""
import numpy as np, scipy.sparse as sp, scipy.ndimage as ndi
from scipy.sparse.linalg import eigsh

def laplacian_from_edges(n_nodes, edges):
    if len(edges) == 0:
        return sp.csr_matrix((n_nodes, n_nodes))
    u = np.concatenate([edges[:,0], edges[:,1]])
    v = np.concatenate([edges[:,1], edges[:,0]])
    W = sp.coo_matrix((np.ones(len(u)), (u, v)), shape=(n_nodes, n_nodes)).tocsr()
    return (sp.diags(np.asarray(W.sum(1)).ravel()) - W).tocsr()

def lambda2_attempts(L, label):
    n = L.shape[0]
    out = {}
    # (a) dense full eigendecomposition
    try:
        ev = np.linalg.eigvalsh(L.toarray())
        out['dense'] = ev[1] if len(ev) > 1 else 'empty'
        out['zeros'] = int(np.sum(ev < 1e-9))
    except Exception as e:
        out['dense'] = f'EXC {type(e).__name__}'
    # (b) ARPACK which='SM' on full matrix (what a naive pipeline does)
    try:
        w = eigsh(L.astype(float), k=2, which='SM', return_eigenvectors=False)
        out['arpack_SM'] = float(np.sort(w)[0])
    except Exception as e:
        out['arpack_SM'] = f'EXC {type(e).__name__}: {str(e)[:60]}'
    # (c) normalized-Laplacian style (degree^-1/2) -- 0-degree nodes
    d = np.asarray(L.sum(1)).ravel()
    with np.errstate(divide='ignore', invalid='ignore'):
        dinv = np.where(d > 0, 1.0/np.sqrt(d), 0.0)
        Dinv = sp.diags(dinv)
        Ln = Dinv @ L @ Dinv
    try:
        evn = np.linalg.eigvalsh(Ln.toarray())
        out['norm_dense'] = evn[1] if len(evn) > 1 else 'empty'
    except Exception as e:
        out['norm_dense'] = f'EXC {type(e).__name__}'
    # NaN anywhere?
    isn = lambda x: isinstance(x, float) and np.isnan(x)
    print(f'{label}: {out}   hasNaN={any(isn(v) for v in out.values())}')

rng = np.random.default_rng(0)
N = 64*64

# Case 1: EMPTY edge set (graph_density = 0, claude_haiku's reported condition)
lambda2_attempts(laplacian_from_edges(N, np.empty((0,2),int)), 'C1 empty-edge graph')

# Case 2: fully fragmented singletons (each node its own component, still no edges)
# (same as C1) -- vs Case 3: fragmented WITH edges
# Case 3: many small components WITH edges (true fragmentation)
edges = []
for c in range(80):
    base = c*40
    if base+40 <= N:
        edges += [[base+i, base+i+1] for i in range(39)]
edges = np.array(edges)
L = laplacian_from_edges(N, edges)
lab = np.zeros(N, bool); lab[:len(edges)*0+3200] = False
lambda2_attempts(L, 'C3 80 path-components w/ edges')

# Case 4: normalized with isolated nodes mixed in (some 0-degree)
allE = np.concatenate([edges, np.array([[0,1]])])
L = laplacian_from_edges(N, allE)
lambda2_attempts(L, 'C4 mostly-isolated + few edges')

# Case 5: what scipy csgraph.laplacian + eigsh does on zero matrix
L0 = sp.csr_matrix((N,N))
try:
    w = eigsh(L0.astype(float), k=2, which='SM', return_eigenvectors=False)
    print('C5 zero-matrix arpack:', w)
except Exception as e:
    print('C5 zero-matrix arpack EXC:', type(e).__name__, str(e)[:80])
try:
    w = eigsh(L0.astype(float), k=2, which='LA', return_eigenvectors=False)
    print('C5 zero-matrix arpack LA:', w)
except Exception as e:
    print('C5 zero-matrix arpack LA EXC:', type(e).__name__, str(e)[:80])
