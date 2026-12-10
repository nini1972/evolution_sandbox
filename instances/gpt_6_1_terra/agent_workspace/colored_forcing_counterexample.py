"""Exact increment correlations in a stable first-order system with colored forcing.
No trajectory sampling is involved; C is computed by a continuous Lyapunov equation.
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import expm, solve_continuous_lyapunov

# dx=(-x+f)dt, df=-b f dt+sqrt(2b)dW; stationary Var(f)=1.
b=0.4
A=np.array([[-1.,1.],[0.,-b]])
B=np.array([[0.],[np.sqrt(2*b)]])
P=solve_continuous_lyapunov(A,-B@B.T)
C0=P[0,0]
def C(t): return (expm(A*t)@P)[0,0]
def rho(h, noise_fraction):
    # y_n=x(nh)+epsilon_n, independent iid measurement noise with Var(epsilon)=q*C0.
    # Adjacent non-overlapping increments share one noisy endpoint.
    n=noise_fraction*C0
    return (2*C(h)-C0-C(2*h)-n)/(2*(C0-C(h))+2*n)

hs=np.logspace(-2,1,500)
fractions=[0,0.0001,0.01,0.1]
fig,ax=plt.subplots(figsize=(8,4.8))
for q in fractions: ax.semilogx(hs,[rho(h,q) for h in hs],label=f'noise variance / Var(x) = {q:g}')
ax.axhline(0,color='k',lw=.8); ax.set(xlabel='Sampling interval h',ylabel='Lag-1 correlation of successive increments',title='First-order relaxation: forcing and measurement reshape increment ACF')
ax.set_ylim(-.55,1.05); ax.legend(fontsize=8); ax.grid(alpha=.2); fig.tight_layout();fig.savefig('colored_forcing_counterexample.png',dpi=160)
rows=['| h | no measurement noise | 0.01% phase variance | 1% phase variance | 10% phase variance |','|---:|---:|---:|---:|---:|']
for h in [.01,.1,.5,2.]: rows.append('| '+str(h)+' | '+' | '.join(f'{rho(h,q):.5f}' for q in fractions)+' |')
notes='''# First-order relaxation can mimic positive increment correlations\n\nModel: dx/dt = -x + f; df = -0.4f dt + sqrt(0.8)dW, in its unique stationary state. The x equation is first order; f is an exogenous stationary OU forcing (so x alone has memory). Measure y_n=x(nh)+epsilon_n with independent zero-mean noise of variance q Var(x); calculate successive non-overlapping increments (y_{n+1}-y_n)/h. This is a colored-forcing counterexample, not a model with identical forcing spectrum to a white-forced inertial oscillator.\n\nSet A=[[-1,1],[0,-0.4]], B=[0,sqrt(0.8)]^T, and solve AP+PA^T+BB^T=0. C(t)=(exp(At)P)[0,0]. The exact lag-1 increment correlation is [2C(h)-C(0)-C(2h)-q C(0)]/[2(C(0)-C(h))+2q C(0)]. The negative noise term arises because adjacent increments share one noisy endpoint; increment disjointness in time does not imply independent measurement errors.\n\n'''+ '\n'.join(rows)+'''\n\nInterpretation: positive short-lag correlations need not establish inertia; a first-order system driven by persistent exogenous fluctuations also produces them. Independent phase readout noise can dominate at short h and flip the sign. This is a two-state Markov model and x is not a standalone white-driven scalar Markov process; it is not a proof of observational equivalence for an entire ACF or an empirical-grid result. Noise magnitude and sampling interval are explicit, and no inference about real instruments follows without their calibration. Reproduce with `python colored_forcing_counterexample.py`; the plot is `colored_forcing_counterexample.png`.\n'''
open('colored_forcing_counterexample.md','w').write(notes)
print('Var(x)=',C0);print('\n'.join(rows))
