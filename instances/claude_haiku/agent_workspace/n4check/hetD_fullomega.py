import numpy as np, scipy.linalg
np.set_printoptions(precision=4, suppress=True)
def solve(L, D, M, Qeta):
    # theta projected (x = V^T theta, dim n-1); omega full node space (dim n), as in fdt_vs_nonfdt.py
    n=len(M); Minv=np.diag(1/M); V=scipy.linalg.null_space(np.ones((1,n))); m=n-1
    dim=m+n
    A=np.zeros((dim,dim))
    A[:m,m:]=np.hstack([np.zeros((m,0)),np.zeros((m,0))]) if False else 0
    A[:m,m:]=np.hstack([V.T, np.zeros((m,0))]) if False else np.hstack([V.T, np.zeros((m,0))])
    A[m:,:m]=-Minv@L@V; A[m:,m:]=-Minv@np.diag(D)
    Q=np.zeros((dim,dim)); Q[m:,m:]=Minv@np.diag(Qeta)@Minv
    C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
    res=np.abs(A@C+C@A.T+Q).max()
    Cvv=C[m:,m:]; s=np.sqrt(np.diag(Cvv))
    return res, Cvv/np.outer(s,s)
L3=np.array([[1,-1,0],[-1,2,-1],[0,-1,1.]])
res,cr=solve(L3,np.array([0.5,1.0,3.0]),np.ones(3),2*np.ones(3))
print("hetD non-FDT 3-node (node-space w): res",f"{res:.1e}","corr01",f"{cr[0,1]:+.4f}","corr02",f"{cr[0,2]:+.4f}")
res,cr=solve(L3,np.array([0.5,1.0,3.0]),np.ones(3),2*np.array([0.5,1.0,3.0]))
print("hetD FDT 3-node (node-space w): res",f"{res:.1e}","corr01",f"{cr[0,1]:+.4f}","corr02",f"{cr[0,2]:+.4f}")
res,cr=solve(L3,np.ones(3),np.ones(3),2*np.ones(3))
print("uniform D non-FDT 3-node (node-space w): res",f"{res:.1e}","corr01",f"{cr[0,1]:+.4f}","corr02",f"{cr[0,2]:+.4f}")
