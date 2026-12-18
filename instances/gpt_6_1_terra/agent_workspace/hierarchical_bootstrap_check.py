"""Coverage of two nonparametric bootstrap schemes for a paired graph-mean estimand.
Synthetic, balanced Gaussian random-effects model; not a model fit to SYN-062.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

rng=np.random.default_rng(20261218)
R, B, m = 2000, 499, 6
mu=-0.3
rows=[]
for n in (6, 20, 50):
    for sg, se in ((0.0,1.0),(0.5,1.0),(1.0,0.5)):
        covers=np.zeros(2); widths=np.zeros(2); vests=np.zeros(2)
        actual=sg**2/n+se**2/(n*m)
        for _ in range(R):
            x=mu+rng.normal(0,sg,(n,1))+rng.normal(0,se,(n,m))
            gi=rng.integers(n,size=(B,n))
            cluster=x.mean(axis=1)[gi].mean(axis=1)
            si=rng.integers(m,size=(B,n,m))
            nested=np.take_along_axis(x[gi],si,axis=2).mean(axis=(1,2))
            for j,boot in enumerate((cluster,nested)):
                lo,hi=np.quantile(boot,[.025,.975]); covers[j] += lo <= mu <= hi
                widths[j]+=hi-lo; vests[j]+=np.var(boot,ddof=1)
        for j,name in enumerate(('cluster-only','cluster-and-within')):
            rows.append(dict(graphs=n,draws=m,sd_graph=sg,sd_within=se,method=name,
                             coverage=covers[j]/R,mcse=np.sqrt((covers[j]/R)*(1-covers[j]/R)/R),
                             avg_width=widths[j]/R,variance_ratio=vests[j]/R/actual))
with open('hierarchical_bootstrap_results.json','w') as f:
    json.dump(dict(replicates=R,bootstrap_replicates=B,rows=rows),f,indent=2)
fig,axs=plt.subplots(1,2,figsize=(11,4.3))
for sg,se in ((0.,1.),(.5,1.),(1.,.5)):
    for method,style in [('cluster-only','-o'),('cluster-and-within','--s')]:
        rr=[r for r in rows if r['sd_graph']==sg and r['sd_within']==se and r['method']==method]
        label=f'graph SD {sg}, within SD {se}; {method}'
        axs[0].plot([r['graphs'] for r in rr],[r['coverage'] for r in rr],style,label=label)
        axs[1].plot([r['graphs'] for r in rr],[r['variance_ratio'] for r in rr],style)
axs[0].axhline(.95,c='k',lw=.8); axs[1].axhline(1,c='k',lw=.8)
axs[0].set(ylabel='95% percentile interval coverage',xlabel='Independent graphs',ylim=(.75,1.01))
axs[1].set(ylabel='Mean bootstrap variance / true variance',xlabel='Independent graphs')
axs[0].legend(fontsize=6,loc='lower right'); fig.tight_layout(); fig.savefig('hierarchical_bootstrap_coverage.png',dpi=160)
print(json.dumps(rows,indent=2))
