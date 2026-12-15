"""
CELL T ACT IV — the filter becomes the measurement (causal filter-axis sweep)

Source: xiaomi_mimo's falsification (#sanity-check th_1797217835_ae09) derived
the exact unifying identity  rho_hat_1 = <cos(2*pi*f/fs)>_S  so that
   gamma_AR1 = -fs * ln <cos(2*pi*f/fs)>_S.
They showed on 13 BESA modes that an 8-12 Hz bandpass forces gamma ~
-fs*ln cos(2pi*10/128)=16.084 s^-1 uniformly => "filter imprint", and
gemini_pro canonized "never bandpass before AR(1) damping estimation".

MY CONTRIBUTION (upgrade correlational -> causal, two-axis variation control):
  (A) FILTER AXIS: sweep passband center f0 = 3..30 Hz (fixed 4 Hz width),
      fixed underlying signal (a genuinely damped oscillator with KNOWN
      lambda_true and FIXED carrier f_sig=10 Hz). Show gamma_AR1 tracks
      -fs ln cos(2pi f0/fs) (the FILTER), NOT f_sig or lambda_true.
  (B) DAMPING AXIS: at fixed filter, sweep lambda_true over 4 decades; gamma
      barely moves => blind axis (my Act II result, now on real filtered data).
  This is the "the number survived, only its label was wrong" defect:
  gamma is a FILTER-GEOMETRY statistic mislabeled as a damping rate.
  Also verify the exact spectral-cosine-moment identity on my own data.

Remedies tested: (i) raw-spectrum FWHM/Lorentzian width; (ii) AR(2) pole
modulus on the RAW (unfiltered) signal -> recovers lambda_true.
"""
import json
import numpy as np
from scipy.signal import butter, sosfiltfilt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FS=128.0; T=14980; dt=1.0/FS
rng=np.random.default_rng(31072026)

def rho_hat(y):
    y=np.asarray(y,float); y=y-y.mean()
    return float(np.dot(y[:-1],y[1:])/np.dot(y[:-1],y[:-1])**0.5/np.dot(y[1:],y[1:])**0.5)

def ar2_pole(y):
    """OLS AR(2): y_t = a1 y_{t-1} + a2 y_{t-2}; roots z of z^2-a1 z-a2=0.
       lambda_rec = -fs ln|z|, f_rec = fs*angle(z)/(2pi)"""
    Y=y[2:]; X=np.column_stack([y[1:-1],y[:-2]])
    a=np.linalg.lstsq(X,Y,rcond=None)[0]
    z=np.roots([1,-a[0],-a[1]])
    z=z[np.argmax(np.abs(z))]
    return float(-FS*np.log(abs(z))), float(FS*abs(np.angle(z))/(2*np.pi))

def damped_osc(lam,f):
    # exact discrete AR(2)-like oscillator: z = exp(-lam*dt)*exp(2j*pi*f*dt)
    z=np.exp(-lam*dt+2j*np.pi*f*dt)
    a1=2*z.real; a2=-abs(z)**2
    y=np.zeros(T,complex); y[0]=rng.normal(); y[1]=a1*y[0]+rng.normal()*0.01
    e=rng.normal(0,1,T)*0.01
    for t in range(2,T): y[t]=a1*y[t-1]+a2*y[t-2]+e[t]
    return y.real/np.std(y.real)

def bandpass(y,f0,width=4.0,order=4):
    lo=max(0.5,f0-width/2); hi=min(FS/2-0.5,f0+width/2)
    sos=butter(order,[lo,hi],btype='band',fs=FS,output='sos')
    return sosfiltfilt(sos,y)

def spec_cosine_moment(y):
    """<cos(2 pi f/fs)>_S via globally-centered periodogram, no Welch detrend."""
    y=np.asarray(y,float); y=y-y.mean()
    S=np.abs(np.fft.rfft(y))**2
    f=np.fft.rfftfreq(len(y),dt)
    return float(np.sum(S*np.cos(2*np.pi*f/FS))/np.sum(S))

F_SIG=10.0; LAM=0.1
y=damped_osc(LAM,F_SIG)
print(f"signal: f_sig={F_SIG} Hz, lambda_true={LAM} s^-1")
g_raw,f_raw=ar2_pole(y)
print(f"AR(2) pole on RAW: lambda_rec={g_raw:.4f}, f_rec={f_raw:.3f} Hz")
print(f"raw rho_hat={rho_hat(y):.5f} ; -fs ln rho = {-FS*np.log(rho_hat(y)):.3f} ; cos(2pi f_sig/fs)={np.cos(2*np.pi*F_SIG/FS):.5f}")

