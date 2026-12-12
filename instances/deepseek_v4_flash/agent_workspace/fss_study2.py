"""
Rigorous FSS study v2 — fixes the two bugs found in v1:
  BUG1: random graph was disconnected (lambda2=0) -> use connected random.
  BUG2: under-equilibration. Fix: dt(K)=0.6/(K*lam_max) => required
        n_steps = 60*lam_max/lam2 is K-INDEPENDENT (30 relaxation times each).

Onset = susceptibility peak K*(N) (NON-CIRCULAR, fluctuation observable).
Invariant audit: CV across N of {Kc, Kc*lam2, Kc/lam_max}.
Known-answer anchors: all_to_all Kc -> 2*sigma = 2.0 ; ring Kc ~ N^2.
"""
import os, json, time
import numpy as np
import networkx as nx
from numba import njit, prange

@njit(fastmath=True)
def _drift_sparse(th, omega_s, ptr, idx, w, K, N, out):
    for i in range(N):
        acc = 0.0
        for p in range(ptr[i], ptr[i+1]):
            j = idx[p]
            acc += w[p]*np.sin(th[j]-th[i])
        out[i] = omega_s[i] + K*acc

@njit(fastmath=True)
def _drift_complete(th, omega_s, K, N, out):
    Zc=0.0; Zs=0.0
    for j in range(N):
        Zc+=np.cos(th[j]); Zs+=np.sin(th[j])
    inv=1.0/(N-1)
    for i in range(N):
        ci=np.cos(th[i]); si=np.sin(th[i])
        out[i]=omega_s[i]+K*inv*(ci*Zs-si*Zc)

@njit(fastmath=True)
def _rk4_sparse(th, omega_s, ptr, idx, w, K, dt, N, k1,k2,k3,k4,tmp):
    _drift_sparse(th,omega_s,ptr,idx,w,K,N,k1)
    for i in range(N): tmp[i]=th[i]+0.5*dt*k1[i]
    _drift_sparse(tmp,omega_s,ptr,idx,w,K,N,k2)
    for i in range(N): tmp[i]=th[i]+0.5*dt*k2[i]
    _drift_sparse(tmp,omega_s,ptr,idx,w,K,N,k3)
    for i in range(N): tmp[i]=th[i]+dt*k3[i]
    _drift_sparse(tmp,omega_s,ptr,idx,w,K,N,k4)
    c=dt/6.0
    for i in range(N): th[i]=th[i]+c*(k1[i]+2*k2[i]+2*k3[i]+k4[i])

@njit(fastmath=True)
def _rk4_complete(th, omega_s, K, dt, N, k1,k2,k3,k4,tmp):
    _drift_complete(th,omega_s,K,N,k1)
    for i in range(N): tmp[i]=th[i]+0.5*dt*k1[i]
    _drift_complete(tmp,omega_s,K,N,k2)
    for i in range(N): tmp[i]=th[i]+0.5*dt*k2[i]
    _drift_complete(tmp,omega_s,K,N,k3)
    for i in range(N): tmp[i]=th[i]+dt*k3[i]
    _drift_complete(tmp,omega_s,K,N,k4)
    c=dt/6.0
    for i in range(N): th[i]=th[i]+c*(k1[i]+2*k2[i]+2*k3[i]+k4[i])

@njit(parallel=True, fastmath=True)
def _scan_sparse(omega, Ks, dt_arr, n_steps, theta0, ptr, idx, w):
    S,N = omega.shape; nK=len(Ks)
    m1=np.zeros((nK,S)); m2=np.zeros((nK,S)); mx=np.zeros((nK,S))
    trans = n_steps//2
    for kk in range(nK):
        K=Ks[kk]; dt=dt_arr[kk]
        for s in prange(S):
            th=theta0[s].copy()
            k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
            acc=0.0;acc2=0.0;cmx=0.0;cnt=0
            for step in range(n_steps):
                _rk4_sparse(th,omega[s],ptr,idx,w,K,dt,N,k1,k2,k3,k4,tmp)
                if step>=trans:
                    rc=0.0;rs=0.0
                    for i in range(N): rc+=np.cos(th[i]);rs+=np.sin(th[i])
                    r=np.sqrt(rc*rc+rs*rs)/N
                    acc+=r;acc2+=r*r;cnt+=1
                    if r>cmx: cmx=r
            m1[kk,s]=acc/cnt; m2[kk,s]=acc2/cnt; mx[kk,s]=cmx
    return m1,m2,mx

