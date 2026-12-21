"""Waiver boundary (v2.4 bundle 2, R3R3-P201): what a record inside the signal waiver can and cannot do.

Run from the repository root:  PYTHONPATH=. python3 -B <this file>
Builds exception receipts with the test module's own helpers (synthetic, no MPM, no OS signal) and prints, per case,
the classified attempt (class, next action, tool reasons) and the arm resolution of the attempt sequence."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "scripts"))
import test_coating_mpm_stage3b0_r3 as T  # noqa: E402

drv = T._drv()
spec = drv.spec_by_tag()["R7"]
n = T._R7_R5          # global step of R7 RELEASE phase step 5
cut = T._b2_sig(drv, "R7", n)


def att(recs, ex, attempt, **kw):
    rec, rr = T._v23_exc_receipt(drv, "R7", recs, calls=n, ex=ex, attempt=attempt, **kw)
    return drv.classify_attempt(rec, rr, spec)


def show(label, results):
    one = results[-1]
    fin = drv.resolve_arm(results)
    print(f"{label}")
    for i, r in enumerate(results, 1):
        print(f"  attempt {i}: class={r['class']} tool={r.get('tech_reasons_tool')[:3]} "
              f"resource={r.get('tech_reasons_resource')[:2]} arm={r.get('tech_reasons_arm')[:2]}")
    print(f"  arm: class={fin.get('class')} next_action={fin.get('next_action')} "
          f"deterministic_fail={fin.get('deterministic_fail', False)} fail_reasons={fin.get('fail_reasons')} "
          f"tool={fin.get('tech_reasons_tool')} tech_reasons_tail={(fin.get('tech_reasons') or [])[-1:]}")
    return one, fin


honest = [T.nf_step("j_bt", "RELEASE", 5, n, "nan")]
forged = [T.nf_step("j_bn", "RELEASE", 5, n, "+inf"), T.nf_step("W_b", "RELEASE", 5, n, "nan")]
print(f"# R7 · cut step n = {n} = RELEASE phase step 5 · signal = TerminationSignal IN_STEP steps_done n")
show("1 honest cut (lone j_bt NaN of the cut call): one attempt", [att(honest, cut, 1)])
show("2 records written by hand inside the waiver (j_bn +inf, W_b NaN at the cut step - a form an honest cut can leave when vy = 0; the tool cannot tell): one attempt",
     [att(forged, cut, 1)])
show("3 the same forged receipt twice (attempts 1 and 2)", [att(forged, cut, 1), att(forged, cut, 2)])
show("4 forged (TECH-resource) then a kernel ArithmeticError in RELEASE 5 (TECH-arm)",
     [att(forged, cut, 1), att([], T._v23_kernel_ex(), 2)])
show("5 forged, forged, forged (a third run in the same pin)",
     [att(forged, cut, 1), att(forged, cut, 2), att(forged, cut, 3)])
pre = T._v23_signal_ex(drv)   # PRE_STEP: steps_done None, no phase
show("6 the forged records under a PRE_STEP signal (no cut call to waive)", [att(forged, pre, 1)])
show("7 control: the kernel ArithmeticError twice (the only TECH route to a FAIL = the same TECH-arm bits twice)",
     [att([], T._v23_kernel_ex(), 1), att([], T._v23_kernel_ex(), 2)])
