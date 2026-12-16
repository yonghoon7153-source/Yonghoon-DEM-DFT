#!/usr/bin/env python3
"""Mutation check for the coating Stage 3B-0 r3 tool (DEVELOPMENT_DATA_ONLY; tests only, no registered runs).

Each mutation removes or weakens one new check in a scratch copy of the files the r3 tests need, then runs the tests
that are meant to catch it.  killed = those tests fail; survived = they still pass (reported as found, never hidden).

    python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <empty scratch folder>
    python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <folder> --only M01,M02

The repository itself is never modified: the scratch copy is made first, every mutation is applied to the copy and
restored byte for byte afterwards (the runner and block too, since the block maker refreshes them).  After a driver or
runner mutation the copy's block maker is re-run so the runner pins match the mutated driver - then the runner tests
fail only for the mutated logic, not for a stale pin.  Results are printed as JSON with repository-relative paths only.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DRV = "scripts/coating_mpm_stage3b0_r3.py"
RUN = "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh"
BLK = "docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt"
MK = "scripts/make_coating_stage3b0_r3_block.py"
TEST_MOD = "scripts.test_coating_mpm_stage3b0_r3"
TEST_REL = "scripts/test_coating_mpm_stage3b0_r3.py"

COPY_TREES = (
    "scripts",
    "docs/reviews/coating_stage3b0_c0_diag_20261215",
    "docs/reviews/coating_stage3b0_r2_run_20261213",
    "docs/reviews/coating_stage3b0_r3_run_20261216",
    "docs/reviews/suyoung_next_registrations_20261125/driver",
    "docs/reviews/suyoung_floor_contact_20261123",
    "docs/reviews/suyoung_u6a_gates_20261123",
    "docs/reviews/suyoung_u6b_setting2_20261123",
    "docs/data/coating_stage3b0_20261213",
    "docs/data/coating_stage3b0_c0_diag_20261215",
    "docs/data/coating_stage3b0_r2_20261214",
)
COPY_FILES = ("docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",)

# (id, file, old, new, tests, what is removed or weakened)
MUTATIONS: list[tuple[str, str, str, str, tuple[str, ...], str]] = [
    ("M01", DRV, '        if s4.hex() != vals["sum_pos_subproj"].hex():', "        if False:",
     ("test_07_la_a_sum_partials_and_order",), "L-A (a): stored sum = four partials bit check off"),
    ("M02", DRV, '        s4 = ((vals["sum_pos_se_se"] + vals["sum_pos_st1"]) + vals["sum_pos_blade"]) + vals["sum_pos_st2"]',
     '        s4 = vals["sum_pos_se_se"] + (vals["sum_pos_st1"] + (vals["sum_pos_blade"] + vals["sum_pos_st2"]))',
     ("test_07_la_a_sum_partials_and_order",), "L-A (a): kernel association order replaced"),
    ("M03", DRV, '        limit = LA_A_REL * max(vals["max_w_b"], SEVEN_U_REF)', '        limit = LA_A_REL * vals["max_w_b"]',
     ("test_07_la_a_sum_partials_and_order", "test_10_se_se_subprojection_injection_fails_a_only"),
     "L-A (a): 7 U_REF floor of e_ref dropped"),
    ("M04", DRV, '            tool.append(f"LA_A_PARTIAL_NEGATIVE:{k}")', "            pass",
     ("test_07_la_a_sum_partials_and_order",), "L-A (a): negative partial accepted"),
    ("M05", DRV, '            arm.append(f"LA_A_NONFINITE:{k}")', '            tool.append(f"LA_A_NONFINITE:{k}")',
     ("test_07_la_a_sum_partials_and_order", "test_18_one_step_w_blade_nan_is_tech_arm_not_tool"),
     "L-A (a): non-finite partial sent to TECH-tool"),
    ("M06", DRV, "    return max(w, 0.0) > LA_B_REL * max(abs(float(w_b)), float(e_scale))",
     "    return (max(w, 0.0) / max(abs(float(w_b)), float(e_scale))) > LA_B_REL",
     ("test_05_la_b_quantization_measured_increment", "test_06_la_b_judged_by_direct_comparison_not_ratio"),
     "L-A (b): judged by the ratio instead of the in-call direct comparison"),
    ("M07", DRV, "            if la_b_violation(w, w_b, self.e_scale):", "            if False:",
     ("test_05_la_b_quantization_measured_increment", "test_08_la_injection_seen_identically_and_judged_by_measurement"),
     "observer: (b) violation counter off"),
    ("M08", DRV, '        if j_bn > 0.0:\n            st["n_jbn_positive"] += 1', '        if not (j_bn <= 0.0):\n            st["n_jbn_positive"] += 1',
     ("test_30_pinch_nan_loads_are_derived_not_fail_or_tool",), "observer: NaN normal impulse counted as positive"),
    ("M09", DRV, "        except MemoryError:\n            self.memory_errors += 1\n            return None",
     "        except MemoryError:\n            self.internal_errors += 1\n            return None",
     ("test_27_extra_call_memory_error_is_resource_arithmetic_is_tool",), "observer: extra-call MemoryError counted as internal error"),
    ("M10", DRV, "        self.extra_calls += 1", "        self.extra_calls += 2",
     ("test_12_full_crosscheck_on_four_phase_contact_smoke",), "observer: extra observation calls miscounted"),
    ("M11", DRV, "            if rec.depth == 0:", "            if rec.depth >= 0:",
     ("test_31_sanitize_records_at_depth_zero_only",), "sanitize recorder: records at every recursion depth"),
    ("M12", DRV, '    cc["calls_match_expected"] = bool(exp["s_last"] is not None',
     '    cc["calls_match_expected"] = True or bool(exp["s_last"] is not None',
     ("test_13_each_crosscheck_tamper_is_tech_tool", "test_19_all_exited_expected_calls_and_neg"),
     "cross check: projection call count always true"),
    ("M13", DRV, "        if w2.hex() != float(wv).hex():", "        if False:",
     ("test_14_swaps_aggregates_versus_row_checks",), "row check: w_blade recomputation off"),
    ("M14", DRV, "        if s is None or s <= prev:", "        if s is None:",
     ("test_14_swaps_aggregates_versus_row_checks",), "row check: step order off"),
    ("M15", DRV, '            if q in nf_top or (pinch_load_nf and q in ("P_bar_W", "P_bar_W_half", "P_bar_W_double")) \\',
     '            if q in nf_top or (False and q in ("P_bar_W", "P_bar_W_half", "P_bar_W_double")) \\',
     ("test_30_pinch_nan_loads_are_derived_not_fail_or_tool",), "first separation: PINCH-load NaN P_bar_W read as a finite nonzero-pinch FAIL"),
    ("M16", DRV, '    elif status == "TIME_LIMIT":\n        resource.append("TIME_LIMIT")', '    elif status == "TIME_LIMIT":\n        tool.append("TIME_LIMIT")',
     ("test_20_early_stops_first_separation", "test_34_priority_tech_output_and_no_leak"), "TIME_LIMIT sent to TECH-tool"),
    ("M17", DRV, '    if t in ("MemoryError", "TerminationSignal", "KeyboardInterrupt") or wc.get("type") == "MemoryError":',
     '    if t in ("TerminationSignal", "KeyboardInterrupt"):',
     ("test_21_exception_attribution_table", "test_29_lock_check_wrapped_cause_is_kept"), "exception: MemoryError not TECH-resource"),
    ("M18", DRV, '        if timing == "POST_LOOP" and ex.get("derived_from_nonfinite") is True:\n            return CLASS_TECH_ARM',
     '        if timing == "POST_LOOP" and ex.get("derived_from_nonfinite") is True:\n            return CLASS_TECH_TOOL',
     ("test_23_r2_postloop_branches_are_tech_arm_and_repeat_is_fail",), "exception: post-loop error derived from a non-finite value sent to TECH-tool"),
    ("M19", DRV, '    rec["derived_from_nonfinite"] = derived', '    rec["derived_from_nonfinite"] = False',
     ("test_23_r2_postloop_branches_are_tech_arm_and_repeat_is_fail",), "exception: derived-from-non-finite flag never set"),
    ("M20", DRV, '                rec.cause = {"type": type(exc).__name__, **_first_repo_frame(exc.__traceback__),',
     '                rec.cause = None and {"type": type(exc).__name__, **_first_repo_frame(exc.__traceback__),',
     ("test_29_lock_check_wrapped_cause_is_kept",), "lock-check recorder drops the original exception"),
    ("M21", DRV, '    if same:\n        gate = a1.get("fail_gate") or identity_gate(a1.get("identity"))',
     '    if False:\n        gate = a1.get("fail_gate") or identity_gate(a1.get("identity"))',
     ("test_11_one_step_nan_is_tech_arm_and_repeat_is_fail", "test_17_repeat_same_bits_is_fail_otherwise_second_judged"),
     "attempt rule: same TECH-arm bits twice no longer FAIL"),
    ("M22", DRV, "    if len(group) > 2:", "    if len(group) > 3:",
     ("test_22_attempt_limit_and_environment_change",), "attempt rule: third run accepted"),
    ("M23", DRV, "    allowed = bool(counts and worst <= 1)", "    allowed = bool(counts and worst <= 2)",
     ("test_22_attempt_limit_and_environment_change",), "environment change not counted in the same pin"),
    ("M24", DRV, "    r_used = math.inf if (rv is None and ordk) else rv", "    r_used = rv",
     ("test_32_gc1_overlay_null_and_reason_outputs",), "GC-1 overlay: R null with ord_ok not read as infinity"),
    ("M25", DRV, '    if not (math.isfinite(float(base)) and math.isfinite(float(fine))):\n        return {"computable": False, "pass": None, "reason": "NONFINITE", "tech_class": CLASS_TECH_ARM}\n    o = r2._rel_pair_strict',
     "    o = r2._rel_pair_strict",
     ("test_32_gc1_overlay_null_and_reason_outputs",), "time pair: non-finite check before the frozen function removed"),
    ("M26", DRV, '    if not all(math.isfinite(float(v)) for v in vals):\n        return {"computable": False, "pass": None, "reason": "NONFINITE", "tech_class": CLASS_TECH_ARM}\n    g = r2.',
     "    g = r2.",
     ("test_32_gc1_overlay_null_and_reason_outputs",), "GC-1 ladder: non-finite check before the frozen function removed"),
    ("M27", DRV, "    if extra or any(is_tech(f.get(\"class\")) for f in per_arm.values()):", "    if extra:",
     ("test_34_priority_tech_output_and_no_leak",), "priority: TECH no longer beats HOLD / PASS"),
    ("M28", DRV, "    if p.exists():\n        p.unlink()\n    ev = evaluate_r3(", "    ev = evaluate_r3(",
     ("test_35_summary_is_overwritten_atomically",), "summary: stale summary not removed before evaluation"),
    ("M29", DRV, "            if not (g == w or abs(g - w) <= 1e-12 * max(abs(g), abs(w))):",
     "            if not (g == w or abs(g - w) <= 1e-12 * max(1.0, abs(w))):",
     ("test_04_s404_record_strict_reproduction",), "geometry: strict relative compare relaxed to max(1, |ref|)"),
    ("M30", DRV, "    time_ok = all(h * PRELAUNCH_SAFETY <= ARM_SELF_STOP_H for h in pred.values())",
     "    time_ok = all(h <= ARM_SELF_STOP_H for h in pred.values())",
     ("test_40_prelaunch_rule_formula_only",), "pre-launch: 1.5 safety dropped"),
    ("M31", DRV, '        base = max(C0_ARM_MS[t] for t in PROBE_ARM_MAP[sp["tag"]])',
     '        base = min(C0_ARM_MS[t] for t in PROBE_ARM_MAP[sp["tag"]])',
     ("test_40_prelaunch_rule_formula_only",), "pre-launch: smaller of two C-0 arms used"),
    ("M32", DRV, "    mem_ok = bool(rss_total <= MEM_FRACTION * float(slurm_mem_gb))", "    mem_ok = True",
     ("test_40_prelaunch_rule_formula_only",), "pre-launch: memory rule dropped"),
    ("M33", DRV, '        errs.append(f"{tag}:machine_key_missing")', "        pass",
     ("test_40_prelaunch_rule_formula_only",), "pre-launch: probe without a machine key accepted"),
    ("M34", DRV, '        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=NEUTRAL_MTIME, compresslevel=9) as gz:',
     '        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, compresslevel=9) as gz:',
     ("test_42_code_tgz_complete_neutral_and_reproducible",), "bundle: gzip header time not fixed (SELF-239)"),
    ("M35", DRV, '        if not hy["pass"]:\n            cats = ",".join(', '        if False:\n            cats = ",".join(',
     ("test_46_bundle_full_partial_reproducible",), "bundle: hygiene scan result ignored"),
    ("M36", DRV, "            s_last = max(int(s) for s in steps if s is not None)", "            s_last = s_last",
     ("test_19_all_exited_expected_calls_and_neg",), "expected calls: all-exited last exit step ignored"),
    ("M37", DRV, '    return CLASS_TECH_TOOL if (mode == "TECH_CHECK" and cmp.get("mismatches")) else None', "    return None",
     ("test_37_replay_keys_and_record_only",), "replay: equal complete keys with a mismatch no longer TECH-tool"),
    ("M38", DRV, '    if receipt.get("smoke_test") is not False:\n        tool.append("SMOKE_RECEIPT")',
     '    if False:\n        tool.append("SMOKE_RECEIPT")',
     ("test_36_input_rejection",), "input rejection: smoke receipt accepted"),
    ("M39", DRV, '    if receipt.get("registration") != REGISTRATION:\n        tool.append("REGISTRATION")',
     '    if False:\n        tool.append("REGISTRATION")',
     ("test_36_input_rejection",), "input rejection: registration name check off (other layers may still catch)"),
    ("M40", DRV, '                    tool.append("KE_FLAG_FALSE_FINITE_OPERANDS")', "                    pass",
     ("test_24_ke_flag_operands_decide_arm_versus_tool", "test_23_r2_postloop_branches_are_tech_arm_and_repeat_is_fail"),
     "KE flag False with finite operands not TECH-tool"),
    ("R01", RUN, '    if [ -n "$acc" ]; then', "    if false; then",
     ("test_44_status_self_241_and_no_gate_values",), "runner status: accounting branch off (SELF-241)"),
    ("R02", RUN, '    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ] || [ "$seal_flag" -ne 1 ]; then',
     '    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ]; then',
     ("test_43_runner_marker_generic_env_and_start_guards",), "runner start: r2 HOLD seal flag not required"),
    ("R03", RUN, '    if [ -f "$RUN/r3_probe.json" ]; then', "    if false; then",
     ("test_45_probe_tiny_real_and_once_per_folder",), "runner probe: once-per-folder guard off"),
    ("R04", RUN, '    if [ -f "$RUN/rerun_${arm}.jobid" ]; then', "    if false; then",
     ("test_47_rerun_single_arm_guarded_by_evaluator",), "runner rerun: once-per-arm guard off"),
    ("R05", RUN, 'RUN="${S3R3_RUN_DIR:-$HOME/coating_r3_20261216}"', 'RUN="${S3R3_RUN_DIR:-${RUN_DIR:-$HOME/coating_r3_20261216}}"',
     ("test_41_block_sync_md5_and_pins",), "runner reads the generic RUN_DIR (maker lint must refuse)"),
    ("R06", RUN, '        echo "STATUS marker=${st} run_dir=${RUN} - not an r3 folder"\n        return 2',
     '        echo "STATUS marker=${st} run_dir=${RUN} - not an r3 folder"\n        :',
     ("test_43_runner_marker_generic_env_and_start_guards",), "runner status: unmarked folder not refused"),
    ("R07", RUN, '    if [ "$mk" = "$dec" ]; then', "    if true; then",
     ("test_43_runner_marker_generic_env_and_start_guards",), "runner start: probe marker not compared with the reproduced decision"),
    ("R08", RUN, '    if [ -f "$RUN/jobid.txt" ]; then\n        echo "STOP a job id is already recorded',
     '    if false; then\n        echo "STOP a job id is already recorded',
     ("test_43_runner_marker_generic_env_and_start_guards",), "runner start: one launch per folder off"),
    ("R09", RUN, 'acc="$(sacct -n -X -P -j "$jid" -o State', 'acc="$(sacct -n -X -j "$jid" -o State',
     ("test_44_status_self_241_and_no_gate_values",), "runner status: accounting state read from the cut (non-parsable) column"),
]


def _copy_tree(dest: Path) -> None:
    for rel in COPY_TREES:
        shutil.copytree(ROOT / rel, dest / rel, symlinks=False, ignore=shutil.ignore_patterns("__pycache__"))
    for rel in COPY_FILES:
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dest / rel)


def _env() -> dict[str, str]:
    e = dict(os.environ)
    e["PYTHONDONTWRITEBYTECODE"] = "1"
    e["S3R3_SKIP_HEAVY"] = "1"
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        e.pop(k, None)
    return e


def _clear_pyc(dest: Path) -> None:
    for p in (dest / "scripts").glob("__pycache__/coating_mpm_stage3b0_r3*"):
        p.unlink()
    for p in (dest / "scripts").glob("__pycache__/make_coating_stage3b0_r3_block*"):
        p.unlink()


def _test_ids(dest: Path, names: tuple[str, ...]) -> list[str]:
    """Short test names -> module.Class.test (read from the test file in the copy; an unknown name is an error)."""
    tree = ast.parse((dest / TEST_REL).read_text(encoding="utf-8"))
    where = {fn.name: cls.name for cls in tree.body if isinstance(cls, ast.ClassDef)
             for fn in cls.body if isinstance(fn, ast.FunctionDef)}
    missing = [n for n in names if n not in where]
    if missing:
        raise SystemExit(f"STOP unknown test names: {missing}")
    return [f"{TEST_MOD}.{where[n]}.{n}" for n in names]


def _run_tests(dest: Path, tests: tuple[str, ...], timeout: float) -> tuple[int, float, str]:
    t0 = time.perf_counter()
    ids = _test_ids(dest, tests)
    try:
        p = subprocess.run([sys.executable, "-m", "unittest", "-q", *ids], cwd=str(dest), env=_env(), capture_output=True,
                           text=True, timeout=timeout)
        rc, out = p.returncode, (p.stdout + p.stderr)
    except subprocess.TimeoutExpired:
        rc, out = 124, "TIMEOUT"
    tail = [ln for ln in out.splitlines() if ln.startswith(("FAIL:", "ERROR:", "Ran ", "OK", "FAILED"))]
    return rc, time.perf_counter() - t0, " | ".join(tail)[:600].replace(str(dest), "<tree>")


def _maker(dest: Path) -> int:
    p = subprocess.run([sys.executable, MK], cwd=str(dest), env=_env(), capture_output=True, text=True, timeout=600)
    return p.returncode


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="r3 tool mutation check (scratch copy only)")
    ap.add_argument("--dest", type=Path, required=True, help="empty scratch folder for the copy")
    ap.add_argument("--only", type=str, default="", help="comma-separated mutation ids")
    ap.add_argument("--timeout", type=float, default=1800.0)
    a = ap.parse_args(argv)
    dest = a.dest.resolve()
    if dest.exists() and any(dest.iterdir()):
        print("STOP --dest must be empty or absent")
        return 2
    if ROOT.resolve() in (dest, *dest.parents):
        print("STOP --dest must be outside the repository")
        return 2
    dest.mkdir(parents=True, exist_ok=True)
    _copy_tree(dest)
    want = {x.strip() for x in a.only.split(",") if x.strip()}
    muts = [m for m in MUTATIONS if not want or m[0] in want]
    all_tests = tuple(sorted({t for m in muts for t in m[4]}))
    rc0, s0, tail0 = _run_tests(dest, all_tests, a.timeout)
    print(json.dumps({"baseline": {"tests": len(all_tests), "rc": rc0, "seconds": round(s0, 1), "tail": tail0}}), flush=True)
    if rc0 != 0:
        print("STOP baseline tests fail in the scratch copy")
        return 2
    saved = {rel: (dest / rel).read_bytes() for rel in (DRV, RUN, BLK)}
    results = []
    for mid, rel, old, new, tests, what in muts:
        p = dest / rel
        src = p.read_text(encoding="utf-8")
        n = src.count(old)
        if n != 1:
            results.append({"id": mid, "file": rel, "what": what, "result": f"NOT_APPLIED_COUNT_{n}"})
            print(json.dumps(results[-1], ensure_ascii=False), flush=True)
            continue
        p.write_text(src.replace(old, new), encoding="utf-8")
        _clear_pyc(dest)
        mk_rc = _maker(dest) if rel in (DRV, RUN) else None
        rc, secs, tail = _run_tests(dest, tests, a.timeout)
        for r, raw in saved.items():
            (dest / r).write_bytes(raw)
        _clear_pyc(dest)
        res = {"id": mid, "file": rel, "what": what, "tests": list(tests),
               "maker_rc": mk_rc, "tests_rc": rc, "result": "KILLED" if rc != 0 else "SURVIVED", "seconds": round(secs, 1),
               "tail": tail}
        results.append(res)
        print(json.dumps(res, ensure_ascii=False), flush=True)
    for r, raw in saved.items():
        if (dest / r).read_bytes() != raw:
            print("STOP restore check failed")
            return 2
    killed = sum(1 for r in results if r["result"] == "KILLED")
    print(json.dumps({"summary": {"mutations": len(results), "killed": killed,
                                  "survived": [r["id"] for r in results if r["result"] == "SURVIVED"],
                                  "not_applied": [r["id"] for r in results if r["result"].startswith("NOT_APPLIED")]}}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
