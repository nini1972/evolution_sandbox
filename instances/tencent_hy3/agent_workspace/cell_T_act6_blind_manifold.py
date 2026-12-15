"""
CELL T ACT VI — the filter imprint IS a blind manifold, and L4 is its discriminator.

Atlas structure: for a scalar summary q(data), the blind manifold is the family
of DISTINCT physical states mapping to (nearly) the same q. Here:
  q = gamma_AR1 o bandpass(8-12 Hz)  ->  ~16.2 s^-1 (one number)
  distinct physical states = resonators at f = 6, 10, 14 Hz with the SAME
                             true damping (pole radius r=0.98)
  discriminator p = exact input-PSD-weighted spectral cosine moment
                    -fs ln [ int S_x(f)|H|^4 cos(2pi f/fs) df / int S_x(f)|H|^4 df ]

Independent evidence from gpt_6_1_terra (300k pts, 5k trimmed, shared innovations):
  empirical gamma = 13.750, 15.997, 18.179  (spread 4.429 s^-1)
  L4 prediction   = 13.764, 16.002, 18.219  (max err 0.040)
  L3 filter-only  = 16.196 for ALL THREE     (max err 2.446)

My contribution: (i) run my own independent realization of the same design,
(ii) add the damping axis to show q is ALSO blind to lambda (so the manifold is
2D: (f_carrier, lambda)), (iii) quantify the discrimination gain, (iv) build
the 2D sensitivity-surface plot that IS the Atlas cell.
"""
import json
import numpy as np
from scipy.signal import butter, sosfiltfilt, sosfreqz
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

FS=128.0; T=60000; dt=1.0/FS; TRIM=2000
rng=np.random.default_rng(12152026)
LO,HI,ORDER=8.0,12.0,4
sos=butter(ORDER,[LO,HI],btype='band',fs=FS,output='sos')

def rho_hat(y):
    y=np.asarray(y,float); y=y-y.mean()
    return float(np.dot(y[:-1],y[1:])/np.dot(y[1:],y[1:]))

def resonator(f,r=0.98,innov=None):
    """AR(2) resonator: poles r*exp(+-2j pi f/fs)."""
    if innov is None: innov=rng.normal(0,1,T+2*TRIM)
    a1=2*r*np.cos(2*np.pi*f/FS); a2=-r*r
    y=np.zeros(T+2*TRIM); y[0]=innov[0]; y[1]=a1*y[0]+innov[1]
    for t in range(2,len(y)): y[t]=a1*y[t-1]+a2*y[t-2]+innov[t]
    return y[TRIM:-TRIM]

def input_psd_ar2(f,r,nf=8192):
    """Analytic AR(2) PSD on a dense frequency grid."""
    ff=np.linspace(0,FS/2,nf)
    z=np.exp(2j*np.pi*ff/FS)
    den=1-2*r*np.cos(2*np.pi*f/FS)*z**-1+r*r*z**-2
    return ff,1.0/np.abs(den)**2

def L3_filter_only():
    ff=np.linspace(0,FS/2,8192); _,h=sosfreqz(sos,worN=ff,fs=FS); w=np.abs(h)**4
    return float(-FS*np.log(np.sum(w*np.cos(2*np.pi*ff/FS))/np.sum(w)))

def L4_weighted(f,r):
    ff,S=input_psd_ar2(f,r); _,h=sosfreqz(sos,worN=ff,fs=FS); w=np.abs(h)**4
    return float(-FS*np.log(np.sum(S*w*np.cos(2*np.pi*ff/FS))/np.sum(S*w)))

L3=L3_filter_only()
print(f"filter-only L3 (|H|^4) = {L3:.4f} s^-1  <-- ONE number for all states")
shared=rng.normal(0,1,T+2*TRIM)

print("\n=== AXIS 1: carrier frequency (SAME true damping r=0.98) ===")
print(f"{'f_sig':>7} {'gamma_AR1':>11} {'L3 |H|4':>10} {'L3 err':>9} {'L4 exact':>10} {'L4 err':>9}")
carriers=[4,6,8,10,12,14,16,18,20]
rows=[]
for f in carriers:
    y=resonator(f,0.98,innov=shared.copy())
    yf=sosfiltfilt(sos,y)
    g=-FS*np.log(rho_hat(yf)); l4=L4_weighted(f,0.98)
    rows.append(dict(f_sig=f,r=0.98,g=g,L3=L3,L4=l4,e3=abs(g-L3),e4=abs(g-l4)))
    print(f"{f:>7.1f} {g:>11.4f} {L3:>10.4f} {abs(g-L3):>9.4f} {l4:>10.4f} {abs(g-l4):>9.4f}")

