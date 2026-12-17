"""GP recheck of GN M5 original plus three-axis boundary cases. Invoke with 3.11 and 3.12 python3 -B m5.py SOURCE.
In memory only. The c-scan fixture is synthetic, not an observed geometry."""
import math,sys,hashlib,json
from pathlib import Path
w=Path(sys.argv[1]).resolve()/'tools/wad'
assert hashlib.sha256((w/'gb_rigid_separation.py').read_bytes()).hexdigest().startswith("03c1f8d5ef7ef907")
sys.path.insert(0,str(w))
import gb_rigid_separation as g
C=[[16.,0.,0.],[0.,16.,0.],[0.,0.,32.]]
r=[]
for z in (10.,22.):
 for e,y,d in [('P',6,0),('S',8,0),('S',4,0),('S',6,2),('S',6,-2),('S',1,0),('Cl',13,0),('Li',2,3),('Li',2,-3),('Li',9,3),('Li',9,-3),('Li',12,3),('Li',12,-3)]:
  r.append((e,[0.,float(y),z+d]))
# In each half, every atom moves by +/- 0.4 along x. No center-of-mass drift.
q=[[.4 if i<13 else -.4,y,z] for i,(e,(_,y,z)) in enumerate(r)]
a=g.write_relax_input('01_g',C,r,0.,[1,1,1])
b=g._fake_relax_out([e for e,p in r],[(-10.,.05,0.),(-10.,.01,0.)],final_pos=q,mid_pos=q,stress=False,cell=C,init_pos=[p for e,p in r])
def run():
 v=g._cscan_branch_check(b,a,C,1.,ref_gb=(C,r))
 return {k:v[k] for k in ('init_sites_ok','parent_input_ok','final_coords_ok','ps4_ok','dip_region_ok','ps_graph_preserved','rmsd_A','max_disp_A','pass')}
def run_xyz(xyz):
 global q,b
 q=[[t+v*(1 if i<13 else -1) for t,v in zip(pt,xyz)] for i,(e,pt) in enumerate(r)]
 b=g._fake_relax_out([e for e,p in r],[(-10.,.05,0.),(-10.,.01,0.)],final_pos=q,mid_pos=q,stress=False,cell=C,init_pos=[p for e,p in r])
 def record():return g._rmsd(C,[pt for _,pt in r],[[float('%.10f'%x) for x in pt] for pt in q])[0].hex()
 d={'direct_rmsd_hex':record(),'fixture_sha256':hashlib.sha256((a+b).encode()).hexdigest(),'actual':run()}
 old=g._dot
 try:
  g._dot=lambda a,b:sum(x*y for x,y in zip(a,b))
  d['old_builtin_dot_control']=run()
  d['direct_old_builtin_hex']=record()
 finally:g._dot=old
 return d
if __name__=='__main__':
 print(json.dumps(dict(python=sys.version.split()[0],cases={str(x):run_xyz(x) for x in ((.39999999,0,0),(.4,0,0),(.40000001,0,0),(.0096,.38911999,.09216),(.0096,.38912,.09216),(.0096,.38912001,.09216))}),indent=2))
