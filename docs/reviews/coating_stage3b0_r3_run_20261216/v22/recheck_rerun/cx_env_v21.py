"""PA-P2-02 re-check and questions (a)-(e): rerun environment rule, honest same-environment reruns, CPU-only
difference, where the FAIL-stands note goes, and the tool-fix + environment-change path."""
import json, tempfile, contextlib, io, copy
from pathlib import Path
from unittest import mock
from _common import T, drv, emit

vals = T.s202_values()
OLD, NEW = dict(T._V2_OLD_ENV), dict(T._V2_NEW_ENV)
CPU2 = dict(OLD, cpu_model="other-cpu")          # same software key, another CPU model
emit("software_key_fields", drv.SOFTWARE_KEY_FIELDS)
emit("env_key_fields", drv.ENV_KEY_FIELDS)
emit("software_key(OLD)==software_key(CPU2)", drv.software_key(drv.env_key(OLD)) == drv.software_key(drv.env_key(CPU2)))
base = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}


def suite_case(label, tag, atts, cur_env=OLD):
    s = dict(base)
    s[tag] = atts
    r = T._v21_suite(drv, s)
    pa = r["per_arm"][tag]
    summ_txt = json.dumps(r["summary"], default=str)
    with tempfile.TemporaryDirectory() as td:
        T._v2_write(drv, Path(td), s)
        with mock.patch.object(drv, "env_record", lambda: dict(cur_env)):
            ra = drv.rerun_allowed(drv.load_out(Path(td)), drv.spec_by_tag()[tag]["arm_id"])
    emit(label, {"verdict": r["verdict"], "arm": {k: pa.get(k) for k in ("class", "deterministic_fail", "fail_gate",
                 "next_action", "rerun_env_note", "env_note")}, "tech": (pa.get("tech_reasons") or [])[:3],
                 "note_in_summary": ("RERUN_ENV_DIFFERS" in summ_txt), "summary_reasons": (r["summary"].get("reasons") or [])[:3],
                 "verify_rc": r["verify_rc"], "rerun_allowed_now": {k: ra.get(k) for k in ("allowed", "reason", "next_attempt")}})


nanR7 = lambda i, env=OLD: T._v2_nan_load(drv, "R7", i, vals=vals, env=env)  # noqa: E731
okR7 = lambda i, env=OLD, **kw: T._v2_att(drv, "R7", i, vals=vals, env=env, **kw)  # noqa: E731
suite_case("H_same_env_TECH_arm_then_OK", "R7", [nanR7(1), okR7(2)])
suite_case("H_same_env_TIME_LIMIT_then_OK", "R7", [T._v21_limit(drv, "R7"), okR7(2)])
suite_case("H_same_env_TECH_arm_twice_same_bits (deterministic FAIL C)", "R7", [nanR7(1), nanR7(2)])
suite_case("a_CPU_only_difference_TECH_arm_then_OK (allowed)", "R7", [nanR7(1), okR7(2, env=CPU2)], cur_env=CPU2)
suite_case("a_CPU_only_difference_TECH_arm_twice_same_bits", "R7", [nanR7(1), nanR7(2, env=CPU2)], cur_env=CPU2)
suite_case("b_TECH_resource(TIME_LIMIT)_then_OK_in_new_software", "R7", [T._v21_limit(drv, "R7"), okR7(2, env=NEW)], cur_env=NEW)
suite_case("b_TECH_arm_then_OK_in_new_software", "R7", [nanR7(1), okR7(2, env=NEW)], cur_env=NEW)


def la_fail(c):
    T.set_ledger_positive(c, blade=1.0e-10)


suite_case("c_TECH_arm_then_FAIL_in_new_software (FAIL stands?)", "R7",
           [nanR7(1), okR7(2, env=NEW, core_mut=la_fail, rows=[T.row("PINCH", 7, 7, 1.0e-10)])], cur_env=NEW)

# (e) tool fix (new pin) + environment change: R1 attempt 1 = TECH-tool in the old pin, all nine first runs in the old
# pin and the old software key; current = fixed pin, new software key.


def tool_obs(o):
    o["internal_errors"] = 1
    o["extra_call_failures"] = [{"step": 3, "phase": "PINCH", "phase_step": 3, "which": "before", "type": "ValueError"}]


def old_pin_att(tag, i, env=OLD, **kw):
    a = T._v2_att(drv, tag, i, vals=vals, env=env, **kw)
    T._make_old_pin(drv, a["receipt"], a["run_record"])
    return a


first = {t: [old_pin_att(t, 1)] for t in T.TAGS}
first["R1"] = [old_pin_att("R1", 1, obs_mut=tool_obs)]
with tempfile.TemporaryDirectory() as td:
    root = Path(td)
    T._v2_write(drv, root, first)
    inp = drv.load_out(root)
    ev = drv.evaluate_r3(inp)
    r1 = drv.resolve_suite(inp)["per_arm"][drv.spec_by_tag()["R1"]["arm_id"]]
    emit("e_first_runs", {"verdict": ev.get("verdict"), "R1": {k: r1.get(k) for k in ("class", "next_action")},
                          "R1_tool": (r1.get("tech_reasons") or [])[:2]})
    with mock.patch.object(drv, "env_record", lambda: dict(OLD)):
        emit("e_R1_rerun_allowed_in_OLD_env_fixed_pin", drv.rerun_allowed(inp, drv.spec_by_tag()["R1"]["arm_id"]))
    with mock.patch.object(drv, "env_record", lambda: dict(NEW)):
        emit("e_R1_rerun_allowed_in_NEW_env_fixed_pin", drv.rerun_allowed(inp, drv.spec_by_tag()["R1"]["arm_id"]))
        emit("e_env_change_allowed_now_NEW_env_fixed_pin", drv.env_change_allowed_now(inp))
        emit("e_run_attempt_problems_env_change", drv.run_attempt_problems(inp, drv.arm_specs(), 2, "module_upgrade"))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = drv.main(["--env-change-check", "--out", str(root)])
        emit("e_cli_env_change_check", {"rc": rc, "out": buf.getvalue().strip()})
# what the nine-arm environment change run (attempt 2, fixed pin, new key, reason) then evaluates to
second = {t: first[t] + [T._v2_att(drv, t, 2, vals=vals, env=NEW, reason="module_upgrade")] for t in T.TAGS}
r = T._v21_suite(drv, second)
emit("e_after_env_change_run_in_fixed_pin", {"verdict": r["verdict"], "classes": sorted(set(r["cls"].values())),
     "R2_reasons": (r["per_arm"]["R2"].get("tech_reasons") or [])[:2], "plan_errors": r["per_arm"]["R2"].get("env_change_errors")})
