#!/usr/bin/env python3
"""Independent deterministic verification script for COAT3B0R3-TOOL-V26-1221.

Read-only on the repository (uses only TemporaryDirectory under system temp).
Deterministic across hosts and Python 3.10-3.14 (fixed synthetic env_record;
no timestamps, host paths, or interpreter-version-dependent output).
"""
from __future__ import annotations

import ast
import contextlib
import copy
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3b0_r3 as r3  # noqa: E402
import make_coating_stage3b0_r3_block as mk  # noqa: E402
import test_coating_mpm_stage3b0_r3 as tr3  # noqa: E402

FIXED_ENV: dict = {
    "python_version": "3.10.20",
    "python_implementation": "CPython",
    "numpy_version": "1.26.4",
    "machine": "x86_64",
    "system": "Linux",
    "os_cpu_count": 16,
    "thread_env": {
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "VECLIB_MAXIMUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
        "BLIS_NUM_THREADS": "1",
    },
    "blas_lapack": {
        "blas": {"name": "openblas64", "version_parts": ["0", "3", "23", "dev"]},
        "lapack": {"name": "openblas64", "version_parts": ["0", "3", "23", "dev"]},
    },
    "blas_core": "HASWELL",
    "blas_core_status": "OK",
    "cpu_model": "SYNTH_CPU",
}


