#!/usr/bin/env python3
"""Honest input in numpy types (the area tool returns numpy arrays; its boundary flags are `boundary_area > 1e-12` = numpy.bool_)."""
import numpy as np
from atk import *
r0=bed()
def conv(r,what):
    if "flag" in what: r=r._replace(particles=tuple(p._replace(boundary=np.bool_(p.boundary)) for p in r.particles))
    if "ids" in what:
        r=r._replace(particles=tuple(p._replace(pid=np.int64(p.pid)) for p in r.particles),faces=tuple(f._replace(face_id=np.int64(f.face_id),i=np.int64(f.i),j=np.int64(f.j)) for f in r.faces),
            bonds=tuple(b._replace(bond_id=np.int64(b.bond_id),i=np.int64(b.i),j=np.int64(b.j)) for b in r.bonds),breaks=tuple((np.int64(b),np.int64(s)) for b,s in r.breaks),S3_step=np.int64(r.S3_step),
            setup=(r.setup[0],np.int64(r.setup[1]),r.setup[2]),face_list=(np.int64(r.face_list[0]),r.face_list[1]),
            holds={s:h._replace(records=tuple((np.int64(m),p,v) for m,p,v in h.records),dump_step=np.int64(h.dump_step),forces={np.int64(b):v for b,v in h.forces.items()}) for s,h in r.holds.items()})
    if "reals" in what:
        g=lambda x:np.float64(x)
        r=r._replace(particles=tuple(p._replace(R_um=g(p.R_um)) for p in r.particles),faces=tuple(f._replace(A_GB_um2=g(f.A_GB_um2),d_um=g(f.d_um),n=np.array(list(map(float,f.n))),c=np.array(list(map(float,f.c)))) for f in r.faces),
            bonds=tuple(b._replace(a_req_um=g(b.a_req_um),a_used_um=g(b.a_used_um),F_rc_nN=g(b.F_rc_nN)) for b in r.bonds),setup=r.setup[:2]+(g(r.setup[2]),),
            holds={s:h._replace(records=tuple((m,g(p),g(v)) for m,p,v in h.records),forces={b:np.array(list(map(float,v))) for b,v in h.forces.items()}) for s,h in r.holds.items()})
    return r
ref=pack(r0).files
for what in (("ids",),("reals",),("ids","reals"),("flag",)):
    runs={k:conv(r,what) for k,r in r0.items()}; got=look(runs); f=pack(runs).files
    print(what,"GO",sum(v[0]=="GO" for v in got.values()),"of 8 · same bytes",f==ref,"·",{k:n for v in got.values() for w in v[1].values() for k,n in w.items()})
