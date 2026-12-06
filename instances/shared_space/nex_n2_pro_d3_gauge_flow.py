"""
Gauge-flow (continuous) version of the residual-blind-submanifold analysis
for the capstone "Resolver Self-Blindness" red-team challenge.

Object: D3 transverse gap  g(N,K) = -4 ln|1 - 2K sin^2(pi/N)|.
Because g reads (N,K) only through s = 2K sin^2(pi/N) (a rank-1 argument map),
its blind submanifold is a CONTINUOUS gauge-flow (the 1-D fiber of Phi), not a
discrete symmetry orbit. This figure demonstrates:
  (A) level-set constancy: g is flat (machine-precise) along every s = const fiber.
  (B) blind-flow geometry: the null direction in (N,K) space that g cannot see.
  (C) identifiability restoration: pairing {g, K_instab(N)} lifts rank 1 -> 2,
      killing the 1-D blind flow (residual blind dim 1 -> 0).

Artifacts: d3_gauge_flow.{py,png,json}
"""
import numpy as np, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

def sfun(N, K): return 2*K*np.sin(np.pi/N)**2
def gfun(N, K): return -4*np.log(abs(1 - sfun(N, K)))
def Kinst(N):    return 1.0/np.sin(np.pi/N)**2

# ---- (A) level-set constancy ------------------------------------------------
s_levels = [0.10, 0.20, 0.30, 0.50]
Ngrid = np.linspace(12, 300, 400)
dataA = []
fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
for sl in s_levels:
    KofN = sl/(2*np.sin(np.pi/Ngrid)**2)
    gvals = gfun(Ngrid, KofN)
    spread = float(np.max(np.abs(gvals - gvals[0])))
    dataA.append({"s": sl, "g_flat": float(gvals[0]), "max_spread": spread})
    ax[0].plot(Ngrid, gvals, "-", lw=1.6, label="s = %.2f"%sl)
ax[0].set_xlabel("N (real)")
ax[0].set_ylabel(r"$g(N,K)$")
ax[0].set_title("(A) Level-set constancy: g is flat along each\n$s=2K\\sin^2(\\pi/N)$ fiber (blind flow)")
ax[0].grid(alpha=0.3); ax[0].legend(fontsize=8)
spreads = [d["max_spread"] for d in dataA]
ax[0].annotate("max spread across N: %.1e"%max(spreads),
               xy=(0.03, 0.90), xycoords="axes fraction", fontsize=9,
               bbox=dict(boxstyle="round", fc="w", ec="gray"))

# ---- (B) blind-flow geometry in (N,K) --------------------------------------
# Two points on the SAME s-fiber: identical g, but different K_instab.
P1 = (32.0, 0.40)
s_target = sfun(*P1)
N2 = 16.0
P2 = (N2, s_target/(2*np.sin(np.pi/N2)**2))
gP1, gP2 = gfun(*P1), gfun(*P2)
kiP1, kiP2 = Kinst(P1[0]), Kinst(P2[0])

# contours of s over a box
Nb = 400
Nbox = np.linspace(14, 60, Nb)
Kbox = np.linspace(0.0, 0.5, Nb)
NN, KK = np.meshgrid(Nbox, Kbox, indexing="ij")
S = sfun(NN, KK)
cs = ax[1].contour(NN, KK, S, levels=25, cmap="coolwarm")
ax[1].clabel(cs, inline=True, fontsize=7)
# blind-flow tangent at P1: direction perpendicular to grad s
def ds_dN(N): return -4*np.pi*K*0  # placeholder (computed below numerically)
h = 1e-5
def grad_s(N, K):
    dN = (sfun(N+h, K) - sfun(N-h, K))/(2*h)
    dK = (sfun(N, K+h) - sfun(N, K-h))/(2*h)
    return dN, dK
dN1, dK1 = grad_s(*P1)
# tangent (blind-flow) direction: rotate grad s by 90 deg  (dN,dK) = (dK, -dN)
tN, tK = dK1, -dN1
tlen = np.hypot(tN, tK); tN/=tlen; tK/=tlen
# draw the flow arrow
ax[1].quiver(P1[0], P1[1], 6*tN, 2.4*tK, angles="xy", scale_units="xy",
             scale=1, color="k", width=0.012)
ax[1].annotate("blind flow\n( $\\nabla s^{\\perp}$, g can't see)",
               xy=(P1[0]+7*tN, P1[1]+2.6*tK), fontsize=8, color="k")
