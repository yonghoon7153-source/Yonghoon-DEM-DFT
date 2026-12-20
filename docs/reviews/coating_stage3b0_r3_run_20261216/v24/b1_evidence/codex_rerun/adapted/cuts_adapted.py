"""Synthetic receipts and controls only. Run at the pinned tree root with the test environment."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, copy, math, tempfile
from pathlib import Path
d=t._drv()
t.setUpModule()
def show(label,**kw):
    print(label,json.dumps(kw,sort_keys=True,ensure_ascii=False))

# Short control seed. A Python trace event raises the tool's exception, never an OS signal.
eng=t.cm.load_engine(t.REPO)
import linemap  # scratch adaptation: the v2.3 line is found by content (identical text) in this copy
LMAP={n:linemap.mapped(d.__file__,n) for n in (1004,1005,1006,1011,1056,1064,1071)}
def trial(kind,k,line):
    def watch(fr,event,arg):
        if fr.f_code.co_filename != d.__file__:return None
        if fr.f_code.co_name!="<lambda>" and event=="line" and fr.f_lineno==LMAP[line]:
            state=fr.f_locals.get("self",fr.f_locals.get("obs"))
            n=state.real_calls + int(line in (1004,1005,1006))
            if n==k:
                sys.settrace(None)
                if kind=="MemoryError":raise MemoryError("test")
                raise d.TerminationSignal("synthetic")
        return watch
    try:
        sys.settrace(watch)
        try:
            rec=d.run_smoke(eng,cells=12,seed=202,phases=[("PINCH",5,0.5*t.cm.dt_cfl(12),0.,-t.cm.V_B)],
                            y_blade0=t.r2.Y_BLADE0_R2,y_b_end_snap=None)
        finally:sys.settrace(None)
    except Exception as exc:
        ex=d.attribute_exception(exc,core_returned=False)
        show(kind,k=k,line=line,report_error=type(exc).__name__,timing=ex["timing"],classified_exception=d.classify_exception(ex))
        return
    e=rec.get("exception") or {}
    ob=rec["observer"]
    a=d.classify_attempt(rec,None,None,check_identity=False,run_record_required=False)
    show(kind,k=k,line=line,timing=e.get("timing"),steps=e.get("steps_done"),ph=e.get("phase_step"),
         calls=ob["real_projection_calls"],extra=ob["extra_observation_calls"],ph_calls=ob["calls_by_phase"],
         cls=a["class"],tool=a["tech_reasons_tool"][:2],core=rec["core_result_raw"] is not None,
         action=d.resolve_arm([a]).get("next_action"))
for line in (1004,1005,1006,1011,1056,1064,1071):trial("signal",3,line)
trial("signal",2,1064)
trial("MemoryError",3,1056)
trial("MemoryError",3,1064)
show("guard",blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
