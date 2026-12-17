"""RC2-01 at suite level: R7 attempt 1 = the exception receipt a scheduler signal inside on_step leaves (records and
exception record taken from a real 12-cell smoke run: j_bn NaN at call 3, signal right after the j_bn record), run
record cause SIGNAL, old synthetic environment; the other eight arms = clean attempt 1.  Then: verdict, R7 class,
next action, --verify-out, and the single-arm rerun permission in the same environment (RC_VER = v21 | v22)."""
import tempfile
from pathlib import Path
from unittest import mock
from _common import T, drv, emit, VER

cm, s3b, r2 = T.cm, T.s3b, T.r2
engine = cm.load_engine(T.REPO)
dt = 0.5 * cm.dt_cfl(12)


def smoke_signal_after(target):
    real_proj = s3b.pilot.project_top_blade_unilateral
    calls = {"n": 0}

    def proj(*a, **k):
        ret = real_proj(*a, **k)
        calls["n"] += 1
        if calls["n"] == 3:
            ret = (float("nan"),) + tuple(ret[1:])
        return ret

    def hook(obs, **kw):
        if kw["call"] != 3:
            return
        real_nf = obs._nf

        def nf(field, *a, **k):
            real_nf(field, *a, **k)
            if field == target:
                del obs._nf
                raise drv.TerminationSignal("SIGTERM")
        obs._nf = nf

    with mock.patch.object(s3b.pilot, "project_top_blade_unilateral", proj):
        return drv.run_smoke(engine, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -cm.V_B)],
                             y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, test_hook=hook)


vals = T.s202_values()
OLD = dict(T._V2_OLD_ENV)
spec = drv.spec_by_tag()["R7"]
for target in ("j_bn", "w_blade"):
    sm = smoke_signal_after(target)
    ex = dict(sm["exception"])
    recs = [r for r in sm["nonfinite_records"] if r["site"] == "step"]
    rec = drv.build_receipt(spec, None, sm["observer"], attempt=1, env=OLD, code=drv.code_sha256_record(),
                            nonfinite_records=recs, exception=ex, smoke=False)
    rr = T.run_record(drv, "R7", attempt=1, cause="SIGNAL", exception=ex, env=OLD)
    suite = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}
    suite["R7"] = [{"attempt": 1, "receipt": rec, "run_record": rr}]
    r = T._v21_suite(drv, suite)
    pa = r["per_arm"]["R7"]
    with tempfile.TemporaryDirectory() as td:
        T._v2_write(drv, Path(td), suite)
        with mock.patch.object(drv, "env_record", lambda: dict(OLD)):
            ra = drv.rerun_allowed(drv.load_out(Path(td)), spec["arm_id"])
    emit(f"RC2-01_suite_signal_after_{target}_record", {
        "records": [(x["path"], x["step"], x["kind"]) for x in recs], "exception_type": ex.get("type"),
        "timing": ex.get("timing"), "verdict": r["verdict"], "R7_class": pa.get("class"),
        "next_action": pa.get("next_action"), "tech": (pa.get("tech_reasons") or [])[:4], "verify_rc": r["verify_rc"],
        "rerun_allowed_same_env": {k: ra.get(k) for k in ("allowed", "reason", "next_attempt", "hint")}})
print("# VER", VER)
