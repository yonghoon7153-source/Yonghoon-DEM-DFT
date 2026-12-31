"""Observe real calls to the pinned solver, without modifying any functions.
Report true diagonally scaled residual and dissipation separately from current.
Both 111-grain states; order of z calls: complete, then cut, when connected.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_3d_contact_area as A
import suyoung_3d_transport as T
base=ROOT/"docs/data/suyoung_3d_transport_20261231"

def listener(frame,event,result):
    if event!="return" or frame.f_code is not T.solved.__code__ or result is None: return
    data=frame.f_locals
    a,b,w=data["a"],data["b"],data["inverse"]
    x,it,prop=result
    q=frame.f_back.f_locals
    r=b-a@x
    calc=np.sqrt((r**2*w).sum()/max(1e-80,(b**2*w).sum()))
    axis=q.get("axis",2)
    net=q["net"]
    if axis==2:
        f=q["floor"]@(1-x)
        o=q["lid"]@x
        work=q["floor"]@(1-x)**2+q["lid"]@x**2
    else:
        f=q["w"]@((x[q["i"]]-x[q["j"]]+q["h"])*q["h"])
        o=f
        work=0.
    for j,(face,g) in enumerate(zip(net.faces,q["g"])):
        h=q["h"] if j==axis and axis<2 else 0.
        work+=g@((x[face.below]-x[face.above]+h)**2)
    err=max(abs(f-work),abs(o-work))/max(1e-80,work)
    print('xyz'[axis],len(b),q['boundary_um'],it,*('%.8g'%z for z in (prop,calc,abs(r).max(),err)))
    assert it<20000 and calc<1e-7
for name in ("bed_held_300MPa.npz","bed_opened_50MPa_nothing_tied.npz"):
    with np.load(base/name,allow_pickle=False) as data:
        kw={k:data[k] for k in ('points_um','body','is_am','radius_um')}
        kw.update(sides_um=tuple(map(float,data['sides_um'])),cell_um=float(data['cell_um']),floor_um=0.0,lid_um=float(data['lid_um']))
    kw["made"]=np.vstack([A.directions(n) for n in np.bincount(kw["body"])])
    for kind in ["SE","AM"]:
        print(name,kind,"axis n boundary steps recursive actual max_abs flux_work_relative")
        sys.setprofile(listener)
        try:
            rows=T.read(**kw,axes="xyz",carriers=(kind,),boundaries_um=(0.,1.5))['carriers'][kind]['answers']
        finally: sys.setprofile(None)
        for a in rows:
            print("f:",a['boundary_um'],*(a[k] for k in ("f_x","f_y","f_z","f_z_inside")))
