"""Honest in-process cuts at named source positions (pattern-found, so the same script runs on v2.3 and v2.4).
A Python trace event raises the tool's own exception class (TerminationSignal) or MemoryError; no OS signal."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False))
src = open(d.__file__, encoding="utf-8").read().splitlines()
def find(pat, after=None):
    start = 0
    if after is not None:
        start = next(i for i, s in enumerate(src) if after in s)
    for i in range(start, len(src)):
        if pat in src[i]:
            return i + 1
    return None
POS = {
    "wrap_k_before": (find("k_before = obs._extra("), 1),
    "wrap_real": (find("ret = real(xy, mass, gv"), 1),
    "wrap_inc": (find("obs.real_calls += 1"), 1),
    "wrap_k_after": (find("k_after = obs._extra("), 0),
    "on_calls": (find('st["calls"] += 1', after="def on_step"), 0),
    "on_pinch_dts": (find("self.pinch_dts.append(dt_ph)"), 0),
    "on_pinch_ps": (find("self.pinch_ps.append(p_bn)"), 0),
    "on_pinch_pairs": (find("self.pinch_pairs.append("), 0),
    "on_records": (find('for fld, val in (("j_bn", j_bn)'), 0),
    "on_wb": (find("w_b = cm.blade_work_step(j_bn, j_bt, vxb, vyb)", after="def on_step"), 0),
    "on_sum_pos": (find("self.sum_pos_blade += max(w, 0.0)", after="def on_step"), 0),
    "on_npos": (find('st["n_w_blade_positive"] += 1', after="def on_step"), 0),
}
eng = t.cm.load_engine(t.REPO)
def trial(kind, k, label):
    line, pre = POS[label]
    if line is None:
        show(kind, label=label, k=k, absent=True); return
    fired = {"n": 0}
    def watch(fr, event, arg):
        if fr.f_code.co_filename != d.__file__:
            return None
        if fr.f_code.co_name != "<lambda>" and event == "line" and fr.f_lineno == line:
            state = fr.f_locals.get("self", fr.f_locals.get("obs"))
            n = state.real_calls + pre
            if n == k:
                sys.settrace(None)
                fired["n"] += 1
                if kind == "MemoryError":
                    raise MemoryError("test")
                raise d.TerminationSignal("synthetic")
        return watch
    try:
        sys.settrace(watch)
        try:
            rec = d.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 5, 0.5 * t.cm.dt_cfl(12), 0., -t.cm.V_B)],
                              y_blade0=t.r2.Y_BLADE0_R2, y_b_end_snap=None)
        finally:
            sys.settrace(None)
    except Exception as exc:
        ex = d.attribute_exception(exc, core_returned=False)
        show(kind, label=label, k=k, fired=fired["n"], report_error=type(exc).__name__, timing=ex["timing"],
             classified_exception=d.classify_exception(ex))
        return
    e = rec.get("exception") or {}
    ob = rec["observer"]
    a = d.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    pp = (ob.get("per_phase") or {}).get("PINCH") or {}
    show(kind, label=label, k=k, fired=fired["n"], timing=e.get("timing"), steps=e.get("steps_done"), ph=e.get("phase_step"),
         calls=ob["real_projection_calls"], extra=ob["extra_observation_calls"], ph_calls=ob["calls_by_phase"],
         npos=pp.get("n_w_blade_positive"), cls=a["class"], tool=a["tech_reasons_tool"][:3],
         core=rec["core_result_raw"] is not None, action=d.resolve_arm([a]).get("next_action"),
         I_pinch=(rec.get("r3") or {}).get("I_pinch") if isinstance(rec.get("r3"), dict) else None)
for lab in POS:
    trial("signal", 3, lab)
trial("signal", 2, "on_pinch_ps")
trial("signal", 1, "wrap_inc")
trial("signal", 5, "on_records")
for lab in ("on_calls", "on_pinch_ps", "on_pinch_pairs", "on_records", "on_sum_pos", "on_npos"):
    trial("MemoryError", 3, lab)
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
