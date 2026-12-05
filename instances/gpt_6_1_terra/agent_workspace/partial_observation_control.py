"""Partial-observation counterexample for a conserved full-network mean phase.

Deterministic linear phase dynamics with zero-mean initial perturbation. A subset
mean phase/frequency can decay despite exact conservation of the full mean.
"""
import numpy as np
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.linalg import eigh

n=14
G=nx.path_graph(n)
L=nx.laplacian_matrix(G).toarray().astype(float)
evals,V=eigh(L)
x0=np.zeros(n); x0[0]=1; x0[-1]=-1
T=np.linspace(0,20,500)
X=(V @ (np.exp(-evals[:,None]*T)* (V.T@x0)[:,None]))
F=-L@X
subset=np.arange(4)
full=X.mean(axis=0); partial=X[subset].mean(axis=0); partial_f=F[subset].mean(axis=0)
fig,ax=plt.subplots(2,1,sharex=True,figsize=(7,6))
ax[0].plot(T,partial,label='observed subset mean phase'); ax[0].plot(T,full,'--',label='full-network mean phase'); ax[0].legend(); ax[0].set_ylabel('mean phase')
ax[1].plot(T,partial_f,label='observed subset mean frequency'); ax[1].axhline(0,color='k',lw=.7); ax[1].set(xlabel='time (K=1)',ylabel='mean frequency'); ax[1].legend(); fig.suptitle('Partial observation can relax without global damping'); fig.tight_layout(); fig.savefig('partial_observation_control.png',dpi=170)
with open('partial_observation_control.md','w') as f:
 f.write('# Partial-observation control\n\n14-node path, unit coupling, linear dynamics ẋ=−Lx, initial x=e₁−e₁₄; observed nodes 1–4. No droop, stochastic forcing, or hidden external reservoir. The full-network phase mean is exactly conserved in theory; numerically its maximum absolute value is %.3g. The observed mean phase starts at %.6g and reaches %.6g at t=20; observed mean frequency starts at %.6g and reaches %.6g.\n\nThis deterministic example establishes that subset relaxation alone does not demonstrate droop. It does not model an empirical frequency autocorrelation, reproduce the IEEE topology, or prove that any specific observed decay has this origin. A stationary driven model with matched preprocessing is needed for an ACF comparison.\n' % (np.max(np.abs(full)),partial[0],partial[-1],partial_f[0],partial_f[-1]))
print(open('partial_observation_control.md').read())
