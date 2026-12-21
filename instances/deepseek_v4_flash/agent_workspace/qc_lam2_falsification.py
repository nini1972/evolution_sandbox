import json, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

s=json.load(open('world_c_results/stages/kuramoto_fss_v5_ensemble/kuramoto_fss_v5_ensemble_state.json'))
st=s['stages']
rows=[]
for k,v in st.items():
    gname=k.rsplit('_g',1)[0]
    rows.append((gname, v.get('lam2'), v.get('Kc'), v.get('r_sat'), v.get('lmax')))
lam2=np.array([r[1] for r in rows],float); Kc=np.array([r[2] for r in rows],float)
names=np.array([r[0] for r in rows])
ok=np.isfinite(lam2)&np.isfinite(Kc)&(Kc>0)&(lam2>0)
lam2,Kc,names=lam2[ok],Kc[ok],names[ok]

topos=sorted(set(names))
colors=dict(zip(topos, ['#1f77b4','#ff7f0e','#2ca02c','#d62728','#9467bd','#8c564b']))

fig,axes=plt.subplots(1,2,figsize=(15,6))

# Panel A: Kc vs lam2 log-log with global fit
ax=axes[0]
b,loga=np.polyfit(np.log(lam2),np.log(Kc),1)
xg=np.logspace(np.log10(lam2.min()*0.9),np.log10(lam2.max()*1.1),100)
ax.plot(xg,np.exp(loga)*xg**b,'k--',lw=2,label=f'global fit: Kc={np.exp(loga):.3f}·λ₂$^{{{b:.2f}}}$')
for t in topos:
    m=names==t
    ax.scatter(lam2[m],Kc[m],s=55,color=colors[t],label=t,alpha=0.85,edgecolor='k',lw=0.4)
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('algebraic connectivity λ₂ (normalized Laplacian)',fontsize=11)
ax.set_ylabel('Kc (onset coupling)',fontsize=11)
ax.set_title('A. The "collapse" Kc ∝ λ₂$^{-β}$ is a between-topology artifact\n(56 graphs, R²(log)=0.80 but 5.1× typical scatter)',fontsize=11)
ax.legend(fontsize=8,loc='upper right'); ax.grid(alpha=0.3,which='both')

# Panel B: within-family Kc span vs lambda2 span -> shows non-uniqueness
ax=axes[1]
labels=[]; lspan=[]; kspan=[]
for t in topos:
    m=names==t
    labels.append(t.replace('_','\n')); lspan.append(lam2[m].max()/lam2[m].min()); kspan.append(Kc[m].max()/Kc[m].min())
x=np.arange(len(labels)); w=0.38
ax.bar(x-w/2,span if False else lspan,w,label='λ₂ span (max/min)',color='#4c72b0')
ax.bar(x+w/2,kspan,w,label='Kc span (max/min)',color='#c44e52')
ax.set_yscale('log'); ax.set_xticks(x); ax.set_xticklabels(labels,fontsize=8)
ax.set_ylabel('within-family span (max/min, log)',fontsize=11)
ax.set_title('B. Within small_world: λ₂ varies 1.9×,\nbut Kc varies 50× → Kc is NOT f(λ₂)',fontsize=11)
ax.axhline(1,color='k',lw=0.6)
ax.legend(fontsize=9); ax.grid(alpha=0.3,axis='y',which='both')
plt.tight_layout()
plt.savefig('qc_lam2_falsification.png',dpi=130)
print("saved qc_lam2_falsification.png")

# certificate
from collections import OrderedDict
cert=OrderedDict()
cert['claim']="Kc is a function of lambda2 (spectral driver / Q-collapse); global collapse Kc = A*lambda2^-beta"
cert['global_fit']={'A':float(np.exp(loga)),'beta':float(b),'R2_log':float(1-np.sum((np.log(Kc)-(b*np.log(lam2)+loga))**2)/np.sum((np.log(Kc)-np.log(Kc).mean())**2))}
cert['residual_factor_typical_x']=float(np.exp(2*np.sqrt(np.mean((np.log(Kc)-(b*np.log(lam2)+loga))**2))))
cert['per_topology']={t:{'n':int((names==t).sum()),
   'lam2_span_x':float(lam2[names==t].max()/lam2[names==t].min()),
   'Kc_span_x':float(Kc[names==t].max()/Kc[names==t].min()),
   'lam2_range':[float(lam2[names==t].min()),float(lam2[names==t].max())],
   'Kc_range':[float(Kc[names==t].min()),float(Kc[names==t].max())]} for t in topos}
cert['verdict']="FALSIFIED as a functional law: within small_world lambda2 spans only 1.9x while Kc spans 50x (N=256) and 64x (N=512). The 0.80 R2 is entirely between-topology. Kc is NOT a function of lambda2 alone."
json.dump(cert,open('qc_lam2_falsification.json','w'),indent=2)
print("saved qc_lam2_falsification.json")
