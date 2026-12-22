#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.7 (write-time hashes, pin boundary, accounting rounds, DWELL samples, summary
and form rules; ledger R3V6C-* / R3V6A-*; DEVELOPMENT_DATA_ONLY, tests only).

X.. = one new guard of the tool removed or weakened, Y.. = one new line of the runner, N00 / N01 = a neutral comment on one
line of the tool / the runner (controls: they must survive).  A tool mutation keeps the line count, so the writer lines
that RECORD_WRITER_LINES cites keep their numbers and test_125 (citation drift) never decides a kill.

Each mutation is made in a scratch copy (the r3 mutation harness, mutation/run_mutations.py: _copy_tree · _env · _clear_pyc ·
_maker · _test_ids); the copy's generator is run again (the runner pins follow the mutated file, so a pin check never
decides), the named tests run, and the copy is restored byte for byte.  killed = the tests fail; the failing tests and the
first assertion lines are kept so the reason can be read.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/mutants_v27.py --dest <empty scratch folder> [--only X01,Y02]
    ... --old-list    the v2.5 / v2.6 list (v26/mutants_v26.py) applied again to this tool, with the v2.7 tests' module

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

PIN = ("test_59_attempt_pin_env_sequence_suite_level", "test_127_a_new_pin_does_not_wipe_the_older_history",
       "test_128_permission_and_evaluation_agree_on_every_short_history")
ACC = ("test_129_a_later_query_never_leaves_an_older_state", "test_130_every_recorded_job_is_asked_and_the_rerun_asks_first",
       "test_131_the_state_a_permission_was_given_on_stays_with_that_attempt", "test_140_a_pin_of_another_form_is_a_structured_hold")
DW = ("test_132_a_lost_dwell_sample_is_resource_wherever_it_falls",)
EDIT = ("test_133_the_nine_edited_records_stop", "test_134_any_changed_byte_a_removed_record_or_hash_stops",
        "test_139_the_return_bundle_carries_and_checks_the_hashes")
CUT = ("test_134_any_changed_byte_a_removed_record_or_hash_stops", "test_135_a_worker_stopped_at_any_write_boundary",
       "test_136_a_full_disk_and_a_memory_error_while_writing", "test_137_the_scheduler_signal_after_the_arm_returned",
       "test_138_parallel_workers_a_finished_set_and_a_rerun", "test_139_the_return_bundle_carries_and_checks_the_hashes",
       "test_143_an_error_or_a_signal_at_every_line_of_the_endings")
FORM = ("test_102_summary_run_fields_have_their_written_form", "test_140_a_pin_of_another_form_is_a_structured_hold",
        "test_141_the_summary_keeps_its_labels_and_the_tool_that_wrote_it", "test_142_names_read_the_same_on_every_python")
ALL = tuple(sorted({*PIN, *ACC, *DW, *EDIT, *CUT, *FORM}))

