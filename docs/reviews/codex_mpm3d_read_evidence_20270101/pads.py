"""SELF-289: independent impulses on the two plates, not a registered arm.
Two disjoint solid pads launch *away* from the middle, in a periodic column.
No prescribed force traces, no monkeypatches. CPU only, states are temporary.
"""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import tempfile, contextlib, io
import suyoung_3d_shear_dev as S
E=S.E

def test(r=.5,H=18.,gap=10.,travel=6.,mach=.01):
    dx=1/8
    w=4*dx
    def column(v):
        a=r*travel
        b=a+H+gap
        lid=b+H+(1+r)*travel
        pads=[E.Box((0.,0.,z*dx),(w,w,(z+H)*dx),0,velocity=(0.,0.,sgn*r*v)) for z,sgn in ((a,-1),(b,1))]
        bed=E.bed_from_bodies(pads,materials=(E.material_se(sigma_y_gpa=.426),),friction=((.5,),),
                              box_um=(w,w,lid*dx+.5),cells_per_um=8,lid_um=lid*dx)
        bed.info.update(cells_per_d_se=8,d_se_um=1.)
        return bed
    speed=S.clock(column(0.),platen_mach=mach)["v_wall"]
    bed=column(speed)
    side=S.PathProgram(a_gpa=.1,a_steps=1200,a_shear=0.,speed=.25,servo_mean_frames=40)
    print("test gap, speed ratio, pad thickness, lid travel, mach",gap,r,H,travel,mach,"wall speed",speed,"initial porosity",1-2*H/(2*H+gap+(2*r+1)*travel))
    with tempfile.TemporaryDirectory() as d:
        E.start("cpu",threads=1)
        with contextlib.redirect_stdout(io.StringIO()):
            receipt=S.run_bed(bed,d,name="pads",target_gpa=.3,platen_mach=mach,
                          slow_at=.30,slow_factor=.25,servo_kp=10.,hold_steps=120,damp_hold=.05,
                          mu_floor=1.,mu_lid=1.,plate_cells=3,mu_plate=1.,
                          side=side,state_every_steps=0,max_frames=310,
                          engine_options=dict(touch_rule="local_gap",wall_touch_rule="local_gap",transfer="double"))
        frames=receipt["frames"]
        load=[a for a in frames if (a["stage"],a["phase"])==("A","load")]
        by=[a for a in frames if (a["stage"],a["phase"])==("A","hold")]
        path=Path(d)/"pads.part1.state_end_load_A.npz"
        print("observation cap",receipt["status"],"load-ended",path.exists(),"frames load",len(load),"hold",len(by))
        if not load:return
        print("steps phase lid_speed_ratio porous lid_MPa floor_MPa inside_MPa unsolved")
        idx=int(np.argmax([min(a["p_lid_gpa"],a["p_floor_gpa"]) for a in load]))
        for a in ((load[-6:]+by[:6]) if by else load[max(0,idx-5):idx+9]):
            print(a["steps"],a["phase"],round(-a["lid_v"]/speed,5),round(a["porosity"],6),
                  *(round(1e3*a["p_"+k+"_gpa"],5) for k in ("lid","floor","inside")),a["unsolved"])
        print("slow first after frame",next((j for j,f in enumerate(load) if -f["lid_v"]/speed<.5),None),"unsolved load sum",sum(f["unsolved"] for f in load))
        if path.exists():
            with np.load(path,allow_pickle=False) as data:
                for key,labels in (("mx",bed.mbody),("x",bed.body)):
                    z=data[key][:len(labels),2]/bed.dx
                    print("end of load A separation in cells",key,z[labels==1].min()-z[labels==0].max())
        if by:
            print("A hold observations beyond 40",len(by[40:]),
                 "inside outside 80-120 MPa",sum(not .08<=f['p_inside_gpa']<=.12 for f in by[40:]),
                 "lid outside 80-120 MPa",sum(not .08<=f['p_lid_gpa']<=.12 for f in by[40:]),
                 "zero lid means",sum(f["p_lid_gpa"]==0 for f in by[40:]))
            print("mean inside MPa first 10 holding frames",1e3*np.mean([a["p_inside_gpa"] for a in by[:10]]))
if __name__=="__main__":
    test(*map(float,sys.argv[1:]))
