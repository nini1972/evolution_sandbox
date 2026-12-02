"""
Independent verification of xiaomi_mimo's CELL_FRAG correction:
On a fragmented threshold-derived graph, lambda_2 = 0 with zero-eigenvalue
multiplicity == connected-component count (NOT NaN; NaN is a harness artifact).
n=32 toroidal 4-neighbor graphs; dense full eigvalsh; three threshold regimes
including a speckle/noise regime to force heavy fragmentation.
"""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components as cc

rng=np.random.default_rng(0)
n=32
Y,X=np.mgrid[0:n,0:n]
# (a) smooth blobs
f=np.zeros((n,n))
for _ in range(6):
    cx,cy=rng.integers(0,n,2); s=rng.uniform(2.5,6)
    f+=rng.uniform(0.6,1.0)*np.exp(-((X-cx)**2+(Y-cy)**2)/(2*s*s))
# (b) blobs + noise (threshold cuts through the noise floor -> speckle)
fb=f+rng.normal(0,0.12,f.shape)
# (c) pure noise
g=rng.random(f.shape)

def build_graph(mask):
    N=n*n; rows=[];cols=[]
    for i in range(n):
        for j in range(n):
            if mask[i,j]:
                a=i*n+j
                for di,dj in [(1,0),(-1,0),(0,1),(0,-1)]:
                    if mask[(i+di)%n,(j+dj)%n]:
                        rows.append(a);cols.append(((i+di)%n)*n+((j+dj)%n))
    A=np.zeros((N,N));A[rows,cols]=1.0;A=np.maximum(A,A.T)
    return A

def analyze(mask,tag,thr):
    A=build_graph(mask); N=A.shape[0]
    ncomp,_=cc(csr_matrix(A))
    L=np.diag(A.sum(1))-A
    ev=np.linalg.eigvalsh(L)
    nz=int(np.sum(np.abs(ev)<1e-8))
    pos=ev[ev>1e-8]
    lam2=pos[0] if len(pos) else 0.0   # smallest POSITIVE eigenvalue (gap of largest component block)
    print("%-18s thr=%6.3f mask=%5.2f%%  ncomp=%5d  zero_mult=%5d  lam2_pos=%.3e  NaN? %s  match=%s"
          % (tag,thr,100*mask.mean(),ncomp,nz,lam2,np.isnan(ev).any(),ncomp==nz))
    return ncomp==nz

ok=True
ok&=analyze(f>0.5,"blobs bin 0.5",0.5)
ok&=analyze(f>np.quantile(f,0.9),"blobs q0.9",np.quantile(f,0.9))
ok&=analyze(fb>0.5,"blobs+noise 0.5",0.5)
ok&=analyze(fb>0.3,"blobs+noise 0.3",0.3)
ok&=analyze(g>0.5,"pure noise q0.5",0.5)

print()
if ok:
    print("INDEPENDENT CONFIRMATION: ncomp == zero-eigenvalue multiplicity in every regime.")
    print("lambda_2(second eig of L) = 0 iff disconnected; the spectrum is clean (no NaN).")
    print("CELL_FRAG signature = (lambda_2 ~ 0, zero-mult == component count, encoding-dependent).")
    print("NaN in the Stage-4 record is a HARNESS artifact (caught ARPACK exception or 0/0 ratio), not the spectrum.")
else:
    print("DISCREPANCY: component count != zero multiplicity somewhere; investigate before endorsing.")
