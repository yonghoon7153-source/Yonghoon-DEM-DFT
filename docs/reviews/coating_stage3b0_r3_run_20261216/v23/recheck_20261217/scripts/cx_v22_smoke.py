"""v2.2 recheck - real 12-cell smoke runs (seed 202, PINCH 6 steps), RC_VER = v21 | v22.

Honest chain on a real run: the projection's returned j_bn (or j_bt) is replaced by NaN at call 3 (the state the
projection wrote is untouched), so the observer and the locked kernel both see the NaN (W_b and w_blade NaN, ledger sums
non-finite = null).  Then a scheduler signal (TerminationSignal, what the worker's SIGTERM handler raises) is raised
INSIDE the observer's on_step of that call at three places (RC2-01): (a) right after the j_bn record, (b) right after
the W_b record (before the w_blade record), (c) right after the w_blade record (before the observed sum is updated).
Control: the same signal at the same place with no NaN (finite j).  The signal is raised from inside _nf (a wrapper set
by the test hook), which is the same as the handler running at the next bytecode check after that call."""
import sys, math
from unittest import mock
from _common import T, drv, short, fin_short, emit, VER

cm, s3b, r2 = T.cm, T.s3b, T.r2
engine = cm.load_engine(T.REPO)
dt = 0.5 * cm.dt_cfl(12)
STEP = 3


def run(nan_field=None, signal_at=None):
    """nan_field: 'j_bn' | 'j_bt' | None.  signal_at: (when, field) with when in ('after', 'before') | None."""
    real_proj = s3b.pilot.project_top_blade_unilateral
    calls = {"n": 0}

    def proj(*a, **k):
        ret = real_proj(*a, **k)
        calls["n"] += 1
        if nan_field is not None and calls["n"] == STEP:
            ret = list(ret)
            ret[0 if nan_field == "j_bn" else 1] = float("nan")
            ret = tuple(ret)
        return ret

    def hook(obs, **kw):
        if signal_at is None or kw["call"] != STEP:
            return
        when, target = signal_at
        real_nf = obs._nf

        def nf(field, *a, **k):
            if when == "before" and field == target:
                del obs._nf
                raise drv.TerminationSignal("SIGTERM")
            real_nf(field, *a, **k)
            if when == "after" and field == target:
                del obs._nf
                raise drv.TerminationSignal("SIGTERM")
        obs._nf = nf

    with mock.patch.object(s3b.pilot, "project_top_blade_unilateral", proj):
        return drv.run_smoke(engine, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -cm.V_B)],
                             y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, test_hook=hook)


def report(label, rec):
    o = rec["observer"] or {}
    res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    ls = (rec.get("core_result_raw") or {}).get("ledger_summary") or {}
    emit(label, {"status": rec["status"], "records": [(r["site"], r["path"], r.get("step"), r["kind"]) for r in rec["nonfinite_records"]],
                 "obs_sum": o.get("sum_pos_blade_observed"), "kernel_sums": {k: ls.get(k) for k in ("sum_pos_blade", "sum_pos_subproj", "cum_D_c")},
                 "mem": o.get("memory_errors"), "ie": o.get("internal_errors"), "xf": o.get("extra_call_failures"),
                 "calls": o.get("real_projection_calls"), "res": short(res, 8)})
    return rec, res


report("S0_control_no_nan_no_signal", run())
report("S1_honest_jbn_NaN_at_call3 (chain + null sums, run completes)", run("j_bn"))
report("S2_honest_jbt_NaN_at_call3", run("j_bt"))
recA, resA = report("S3_RC2-01a_signal_after_jbn_record", run("j_bn", ("after", "j_bn")))
report("S4_RC2-01b_signal_after_W_b_record (before w_blade record)", run("j_bn", ("after", "W_b")))
recC, resC = report("S5_RC2-01c_signal_after_w_blade_record (before observed sum update)", run("j_bn", ("after", "w_blade")))
# control S6 proper: signal at blade_work_step inside on_step at call 3, no NaN
real_bws = cm.blade_work_step
bstate = {"armed": False}


def bws(*a, **k):
    if bstate["armed"] and sys._getframe(1).f_code.co_name == "on_step":
        bstate["armed"] = False
        raise drv.TerminationSignal("SIGTERM")
    return real_bws(*a, **k)


def run_bws(nan_field=None):
    real_proj = s3b.pilot.project_top_blade_unilateral
    calls = {"n": 0}

    def proj(*a, **k):
        ret = real_proj(*a, **k)
        calls["n"] += 1
        if nan_field is not None and calls["n"] == STEP:
            ret = list(ret)
            ret[0] = float("nan")
            ret = tuple(ret)
        return ret

    def hook(obs, **kw):
        bstate["armed"] = kw["call"] == STEP

    with mock.patch.object(s3b.pilot, "project_top_blade_unilateral", proj), mock.patch.object(cm, "blade_work_step", bws):
        return drv.run_smoke(engine, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -cm.V_B)],
                             y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, test_hook=hook)


report("S7_control_signal_at_blade_work_step_in_on_step_finite_j", run_bws(None))
report("S8_RC2-01a'_signal_at_blade_work_step_in_on_step_after_jbn_NaN_record", run_bws("j_bn"))

# ---- arm-level consequence on R7 (synthetic exception receipt with the S3 records, run record cause SIGNAL) ----
spec = drv.spec_by_tag()["R7"]
ex = dict(recA["exception"])
recs = [r for r in recA["nonfinite_records"] if r["site"] == "step"]
obs_min = {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0, "n_viol_b": 0}
for label, obs in (("R7_exception_receipt_signal_lone_jbn (minimal observer)", obs_min),
                   ("R7_exception_receipt_signal_lone_jbn (smoke observer report)", recA["observer"])):
    atts = []
    for att in (1,):
        rec = drv.build_receipt(spec, None, obs, attempt=att, env=T._V2_OLD_ENV, code=drv.code_sha256_record(),
                                nonfinite_records=recs, exception=ex, smoke=False)
        rr = T.run_record(drv, "R7", attempt=att, cause="SIGNAL", exception=ex, env=T._V2_OLD_ENV)
        res = drv.classify_attempt(rec, rr, spec)
        atts.append({"attempt": att, "receipt": rec, "run_record": rr})
    fin = drv.resolve_arm([res])
    emit(label, {"class": res["class"], "tool": res.get("tech_reasons_tool"), "resource": res.get("tech_reasons_resource"),
                 "final": fin_short(fin)})
print("# VER", VER, "python", sys.version.split()[0])
