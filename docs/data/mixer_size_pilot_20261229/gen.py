"""작은 입도 계산의 덱 만들기 — 생성기 scripts/make_mixer_deck.py 를 고치지 않고 SE 지름만 바꿔 부른다."""
import importlib.util, sys, os, json
def load(repo):
    sp=importlib.util.spec_from_file_location('mk',os.path.join(repo,'scripts/make_mixer_deck.py')); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
BO1=21.244   # SE 1 um 에서의 SE-SE Bond 수 (B2)
def make(m, d_se=1.0, arm='U', n_total=None, seed=32452843, rev=2, fr=0.0827, rho=0.10, bo1=BO1, gA=None):
    base=dict(m.D_REAL_UM); m.D_REAL_UM['SE']=d_se
    try:
        ref=None
        if n_total is None:
            b=dict(m.D_REAL_UM); m.D_REAL_UM['SE']=1.0; p1=m.plan(100000,cgf=151.4,stiffen_se=20.0,dens_gen='lab20261014'); m.D_REAL_UM.update(b)
            n_total=100000 if d_se==1.0 else int(round(p1['n']['AM_P']+p1['n']['AM_S']+p1['n']['SE']/d_se**3))
        p=m.plan(n_total,cgf=151.4,stiffen_se=20.0,dens_gen='lab20261014')
        rpm=m.resolve_rpm(p['R'],fr,None,fr>0.086 or fr<0.055)
        if arm=='N0': name='L0'
        else:
            g=(rho if arm=='U' else 1.0) if gA is None else gA
            name='GM'; m.ARMS.pop('GM',None)
            m.register_arm('GM',m.gm_arm({'AM_P':g,'AM_S':g,'SE':1.0},gamma_wall=m.gm_wall_from_ncm(rho),bo_se=bo1/d_se**2,rho_uncoated_ncm=rho if gA is None else None))
        t=m.deck(p,rpm,rev,arm=name,seed=seed,hold_bo_pairwise=(arm!='N0'),dump_full_precision=True)
        return p,rpm,t
    finally: m.D_REAL_UM.update(base)
