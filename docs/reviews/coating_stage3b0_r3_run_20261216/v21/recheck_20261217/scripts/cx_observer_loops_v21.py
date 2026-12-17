"""Before / after-loop MemoryError with the run record written the way the worker writes it (cause from the receipt
status, exception copied) - the first script's _classify helper used cause EXCEPTION for every exception (harness slip)."""
from unittest import mock
from _common import T, drv, short, emit

r2 = T.r2
case = T.TestR3V04PostLoop()


def classify_like_worker(d2, rec, att=1, check_identity=False):
    rr = drv.build_run_record(rec["arm_id"], attempt=att, cause=drv.cause_from_status(rec["status"]) or "EXCEPTION",
                              env_key=drv.env_key(rec["env"]), input_pin=drv.code_pin(), exception=rec.get("exception"))
    return drv.classify_attempt(rec, rr, None, check_identity=check_identity)


def boom(engine, **kw):
    raise MemoryError("synthetic")


d2, rec = case._run(boom)
emit("BL_core_raises_MemoryError_before_any_step", {"status": rec["status"], "res": short(classify_like_worker(d2, rec))})
with mock.patch.object(r2, "compute_pinched_subset_and_lambdas", side_effect=MemoryError("synthetic")):
    d2, rec = case._run(T._fake_core_factory())
emit("AL_r2_postloop_MemoryError_clean_core", {"status": rec["status"], "res": short(classify_like_worker(d2, rec))})
with mock.patch.object(r2, "compute_pinched_subset_and_lambdas", side_effect=MemoryError("synthetic")):
    d2, rec = case._run(T._fake_core_factory(kp_cur=float("nan")))
emit("AL2_r2_postloop_MemoryError_after_honest_core_NaN", {"status": rec["status"],
     "records": [(r["site"], r["path"]) for r in rec["nonfinite_records"]], "res": short(classify_like_worker(d2, rec))})
# honest TIME_LIMIT (run record only) and its same-environment rerun: classified as TECH-resource then OK
spec = drv.spec_by_tag()["R7"]
lim = T._v21_limit(drv, "R7")
r1 = drv.classify_attempt(None, lim["run_record"], spec, folder_attempt=1)
emit("TIME_LIMIT_run_record_only", short(r1))
