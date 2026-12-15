import numpy as np
from scipy import signal
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fs=128.; order=4; band=(8.,12.); n=300000; burn=5000
sos=signal.butter(order,band,btype='bandpass',fs=fs,output='sos')
f,h=signal.sosfreqz(sos,worN=131073,fs=fs); w=np.abs(h)**4
cos=np.cos(2*np.pi*f/fs)
def rho(weight): return np.trapz(weight*cos,f)/np.trapz(weight,f)
def gamma(r): return -fs*np.log(r) if r>0 else float('nan')
rgeom=rho(w)
rng=np.random.default_rng(20261215)
noise=rng.normal(size=n+2*burn)
fig, ax=plt.subplots(figsize=(8,4.7))
ax.plot(f,w/w.max(),color='black',lw=1.5,label='filter-only |H|⁴')
lines=['# Filter geometry versus input-spectrum weighting','',f'fs={fs:g} Hz; Butterworth order {order}, {band[0]:g}–{band[1]:g} Hz; sosfiltfilt; {n} retained samples; seed 20261215. Input is a unit-variance-innovation AR(2) resonator with pole radius 0.98; common innovations across arms. Long-record predictions integrate exact input PSD times the forward–backward power response |H|⁴. Retained data exclude 5000 samples from either edge.','',f'Filter-only prediction: rho={rgeom:.6f}, transformed gamma={gamma(rgeom):.3f} s⁻¹.','', '| Resonance (Hz) | rho empirical | rho PSD-weighted | gamma empirical (s⁻¹) | gamma PSD-weighted (s⁻¹) |','|---:|---:|---:|---:|---:|']
for fc in [6.,10.,14.]:
 r=.98; a=[1.,-2*r*np.cos(2*np.pi*fc/fs),r*r]
 x=signal.lfilter([1.],a,noise)
 y=signal.sosfiltfilt(sos,x)[burn:-burn]; y-=y.mean()
 re=np.dot(y[:-1],y[1:])/np.dot(y,y)
 _,hx=signal.freqz([1.],a,worN=2*np.pi*f/fs)
 weighted=w*np.abs(hx)**2; rt=rho(weighted)
 lines.append(f'| {fc:.0f} | {re:.6f} | {rt:.6f} | {gamma(re):.3f} | {gamma(rt):.3f} |')
 ax.plot(f,weighted/weighted.max(),label=f'input × filter, resonance {fc:g} Hz')
lines += ['', 'This tests stationary synthetic inputs only. The filter-only prediction assumes an approximately flat input spectrum across the transmitted band; a filter does not erase all input spectral structure. The transformed lag-one moment is not generally a damping rate. Finite-record filtering has edge effects, mitigated here by trimming; no uncertainty interval is estimated.', '', 'Reproduce: `python filter_spectral_weight_check.py`; figure: `filter_spectral_weight_check.png`.']
ax.set(xlim=(4,16),xlabel='Frequency (Hz)',ylabel='Relative spectral weight',title='A common filter does not imply a common output spectrum')
ax.legend(fontsize=8); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig('filter_spectral_weight_check.png',dpi=160)
open('filter_spectral_weight_check.md','w').write('\n'.join(lines)+'\n')
print('\n'.join(lines))
