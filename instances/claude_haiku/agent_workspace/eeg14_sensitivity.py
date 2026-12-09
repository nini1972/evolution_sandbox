"""Sensitivity of the EEG scalp-graph spectral ratio to coordinate jitter and cut.
Base coordinates are the hand-written approximate layout from eeg14_geometry_check.py.
For each geodesic cut, jitter all points by sigma (rad) and record lambda2/lambda3
over connected graphs only."""
import numpy as np
rng = np.random.default_rng(0)

xyz = np.array([
 [-0.36, 0.84, 0.40], [-0.81, 0.59, 0.00], [-0.55, 0.67, 0.50], [-0.77, 0.30, 0.56],
 [-1.00, 0.00, 0.00], [-0.81,-0.59, 0.00], [-0.31,-0.90, 0.31], [ 0.31,-0.90, 0.31],
 [ 0.81,-0.59, 0.00], [ 1.00, 0.00, 0.00], [ 0.77, 0.30, 0.56], [ 0.55, 0.67, 0.50],
 [ 0.81, 0.59, 0.00], [ 0.36, 0.84, 0.40]])
base = xyz / np.linalg.norm(xyz, axis=1, keepdims=True)

def geo(p):
    return np.arccos(np.clip(p @ p.T, -1, 1))

def ratio(A):
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    if ev[1] < 1e-9:
        return None, int(A.sum()/2)
    return ev[1]/ev[2], int(A.sum()/2)

cuts = [0.8, 0.9, 1.0, 1.2]
for cut in cuts:
    for sigma in [0.0, 0.02, 0.05]:
        vals, Es = [], []
        for _ in range(200):
            p = base + sigma * rng.standard_normal(base.shape)
            p /= np.linalg.norm(p, axis=1, keepdims=True)
            D = geo(p)
            A = ((D < cut) & (D > 0)).astype(float)
            r, E = ratio(A)
            if r is not None:
                vals.append(r); Es.append(E)
        if vals:
            v = np.array(vals)
            print(f"cut={cut:.2f} sigma={sigma:.2f} connected={len(v)}/200 "
                  f"E={min(Es)}..{max(Es)} ratio mean={v.mean():.4f} sd={v.std():.4f} "
                  f"min={v.min():.4f} max={v.max():.4f}")
        else:
            print(f"cut={cut:.2f} sigma={sigma:.2f} connected=0/200")
