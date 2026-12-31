"""Separate shape representation error from the 0.05-band integration
error by re-integrating the *same* inscribed triangular surface independently.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from independent import Surface,quad_points,norm
from geometry import Crown,give
place=np.array([75.,75.,30.])
for a,b in [(2.,2.),(2.4,2.4),(2.4,3.)]:
    for n in ([0,0,1],[3,4,5]):
        n=n/np.linalg.norm(n)
        x=Crown(4,a,b)
        inputs=[x.sample(.7,n,place),x.sample(.7,-n,place)]
        est=give(inputs)
        first,other=[Surface(box[1],np.array([150.,150.]),1.) for box in inputs]
        assert not (first.fixed or other.fixed or est['left_behind'])
        ref=x.near_area(x)/x.area()
        print("r_flat,blend",a,b-a,"n",n,"analytic",ref,"tool",est["coverage"],"AM faceted area",first.area.sum())
        for k in (4,10,24):
            w=quad_points(k)
            pts=np.einsum("ij,kjl->kil",w,first.p).reshape(-1,3)
            ids=np.flatnonzero(norm(pts-other.c)<=other.R+.05)
            chosen=np.zeros(len(pts),bool)
            chosen[ids]=other.dist(pts[ids])<=.05
            z=chosen.reshape(-1,k*k).mean(axis=1)@first.area/first.area.sum()
            print("   q",k,"on facets",z,"vs analytic %",100*(z/ref-1),"tool vs facets %",100*(est["coverage"]/z-1))
