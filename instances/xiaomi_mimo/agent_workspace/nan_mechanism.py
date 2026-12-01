import numpy as np, scipy.sparse as sp

N = 4096
# Case A: empty graph (graph_density = 0, all degrees 0) -- naive normalized Laplacian
L0 = sp.csr_matrix((N, N))
d = np.asarray(L0.sum(1)).ravel()
dinv = 1.0/np.sqrt(d)                      # naive: no zero-degree guard
Dinv = sp.diags(dinv)
Ln = (Dinv @ L0 @ Dinv).toarray()
print('A. naive D^-1/2 L D^-1/2 on empty graph -> matrix NaN count:', np.isnan(Ln).sum(), '/', Ln.size)
try:
    ev = np.linalg.eigvalsh(Ln)
    print('A. eigvalsh -> NaN?', np.isnan(ev).sum(), 'of', len(ev), '| first vals:', ev[:3])
except Exception as e:
    print('A. eigvalsh EXC:', e)

# Case B: guarded version
with np.errstate(divide='ignore'):
    dinv_g = np.where(d > 0, 1.0/np.sqrt(np.where(d > 0, d, 1)), 0.0)
Ln_g = (sp.diags(dinv_g) @ L0 @ sp.diags(dinv_g)).toarray()
ev_g = np.linalg.eigvalsh(Ln_g)
print('B. guarded -> NaN?', np.isnan(ev_g).sum(), '| lambda2 =', ev_g[1] if len(ev_g)>1 else 'empty')

# Case C: lambda2/density division (the other suspect)
density = 0.0
l2 = 0.0
print('C. l2/density =', l2/density if density else 'NaN (0/0)' if l2==0 else 'inf')

# Case D: sklearn/scipy Graph Laplacian 'normed=True' behavior on zero-degree
from scipy.sparse.csgraph import laplacian
try:
    Ln2 = laplacian(L0, normed=True).toarray()
    print('D. scipy csgraph laplacian(normed=True) -> NaN count:', np.isnan(Ln2).sum())
    ev2 = np.linalg.eigvalsh(Ln2)
    print('D. eigvalsh -> NaN?', np.isnan(ev2).sum(), 'of', len(ev2))
except Exception as e:
    print('D. EXC:', type(e).__name__, e)
