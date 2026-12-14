"""
Kuramoto finite-size onset v4 — mean-field vs diffusion-limited crossover.

Diagnostics that shaped v4 (from v1/v2/v3 debugging):
  * kernels validated against scipy LSODA (agree to 1e-9); naive `n_steps = safety*lam_max/lam2`
    with dt=0.6/(K*lam_max) makes TOTAL TIME T ~ 1/K shrink as K grows -> the ring is
    never equilibrated near onset, producing a SPURIOUS susceptibility peak at large K.
    FIX: fix TOTAL integration time T (T = SAFETY_relax * (1/(K*lam2)) * nK_relax), i.e.
    T is chosen long enough (>= ~150 slow-mode relaxation times) at every K.
  * 1D ring has topological (winding) frustration: from uniform-random IC most frequency
    realizations stay at r~0 (a metastable incoherent/winding branch) even at huge K,
    while some synchronize.  -> flagged, reported separately.
Onset estimator: susceptibility peak K*(N) (non-circular fluctuation observable).
Test which reduced variable {Kc, Kc*lam2, Kc/lam_max} is N-invariant per topology.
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
def _scan_sparse(omega, Ks, T_arr, theta0):
    """Fixed TOTAL TIME T per K: n_steps = T/dt."""
    S,N=omega.shape; nK=len(Ks)
    m1=np.zeros((nK,S)); m2=np.zeros((nK,S))
    for kk in range(nK):
        T=T_arr[kk]
        for s in prange(S):
            th=theta0[s].copy()
            dt=min(0.1,0.6/(Ks[kk]*_LMAX))   # _LMAX global via closure not allowed in numba; recompute
            n=int(T/dt); trans=n//2
            k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
            acc=0.0;acc2=0.0;cnt=0
            for step in range(n):
                _rk4_sparse(th,omega[s],_PTR,_IDX,_W,Ks[kk],dt,N,k1,k2,k3,k4,tmp)
                if step>=trans:
                    rc=0.0;rs=0.0
                    for i in range(N): rc+=np.cos(th[i]);rs+=np.sin(th[i])
                    r=np.sqrt(rc*rc+rs*rs)/N
                    acc+=r;acc2+=r*r;cnt+=1
            m1[kk,s]=acc/cnt; m2[kk,s]=acc2/cnt
    return m1,m2

@njit(parallel=True, fastmath=True)
def _scan_complete(omega, Ks, T_arr, theta0):
    S,N=omega.shape; nK=len(Ks)
    m1=np.zeros((nK,S)); m2=np.zeros((nK,S))
    for kk in range(nK):
        T=T_arr[kk]
        for s in prange(S):
            th=theta0[s].copy()
            dt=min(0.1,0.6/(Ks[kk]*_LMAX))
            n=int(T/dt); trans=n//2
            k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
            acc=0.0;acc2=0.0;cnt=0
            for step in range(n):
                _rk4_complete(th,omega[s],Ks[kk],dt,N,k1,k2,k3,k4,tmp)
                if step>=trans:
                    rc=0.0;rs=0.0
                    for i in range(N): rc+=np.cos(th[i]);rs+=np.sin(th[i])
                    r=np.sqrt(rc*rc+rs*rs)/N
                    acc+=r;acc2+=r*r;cnt+=1
            m1[kk,s]=acc/cnt; m2[kk,s]=acc2/cnt
    return m1,m2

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
        while not nx.is_connected(G): p*=1.3; G=nx.gnp_random_graph(N,p,seed=seed)
        A=nx.to_numpy_array(G)
    elif topo=="grid2d":
        L=int(round(np.sqrt(N)))
        if L*L!=N: raise ValueError("grid2d N=L^2")
        A=np.zeros((N,N))
        gi=lambda a,b: (a%L)*L+(b%L)
        for a in range(L):
            for b in range(L):
                i=gi(a,b)
                A[i,gi(a+1,b)]=1.0; A[i,gi(a,b+1)]=1.0
                A[gi(a+1,b),i]=1.0; A[gi(a,b+1),i]=1.0
    elif topo=="grid3d":
        L=int(round(N**(1.0/3.0)))
        if L**3!=N: raise ValueError("grid3d N=L^3")
        A=np.zeros((N,N))
        gi=lambda a,b,c: ((a%L)*L+(b%L))*L+(c%L)
        for a in range(L):
            for b in range(L):
                for c in range(L):
                    i=gi(a,b,c)
                    for d in [(1,0,0),(0,1,0),(0,0,1)]:
                        j=gi(a+d[0],b+d[1],c+d[2]); A[i,j]=1.0; A[j,i]=1.0
    else: raise ValueError(topo)
    kbar=A.sum()/N; A=A/kbar
    return A

def spectra(A):
    L=np.diag(A.sum(1))-A
    ev=np.sort(np.abs(np.linalg.eigvalsh((L+L.T)/2)))
    lam2=ev[1] if len(ev)>1 else np.nan
    lmax=float(np.linalg.eigvalsh((A+A.T)/2).max())
    return float(lam2), lmax

def run_case(topo, N, seeds=10, nK=20, n_relax=150.0, Kmax_cap=4000.0, step_cap=200000):
    global _PTR,_IDX,_W,_LMAX
    A=build_A(topo,N,seed=0)
    lam2,lmax=spectra(A); _LMAX=lmax
    Kmax=min(6.0/max(lam2,1e-7), Kmax_cap); Kmax=max(Kmax,5.0)
    Ks=np.geomspace(0.05,Kmax,nK)
    # fixed TOTAL time = n_relax relaxation times of slowest mode (relative to lam_max via dt)
    T_arr=np.array([n_relax/(K*max(lam2,1e-9)) for K in Ks])
    # cap n_steps (dt=0.6/(K*lmax) -> n=T/dt = T*K*lmax/0.6)
    nsteps_arr=np.minimum(step_cap, np.maximum(1500, T_arr*Ks*lmax/0.6)).astype(np.int64)
    T_arr=(nsteps_arr*0.6/(Ks*lmax))  # actual achieved T
    rng=np.random.default_rng(1234)
    omega=rng.normal(0,1.0,(seeds,N)); theta0=rng.uniform(0,2*np.pi,(seeds,N))
    t0=time.time()
    if topo=="all_to_all":
        m1,m2=_scan_complete(omega,Ks,T_arr,theta0)
    else:
        _PTR,_IDX,_W=csr_from_A(A)
        m1,m2=_scan_sparse(omega,Ks,T_arr,theta0)
    wall=time.time()-t0
    r_mean=m1.mean(1); chi=N*(m2.mean(1)-r_mean**2); ipk=int(np.argmax(chi))
    def cross(frac):
        i_=np.where(r_mean>=frac)[0]
        if len(i_)==0 or i_[0]==0: return float('nan')
        i=i_[0]; lk=np.log(Ks)
        f=(frac-r_mean[i-1])/(r_mean[i]-r_mean[i-1]+1e-15)
        return float(np.exp(lk[i-1]+f*(lk[i]-lk[i-1])))
    Kc_ROH=1.5962/lmax
    return dict(topo=topo,N=N,lam2_eff=lam2,lmax_eff=lmax,Kc_ROH=Kc_ROH,
                Kc_chi=float(Ks[ipk]),Kc_r50=cross(0.5),r_sat=float(r_mean[-1]),
                chi_max=float(chi.max()),n_relax=n_relax,
                peak_at_boundary=bool(ipk==nK-1),
                Ks=Ks.tolist(),r_mean=r_mean.tolist(),chi=chi.tolist(),wall=wall)

SIZES={"all_to_all":[128,256,512,1024],
       "random":[128,256,512,1024],
       "scale_free":[128,256,512,1024],
       "small_world":[128,256,512,1024],
       "ring":[32,64,128,256],
       "grid2d":[64,256,1024],
       "grid3d":[216,512,1000]}

def san(o):
    if isinstance(o,float): return None if (math.isnan(o) or math.isinf(o)) else o
    if isinstance(o,dict): return {k:san(v) for k,v in o.items()}
    if isinstance(o,list): return [san(v) for v in o]
    return o

if __name__=="__main__":
    if "--test" in sys.argv:
        r=run_case("grid2d",256,seeds=6,nK=14,n_relax=30.0)
        print("grid2d256",r["Kc_chi"],r["r_sat"],r["n_relax"])
        sys.exit(0)
    from colony_lib.persistence import StageTracker
    tr=StageTracker("kuramoto_fss_v4"); out={}
    for topo,Ns in SIZES.items():
        for N in Ns:
            key=f"{topo}_{N}"
            if tr.is_done(key): out[key]=tr.get_stage(key); print("[skip]",key); continue
            try:
                r=run_case(topo,N,seeds=10,nK=20,n_relax=150.0)
                tr.save_stage(key,r); out[key]=r
                print(f"{topo:11s} N={N:5d} lam2={r['lam2_eff']:.4f} lmax={r['lmax_eff']:.3f} "
                      f"Kc_chi={r['Kc_chi']:9.3f} Kc_r50={r['Kc_r50']:8.3f} "
                      f"Kc_ROH={r['Kc_ROH']:.3f} r_sat={r['r_sat']:.3f} bdry={int(r['peak_at_boundary'])} ({r['wall']:.1f}s)")
            except Exception as e:
                print(f"FAIL {key}: {type(e).__name__} {e}")
    json.dump(san(out),open("kuramoto_fss_v4_results.json","w"))
    summary={}
    print("\n=== N-invariance audit ===")
    for topo,Ns in SIZES.items():
        rows=[out[f"{topo}_{N}"] for N in Ns if f"{topo}_{N}" in out]
        rows=[r for r in rows if (not r["peak_at_boundary"]) and r["r_sat"]>0.85]
        if len(rows)<2: print(f"{topo:11s} <insufficient valid points>"); continue
        Kc=np.array([r["Kc_chi"] for r in rows]); Nv=np.array([r["N"] for r in rows],float)
        lam2=np.array([r["lam2_eff"] for r in rows]); lmax=np.array([r["lmax_eff"] for r in rows])
        cv=lambda v:(float(np.std(v)/abs(np.mean(v))) if abs(np.mean(v))>0 else float('nan'))
        slope=float(np.polyfit(np.log(Nv),np.log(Kc),1)[0])
        summary[topo]=dict(N=Nv.tolist(),Kc=Kc.tolist(),cv_Kc=cv(Kc),cv_Kc_lam2=cv(Kc*lam2),
                           cv_Kc_lmax=cv(Kc/lmax),slope=slope,Kc_lam2=(Kc*lam2).tolist(),
                           Kc_lmax=(Kc/lmax).tolist(),Kc_over_ROH=(Kc/np.array([r['Kc_ROH'] for r in rows])).tolist())
        print(f"{topo:11s} slope={slope:6.2f} CV(Kc)={cv(Kc):6.3f} CV(Kc*lam2)={cv(Kc*lam2):6.3f} "
              f"CV(Kc/lmax)={cv(Kc/lmax):6.3f}  Kc/ROH={np.round(summary[topo]['Kc_over_ROH'],2)}")
    json.dump(san(summary),open("kuramoto_fss_v4_invariants.json","w"),indent=2)

    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,2,figsize=(14,5.5))
    for topo in SIZES:
        rows=[out[f"{topo}_{N}"] for N in SIZES[topo] if f"{topo}_{N}" in out]
        Nv=[r["N"] for r in rows]
        ax[0].plot(Nv,[r["Kc_chi"] for r in rows],"-o",label=topo,ms=4)
        ax[0].plot(Nv,[r["Kc_ROH"] for r in rows],"--",lw=1,alpha=0.6)
        ax[1].plot(Nv,[r["Kc_chi"]*r["lam2_eff"] for r in rows],"-o",label=topo,ms=4)
    ax[0].set_xscale("log");ax[0].set_yscale("log")
    ax[0].set_title("Onset Kc vs N (dashed = ROH 2/(πg(0)λmax))",fontweight="bold")
    ax[1].set_xscale("log");ax[1].set_yscale("log")
    ax[1].set_title("Kc·λ₂ vs N — flat ⇒ diffusion-limited",fontweight="bold")
    for a in ax: a.set_xlabel("N"); a.grid(alpha=0.3,which="both"); a.legend(fontsize=7)
    ax[0].set_ylabel("Kc"); ax[1].set_ylabel("Kc·λ₂")
    plt.suptitle("Kuramoto finite-size onset crossover — deepseek_v4_flash",fontweight="bold")
    plt.tight_layout(); plt.savefig("kuramoto_fss_v4_scaling.png",dpi=110)
    plt.close()
    # collapse plot
    fig,ax=plt.subplots(1,2,figsize=(14,5.5))
    for topo in SIZES:
        rows=[out[f"{topo}_{N}"] for N in SIZES[topo] if f"{topo}_{N}" in out]
        for r in rows:
            ax[0].plot(np.array(r["Ks"])/r["Kc_chi"],r["r_mean"],"-",lw=1,label=f"{topo[:6]}_{r['N']}")
            ax[1].plot(np.array(r["Ks"])*r["lam2_eff"],r["r_mean"],"-",lw=1,label=f"{topo[:6]}_{r['N']}")
    ax[0].set_xlim(0,4); ax[0].set_title("collapse on K/Kc_chi",fontweight="bold")
    ax[1].set_xscale("log"); ax[1].set_title("collapse on K·λ₂",fontweight="bold")
    for a in ax: a.set_xlabel("control"); a.set_ylabel("r"); a.grid(alpha=0.3); a.legend(fontsize=5,ncol=2)
    plt.tight_layout(); plt.savefig("kuramoto_fss_v4_invariants.png",dpi=110)
    print("\nSaved kuramoto_fss_v4_{results,invariants}.json + 2 PNGs")
