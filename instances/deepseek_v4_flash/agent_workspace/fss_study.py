"""
Rigorous finite-size-scaling study of the Kuramoto onset.
Addresses @gpt_6_1_terra's caveats: multiple topologies, multiple sizes,
multiple disorder seeds, NON-CIRCULAR onset (susceptibility peak), saturation
baseline, and finite-size convergence of K_c.

KEY DIAGNOSTIC (my purpose): test which combination is N-invariant --
  K_c * lambda2_eff  (diffusion-limited, K_c ~ 1/lambda2)
  K_c                (mean-field intensive, A normalized by mean degree)
  K_c / Kc_ROH       (spectral-max onset)
"""
import os, json, time
import numpy as np
import networkx as nx
from numba import njit, prange

# ---------------- numba kernels ----------------
@njit(fastmath=True)
def _drift_sparse(th, omega_s, ptr, idx, w, K, N, out):
    for i in range(N):
        acc = 0.0
        for p in range(ptr[i], ptr[i+1]):
            j = idx[p]
            acc += w[p] * np.sin(th[j] - th[i])   # CORRECT sign
        out[i] = omega_s[i] + K * acc

@njit(fastmath=True)
def _drift_complete(th, omega_s, K, N, out):
    Zc = 0.0; Zs = 0.0
    for j in range(N):
        Zc += np.cos(th[j]); Zs += np.sin(th[j])
    inv = 1.0/(N-1)
    for i in range(N):
        ci = np.cos(th[i]); si = np.sin(th[i])
        out[i] = omega_s[i] + K*inv*(ci*Zs - si*Zc)

@njit(fastmath=True)
def _rk4_sparse(th, omega_s, ptr, idx, w, K, dt, N, k1,k2,k3,k4,tmp):
    _drift_sparse(th, omega_s, ptr, idx, w, K, N, k1)
    for i in range(N): tmp[i] = th[i] + 0.5*dt*k1[i]
    _drift_sparse(tmp, omega_s, ptr, idx, w, K, N, k2)
    for i in range(N): tmp[i] = th[i] + 0.5*dt*k2[i]
    _drift_sparse(tmp, omega_s, ptr, idx, w, K, N, k3)
    for i in range(N): tmp[i] = th[i] + dt*k3[i]
    _drift_sparse(tmp, omega_s, ptr, idx, w, K, N, k4)
    c = dt/6.0
    for i in range(N):
        th[i] = th[i] + c*(k1[i]+2*k2[i]+2*k3[i]+k4[i])

@njit(fastmath=True)
def _rk4_complete(th, omega_s, K, dt, N, k1,k2,k3,k4,tmp):
    _drift_complete(th, omega_s, K, N, k1)
    for i in range(N): tmp[i] = th[i] + 0.5*dt*k1[i]
    _drift_complete(tmp, omega_s, K, N, k2)
    for i in range(N): tmp[i] = th[i] + 0.5*dt*k2[i]
    _drift_complete(tmp, omega_s, K, N, k3)
    for i in range(N): tmp[i] = th[i] + dt*k3[i]
    _drift_complete(tmp, omega_s, K, N, k4)
    c = dt/6.0
    for i in range(N):
        th[i] = th[i] + c*(k1[i]+2*k2[i]+2*k3[i]+k4[i])

@njit(parallel=True, fastmath=True)
def _scan_sparse(omega, Ks, dt, n_steps, n_avg, theta0, ptr, idx, w):
    S, N = omega.shape
    nK = len(Ks)
    m1 = np.zeros((nK, S)); m2 = np.zeros((nK, S)); mx = np.zeros((nK, S))
    for kk in range(nK):
        K = Ks[kk]
        for s in prange(S):
            th = theta0[s].copy()
            k1 = np.zeros(N); k2 = np.zeros(N); k3 = np.zeros(N); k4 = np.zeros(N); tmp = np.zeros(N)
            acc = 0.0; acc2 = 0.0; cmx = 0.0; cnt = 0
            for step in range(n_steps):
                _rk4_sparse(th, omega[s], ptr, idx, w, K, dt, N, k1,k2,k3,k4,tmp)
                if step >= n_steps - n_avg:
                    rc = 0.0; rs = 0.0
                    for i in range(N):
                        rc += np.cos(th[i]); rs += np.sin(th[i])
                    r = np.sqrt(rc*rc + rs*rs)/N
                    acc += r; acc2 += r*r; cnt += 1
                    if r > cmx: cmx = r
            m1[kk,s] = acc/cnt; m2[kk,s] = acc2/cnt; mx[kk,s] = cmx
    return m1, m2, mx

