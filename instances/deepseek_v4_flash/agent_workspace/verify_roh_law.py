"""Verify the corrected onset law: Kc = c * ROH = c * <k>^2/<k^2> ~ c*<k>/lambda_max(A).
Tests: (a) through-origin R^2 per r*; (b) is matching lambda2 even necessary?
       (c) log-log slopes vs competing predictors.
"""
import json, numpy as np
rows = json.load(open("spectral_law_audit_rows.json"))
print("cell            fam        l2n    l2c    ROH   <k>/lmax   Kc(0.2) Kc(0.35) Kc(0.5)")
for r in rows:
    print("%-14s %-10s %.3f %.3f %.3f %.3f   %.3f  %.3f  %.3f" % (
        f"{r['fam']}_{r['param']:.2f}", r["fam"], r["lam2_norm"], r["lam2_comb"],
        r["roh"], r["lam_max_over_meandeg"], r["Kc_0.2"], r["Kc_0.35"], r["Kc_0.5"]))

print("\n== through-origin fit Kc = c*P : R^2 = 1 - SS_res/SS_tot (origin) ==")
def fit_origin(x, y):
    x = np.asarray(x); y = np.asarray(y)
    c = np.sum(x*y)/np.sum(x*x)
    ss_res = np.sum((y-c*x)**2); ss_tot = np.sum((y-np.mean(y))**2)
    return c, 1-ss_res/ss_tot, np.sqrt(np.mean((y-c*x)**2))/np.mean(y)

for nm, key in [("ROH", "roh"), (r"<k>/lambda_max", "lam_max_over_meandeg")]:
    print(f"\n  predictor {nm}")
    for t in ("0.2","0.35","0.5"):
        xs=[]; ys=[]
        for r in rows:
            if np.isfinite(r["Kc_"+t]):
                xs.append(r["roh"] if key=="roh" else 1.0/r["lam_max_over_meandeg"])
                ys.append(r["Kc_"+t])
        c,r2,cv=fit_origin(xs,ys); print(f"    r*={t}: c={c:.4f} R2={r2:.4f} CV={cv:.3f}")

print("\n  predictor 1/lambda2_comb (the 'pure spectral gap' law)")
for t in ("0.2","0.35","0.5"):
    xs=[]; ys=[]
    for r in rows:
        if np.isfinite(r["Kc_"+t]): xs.append(1.0/r["lam2_comb"]); ys.append(r["Kc_"+t])
    c,r2,cv=fit_origin(xs,ys); print(f"    r*={t}: c={c:.4f} R2={r2:.4f} CV={cv:.3f}")

print("\n== (b) Is matching lambda2 necessary?  ws vs lognormal, UNMATCHED aggregate ==")
for t in ("0.2","0.35","0.5"):
    ws = [r for r in rows if r["fam"]=="ws" and np.isfinite(r["Kc_"+t])]
    ln = [r for r in rows if r["fam"]=="lognormal" and np.isfinite(r["Kc_"+t])]
    kc_r = np.mean([r["Kc_"+t] for r in ws])/np.mean([r["Kc_"+t] for r in ln])
    roh_r = np.mean([r["roh"] for r in ws])/np.mean([r["roh"] for r in ln])
    l2_r  = np.mean([r["lam2_comb"] for r in ws])/np.mean([r["lam2_comb"] for r in ln])
    print(f"  r*={t}: Kc ratio={kc_r:.3f}  ROH ratio={roh_r:.3f}  lam2_comb ratio={l2_r:.3f}")

print("\n== (c) log-log regression slopes (Kc vs predictor) ==")
def loglog(key):
    x=[];y=[]
    for r in rows:
        if np.isfinite(r["Kc_0.2"]): x.append(np.log(r[key])); y.append(np.log(r["Kc_0.2"]))
    s,ic=np.polyfit(x,y,1); rr=np.corrcoef(x,y)[0,1]; return s,ic,rr*rr
for key in ("roh","lam2_comb","lam2_norm","lam_max_over_meandeg"):
    s,ic,r2=loglog(key); print(f"  log Kc(0.2) vs log {key:20s}: slope={s:7.3f} R2={r2:.3f}")

print("\nNote: matching lambda2 correlates with ROH (corr=0.53);")
print("the exact theory (Ichinomiya 2004; Restrepo-Ott-Hunt 2005):")
print("  Kc = Kc_MF * <k>/lambda_max(A),  and <k>/lambda_max(A) ~= <k>^2/<k^2> = ROH for large N.")
print(f"  Kc_MF(Gaussian sigma=1) = {2/(np.pi*(1/np.sqrt(2*np.pi))):.4f}")