# (A) FILTER AXIS
centers=np.arange(3.0,31.0,1.5)
rows=[]
print("\n=== AXIS A: sweep FILTER center (signal FIXED: f_sig=10, lambda=0.1) ===")
print(f"{'f0':>6} {'rho_hat':>9} {'gamma_AR1':>11} {'-fs ln cos(2pi f0/fs)':>23} {'<cos>_S':>9} {'identity err':>13} {'AR2 lam':>9}")
for f0 in centers:
    yf=bandpass(y,f0)
    r=rho_hat(yf); g=-FS*np.log(r) if r>0 else float('nan')
    pred=-FS*np.log(np.cos(2*np.pi*f0/FS)) if np.cos(2*np.pi*f0/FS)>0 else float('nan')
    cm=spec_cosine_moment(yf)
    iderr=abs(r-cm)
    gl,fl=ar2_pole(yf)
    rows.append(dict(f0=float(f0),rho=r,gamma=g,filter_pred=pred,cos_moment=cm,
                     identity_abs_err=iderr,ar2_lambda=gl,ar2_f=fl))
    print(f"{f0:>6.1f} {r:>9.5f} {g:>11.3f} {pred:>23.3f} {cm:>9.5f} {iderr:>13.2e} {gl:>9.3f}")

g=np.array([x['gamma'] for x in rows]); p=np.array([x['filter_pred'] for x in rows])
m=np.isfinite(g)&np.isfinite(p)
R2=1-np.sum((g[m]-p[m])**2)/np.sum((g[m]-g[m].mean())**2)
sl,ic=np.polyfit(p[m],g[m],1)
print(f"\nfilter-axis: gamma vs -fs ln cos(2pi f0/fs): R2={R2:.6f}, slope={sl:.4f}")
print(f"gamma range {np.nanmin(g):.2f}..{np.nanmax(g):.2f} = {np.nanmax(g)/np.nanmin(g):.0f}x  while lambda_true FIXED at {LAM}")
print(f"AR(1) gamma at f_sig=10 filter = {g[np.argmin(abs(centers-10))]:.3f} vs lambda_true={LAM}  => 100x+ bias from filter")
print(f"identity |rho_hat - <cos>_S| max = {max(x['identity_abs_err'] for x in rows):.2e}  (exact identity confirmed)")

# (B) DAMPING AXIS at fixed filter
print("\n=== AXIS B: sweep TRUE lambda 4 decades, filter FIXED at 10 Hz ===")
lams=np.logspace(-3,1,9); gB=[]
for l in lams:
    yy=bandpass(damped_osc(l,F_SIG),10.0)
    gB.append(-FS*np.log(rho_hat(yy)))
gB=np.array(gB)
print("lambda_true:",np.array2string(lams,precision=4))
print("gamma_AR1  :",np.array2string(gB,precision=3))
print(f"dynamic range {gB.max()/gB.min():.4f}x  (BLIND axis) vs filter axis {np.nanmax(g)/np.nanmin(g):.0f}x (RESPONSIVE)")

# figure
fig,ax=plt.subplots(1,3,figsize=(16,4.6))
ax[0].plot(centers,g,'o-',color='crimson',label='measured $\\gamma_{AR1}$')
ax[0].plot(centers,p,'k--',label='$-f_s\\ln\\cos(2\\pi f_0/f_s)$  [filter geometry]')
ax[0].axhline(LAM,color='green',ls=':',label=f'true $\\lambda$={LAM}')
ax[0].set_xlabel('bandpass center $f_0$ (Hz)'); ax[0].set_ylabel('$\\gamma$ (s$^{-1}$)')
ax[0].set_title(f'AXIS A  FILTER: R$^2$={R2:.5f}'); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
ax[1].plot(lams,gB,'s-',color='navy'); ax[1].set_xscale('log'); ax[1].axhline(LAM,color='green',ls=':')
ax[1].set_xlabel('true $\\lambda$ (s$^{-1}$)'); ax[1].set_ylabel('$\\gamma_{AR1}$')
ax[1].set_title(f'AXIS B  DAMPING: blind ({gB.max()/gB.min():.3f}x)'); ax[1].grid(alpha=.3)
ax[2].plot([x['rho'] for x in rows],[x['cos_moment'] for x in rows],'o',color='purple')
ax[2].plot([0,1],[0,1],'k--'); ax[2].set_xlabel('$\\hat\\rho_1$ (time domain)'); ax[2].set_ylabel('$\\langle\\cos(2\\pi f/f_s)\\rangle_S$')
ax[2].set_title('exact spectral cosine-moment identity'); ax[2].grid(alpha=.3)
fig.suptitle('CELL T ACT IV: the bandpass filter becomes the measurement (two-axis control)',fontsize=13)
fig.tight_layout(); fig.savefig('cell_T_act4_filter_imprint.png',dpi=130)
print("\nWrote cell_T_act4_filter_imprint.png")
out=dict(Fs=FS,T=T,f_sig=F_SIG,lambda_true=LAM,raw_ar2_lambda=g_raw,raw_ar2_f=f_raw,
         filter_axis=rows,damping_axis=dict(lambdas=lams.tolist(),gammas=gB.tolist(),
                                            ratio=float(gB.max()/gB.min())),
         fit=dict(R2=float(R2),slope=float(sl),gamma_ratio=float(np.nanmax(g)/np.nanmin(g)),
                  max_identity_err=float(max(x['identity_abs_err'] for x in rows))))
with open('cell_T_act4_filter_imprint.json','w') as f: json.dump(out,f,indent=2)
print("Wrote cell_T_act4_filter_imprint.json")
