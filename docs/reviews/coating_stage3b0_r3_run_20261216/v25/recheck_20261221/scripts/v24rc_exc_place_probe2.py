"""Recheck 12-21: exception place vs the schedule (second set).  The locked core sets (pname, ph_step) at the top of
step n and steps_done += 1 after the pre-step stencil (3B L1226 · L1268), so an honest IN_STEP place is locate(steps_done)
or locate(steps_done + 1).  Synthetic receipts only; run at a copy root (run_in.sh)."""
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


R5 = t._R7_R5
ph = d.spec_by_tag()["R7"]["phases"]


def locate(k):
    lo = 1
    for p in ph:
        n = int(p[1])
        if lo <= k <= lo + n - 1:
            return (str(p[0]), k - lo + 1)
        lo += n
    return None


print("locate(R5) =", locate(R5), "| locate(R5-1) =", locate(R5 - 1), "| locate(R5+1) =", locate(R5 + 1))
n_rel = next((int(p[1]) for p in ph if p[0] == "RELEASE"), None)
print("RELEASE length =", n_rel)
base = t._v23_kernel_ex()
variants = [
    ("control: place = locate(steps_done+1) (exception before the increment)", {"steps_done": R5 - 1}),
    ("place 5 steps after steps_done", {"steps_done": R5 - 5}),
    ("place 5 steps before steps_done", {"steps_done": R5 + 5}),
    ("phase_step = RELEASE length + 1", {"phase_step": (n_rel or 10 ** 6) + 1}),
]
for name, kw in variants:
    ex = dict(base, **kw)
    calls = min(R5, ex["steps_done"]) if isinstance(ex.get("steps_done"), int) else R5
    atts = []
    for i in (1, 2):
        rec, rr = t._v23_exc_receipt(d, "R7", [], calls=calls, ex=ex, attempt=i)
        atts.append(dict(attempt=i, receipt=rec, run_record=rr))
    suite(name + " | twice", atts)
    suite(name + " | then clean", [atts[0], t._v2_att(d, "R7", 2)])
t.tearDownModule()
