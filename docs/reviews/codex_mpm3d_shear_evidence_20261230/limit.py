"""Spring and the documented 8c command's clock, lengths, target, damping protocol and servo.
Only the lid program runs. DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from cuts import E,S,PLAIN,replace
from types import SimpleNamespace
import json
import numpy as np
b=E.bed_from_bodies([E.Sphere((.5,.5,.5),.25,0),E.Sphere((1.5,.5,.5),.25,1)],
       materials=(E.material_am(),E.material_se(sigma_y_gpa=.426)),friction=np.full((2,2),.5),box_um=(20.,20.,18.),cells_per_um=8,lid_um=18.)
c=S.clock(b,platen_mach=.01,hold_steps=140000)
m=S.clock(b,platen_mach=.01,hold_steps=14000)["hold_steps_eff"]
n=c["hold_steps_eff"]
p=replace(PLAIN,a_steps=140000)
def sched(side, state=None):
    s=S.PathSchedule(SimpleNamespace(side_program=side,frame_steps=0),a_steps=n,unit=n/140000,fresh=state is None,
                      hold_steps=m,target_gpa=.3,v_wall=c["v_wall"],dt=c["dt"],z_lid0=18./20,z_floor=0.,
                      dx=b.dx,solid_volume=.4,box_area=1.,max_unload_steps=1000,detach_confirm_steps=20,detach_rest_steps=20,
                      slow_at=.3,slow_factor=.25,servo_kp=10.,stop_after='hold')
    if state is not None:
        s.restore(json.loads(json.dumps(state)))
    return s

def tick(s,free):
    z=s.s['z']
    count,v=s.plan()
    pressures=[]
    dg=0.
    for i in range(count):
        s.sim.frame_steps=i
        z=s.move(z,v)
        dg+=s.sim.side_v[0]*s.p["dt"]/z
        pressures.append(max(0.,free-20*z))  # spring, 1 GPa per um
    s.update(z,sum(pressures)/count,max(pressures))
    return dg

for stage,ask,heights in (('A',replace(p,a_shear=1.),[11.60,11.668,11.70]),('B',replace(p,b_shear=.1),[11.60,11.668,11.70])):
    for eq in heights:
        free=eq+(.1 if stage=='A' else .3)
        s=sched(p)
        while not s.done and not(s.phase=='hold' and 'AB'[s.half]==stage):
            tick(s,free)
        assert not s.done
        h0=s.s["z"]*20
        try:
            f=sched(ask,s.dump())
        except E.Refused as exc:
            print(stage,"equilibrium",eq,"at fork",h0,str(exc).split(":")[0])
            continue
        made=0.
        while not f.done:made+=tick(f,free)
        rec=f.report()['stages']['AB'.index(stage)]
        per_step=f.v_side*f.p["dt"]*20/eq
        print(stage,"equilibrium",eq,"at fork",h0,"status",f.status,"asked",rec["asked"],"record",rec["shear"],
              "per-step sum",made,"missing in steps",(rec["asked"]-made)/per_step,"half-step",per_step/2,
              "target_frames_mean",rec['p_mean_gpa'])
