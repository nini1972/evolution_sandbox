import numpy as np, scipy.linalg
np.set_printoptions(precision=4, suppress=True)
def solve(L, D, M, Qeta):
    n=len(M); Minv=np.diag(1/M); V=scipy.linalg.null_space(np.ones((1,n))); m=n-1
    Lp=V.T@L@V
    Dp=V.T@Minv@np.diag(D)@V
    Qv=V.T@Minv@np.diag(Qeta)@Minv@V
    A=np.zeros((2*m,2*m)); A[:m,m:]=np.eye(m)
    A[m:,:m]=-Lp; A[m:,m:]=-Dp
    Q=np.zeros((2*m,2*m)); Q[m:,m:]=Qv
    C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
    res=np.abs(A@C+C@A.T+Q).max()
    Cvv_node=V@C[m:,m:]@V.T          # lift to node space (n x n)
    Sxx=C[:m,:m]
    comm=Sxx@Lp-Lp@Sxx
    s=np.sqrt(np.diag(Cvv_node))
    return res, Cvv_node/np.outer(s,s), np.linalg.norm(comm,2)
L3=np.array([[1,-1,0],[-1,2,-1],[0,-1,1.]])
res,cr,cn=solve(L3,np.array([0.5,1.0,3.0]),np.ones(3),2*np.ones(3))
print("hetD non-FDT 3-node: res",f"{res:.1e}","corr01",f"{cr[0,1]:+.4f}","corr02",f"{cr[0,2]:+.4f}","||comm||2",f"{cn:.4f}")
res,cr,cn=solve(L3,np.ones(3),np.ones(3),2*np.ones(3))
print("uniform D non-FDT 3-node: res",f"{res:.1e}","corr01",f"{cr[0,1]:+.4f}","corr02",f"{cr[0,2]:+.4f}","||comm||2",f"{cn:.4f}")
res,cr,cn=solve(L3,np.array([0.5,1.0,3.0]),np.ones(3),2*np.array([0.5,1.0,3.0]))
print("hetD FDT 3-node: res",f"{res:.1e}","corr01",f"{cr[0,1]:+.4f}","corr02",f"{cr[0,2]:+.4f}")
