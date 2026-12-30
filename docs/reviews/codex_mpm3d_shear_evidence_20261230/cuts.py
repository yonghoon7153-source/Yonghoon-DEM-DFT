"""Synchronous local SIGTERM at an exact step, including a full but not yet flushed frame.
DEVELOPMENT_DATA_ONLY / physics_result=false. Only a small periodic column.
"""
import contextlib
import io
from dataclasses import replace
import json
import signal
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
import numpy as np
sys.path.insert(0, str(Path.cwd() / "scripts"))
import suyoung_3d_shear_dev as S
E = S.E

def column():
    a = 3 / 8
    b = E.bed_from_bodies([E.Box((0., 0., 0.), (a, a, 1.))], materials=(E.material_se(sigma_y_gpa=.426),),
                          friction=[[.5]], box_um=(a, a, 1.6), cells_per_um=8, lid_um=1.1)
    b.info.update(cells_per_d_se=8, d_se_um=1.)
    return b

BED = column()
RULES = dict(touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", list_fraction=.5)
BASE = dict(target_gpa=.3, platen_mach=.01, hold_steps=120, damp_hold=.05, engine_options=RULES, mu_floor=1.,
            mu_lid=1., plate_cells=3, mu_plate=1., slow_at=.3, slow_factor=.25, servo_kp=10., state_every_steps=0)
PLAIN = S.PathProgram(a_gpa=.1, a_steps=180, speed=.25, servo_mean_frames=40)
SHEAR = replace(PLAIN, a_shear=.004, b_shear=.002)

def run(d, name, *, side=SHEAR, cut=None, bed=BED, **opts):
    orig = S.PathSchedule.move
    def hook(s, z, v):
        if cut == s.sim.steps + 1:
            assert callable(signal.getsignal(signal.SIGTERM))
            signal.raise_signal(signal.SIGTERM)  # own process, before the chosen step is finished
        return orig(s, z, v)
    with contextlib.redirect_stdout(io.StringIO()), patch.object(S.PathSchedule, "move", hook):
        E.start("cpu", threads=1)
        rec = S.run_bed(bed, d, name=name, side=side, **{**BASE, **opts})
    assert rec['exit_code'] == (143 if cut else 0), rec['status']
    return rec

def arrays(file):
    with np.load(file, allow_pickle=False) as st:
        return {k: st[k].tobytes() for k in ("host", "x", "v", "F", "C", "mx", "colour", "sums", "frame", "frame_loads", "schedule")}

def brief(rows):
    return [round(sum(r['p_inside_gpa'] for r in rows if r.get("stage")==st and r.get("phase")=="hold")/
                  max(1,sum(1 for r in rows if r.get("stage")==st and r.get("phase")=="hold"))*1000,6) for st in 'AB']

def check(d):
    u = run(d, "ref")
    ref = E.read_frames(d/"ref.json")
    last = arrays(d/u["go_on_from"])
    print("whole", len(ref), u['parts'][-1]['schedule']['stages'])
    where = {(s, p):[r['steps'] for r in ref if r['stage']==s and r['phase']==p] for s in 'AB' for p in ['load','hold']}
    print("ranges", [(k, (v[0], v[-1])) for k, v in where.items()], "mean of inside frame samples MPa",brief(ref))
    print("first shearing frame ends", [(r['steps'], r['side_v']) for r in ref if r['phase']=='hold' and r['steps'] in (where['A','hold'][0],where['B','hold'][0])])
    cuts = {1, 19, 20, 21}
    for k, v in where.items():
        cuts.update([v[-1]-1,v[-1]])
        if k[1]=="hold":
            cuts.update([v[0]-13, v[0], v[0]+1, v[-1]-26])
    for n in sorted(cuts):
        name="c"+str(n)
        first=run(d,name,cut=n)
        with np.load(d/first['go_on_from']) as st:
            buf=int(st['frame'][0])
        rec=run(d,name,resume=d/first["go_on_from"])
        rows=E.read_frames(d/(name+".json"))
        assert len(rows)==len(ref)
        a2=arrays(d/rec['go_on_from'])
        state=[k for k in last if last[k]!=a2[k]]
        ne=[(x['steps'],[k for k in sorted(x.keys()|y.keys()) if x.get(k)!=y.get(k)]) for x,y in zip(ref,rows) if x!=y]
        print("cut",n,"buffered",buf,"changed_final",state,"changed_rows",ne)
        if ne:
            a,b=next((x,y) for x,y in zip(ref, rows) if x!=y)
            print("  details", {k:(a.get(k),b.get(k)) for k in ne[0][1]}, "mean by tagged hold frames MPa",brief(rows))
    print("same request, saved at flushed stage boundaries")
    for tag in ["load_A","stage_A","load_B"]:
        nm="from_"+tag
        r=run(d,nm,resume=d/("ref.part1.state_end_"+tag+".npz"))
        print(tag,"rows_equal",E.read_frames(d/(nm+".json"))==ref,"final_equal",last==arrays(d/r["go_on_from"]))

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        check(Path(d))
