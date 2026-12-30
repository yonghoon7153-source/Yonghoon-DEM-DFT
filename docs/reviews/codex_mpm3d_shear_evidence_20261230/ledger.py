"""Two-ball ledger comparison. One switch and identical physical inputs, on one CPU thread.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from cuts import E,S,run,PLAIN,RULES,replace,np,arrays,Path,tempfile

def W(f):
    return sum(f[k] for k in ('w_side','w_lid','w_body'))
def accounted(f):
    return sum(f[k] for k in ('e_kinetic','e_elastic','d_plastic','d_friction','d_rub','d_stop','d_slip','d_damping'))

def pair(d):
    b=E.bed_from_bodies([E.Sphere((.625,.75,.5),.5,0),E.Sphere((1.875,.75,.5),.5,1)],
       materials=(E.material_am(),E.material_se(sigma_y_gpa=.426)),friction=np.full((2,2),.5),
       box_um=(2.5,1.5,1.6),cells_per_um=8,lid_um=1.15)
    b.info.update(cells_per_d_se=8,d_se_um=1.)
    for b_shear in [0.,.012]:
        # Plate thickness, hold damping, speed and servo of the four draft lines. Shorter holds.
        side=replace(PLAIN,a_steps=360,b_shear=b_shear)
        ref=None
        for c in [False,True]:
            r=run(d,"case%d%s"%(int(c),str(int(b_shear*1000))),side=side,bed=b,hold_steps=320,
                  engine_options=dict(**RULES,**({"book_stops":True} if c else {})))
            assert r["parts"][-1]["settings"]["book_stops"]==c
            a=next(row for row in reversed(r["frames"]) if row["stage"]=="B" and row["phase"]=="load")
            f=r["frames"][-1]
            rest=(W(f)-W(a))-(accounted(f)-accounted(a))
            delta=f["remainder"]-a["remainder"]
            assert abs(rest-delta)<1e-14
            print("asked B",b_shear,"book_stops",c,"steps",f["steps"],"W",W(f),"W_side",f["w_side"],
                  "R/W pct",100*f["remainder"]/W(f),"stop/W pct",100*f["d_stop"]/W(f),
                  "B dR",rest,"B dR/dW_side pct",100*rest/f["w_side"] if f["w_side"] else None,
                  "unsolved",sum(t['unsolved'] for t in r['frames']))
            vals=arrays(d/r['go_on_from'])
            if ref:
                other,q=ref
                diff=[k for k in vals if vals[k]!=other[k]]
                print("  changed final arrays",diff,"check R_default - R_full - d_stop",q['remainder']-f['remainder']-f['d_stop'])
                assert set(diff)<=set(['sums']) and abs(q['remainder']-f['remainder']-f['d_stop'])<1e-14
            ref=(vals,f)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d: pair(Path(d))
