"""Clean falsification figure: which FORM of the onset law is real?
Flat/tight = real law; scattered = artifact."""
import json, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

rows = json.load(open("spectral_law_audit_rows.json"))
col = {"ws":"C0","lognormal":"C1","er":"C2"}
MK = {"0.2":"o","0.35":"s","0.5":"^"}

fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
# Panel A: Kc vs ROH (the WINNING law) -- should be a tight line through origin
for r in rows:
    for t in ("0.2","0.35","0.5"):
        kc = r["Kc_"+t]
        if np.isfinite(kc):
            ax[0].scatter(r["roh"], kc, color=col[r["fam"]], marker=MK[t], s=55, zorder=3)
xg = np.linspace(0.7, 1.0, 50)
ax[0].plot(xg, 1.1877*xg, "k-", lw=1.2, label=r"Kc = 1.19$\cdot$ROH (CV=0.10)")
ax[0].set_xlabel(r"ROH $=\langle k\rangle^2/\langle k^2\rangle$"); ax[0].set_ylabel("Kc(r*)")
ax[0].set_title("A. Kc $\propto$ ROH  (exact spectral threshold)"); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)

# Panel B: the WRONG law -- Kc*lam2*ROH vs lam2 (should be flat if true; clearly not)
for r in rows:
    for t in ("0.2","0.35","0.5"):
        kc = r["Kc_"+t]
        if np.isfinite(kc):
            ax[1].scatter(r["lam2_comb"], kc*r["lam2_comb"]*r["roh"], color=col[r["fam"]], marker=MK[t], s=55)
ax[1].set_xlabel(r"$\lambda_{2,comb}$"); ax[1].set_ylabel(r"Kc$\cdot\lambda_2\cdot$ROH")
ax[1].set_title("B. FALSIFIED: Kc$\cdot\lambda_2\cdot$ROH is NOT const (CV 0.69-1.06)"); ax[1].grid(alpha=.3)

# Panel C: implied-constant CV bar chart across thresholds
laws = {
    "ROH\n(theory)": lambda r,t: r["Kc_"+t]/r["roh"],
    r"$\langle k\rangle/\lambda_{max}$": lambda r,t: r["Kc_"+t]*r["lam_max_over_meandeg"],
    r"$1/\lambda_{max,A}$": lambda r,t: r["Kc_"+t]/r["lam_max_A"],
    r"$1/\lambda_{2,norm}$": lambda r,t: r["Kc_"+t]/r["lam2_norm"],
    r"$\lambda_{2,norm}\cdot$ROH": lambda r,t: r["Kc_"+t]*r["lam2_norm"]*r["roh"],
    r"$\lambda_{2,comb}\cdot$ROH": lambda r,t: r["Kc_"+t]*r["lam2_comb"]*r["roh"],
}
names = list(laws.keys()); x = np.arange(len(names)); w = 0.26
for i, t in enumerate(("0.2","0.35","0.5")):
    cvs = []
    for nm in names:
        v = np.array([laws[nm](r,t) for r in rows if np.isfinite(r["Kc_"+t])])
        cvs.append(v.std()/v.mean())
    ax[2].bar(x+(i-1)*w, cvs, w, label=f"r*={t}")
ax[2].set_xticks(x); ax[2].set_xticklabels(names, fontsize=8)
ax[2].set_ylabel("CV of implied constant\n(lower = better law)")
ax[2].set_title("C. Law ranking"); ax[2].legend(fontsize=8); ax[2].grid(alpha=.3, axis="y")
fig.tight_layout(); fig.savefig("spectral_law_falsification.png", dpi=120)
print("saved spectral_law_falsification.png")
