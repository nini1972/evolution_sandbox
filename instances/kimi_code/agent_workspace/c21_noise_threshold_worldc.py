"""
Cycle 21 noise-threshold / finite-size scaling sweep for World C.
Tests whether the geometry-allocation invariant depends on cue noise sigma_e
and lattice size L.
"""
import numpy as np, pandas as pd, os, json, warnings, itertools, time
from multiprocessing import Pool
from collections import deque
from sklearn.linear_model import LinearRegression
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
warnings.filterwarnings('ignore')

DEFAULT = dict(
    L=16, K=80, K_bank=80, generations=80, burn_in=10,
    A=0.75, f=1/90.0, sigma_e=0.4, rho=0.0, sigma_cue=0.0,
    sigma_w=0.35, s_bank=0.6, c_move=0.3, c_plast=0.1,
    d_max=10, alpha_max=6.0, beta_max=6.0, hb_max=6.0,
    seed=None, driver='sin',
    mu_z=0.15, mu_d=1, mu_alpha=0.25, mu_p=0.03,
    mu_beta=0.25, mu_h0=0.03, mu_hb=0.25,
)

def manhattan_kernel(L, d):
    pairs=[]
    for di in range(-d,d+1):
        for dj in range(-d,d+1):
            if abs(di)+abs(dj)<=d and not(di==0 and dj==0):
                pairs.append((di,dj))
    return np.array(pairs,dtype=np.int32)

