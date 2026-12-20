"""Scratch probe: an eligible nine-arm environment change (old R1 TECH_ARM, old R3 FAIL) - the verdict, the classes and the
summary's history section (old run per-arm classes; the verdict never reads it).  Run at a copy root with PYTHONPATH=."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json
d = t._drv()
t.setUpModule()
vals = t.s202_values()
for new_r3 in ("OK", "TECH_ARM"):
    first = {u: t._v2_att(d, u, 1, vals=vals) for u in t.TAGS}
    first["R1"] = t._v2_nan_load(d, "R1", 1, vals=vals)
    first["R3"] = t._v24_fail(d, "R3", 1, vals=vals)
    second = {u: t._v24_new(d, u, vals=vals) for u in t.TAGS}
    second["R3"] = t._v24_new(d, "R3", new_r3, vals=vals)
    r = t._v24_flow(d, first, second)
    s = r["summary"]
    hist = s.get("environment_change") or {}
    old = {v["tag"]: v["class"] for v in (hist.get("old_run") or {}).values()}
    print(f"old R1 TECH_ARM · old R3 FAIL · new R3 {new_r3}: before {r['before']} · allowed {r['allowed']} · verdict {r['verdict']}"
          f" · evaluate_only {r['evaluate_only'][1].get('verdict')} · verify_out rc {r['verify_out'][0]} · bundle rc {r['bundle'][0]}")
    print("  final attempt per arm:", json.dumps(r["final"]))
    print("  classes (verdict):", json.dumps(r["cls"]))
    print("  summary keys:", sorted(s.keys()))
    print("  history: eligible", hist.get("eligible"), "reason", hist.get("reason"), "old_run classes", json.dumps(old))
t.tearDownModule()
