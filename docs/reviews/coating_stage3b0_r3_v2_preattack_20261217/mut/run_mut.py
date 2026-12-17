"""Own mutation check (pre-attack, not the fixer's list): one v2 guard weakened at a time in the sandbox copy, then the
18 v2 tests (53-70) run in one process.  Sandbox only; originals restored byte for byte after each mutation."""
import json, os, re, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
TREE = HERE / "tree"
DRV = "scripts/coating_mpm_stage3b0_r3.py"
MK = "scripts/make_coating_stage3b0_r3_block.py"
KIT = ["docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh", "docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt"]
V2_TESTS = [
    "TestR3V2DerivedScope.test_53_derived_exemption_scoped_to_window_phase_and_path",
    "TestR3V2Counters.test_54_counters_and_row_cap_range_checked",
    "TestR3V2ObserverErrors.test_55_observer_frame_and_extra_call_errors",
    "TestR3V2PostLoopCause.test_56_postloop_cause_matches_failing_disk",
    "TestR3V2RunRecord.test_57_run_record_checked_with_and_without_receipt",
    "TestR3V2Repeat.test_58_repeat_fail_needs_complete_evidence",
    "TestR3V2Sequence.test_59_attempt_pin_env_sequence_suite_level",
    "TestR3V2Launch.test_60_start_binds_probe_to_current_launch",
    "TestR3V2Accounting.test_61_accounting_failure_not_recorded",
    "TestR3V2Bundle.test_62_bundle_roundtrip_keeps_class_and_exposure",
    "TestR3V2S404Guard.test_63_no_test_integrates_s404",
    "TestR3V2MissingKeys.test_64_missing_required_keys_are_tech_tool",
    "TestR3V2GateReport.test_65_early_exit_and_det_fail_gate_report",
    "TestR3V2LockedCore.test_66_locked_core_list_independent",
    "TestR3V2Relay.test_67_deploy_return_repo_roundtrip",
    "TestR3V2GatePaths.test_68_gate_fail_paths_and_s9_pairs",
    "TestR3V2EnvChange.test_69_environment_change_runner_and_plan",
    "TestR3V2Forms.test_70_record_forms_pins_and_cli_guards",
]
MUTS = {
 "X01": ('    n = _counter(o.get("n_viol_b"), calls)', '    n = _counter(o.get("n_viol_b"))', "R3T-P102 n_viol_b <= real calls"),
 "X02": ('                        and (_int(r.get("phase_step")) or 0) >= w_start for r in step_nf)', '                        for r in step_nf)', "R3T-P101 DWELL window scope"),
 "X03": ('    if q not in core:\n        return False\n    v = core.get(q)', '    return True\n    v = core.get(q)', "R3T-P101 load cell present + number"),
 "X04": ('            l_ok = False   # v2 (R3T-P113): the arm\'s L gate is false, not only its class', '            pass', "R3T-P113 early exit L gate false"),
 "X05": ('        if len(rows) != POS_ROW_CAP or len(per_counts) != len(per) or len(rows) + dropped != sum(per_counts.values()):', '        if False:', "R3T-P102 rows dropped only at cap"),
 "X06": ('    if _jdump(rr.get("env_key")) != _jdump(rec.get("env_key")):\n        p.append("RUN_RECORD_RECEIPT_ENV_KEY")', '    if False:\n        p.append("RUN_RECORD_RECEIPT_ENV_KEY")', "R3T-P105 run record env key = receipt"),
 "X07": ('        if identity_complete(a1.get("identity")) and _key_complete(k1) and _key_complete(k2):', '        if True:', "R3T-P106 repeat FAIL needs complete evidence"),
 "X08": ('        if any(a.get("pin_verified", True) is not True for a in grp):', '        if False:', "R3T-P107 older pin verified"),
 "X09": ('    if len(set(keys.values())) > 1:\n        ranked', '    if False:\n        ranked', "R3T-P107 one software key over finals"),
 "X10": ('        if (ex.get("derived_from_nonfinite") is True) != want_derived:', '        if False:', "R3T-P104 derived flag re-derived"),
 "X11": ('    errs.extend(f"summary_extra_field:{k}" for k in sorted(set(summary) - set(ev) - set(SUMMARY_RUN_FIELDS)))', '    pass', "R3T-P110 no extra summary fields"),
 "X12": ('            self.memory_errors += 1\n            self.ke_status = "READ_ERROR:MemoryError"', '            self.internal_errors += 1\n            self.ke_status = "READ_ERROR:MemoryError"', "R3T-P103 frame-read MemoryError = resource"),
 "X13": ('        if workers is not None and int(workers) != st_w:\n            return "FAIL"', '        if False:\n            return "FAIL"', "R3T-P108 probe workers bound"),
 "X14": ('                acc[parts[0]] = parts[1] if prev in (None, parts[1]) else "CONFLICT"', '                acc[parts[0]] = parts[1]', "R3T-P109 accounting conflict"),
 "X15": ('                if fields and all(f in core and _fin(core.get(f)) is not None for f in fields):', '                if all(_fin(core.get(f)) is not None for f in fields if f in core):', "R3T-P112 missing key never FAIL (v1 form)"),
 "X16": ('        derived.add("e_scale_matches_ledger")   # v2 (R3T-P205): a 0-step stop never reaches the e_scale read', '        pass', "R3T-P205 0-step e_scale derived"),
 "X17": ('    if not isinstance(r, dict) or set(r) != {"reason", "site", "path", "phase", "phase_step", "step", "kind"}:', '    if not isinstance(r, dict):', "R3T-P106 record exact key set"),
 "X19": ('                        and (_int(r.get("phase_step")) or 0) >= w_start for r in step_nf)', '                        and (_int(r.get("phase_step")) or 0) > w_start for r in step_nf)', "R3T-P101 window boundary >= vs >"),
 "X20": ('    return int(n_dwell) // 2 + 1', '    return int(n_dwell) // 2', "R3T-P101 window first step n//2+1"),
 "X18": ('    if len(reasons) != 1:\n        errs.append("REASONS_DIFFER")', '    if False:\n        errs.append("REASONS_DIFFER")', "R3T-P107 one env-change reason"),
}