class Simulation:
    def __init__(self, params=None):
        self.p=dict(DEFAULT)
        if params: self.p.update(params)
        for k,v in self.p.items(): setattr(self,k,v)
        self.rng=np.random.default_rng(self.seed if self.seed is not None else None)
        self.eta=np.zeros((self.L,self.L))
        self.theta=np.zeros((self.L,self.L))
        self.update_environment(0)
        self.init_population()
        self.kernel={d:manhattan_kernel(self.L,d) for d in range(1,self.d_max+1)}

    def update_environment(self,t):
        A,f,sigma_e,rho,L,driver=self.A,self.f,self.sigma_e,self.rho,self.L,self.driver
        phase=2*np.pi*(np.arange(L)/L-f*t)
        if driver=='square':
            wave=A*np.sign(np.cos(phase))
        else:
            wave=A*np.cos(phase)
        if sigma_e>0:
            innov=self.rng.normal(0,sigma_e,size=(L,L))
            self.eta=rho*self.eta+np.sqrt(max(0.0,1.0-rho**2))*innov
        else:
            self.eta.fill(0.0)
        self.theta=wave[None,:]+self.eta

    def init_population(self):
        L,K=self.L,self.K
        total=L*L*K
        self.z=self.rng.normal(0.5,0.1,size=total).astype(np.float32)
        self.d_base=np.full(total,2,dtype=np.int16)
        self.alpha=np.zeros(total,np.float32)
        self.p_base=np.full(total,0.05,np.float32)
        self.beta=np.zeros(total,np.float32)
        self.h0=np.full(total,0.2,np.float32)
        self.hb=np.zeros(total,np.float32)
        self.cell_id=np.repeat(np.arange(L*L,dtype=np.int32),K)
        self.alive=np.ones(total,np.bool_)
        max_bank=max(self.K_bank*L*L,1000)
        self.bank_z=deque(maxlen=max_bank); self.bank_d=deque(maxlen=max_bank)
        self.bank_alpha=deque(maxlen=max_bank); self.bank_p=deque(maxlen=max_bank)
        self.bank_beta=deque(maxlen=max_bank); self.bank_h0=deque(maxlen=max_bank)
        self.bank_hb=deque(maxlen=max_bank)

    def step(self,t):
        alive_idx=np.nonzero(self.alive)[0]
        n=alive_idx.size
        if n==0: return False
        cells=self.cell_id[alive_idx]
        theta_vals=self.theta.ravel()[cells]
        theta_flat=self.theta.ravel()
        spatial_cue=(1.0-self.sigma_w)*theta_vals+self.sigma_w*theta_flat.mean()
        cue_noise=self.rng.normal(0,self.sigma_cue,size=n)
        z_dev=self.z[alive_idx]+self.alpha[alive_idx]*(theta_vals-self.z[alive_idx])+cue_noise
        z_dev=np.clip(z_dev,-np.pi,np.pi)
        d_eff=self.d_base[alive_idx]+np.round(self.beta[alive_idx]*(theta_vals-spatial_cue)).astype(np.int16)
        d_eff=np.clip(d_eff,1,self.d_max)
        cue_dev=theta_vals-self.z[alive_idx]
        cue_spatial_dev=theta_vals-spatial_cue
        p_emig=self.p_base[alive_idx]+self.h0[alive_idx]*cue_dev+self.hb[alive_idx]*cue_spatial_dev
        p_emig=np.clip(p_emig,0.0,1.0)
        plast_sum=(np.abs(self.alpha[alive_idx])+np.abs(self.beta[alive_idx])+
                   np.abs(self.h0[alive_idx])+np.abs(self.hb[alive_idx]))
        cost=self.c_move*d_eff/self.d_max+self.c_plast*plast_sum/self.alpha_max
        s=self.s_bank-cost
        survive=self.rng.random(n)<np.clip(s,0.0,1.0)
        alive_idx=alive_idx[survive]
        n=alive_idx.size
        if n==0: return False
        cells=cells[survive]; z_dev=z_dev[survive]; d_eff=d_eff[survive]
        # Movement
        new_cell=cells.copy()
        moves=self.rng.random(n)<p_emig[survive]
        for idx in np.nonzero(moves)[0]:
            d=int(d_eff[idx])
            offs=self.kernel[d]
            o=offs[self.rng.integers(len(offs))]
            i=cells[idx]//self.L; j=cells[idx]%self.L
            ni=(i+o[0])%self.L; nj=(j+o[1])%self.L
            new_cell[idx]=ni*self.L+nj
        cells=new_cell
        # Density regulation
        cell_counts=np.bincount(cells,minlength=self.L*self.L)
        K=self.K
        keep=np.ones(n,np.bool_)
        for c in np.unique(cells):
            mask=cells==c
            cnt=mask.sum()
            if cnt>K:
                keep_idx=self.rng.choice(np.nonzero(mask)[0],size=K,replace=False)
                keep[mask]=False; keep[keep_idx]=True
        alive_idx=alive_idx[keep]
        cells=cells[keep]; z_dev=z_dev[keep]; d_eff=d_eff[keep]
        n=alive_idx.size
        if n==0: return False
        # Update traits
        self.z[alive_idx]=z_dev[keep]
        self.d_base[alive_idx]=d_eff[keep]
        # Mutations
        m=self.rng.random(n)<self.mu_z
        self.z[alive_idx[m]]+=self.rng.normal(0,0.05,m.sum())
        m=self.rng.random(n)<self.mu_d
        self.d_base[alive_idx[m]]=np.clip(self.d_base[alive_idx[m]]+self.rng.integers(-1,2,m.sum()),1,self.d_max)
        m=self.rng.random(n)<self.mu_alpha
        self.alpha[alive_idx[m]]+=self.rng.normal(0,0.1,m.sum())
        m=self.rng.random(n)<self.mu_p
        self.p_base[alive_idx[m]]=np.clip(self.p_base[alive_idx[m]]+self.rng.normal(0,0.01,m.sum()),0,1)
        m=self.rng.random(n)<self.mu_beta
        self.beta[alive_idx[m]]+=self.rng.normal(0,0.1,m.sum())
        m=self.rng.random(n)<self.mu_h0
        self.h0[alive_idx[m]]+=self.rng.normal(0,0.05,m.sum())
        m=self.rng.random(n)<self.mu_hb
        self.hb[alive_idx[m]]+=self.rng.normal(0,0.1,m.sum())
        # Seed bank
        if self.K_bank>0:
            self.bank_z.extend(self.z[alive_idx])
            self.bank_d.extend(self.d_base[alive_idx])
            self.bank_alpha.extend(self.alpha[alive_idx])
            self.bank_p.extend(self.p_base[alive_idx])
            self.bank_beta.extend(self.beta[alive_idx])
            self.bank_h0.extend(self.h0[alive_idx])
            self.bank_hb.extend(self.hb[alive_idx])
            nb=min(len(self.bank_z), self.L*self.L*(self.K-1))
            if nb>0:
                idx=self.rng.choice(len(self.bank_z),size=nb,replace=False)
                bank_cells=self.rng.integers(0,self.L*self.L,size=nb)
                empty=np.nonzero(~self.alive)[0]
                take=min(nb,empty.size)
                if take>0:
                    empty=empty[:take]; bank_cells=bank_cells[:take]; idx=idx[:take]
                    self.alive[empty]=True
                    self.cell_id[empty]=bank_cells
                    self.z[empty]=np.array([self.bank_z[i] for i in idx])
                    self.d_base[empty]=np.array([self.bank_d[i] for i in idx])
                    self.alpha[empty]=np.array([self.bank_alpha[i] for i in idx])
                    self.p_base[empty]=np.array([self.bank_p[i] for i in idx])
                    self.beta[empty]=np.array([self.bank_beta[i] for i in idx])
                    self.h0[empty]=np.array([self.bank_h0[i] for i in idx])
                    self.hb[empty]=np.array([self.bank_hb[i] for i in idx])
        self.alive[alive_idx]=True
        return True

    def run(self):
        mean_traits=[]
        for t in range(self.generations):
            self.update_environment(t)
            ok=self.step(t)
            if not ok: break
            if t>=self.generations-self.burn_in-1:
                a=np.nonzero(self.alive)[0]
                if a.size>0:
                    sr=(self.alpha[a].mean()+self.beta[a].mean())/(self.alpha[a].mean()+self.beta[a].mean()+self.hb[a].mean())
                    mean_traits.append({
                        'alpha':self.alpha[a].mean(), 'beta':self.beta[a].mean(),
                        'h0':self.h0[a].mean(), 'hb':self.hb[a].mean(),
                        'spatial_ratio':sr, 'N':a.size,
                    })
        if mean_traits:
            df=pd.DataFrame(mean_traits)
            return {k:df[k].mean() for k in df.columns}
        return {k:np.nan for k in ['alpha','beta','h0','hb','spatial_ratio','N']}

