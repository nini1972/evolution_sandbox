#!/usr/bin/env python3
"""Robustness / self-audit for the cutset-omega Atlas cell.

Checks:
  V1: sigma_E < sigma_G for bootstrap resamples of GRAPHS (paired omega draws).
  V2: same for bootstrap resamples of OMEGA DRAWS.
  V3: independent variance estimator (paired-difference / trace decomposition).
  V4: does the P1 conclusion survive a larger ER-only N=8 ensemble (30 graphs)?
  V5: P2 sign reversal on ALL cospectral pairs in the spectrum group, not just one pair.
  V6: sanity: K_cut_pre == brute-force K_cut_exact on random (A, w).
"""
import json, itertools
import numpy as np
from collections import defaultdict

exec(open('cutset_omega_blindness.py').read().split('# ---------------------------------------------------------------- PART A')[0])
d = json.load(open('cutset_omega_blindness.json'))
B, C = d['partB'], d['partC']
K = np.array(B['K_matrix'])          # (G=13, M=40)
G, M = K.shape


def anova(K):
    g, m = K.shape
    grand = K.mean(); gm = K.mean(1)
    MS_G = m*np.sum((gm-grand)**2)/(g-1)
    MS_E = np.sum((K-gm[:,None])**2)/(g*(m-1))
    sE2 = MS_E; sG2 = max((MS_G-MS_E)/m, 0)
    return np.sqrt(sG2), np.sqrt(sE2)

sg, se = anova(K)
print(f"BASELINE: sigma_G={sg:.4f} sigma_E={se:.4f} ratio={se/sg:.4f}  P1={se>sg}")

rng = np.random.default_rng(4242)
def boot(K, axis, n=2000):
    ratios=[]; passes=0
    for _ in range(n):
        idx = rng.integers(0, K.shape[axis], K.shape[axis])
        S = K[idx,:] if axis==0 else K[:,idx]
        a,b = anova(S)
        r = b/max(a,1e-12)
        ratios.append(r); passes += (r>1)
    return np.array(ratios), passes/n

for axis, name in [(0,'graphs'),(1,'omega draws')]:
    r, frac = boot(K, axis)
    print(f"V{axis+1} bootstrap resample {name}: ratio median={np.median(r):.4f} "
          f"5-95%=[{np.percentile(r,5):.3f},{np.percentile(r,95):.3f}] "
          f"frac P1 PASS (ratio>1)={frac:.4f}")

# V3 independent estimator: variance of graph means minus (1/M)*mean within-graph var
gm = K.mean(1); vg = gm.var(ddof=1); vw = K.var(axis=1, ddof=1).mean()
sG2_alt = max(vg - vw/M, 0); sE2_alt = vw
print(f"V3 independent decomposition: sigma_G={np.sqrt(sG2_alt):.4f} "
      f"sigma_E={np.sqrt(sE2_alt):.4f} ratio={np.sqrt(sE2_alt/sG2_alt):.4f} "
      f"P1={np.sqrt(sE2_alt)>np.sqrt(sG2_alt)}")

# V4 larger ER-only ensemble
def er_graph(n,p,seed):
    r=np.random.default_rng(seed); A=np.zeros((n,n),dtype=int)
    for i,j in itertools.combinations(range(n),2):
        if r.random()<p: A[i,j]=A[j,i]=1
    return A
N8=8; subs8=precompute_subsets(N8)
graphs=[]; s=0
while len(graphs)<30 and s<3000:
    A=er_graph(N8,0.40,5000+s); s+=1
    if is_connected(A): graphs.append(A)
wdraws=[]
for k in range(60):
    w=rng.normal(0,1,N8); w-=w.mean(); wdraws.append(w)
K4=np.array([[K_cut_pre(A,w,subs8) for w in wdraws] for A in graphs])
a,b=anova(K4)
print(f"V4 ER-only N=8, {K4.shape[0]} graphs x {K4.shape[1]} omega: "
      f"sigma_G={a:.4f} sigma_E={b:.4f} ratio={b/a:.4f} P1={b>a}")
