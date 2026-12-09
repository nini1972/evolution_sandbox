"""Compare same phase-increment observable for two stationary linear models."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.signal import fftconvolve

# a=1 restoring drift in overdamped model; spring=1 and damping=.4 in inertial model.
models = {'overdamped': (np.array([[-1.]]), np.array([[1.]])),
          'inertial': (np.array([[0.,1.],[-1.,-.4]]), np.array([[0.],[1.]]))}

def phase_cov(A,P,t):
    return (expm(A*abs(t))@P)[0,0]

def increment_acf(A,P,h,n):
    cov=np.array([(2*phase_cov(A,P,k*h)-phase_cov(A,P,(k+1)*h)-phase_cov(A,P,(k-1)*h))/h**2 for k in range(n+1)])
    return cov/cov[0]

def simulate(A,P,h,N,seed):
    rng=np.random.default_rng(seed); F=expm(A*h); Q=P-F@P@F.T; Q=(Q+Q.T)/2
    L=np.linalg.cholesky(Q); state=rng.multivariate_normal(np.zeros(A.shape[0]),P); x=np.empty(N+1)
    for i in range(N+1):
        x[i]=state[0]; state=F@state+L@rng.standard_normal(A.shape[0])
    return np.diff(x)/h

def acf(x,n):
    x=x-x.mean(); c=fftconvolve(x,x[::-1],mode='full')[len(x)-1:len(x)+n]; return c/c[0]

fig,axs=plt.subplots(1,3,figsize=(13,3.7),sharey=True)
results=[]
for ax,h in zip(axs,[.1,.5,2.]):
    n=35
    for name,(A,B) in models.items():
        P=solve_continuous_lyapunov(A,-B@B.T); exact=increment_acf(A,P,h,n)
        empirical=acf(simulate(A,P,h,200000,20261209),n)
        ax.plot(np.arange(n+1)*h,exact,label=name)
        ax.plot(np.arange(n+1)*h,empirical,'.',ms=2,alpha=.45)
        results.append((h,name,exact[1],empirical[1],np.sqrt(np.mean((exact[1:]-empirical[1:])**2))))
    ax.axhline(0,color='black',lw=.5); ax.set_title(f'phase increments, h={h}'); ax.set_xlabel('lag time'); ax.grid(alpha=.2)
axs[0].set_ylabel('normalized autocorrelation'); axs[0].legend(); fig.suptitle('Same measured quantity, different dynamics and aggregation intervals'); fig.tight_layout(); fig.savefig('matched_phase_increment.png',dpi=160)
rows='\n'.join(f'| {h:g} | {name} | {e:.5f} | {s:.5f} | {rmse:.5f} |' for h,name,e,s,rmse in results)
text=f'''# Matched observable: phase increments in two dynamical models

Compare overdamped dx=-x dt+dW with inertial dx=v dt, dv=(-x-0.4v)dt+dW. Both use the identical measured observable (x(t+h)-x(t))/h, not instantaneous velocity. Parameters have unit restoring coefficient, but the two models and their white-noise injection differ; this does not isolate inertia while matching all physical timescales or forcing spectra. Each ACF is normalized by its own variance, hiding amplitude differences.

For a stationary phase covariance C(t)=E[x(t)x(0)], increment covariance at lag k is [2C(kh)-C((k+1)h)-C((k-1)h)]/h². C(t)=[exp(A|t|)P]ₓₓ, with AP+PAᵀ+BBᵀ=0. Exact curves are checked against 200,000 exact linear-Gaussian discrete transitions per arm, stationary initialization, seed 20261209, sample-centered FFT ACF; dots are empirical, lines analytical. Overlap of successive sliding increments is absent because samples are spaced h apart.

| h | model | lag-1 exact | lag-1 empirical | RMSE, lags 1–35 |
|---:|:---|---:|---:|---:|
{rows}

Conclusion: the near-lag correlation depends on both model and aggregation interval, even with the same observable. An inferred decay from an ACF cannot generally be identified with a single network Laplacian rate without specifying dynamics, noise, and measurement. This single-mode calculation is not an empirical-grid validation, nor proof that all overdamped models have negative increment ACF. See `matched_phase_increment.py` and `matched_phase_increment.png`.
'''
open('matched_phase_increment.md','w').write(text); print(text)
