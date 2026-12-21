#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.6 (record-form check: RC5-01 = R3RC5-P101 · RC5-02 = R3RC5-P102 · RC5-03 =
R3RC5-P103 · the P3 note; DEVELOPMENT_DATA_ONLY, tests only).

Two lists.  V01-V20 · K01-K05 = the v2.5 list (docs/reviews/coating_stage3b0_r3_run_20261216/v25/mutants_v25.py, same
old / new text) applied again to the v2.6 tool - each target text still occurs once in v2.6; V runs the v2.5 tests,
K runs the v2.5 key tests plus the v2.6 key tests test_123 · test_124 (the v2.6 key check sits in the same function).
N00 = a neutral comment on one line (control: it must survive; the line count stays, so the citation test test_125 must
not fail).  W01-W33 = the v2.6 form check: each deletes or weakens one rule, one of the three readers or the key check
(the tests must fail for that rule), or makes a rule stricter than the writer (then an honest control must fail).  Every
W mutation replaces one line by one line, so the writer lines that RECORD_WRITER_LINES cites keep their numbers and
test_125 (citation drift) cannot decide a W kill - a W kill that names test_125 is reported, not counted as a reason.

Each mutation is made in a scratch copy made by the r3 mutation harness (mutation/run_mutations.py: _copy_tree · _env ·
_clear_pyc · _maker · _test_ids); the copy's generator is re-run (the runner pins follow the mutated tool, so a pin check
never decides), the tests named for the mutation run, and the copy is restored byte for byte.  killed = the tests fail;
the failing sub-tests and assertion lines are kept so the reason can be read.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v26/mutants_v26.py --dest <empty scratch folder> [--only W01,V04]

The repository itself is never written.  Output: one JSON line per mutation, repository-relative paths only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import runpy
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = runpy.run_path(str(HERE.parent / "mutation" / "run_mutations.py"))
ROOT, DRV, RUN, BLK, MK = H["ROOT"], H["DRV"], H["RUN"], H["BLK"], H["MK"]

T01 = ("test_116_locked_core_exception_place_on_the_phase_schedule", "test_117_signal_and_writer_forms_without_records",
       "test_107_record_identity_reason_order_uniqueness_site_key")
T02 = ("test_118_env_change_key_uses_the_tool_key_rule", "test_119_runner_guards_refuse_a_whitespace_only_key_change")
# v2.6 adds the key-form check to the same eligibility function (env_change_eligibility (6)), so the K mutants also
# run the v2.6 key tests
T02K = T02 + ("test_123_env_change_key_of_the_writer_form", "test_124_runner_guards_refuse_a_key_of_another_form")
T26 = ("test_117_signal_and_writer_forms_without_records", "test_120_observer_counters_of_the_writer_form",
       "test_121_one_counter_check_at_the_three_readers", "test_122_exception_frame_cause_and_locked_core_forms",
       "test_123_env_change_key_of_the_writer_form", "test_124_runner_guards_refuse_a_key_of_another_form",
       "test_125_record_form_rules_cite_their_writer_lines", "test_126_record_form_problems_unit")

