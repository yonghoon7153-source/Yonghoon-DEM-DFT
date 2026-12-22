"""(라) wrong implementations put into a copy of the v2.7 tree; the new tests (test_127 - test_143) must notice each one.
usage: mutants.py list | mutants.py run <ID,...|all>"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path
W = Path(__import__("os").environ["W"])   # the work folder (tree/ = this tool, old/ = v2.6)
SRC, DST = W / "tree", W / "mut" / "t"
TOOL, RUN = "scripts/coating_mpm_stage3b0_r3.py", "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh"
M = {
 # id: (file, old text, new text, what)
 "A01": (TOOL, "        if now == (shas[-1] if shas else None):\n            continue", "        if now is not None and shas or now == (shas[-1] if shas else None):\n            continue", "the hash is not compared (a record that is there is taken)"),
 "A02": (TOOL, "            self._note(closed=False)\n            _atomic_write_bytes(self.at_dir / name, data)", "            _atomic_write_bytes(self.at_dir / name, data)\n            self._note(closed=False)", "the record lands before its hash"),
 "A03": (TOOL, "if shas and name == last and note[\"closed\"] is False and now == before:", "if shas and name == last and now == before:", "the closed mark is ignored"),
 "A04": (TOOL, "    if resolved.get(\"next_action\") != \"FIX_TOOL_NEW_PIN\":\n        return \"NEW_PIN_AFTER_CLOSED_HOLD\"\n", "", "pin rule without 'the hold is closed'"),
 "A05": (TOOL, "    if any(software_key(a.get(\"env_key\")) != software_key(next_key) for a in older):\n        return \"NEW_PIN_ENV_DIFFERS\"\n", "", "pin rule without the environment"),
 "A06": (RUN, "    if : 2>/dev/null >> \"$ACC_ROUND\"; then", "    if [ -s \"$ACC_ROUND\" ]; then", "an empty round leaves the older states"),
 "A07": (TOOL, "sub = [q for s, q in self.dwell_ps if s >= dwell_window_first_step(n_dw)] if n_dw is not None else []", "sub = [q for _s, q in self.dwell_ps[dwell_window_first_step(n_dw) - 1:]] if n_dw is not None else []", "P_dwell's window by list position again"),
 "A08": (TOOL, "    _on_sigterm(signal.SIG_IGN)\n    try:\n        with contextlib.suppress(OSError, MemoryError):\n            reserve.unlink()", "    try:\n        with contextlib.suppress(OSError, MemoryError):\n            reserve.unlink()", "the endings are not protected from SIGTERM"),
 "A09": (TOOL, "    acc = {**(accounting or {}), **(a.get(\"job_states\") or {})}", "    acc = {**(accounting or {})}", "the state a permission was given on is dropped"),
 "A10": (TOOL, "        damaged = [f\"{c}@attempt_{_int(a.get('attempt'))}\" for a in atts for c in _record_faults(a)]", "        damaged = [f\"{c}@attempt_{_int(a.get('attempt'))}\" for a in atts[-1:] for c in _record_faults(a)]", "only the last attempt's damage closes the arm"),
 "A11": (TOOL, "        errs: list[str] = [f\"record_damage:{x}\" for x in damaged]", "        errs: list[str] = []", "the formal bundle does not ask for damage itself"),
 "A12": (TOOL, "        if bound.get(\"open_end\") and rr.get(\"cause\") == \"STARTED\":", "        if rr.get(\"cause\") == \"STARTED\":", "a start record beside a receipt is always read from the receipt"),
 "A13": (TOOL, "    except OSError:\n        return b\"\"\n", "    except OSError:\n        return None\n", "an unreadable file = no file"),
 "A14": (TOOL, "        if _bytes_or_none(record_hashes_path(at)) == note:\n            break", "        break", "one reading of the hash note only"),
 "A15": (RUN, "    local now\n    now=\"$(do_status)\" || { echo \"STOP status\"; return 2; }\n    printf '%s\\n' \"$now\" | tail -n 1\n    local chk chk_rc att", "    local chk chk_rc att", "rerun does not ask the queue first"),
 "A16": (TOOL, "    if \"code_sha256\" in summary and _jdump(summary[\"code_sha256\"]) != _jdump(code_sha256_record()):\n        errs.append(\"summary_code_sha256:not_the_verifying_tool\")\n", "", "the summary's tool is not compared"),
 "A17": (TOOL, "    except (OSError, MemoryError) as exc:\n        print(f\"[NOT_STARTED]", "    except (OSError, MemoryError) as exc:\n        shutil.rmtree(at_dir, ignore_errors=True)\n        record_hashes_path(at_dir).unlink(missing_ok=True)\n        print(f\"[NOT_STARTED]", "NOT a fault: leaves no trace after NOT_STARTED (does any test ask for the present behaviour?)"),
 "A18": (TOOL, "        return _as_tool(a2, \"TECH_TOOL_RERUN_IN_SAME_PIN\", \"FIX_TOOL_NEW_PIN\")", "        return _as_tool(a2, \"TECH_TOOL_RERUN_IN_SAME_PIN\")", "NOT a fault: the refused second run closes the arm (does any test ask for the present behaviour?)"),
 "A19": (TOOL, "        with contextlib.suppress(OSError, MemoryError):\n            reserve.unlink()\n        if rec is not None:", "        if rec is not None:", "the reserve is never given back"),
 "A20": (TOOL, "            except OSError as exc:\n                rec, cause, exc_rec = None, \"STORAGE\", None", "            except OSError as exc:\n                rec, cause, exc_rec = None, \"EXCEPTION\", {\"type\": type(exc).__name__, \"first_repo_module\": None, \"timing\": None}", "a refused receipt = an exception of the tool"),
 "A21": (RUN, "    if : 2>/dev/null >> \"$ACC_ROUND\"; then", "    if [ -s \"$ACC_ROUND\" ]; then :; else rm -f \"$ACC_ROUND\"; return 0; fi\n    if : 2>/dev/null >> \"$ACC_ROUND\"; then", "a round without a confirmed state returns early: the older states stay (A06 was no real fault: it sets them aside)"),
 "A22": (RUN, "        if mv -f \"$ACC_ROUND\" \"$cur\"; then\n            return 0\n        fi", "        if cat \"$ACC_ROUND\" >> \"$cur\" && rm -f \"$ACC_ROUND\"; then\n            return 0\n        fi", "the new round is appended to the older lines"),
 "A23": (TOOL, "    for i, (_pin, grp) in enumerate(blocks[:-1]):\n        r = _resolve_pin_block(grp)", "    for i, (_pin, grp) in list(enumerate(blocks[:-1]))[-1:]:\n        r = _resolve_pin_block(grp)", "the pin rule at the last boundary only"),
 "A24": (TOOL, "    elif any(_att_pin(a) == cur for a in ordered):\n        why = \"PIN_SEQUENCE_INTERLEAVED\"   # v2.7: a pin the arm already left\n", "", "permission: a pin the arm already left is not looked at"),
 "A25": (TOOL, "RESOURCE_CAUSES = (\"TIME_LIMIT\", \"SIGNAL\", \"MEMORY\", \"NODE\", \"CANCEL\", \"STORAGE\")", "RESOURCE_CAUSES = (\"TIME_LIMIT\", \"SIGNAL\", \"MEMORY\", \"NODE\", \"CANCEL\")", "STORAGE is no resource cause"),
 "A26": (TOOL, "        for n in attempt_numbers(arm_dir):\n            files = read_attempt_files(arm_dir, n)", "        for n in [x for x in attempt_numbers(arm_dir) if (arm_dir / f\"attempt_{x}\").is_dir()]:\n            files = read_attempt_files(arm_dir, n)", "a removed attempt folder is not noticed from its hash note"),
}
def setup():
    if DST.exists(): shutil.rmtree(DST)
    DST.parent.mkdir(exist_ok=True)
    subprocess.run(["cp", "-al", str(SRC), str(DST)], check=True)
    for f in (TOOL, RUN):
        (DST / f).unlink(); shutil.copy2(SRC / f, DST / f)
def restore():
    for f in (TOOL, RUN): shutil.copy2(SRC / f, DST / f)
if sys.argv[1] == "list":
    for k, (f, old, new, what) in M.items():
        n = (SRC / f).read_text().count(old)
        print(k, "matches", n, what)
    sys.exit()
ids = list(M) if sys.argv[2] == "all" else sys.argv[2].split(",")
setup()
CLS = "TestR3V27PinBoundary TestR3V27Accounting TestR3V27DwellSamples TestR3V27WriteBinding TestR3V27HonestCuts TestR3V27Bundle TestR3V27SummaryAndForms".split()
for k in ids:
    f, old, new, what = M[k]
    restore()
    t = (SRC / f).read_text()
    assert t.count(old) == 1, (k, t.count(old))
    (DST / f).write_text(t.replace(old, new))
    # the runner pins the driver's sha256: keep the pair consistent so that a runner test meets the mutant itself, not the pin
    if f == TOOL:
        import hashlib
        a, b = (hashlib.sha256((r / TOOL).read_bytes()).hexdigest() for r in (SRC, DST))
        r = (DST / RUN).read_text(); (DST / RUN).write_text(r.replace(a, b))
    t0 = time.time()
    p = subprocess.run([str(W / "run_env.sh"), str(DST), "-m", "unittest", *[f"scripts.test_coating_mpm_stage3b0_r3.{c}" for c in CLS]], capture_output=True, text=True)
    out = p.stdout + p.stderr
    names = sorted(set(re.findall(r"^(?:FAIL|ERROR): (test_\d+)", out, re.M)))
    n = len(re.findall(r"^(?:FAIL|ERROR): ", out, re.M))
    print(json.dumps({"id": k, "caught": p.returncode != 0, "tests": names, "subtests": n, "s": round(time.time() - t0), "what": what}, ensure_ascii=False), flush=True)
    (W / "out" / f"mut_{k}.txt").write_text(out)
restore()
