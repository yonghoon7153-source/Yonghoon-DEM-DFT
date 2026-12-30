"""Read all four draft lines. Parser capture only for --arch cuda; no device, no packing.
Use the same controls for CPU miniatures, shortening the stages and requests.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
import contextlib
import io
import re
import shlex
from dataclasses import replace
from pathlib import Path
import tempfile
from unittest.mock import patch
import numpy as np
from cuts import E,S,run,arrays

def read():
    text=Path("docs/data/suyoung_3d_shear_dev_20261230/README.md").read_text(encoding="utf-8")
    common=re.search(r"\x60COMMON\x60 = \x60([^\x60]+)\x60",text)[1]
    ads=re.findall(r"\x60(--name [^\x60]+)\x60",text)
    assert len(ads)==4
    arms={}
    def capture(b,out,**kw):
        arms[kw['name']]=dict(kw)
        return dict(parts=[dict(run="stub",part=1,status="DRY",go_on_from=None,schedule={},wall_s=0.,s_per_step=0.)],exit_code=0)
    with patch.object(E,'start') as devices, patch.object(E,'bed_from_packing') as beds, patch.object(S,'run_bed',capture), contextlib.redirect_stdout(io.StringIO()):
        for a in ads:
            assert S.main(shlex.split(common+" "+a))==0
        assert len(devices.call_args_list)==4 and all(q==devices.call_args_list[0] for q in devices.call_args_list)
        assert len(beds.call_args_list)==4 and all(q==beds.call_args_list[0] for q in beds.call_args_list)
        k=beds.call_args.kwargs
    print("parser only: same device options and packing options x4",k['cells_per_d_se'],k['seed'],k['lx_um'],k['ly_um'],k['lz_um'])
    for a,q in arms.items():
        dif=[k for k,v in q.items() if v!=arms["rough"][k]]
        print(a,"different keys",dif,"mu",q["mu_plate"],"shears",q["side"].a_shear,q["side"].b_shear,q["resume"],q['allow_change'])
        assert not set(dif)-{'side','name','mu_plate','resume','allow_change'}
        assert replace(q['side'],a_shear=0.,b_shear=0.)==arms["rough"]["side"]
    return arms,k

def clock(arms,k):
    # Only two placeholder particles in a box to specify the units. No solver, grid allocation or packing.
    b=E.bed_from_bodies([E.Sphere((.5,.5,.5),.25,0),E.Sphere((1.5,.5,.5),.25,1)],materials=k['materials'],
                        friction=np.full((2,2),.5),box_um=(k['lx_um'],k['ly_um'],k['lz_um']),cells_per_um=k['cells_per_d_se'],lid_um=k['lz_um'])
    q=arms["rough"]
    c=S.clock(b,platen_mach=q['platen_mach'],hold_steps=q["side"].a_steps)
    bclk=S.clock(b,platen_mach=q['platen_mach'],hold_steps=q["hold_steps"])
    n,m=c['hold_steps_eff'],bclk['hold_steps_eff']
    way=c['dt']*b.lx_um*q['side'].speed*c['v_wall']
    print("8c scheduled A B",n,m,"um/step",way,"Hmax(A,B) um",n*way,m*way/.1,"h at .1s/step A B",n/36000,m/36000)
    print("B loading 5080/10180 in stage-A units and excess minutes at .1s/step",5080/n,10180/n,5100/600)
    for H in [11.6,11.666,11.67,11.7,18.]:
        for name in ['low','high']:
            class State:
                side_program=arms[name]["side"]
            try:
                S.PathSchedule(State(),a_steps=n,unit=n/q['side'].a_steps,hold_steps=m,target_gpa=.3,v_wall=c["v_wall"],dt=c["dt"],z_lid0=H/b.lx_um,
                   z_floor=0.,dx=b.dx,solid_volume=.01,box_area=1.,max_unload_steps=1000,detach_confirm_steps=20,detach_rest_steps=20,
                   servo_kp=10.,stop_after='hold')
                result="accepted"
            except E.Refused as ex:
                result=str(ex).split(" at the height")[0]
            print("start height um",H,name,result)

def run_tiny(d,arms,k):
    b=E.bed_from_bodies([E.Sphere((.625,.75,.5),.5,0),E.Sphere((1.875,.75,.5),.5,1)],
       materials=k['materials'],friction=np.full((2,2),.5),box_um=(2.5,1.5,1.6),cells_per_um=8,lid_um=1.15)
    b.info.update(cells_per_d_se=8,d_se_um=1.)
    # No packing. Same particles for all. Only lengths and strains scaled down.
    def tiny(tag,name,branch=False,**changes):
        kw=dict(arms[tag])
        for a in ('resume','name','allow_change','max_frames'):kw.pop(a)
        kw.update(hold_steps=240,state_every_steps=0,
          side=replace(kw['side'],a_steps=360,a_shear=.015 if tag=="low" else 0.,b_shear=.01 if tag=="high" else 0.))
        if branch:
            kw.update(resume=d/Path(arms[tag]['resume']).name,allow_change=arms[tag]['allow_change'])
        kw.update(changes)
        return run(d,name,bed=b,**kw)
    for tag in ("rough","smooth","low","high"):
        rec=tiny(tag,tag if tag in ("rough","smooth") else tag+"direct")
        part=rec['parts'][-1]
        print("mini",tag,"status",rec['status'],"damping",part['damping_per_step']['hold'],"unsolved total",sum(r['unsolved'] for r in rec['frames']))
        for s in part['schedule']['stages']:
            rows=[r for r in rec['frames'] if r['stage']==s['stage'] and r['phase']=='hold']
            weight=[r['steps']-rec['frames'][i-1]['steps'] for i,r in enumerate(rec['frames']) if r['stage']==s['stage'] and r['phase']=='hold']
            p=np.average([r['p_inside_gpa'] for r in rows],weights=weight)
            print(" stage",s['stage'],"load/hold",s['load_steps'],s['steps'],"p_lid/p_inside MPa %.6f %.6f shear %.9f" % (1000*s["p_mean_gpa"],1000*p,s['shear']))
        if tag in ('low','high'):
            fork=tiny(tag,tag,True)
            u,v=arrays(d/rec['go_on_from']),arrays(d/fork['go_on_from'])
            print(" fork",tag,"changed settings",list(fork['parts'][-1]['changed']),"changed final fields",[k for k in u if u[k]!=v[k]],"equal frames",E.read_frames(d/(tag+".json"))==rec['frames'])
    for i,kw in enumerate([dict(allow_change=None),dict(allow_change=None,mu_plate=.8),dict(allow_change=None,damp_hold=.01),
                             dict(allow_change=None,servo_kp=7.),dict(allow_change=None,plate_cells=2),
                             dict(mu_plate=.8),dict(damp_hold=.01),dict(servo_kp=7.)]):
        # last three keep the README reason token; run only a single further frame.
        try:
            r=tiny("low","change"+str(i),True,max_frames=1,**kw)
            print(" delta",kw,"accepted",r['status'],"changed",sorted(r['parts'][-1]['changed']))
        except E.Refused as ex:
            print(" delta",kw,"rejected",str(ex).split(" ->")[0][:70])

if __name__=="__main__":
    arms,k=read()
    clock(arms,k)
    with tempfile.TemporaryDirectory() as d:run_tiny(Path(d),arms,k)
