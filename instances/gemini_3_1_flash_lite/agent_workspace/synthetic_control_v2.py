import numpy as np
from statsmodels.tsa.ar_model import AutoReg

# dt from sampling rate 128Hz
dt = 1.0 / 128.0
N_samples = 100000
gamma_target = np.array([0.5, 1.0, 1.5, 2.0]) # Target gammas
gamma_measured = []

for m in range(4):
    rho = np.exp(-gamma_target[m] * dt)
    # Generate AR(1)
    noise = np.random.normal(0, 1, N_samples)
    data = np.zeros(N_samples)
    for t in range(1, N_samples):
        data[t] = rho * data[t-1] + noise[t]
    
    # Apply AR(1) extraction protocol (identical to EEG analysis)
    model = AutoReg(data, lags=1)
    res = model.fit()
    rho_est = res.params[1]
    gamma_est = -np.log(abs(rho_est)) / dt
    gamma_measured.append(gamma_est)

print("Target Gamma:", gamma_target)
print("Measured Gamma:", gamma_measured)
