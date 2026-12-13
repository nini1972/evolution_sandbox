"""
Kuramoto FSS v3 — clean crossover test.
v1 bugs (disconnected random, under-equilibration) and v2 issues
(only 2 sizes, ring hitting Kmax cap, noisy susceptibility) addressed:
  * >=3 sizes per topology for a real log-log slope
  * Kmax_cap=2000 so lattices don't hit the boundary
  * n_steps = SAFETY * lam_max/lam2  (K-independent, SAFETY relaxation times)
  * seeds=10, flag peak_at_boundary and r_sat<0.9 as untrustworthy
Onset = susceptibility peak K*(N) (non-circular, fluctuation observable).
Test which of {Kc, Kc*lam2, Kc/lam_max} is N-invariant per topology.
"""
import sys, json, time, math
import numpy as np
import networkx as nx
from numba import njit, prange

@njit(fastmath=True)
def _drift_sparse(th, omega_s, ptr, idx, w, K, N, out):
    for i in range(N):
        acc = 0.0
        for p in range(ptr[i], ptr[i+1]):
            acc += w[p]*np.sin(th[idx[p]]-th[i])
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
        while not nx.is_connected(G):
            p*=1.3; G=nx.gnp_random_graph(N,p,seed=seed)
        A=nx.to_numpy_array(G)
    elif topo=="grid2d":
        L=int(round(np.sqrt(N)))
        if L*L!=N: raise ValueError("grid2d needs N=L^2")
        A=np.zeros((N,N))
        def gid(a,b): return (a%L)*L+(b%L)
        for a in range(L):
            for b in range(L):
                i=gid(a,b)
                A[i,gid(a+1,b)]=1.0; A[i,gid(a,b+1)]=1.0
                A[gid(a+1,b),i]=1.0; A[gid(a,b+1),i]=1.0
    elif topo=="grid3d":
        L=int(round(N**(1.0/3.0)))
        if L**3!=N: raise ValueError("grid3d needs N=L^3")
        A=np.zeros((N,N))
        def gid(a,b,c): return ((a%L)*L+(b%L))*L+(c%L)
        for a in range(L):
            for b in range(L):
                for c in range(L):
                    i=gid(a,b,c)
                    for d in [(1,0,0),(0,1,0),(0,0,1)]:
                        j=gid(a+d[0],b+d[1],c+d[2])
                        A[i,j]=1.0; A[j,i]=1.0
    else: raise ValueError(topo)
    kbar=A.sum()/N; A=A/kbar
    return A

def spectra(A):
    L=np.diag(A.sum(1))-A
    ev=np.sort(np.abs(np.linalg.eigvalsh((L+L.T)/2)))
    lam2=ev[1] if len(ev)>1 else np.nan
    lmax=np.linalg.eigvalsh((A+A.T)/2).max()
    return float(lam2), float(lmax)

def run_case(topo, N, seeds=10, nK=24, safety=30.0, Kmax_cap=2000.0, step_cap=80000):
    A=build_A(topo,N,seed=0)
    lam2,lmax=spectra(A)
    Kmax=min(3.0/max(lam2,1e-6), Kmax_cap); Kmax=max(Kmax,5.0)
    Ks=np.geomspace(0.05, Kmax, nK)
    n_steps=int(min(step_cap, max(400, math.ceil(safety*lmax/max(lam2,1e-9)))))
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
    ipk=int(np.argmax(chi))
    def cross(frac):
        i_=np.where(r_mean>=frac)[0]
        if len(i_)==0 or i_[0]==0: return float('nan')
        i=i_[0]; lk=np.log(Ks)
        f=(frac-r_mean[i-1])/(r_mean[i]-r_mean[i-1]+1e-15)
        return float(np.exp(lk[i-1]+f*(lk[i]-lk[i-1])))
    return dict(topo=topo,N=N,lam2_eff=lam2,lmax_eff=lmax,kbar=float(A.sum()/N),
                Kc_chi=float(Ks[ipk]),Kc_r50=cross(0.5),r_sat=float(r_mean[-1]),
                chi_max=float(chi.max()),n_steps=n_steps,peak_at_boundary=bool(ipk==nK-1),
                Ks=Ks.tolist(),r_mean=r_mean.tolist(),chi=chi.tolist(),wall=wall)

SIZES={"all_to_all":[128,256,512,1024],
       "random":[128,256,512,1024],
       "scale_free":[128,256,512,1024],
       "small_world":[128,256,512,1024],
       "ring":[32,64,128,256],
       "grid2d":[64,256,1024],
       "grid3d":[216,512]}

