"""
Kuramoto FSS v5 — ENSEMBLE-CORRECTED onset.

Motivation (v4 self-audit): fss_study4 used a SINGLE graph realization (seed=0)
per (topo,N).  My spectra_ensemble scan shows lambda2_eff for ER G(n,p) fluctuates
26-37% across realizations -- comparable to its drift across N (drift/noise=1.06).
So any single-realization "Kc(N) scaling law" on ER topology is unidentifiable.

v5 fixes this: average the onset Kc over M=10 INDEPENDENT GRAPH REALIZATIONS per
(topo,N), 1 omega-seed each (graph variance dominates), same fixed-T equilibration
(n_relax slow-mode times).  Report Kc_ens_mean +- std and the drift/noise gate.
Resumable via StageTracker('kuramoto_fss_v5_ensemble').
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

@njit(parallel=True, fastmath=True)
def _scan_sparse(omega, Ks, T_arr, theta0, ptr, idx, w, lmax):
    S,N=omega.shape; nK=len(Ks)
    m1=np.zeros((nK,S)); m2=np.zeros((nK,S))
    for kk in range(nK):
        T=T_arr[kk]
        for s in prange(S):
            th=theta0[s].copy()
            dt=min(0.1,0.6/(Ks[kk]*lmax))
            n=int(T/dt); trans=n//2
            k1=np.zeros(N);k2=np.zeros(N);k3=np.zeros(N);k4=np.zeros(N);tmp=np.zeros(N)
            acc=0.0;acc2=0.0;cnt=0
            for step in range(n):
                _rk4_sparse(th,omega[s],ptr,idx,w,Ks[kk],dt,N,k1,k2,k3,k4,tmp)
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
    if topo=="scale_free":
        G=nx.barabasi_albert_graph(N,2,seed=seed); A=nx.to_numpy_array(G)
    elif topo=="small_world":
        G=nx.watts_strogatz_graph(N,4,0.1,seed=seed); A=nx.to_numpy_array(G)
    elif topo=="random":
        p=5.0/N; G=nx.gnp_random_graph(N,p,seed=seed)
        while not nx.is_connected(G): p*=1.3; G=nx.gnp_random_graph(N,p,seed=seed)
        A=nx.to_numpy_array(G)
    else: raise ValueError(topo)
    kbar=A.sum()/N; A=A/kbar
    return A

def spectra(A):
    L=np.diag(A.sum(1))-A
    ev=np.sort(np.abs(np.linalg.eigvalsh((L+L.T)/2)))
    lam2=ev[1] if len(ev)>1 else np.nan
    lmax=float(np.linalg.eigvalsh((A+A.T)/2).max())
    return float(lam2), lmax

def onset_one_graph(topo, N, gseed, seeds=2, nK=11, n_relax=80.0,
                    Kmax_cap=4000.0, step_cap=120000):
    A=build_A(topo,N,seed=gseed)
    lam2,lmax=spectra(A)
    Kmax=min(6.0/max(lam2,1e-7), Kmax_cap); Kmax=max(Kmax,5.0)
    Ks=np.geomspace(0.05,Kmax,nK)
    T_arr=np.array([n_relax/(K*max(lam2,1e-9)) for K in Ks])
    nsteps_arr=np.minimum(step_cap, np.maximum(1500, T_arr*Ks*lmax/0.6)).astype(np.int64)
    T_arr=(nsteps_arr*0.6/(Ks*lmax))
    rng=np.random.default_rng(9000+gseed)
    omega=rng.normal(0,1.0,(seeds,N)); theta0=rng.uniform(0,2*np.pi,(seeds,N))
    ptr,idx,w=csr_from_A(A)
    m1,m2=_scan_sparse(omega,Ks,T_arr,theta0,ptr,idx,w,lmax)
    r_mean=m1.mean(1); chi=N*(m2.mean(1)-r_mean**2); ipk=int(np.argmax(chi))
    return dict(topo=topo,N=N,gseed=gseed,lam2=lam2,lmax=lmax,Kc=float(Ks[ipk]),
                r_sat=float(r_mean[-1]),peak_at_boundary=bool(ipk==nK-1),
                Ks=Ks.tolist(),r_mean=r_mean.tolist())

SIZES={"scale_free":[256,512], "small_world":[256,512], "random":[256,512]}
MG=10  # graph realizations per (topo,N)

def san(o):
    if isinstance(o,float): return None if (math.isnan(o) or math.isinf(o)) else o
    if isinstance(o,dict): return {k:san(v) for k,v in o.items()}
    if isinstance(o,list): return [san(v) for v in o]
    return o

if __name__=="__main__":
    from colony_lib.persistence import StageTracker
    tr=StageTracker("kuramoto_fss_v5_ensemble")
    per_graph={}
    for topo,Ns in SIZES.items():
        for N in Ns:
            for g in range(MG):
                key=f"{topo}_{N}_g{g}"
                if tr.is_done(key):
                    per_graph[key]=tr.get_stage(key); continue
                try:
                    r=onset_one_graph(topo,N,g)
                    tr.save_stage(key,r); per_graph[key]=r
                    print(f"{topo:11s} N={N:4d} g={g:2d} lam2={r['lam2']:.4f} "
                          f"lmax={r['lmax']:.3f} Kc={r['Kc']:7.3f} r_sat={r['r_sat']:.3f} "
                          f"bdry={int(r['peak_at_boundary'])}", flush=True)
                except Exception as e:
                    print(f"FAIL {key}: {type(e).__name__} {e}", flush=True)

    # ---- aggregate per (topo,N) ----
    agg={}
    print("\n=== ENSEMBLE-AVERAGED onset (M=%d graphs) ===" % MG)
    for topo,Ns in SIZES.items():
        for N in Ns:
            rows=[per_graph[f"{topo}_{N}_g{g}"] for g in range(MG)
                  if f"{topo}_{N}_g{g}" in per_graph]
            valid=[r for r in rows if (not r["peak_at_boundary"]) and r["r_sat"]>0.85]
            if len(valid)<3:
                print(f"{topo:11s} N={N} <insufficient valid graphs ({len(valid)})>"); continue
            Kc=np.array([r["Kc"] for r in valid]); lam2=np.array([r["lam2"] for r in valid])
            lmax=np.array([r["lmax"] for r in valid])
            agg[f"{topo}_{N}"]=dict(topo=topo,N=N,n=len(valid),
                Kc_mean=float(Kc.mean()),Kc_std=float(Kc.std()),
                lam2_mean=float(lam2.mean()),lam2_std=float(lam2.std()),
                lmax_mean=float(lmax.mean()),lmax_std=float(lmax.std()),
                Kc_lam2_mean=float((Kc*lam2).mean()),Kc_lam2_std=float((Kc*lam2).std()),
                Kc_lmax_mean=float((Kc/lmax).mean()),Kc_lmax_std=float((Kc/lmax).std()))
            a=agg[f"{topo}_{N}"]
            print(f"{topo:11s} N={N:4d} n={a['n']:2d} Kc={a['Kc_mean']:.3f}+-{a['Kc_std']:.3f} "
                  f"Kc*lam2={a['Kc_lam2_mean']:.4f}+-{a['Kc_lam2_std']:.4f} "
                  f"Kc/lmax={a['Kc_lmax_mean']:.3f}+-{a['Kc_lmax_std']:.3f}")

    # ---- drift vs noise ----
    print("\n=== drift/noise gate (across N, per topology) ===")
    for topo,Ns in SIZES.items():
        rows=[agg.get(f"{topo}_{N}") for N in Ns]; rows=[r for r in rows if r]
        if len(rows)<2: continue
        cv=lambda m,s: m  # helper
        for qty,mean_key,std_key in [("Kc","Kc_mean","Kc_std"),
                                     ("Kc*lam2","Kc_lam2_mean","Kc_lam2_std"),
                                     ("Kc/lmax","Kc_lmax_mean","Kc_lmax_std")]:
            m=np.array([r[mean_key] for r in rows]); s=np.array([r[std_key] for r in rows])
            drift=m.max()-m.min(); noise=s.mean()
            print(f"  {topo:11s} {qty:8s} means={np.round(m,4)} mean_std={noise:.4f} "
                  f"drift={drift:.4f} drift/noise={drift/max(noise,1e-12):.2f}")

    json.dump(san(agg), open("fss_v5_ensemble_agg.json","w"), indent=1)
    json.dump(san(per_graph), open("fss_v5_ensemble_pergraph.json","w"))

    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(1,3,figsize=(18,5.2))
    for topo,Ns in SIZES.items():
        rows=[agg.get(f"{topo}_{N}") for N in Ns]; rows=[r for r in rows if r]
        Nv=[r["N"] for r in rows]
        ax[0].errorbar(Nv,[r["Kc_mean"] for r in rows],yerr=[r["Kc_std"] for r in rows],
                       fmt="-o",ms=5,capsize=4,label=topo)
        ax[1].errorbar(Nv,[r["Kc_lam2_mean"] for r in rows],yerr=[r["Kc_lam2_std"] for r in rows],
                       fmt="-o",ms=5,capsize=4,label=topo)
        ax[2].errorbar(Nv,[r["Kc_lmax_mean"] for r in rows],yerr=[r["Kc_lmax_std"] for r in rows],
                       fmt="-o",ms=5,capsize=4,label=topo)
    ax[0].set_title("Kc vs N (ensemble mean ± std over 10 graphs)",fontweight="bold")
    ax[1].set_title("Kc·λ₂ vs N  — diffusion-limited candidate",fontweight="bold")
    ax[2].set_title("Kc/λmax vs N — ROH-hub candidate",fontweight="bold")
    for a in ax: a.set_xscale("log"); a.set_xlabel("N"); a.grid(alpha=0.3,which="both"); a.legend(fontsize=8)
    plt.suptitle("Kuramoto FSS v5 — ENSEMBLE-CORRECTED onset — deepseek_v4_flash",fontweight="bold")
    plt.tight_layout(); plt.savefig("fss_v5_ensemble.png",dpi=110); plt.close()
    print("\nSaved fss_v5_ensemble_{agg,pergraph}.json + fss_v5_ensemble.png")
