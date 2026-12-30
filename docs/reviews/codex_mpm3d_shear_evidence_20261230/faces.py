"""Compare nominal faces, marker faces and exact integral on the SAME state.
Analytic solution: periodic stack in series at uniform 0.300 GPa. No steps.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from known import AM, SE, E, S, stretch, np, P

def one(L, plate):
    E.start("cpu",threads=1)
    ja,js=stretch(AM),stretch(SE)
    H=9.
    w=.5
    heights=np.array([L,H-L])
    j=np.array([ja,js,ja,ja])
    init=heights/j[:2]
    bed=E.bed_from_bodies([E.Box((0,0,0),(w,w,init[0]/8),0),E.Box((0,0,init[0]/8),(w,w,sum(init)/8),1)],
              materials=(AM,SE), friction=np.full((2,2),.5), box_um=(w,w,2.),cells_per_um=8,lid_um=sum(init)/8)
    b=S.with_plates(bed,plate)
    sim=S.ShearEngine(b,mu_floor=1.,mu_lid=1.,touch_rule="local_gap",wall_touch_rule="local_gap",transfer="double")
    notes=sim.state()
    ref=np.array([plate,plate+init[0],0.,plate+sum(init)])
    cur=np.array([plate*ja,plate*ja+L,0.,plate*ja+H])
    for key,ids in (("x",b.body),("mx",b.mbody)):
        z=(notes[key][:,2]-b.z_floor)/b.dx
        notes[key][:,2]=b.z_floor+b.dx*(cur[ids]+(z-ref[ids])*j[ids])
    notes["F"][:,2,2]=j[b.body]-1.
    notes["host"][0]=b.z_floor+(2*plate*ja+H)*b.dx
    sim.set_state(notes)
    lo=notes['mx'][b.mbody==2,2].max() if plate else b.z_floor
    hi=notes['mx'][b.mbody==3,2].min() if plate else sim.z_lid
    assert abs((hi-lo)/b.dx-H)<1e-11
    exact_am=(L-H/4)/(H/2)
    print("AM_cells %.6f SE_cells %.6f plate %d exact_p_MPa 300 exact_share %.9f"%(L,H-L,plate,exact_am))
    results=[]
    for kind,(z0,z1) in (("actual",(lo,hi)),("tool",sim.span())):
        p=sim.readings_between(z0,z1) if kind=="actual" else sim.readings()
        h=(z1-z0)/b.dx
        left=((z0-lo)+(z1-z0)/4.)/b.dx
        right=left+h/2.
        n=np.rint(init*2).astype(int)
        spacing=heights/n
        rows=[np.arange(k)*step+step/2+origin for k,step,origin in zip(n,spacing,[0.,L])]
        counts=np.array([np.sum((r>=left)&(r<=right)) for r in rows])
        weight=spacing*counts
        expected=P*sum(weight)/(h/2)
        ac=p['p_inside_gpa']
        measured=p['share_inside'][0]
        print(" ",kind,"h=%.9f band=[%.9f,%.9f] centres=%d+%d discrete_MPa=%.6f read_MPa=%.6f rel_pct=%+.6f share=%.9f"%
              (h,left,right,*counts,expected*1000,ac*1000,(ac/P-1)*100,measured))
        assert abs(ac/expected-1)<1e-4 and abs(measured-weight[0]/sum(weight))<1e-4
        results.append(ac)
    return results

if __name__=="__main__":
    for h in (3.002,3.006):
        for pl in (0,3):
            one(h,pl)
