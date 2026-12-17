"""Mutation check (v2.3 recheck; v2.2 recheck list M01-M34 + own v2.3 list M35-): one fresh copy of copies/v23 per mutant
(outside the repo), one text replacement in the tool (must occur exactly once), then the ten v2.2 test classes (test_79 ...
test_88) and the three v2.3 classes (test_89 ... test_94) in that copy.  Records which
tests fail and the first assertion line of each, so 'fails for the right reason' can be read off.  Copy removed after."""
import os, re, shutil, subprocess, sys, json, time
BASE = "/tmp/claude-0/s/185331330936/scratchpad/coat_v23_recheck_out"
SRC = f"{BASE}/copies/v23"
MUT = f"{BASE}/mut"
TOOL = "scripts/coating_mpm_stage3b0_r3.py"
CLASSES = ["StepChainSums", "StepChainLinks", "ObserverLeaves", "ReturnLeaves", "EnvChangeAfterToolFix", "LineEnds",
           "ObserverInts", "EnvNotes", "HonestForms", "SuiteRecords"]
TARGETS = ([f"scripts.test_coating_mpm_stage3b0_r3.TestR3V22{c}" for c in CLASSES]
           + [f"scripts.test_coating_mpm_stage3b0_r3.TestR3V23{c}" for c in ("SignalCut", "PerDiskLeaves", "LeafGaps")])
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
    # ---- own v2.3 list (written before reading README section 15) ----
    ("M35", "P201: MemoryError counted as a signal", 'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal", "KeyboardInterrupt")',
     'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal", "KeyboardInterrupt", "MemoryError")'),
    ("M36", "P201: KeyboardInterrupt not a signal", 'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal", "KeyboardInterrupt")',
     'SIGNAL_EXCEPTION_TYPES = ("TerminationSignal",)'),
    ("M37", "P201: waiver also with a core result",
     'if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:',
     'if not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:'),
    ("M38", "P201: prefix condition dropped (j + w_blade without W_b waived too)",
     'if not (bool(at & _STEP_J_FIELDS) and "w_blade" in at and "W_b" not in at):', 'if True:'),
    ("M39", "P201: cut step never removed from the chain reading", 'placed = [x for x in placed if x[0] != sig_step]', 'pass'),
    ("M40", "P201: any phase's ULP ratio waived under a signal", '_counter(st.get("max_at_step")) == sig_step}', 'True}'),
    ("M41", "P201: cut ULP ratio waived without the leaf guard",
     'elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, False):', 'elif path in cut_leaves:'),
    ("M42", "P201: cut ULP ratio read with the clean guard (no waiver)",
     'elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, False):',
     'elif path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, clean):'),
    ("M43", "P201: no fallback when calls is missing", 'return max(steps) if steps else None', 'return None'),
    ("M44", "P201: fallback = first record step", 'return max(steps) if steps else None', 'return min(steps) if steps else None'),
    ("M45", "P201: calls ignored (always the last record step)", '    if calls is not None:\n        return calls\n', ''),
    ("M46", "P202: finite-only rule dropped", 'probs.append("RETURN_RECORD_AT_FINITE_ONLY_LEAF")', 'pass'),
    ("M47", "P202: unseparated rule dropped", 'probs.append("RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF")', 'pass'),
    ("M48", "P202: SEPARATED also treated as unseparated", 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED", "SEPARATED")'),
    ("M49", "P202: UNOBSERVED not covered", 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT")'),
    ("M50", "P202: DOMAIN_EXIT not covered", 'UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")',
     'UNSEPARATED_CATEGORIES = ("ATTACHED", "UNOBSERVED")'),
    ("M51", "P202: component paths (com_v[i]) not covered",
     '_PER_DISK_SEP_LEAF_RE = re.compile(r"per_disk_separation\\[([0-9]+)\\]\\.separation_[a-z_]+(?:\\[[0-9]+\\])?")',
     '_PER_DISK_SEP_LEAF_RE = re.compile(r"per_disk_separation\\[([0-9]+)\\]\\.separation_[a-z_]+")'),
    ("M52", "P202: finite-only widened to every separation_* leaf",
     '_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\\[[0-9]+\\]\\.separation_time")',
     '_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\\[[0-9]+\\]\\.separation_[a-z_]+")'),
    ("M53", "P202: finite-only rule only with a core result",
     'elif isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):',
     'elif core is not None and isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):'),
    ("M54", "P202: unseparated rule ignores r2_return (core_return only)", 'elif unseparated_disk_leaf(core, path):',
     'elif site == "core_return" and unseparated_disk_leaf(core, path):'),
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
json.dump(res, open(f"{BASE}/out/mutations_v23" + ("_" + "_".join(sorted(only)) if only else "") + ".json", "w"), ensure_ascii=False, indent=1)
print("elapsed", round(time.time() - t0, 1))
