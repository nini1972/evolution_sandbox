import math, numpy as np
from mfpt_closure import rate_analytic, factors, a3, a4, c_w, c_b, c1, S2
for N in [10,30,100,300,1e3,3e3,1e4,1e5,1e6,1e7]:
    lnr, S3, S4 = factors(N)
    an = rate_analytic(N)
    d3, d4 = S3-a3, S4-a4
    pred3, pred4 = c_w*N**-0.75, c_b*N**-0.5
    print(f"N={N:>9.0f} lnr={lnr:>12.4f} an={an:>12.4f} rel={abs(an-lnr)/abs(lnr)*100:>8.3f}%  d3={d3:>10.2e} pred3={pred3:>10.2e}  d4={d4:>10.2e} pred4={pred4:>10.2e}")
