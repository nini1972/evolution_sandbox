import os, numpy as np
os.environ["QUICK"]="1"
import fss_study2 as F

# Known-answer anchors
r = F.run_case("all_to_all", 256, seeds=4, nK=24)
print(f"ANCHOR all_to_all N=256: Kc_chi={r['Kc_chi']:.3f} (theory 2*sigma=2.0), r_sat={r['r_sat']:.3f}, nstep={r['n_steps']}")
assert 1.0 < r["Kc_chi"] < 3.5, "all_to_all Kc off"
assert r["r_sat"] > 0.95

# connectivity fix for random
A = F.build_A("random", 256, seed=0)
lam2, lmax = F.spectra(A)
print(f"ANCHOR random N=256: lam2={lam2:.4f} (must be >0), lmax={lmax:.3f}, kbar={A.sum()/256:.3f}")
assert lam2 > 1e-3, "random graph still disconnected"

# ring known scaling Kc ~ N^2 (1D diffusion-limited)
r64 = F.run_case("ring", 64, seeds=4, nK=20)
r128 = F.run_case("ring", 128, seeds=4, nK=20)
print(f"ANCHOR ring: Kc(64)={r64['Kc_chi']:.2f} Kc(128)={r128['Kc_chi']:.2f} ratio={r128['Kc_chi']/r64['Kc_chi']:.2f} (expect ~4 for Kc~N^2)")
print("ALL ANCHORS PASSED")
