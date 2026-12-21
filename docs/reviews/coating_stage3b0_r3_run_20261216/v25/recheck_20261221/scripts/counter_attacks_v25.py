"""Recheck 12-21 (v2.5 PRE_STEP_OBSERVER_CALLS): observer counters the observer cannot write (negative, above the
counter cap) on a PRE_STEP signal receipt and on an IN_STEP kernel receipt.  The observer writes real_projection_calls /
extra_observation_calls / calls_by_phase as counters from 0 upward (r3 L1261).  R7 attempt 1 = the record, then a clean
attempt 2 ('then clean') or the same record twice ('twice').  Synthetic receipts only; run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json

d = t._drv()
t.setUpModule()
PH = d.spec_by_tag()["R7"]["phases"]
HAS = hasattr(d, "exception_place_problems")


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=True))


def att(ex, i, calls, obs_extra=None):
    rec, rr = t._v23_exc_receipt(d, "R7", [], calls=calls, ex=ex, attempt=i, obs_extra=obs_extra)
    return dict(attempt=i, receipt=rec, run_record=rr)


def run(tag, a1, a2):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s["R7"] = [a1, a2]
    inp = {d.spec_by_tag()[j]["arm_id"]: k for j, k in s.items()}
    aid = d.spec_by_tag()["R7"]["arm_id"]
    res = d.resolve_suite(inp)["results"][aid]
    v = t._v21_suite(d, s)
    end = v["per_arm"]["R7"]
    show(tag, a1=res[0]["class"], a1_tool=res[0]["tech_reasons_tool"][:3], a2=res[1]["class"], final=end["class"],
         det=end.get("deterministic_fail", False), verdict=v["verdict"], verify_rc=v["verify_rc"])


pre = t._v23_signal_ex(d)
kern = t._v23_kernel_ex()
Z = {"extra_observation_calls": 0, "calls_by_phase": {}}
rows = [
    ("Q01 PRE_STEP calls 0 (honest)", pre, 0, None, False),
    ("Q02 PRE_STEP calls -1", pre, -1, Z, True),
    ("Q03 PRE_STEP calls 10**12+1", pre, 10 ** 12 + 1, Z, True),
    ("Q04 PRE_STEP calls 0, extra -2", pre, 0, {"extra_observation_calls": -2}, True),
    ("Q05 PRE_STEP calls 0, calls_by_phase PINCH -1", pre, 0, {"calls_by_phase": {"PINCH": -1}}, True),
    ("Q06 PRE_STEP calls -1, extra -2, PINCH -1", pre, -1, {"extra_observation_calls": -2, "calls_by_phase": {"PINCH": -1}}, True),
    ("Q07 IN_STEP kernel calls -1", kern, -1, Z, True),
    ("Q08 IN_STEP kernel calls 61645 (honest)", kern, t._R7_R5, None, False),
]
for nm, ex, calls, extra, both in rows:
    if HAS:
        rec, _rr = t._v23_exc_receipt(d, "R7", [], calls=calls, ex=ex, attempt=1, obs_extra=extra)
        print("#", nm, "codes", d.exception_place_problems(ex, PH, observer=rec.get("observer"), recs=[]))
    run(nm + " | then clean", att(ex, 1, calls, extra), t._v2_att(d, "R7", 2))
    if both:
        run(nm + " | twice", att(ex, 1, calls, extra), att(ex, 2, calls, extra))
t.tearDownModule()
