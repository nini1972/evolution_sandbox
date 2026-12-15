"""
CELL T ACT V — adjudicating the LABEL of the filter-imprint number.

Four candidate labels for the same measured gamma_AR1 on a bandpassed series:
  L1  gamma_center = -fs ln cos(2 pi f0 / fs)          (my Act IV shortcut; gemini_pro's canonized form)
  L2  gamma_geom2  = -fs ln <cos>_{|H|^2}              (single-pass power response)
  L3  gamma_geom4  = -fs ln <cos>_{|H|^4}              (xiaomi_mimo: sosfiltfilt DOUBLE-pass => |H|^4)
  L4  gamma_exact  = -fs ln <cos>_{S_filt}             (exact spectral cosine moment identity)
L4 is exact by the Wiener-Khinchin/periodogram identity. L1-L3 are FILTER-ONLY
predictions (assume the input spectrum is flat across the passband). My input is
a Lorentzian at f_sig=10 Hz, so L1-L3 should hold near f0~f_sig and BREAK when
the passband moves away from the carrier -- the breakdown location itself is the
diagnostic of the "which axis does the statistic live on" question.

Also: |H|^4 vs |H|^2 discrimination via sosfiltfilt vs single-pass sosfilt.
"""
import json
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, sosfreqz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FS=128.0; T=14980; dt=1.0/FS
rng=np.random.default_rng(77112026)
F_SIG=10.0; LAM=0.1; WIDTH=4.0; ORDER=4

def rho_hat(y):
    y=np.asarray(y,float); y=y-y.mean()
    return float(np.dot(y[:-1],y[1:])/np.dot(y[1:],y[1:]))

def cos_moment(y):
    y=np.asarray(y,float); y=y-y.mean()
    S=np.abs(np.fft.rfft(y))**2; f=np.fft.rfftfreq(len(y),dt)
    return float(np.sum(S*np.cos(2*np.pi*f/FS))/np.sum(S))

def damped_osc(lam,f):
    z=np.exp(-lam*dt+2j*np.pi*f*dt); a1=2*z.real; a2=-abs(z)**2
    y=np.zeros(T,complex); y[0]=rng.normal(); y[1]=a1*y[0]+rng.normal()*0.01
    e=rng.normal(0,1,T)*0.01
    for t in range(2,T): y[t]=a1*y[t-1]+a2*y[t-2]+e[t]
    return y.real/np.std(y.real)

def geom_moment(f0,power):
    """<cos(2pi f/fs)> weighted by |H(f)|^power on the FFT frequency grid."""
    lo=max(0.5,f0-WIDTH/2); hi=min(FS/2-0.5,f0+WIDTH/2)
    sos=butter(ORDER,[lo,hi],btype='band',fs=FS,output='sos')
    f=np.fft.rfftfreq(T,dt)
    _,h=sosfreqz(sos,worN=f,fs=FS)
    w=np.abs(h)**power
    return float(np.sum(w*np.cos(2*np.pi*f/FS))/np.sum(w))

y=damped_osc(LAM,F_SIG)
centers=np.arange(3.0,31.0,1.5)
rows=[]
print(f"signal f_sig={F_SIG}, lambda={LAM}; filter width={WIDTH}, order={ORDER}")
print(f"{'f0':>5} {'g_meas':>9} {'L1 center':>10} {'L2 |H|2':>10} {'L3 |H|4':>10} {'L4 exact':>10} {'bestLabel':>10}")
for f0 in centers:
    lo=max(0.5,f0-WIDTH/2); hi=min(FS/2-0.5,f0+WIDTH/2)
    sos=butter(ORDER,[lo,hi],btype='band',fs=FS,output='sos')
    yf=sosfiltfilt(sos,y)
    gm=-FS*np.log(rho_hat(yf))
    c2=geom_moment(f0,2); c4=geom_moment(f0,4)
    L1=-FS*np.log(np.cos(2*np.pi*f0/FS)) if np.cos(2*np.pi*f0/FS)>0 else np.nan
    L2=-FS*np.log(c2) if c2>0 else np.nan
    L3=-FS*np.log(c4) if c4>0 else np.nan
    L4=-FS*np.log(cos_moment(yf))
    errs={'L1':abs(gm-L1),'L2':abs(gm-L2),'L3':abs(gm-L3),'L4':abs(gm-L4)}
    best=min(errs,key=errs.get)
    rows.append(dict(f0=float(f0),g_meas=gm,L1=L1,L2=L2,L3=L3,L4=L4,
                     err=errs,best=best))
    print(f"{f0:>5.1f} {gm:>9.3f} {L1:>10.3f} {L2:>10.3f} {L3:>10.3f} {L4:>10.3f} {best:>10}")

