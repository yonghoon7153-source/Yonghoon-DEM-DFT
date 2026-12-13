"""R4 arithmetic and seeded geometry only. No solver run."""
from pathlib import Path
from math import sqrt, hypot, pi, ceil, fsum, factorial, isclose
import json, sys
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'scripts'))
import coating_mpm_stage3b as frozen
import numpy as np
doc=(root/'docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md').read_text(encoding='utf8')
data=root/'docs/data/coating_stage3b0_20261213'
arms=[json.loads(f.read_bytes()) for f in sorted(data.glob('*/arm_receipt.json'))]
assert len(arms)==7
def ok(a,b):
    assert isclose(a,b,rel_tol=1.e-13,abs_tol=1.e-15),(a,b)
def has(*vals):
    assert all(str(x) in doc for x in vals),vals
mu=1/(2*(1+.45))
lam=.45/((1+.45)*(1-2*.45))
cp=sqrt(lam+2*mu)
speed=.03*sqrt(mu)
ok(speed,frozen.cm.V_B)
ok(cp,frozen.cm.C_P)
def bessel(n,x):
    return fsum((-1)**j*(x/2)**(2*j+n)/(factorial(j)*factorial(j+n)) for j in range(30))
lo,hi=2.,2.6
for _ in range(64):
    z=(lo+hi)/2
    if z*bessel(0,z)>2*mu/cp**2*bessel(1,z): lo=z
    else: hi=z