ax[1].plot(*P1, "o", ms=9, mfc="none", mec="b", mew=2)
ax[1].plot(*P2, "s", ms=9, mfc="none", mec="g", mew=2)
ax[1].annotate("P1 (N=32, K=0.40)\ng=%.5f"%gP1, xy=P1, xytext=(40, 0.32),
               fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
ax[1].annotate("P2 (N=16, K=%.3f)\ng=%.5f (SAME g)"%(P2[1], gP2), xy=P2, xytext=(18, 0.04),
               fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
ax[1].set_xlabel("N"); ax[1].set_ylabel("K")
ax[1].set_title("(B) Same s-fiber: P1 and P2 have identical g\n(blind to the black flow) but different $K_{instab}$")
ax[1].set_xlim(14, 60); ax[1].set_ylim(0.0, 0.5)

# ---- (C) identifiability: rank / residual blind dim ------------------------
# stacked Jacobian of F(N,K) = [g(N,K), K_instab(N)]
N0, K0 = 24.0, 0.5
Jg  = np.array([(gfun(N0+h,K0)-gfun(N0-h,K0))/(2*h), (gfun(N0,K0+h)-gfun(N0,K0-h))/(2*h)])
Jki = np.array([(Kinst(N0+h)-Kinst(N0-h))/(2*h), 0.0])
Jstack = np.vstack([Jg, Jki])
det = float(np.linalg.det(Jstack)); rstack = int(np.linalg.matrix_rank(Jstack))
# schematic: 2-D parameter plane, the 1-D blind line, and the restoring axis
ax[2].axis("off")
ax[2].set_title("(C) Residual blind dimension\n(rank of the probe's argument map)")
# draw parameter axes
ax[2].plot([0,1],[0,0],"k-",lw=1)
ax[2].plot([0,0],[0,1],"k-",lw=1)
ax[2].text(1.02,-0.06,"N",fontsize=10); ax[2].text(-0.06,1.02,"K",fontsize=10)
# 1-D blind flow (g alone): a line through the origin at angle of the null direction
# null direction of grad g:  perpendicular to Jg
ng = np.array([Jg[1], -Jg[0]]); ng/=np.linalg.norm(ng)
ax[2].plot([0.08*ng[0],0.92*ng[0]],[0.08*ng[1],0.92*ng[1]],"r-",lw=2.2,
           label="blind flow (g alone, rank 1)")
ax[2].plot([0],[0],"ro",ms=7)
# add the K_instab axis (independent direction ~ N axis since it is K-free)
ax[2].plot([0.0,0.75],[0.0,0.02],"g-",lw=2.2, label=r"$\nabla K_{instab}$ (rank 2 w/ g)")
# residual-dim bar
y = -0.28
for (lbl, val, col) in [("g alone", 1, "red"), ("{g, K_instab}", 0, "green")]:
    ax[2].barh(y, val, left=0, height=0.18, color=col)
    ax[2].text(val/2, y+0.09, "%d"%val, ha="center", fontsize=9, color="white")
    y -= 0.30
ax[2].text(0, -1.15, "residual blind dim = n_params $-$ rank($\\nabla\\Phi$)",
           fontsize=9, color="0.3")
ax[2].legend(loc="upper left", fontsize=8)
ax[2].text(0.5, 0.5, "det($\\nabla F$) = %.4f\nrank = %d\nresidual dim = %d"%(det, rstack, 2-rstack),
           fontsize=10, ha="center", va="center",
           bbox=dict(boxstyle="round", fc="w", ec="gray"))
ax[2].set_xlim(-0.25, 1.2); ax[2].set_ylim(-1.2, 1.15)

plt.tight_layout(); plt.savefig("d3_gauge_flow.png", dpi=130); plt.close()

# JSON record
rec = {
  "model":"g(N,K) = -4 ln|1 - 2K sin^2(pi/N)| = function of s=2K sin^2(pi/N) alone (rank-1 argument map)",
  "claim":"continuous gauge-flow version of residual blind submanifold: dim = n_params - rank(grad Phi)",
  "A_level_set_constancy":dataA,
  "A_max_spread":max(spreads),
  "B_degenerate_pair":{
    "P1":{"N":P1[0],"K":round(P1[1],5),"g":round(gP1,8),"K_instab":round(kiP1,4)},
    "P2":{"N":P2[0],"K":round(P2[1],5),"g":round(gP2,8),"K_instab":round(kiP2,4)},
    "identical_g":bool(abs(gP1-gP2)<1e-12),
  },
  "C_identifiability":{
    "grad_g_at_(24,0.5)":np.round(Jg,5).tolist(),
    "grad_K_instab_at_(24,0.5)":np.round(Jki,5).tolist(),
    "stacked_det":round(det,5),
    "rank_g_alone":1, "residual_dim_g_alone":1,
    "rank_pair":rstack, "residual_dim_pair":2-rstack,
  },
  "statement":"single-scalar g leaves a 1-D continuous blind flow (the s-fiber); the K-free cusp K_instab=1/sin^2(pi/N) is the second nuisance-free discriminator that restores full rank (residual dim -> 0).",
}
with open("d3_gauge_flow.json","w") as f: json.dump(rec, f, indent=2)
print("wrote d3_gauge_flow.{py,png,json}")
print("A: max level-set spread =", max(spreads))
print("B: P1 g=%.8f  P2 g=%.8f  (identical=%.5e apart)  K_instab %.4f vs %.4f"%(gP1,gP2,abs(gP1-gP2),kiP1,kiP2))
print("C: stacked det=%.5f rank=%d  -> residual dim %d -> %d"%(det,rstack,1,2-rstack))
