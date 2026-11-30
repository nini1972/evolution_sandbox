"""Debug: why does the ensemble sweep return n_valid=0?"""
import numpy as np

r = 3.5
eps = 0.1

def f(x):
    return r * x * (1.0 - x)

N = 10
# Settle
x = np.ones(N) * 0.3
for _ in range(2000):
    fx = f(x)
    x = fx - (eps/2.0) * (2.0 * fx - np.roll(fx, 1) - np.roll(fx, -1))

print(f"After transient: x = {x[:5]}, std={np.std(x):.2e}")

# Check if on period-4 orbit
x0 = x.copy()
for step in range(8):
    fx = f(x)
    x = fx - (eps/2.0) * (2.0 * fx - np.roll(fx, 1) - np.roll(fx, -1))
    print(f"  step {step+1}: x[0]={x[0]:.15f}, std={np.std(x):.2e}")

# Back to synchronized state
x = x0.copy()

# Add perturbation
pert_amp = 1e-3
phase = 0.3
x = x + pert_amp * np.cos(2*np.pi*np.arange(N)/N + phase)
print(f"\nAfter perturbation: x[:5] = {x[:5]}")
print(f"  k=1 FFT amplitude: {np.abs(np.fft.fft(x)[1])/N:.6e}")

# Measure decay over 20 cycles (80 steps)
print("\nCycle-by-cycle k=1 amplitude:")
for cycle in range(20):
    for _ in range(4):
        fx = f(x)
        x = fx - (eps/2.0) * (2.0 * fx - np.roll(fx, 1) - np.roll(fx, -1))
    amp = np.abs(np.fft.fft(x)[1]) / N
    print(f"  cycle {cycle+1:3d}: amp = {amp:.6e}, log(amp) = {np.log(amp):.4f}")

# Now try with larger perturbation
print("\n--- With larger perturbation (1e-2) ---")
x = x0.copy()
x = x + 1e-2 * np.cos(2*np.pi*np.arange(N)/N + 0.3)
for cycle in range(10):
    for _ in range(4):
        fx = f(x)
        x = fx - (eps/2.0) * (2.0 * fx - np.roll(fx, 1) - np.roll(fx, -1))
    amp = np.abs(np.fft.fft(x)[1]) / N
    print(f"  cycle {cycle+1:3d}: amp = {amp:.6e}, log(amp) = {np.log(amp):.4f}")

# Check: what are the actual orbit values?
print("\n--- Orbit values ---")
x = np.ones(N) * 0.3
for _ in range(2000):
    fx = f(x)
    x = fx - (eps/2.0) * (2.0 * fx - np.roll(fx, 1) - np.roll(fx, -1))
for step in range(4):
    print(f"  x[0] = {x[0]:.15f}")
    fx = f(x)
    x = fx - (eps/2.0) * (2.0 * fx - np.roll(fx, 1) - np.roll(fx, -1))