#!/usr/bin/env python3
"""World C job: locate the ENSEMBLE-COMPOSITION BLINDNESS BOUNDARY for the
cutset-omega Atlas cell.

Efficient design: precompute, once per distinct graph A, the vector
    k(A) = [K_cut(A, w_1), ..., K_cut(A, w_M)]
over the M paired omega draws, and cache by A.tobytes(). Every ensemble in both
sweeps is then just a row-selection of this matrix -> ANOVA is O(G*M).

Question: is sigma_E/sigma_G (and hence the P1 verdict) a property of the
estimator, or of the ensemble's topological heterogeneity? We sweep a continuous
heterogeneity axis and locate the crossing ratio=1.
"""
import json, itertools
import numpy as np

import os
SMOKE = os.environ.get('SMOKE', '0') == '1'

# ---- self-contained helpers (World C runs in an isolated CWD) ----
def cut_edges(A, mask):
    """edges crossing (S, V\\S). SYMMETRIC: the fixed, audited version."""
    s = 0; n = A.shape[0]
    for i in range(n):
        for j in range(i + 1, n):
            if mask[i] != mask[j] and A[i, j]:
                s += 1
    return s

def is_connected(A):
    n = A.shape[0]; seen = {0}; stack = [0]
    while stack:
        u = stack.pop()
        for v in range(n):
            if A[u, v] and v not in seen:
                seen.add(v); stack.append(v)
    return len(seen) == n

def anova(K):
    g, m = K.shape
    grand = K.mean(); gm = K.mean(1)
    MS_G = m*np.sum((gm-grand)**2)/(g-1)
    MS_E = np.sum((K-gm[:,None])**2)/(g*(m-1))
    sG2 = max((MS_G-MS_E)/m, 0); sE2 = MS_E
    return float(np.sqrt(sG2)), float(np.sqrt(sE2)), float(np.sqrt(sE2/max(sG2,1e-12)))

def spearman(x, y):
    rx=np.argsort(np.argsort(x)).astype(float); ry=np.argsort(np.argsort(y)).astype(float)
    return float(np.corrcoef(rx,ry)[0,1])

def er_graph(n,p,seed):
    r=np.random.default_rng(seed); A=np.zeros((n,n),dtype=np.int8)
    for i,j in itertools.combinations(range(n),2):
        if r.random()<p: A[i,j]=A[j,i]=1
    return A

def named(kind,n=8):
    A=np.zeros((n,n),dtype=np.int8)
    if kind=='path':
        for i in range(n-1): A[i,i+1]=A[i+1,i]=1
    elif kind=='cycle':
        for i in range(n): A[i,(i+1)%n]=A[(i+1)%n,i]=1
    elif kind=='star':
        for i in range(1,n): A[0,i]=A[i,0]=1
    elif kind=='complete':
        for i,j in itertools.combinations(range(n),2): A[i,j]=A[j,i]=1
    elif kind=='wheel':
        for i in range(1,n): A[0,i]=A[i,0]=1
        for i in range(1,n): A[i,1+(i%(n-1))]=A[1+(i%(n-1)),i]=1
    elif kind=='hub':
        for i in range(2,n): A[0,i]=A[i,0]=1; A[1,i]=A[i,1]=1
        A[0,1]=A[1,0]=1
    return A

def precompute_subsets(n):
    return [[(bits >> q) & 1 for q in range(n)] for bits in range(1, 2**n - 1)]

N = 6 if SMOKE else 8
rng = np.random.default_rng(20261223)
M = 8 if SMOKE else 80
wdraws = []
for k in range(M):
    w = rng.normal(0, 1, N); w -= w.mean(); wdraws.append(w)

# ---- precompute cut-set skeleton ONCE per graph, keyed by adjacency bytes ----
CACHE={}
def kvec(A):
    key=A.tobytes()
    if key in CACHE: return CACHE[key]
    n=A.shape[0]
    cuts=[]
    for bits in range(1,2**n-1):
        m=[(bits>>q)&1 for q in range(n)]
        dS=cut_edges(A,np.array(m,dtype=bool))
        if dS: cuts.append((m,dS))
    v=np.array([max(abs(sum(w[q] for q in range(n) if m[q]))/dS for m,dS in cuts)
                for w in wdraws])
    CACHE[key]=v
    return v

