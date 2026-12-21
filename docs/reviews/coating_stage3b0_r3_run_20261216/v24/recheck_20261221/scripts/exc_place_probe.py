"""Recheck 12-21: a locked-core IN_STEP exception receipt whose place the arm runner cannot write (impossible phase /
phase step / steps done / repo line), once followed by a clean attempt 2, and twice.  Synthetic receipts only.
Run at a copy root with the test environment (run_in.sh)."""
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
    show(tag, a1=res[0]["class"], a1_tool=res[0]["tech_reasons_tool"][:2], a1_next=res[0].get("next_action"),
         a2=(res[1]["class"] if len(res) > 1 else None), final=end["class"], det=end.get("deterministic_fail", False),
         verdict=v["verdict"], verify_rc=v["verify_rc"])


base = t._v23_kernel_ex()
variants = [
    ("honest", {}),
    ("phase_step=-1", {"phase_step": -1}),
    ("phase_step=0", {"phase_step": 0}),
    ("phase_step=True", {"phase_step": True}),
    ("phase=NOPE", {"phase": "NOPE"}),
    ("phase=PINCH (other phase)", {"phase": "PINCH"}),
    ("phase_step=6 (not steps_done's place)", {"phase_step": 6}),
    ("steps_done=-1", {"steps_done": -1}),
    ("steps_done=True", {"steps_done": True}),
    ("steps_done=10**13", {"steps_done": 10 ** 13}),
    ("first_repo_line=0", {"first_repo_line": 0}),
    ("first_repo_line=-5", {"first_repo_line": -5}),
]
for name, kw in variants:
    ex = dict(base, **kw)
    rec, rr = t._v23_exc_receipt(d, "R7", [], calls=t._R7_R5, ex=ex, attempt=1)
    a1 = dict(attempt=1, receipt=rec, run_record=rr)
    suite(name + " | then clean", [a1, t._v2_att(d, "R7", 2)])
    rec2, rr2 = t._v23_exc_receipt(d, "R7", [], calls=t._R7_R5, ex=ex, attempt=2)
    suite(name + " | twice", [a1, dict(attempt=2, receipt=rec2, run_record=rr2)])
# reference: a forged signal receipt (impossible place) then clean - the R3R3-P201 pattern v2.4 closes
sig = dict(t._v23_signal_ex(d), phase_step=-1) if hasattr(t, "_v23_signal_ex") else None
if sig is not None:
    rec, rr = t._v23_exc_receipt(d, "R7", [], calls=t._R7_R5, ex=sig, attempt=1)
    suite("REF signal phase_step=-1 | then clean", [dict(attempt=1, receipt=rec, run_record=rr), t._v2_att(d, "R7", 2)])
t.tearDownModule()
