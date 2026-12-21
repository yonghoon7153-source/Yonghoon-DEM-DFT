"""Recheck 12-21 (registration addendum v25 section 3 limit; W2 / W3 = honest POST_LOOP controls): a TerminationSignal raised (Python trace, no OS signal)
in the core tracker's frame after the locked core returned and before `tr.returned = True` (window (b)).  Expected per
the addendum: PRE_STEP with observer calls = all steps and no core-return record -> TECH-tool (fail-closed).  The
same cut one line earlier (before the core call) is the honest PRE_STEP control.  Run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, sys

d = t._drv()
t.setUpModule()
eng = t.cm.load_engine(t.REPO)
DT = 0.5 * t.cm.dt_cfl(12)
VB = t.cm.V_B
PH = [("PINCH", 3, DT, 0.0, -VB), ("DWELL", 2, DT, 0.0, 0.0), ("RELEASE", 3, DT, 0.0, VB), ("HOLD_FREE", 2, DT, 0.0, 0.0)]
with open(d.__file__, encoding="utf-8") as _f:
    src = _f.read().splitlines()
L_MARK = next(i + 1 for i, s in enumerate(src) if s.strip() == "tr.returned = True")
L_CALL = next(i + 1 for i, s in enumerate(src) if s.strip() == "out = real(*args, **kwargs)" and i + 1 == L_MARK - 1)


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=True, default=str))


def trial(label, line, code_name="_r3_core_tracker", code_file=None):
    code_file = code_file or d.__file__
    fired = {"n": 0}

    def local(fr, ev, arg):
        if ev == "line" and fr.f_lineno == line and fired["n"] == 0:
            fired["n"] += 1
            sys.settrace(None)
            raise d.TerminationSignal("synthetic")
        return local

    def glob(fr, ev, arg):
        if ev == "call" and fr.f_code.co_name == code_name and fr.f_code.co_filename == code_file:
            return local
        return None

    sys.settrace(glob)
    try:
        rec = d.run_smoke(eng, cells=12, seed=202, phases=PH, y_blade0=t.r2.Y_BLADE0_R2, y_b_end_snap=None)
    finally:
        sys.settrace(None)
    e = rec.get("exception") or {}
    ob = rec.get("observer") or {}
    a = d.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    show(label, line=line, fired=fired["n"], status=rec.get("status"), timing=e.get("timing"),
         place=[e.get("phase"), e.get("phase_step"), e.get("steps_done")], cause_type=e.get("python_cause_type"),
         calls=ob.get("real_projection_calls"), core_return_records=sum(1 for r in rec.get("nonfinite_records") or []
                                                                     if isinstance(r, dict) and r.get("site") == "core_return"),
         cls=a["class"], tool=a["tech_reasons_tool"][:3], action=d.resolve_arm([a]).get("next_action"))


trial("W1 window (b): after the core returned, before the tracker mark", L_MARK)
trial("W0 control: before the core call (core not entered)", L_CALL)
trial("W2 POST_LOOP: tracker line after the mark (return out)", L_MARK + 1)
trial("W3 POST_LOOP: locked core frame after its loop (L1649 elapsed_s)", 1649, d.CORE_FUNC_NAME, d.s3b.__file__)
t.tearDownModule()
