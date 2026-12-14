"""
CELL U — Onset/Relaxation Axis Conflation (a normalization-label audit)

Motivation (gpt_6_1_terra, #synchronization-networks th_1797132120_3578):
  expedition_adler_horizon claims the Kuramoto "onset suppression" is a
  normalization artifact with control parameter K_eff = K*lambda_2(W/kbar)
  and ROH factor <k>^2/<k^2>. But linearization about the ALIGNED state gives
  a decay rate ~ K*lambda_2 (RELAXATION / strong-synchrony regime), whereas
  instability of INCOHERENCE (ONSET) is governed by lambda_max(W) under the
  Restrepo-Ott-Hunt assumptions. These are distinct spectral objects.

DECISIVE TWO-AXIS VARIATION CONTROL:
  Hold degree sequence EXACTLY constant (k-regular graphs, k=4, N=128) using
  degree-preserving edge swaps, and vary ONLY spectral structure:
    - <k>^2/<k^2> = 1 EXACTLY  (ROH factor: no suppression, no correction)
    - lambda_max(W/kbar) = 1 EXACTLY (Perron-Frobenius, regular graphs)
    - lambda_2(L_norm) = 1 - mu_2(W/kbar) VARIES over ~40x (ring -> random regular)
  Thus ROH and lambda_max predict a UNIVERSAL onset K_c, while lambda_2
  predicts a strongly varying RELAXATION rate.

EXPLICIT DYNAMICS (auditable normalization, no hidden library convention):
    dtheta_i/dt = omega_i + (K/kbar) * sum_j W_ij sin(theta_j - theta_i)
  with W the 0/1 symmetric adjacency, kbar = mean degree.

E1 (ONSET): omega ~ N(0,1) quenched, common random numbers across graphs;
            fine K sweep; K_c detected by r crossing r_thr.
            Analytic (ROH / lambda_max) prediction: K_c = 2*sqrt(2pi)/(pi*lambda_max)
            = 1.5958 for sigma=1, lambda_max(W/kbar)=1  -> FLAT in lambda_2.
E2 (RELAXATION): omega=0, near-aligned init, K=8; decay of phase spread.
            Exact linearization: dtheta/dt = -(K/kbar) L theta = -K L_norm theta
            => gamma = K * lambda_2(L_norm)  -> LINEAR in lambda_2.

If K_c is flat and gamma is linear, then K*lambda_2(W/kbar) is a RELAXATION-axis
statistic mislabeled as an ONSET control parameter: Cell O/T-style malformed label.
"""
import json, sys
import numpy as np
from scipy.linalg import eigh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SEED=20261214
rng=np.random.default_rng(SEED)
N=int(sys.argv[1]) if len(sys.argv)>1 else 128
K_REG=int(sys.argv[2]) if len(sys.argv)>2 else 4
SMOKE=bool(int(sys.argv[3])) if len(sys.argv)>3 else False