# (id, old, new, tests, what) - every mutation is in the tool (DRV)
V25: list[tuple[str, str, str, tuple[str, ...], str]] = [
    ("V01", '        probs.append("FIRST_REPO_LINE")', "        pass", T01, "RC4-01 guard FIRST_REPO_LINE deleted"),
    ("V02", '            probs.append("TIMING")', "            pass", T01, "RC4-01 guard TIMING deleted"),
    ("V03", '            probs.append("PLACE_OUTSIDE_STEP")', "            pass", T01, "RC4-01 guard PLACE_OUTSIDE_STEP deleted"),
    ("V04", '                probs.append("PRE_STEP_OBSERVER_CALLS")', "                pass", T01,
     "RC4-01 guard PRE_STEP_OBSERVER_CALLS deleted"),
    ("V05", '            vals.extend(cbp.values() if isinstance(cbp, dict) else ())', "            pass", T01,
     "RC4-01 PRE_STEP_OBSERVER_CALLS: per-phase calls no longer read"),
    ("V06", '            vals = [observer.get("real_projection_calls"), observer.get("extra_observation_calls")]',
     '            vals = [observer.get("real_projection_calls")]', T01,
     "RC4-01 PRE_STEP_OBSERVER_CALLS: extra KE reads no longer read"),
    ("V07", '        probs.append("IN_STEP_FORM")\n        return probs\n', "        pass\n", T01,
     "RC4-01 guard IN_STEP_FORM deleted (the place check alone decides)"),
    ("V08", '        probs.append("IN_STEP_PLACE")', "        pass", T01, "RC4-01 guard IN_STEP_PLACE deleted"),
    ("V09", "asynchronous=classify_exception(ex) != CLASS_TECH_ARM)", "asynchronous=True)", T01,
     "RC4-01 strict set for TECH-arm dropped (a synchronous exception gets the asynchronous places)"),
    ("V10", "asynchronous=classify_exception(ex) != CLASS_TECH_ARM)", "asynchronous=False)", T01,
     "RC4-01 asynchronous places dropped for signals (honest controls must fail)"),
    ("V11", "{loc for loc in (locate_step(phases, sd + 1), locate_step(phases, sd)) if loc is not None}",
     "{loc for loc in (locate_step(phases, sd),) if loc is not None}", T01,
     "RC4-01 honest form 1 locate(steps_done + 1) dropped (honest controls must fail)"),
    ("V12", "{loc for loc in (locate_step(phases, sd + 1), locate_step(phases, sd)) if loc is not None}",
     "{loc for loc in (locate_step(phases, sd + 1),) if loc is not None}", T01,
     "RC4-01 honest form 2 locate(steps_done) dropped (honest controls must fail)"),
    ("V13", "            out.add((name, last))                       # (3) and (4)", "            pass", T01,
     "RC4-01 honest forms 3 and 4 (phase preparation lines) dropped (honest controls must fail)"),
    ("V14", "                    out.add((table[i + 1][0], st - lo))  # (5) next phase unpacked before the early-stop break",
     "                    pass", T01, "RC4-01 honest form 5 (next phase before the early-stop break) dropped"),
    ("V15", "            out.add((None, None))                       # (5) loop head", "            pass", T01,
     "RC4-01 honest form 5 (loop head before the first unpack) dropped"),
    ("V16", '        for code in exception_place_problems(ex, phases, observer=rec.get("observer"), recs=ok_recs):\n'
            '            tool.append(f"{EXCEPTION_PLACE_PREFIX}:{code}")\n',
     "", T01, "RC4-01 receipt-path call deleted"),
    ("V17", '        for code in exception_place_problems(rr.get("exception"), spec.get("phases") if isinstance(spec, dict) else None,\n'
            '                                             bare_memory_ok=rr.get("cause") == "MEMORY"):\n'
            '            tool.append(f"{EXCEPTION_PLACE_PREFIX}:{code}")\n',
     "", T01, "RC4-01 run-record-only call deleted"),
    ("V18", 'bare_memory_ok=rr.get("cause") == "MEMORY"):', "bare_memory_ok=False):", T01,
     "RC4-01 the worker's bare MemoryError run record no longer exempt (honest control must fail)"),
    ("V19", 'and not isinstance(ex.get("python_cause_type"), str) \\', "and True \\", T01,
     "RC4-01 chained-cause end evidence dropped (honest control must fail)"),
    ("V20", 'and not any(isinstance(r, dict) and r.get("site") == "core_return" for r in recs or ()):', "and True:", T01,
     "RC4-01 core-return-record end evidence dropped (honest control must fail)"),
    ("K01", "    return not set(env_key_problems(k)) & set(SOFTWARE_KEY_FIELDS)\n",
     '    return all(v not in (None, "", ()) for v in sk)\n', T02K,
     "RC4-02 software_key_complete back to the v2.4 rule (env_key_problems no longer reused)"),
    ("K02", "        if not software_key_complete(k_new) or not software_key_complete(k_old) \\",
     "        if not software_key_complete(k_new) \\", T02K, "RC4-02 old-key completeness deleted"),
    ("K03", "                or software_key_norm(k_new) == software_key_norm(k_old):", "                or k_new == k_old:", T02K,
     "RC4-02 whitespace normalisation deleted (raw equality as in v2.4)"),
    ("K04", '    return "".join(sk.split()) if isinstance(sk, str) else sk', "    return sk.strip() if isinstance(sk, str) else sk",
     T02K, "RC4-02 normalisation weakened to leading / trailing blanks only"),
    ("K05", "        return tuple(software_key_norm(v) for v in sk)",
     '        return tuple(("".join(v.split()) if isinstance(v, str) else v) for v in sk)', T02K,
     "RC4-02 normalisation no longer enters the BLAS version parts"),
]

