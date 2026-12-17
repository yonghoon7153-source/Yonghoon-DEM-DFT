"""Mutation check of the v2.2 changes (the v2.2 recheck's own list M01-M34, unchanged), rerun on tool v2.3: one fresh
copy of copies/v23f per mutant (outside the repo), one text replacement in the tool (must occur exactly once), then the
ten v2.2 test classes (test_79 ... test_88) and the three v2.3 classes (test_89 ... test_94) in that copy.  Records which
tests fail and the first assertion line of each, so 'fails for the right reason' can be read off.  Copy removed after."""
import os, re, shutil, subprocess, sys, json, time
BASE = "<scratch>/coat_v23_out"
SRC = f"{BASE}/copies/v23f"
MUT = f"{BASE}/mut_recheck_list"
TOOL = "scripts/coating_mpm_stage3b0_r3.py"
CLASSES = ["StepChainSums", "StepChainLinks", "ObserverLeaves", "ReturnLeaves", "EnvChangeAfterToolFix", "LineEnds",
           "ObserverInts", "EnvNotes", "HonestForms", "SuiteRecords"]
TARGETS = [f"scripts.test_coating_mpm_stage3b0_r3.TestR3V22{c}" for c in CLASSES] + \
    [f"scripts.test_coating_mpm_stage3b0_r3.TestR3V23{c}" for c in ("SignalCut", "PerDiskLeaves", "LeafGaps")]
ENV = dict(os.environ, S3R3_SKIP_HEAVY="1", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
           MKL_NUM_THREADS="1")

M = [
    ("M01", "N1 chain: no STEP_CHAIN_NO_W_B", 'probs.append("STEP_CHAIN_NO_W_B")', 'pass'),
    ("M02", "N1 chain: no STEP_CHAIN_NO_W_BLADE", 'probs.append("STEP_CHAIN_NO_W_BLADE")', 'pass'),
    ("M03", "N1 sums: no observed-sum check", 'probs.append("W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE")', 'pass'),
    ("M04", "N1 sums: no kernel-sum check", 'probs.append("W_BLADE_NONFINITE_BUT_KERNEL_SUM_FINITE")', 'pass'),
    ("M05", "N1 sums: kernel check needs ALL three sums finite (any -> all)",
     'any(ls.get(k) is not None for k in KERNEL_BLADE_SUMS)', 'all(ls.get(k) is not None for k in KERNEL_BLADE_SUMS)'),
    ("M06", "N1 chain: located-failure waiver dropped", 'if st in waived or st == cut:', 'if st == cut:'),
    ("M07", "N1 chain: cap cut dropped", 'last_step if n_step >= NONFINITE_CAP else None', 'None'),
    ("M08", "N1 chain: cap cut off by one (> instead of >=)", 'last_step if n_step >= NONFINITE_CAP else None',
     'last_step if n_step > NONFINITE_CAP else None'),
    ("M09", "N1 located: KE frame read error not counted", 'if me + ie != len(xf) + ke_read:', 'if me + ie != len(xf):'),
    ("M10", "N1 chain: W_b not an upstream of w_blade", '_STEP_W_UPSTREAM = frozenset({"j_bn", "j_bt", "K_before", "K_after", "W_b"})',
     '_STEP_W_UPSTREAM = frozenset({"j_bn", "j_bt", "K_before", "K_after"})'),
    ("M11", "N1 sums: only NaN w_blade counts (+inf not)", 'kind in ("nan", "+inf")', 'kind == "nan"'),
    ("M12", "N1 sums: -inf w_blade also counts (honest finite sums flagged)", 'kind in ("nan", "+inf")', 'kind in ("nan", "+inf", "-inf")'),
    ("M13", "N1 sums: observed check ignores the waiver", 'any(st not in waived for st in hits)', 'bool(hits)'),
    ("M14", "N1 iii: observer ANY list drops ratio_max_b", 'r"sum_pos_blade_observed|ratio_max_b"', 'r"sum_pos_blade_observed"'),
    ("M15", "N1 iii: max_jbn allowed without a positive j_bn", 'return _obs_count(st, "n_jbn_positive") >= 1',
     'return _obs_count(st, "n_jbn_positive") >= 0'),
    ("M16", "N1 iii: ULP ratio needs kb > 0 even when not clean", 'return (not clean) or (kb is not None and kb > 0.0)',
     'return (kb is not None and kb > 0.0)'),
    ("M17", "N1 iii: P_dwell allowed from the first DWELL call",
     'return n_dw is not None and _obs_count(per.get("DWELL"), "calls") >= dwell_window_first_step(n_dw)',
     'return n_dw is not None and _obs_count(per.get("DWELL"), "calls") >= 1'),
    ("M18", "N1 iii: KE ratio allowed whatever the status", 'return obs.get("ke_status") == "OK"', 'return True'),
    ("M19", "N1 iii: leaf check not called", 'elif not observer_leaf_can_be_nonfinite(obs, path, phases, clean):',
     'elif False:'),
    ("M20", "N1 iv: domain_exit_info sub-paths not covered", 're.compile(r"domain_exit_info(?:[.\\[].*)?", re.S)',
     're.compile(r"domain_exit_info")'),
    ("M21", "N1 iv: per-disk com_v / exit fields not covered", 'r"|separation_com_v|exit_step|exit_phase)"', 'r")"'),
    ("M22", "N1 iv: non-float check not called", 'if isinstance(path, str) and any(rx.fullmatch(path) for rx in _NON_FLOAT_RETURN_LEAF_RE):',
     'if False:'),
    ("M23", "N5: bool accepted as int", 'return not ((nullable and v is None) or type(v) is int)',
     'return not ((nullable and v is None) or isinstance(v, int))'),
    ("M24", "N5: check not called", 'tool.extend(observer_int_problems(obs))', 'pass'),
    ("M25", "N2: first-run pin check dropped", 'errs.append("FIRST_RUN_PIN_NOT_CURRENT")', 'pass'),
    ("M26", "N2: rerun hint always points to --env-change-check",
     'if env_change_allowed_now(arms_input, accounting=accounting, pin=cur).get("allowed"):', 'if True:'),
    ("M27", "N2: CLI env-change-check prints no guide", '+ (f" guide={res[\'guide\']}" if res.get("guide") else ""))', ')'),
    ("M28", "N4: domain_exit_info normal null back to $", 're.compile(r"^domain_exit_info\\Z")', 're.compile(r"^domain_exit_info$")'),
    ("M29", "N4: per-disk message back to $", '_PER_DISK_MSG = re.compile(r"^invalid per-disk input at disk ([0-6])\\Z")',
     '_PER_DISK_MSG = re.compile(r"^invalid per-disk input at disk ([0-6])$")'),
    ("M30", "N4: lattice message back to $", 're.compile(r"^non-finite (xy|jn)\\Z")', 're.compile(r"^non-finite (xy|jn)$")'),
    ("M31", "N6: env_change_note dropped", '_ENV_NOTE_KEYS = ("rerun_env_note", "env_change_note", "env_note")',
     '_ENV_NOTE_KEYS = ("rerun_env_note", "env_note")'),
    ("M32", "N6: notes not in evaluate_r3 arms", '**_env_notes(f)} for aid, f in per_arm.items()},', '} for aid, f in per_arm.items()},'),
    ("M33", "N6: notes not in the TECH summary arms", '**_env_notes(fin),   # v2.2 (N6)', '# v2.2 (N6) removed'),
    ("M34", "N4: T_coh normal null back to $", 're.compile(r"^adhesion\\.(T_coh|T_coh_over_dt_eff)\\Z")',
     're.compile(r"^adhesion\\.(T_coh|T_coh_over_dt_eff)$")'),
]


