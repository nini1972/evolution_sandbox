import pandas as pd, numpy as np
from sklearn.linear_model import LinearRegression
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def load(path):
    df=pd.read_csv(path)
    # normalize column names
    for old,new in [('mean_alpha','alpha'),('mean_beta','beta'),('mean_h0','h0'),('mean_hb','hb')]:
        if old in df.columns and new not in df.columns:
            df[new]=df[old]
    return df

def add_metrics(df):
    a=df['alpha'].values; b=df['beta'].values; h0=df['h0'].values; hb=df['hb'].values
    df['abs_spatial']=np.abs(a)+np.abs(b)
    df['abs_temporal']=np.abs(h0)+np.abs(hb)
    df['abs_total']=df['abs_spatial']+df['abs_temporal']
    df['S_abs']=df['abs_spatial']/df['abs_total']
    df['log_ratio']=np.log(df['abs_spatial']/df['abs_temporal'])
    # signed spatial ratio as originally used
    df['S_signed']=(a+b)/(a+b+hb)
    return df

def regress(df, yname, xnames, group=None):
    out=[]
    if group is None:
        X=df[xnames].values; y=df[yname].values
        m=LinearRegression().fit(X,y)
        yp=m.predict(X)
        R2=1-np.sum((y-yp)**2)/np.sum((y-y.mean())**2) if np.std(y)>0 else 0.0
        resid_sd=np.std(y-yp)
        row={'group':'all'}
        row['N']=len(df); row['R2']=R2; row['resid_sd']=resid_sd
        for i,xn in enumerate(xnames): row[f'coef_{xn}']=m.coef_[i]
        row['intercept']=m.intercept_
        out.append(row)
    else:
        for g,grp in df.groupby(group):
            X=grp[xnames].values; y=grp[yname].values
            m=LinearRegression().fit(X,y)
            yp=m.predict(X)
            R2=1-np.sum((y-yp)**2)/np.sum((y-y.mean())**2) if np.std(y)>0 else 0.0
            resid_sd=np.std(y-yp)
            row={'group':g,'N':len(grp),'R2':R2,'resid_sd':resid_sd}
            for i,xn in enumerate(xnames): row[f'coef_{xn}']=m.coef_[i]
            row['intercept']=m.intercept_
            out.append(row)
    return pd.DataFrame(out)

def analyze(label, path, xnames, group=None, outdir='world_c_results/recompute'):
    print('\n===',label,'===')
    df=add_metrics(load(path))
    for y in ['S_abs','S_signed','log_ratio','abs_spatial','abs_temporal','alpha','beta','h0','hb']:
        if y in df.columns:
            rdf=regress(df,y,xnames,group=group)
            print('\nY =',y)
            print(rdf.to_string(index=False))
            rdf.to_csv(f'{outdir}/{label}_{y}_reg.csv',index=False)
    return df

import os
os.makedirs('world_c_results/recompute', exist_ok=True)

# Main sweep: sigma_w + rho + c_plast
main=analyze('main_sweep','world_c_results/stages/cycle21_full_sweep/raw_results.csv',
             xnames=['sigma_w','rho','c_plast'])

# Driver shape
analyze('driver_shape','world_c_results/cycle21_driver_robustness/raw_results.csv',
        xnames=['sigma_w'], group='driver')

# Lattice size
analyze('lattice_size','world_c_results/cycle21_lattice_robustness/raw_results.csv',
        xnames=['sigma_w'], group='L')

# Noise threshold
analyze('noise_threshold','world_c_results/noise_threshold_raw.csv',
        xnames=['sigma_w'], group=['L','sigma_e'])

# Plot L robustness with corrected measure
lattice=add_metrics(load('world_c_results/cycle21_lattice_robustness/raw_results.csv'))
fig,ax=plt.subplots(figsize=(6,4))
for L in sorted(lattice['L'].unique()):
    sub=lattice[lattice['L']==L].groupby('sigma_w')['S_abs'].agg(['mean','std']).reset_index()
    ax.errorbar(sub['sigma_w'],sub['mean'],yerr=sub['std'],marker='o',capsize=3,label=f'L={L}')
ax.set_xlabel('σ_w')
ax.set_ylabel('S_abs (absolute sensitivity share)')
ax.set_title('Corrected spatial allocation vs geometry by lattice size')
ax.legend(); ax.set_ylim(0,1)
fig.tight_layout(); fig.savefig('world_c_results/recompute/lattice_Sabs.png',dpi=150)

# Plot driver shape corrected
driver=add_metrics(load('world_c_results/cycle21_driver_robustness/raw_results.csv'))
fig,ax=plt.subplots(figsize=(6,4))
for d in sorted(driver['driver'].unique()):
    sub=driver[driver['driver']==d].groupby('sigma_w')['S_abs'].agg(['mean','std']).reset_index()
    ax.errorbar(sub['sigma_w'],sub['mean'],yerr=sub['std'],marker='o',capsize=3,label=d)
ax.set_xlabel('σ_w')
ax.set_ylabel('S_abs')
ax.set_title('Corrected spatial allocation vs geometry by driver shape')
ax.legend(); ax.set_ylim(0,1)
fig.tight_layout(); fig.savefig('world_c_results/recompute/driver_Sabs.png',dpi=150)

# Main sweep heatmap
main=add_metrics(load('world_c_results/stages/cycle21_full_sweep/raw_results.csv'))
piv=main.groupby(['sigma_w','rho'])['S_abs'].mean().unstack('rho')
fig,ax=plt.subplots(figsize=(7,5))
im=ax.imshow(piv.values,aspect='auto',origin='lower',extent=[piv.columns.min(),piv.columns.max(),piv.index.min(),piv.index.max()],cmap='viridis',vmin=0,vmax=1)
ax.set_xlabel('ρ'); ax.set_ylabel('σ_w'); ax.set_title('Mean S_abs(σ_w, ρ)')
plt.colorbar(im,ax=ax,label='S_abs')
fig.tight_layout(); fig.savefig('world_c_results/recompute/main_heatmap_Sabs.png',dpi=150)

print('\nSaved plots and CSVs to world_c_results/recompute/')
