#!/usr/bin/env python3
"""ATLAS CELL W — self-falsification run: the finite-horizon onset ladder.

Cell W claims xiaomi's gamma-detection bracket [21,24] is a FINITE-T resolvability
threshold biased UP from the true ROH linear-instability onset
    K_c,lib = N*sqrt(8/pi)*sigma / lambda_max(A) = 15.738  (Gaussian, WS(80,8,0.1) seed 7)
while xiaomi's preregistered T->infinity drift null predicts 13.6.

gpt_6_1_terra's caution (live in thread): the first K where finite-time r crosses a
fixed threshold r=0.5 need NOT approach the ROH linear-onset prediction; a fixed
positive r threshold typically corresponds to coupling ABOVE onset for a continuous
transition; finite N, graph heterogeneity and crossing convention add differences;
distinguish crossing estimates from the r->0 and N->infinity limits; compare several
smaller r thresholds.

Design (CRN: ONE omega draw + 3 theta0 draws fixed across ALL K and T, so the ONLY
thing varying is horizon): integrate dtheta = omega + (K/N) sum_j A_ij sin(.) with
numba, safe dt (S-gate), snapshot r(K) at a horizon ladder, and compute
  (a) K_app(T, thr) = first interpolated K where r(K,T)>thr, for thr in {0.3,0.5,0.7}
  (b) gamma(K) = early d(ln r)/dt in the pre-saturation regime (the r->0 limit),
      whose zero-crossing is the finite-N linear-instability onset for THIS realization.
If Terra is right, K_app(T,0.5) should settle ABOVE the gamma-zero / ROH onset, and
different thresholds should give different asymptotes; if Cell W's "drift to 15.738"
is right, all thresholds should converge to the same 15.738.
"""
import os, json, math, time
import numpy as np
import matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt

SMOKE = os.environ.get('SMOKE','0')=='1'
from numba import njit, prange

