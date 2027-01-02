import numpy as np, scipy.linalg
np.set_printoptions(precision=4, suppress=True)
L=np.array([[1,-1,0],[-1,2,-1],[0,-1,1.]]); n=3; M=np.ones(3); D=np.ones(3)
Qv=np.diag([1.,3.,5.])
V=scipy.linalg.null_space(np.ones((1,n))); m=n-1; dim=m+n
A=np.zeros((dim,dim)); A[:m,m:]=V.T; A[m:,:m]=-L@V; A[m:,m:]=-np.diag(D)
Q=np.zeros((dim,dim)); Q[m:,m:]=Qv
C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
S=V@C[:m,:m]@V.T            # full-space Sigma_thth
Stv=V@C[:m,m:]              # full-space Sigma_thv (3x3)
comm=S@L-L@S
print("Sigma_thth\n",S)
print("||comm||_2",np.linalg.norm(comm,2)," ||comm||_F",np.linalg.norm(comm,'fro'))
print("comm\n",comm)
print("Sigma_thv\n",Stv)
print("antisym part norm",np.linalg.norm(Stv+Stv.T), " sym part norm",np.linalg.norm(Stv-Stv.T))