def run_tests(root):
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", *TARGETS], cwd=root, env=ENV, capture_output=True,
                       text=True, timeout=900)
    out = p.stdout + p.stderr
    failed = re.findall(r"^(?:FAIL|ERROR): (test_\w+)", out, re.M)
    # first assertion / exception line after each failure header
    reasons = []
    for blk in re.split(r"^={50,}$", out, flags=re.M)[1:]:
        m = re.search(r"^(?:FAIL|ERROR): (test_\w+).*?$", blk, re.M)
        lines = [ln for ln in blk.splitlines() if re.match(r"^(AssertionError|\w+Error|\w+Exception)", ln)]
        sub = re.search(r"\((?:scripts\.[\w.]+)\) \[(.*?)\]", blk)
        reasons.append({"test": m.group(1) if m else None, "subtest": sub.group(1)[:120] if sub else None,
                        "msg": (lines[0][:240] if lines else None)})
    summ = re.search(r"^(OK.*|FAILED.*)$", out, re.M)
    return {"rc": p.returncode, "failed": sorted(set(failed)), "summary": summ.group(1) if summ else None,
            "reasons": reasons[:4]}


os.makedirs(MUT, exist_ok=True)
res = {}
t0 = time.time()
ctl = f"{MUT}/CONTROL"
shutil.rmtree(ctl, ignore_errors=True)
shutil.copytree(SRC, ctl, symlinks=True)
res["CONTROL"] = run_tests(ctl)
shutil.rmtree(ctl)
print("CONTROL", json.dumps(res["CONTROL"], ensure_ascii=False), flush=True)
only = set(sys.argv[1:])
for mid, desc, old, new in M:
    if only and mid not in only:
        continue
    d = f"{MUT}/{mid}"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(SRC, d, symlinks=True)
    p = f"{d}/{TOOL}"
    s = open(p, encoding="utf-8").read()
    n = s.count(old)
    if n != 1:
        res[mid] = {"desc": desc, "APPLY_ERROR": f"occurs {n} times"}
        print(mid, "APPLY_ERROR", n, flush=True)
        shutil.rmtree(d)
        continue
    open(p, "w", encoding="utf-8").write(s.replace(old, new))
    r = run_tests(d)
    r["desc"] = desc
    res[mid] = r
    shutil.rmtree(d)
    print(mid, json.dumps(r, ensure_ascii=False), flush=True)
json.dump(res, open(f"{BASE}/out_v23/mutations_v23.json", "w"), ensure_ascii=False, indent=1)
print("elapsed", round(time.time() - t0, 1))