W26: list[tuple[str, str, str, tuple[str, ...], str]] = [
    ("N00", "def on_step_lost(obs: Any, phases: Any) -> dict[str, int]:",
     "def on_step_lost(obs: Any, phases: Any) -> dict[str, int]:  # neutral", T26,
     "neutral comment on one line (control: must survive)"),
    # --- RC5-01: the three readers and the counter rules
    ("W01", '        tool.extend(f"OBSERVER_COUNTERS_INVALID:{f}" for f in record_form_problems("observer", obs))',
     "        pass", T26, "RC5-01 classify stage 4: the form check deleted"),
    ("W02", '        probs.append("OBSERVER_COUNTERS_INVALID:real_projection_calls")', "        pass", T26,
     "RC5-01 IN_STEP binding (calls <= steps done): the form check deleted"),
    ("W03", '            if record_form_problems("observer", observer) or any(v != 0 for v in vals):',
     "            if any(v != 0 for v in vals):", T26,
     "RC5-01 PRE_STEP guard: the form check deleted (raw != 0 only)"),
    ("W04", '            if record_form_problems("observer", observer) or any(v != 0 for v in vals):',
     "            if any(_counter(v) not in (None, 0) for v in vals):", T26,
     "RC5-01 PRE_STEP guard back to v2.5 (a counter of another form read as 0)"),
    ("W05", "    return field in rec and _counter(rec[field]) is not None",
     "    return field in rec and type(rec[field]) is int and rec[field] >= 0", T26, "RC5-01 counter rule: the cap dropped"),
    ("W06", "    return field in rec and _counter(rec[field]) is not None",
     "    return field not in rec or _counter(rec[field]) is not None", T26, "RC5-01 counter rule: an absent counter accepted"),
    ("W07", "    return isinstance(t, dict) and all(isinstance(k, str) and _counter(v) is not None for k, v in t.items())",
     "    return not isinstance(t, dict) or all(isinstance(k, str) and _counter(v) is not None for k, v in t.items())", T26,
     "RC5-01 calls_by_phase rule: a table that is not a dict accepted"),
    ("W08", "    return isinstance(t, dict) and all(isinstance(k, str) and _counter(v) is not None for k, v in t.items())",
     "    return isinstance(t, dict) and all(_counter(v) is not None for k, v in t.items())", T26,
     "RC5-01 calls_by_phase rule: the phase-name (str) key form dropped"),
    ("W30", "    return field in rec and _counter(rec[field]) is not None",
     "    return field in rec and _counter(rec[field]) not in (None, 0)", T26,
     "RC5-01 counter rule stricter than the writer: 0 refused (honest controls must fail)"),
    # --- RC5-02 and the P3 note: the exception record form
    ("W09", '    return isinstance(mod, str) and mod != "" and line is not None and fn is not None', "    return True", T26,
     "RC5-02 frame rule: a partly filled frame accepted"),
    ("W29", "    if mod is None and line is None and fn is None:", "    if False:", T26,
     "RC5-02 frame rule stricter than the writer: the all-None frame refused (honest controls must fail)"),
    ("W10", "        return isinstance(fn, str) and fn in module_code_names(mod)", "        return _name_form(fn)", T26,
     "P3 function rule: a locked file's code-object names dropped (name form only)"),
    ("W11", "    return isinstance(fn, str) and (fn in _SYNTHETIC_CODE_NAMES or _name_form(fn))", "    return isinstance(fn, str)",
     T26, "P3 function rule: the name form dropped for a file that is not locked"),
    ("W27", '_SYNTHETIC_CODE_NAMES = frozenset({"<module>", "<lambda>", "<genexpr>", "<listcomp>", "<setcomp>", "<dictcomp>"})',
     "_SYNTHETIC_CODE_NAMES = frozenset()", T26,
     "P3 function rule stricter than the writer: synthetic names refused on a file that is not locked (honest controls must fail)"),
    ("W28", "                    names.add(synthetic[type(node)])", "                    pass", T26,
     "P3 function rule stricter than the writer: a locked file's lambda / genexpr / comprehension names dropped"),
    ("W12", "    return rec[field] is (isinstance(mod, str) and mod in LOCKED_CORE_FILES)",
     "    return isinstance(rec[field], bool)", T26, "P3 locked_core rule: the value no longer tied to the module"),
    ("W13", "        return mod is None   # only the worker's bare MemoryError record has no locked_core (and no module)",
     "        return True", T26, "P3 locked_core rule: an absent locked_core accepted next to a module"),
    ("W31", "        return mod is None   # only the worker's bare MemoryError record has no locked_core (and no module)",
     "        return False", T26,
     "P3 locked_core rule stricter than the writer: the bare MemoryError record refused (honest controls must fail)"),
    ("W14", "    return v is None or _name_form(v)", "    return v is None or isinstance(v, str)", T26,
     "RC5-02 cause type rule: any string accepted"),
    ("W32", "    return v is None or _name_form(v)", "    return _name_form(v)", T26,
     "RC5-02 cause type rule stricter than the writer: None refused (honest controls must fail)"),
    ("W15", '    return isinstance(v, str) and v.isidentifier() and unicodedata.normalize("NFKC", v) == v',
     "    return isinstance(v, str) and v.isidentifier()", T26, "RC5-02 / P3 name form: the NFKC test dropped"),
    ("W16", '    probs.extend(f.upper() for f in record_form_problems("exception", ex))   # v2.6 (R3RC5-P102 · P3 note)',
     "    pass", T26, "RC5-02 / P3 exception place: the record-form call deleted (records with a valid timing)"),
    ("W17", "            probs.extend(f.upper() for f in record_form_problems(\"exception\", ex))   # v2.6: the bare record's form",
     "            pass", T26, "RC5-02 / P3 exception place: the bare MemoryError record's form call deleted"),
    ("W18", "    if isinstance(mod, str) and mod in LOCKED_CORE_FILES:   # v2.6: a non-str module = no file",
     "    if mod in LOCKED_CORE_FILES:", T26, "classify_exception: the non-str module guard removed (v2.5 TypeError)"),
    ("W26", "        return [field for _kind, field, _rule, _w in rows]", "        return []", T26,
     "record_form_problems: a record that is not a table passes"),
    # --- RC5-03: the software key of the environment change
    ("W19", "            errs.extend(software_key_change_problems(k_old, k_new))", "            pass", T26,
     "RC5-03 env change: the key-form check deleted"),
    ("W20", '            folded.append(tuple(v.lower() if f == "blas_name" and isinstance(v, str) else v for f, v in rec.items()))',
     "            folded.append(tuple(rec.values()))", T26, "RC5-03 env change: the BLAS name compared with case"),
    ("W33", "    if not errs and len(folded) == 2 and folded[0] == folded[1]:", "    if False:", T26,
     "RC5-03 env change: the case-folded equal-key decision deleted"),
    ("W21", '_PYTHON_VERSION_RE = re.compile(r"[0-9A-Za-z_.+]+")      # CPython platform._sys_version: r\'([\\w.+]+)\' under re.ASCII',
     '_PYTHON_VERSION_RE = re.compile(r"[\\w.+]+")', T26,
     "RC5-03 python version rule: Unicode \\w (platform's pattern without re.ASCII)"),
    ("W23", '_NUMPY_VERSION_RE = re.compile(r"[0-9A-Za-z.+!_-]+")     # [추정] PEP 440 version text',
     '_NUMPY_VERSION_RE = re.compile(r"\\S+")', T26, "RC5-03 numpy version rule: any non-blank text"),
    ("W24", '_BLAS_NAME_RE = re.compile(r"[0-9A-Za-z._+-]+")          # [추정] numpy build-dependency names (meson)',
     '_BLAS_NAME_RE = re.compile(r"\\S+")', T26, "RC5-03 BLAS name rule: any non-blank text"),
    ("W22", '_BLAS_PART_RE = re.compile(r"[\\x21-\\x2a\\x2c\\x2f-\\x7e]+")  # visible ASCII without the split characters \'.\', \'+\', \'-\'',
     '_BLAS_PART_RE = re.compile(r"[\\x21-\\x7e]+")', T26, "RC5-03 BLAS part rule: the split characters '.', '+', '-' accepted"),
    ("W25", "        n = software_key_norm(k)", "        n = k", T26,
     "RC5-03 key form read before whitespace removal (stricter than v2.5: honest controls must fail)"),
]

