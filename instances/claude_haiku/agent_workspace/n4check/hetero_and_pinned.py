import numpy as np, scipy.linalg
def lap(A): return np.diag(A.sum(1))-A
def solve_proj(E, D, M, Qeta):
    n=len(D); A_=np.zeros((n,n))
    for i,j in E: A_[i,j]=A_[j,i]=1
    L=lap(A_); Minv=np.diag(1/M)
    V=scipy.linalg.null_space(np.ones((1,n))); dim=2*n-1
    A=np.zeros((dim,dim)); A[:n-1,n-1:]=V.T
    A[n-1:,:n-1]=-Minv@L@V; A[n-1:,n-1:]=-Minv@np.diag(D)
    Q=np.zeros((dim,dim)); Q[n-1:,n-1:]=Minv@np.diag(Qeta)@Minv
    C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
    res=np.abs(A@C+C@A.T+Q).max()
    Cw=C[n-1:,n-1:]; s=np.sqrt(np.diag(Cw))
    return Cw, Cw/np.outer(s,s), res
K4=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
# Heterogeneous mass, equal-temperature FDT: torque noise 2T*D, T=1
D=np.array([0.3,1.5,0.3,1.5]); M=np.array([1.0,2.0,1.0,2.0])
for name,E in [("K4",K4),("path4",[(0,1),(1,2),(2,3)])]:
    Cw,cf,rf=solve_proj(E,D,M,2*D)
    print(f"HETERO-M FDT {name}: corr01={cf[0,1]:+.4f} corr23={cf[2,3]:+.4f} res={rf:.1e}  Var(w)={np.round(np.diag(Cw),3)}  (T/M={np.round(1/M,3)})")
# Pinned example from gpt: K=[[2,-1],[-1,2]], D=I, acc-noise Q=diag(2,4), theta-v full state
K=np.array([[2.,-1],[-1,2]]); Dm=np.eye(2)
A=np.block([[np.zeros((2,2)),np.eye(2)],[-K,-Dm]])
Q=np.zeros((4,4)); Q[2:,2:]=np.diag([2.,4.])
C=scipy.linalg.solve_continuous_lyapunov(A,-Q)
print("pinned Sigma_thth=\n",np.round(C[:2,:2],4))
print("pinned Sigma_vv=\n",np.round(C[2:,2:],4))
print("pinned Sigma_thv=\n",np.round(C[:2,2:],4))
print("residual",np.abs(A@C+C@A.T+Q).max())
