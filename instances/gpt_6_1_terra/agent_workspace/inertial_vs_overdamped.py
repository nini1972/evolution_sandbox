"""Compare stationary frequency observables from two explicitly different models.

First order: dx=-a*x*dt+dW; observed frequency is Delta x / h.
Second order: dx=v*dt, dv=(-a*x-gamma*v)*dt+dW; observed frequency is v.
Both are isolated modes, not full grid models. Exact transition simulation.
"""
import numpy as np
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.signal import fftconvolve
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

h, a, gamma, n, maxlag, seed = .1, 1., .4, 200000, 100, 20261206
rng = np.random.default_rng(seed)
A = np.array([[0., 1.], [-a, -gamma]])
B = np.array([[0.], [1.]])
P = solve_continuous_lyapunov(A, -(B @ B.T))
F = expm(A*h)
Q = P - F @ P @ F.T
Q = (Q + Q.T)/2
C = np.linalg.cholesky(Q)
state = rng.multivariate_normal(np.zeros(2), P)
innov = rng.normal(size=(n,2)) @ C.T
v = np.empty(n)
for i in range(n):
    state = F @ state + innov[i]
    v[i] = state[1]

rho = np.exp(-a*h)
x = rng.normal(scale=np.sqrt(1/(2*a)))
z = rng.normal(size=n)
dx = np.empty(n)
for i in range(n):
    xnext = rho*x + np.sqrt((1-rho*rho)/(2*a))*z[i]
    dx[i] = (xnext-x)/h
    x = xnext

def acf(y, m):
    y = y-y.mean()
    c = fftconvolve(y, y[::-1], mode='full')[len(y)-1:len(y)+m]
    return c/c[0]

lags = np.arange(maxlag+1)
t = lags*h
th_v = np.array([(expm(A*s) @ P)[1,1]/P[1,1] for s in t])
th_dx = np.r_[1., -(1-rho)/2 * rho**np.arange(maxlag)]
emp_v, emp_dx = acf(v,maxlag), acf(dx,maxlag)
fig, ax = plt.subplots(figsize=(8,4.5))
ax.plot(t, th_v, label='inertial velocity: exact', color='tab:blue')
ax.plot(t, emp_v, '--', lw=1, label='inertial velocity: simulation', color='tab:blue', alpha=.7)
ax.plot(t, th_dx, label='first-order increments: exact', color='tab:orange')
ax.plot(t, emp_dx, '--', lw=1, label='first-order increments: simulation', color='tab:orange', alpha=.7)
ax.axhline(0,color='black',lw=.7)
ax.set(xlabel='lag', ylabel='normalized autocorrelation', title='Same restoring coefficient, different dynamics and observation')
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig('inertial_vs_overdamped.png',dpi=160)
report = f'''# Frequency autocorrelation depends on dynamics and measurement

Two single-mode, stationary, unit-white-noise SDEs with restoring coefficient a={a}, step h={h}, n={n}, seed={seed}. In the first, dx=-a x dt+dW and the reported frequency is (x(t+h)-x(t))/h. In the second, dx=v dt, dv=(-a x-{gamma} v)dt+dW and frequency is the instantaneous velocity v sampled at the same interval. These are different physical models *and* measurement operators; this is a contrast, not a controlled separation of their effects.

Exact first-order increment ACF is 1 at lag 0 and -(1-exp(-ah))/2 * exp(-ah(k-1)) for k>=1. For the inertial model, its exact stationary velocity ACF is [exp(Akh)P]vv/Pvv, A=[[0,1],[-a,-gamma]], with AP+PA^T+BB^T=0 and B=(0,1)^T. Simulations use exact linear-Gaussian transitions, stationary initialization and sample-mean centering.

| Observable | Exact lag-1 ACF | Empirical lag-1 ACF | RMSE lags 1–{maxlag} |
|---|---:|---:|---:|
| Phase finite difference | {th_dx[1]:.5f} | {emp_dx[1]:.5f} | {np.sqrt(np.mean((emp_dx[1:]-th_dx[1:])**2)):.5f} |
| Inertial velocity | {th_v[1]:.5f} | {emp_v[1]:.5f} | {np.sqrt(np.mean((emp_v[1:]-th_v[1:])**2)):.5f} |

Thus a positive near-zero-lag frequency ACF is compatible with this inertial model but not with the first-order stationary increment model. The inertial correlation can oscillate and change sign. Neither conclusion identifies real-grid damping, a network eigenvalue, or an empirical dataset. Finite differencing inertial phase instead of sampling velocity would yield another observable and needs a separate calculation. The curves are normalized separately, so their vertical scale is not a comparison of physical noise amplitudes. See `inertial_vs_overdamped.py` and `.png`.
'''
open('inertial_vs_overdamped.md','w').write(report)
print(report)
