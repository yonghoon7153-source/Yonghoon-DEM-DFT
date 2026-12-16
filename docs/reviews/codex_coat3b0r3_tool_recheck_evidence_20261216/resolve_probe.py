"""Q3, registration 6-4. Synthetic records only, no production simulation.
Run at repository root: python3 -B <evidence>/resolve_probe.py
"""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path.cwd()))
from scripts import test_coating_mpm_stage3b0_r3 as t

d = t._drv()
vals = t.s202_values()  # test_33 positive fixture
tag = "R1"
spec = d.spec_by_tag()[tag]
aid = spec["arm_id"]
old = dict(python_version="3.10.0", numpy_version="1.26.0", cpu_model="synthetic",
           blas_lapack={"blas": {"name": "synthetic", "version_parts": ["1"]}}, blas_core="synthetic")
new = dict(old, python_version="3.11.0")
assert d._key_complete(d.env_key(old)) and d.env_key(old) != d.env_key(new)


def completed(i, key=tag, env=old, reason=None, **kw):
    r = t.make_receipt(d, key, vals=vals[key], attempt=i, env=env, **kw)
    rr = t.run_record(d, key, attempt=i, env=env, env_change_reason=reason)
    return dict(attempt=i, receipt=r, run_record=rr)


def limit(key=tag):
    return dict(attempt=1, receipt=None, run_record=t.run_record(d, key, env=old, cause="TIME_LIMIT"))


def nan_load(i, val=float("nan")):
    return completed(i, core_mut=lambda c: c.update(P_bar_W=val),
                     obs_mut=lambda o: o["loads_observed"].update(P_bar_W=val))


base = {d.spec_by_tag()[k]["arm_id"]: [completed(1, k)] for k in t.TAGS}
PASS, HOLD, TECH = d.VERDICT_PASS, d.VERDICT_HOLD, d.VERDICT_TECH


def probe(name, expected, trials, *, all_changed=False):
    suite = deepcopy(base)
    suite[aid] = trials
    if all_changed:
        for key in t.TAGS:
            if key != tag:
                suite[d.spec_by_tag()[key]["arm_id"]].append(completed(2, key, new, "synthetic_change"))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for ident, attempts in suite.items():
            for a in attempts:
                directory = root / ident / ("attempt_%d" % a["attempt"])
                directory.mkdir(parents=True)
                for field, fn in (("receipt", d.RECEIPT_NAME), ("run_record", d.RUN_RECORD_NAME)):
                    if a[field] is not None:
                        (directory / fn).write_text(json.dumps(a[field], allow_nan=False), encoding="utf-8")
        inp = d.load_out(root)
        rr = d._arm_results(inp[aid], spec, None)
        fin = d.resolve_arm(rr)
        summ = d.make_summary(root, wall_s=0)
        allow = d.rerun_allowed(inp, aid)["allowed"]
        verified = d.verify_summary(summ, inp)["pass"]
        with redirect_stdout(io.StringIO()):
            cli_rc = d.main(["--verify-out", "--out", str(root)])
        extra = {}
        if all_changed:
            bad = [v for v in summ.get("arms", {}).values() if "RERUN_WITHOUT_TECH" in v.get("reasons", [])]
            extra["other_arms_RERUN_WITHOUT_TECH"] = len(bad)
        print(json.dumps(dict(case=name, expected=expected, actual=(fin["class"], summ["verdict"]),
                              first=rr[0]["class"], rerun=allow, verified=verified, verify_rc=cli_rc, **extra,
                              repeat=fin["deterministic_fail"], reason=fin["tech_reasons"][:2]),
                         separators=(",", ":")))


ok = (d.CLASS_OK, PASS)
tool = (d.CLASS_TECH_TOOL, TECH)
probe("baseline", ok, [completed(1)])
probe("genuine_timeout", (d.CLASS_TECH_RESOURCE, TECH), [limit()])
probe("genuine_timeout_recovery", ok, [limit(), completed(2)])
probe("minimal_missing_timeout_identity", tool, [dict(attempt=1, receipt=None, run_record={"cause": "TIME_LIMIT"})])
probe("wrong_arm_timeout", tool, [limit("R2")])
probe("wrong_arm_timeout_recovery", tool, [limit("R2"), completed(2)])
a = completed(1)
a["run_record"]["physics_result"] = True
probe("run_label_only", tool, [a])
a = completed(1)
a["run_record"]["env_key"] = d.env_key(new)
probe("run_env_only", tool, [a])
a = completed(1)
assert a["receipt"]["code_sha256"]["files"][d.DRIVER_REL] != "0" * 64
a["receipt"]["code_sha256"]["files"][d.DRIVER_REL] = "0" * 64
probe("receipt_code_hash_only", tool, [a])
a = completed(1)
a["receipt"]["input_pin"] = a["run_record"]["input_pin"] = "0" * 64
probe("both_pin_vs_files", tool, [a])
probe("attempt_2_only", tool, [completed(2)])
probe("attempt_3", tool, [completed(3)])
a = completed(1)
a["run_record"]["exception"] = {"type": "MemoryError"}
probe("normal_vs_exception", tool, [a])
probe("repeat_control", (d.CLASS_FAIL, HOLD), [nan_load(1), nan_load(2)])
probe("different_kind_control", (d.CLASS_TECH_ARM, TECH), [nan_load(1), nan_load(2, float("inf"))])
both = [nan_load(1), nan_load(2)]
for a in both:
    for item in a["receipt"]["nonfinite_records"]:
        item.pop("kind")
probe("repeat_missing_kind", tool, both)
both = [nan_load(1), nan_load(2)]
for a in both:
    for k in ("receipt", "run_record"):
        del a[k]["env_key"]
probe("repeat_missing_key", tool, both)
same_ex = dict(type="ArithmeticError", first_repo_module="scripts/coating_mpm_stage3b.py",
               first_repo_line=1400, timing="IN_STEP", phase="PINCH", phase_step=1, steps_done=0,
               message="synthetic test", locked_core=True, derived_from_nonfinite=False)
two_rr = [dict(attempt=i, receipt=None, run_record=t.run_record(d, tag, attempt=i, env=old,
                                                           cause="EXCEPTION", exception=same_ex)) for i in [1, 2]]
probe("repeat_identical_run_exception_no_receipt", (d.CLASS_FAIL, HOLD), two_rr)
probe("changed_env_one_arm_only", tool, [nan_load(1), completed(2, env=new)])
first = deepcopy(base)
first[aid] = [nan_load(1)]
print(json.dumps(dict(all_change_plan=d.plan_env_change_rerun(first)), separators=(",", ":")))
probe("all_nine_changed_after_tech", ok, [nan_load(1), completed(2, env=new, reason="synthetic_change")],
      all_changed=True)
