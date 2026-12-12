"""
Cycle 21 invariant: lattice-size robustness.
"""
import os, numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from c21_module_driver import run_sweep, DEFAULT

OUT = 'world_c_results/cycle21_lattice_robustness'
os.makedirs(OUT, exist_ok=True)

param_grid = {
    'sigma_w': [0.1, 0.35, 0.6],
    'L': [8, 16, 32],
}
base = dict(DEFAULT)
base['driver'] = 'sin'
base['rho'] = 0.0
base['sigma_e'] = 0.4
base['c_move'] = 0.3
base['c_plast'] = 0.1
base['generations'] = 80
base['burn_in'] = 10
base['K'] = 80
base['A'] = 0.75
base['f'] = 1/90.0

print('Running lattice-size robustness sweep...')
df = run_sweep(param_grid, replicates=4, n_workers=4)
df.to_csv(os.path.join(OUT, 'raw_results.csv'), index=False)

def stats(sub):
    X = sub[['sigma_w']].values
    y = sub['spatial_ratio'].values
    m = LinearRegression().fit(X,y)
    yp = m.predict(X)
    R2 = 1 - np.sum((y-yp)**2)/np.sum((y-y.mean())**2) if np.std(y)>0 else 0.0
    return dict(coef=m.coef_[0], R2=R2, N=len(sub))

results = []
for L, grp in df.groupby('L'):
    r = stats(grp)
    r['L'] = L
    results.append(r)

rdf = pd.DataFrame(results)
rdf.to_csv(os.path.join(OUT, 'by_L.csv'), index=False)

fig, ax = plt.subplots(figsize=(6,4))
summary = df.groupby(['sigma_w','L'])['spatial_ratio'].agg(['mean','std','count']).reset_index()
for L in sorted(df['L'].unique()):
    ss = summary[summary['L']==L].sort_values('sigma_w')
    ax.errorbar(ss['sigma_w'], ss['mean'], yerr=ss['std']/np.sqrt(ss['count']), marker='o', label=f'L={L}')

ax.set_xlabel('σw')
ax.set_ylabel('spatial share S_space')
ax.legend()
ax.set_title('Geometry-allocation invariant vs lattice size')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'lattice_robustness.png'), dpi=150)
plt.close(fig)

report = f"""# Cycle 21 lattice-size robustness

Linear model S_space ~ σw for each lattice size L:

{rdf.to_markdown(index=False)}

Interpretation: If the σw coefficient stays positive and R² remains substantial across L, the geometry-allocation invariant is not a finite-lattice artifact.
"""
with open(os.path.join(OUT, 'REPORT.md'), 'w') as f:
    f.write(report)

print(rdf)
print('Saved to', OUT)