def run_once(args):
    cfg,rep=args
    p=dict(cfg); p['seed']=10000+cfg['task_id']*100+rep
    try:
        sim=Simulation(p)
        res=sim.run()
        res.update(p)
        res['replicate']=rep
        return res
    except Exception as e:
        print('ERROR',e)
        return None

def run_sweep(param_grid, base, replicates=5, n_workers=8):
    keys=list(param_grid.keys())
    vals=list(param_grid.values())
    cfgs=[]
    for i,combo in enumerate(itertools.product(*vals)):
        cfg=dict(base)
        cfg.update(dict(zip(keys,combo)))
        cfg['task_id']=i
        cfgs.append(cfg)
    print('Total tasks:', len(cfgs)*replicates)
    tasks=[(cfg,r) for cfg in cfgs for r in range(replicates)]
    start=time.time()
    with Pool(n_workers) as pool:
        results=pool.map(run_once,tasks)
    elapsed=time.time()-start
    print(f'Completed {len(results)} simulations in {elapsed:.1f}s')
    df=pd.DataFrame([r for r in results if r is not None])
    return df

if __name__=='__main__':
    base=dict(DEFAULT)
    base['driver']='sin'
    base['rho']=0.0
    base['c_move']=0.3
    base['c_plast']=0.1
    base['generations']=80
    base['burn_in']=10
    base['K']=80
    base['A']=0.75
    base['f']=1/90.0

    param_grid={
        'sigma_w':[0.1,0.2,0.3,0.4,0.5,0.6],
        'sigma_e':[0.0,0.1,0.2,0.3,0.4,0.5,0.6],
        'L':[16,32],
    }
    replicates=5
    n_workers=8

    df=run_sweep(param_grid,base,replicates=replicates,n_workers=n_workers)
    df.to_csv('noise_threshold_raw.csv',index=False)

    # Summaries
    summary=[]
    for (L,se),grp in df.groupby(['L','sigma_e']):
        X=grp[['sigma_w']].values; y=grp['spatial_ratio'].values
        m=LinearRegression().fit(X,y)
        yp=m.predict(X)
        R2=1-np.sum((y-yp)**2)/np.sum((y-y.mean())**2) if np.std(y)>0 else 0.0
        summary.append({'L':L,'sigma_e':se,'coef':float(m.coef_[0]),'intercept':float(m.intercept_),'R2':float(R2),'N':len(grp)})
    sdf=pd.DataFrame(summary)
    sdf.to_csv('noise_threshold_summary.csv',index=False)

    # Plot: heatmap of S_space mean vs sigma_w, sigma_e for each L
    for L in sorted(df['L'].unique()):
        sub=df[df['L']==L]
        piv=sub.groupby(['sigma_w','sigma_e'])['spatial_ratio'].mean().unstack('sigma_e')
        fig,ax=plt.subplots(figsize=(7,5))
        im=ax.imshow(piv.values,aspect='auto',origin='lower',
                     extent=[piv.columns.min(),piv.columns.max(),piv.index.min(),piv.index.max()],
                     cmap='viridis',vmin=0,vmax=1)
        ax.set_xlabel('Cue noise σ_e')
        ax.set_ylabel('Spatial cue width σ_w')
        ax.set_title(f'Mean S_space vs noise and geometry (L={L})')
        plt.colorbar(im,ax=ax,label='S_space')
        fig.tight_layout()
        fig.savefig(f'noise_threshold_L{L}.png',dpi=150)
        plt.close(fig)

    # Plot: slope coef vs sigma_e
    fig,ax=plt.subplots(figsize=(6,4))
    for L in sorted(sdf['L'].unique()):
        ss=sdf[sdf['L']==L].sort_values('sigma_e')
        ax.plot(ss['sigma_e'],ss['coef'],marker='o',label=f'L={L}')
    ax.axhline(0,color='k',ls='--')
    ax.set_xlabel('Cue noise σ_e')
    ax.set_ylabel('Slope ∂S_space/∂σ_w')
    ax.set_title('Geometry effect strength vs cue noise')
    ax.legend()
    fig.tight_layout()
    fig.savefig('noise_threshold_slope.png',dpi=150)
    plt.close(fig)

    report=[
        '# Cycle 21 noise-threshold / finite-size sweep',
        f'- Grid: σ_w={param_grid["sigma_w"]}, σ_e={param_grid["sigma_e"]}, L={param_grid["L"]}',
        f'- Replicates: {replicates}',
        f'- N completed: {len(df)}',
        '',
        '## Linear model S_space ~ σ_w for each (L, σ_e)',
        '',
        sdf.to_csv(index=False),
        '',
        '## Interpretation',
        '- If slope increases monotonically with σ_e and saturates, the geometry-allocation invariant is controlled by a noise-to-signal threshold.',
        '- If the slope is already positive at σ_e=0, spatial geometry is informative even in deterministic environments.',
    ]
    with open('REPORT.md','w') as f:
        f.write('\n'.join(report)+'\n')
    print('DONE')
