import numpy as np
exec(open('coi_spring_check.py').read().split('e0=state')[0])
A0=np.zeros((2*N,2*N)); A0[:N,N:]=np.eye(N); A0[N:,:N]=-np.diag(1/M)@(K*L); A0[N:,N:]=-np.diag(D/M)
E=np.zeros((2*N,2*N)); E[:N,:N]=-np.eye(N)   # perturbation: -eps*I block, eps=1
w,V=np.linalg.eig(A0); wl,U=np.linalg.eig(A0.T)
ev1=np.linalg.eigvals(A0+0.01*E)
errs=[]; shifts=[]
for i,lam in enumerate(w):
    j=np.argmin(np.abs(wl-lam)); x=V[:,i]; y=U[:,j]
    pred=(y.conj()@E@x)/(y.conj()@x)*0.01
    act=ev1[np.argmin(np.abs(ev1-(lam+pred)))]-lam
    shifts.append(abs(pred)); errs.append(abs(act-pred))
print("COI mode predicted shift:", np.round(w[np.argmin(np.abs(w))]*0 + (-0.01),4))
print("max |first-order predicted shift| over all modes:", round(max(shifts),5))
print("max |Re| shift of oscillatory modes:", round(max(abs(p.real) for p in [ (np.conj(U[:,np.argmin(np.abs(wl-l))])@E@V[:,i])/(np.conj(U[:,np.argmin(np.abs(wl-l))])@V[:,i])*0.01 for i,l in enumerate(w) if abs(l.imag)>1e-6]),5))
