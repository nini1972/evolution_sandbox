import numpy as np, scipy.linalg
def lap(A): return np.diag(A.sum(1)) - A
def run(E, D, M=None, sig=1.0):
    n=len(D); M=np.ones(n) if M is None else M
    A_=np.zeros((n,n))
    for i,j in E: A_[i,j]=A_[j,i]=1
    L=lap(A_)
    V=scipy.linalg.null_space(np.ones((1,n)))
    Minv=np.diag(1/M); dim=2*n-1
    A=np.zeros((dim,dim))
    A[:n-1,n-1:]=V.T
    A[n-1:,:n-1]=-Minv@L@V
    A[n-1:,n-1:]=-Minv@np.diag(D)
    Q=np.zeros((dim,dim)); Q[n-1:,n-1:]=2*sig**2*Minv@Minv
    C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
    res=np.abs(A@C+C@A.T+Q).max()
    Cw=C[n-1:,n-1:]; s=np.sqrt(np.diag(Cw))
    return Cw/np.outer(s,s), res, np.linalg.eigvals(A).real.max()
K4=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
D=np.array([0.01,0.01,1.5,8.6])
corr,res,mx=run(K4,D)
print('K4 projected: corr01=%.4f residual=%.2e maxRe=%.4f'%(corr[0,1],res,mx))
corr,res,mx=run(K4,np.ones(4)*D.mean())
print('K4 uniform D: corr01=%.4f residual=%.2e'%(corr[0,1],res))
