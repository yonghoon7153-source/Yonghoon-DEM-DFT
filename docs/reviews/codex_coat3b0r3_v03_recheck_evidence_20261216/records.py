"""Cross-check selected v0.3 statements against fixed receipts and clocks only."""
from pathlib import Path
import json
import sys
import math
import hashlib
import platform
import numpy as np
sys.path.insert(0, 'scripts')
import coating_mpm_stage3a as a
import coating_mpm_stage3b_r2 as r
import coating_mpm_stage3b0_c0_diag as c

print('Python',platform.python_version(),'NumPy',np.__version__)
C = Path('docs/data/coating_stage3b0_c0_diag_20261215/return_412184')
R = Path('docs/data/coating_stage3b0_r2_20261214/return_406840')
G = Path('docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json')

def load(path):
    return json.loads(path.read_bytes())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def agree(x,y):
    if type(x) is not type(y):
        return False
    if isinstance(x, float):
        return x.hex()==y.hex() and math.isfinite(x)
    if isinstance(x, list):
        return len(x)==len(y) and all(agree(i,j) for i,j in zip(x,y))
    return x==y

s=load(C/'c0_diag_summary.json')
assert s['diagnostic_only'] is True and s['verdict'] is None and s['physics_result'] is False
pins=s['code_sha256']['files']
assert len(pins)==16 and all(sha(Path(f))==h for f,h in pins.items())
print('summary pins',len(pins),'D0 primary match',s['d0_replay']['primary_bit_equal'])
cols=set('dt_eff P_bar_W P_bar_W_half P_bar_W_double P_dwell I_pinch pinched_disk_ids_dwell_end ms_per_step ke_over_e_tot_release_start'.split())
assert len(c.R2_REF)==len(c.R2_RECEIPT_SHA256)==7
for aid, ref in sorted(c.R2_REF.items()):
    p=R/aid/'arm_receipt.json'
    assert sha(p)==c.R2_RECEIPT_SHA256[aid]
    rec=load(p)
    assert set(ref)==cols|{'cells','seed','dt_hex','nu_exact'}
    assert all(agree(rec[name],ref[name]) for name in cols|{'cells','seed'})
    assert ref['dt_hex']==rec['dt_eff'].hex()
print('r2 receipt digests 7/7, direct fields 77/77, without cells + seed 63/63, ms_per_step included')
db=load(C/'c0d_dry_bench.json')
for cells in (36,48):
    probe=db['probe%d'%cells]
    assert probe['observer_consistent'] is True
    for flag in [True, False]:
        errors=[]
        got=c._probe_ok(dict(probe,observer_consistent=flag),cells,db['steps'],errors,'p')
        assert got and not errors
        print('probe',cells,'observer_consistent',flag,'errors',errors)
print('decision',db['decision'],'pred_d4_h',db['pred_hours_d4'])
print('machine/CPU keys in bench',sorted(k for item in [db,db['probe36'],db['probe48']]
                                        for k in item if 'cpu' in k or 'machine' in k or 'host' in k))
arms=[load(f) for f in sorted(C.glob('C0D_*/diag_receipt.json'))]
assert len(arms)==8
print('bundle cpu count',load(C/'env_host.json')['os_cpu_count'],'arms',[t['env']['os_cpu_count'] for t in arms])
actual=arms[4]['elapsed_s']
print('D4 seconds',actual,'hours',actual/3600)
seen=verified=0
for t in arms:
    for phase,q in t['observer']['blade_positive_work_by_phase'].items():
        if q['n_w_blade_positive']:
            seen+=q['n_w_blade_positive']
            y=math.ulp(q['k_ga_at_max'])-q['w_b_at_max']
            assert agree(y,q['max_w_blade_positive'])
            verified+=1
            print(t['arm']['tag'],phase,q['n_w_blade_positive'],'max=ULP-W',y,'sum-max',
                  q['sum_w_blade_positive']-y)
