#!/usr/bin/env python3
"""Mutation check for the coating Stage 3B-0 r3 tool (DEVELOPMENT_DATA_ONLY; tests only, no registered runs).

Each mutation removes or weakens one new check in a scratch copy of the files the r3 tests need, then runs the tests
that are meant to catch it.  killed = those tests fail; survived = they still pass (reported as found, never hidden).

    python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <empty scratch folder>
    python3 docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py --dest <folder> --only M01,M02

The repository itself is never modified: the scratch copy is made first, every mutation is applied to the copy and
restored byte for byte afterwards (the runner and block too, since the block maker refreshes them).  After a driver,
runner or block-maker mutation the copy's block maker is re-run so the runner pins match the mutated driver - then the
runner tests fail only for the mutated logic, not for a stale pin.  Results are printed as JSON with repository-relative
paths only.  Round 4 (tool v2): a mutation may hold several replacements in one file (old / new = tuples), and the
block maker itself can be mutated (restored like the driver).  Round 6 (tool v2.1, 12-17 pre-attack R3PA-P101 / P201 /
P202 / P301 / P303 / P306 + the bounded on_step lost-row exemption): Y01-Y37 = one or more mutations per v2.1 guard.
The older lists keep their v2 text (V03 applies again as written: the final v2.1 call has that line again).
In the first full round-6 run V04 and V21 survived because a v2.1 check caught the same synthetic input first (an
observer I_pinch that the observer could not give; a lone-environment arm that is also a rerun in another
environment) - test_53 and test_59 then gained one input each that only the older check can see (tests only, tool
unchanged).  Round 7 (tool v2.2, 12-17 recheck of v2.1: N1 record chain / sums / leaves · N2 environment change
after a tool fix · N4 string-end anchors · N5 observer ints · N6 env notes in the summary): Z01-Z46.  Writing the list
showed three guards no test input reached (Z12 the KE frame-read error counted as located · Z29 the guidance on the
--rerun-check line · Z39 a bool position); test_80 · test_83 · test_85 gained one input each before the run (tests only,
tool unchanged).  Round 8 (tool v2.3, 12-17 recheck of v2.2: R3R2-P201 signal-cut last call · R3R2-P202 per-disk return
leaves · R3R2-P301 the recheck's three test gaps M14 / M15 / M17 = U30-U32): U01-U32.  Writing the list showed two
guards no test input reached (U14 the cut-maximum set read only under a signal · U28 a component of an unseparated
disk's separation_com_v); test_89 · test_92 gained one input each before the run (tests only, tool unchanged).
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

# ---------------------------------------------------------------------------
# Round 4 (tool v2, COAT3B0R3-TOOL-RECHECK-1216): the old 49 above adapted to the v2 text where the code moved
# (M09 · M19 · M21 · M23 · R01 · R04 · R09 replaced below), Codex's S9 mutant, agy N01-N07, and one or more
# mutations per R3T item (V..) and per v2 surface check (W..).  A tuple old / new = several replacements in one file.
# No listed test integrates the s404 seed; the --run guards are seen through stand-in-core tests only.
# ---------------------------------------------------------------------------
_V2_REPLACED = {
    "M09": (DRV, "        except MemoryError:\n            self.memory_errors += 1\n            self._extra_failed(which, step, \"MemoryError\")\n            return None",
            "        except MemoryError:\n            self.internal_errors += 1\n            self._extra_failed(which, step, \"MemoryError\")\n            return None"),
    "M19": (DRV, '    rec["derived_from_nonfinite"] = postloop_derived(', '    rec["derived_from_nonfinite"] = False and postloop_derived('),
    "M21": (DRV, "            if _jdump(k1) == _jdump(k2):\n                gate = a1.get(\"fail_gate\") or identity_gate(a1.get(\"identity\"))",
            "            if False:\n                gate = a1.get(\"fail_gate\") or identity_gate(a1.get(\"identity\"))"),
    "M23": (DRV, "    allowed = bool(counts and worst <= 1 and not missing)", "    allowed = bool(counts and worst <= 2 and not missing)"),
    "R01": (RUN, '    if [ -n "$acc" ] && known_state "$acc"; then', "    if false; then"),
    "R04": (RUN, '    if [ -f "$RUN/rerun_${arm}_attempt_${att}.jobid" ]; then', "    if false; then"),
    "R09": (RUN, '        sacct -n -X -P -j "$jid" -o State > "$RUN/.s3r3_sacct_out" 2>/dev/null',
            '        sacct -n -X -j "$jid" -o State > "$RUN/.s3r3_sacct_out" 2>/dev/null'),
}
MUTATIONS = [(mid, *_V2_REPLACED[mid], tests, what) if mid in _V2_REPLACED else (mid, rel, old, new, tests, what)
             for mid, rel, old, new, tests, what in MUTATIONS]

T53, T54, T55, T56 = ("test_53_derived_exemption_scoped_to_window_phase_and_path",), ("test_54_counters_and_row_cap_range_checked",), \
    ("test_55_observer_frame_and_extra_call_errors",), ("test_56_postloop_cause_matches_failing_disk",)
T57, T58, T59 = ("test_57_run_record_checked_with_and_without_receipt",), ("test_58_repeat_fail_needs_complete_evidence",), \
    ("test_59_attempt_pin_env_sequence_suite_level",)
T60, T61, T62 = ("test_60_start_binds_probe_to_current_launch",), ("test_61_accounting_failure_not_recorded",), \
    ("test_62_bundle_roundtrip_keeps_class_and_exposure",)
T64, T65, T66, T67, T68 = ("test_64_missing_required_keys_are_tech_tool",), ("test_65_early_exit_and_det_fail_gate_report",), \
    ("test_66_locked_core_list_independent",), ("test_67_deploy_return_repo_roundtrip",), ("test_68_gate_fail_paths_and_s9_pairs",)
T69, T70 = ("test_69_environment_change_runner_and_plan",), ("test_70_record_forms_pins_and_cli_guards",)
T71, T72, T73, T74 = ("test_71_step_record_bound_to_phase_table_and_calls",), \
    ("test_72_return_and_observer_records_point_at_stored_nulls",), ("test_73_record_defect_twice_is_tech_hold_not_gate_fail",), \
    ("test_74_on_step_memory_error_is_resource_with_its_place",)
T75, T76, T77, T78 = ("test_75_rerun_in_another_software_environment",), ("test_76_patterns_refuse_a_trailing_line_break",), \
    ("test_77_row_integer_fields_are_native_ints",), ("test_78_run_refuses_a_repeated_arm_id_before_any_work",)

MUTATIONS += [
    # Codex (T202) S9 mutant and agy P2-06 N01-N07, on the v2 text
    ("S9", DRV, 'elif not p["pass"]:\n                ok = False', 'elif not p["pass"] and seed != 202:\n                ok = False', T68,
     "S9: the s202 pair dropped from the seed-contrast AND (Codex mutant.py)"),
    ("N01", DRV, "S10_GA_FRAC = 0.05 / 1.5", "S10_GA_FRAC = 0.0333", T68, "S10 ga 0.05/1.5 truncated to 0.0333"),
    ("N02", DRV, '            if rp.get("tech_class") == CLASS_TECH_TOOL:\n                per_arm[aid]["class"] = CLASS_TECH_TOOL',
     '            if False and rp.get("tech_class") == CLASS_TECH_TOOL:\n                per_arm[aid]["class"] = CLASS_TECH_TOOL', T68,
     "replay TECH_CHECK mismatch no longer promotes the arm inside the suite"),
    ("N03", DRV, '            neg_ok = bool(na == 0 and ns + ne == 7 and _fin(bth.get("eps")) == 0.0\n                          and all(_fin(x) == 0.0 for x in tail))',
     "            neg_ok = True", T68, "NEG condition fixed to true"),
    ("N04", DRV, '            elif npin < 1:\n                fail.append("NONZERO_PINCH:n_pinched_dwell_end")',
     '            elif False and npin < 1:\n                fail.append("NONZERO_PINCH:n_pinched_dwell_end")', T68, "n_pinched_dwell_end < 1 FAIL off"),
    ("N05", DRV, '            if _is_num(ip) and float(ip) < 0.0:\n                fail.append("NONZERO_PINCH:I_pinch_negative")',
     '            if False and _is_num(ip) and float(ip) < 0.0:\n                fail.append("NONZERO_PINCH:I_pinch_negative")', T68, "negative I_pinch FAIL off"),
    ("N06", DRV, '                    fail.append(f"R2:{_norm_code(e)}")\n                    fail_gates.append("L")\n                    l_ok = False\n                else:\n                    tool.append(f"R2:{_norm_code(e)}")\n            elif cls == _FAIL_L:',
     '                    pass\n                else:\n                    tool.append(f"R2:{_norm_code(e)}")\n            elif cls == _FAIL_L:', T64,
     "finite min_j_bn / min_am_jn_node L FAIL off"),
    ("N07", RUN, '    verify_code_pins || { echo "STOP code pins"; return 2; }\n    slurm_checks 1 1 ||',
     '    true || { echo "STOP code pins"; return 2; }\n    slurm_checks 1 1 ||', T60, "rerun: code pins not verified"),
    # R3T items
    ("V01", DRV, 'and (_int(r.get("phase_step")) or 0) >= w_start for r in step_nf)', "and True for r in step_nf)", T53,
     "P101: DWELL impulse NaN derives P_dwell outside the second-half window"),
    ("V02", DRV, "            if any(_path_hits(f, nfp) for f in fields):", "            if any(_path_hits(_top(f), nfp) for f in fields):", T53,
     "P101: r2 codes excused by any non-finite value under the same top-level key"),
    ("V03", DRV, 'return row_problems(obs, phases, skip_steps=scope["steps"], skip_phases=scope["inf_phases"],',
     'return row_problems(obs, phases, skip_steps=scope["steps"], skip_phases=({str(p[0]) for p in phases} if scope["any"] else set()),',
     T53, "P101: a step NaN in one phase switches off every phase's row totals"),
    ("V04", DRV, ('            if not _load_value_ok(core, lo, q, nf_top, obs_nf, early):\n                tool.append(f"LOAD_FIELD_INVALID:{q}")',
                  '        if q not in core:\n            tool.append(f"CORE_KEY_MISSING:{q}")\n        elif core.get(q) is not None and not _is_num(core.get(q)):\n            tool.append(f"LOAD_FIELD_TYPE:{q}")'),
     ('            if False:\n                tool.append(f"LOAD_FIELD_INVALID:{q}")',
      '        if False:\n            tool.append(f"CORE_KEY_MISSING:{q}")\n        elif False:\n            tool.append(f"LOAD_FIELD_TYPE:{q}")'),
     T53, "P101: a PINCH NaN excuses a missing / string / bool load cell (both load-cell checks off)"),
    ("V05", DRV, '    n = _counter(o.get("n_viol_b"), calls)', '    n = _counter(o.get("n_viol_b"))', T54, "P102: n_viol_b above the call count accepted"),
    ("V06", DRV, ('        me = _counter(obs.get("memory_errors"), err_cap)', "    if me is None or ie is None:\n        return False, []"),
     ('        me = _int(obs.get("memory_errors"))', "    if me is None or ie is None:\n        me, ie = 0, 0"), T54,
     "P102: negative memory_errors read as a TECH-resource count (both layers: the counter check and the extra-failure "
     "check's counter guard - round 4 showed the second layer alone still caught it)"),
    ("V07", DRV, '            probs.append("ROW_DROPPED_IMPOSSIBLE")', "            pass", T54, "P102: impossible row drop accepted"),
    ("V08", DRV, '            probs.append("ROW_MAX_POSITION_MISSING")', "            pass", T54, "P102: positive phase without its maximum position accepted"),
    ("V09", DRV, '            self.memory_errors += 1\n            self.ke_status = "READ_ERROR:MemoryError"', '            self.ke_status = "READ_ERROR:MemoryError"', T55,
     "P103: frame-read MemoryError not counted"),
    ("V10", DRV, 'or "sum_pos_blade_observed" in obs_nf or (xf_ok and xf):', 'or "sum_pos_blade_observed" in obs_nf or False:', T55,
     "P103: an extra-call failure does not derive the observer total"),
    ("V11", DRV, '            return any(x.get("field") in _PINCH_PER_DISK_ARGS and _int(x.get("index")) == d for x in nfl)',
     '            return any(x.get("field") in _PINCH_PER_DISK_ARGS for x in nfl)', T56, "P104: a non-finite value at another disk read as the cause"),
    ("V12", DRV, "        if check_identity:\n            tool.extend(run_record_problems(rr, arm_id=spec_arm_id, folder_attempt=folder_attempt))\n        ident = None",
     "        ident = None", T57, "P105: run record without a receipt not checked"),
    ("V13", DRV, '        if receipt.get("input_pin") != pin:\n            tool.append("INPUT_PIN_NOT_THE_FILES_PIN")',
     '        if False:\n            tool.append("INPUT_PIN_NOT_THE_FILES_PIN")', T57, "P105: input pin not tied to the receipt's file hashes"),
    ("V14", DRV, '        p.append("RUN_RECORD_RECEIPT_ENV_KEY")', "        pass", T57, "P105: run record key may differ from the receipt key"),
    ("V15", DRV, '        if identity_complete(a1.get("identity")) and _key_complete(k1) and _key_complete(k2):', "        if True:", T58,
     "P106: a repeat FAIL without complete evidence"),
    ("V16", DRV, "            ident = run_record_identity(rr)", "            ident = None", T58,
     "P106: identical complete core exceptions without receipts never FAIL"),
    ("V17", DRV, '            tool.append("EXCEPTION_DERIVED_FLAG_NOT_REPRODUCED")', "            pass", T58,
     "P106: the stored post-loop derivation flag is trusted without its records"),
    ("V18", DRV, '        return _as_tool(atts[-1], "ATTEMPT_SEQUENCE_INVALID", **base)', "        pass", T59, "P107: attempt numbers with a gap accepted"),
    ("V19", DRV, '        if r.get("class") == CLASS_FAIL:\n            newer = ', '        if False:\n            newer = ', T59,
     "P107: an older pin's FAIL no longer stands over a new pin"),
    ("V20", DRV, "                fin = _resolve_env_change(res)", "                fin = resolve_arm(res)", T59,
     "P107: the approved nine-arm environment change is not judged by the new runs"),
    ("V21", DRV, '            per_arm[aid] = _as_tool(per_arm[aid], "SOFTWARE_KEY_DIFFERS_FROM_SUITE", tag=per_arm[aid].get("tag"))',
     "            pass", T59, "P107: a lone arm in another software environment accepted"),
    ("V22", DRV, '    if probs:\n        print(f"STOP attempt refused before any work', '    if False:\n        print(f"STOP attempt refused before any work', T70,
     "P107: --run attempt number not checked (seen through the stand-in-core test only)"),
    ("V23", DRV, "    nxt = (max(nums) + 1) if nums else None", "    nxt = 2 if nums else None", T59, "P107: next attempt number not the folder max + 1"),
    ("V24", DRV, '    if type(d.get("probe_seed")) is not int or d.get("probe_seed") != PROBE_SEED:\n        return "FAIL"', "    pass", T60,
     "P108: a probe record of another seed accepted"),
    ("V25", DRV, "            mem = float(slurm_mem_gb) if slurm_mem_gb is not None else float(st_m)", "            mem = float(st_m)", T60,
     "P108: the launch's job memory not used"),
    ("V26", RUN, '    slurm_checks 1 1 || { echo "STOP slurm checks (rerun = one cpu, one worker)"; return 2; }',
     '    true || { echo "STOP slurm checks (rerun = one cpu, one worker)"; return 2; }', T60, "P108: rerun skips the queue checks"),
    ("V27", RUN, '    if [ "$acc_rc" -ne 0 ]; then', "    if false; then", T61, "P109: a failed accounting query is recorded"),
    ("V28", RUN, '    if [ "${acc_n:-0}" -gt 1 ]; then', "    if false; then", T61, "P109: an ambiguous accounting answer is recorded"),
    ("V29", DRV, '                acc[parts[0]] = parts[1] if prev in (None, parts[1]) else "CONFLICT"', "                acc[parts[0]] = parts[1]", T61,
     "P109: conflicting accounting lines resolved by the last one"),
    ("V30", DRV, '    errs.extend(f"summary_extra_field:{k}" for k in sorted(set(summary) - set(ev) - set(SUMMARY_RUN_FIELDS)))',
     "    errs.extend([])", T62, "P110: extra summary fields accepted"),
    ("V31", DRV, '            if not back["pass"]:\n                return 2, "STOP bundle restore check failed',
     '            if False:\n                return 2, "STOP bundle restore check failed', T62, "P110: bundle not re-evaluated after packing"),
    ("V32", DRV, "                if fields and all(f in core and _fin(core.get(f)) is not None for f in fields):",
     "                if all(_fin(core.get(f)) is not None for f in fields if f in core):", T64, "P112: missing key read as an L FAIL"),
    ("V33", DRV, "        if cause is not None:\n            not_computable[tag] = cause", "        if False:\n            not_computable[tag] = cause", T65,
     "P113: confirmed-cause cells reported as MISSING / TECH-tool"),
    ("V34", DRV, "                a_neg = None if cause is not None else", "                a_neg = False if cause is not None else", T65,
     "P113: an early-exit NEG arm counted as a NEG FAIL"),
    ("V35", DRV, '    if l_c_ok["all"] is None:', "    if False:", T65, "P113: S7 of an emptied arm read as a computable false"),
    ("V36", MK, "    pins.update({rel: sha for rel, sha in drv.REPLAY_REFS.values()})", "    pass", T67,
     "P201: replay references not shipped with the code"),
    ("V37", DRV, '    "scripts/suyoung_u6b_dev.py",\n', "", T66, "P203: the locked-core list loses one frozen module"),
    ("V38", DRV, '            if not atts or not isinstance(atts[-1].get("receipt"), dict) \\',
     '            if not atts or not all(isinstance(a.get("receipt"), dict) for a in atts) \\', T62,
     "P204: an earlier TECH stop without a receipt blocks the complete bundle"),
    ("V39", DRV, '        derived.add("e_scale_matches_ledger")   # v2 (R3T-P205)', "        pass   # v2 (R3T-P205)", T55,
     "P205: a 0-step stop's unread e_scale is a TECH-tool"),
    ("V40", RUN, '"$PY" -I "$DRIVER" --rerun-check', '"$PY" "$DRIVER" --rerun-check', T60, "P302: the runner calls the driver without -I"),
    ("V41", RUN, '    local jid="${1%%;*}"', '    local jid="$1"', T60, "P302: the multi-cluster job id kept whole"),
    ("V42", MK, "    if _DRIVER_NOT_ISOLATED.search(text):", "    if False:", T70, "P302: generator lint misses a driver call without -I"),
    # v2 surface checks
    ("W01", DRV, '        if ev.get("verdict") != VERDICT_TECH:\n            errs.append("SUITE_NOT_TECH")', "        pass", T69,
     "environment change allowed after a PASS / HOLD verdict"),
    ("W02", DRV, "    if len(k1) != 1 or not software_key_complete(cur) or cur in k1:", "    if False:", T69,
     "environment change allowed without a software key change"),
    ("W03", RUN, '    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ] || [ "$env_flag" -ne 1 ]; then',
     '    if [ "$go_flag" -ne 1 ] || [ "$dft_flag" -ne 1 ]; then', T69, "rerun-env without --confirm-env-change"),
    ("W04", RUN, '    if [ -f "$RUN/rerun_env.jobid" ]; then', "    if false; then", T69, "rerun-env more than once"),
    ("W05", DRV, "    if a1.get(\"class\") == CLASS_FAIL:\n        return _with(a1, next_action=None, env_change_note=",
     "    if False:\n        return _with(a1, next_action=None, env_change_note=", T69, "a first-run FAIL overwritten by the environment change"),
    ("W06", DRV, '    if len(pins) != 1 or not all(_is_hex64(p) for p in pins):\n        errs.append("PINS_DIFFER")', "    pass", T69,
     "environment change across pins accepted"),
    ("W07", DRV, '        if not software_key_complete(k2) or k1 == k2:\n            errs.append("NEW_SOFTWARE_KEY_NOT_COMPLETE_OR_UNCHANGED")',
     "        pass", T69, "environment change with the same software key accepted"),
    ("W08", DRV, '        tool.append("CODE_FILES")', "        pass", T70, "receipt file list not checked"),
    ("W09", DRV, '        tool.append("ENV_KEY")', "        pass", T70, "receipt key not tied to its own environment record"),
    ("W10", DRV, '        tool.append("NONFINITE_DROPPED_INVALID")', "        pass", T70, "negative dropped-record counter accepted"),
    ("W11", DRV, '        tool.append("NONFINITE_RECORD_INVALID")', "        pass", T70, "non-finite record form not checked"),
    ("W12", DRV, '            tool.append("EXTRA_CALL_FAILURES_INVALID")', "            pass", T70, "extra-call failure records not checked"),
    ("W13", DRV, "        err_cap = (extra_calls + calls + 2) if (calls is not None and extra_calls is not None) else None",
     "        err_cap = None", T70, "observer error counters without the call bound"),
    ("W14", DRV, '            tool.append(f"LOAD_OBSERVED_TYPE:{q}")', "            pass", T70, "observed load type not checked"),
    ("W15", DRV, '        p.append("RUN_RECORD_KEYS")', "        pass", T70, "run record key set not checked"),
    ("W16", DRV, '        p.append("RUN_RECORD_JOB_ID")', "        pass", T70, "run record job id form not checked"),
    ("W17", DRV, '        p.append("RUN_RECORD_ENV_CHANGE_REASON")', "        pass", T70, "run record reason form not checked"),
    ("W18", DRV, '                tool.append("EXCEPTION_DERIVATION_UNSUPPORTED")', "                pass", T70,
     "a post-loop derivation claim trusted without a receipt"),
    ("W19", DRV, '        return _as_tool(atts[-1], "PIN_SEQUENCE_INTERLEAVED", **base)', "        pass", T70, "interleaved pin blocks accepted"),
    ("W20", DRV, '            return _as_tool(atts[-1], "OLDER_PIN_NOT_VERIFIED", **base)', "            pass", T70,
     "an older pin its receipt does not prove opens a new pin"),
    ("W21", DRV, '            return _as_tool(atts[-1], "NEW_PIN_WITHOUT_TECH_TOOL", **base)', "            pass", T70,
     "a new pin after a non-TECH-tool block accepted"),
    ("W22", DRV, '              and bool(last_res) and last_res[-1].get("pin_verified") is True)', "              and True)", T57,
     "the first run in a new pin allowed after an unproven older pin"),
    ("W23", DRV, '            if per_arm[aid].get("class") == CLASS_FAIL:\n                per_arm[aid]["env_note"]',
     '            if False:\n                per_arm[aid]["env_note"]', T70, "a lone FAIL in another software environment turned into TECH"),
    ("W24", DRV, "                if _att_pin(ent) not in (last_pin, None):\n                    continue",
     "                if False:\n                    continue", T70, "--verify-out checks an older pin's history"),
    ("W25", DRV, '            errs.append(f"unexpected_folder:{name}")', "            pass", T70, "--verify-out accepts an unregistered folder"),
    ("W26", DRV, '        if workers is not None and int(workers) != st_w:\n            return "FAIL"', "        pass", T70,
     "probe record not bound to the caller's workers"),
    ("W27", DRV, '        errs.append("locked_core_list")', "        pass", T70, "--check accepts a changed locked-core list"),
    ("W28", RUN, '    if [ -n "$acc" ] && known_state "$acc"; then', '    if [ -n "$acc" ]; then', T70, "an unknown accounting state recorded"),
    ("W29", RUN, "{ ok = ($0 ~ /^[0-9]+$/ && length($0) <= 12) }", "{ ok = 1 }", T70, "a non-numeric sbatch answer kept as the job id"),
]

# ---------------------------------------------------------------------------
# Round 6 (tool v2.1, 12-17 independent pre-attack): Y01-Y37 = one or more mutations per v2.1 guard (R3PA-P101 record
# <-> receipt check · P201 on_step place and the bounded lost-row exemption · P202 rerun environment · P301 \Z · P303
# row ints · P306 --arms).  The old 128 apply to the v2.1 text unchanged.
# ---------------------------------------------------------------------------
MUTATIONS += [
    ("Y01", DRV, '                probs.append("STEP_FIELD")',
     '                pass', T71, 'P101: a step record at a field that is not a read place'),
    ("Y02", DRV, '                probs.append("STEP_PHASE")',
     '                pass', T71, 'P101: a step record at a phase outside the table'),
    ("Y03", DRV, '            if ps is None or st is None or not 1 <= ps <= hi - lo + 1 or st != lo + ps - 1:',
     '            if ps is None or st is None or not 1 <= ps <= hi - lo + 1:', T71, 'P101: step = phase start + phase step - 1 not checked'),
    ("Y04", DRV, '            if ps is None or st is None or not 1 <= ps <= hi - lo + 1 or st != lo + ps - 1:',
     '            if ps is None or st is None or st != lo + ps - 1:', T71, 'P101: phase step inside the phase length not checked'),
    ("Y05", DRV, '                probs.append("STEP_AFTER_LAST_CALL")',
     '                pass', T71, 'P101: a step record after the last real call'),
    ("Y06", DRV, '                probs.append("PINCH_IMPULSE_BUT_I_PINCH_FINITE")',
     '                pass', T72, 'P101: a PINCH j_bn record with a finite observed I_pinch'),
    ("Y07", DRV, '                probs.append("DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE")',
     '                pass', T72, 'P101: a DWELL window j_bn record with a finite observed P_dwell'),
    ("Y08", DRV, '            if (path == "j_bn" and phase == "DWELL" and clean and w_start is not None and ps >= w_start',
     '            if (path == "j_bn" and phase == "DWELL" and clean and w_start is not None and ps > w_start', T72, "P101: the window's first step left out of the P_dwell contradiction"),
    ("Y09", DRV, '            if (path == "j_bn" and phase == "DWELL" and clean and w_start is not None and ps >= w_start',
     '            if (path == "j_bn" and phase == "DWELL" and w_start is not None and ps >= w_start', T72, 'P101: the P_dwell contradiction applied to an observer with a counted error'),
    ("Y10", DRV, '                probs.append("CORE_RETURN_VALUE_NOT_NULL" if site == "core_return" else "R2_RETURN_VALUE_NOT_NULL")',
     '                pass', T72 + T73, 'P101: a core / r2 return record at a stored non-null'),
    ("Y11", DRV, '                probs.append("OBSERVER_VALUE_NOT_NULL")',
     '                pass', T72, 'P101: an observer record at a stored non-null'),
    ("Y12", DRV, '            probs.append("SITE_NOT_AN_ARM_SANITIZER")',
     '            pass', T72, "P101: a sanitizer site outside the arm's two return points"),
    ("Y13", DRV, '        tool.append(f"NONFINITE_RECORD_CONTRADICTS_RECEIPT:{code}")',
     '        pass', T71 + T72 + T73, 'P101: the record <-> receipt check not wired into the classifier'),
    ("Y14", DRV, '        if o is None:\n            out.add(p)',
     '        if not isinstance(o, (dict, list, tuple)):\n            out.add(p)', T72, 'P101: every stored leaf counts as a sanitizer null'),
    ("Y15", DRV, '                obs._extra_failed("on_step", obs.real_calls, "MemoryError")',
     '                pass', T74, 'P201: an on_step MemoryError counted without its place'),
    ("Y16", DRV, '                obs._extra_failed("on_step", obs.real_calls, type(exc).__name__)',
     '                pass', T74, 'P201: an on_step internal error counted without its place'),
    ("Y17", DRV, '        if step is None or step < 1 or which not in ("before", "after", "on_step") \\',
     '        if step is None or step < 1 or which not in ("before", "after") \\', T74, 'P201: an on_step entry refused by the entry check'),
    ("Y18", DRV, '            if not per_counts[name] - k_lost <= counts.get(name, 0) <= per_counts[name]:',
     '            if counts.get(name, 0) != per_counts[name]:', T74, "P201: no missing row allowed in the lost row's phase"),
    ("Y19", DRV, '            if k > lost_ph.get(name, 0):   # unset only when every positive step of the phase was lost (v2.1)',
     '            if k > 0:', T74, "P201: the lost row's phase maximum position required"),
    ("Y20", DRV, 'not tot - lost_rows <= len(rows) + dropped <= tot',
     'len(rows) + dropped != tot', T74, 'P201: lost rows not allowed at the row cap'),
    ("Y21", DRV, 'skip_total=bool(scope["any"] or lost or "positive_rows_totals" in set(derived or ())),',
     'skip_total=bool(scope["any"] or "positive_rows_totals" in set(derived or ())),', T74, 'P201: the global total compared after a lost row'),
    ("Y22", DRV, '    if software_key(a1.get("env_key")) != software_key(a2.get("env_key")):',
     '    if False:', T75, 'P202: a same-pin rerun in another software key accepted'),
    ("Y23", DRV, '        if a2.get("class") == CLASS_FAIL:\n            return _with(a2, next_action=None, rerun_env_note=',
     '        if False:\n            return _with(a2, next_action=None, rerun_env_note=', T75, 'P202: a FAIL in the other environment turned into TECH'),
    ("Y24", DRV, 'rerun_env_note="RERUN_ENV_DIFFERS_FAIL_STANDS", ',
     '', T75, 'P202: the standing FAIL without its environment note'),
    ("Y25", DRV, '        if software_key(env_key(env_record())) != software_key(_att_key(last)):',
     '        if False:', T75, 'P202: the rerun guards do not compare the current software key'),
    ("Y26", DRV, '        hint = f" hint={res[\'hint\']}" if res.get("hint") else ""',
     '        hint = ""', T75, 'P202: --rerun-check without the --env-change-check hint'),
    ("Y27", DRV, 'ATTEMPT_DIR_RE = re.compile(r"^attempt_([1-9][0-9]{0,2})\\Z")',
     'ATTEMPT_DIR_RE = re.compile(r"^attempt_([1-9][0-9]{0,2})$")', T76, 'P301: attempt folder pattern takes a final line break'),
    ("Y28", DRV, '_HEX64_RE = re.compile(r"^[0-9a-f]{64}\\Z")',
     '_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")', T76, 'P301: hex64 takes a final line break'),
    ("Y29", DRV, '_JOB_ID_RE = re.compile(r"^[0-9]{1,12}\\Z")',
     '_JOB_ID_RE = re.compile(r"^[0-9]{1,12}$")', T76, 'P301: job id takes a final line break'),
    ("Y30", DRV, '_REASON_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}\\Z")',
     '_REASON_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")', T76, 'P301: reason takes a final line break'),
    ("Y31", DRV, '_SITE_RE = re.compile(r"^(step|core_return|r2_return|observer|other:\\w{1,80})\\Z")',
     '_SITE_RE = re.compile(r"^(step|core_return|r2_return|observer|other:\\w{1,80})$")', T76, 'P301: record site takes a final line break'),
    ("Y32", DRV, '            probs.append("ROW_INT_TYPE")   # v2.1 (R3PA-P303): not a bool, not an integral float',
     '            pass', T77, 'P303: row integer fields not type-checked'),
    ("Y33", DRV, 'if any(_counter(r.get(k)) is None for k in ("step", "phase_step", "n_mass_nodes")):',
     'if any(_counter(r.get(k)) is None for k in ("step", "phase_step")):', T77, 'P303: the node count left out of the type check'),
    ("Y34", DRV, '        if len(set(want)) != len(want):',
     '        if False:', T78, 'P306: a repeated --arms id accepted'),
    ("Y35", DRV, '            if not per_counts[name] - k_lost <= counts.get(name, 0) <= per_counts[name]:',
     '            if not counts.get(name, 0) <= per_counts[name]:', T74, "P201: any number of missing rows accepted in a lost row's phase"),
    ("Y36", DRV, '            if k > lost_ph.get(name, 0):   # unset only when every positive step of the phase was lost (v2.1)',
     '            if not lost_ph.get(name, 0):', T74, "P201: a lost row's phase with a kept row may lack its maximum position"),
    ("Y37", DRV, '            if not k_lost and not _bit_eq(sums.get(name, 0.0), st.get("sum_w_blade_positive")):',
     '            if not _bit_eq(sums.get(name, 0.0), st.get("sum_w_blade_positive")):', T74, "P201: the lost row's phase sum compared"),
]

# ---------------------------------------------------------------------------
# Round 7 (tool v2.2, 12-17 independent recheck of v2.1: N1 record chain / sums / leaves (B1-B4) · N2 environment
# change after a tool fix (reading (e)) · N4 \Z · N5 observer ints · N6 env notes in the summary): Z01-Z46 = one or
# more mutations per v2.2 guard.  The older 165 apply to the v2.2 text unchanged.
# ---------------------------------------------------------------------------
T79, T80, T81, T82 = ("test_79_nonfinite_w_blade_record_needs_nonfinite_sums",), \
    ("test_80_step_record_chain_of_one_projection_call",), ("test_81_observer_record_only_at_a_leaf_that_can_be_nonfinite",), \
    ("test_82_return_record_at_a_non_float_leaf",)
T83, T84, T85, T86 = ("test_83_env_change_refused_when_first_runs_are_in_an_older_pin",), \
    ("test_84_normal_null_and_message_patterns_end_at_the_string_end",), ("test_85_observer_integer_fields_are_native_ints",), \
    ("test_86_fail_stands_notes_reach_the_summary",)
T87, T88 = ("test_87_honest_records_keep_their_class",), ("test_88_new_record_defects_twice_are_tech_hold",)
MUTATIONS += [
    ("Z01", DRV, '                probs.append("STEP_CHAIN_NO_W_B")',
     '                pass', T80, 'N1 ii: a j record without W_b at its step'),
    ("Z02", DRV, '                probs.append("STEP_CHAIN_NO_W_BLADE")',
     '                pass', T80 + T88, 'N1 ii: a j / K / W_b record without w_blade at its step'),
    ("Z03", DRV, '            probs.append("W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE")',
     '            pass', T79, 'N1 i: a w_blade NaN / +inf record next to a finite observed sum'),
    ("Z04", DRV, '        probs.append("W_BLADE_NONFINITE_BUT_KERNEL_SUM_FINITE")',
     '        pass', T79 + T88, 'N1 i: a w_blade NaN / +inf record next to a finite kernel sum'),
    ("Z05", DRV, '        if path == "w_blade" and kind in ("nan", "+inf"):',
     '        if path == "w_blade" and kind == "nan":', T79, 'N1 i: a w_blade +inf record not a cause of non-finite sums'),
    ("Z06", DRV, '        if path == "w_blade" and kind in ("nan", "+inf"):',
     '        if path == "w_blade":', T79 + T87, 'N1 i: a w_blade -inf record read as a cause (max(-inf, 0) = 0)'),
    ("Z07", DRV, '            if st in waived or st == cut:',
     '            if st == cut:', T80, 'N1 ii: a step with a located observer failure not waived'),
    ("Z08", DRV, '    probs.extend(step_chain_problems(placed, last_step if n_step >= NONFINITE_CAP else None, obs, core, phases))',
     '    probs.extend(step_chain_problems(placed, None, obs, core, phases))', T80, 'N1 ii: the last step of a full record list not waived'),
    ("Z09", DRV, '    if located:\n        for st in sorted(by_step):',
     '    if True:\n        for st in sorted(by_step):', T80, 'N1: observer-side chain read with an observer error counted without a place'),
    ("Z10", DRV, '        if obs is not None and any(st not in waived for st in hits) and obs.get("sum_pos_blade_observed") is not None:',
     '        if obs is not None and hits and obs.get("sum_pos_blade_observed") is not None:', T79,
     "N1 i: the observed sum compared at a w_blade step whose bookkeeping stopped"),
    ("Z11", DRV, '    if hits and ls is not None and any(ls.get(k) is not None for k in KERNEL_BLADE_SUMS):',
     '    if hits and ls is not None and all(ls.get(k) is not None for k in KERNEL_BLADE_SUMS):', T79,
     'N1 i: a kernel blade sum compared only when all three are finite'),
    ("Z12", DRV, '    if me + ie != len(xf) + ke_read:',
     '    if me + ie != len(xf):', T80 + T87, 'N1: the DWELL-end KE frame-read error (no entry) not counted as located'),
    ("Z13", DRV, '    if not ok or me is None or ie is None or _counter(obs.get("extra_call_failures_dropped", 0)) != 0:',
     '    if not ok or me is None or ie is None:', T80, 'N1: dropped observer entries read as located'),
    ("Z14", DRV, '            elif path in STEP_RECORD_FIELDS:\n                placed.append((st, path, r.get("kind")))',
     '            elif False:\n                placed.append((st, path, r.get("kind")))', T79 + T80, 'N1: no step record reaches the chain check'),
    ("Z15", DRV, '                probs.append("OBSERVER_RECORD_AT_NON_VALUE_LEAF")',
     '                pass', T81 + T88, 'N1 iii: an observer record at a leaf the observer cannot make non-finite'),
    ("Z16", DRV, '        return obs.get("ke_status") == "OK"',
     '        return True', T81, 'N1 iii: a KE-ratio record although the ratio was never computed'),
    ("Z17", DRV, '        return (not clean) or (kb is not None and kb > 0.0)',
     '        return kb is not None and kb > 0.0', T81, 'N1 iii: the ULP-ratio rule kept with a counted observer error'),
    ("Z18", DRV, '        return (not clean) or (kb is not None and kb > 0.0)',
     '        return True', T81, 'N1 iii: a ULP-ratio record over K_before = 0'),
    ("Z19", DRV, '        if st.get("max_at_phase_step") is None:\n            return False',
     '        if False:\n            return False', T81, "N1 iii: a phase's maximum fields read without a maximum"),
    ("Z20", DRV, '_OBS_ANY_LEAF_RE = re.compile(r"sum_pos_blade_observed|ratio_max_b"',
     '_OBS_ANY_LEAF_RE = re.compile(r"sum_pos_blade_observed|ratio_max_b|.*"', T81 + T88, 'N1 iii: every observer leaf accepted'),
    ("Z21", DRV, '                probs.append("RETURN_RECORD_AT_NON_FLOAT_LEAF")   # v2.2 (N1 iv)',
     '                pass', T82 + T88, 'N1 iv: a return record at a non-float leaf'),
    ("Z22", DRV, '    re.compile(r"domain_exit_info(?:[.\\[].*)?", re.S),',
     '    re.compile(r"(?!)"),', T82 + T88, 'N1 iv: domain_exit_info read as a float leaf'),
    ("Z23", DRV, 'r"|separation_com_v|exit_step|exit_phase)"),',
     'r"|separation_com_v)"),', T82, "N1 iv: a per-disk entry's exit step / phase read as float leaves"),
    ("Z24", DRV, '        errs.append("FIRST_RUN_PIN_NOT_CURRENT")',
     '        pass', T83, 'N2: an environment change over first runs in an older pin'),
    ("Z25", DRV, '    if any(_att_pin(a) != cur_pin for sp in arm_specs() for a in (inp.get(sp["arm_id"]) or [])):',
     '    if all(_att_pin(a) != cur_pin for sp in arm_specs() for a in (inp.get(sp["arm_id"]) or [])) and False:', T83,
     'N2: the first-run pin not compared'),
    ("Z26", DRV, '        res["guide"] = RERUN_ENV_GUIDE',
     '        pass', T83, 'N2: the refusal without its guidance'),
    ("Z27", DRV, '            if env_change_allowed_now(arms_input, accounting=accounting, pin=cur).get("allowed"):',
     '            if True:', T83, 'N2: the rerun hint points to an environment change that is refused'),
    ("Z28", DRV, '            if env_change_allowed_now(arms_input, accounting=accounting, pin=cur).get("allowed"):',
     '            if False:', T75, 'N2: the rerun hint never points to an allowed environment change'),
    ("Z29", DRV, '        guide = f" guide={res[\'guide\']}" if res.get("guide") else ""   # v2.2 (N2): still one line',
     '        guide = ""', T83, '--rerun-check line without the guidance'),
    ("Z30", DRV, '              + (f" guide={res[\'guide\']}" if res.get("guide") else ""))',
     '              + "")', T83, '--env-change-check line without the guidance'),
    ("Z31", DRV, '    re.compile(r"^domain_exit_info\\Z"),', '    re.compile(r"^domain_exit_info$"),', T84,
     'N4: normal-null domain_exit_info takes a final line break'),
    ("Z32", DRV, '    re.compile(r"^adhesion\\.(T_coh|T_coh_over_dt_eff)\\Z"),', '    re.compile(r"^adhesion\\.(T_coh|T_coh_over_dt_eff)$"),',
     T84, 'N4: normal-null adhesion takes a final line break'),
    ("Z33", DRV, 'separation_ke|exit_step|exit_phase)\\Z"),', 'separation_ke|exit_step|exit_phase)$"),', T84,
     'N4: normal-null per-disk takes a final line break'),
    ("Z34", DRV, '    re.compile(r"^(L_c_theta_over_L_c_jn|ke_over_e_tot_release_start|Lambda_jn|Lambda_theta)\\Z"),',
     '    re.compile(r"^(L_c_theta_over_L_c_jn|ke_over_e_tot_release_start|Lambda_jn|Lambda_theta)$"),', T84,
     'N4: normal-null release ratios take a final line break'),
    ("Z35", DRV, '    re.compile(r"^(ke_over_e_tot_pinched_release_start|Lambda_jn_pinched_el|Lambda_theta_pinched_el)\\Z"),',
     '    re.compile(r"^(ke_over_e_tot_pinched_release_start|Lambda_jn_pinched_el|Lambda_theta_pinched_el)$"),', T84,
     'N4: normal-null pinched ratios take a final line break'),
    ("Z36", DRV, '_PER_DISK_MSG = re.compile(r"^invalid per-disk input at disk ([0-6])\\Z")',
     '_PER_DISK_MSG = re.compile(r"^invalid per-disk input at disk ([0-6])$")', T84, 'N4: the per-disk message takes a final line break'),
    ("Z37", DRV, '_LATTICE_MSG = (re.compile(r"^non-finite (xy|jn)\\Z"),', '_LATTICE_MSG = (re.compile(r"^non-finite (xy|jn)$"),',
     T84, 'N4: the lattice message takes a final line break'),
    ("Z38", DRV, '        tool.extend(observer_int_problems(obs))   # v2.2 (N5)',
     '        pass', T85, 'N5: observer int types not checked'),
    ("Z39", DRV, '        return not ((nullable and v is None) or type(v) is int)',
     '        return not ((nullable and v is None) or isinstance(v, int))', T85, 'N5: a bool taken as an observer int'),
    ("Z40", DRV, '_OBS_INT_PHASE_NULLABLE = ("max_at_phase_step", "max_at_step", "n_mass_nodes_at_max")',
     '_OBS_INT_PHASE_NULLABLE = ("max_at_step", "n_mass_nodes_at_max")', T85, "N5: a phase's maximum position not type-checked"),
    ("Z41", DRV, '_OBS_INT_TOP = ("real_projection_calls", "extra_observation_calls")',
     '_OBS_INT_TOP = ("extra_observation_calls",)', T85, 'N5: the real call count not type-checked'),
    ("Z42", DRV, '            if bad(v):\n                out.append(f"OBSERVER_INT_TYPE:calls_by_phase.{name}")',
     '            if False:\n                out.append(f"OBSERVER_INT_TYPE:calls_by_phase.{name}")', T85, 'N5: calls by phase not type-checked'),
    ("Z43", DRV, '            **_env_notes(fin),   # v2.2 (N6)', '', T86, 'N6: a TECH summary without the env notes'),
    ("Z44", DRV, '                       **_env_notes(f)} for aid, f in per_arm.items()},   # v2.2 (N6)',
     '                       } for aid, f in per_arm.items()},', T86, 'N6: a PASS / HOLD summary without the env notes'),
    ("Z45", DRV, '_ENV_NOTE_KEYS = ("rerun_env_note", "env_change_note", "env_note")',
     '_ENV_NOTE_KEYS = ("rerun_env_note", "env_note")', T86, 'N6: the first-run FAIL note under a valid change left out'),
    ("Z46", DRV, '    return {"env_notes": notes} if notes else {}', '    return {"env_notes": notes}', T86,
     'N6: an arm entry without a note gains an empty env_notes'),
]

# ---------------------------------------------------------------------------
# Round 8 (tool v2.3, 12-17 independent recheck of v2.2: R3R2-P201 = RC2-01 a signal cut inside the last call's
# bookkeeping · R3R2-P202 = RC2-02 per-disk return leaves null / finite by construction · R3R2-P301 = RC2-04 the
# recheck's mutants M14 / M15 / M17 that the v2.2 tests let live): U01-U32 = one or more mutations per v2.3 guard and
# the three recheck mutants again (U30-U32).  The older 211 apply to the v2.3 text unchanged.
# ---------------------------------------------------------------------------
T89, T90, T91 = ("test_89_signal_cut_last_call_is_tech_resource",), ("test_90_signal_cut_real_observer_records_agree",), \
    ("test_91_signal_cut_suite_reruns_that_arm_once",)
T92, T93, T94 = ("test_92_return_record_at_a_per_disk_leaf_null_or_finite_by_construction",), \
    ("test_93_per_disk_record_defects_twice_are_tech_hold",), ("test_94_observer_leaf_rule_gaps",)
_R8_RULES = ('            elif isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):\n'
             '                probs.append("RETURN_RECORD_AT_FINITE_ONLY_LEAF")   # v2.3 (R3R2-P202 ii)\n'
             '            elif unseparated_disk_leaf(core, path):\n'
             '                probs.append("RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF")   # v2.3 (R3R2-P202 i)\n')
_R8_RULES_SWAPPED = ('            elif unseparated_disk_leaf(core, path):\n'
                     '                probs.append("RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF")   # v2.3 (R3R2-P202 i)\n'
                     '            elif isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):\n'
                     '                probs.append("RETURN_RECORD_AT_FINITE_ONLY_LEAF")   # v2.3 (R3R2-P202 ii)\n')
MUTATIONS += [
    ("U01", DRV, 'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal", "KeyboardInterrupt")',
     'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal",)', T89, 'P201: Ctrl-C (KeyboardInterrupt) not read as a signal'),
    ("U02", DRV, 'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal", "KeyboardInterrupt")',
     'SIGNAL_EXCEPTION_TYPES = ("KeyboardInterrupt",)', T89 + T90 + T91,
     "P201: the SIGTERM handler's TerminationSignal not read as a signal"),
    ("U03", DRV, '    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:',
     '    if core is not None or not isinstance(ex, dict):', T89 + T90,
     'P201: any exception receipt read as a signal cut (a kernel exception, a MemoryError outside the observer)'),
    ("U04", DRV, '    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:',
     '    if not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:', T89,
     'P201: a signal record next to a core result (every step finished) still waives the last step'),
    ("U05", DRV, '    if calls is not None:\n        return calls\n    steps = [s for s in',
     '    steps = [s for s in', T89, 'P201: the cut step read from the records although the real call count is there'),
    ("U06", DRV, '    return max(steps) if steps else None', '    return None', T89,
     'P201: a report without real_projection_calls has no cut step'),
    ("U07", DRV, '    return max(steps) if steps else None', '    return min(steps) if steps else None', T89,
     'P201: the fallback cut step = the first step with a record'),
    ("U08", DRV, '            placed = [x for x in placed if x[0] != sig_step]', '            pass', T89 + T90 + T91,
     'P201: the cut call not waived from the chain / observed-sum reading'),
    ("U09", DRV, '        if not (bool(at & _STEP_J_FIELDS) and "w_blade" in at and "W_b" not in at):',
     '        if True:', T89, 'P201: a non-prefix chain at the cut call (j with w_blade, no W_b) waived'),
    ("U10", DRV, '        if not (bool(at & _STEP_J_FIELDS) and "w_blade" in at and "W_b" not in at):',
     '        if not (bool(at & _STEP_J_FIELDS) and "w_blade" in at):', T89 + T90 + T91,
     'P201: a whole chain at the cut call (j, W_b, w_blade) not waived'),
    ("U11", DRV, '        if not (bool(at & _STEP_J_FIELDS) and "w_blade" in at and "W_b" not in at):',
     '        if not (bool(at & _STEP_J_FIELDS) and "W_b" not in at):', T89 + T90 + T91,
     'P201: a lone j record at the cut call not waived'),
    ("U12", DRV, '        if not (bool(at & _STEP_J_FIELDS) and "w_blade" in at and "W_b" not in at):',
     '        if not ("w_blade" in at and "W_b" not in at):', T89,
     'P201: a lone w_blade +inf at the cut call (no j record) not waived'),
    ("U13", DRV, '                  if sig_step is not None and isinstance(st, dict) and _counter(st.get("max_at_step")) == sig_step}',
     '                  if sig_step is not None and isinstance(st, dict)}', T89,
     "P201: a phase maximum written at an earlier step read as the cut call's own update"),
    ("U14", DRV, '                  if sig_step is not None and isinstance(st, dict) and _counter(st.get("max_at_step")) == sig_step}',
     '                  if isinstance(st, dict) and _counter(st.get("max_at_step")) == sig_step}', T89,
     'P201: with no signal (no cut step) a maximum without max_at_step read as a cut maximum'),
    ("U15", DRV, '            elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, False):',
     '            elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, clean):', T89 + T90,
     "P201: the cut maximum's ULP ratio held to K_before > 0 (the v2.2 rule)"),
    ("U16", DRV, '            elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, False):',
     '            elif path in cut_leaves:', T89, 'P201: a cut-maximum ULP ratio accepted without a maximum position'),
    ("U17", DRV, '            elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, False):',
     '            elif False:', T89 + T90, 'P201: the cut-maximum branch never taken'),
    ("U18", DRV, '                probs.append("RETURN_RECORD_AT_FINITE_ONLY_LEAF")   # v2.3 (R3R2-P202 ii)',
     '                pass', T92 + T93, 'P202 ii: a return record at separation_time'),
    ("U19", DRV, r'_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\[[0-9]+\]\.separation_time")',
     r'_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\[0\]\.separation_time")', T92,
     'P202 ii: separation_time read at disk 0 only'),
    ("U20", DRV, r'_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\[[0-9]+\]\.separation_time")',
     r'_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\[[0-9]+\]\.separation_.*")', T92,
     "P202 ii: every separation_* leaf read as finite-only (a SEPARATED disk's honest NaN refused)"),
    ("U21", DRV, '            elif isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):',
     '            elif core is not None and isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):', T92,
     'P202 ii: separation_time not read without a core result'),
    ("U22", DRV, '                probs.append("RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF")   # v2.3 (R3R2-P202 i)',
     '                pass', T92 + T93, "P202 i: a return record at an unseparated disk's separation_* leaf"),
    ("U23", DRV, 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("DOMAIN_EXIT", "UNOBSERVED")', T92 + T93, 'P202 i: an ATTACHED disk read as separated'),
    ("U24", DRV, 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("ATTACHED", "UNOBSERVED")', T92, 'P202 i: a DOMAIN_EXIT disk read as separated'),
    ("U25", DRV, 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT")', T92, 'P202 i: an UNOBSERVED disk read as separated'),
    ("U26", DRV, 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED", "SEPARATED")', T92,
     "P202 i: a SEPARATED disk read as unseparated (its honest NaN refused)"),
    ("U27", DRV, _R8_RULES, _R8_RULES_SWAPPED, T92,
     "P202: an unseparated disk's separation_time given the unseparated code (rule order; the reason code only)"),
    ("U28", DRV, r'_PER_DISK_SEP_LEAF_RE = re.compile(r"per_disk_separation\[([0-9]+)\]\.separation_[a-z_]+(?:\[[0-9]+\])?")',
     r'_PER_DISK_SEP_LEAF_RE = re.compile(r"per_disk_separation\[([0-9]+)\]\.separation_[a-z_]+")', T92,
     "P202 i: a component of an unseparated disk's separation_com_v not read"),
    ("U29", DRV, '    k = int(m.group(1))\n    ent = per[k]', '    k = 0\n    ent = per[k]', T92,
     "P202 i: the category read from disk 0 whatever the record's disk"),
    ("U30", DRV, 'r"sum_pos_blade_observed|ratio_max_b"', 'r"sum_pos_blade_observed"', T94,
     'P301 (recheck M14): ratio_max_b left out of the leaves the observer can make non-finite (an honest +inf refused)'),
    ("U31", DRV, 'return _obs_count(st, "n_jbn_positive") >= 1', 'return _obs_count(st, "n_jbn_positive") >= 0', T94,
     'P301 (recheck M15): a max_jbn record taken with no positive j_bn in that phase'),
    ("U32", DRV, 'return n_dw is not None and _obs_count(per.get("DWELL"), "calls") >= dwell_window_first_step(n_dw)',
     'return n_dw is not None and _obs_count(per.get("DWELL"), "calls") >= 1', T94,
     "P301 (recheck M17): a P_dwell record taken from the first DWELL call (before the window's first step)"),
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
    saved = {rel: (dest / rel).read_bytes() for rel in (DRV, RUN, BLK, MK)}
    results = []
    for mid, rel, old, new, tests, what in muts:
        p = dest / rel
        src = p.read_text(encoding="utf-8")
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        counts = [src.count(o) for o, _n in pairs]
        if any(n != 1 for n in counts):
            results.append({"id": mid, "file": rel, "what": what, "result": "NOT_APPLIED_COUNT_" + "_".join(map(str, counts))})
            print(json.dumps(results[-1], ensure_ascii=False), flush=True)
            continue
        for o, n_ in pairs:
            src = src.replace(o, n_)
        p.write_text(src, encoding="utf-8")
        _clear_pyc(dest)
        mk_rc = _maker(dest) if rel in (DRV, RUN, MK) else None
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
