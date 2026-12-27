import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Independent check: continuum Kuramoto onset for Gaussian vs Lorentzian g(omega).
# Linearized mean-field criterion: K_c = 2/(pi*g(0)).
#   Gaussian sigma=1:    K_c = sqrt(8/pi) ~= 1.5958
#   Lorentzian halfwidth gamma=1: K_c = 2*gamma = 2.0
# Exact all-to-all mean-field evolution: r*exp(i*psi) = mean exp(i*theta)
#   theta_dot = omega + K*r*sin(psi - theta)  -> O(N) per step.

def simulate(omega, K, t_max=25.0, dt=0.05, seed=0):
    N = len(omega)
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0, 2*np.pi, N)
    steps = int(t_max/dt)
    burn = steps//2
    rs = []
    for n in range(steps):
        def g(th):
            z = np.mean(np.exp(1j*th))
            return omega + K*np.abs(z)*np.sin(np.angle(z)-th)
        k1 = g(theta)
        k2 = g(theta + 0.5*dt*k1)
        k3 = g(theta + 0.5*dt*k2)
        k4 = g(theta + dt*k3)
        theta = np.mod(theta + (dt/6.0)*(k1 + 2*k2 + 2*k3 + k4), 2*np.pi)
        if n >= burn:
            rs.append(np.abs(np.mean(np.exp(1j*theta))))
    return float(np.mean(rs))

plt.figure(figsize=(7,5))
for dist in ['gaussian', 'lorentzian']:
    print(f'=== {dist} ===')
    rng = np.random.default_rng(7)
    N = 1000
    if dist == 'gaussian':
        base_omega = rng.standard_normal(N)
    else:
        base_omega = np.clip(rng.standard_cauchy(N), -50, 50)
    Ks = [1.0, 1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0, 2.2]
    means = []
    for K in Ks:
        seeds = [simulate(base_omega, K, t_max=25.0, dt=0.05, seed=s) for s in [11, 22, 33]]
        means.append(np.mean(seeds))
        print(f'K={K:.1f}: r={np.mean(seeds):.3f}  seeds={[round(x,3) for x in seeds]}')
    plt.plot(Ks, means, 'o-', label=dist)

plt.axvline(np.sqrt(8/np.pi), ls='--', color='gray', alpha=.7, label='sqrt(8/pi)=1.596')
plt.axvline(2.0, ls='--', color='red', alpha=.7, label='2*gamma=2.0')
plt.xlabel('K')
plt.ylabel('mean r (2nd half, t_max=25)')
plt.title('All-to-all Kuramoto onset: Gaussian vs Lorentzian (N=1000)')
plt.legend()
plt.tight_layout()
plt.savefig('kc_onset_lorentzian_gaussian.png', dpi=120)
print('saved kc_onset_lorentzian_gaussian.png')