assert (seen,verified)==(6,4)
print('verified identities / events', verified,seen)

# Recreate the clocks from the canonical CFL, not the example scale factors.
limits=[]
for i,(cells,den,tag) in enumerate([(18,2,5),(24,2,6),(36,2,7),(18,4,1),(24,4,2),
                                     (36,4,3),(36,2,7),(36,2,7),(48,2,4)],1):
    dt=a.dt_cfl(cells)/den
    assert dt.hex()==arms[tag]['arm']['dt_hex']
    mult=(36/cells)/den
    approx=mult*a.dt_cfl(36)
    ph=r.build_stage3b_r2_phases(dt)
    assert ph==r.build_stage3b_r2_phases(approx)
    count=sum(v[1] for v in ph)
    same=[v['ms_per_step'] for v in arms if v['arm']['cells']==cells and v['arm']['dt_hex']==dt.hex()]
    ms=arms[tag]['ms_per_step']
    assert ms==max(same)
    h=ms*count/3600000
    ratio=35.75/(1.5*h)
    probe=db['probe48' if cells==48 else 'probe36']['ms_per_step']
    limits.append(ratio)
    print('R'+str(i),'steps',count,dt.hex(),'ULP',(dt-approx)/math.ulp(dt),
          'h %.8f ratio %.10f max_probe_ms %.10f'%(h,ratio,probe*ratio))
print('first limits if slower together / only 36c',np.argmin(limits)+1,np.argmin(limits[:-1])+1)

def close(x,y):
    return abs(x-y)<=1e-12*max(abs(x),abs(y))
orig=load(G)['entries']
cur=c.geom_report(seeds=(404,),cells=(18,24,36,48))['entries']
assert len(orig)==len(cur)==4
for left,right in zip(orig,cur):
    assert left.keys()==right.keys() and right['registered_grid_rule_pass'] is True
    assert all(type(y) is type(right[k]) and (close(y,right[k]) if type(y) is float else y==right[k]) for k,y in left.items())
v=cur[0]['y_top0']
print('s404 summary 4/4. 8e-13 perturbation strict/old',close(v,v+8e-13),abs((v+8e-13)-v)<=1e-12*max(1.,abs(v)))
print('zero vs first positive',close(0.,math.nextafter(0.,1.)))
pts=np.asarray(r.build_stage3b_r2_cluster_geometry(404,18)['se_centers'])
print('ID reversal ordered/unordered',np.array_equal(pts,pts[::-1]),sorted(map(tuple,pts))==sorted(map(tuple,pts[::-1])))
for field in ('P_bar_W','P_dwell'):
    x,y=[next(t[field] for t in s[name] if t['cells']==36 and t['nu_exact']=='1/2') for name in ['table_s202','table_s101']]
    mid=(x+y)/2
    worst=max(abs(x-mid)/mid,abs(y-mid)/mid)
    print('S9',field,'best shared positive denominator',mid,'worst',worst,'exceeds 5%',worst>.05)
    assert math.isclose(worst,abs(x-y)/(x+y)) and worst>.05

p7=R/'S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json'
p8=next(C.glob('C0D_D7*/diag_receipt.json'))
print('reference prefixes R7 R8',sha(p7)[:8],sha(p8)[:8])
ledger=load(p7)['ledger_summary']
print('R7 reference sum, limit',ledger['sum_pos_subproj'],1e-12*max(ledger['max_w_b'],7*a.U_REF))
print('env included R7', 'env' in load(p7), 'R8 cpu_model, architecture present',
      [key in load(p8)['env'] for key in ['cpu_model','architecture']])
v0=np.array([[1.,0.],[2.**-30,0.]])
v1=v0.copy()
v1[1,0]=math.nextafter(v0[1,0], math.inf)
print('one ULP difference, equal bytes?',v0.tobytes()==v1.tobytes(),
      'energies',*[a.grid_ke(np.ones(2),z) for z in (v0,v1)])
