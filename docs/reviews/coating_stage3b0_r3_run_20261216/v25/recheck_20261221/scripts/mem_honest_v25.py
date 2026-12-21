"""Recheck 12-21 (honest regression, v2.5): an asynchronous MemoryError inside the locked core's step loop at honest
places (forms 1 / 2 / 3 / 5) and at one impossible place.  R7 attempt 1 = the MemoryError receipt (TECH-resource
class), then a clean attempt 2 ('then clean') and the same record twice ('twice').  The eight other arms are clean.
Expected: honest places = the same class / verdict in v2.4 and v2.5; the impossible place = TECH-tool in v2.5.
Synthetic receipts only; run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json

d = t._drv()
t.setUpModule()
PH = d.spec_by_tag()["R7"]["phases"]
HAS = hasattr(d, "exception_place_problems")


def mx(**kw):
    return dict(t._v23_kernel_ex(), type="MemoryError", message="", **kw)


def att(ex, i, calls):
    rec, rr = t._v23_exc_receipt(d, "R7", [], calls=calls, ex=ex, attempt=i)
    return dict(attempt=i, receipt=rec, run_record=rr)


def run(tag, a1, a2):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s["R7"] = [a1, a2]
    inp = {d.spec_by_tag()[j]["arm_id"]: k for j, k in s.items()}
    aid = d.spec_by_tag()["R7"]["arm_id"]
    res = d.resolve_suite(inp)["results"][aid]
    v = t._v21_suite(d, s)
    end = v["per_arm"]["R7"]
    print(tag, json.dumps(dict(a1=res[0]["class"], a1_tool=[r for r in res[0]["tech_reasons_tool"]][:2],
                               a2=res[1]["class"], final=end["class"], det=end.get("deterministic_fail", False),
                               verdict=v["verdict"], verify_rc=v["verify_rc"]), sort_keys=True))


for nm, ph, ps, sd in (("M01 form1 (RELEASE,6)@61645", "RELEASE", 6, 61645),
                       ("M02 form2 (RELEASE,5)@61645", "RELEASE", 5, 61645),
                       ("M03 form3 (RELEASE,6678)@61640", "RELEASE", 6678, 61640),
                       ("M04 form5 (None,None)@0", None, None, 0),
                       ("M05 form5 (HOLD_FREE,5)@61644", "HOLD_FREE", 5, 61644),
                       ("M06 impossible (RELEASE,30325)@61645", "RELEASE", 30325, 61645)):
    ex = mx(phase=ph, phase_step=ps, steps_done=sd)
    print("#", nm, "class", d.classify_exception(ex),
          "codes", d.exception_place_problems(ex, PH, observer=None, recs=[]) if HAS else "n/a")
    run(nm + " | then clean", att(ex, 1, sd), t._v2_att(d, "R7", 2))
    run(nm + " | twice", att(ex, 1, sd), att(ex, 2, sd))