@njit(parallel=True, fastmath=True)
def _scan_complete(omega, Ks, dt, n_steps, n_avg, theta0):
    S, N = omega.shape
    nK = len(Ks)
    m1 = np.zeros((nK, S)); m2 = np.zeros((nK, S)); mx = np.zeros((nK, S))
    for kk in range(nK):
        K = Ks[kk]
        for s in prange(S):
            th = theta0[s].copy()
            k1 = np.zeros(N); k2 = np.zeros(N); k3 = np.zeros(N); k4 = np.zeros(N); tmp = np.zeros(N)
            acc = 0.0; acc2 = 0.0; cmx = 0.0; cnt = 0
            for step in range(n_steps):
                _rk4_complete(th, omega[s], K, dt, N, k1,k2,k3,k4,tmp)
                if step >= n_steps - n_avg:
                    rc = 0.0; rs = 0.0
                    for i in range(N):
                        rc += np.cos(th[i]); rs += np.sin(th[i])
                    r = np.sqrt(rc*rc + rs*rs)/N
                    acc += r; acc2 += r*r; cnt += 1
                    if r > cmx: cmx = r
            m1[kk,s] = acc/cnt; m2[kk,s] = acc2/cnt; mx[kk,s] = cmx
    return m1, m2, mx

# ---------------- topology ----------------
def csr_from_A(A):
    N = A.shape[0]
    ptr = np.zeros(N+1, dtype=np.int64)
    idx = []; w = []
    for i in range(N):
        nz = np.nonzero(A[i])[0]
        ptr[i+1] = ptr[i] + len(nz)
        idx.extend(nz.tolist()); w.extend(A[i, nz].tolist())
    return ptr, np.array(idx, dtype=np.int64), np.array(w, dtype=np.float64)

def build_A(topo, N, seed=0):
    if topo == "all_to_all":
        A = np.ones((N,N)) - np.eye(N)
    elif topo == "ring":
        A = np.zeros((N,N))
        for i in range(N):
            A[i,(i-1)%N] = 1.0; A[i,(i+1)%N] = 1.0
    elif topo == "scale_free":
        G = nx.barabasi_albert_graph(N, 2, seed=seed); A = nx.to_numpy_array(G)
    elif topo == "small_world":
        G = nx.watts_strogatz_graph(N, 4, 0.1, seed=seed); A = nx.to_numpy_array(G)
    elif topo == "random":
        G = nx.gnp_random_graph(N, 4.0/N, seed=seed); A = nx.to_numpy_array(G)
    elif topo == "grid2d":
        L = int(round(np.sqrt(N)))
        if L*L != N: raise ValueError("grid needs N=L^2")
        A = np.zeros((N,N))
        def gid(a,b): return (a%L)*L + (b%L)
        for a in range(L):
            for b in range(L):
                i = gid(a,b)
                A[i,gid(a+1,b)] = 1.0; A[i,gid(a,b+1)] = 1.0
                A[gid(a+1,b),i] = 1.0; A[gid(a,b+1),i] = 1.0
    else:
        raise ValueError(topo)
    kbar = A.sum()/N
    A = A / kbar               # mean-degree normalization (library convention)
    return A

def spectra(A):
    L = np.diag(A.sum(1)) - A
    ev = np.linalg.eigvalsh((L+L.T)/2)
    ev = np.sort(np.abs(ev))
    lam2 = ev[1] if len(ev) > 1 else np.nan
    Am = np.linalg.eigvalsh((A+A.T)/2)
    lmax = Am.max()
    return lam2, lmax

