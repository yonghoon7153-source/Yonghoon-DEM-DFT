"""Synthetic inputs to frozen post-loop helpers. No solver calls."""
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from scripts import test_coating_mpm_stage3b0_r3 as t

d = t._drv()


def mixed(first_invalid, last_nan):
    obs = d.PostLoopRecorder()
    fn = obs.wrap("compute_pinched_subset_and_lambdas", d.r2.compute_pinched_subset_and_lambdas,
                  ("n_dir_per_disk", "lc_corr_per_disk", "u_el_per_disk", "ke_per_disk", "lc_theta_total", "w_ad"))
    u = [0.1] * 7
    ke = [0.0] * 7
    if first_invalid:
        u[0] = -0.01
    if last_nan:
        ke[-1] = float("nan")
    try:
        fn([0] * 7, [0.0] * 7, u, ke, 0.05, 0.0)
    except ValueError as err:
        exc = d.attribute_exception(err, core_returned=True, postloop=obs.calls)
        print(json.dumps(dict(u0_negative=first_invalid, ke6_nan=last_nan,
                              nonfinite=obs.calls[0]["nonfinite"], message=str(err),
                              line=exc["first_repo_line"], derived=exc["derived_from_nonfinite"],
                              expected=d.CLASS_TECH_TOOL if first_invalid else d.CLASS_TECH_ARM,
                              actual=d.classify_exception(exc)), separators=(",", ":")))


mixed(True, False)
mixed(False, True)
mixed(True, True)

# Official test_23 stand-in core returns synthetic values. The registered arm never runs.
case = t.TestR3V04PostLoop()
original = []
for i in [1, 2]:
    fake = t._fake_core_factory(nan_field="u_el_release_start_per_disk")
    _, rec = case._run(fake, attempt=i)
    rr = t.run_record(d, "R7", cause="EXCEPTION", attempt=i, env=rec["env"], exception=rec["exception"])
    original.append((rec, rr))

for mode in ["control", "pre_record_removed", "run_exception_differs"]:
    res = []
    for rec, rr in deepcopy(original):
        assert rec["exception"]["first_repo_line"] == 593
        if mode == "pre_record_removed":
            assert rec["nonfinite_records"]
            rec["nonfinite_records"] = []
        if mode == "run_exception_differs":
            # Build a fresh object because deepcopy preserves shared references.
            rr["exception"] = dict(rr["exception"], type="ValueError")
        res.append(d.classify_attempt(rec, rr, d.spec_by_tag()["R7"]))
    fin = d.resolve_arm(res)
    print(json.dumps(dict(case=mode, reason=res[0]["tech_reasons"],
                          expected=d.CLASS_FAIL if mode == "control" else d.CLASS_TECH_TOOL,
                          actual=fin["class"], repeat=fin["deterministic_fail"]), separators=(",", ":")))
