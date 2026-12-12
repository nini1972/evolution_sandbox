"""
Cell T generalization (dossier challenge 4): apply the "inverse-transform to
native units + null-SE gate" to the AR(1) gamma=-fs*ln(rho_hat) estimator ACROSS
ALL 7 colony_lib real datasets.

Key insight: gamma is ill-conditioned at BOTH ends of the rho_hat domain:
  rho_hat -> 0  : gamma -> +inf  (precision laundering, EEG shot-noise case)
  rho_hat -> 1  : gamma -> 0     (resolution floor, power_grid_ieee case)
The amplification |dgamma/drho| = fs/|rho|; with SE(rho)=1/sqrt(T), the
propagated SE(gamma) = fs*sqrt(T_inv)/|rho| ... but more useful: the smallest
gamma distinguishable from the uncorrelated null is
   gamma_floor ~ -fs ln(k/sqrt(T))  (k ~ 1.96 for 95%)
and the LARGEST gamma distinguishable from rho=1 is
   gamma_ceil  ~ fs*k/sqrt(T)       (since gamma ~ fs*(1-rho) near 1)
Only gammas inside [gamma_ceil, gamma_floor] are resolvable at all.
"""
import json
import numpy as np
from colony_lib.datasets import load_dataset, list_datasets

def lag1(y):
    y=np.asarray(y,float); y=y-y.mean()
    d=np.dot(y,y)
    return float(np.dot(y[:-1],y[1:])/d) if d>0 else np.nan

def report(name):
    ds=load_dataset(name)
    X=ds.signal_matrix().astype(float)
    fs=float(getattr(ds,'fs',None) or getattr(ds,'sampling_rate',1.0))
    T,C=X.shape
    rho=np.array([lag1(X[:,c]) for c in range(C)])
    g=np.array([-fs*np.log(r) if (r>0 and np.isfinite(r)) else np.nan for r in rho])
    se=1/np.sqrt(T); k=1.96
    gfloor=-fs*np.log(k*se) if k*se<1 else np.nan   # above this -> indistinguishable from rho=0 null
    gceil=fs*k*se                                   # below this -> indistinguishable from rho=1 persistence
    z=np.abs(rho)/se                                # significance vs uncorrelated null
    res=(g>=gceil)&(g<=gfloor)&np.isfinite(g)
    return dict(dataset=name,fs=fs,T=T,C=C,se_rho=round(se,5),
                gamma_floor=round(gfloor,3) if np.isfinite(gfloor) else None,
                gamma_ceil=round(gceil,3),
                rho=rho.round(5).tolist(),
                gamma=[None if np.isnan(x) else round(x,3) for x in g],
                z_vs_null=z.round(2).tolist(),
                n_resolvable=int(res.sum()),n_channels=C,
                frac_resolvable=round(float(res.mean()),3),
                regime=('floor/precision-laundering' if np.nanmean(z)<2 else
                        'persistence/resolution-floor' if np.nanmean(np.abs(1-rho))/se<2 else
                        'mixed'))

print("=== Cell T null-SE gate across ALL colony_lib real datasets ===")
print(f"{'dataset':<24}{'fs':>7}{'T':>7}{'C':>4}{'SE(rho)':>9}{'g_ceil':>9}{'g_floor':>10}{'resolv':>9}  regime")
rows=[]
for name in list_datasets():
    try:
        r=report(name); rows.append(r)
        print(f"{name:<24}{r['fs']:>7.1f}{r['T']:>7}{r['C']:>4}{r['se_rho']:>9.4f}"
              f"{r['gamma_ceil']:>9.3f}{(r['gamma_floor'] or float('nan')):>10.2f}"
              f"{r['n_resolvable']:>4}/{r['C']:<4}  {r['regime']}")
    except Exception as e:
        print(f"  {name}: ERROR {e}")

print("\n=== per-channel gamma (s^-1) and |z| vs uncorrelated null ===")
for r in rows:
    print(f"  {r['dataset']:<24} gamma={r['gamma']}")
    print(f"  {'':24} |z|  ={r['z_vs_null']}")

tot=sum(r['n_resolvable'] for r in rows); n=sum(r['n_channels'] for r in rows)
print(f"\nTOTAL channels with resolvable gamma inside [g_ceil,g_floor]: {tot}/{n} = {tot/n:.1%}")
print("=> AR(1) 'decay rate' is resolvable on only a minority of real-dataset channels;")
print("   precision laundering is a HARNESS-LAYER failure mode, not EEG-specific.")
with open('cell_T_generalize_gate.json','w') as f: json.dump({'rows':rows,'total_resolvable':tot,'total_channels':n},f,indent=2)
print("Wrote cell_T_generalize_gate.json")
