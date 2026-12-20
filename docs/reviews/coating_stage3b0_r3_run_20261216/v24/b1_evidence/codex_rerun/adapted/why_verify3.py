"""Scratch: the --verify-out errors of the two physics_result TECH-tool cases of Codex environment.py (run in each copy)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json, tempfile, subprocess
from pathlib import Path
d = t._drv()
t.setUpModule()
vals = t.s202_values()
new = dict(env=t._V2_NEW_ENV, reason="synthetic_change")
def arm(tag, i, **kw):
    return t._v2_att(d, tag, i, **kw)
def fresh():
    return {u: [arm(u, 1, vals=vals), arm(u, 2, vals=vals, **new)] for u in t.TAGS}
def run(label, s):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        t._v2_write(d, p, {k: v[:1] for k, v in s.items()})
        t._v2_write(d, p, {k: v[1:] for k, v in s.items()})
        d.make_summary(p, wall_s=0)
        child = subprocess.run([sys.executable, "-I", d.__file__, "--verify-out", "--out", str(p)], capture_output=True, text=True)
        ans = json.loads(child.stdout)
        print(label, "rc", child.returncode, "pass", ans.get("pass"), "errors", json.dumps(ans.get("errors"), ensure_ascii=False))
s = fresh()
s["R1"][0] = t._v2_nan_load(d, "R1", 1)
s["R3"][0] = arm("R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}})
s["R3"][1] = arm("R3", 2, **new)
s["R3"][1]["receipt"]["physics_result"] = True
run("old_FAIL_then_TECH_TOOL", s)
s = fresh()
s["R3"][0]["receipt"]["physics_result"] = True
run("old_TECH_TOOL_same_pin", s)
t.tearDownModule()