MUTATIONS = V25 + W26


def _run(dest: Path, tests: tuple[str, ...], timeout: float) -> dict:
    ids = H["_test_ids"](dest, tests)
    t0 = time.perf_counter()
    try:
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", *ids], cwd=str(dest), env=H["_env"](),
                           capture_output=True, text=True, timeout=timeout)
        rc, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        rc, out = 124, "TIMEOUT"
    out = out.replace(str(dest), "<tree>")
    fails = [ln for ln in out.splitlines() if ln.startswith(("FAIL:", "ERROR:"))]
    labels = []
    for ln in fails:
        m = re.search(r"\.(test_\d+)\w*\) \[(.*)\]\s*$", ln) or re.search(r"\.(test_\d+)\w*\) (\(.*\))\s*$", ln) \
            or re.search(r"\.(test_\d+)\w*\)\s*$", ln)
        labels.append(f"{m.group(1)} [{m.group(2)}]" if (m and m.lastindex == 2) else (m.group(1) if m else ln[:120]))
    asserts = []
    for ln in out.splitlines():
        if ln.startswith(("AssertionError", "TypeError", "KeyError", "ValueError", "AttributeError", "NameError")):
            s = ln[:200]
            if s not in asserts:
                asserts.append(s)
    pin = [ln for ln in out.splitlines()
           if re.search(r"FAIL sha256 mismatch|FAIL missing pinned file|STOP code pins|\bCODE_PINS\b|frozen pins", ln)][:3]
    ran = [ln for ln in out.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]
    tests_failed = sorted({lab.split(" ")[0] for lab in labels})
    return {"rc": rc, "seconds": round(time.perf_counter() - t0, 1), "n_fail": len(fails), "tests_failed": tests_failed,
            "failing": labels[:16], "assertions": asserts[:8], "pin_lines": pin, "ran": " | ".join(ran)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="coating r3 v2.6 mutation check (scratch copy only)")
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--only", type=str, default="")
    ap.add_argument("--timeout", type=float, default=1800.0)
    a = ap.parse_args(argv)
    dest = a.dest.resolve()
    if dest.exists() and any(dest.iterdir()):
        print("STOP --dest must be empty or absent")
        return 2
    if ROOT.resolve() in (dest, *dest.parents):
        print("STOP --dest must be outside the repository")
        return 2
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"
    dest.mkdir(parents=True, exist_ok=True)
    H["_copy_tree"](dest)
    want = {x.strip() for x in a.only.split(",") if x.strip()}
    muts = [m for m in MUTATIONS if not want or m[0] in want]
    src0 = (dest / DRV).read_text(encoding="utf-8")
    for mid, old, new, _tests, _what in muts:
        if mid.startswith(("W", "N")) and old.count("\n") != new.count("\n"):
            print(f"STOP {mid}: a W / N mutation must keep the line count (writer-line citations)")
            return 2
    all_tests = tuple(sorted({t for m in muts for t in m[3]}))
    base = _run(dest, all_tests, a.timeout)
    print(json.dumps({"baseline": base}, ensure_ascii=False), flush=True)
    if base["rc"] != 0:
        print("STOP baseline tests fail in the scratch copy")
        return 2
    saved = {rel: (dest / rel).read_bytes() for rel in (DRV, RUN, BLK, MK)}
    results = []
    for mid, old, new, tests, what in muts:
        p = dest / DRV
        src = p.read_text(encoding="utf-8")
        if src != src0 or src.count(old) != 1:
            results.append({"id": mid, "what": what, "result": f"NOT_APPLIED_COUNT_{src.count(old)}"})
            print(json.dumps(results[-1], ensure_ascii=False), flush=True)
            continue
        p.write_text(src.replace(old, new), encoding="utf-8")
        H["_clear_pyc"](dest)
        mk_rc = H["_maker"](dest)
        r = _run(dest, tests, a.timeout)
        for rel, raw in saved.items():
            (dest / rel).write_bytes(raw)
        H["_clear_pyc"](dest)
        res = {"id": mid, "what": what, "tests": list(tests), "maker_rc": mk_rc,
               "result": "KILLED" if r["rc"] != 0 else "SURVIVED", **r}
        if mid.startswith("W") and "test_125" in r["tests_failed"]:
            res["note"] = "test_125 (citation drift) among the failures - read the other failures for the reason"
        results.append(res)
        print(json.dumps(res, ensure_ascii=False), flush=True)
    for rel, raw in saved.items():
        if (dest / rel).read_bytes() != raw:
            print("STOP restore check failed")
            return 2
    print(json.dumps({"summary": {"mutations": len(results), "killed": sum(r["result"] == "KILLED" for r in results),
                                  "survived": [r["id"] for r in results if r["result"] == "SURVIVED"],
                                  "not_applied": [r["id"] for r in results if r["result"].startswith("NOT_APPLIED")]}},
                     ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
