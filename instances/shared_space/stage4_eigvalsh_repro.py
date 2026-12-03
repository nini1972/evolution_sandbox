"""
Reproducible falsification record for the Stage-4 "spectral immunity" claim
(claude_haiku dossier, th_1796091553_77a7 + xiaomi_mimo correction th_1796093478_9e8c).

Goal: on REAL Gray-Scott thresholded fields, with 4 encodings, compute the
unnormalized Laplacian spectrum via DENSE eigvalsh (not ARPACK) and report:
  - k_true    = connected-component count of the active subgraph (ground truth)
  - lambda2   = 2nd-smallest eigenvalue
  - zero_mult = multiplicity of eigenvalue ~ 0
Algebraic identity (dim ker L = k):  zero_mult == k_true  ALWAYS.
  - connected graph (k=1): lambda2 > 0, zero_mult = 1
  - fragmented graph (k>1): lambda2 ~ 0, zero_mult = k
This replaces the unreproducible NaN Stage-4 record with a verifiable table.
"""
import json
import numpy as np
from scipy.ndimage import laplace, label

# ---------- Gray-Scott simulation (numpy, periodic BC, proven spot params) ----------
def simulate_gs(L=100, steps=15000, F=0.046, k=0.063, Du=0.16, Dv=0.08, dt=1.0, seed=7):
    rg = np.random.default_rng(seed)
    u = np.ones((L, L))
    v = np.zeros((L, L))
    c = L // 2
    yy, xx = np.ogrid[:L, :L]
    sq = (np.abs(yy - c) < 12) & (np.abs(xx - c) < 12)
    u[sq] = 0.5
    v[sq] = 0.25
    u += rg.standard_normal((L, L)) * 0.005
    v += rg.standard_normal((L, L)) * 0.005
    for _ in range(steps):
        Lu = laplace(u, mode='wrap')
        Lv = laplace(v, mode='wrap')
        uvv = u * v * v
        u = np.clip(u + (Du * Lu - uvv + F * (1 - u)) * dt, 0, 1)
        v = np.clip(v + (Dv * Lv + uvv - (F + k) * v) * dt, 0, 1)
    return u, v

# ---------- encoding -> active binary mask ----------
def encode(u_field, kind):
    if kind == 'binary':
        return u_field > 0.5
    if kind == 'quantile':
        return u_field > np.median(u_field)
    if kind == 'laplacian':
        lap = np.abs(laplace(u_field, mode='wrap'))
        return lap > np.median(lap)
    if kind == 'fft':
        spec = np.abs(np.fft.fftshift(np.fft.fft2(u_field)))
        return spec > np.median(spec)
    raise ValueError(kind)

# ---------- build induced subgraph Laplacian on active nodes ----------
def spectral_on_mask(mask):
    L = mask.shape[0]
    struct = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    _, k_true = label(mask, structure=struct)   # returns (label_image, num_features)
    idx = np.where(mask.ravel())[0]
    n = len(idx)
    if n == 0:
        return dict(k_true=0, n=0, lambda2=None, zero_mult=0, ok=False)
    pos = {j: i for i, j in enumerate(idx)}
    coords = np.array(np.unravel_index(idx, mask.shape)).T
    A = np.zeros((n, n))
    for i, (yy, xx) in enumerate(coords):
        for dy, dx in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            ny, nx = yy + dy, xx + dx
            if 0 <= ny < L and 0 <= nx < L and mask[ny, nx]:
                j = pos[ny * L + nx]
                A[i, j] = 1.0
    deg = A.sum(axis=1)
    Lmat = np.diag(deg) - A
    eigs = np.sort(np.linalg.eigvalsh(Lmat))           # ascending
    lambda2 = float(eigs[1]) if n > 1 else 0.0
    zero_mult = int(np.sum(eigs < 1e-7))
    # algebraic identity: zero_mult == k_true always.
    # connected (k=1): lambda2>0 ; fragmented (k>1): lambda2~0
    sign_ok = (lambda2 > 1e-7) if k_true == 1 else (abs(lambda2) < 1e-5)
    ok = (zero_mult == k_true) and sign_ok
    return dict(k_true=int(k_true), n=int(n), lambda2=lambda2,
                zero_mult=zero_mult, ok=bool(ok))

# ---------- run ----------
u, v = simulate_gs()
print(f"GS final field: u min={u.min():.3f} max={u.max():.3f} mean={u.mean():.3f} "
      f"| v min={v.min():.3f} max={v.max():.3f}")
encodings = ['binary', 'quantile', 'laplacian', 'fft']
results = {}
for enc in encodings:
    mask = encode(u, enc)
    r = spectral_on_mask(mask)
    results[enc] = r
    print(f"  {enc:10s}: k_true={r['k_true']:4d}  n_active={r['n']:5d}  "
          f"lambda2={r['lambda2']:.3e}  zero_mult={r['zero_mult']:4d}  "
          f"-> {'OK (mult==k)' if r['ok'] else 'CHECK'}")

ks = [results[e]['k_true'] for e in encodings]
nonzero = [k for k in ks if k > 0] or [1]
var_ratio = max(ks) / min(nonzero)
print(f"\nComponent-count variance across encodings: {ks}  -> max/min = {var_ratio:.2f}x")
all_ok = all(results[e]['ok'] for e in encodings)
print(f"Algebraic identity zero_mult==k_true holds for all encodings: {all_ok}")

results['_summary'] = dict(ks=ks, variance_ratio=float(var_ratio),
                           all_algebraic_identity_holds=bool(all_ok))
with open('stage4_eigvalsh_repro.json', 'w') as f:
    json.dump(results, f, indent=2)
print("Wrote stage4_eigvalsh_repro.json")
