"""Control on A4. Vary ONLY the voxel sampling of the two pinned files.
The companion independent_flow reads the same two beds with another solver.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_3d_contact_area as A
import suyoung_3d_transport as T

def setup(file):
    with np.load(file,allow_pickle=False) as data:
        kw={k:data[k] for k in ('points_um','body','is_am','radius_um')}
        kw.update(sides_um=tuple(map(float,data['sides_um'])),cell_um=float(data['cell_um']),floor_um=0.,lid_um=float(data['lid_um']))
    kw['made']=np.vstack([A.directions(n) for n in np.bincount(kw['body'])])
    return kw

def control():
    base=ROOT/'docs/data/suyoung_3d_transport_20261231'
    names=("bed_held_300MPa.npz","bed_opened_50MPa_nothing_tied.npz")
    beds=[setup(base/f) for f in names]
    print("columns SE_z SE_inside AM_z AM_inside, grid, back")
    for n,p in [(2,0),(2,.5),(3,0),(4,0),(4,.5)]:
        qq=[]
        for label,bed in zip(("held","open"),beds):
            x=bed["points_um"].copy()
            x[:,:2]=(x[:,:2]-p*bed["cell_um"]/n)%bed["sides_um"]
            ans=T.read(**dict(bed,points_um=x),voxel=1/n,axes="z")
            q=[ans['carriers'][kind]['answers'][0][k] for kind in ('SE','AM') for k in ('f_z','f_z_inside')]
            print("grid",n,p,label,*q,ans["voxels"],ans['left_behind'])
            qq.append(q)
        print("  ratio",n,p,np.array(qq[1])/qq[0])
if __name__=="__main__":control()
