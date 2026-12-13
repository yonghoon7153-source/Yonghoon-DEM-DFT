"""Synthetic projection only. No disk trajectory, production arm or cache I/O."""
from pathlib import Path
from unittest.mock import patch
import hashlib, math, json, sys
import numpy as np
root=Path(sys.argv[1]).resolve()
orig=root/'docs/reviews/codex_coat3b0_res_r2_evidence_20261213'
s=(root/'docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md').read_text(encoding='utf8')
for field in ['n_dir_d = len(set(φ_i))','n_dir_d < 2','n_dir_d ≥ 2','atan2(sin(φ_i − φ_0), cos(φ_i − φ_0))',
        'n_pos_am_nodes_dwell_end_per_disk','L_c_jn_per_disk_raw','n_distinct_am_dir_dwell_end_per_disk',
        'L_c_jn_corrected_per_disk','L_c_jn_corrected_total > 0.0','n_pinched_dwell_end >= 1',
        'ke_apic_release_start_per_disk','Lambda_jn_pinched_el','Lambda_theta_pinched_el','L_c_theta_total',
        'cm.compute_lc_jn','pilot.project_top_blade_unilateral','TECH_HOLD']:
    assert field in s,field
for f,h in [('a','4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2'),
            ('b','b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31')]:
    assert hashlib.sha256((root/f'scripts/coating_mpm_stage3{f}.py').read_bytes()).hexdigest()==h
sys.path.insert(0,str(root/'scripts'))
import coating_mpm_stage3b as b
r=b.cm.R_AM
am=b.pilot.RigidDisk(x=b.AM_CENTER.copy(),v=np.zeros(2),theta=0.,omega=0.,radius=r,mass=math.inf,inertia=math.inf)
assert np.array_equal(am.x,[.5,.22]) and r==.18
def primitive(g,i,j):
    assert g%50==0
    u,v=int(i)-g//2,int(j)-11*g//50
    d=math.gcd(u,v)
    if d==0:raise ValueError('undefined direction at AM center')
    return u//d,v//d
def formula(phi,j):
    if len(set(phi))<2:return 0.
    y=[r*math.atan2(math.sin(p-phi[0]),math.cos(p-phi[0])) for p in phi]
    m=math.fsum(float(w)*z for w,z in zip(j,y))/math.fsum(j)
    return math.sqrt(12*max(0,math.fsum(float(w)*(z-m)**2 for w,z in zip(j,y))/math.fsum(j)))
def probe(g,ij,weights):
    xy=np.array(ij,dtype=float)/g
    j=np.array(weights,dtype=float)
    mask=j>0
    phi=[math.atan2(x-.50,y-.220) for x,y in xy[mask]]
    phi_np=np.arctan2(xy[mask,0]-.5,xy[mask,1]-.22).tolist()
    dirs=[primitive(g,*n) for n,keep in zip(ij,mask) if keep]
    distinct=sorted(set(dirs))
    grouped=[math.fsum(w for w,d in zip(j[mask],dirs) if d==key) for key in distinct]
    phi_group=[math.atan2(*key) for key in distinct]
    v31=formula(phi,j[mask])
    exact=formula(phi_group,grouped)
    return dict(grid=g,nodes=ij,J=j.tolist(),positive=len(phi),angles=phi,angles_hex=[p.hex() for p in phi],
                raw=b.cm.compute_lc_jn(xy,j,am.x,r),draft_n=len(set(phi)),draft_width=v31,
                numpy_n=len(set(phi_np)),numpy_width=formula(phi_np,j[mask]),directions=dirs,integer_n=len(distinct),integer_width=exact)
def project(g,ij,velocity):
    indices=np.array(ij)
    node=indices[:,0]*(g+1)+indices[:,1]
    xy=np.column_stack(np.divmod(node,g+1))/float(g)
    mass=np.full(len(xy),1.e-6)
    gv=np.array([velocity]*len(xy),float)
    dt=1/math.ceil(1/b.cm.dt_cfl(24 if g==400 else 36))
    _,a,m1=b._project_am_node_jn_with_raw_min(xy,mass,gv,am,dt,g,mu=.5,n_sweeps=6)
    jb,jt=b.pilot.project_top_blade_unilateral(xy,mass,gv,.440,0.,0.,dt,g,mu=.5)
    _,c,m2=b._project_am_node_jn_with_raw_min(xy,mass,gv,am,dt,g,mu=.5,n_sweeps=6)
    j=a+c
    width=b.cm.compute_lc_jn(xy,j,am.x,r)
    assert jb==jt==0 and min(m1,m2)>=0 and (j>0).all()
    return dict(j=j.tolist(),width=width,v=gv.tolist(),mass=mass.tolist(),velocity=velocity,dt=dt,raw_mins=[m1,m2])