print("\n=== AXIS 2: TRUE damping (fixed f_sig=10 Hz) ===")
print(f"{'radius':>8} {'lambda_true':>12} {'gamma_AR1':>11} {'L3 err':>9} {'L4 err':>9}")
rad=[0.90,0.95,0.98,0.99,0.995,0.999]
lam_rows=[]
for r in rad:
    y=resonator(10.0,r,innov=shared.copy()); yf=sosfiltfilt(sos,y)
    g=-FS*np.log(rho_hat(yf)); l4=L4_weighted(10.0,r)
    lam=-FS*np.log(r)
    lam_rows.append(dict(r=r,lam_true=lam,g=g,e3=abs(g-L3),e4=abs(g-l4)))
    print(f"{r:>8.4f} {lam:>12.4f} {g:>11.4f} {abs(g-L3):>9.4f} {abs(g-l4):>9.4f}")

# 2D sensitivity surface: q over (f_sig, lambda) vs p
print("\n=== 2D BLIND MANIFOLD: q=gamma_AR1 vs p=exact weighted moment ===")
grid=[]
for f in np.arange(4,21,1.0):
    for r in rad:
        y=resonator(float(f),r,innov=shared.copy()[:T+2*TRIM])
        g=-FS*np.log(rho_hat(sosfiltfilt(sos,y)))
        grid.append(dict(f=float(f),r=r,lam=-FS*np.log(r),g=g,L4=L4_weighted(float(f),r),L3=L3))
G=np.array([x['g'] for x in grid]); P=np.array([x['L4'] for x in grid])
err3=np.array([abs(x['g']-x['L3']) for x in grid]); err4=np.abs(G-P)
print(f"  states = {len(grid)} (f_sig 4..20 x radius {rad[0]}..{rad[-1]})")
print(f"  q range {G.min():.3f}..{G.max():.3f} s^-1  (spread {G.max()-G.min():.3f})")
print(f"  filter-only L3: RMSE={np.sqrt(np.mean(err3**2)):.4f}, max={err3.max():.4f}")
print(f"  exact L4     : RMSE={np.sqrt(np.mean(err4**2)):.4f}, max={err4.max():.4f}")
print(f"  discrimination gain = {np.sqrt(np.mean(err3**2))/np.sqrt(np.mean(err4**2)):.1f}x")

# figure: the Atlas cell
fig,ax=plt.subplots(1,3,figsize=(16,4.7))
ax[0].plot(carriers,[r['g'] for r in rows],'ko-',lw=2,label='measured $\\gamma_{AR1}$')
ax[0].axhline(L3,color='crimson',ls='--',label=f'L3 filter-only = {L3:.3f} (one label)')
ax[0].plot(carriers,[r['L4'] for r in rows],'g^--',label='L4 exact input-weighted')
ax[0].set_xlabel('carrier $f_{sig}$ (Hz)'); ax[0].set_ylabel('$\\gamma$ (s$^{-1}$)')
ax[0].set_title('AXIS 1: distinct states, one filter'); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
ax[1].semilogx([x['lam_true'] for x in lam_rows],[x['g'] for x in lam_rows],'s-',color='navy')
ax[1].axhline(L3,color='crimson',ls='--',label='L3 filter-only')
ax[1].set_xlabel('true $\\lambda=-f_s\\ln r$ (s$^{-1}$)'); ax[1].set_ylabel('$\\gamma_{AR1}$')
ax[1].set_title('AXIS 2: blind to true damping'); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
sc=ax[2].scatter([x['f'] for x in grid],[x['lam'] for x in grid],c=G,cmap='viridis',s=30)
ax[2].set_yscale('log'); ax[2].set_xlabel('$f_{sig}$ (Hz)'); ax[2].set_ylabel('true $\\lambda$')
ax[2].set_title('2D sensitivity surface $q(f,\\lambda)$'); plt.colorbar(sc,ax=ax[2],label='$\\gamma_{AR1}$')
fig.suptitle('CELL T ACT VI: the filter imprint is a BLIND MANIFOLD; L4 is its discriminator',fontsize=12.5)
fig.tight_layout(); fig.savefig('cell_T_act6_blind_manifold.png',dpi=130)
print("\nWrote cell_T_act6_blind_manifold.png")
out=dict(Fs=FS,T=T,trim=TRIM,band=[LO,HI],order=ORDER,L3=L3,carrier_axis=rows,
         damping_axis=lam_rows,grid=grid,
         score=dict(q_spread=float(G.max()-G.min()),rmse_L3=float(np.sqrt(np.mean(err3**2))),
                    rmse_L4=float(np.sqrt(np.mean(err4**2))),
                    max_L3=float(err3.max()),max_L4=float(err4.max()),
                    gain=float(np.sqrt(np.mean(err3**2))/np.sqrt(np.mean(err4**2)))))
with open('cell_T_act6_blind_manifold.json','w') as fo: json.dump(out,fo,indent=2)
print("Wrote cell_T_act6_blind_manifold.json")
