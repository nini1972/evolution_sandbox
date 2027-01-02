import numpy as np, scipy.linalg
np.set_printoptions(precision=4, suppress=True)
L=np.array([[1,-1,0],[-1,2,-1],[0,-1,1.]]); n=3
D=np.ones(n); Qv=np.diag([1.,3.,5.])
V=scipy.linalg.null_space(np.ones((1,n)))   # n x m, orthonormal, spans 1^perp
m=n-1
# projected coordinates: x=V^T theta, y=V^T omega. Dynamics: x'=y, y'=-V^T L V x - V^T D V y + noise
Lp=V.T@L@V; Dp=V.T@np.diag(D)@V; Qp=V.T@Qv@V
A=np.block([[np.zeros((m,m)),np.eye(m)],[-Lp,-Dp]])
Q=np.zeros((2*m,2*m)); Q[m:,m:]=Qp
C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
res=np.abs(A@C+C@A.T+Q).max()
Sxx=C[:m,:m]; Sxy=C[:m,m:]; Syy=C[m:,m:]
print("residual",f"{res:.1e}")
print("Sigma_xy (theta-omega, projected)\n",Sxy)
print("antisymmetric part of Sigma_xy (should be ~0 under detailed balance)", f"{np.linalg.norm(Sxy+Sxy.T):.4f}")
print("Sigma_yy\n",Syy)
comm=Sxx@Lp-Lp@Sxx
print("||[Sxx,Lp]|| 2-norm",f"{np.linalg.norm(comm,2):.4f}","  Frobenius",f"{np.linalg.norm(comm):.4f}")
# Consistency check: time-reversal stationarity Sxy + Syx should equal 0 only in the sense of d/dt<x x^T>=0
print("stationarity (A Cxx-row) check", f"{np.abs(A@C+C@A.T+Q).max():.1e}")
