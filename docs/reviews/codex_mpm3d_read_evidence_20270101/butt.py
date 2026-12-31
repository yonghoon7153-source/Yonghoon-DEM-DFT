"""Uniaxial unit-conductivity square bars, and periodic boundary controls.
All lengths in cells. A zero-gap butt joint has exact f_z = cross section / 64.
Small positive clearances test the *declared* 0.05 bridge, not conduction through air."""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_3d_contact_area as A
import suyoung_3d_transport as T

def brick(z0,z1,w=5.,x=4.,y=4.):
    # Points on all six planes, mapped to directions. All edges present.
    l=np.array([w,w,z1-z0])
    m=np.ceil(l/.42).astype(int)
    ids=np.stack(np.meshgrid(*(np.arange(n+1) for n in m),indexing='ij'),-1).reshape(-1,3)
    ids=ids[np.any((ids==0)|(ids==m),axis=1)]
    p=l*(ids/m-.5)
    return p+[x,y,.5*(z0+z1)],p/np.linalg.norm(p,axis=1)[:,None],(3*np.prod(l)/(4*math.pi))**(1/3)

def blocks(items,L=10.5):
    p,u,r=zip(*items)
    return dict(points_um=np.vstack(p),made=np.vstack(u),radius_um=np.array(r),
                sides_um=(8.,8.),floor_um=0.,lid_um=L,cell_um=1.,
                is_am=np.zeros(len(items),bool),body=np.repeat(np.arange(len(items)),list(map(len,p))))

def check():
    L=10.5
    print("height",L,"section 5x5 on 8x8. Exact solid fraction in XY",25/64)
    print("gap split h steps_z A_read connected_fraction layer_empty adjacent_z_pairs open_z_pairs f_z_inside f_z network back")
    for g in (None,-.04,0.,.02,.049,.06):
        for off in ([0.] if g is None else [0.,.125,.25]):
            split=L/2+off
            kwargs=blocks([brick(0.,L)] if g is None else [brick(0.,split-g/2),brick(split+g/2,L)])
            r=A.read(**kwargs)
            for h in ([.5,.25] if not off else [.5]):
                q=T.read(**kwargs,carriers=("SE",),voxel=h,contacts=r)["carriers"]["SE"]
                s=q["answers"][0]
                skins,_=A.surfaces(*(kwargs[k] for k in ("points_um","body","made","sides_um","cell_um")))
                grid=T.Grid((8.,8.),0.,L,h)
                label=T.filled(skins,grid)
                empty=np.flatnonzero((label<0).all(axis=(0,1))).tolist()
                mask=label[:,:,1:]!=label[:,:,:-1]
                landing=(label[:,:,1:]>=0)&(label[:,:,:-1]>=0)
                both=int((mask&landing).sum())
                cross=T.neighbours(label,np.ones(len(skins),bool),skins,grid,(8.,8.),.05)[2]
                opened=int((cross.open & cross.differ).sum())
                if g==0.0:
                    if off==0 and h==.5: assert both==opened==0 and empty==[10] and s["f_z"]==s["f_z_inside"]==0
                    else: assert opened==both>0 and abs(s["f_z"]-25/64)<1e-10
                print(g,split,h,s["steps_z"],round(r["area_um2"]["SE-SE"],7),
                      q["connected"],empty,both,opened,s["f_z_inside"],s["f_z"],q["f_z_network"],r["left_behind"])
                if g is None: assert abs(s["f_z"]-25/64)<1e-10
                if g==.06: assert s["f_z"]==0.
    print("shift XY through the seam, single rod")
    for x in [4,1,.5,0]:
        kwargs=blocks([brick(0.,L,x=x)])
        kwargs["points_um"][:,:2]%=8.
        s=T.read(**kwargs,carriers=("SE",),axes="xyz")["carriers"]["SE"]["answers"][0]
        print(x,*(s[k] for k in ("f_z","f_z_inside","f_z_inner","f_x","f_y")))
if __name__=="__main__":
    check()
