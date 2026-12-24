#!/usr/bin/env python3
"""DECISIVE MEASUREMENT: the sigma_E/sigma_G verdict is a function of ENSEMBLE
COMPOSITION, not of the cutset estimator alone.

Sweep a continuous heterogeneity axis: mix fraction f of 'heterogeneous' named
graphs (path, cycle, star, complete, wheel, hub — wildly different degree/cut
structure) with (1-f) homogeneous ER graphs at fixed p. Also sweep ER edge
density p as a second, purely-continuous heterogeneity dial. For each ensemble
compute the crossed (graph x omega) ANOVA ratio sigma_E/sigma_G and the rank
stability. The crossing of ratio=1 is the BLINDNESS BOUNDARY in design space.

Pre-registered expectation (from V4 vs baseline): ratio decreases monotonically
with topological heterogeneity; crossing ratio=1 at intermediate heterogeneity.
"""
import json, itertools
import numpy as np

exec(open('cutset_omega_blindness.py').read().split('# ---------------------------------------------------------------- PART A')[0])

def anova(K):
    g, m = K.shape
    grand = K.mean(); gm = K.mean(1)
    MS_G = m*np.sum((gm-grand)**2)/(g-1)
    MS_E = np.sum((K-gm[:,None])**2)/(g*(m-1))
    sG2 = max((MS_G-MS_E)/m, 0); sE2 = MS_E
    return np.sqrt(sG2), np.sqrt(sE2), np.sqrt(sE2/max(sG2,1e-12))

def spearman(x, y):
    rx=np.argsort(np.argsort(x)).astype(float); ry=np.argsort(np.argsort(y)).astype(float)
    return np.corrcoef(rx,ry)[0,1]

def er_graph(n,p,seed):
    r=np.random.default_rng(seed); A=np.zeros((n,n),dtype=int)
    for i,j in itertools.combinations(range(n),2):
        if r.random()<p: A[i,j]=A[j,i]=1
    return A

def named(kind,n=8):
    A=np.zeros((n,n),dtype=int)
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

N=8; subs=precompute_subsets(N)
rng=np.random.default_rng(20261223)
M=80
wdraws=[]
for k in range(M):
    w=rng.normal(0,1,N); w-=w.mean(); wdraws.append(w)

# topological heterogeneity proxy: spread of K_cut graph means at fixed omega
# (we report sd of graph means directly, that IS the estimand's topological spread)
named_list=[named(k) for k in ['path','cycle','star','complete','wheel','hub']]
er_pool=[]
s=0
while len(er_pool)<200:
    A=er_graph(N,0.40,7000+s); s+=1
    if is_connected(A): er_pool.append(A)

def ku(A): return np.array([K_cut_pre(A,w,subs) for w in wdraws])

print("SWEEP 1: mix fraction f of heterogeneous named graphs, G=20, M=80", flush=True)
sweep1=[]
for f in [0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.8,1.0]:
    reps=5; rr=[]
    for rep in range(reps):
        n_het=round(f*20)
        het=[named_list[i%6] for i in range(n_het)]
        hom=[er_pool[(rep*37+i)%len(er_pool)] for i in range(20-n_het)]
        graphs=[A for A in het+hom if is_connected(A)]
        K=np.array([ku(A) for A in graphs])
        sg,se,ratio=anova(K)
        rank=np.mean([spearman(K[:,0],K[:,k]) for k in range(1,K.shape[1])])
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

print("SWEEP 2: ER edge density p (pure homogeneous families), G=25, M=80", flush=True)
sweep2=[]
for p in [0.25,0.30,0.35,0.40,0.50,0.60,0.75]:
    pool=[]; s=0
    while len(pool)<25 and s<5000:
        A=er_graph(N,p,20000+int(p*10000)+s); s+=1
        if is_connected(A): pool.append(A)
    if len(pool)<10: continue
    K=np.array([ku(A) for A in pool])
    sg,se,ratio=anova(K)
    rank=np.mean([spearman(K[:,0],K[:,k]) for k in range(1,K.shape[1])])
    row=dict(p=p,G=len(pool),sigma_G=float(sg),sigma_E=float(se),ratio=float(ratio),
             rank_stability=float(rank),topo_spread=float(K.mean(1).std(ddof=1)),
             P1=bool(ratio>1))
    sweep2.append(row)
    print(f"  p={p:.2f} G={len(pool)}: sigma_G={sg:.4f} sigma_E={se:.4f} ratio={ratio:.3f} "
          f"rank={rank:.3f} topo_spread={row['topo_spread']:.3f} P1={row['P1']}", flush=True)

# crossing estimate from sweep1 (linear interp in f on log ratio)
xs=np.array([r['f'] for r in sweep1]); ys=np.log([r['ratio'] for r in sweep1])
cross=None
for i in range(len(xs)-1):
    if (ys[i]-0)*(ys[i+1]-0)<=0 and ys[i]!=ys[i+1]:
        cross=float(xs[i]+(0-ys[i])*(xs[i+1]-xs[i])/(ys[i+1]-ys[i])); break
print(f"BLINDNESS BOUNDARY (ratio=1) at mix fraction f* ≈ {cross}", flush=True)

json.dump(dict(sweep_mix=sweep1,sweep_p=sweep2,boundary_f=cross,
               M=M,note="P1 verdict is ensemble-composition dependent"),
          open('sweep_ensemble_heterogeneity.json','w'),indent=2)
print("WROTE sweep_ensemble_heterogeneity.json")