def env():
    e = dict(os.environ)
    e.update(PYTHONDONTWRITEBYTECODE="1", S3R3_SKIP_HEAVY="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        e.pop(k, None)
    return e

def run_tests():
    ids = ["scripts.test_coating_mpm_stage3b0_r3." + t for t in V2_TESTS]
    p = subprocess.run([sys.executable, "-m", "unittest", *ids], cwd=str(TREE), env=env(), capture_output=True, text=True, timeout=170)
    out = p.stdout + p.stderr
    failed = re.findall(r"^(?:FAIL|ERROR): (test_\d+)\w*", out, flags=re.M)
    msgs = []
    for blk in re.split(r"^={10,}$", out, flags=re.M)[1:]:
        name = re.search(r"(test_\d+)", blk)
        sub = re.search(r"^\S.*\((.*?)\)\s*$", blk, flags=re.M)
        err = [ln for ln in blk.splitlines() if re.match(r"^(AssertionError|\w+Error):", ln)]
        msgs.append({"test": name.group(1) if name else None, "subtest": (re.search(r"\[(.*?)\]", blk.splitlines()[1]) or [None, None])[1] if len(blk.splitlines()) > 1 else None,
                     "error": (err[0][:220] if err else None)})
    return p.returncode, sorted(set(failed)), msgs

def main(ids):
    for mid in ids:
        old, new, what = MUTS[mid]
        f = TREE / DRV
        orig = f.read_bytes()
        kit_orig = {k: (TREE / k).read_bytes() for k in KIT}
        txt = orig.decode("utf-8")
        n = txt.count(old)
        if n != 1:
            print(json.dumps({"id": mid, "what": what, "applied": False, "occurrences": n}), flush=True)
            continue
        t0 = time.time()
        try:
            f.write_text(txt.replace(old, new, 1), encoding="utf-8")
            mk = subprocess.run([sys.executable, MK], cwd=str(TREE), env=env(), capture_output=True, text=True, timeout=120).returncode
            rc, failed, msgs = run_tests()
        finally:
            f.write_bytes(orig)
            for k, b in kit_orig.items():
                (TREE / k).write_bytes(b)
        print(json.dumps({"id": mid, "what": what, "applied": True, "maker_rc": mk, "tests_rc": rc,
                          "result": "KILLED" if rc != 0 else "SURVIVED", "failed": failed, "msgs": msgs[:4],
                          "secs": round(time.time() - t0, 1)}, ensure_ascii=False), flush=True)

if __name__ == "__main__":
    if sys.argv[1:] == ["baseline"]:
        rc, failed, msgs = run_tests()
        print(json.dumps({"id": "BASELINE", "tests_rc": rc, "failed": failed}), flush=True)
    else:
        main(sys.argv[1].split(","))
