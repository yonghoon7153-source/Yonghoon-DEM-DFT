"""Targeted mutants for tool v2.4 bundle 1 (scratch harness; the repository is never modified).
Uses the repository mutation harness helpers (copy tree, block maker, test runner) on a scratch copy; each mutant
replaces exact text (each old string must occur exactly once in its file), the copy's block maker refreshes the pins,
the intended tests run, and the files are restored byte for byte."""
import ast, json, runpy, sys
from pathlib import Path
WT = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
only = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else set()
h = runpy.run_path(str(WT / "docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py"))
D, R, MK, BLK = h["DRV"], h["RUN"], h["MK"], h["BLK"]
assert not dest.exists() or not any(dest.iterdir()), "dest must be empty"
dest.mkdir(parents=True, exist_ok=True)
h["_copy_tree"](dest)
saved = {p: (dest / p).read_bytes() for p in (D, R, MK, BLK)}

A_T = ("test_95_ineligible_second_run_is_tech_tool_at_every_stage", "test_96_eligible_change_is_judged_on_the_new_run",
       "test_97_eligibility_one_function_before_and_after",
       "test_98_another_software_key_without_an_eligible_change_is_tech_tool")
M = [
 ("A01", D, [('    el = env_change_eligibility(inp, accounting=accounting, recorded=True)\n',
              '    el = {"eligible": True, "errors": [], "reason": None}\n')], A_T,
  "post-hoc skips the eligibility call (every recorded change valid)"),
 ("A02", D, [('    a1, a2 = rs[0], rs[1]\n    return _with(a2,',
              '    a1, a2 = rs[0], rs[1]\n    if a1.get("class") == CLASS_FAIL:\n        return _with(a1, n_attempts=2, env_change=True)\n    return _with(a2,')],
  A_T, "old-run selection restored (an old FAIL is picked, v2.3)"),
 ("A03", D, [('            # v2.4 (ratified Q2): a FAIL in another software key without an eligible change no longer stands\n',
              '            if per_arm[aid].get("class") == CLASS_FAIL:\n                continue\n')],
  A_T + ("test_70_record_forms_pins_and_cli_guards",),
  "minority rule: a FAIL in another software key stands again (v2.3)"),
 ("A04", D, [('        return _as_tool(a2, "RERUN_ENV_DIFFERS", **first)',
              '        return a2 if a2.get("class") == CLASS_FAIL else _as_tool(a2, "RERUN_ENV_DIFFERS", **first)')],
  A_T + ("test_75_rerun_in_another_software_environment", "test_86_fail_stands_notes_reach_the_summary"), "pin block: a rerun FAIL in another software key stands again (v2.3)"),
 ("A05", D, [('                errs.append("OLD_RUN_NOT_TECH")', '                pass')], A_T,
  "eligibility: old run without an unresolved TECH accepted"),
 ("A06", D, [('                errs.append("OLD_RUN_TECH_TOOL")', '                pass')], A_T,
  "eligibility: old run with a TECH-tool accepted"),
 ("A07", D, [('        if [_int(a.get("attempt")) for a in atts] != want:', '        if not atts:')], A_T,
  "eligibility: attempts other than exactly 1 / 1 and 2 accepted (attempt limit L357)"),
 ("A08", D, [('        errs.append("FIRST_RUN_PIN_NOT_CURRENT")\n        res.update(errors=errs[:12], guide=RERUN_ENV_GUIDE)\n        return res\n',
              '        pass\n')], A_T, "eligibility: first run in another pin accepted"),
 ("A09", D, [('        if not software_key_complete(k_new) or k_new == k_old:', '        if not software_key_complete(k_new):')],
  A_T, "eligibility: unchanged software key accepted"),
 ("A10", D, [('        if len(reasons) != 1:\n            errs.append("REASONS_DIFFER")', '        if not reasons:\n            errs.append("REASONS_DIFFER")')],
  A_T, "eligibility: two different reasons accepted"),
 ("A11", D, [('        if not base["allowed"]:\n            errs.append(str(base["reason"]))\n', '        pass\n')], A_T,
  "pre-check: plan_env_change_rerun (attempt limit) refusal ignored"),
 ("A12", D, [('                fin = _as_tool(resolve_arm(res), f"ENV_CHANGE_NOT_ELIGIBLE_{code}", env_change_errors=plan["errors"])',
              '                fin = resolve_arm(res)')], A_T, "not eligible no longer marks the arms TECH-tool"),
 ("A13", D, [('    if any(k not in arms for k in inp):\n        errs.append("UNEXPECTED_ARM_FOLDER")\n', '')], A_T,
  "eligibility: folder outside the nine arms not checked"),
 ("A14", D, [('            errs.append(f"REASON_ON_FIRST_RUN:{sp[\'tag\']}")', '            pass')], A_T,
  "eligibility: a reason on a first run accepted"),
 ("A15", D, [('        if len(new_pins) != 1 or not all(_is_hex64(p) for p in new_pins):', '        if not new_pins:')], A_T,
  "eligibility: second runs in different pins accepted"),
 ("A16", D, [('        out["environment_change"] = history   # v2.4: history only (classes · codes · sha256), never read by the verdict',
              '        pass')], A_T, "TECH summary: the history section dropped"),
 ("A17", D, [('"reason": _norm_reason(rsn) if ok_rsn else None}', '"reason": None if rsn is None else _norm_reason(rsn)}')], A_T,
  "history: the reason echoed in any form (the 66264f8f8 behaviour)"),
 ("D01", R, [('        acc="$(exact_state "$acc_line" || true)"', '        acc="$(printf \'%s\' "$acc_line" | awk \'{print $1}\' | tr -cd \'A-Z_\')"')],
  ("test_100_accounting_state_field_read_exactly",), "sacct: first word filtered by tr -cd (v2.3)"),
 ("D02", R, [('        if [ "${q_n:-0}" -eq 1 ] && q="$(exact_state "$q_line")"; then',
              '        if q="$(printf \'%s\' "$q_line" | awk \'{print $1}\' | tr -cd \'A-Z_\')" && known_state "$q"; then')],
  ("test_101_queue_state_exact_and_probe_status_display_only",), "squeue: first word filtered by tr -cd (v2.3)"),
 ("D03", R, [('    s="${s%|}"', '    s="${s%%[^A-Z_]*}"')], ("test_100_accounting_state_field_read_exactly",),
  "exact_state: anything after the leading capitals dropped"),
 ("D04", R, [('                ""|*[^0123456789]*)\n', '                "")\n')], ("test_100_accounting_state_field_read_exactly",),
  "exact_state: CANCELLED by <non-digits> accepted"),
 ("D05", R, [('"${q_n:-0}" -eq 1', '"${q_n:-0}" -ge 1')], ("test_101_queue_state_exact_and_probe_status_display_only",),
  "squeue: several lines accepted (first used)"),
 ("F01", D, [('    errs.extend(summary_run_field_problems(summary))\n', '')], ("test_102_summary_run_fields_have_their_written_form",),
  "verify_summary ignores the run-field forms"),
 ("F02", D, [('        if not (isinstance(e, dict) and set(e) == set(ENV_RECORD_FIELDS)):',
              '        if not (isinstance(e, dict) and set(ENV_RECORD_FIELDS) <= set(e)):')],
  ("test_102_summary_run_fields_have_their_written_form",), "env run field: extra keys allowed"),
 ("F03", D, [('set(c) == {"files", "frozen_pins_ok"}', '{"files", "frozen_pins_ok"} <= set(c)')],
  ("test_102_summary_run_fields_have_their_written_form",), "code_sha256 run field: extra keys allowed"),
 ("F04", D, [('        if not (type(w) is int and w >= 0):', '        if not isinstance(w, (int, float)):')],
  ("test_102_summary_run_fields_have_their_written_form",), "wall_s: any number"),
 ("F05", D, [('            fin = _as_tool(fin, "ENV_KEY_FIELD_FORM")   # v2.4 (R3V23-P202): a structured TECH, not a TypeError',
              '            pass')], ("test_103_env_key_field_forms_are_a_structured_tech_hold",),
  "resolve_suite: malformed software field not marked"),
 ("F06", D, [('    if not isinstance(k, dict) or not env_key_fields_wellformed(k):\n        return None',
              '    if not isinstance(k, dict):\n        return None')], ("test_103_env_key_field_forms_are_a_structured_tech_hold",),
  "software_key: field form unchecked (an unhashable value reaches the set)"),
 ("H01", D, [('    if key_bad:\n        errs.append(f"ENV_KEY_INCOMPLETE:', '    if False and key_bad:\n        errs.append(f"ENV_KEY_INCOMPLETE:')],
  ("test_104_check_stops_on_an_incomplete_environment_key",), "--check ignores the environment key (v2.3)"),
 ("H02", D, [('            ok = isinstance(v, str) and bool(v.strip()) and "미기록" not in v', '            ok = isinstance(v, str) and bool(v.strip())')],
  ("test_104_check_stops_on_an_incomplete_environment_key",), "key stop: '미기록' accepted"),
 ("H03", D, [('            ok = isinstance(v, str) and bool(v.strip()) and "미기록" not in v',
              '            ok = v is not None and bool(str(v).strip()) and "미기록" not in str(v)')],
  ("test_104_check_stops_on_an_incomplete_environment_key",), "key stop: other types accepted"),
 ("H04", R, [('    echo "  FAIL driver --check (rc=${chk_rc} ${chk_ok})"', '    echo "  FAIL driver --check (rc=${chk_rc})"')],
  ("test_104_check_stops_on_an_incomplete_environment_key",), "runner: the refused check line no longer names the fields"),
 ("H05", D, [('("CHECK_R3_STOP_ENV_KEY" if (key_bad and len(errs) == 1) else "CHECK_R3_FAIL")', '"CHECK_R3_FAIL"')],
  ("test_104_check_stops_on_an_incomplete_environment_key",), "--check: no stop status (generic FAIL)"),
 ("G01", D, [('    if type(d.get("probe_seed")) is not int or d.get("probe_seed") != PROBE_SEED:',
              '    if type(d.get("probe_seed")) not in (float,int) or d.get("probe_seed") != PROBE_SEED:')],
  ("test_105_launch_probe_read_refuses_float_seed_and_non_positive_memory",), "Codex L4188: float seed accepted"),
 ("G02", D, [('            mem = float(slurm_mem_gb) if slurm_mem_gb is not None else float(st_m)',
              '            mem = abs(float(slurm_mem_gb)) if slurm_mem_gb is not None else float(st_m)')],
  ("test_105_launch_probe_read_refuses_float_seed_and_non_positive_memory",), "Codex L4208: negative memory accepted"),
]
if "BASE" in only or not only:
    allt = tuple(sorted({t for m in M for t in m[3]}))
    rc, secs, tail = h["_run_tests"](dest, allt, 3600)
    print(json.dumps({"id": "BASE", "rc": rc, "secs": round(secs, 1), "tests": len(allt), "tail": tail}, ensure_ascii=False), flush=True)
for mid, path, pairs, tests, what in M:
    if only and mid not in only:
        continue
    text = saved[path].decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (mid, old[:60], text.count(old))
        text = text.replace(old, new, 1)
    if path == D:
        ast.parse(text)
    (dest / path).write_bytes(text.encode("utf-8"))
    mk = h["_maker"](dest)
    rc, secs, tail = h["_run_tests"](dest, tests, 1800)
    print(json.dumps({"id": mid, "file": path, "what": what, "maker_rc": mk, "killed": rc != 0, "rc": rc,
                      "secs": round(secs, 1), "tests": [t.split("_")[1] for t in tests], "tail": tail}, ensure_ascii=False), flush=True)
    for p, blob in saved.items():
        (dest / p).write_bytes(blob)
