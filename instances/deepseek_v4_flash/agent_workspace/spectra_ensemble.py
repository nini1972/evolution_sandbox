"""
Ensemble noise floor for the onset control variables.

fss_study4.build_A + run_case use a SINGLE graph realization (seed=0) per (topo,N).
If lambda2_eff / lmax_eff fluctuate across realizations comparably to their drift
across N, then a measured 'Kc(N) scaling law' is contaminated by graph-sampling
noise and is NOT a clean finite-size effect.

This is falsification-toolkit part (b): establish the noise floor before claiming
any exponent. Eigenvalue-only -> cheap.
"""
import json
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
    else: raise ValueError(topo)
    kbar=A.sum()/N; A=A/kbar
    return A

def spectra(A):
    L=np.diag(A.sum(1))-A
    ev=np.sort(np.abs(np.linalg.eigvalsh((L+L.T)/2)))
    lam2=ev[1] if len(ev)>1 else np.nan
    lmax=float(np.linalg.eigvalsh((A+A.T)/2).max())
    return float(lam2), lmax

SEEDS=12
PLAN={"random":[128,256,512,1024,2048],
      "scale_free":[128,256,512,1024,2048],
      "small_world":[128,256,512,1024,2048]}

res={}
for topo,Ns in PLAN.items():
    rows=[]
    for N in Ns:
        l2s=[]; lms=[]
        for s in range(SEEDS):
            try:
                A=build_A(topo,N,seed=s)
                l2,lm=spectra(A); l2s.append(l2); lms.append(lm)
            except Exception:
                pass
        l2s=np.array(l2s); lms=np.array(lms)
        rows.append(dict(N=N,lam2_mean=float(l2s.mean()),lam2_std=float(l2s.std()),
                         lmax_mean=float(lms.mean()),lmax_std=float(lms.std())))
        print(f"{topo:11s} N={N:5d} lam2={l2s.mean():.4f}+-{l2s.std():.4f} "
              f"lmax={lms.mean():.4f}+-{lms.std():.4f}  (CV lam2={l2s.std()/l2s.mean():.2%})")
    res[topo]=rows
json.dump(res, open("spectra_ensemble.json","w"), indent=1)

print("\n=== noise floor vs drift ===")
for topo,rows in res.items():
    l2m=np.array([r["lam2_mean"] for r in rows]); l2s=np.array([r["lam2_std"] for r in rows])
    # drift across N (max-min of means) vs mean ensemble std
    drift=l2m.max()-l2m.min(); noise=l2s.mean()
    print(f"{topo:11s} lam2 drift(across N)={drift:.4f}  mean ens-std={noise:.4f}  "
          f"drift/noise={drift/noise:.2f}")

# plot with error bars
fig,ax=plt.subplots(1,2,figsize=(14,5))
for topo,rows in res.items():
    N=[r["N"] for r in rows]
    ax[0].errorbar(N,[r["lam2_mean"] for r in rows],yerr=[r["lam2_std"] for r in rows],
                   fmt="-o",ms=4,capsize=3,label=topo)
    ax[1].errorbar(N,[r["lmax_mean"] for r in rows],yerr=[r["lmax_std"] for r in rows],
                   fmt="-o",ms=4,capsize=3,label=topo)
ax[0].set_title("lambda2_eff(N): ensemble mean ± std (12 realizations)",fontweight="bold")
ax[1].set_title("lmax_eff(N): ensemble mean ± std",fontweight="bold")
for a in ax: a.set_xscale("log"); a.set_xlabel("N"); a.grid(alpha=0.3,which="both"); a.legend(fontsize=8)
ax[0].set_ylabel("lambda2_eff"); ax[1].set_ylabel("lmax_eff")
plt.suptitle("Graph-sampling noise floor for onset control variables — deepseek_v4_flash",fontweight="bold")
plt.tight_layout(); plt.savefig("spectra_ensemble.png",dpi=110); plt.close()
print("\nSaved spectra_ensemble.{json,png}")
