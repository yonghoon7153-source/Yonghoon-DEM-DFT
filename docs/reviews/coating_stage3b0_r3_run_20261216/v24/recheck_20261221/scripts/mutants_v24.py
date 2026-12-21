#!/usr/bin/env python3
"""Recheck 12-21 (independent reviewer): guard-deletion mutants of tool v2.4, run in a scratch copy only.

usage:  python3 -B mutants_v24.py <scratch copy of the v2.4 tree> [ids,comma,separated]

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
    ("G01", D, '        probs.append("W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE")', "        pass", "79,106",
     "w_blade -inf with a finite kernel cum_D_c accepted", "R3V23-P103"),
    ("G02", D, "    probs: list[str] = []\n    for kinds in by_step.values():", "    probs: list[str] = []\n    for kinds in []:",
     "106,109", "step chain kind rule (NaN operand -> NaN result) off", "R3V23-P103"),
    ("G03", D, '            if in_step:\n                probs.append("RETURN_RECORD_BEFORE_RETURN")',
     '            if False:\n                probs.append("RETURN_RECORD_BEFORE_RETURN")', "107",
     "return record inside an IN_STEP exception accepted", "R3V23-P104"),
    ("G04", D, '                probs.append("STEP_RECORD_DUPLICATE")', "                pass", "107",
     "duplicate step record accepted", "R3V23-P104"),
    ("G05", D, "        if not _SITE_RE.match(site):\n            return False",
     "        if False:\n            return False", "107", "identity: site pattern off", "R3V23-P104"),
    ("G06", D, '    return bool(r.get("reason") == _source_reason(site) and r.get("phase") == "AT_RETURN"',
     '    return bool(r.get("phase") == "AT_RETURN"', "107", "record form: source reason off", "R3V23-P104"),
    ("G07", D, "        elif not (_is_num(a) and _is_num(b) and _bit_eq(a, b)):", "        elif False:", "108",
     "twin window fields: number / bit-equal check off", "R3V23-P105"),
    ("G08", D, "        if len(mine) == k and not (best is not None and _row_is_max(st, best)):", "        if False:", "108",
     "phase maximum <-> its own row (all rows kept) off", "R3V23-P105"),
    ("G09", D, "    if (a is None) != (b is None):", "    if False:", "113",
     "stored blade sums null-ness pair off", "R3R2-P203"),
    ("G10", D, '    if ex.get("timing") != "IN_STEP" or type(ex.get("steps_done")) is not int or ex.get("steps_done") != calls:',
     '    if type(ex.get("steps_done")) is not int or ex.get("steps_done") != calls:', "109,110,111",
     "signal waiver: IN_STEP timing off", "R3R3-P201"),
    ("G11", D, '    if obs.get("extra_observation_calls") != 2 * calls:', "    if False:", "109,110,111",
     "signal waiver: 2n extra KE reads off", "R3R3-P201"),
    ("G12", D, '    if loc is None or type(ex.get("phase_step")) is not int or (ex.get("phase"), ex.get("phase_step")) != loc:',
     "    if loc is None:", "109,110,111", "signal waiver: exception place = step n off", "R3R3-P201"),
    ("G13", D, "        if v is None or not want - lost.get(nm, 0) <= v <= want:", "        if v is None:", "109,111,115",
     "signal waiver: calls per phase off", "R3R3-P201"),
    ("G14", D, '    if loc is None or type(ex.get("phase_step")) is not int or (ex.get("phase"), ex.get("phase_step")) != loc:',
     '    if loc is None or (ex.get("phase"), ex.get("phase_step")) != loc:', "109,110,111",
     "signal waiver: phase step native int off (only)", "R3R3-P201"),
    ("G15", D, '            if ev.get("verdict") != VERDICT_TECH:', "            if False:", "86,95,97",
     "env change: old run must be TECH off", "R3V23-P101"),
    ("G16", D, '            elif "TECH_TOOL" in (ev.get("reasons") or []):', "            elif False:", "95,97",
     "env change: old run TECH-tool refusal off", "R3V23-P102"),
    ("G17", D, "    errs.extend(summary_run_field_problems(summary))", "    pass", "102",
     "summary run fields written form off", "R3V23-P201"),
    ("G18", D, "    if not isinstance(k, dict):\n        return True\n    for f in SOFTWARE_KEY_FIELDS:",
     "    if True:\n        return True\n    for f in SOFTWARE_KEY_FIELDS:", "103",
     "env key field forms off", "R3V23-P202"),
    ("G19", D, "    if key_bad:\n        errs.append(f\"ENV_KEY_INCOMPLETE:{','.join(key_bad)}\")",
     "    if False:\n        errs.append(f\"ENV_KEY_INCOMPLETE:{','.join(key_bad)}\")", "104",
     "--check stop on incomplete env key off", "R3V23-Q701"),
    ("G20", D, '            ok = isinstance(v, str) and bool(v.strip()) and "미기록" not in v',
     '            ok = isinstance(v, str) and bool(v) and "미기록" not in v', "103,104",
     "env key: blank (whitespace) field accepted", "R3V23-Q701"),
    ("G21", R, '    s="${s%|}"', '    s="${s%%|*}"', "100,101",
     "runner: state field cut at the first | (TIMEOUT|9 -> TIMEOUT)", "R3V23-P106"),
    ("G22", R, '                ""|*[^0123456789]*)', '                "")', "100",
     "runner: CANCELLED by <non-digits> accepted", "R3V23-P106"),
    ("G23", R, '        if [ "${q_n:-0}" -eq 1 ] && q="$(exact_state "$q_line")"; then',
     '        if q="$(exact_state "$q_line")"; then', "101", "runner: squeue one-line rule off", "R3V23-P106"),
    ("G24", D, '            tool.append("OBSERVER_COUNTERS_INVALID")', "            pass", "85,107",
     "observer counters invalid accepted", "R3V23-P102"),
    ("P01", D, '_int(x.get("index")) == d for x in nfl)', '_int(x.get("index")) in (d, d + 1) for x in nfl)', "114",
     "Codex L1407 mutant (neighbour disk derived)", "R3V23-P301"),
    ("P02", D, '            if path == "j_bn" and phase == "PINCH" and lo_obs.get("I_pinch") is not None:',
     '            if path == "j_bn" and phase == "PINCH" and ps > 1 and lo_obs.get("I_pinch") is not None:', "114",
     "Codex L2306 mutant (first PINCH step skipped)", "R3V23-P301"),
    ("P03", D, '    if type(d.get("probe_seed")) is not int or', '    if type(d.get("probe_seed")) not in (float, int) or', "105",
     "Codex L4188 mutant (float seed)", "R3V23-P301"),
    ("P04", D, "            mem = float(slurm_mem_gb) if slurm_mem_gb is not None", "            mem = abs(float(slurm_mem_gb)) if slurm_mem_gb is not None",
     "105", "Codex L4208 mutant (negative memory)", "R3V23-P301"),
    ("P05", D, '    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:',
     '    if core is not None or (isinstance(ex, dict) and ex.get("timing") == "IN_STEP") or not isinstance(ex, dict) '
     'or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:', "109,110,111",
     "Codex L2223 / recheck M55 analogue: waiver off exactly for IN_STEP", "R3R3-P301 · R3V23-P301"),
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