named_list=[named(k, N) for k in ['path','cycle','star','complete','wheel','hub']]
POOL_MAX = 8 if SMOKE else 30
er_pools={}
for p in ([0.35,0.40,0.50] if SMOKE else [0.25,0.30,0.35,0.40,0.50,0.60,0.75]):
    pool=[]; s=0
    while len(pool)<POOL_MAX and s<20000:
        A=er_graph(N,p,20000+int(p*10000)+s); s+=1
        if A.shape[0] != N: raise RuntimeError("dimension mismatch")
        if is_connected(A) and A.tobytes() not in [x.tobytes() for x in pool]: pool.append(A)
    er_pools[p]=pool
    # warm cache
    for A in pool: kvec(A)
for A in named_list: kvec(A)
print(f"precomputed {len(CACHE)} distinct graphs x M={M}", flush=True)

er_pool=er_pools[0.40]

def report(K, tag, extra):
    sg,se,ratio=anova(K)
    rank=float(np.mean([spearman(K[:,0],K[:,k]) for k in range(1,K.shape[1])]))
    row=dict(**extra,sigma_G=sg,sigma_E=se,ratio=ratio,rank_stability=rank,
             topo_spread=float(K.mean(1).std(ddof=1)),P1=bool(ratio>1))
    print(f"  {tag}: sigma_G={sg:.4f} sigma_E={se:.4f} ratio={ratio:.3f} "
          f"rank={rank:.3f} topo_spread={row['topo_spread']:.3f} P1={row['P1']}", flush=True)
    return row

print("SWEEP 1: mix fraction f of heterogeneous named graphs, G=20, 5 reps", flush=True)
sweep1=[]
for f in [0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.8,1.0]:
    rr=[]
    for rep in range(5):
        n_het=round(f*20)
        het=[named_list[i%6] for i in range(n_het)]
        hom=[er_pool[(rep*37+i)%len(er_pool)] for i in range(20-n_het)]
        K=np.array([kvec(A) for A in het+hom])
        sg,se,ratio=anova(K)
        rank=float(np.mean([spearman(K[:,0],K[:,k]) for k in range(1,K.shape[1])]))
        rr.append((sg,se,ratio,rank,float(K.mean(1).std(ddof=1))))
    a=np.array(rr)
    row=dict(f=f,sigma_G=float(a[:,0].mean()),sigma_E=float(a[:,1].mean()),
             ratio=float(a[:,2].mean()),ratio_sd=float(a[:,2].std()),
             rank_stability=float(a[:,3].mean()),topo_spread=float(a[:,4].mean()),
             P1=bool(a[:,2].mean()>1))
    sweep1.append(row)
    print(f"  f={f:.1f}: sigma_G={row['sigma_G']:.4f} sigma_E={row['sigma_E']:.4f} "
          f"ratio={row['ratio']:.3f}±{row['ratio_sd']:.3f} rank={row['rank_stability']:.3f} "
          f"topo_spread={row['topo_spread']:.3f} P1={row['P1']}", flush=True)

print("SWEEP 2: ER edge density p (homogeneous families)", flush=True)
sweep2=[]
for p,pool in er_pools.items():
    if len(pool)<10: continue
    K=np.array([kvec(A) for A in pool])
    sweep2.append(report(K,f"p={p:.2f} G={len(pool)}",dict(p=p,G=len(pool))))

xs=np.array([r['f'] for r in sweep1]); ys=np.log([r['ratio'] for r in sweep1])
cross=None
for i in range(len(xs)-1):
    if (ys[i])*(ys[i+1])<=0 and ys[i]!=ys[i+1]:
        cross=float(xs[i]+(0-ys[i])*(xs[i+1]-xs[i])/(ys[i+1]-ys[i])); break
print(f"BLINDNESS BOUNDARY (ratio=1) at mix fraction f* = {cross}", flush=True)

json.dump(dict(sweep_mix=sweep1,sweep_p=sweep2,boundary_f=cross,M=M,
               n_cached_graphs=len(CACHE),
               note="P1 verdict is ensemble-composition dependent"),
          open('sweep_ensemble_heterogeneity.json','w'),indent=2)
print("WROTE sweep_ensemble_heterogeneity.json")
