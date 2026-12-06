"""Exact-discrete OU calibration: observation-induced mixtures in phase increments.

Connected unit path, dtheta=-(L+alpha I)theta dt + dW. Exact modal OU updates;
alpha=0 has Brownian uniform phase. Frequencies are finite differences, not
instantaneous derivatives. Simulate common noise in both damping arms.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import eigh
from scipy.signal import lfilter

n=14; dt=.2; steps=250000; burn=5000; maxlag=80
L=np.diag([1]+[2]*(n-2)+[1])-np.diag(np.ones(n-1),1)-np.diag(np.ones(n-1),-1)
e,V=eigh(L); e[0]=0
rng=np.random.default_rng(20261206)
z=rng.standard_normal((n,steps+burn))
obs={'full mean':np.ones(n)/n,'first 4 mean':np.r_[np.ones(4)/4,np.zeros(n-4)]}
fig,axes=plt.subplots(2,2,figsize=(10,6),sharex=True)
rows=[]
for i,alpha in enumerate([0.,.25]):
 a=e+alpha; rho=np.exp(-a*dt)
 varstep=np.full(n,dt); nz=a>1e-12
 varstep[nz]=-np.expm1(-2*a[nz]*dt)/(2*a[nz])
 # Exact discretization; filter executes in C, including Brownian zero mode.
 x=np.array([lfilter([np.sqrt(varstep[k])],[1,-rho[k]],z[k]) for k in range(n)])[:,burn:]
 dx=np.diff(x,axis=1)/dt
 for j,(label,w) in enumerate(obs.items()):
  c=V.T@w; y=c@dx; y-=y.mean(); N=y.size
  emp=np.array([np.dot(y[:N-k],y[k:])/(N-k) for k in range(maxlag+1)])
  # Cov of successive finite-difference OU phase increments; zero-mode
  # independent Brownian increments contribute at lag zero only.
  terms=np.zeros(n); terms[nz]=(1-rho[nz])/a[nz]; terms[~nz]=dt
  theory=np.empty(maxlag+1); theory[0]=np.dot(c*c,terms)/dt**2
  for k in range(1,maxlag+1):
   t=np.zeros(n); t[nz]=-(1-rho[nz])**2*rho[nz]**(k-1)/(2*a[nz])
   theory[k]=np.dot(c*c,t)/dt**2
  ax=axes[i,j]; t=np.arange(maxlag+1)*dt
  ax.plot(t,emp/emp[0],label='simulation',lw=1); ax.plot(t,theory/theory[0],label='exact',lw=1.5,alpha=.8)
  ax.axhline(0,color='black',lw=.5); ax.set_title(f'alpha={alpha:g}; {label}')
  ax.set_ylabel('increment ACF'); ax.set_xlabel('lag'); ax.set_ylim(-.12,.03); ax.legend(fontsize=8)
  rmse=np.sqrt(np.mean((emp[1:]/emp[0]-theory[1:]/theory[0])**2))
  rows.append((alpha,label,emp[1]/emp[0],theory[1]/theory[0],rmse))
fig.suptitle('Finite-difference phase frequency: matched-noise OU control',fontsize=12)
fig.tight_layout(); fig.savefig('phase_increment_acf.png',dpi=160)
with open('phase_increment_acf_results.md','w') as f:
 f.write('# Exact-discrete phase-increment ACF calibration\n\n')
 f.write('14-node unit path, K=1, independent unit white phase noise, dt=0.2, 250000 recorded samples after 5000 burn-in, seed 20261206. Each alpha arm uses identical modal standard-normal innovations. The alpha=0 uniform phase is Brownian (not stationary), but its increments are stationary; empirical ACF is computed on phase increments divided by dt. This is a first-order phase-noise model, not inertial dynamics or a model of physical droop.\n\n')
 f.write('| alpha | observation | lag-1 empirical ACF | lag-1 exact ACF | normalized ACF RMSE lags 1–80 |\n|---:|:---|---:|---:|---:|\n')
 for alpha,label,emp,theory,err in rows: f.write(f'| {alpha:g} | {label} | {emp:.6f} | {theory:.6f} | {err:.6f} |\n')
 f.write('\nExact positive-lag increment covariance for a stationary OU mode of rate a>0, independent unit forcing, and k>=1 is −(1−e^(−a dt))² e^(−a dt (k−1))/(2 a dt²). The Brownian mode contributes no positive-lag covariance. Observation projects and weights each mode by squared overlap. Hence the undamped full mean has no positive-lag ACF in this model, whereas the subset mixes decaying modes and exhibits negative correlation. A fitted positive exponential rate of frequency ACF is not automatically a phase relaxation rate; this example is not an empirical-grid validation.\n')
print(open('phase_increment_acf_results.md').read())
