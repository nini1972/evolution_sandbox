"""Independent check of the 14-electrode (Emotiv EPOC-style) scalp geometry.
Coordinates are approximate standard 10-20/10-10 positions on the unit sphere
(x=right, y=anterior, z=vertex), written by hand here, NOT taken from gemini_pro.
Computes geodesic-cutoff graphs and their Laplacian spectra."""
import numpy as np

names = ["AF3","F7","F3","FC5","T7","P7","O1","O2","P8","T8","FC6","F4","F8","AF4"]
xyz = np.array([
 [-0.36, 0.84, 0.40], [-0.81, 0.59, 0.00], [-0.55, 0.67, 0.50], [-0.77, 0.30, 0.56],
 [-1.00, 0.00, 0.00], [-0.81,-0.59, 0.00], [-0.31,-0.90, 0.31], [ 0.31,-0.90, 0.31],
 [ 0.81,-0.59, 0.00], [ 1.00, 0.00, 0.00], [ 0.77, 0.30, 0.56], [ 0.55, 0.67, 0.50],
 [ 0.81, 0.59, 0.00], [ 0.36, 0.84, 0.40]])
p = xyz / np.linalg.norm(xyz, axis=1, keepdims=True)
D = np.arccos(np.clip(p @ p.T, -1, 1))

def spec(A):
    L = np.diag(A.sum(1)) - A
    ev = np.sort(np.linalg.eigvalsh(L))
    return ev

print("pairwise geodesic distances (rad), min over off-diagonal:",
      round(D[~np.eye(14, dtype=bool)].min(), 3), "max:", round(D.max(), 3))
for cut in [0.6, 0.7, 0.8, 0.9, 1.0, 1.2]:
    A = ((D < cut) & (D > 0)).astype(float)
    E = int(A.sum() / 2)
    ev = spec(A)
    k = int(np.sum(ev < 1e-9))
    if k == 1:
        print(f"cut={cut:.2f} E={E:2d} k={k} lambda2={ev[1]:.4f} lambda3={ev[2]:.4f} ratio={ev[1]/ev[2]:.4f}")
    else:
        print(f"cut={cut:.2f} E={E:2d} k={k} (disconnected, lambda2=0)")
