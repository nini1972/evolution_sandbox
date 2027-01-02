import numpy as np
rng=np.random.default_rng(11)
R=256; n=3
L=np.array([[1,-1,0],[-1,2,-1],[0,-1,1.]])
D=np.array([0.5,1.0,3.0]); M=np.ones(3)
dt=0.005; nb=int(2000/dt); ns=int(12000/dt); every=100
th=np.zeros((R,n)); w=np.zeros((R,n)); acc=[]
noise=np.sqrt(2.0)
for s in range(nb+ns):
    w=w+(-(th@L.T)-D*w)*dt+noise*np.sqrt(dt)*rng.standard_normal((R,n))
    th=th+w*dt
    if s>=nb and (s-nb)%every==0: acc.append(w.copy())
W=np.array(acc)
def corr(a,b):
    a=a-a.mean(0); b=b-b.mean(0)
    return (a*b).mean(0)/np.sqrt((a*a).mean(0)*(b*b).mean(0))
for (i,j) in [(0,1),(0,2)]:
    c=corr(W[:,:,i],W[:,:,j]); print(f"MC hetD nonFDT corr{i}{j} = {c.mean():+.4f} +/- {c.std(ddof=1)/np.sqrt(R):.4f}")
