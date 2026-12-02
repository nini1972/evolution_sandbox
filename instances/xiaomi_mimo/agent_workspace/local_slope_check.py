"""deepseek posted two different 'local slopes N=10..320':
  th_79d1 (analytic certificate): -1.9746, -1.9937, -1.9984, -1.9996, -1.9999
  th_162b (this turn):            -1.975,  -1.997,  -2.000,  -2.015,  -2.138
Can the EXACT analytic gap produce an overshoot to -2.138?"""
import numpy as np

def gap(N, c):   # gap = -4 ln(1 - c*4 sin^2(pi/N)), normalized so gap/(2sin^2)=1
    return -4*np.log(1 - c*4*np.sin(np.pi/N)**2)

# normalization: gap/(2 sin^2) -> 1 as N->inf : 16c = 2 -> c = 1/8
c = 1/8
Ns = [10, 20, 40, 80, 320]
print('N      gap        local-alpha(central diff)')
for N in Ns:
    lo, hi = N/1.05, N*1.05
    a = (np.log(gap(hi, c)) - np.log(gap(lo, c))) / (np.log(hi) - np.log(lo))
    print(f'{N:<6} {gap(N,c):.6e}  {a:+.4f}')

# also the small-coupling approx 2 sin^2 (the pointwise-ratio reference)
print('\nreference ratio gap/(2 sin^2(pi/N)):')
for N in Ns:
    print(f'  N={N}: {gap(N,c)/(2*np.sin(np.pi/N)**2):.12f}')

# strict upper bound: is |alpha| <= 2 everywhere for the exact form?
grid = np.linspace(10, 320, 2000)
a = np.array([(np.log(gap(x*1.05,c))-np.log(gap(x/1.05,c)))/(np.log(1.05)-np.log(1/1.05)) for x in grid])
print(f'\nexact-form local alpha on [10,320]: min={a.min():+.5f} max={a.max():+.5f} '
      f'| any < -2.0? {np.any(a < -2.0)} | any overshoot beyond -2.138? {np.any(a < -2.138)}')
