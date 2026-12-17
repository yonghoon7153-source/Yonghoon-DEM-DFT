"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

from unittest import mock
n=t._R7_R5
sig=t._v23_signal_ex(d)
ok=dict(sig,timing="IN_STEP",steps_done=n,phase="RELEASE",phase_step=5)
def cut(label,ex=ok,fields=("j_bt",),calls=n,core=False):
    records=[t.nf_step(p,"RELEASE",5,n) for p in fields]
    rec,rr=t._v23_exc_receipt(d,"R7",records,calls=calls,ex=ex)
    if core:rec["core_result_raw"]=[]
    r=d.classify_attempt(rec,rr,d.spec_by_tag()["R7"])
    show(label,fields=fields,step=ex.get("steps_done"),timing=ex["timing"],calls=calls,cls=r["class"],action=d.resolve_arm([r]).get("next_action"))
cut("genuine pre shape",sig,(),0)
cut("before increment",ok,(),n-1)
cut("matching prefix")
cut("pre with late record",sig)
cut("bad step",dict(ok,steps_done=n-1))
cut("bad phase",dict(ok,phase="PINCH"))
cut("late post",dict(ok,timing="POST_LOOP"))
cut("missing",calls=None)
cut("negative",calls=-1)
cut("malformed core",core=True)
cut("repeat",fields=("j_bt","j_bt"))
cut("ordering",fields=("W_b","j_bt"))
cut("broken chain",fields=("j_bt","w_blade"))
cut("earlier",calls=n+1)
for k in (1,2,3):
    class Interrupt(list):
        def append(self,x):
            super().append(x)
            if len(self)==k:raise d.TerminationSignal("synthetic")
    obs=d.R3Observer(t._V23_PHASES,sigma_y=t.cm.SIGMA_Y)
    obs.e_scale,obs.e_scale_status=7*t.cm.U_REF,"OK"
    obs.pinch_dts=Interrupt()
    wrap=obs.wrap(lambda *a,**kw:(0.5,0.0))
    with mock.patch.object(t.cm,"grid_ke",return_value=1.0):
        try:
            for i in range(k):
                wrap(t.np.zeros((1,2)),t.np.ones(100),t.np.zeros((1,2)),0.,0.,-t.cm.V_B,0.1,600)
        except d.TerminationSignal:pass
    try:
        ip=obs.report()["loads_observed"]["I_pinch"]
    except Exception as exc:ip=type(exc).__name__
    show("cut"+str(k),lens=[len(obs.pinch_dts),len(obs.pinch_ps)],I_pinch=ip,paired=sum(a*b for a,b in zip(obs.pinch_ps,obs.pinch_dts)))
t.tearDownModule()
