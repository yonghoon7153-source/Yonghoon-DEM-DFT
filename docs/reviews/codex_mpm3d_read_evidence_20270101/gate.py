"""Direct, threshold-level and frame-alias checks on the pinned path state machine."""
from pathlib import Path
import sys
import math
import numpy as np
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from types import SimpleNamespace
import suyoung_3d_shear_dev as S

def controller(plate=3):
    sim=SimpleNamespace(side_program=S.PathProgram(a_gpa=.1,a_steps=1200,speed=.25,servo_mean_frames=40),
                        plate=plate,p_floor=0.,bed_shear=np.zeros(2))
    ctl=S.PathSchedule(sim,a_steps=1200,target_gpa=.3,v_wall=.02,dt=.01,z_lid0=2.,z_floor=1.,
                       dx=.05,solid_volume=.4,box_area=1.,hold_steps=100,max_unload_steps=5000,
                       detach_confirm_steps=40,detach_rest_steps=40,slow_at=.3,slow_factor=.25)
    return ctl
def check(label,pairs,*,z=1.8,plate=3,hold=False):
    r=controller(plate)
    print(label,"porosity fall (pp)",100*(r.porosity0-r.porosity(z)))
    for p,q in pairs:
        assert r.s['phase']=='load'
        r.sim.p_floor=q*.001
        r.update(z,p*.001,p*.001)
        print(" ",p,q,"slow, count, stage",r.s['slow'],r.s['above'],r.s['phase'])
    assert (r.s['phase']=='hold')==hold
    return r.s
assert not check("too early",[(150,150)]*3,z=1.95)["slow"]
assert not check("below",[(29.999,29.999)])["slow"]
for pair in [(30,0),(0,30)]:assert check("equality",[pair])["slow"]
check("one side only",[(137,19),(669,19),(150,19)])
check("no inserted plate",[(137,19),(669,19),(150,19)],plate=0,hold=True)
check("reset on one miss",[(100,100)]*2+[(100,99.999)]+[(100,100)]*3,hold=True)
# Means can coincide without concurrent loading in any individual step.
top=np.repeat([220.,0.],10)
bottom=top[::-1]
print("simultaneous steps",np.count_nonzero((top>=100)&(bottom>=100)))
check("opposite impulses",[(top.mean(),bottom.mean())]*3,hold=True)
print("measured ratio (rounded inputs, requester)",.052/.095)
print("null same sign chances for 3 and 5 independent continuous symmetric signs",2/2**3,2/2**5)
print("15% threshold reference denominator check: 1.151/1 vs 1/1.151",100*(1.151-1),100*(1/1.151-1))
