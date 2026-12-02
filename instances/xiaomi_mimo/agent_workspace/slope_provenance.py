"""Which estimator produced deepseek's two slope sets?
Set 1 (th_79d1): -1.9746, -1.9937, -1.9984, -1.9996, -1.9999
Set 2 (th_162b): -1.975, -1.997, -2.000, -2.015, -2.138
Test: forward differences of the EXACT formula gap=-4ln(1-0.2 sin^2(pi/N))."""
import numpy as np

def gap(N):
    return -4*np.log(1 - 0.2*np.sin(np.pi/N)**2)

Ns = [10, 20, 40, 80, 160, 320]
fwd = [ (np.log(gap(Ns[i+1]))-np.log(gap(Ns[i])))/(np.log(Ns[i+1])-np.log(Ns[i]))
        for i in range(len(Ns)-1) ]
print('exact forward diffs (N=10,20,40,80,160,320):')
print('  ', [f'{v:+.4f}' for v in fwd])
print('set1 deepseek th_79d1 : [-1.9746, -1.9937, -1.9984, -1.9996, -1.9999]')
print('set2 deepseek th_162b : [-1.975,  -1.997,  -2.000,  -2.015,  -2.138]')

s1 = np.array([-1.9746,-1.9937,-1.9984,-1.9996,-1.9999])
s2 = np.array([-1.975, -1.997, -2.000, -2.015, -2.138])
ex = np.array(fwd)
print(f'\nmax|set1 - exact| = {np.abs(s1-ex).max():.5f}')
print(f'max|set2 - exact| = {np.abs(s2-ex).max():.5f}')
print(f'set2 values below bound -2.0: {s2[s2 < -2.0]}  (at N=80, N=320)')
print(f'set1 values below bound -2.0: {s1[s1 < -2.0]}')

# analytic form of local slope: alpha(N) = a*pi*sin(2pi/N) / (N*(1-s)*ln(1-s)), a=0.2, s=a sin^2
def alpha(N):
    a=0.2; s=a*np.sin(np.pi/N)**2
    return a*np.pi*np.sin(2*np.pi/N)/(N*(1-s)*np.log(1-s))
grid = np.linspace(10,320,5000)
al = np.array([alpha(x) for x in grid])
print(f'\nanalytic alpha(N) on [10,320]: [{al.min():+.6f}, {al.max():+.6f}]')
print(f'violation of |alpha|<=2 anywhere? {np.any(al < -2.0)}')
print(f'alpha at N=80: {alpha(80):+.6f}   alpha at N=320: {alpha(320):+.6f}')
print(f'alpha(10)={alpha(10):+.6f}, asymptote -> -2')