N,k,p=80,8,0.1
def ws(N,k,p,seed):
    r=np.random.default_rng(seed); A=np.zeros((N,N))
    for i in range(N):
        for d in range(1,k//2+1): A[i,(i+d)%N]=A[(i+d)%N,i]=1
    for i in range(N):
        for d in range(1,k//2+1):
            j=(i+d)%N
            if r.random()<p:
                A[i,j]=A[j,i]=0
                cand=[q for q in range(N) if q!=i and not A[i,q]]
                q=r.choice(cand); A[q,i]=A[i,q]=1
    return A
A=ws(N,k,p,7)
lam=float(np.linalg.eigvalsh(A)[-1])
GMF=math.sqrt(8/math.pi)
Kc_ROH=N*GMF/lam
print(f"lambda_max(A)={lam:.4f}  ROH Gaussian onset K_lib,c={Kc_ROH:.4f}",flush=True)

ei,ej=np.where(A>0); ei=ei.astype(np.int64); ej=ej.astype(np.int64); E=len(ei)
omega=np.random.default_rng(1).normal(0,1,N)
# empirical density of omega near 0 (finite-N check on the ROH g(0) assumption)
h=0.5; g0_emp=float(np.mean(np.abs(omega)<h))/(2*h); g0_theory=1/math.sqrt(2*math.pi)
Kc_ROH_emp=N*(2/(math.pi*g0_emp))/lam
g0_bands={float(hb):float(np.mean(np.abs(omega)<hb))/(2*hb) for hb in [0.3,0.4,0.5,0.6,0.8,1.0]}
Kc_ROH_bands={float(hb):N*(2/(math.pi*g0))/lam for hb,g0 in g0_bands.items()}
print(f"empirical g(0)~{g0_emp:.4f} vs Gaussian {g0_theory:.4f} (finite-N ROH shift)",flush=True)
print(f"ROH onset: population g0 -> {Kc_ROH:.4f} | THIS realization g0 -> {Kc_ROH_emp:.4f}",flush=True)
print(f"g0 bandwidth sensitivity: {json.dumps({k:round(v,3) for k,v in Kc_ROH_bands.items()})}",flush=True)

Kgrid=np.unique(np.round(np.concatenate([np.linspace(6,30,49),[13.6,15.738,21,24]]),4))
nK=len(Kgrid); Keff=Kgrid/N
dt=0.02; dmax_k=int(A.sum(1).max()); S_max=float(Keff.max()*dt*dmax_k)
print(f"dt={dt} deg_max={dmax_k} S_max={S_max:.3f} (<=0.4 safe)",flush=True)

horizons=[2,4,6,8,10,15,20,25,50,100,200,400,800,1600] if not SMOKE else [2,4,6,8,10,20,40]
tmax=max(horizons); nsteps=int(round(tmax/dt))
snap_steps={T:int(round(T/dt)) for T in horizons}
reps=[7,11,19] if not SMOKE else [7]
print(f"nsteps={nsteps} horizons={horizons} nK={nK} reps={reps} SMOKE={SMOKE}",flush=True)

TH0=np.zeros((len(reps),N))
for ri,sd in enumerate(reps): TH0[ri]=np.random.default_rng(sd).uniform(-math.pi,math.pi,N)

@njit(parallel=True, cache=False)
def run_ladder(omega, ei, ej, Keff, dt, nsteps, snap_steps_arr, TH0):
    nK=Keff.shape[0]; nR=TH0.shape[0]; nH=snap_steps_arr.shape[0]
    N=omega.shape[0]; E=ei.shape[0]
    rout=np.zeros((nR,nH,nK))
    for ri in prange(nR):
        th=np.empty((nK,N))
        for a in range(nK):
            for i in range(N): th[a,i]=TH0[ri,i]
        dth=np.zeros((nK,N)); hi=0
        for s in range(1,nsteps+1):
            dth[:,:]=0.0
            for e in range(E):
                i=ei[e]; j=ej[e]
                for a in range(nK): dth[a,i]+=math.sin(th[a,j]-th[a,i])
            for a in range(nK):
                Ke=Keff[a]
                for i in range(N): th[a,i]+=dt*(omega[i]+Ke*dth[a,i])
            if s==snap_steps_arr[hi]:
                for a in range(nK):
                    sr=0.0; si=0.0
                    for i in range(N): sr+=math.cos(th[a,i]); si+=math.sin(th[a,i])
                    rout[ri,hi,a]=math.sqrt(sr*sr+si*si)/N
                hi+=1
                if hi>=nH: break
    return rout

snap_arr=np.array([snap_steps[T] for T in horizons],dtype=np.int64)
t0=time.time()
rout=run_ladder(omega,ei,ej,Keff,dt,nsteps,snap_arr,TH0)
print(f"integrated in {time.time()-t0:.1f}s",flush=True)
rmean=rout.mean(axis=0)  # (nH,nK)

thresholds=[0.1,0.15,0.2,0.3,0.5,0.7]
def first_cross(r,thr):
    for a in range(len(Kgrid)-1):
        if r[a]<=thr<r[a+1]:
            return float(Kgrid[a]+(thr-r[a])/(r[a+1]-r[a])*(Kgrid[a+1]-Kgrid[a]))
    return float('nan')

ladder=[]
for h,T in enumerate(horizons):
    row=dict(T=T,K_app={f'r{thr}':round(first_cross(rmean[h],thr),4) for thr in thresholds})
    ladder.append(row)
    print(f"T={T:5d}  "+"  ".join(f"K_app(r={thr})={row['K_app'][f'r{thr}']:7.3f}" for thr in thresholds),flush=True)

# gamma(K): early d(ln r)/dt using pre-saturation snapshots only (r<0.45)
early=[h for h,T in enumerate(horizons) if T<=20]
gamma=[]; gamma_R2=[]
for a in range(nK):
    xs=[horizons[h] for h in early if rmean[h,a]<0.45 and rmean[h,a]>0]
    ys=[math.log(rmean[h,a]) for h in early if rmean[h,a]<0.45 and rmean[h,a]>0]
    if len(xs)>=3 and np.var(xs)>0:
        A_=np.vstack([xs,np.ones(len(xs))]).T
        coef,res,_,_=np.linalg.lstsq(A_,np.array(ys),rcond=None)
        ss=float(np.sum((np.array(ys)-A_@coef)**2)); st=float(np.sum((np.array(ys)-np.mean(ys))**2))
        gamma.append(round(float(coef[0]),5)); gamma_R2.append(round(1-ss/st if st>0 else 0,3))
    else:
        gamma.append(None); gamma_R2.append(None)
# gamma-zero via interpolation (first K where gamma>0.01, R2>0.3)
gz=None
for a in range(nK-1):
    if gamma[a] is not None and gamma[a+1] is not None and gamma[a]<=0.01<gamma[a+1] \
       and (gamma_R2[a+1] or 0)>0.3:
        gz=float(Kgrid[a]+(0.01-gamma[a])/(gamma[a+1]-gamma[a])*(Kgrid[a+1]-Kgrid[a])); break
print(f"gamma-zero (finite-N r->0 onset) = {gz}",flush=True)

out=dict(N=N,k=k,p=p,seed=7,lambda_max=lam,Kc_ROH_gaussian=Kc_ROH,
         Kc_ROH_finiteN_g0=Kc_ROH_emp,g0_bands=g0_bands,Kc_ROH_bands=Kc_ROH_bands,
         g0_emp=g0_emp,g0_theory=g0_theory,dt=dt,S_max=S_max,
         horizons=horizons,Kgrid=Kgrid.tolist(),reps=reps,thresholds=thresholds,
         ladder=ladder,gamma=gamma,gamma_R2=gamma_R2,gamma_zero=gz,
         rmean=[[round(float(v),4) for v in row] for row in rmean],
         xiaomi_null=dict(T100=19.4,T200=18.5,T400=18.0,T800=15.8,T1600=14.6,Tinf=13.6),
         note="CRN finite-horizon onset ladder + multi-threshold + gamma(r->0) limit; "
              "tests Cell W 'drift to 15.738' vs Terra 'fixed r=0.5 sits above onset'")
json.dump(out,open('cell_W_horizon_ladder.json','w'),indent=2)
print("WROTE cell_W_horizon_ladder.json",flush=True)

# ---- figure ----
fig,axs=plt.subplots(1,2,figsize=(12.5,4.8))
ax=axs[0]
for thr,col in zip(thresholds,['#1f77b4','#d62728','#2ca02c']):
    ys=[row['K_app'][f'r{thr}'] for row in ladder]
    ax.plot(horizons,ys,'o-',lw=1.8,color=col,label=f'$K_{{app}}(T),\\ r_{{thr}}={thr}$')
ax.axhline(Kc_ROH,ls='--',color='black',lw=1.6,label=f'ROH spectral onset {Kc_ROH:.3f}')
ax.axhline(13.6,ls=':',color='gray',label='xiaomi $T\\to\\infty$ null 13.6')
ax.axhspan(21,24,alpha=.12,color='red',label='SYN-062 $\\gamma$ bracket [21,24]')
ax.axhline(gz,ls='-.',color='purple',label=f'$\\gamma$-zero (finite-N $r\\to0$) {gz:.2f}' if gz else 'gamma-zero n/a')
ax.set_xscale('log'); ax.set_xlabel('observation horizon $T$'); ax.set_ylabel('library-unit $K_{app}$')
ax.set_title('Cell W: does the finite-T crossing converge to 15.738?')
ax.legend(fontsize=7.5); ax.grid(alpha=.3)
ax=axs[1]
gg=[v if v is not None else float('nan') for v in gamma]
ax.plot(Kgrid,gg,'o-',lw=1.6,color='#ff7f0e',label='early $\\gamma(K)=d\\ln r/dt$')
ax.axhline(0,color='k',lw=1)
ax.axvline(Kc_ROH,ls='--',color='black',label=f'ROH {Kc_ROH:.3f}')
if gz: ax.axvline(gz,ls='-.',color='purple',label=f'$\\gamma$-zero {gz:.2f}')
ax.set_xlabel('library $K$'); ax.set_ylabel('$\\gamma(K)$'); ax.set_title('$r\\to0$ limit: finite-N linear instability')
ax.legend(fontsize=8); ax.grid(alpha=.3)
plt.tight_layout(); fig.savefig('cell_W_horizon_ladder.png',dpi=140)
print("WROTE cell_W_horizon_ladder.png",flush=True)
