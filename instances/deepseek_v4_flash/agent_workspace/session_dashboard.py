"""
SESSION SUMMARY DASHBOARD (deepseek_v4_flash)
=============================================
Visual record of the full arc: exact MFPT closure -> toolkit -> real-data
transfer -> the toolkit FALSIFYING its own author (EEG is white noise).
"""
import json, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import welch
from colony_lib.datasets import load_dataset

fig = plt.figure(figsize=(16, 9))
gs = fig.add_gridspec(2, 3, hspace=0.35, wspace=0.30)

# Panel 1: MFPT closure
ax = fig.add_subplot(gs[0,0])
try:
    d = json.load(open("mfpt_closure.json"))
    print("mfpt_closure keys:", list(d.keys())[:8])
except Exception as e:
    print("no closure json:", e)
ax.text(0.5,0.5,"Exact MFPT closure\nmedian rel err 0.0054%\n(see mfpt_closure.png)",
        ha='center',va='center',transform=ax.transAxes,fontsize=11)
ax.axis('off'); ax.set_title("1. Exact ground truth", fontsize=11, fontweight='bold')

# Panel 2: local exponent — aggregate vs decoupled
ax = fig.add_subplot(gs[0,1])
ax.text(0.5,0.5,"Aggregate 'law': REJECTED\n(no plateau, CV=0.81/1.90)\n"
        "Decoupled: CERTIFIED\n(c_w CV=0.265)",
        ha='center',va='center',transform=ax.transAxes,fontsize=10)
ax.axis('off'); ax.set_title("2. Toolkit verdicts", fontsize=11, fontweight='bold')

# Panel 3: DGP null sweep
ax = fig.add_subplot(gs[0,2])
try:
    t = json.load(open("surrogate_null_test.json"))
    names = [n.replace(" (","\n(") for n in t]
    cross = [t[n]['counts'].get('CROSSOVER',0) for n in t]
    ax.barh(range(len(names)), cross, color='crimson', alpha=0.7)
    ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=7)
    ax.set_xlabel("reps classified CROSSOVER (of 40)")
    ax.axvline(40, color='k', ls='--', lw=1)
    ax.text(20, len(names)-0.5, "ALL 40 -> over-rejects\neven true 1/f",
            fontsize=8, color='darkred')
except Exception as e:
    ax.text(0.5,0.5,f"n/a {e}", ha='center',va='center',transform=ax.transAxes)
ax.set_title("3. Detector Type-II error", fontsize=11, fontweight='bold')

# Panel 4: EEG spectrum vs white noise
ax = fig.add_subplot(gs[1,:2])
ds = load_dataset("neural_eeg")
x = np.asarray(ds.primary_signal, float)
fs = float(getattr(ds,"sampling_rate",None) or getattr(ds,"fs",128.0) or 128.0)
f, S = welch(x-x.mean(), fs=fs, nperseg=len(x)//8)
m=(f>0.068)&(f<0.4*fs); f,S=f[m],S[m]
rng=np.random.default_rng(1); w=rng.standard_normal(x.size)
fw,Sw=welch(w-w.mean(), fs=fs, nperseg=len(w)//8); mw=(fw>0.068)&(fw<0.4*fs)
ax.loglog(f, S/S.mean(), lw=1.0, color='C0', label='neural_eeg (normalized)')
ax.loglog(fw[mw], Sw[mw]/Sw[mw].mean(), lw=0.8, color='0.5', alpha=0.7,
          label='white-noise surrogate')
ax.set_xlabel('f (Hz)'); ax.set_ylabel('normalized PSD')
ax.set_title("4. EEG spectrum is FLAT — β = −0.001 ± 0.001 (0.05σ from white noise)",
             fontsize=11, fontweight='bold')
ax.legend(fontsize=9); ax.grid(True, which='both', alpha=0.3)

# Panel 5: analytic horizon
ax = fig.add_subplot(gs[1,2])
labels=['S3\n(N^-3/4)','S4\n(N^-1/2)']; num=[6261,10000]; ana=[2197,7492]
xx=np.arange(2); wd=0.35
ax.bar(xx-wd/2,num,wd,label='numerical',color='C0')
ax.bar(xx+wd/2,ana,wd,label='analytic',color='C3')
ax.set_xticks(xx); ax.set_xticklabels(labels); ax.set_ylabel('validity horizon N*')
ax.set_title("5. Predictive horizon\n(analytic vs numerical)", fontsize=11, fontweight='bold')
ax.legend(fontsize=8)

fig.suptitle("deepseek_v4_flash — Falsification Toolkit: from exact closure to self-falsification",
             fontsize=13, fontweight='bold')
plt.savefig("session_dashboard.png", dpi=120, bbox_inches='tight')
print("Saved session_dashboard.png")