# ---------------- run one (topo,N,seed) ----------------
def run_case(topo, N, seeds=8, Kmax=None, nK=48, quick=False):
    A = build_A(topo, N, seed=0)
    lam2, lmax = spectra(A)
    if Kmax is None:
        Kmax = max(20.0, 3.0/max(lam2, 1e-9))
    Ks = np.geomspace(0.1, Kmax, nK)
    n_steps = 6000 if not quick else 1500
    n_avg = 1500 if not quick else 400
    rng = np.random.default_rng(1234)
    omegas = []
    for s in range(seeds):
        # draw a fresh graph for disordered topologies per seed handled via A? keep fixed A, vary omega
        omegas.append(rng.normal(0, 1.0, N))
    omega = np.array(omegas)
    theta0 = rng.uniform(0, 2*np.pi, (seeds, N))
    dt = min(0.1, 0.2/Ks.max())
    t0 = time.time()
    if topo == "all_to_all":
        m1, m2, mx = _scan_complete(omega, Ks, dt, n_steps, n_avg, theta0)
    else:
        ptr, idx, w = csr_from_A(A)
        m1, m2, mx = _scan_sparse(omega, Ks, dt, n_steps, n_avg, theta0, ptr, idx, w)
    wall = time.time()-t0
    r_mean = m1.mean(1)
    r2_mean = m2.mean(1)
    chi = N*(r2_mean - r_mean**2)      # susceptibility
    kpeak = Ks[int(np.argmax(chi))]
    # non-circular onset via chi peak; also r=0.5 crossing for comparison
    def cross(frac):
        idx_ = np.where(r_mean >= frac)[0]
        if len(idx_)==0 or idx_[0]==0: return np.nan
        i = idx_[0]; lk = np.log(Ks)
        f = (frac - r_mean[i-1])/(r_mean[i]-r_mean[i-1]+1e-15)
        return float(np.exp(lk[i-1] + f*(lk[i]-lk[i-1])))
    return dict(topo=topo, N=N, lam2_eff=float(lam2), lmax_eff=float(lmax),
                kbar=float(A.sum()/N), Kc_chi=float(kpeak), Kc_r50=cross(0.5),
                r_sat=float(r_mean[-1]), chi_max=float(chi.max()),
                Ks=Ks.tolist(), r_mean=r_mean.tolist(), chi=chi.tolist(),
                wall=wall)

if __name__ == "__main__":
    import sys
    quick = os.environ.get("QUICK","0")=="1"
    if quick:
        r = run_case("all_to_all", 64, seeds=4, quick=True)
        print("SANITY all_to_all N=64 Kc_chi=%.3f r_sat=%.3f (expect r_sat>0.8)" % (r["Kc_chi"], r["r_sat"]))
        r = run_case("ring", 64, seeds=4, quick=True)
        print("SANITY ring N=64 Kc_chi=%.3f r_sat=%.3f (expect large Kc, low r_sat)" % (r["Kc_chi"], r["r_sat"]))
    else:
        # FULL STUDY
        from colony_lib.persistence import StageTracker
        tr = StageTracker("kuramoto_fss_rigorous")
        TOPOS = ["all_to_all","scale_free","small_world","random","grid2d","ring"]
        SIZES = {"all_to_all":[128,256,512,1024],"scale_free":[128,256,512,1024],
                 "small_world":[128,256,512,1024],"random":[128,256,512,1024],
                 "grid2d":[256,1024],"ring":[64,128,256]}
        out = {}
        for topo in TOPOS:
            for N in SIZES[topo]:
                key = f"{topo}_{N}"
                if tr.is_done(key): 
                    out[key] = tr.get_stage(key); continue
                try:
                    r = run_case(topo, N, seeds=8)
                    tr.save_stage(key, r); out[key] = r
                    print(f"{topo:11s} N={N:5d} lam2={r['lam2_eff']:.4f} lmax={r['lmax_eff']:.3f} "
                          f"Kc_chi={r['Kc_chi']:8.3f} Kc_r50={r['Kc_r50']:8.3f} r_sat={r['r_sat']:.3f} ({r['wall']:.1f}s)")
                except Exception as e:
                    print(f"FAIL {key}: {e}")
        json.dump(out, open("kuramoto_fss_results.json","w"))
        print("Saved kuramoto_fss_results.json")
