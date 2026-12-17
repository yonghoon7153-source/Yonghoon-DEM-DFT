"""N2 honest path: nine first runs in the CURRENT pin and the old software key, one arm TECH-resource (TIME_LIMIT) so the
suite is TECH; the current machine has another software key.  The nine-arm environment change must stay allowed (and a
single-arm rerun must point to it).  Second case: the same with the nine first runs complete but one arm TECH-arm then
the suite is TECH (NaN load) - still allowed.  RC_VER = v21 | v22."""
import io, tempfile, contextlib
from pathlib import Path
from unittest import mock
from _common import T, drv, emit, VER

vals = T.s202_values()
OLD, NEW = dict(T._V2_OLD_ENV), dict(T._V2_NEW_ENV)


def check(label, first):
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        T._v2_write(drv, root, first)
        inp = drv.load_out(root)
        ev = drv.evaluate_r3(inp)
        with mock.patch.object(drv, "env_record", lambda: dict(NEW)):
            ra = drv.rerun_allowed(inp, drv.spec_by_tag()["R7"]["arm_id"])
            ec = drv.env_change_allowed_now(inp)
            rap = drv.run_attempt_problems(inp, drv.arm_specs(), 2, "module_upgrade")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = drv.main(["--env-change-check", "--out", str(root)])
        with mock.patch.object(drv, "env_record", lambda: dict(OLD)):
            ra_old = drv.rerun_allowed(inp, drv.spec_by_tag()["R7"]["arm_id"])
        emit(label, {"verdict": ev.get("verdict"), "rerun_allowed_NEW": ra, "rerun_allowed_OLD": ra_old,
                     "env_change_allowed_now_NEW": ec, "run_attempt_problems_env_change": rap,
                     "cli_env_change_check": {"rc": rc, "out": buf.getvalue().strip()[:160]}})
    # then the nine-arm environment change (attempt 2, same pin, new key, reason) evaluates to:
    second = {t: first[t] + [T._v2_att(drv, t, 2, vals=vals, env=NEW, reason="module_upgrade")] for t in T.TAGS}
    r = T._v21_suite(drv, second)
    emit(label + "_after_env_change_run", {"verdict": r["verdict"], "classes": sorted(set(r["cls"].values())),
                                           "verify_rc": r["verify_rc"]})


first = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}
first["R7"] = [T._v21_limit(drv, "R7")]
check("N2_honest_current_pin_R7_TIME_LIMIT_new_software", first)
first2 = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}
first2["R7"] = [T._v2_nan_load(drv, "R7", 1, vals=vals)]
check("N2_honest_current_pin_R7_TECH_arm_new_software", first2)
print("# VER", VER)
