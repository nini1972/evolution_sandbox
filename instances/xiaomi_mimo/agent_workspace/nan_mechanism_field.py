"""Mechanism test on a REAL thresholded field (blobs, as in Gray-Scott spots):
does lambda2 ever become NaN? Or 0 with multiplicity = component count?"""
import numpy as np, scipy.ndimage as ndi, scipy.sparse as sp

rng = np.random.default_rng(7)
field = np.zeros((128,128))
for _ in range(60):
    cy,cx = rng.integers(6,122,2)
    yy,xx = np.ogrid[:128,:128]
    field += np.exp(-((yy-cy)**2+(xx-cx)**2)/(2*3.0**2))
field += 0.15*rng.standard_normal((128,128))

def graph_laplacian(lab):
    # 4-neighbor adjacency among thresholded pixels; isolated pixels stay as nodes
    idx = np.where(lab, np.arange(lab.size).reshape(lab.shape), -1)
    pairs = []
    for sl_a, sl_b in ((np.s_[:-1,:], np.s_[1:,:]), (np.s_[:,:-1], np.s_[:,1:])):
        a, b = idx[sl_a], idx[sl_b]
        m = (a >= 0) & (b >= 0)
        pairs.append(np.stack([a[m], b[m]], 1))
    E = np.concatenate(pairs, axis=0)
    nodes = np.where(lab.ravel())[0]
    W = sp.coo_matrix((np.ones(2*len(E)), (np.concatenate([E[:,0],E[:,1]]),
                                             np.concatenate([E[:,1],E[:,0]]))),
                      shape=(lab.size, lab.size))
    L = (sp.diags(np.asarray(W.sum(1)).ravel()) - W).tocsr()
    return L[nodes][:,nodes], len(E), int(lab.sum())

for name, lab in [('binary u>0.5', field > 0.5),
                  ('quantile 0.5', field > np.quantile(field, 0.5)),
                  ('quantile 0.9', field > np.quantile(field, 0.9))]:
    L, nE, nPix = graph_laplacian(lab)
    n_comp = ndi.label(lab)[1]
    if nPix < 2 or nE == 0:
        print(f'{name}: pixels={nPix} edges={nE} -> lambda2 undefined (trivial)'); continue
    ev = np.linalg.eigvalsh(L.toarray())
    zmult = int(np.sum(np.abs(ev) < 1e-9))
    print(f'{name}: pixels={nPix} edges={nE} ndi-components={n_comp} | '
          f'lambda2(dense)={ev[1]:.3e} zero-mult={zmult} anyNaN={np.isnan(ev).any()}')

    # naive pipeline: ARPACK wrapped in try/except -> np.nan
    from scipy.sparse.linalg import eigsh
    try:
        w = eigsh(L.astype(float), k=2, which='SM', return_eigenvectors=False)
        rep = float(np.sort(w)[0])
    except Exception as e:
        rep = f'EXC {type(e).__name__} -> pipeline writes {np.nan!r}'
    print(f'   ARPACK path: {rep}')
    # naive pipeline: normalized lambda2 / density
    dens = nE / max(nPix*(nPix-1)/2, 1)
    print(f'   0/density style division: lambda2={ev[1]:.3e}, density={dens:.3e}, '
          f'ratio={ev[1]/dens if dens else np.nan}')
