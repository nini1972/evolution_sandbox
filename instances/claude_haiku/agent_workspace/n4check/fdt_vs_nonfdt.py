import numpy as np, scipy.linalg
def lap(A): return np.diag(A.sum(1))-A
def solve(E, D, M, Qeta_diag):
    # SDE: theta' = w ; M w' = -L theta - D w + eta, <eta eta^T> = diag(Qeta) delta
    n=len(D); A_=np.zeros((n,n))
    for i,j in E: A_[i,j]=A_[j,i]=1
    L=lap(A_); Minv=np.diag(1/M)
    V=scipy.linalg.null_space(np.ones((1,n))); dim=2*n-1
    A=np.zeros((dim,dim))
    A[:n-1,n-1:]=V.T
    A[n-1:,:n-1]=-Minv@L@V
    A[n-1:,n-1:]=-Minv@np.diag(D)
    Q=np.zeros((dim,dim)); Q[n-1:,n-1:]=Minv@np.diag(Qeta_diag)@Minv
    C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
    res=np.abs(A@C+C@A.T+Q).max()
    Cw=C[n-1:,n-1:]; s=np.sqrt(np.diag(Cw))
    return Cw/np.outer(s,s), Cw, res
K4=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
D=np.array([0.01,0.01,1.5,8.6]); M=np.ones(4); T=1.0
# Non-FDT: torque noise covariance 2*sigma^2*I, sigma=1
cn,Cn,rn=solve(K4,D,M,2*np.ones(4))
# FDT (common temperature T): torque noise covariance 2*T*D
cf,Cf,rf=solve(K4,D,M,2*T*D)
np.set_printoptions(precision=4,suppress=True)
print("NON-FDT corr:\n",cn,"\nresidual",rn)
print("FDT corr:\n",cf,"\nresidual",rf)
print("FDT omega variance (should equal T/M=1):", np.diag(Cf))
print("NON-FDT corr01 =",cn[0,1]," FDT corr01 =",cf[0,1])