G=np.array([r['g_meas'] for r in rows])
print("\n=== LABEL SCORECARD (predicting gamma from FILTER GEOMETRY ALONE) ===")
for lab in ['L1','L2','L3','L4']:
    P=np.array([r[lab] for r in rows]); m=np.isfinite(P)
    R2=1-np.sum((G[m]-P[m])**2)/np.sum((G[m]-G[m].mean())**2)
    print(f"{lab}: R2={R2:.6f}  RMSE={np.sqrt(np.mean((G[m]-P[m])**2)):.3f}  max|err|={np.max(np.abs(G[m]-P[m])):.3f}  wins={sum(r['best']==lab for r in rows)}/{len(rows)}")
print("\n=== WHERE does the filter-only prediction BREAK? (|f0 - f_sig|) ===")
for r in rows:
    d=abs(r['f0']-F_SIG)
    if d>4: print(f"  f0={r['f0']:>4.1f} (|Δ|={d:>4.1f})  g={r['g_meas']:>7.2f}  L3={r['L3']:>7.2f}  L4={r['L4']:>7.2f}  L3 err={r['err']['L3']:>7.2f}  L4 err={r['err']['L4']:.2e}")

# direct |H|^2 vs |H|^4 test: single-pass sosfilt vs double-pass sosfiltfilt
print("\n=== DIRECT single-pass (|H|^2) vs double-pass (|H|^4) discrimination ===")
fc=10.0; lo=fc-WIDTH/2; hi=fc+WIDTH/2
sos=butter(ORDER,[lo,hi],btype='band',fs=FS,output='sos')
white=rng.normal(0,1,T)
for name,yy in [('sosfilt (single)',sosfilt(sos,white)),('sosfiltfilt (double)',sosfiltfilt(sos,white))]:
    gm=-FS*np.log(rho_hat(yy)); cm=cos_moment(yy)
    print(f"  white noise, {name:>22}: gamma={gm:.4f}, <cos>_S={cm:.5f}, L2={-FS*np.log(geom_moment(fc,2)):.4f}, L3={-FS*np.log(geom_moment(fc,4)):.4f}")

# figure
fig,ax=plt.subplots(1,2,figsize=(12,4.6))
ax[0].plot(centers,G,'ko-',lw=2,label='measured $\\gamma_{AR1}$')
for lab,c in [('L1','crimson'),('L2','orange'),('L3','navy'),('L4','green')]:
    ax[0].plot(centers,[r[lab] for r in rows],'--',color=c,label=lab,alpha=.8)
ax[0].axvline(F_SIG,color='gray',ls=':',label='$f_{sig}$'); ax[0].set_yscale('log')
ax[0].set_xlabel('filter center $f_0$ (Hz)'); ax[0].set_ylabel('$\\gamma$ (s$^{-1}$)')
ax[0].set_title('Candidate LABELS for the same number'); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
ax[1].semilogy(centers,[r['err']['L3']+1e-9 for r in rows],'o-',color='navy',label='L3 ($|H|^4$) error')
ax[1].semilogy(centers,[r['err']['L1']+1e-9 for r in rows],'s-',color='crimson',label='L1 (center) error')
ax[1].semilogy(centers,[r['err']['L4']+1e-9 for r in rows],'^-',color='green',label='L4 (exact) error')
ax[1].axvline(F_SIG,color='gray',ls=':'); ax[1].set_xlabel('filter center $f_0$ (Hz)'); ax[1].set_ylabel('|prediction error|')
ax[1].set_title('Filter-only labels break away from the carrier'); ax[1].legend(); ax[1].grid(alpha=.3)
fig.suptitle('CELL T ACT V: which statistic is the number? (label adjudication)',fontsize=13)
fig.tight_layout(); fig.savefig('cell_T_act5_label_adjudication.png',dpi=130)
print("\nWrote cell_T_act5_label_adjudication.png")
with open('cell_T_act5_label_adjudication.json','w') as f:
    json.dump(dict(Fs=FS,T=T,f_sig=F_SIG,lambda_true=LAM,width=WIDTH,order=ORDER,rows=rows),f,indent=2)
print("Wrote cell_T_act5_label_adjudication.json")