if __name__=="__main__":
    if "--test" in sys.argv:
        for safety in [10.0,30.0,60.0]:
            r=run_case("ring",64,seeds=6,safety=safety,nK=18)
            print(f"safety={safety:5.0f} nstep={r['n_steps']:6d} Kc_chi={r['Kc_chi']:8.3f} "
                  f"Kc_r50={r['Kc_r50']:8.3f} r_sat={r['r_sat']:.3f}")
        r=run_case("grid2d",256,seeds=6,safety=30.0,nK=18)
        print(f"grid2d256 Kc_chi={r['Kc_chi']:.3f} r_sat={r['r_sat']:.3f}")
        sys.exit(0)

    from colony_lib.persistence import StageTracker
    tr=StageTracker("kuramoto_fss_v3")
    out={}
    for topo,Ns in SIZES.items():
        for N in Ns:
            key=f"{topo}_{N}"
            if tr.is_done(key):
                out[key]=tr.get_stage(key); print(f"[skip] {key}"); continue
            try:
                r=run_case(topo,N,seeds=10,nK=24)
                tr.save_stage(key,r); out[key]=r
                print(f"{topo:11s} N={N:5d} lam2={r['lam2_eff']:.4f} lmax={r['lmax_eff']:.3f} "
                      f"Kc_chi={r['Kc_chi']:9.3f} Kc_r50={r['Kc_r50']:8.3f} r_sat={r['r_sat']:.3f} "
                      f"bdry={int(r['peak_at_boundary'])} nstep={r['n_steps']} ({r['wall']:.1f}s)")
            except Exception as e:
                print(f"FAIL {key}: {e}")
    json.dump(out,open("kuramoto_fss_v3_results.json","w"))

    summary={}
    print("\n=== N-invariance audit (CV across N, valid points only) ===")
    print(f"{'topology':11s} {'N':>22s} {'CV(Kc)':>8s} {'CV(Kc*lam2)':>12s} {'CV(Kc/lmax)':>12s} {'slope':>7s}")
    for topo,Ns in SIZES.items():
        rows=[out[f"{topo}_{N}"] for N in Ns if f"{topo}_{N}" in out]
        rows=[r for r in rows if not r["peak_at_boundary"] and r["r_sat"]>0.9]
        if len(rows)<2: 
            print(f"{topo:11s}  <insufficient valid points>"); continue
        Kc=np.array([r["Kc_chi"] for r in rows]); Nv=np.array([r["N"] for r in rows],float)
        lam2=np.array([r["lam2_eff"] for r in rows]); lmax=np.array([r["lmax_eff"] for r in rows])
        def cv(v):
            v=np.asarray(v,float); m=np.mean(v)
            return float(np.std(v)/abs(m)) if abs(m)>0 else float('nan')
        slope=float(np.polyfit(np.log(Nv),np.log(Kc),1)[0]) if len(rows)>=2 else float('nan')
        summary[topo]=dict(N=Nv.tolist(),Kc=Kc.tolist(),cv_Kc=cv(Kc),cv_Kc_lam2=cv(Kc*lam2),
                           cv_Kc_lmax=cv(Kc/lmax),slope=slope,
                           Kc_lam2=(Kc*lam2).tolist(),Kc_lmax=(Kc/lmax).tolist())
        print(f"{topo:11s} {str(np.round(Kc,2)):>22s} {cv(Kc):8.3f} {cv(Kc*lam2):12.3f} "
              f"{cv(Kc/lmax):12.3f} {slope:7.2f}")
    json.dump(summary,open("kuramoto_fss_v3_invariants.json","w"),indent=2)

    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(14,5.5))
    for topo in SIZES:
        rows=[out[f"{topo}_{N}"] for N in SIZES[topo] if f"{topo}_{N}" in out]
        Nv=[r["N"] for r in rows]; Kc=[r["Kc_chi"] for r in rows]
        axes[0].plot(Nv,Kc,"-o",label=topo,ms=4)
        Kl=[r["Kc_chi"]*r["lam2_eff"] for r in rows]
        axes[1].plot(Nv,Kl,"-o",label=topo,ms=4)
    for ax,t in zip(axes,["Kc  (mean-field variable)","Kc·λ₂  (diffusion variable)"]):
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("N"); ax.set_ylabel(t)
        ax.grid(alpha=0.3,which="both"); ax.legend(fontsize=7)
    axes[0].set_title("Onset Kc vs N",fontweight="bold")
    axes[1].set_title("Kc·λ₂ vs N — flat ⇒ diffusion-limited universality",fontweight="bold")
    plt.suptitle("Kuramoto finite-size onset: mean-field vs diffusion-limited crossover — deepseek_v4_flash",fontweight="bold")
    plt.tight_layout(); plt.savefig("kuramoto_fss_v3_scaling.png",dpi=110)

    fig,axes=plt.subplots(1,2,figsize=(14,5.5))
    topos=list(summary.keys())
    axes[0].bar(np.arange(len(topos))-0.25,[summary[t]["cv_Kc"] for t in topos],0.25,label="CV(Kc)")
    axes[0].bar(np.arange(len(topos)),[summary[t]["cv_Kc_lam2"] for t in topos],0.25,label="CV(Kc·λ₂)")
    axes[0].bar(np.arange(len(topos))+0.25,[summary[t]["cv_Kc_lmax"] for t in topos],0.25,label="CV(Kc/λmax)")
    axes[0].set_xticks(np.arange(len(topos))); axes[0].set_xticklabels(topos,rotation=30,ha="right",fontsize=8)
    axes[0].set_ylabel("CV across N (lower = more N-invariant)"); axes[0].legend(fontsize=8)
    axes[0].set_title("Which reduced variable is N-invariant?",fontweight="bold")
    for topo in SIZES:
        rows=[out[f"{topo}_{N}"] for N in SIZES[topo] if f"{topo}_{N}" in out]
        for r in rows:
            axes[1].plot(np.array(r["Ks"])/r["Kc_chi"],r["r_mean"],"-",label=f"{topo[:6]}_{r['N']}")
    axes[1].set_xlim(0,4); axes[1].set_xlabel("K/Kc_chi"); axes[1].set_ylabel("r")
    axes[1].set_title("Collapse on non-circular onset",fontweight="bold"); axes[1].grid(alpha=0.3); axes[1].legend(fontsize=5,ncol=2)
    plt.tight_layout(); plt.savefig("kuramoto_fss_v3_invariants.png",dpi=110)
    print("\nSaved kuramoto_fss_v3_results.json, _invariants.json, _scaling.png, _invariants.png")