t1=2*pi*.03/(z*cp)
ok(t1,frozen.cm.T1_BESSEL)
has(f'{t1*5:.8f}',f'{t1*10:.8f}',f'{t1*20:.8f}',f'{2/t1:.2f}')
def cfl(c):
    dt=.35/((50*c//3)*cp)
    ok(dt,frozen.cm.dt_cfl(c))
    return dt
def centers(seed):
    r=.213; pitch=.0625
    y0=sqrt(r*r-(pitch/2)**2)
    rise=sqrt(3)*pitch/2+.001
    offsets=np.array([(j*pitch,y0+q*rise) for q,row in enumerate([[-.5,.5],[-1,0,1],[-.5,.5]]) for j in row])
    if seed==202:
        rng=np.random.default_rng(seed)
        a=np.deg2rad(rng.uniform(3,5))
        offsets=offsets @ np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
        offsets+=rng.uniform(-.0024,.0024,size=offsets.shape)
        for _ in range(120):
            change=False
            for v in offsets:
                r=hypot(*v)
                if r<.21275:
                    v*=.21285/r
                    change=True
            for i,v in enumerate(offsets):
                for other in offsets[i+1:]:
                    sep=other-v
                    r=hypot(*sep)
                    if r<.0622:
                        step=sep*((.0623-r)/(2*r))
                        v-=step
                        other+=step
                        change=True
            if not change: break
    return offsets+np.array([.5,.223])
geom=[]
for c in [18,24,36]:
    g=50*c//3
    ij=[(j,l) for j in range(1-2*c,2*c,2) for l in range(1-2*c,2*c,2) if j*j+l*l<4*c*c]
    sites=set(ij)
    edge=sum(not {(j+2,l),(j-2,l),(j,l+2),(j,l-2)}<=sites for j,l in ij)
    offset=np.array(ij)/(4*g)
    for seed in [101,202]:
        cc=centers(seed)
        xy=(cc[:,None,:]+offset[None,:,:]).reshape(-1,2)
        gap_am=(np.linalg.norm(xy-[.50,.220],axis=1)-.18)*g
        gap_blade=(.585-xy[:,1])*g
        a=int(np.count_nonzero(gap_am<=1.5))
        b=int(np.count_nonzero(gap_blade<=1.5))
        end=.44*g
        phi=abs(end-round(end))
        top=float(max(cc[:,1])+.03)
        depth=top-.4
        compression=100*(1-.04/depth)
        ref=frozen.build_stage3b_cluster_geometry(seed,c)
        assert a==b==ref['n_am_halo_t0']==ref['n_blade_halo_t0']==0
        assert ref['grid']==g and phi==0 and .52*g==round(.52*g)
        assert len(xy)==7*len(offset)==len(ref['x'])
        err=float(np.max(np.abs(xy-ref['x'])))
        assert err<1e-14 and 7*edge==int(ref['bmask'].sum()),(err,edge)
        ok(top,ref['y_top0']);ok(depth,ref['h_clust0'])
        assert abs(float(min(gap_am))-ref['min_am_gap_h'])<1e-11 and abs(float(min(gap_blade))-ref['min_blade_gap_h'])<1e-11
        has(f'{top:.6f}',f'{depth:.6f}',f'{compression:.4f}%',str(g)+': '+str(end))
        geom.append(dict(cells=c,seed=seed,grid=g,total_points=len(xy),edge_per_disk=edge,max_abs_xy_error=err,
                pinch_node=end,release_end_node=g*.52,initial_node=g*.585,phi_b=phi,halo_am=a,halo_blade=b,
                min_am_gap_h=float(min(gap_am)),min_blade_gap_h=float(min(gap_blade)),y_top0=top,h_clust0=depth,compression_pct=compression))
phases=[(.585-.440)/speed,1.,(.520-.440)/speed,2.]
old_phases=[(.585-.530)/speed,1.,(.605-.530)/speed,2.]
has(f'{sum(phases):.9f}',f'{phases[0]:.9f}',f'{phases[2]:.9f}',f'{speed:.18f}')
def counts(ph,dt):
    return [ceil(t/dt) for t in ph]
def schedule(dt):
    n=counts(phases,dt)
    t=base=worst=0.
    for count,duration in zip(n,phases):
        delta=duration/count
        for i in range(1,count+1):
            t+=delta
            worst=max(worst,abs(t-(base+i*delta)))
        base+=count*delta
    has('+'.join(f'{m:,d}' for m in n),f'{sum(n):,d}',f'{sum(counts(old_phases,dt)):,d}')
    assert worst<1e-10<frozen.TIME_STEP_FP_TOL
    return dict(dt=dt,steps=n,total=sum(n),v23_steps=sum(counts(old_phases,dt)),max_fp_error=worst,
                min_error_if_shifted_0p20dt=.20*min(t/k for t,k in zip(phases,n))-worst)
schedules={name:schedule(cfl(c)/factor) for name,c,factor in [
    ('DT36',36,1),('DT36/2',36,2),('DT24',24,1),('DT24/2',24,2),('DT36/3',36,3)]}
worst=max(q['max_fp_error'] for q in schedules.values())
assert min(q['min_error_if_shifted_0p20dt'] for q in schedules.values())>1e-9
has('33.73', '156.0','208.0','312.0')
has(format(worst,'.6e'),f'{1e-9/worst:.2f}')
ms={}
for a in arms:
    c=a['cells']
    observed=a['elapsed_s']*1000/a['steps_done']
    ok(observed,a['ms_per_step'])
    ms[c]=max(ms.get(c,0.),observed)
for value in ms.values(): has(f'{value:.3f} ms/step')
rows=[[v.strip(' *'+chr(96)) for v in line.strip('|').split('|')] for line in doc.splitlines() if line.startswith('| ') and 'R2_C' in line]
assert len(rows)==17
assert len(offset)==4060 and edge==200
by_name={r['arm_id']:r for r in frozen.build_stage3b0_specs()+frozen.build_stage3b1_specs(include_cond_w1e4=True)}
calcs=[]
for num,r in enumerate(rows):
    name=r[1]
    prior=by_name[name.replace('R2_C','_C')]
    c=prior['cells']
    if num<7:
        assert r[2]==f'{c} ({50*c//3})' and int(r[4])==prior['seed'] and float(r[5])==.5
        dt=cfl(24 if 'DT24' in name else 36)/(2 if 'H_S' in name else 1)
        ratio=None;ns=1
        k=6
    else:
        w,f=float(r[2]),float(r[3])
        assert w==prior['w_star'] and f==prior['sigma_c_over_sigma_y'] and int(r[4])==prior['seed']
        nominal=cfl(36)/(2 if name.endswith('_DT2') else 1)
        wad=w*.04*.06
        stiffness=2.5*(.04*f)**2/wad
        m_over_a=.03*edge/(2*len(offset))
        tcoh=2*pi*sqrt(m_over_a/stiffness)
        ns=max(1,ceil(20*nominal/tcoh))
        dt=nominal/ns
        ratio=tcoh/dt
        ok(ratio,prior['T_coh_over_dt_eff'])
        assert ratio>=20 and ns==int(r[6])==prior['n_sub'] and f'{ratio:.2f}'==r[7],(r,ratio)
        k=8
    ok(dt,prior['dt_eff'])
    n=sum(counts(phases,dt))
    time=n*ms[c]/3.6e6
    assert f'{n:,d}'==r[k] and f'{time:.2f} h'==r[k+1],(r,n,time)
    calcs.append(dict(arm=name,n_sub=ns,T_coh_over_dt_eff=ratio,steps=n,nominal_hours=time))
peak=max(a['nominal_hours'] for a in calcs[:7])
has(f'{36/peak:.2f}×')
print(json.dumps(dict(geometry=geom,dt_stage_order=['PINCH','DWELL','RELEASE','HOLD_FREE'],phase_times=phases,T_tot=sum(phases),
        T1=t1,speed=speed,cp=cp,schedules=schedules,fp_max=worst,fp_margin=1e-9/worst,
        ms_per_step_max=ms,arm_table=calcs,core_hours_baseline=sum(a['nominal_hours'] for a in calcs[:7]),baseline_peak_h=peak,
        time_margin_36h=36/peak,conditional_estimate_h=calcs[-1]['nominal_hours'],conditional_margin_36h=36/calcs[-1]['nominal_hours'],
        production_steps=0),indent=2,sort_keys=True,allow_nan=False))
