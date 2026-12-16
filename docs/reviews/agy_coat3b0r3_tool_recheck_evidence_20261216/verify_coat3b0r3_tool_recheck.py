#!/usr/bin/env python3
"""Deterministic adversarial verification & custom-mutation evidence for COAT3B0R3-TOOL-RECHECK-1216.

Independent Antigravity rebuttal evidence (NOT Codex verified).
Read-only against repository files (0 bytes modified); uses temporary scratch directories only.
No registered arms are stepped (0 registered MPM steps; only one 0-step limit_s=0.0 12c smoke check).
Deterministic across runs (RUN1 == RUN2, rc=0, empty stderr, version-independent output).
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
MUT_DIR = REPO / "docs" / "reviews" / "coating_stage3b0_r3_run_20261216" / "mutation"
for p in (str(SCRIPTS), str(MUT_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import coating_mpm_cluster_stage2c as s2c  # noqa: E402
import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402
import coating_mpm_stage3b0_r3 as drv  # noqa: E402
import make_coating_stage3b0_r3_block as mk  # noqa: E402
import run_mutations as rm  # noqa: E402
import test_coating_mpm_stage3b0_r3 as tmod  # noqa: E402


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def md5_file(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def sec(title: str) -> None:
    print(f"\n[{title}]")


def main() -> int:
    # ------------------------------------------------------------------
    # 1. Frozen assets & delivery fingerprints
    # ------------------------------------------------------------------
    sec("1. FINGERPRINTS_AND_FROZEN_PINS")
    ok_pins, pin_errs = drv.verify_frozen_pins(REPO)
    ok_locks, lock_errs = r2._verify_locked_upstream_hashes(REPO)
    driver_sha = sha256_file(REPO / "scripts" / "coating_mpm_stage3b0_r3.py")
    runner_path = REPO / "docs" / "reviews" / "coating_stage3b0_r3_run_20261216" / "r3_run.sh"
    runner_md5 = md5_file(runner_path)
    reg_sha = sha256_file(REPO / "docs" / "reviews" / "coating_stage3b0_r3_registration_draft_20261216.md")
    with contextlib.redirect_stdout(io.StringIO()) as mk_buf, contextlib.redirect_stderr(io.StringIO()):
        mk_rc = mk.main(["--check"])
    frozen_all_ok = all(sha256_file(REPO / rel) == want for rel, want in tmod.FROZEN_SHA256.items())
    print(f"frozen_pins_ok={ok_pins} errors={pin_errs}")
    print(f"locked_3a_3b_ok={ok_locks} errors={lock_errs}")
    print(f"test_frozen_table_match={frozen_all_ok} count={len(tmod.FROZEN_SHA256)}")
    print(f"driver_sha256_prefix={driver_sha[:16]} match_expected={driver_sha == '561f5b621bec01edde64e018dee9e8c403d175804fabc40bbb19ba889cf560ab'}")
    print(f"runner_md5={runner_md5} match_expected={runner_md5 == '512f04d59e1923e3da0bd9e083f71df2'}")
    print(f"reg_v04_sha256_prefix={reg_sha[:16]} match_expected={reg_sha == 'e75a0ef7306ec8a6aaafc5c7b96d23af5feb494959925a87ef2a9bfadeba0039'}")
    print(f"maker_check_rc={mk_rc} out={mk_buf.getvalue().strip()}")

    # ------------------------------------------------------------------
    # 2. Five agy tool-stage items (R3VA-P201/P301/P302, R3WA-P301/P302)
    # ------------------------------------------------------------------
    sec("2. AGY_TOOL_STAGE_FIVE_ITEMS")
    # R3VA-P201 core behavior
    o1 = s2c._exact_pinch_window_stats([0.1] * 3, [0.1, float("nan"), 0.2], 0.15)
    o2 = s2c._exact_pinch_window_stats([0.1] * 5, [0.1, 0.1, 0.1, 0.1, float("nan")], 0.15)
    p201_classes = []
    for pval in (o1["max_p_blade_window_mean_over_sy"], o2["max_p_blade_window_mean_over_sy"]):
        def _mut_p(c, pv=pval):
            c.update(P_bar_W=pv, P_bar_W_half=pv, P_bar_W_double=pv, I_pinch=float("nan"))
        rec_p = tmod.make_receipt(
            drv, "R7", core_mut=_mut_p,
            obs_mut=lambda o, pv=pval: o["loads_observed"].update(P_bar_W=pv, P_bar_W_half=pv, P_bar_W_double=pv, I_pinch=float("nan")),
            extra_records=[tmod.nf_step("j_bn", "PINCH", 2, 2)],
        )
        res_p = tmod.classify(drv, "R7", rec_p)
        p201_classes.append((pval, res_p["class"], res_p["fail_reasons"], res_p["tech_reasons_tool"]))
    print(f"R3VA-P201_core_pinch_nan={p201_classes}")

    # R3VA-P301 depth-0 sanitize recorder
    srec = drv.SanitizeRecorder()
    with mock.patch.object(s3b, "_sanitize_json", srec.wrap(s3b._sanitize_json)):
        san_out = s3b._sanitize_json({"a": [float("nan")], "b": {"c": float("inf"), "d": [1.0, float("-inf")]}})
    print(f"R3VA-P301_sanitize_depth0 count={len(srec.records)} paths={[(r['path'], r['kind']) for r in srec.records]} out={san_out}")

    # R3VA-P302 synthetic gc1_overlay R=None & ord_ok=True
    ov_open = drv.gc1_overlay({"ga_ok": True, "sat_ok": False, "ord_ok": True, "R": None}, 1.677)
    ov_cap = drv.gc1_overlay({"ga_ok": True, "sat_ok": False, "ord_ok": True, "R": None}, 1.677, r_max=4.108)
    print(f"R3VA-P302_gc1_overlay_R_none open_pass={ov_open['pass']} cap_pass={ov_cap['pass']} r_inf={ov_open['R_infinite']}")

    # R3WA-P301 LockCheckRecorder wrapped cause
    orig_lock = r2._verify_locked_upstream_hashes
    eng = cm.load_engine(REPO)
    dt12 = 0.5 * cm.dt_cfl(12)
    wa301 = []
    for exc_t in (MemoryError, ValueError):
        class _BadHash:
            sha256 = mock.Mock(side_effect=exc_t("synthetic lock fail"))
        with mock.patch.object(r2, "hashlib", _BadHash()):
            rec_lk = drv.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 2, dt12, 0.0, -cm.V_B)],
                                   y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        res_lk = drv.classify_attempt(rec_lk, None, None, check_identity=False, run_record_required=False)
        wa301.append((exc_t.__name__, rec_lk["exception"]["type"], rec_lk["exception"]["wrapped_cause"]["type"],
                      rec_lk["exception"]["wrapped_cause"]["first_repo_module"], res_lk["class"]))
    print(f"R3WA-P301_lock_check={wa301} restored={r2._verify_locked_upstream_hashes is orig_lock}")

    # R3WA-P302 math.fsum overflow + ord_ok=False GC-1
    fsum_res = drv.safe_fsum([1e308, 1e308])
    gc_101 = drv.eval_ladder(1.01, 1.0, 1.0, r_min=1.677)
    gc_103 = drv.eval_ladder(1.03, 1.0, 1.0, r_min=1.677)
    print(f"R3WA-P302_safe_fsum={fsum_res} gc_101=(comp={gc_101['computable']},pass={gc_101['pass']},R={gc_101['R']}) "
          f"gc_103=(comp={gc_103['computable']},pass={gc_103['pass']},R={gc_103['R']})")

    # ------------------------------------------------------------------
    # 3. New P1 Counterexamples (P1-01 .. P1-04)
    # ------------------------------------------------------------------
    sec("3. NEW_P1_COUNTEREXAMPLES")
    vals = tmod.s202_values()
    spec_r7 = drv.spec_by_tag()["R7"]
    spec_r3 = drv.spec_by_tag()["R3"]

    # P1-01: _FAIL_L_IF_FINITE vacuous truth on missing min_j_bn / min_am_jn_node*
    for label, fn in (
        ("pop_min_j_bn", lambda c: c.pop("min_j_bn")),
        ("pop_min_am_jn_node_raw", lambda c: c.pop("min_am_jn_node_raw")),
        ("pop_min_am_jn_node", lambda c: c.pop("min_am_jn_node")),
        ("pop_both_min_am_jn_node", lambda c: (c.pop("min_am_jn_node"), c.pop("min_am_jn_node_raw"))),
    ):
        r1 = tmod.classify(drv, "R3", tmod.make_receipt(drv, "R3", core_mut=fn))
        print(f"P1-01 {label}: expected=TECH_TOOL actual={r1['class']} fail={r1['fail_reasons']} tech={r1['tech_reasons']}")
    recs_p101 = {t: tmod.make_receipt(drv, t, vals=vals[t], core_mut=(lambda c: c.pop("min_j_bn")) if t == "R3" else None) for t in tmod.TAGS}
    s_p101 = drv.evaluate_r3(tmod.suite_input(drv, recs_p101))
    print(f"P1-01 suite_R3_pop_min_j_bn: expected=3B0_R3_TECH_HOLD actual={s_p101['verdict']} reasons={s_p101['reasons']} gates={s_p101['gates']}")

    # P1-02: evaluate_r3 cross-gate contamination on DOMAIN_EXIT_PINCH & deterministic L fail
    mut_r7 = tmod.early_stop_mut(drv, spec_r7, "DOMAIN_EXIT_PINCH", 500, {"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]})
    s_p102a = drv.evaluate_r3(tmod.suite_input(drv, {t: tmod.make_receipt(drv, t, vals=vals[t], core_mut=mut_r7 if t == "R7" else None) for t in tmod.TAGS}))
    print(f"P1-02a R7_DOMAIN_EXIT_PINCH: verdict={s_p102a['verdict']} reasons={s_p102a['reasons']} gates={s_p102a['gates']} "
          f"details.L.R7={s_p102a['details']['L']['R7']} details.NEG={s_p102a['details']['NEG']}")

    mut_r3 = tmod.early_stop_mut(drv, spec_r3, "DOMAIN_EXIT_PINCH", 500, {"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]})
    s_p102b = drv.evaluate_r3(tmod.suite_input(drv, {t: tmod.make_receipt(drv, t, vals=vals[t], core_mut=mut_r3 if t == "R3" else None) for t in tmod.TAGS}))
    print(f"P1-02b R3_DOMAIN_EXIT_PINCH: verdict={s_p102b['verdict']} reasons={s_p102b['reasons']} gates={s_p102b['gates']} "
          f"details.L.R3={s_p102b['details']['L']['R3']} P_dwell_ladder={s_p102b['details']['C']['ladders']['P_dwell']}")

    exc_rec = {
        "type": "ArithmeticError", "message": "nonfinite SE state",
        "first_repo_module": "scripts/coating_mpm_stage3b.py", "first_repo_line": 1400, "first_repo_function": "_run_multifield_7disk_core",
        "timing": "IN_STEP", "phase": "PINCH", "phase_step": 3, "steps_done": 3,
        "locked_core": True, "python_cause_type": None, "wrapped_cause": None, "derived_from_nonfinite": False,
    }
    inp_102c = tmod.suite_input(drv, {t: tmod.make_receipt(drv, t, vals=vals[t]) for t in tmod.TAGS})
    inp_102c[spec_r3["arm_id"]] = [
        {"attempt": att,
         "receipt": drv.build_receipt(spec_r3, None, {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0, "n_viol_b": 0},
                                      attempt=att, env=drv.env_record(), code=drv.code_sha256_record(),
                                      nonfinite_records=[tmod.nf_step("K_after", "PINCH", 3, 3)], exception=exc_rec, smoke=False),
         "run_record": tmod.run_record(drv, "R3", attempt=att, cause="EXCEPTION", exception=exc_rec),
         "receipt_sha256": f"sha{att}"}
        for att in (1, 2)
    ]
    s_p102c = drv.evaluate_r3(inp_102c)
    print(f"P1-02c R3_2x_IN_STEP_exc_det_fail: verdict={s_p102c['verdict']} reasons={s_p102c['reasons']} gates={s_p102c['gates']} "
          f"P_bar_W_ladder={s_p102c['details']['C']['ladders']['P_bar_W']}")

    # P1-03: Negative observer counters & bogus positive_rows_dropped
    rec_nvb = tmod.make_receipt(drv, "R1", vals=vals["R1"], obs_mut=lambda o: o.__setitem__("n_viol_b", -1))
    s_p103a = drv.evaluate_r3(tmod.suite_input(drv, {t: (rec_nvb if t == "R1" else tmod.make_receipt(drv, t, vals=vals[t])) for t in tmod.TAGS}))
    print(f"P1-03a n_viol_b=-1: expected=3B0_R3_TECH_HOLD actual_verdict={s_p103a['verdict']} "
          f"arm_class={s_p103a['arms'][drv.spec_by_tag()['R1']['arm_id']]['class']} "
          f"report_la_b_pass={s_p103a['report_only']['per_arm']['R1']['la']['b']['pass']}")
    r_p103b = tmod.classify(drv, "R1", tmod.make_receipt(drv, "R1", vals=vals["R1"], obs_mut=lambda o: o.__setitem__("memory_errors", -1)))
    print(f"P1-03b memory_errors=-1: expected=TECH_TOOL actual={r_p103b['class']} res={r_p103b['tech_reasons_resource']} tool={r_p103b['tech_reasons_tool']}")
    for dval in (-1, 1):
        def _mut_drp(o, dv=dval):
            o["positive_rows_dropped"] = dv
            o["positive_rows"] = []
            o["per_phase"]["PINCH"]["n_w_blade_positive"] = 999
            o["per_phase"]["PINCH"]["sum_w_blade_positive"] = 1e-5
        r_p103c = tmod.classify(drv, "R1", tmod.make_receipt(drv, "R1", vals=vals["R1"], obs_mut=_mut_drp))
        print(f"P1-03c positive_rows_dropped={dval}_empty_rows_tampered_totals: expected=TECH_TOOL actual={r_p103c['class']} tool={r_p103c['tech_reasons_tool']}")

    # P1-04: Over-broad derived skip & top-level nf_top masking (R3VA-P201 x R3WC-P201)
    orig_pdw = tmod.make_receipt(drv, "R7")["core_result_raw"]["P_dwell"]
    rec_4a = tmod.make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("P_dwell", 999.0),
                               extra_records=[tmod.nf_step("j_bn", "DWELL", 1, 54963)])
    rec_4a["observer"]["loads_observed"]["P_dwell"] = orig_pdw
    r_4a1 = tmod.classify(drv, "R7", rec_4a)
    rec_4a_2 = copy.deepcopy(rec_4a)
    rec_4a_2["attempt"] = 2
    fin_4a = drv.resolve_arm([r_4a1, tmod.classify(drv, "R7", rec_4a_2, tmod.run_record(drv, "R7", attempt=2))])
    print(f"P1-04a dwell_first_half_nan+core_P_dwell=999: expected=TECH_TOOL actual_1={r_4a1['class']} tool={r_4a1['tech_reasons_tool']} "
          f"repeat_2x={fin_4a['class']} fail_gate={fin_4a.get('fail_gate')}")
    for lbl, fn in (("pop_P_bar_W", lambda c: c.pop("P_bar_W")),
                    ("P_bar_W_str", lambda c: c.__setitem__("P_bar_W", "CORRUPT")),
                    ("P_bar_W_bool", lambda c: c.__setitem__("P_bar_W", True))):
        r_4b = tmod.classify(drv, "R7", tmod.make_receipt(drv, "R7", core_mut=fn, extra_records=[tmod.nf_step("j_bn", "PINCH", 2, 2)]))
        print(f"P1-04b pinch_load_nf+{lbl}: expected=TECH_TOOL actual={r_4b['class']} tool={r_4b['tech_reasons_tool']}")

    def _mut_ic(c):
        c["blade_projection_diag"]["PINCH"]["max_jbn"] = float("inf")
        c["P_bar_W"] = c["P_bar_W_half"] = c["P_bar_W_double"] = c["I_pinch"] = float("inf")
        c["dwell_second_half_diag"] = "CORRUPT"
    r_4c = tmod.classify(drv, "R7", tmod.make_receipt(drv, "R7", core_mut=_mut_ic, extra_records=[tmod.nf_step("j_bn", "PINCH", 2, 2, kind="+inf")]))
    print(f"P1-04c nf_top_blade_diag+dwell_second_half_diag=CORRUPT: expected=TECH_TOOL actual={r_4c['class']} tool={r_4c['tech_reasons_tool']}")

    def _mut_adh(c):
        c["adhesion"]["max_E_coh"] = float("nan")
        c["adhesion"]["enabled"] = True
    r_4d = tmod.classify(drv, "R7", tmod.make_receipt(drv, "R7", core_mut=_mut_adh))
    print(f"P1-04d nf_top_adhesion+adhesion_enabled=True: expected=TECH_TOOL actual={r_4d['class']} tool={r_4d['tech_reasons_tool']}")

    def _mut_k(c):
        c["ledger_summary"]["sum_pos_blade"] = float("nan")
        c["ledger_summary"]["sum_pos_subproj"] = float("nan")
    def _mut_dw_obs(o):
        o["sum_pos_blade_observed"] = float("nan")
        o["per_phase"]["DWELL"]["n_w_blade_positive"] = 999
        o["per_phase"]["DWELL"]["sum_w_blade_positive"] = 999.0
    r_4e = tmod.classify(drv, "R7", tmod.make_receipt(drv, "R7", core_mut=_mut_k, rows=[], obs_mut=_mut_dw_obs,
                                                      extra_records=[tmod.nf_step("K_after", "PINCH", 2, 2), tmod.nf_step("w_blade", "PINCH", 2, 2)]))
    print(f"P1-04e pinch_w_nf+tampered_DWELL_per_phase_sum=999: expected=TECH_TOOL actual={r_4e['class']} tool={r_4e['tech_reasons_tool']}")

    # ------------------------------------------------------------------
    # 4. New P2 Counterexamples (P2-01 .. P2-05)
    # ------------------------------------------------------------------
    sec("4. NEW_P2_COUNTEREXAMPLES")
    # P2-01: read_probe / r3_run.sh start accepts 1-worker 2-step probe for 9-worker 32G launch
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        fake = tmod._FakeSlurm(tdp)
        run_dir = tdp / "r3run"
        run_dir.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}
        env["PATH"] = f"{fake.bin}:{env.get('PATH', '')}"
        env["S3R3_RUN_DIR"] = str(run_dir)
        env["S3R3_CODE_DIR"] = str(REPO)
        env["S3R3_PY"] = sys.executable
        subprocess.run(["bash", str(tmod.RUNNER), "check"], env=env, check=True, capture_output=True)
        def _pr(cells, ms):
            return {"cells": cells, "status": "COMPLETE", "steps_done": 2, "elapsed_s": ms * 0.002, "ms_per_step": ms,
                    "I_pinch": 1e-4, "peak_rss_gb": 4.0, "observer_consistent": True,
                    "machine": {"cpu_model": "Synthetic CPU", "os_cpu_count": 8}}
        p9 = drv.prelaunch_rule(_pr(36, drv.C0_PROBE_MS[36]), _pr(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32.0, steps=2)
        p1 = drv.prelaunch_rule(_pr(36, drv.C0_PROBE_MS[36]), _pr(48, drv.C0_PROBE_MS[48]), workers=1, slurm_mem_gb=32.0, steps=2)
        (run_dir / drv.PROBE_NAME).write_text(json.dumps(p1), encoding="utf-8")
        (run_dir / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
        st = subprocess.run(["bash", str(tmod.RUNNER), "start", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed"],
                            env=env, capture_output=True, text=True)
        print(f"P2-01 probe_param_bypass: rule_9w={p9['decision']} rule_1w={p1['decision']} start_9w_rc={st.returncode} sbatch_calls={fake.calls()}")

    # P2-02: make_bundle(partial=False) rejects OOM attempt_1 (no receipt) + OK attempt_2 -> PASS
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td)
        out_d = run_d / "out"
        for tag in tmod.TAGS:
            rec = tmod.make_receipt(drv, tag, vals=vals[tag])
            rr = tmod.run_record(drv, tag)
            if tag == "R9":
                d1 = out_d / rec["arm_id"] / "attempt_1"
                d1.mkdir(parents=True)
                (d1 / drv.RUN_RECORD_NAME).write_text(json.dumps(tmod.run_record(drv, tag, attempt=1, cause="STARTED", job_id="900001")), encoding="utf-8")
                (out_d / drv.ACCOUNTING_NAME).write_text("900001 OUT_OF_MEMORY\n", encoding="utf-8")
                d2 = out_d / rec["arm_id"] / "attempt_2"
                d2.mkdir(parents=True)
                (d2 / drv.RECEIPT_NAME).write_text(json.dumps(tmod.make_receipt(drv, tag, vals=vals[tag], attempt=2)), encoding="utf-8")
                (d2 / drv.RUN_RECORD_NAME).write_text(json.dumps(tmod.run_record(drv, tag, attempt=2)), encoding="utf-8")
            else:
                d1 = out_d / rec["arm_id"] / "attempt_1"
                d1.mkdir(parents=True)
                (d1 / drv.RECEIPT_NAME).write_text(json.dumps(rec), encoding="utf-8")
                (d1 / drv.RUN_RECORD_NAME).write_text(json.dumps(rr), encoding="utf-8")
        summ_oom = drv.make_summary(out_d, wall_s=1.0)
        with contextlib.redirect_stdout(io.StringIO()):
            vo_rc = drv.main(["--verify-out", "--out", str(out_d)])
        b_rc, b_msg = drv.make_bundle(out_dir=out_d, run_dir=run_d, dest=run_d / "b.tgz", partial=False, extra_paths=[], deny_tokens=[])
        print(f"P2-02 oom_recovery_bundle: verdict={summ_oom['verdict']} verify_out_rc={vo_rc} bundle_rc={b_rc} msg={b_msg}")

    # P2-03: verify_summary & make_bundle accept leaked numeric keys on TECH_HOLD summary
    with tempfile.TemporaryDirectory() as td:
        run_d = Path(td)
        out_d = run_d / "out"
        for tag in tmod.TAGS:
            if tag == "R9":
                rec = tmod.make_receipt(drv, tag, vals=vals[tag], core_mut=tmod.early_stop_mut(drv, drv.spec_by_tag()["R9"], "TIME_LIMIT", 70000))
                rr = tmod.run_record(drv, tag, cause="TIME_LIMIT")
            else:
                rec = tmod.make_receipt(drv, tag, vals=vals[tag])
                rr = tmod.run_record(drv, tag)
            d1 = out_d / rec["arm_id"] / "attempt_1"
            d1.mkdir(parents=True)
            (d1 / drv.RECEIPT_NAME).write_text(json.dumps(rec), encoding="utf-8")
            (d1 / drv.RUN_RECORD_NAME).write_text(json.dumps(rr), encoding="utf-8")
        summ_t = drv.make_summary(out_d, wall_s=1.0)
        leaked = dict(summ_t, details={"C": {"P_bar_W": 0.4900950242573405}}, hypothetical_table=[{"id": "S1", "local": True}])
        (out_d / drv.SUMMARY_NAME).write_text(json.dumps(leaked), encoding="utf-8")
        vs_t = drv.verify_summary(leaked, drv.load_out(out_d))
        b_rc2, b_msg2 = drv.make_bundle(out_dir=out_d, run_dir=run_d, dest=run_d / "b2.tgz", partial=False, extra_paths=[], deny_tokens=[])
        print(f"P2-03 tech_summary_extra_keys: verify_summary_pass={vs_t['pass']} bundle_rc={b_rc2} class_in_msg={'verified_complete' in b_msg2}")

    # P2-04: steps_done == 0 early stop -> e_scale_status=NOT_READ -> TECH_TOOL
    rec_tl0 = drv.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 10, dt12, 0.0, -cm.V_B)],
                            y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, limit_s=0.0)
    rr_tl0 = drv.build_run_record(rec_tl0["arm_id"], attempt=1, cause="TIME_LIMIT",
                                  env_key=drv.env_key(rec_tl0["env"]), input_pin=drv.code_pin())
    res_tl0 = drv.classify_attempt(rec_tl0, rr_tl0, None, check_identity=False)
    print(f"P2-04 step0_time_limit: status={rec_tl0['status']} steps={rec_tl0['steps_done']} e_scale_status={rec_tl0['observer']['e_scale_status']} "
          f"expected=TECH_RESOURCE actual={res_tl0['class']} tool={res_tl0['tech_reasons_tool']}")

    # P2-05: resolve_arm & rerun_allowed pin/env edge cases
    a1_e = drv.classify_attempt(None, None, spec_r7)
    a1_e["attempt"] = 1
    a2_ok = tmod.classify(drv, "R7", tmod.make_receipt(drv, "R7", attempt=2), tmod.run_record(drv, "R7", attempt=2))
    c_7a = drv.resolve_arm([a1_e, a2_ok])["class"]
    c_7b = drv.resolve_arm([
        {"class": drv.CLASS_FAIL, "attempt": 1, "input_pin": "OLD_PIN", "env_key": {"k": "A"}, "fail_gate": "L", "receipt_sha256": "s1"},
        {"class": drv.CLASS_OK, "attempt": 2, "input_pin": "NEW_PIN", "env_key": {"k": "A"}, "receipt_sha256": "s2"},
    ])["class"]
    c_7d = drv.resolve_arm([
        {"class": drv.CLASS_TECH_ARM, "attempt": 1, "input_pin": "P", "env_key": None, "identity": {"x": 1}, "fail_gate": "L", "receipt_sha256": "s1"},
        {"class": drv.CLASS_TECH_ARM, "attempt": 2, "input_pin": "P", "env_key": None, "identity": {"x": 1}, "fail_gate": "L", "receipt_sha256": "s2"},
    ])["class"]
    rec_t1 = tmod.make_receipt(drv, "R7", attempt=1)
    rec_t1["input_pin"] = "OLD_PIN"
    rec_t1["registration"] = "old_reg"
    rr_t1 = tmod.run_record(drv, "R7", attempt=1, pin="OLD_PIN")
    rec_tl2 = tmod.make_receipt(drv, "R7", attempt=2, core_mut=tmod.early_stop_mut(drv, spec_r7, "TIME_LIMIT", 70000))
    rr_tl2 = tmod.run_record(drv, "R7", attempt=2, cause="TIME_LIMIT")
    ra_7c = drv.rerun_allowed({spec_r7["arm_id"]: [
        {"attempt": 1, "receipt": rec_t1, "run_record": rr_t1, "receipt_sha256": "h1"},
        {"attempt": 2, "receipt": rec_tl2, "run_record": rr_tl2, "receipt_sha256": "h2"},
    ]}, spec_r7["arm_id"])
    print(f"P2-05 resolve_rerun_edges: empty_att1+ok_att2={c_7a} old_fail+new_ok={c_7b} env_none_2x={c_7d} next_att_after_pin_fix={ra_7c['next_attempt']}")

    # ------------------------------------------------------------------
    # 5. Custom mutations outside the 49-mutation list (Q6) - targeted suite check
    # ------------------------------------------------------------------
    sec("5. CUSTOM_MUTATIONS_OUTSIDE_49_TARGETED")
    custom_muts = [
        ("N01", "scripts/coating_mpm_stage3b0_r3.py",
         "S10_GA_FRAC = 0.05 / 1.5", "S10_GA_FRAC = 0.0333",
         ("test_32_gc1_overlay_null_and_reason_outputs", "test_33_s202_cells_reproduce_section_5_0_and_hypothetical_table")),
        ("N02", "scripts/coating_mpm_stage3b0_r3.py",
         '            if rp.get("tech_class") == CLASS_TECH_TOOL:\n                per_arm[aid]["class"] = CLASS_TECH_TOOL',
         '            if False and rp.get("tech_class") == CLASS_TECH_TOOL:\n                per_arm[aid]["class"] = CLASS_TECH_TOOL',
         ("test_37_replay_keys_and_record_only", "test_34_priority_tech_output_and_no_leak")),
        ("N03", "scripts/coating_mpm_stage3b0_r3.py",
         '            neg_ok = bool(na == 0 and ns + ne == 7 and _fin(bth.get("eps")) == 0.0\n                          and all(_fin(x) == 0.0 for x in tail))',
         '            neg_ok = True',
         ("test_19_all_exited_expected_calls_and_neg", "test_33_s202_cells_reproduce_section_5_0_and_hypothetical_table",
          "test_34_priority_tech_output_and_no_leak")),
        ("N04", "scripts/coating_mpm_stage3b0_r3.py",
         '            elif npin < 1:\n                fail.append("NONZERO_PINCH:n_pinched_dwell_end")',
         '            elif False and npin < 1:\n                fail.append("NONZERO_PINCH:n_pinched_dwell_end")',
         ("test_33_s202_cells_reproduce_section_5_0_and_hypothetical_table", "test_34_priority_tech_output_and_no_leak")),
        ("N05", "scripts/coating_mpm_stage3b0_r3.py",
         '            if _is_num(ip) and float(ip) < 0.0:\n                fail.append("NONZERO_PINCH:I_pinch_negative")',
         '            if False and _is_num(ip) and float(ip) < 0.0:\n                fail.append("NONZERO_PINCH:I_pinch_negative")',
         ("test_30_pinch_nan_loads_are_derived_not_fail_or_tool", "test_33_s202_cells_reproduce_section_5_0_and_hypothetical_table")),
        ("N06", "scripts/coating_mpm_stage3b0_r3.py",
         '            elif cls == _FAIL_L_IF_FINITE:\n                if all(_fin(core.get(f)) is not None for f in fields if f in core):\n                    fail.append(f"R2:{_norm_code(e)}")\n                    fail_gates.append("L")\n                    l_ok = False',
         '            elif cls == _FAIL_L_IF_FINITE:\n                if all(_fin(core.get(f)) is not None for f in fields if f in core):\n                    pass',
         ("test_15_bool_flags_false_versus_type_errors", "test_16_nan_inf_neginf_normal_null_and_missing_are_separated",
          "test_34_priority_tech_output_and_no_leak")),
        ("N07", "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh",
         '    verify_code_pins || { echo "STOP code pins"; return 2; }\n    local sb="$RUN/r3_rerun_${arm}.sbatch"',
         '    true || { echo "STOP code pins"; return 2; }\n    local sb="$RUN/r3_rerun_${arm}.sbatch"',
         ("test_41_block_sync_md5_and_pins", "test_47_rerun_single_arm_guarded_by_evaluator")),
    ]
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td) / "tree"
        rm._copy_tree(dest)
        for mid, rel, old, new, tests in custom_muts:
            tgt = dest / rel
            orig = tgt.read_text(encoding="utf-8")
            assert orig.count(old) == 1, mid
            tgt.write_text(orig.replace(old, new, 1), encoding="utf-8")
            rm._clear_pyc(dest)
            mrc = rm._maker(dest)
            rc_t, _sec, _tail = rm._run_tests(dest, tests, timeout=120.0)
            print(f"CUSTOM_MUT {mid}: maker_rc={mrc} tests_rc={rc_t} result={'SURVIVED' if rc_t == 0 else 'KILLED'}")
            tgt.write_text(orig, encoding="utf-8")
            rm._clear_pyc(dest)
            rm._maker(dest)

    # ------------------------------------------------------------------
    # 6. Runner sacct -P (SELF-241) & S10 boundary sanity checks
    # ------------------------------------------------------------------
    sec("6. SACCT_P_AND_S10_BOUNDARY")
    s10_exact = drv.eval_ladder(1.10332, 1.03332, 1.0, r_min=1.677, ga_frac=drv.S10_GA_FRAC)
    s10_trunc = drv.eval_ladder(1.10332, 1.03332, 1.0, r_min=1.677, ga_frac=0.0333)
    print(f"S10_boundary(1.10332,1.03332,1.0): exact_0.05/1.5_pass={s10_exact['pass']} trunc_0.0333_pass={s10_trunc['pass']}")
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        fake = tmod._FakeSlurm(tdp)
        run_dir = tdp / "r3run"
        run_dir.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}
        env["PATH"] = f"{fake.bin}:{env.get('PATH', '')}"
        env["S3R3_RUN_DIR"] = str(run_dir)
        env["S3R3_CODE_DIR"] = str(REPO)
        env["S3R3_PY"] = sys.executable
        subprocess.run(["bash", str(tmod.RUNNER), "check"], env=env, check=True, capture_output=True)
        (run_dir / "jobid.txt").write_text("999123\n", encoding="utf-8")
        fake.set("jrc", "1")
        fake.set("jerr", "slurm_load_jobs error: Invalid job id specified")
        for s_line in ("CANCELLED by 1001|", "OUT_OF_MEMORY|", "NODE_FAIL|"):
            fake.set("sacct", s_line)
            st = subprocess.run(["bash", str(tmod.RUNNER), "status"], env=env, capture_output=True, text=True)
            acc_txt = (run_dir / "out" / "job_accounting.txt").read_text(encoding="utf-8").strip()
            sline = [ln for ln in st.stdout.splitlines() if ln.startswith("STATUS")][0]
            print(f"sacct_P raw={s_line!r} accounting={acc_txt!r} state_ok={'LEFT_QUEUE_ACCOUNTING_' + acc_txt.split()[1] in sline}")

    print("\nALL_CHECKS_COMPLETED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
