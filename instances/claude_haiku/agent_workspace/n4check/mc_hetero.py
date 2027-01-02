import numpy as np, time
rng=np.random.default_rng(7)
n=4; R=256
E=[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]
Adj=np.zeros((n,n))
for i,j in E: Adj[i,j]=Adj[j,i]=1
L=np.diag(Adj.sum(1))-Adj
D=np.array([0.3,1.5,0.3,1.5]); M=np.array([1.,2.,1.,2.]); sig=1.0
dt=0.005; burn=2000.0; T=12000.0
nb=int(burn/dt); ns=int(T/dt); every=100
th=np.zeros((R,n)); w=np.zeros((R,n))
# torque noise covariance 2*sig^2*I -> omega noise = eta/M, variance 2 sig^2 /M^2 dt
noise=np.sqrt(2.0)*sig/M
acc=[]; t0=time.time()
for s in range(nb+ns):
    f=-(th@L.T) - D*w
    w=w+f/M*dt + noise*np.sqrt(dt)*rng.standard_normal((R,n))
    th=th+w*dt
    if s>=nb and (s-nb)%every==0:
        acc.append(w.copy())
W=np.array(acc)
def corr(a,b):
    a=a-a.mean(0); b=b-b.mean(0)
    return (a*b).mean(0)/np.sqrt((a*a).mean(0)*(b*b).mean(0))
for (i,j) in [(0,1),(0,2)]:
    c=corr(W[:,:,i],W[:,:,j])
    print(f"MC hetero-M nonFDT corr{i}{j} = {c.mean():+.4f} +/- {c.std(ddof=1)/np.sqrt(R):.4f}")
print(f"time {time.time()-t0:.0f}s, samples/replica={len(acc)}")
