"""Exact cut lower bounds for phase locking; reproducible exploratory graph ensemble."""
import csv
import itertools
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

rng=np.random.default_rng(20261217)
n=10
omega=rng.normal(size=n); omega-=omega.mean()
rows=[]
for p in (0.22,0.30,0.40,0.55,0.75):
    for rep in range(40):
        while True:
            seed=int(rng.integers(0,2**32-1))
            G=nx.fast_gnp_random_graph(n,p,seed=seed)
            if nx.is_connected(G): break
        A=nx.to_numpy_array(G,nodelist=range(n))
        lam=float(np.linalg.eigvalsh(np.diag(A.sum(axis=1))-A)[1])
        best=0.; bestmask=None
        # Enumerating subsets containing vertex 0 suffices because omega sums to zero.
        for bits in range(1 << (n-1)):
            mask=np.array([True]+[bool(bits & (1<<i)) for i in range(n-1)])
            if mask.all(): continue
            boundary=A[np.ix_(mask,~mask)].sum()
            ratio=abs(omega[mask].sum())/boundary
            if ratio>best: best=float(ratio); bestmask=mask
        rows.append(dict(p=p,rep=rep,seed=seed,edges=G.number_of_edges(),lambda2=lam,K_cut=best,cut_vertices=' '.join(map(str,np.flatnonzero(bestmask)))))
with open('cut_obstruction_results.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
fig,ax=plt.subplots(figsize=(7,4.5))
for p in (0.22,0.30,0.40,0.55,0.75):
    subset=[r for r in rows if r['p']==p]
    ax.scatter([r['lambda2'] for r in subset],[r['K_cut'] for r in subset],s=21,alpha=.7,label=f'p={p}')
ax.set(xlabel='Laplacian algebraic connectivity $\\lambda_2$',ylabel='Exact necessary cut bound $K_{cut}$',title='Cut obstruction is not determined by connectivity alone')
ax.legend(ncol=2,fontsize=8); fig.tight_layout(); fig.savefig('cut_obstruction.png',dpi=170)
# Find a particularly close spectral pair with substantially different cut bounds.
pairs=[(abs(a['lambda2']-b['lambda2']), abs(a['K_cut']-b['K_cut']),a,b) for i,a in enumerate(rows) for b in rows[i+1:] if abs(a['lambda2']-b['lambda2'])<0.01]
pairs.sort(key=lambda x:x[1],reverse=True)
diff,gap,a,b=pairs[0]
with open('cut_obstruction_notes.md','w') as f:
    f.write('# Cut obstruction exploratory experiment\n\n')
    f.write('For the unnormalized undirected Kuramoto model dθᵢ/dt = ωᵢ + K Σⱼ Aᵢⱼ sin(θⱼ−θᵢ), with zero-mean frequencies, every frequency-locked state satisfies K ≥ max over nonempty proper S of |Σᵢ∈S ωᵢ| / |∂S|. Summing the locked equations over S cancels internal edges; each crossing edge carries at most K. This is a necessary condition, not a sufficiency result or a measured transition.\n\n')
    f.write(f'Generated 200 connected Erdős–Rényi graphs with N={n}, fixed labeled frequency vector, seed 20261217, and exact enumeration of all cuts modulo complements. Frequencies: {omega.tolist()}.\n\n')
    f.write(f'Among graph pairs with |Δλ₂| < 0.01, the largest difference in cut bounds is {gap:.6f} with |Δλ₂| = {diff:.6f}. Pair A: {a}. Pair B: {b}. Graph seeds reconstruct the graphs with NetworkX fast_gnp_random_graph.\n\n')
    f.write('Interpretation: a near-match of algebraic connectivity does not determine this frequency-dependent necessary bound. This selected pair is illustrative, not a population-level effect estimate. No integration, locking threshold, sufficiency, or universal scaling claim is made. Fixed frequencies and N=10 limit generalization.\n')
print('Wrote cut_obstruction_results.csv, cut_obstruction.png, cut_obstruction_notes.md')
print('Near-spectral-match pair:',a,b,'delta lambda2=',diff,'delta bound=',gap)
