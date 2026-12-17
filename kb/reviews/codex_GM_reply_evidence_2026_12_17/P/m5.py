"""GM M5 boundary case. Invoke with 3.11 and 3.12 python3 -B m5.py SOURCE.
In memory only. The c-scan fixture is synthetic, not an observed geometry."""
import math,sys,hashlib,json
from pathlib import Path
w=Path(sys.argv[1]).resolve()/'tools/wad'
assert hashlib.sha256((w/'gb_rigid_separation.py').read_bytes()).hexdigest().startswith("5ca9116871a2d124")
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
def fsum(*args):return math.fsum(*args)
d={'python':sys.version.split()[0],'fixture_sha256':hashlib.sha256((a+b).encode()).hexdigest(),'n':len(r),'actual':run(),'actual_rmsd_hex':math.sqrt(sum(x[0]**2 for x in q)/len(q)).hex()}
g.sum=fsum
d['fsum_control']=run()
print(json.dumps(d,indent=2))
