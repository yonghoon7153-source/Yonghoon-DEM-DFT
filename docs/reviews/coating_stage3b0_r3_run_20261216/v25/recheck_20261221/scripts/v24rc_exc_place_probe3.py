"""Recheck 12-21: reference for RC4-01 - what a same-pin clean attempt 2 gives after an attempt-1 record defect that the
tool does class TECH-tool (a return record inside an IN_STEP exception, v2.4), and after a PRE_STEP signal receipt with a
place field the arm runner never writes for PRE_STEP.  Synthetic receipts only; run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json

d = t._drv()
t.setUpModule()


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False))


def suite(tag, atts):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s["R7"] = atts
    aid = d.spec_by_tag()["R7"]["arm_id"]
    inp = {d.spec_by_tag()[j]["arm_id"]: k for j, k in s.items()}
    res = d.resolve_suite(inp)["results"][aid]
    v = t._v21_suite(d, s)
    end = v["per_arm"]["R7"]
    show(tag, a1=res[0]["class"], a1_tool=res[0]["tech_reasons_tool"][:2], a2=(res[1]["class"] if len(res) > 1 else None),
         final=end["class"], final_reasons=(end.get("tech_reasons") or [])[:2], verdict=v["verdict"], verify_rc=v["verify_rc"])


rec, rr = t._v23_exc_receipt(d, "R7", [t.nf("per_disk_separation[0].separation_ke")], calls=t._R7_R5, ex=t._v23_kernel_ex(),
                             attempt=1)
suite("REF tool-class defect (return record in IN_STEP) | then clean", [dict(attempt=1, receipt=rec, run_record=rr),
                                                                        t._v2_att(d, "R7", 2)])
sig = t._v23_signal_ex(d)
print("signal record timing/place:", sig.get("timing"), sig.get("phase"), sig.get("phase_step"), sig.get("steps_done"))
for name, kw in [("PRE_STEP signal, honest", {}), ("PRE_STEP signal + phase RELEASE / phase_step 5 / steps_done 61645",
                                                  {"phase": "RELEASE", "phase_step": 5, "steps_done": t._R7_R5}),
                 ("PRE_STEP signal + phase_step -1", {"phase_step": -1})]:
    rec, rr = t._v23_exc_receipt(d, "R7", [], calls=None, ex=dict(sig, **kw), attempt=1)
    suite(name + " | then clean", [dict(attempt=1, receipt=rec, run_record=rr), t._v2_att(d, "R7", 2)])
t.tearDownModule()
# appended: a PRE_STEP signal receipt whose observer reports 61645 real projection calls (PRE_STEP = before the core
# loop, so the observer cannot have been called) and no step record
t.setUpModule()
rec, rr = t._v23_exc_receipt(d, "R7", [], calls=t._R7_R5, ex=t._v23_signal_ex(d), attempt=1)
suite("PRE_STEP signal + observer calls 61645, no record | then clean", [dict(attempt=1, receipt=rec, run_record=rr),
                                                                         t._v2_att(d, "R7", 2)])
rec2, rr2 = t._v23_exc_receipt(d, "R7", [], calls=t._R7_R5, ex=t._v23_signal_ex(d), attempt=2)
suite("PRE_STEP signal + observer calls 61645, no record | twice", [dict(attempt=1, receipt=rec, run_record=rr),
                                                                    dict(attempt=2, receipt=rec2, run_record=rr2)])
t.tearDownModule()
