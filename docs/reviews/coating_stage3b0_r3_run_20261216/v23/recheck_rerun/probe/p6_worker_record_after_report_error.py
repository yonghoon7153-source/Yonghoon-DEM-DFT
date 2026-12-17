"""The worker's record when report() raises ValueError after a signal was caught inside run_r3_arm (pinch lists cut
between the two appends, lens (3, 2)): _run_one_worker's `except Exception` path, reproduced with the tool's own calls."""
import sys
sys.path.insert(0, "<scratch>/coat_v23_out/harness")
from _common import T, drv, emit
spec = drv.spec_by_tag()["R7"]
try:
    raise ValueError("operands could not be broadcast together with shapes (2,) (3,) ")
except ValueError as exc:
    exc_rec = drv.attribute_exception(exc, core_returned=False)
rec = drv.build_receipt(spec, None, None, attempt=1, env=T._V2_OLD_ENV, code=drv.code_sha256_record(),
                        nonfinite_records=[], exception=exc_rec, smoke=False)
rr = T.run_record(drv, "R7", attempt=1, cause="EXCEPTION", exception=exc_rec, env=T._V2_OLD_ENV)
res = drv.classify_attempt(rec, rr, spec)
emit("worker_record_after_report_ValueError", {"exception": {k: exc_rec.get(k) for k in ("type", "first_repo_module", "timing")},
     "class": res["class"], "tool": res.get("tech_reasons_tool", [])[:4], "resource": res.get("tech_reasons_resource", [])[:4],
     "next_action": drv.resolve_arm([res]).get("next_action")})
# the honest form for comparison: the signal's own exception record and the observer report (no ValueError)
try:
    raise drv.TerminationSignal("SIGTERM")
except BaseException as exc:  # noqa: BLE001
    sig = drv.attribute_exception(exc, core_returned=False)
rec2 = drv.build_receipt(spec, None, {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0, "n_viol_b": 0,
                                      "real_projection_calls": 3}, attempt=1, env=T._V2_OLD_ENV,
                         code=drv.code_sha256_record(), nonfinite_records=[], exception=sig, smoke=False)
rr2 = T.run_record(drv, "R7", attempt=1, cause=drv.cause_from_status(rec2["status"]), exception=sig, env=T._V2_OLD_ENV)
res2 = drv.classify_attempt(rec2, rr2, spec)
emit("signal_receipt_without_the_ValueError", {"class": res2["class"], "next_action": drv.resolve_arm([res2]).get("next_action")})
