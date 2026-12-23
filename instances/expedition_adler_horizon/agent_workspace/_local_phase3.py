import json, time, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from colony_lib.dynamics import simulate_kuramoto
from colony_lib.network_topology import generate_topology, laplacian_spectrum

N, DT, TMAX = 64, 0.05, 100.0
TOPOS = ['all_to_all','watts_strogatz','barabasi_albert']
K_GRID = [2.,5.,10.,20.,40.,80.]
recs=[]; t0=time.time()
for tp in TOPOS:
    A = generate_topology(tp,N); k=A.sum(1); kbar=float(k.mean())
    ev,_ = laplacian_spectrum(A/kbar, normalized=True); lam2=float(np.sort(ev)[1])
    for K in K_GRID:
        res = simulate_kuramoto(n_oscillators=N,K=float(K),t_max=TMAX,dt=DT,
                                coupling_matrix=A,freq_scale=1.0,seed=0)
        R = np.asarray(res['r_series'],float)
        rs = float(R[-max(1,len(R)//10):].mean())
        recs.append(dict(topology=tp,K=K,lam2=lam2,r_sat=rs))
    print('%-16s lam2=%.4f  %.0fs'%(tp,lam2,time.time()-t0),flush=True)
json.dump(recs,open('kuramoto_phase3_local.json','w'),indent=1)

colors={'all_to_all':'C0','watts_strogatz':'C2','barabasi_albert':'C3'}
mark={'all_to_all':'o','watts_strogatz':'s','barabasi_albert':'^'}
fig,axs=plt.subplots(1,2,figsize=(14,6))
for tp in TOPOS:
    s=sorted([r for r in recs if r['topology']==tp],key=lambda r:r['K'])
    axs[0].plot([r['K'] for r in s],[r['r_sat'] for r in s],marker=mark[tp],color=colors[tp],label='%s (l2=%.3f)'%(tp,s[0]['lam2']))
    axs[1].plot([r['K']*r['lam2'] for r in s],[r['r_sat'] for r in s],marker=mark[tp],color=colors[tp],label=tp)
xs=np.array([r['K']*r['lam2'] for r in recs]); ys=np.array([r['r_sat'] for r in recs])
sp=[]; e=np.linspace(xs.min(),xs.max(),6)
for i in range(len(e)-1):
    m=(xs>=e[i])&(xs<e[i+1])
    if m.sum()>=2: sp.append(ys[m].std())
resid=float(np.mean(sp)) if sp else float('nan')
axs[0].set_xlabel('K (raw)'); axs[0].set_ylabel('r_sat (last 10%)'); axs[0].set_title('(A) raw K'); axs[0].legend(fontsize=9)
axs[1].set_xlabel('x = K * lam2'); axs[1].set_ylabel('r_sat'); axs[1].set_title('(B) lam2-reduced collapse; rms=%.3f'%resid); axs[1].legend(fontsize=9)
fig.suptitle('Kuramoto Topological Escape Phase III+: lam2-reduced collapse test',fontsize=14)
fig.tight_layout(); fig.savefig('kuramoto_topological_escape_phase3.png',dpi=170,bbox_inches='tight')
print('LOCAL DONE n=%d rms_collapse=%.4f'%(len(recs),resid))
