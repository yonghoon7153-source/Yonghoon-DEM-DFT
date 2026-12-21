#!/usr/bin/env python3
"""Recheck 12-21 (independent reviewer): guard-deletion mutants of tool v2.5 (its new place / key guards), run in a scratch copy only.

usage:  python3 -B mutants_v25.py <scratch copy of the v2.5 tree> [ids,comma,separated]

Each mutant replaces one exact string (must occur once) in a scratch copy, re-runs the copy's block maker (so the
runner / block pins follow the mutated tool and pin tests do not fail for a stale pin), runs the tests named for that
guard, then - if they still pass - the whole light suite (S3R3_SKIP_HEAVY=1).  Blobs are restored byte for byte after
each mutant.  N00 is a neutral comment-only change: its full-suite failures (if any) are pin-only and are not counted
as catches for any mutant.  Output: one JSON line per mutant; the scratch path is written as <mut>.
"""
from __future__ import annotations

import ast
import json
import re
import runpy
import subprocess
import sys
import time
from pathlib import Path

dest = Path(sys.argv[1]).resolve()
only = {x for x in (sys.argv[2].split(",") if len(sys.argv) > 2 else []) if x}
h = runpy.run_path(str(dest / "docs/reviews/coating_stage3b0_r3_run_20261216/mutation/run_mutations.py"))
D, R, MK, B = h["DRV"], h["RUN"], h["MK"], h["BLK"]
TEST_MOD, TEST_REL = h["TEST_MOD"], h["TEST_REL"]
names = re.findall(r"def (test_\d+_\w+)\(", (dest / TEST_REL).read_text(encoding="utf-8"))

# (id, file, old, new, test numbers, what is removed / weakened, target item)
MUTS = [
    ("N00", D, "def on_step_lost(obs: Any, phases: Any) -> dict[str, int]:",
     "def on_step_lost(obs: Any, phases: Any) -> dict[str, int]:  # neutral", "", "neutral comment (control)", "-"),
    ("V01", D, "    if (phase, ps) not in exception_place_set(phases, sd, asynchronous=classify_exception(ex) != CLASS_TECH_ARM):",
     "    if False:", "116,117,107", "IN_STEP place not on the phase schedule accepted", "R3RC4-P101"),
    ("V02", D, '                probs.append("PRE_STEP_OBSERVER_CALLS")', "                pass", "117",
     "PRE_STEP exception with observer calls accepted", "R3RC4-P101"),
    ("V03", D, '        if not no_place:\n            probs.append("PLACE_OUTSIDE_STEP")',
     '        if False:\n            probs.append("PLACE_OUTSIDE_STEP")', "117",
     "PRE_STEP / POST_LOOP with phase / phase step / steps done accepted", "R3RC4-P101"),
    ("V04", D, "    if line is not None and _counter(line) in (None, 0):", "    if False:", "117",
     "first repo line not None / native int >= 1 accepted", "R3RC4-P101"),
    ("V05", D, '            probs.append("TIMING")', "            pass", "117",
     "timing outside IN_STEP / PRE_STEP / POST_LOOP accepted", "R3RC4-P101"),
    ("V06", D, '            tool.append(f"{EXCEPTION_PLACE_PREFIX}:{code}")\n        ident = None',
     "            pass\n        ident = None", "117", "run-record-only path: place guard off", "R3RC4-P101"),
    ("V07", D, "asynchronous=classify_exception(ex) != CLASS_TECH_ARM)", "asynchronous=True)", "116",
     "asynchronous-only places (form 5) accepted for a TECH-arm class exception", "R3RC4-P101"),
    ("V08", D, "            out.add((name, last))                       # (3) and (4)", "            pass", "116",
     "honest phase-preparation places (forms 3 / 4) dropped (honest side)", "R3RC4-P101"),
    ("V09", D, "        if not software_key_complete(k_new) or not software_key_complete(k_old) \\\n",
     "        if not software_key_complete(k_new) \\\n", "118,119", "env change: incomplete OLD key accepted", "R3RC4-P102"),
    ("V10", D, '    return "".join(sk.split()) if isinstance(sk, str) else sk', "    return sk", "118,119",
     "env change: whitespace-only key change accepted (no normalisation)", "R3RC4-P102"),
]

env = h["_env"]()
env["PYTHONPATH"] = str(dest)


def _sel(nums: str) -> list[str]:
    want = [x for x in nums.split(",") if x]
    return [n for n in names if n.split("_")[1] in want]


def run_unittest(ids: list[str], timeout: float) -> tuple[int, float, str, list[str], list[str]]:
    t0 = time.perf_counter()
    try:
        p = subprocess.run([sys.executable, "-B", "-m", "unittest", "-q", *ids], cwd=str(dest), env=env,
                           capture_output=True, text=True, timeout=timeout)
        rc, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired:
        rc, out = 124, "TIMEOUT"
    out = out.replace(str(dest), "<mut>")
    bad = sorted({m.group(2) for m in re.finditer(r"^(FAIL|ERROR): (test_\w+)", out, re.M)})
    msgs = [ln.strip()[:240] for ln in out.splitlines() if ln.startswith(("AssertionError", "    self.assert"))
            or re.match(r"^\w+Error", ln)][:6]
    tail = " | ".join(ln for ln in out.splitlines() if ln.startswith(("Ran ", "OK", "FAILED")))[:300]
    return rc, time.perf_counter() - t0, tail, bad, msgs


saved = {p: (dest / p).read_bytes() for p in (D, R, MK, B)}
neutral_bad: set[str] = set()
for mid, rel, old, new, tests, what, item in MUTS:
    if only and mid not in only and mid != "N00":
        continue
    p = dest / rel
    src = p.read_text(encoding="utf-8")
    if src.count(old) != 1:
        print(json.dumps({"id": mid, "result": f"NOT_APPLIED_COUNT_{src.count(old)}", "what": what}), flush=True)
        continue
    src = src.replace(old, new)
    if rel != R:
        ast.parse(src)
    p.write_text(src, encoding="utf-8")
    h["_clear_pyc"](dest)
    mk = h["_maker"](dest) if rel in (D, R, MK) else None
    res = {"id": mid, "item": item, "file": rel, "what": what, "maker_rc": mk}
    if tests:
        ids = h["_test_ids"](dest, tuple(_sel(tests)))
        rc, secs, tail, bad, msgs = run_unittest(ids, 900)
        res.update(targeted=[n.split("_")[1] for n in _sel(tests)], targeted_rc=rc, targeted_s=round(secs, 1),
                   targeted_tail=tail, targeted_failing=bad, targeted_msgs=msgs)
    else:
        rc = 0
    if rc == 0:
        rcf, secs, tail, bad, msgs = run_unittest([TEST_MOD], 1500)
        if mid == "N00":
            neutral_bad = set(bad)
        real_bad = sorted(set(bad) - neutral_bad)
        res.update(full_rc=rcf, full_s=round(secs, 1), full_tail=tail, full_failing=bad, full_failing_not_neutral=real_bad,
                   full_msgs=msgs)
        res["result"] = "CONTROL" if mid == "N00" else ("KILLED_FULL" if real_bad else "SURVIVED")
    else:
        res["result"] = "KILLED_TARGETED"
    for f, blob in saved.items():
        (dest / f).write_bytes(blob)
    h["_clear_pyc"](dest)
    print(json.dumps(res, ensure_ascii=False), flush=True)
for f, blob in saved.items():
    if (dest / f).read_bytes() != blob:
        print(json.dumps({"STOP": "restore check failed", "file": f}), flush=True)
        sys.exit(2)
print(json.dumps({"done": True}), flush=True)
