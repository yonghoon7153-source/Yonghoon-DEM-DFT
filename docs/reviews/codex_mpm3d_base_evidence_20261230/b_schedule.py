"""A lid program with deterministic pressure feedback. Schedule only.
No bed, no restart on a production file. DEVELOPMENT_DATA_ONLY, physics_result false.
"""
import sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path.cwd()/'scripts'))
import suyoung_3d_shear_dev as sh

def new():
    sim=SimpleNamespace(side_program=sh.SideProgram(after=.10,keep='height'))
    return sh.ShearSchedule(sim, target_gpa=.3, v_wall=.01, dt=.01, z_lid0=1., z_floor=0.,
           dx=.01, solid_volume=.60, box_area=1., hold_steps=200, max_unload_steps=10000,
           detach_confirm_steps=100,detach_rest_steps=100,servo_kp=4.,stop_after='hold')

def tick(s,P):
    n,v=s.plan()
    z=s.s['z']
    for _ in range(n):
        z=s.move(z,v)
    s.update(z,P,P)
    return n if s.sim.side_v[0] else 0
for mean in (.300,.303,.330):
    s=new()
    while s.phase=='load':
        assert not s.done
        tick(s,.3 if s.s['z']<.86 else .01)
    initial=0
    while s.shearing:
        initial+=tick(s,mean)
    print('pressure',mean,'end of shear',initial,'steps height',s.s['z'],'gamma',s.report()['shear_after'])
    for i in range(5):
        tick(s,mean)
    mid=s.dump()
    while not s.done:
        assert tick(s,mean)==0
    print('  uninterrupted',s.status,s.s['way'],s.s['z'],s.report()['shear_after'])
    for tag,st in [('mid_hold',mid),('after_hold',s.dump())]:
        q=new()
        q.restore(st)
        print(' ',tag,'asked again?',q.shearing,'hold steps before and after restore',st['hold'],q.s['hold'])
        extra=0
        while not q.done:
            extra+=tick(q,mean)
        print('    expected_extra_steps=0 actual=%d additional_side_travel=%.8g'%(extra,q.s['way']-s.s['way']))