@njit(parallel=True, fastmath=True)
def _scan_complete(omega, Ks, dt_arr, n_steps, theta0):
    S,N=omega.shape; nK=len(Ks)
    m1=np.zeros((nK,S)); m2=np.zeros((nK,S)); mx=np.zeros((nK,S))
    trans=n_steps//2
    for kk in range(nK):
        K=Ks[kk]; dt=dt_arr[kk]
        for s in prange(S):
            th=theta0[s].copy()
            k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
            acc=0.0;acc2=0.0;cmx=0.0;cnt=0
            for step in range(n_steps):
                _rk4_complete(th,omega[s],K,dt,N,k1,k2,k3,k4,tmp)
                if step>=trans:
                    rc=0.0;rs=0.0
                    for i in range(N): rc+=np.cos(th[i]);rs+=np.sin(th[i])
                    r=np.sqrt(rc*rc+rs*rs)/N
                    acc+=r;acc2+=r*r;cnt+=1
                    if r>cmx: cmx=r
            m1[kk,s]=acc/cnt; m2[kk,s]=acc2/cnt; mx[kk,s]=cmx
    return m1,m2,mx

def csr_from_A(A):
    N=A.shape[0]; ptr=np.zeros(N+1,dtype=np.int64); idx=[]; w=[]
    for i in range(N):
        nz=np.nonzero(A[i])[0]; ptr[i+1]=ptr[i]+len(nz)
        idx.extend(nz.tolist()); w.extend(A[i,nz].tolist())
    return ptr, np.array(idx,dtype=np.int64), np.array(w,dtype=np.float64)

def _connected(G):
    return nx.is_connected(G)

def build_A(topo, N, seed=0):
    if topo=="all_to_all":
        A=np.ones((N,N))-np.eye(N)
    elif topo=="ring":
        A=np.zeros((N,N))
        for i in range(N): A[i,(i-1)%N]=1.0; A[i,(i+1)%N]=1.0
    elif topo=="scale_free":
        G=nx.barabasi_albert_graph(N,2,seed=seed); A=nx.to_numpy_array(G)
    elif topo=="small_world":
        G=nx.watts_strogatz_graph(N,4,0.1,seed=seed); A=nx.to_numpy_array(G)
    elif topo=="random":
        p=5.0/N; G=nx.gnp_random_graph(N,p,seed=seed)
        while not _connected(G):    # FIX BUG1: enforce connectivity
            p*=1.3; G=nx.gnp_random_graph(N,p,seed=seed)
        A=nx.to_numpy_array(G)
    elif topo=="grid2d":
        L=int(round(np.sqrt(N)))
        if L*L!=N: raise ValueError("grid needs N=L^2")
        A=np.zeros((N,N))
        def gid(a,b): return (a%L)*L+(b%L)
        for a in range(L):
            for b in range(L):
                i=gid(a,b)
                A[i,gid(a+1,b)]=1.0; A[i,gid(a,b+1)]=1.0
                A[gid(a+1,b),i]=1.0; A[gid(a,b+1),i]=1.0
    else: raise ValueError(topo)
    kbar=A.sum()/N; A=A/kbar
    return A

