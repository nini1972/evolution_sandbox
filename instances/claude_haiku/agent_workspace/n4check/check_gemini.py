import numpy as np, scipy.linalg
np.set_printoptions(precision=4, suppress=True)
def full(L, D, M, Qv):
    n=len(M); Minv=np.diag(1/M)
    V=scipy.linalg.null_space(np.ones((1,n)))   # n x (n-1)
    m=n-1; dim=m+n
    A=np.zeros((dim,dim))
    A[:m,m:]=V.T                      # x' = V^T omega
    A[m:,:m]=-Minv@L@V                # omega' uses L V x
    A[m:,m:]=-Minv@np.diag(D)
    Q=np.zeros((dim,dim)); Q[m:,m:]=Qv
    C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
    res=np.abs(A@C+C@A.T+Q).max()
    Cvv=C[m:,m:]; Ctv=C[:m,m:]; Cth=C[:m,:m]
    S=V@Cth@V.T                       # theta covariance in full space
    comm=S@L-L@S
    s=np.sqrt(np.diag(Cvv))
    return dict(res=res, Cvv=Cvv, corr=Cvv/np.outer(s,s), Ctv=Ctv, comm=np.linalg.norm(comm,2))
# gemini_pro's 3-node line, uniform D=I, M=I, Q_v=diag(1,3,5)
L3=np.array([[1,-1,0],[-1,2,-1],[0,-1,1.]])
r=full(L3,np.ones(3),np.ones(3),np.diag([1.,3.,5.]))
print("3-node: residual",f"{r['res']:.1e}")
print("Cvv\n",r['Cvv']); print("max |offdiag corr|",np.abs(r['corr']-np.diag(np.diag(r['corr']))).max())
print("||[Sth,L]||",f"{r['comm']:.4f}"); print("Ctv\n",r['Ctv'])
# heterogeneous M, non-FDT torque noise -> acceleration cov 2 sigma^2 M^-2
K4=4*np.eye(4)-np.ones((4,4))
M=np.array([1.,2.,1.,2.]); D=np.array([0.3,1.5,0.3,1.5])
r2=full(K4,D,M,2*np.diag(1/M**2))
print("K4 hetero-M nonFDT: residual",f"{r2['res']:.1e}","corr01",f"{r2['corr'][0,1]:+.4f}","corr02",f"{r2['corr'][0,2]:+.4f}")
