"""Recheck 12-21 (RC4-02): environment-change eligibility with a second-run key that env_record cannot write
(whitespace-padded or blank version string, the '미기록' marker).  First run: R1 TECH_ARM (NaN load), R3 FAIL (P_dwell
0), others OK; second run (reason given): nine OK arms in the given environment.  A genuine change discards the first
run (R3V23-P102: PASS); no change = ineligible (TECH_HOLD).  Synthetic receipts only; run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, tempfile
from pathlib import Path

d = t._drv()
t.setUpModule()
vals = t.s202_values()


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False))


def case(label, env2):
    s = {u: [t._v2_att(d, u, 1, vals=vals), t._v2_att(d, u, 2, vals=vals, env=env2, reason="synthetic_change")]
         for u in t.TAGS}
    s["R1"][0] = t._v2_nan_load(d, "R1", 1)
    s["R3"][0] = t._v2_att(d, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}})
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        t._v2_write(d, p, {k: v[:1] for k, v in s.items()})
        one = d.load_out(p)
        before = d.evaluate_r3(one)["verdict"]
        try:
            pre = d.env_change_allowed_now(one, current_key=d.env_key(env2))
            pre = [pre.get("allowed"), (pre.get("errors") or [])[:2]]
        except Exception as exc:  # noqa: BLE001
            pre = "ERROR:" + type(exc).__name__
        t._v2_write(d, p, {k: v[1:] for k, v in s.items()})
        two = d.load_out(p)
        sm = d.make_summary(p, wall_s=0)
        show(label, first_run=before, pre_check=pre, verdict=sm["verdict"], reasons=(sm.get("reasons") or [])[:2],
             verified=d.verify_summary(sm, two)["pass"])


old = t._V2_OLD_ENV
case("genuine new environment", t._V2_NEW_ENV)
case("same environment (no change)", old)
case("old key, python_version + trailing space", dict(old, python_version=str(old["python_version"]) + " "))
case("old key, python_version leading space", dict(old, python_version=" " + str(old["python_version"])))
case("old key, python_version blank '   '", dict(old, python_version="   "))
case("old key, python_version '미기록'", dict(old, python_version="미기록"))
case("old key, numpy_version + trailing space", dict(old, numpy_version=str(old["numpy_version"]) + " "))
t.tearDownModule()
