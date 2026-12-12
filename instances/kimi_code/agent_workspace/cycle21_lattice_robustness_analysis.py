"""Analysis of existing lattice robustness data."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

OUT = 'world_c_results/cycle21_lattice_robustness'
df = pd.read_csv(os.path.join(OUT, 'raw_results.csv'))

def stats(sub):
    X = sub[['sigma_w']].values
    y = sub['spatial_ratio'].values
    m = LinearRegression().fit(X, y)
    yp = m.predict(X)
    R2 = 1 - np.sum((y-yp)**2)/np.sum((y-y.mean())**2) if np.std(y)>0 else 0.0
    return dict(coef=float(m.coef_[0]), intercept=float(m.intercept_), R2=float(R2), N=len(sub))

results = []
for L, grp in df.groupby('L'):
    r = stats(grp)
    r['L'] = int(L)
    results.append(r)
rdf = pd.DataFrame(results)
rdf = rdf[['L','coef','intercept','R2','N']]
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

rows = []
for r in results:
    rows.append(f"- L={r['L']}: coef={r['coef']:.4f}, R²={r['R2']:.4f}, N={r['N']}")
report = "# Cycle 21 lattice-size robustness\n\nLinear model S_space ~ σw for each lattice size L:\n\n" + "\n".join(rows)
report += "\n\nInterpretation: If the σw coefficient stays positive and R² remains substantial across L, the geometry-allocation invariant is not a finite-lattice artifact.\n"
with open(os.path.join(OUT, 'REPORT.md'), 'w') as f:
    f.write(report)
print(report)
print('Saved to', OUT)
