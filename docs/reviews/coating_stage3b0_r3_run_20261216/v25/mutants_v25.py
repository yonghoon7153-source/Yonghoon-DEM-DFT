#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.5 (RC4-01 = R3RC4-P101 · RC4-02 = R3RC4-P102; DEVELOPMENT_DATA_ONLY, tests only).

Each mutation deletes or weakens one v2.5 guard (or drops one honest place / exemption: then the honest controls must
fail) in a scratch copy made by the r3 mutation harness (mutation/run_mutations.py: _copy_tree · _env · _clear_pyc ·
_maker), re-runs the generator in the copy (the runner pins follow the mutated tool, so a pin check never decides),
runs the v2.5 tests and restores the copy byte for byte.  killed = the tests fail; the failing sub-tests and assertion
lines are kept so the reason can be read (a pin / sha256 failure would not count as caught).

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v25/mutants_v25.py --dest <empty scratch folder> [--only V01,K01]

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

# (id, old, new, tests, what) - every mutation is in the tool (DRV)
MUTATIONS: list[tuple[str, str, str, tuple[str, ...], str]] = [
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
     '    return all(v not in (None, "", ()) for v in sk)\n', T02,
     "RC4-02 software_key_complete back to the v2.4 rule (env_key_problems no longer reused)"),
    ("K02", "        if not software_key_complete(k_new) or not software_key_complete(k_old) \\",
     "        if not software_key_complete(k_new) \\", T02, "RC4-02 old-key completeness deleted"),
    ("K03", "                or software_key_norm(k_new) == software_key_norm(k_old):", "                or k_new == k_old:", T02,
     "RC4-02 whitespace normalisation deleted (raw equality as in v2.4)"),
    ("K04", '    return "".join(sk.split()) if isinstance(sk, str) else sk', "    return sk.strip() if isinstance(sk, str) else sk",
     T02, "RC4-02 normalisation weakened to leading / trailing blanks only"),
    ("K05", "        return tuple(software_key_norm(v) for v in sk)",
     '        return tuple(("".join(v.split()) if isinstance(v, str) else v) for v in sk)', T02,
     "RC4-02 normalisation no longer enters the BLAS version parts"),
]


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
        m = re.search(r"\.(test_\d+)\w*\) \[(.*)\]\s*$", ln) or re.search(r"\.(test_\d+)\w*\)\s*$", ln)
        labels.append(f"{m.group(1)} [{m.group(2)}]" if (m and m.lastindex == 2) else (m.group(1) if m else ln[:120]))
    asserts = []
    for ln in out.splitlines():
        if ln.startswith(("AssertionError", "TypeError", "KeyError", "ValueError", "AttributeError", "NameError")):
            s = ln[:200]
            if s not in asserts:
                asserts.append(s)
    # pin FAILURE lines only (runner verify_code_pins FAIL lines, STOP code pins, the tool CODE_PINS reason, frozen pins);
    # the passing "OK code sha256 pins: 20/20 matched" line and phase names such as PINCH are not pin failures
    pin = [ln for ln in out.splitlines()
           if re.search(r"FAIL sha256 mismatch|FAIL missing pinned file|STOP code pins|\bCODE_PINS\b|frozen pins", ln)][:3]
    ran = [ln for ln in out.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]
    return {"rc": rc, "seconds": round(time.perf_counter() - t0, 1), "n_fail": len(fails), "failing": labels[:12],
            "assertions": asserts[:6], "pin_lines": pin, "ran": " | ".join(ran)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="coating r3 v2.5 mutation check (scratch copy only)")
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
        if src.count(old) != 1:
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
        results.append(res)
        print(json.dumps(res, ensure_ascii=False), flush=True)
    for rel, raw in saved.items():
        if (dest / rel).read_bytes() != raw:
            print("STOP restore check failed")
            return 2
    print(json.dumps({"summary": {"mutations": len(results), "killed": sum(r["result"] == "KILLED" for r in results),
                                  "survived": [r["id"] for r in results if r["result"] == "SURVIVED"],
                                  "not_applied": [r["id"] for r in results if r["result"].startswith("NOT_APPLIED")]}}),
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
