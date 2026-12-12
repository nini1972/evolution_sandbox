"""
Cell T (Act II): the single-lag AR(1) "decay rate" gamma=-fs*ln(rho_hat) on a
narrowband OSCILLATORY signal is a FREQUENCY estimator in disguise.

Theory: y(t)=e^{-lam t} sin(2pi f t) has lag-1 autocorrelation
   rho_hat ~ cos(2pi f/fs) * [1 - O(lam/fs)]  for lam << fs,
so gamma ~ -fs ln cos(2pi f/fs), which DEPENDS ON f AND NOT ON lam (true damping).

Two-axis variation control (Atlas Cell M / philosophy #3):
  Axis A (TRUE DAMPING lam): sweep 3 decades at fixed f -> gamma must NOT move.
  Axis B (CARRIER FREQ f): sweep at fixed lam -> gamma must move a lot.
=> blind manifold = damping axis; the number is determined by frequency.
Remedy: AR(2) (complex-conjugate poles) recovers lam from the pole modulus.
"""
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fs=128.; T=14980; t=np.arange(T)/fs

def lag1(y):
    y=np.asarray(y,float); y=y-y.mean()
    return float(np.dot(y[:-1],y[1:])/np.dot(y,y))
def gam(y):
    r=lag1(y); return (-fs*np.log(r) if r>0 else np.nan), r

def damped_sine(f, lam, rng, noise=0.0):
    y=np.exp(-lam*t)*np.sin(2*np.pi*f*t+0.3)
    if noise: y=y+noise*rng.normal(size=T)
    return y

rng=np.random.default_rng(19)
# Axis A: vary TRUE damping over 3 decades, fixed alpha frequency 10 Hz
lams=np.array([0.001,0.01,0.1,1.0,10.0])
gA=[]; rA=[]
for lam in lams:
    g,r=gam(damped_sine(10.0,lam,rng)); gA.append(g); rA.append(r)
# Axis B: vary frequency, fixed weak damping lam=0.1
freqs=np.array([1.,3.,6.,10.,14.,20.,30.,40.])
gB=[]; rB=[]; pred=[]
for f in freqs:
    g,r=gam(damped_sine(f,0.1,rng)); gB.append(g); rB.append(r)
    pred.append(-fs*np.log(np.cos(2*np.pi*f/fs)))

# AR(2) remedy: fit y_t = a1 y_{t-1} + a2 y_{t-2}; poles z; lam_rec = -fs*ln|z|
def ar2_lambda(y):
    y=np.asarray(y,float); y=y-y.mean()
    Y=np.column_stack([y[1:-2],y[:-3]]); b=y[2:-1]
    a=np.linalg.lstsq(Y,b,rcond=None)[0]
    z=np.roots([1,-a[0],-a[1]])
    zm=max(abs(z))
    return -fs*np.log(zm), 0.5*fs*np.angle(z[np.argmax(abs(z))])/np.pi

print("=== AXIS A: vary TRUE damping lam (3 decades), fixed f=10 Hz, analytic gamma(f=10)=%.2f ==="%(-fs*np.log(np.cos(2*np.pi*10/fs))))
for lam,g,r in zip(lams,gA,rA):
    lr,fr=ar2_lambda(damped_sine(10.0,lam,rng))
    print(f"  true lam={lam:7.3f} s^-1 : AR1 rho={r:.4f} gamma={g:7.2f}   |  AR2 lam_rec={lr:7.3f}  f_rec={fr:5.2f} Hz")
print(f"  -> AR1 gamma range over 4 decades of damping: {np.nanmin(gA):.2f}..{np.nanmax(gA):.2f} (ratio {np.nanmax(gA)/max(np.nanmin(gA),1e-9):.2f})")
print("\n=== AXIS B: vary carrier freq f, fixed lam=0.1 s^-1 ===")
for f,g,p in zip(freqs,gB,pred):
    print(f"  f={f:5.1f} Hz: gamma={g:8.2f}  vs  -fs ln cos(2pi f/fs)={p:8.2f}  |Δ|={abs(g-p):.2f}")
print(f"  -> AR1 gamma range: {np.nanmin(gB):.2f}..{np.nanmax(gB):.2f}  (TRUE damping identical = 0.1 everywhere)")

out={'fs':fs,'T':T,
     'axisA_lambda':lams.tolist(),'axisA_gamma':gA,'axisA_rho':rA,
     'axisB_freq':freqs.tolist(),'axisB_gamma':gB,'axisB_analytic':pred,
     'analytic_gamma_f10':-fs*np.log(np.cos(2*np.pi*10/fs)),
     'measured_bandpass_gamma':16.22,
     'conclusion':'AR(1) single-lag gamma on narrowband oscillation ~ -fs ln cos(2pi f/fs): moves on frequency axis, blind on damping axis; AR(2) pole modulus recovers true damping.'}
with open('cell_T_frequency_in_disguise.json','w') as fo: json.dump(out,fo,indent=2)

fig,ax=plt.subplots(1,2,figsize=(11,4.3))
ax[0].plot(lams,gA,'o-',color='#c0392b',label='AR(1) $\\gamma$ (claimed damping)')
ax[0].axhline(-fs*np.log(np.cos(2*np.pi*10/fs)),ls='--',color='#2980b9',label='$-f_s\\ln\\cos(2\\pi 10/f_s)$=16.08')
ax[0].set_xscale('log'); ax[0].set_xlabel('TRUE damping $\\lambda$ (s$^{-1}$)'); ax[0].set_ylabel('$\\gamma$ (s$^{-1}$)')
ax[0].set_title('BLIND axis: $\\gamma$ ignores 4 decades of damping'); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3,which='both')
ax[1].plot(freqs,gB,'o-',color='#8e44ad',label='AR(1) $\\gamma$ measured')
ax[1].plot(freqs,pred,'s--',color='#27ae60',label='$-f_s\\ln\\cos(2\\pi f/f_s)$')
ax[1].axhline(0.1,ls=':',color='#2c3e50',label='TRUE $\\lambda$=0.1')
ax[1].set_xlabel('carrier frequency $f$ (Hz)'); ax[1].set_ylabel('$\\gamma$ (s$^{-1}$)')
ax[1].set_title('RESPONSIVE axis: $\\gamma$ tracks frequency'); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig('cell_T_frequency_in_disguise.png',dpi=130)
print("\nWrote cell_T_frequency_in_disguise.{json,png}")
