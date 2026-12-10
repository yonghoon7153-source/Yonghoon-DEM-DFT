"""Replay T3B3 block unit, check one/two-cell closed cavities and single-step transfer."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path.cwd()/"scripts"))
import coating_mpm_stage3b as b
cm=b.cm
eng=cm.load_engine()
def cavity(missing):
    p=np.array([(x+.5,y+.5) for x in range(5) for y in range(5) if (x,y) not in missing])/200.
    return dict(actual=len(missing),seen=b._compute_internal_empty_cells_for_points(p,200))
r={"one_hole":cavity([(2,2)]),"two_adjacent_holes":cavity([(2,2),(2,3)])}
r["double_with_open_path"]=cavity([(2,2),(2,3),(2,4)])
r["double_with_open_path"]["actual"]=0
r["six_closed_interior"]=cavity([(x,y) for x in [1,2] for y in [1,2,3]])
# Isolated one-DOF linear branch, equal masses sharing identical grid weights.
m=1.; k=4.; u=.1; dt=.01
x=np.array([[.5,.5],[.5,.5]])
node,w,_,_=eng.solver.model.stencil(x,200)
assert np.array_equal(node[0],node[1])
f=np.array([-k*u,0.])
M=m*w.sum(axis=0)
dv=w@((dt*f@w)/M)
r["equal_stencil"]={"velocity_increment":dv.tolist(),"sum_impulse":float(m*dv.sum()),"prescribed_impulse":float(f.sum()*dt),"self_stiffness_fraction":float(dv[0]/(dt*f[0]/m))}
r["block"]=b.check_c307_section3_5_uniaxial_block(eng)
print(json.dumps(r,sort_keys=True,allow_nan=False,indent=2))