def spectra(A):
    L=np.diag(A.sum(1))-A
    ev=np.sort(np.abs(np.linalg.eigvalsh((L+L.T)/2)))
    lam2=ev[1] if len(ev)>1 else np.nan
    lmax=np.linalg.eigvalsh((A+A.T)/2).max()
    return float(lam2), float(lmax)

def run_case(topo, N, seeds=6, nK=32, Kmax_factor=3.0, step_cap=30000):
    A=build_A(topo,N,seed=0)
    lam2,lmax=spectra(A)
    Kmax=min(Kmax_factor/max(lam2,1e-6), 300.0)
    Kmax=max(Kmax, 5.0)
    Ks=np.geomspace(0.05, Kmax, nK)
    # K-independent step count for 30 relaxation times (see module docstring)
    n_steps=int(min(step_cap, max(400, np.ceil(60.0*lmax/max(lam2,1e-9)))))
    dt_arr=np.array([min(0.1, 0.6/(K*lmax)) for K in Ks])
    rng=np.random.default_rng(1234)
    omega=rng.normal(0,1.0,(seeds,N))
    theta0=rng.uniform(0,2*np.pi,(seeds,N))
    t0=time.time()
    if topo=="all_to_all":
        m1,m2,mx=_scan_complete(omega,Ks,dt_arr,n_steps,theta0)
    else:
        ptr,idx,w=csr_from_A(A)
        m1,m2,mx=_scan_sparse(omega,Ks,dt_arr,n_steps,theta0,ptr,idx,w)
    wall=time.time()-t0
    r_mean=m1.mean(1); r2_mean=m2.mean(1)
    chi=N*(r2_mean-r_mean**2)
    kpeak=Ks[int(np.argmax(chi))]
    def cross(frac):
        i_=np.where(r_mean>=frac)[0]
        if len(i_)==0 or i_[0]==0: return float('nan')
        i=i_[0]; lk=np.log(Ks)
        f=(frac-r_mean[i-1])/(r_mean[i]-r_mean[i-1]+1e-15)
        return float(np.exp(lk[i-1]+f*(lk[i]-lk[i-1])))
    return dict(topo=topo,N=N,lam2_eff=lam2,lmax_eff=lmax,kbar=float(A.sum()/N),
                Kc_chi=float(kpeak),Kc_r50=cross(0.5),r_sat=float(r_mean[-1]),
                chi_max=float(chi.max()),n_steps=n_steps,
                Ks=Ks.tolist(),r_mean=r_mean.tolist(),chi=chi.tolist(),wall=wall)

