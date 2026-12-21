"""Recheck 12-21: honest phase-preparation places (controls for RC4-01).  The core's IN_STEP range starts at the phase
loop (3B L1209), so an exception in the phase-preparation lines (L1210-L1225) carries the new phase with the previous
phase's last ph_step and steps_done at the boundary: (RELEASE, 6678) at 61640 and (HOLD_FREE, 30324) at 91964 for R7.
A fix for RC4-01 must keep these (and locate(steps_done), locate(steps_done + 1)) as complete evidence.
Synthetic receipts only; run at a copy root (run_in.sh)."""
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
    show(tag, a1=res[0]["class"], a2=(res[1]["class"] if len(res) > 1 else None), final=end["class"],
         det=end.get("deterministic_fail", False), verdict=v["verdict"], verify_rc=v["verify_rc"])
ph = [(str(p[0]), int(p[1])) for p in d.spec_by_tag()["R7"]["phases"]]
print("phases =", ph)
b_rel = ph[0][1] + ph[1][1]
b_hf = b_rel + ph[2][1]
base = t._v23_kernel_ex()
variants = [
    ("prep-line control: (RELEASE, DWELL length) at the DWELL end", {"phase": "RELEASE", "phase_step": ph[1][1], "steps_done": b_rel}),
    ("prep-line control: (HOLD_FREE, RELEASE length) at the RELEASE end", {"phase": "HOLD_FREE", "phase_step": ph[2][1], "steps_done": b_hf}),
]
for name, kw in variants:
    ex = dict(base, **kw)
    atts = []
    for i in (1, 2):
        rec, rr = t._v23_exc_receipt(d, "R7", [], calls=ex["steps_done"], ex=ex, attempt=i)
        atts.append(dict(attempt=i, receipt=rec, run_record=rr))
    suite(name + " | twice", atts)
    suite(name + " | then clean", [atts[0], t._v2_att(d, "R7", 2)])
t.tearDownModule()