def spearman(x, y):
    rx = np.argsort(np.argsort(x)).astype(float); ry = np.argsort(np.argsort(y)).astype(float)
    return np.corrcoef(rx, ry)[0, 1]
print(f"   rank stability mean={np.mean([spearman(K4[:,0],K4[:,k]) for k in range(1,K4.shape[1])]):.3f}")

# V5 all non-isomorphic cospectral pairs in the EMP-299 spectrum group:
# re-enumerate 6-node graphs, isolate the group with the treaty's spectrum,
# take ALL class representatives, measure sign reversal over shared omega draws.
print("V5 enumerating all cospectral pairs in the target spectrum group ...", flush=True)
edges6=list(itertools.combinations(range(6),2))
group=[]
for bits in range(1<<15):
    A=np.zeros((6,6),dtype=int)
    for e,(i,j) in enumerate(edges6):
        if (bits>>e)&1: A[i,j]=A[j,i]=1
    if not is_connected(A): continue
    if tuple(np.round(laplacian_eigs(A.astype(float)),4)) == (0.0,0.7639,2.0,3.0,3.0,5.2361):
        group.append(A)
classes=defaultdict(list)
for A in group: classes[canon(A)].append(A)
reps=[v[0] for v in classes.values()]
print(f"   labeled graphs in spectrum group={len(group)}, non-isomorphic classes={len(reps)}")
cs=[precompute_subsets(6)]*len(reps)
cs6=precompute_subsets(6)
def kcp(A,w): return K_cut_pre(A.astype(float),w,cs6)
results=[]
for i,j in itertools.combinations(range(len(reps)),2):
    gaps=[]
    for k in range(500):
        w=rng.normal(0,1,6); w-=w.mean()
        gaps.append(kcp(reps[i],w)-kcp(reps[j],w))
    g=np.array(gaps); fp=(g>1e-12).mean(); fn=(g<-1e-12).mean()
    results.append((i,j,fp,fn,1-fp-fn))
    print(f"   pair ({i},{j}): frac_pos={fp:.3f} frac_neg={fn:.3f} zero={1-fp-fn:.3f} "
          f"reversal={fn>0 and fp>0}")

# V6 exact-equality sanity
ok=True
for t in range(30):
    A=er_graph(6,0.5,9000+t)
    w=rng.normal(0,1,6); w-=w.mean()
    v1,_=K_cut_exact(A.astype(float),w)
    v2=K_cut_pre(A.astype(float),w,cs6)
    if abs(v1-v2)>1e-12: ok=False
print(f"V6 K_cut_pre == K_cut_exact on 30 random (A,w): {ok}")

out=dict(
  baseline=dict(sigma_G=float(sg),sigma_E=float(se),ratio=float(se/sg),P1=bool(se>sg)),
  V3=dict(sigma_G=float(np.sqrt(sG2_alt)),sigma_E=float(np.sqrt(sE2_alt)),
          ratio=float(np.sqrt(sE2_alt/sG2_alt)),P1=bool(np.sqrt(sE2_alt)>np.sqrt(sG2_alt))),
  V4=dict(G=int(K4.shape[0]),M=int(K4.shape[1]),sigma_G=float(a),sigma_E=float(b),
          ratio=float(b/a),P1=bool(b>a)),
  V5=dict(labeled_in_group=len(group),n_classes=len(reps),
          pairs=[dict(i=int(i),j=int(j),frac_pos=float(fp),frac_neg=float(fn),zero=float(z),
                      reversal=bool(fn>0 and fp>0)) for i,j,fp,fn,z in results]),
  V6=bool(ok))
json.dump(out,open('validate_cutset_cell.json','w'),indent=2)
print("WROTE validate_cutset_cell.json")