single=[]
for a in json.loads((orig/'support.json').read_bytes()):
    x=probe(a['grid'],[a['index']],[a['jn'][0]])
    assert x['draft_width']==x['integer_width']==0. and x['draft_n']==1
    single.append(x)
old_lc=b.cm.compute_lc_jn
old_blade=b.pilot.project_top_blade_unilateral
observed=[]
def observe_lc(xy,j,*rest,**kw):
    observed.append((xy.copy(),j.copy()))
    return old_lc(xy,j,*rest,**kw)
blade=[]
def observe_blade(*args,**kw):
    q=old_blade(*args,**kw)
    blade.append(float(q[0]))
    return q
records=[]
for g,ij,velocity in [(300,[[187,103],[188,104]],[0.,-.01]),(400,[[250,138],[251,139]],[-.60,-.60]),
                      (600,[[224,208],[225,207]],[0.,-.01])]:
    plain=project(g,ij,velocity)
    with patch.object(b.cm,'compute_lc_jn',observe_lc),patch.object(b.pilot,'project_top_blade_unilateral',observe_blade):
        hooked=project(g,ij,velocity)
    assert b.cm.compute_lc_jn is old_lc and b.pilot.project_top_blade_unilateral is old_blade
    assert json.dumps(plain)==json.dumps(hooked) and np.array_equal(observed[-1][1],plain['j'])
    x=probe(g,ij,plain['j'])
    assert x['integer_n']==1 and x['integer_width']==0
    x['projection']=plain
    records.append(x)
dup=records[0]
assert dup['draft_n']==2 and dup['draft_width']>0 and dup['numpy_n']==2
axial=probe(300,[[150,119],[150,120]],[1e-8]*2)
valid=probe(300,[[151,119],[152,119]],[1e-8]*2)
assert axial['draft_n']==1 and axial['draft_width']==0
assert valid['draft_n']==valid['integer_n']==2 and valid['draft_width']>0
def subset(first,second,scheme,w=7.2e-6,U=(3e-6,1e-6)):
    entries=[first,second]+[None]*5
    ids=[k for k,x in enumerate(entries) if x and x[scheme+'_n']>=2 and x[scheme+'_width']>0]
    u=sum(U[k] for k in ids)
    total=math.fsum(x[scheme+'_width'] for x in entries if x)
    # Fixed whole-cluster theta numerator for both readings, as in the mixed fixture.
    ltheta=valid['draft_width']
    return dict(ids=ids,count=len(ids),L=total,U_el=u,contact_ok=total>0 and len(ids)>=1,
                Lambda_jn=w*total/u if ids and u>0 else None,Lambda_theta=w*ltheta/u if ids and u>0 else None)
cases={}
for key,x,y in [('single',single[0],None),('axial',axial,None),('single_and_real',single[0],valid),
                ('diagonal',dup,None),('diagonal_and_real',dup,valid)]:
    cases[key]={k:subset(x,y,k) for k in ('draft','integer')}
control=cases['single_and_real']
assert all(a['ids']==[1] and a['U_el']==1.e-6 for a in control.values())
assert cases['diagonal']['draft']['contact_ok'] and not cases['diagonal']['integer']['contact_ok']
mixed=cases['diagonal_and_real']
assert mixed['draft']['U_el']==4*mixed['integer']['U_el']
assert mixed['integer']['Lambda_theta']==4*mixed['draft']['Lambda_theta']
checks=[subset(valid,None,'draft',w=0),subset(valid,None,'draft',U=(0,0)),subset(single[0],None,'draft')]
for k in ('Lambda_theta','Lambda_jn'):assert [q[k] for q in checks]==[0.0,None,None]
# Test only the C predicate for seven equal positive pressure sets and all three windows.
assert b.cm.evaluate_gc_ladder_posthoc(1.,1.,1.)['pass']
gates={k:all(a['contact_ok'] for a in [cases['diagonal'][k]]+[control[k]]*6) for k in ('draft','integer')}
assert gates=={'draft':True,'integer':False}
out=dict(scope='synthetic contacts only',numpy=np.__version__,old_single=single,positive_control=valid,
         axial= axial,diagonal=records,wrapper_pairs_equal=len(blade)==len(observed)==3,cases=cases,limits=checks,
         equal_pressure_C_only=gates)
print(json.dumps(out,indent=2,allow_nan=False))
