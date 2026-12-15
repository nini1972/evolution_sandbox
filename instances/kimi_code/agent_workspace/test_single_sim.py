import numpy as np
from collections import deque

DEFAULT=dict(
    L=16,K=80,K_bank=80,generations=80,burn_in=10,A=0.75,f=1/90.0,
    sigma_e=0.4,rho=0.0,sigma_cue=0.0,sigma_w=0.35,
    s_bank=0.6,c_move=0.3,c_plast=0.1,d_max=10,
    alpha_max=6.0,beta_max=6.0,hb_max=6.0,seed=1,
    driver='sin',
    mu_z=0.15,mu_d=1,mu_alpha=0.25,mu_p=0.03,
    mu_beta=0.25,mu_h0=0.03,mu_hb=0.25,
)

def manhattan_kernel(L,d):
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
        A,f,sigma_e,rho,L=self.A,self.f,self.sigma_e,self.rho,self.L
        wave=A*np.cos(2*np.pi*(np.arange(L)/L-f*t))
        if sigma_e>0:
            innov=self.rng.normal(0,sigma_e,size=(L,L))
            self.eta=rho*self.eta+np.sqrt(max(0.0,1.0-rho**2))*innov
        else: self.eta.fill(0.0)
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
    def mean_traits(self):
        a=np.nonzero(self.alive)[0]
        if a.size==0: return None
        return {'N':a.size,'alpha':self.alpha[a].mean(),'beta':self.beta[a].mean(),
                'h0':self.h0[a].mean(),'hb':self.hb[a].mean()}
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
        plast_sum=(np.abs(self.alpha[alive_idx])+np.abs(self.beta[alive_idx])+np.abs(self.h0[alive_idx])+np.abs(self.hb[alive_idx]))
        cost=self.c_move*d_eff/self.d_max+self.c_plast*plast_sum/(self.alpha_max+self.beta_max+6.0+6.0)
        s=self.s_bank-cost
        survive=self.rng.random(n)<np.clip(s,0.0,1.0)
        alive_idx=alive_idx[survive]
        n=alive_idx.size
        if n==0: return False
        cells=cells[survive]; z_dev=z_dev[survive]; d_eff=d_eff[survive]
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
        keep=np.ones(n,np.bool_)
        for c in np.unique(cells):
            mask=cells==c
            cnt=mask.sum()
            if cnt>self.K:
                keep_idx=self.rng.choice(np.nonzero(mask)[0],size=self.K,replace=False)
                keep[mask]=False; keep[keep_idx]=True
        alive_idx=alive_idx[keep]
        cells=cells[keep]; z_dev=z_dev[keep]; d_eff=d_eff[keep]
        self.z[alive_idx]=z_dev
        self.d_base[alive_idx]=d_eff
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

for seed in [1,2,3]:
    sim=Simulation({'seed':seed})
    for t in range(sim.generations):
        sim.update_environment(t)
        sim.step(t)
        if t%20==0 or t==sim.generations-1:
            print('seed',seed,'t',t,sim.mean_traits())
