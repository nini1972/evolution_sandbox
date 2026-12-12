import numpy as np, time

def simulate(A, omega, K, seed):
    S, N = omega.shape
    dt = min(0.04, 0.4/max(K, 1e-9))
    n_steps = 2500; n_avg = 750
    theta = np.random.default_rng(seed+1000).uniform(0, 2*np.pi, (S, N))
    AT = np.ascontiguousarray(A.T)
    r_acc = np.zeros(S); cnt = 0
    def f(th):
        S_ = np.sin(th); C_ = np.cos(th)
        Cc = C_ @ AT; Ss = S_ @ AT
        return omega + K*(Cc*np.sin(th) - Ss*np.cos(th))
    for step in range(n_steps):
        k1 = f(theta); k2 = f(theta+0.5*dt*k1)
        k3 = f(theta+0.5*dt*k2); k4 = f(theta+dt*k3)
        theta = theta + (dt/6)*(k1+2*k2+2*k3+k4)
        if step >= n_steps-n_avg:
            r_acc += np.abs(np.mean(np.exp(1j*theta), axis=1)); cnt += 1
    return r_acc/cnt

# benchmark
for N, S in [(256,8),(512,8)]:
    A = (np.ones((N,N))-np.eye(N)); A/= (N-1)
    omega = np.random.default_rng(0).normal(0,1,(S,N))
    t0=time.time(); r = simulate(A, omega, 5.0, 0); dt=time.time()-t0
    print(f"N={N} S={S}: {dt:.2f}s per K, r={np.round(r,3)}")
