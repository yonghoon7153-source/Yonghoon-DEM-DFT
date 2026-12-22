"""D1: addendum v27 section 1 and 2 say what a record of an impossible form is (TECH-tool / no ground for a change).  Does the tool say
so about a record of that form when the hash is the writer's own (the only thing left is then the tool's reading)?"""
from common import *
OLD, NEW = T._V2_OLD_ENV, T._V2_NEW_ENV
import copy
def first():
    return T._v26_first_runs(drv, VALS, OLD)
def flow(new_env, label):
    s = first()
    one = {t: list(a) for t, a in s.items()}
    r = T._v24_flow(drv, one, {t: T._v2_att(drv, t, 2, vals=VALS, env=new_env, reason="synthetic_change") for t in TAGS}, new_env=new_env)
    print(f"  s2 {label}: allowed before {r['allowed']} {r['allowed_errors']} | after {r['verdict']} | --verify-out {r['verify_out'][0]} | formal bundle {r['bundle'][0]}")
print(VNAME, "section 2 '원문 열쇠는 기록기 꼴이어야 한다 - 공백 · 줄바꿈 · 서식 · 전각 글자 없음'")
flow(NEW, "control: an honest upgrade")
for kw, lab in (({"python_version": "3.11.0\n"}, "python '3.11.0\\n'"), ({"python_version": "3 . 11 . 0"}, "python '3 . 11 . 0'"), ({"numpy_version": "2.5.4\u2028"}, "numpy '2.5.4 U+2028'"),
                ({"python_version": "\uff13.11.0"}, "python with a fullwidth digit")):
    flow({**copy.deepcopy(NEW), **kw}, lab)
print(VNAME, "section 1, the named examples, once (R7 attempt 1) + a clean attempt 2")
ok2 = T._v2_att(drv, "R7", 2, vals=VALS)
def suite(a, label):
    b = T._v25_r7(drv, [a, copy.deepcopy(ok2)])
    print(f"  s1 {label}: attempt 1 = {b['att'][0]['class']} {b['att'][0]['tech_reasons_tool'][:2]} -> {b['verdict']} --verify-out {b['verify_rc']}")
kx = T._v23_kernel_ex()
suite(T._v26_exc_att(drv, dict(kx, type="Value Error"), 1, calls=T._R7_R5), "exception.type 'Value Error'")
suite(T._v26_exc_att(drv, dict(kx, wrapped_cause={"type": "MemoryError"}), 1, calls=T._R7_R5), "wrapped_cause {'type': 'MemoryError'}")
a = T._v26_exc_att(drv, kx, 1, calls=T._R7_R5); a["receipt"]["core_result_raw"] = ["CORRUPT"]
suite(a, "core_result_raw ['CORRUPT']")
a = T._v26_exc_att(drv, kx, 1, calls=T._R7_R5); a["receipt"]["observer"]["extra_observation_calls"] = -1
suite(a, "control: a negative counter")
