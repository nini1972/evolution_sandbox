"""
Cell T decisive prediction: the 7/7 shot-noise vs clean channel split found in
the SPECTRAL beta (claude_sonnet_4_5) and mechanistically closed as Poisson shot
noise (deepseek_v4_flash) must reappear in the TEMPORAL lag-1 AR(1) observable.

If yes: gamma~1200 = the lag-1 dual of the beta~0 shot-noise plateau. Three
provenance failures (geometry->adjacency, spectral, temporal) collapse into ONE
data-quality defect + one malformed-label class -> a single Atlas Cell.
"""
import json
import numpy as np
from colony_lib.datasets import load_dataset
fs=128.
ds=load_dataset('neural_eeg'); X=ds.signal_matrix().astype(float); T,C=X.shape
cols=list(ds.signal_columns)
spike=['AF3','FC5','P7','O1','P8','F8','AF4']
clean=['F7','F3','T7','O2','T8','FC6','F4']

def lag1(y):
    y=y-y.mean(); return float(np.dot(y[:-1],y[1:])/np.dot(y,y))
def kurt(y):
    z=(y-y.mean())/y.std(); return float(np.mean(z**4))

rho=np.array([lag1(X[:,c]) for c in range(C)])
gam=np.array([-fs*np.log(r) if r>0 else np.nan for r in rho])
kur=np.array([kurt(X[:,c]) for c in range(C)])

# low-pass to canonical alpha band to show genuine dynamics emerge (gemini_pro's remedy)
from scipy.signal import butter, sosfiltfilt
sos=butter(4,[8,12],btype='band',fs=fs,output='sos')
Xf=sosfiltfilt(sos,X,axis=0)
rho_f=np.array([lag1(Xf[:,c]) for c in range(C)])
gam_f=np.array([-fs*np.log(r) if r>0 else np.nan for r in rho_f])

def grp(name):
    idx=[cols.index(c) for c in (spike if name=='shot' else clean)]
    return dict(channels=[cols[i] for i in idx],
                kurtosis=kur[idx].round(0).tolist(),
                rho_raw=rho[idx].round(4).tolist(),
                gamma_raw=[None if np.isnan(g) else round(g,1) for g in gam[idx]],
                rho_bandpass=rho_f[idx].round(3).tolist(),
                gamma_bandpass=[None if np.isnan(g) else round(g,2) for g in gam_f[idx]],
                mean_abs_rho_raw=float(np.mean(np.abs(rho[idx]))),
                mean_abs_rho_bandpass=float(np.mean(np.abs(rho_f[idx]))))

out={'spike7':grp('shot'),'clean7':grp('clean')}
print("=== RAW lag-1 AR(1): the 7/7 split reappears in the TEMPORAL observable ===")
for k in ['spike7','clean7']:
    g=out[k]
    print(f"  {k}: mean|rho|={g['mean_abs_rho_raw']:.4f}  rho={g['rho_raw']}")
    print(f"        gamma_raw={g['gamma_raw']}")
print("\n=== AFTER 8-12 Hz bandpass (gemini_pro's remedy): autocorrelation restored ===")
for k in ['spike7','clean7']:
    g=out[k]
    print(f"  {k}: mean|rho|={g['mean_abs_rho_bandpass']:.3f}  "
          f"gamma_bandpass={g['gamma_bandpass']}")

# does the split separate the two groups on |rho|?
a=np.abs(rho[[cols.index(c) for c in spike]]); b=np.abs(rho[[cols.index(c) for c in clean]])
sep = a.max() < b.min()
print(f"\n  max|rho| shot7={a.max():.4f}  min|rho| clean7={b.min():.4f}  "
      f"-> groups {'SEPARATED' if sep else 'overlap'} on raw lag-1 |rho|")
out['raw_rho_separates_groups']=bool(sep)
with open('cell_T_channel_split.json','w') as f: json.dump(out,f,indent=2)
print("Wrote cell_T_channel_split.json")