def _env_with(**kw) -> dict:
    e = copy.deepcopy(FIXED_ENV)
    if "python_version" in kw:
        e["python_version"] = kw["python_version"]
    if "numpy_version" in kw:
        e["numpy_version"] = kw["numpy_version"]
    if "blas_name" in kw:
        e["blas_lapack"]["blas"]["name"] = kw["blas_name"]
    if "blas_version" in kw:
        e["blas_lapack"]["blas"]["version_parts"] = list(kw["blas_version"])
    if "blas_core" in kw:
        e["blas_core"] = kw["blas_core"]
    if "cpu_model" in kw:
        e["cpu_model"] = kw["cpu_model"]
    return e


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _md5_file(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def _ok_att(sp: dict, attempt: int, *, env: dict | None = None, reason: str | None = None,
            core_mut=None) -> dict:
    env = FIXED_ENV if env is None else env
    rec = tr3.make_receipt(r3, sp["tag"], vals=tr3.s202_values(), attempt=attempt,
                           env=copy.deepcopy(env), core_mut=core_mut)
    rr = r3.build_run_record(
        sp["arm_id"], attempt=attempt, cause="NORMAL",
        env_key=copy.deepcopy(rec["env_key"]), input_pin=rec["input_pin"],
        env_change_reason=reason,
    )
    return {"attempt": attempt, "receipt": rec, "run_record": rr, "receipt_sha256": "a" * 63 + str(attempt)}


def _base_suite(env: dict | None = None) -> dict:
    env = FIXED_ENV if env is None else env
    return {sp["arm_id"]: [_ok_att(sp, 1, env=env)] for sp in r3.arm_specs()}


def _exc_att(sp: dict, attempt: int, ex_dict: dict, *, cause: str = "EXCEPTION",
             obs_patch: dict | None = None, core_raw=None, lock_check: dict | None = None,
             with_receipt: bool = True, env: dict | None = None,
             top_patch: dict | None = None, nf_records: list | None = None) -> dict:
    env = FIXED_ENV if env is None else env
    rec = tr3.make_receipt(r3, sp["tag"], vals=tr3.s202_values(), attempt=attempt, env=copy.deepcopy(env))
    pin = rec["input_pin"]
    ek = copy.deepcopy(rec["env_key"])
    if with_receipt:
        obs = copy.deepcopy(rec["observer"])
        obs.update({
            "real_projection_calls": 0,
            "extra_observation_calls": 0,
            "calls_by_phase": {},
            "per_phase": {},
            "positive_rows": [],
            "positive_rows_dropped": 0,
            "memory_errors": 0,
            "internal_errors": 0,
            "unmapped_calls": 0,
            "extra_call_failures": [],
            "extra_call_failures_dropped": 0,
        })
        if obs_patch:
            obs.update(obs_patch)
        rec["core_result_raw"] = core_raw
        rec["status"] = f"EXCEPTION:{ex_dict.get('type')}"
        rec["pinch_dwell_completed"] = False
        rec["steps_done"] = None
        rec["sim_time"] = None
        rec["elapsed_s"] = None
        rec["ms_per_step"] = None
        rec["observer"] = obs
        rec["nonfinite_records"] = list(nf_records or [])
        rec["nonfinite_dropped"] = 0
        rec["exception"] = copy.deepcopy(ex_dict)
        rec["lock_check"] = lock_check if lock_check is not None else {"called": 0, "cause": None}
        if top_patch:
            rec.update(top_patch)
    else:
        rec = None
    rr = r3.build_run_record(
        sp["arm_id"], attempt=attempt, cause=cause,
        env_key=ek, input_pin=pin, exception=copy.deepcopy(ex_dict),
    )
    return {"attempt": attempt, "receipt": rec, "run_record": rr,
            "receipt_sha256": ("b" * 63 + str(attempt)) if rec is not None else None}


def _eval_on_disk(inp: dict, arm_tag: str = "R7") -> dict:
    aid = r3.spec_by_tag()[arm_tag]["arm_id"]
    with tempfile.TemporaryDirectory(prefix="agy_v26_ev_") as td:
        out = Path(td)
        for k, atts in inp.items():
            for a in atts:
                d = out / k / f"attempt_{a['attempt']}"
                d.mkdir(parents=True, exist_ok=True)
                if a["receipt"] is not None:
                    (d / r3.RECEIPT_NAME).write_text(json.dumps(a["receipt"]), encoding="utf-8")
                if a["run_record"] is not None:
                    (d / r3.RUN_RECORD_NAME).write_text(json.dumps(a["run_record"]), encoding="utf-8")
        summ = r3.make_summary(out, wall_s=1.0)
        loaded = r3.load_out(out)
        vs = r3.verify_summary(summ, loaded)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            vrc = r3.main(["--verify-out", "--out", str(out)])
        vout = json.loads(buf.getvalue())
        arm_s = summ.get("arms", {}).get(aid, {})
        return {
            "verdict": summ.get("verdict"),
            "reasons": summ.get("reasons"),
            "arm_class": arm_s.get("class"),
            "arm_det_fail": arm_s.get("deterministic_fail"),
            "arm_reasons": arm_s.get("reasons"),
            "verify_summary": vs["pass"],
            "verify_out_rc": vrc,
            "verify_out_pass": vout.get("pass"),
        }


def main() -> int:
    sp7 = r3.spec_by_tag()["R7"]
    aid7 = sp7["arm_id"]
    a2_ok = _ok_att(sp7, 2)
    obs5 = {"real_projection_calls": 5, "extra_observation_calls": 10, "calls_by_phase": {"PINCH": 5}}

    print("=== SECTION 1: FILE FINGERPRINTS, FROZEN PINS, MAKER --CHECK ===")
    targets = [
        "scripts/coating_mpm_stage3b0_r3.py",
        "scripts/test_coating_mpm_stage3b0_r3.py",
        "scripts/make_coating_stage3b0_r3_block.py",
        "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh",
        "docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt",
        "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",
        "docs/reviews/coating_stage3b0_r3_registration_addendum_v25_20261221.md",
    ]
    for rel in targets:
        p = REPO / rel
        print(f"FILE {rel} bytes={p.stat().st_size} sha256={_sha256_file(p)[:16]} md5={_md5_file(p)}")
    fp_ok, fp_errs = r3.verify_frozen_pins(REPO)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mk_rc = mk.main(["--check"])
    print(f"FROZEN_PINS ok={fp_ok} count={len(r3.FROZEN_PINS)} errs={fp_errs}")
    print(f"MAKER_CHECK rc={mk_rc} line={buf.getvalue().strip()}")

    print("\n=== SECTION 2: R3V26-P101 (wrapped_cause MemoryError FORGERY) ===")
    ex_1a = {
        "type": "ZeroDivisionError",
        "message": "division by zero",
        "first_repo_module": "scripts/coating_mpm_stage3b0_r3.py",
        "first_repo_line": 1917,
        "first_repo_function": "run_r3_arm",
        "timing": "PRE_STEP",
        "phase": None,
        "phase_step": None,
        "steps_done": None,
        "locked_core": False,
        "python_cause_type": None,
        "wrapped_cause": {"type": "MemoryError"},
        "derived_from_nonfinite": False,
    }
    a1_1a = _exc_att(sp7, 1, ex_1a)
    c1_1a = r3.classify_attempt(a1_1a["receipt"], a1_1a["run_record"], sp7, folder_attempt=1)
    inp_1a = _base_suite()
    inp_1a[aid7] = [a1_1a, a2_ok]
    print("P101_1a_tool_bug_wrapped_mem:", json.dumps({
        "a1_class": c1_1a["class"], "a1_tool": c1_1a["tech_reasons_tool"],
        "suite": _eval_on_disk(inp_1a),
    }, sort_keys=True))

    ex_1b = {
        "type": "ZeroDivisionError",
        "message": "division by zero",
        "first_repo_module": "scripts/coating_mpm_stage3b.py",
        "first_repo_line": 1400,
        "first_repo_function": "_run_multifield_7disk_core",
        "timing": "IN_STEP",
        "phase": None,
        "phase_step": None,
        "steps_done": 0,
        "locked_core": True,
        "python_cause_type": None,
        "wrapped_cause": {"type": "MemoryError"},
        "derived_from_nonfinite": False,
    }
    a1_1b = _exc_att(sp7, 1, ex_1b)
    c1_1b = r3.classify_attempt(a1_1b["receipt"], a1_1b["run_record"], sp7, folder_attempt=1)
    inp_1b = _base_suite()
    inp_1b[aid7] = [a1_1b, a2_ok]
    print("P101_1b_instep_async_place_wrapped_mem:", json.dumps({
        "a1_class": c1_1b["class"], "a1_tool": c1_1b["tech_reasons_tool"],
        "suite": _eval_on_disk(inp_1b),
    }, sort_keys=True))

    a1_1c = _exc_att(sp7, 1, ex_1a, with_receipt=False)
    c1_1c = r3.classify_attempt(None, a1_1c["run_record"], sp7, folder_attempt=1)
    inp_1c = _base_suite()
    inp_1c[aid7] = [a1_1c, a2_ok]
    print("P101_1c_runrecord_only_tool_bug_wrapped_mem:", json.dumps({
        "a1_class": c1_1c["class"], "a1_tool": c1_1c["tech_reasons_tool"],
        "suite": _eval_on_disk(inp_1c),
    }, sort_keys=True))

    ex_1d = {
        "type": "ArithmeticError",
        "message": "nonfinite",
        "first_repo_module": "scripts/coating_mpm_stage3b.py",
        "first_repo_line": 1400,
        "first_repo_function": "_run_multifield_7disk_core",
        "timing": "IN_STEP",
        "phase": "PINCH",
        "phase_step": 5,
        "steps_done": 5,
        "locked_core": True,
        "python_cause_type": None,
        "wrapped_cause": "NOT_A_DICT_OR_NONE",
        "derived_from_nonfinite": False,
    }
    inp_1d = _base_suite()
    inp_1d[aid7] = [_exc_att(sp7, 1, ex_1d, obs_patch=obs5), _exc_att(sp7, 2, ex_1d, obs_patch=obs5)]
    print("P101_1d_malformed_wrapped_cause_twice:", json.dumps(_eval_on_disk(inp_1d), sort_keys=True))

    print("\n=== SECTION 3: R3V26-P102 (UNVALIDATED ex['type']) ===")
    for lbl, bad_type in [
        ("spaces_only", "   "),
        ("space_inside", "Value Error"),
        ("newline", "Zero\nDivision"),
        ("zwsp", "ArithmeticError\u200b"),
        ("fullwidth", "\uff36\uff41\uff4c\uff55\uff45\uff25\uff52\uff52\uff4f\uff52"),
        ("digit_start", "123"),
        ("tech_summary_text", "P_bar_W 500 PASS"),
    ]:
        ex2 = {
            "type": bad_type,
            "message": "bad",
            "first_repo_module": "scripts/coating_mpm_stage3b.py",
            "first_repo_line": 1400,
            "first_repo_function": "_run_multifield_7disk_core",
            "timing": "IN_STEP",
            "phase": "PINCH",
            "phase_step": 5,
            "steps_done": 5,
            "locked_core": True,
            "python_cause_type": None,
            "wrapped_cause": None,
            "derived_from_nonfinite": False,
        }
        a1 = _exc_att(sp7, 1, ex2, obs_patch=obs5)
        a2 = _exc_att(sp7, 2, ex2, obs_patch=obs5)
        inp_once = _base_suite(); inp_once[aid7] = [a1]
        r_once = _eval_on_disk(inp_once)
        inp_ok = _base_suite(); inp_ok[aid7] = [a1, a2_ok]
        r_ok = _eval_on_disk(inp_ok)
        inp_tw = _base_suite(); inp_tw[aid7] = [a1, a2]
        r_tw = _eval_on_disk(inp_tw)
        print(f"P102_{lbl}:", json.dumps({
            "once_verdict": r_once["verdict"], "once_arm_reasons": r_once["arm_reasons"],
            "once_ok_verdict": r_ok["verdict"], "once_ok_vrc": r_ok["verify_out_rc"],
            "twice_verdict": r_tw["verdict"], "twice_det": r_tw["arm_det_fail"], "twice_vrc": r_tw["verify_out_rc"],
        }, ensure_ascii=False, sort_keys=True))

    ex2_rr = {
        "type": "bad\ntype\u200b!",
        "message": "bad",
        "first_repo_module": "scripts/coating_mpm_stage3b.py",
        "first_repo_line": 1400,
        "first_repo_function": "_run_multifield_7disk_core",
        "timing": "IN_STEP",
        "phase": "PINCH",
        "phase_step": 5,
        "steps_done": 5,
        "locked_core": True,
        "python_cause_type": None,
        "wrapped_cause": None,
        "derived_from_nonfinite": False,
    }
    inp_rr = _base_suite()
    inp_rr[aid7] = [_exc_att(sp7, 1, ex2_rr, with_receipt=False), _exc_att(sp7, 2, ex2_rr, with_receipt=False)]
    print("P102_runrecord_only_twice:", json.dumps(_eval_on_disk(inp_rr), sort_keys=True))

    print("\n=== SECTION 4: R3V26-P103 (NON-DICT core_result_raw & core-None TOP-LEVEL CORRUPTION) ===")
    ex_arm = {
        "type": "ArithmeticError",
        "message": "nonfinite",
        "first_repo_module": "scripts/coating_mpm_stage3b.py",
        "first_repo_line": 1400,
        "first_repo_function": "_run_multifield_7disk_core",
        "timing": "IN_STEP",
        "phase": "PINCH",
        "phase_step": 5,
        "steps_done": 5,
        "locked_core": True,
        "python_cause_type": None,
        "wrapped_cause": None,
        "derived_from_nonfinite": False,
    }
    inp_3a_tw = _base_suite()
    inp_3a_tw[aid7] = [_exc_att(sp7, 1, ex_arm, obs_patch=obs5, core_raw=["CORRUPT"]),
                       _exc_att(sp7, 2, ex_arm, obs_patch=obs5, core_raw=["CORRUPT"])]
    inp_3a_ok = _base_suite()
    inp_3a_ok[aid7] = [_exc_att(sp7, 1, ex_arm, obs_patch=obs5, core_raw=["CORRUPT"]), a2_ok]
    print("P103_corrupt_core_instep:", json.dumps({
        "twice": _eval_on_disk(inp_3a_tw), "once_ok": _eval_on_disk(inp_3a_ok),
    }, sort_keys=True))

    ex_sig = {
        "type": "TerminationSignal",
        "message": "SIGTERM",
        "first_repo_module": "scripts/coating_mpm_stage3b.py",
        "first_repo_line": 1000,
        "first_repo_function": "_run_multifield_7disk_core",
        "timing": "PRE_STEP",
        "phase": None,
        "phase_step": None,
        "steps_done": None,
        "locked_core": True,
        "python_cause_type": None,
        "wrapped_cause": None,
        "derived_from_nonfinite": False,
    }
    inp_3b = _base_suite()
    inp_3b[aid7] = [_exc_att(sp7, 1, ex_sig, cause="SIGNAL", core_raw=["CORRUPT"]), a2_ok]
    print("P103_corrupt_core_prestep_sig:", json.dumps(_eval_on_disk(inp_3b), sort_keys=True))

    bad_top = {"pinch_dwell_completed": True, "steps_done": -999, "sim_time": "GARBAGE"}
    inp_3c_tw = _base_suite()
    inp_3c_tw[aid7] = [_exc_att(sp7, 1, ex_arm, obs_patch=obs5, top_patch=bad_top),
                       _exc_att(sp7, 2, ex_arm, obs_patch=obs5, top_patch=bad_top)]
    inp_3c_ok = _base_suite()
    inp_3c_ok[aid7] = [_exc_att(sp7, 1, ex_arm, obs_patch=obs5, top_patch=bad_top), a2_ok]
    print("P103_corrupt_top_fields_core_none:", json.dumps({
        "twice": _eval_on_disk(inp_3c_tw), "once_ok": _eval_on_disk(inp_3c_ok),
    }, sort_keys=True))

    print("\n=== SECTION 5: R3V26-P104 (software_key_change_problems PRE-FORM WHITESPACE STRIP) ===")
    def _fail_r3(c):
        c["ledger_summary"]["max_identity_rel_residual"] = 1e-9
        c["ledger_summary"]["max_registered_identity_rel_residual"] = 1e-9
        c["ledger_summary"]["max_registered_step_identity_rel_residual"] = 1e-9

    sp1 = r3.spec_by_tag()["R1"]
    sp3 = r3.spec_by_tag()["R3"]
    for lbl, old_kw, new_kw in [
        ("newline_new_python", {}, {"python_version": "3.11.0\n"}),
        ("tab_cr_u3000_new_python", {}, {"python_version": "3\n.\t11\r.\u30000"}),
        ("u2028_new_numpy", {}, {"numpy_version": "2 . 5 . 4\u2028"}),
        ("newline_new_blas_name", {}, {"blas_name": "open\nblas64", "python_version": "3.11.0"}),
        ("ws_new_blas_parts", {}, {"blas_version": ["0\u3000", "3\t", "27\n"]}),
        ("newline_old_python_honest_new", {"python_version": "3.10.20\n\u3000"}, {"python_version": "3.11.0"}),
        ("control_honest_upgrade", {}, {"python_version": "3.11.0"}),
    ]:
        e1 = _env_with(**old_kw)
        e2 = _env_with(**new_kw)
        inp = _base_suite(env=e1)
        inp[sp1["arm_id"]] = [_exc_att(sp1, 1, ex_arm, obs_patch=obs5, env=e1)]
        inp[sp3["arm_id"]] = [_ok_att(sp3, 1, env=e1, core_mut=_fail_r3)]
        ev_old = r3.evaluate_r3(inp)
        pin = inp[sp3["arm_id"]][0]["receipt"]["input_pin"]
        pre = r3.env_change_allowed_now(inp, current_key=r3.env_key(e2), pin=pin)
        for sp in r3.arm_specs():
            inp[sp["arm_id"]].append(_ok_att(sp, 2, env=e2, reason="server_python_upgrade_20261221"))
        res = _eval_on_disk(inp, arm_tag="R3")
        print(f"P104_{lbl}:", json.dumps({
            "old_verdict": ev_old["verdict"], "old_reasons": ev_old["reasons"],
            "pre_allowed": pre["allowed"], "pre_errors": pre["errors"],
            "final_verdict": res["verdict"], "verify_summary": res["verify_summary"],
            "verify_out_rc": res["verify_out_rc"],
        }, sort_keys=True))

    print("\n=== SECTION 6: P2 / P3 FINDINGS (P201, P202, P301) ===")
    ex_pl = {
        "type": "ZeroDivisionError",
        "message": "not a float(None) TypeError",
        "first_repo_module": "scripts/coating_mpm_stage3b_r2.py",
        "first_repo_line": 593,
        "first_repo_function": "_verify_locked_upstream_hashes",
        "timing": "POST_LOOP",
        "phase": None, "phase_step": None, "steps_done": None,
        "locked_core": True, "python_cause_type": None, "wrapped_cause": None,
        "derived_from_nonfinite": True,
    }
    nf_pl = [{"reason": "NONFINITE_AT_RETURN", "site": "core_return",
              "path": "u_el_release_start_per_disk[0]", "phase": "AT_RETURN",
              "phase_step": None, "step": None, "kind": "nan"}]
    a_pl = _exc_att(sp7, 1, ex_pl, nf_records=nf_pl)
    c_pl = r3.classify_attempt(a_pl["receipt"], a_pl["run_record"], sp7, folder_attempt=1)
    print("P201_postloop_L593_ZeroDiv_calls0:", json.dumps({
        "class": c_pl["class"], "tool": c_pl["tech_reasons_tool"], "arm": c_pl["tech_reasons_arm"],
    }, sort_keys=True))

    ex_sig_cause = dict(ex_sig, python_cause_type="ArithmeticError")
    inp_p202a = _base_suite()
    inp_p202a[aid7] = [_exc_att(sp7, 1, ex_sig_cause, cause="SIGNAL",
                                obs_patch={"real_projection_calls": 10**12,
                                           "extra_observation_calls": 10**12,
                                           "calls_by_phase": {"BOGUS": 10**12}}), a2_ok]
    inp_p202b = _base_suite()
    inp_p202b[aid7] = [_exc_att(sp7, 1, ex_sig, cause="SIGNAL",
                                obs_patch={"calls_by_phase": {"BOGUS_PHASE": 0}}), a2_ok]
    obs_wild = {"real_projection_calls": 5, "extra_observation_calls": 999999,
                "calls_by_phase": {"HOLD_FREE": 100000, "BOGUS_PHASE": 500}}
    inp_p202c = _base_suite()
    inp_p202c[aid7] = [_exc_att(sp7, 1, ex_arm, obs_patch=obs_wild),
                       _exc_att(sp7, 2, ex_arm, obs_patch=obs_wild)]
    print("P202_prestep_cause_1e12_calls:", json.dumps(_eval_on_disk(inp_p202a), sort_keys=True))
    print("P202_prestep_bogus_phase_zero:", json.dumps(_eval_on_disk(inp_p202b), sort_keys=True))
    print("P202_instep_wild_obs_twice:", json.dumps(_eval_on_disk(inp_p202c), sort_keys=True))
    print("P301_keyword_None_name_form:", r3._name_form("None"), "zwnj:", r3._name_form("KeyError\u200c"))

    print("\n=== SECTION 7: LEDGER CLOSURES, Q1, Q4 SERVER ENV & AST, r3_run.sh exact_state ===")
    # R3V23-P201 bundle check
    with tempfile.TemporaryDirectory(prefix="agy_v26_bnd_") as td:
        td = Path(td)
        out, run = td / "out", td / "run"
        out.mkdir(); run.mkdir()
        inp_t = _base_suite()
        inp_t[aid7][0]["receipt"]["smoke_test"] = True
        for aid, atts in inp_t.items():
            for a in atts:
                d = out / aid / f"attempt_{a['attempt']}"
                d.mkdir(parents=True, exist_ok=True)
                (d / r3.RECEIPT_NAME).write_text(json.dumps(a["receipt"]), encoding="utf-8")
                (d / r3.RUN_RECORD_NAME).write_text(json.dumps(a["run_record"]), encoding="utf-8")
        summ = r3.make_summary(out, wall_s=1.0)
        rc_ok, _ = r3.make_bundle(out_dir=out, run_dir=run, dest=run / "ok.tgz", partial=False, extra_paths=[], deny_tokens=[])
        hidden = {}
        for fld in ("wall_s", "env", "code_sha256"):
            bad = copy.deepcopy(summ)
            if fld == "wall_s":
                bad["wall_s"] = {"gates": {"G3B0-R3-L": True}}
            else:
                bad[fld]["gates"] = {"G3B0-R3-L": True}
            (out / r3.SUMMARY_NAME).write_text(json.dumps(bad), encoding="utf-8")
            rc_b, msg_b = r3.make_bundle(out_dir=out, run_dir=run, dest=run / f"bad_{fld}.tgz", partial=False, extra_paths=[], deny_tokens=[])
            hidden[fld] = {"rc": rc_b, "stop": msg_b.startswith("STOP")}
        print("CLOSURE_R3V23_P201_bundle:", json.dumps({"honest_rc": rc_ok, "hidden": hidden}, sort_keys=True))

    # R3V23-P202 unhashable env_key
    inp_p202 = _base_suite()
    inp_p202[aid7][0]["receipt"]["env_key"]["python_version"] = {}
    ev_p202 = r3.evaluate_r3(inp_p202)
    print("CLOSURE_R3V23_P202:", json.dumps({"verdict": ev_p202["verdict"], "arm_class": ev_p202["arms"][aid7]["class"]}, sort_keys=True))

    # R3V23-Q701 env_key_problems
    ek_base = r3.env_key(FIXED_ENV)
    print("CLOSURE_R3V23_Q701:", json.dumps({
        "complete": r3.env_key_problems(ek_base),
        "none_blas_core": r3.env_key_problems(dict(ek_base, blas_core=None)),
        "unrec_blas_core": r3.env_key_problems(dict(ek_base, blas_core="미기록")),
        "blank_cpu": r3.env_key_problems(dict(ek_base, cpu_model="   ")),
    }, sort_keys=True))

    # R3RC5-P101, P102, P103 named cases
    print("CLOSURE_R3RC5_P101:", json.dumps({
        "neg": r3.record_form_problems("observer", {"real_projection_calls": -1, "extra_observation_calls": 0, "calls_by_phase": {}}),
        "cap": r3.record_form_problems("observer", {"real_projection_calls": 10**12 + 1, "extra_observation_calls": 0, "calls_by_phase": {}}),
        "list": r3.record_form_problems("observer", {"real_projection_calls": 0, "extra_observation_calls": 0, "calls_by_phase": []}),
        "absent": r3.record_form_problems("observer", {"extra_observation_calls": 0, "calls_by_phase": {}}),
    }, sort_keys=True))
    print("CLOSURE_R3RC5_P102:", json.dumps({
        "line_none": r3.record_form_problems("exception", dict(ex_arm, first_repo_line=None)),
        "bad_fn": r3.record_form_problems("exception", dict(ex_arm, first_repo_function="nonexistent_func")),
        "locked_false": r3.record_form_problems("exception", dict(ex_arm, locked_core=False)),
        "cause_empty": r3.record_form_problems("exception", dict(ex_arm, python_cause_type="")),
        "cause_zwsp": r3.record_form_problems("exception", dict(ex_arm, python_cause_type="KeyError\u200b")),
    }, sort_keys=True))
    sk_old = r3.software_key(ek_base)
    print("CLOSURE_R3RC5_P103:", json.dumps({
        "zwsp": r3.software_key_change_problems(sk_old, r3.software_key(dict(ek_base, python_version="3.10.20\u200b"))),
        "fullwidth": r3.software_key_change_problems(sk_old, r3.software_key(dict(ek_base, python_version="\uff13.\uff11\uff10.\uff12\uff10"))),
        "dot_part": r3.software_key_change_problems(sk_old, r3.software_key(dict(ek_base, blas_version=["0.3", "23"]))),
        "case_blas": r3.software_key_change_problems(sk_old, r3.software_key(dict(ek_base, blas_name="OPENBLAS64"))),
    }, sort_keys=True))

    # Q1: PRE_STEP partial vs None vs honest zero report
    a_q1_part = _exc_att(sp7, 1, ex_sig, cause="SIGNAL")
    for k in ("real_projection_calls", "extra_observation_calls", "calls_by_phase"):
        del a_q1_part["receipt"]["observer"][k]
    a_q1_none = _exc_att(sp7, 1, ex_sig, cause="SIGNAL")
    a_q1_none["receipt"]["observer"] = None
    a_q1_zero = _exc_att(sp7, 1, ex_sig, cause="SIGNAL")
    print("Q1_PRE_STEP_OBSERVER:", json.dumps({
        "partial_no_counters": r3.classify_attempt(a_q1_part["receipt"], a_q1_part["run_record"], sp7, folder_attempt=1)["class"],
        "observer_none": r3.classify_attempt(a_q1_none["receipt"], a_q1_none["run_record"], sp7, folder_attempt=1)["class"],
        "honest_zero_report": r3.classify_attempt(a_q1_zero["receipt"], a_q1_zero["run_record"], sp7, folder_attempt=1)["class"],
    }, sort_keys=True))

    # Q4: compute-server C-0 env + AST Py3.10 compatibility
    c0_env = json.loads((REPO / r3.REPLAY_REFS["R8"][0]).read_text(encoding="utf-8"))["env"]
    c0_ek = r3.env_key(c0_env)
    c0_norm = dict(zip(r3.SOFTWARE_KEY_FIELDS, r3.software_key_norm(r3.software_key(c0_ek))))
    tree = ast.parse((REPO / "scripts/coating_mpm_stage3b0_r3.py").read_text(encoding="utf-8"))
    py311_nodes = [type(n).__name__ for n in ast.walk(tree)
                   if type(n).__name__ in ("TryStar", "TypeAlias", "TypeVar", "ParamSpec", "TypeVarTuple")]
    print("Q4_SERVER_C0_ENV:", json.dumps({
        "env_key": c0_ek,
        "env_key_problems_raw": r3.env_key_problems(c0_ek),
        "software_key_complete": r3.software_key_complete(r3.software_key(c0_ek)),
        "software_key_form_problems": r3.record_form_problems("software_key", c0_norm),
        "py311_plus_ast_nodes": py311_nodes,
    }, sort_keys=True))

    # R3V23-P106: r3_run.sh exact_state 22 cases
    sh_cases = [
        "TIMEOUT", "TIMEOUT|", "TIMEOUT||", "TIMEOUT ", " TIMEOUT", "TIMEOUT2|", "TIMEOUT|9",
        "T1IMEOUT", "TIMEOUT OTHER", "CANCELLED by 123", "CANCELLED by 123|", "CANCELLED by 0",
        "CANCELLED by ", "CANCELLED by 12 3", "CANCELLED by 123||", "CANCELLED+", "OUT_OF_MEMORY+",
        "timeout", "RUNNING", "RUNNING|", "COMPLETED", "COMPLETED 0:0",
    ]
    sh_path = REPO / "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh"
    sh_script = f"set -u\neval \"$(sed -n '/^known_state()/,/^in_arms()/p' '{sh_path}' | sed '$d')\"\n"
    sh_res = {}
    for s in sh_cases:
        p = subprocess.run(["bash", "-c", sh_script + 'out="$(exact_state "$1")"; rc=$?; printf "%d|%s" "$rc" "$out"\n', "_", s],
                           capture_output=True, text=True)
        sh_res[s] = p.stdout
    print("CLOSURE_R3V23_P106_exact_state:", json.dumps(sh_res, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
