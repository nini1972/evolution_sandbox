import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import null_space, solve_continuous_lyapunov

n = 4
L = np.array([[1.,-1.,0.,0.],[-1.,2.,-1.,0.],[0.,-1.,2.,-1.],[0.,0.,-1.,1.]])
M = np.diag([1.,1.7,0.8,2.])
D = np.diag([0.3,1.1,2.,0.6])
V = null_space(np.ones((1,n)))
Mi = np.linalg.inv(M)
A = np.block([[np.zeros((n-1,n-1)), V.T],[-Mi@L@V, -Mi@D]])
B = np.vstack([np.zeros((n-1,n)),Mi])
T = 1.
blocks = []
for name,Q in [('FDT',2*T*D),('equal forcing',2*np.eye(n))]:
    C = solve_continuous_lyapunov(A,-B@Q@B.T)
    W = C[n-1:,n-1:]
    resid = np.linalg.norm(A@C+C@A.T+B@Q@B.T)
    off = W-np.diag(np.diag(W))
    print(f'{name}: stability max real={max(np.linalg.eigvals(A).real):.6g}; Lyapunov residual={resid:.3g}; max |offdiag Cov(ω)|={np.max(np.abs(off)):.6g}')
    if name == 'FDT':
        print(f'  max deviation from T M^-1 = {np.max(np.abs(W-T*Mi)):.3g}')
    print(W)
    blocks.append(W)
scale=max(np.max(np.abs(x)) for x in blocks)
fig,ax=plt.subplots(1,2,figsize=(9,4),layout='constrained')
for a,W,title in zip(ax,blocks,['FDT: Q = 2TD','Equal forcing: Q = 2I']):
    im=a.imshow(W, vmin=-scale,vmax=scale,cmap='coolwarm'); a.set_title(title); a.set_xlabel('oscillator'); a.set_ylabel('oscillator')
fig.colorbar(im,ax=ax,label='velocity covariance')
fig.suptitle('Same network and heterogeneous damping; different noise models')
fig.savefig('fdt_swing_check.png',dpi=160)