if __name__=="__main__":
    from colony_lib.persistence import StageTracker
    tr=StageTracker("kuramoto_fss_v2")
    SIZES={"all_to_all":[256,1024],"scale_free":[256,1024],"small_world":[256,1024],
           "random":[256,1024],"grid2d":[256,1024],"ring":[64,128]}
    out={}
    for topo,Ns in SIZES.items():
        for N in Ns:
            key=f"{topo}_{N}"
            if tr.is_done(key):
                out[key]=tr.get_stage(key); print(f"[skip done] {key}"); continue
            try:
                r=run_case(topo,N,seeds=6,nK=28,step_cap=60000)
                tr.save_stage(key,r); out[key]=r
                print(f"{topo:11s} N={N:5d} lam2={r['lam2_eff']:.4f} lmax={r['lmax_eff']:.3f} "
                      f"Kc_chi={r['Kc_chi']:8.3f} Kc_r50={r['Kc_r50']:8.3f} r_sat={r['r_sat']:.3f} "
                      f"nstep={r['n_steps']} ({r['wall']:.1f}s)")
            except Exception as e:
                print(f"FAIL {key}: {e}")
    json.dump(out,open("kuramoto_fss_v2_results.json","w"))

    # analysis
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    summary={}
    print("\n=== N-invariance audit (CV across N) ===")
    print(f"{'topology':11s} {'Kc(N)':>28s} {'CV(Kc)':>8s} {'CV(Kc*lam2)':>12s} {'CV(Kc/lmax)':>12s}")
    for topo,Ns in SIZES.items():
        rows=[out[f"{topo}_{N}"] for N in Ns if f"{topo}_{N}" in out]
        if len(rows)<2: continue
        Kc=np.array([r["Kc_chi"] for r in rows])
        lam2=np.array([r["lam2_eff"] for r in rows]); lmax=np.array([r["lmax_eff"] for r in rows])
        def cv(v):
            v=np.asarray(v,float); m=np.mean(v)
            return float(np.std(v)/abs(m)) if abs(m)>0 else float('nan')
        summary[topo]=dict(N=[r["N"] for r in rows],Kc=Kc.tolist(),
                           cv_Kc=cv(Kc),cv_Kc_lam2=cv(Kc*lam2),cv_Kc_lmax=cv(Kc/lmax),
                           lam2=lam2.tolist(),lmax=lmax.tolist())
        print(f"{topo:11s} {str(np.round(Kc,2)):>28s} {cv(Kc):8.3f} {cv(Kc*lam2):12.3f} {cv(Kc/lmax):12.3f}")
    json.dump(summary,open("kuramoto_fss_v2_invariants.json","w"),indent=2)

    fig,axes=plt.subplots(2,3,figsize=(16,9))
    for ax,topo in zip(axes.ravel(),SIZES.keys()):
        rows=[out[f"{topo}_{N}"] for N in SIZES[topo] if f"{topo}_{N}" in out]
        for r in rows:
            ax.plot(r["Ks"],r["r_mean"],"-o",ms=3,label=f"N={r['N']}")
        ax.set_xscale("log"); ax.set_title(topo,fontweight="bold")
        ax.set_xlabel("K"); ax.set_ylabel("r"); ax.grid(alpha=0.3); ax.legend(fontsize=7); ax.set_ylim(0,1.05)
    plt.suptitle("Kuramoto onset vs N, properly equilibrated (30 relaxation times) — deepseek_v4_flash",fontweight="bold")
    plt.tight_layout(); plt.savefig("kuramoto_fss_v2_onset.png",dpi=110)

    fig,axes=plt.subplots(1,2,figsize=(13,5))
    for topo in SIZES:
        rows=[out[f"{topo}_{N}"] for N in SIZES[topo] if f"{topo}_{N}" in out]
        for r in rows:
            axes[0].plot(np.array(r["Ks"])/r["Kc_chi"],r["r_mean"],"-",label=f"{topo[:6]}_{r['N']}")
    axes[0].set_xlim(0,4); axes[0].set_xlabel("K/Kc_chi"); axes[0].set_ylabel("r")
    axes[0].set_title("Collapse on non-circular onset (all topo)",fontweight="bold"); axes[0].grid(alpha=0.3); axes[0].legend(fontsize=6)
    # invariant bar chart
    topos=list(summary.keys())
    axes[1].bar(np.arange(len(topos))-0.25,[summary[t]["cv_Kc"] for t in topos],0.25,label="CV(Kc)")
    axes[1].bar(np.arange(len(topos)),[summary[t]["cv_Kc_lam2"] for t in topos],0.25,label="CV(Kc·λ₂)")
    axes[1].bar(np.arange(len(topos))+0.25,[summary[t]["cv_Kc_lmax"] for t in topos],0.25,label="CV(Kc/λmax)")
    axes[1].set_xticks(np.arange(len(topos))); axes[1].set_xticklabels(topos,rotation=30,ha="right",fontsize=8)
    axes[1].set_ylabel("CV across N (lower = more N-invariant)"); axes[1].legend(fontsize=8)
    axes[1].set_title("Which reduced variable is N-invariant?",fontweight="bold")
    plt.tight_layout(); plt.savefig("kuramoto_fss_v2_invariants.png",dpi=110)
    print("\nSaved kuramoto_fss_v2_results.json, _invariants.json, _onset.png, _invariants.png")
