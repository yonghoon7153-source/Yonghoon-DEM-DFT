"""One-node contact projection, no MPM time steps. Check the numerical classification end to end."""
from pathlib import Path
import json,math,sys
import numpy as np
p=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(p/'scripts'))
import coating_mpm_stage3b as b
a=b.pilot.RigidDisk(x=b.AM_CENTER.copy(),v=np.zeros(2),theta=0.,omega=0.,radius=b.cm.R_AM,mass=math.inf,inertia=math.inf)
result=[]
dt=1/math.ceil(1/b.cm.dt_cfl(36))
for g in [300,400,600]:
    def fixture(i,weight):
        h=1/g
        indices=np.array([[g//2+i,int(.4*g)-1],[g//2+i,int(.4*g)+3]])
        xy=np.column_stack(np.divmod(indices[:,0]*(g+1)+indices[:,1],g+1))/float(g)
        m=np.array([weight*h*h,h*h])
        v=np.array([[0.,-.01],[0.,0.]])
        _,j1,min1=b._project_am_node_jn_with_raw_min(xy,m,v,a,dt,g,mu=.5,n_sweeps=6)
        j_blade,_=b.pilot.project_top_blade_unilateral(xy,m,v,.440,0.,0.,dt,g,mu=.5)
        _,j2,min2=b._project_am_node_jn_with_raw_min(xy,m,v,a,dt,g,mu=.5,n_sweeps=6)
        j=j1+j2
        assert j_blade==0 and min1>=0 and min2>=0
        n=int((j>0).sum())
        width=b.cm.compute_lc_jn(xy,j,a.x,a.radius)
        if n==1 and width>0:
            return dict(grid=g,dt=dt,index=indices[0].tolist(),node_mass=float(m[0]),mass_coeff=weight,
                        n_positive=n,jn=j.tolist(),raw_width=width,exact_width=0)
    for i in range(1,10):
        for k in (1.,.5,.3,.25,.1,.07,.027,.011):
            example=fixture(i,k)
            if example:break
        if example:break
    assert example
    result.append(example)
print(json.dumps(result,indent=2))
