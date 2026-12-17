"""PA-P2-01 re-check on real 12c smoke runs (seed 202, PINCH 6 steps, positive energy injected at step 3 so the
row path runs): a MemoryError at several places inside on_step, plus before / after the step loop (stand-in core).
Honest expectation (registration 6-4): 'MemoryError = 어디서 났든 TECH-자원'."""
import sys, math, contextlib
from unittest import mock
import numpy as np
from _common import T, drv, short, emit

cm, s3b, r2 = T.cm, T.s3b, T.r2
engine = cm.load_engine(T.REPO)
dt = 0.5 * cm.dt_cfl(12)
lim = 1e-12 * 7.0 * cm.U_REF
INJ_STEP = 3


def smoke(arm_fn=None):
    log = {}
    inj = T._hook_inject_energy({INJ_STEP: 0.5 * lim}, log)

    def hook(obs, **kw):
        inj(obs, **kw)
        if arm_fn is not None:
            arm_fn(obs, kw["call"])
    return drv.run_smoke(engine, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -cm.V_B)], y_blade0=r2.Y_BLADE0_R2,
                         y_b_end_snap=None, test_hook=hook)


def report(label, rec):
    o = rec["observer"]
    res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    emit(label, {"status": rec["status"], "mem": o["memory_errors"], "ie": o["internal_errors"],
                 "calls_by_phase": o["calls_by_phase"], "xf": o.get("extra_call_failures"),
                 "rows": [r["step"] for r in o["positive_rows"]], "n_pos": o["per_phase"]["PINCH"]["n_w_blade_positive"],
                 "e_scale_status": o["e_scale_status"], "res": short(res, 8)})
    return res


report("control_no_error", smoke())

# S1 realistic site: the row's node count (np.count_nonzero on the grid mass) at the injected positive step
real_cnz = np.count_nonzero
state = {"armed": False}


def cnz(*a, **k):
    if state["armed"] and sys._getframe(1).f_code.co_name == "on_step":
        state["armed"] = False
        raise MemoryError("synthetic")
    return real_cnz(*a, **k)


with mock.patch.object(np, "count_nonzero", cnz):
    report("S1_count_nonzero_in_on_step_at_positive_step", smoke(lambda o, c: state.__setitem__("armed", c == INJ_STEP)))


class _RaiseOnceList(list):
    def append(self, x):
        if getattr(self, "armed", False):
            self.armed = False
            raise MemoryError("synthetic")
        super().append(x)


def arm_rows(o, c):
    if c == INJ_STEP:
        lst = _RaiseOnceList(o.pos_rows)
        lst.armed = True
        o.pos_rows = lst


rec = smoke(arm_rows)
rec["observer"]["positive_rows"] = list(rec["observer"]["positive_rows"])
report("S2_pos_rows_append_after_max_fields_set", rec)


def one_shot(o, name):
    def raiser(*a, **k):
        delattr(o, name)          # restore the class method for the next call
        raise MemoryError("synthetic")
    setattr(o, name, raiser)


report("S3_read_e_scale_first_call", smoke(lambda o, c: one_shot(o, "_read_e_scale") if c == 1 else None))
report("S4_stats_before_calls_counter (early place)", smoke(lambda o, c: one_shot(o, "_stats") if c == 2 else None))

real_bws = cm.blade_work_step
bstate = {"armed": False}


def bws(*a, **k):
    if bstate["armed"] and sys._getframe(1).f_code.co_name == "on_step":
        bstate["armed"] = False
        raise MemoryError("synthetic")
    return real_bws(*a, **k)


with mock.patch.object(cm, "blade_work_step", bws):
    report("S5_blade_work_step_in_on_step_at_positive_step (after _nf, before w)",
           smoke(lambda o, c: bstate.__setitem__("armed", c == INJ_STEP)))

# before / after the step loop (stand-in core in the tool's run path, R7 spec seed 202)
case = T.TestR3V04PostLoop()


def boom(engine, **kw):
    raise MemoryError("synthetic")


d2, rec = case._run(boom)
emit("BL_core_raises_MemoryError_before_any_step", {"status": rec["status"], "res": short(case._classify(d2, rec))})
with mock.patch.object(r2, "compute_pinched_subset_and_lambdas", side_effect=MemoryError("synthetic")):
    d2, rec = case._run(T._fake_core_factory())
emit("AL_r2_postloop_MemoryError_clean_core", {"status": rec["status"], "core_none": rec.get("core_result_raw") is None,
                                                "res": short(case._classify(d2, rec))})
with mock.patch.object(r2, "compute_pinched_subset_and_lambdas", side_effect=MemoryError("synthetic")):
    d2, rec = case._run(T._fake_core_factory(kp_cur=float("nan")))
emit("AL2_r2_postloop_MemoryError_after_honest_core_NaN", {"status": rec["status"],
     "records": [(r["site"], r["path"]) for r in rec["nonfinite_records"]], "res": short(case._classify(d2, rec))})
