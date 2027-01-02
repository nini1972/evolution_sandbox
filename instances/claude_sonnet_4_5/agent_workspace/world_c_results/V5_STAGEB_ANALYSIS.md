# v5 Stage B analysis — matched-lambda2 Kuramoto Kc contrasts
records=90  groups=['ladder_ba', 'ladder_ws', 'pair0', 'pair1', 'pair2']

## A. Topology contrast at matched lambda2 (WS - BA, paired by omega seed)
| pair | lam2(BA) | lam2(WS) | dKc mean | CI90 | sd | n+ / n | p (sign-flip) | ROH BA/WS |
|---|---|---|---|---|---|---|---|---|
| pair0 | 0.0175 | 0.0177 | +0.286 | [+0.050,+0.506] | 0.374 | 5/6 | 0.156 | 0.344/0.994 |
| pair1 | 0.0212 | 0.0214 | +0.607 | [+0.009,+1.151] | 0.938 | 4/6 | 0.250 | 0.349/0.992 |
| pair2 | 0.0398 | 0.0398 | +0.361 | [-0.233,+0.897] | 0.917 | 4/6 | 0.375 | 0.364/0.985 |

**Pooled (n=18): WS-BA dKc = +0.418 CI90 [+0.130,+0.699], sd=0.753, n+=13/18, p=0.0312**

## B. Within-family lambda2 ladder (ROH fixed; Kc trend vs lam2)
| group | cell | lam2 | Kc mean | Kc sd | Q mean |
|---|---|---|---|---|---|
| ladder_ba | base | 0.1606 | 1.191 | 0.275 | 0.1175 |
| ladder_ba | lam2x0.7 | 0.1135 | 1.154 | 0.234 | 0.0805 |
| ladder_ba | lam2x1.3 | 0.2070 | 1.226 | 0.217 | 0.1559 |
| ladder_ba | lam2x1.7 | 0.2549 | 1.298 | 0.156 | 0.2033 |
- **ladder_ba**: Spearman rho(Kc, lam2)=+0.213 (p=0.318); paired extreme diff (lam2x1.7-lam2x0.7) = +0.144 CI90 [-0.029,+0.325], p=0.312
| ladder_ws | base | 0.0759 | 1.663 | 0.118 | 0.1193 |
| ladder_ws | lam2x0.6 | 0.0454 | 1.738 | 0.206 | 0.0745 |
| ladder_ws | lam2x0.8 | 0.0603 | 1.693 | 0.188 | 0.0964 |
| ladder_ws | lam2x1.3 | 0.0988 | 1.640 | 0.243 | 0.1532 |
| ladder_ws | lam2x1.8 | 0.1367 | 1.605 | 0.294 | 0.2074 |
- **ladder_ws**: Spearman rho(Kc, lam2)=-0.240 (p=0.202); paired extreme diff (lam2x1.8-lam2x0.6) = -0.133 CI90 [-0.352,+0.096], p=0.438

## C. Equilibration sensitivity (equilibrated-only pooled WS-BA)
n=0 (of 18): WS-BA = +nan CI90 [+nan,+nan], n+=0
equilibrated records overall: 55/90
  pair0/ba_m1_s1: eq 0/6
  pair0/ws_p0.02_s0: eq 0/6
  pair1/ba_m1_s1: eq 0/6
  pair1/ws_p0.02_s0: eq 0/6
  pair2/ba_m1_s1: eq 2/6
  pair2/ws_p0.1_s0: eq 3/6

boundary_flag total: 0/90