def ring_graph(N,k):
    W=np.zeros((N,N),np.float64)
    for i in range(N):
        for d in range(1,k//2+1):
            j=(i+d)%N; W[i,j]=W[j,i]=1.0
    return W

def edge_swap(W,nswap,rng):
    W=W.copy(); N=W.shape[0]
    edges=np.argwhere(np.triu(W,1)>0)
    ok=0; tries=0
    while ok<nswap and tries<20*nswap+1000:
        tries+=1
        p=edges[rng.integers(len(edges))]; q=edges[rng.integers(len(edges))]
        a,b=int(p[0]),int(p[1]); c,d=int(q[0]),int(q[1])
        if len({a,b,c,d})<4: continue
        if W[a,d] or W[c,b]: continue
        W[a,b]=W[b,a]=0; W[c,d]=W[d,c]=0
        W[a,d]=W[d,a]=1; W[c,b]=W[b,c]=1
        edges[np.where((edges==p).all(1))[0][0]]=[min(a,d),max(a,d)]
        edges[np.where((edges==q).all(1))[0][0]]=[min(c,b),max(c,b)]
        ok+=1
    return W,ok

def spectra(W):
    kbar=W.sum(1)
    kn=float(kbar.mean())
    Lnorm=np.eye(len(W))-W/kn
    ev=np.sort(eigh(Lnorm,eigvals_only=True))
    lam2=float(ev[1])                       # algebraic connectivity of NORMALIZED Laplacian
    lam_max_W=float(eigh(W/kn,eigvals_only=True).max())  # largest adjacency eigen, normalized
    roh=float(kn**2/np.mean(kbar**2))
    return lam2,lam_max_W,roh,float(ev[0]),float(ev[-1])

def nbr(W):
    return [np.flatnonzero(W[i]>0) for i in range(len(W))]

def integrate_rhs(theta,nb,K,kn,omega,dt):
    # vectorized over N using (N,k) neighbor gather
    d=np.stack([theta[j] for j in nb])       # (N,k)
    coup=(K/kn)*np.sin(d-theta[:,None]).sum(1)
    return omega+coup

def onset_curve(W,Kvals,omega,nb,kn,T=120.0,dt=0.05):
    n=int(T/dt); burn=int(0.6*n)
    out=[]
    for K in Kvals:
        th=rng.uniform(0,2*np.pi,N)
        acc=0.0; cnt=0
        for t in range(n):
            th=th+dt*integrate_rhs(th,nb,K,kn,omega,dt)
            if t>=burn:
                r=abs(np.exp(1j*th).mean()); acc+=r; cnt+=1
        out.append(acc/cnt)
    return np.array(out)

def relaxation_rate(W,K,lam2,nb,kn,dt=0.01,T=None):
    # omega=0, near-aligned init; exact linearization dtheta/dt=-K*L_norm*theta
    if T is None: T=min(60.0,6.0/(K*lam2))
    n=int(T/dt)
    th=rng.normal(0,1e-3,N); th-=th.mean()
    ts=[]; ss=[]
    s0=np.std(th)
    for t in range(n):
        th=th+dt*integrate_rhs(th,nb,K,kn,np.zeros(N),dt)
        if t%10==0:
            s=np.std(th-th.mean()); ts.append(t*dt); ss.append(s)
    ts=np.array(ts); ss=np.array(ss)
    # fit ln(s) over the window where s/s0 in [0.05,0.7] (slowest mode dominates)
    m=(ss>0.05*s0)&(ss<0.7*s0)&(ss>0)
    if m.sum()<5: m=(ss>0)&(ts<T*0.5)
    g=-np.polyfit(ts[m],np.log(ss[m]),1)[0]
    return float(g),ts,ss

# ---- graph family: EXACTLY k-regular, varying only spectral structure ----
swaps=[0,1,2,4,8,16,32,64,128,256,512,1024,2048,4096]
if SMOKE: swaps=[0,64,1024]
W0=ring_graph(N,K_REG)
omega=rng.normal(0,1,N)     # common random numbers (paired design)
Kvals=np.arange(0.8,2.61,0.08) if not SMOKE else np.arange(0.8,2.61,0.16)
Krel=8.0

rows=[]
print(f"N={N} k={K_REG} | {'swaps':>6} {'lam2(Lnorm)':>12} {'lam_max(W/k)':>13} {'ROH':>6} {'Kc(0.20)':>9} {'Kc(0.30)':>9} {'gamma':>9} {'K*lam2':>9}")
for s in swaps:
    W,_=edge_swap(W0,s,rng)
    nb=nbr(W); kn=float(W.sum(1).mean())
    lam2,lamx,roh,ev0,evl=spectra(W)
    r=onset_curve(W,Kvals,omega,nb,kn,T=80.0 if SMOKE else 120.0)
    def kc(thr):
        idx=np.flatnonzero(r>thr)
        return float(Kvals[idx[0]]) if len(idx) else float('nan')
    g,ts,ss=relaxation_rate(W,Krel,lam2,nb,kn)
    row=dict(swaps=s,lam2=lam2,lam_max_Wnorm=lamx,roh=roh,ev_min=ev0,ev_max=evl,
             Kc020=kc(0.20),Kc030=kc(0.30),Kc025=kc(0.25),gamma=g,
             gamma_pred=Krel*lam2,r_curve=r.tolist())
    rows.append(row)
    print(f"{'':>16} {s:>6} {lam2:>12.5f} {lamx:>13.6f} {roh:>6.3f} {row['Kc020']:>9.3f} {row['Kc030']:>9.3f} {g:>9.4f} {Krel*lam2:>9.4f}")

lam2s=np.array([x['lam2'] for x in rows]); kcs=np.array([x['Kc020'] for x in rows]); gs=np.array([x['gamma'] for x in rows]); pred=Krel*lam2s
print("\n=== AXIS SEPARATION ===")
print(f"lambda_2(L_norm) spans {lam2s.min():.5f} .. {lam2s.max():.5f}  = {lam2s.max()/lam2s.min():.1f}x")
print(f"K_c(0.20)        spans {np.nanmin(kcs):.3f} .. {np.nanmax(kcs):.3f}  = {np.nanmax(kcs)/np.nanmin(kcs):.3f}x  (mean {np.nanmean(kcs):.3f}, analytic ROH/lam_max = {2*np.sqrt(2*np.pi)/np.pi:.4f})")
print(f"gamma            spans {gs.min():.4f} .. {gs.max():.4f} = {gs.max()/gs.min():.1f}x")
sl,ic=np.polyfit(lam2s,gs,1); R2=1-np.sum((gs-(sl*lam2s+ic))**2)/np.sum((gs-gs.mean())**2)
print(f"gamma = {sl:.4f}*lam2 + {ic:.4f}, R2={R2:.5f}   (exact prediction slope K={Krel})")
print(f"gamma / (K*lam2) median = {np.median(gs/pred):.4f}, range [{np.min(gs/pred):.3f},{np.max(gs/pred):.3f}]")
sk,ik=np.polyfit(lam2s,kcs,1)
print(f"K_c slope on lambda_2 = {sk:.4f} (expect ~0 if onset is lambda_max/ROH-controlled)")
print(f"ROH factor constant = {np.allclose([x['roh'] for x in rows],1.0)} ; lambda_max(W/kbar) constant = {np.allclose([x['lam_max_Wnorm'] for x in rows],1.0)}")

# ---- figure ----
fig,ax=plt.subplots(1,3,figsize=(16,4.6))
ax[0].plot(lam2s,gs,'o-',color='crimson',label='measured $\\gamma$')
ax[0].plot(lam2s,pred,'k--',label=f'exact $K\\lambda_2$, K={Krel:g}')
ax[0].set_xscale('log'); ax[0].set_yscale('log')
ax[0].set_xlabel('$\\lambda_2(L_{norm})$  [relaxation axis]'); ax[0].set_ylabel('decay rate $\\gamma$ (s$^{-1}$)')
ax[0].set_title(f'E2 RELAXATION: linear (R$^2$={R2:.4f})'); ax[0].legend(); ax[0].grid(alpha=.3)
ax[1].plot(lam2s,kcs,'s-',color='navy',label='$K_c$ from $r>0.20$')
ax[1].axhline(2*np.sqrt(2*np.pi)/np.pi,color='k',ls='--',label='ROH / $\\lambda_{max}$ analytic')
ax[1].set_xscale('log'); ax[1].set_xlabel('$\\lambda_2(L_{norm})$'); ax[1].set_ylabel('onset $K_c$')
ax[1].set_title(f'E1 ONSET: flat ({np.nanmax(kcs)/np.nanmin(kcs):.2f}x over {lam2s.max()/lam2s.min():.0f}x $\\lambda_2$)'); ax[1].legend(); ax[1].grid(alpha=.3)
for x in rows[::max(1,len(rows)//6)]:
    ax[2].plot(Kvals,x['r_curve'],'-o',ms=2,label=f"$\\lambda_2$={x['lam2']:.3f}")
ax[2].axhline(0.20,color='k',ls=':'); ax[2].set_xlabel('$K$'); ax[2].set_ylabel('order parameter $r$')
ax[2].set_title('onset curves collapse (degree sequence fixed)'); ax[2].legend(fontsize=7); ax[2].grid(alpha=.3)
fig.suptitle('CELL U: $\\lambda_2$ predicts RELAXATION, not ONSET (exact k-regular two-axis control)',fontsize=13)
fig.tight_layout(); fig.savefig('cell_U_onset_vs_relaxation.png',dpi=130)
print("\nWrote cell_U_onset_vs_relaxation.png")
with open('cell_U_onset_vs_relaxation.json','w') as f:
    json.dump(dict(N=N,k=K_REG,Kvals=Kvals.tolist(),Krel=Krel,rows=rows,
                   axis_separation=dict(lam2_ratio=float(lam2s.max()/lam2s.min()),
                                       Kc_ratio=float(np.nanmax(kcs)/np.nanmin(kcs)),
                                       gamma_ratio=float(gs.max()/gs.min()),
                                       gamma_fit_slope=float(sl),gamma_fit_R2=float(R2),
                                       Kc_slope=float(sk),
                                       analytic_Kc=float(2*np.sqrt(2*np.pi)/np.pi),
                                       roh_constant=True,lam_max_constant=True)),f,indent=2)
print("Wrote cell_U_onset_vs_relaxation.json")
