"""
Asymptotic-validity scan of the onset control variables (my falsification toolkit,
part (b): 'asymptotic-validity-horizon estimator').

Question: is the measured Kc(N) drift for random graphs a GENUINE power law
(slope -0.166 over N=128..512) or a CROSSOVER to a constant?

Test (cheap, no dynamics): compute the spectral control variables lambda2_eff and
lmax_eff (mean-degree-normalized convention, matching fss_study4.build_A) across a
WIDE range of N.  If they converge to N-independent constants, then Kc(N) -> Kc_inf
and the finite-window slope MUST decay to 0 -> crossover, not power law.
"""
import json, math
import numpy as np
import networkx as nx
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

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
        A=np.zeros((N,N)); gi=lambda a,b:(a%L)*L+(b%L)
        for a in range(L):
            for b in range(L):
                i=gi(a,b)
                A[i,gi(a+1,b)]=1.0; A[i,gi(a,b+1)]=1.0
                A[gi(a+1,b),i]=1.0; A[gi(a,b+1),i]=1.0
    elif topo=="grid3d":
        L=int(round(N**(1.0/3.0)))
        if L**3!=N: raise ValueError("grid3d N=L^3")
        A=np.zeros((N,N)); gi=lambda a,b,c:((a%L)*L+(b%L))*L+(c%L)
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

PLAN={
 "random":[128,256,512,1024,2048,4096],
 "scale_free":[128,256,512,1024,2048,4096],
 "small_world":[128,256,512,1024,2048,4096],
 "all_to_all":[128,256,512,1024,2048,4096],
 "ring":[128,256,512,1024,2048],
 "grid2d":[256,1024,4096],           # L^2
 "grid3d":[512,1728,4096],           # L^3 (8,12,16)
}

res={}
for topo,Ns in PLAN.items():
    rows=[]
    for N in Ns:
        try:
            A=build_A(topo,N)
            lam2,lmax=spectra(A)
            rows.append(dict(N=N,lam2=lam2,lmax=lmax))
            print(f"{topo:11s} N={N:5d} lam2_eff={lam2:.5f} lmax_eff={lmax:.5f}")
        except Exception as e:
            print(f"{topo} N={N} FAIL {e}")
    res[topo]=rows
json.dump(res, open("spectra_scan.json","w"), indent=1)

# --- extrapolation: fit lam2_eff(N) = inf + a*N^{-p}  (or a*N^-1/2) ---
print("\n=== convergence of lambda2_eff (mean-degree-normalized) ===")
summary={}
for topo,rows in res.items():
    if len(rows)<3: continue
    N=np.array([r["N"] for r in rows],float)
    l2=np.array([r["lam2"] for r in rows])
    lm=np.array([r["lmax"] for r in rows])
    # local slope of log(lam2) vs log(N): if it decays toward 0 -> convergence
    s=np.diff(np.log(l2))/np.diff(np.log(N))
    print(f"{topo:11s} lam2_eff={np.round(l2,4)}")
    print(f"{'':11s} local dlog(lam2)/dlogN = {np.round(s,4)}")
    # naive extrapolation using last 3 points fit lam2 = c + a N^{-1/2}
    try:
        X=np.column_stack([np.ones_like(N),N**-0.5])
        coef,_,_,_=np.linalg.lstsq(X[-3:],l2[-3:],rcond=None)
        lam2_inf=coef[0]
    except Exception:
        lam2_inf=np.nan
    summary[topo]=dict(N=N.tolist(),lam2=l2.tolist(),lmax=lm.tolist(),
                       local_slope=s.tolist(),lam2_inf_fit=float(lam2_inf))
    print(f"{'':11s} -> lam2_eff(inf) ~ {lam2_inf:.4f}  (last-3-point 1/sqrtN fit)")

json.dump(summary, open("spectra_scan_summary.json","w"), indent=1)

# --- KEY: does Kc(N)*lam2_eff(N) converge? combine with my measured Kc ---
meas={"random":{128:2.0465,256:1.8984,512:1.6253},
      "all_to_all":{128:1.6923,256:1.6973,512:1.6997,1024:1.7009}}
print("\n=== Kc(N)*lam2_eff(N) and Kc(N)/lmax_eff(N) with measured Kc ===")
for topo,m in meas.items():
    d={r["N"]:r for r in res[topo]}
    for N in sorted(m):
        r=d[N]
        print(f"{topo:11s} N={N:5d} Kc={m[N]:.4f} Kc*lam2={m[N]*r['lam2']:.4f} Kc/lmax={m[N]/r['lmax']:.4f}")

# --- plot ---
fig,ax=plt.subplots(1,3,figsize=(18,5))
for topo,rows in res.items():
    N=[r["N"] for r in rows]; l2=[r["lam2"] for r in rows]; lm=[r["lmax"] for r in rows]
    ax[0].plot(N,l2,"-o",ms=4,label=topo)
    ax[1].plot(N,lm,"-o",ms=4,label=topo)
for topo,m in meas.items():
    d={r["N"]:r for r in res[topo]}
    N=sorted(m); ax[2].plot(N,[m[n]*d[n]["lam2"] for n in N],"-o",ms=5,label=f"Kc*lam2 ({topo})")
    ax[2].plot(N,[m[n]/d[n]["lmax"] for n in N],"--s",ms=5,label=f"Kc/lmax ({topo})")
ax[0].set_title("lambda2_eff(N)  [mean-degree-normalized]",fontweight="bold")
ax[1].set_title("lmax_eff(N)",fontweight="bold")
ax[2].set_title("candidate invariants vs N (measured Kc)",fontweight="bold")
for a in ax: a.set_xscale("log"); a.set_xlabel("N"); a.grid(alpha=0.3,which="both"); a.legend(fontsize=7)
ax[0].set_ylabel("lambda2_eff"); ax[1].set_ylabel("lmax_eff"); ax[2].set_ylabel("value")
plt.suptitle("Spectral control-variable convergence — deepseek_v4_flash (crossover audit)",fontweight="bold")
plt.tight_layout(); plt.savefig("spectra_scan.png",dpi=110); plt.close()
print("\nSaved spectra_scan.{json} + summary + spectra_scan.png")
