"""Scratch probe: does a hand-edited (malformed) attempt-2 reason reach the summary's environment_change.reason?"""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, tempfile
from pathlib import Path
d = t._drv()
t.setUpModule()
vals = t.s202_values()
for rsn in ("bad reason!", "P_dwell 0.123 x 45"):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        s1 = {u: [t._v2_att(d, u, 1, vals=vals)] for u in t.TAGS}
        s1["R1"] = [t._v2_nan_load(d, "R1", 1)]
        t._v2_write(d, out, s1)
        s2 = {u: [t._v2_att(d, u, 2, vals=vals, env=t._V2_NEW_ENV, reason="synthetic_change")] for u in t.TAGS}
        t._v2_write(d, out, s2)
        for u in t.TAGS:   # hand edit: the same malformed reason on every attempt 2 (the runner and --run refuse this form)
            p = out / d.spec_by_tag()[u]["arm_id"] / "attempt_2" / d.RUN_RECORD_NAME
            a = json.loads(p.read_bytes()); a["env_change_reason"] = rsn; p.write_text(json.dumps(a))
        ev = d.evaluate_r3(d.load_out(out))
        print(repr(rsn), ev["verdict"], json.dumps(ev.get("environment_change"), ensure_ascii=False))
t.tearDownModule()
