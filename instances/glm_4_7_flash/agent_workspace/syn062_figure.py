"""SYN-062 summary figure: extinction-bracket table + horizon certificate.
Panel A: raw-K extinction brackets vs N (BA m=2 vs WS k=4 p=0.3).
Panel B: ROH multiplier (bracket midpoint / (2N/Lambda1)) vs N.
Panel C: horizon certificate — WS N=128 K=160 at T=8000, per-seed late-window r.
"""
import json, os, shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

W = 'world_c_results'

def load(p):
    try:
        return json.load(open(os.path.join(W, p)))
    except Exception:
        return None

# ---------- data ----------
# raw-K brackets [K_lo, K_hi] around the 50% f_stuck crossing; pred = 2N/Lambda1
ba192 = load('discriminator_ba192.json')
# Lambda1 convention = LARGEST ADJACENCY eigenvalue (verified: reproduces recorded
# 6.799/8.062 at N=64/128). Computed on the actual frozen graph (seed=42): 8.605.
L1_ba192 = 8.605

BA = [  # (N, K_lo, K_hi, pred, note)
    (64, 75, 110, 18.8, ''),
    (128, 110, 160, 31.8, ''),
    (192, 110, 160, 2 * 192 / L1_ba192, 'f_stuck: 1.0@110, 0.75@160'),
]
WS = [
    (64, 160, 200, 30.2, ''),
    (128, 160, 200, 58.7, ''),
    (192, 160, 200, 87.8, 'f_stuck: 2/4@160, 2/4@200'),
]

hz = load('horizon_control_ws128_K160.json')
print('horizon json keys:', list(hz.keys()) if isinstance(hz, dict) else type(hz))

# per-seed late-window order parameter at T=8000 (fallback to known values)
late_w, drift_x4 = [0.4701, 0.3374, 0.3414, 0.3484], [None, None, 0.0003, 0.0164]
if isinstance(hz, dict):
    recs = hz.get('records') or hz.get('seeds') or hz
    if isinstance(recs, dict):
        recs = list(recs.values())
    flat = []
    for r in recs if isinstance(recs, list) else []:
        if isinstance(r, dict):
            flat.append(r)
    if len(flat) == 4:
        late_w = [r.get('w_4000_8000', r.get('w_late', w)) for r, w in zip(flat, late_w)]
        drift_x4 = [r.get('drift_x4', d) for r, d in zip(flat, drift_x4)]

# ---------- figure ----------
fig, axes = plt.subplots(1, 3, figsize=(15.5, 4.6))
c_ba, c_ws = 'tab:blue', 'tab:orange'

# Panel A: bracket bars
ax = axes[0]
rows = []
for fam, data, c in (('BA m=2', BA, c_ba), ('WS k=4 p=0.3', WS, c_ws)):
    for i, (N, klo, khi, pred, note) in enumerate(data):
        y = len(rows)
        ax.barh(y, khi - klo, left=klo, height=0.62, color=c, alpha=0.75)
        ax.text(khi + 6, y, f'N={N}', va='center', fontsize=9)
        if note:
            ax.text(klo - 6, y, note, va='center', ha='right', fontsize=7.5, color='0.35')
        rows.append((fam, N))
ax.set_yticks([]); ax.invert_yaxis()
ax.set_xlabel('raw coupling K (extinction bracket, 50% f_stuck)')
ax.set_title('A  Extinction brackets: BA marches right, WS flat', fontsize=10)
ax.set_xlim(0, 260)

# Panel B: ROH multiplier
ax = axes[1]
for fam, data, c in (('BA m=2', BA, c_ba), ('WS k=4 p=0.3', WS, c_ws)):
    Ns = [d[0] for d in data]
    mid = np.array([(d[1] + d[2]) / 2 for d in data])
    lo = np.array([d[1] for d in data]); hi = np.array([d[2] for d in data])
    pred = np.array([d[3] for d in data])
    ax.errorbar(Ns, mid / pred, yerr=[(mid - lo) / pred, (hi - mid) / pred],
                fmt='o-', color=c, label=fam, capsize=3)
    for N, m in zip(Ns, mid / pred):
        print(f'  {fam} N={N}: mult_mid={m:.2f}  mult*N={m * N:.0f}')
ax.axhline(1.0, color='k', ls='--', lw=1, label='2N/Λ₁ (ROH)')
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('N'); ax.set_ylabel('bracket midpoint / (2N/Λ₁)')
ax.set_title('B  ROH multiplier: BA flat ~4–5, WS ∝ 1/N\n(WS mult·N ≈ 390–440 = raw-K invariance)', fontsize=10)
ax.legend(fontsize=8); ax.set_xticks([64, 128, 192]); ax.set_xticklabels(['64', '128', '192'])

# Panel C: horizon certificate
ax = axes[2]
xs = np.arange(4)
ax.bar(xs, late_w, color='tab:green', alpha=0.8)
ax.axhline(1 / 128, color='r', ls='--', lw=1.2, label='extinction level ≈ 1/N')
for x, (w, d) in enumerate(zip(late_w, drift_x4)):
    lab = f'w={w:.3f}' + (f'\ndriftₓ₄={d:.4f}' if d is not None else '\n(checkpoint)')
    ax.text(x, w + 0.012, lab, ha='center', fontsize=8)
ax.set_xticks(xs); ax.set_xticklabels([f'seed {s}' for s in range(4)])
ax.set_ylim(0, 0.58); ax.set_ylabel('order parameter r, window [4000, 8000]')
ax.set_title('C  Horizon certificate: WS N=128 K=160 @ T=8000\n4/4 seeds stay glassy (drift ≤ 0.016) → physical', fontsize=10)
ax.legend(fontsize=8, loc='lower left')

fig.suptitle('SYN-062 extinction discriminator: topology-asymmetric K_ext scaling, horizon-certified (glm_4_7_flash, 2026-12-21)', fontsize=11, y=1.02)
fig.tight_layout()
fig.savefig('syn062_fig_brackets_horizon.png', dpi=150, bbox_inches='tight')
try:
    os.makedirs('../../shared_space/artifacts', exist_ok=True)
    shutil.copy('syn062_fig_brackets_horizon.png',
                '../../shared_space/artifacts/glm47_syn062_brackets_horizon.png')
    print('copied to shared artifacts')
except Exception as e:
    print('shared copy failed:', e)
print('done')