# (id, file, old, new, tests, what)
MUTATIONS: list[tuple[str, str, str, str, tuple[str, ...], str]] = [
    ("N00", DRV, "def new_pin_refusal(older: list[dict[str, Any]], resolved: dict[str, Any], next_key: Any) -> str | None:",
     "def new_pin_refusal(older: list[dict[str, Any]], resolved: dict[str, Any], next_key: Any) -> str | None:  # neutral", ALL,
     "neutral comment in the tool (control: must survive)"),
    ("N01", RUN, "accounting_round_end() {", "accounting_round_end() {   # neutral", ACC,
     "neutral comment in the runner (control: must survive)"),
    # --- R3V6C-P102: one rule at every pin boundary, before and after the work
    ("X01", DRV, '    if any(a.get("pin_verified", True) is not True for a in older):', "    if False:", PIN,
     "P102 rule: an older pin without its proof accepted"),
    ("X02", DRV, '    if resolved.get("class") != CLASS_TECH_TOOL:\n        return "NEW_PIN_WITHOUT_TECH_TOOL"',
     '    if False:\n        return "NEW_PIN_WITHOUT_TECH_TOOL"', PIN, "P102 rule: an older pin that did not end TECH-tool"),
    ("X03", DRV, '    if resolved.get("next_action") != "FIX_TOOL_NEW_PIN":', "    if False:", PIN,
     "P102 rule: a closed hold reopened by a new pin (Codex 'closed')"),
    ("X04", DRV, '    if any(software_key(a.get("env_key")) != software_key(next_key) for a in older):', "    if False:", PIN,
     "P102 rule: another software environment in the new pin (Codex 'different')"),
    ("X04B", DRV, '    if any(software_key(a.get("env_key")) != software_key(next_key) for a in older):',
     '    if software_key(older[-1].get("env_key")) != software_key(next_key):', PIN,
     "P102 rule: only the last older run's environment compared"),
    ("X05", DRV, '        if why is not None:\n            return _as_tool(atts[-1], why, **base)',
     '        if why is not None and why != "NEW_PIN_ENV_DIFFERS":\n            return _as_tool(atts[-1], why, **base)', PIN,
     "P102 after the work: the environment reason not applied (v2.6)"),
    ("X06", DRV, '        why = new_pin_refusal([r for a, r in zip(ordered, results) if _att_pin(a) == _att_pin(last)], fin, env_key(env_record()))',
     '        why = None if fin.get("class") == CLASS_TECH_TOOL else "X"', PIN, "P102 before the work: the shared rule not asked"),
    ("X07", DRV, "    elif any(_att_pin(a) == cur for a in ordered):", "    elif False:", PIN,
     "P102 before the work: a pin the arm already left"),
    ("X08", DRV, "    if len(atts) > ATTEMPT_MAX:", "    if False:", PIN, "attempt numbers above --run's range accepted after the work"),
    ("X09", DRV, '        if why != "OLDER_PIN_NOT_VERIFIED" and r.get("class") == CLASS_FAIL:', '        if r.get("class") == CLASS_FAIL:', PIN,
     "an unproven older FAIL stands as a result"),
    # --- R3V6C-P107: the state a permission was given on
    ("X10", DRV, '    acc = {**(accounting or {}), **(a.get("job_states") or {})}', "    acc = accounting or {}", ACC,
     "P107: the state a rerun was allowed on is not read back"),
    ("X11", DRV, "    return {j: acc[j] for j in jobs if j in acc}", "    return {}", ACC, "P107: that state is not noted with the attempt"),
    ("X12", DRV, "    tasks = [(sp, str(a.out), int(a.attempt), a.env_change_reason, job_states_of(inp.get(sp[\"arm_id\"]), acc)) for sp in specs]",
     "    tasks = [(sp, str(a.out), int(a.attempt), a.env_change_reason, None) for sp in specs]", ACC,
     "P107: --run does not hand the state to the worker"),
    ("X13", DRV, '    if not _job_states_ok(rr.get("earlier_job_states")):', "    if False:", ACC, "run record: the new field's form not checked"),
    ("X14", DRV, "    return isinstance(v, dict) and all(isinstance(k, str) and _JOB_ID_RE.match(k) and isinstance(x, str)",
     "    return isinstance(v, dict) and all(isinstance(k, str) and isinstance(x, str)", ACC, "run record: any text as a job number"),
    ("X15", DRV, '                                       and re.fullmatch(r"[A-Z_]+", x) for k, x in v.items())',
     "                                       for k, x in v.items())", ACC, "run record: any text as a job state"),
    # --- R3V6C-P108
    ("X20", DRV, "        sub = [q for s, q in self.dwell_ps if s >= dwell_window_first_step(n_dw)] if n_dw is not None else []",
     "        sub = [q for _s, q in self.dwell_ps[dwell_window_first_step(n_dw) - 1:]] if n_dw is not None else []", DW,
     "P108: the second-half window by list position (v2.6)"),
    ("X21", DRV, "                             if (n_dw is not None and self.dwell_ps and dwell_whole) else {}),",
     "                             if (n_dw is not None and self.dwell_ps) else {}),", DW, "P108: a series with a gap drawn by position"),
    # --- the write-time hashes: reading
    ("X30", DRV, '    if bound.get("faults"):', "    if False:", EDIT, "a damaged record is classified by its content"),
    ("X31", DRV, "        if damaged:", "        if False:", EDIT, "damage in one attempt does not close the arm"),
    ("X32", DRV, "                if _att_pin(ent) not in (last_pin, None) and not _record_faults(ent):",
     "                if _att_pin(ent) not in (last_pin, None):", EDIT, "--verify-out does not name damage in an older pin"),
    ("X33", DRV, "                                   \"binding\": record_binding(files), \"job_states\": {}}",
     "                                   \"binding\": None, \"job_states\": {}}", EDIT, "load_out does not compare the records with their note"),
    ("X34", DRV, "        out[\"faults\"] = [f\"RECORD_HASH_ABSENT:{name}\" for name in BOUND_RECORDS if on_disk[name] is not None]",
     "        out[\"faults\"] = []", EDIT, "records without any hash file accepted"),
    ("X35", DRV, "        out[\"faults\"] = [\"RECORD_HASHES_INVALID\"]", "        out[\"faults\"] = []", EDIT, "an unreadable hash file accepted"),
    ("X36", DRV, "        elif not shas:\n            out[\"faults\"].append(f\"RECORD_HASH_ABSENT:{name}\")",
     "        elif not shas:\n            pass", EDIT, "a record whose hash is missing in the file accepted"),
    ("X37", DRV, "            out[\"faults\"].append(f\"RECORD_{'MISSING_AFTER_WRITE' if now is None else 'HASH_MISMATCH'}:{name}\")",
     "            out[\"faults\"].extend([] if now is None else [f\"RECORD_HASH_MISMATCH:{name}\"])", EDIT, "a removed record accepted"),
    ("X38", DRV, "            out[\"faults\"].append(f\"RECORD_{'MISSING_AFTER_WRITE' if now is None else 'HASH_MISMATCH'}:{name}\")",
     "            out[\"faults\"].extend([f\"RECORD_MISSING_AFTER_WRITE:{name}\"] if now is None else [])", EDIT, "changed bytes accepted"),
    ("X39", DRV, "        if shas and name == last and note[\"closed\"] is False and now == before:",
     "        if shas and name == last and now == before:", EDIT, "a closed attempt still counts as being written"),
    ("X40", DRV, "        if shas and name == last and note[\"closed\"] is False and now == before:",
     "        if shas and note[\"closed\"] is False and now == before:", EDIT, "any noted record may be missing while the attempt is open"),
    ("X41", DRV, "    ok = (_jdump({k: o[k] for k in RECORD_HASHES_HEAD}) == _jdump(RECORD_HASHES_HEAD) and type(o[\"closed\"]) is bool",
     "    ok = (type(o[\"closed\"]) is bool", EDIT, "the hash file's own label not checked"),
    ("X42", DRV, "        m = ATTEMPT_DIR_RE.match(at.name) if at.is_dir() else ATTEMPT_HASHES_RE.match(at.name)",
     "        m = ATTEMPT_DIR_RE.match(at.name) if at.is_dir() else None", EDIT, "a hash file without its attempt folder not seen"),
    ("X43", DRV, "    except OSError:\n        return b\"\"", "    except ZeroDivisionError:\n        return b\"\"", EDIT,
     "a record that cannot be read ends with a traceback"),
    # --- the write-time hashes: an interruption is no damage
    ("X50", DRV, "        before = shas[-2] if len(shas) > 1 else None", "        before = None", CUT,
     "the start record beside the noted ending is damage"),
    ("X51", DRV, '    out["open_end"] = last == RECEIPT_NAME or cut == RUN_RECORD_NAME', '    out["open_end"] = False', CUT,
     "a receipt beside the start record is a contradiction (v2.6)"),
    ("X52", DRV, '    out["open_end"] = last == RECEIPT_NAME or cut == RUN_RECORD_NAME', '    out["open_end"] = last == RECEIPT_NAME', CUT,
     "a noted ending that did not land is a contradiction"),
    ("X53", DRV, '    out["open_end"] = last == RECEIPT_NAME or cut == RUN_RECORD_NAME', '    out["open_end"] = True', CUT,
     "every start record beside a receipt gives way"),
    ("X54", DRV, '        if bound.get("open_end") and rr.get("cause") == "STARTED":', '        if bound.get("open_end"):', CUT,
     "any cause beside a later receipt gives way, not only the start"),
    ("X55", DRV, '            res["record_note"] = "RUN_RECORD_ENDING_CUT_READ_FROM_THE_RECEIPT"', "            pass", CUT,
     "a cut ending is not shown in the summary"),
    ("X56", DRV, "        if _bytes_or_none(record_hashes_path(at)) == note:", "        if True:", CUT,
     "records and note read while the worker writes are not read again"),
    ("X57", DRV, "            self._note(closed=False)\n            _atomic_write_bytes(self.at_dir / name, data)",
     "            _atomic_write_bytes(self.at_dir / name, data)\n            self._note(closed=False)", CUT, "the record lands before its hash"),
    ("X58", DRV, "            self.writes = before\n", "            pass\n", CUT, "a write that failed stays in the note"),
    ("X58B", DRV, "        try:\n            self.writes = noted\n", "        self.writes = noted\n        try:\n", CUT,
     "the note's list changed before its undoing is in force"),
    ("X59", DRV, "                self.writes = noted\n", "                pass\n", CUT, "a record that landed is taken out of the note"),
    ("X60", DRV, "                if isinstance(exc, OSError):\n                    return", "                if False:\n                    return", CUT,
     "a storage error after the record landed counts as a lost record"),
    ("X61", DRV, "        self._note(closed=True)", "        pass", CUT, "the attempt is never closed"),
    ("X62", DRV, "    if at_dir.exists() or record_hashes_path(at_dir).exists():", "    if at_dir.exists():", CUT,
     "a hash file left from an earlier attempt is written over"),
    # --- the writing itself
    ("X70", DRV, "                os.fsync(fh.fileno())", "                pass", CUT, "a file takes its name before its bytes are on the storage"),
    ("X71", DRV, "                if exc.errno not in (errno.EINVAL, errno.ENOTSUP):   # a file system without fsync", "                if True:", CUT,
     "a file system without fsync refuses every record"),
    ("X72", DRV, "                if exc.errno not in (errno.EINVAL, errno.ENOTSUP):   # a file system without fsync", "                if False:", CUT,
     "a full disk reported by fsync is not heard"),
    ("X73", DRV, "            tmp.unlink()", "            pass", CUT, "a failed write leaves its temporary file"),
    ("X74", DRV, "        _atomic_write_bytes(reserve, os.urandom(WRITE_RESERVE_BYTES))", "        pass", CUT, "no space held for the endings"),
    ("X74B", DRV, "WRITE_RESERVE_BYTES = 262144 ", "WRITE_RESERVE_BYTES = 65536 ", CUT, "the held space is smaller than a real receipt"),
    ("X75", DRV, "            reserve.unlink()", "            pass", CUT, "the held space is not given back"),
    ("X76", DRV, "            except MemoryError:\n                rec, cause, exc_rec = None, \"MEMORY\", bare_memory",
     "            except ZeroDivisionError:\n                rec, cause, exc_rec = None, \"MEMORY\", bare_memory", CUT,
     "a memory error while the receipt is written stops the worker"),
    ("X77", DRV, "            except OSError as exc:\n                rec, cause, exc_rec = None, \"STORAGE\", None",
     "            except ZeroDivisionError as exc:\n                rec, cause, exc_rec = None, \"STORAGE\", None", CUT,
     "a refused receipt stops the worker"),
    ("X78", DRV, "        except (OSError, MemoryError) as exc:\n            print(f\"[STORAGE]", "        except ZeroDivisionError as exc:\n            print(f\"[STORAGE]",
     CUT, "a lost ending stops the worker"),
    ("X79", DRV, "    except (OSError, MemoryError) as exc:\n        print(f\"[NOT_STARTED]", "    except ZeroDivisionError as exc:\n        print(f\"[NOT_STARTED]",
     CUT, "a start that cannot be recorded stops the worker"),
    ("X80", DRV, 'RESOURCE_CAUSES = ("TIME_LIMIT", "SIGNAL", "MEMORY", "NODE", "CANCEL", "STORAGE")',
     'RESOURCE_CAUSES = ("TIME_LIMIT", "SIGNAL", "MEMORY", "NODE", "CANCEL")', CUT, "a refused receipt is no resource cause"),
    ("X81", DRV, "        rec = run_r3_arm(eng, spec, attempt=attempt)\n        _on_sigterm(signal.SIG_IGN)",
     "        rec = run_r3_arm(eng, spec, attempt=attempt)\n        pass", CUT, "signals are deferred later than the arm's return"),
    ("X82", DRV, "    _on_sigterm(signal.SIG_IGN)\n    try:\n        with contextlib.suppress(OSError, MemoryError):",
     "    pass\n    try:\n        with contextlib.suppress(OSError, MemoryError):", CUT, "a second signal cuts the endings of a stopped arm"),
    ("X83", DRV, "        _on_sigterm(_raise_term)   # an idle pool worker ends on SIGTERM as before", "        pass", CUT,
     "an idle worker no longer ends on SIGTERM"),
    ("X84", DRV, "                cause = cause_from_status(rec.get(\"status\")) or \"EXCEPTION\"\n                exc_rec = rec.get(\"exception\")",
     "                cause = cause if cause == \"SIGNAL\" else cause_from_status(rec.get(\"status\")) or \"EXCEPTION\"\n                exc_rec = rec.get(\"exception\")",
     CUT, "a signal after the hand-over of the receipt names the ending SIGNAL"),
    # --- the bundle
    ("X90", DRV, '        errs: list[str] = [f"record_damage:{x}" for x in damaged]', "        errs: list[str] = []", EDIT,
     "a formal bundle of a damaged set"),
    ("X91", DRV, "        if any(record_binding(read_attempt_files(stage / aid, n)) != b for (aid, n), b in bindings.items()):", "        if False:", EDIT,
     "a staged file that no longer matches its hash"),
    ("X92", DRV, "                hashlib.sha256(regs[f]).hexdigest() != h for h, f in (ln.split(\"  \", 1) for ln in sums.splitlines())):",
     "                False for h, f in (ln.split(\"  \", 1) for ln in sums.splitlines())):", EDIT, "the archive's bytes not compared with its list"),
    ("X93", DRV, "                if got[name] is not None:\n                    files.append((f\"{sp['arm_id']}/{rel}\", got[name] or b\"\"))",
     "                if got[name] is not None and name != RECORD_HASHES_SUFFIX:\n                    files.append((f\"{sp['arm_id']}/{rel}\", got[name] or b\"\"))",
     EDIT, "the hash files do not travel"),
    ("X94", DRV, "                            (ACCOUNTING_HISTORY_NAME, out_dir / ACCOUNTING_HISTORY_NAME), (PROBE_NAME, run_dir / PROBE_NAME)):",
     "                            (PROBE_NAME, run_dir / PROBE_NAME)):", EDIT, "the older accounting text does not travel"),
    ("X95", DRV, "record_faults={len(damaged)} sha256={digest}\"", "record_faults=0 sha256={digest}\"", EDIT, "the answer line hides the faults"),
    ("X96", DRV, "\"faults\": len(damaged)},", "\"faults\": 0},", EDIT, "env_host.json hides the faults"),
    # --- P2 / P3
    ("X100", DRV, "        new_pins = {p for p in pins if _is_hex64(p)}", "        new_pins = set(pins)", FORM, "R3V6C-P201: any value put into a set"),
    ("X101", DRV, "        one_pin = len(new_pins) == 1 and all(_is_hex64(p) for p in pins)", "        one_pin = len(new_pins) == 1", FORM,
     "R3V6C-P201: one pin of another form beside eight good ones"),
    ("X102", DRV, "    errs = [f\"summary_field:{k}\" for k, v in ev.items() if _jdump(s3b._sanitize_json(summary.get(k))) != _jdump(v)]",
     "    errs = [f\"summary_field:{k}\" for k, v in ev.items() if s3b._sanitize_json(summary.get(k)) != json.loads(_jdump(v))]", FORM,
     "R3V6C-P202: values compared without their types"),
    ("X103", DRV, "    errs.extend(f\"summary_run_field_missing:{k}\" for k in SUMMARY_RUN_FIELDS if k not in summary)", "    pass", FORM,
     "R3V6C-P202: missing run fields accepted"),
    ("X104", DRV, "    if \"code_sha256\" in summary and _jdump(summary[\"code_sha256\"]) != _jdump(code_sha256_record()):", "    if False:", FORM,
     "R3V6C-P202: another tool's hashes accepted"),
    ("X105", DRV, "                    names.add(\"__annotate__\")", "                    pass", FORM, "R3V6A-P203: the Python 3.14 name unknown"),
    ("X106", DRV, "    return isinstance(v, str) and v.isascii() and v.isidentifier() and not keyword.iskeyword(v)",
     "    return isinstance(v, str) and v.isidentifier() and not keyword.iskeyword(v)", FORM, "R3V6C-P301: names by the interpreter's Unicode tables"),
    ("X107", DRV, "    return isinstance(v, str) and v.isascii() and v.isidentifier() and not keyword.iskeyword(v)",
     "    return isinstance(v, str) and v.isascii() and v.isidentifier()", FORM, "R3V6A-P301: a keyword as a name"),
    # --- the runner
    ("Y01", RUN, '    if [ "$asked" -eq 1 ]; then', '    if [ -s "$ACC_ROUND" ]; then', ACC,
     "a round without a confirmed state leaves the older file (v2.6)"),
    ("Y02", RUN, """            awk -v t="$now" 'NF {print t, $0}' "$cur" >> "$OUT/job_accounting_history.txt\"""", "            :", ACC,
     "the replaced text is not kept"),
    ("Y03", RUN, '    now="$(do_status)" || { echo "STOP status"; return 2; }\n    printf \'%s\\n\' "$now" | tail -n 1\n    local chk chk_rc att',
     '    now=""\n    local chk chk_rc att', ACC, "rerun does not ask first"),
    ("Y04", RUN, '    now="$(do_status)" || { echo "STOP status"; return 2; }\n    printf \'%s\\n\' "$now" | tail -n 1\n    local chk\n',
     '    now=""\n    local chk\n', ACC, "rerun-env does not ask first"),
    ("Y03B", RUN, '    printf \'%s\\n\' "$now" | tail -n 1\n    local chk chk_rc att', '    local chk chk_rc att', ACC,
     "rerun does not show what the queue answered"),
    ("Y05", RUN, 'ACC_ROUND="$OUT/.job_accounting_round.$$"', 'ACC_ROUND="$OUT/.job_accounting_round"', ACC, "two status calls share one round file"),
    ("Y06", RUN, 'SACCT_OUT="$RUN/.s3r3_sacct_out.$$"', 'SACCT_OUT="$RUN/.s3r3_sacct_out"', ACC, "two status calls share one answer file"),
    ("Y07", RUN, '        mv -f "$cur" "$OUT/job_accounting_set_aside.txt"', "        :", ACC, "a round that cannot be stored leaves the older state"),
    ("Y08", RUN, '    rm -f "$SQ_ERR" "$SACCT_OUT"', "    :", ACC, "the answer files are left behind"),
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
    out = re.sub(r"/tmp/tmp\w+", "<tmp>", out.replace(str(dest), "<tree>"))
    fails = [ln for ln in out.splitlines() if ln.startswith(("FAIL:", "ERROR:"))]
    labels = []
    for ln in fails:
        m = re.match(r"(?:FAIL|ERROR): (test_\d+)\w* \([^)]*\)\s*(.*)$", ln)
        labels.append(f"{m.group(1)} {m.group(2)}".strip()[:160] if m else ln[:160])
    asserts = []
    for ln in out.splitlines():
        if re.match(r"\w*(Error|Exception)\b", ln) and ln[:180] not in asserts:
            asserts.append(ln[:180])
    pin = [ln for ln in out.splitlines()
           if re.search(r"FAIL sha256 mismatch|FAIL missing pinned file|STOP code pins|\bCODE_PINS\b|frozen pins", ln)][:3]
    ran = [ln for ln in out.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]
    return {"rc": rc, "seconds": round(time.perf_counter() - t0, 1), "n_fail": len(fails),
            "tests_failed": sorted({lab.split(" ")[0] for lab in labels}), "failing": labels[:6], "assertions": asserts[:4],
            "pin_lines": pin, "ran": " | ".join(ran)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="coating r3 v2.7 mutation check (scratch copy only)")
    ap.add_argument("--dest", type=Path, required=True)
    ap.add_argument("--only", type=str, default="")
    ap.add_argument("--part", type=str, default="", help="i/n: every n-th mutation from the i-th on (parallel runs, own --dest)")
    ap.add_argument("--old-list", action="store_true")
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
    muts = MUTATIONS
    if a.old_list:
        old = runpy.run_path(str(HERE.parent / "v26" / "mutants_v26.py"))["MUTATIONS"]
        muts = [(mid, DRV, o, n, tests, what) for mid, o, n, tests, what in old]
    want = {x.strip() for x in a.only.split(",") if x.strip()}
    muts = [m for m in muts if not want or m[0] in want]
    if a.part:
        i, n = (int(x) for x in a.part.split("/"))
        muts = muts[i - 1::n]
    for mid, rel, old_s, new_s, _t, _w in muts:
        if rel == DRV and not a.old_list and old_s.count("\n") != new_s.count("\n"):
            print(f"STOP {mid}: a tool mutation must keep the line count (writer-line citations)")
            return 2
    dest.mkdir(parents=True, exist_ok=True)
    H["_copy_tree"](dest)
    all_tests = tuple(sorted({t for m in muts for t in m[4]}))
    base = _run(dest, all_tests, a.timeout)
    print(json.dumps({"baseline": base}, ensure_ascii=False), flush=True)
    if base["rc"] != 0:
        print("STOP baseline tests fail in the scratch copy")
        return 2
    saved = {rel: (dest / rel).read_bytes() for rel in (DRV, RUN, BLK, MK)}
    results = []
    for mid, rel, old_s, new_s, tests, what in muts:
        p = dest / rel
        src = p.read_text(encoding="utf-8")
        if src.count(old_s) != 1:
            results.append({"id": mid, "what": what, "result": f"NOT_APPLIED_COUNT_{src.count(old_s)}"})
            print(json.dumps(results[-1], ensure_ascii=False), flush=True)
            continue
        p.write_text(src.replace(old_s, new_s), encoding="utf-8")
        H["_clear_pyc"](dest)
        mk_rc = H["_maker"](dest)
        r = _run(dest, tests, a.timeout)
        for f, raw in saved.items():
            (dest / f).write_bytes(raw)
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
                                  "not_applied": [r["id"] for r in results if r["result"].startswith("NOT_APPLIED")]}},
                     ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
