"""F: my own mutants of the changed lines (written before the author's list was opened).  Each one takes one guard out of the tool or the
runner in a copy of the tree; the pins and the block are made again by the generator; then the tests that should see it are run, and the
first failing line of each is shown, so that one can judge whether it fails for the right reason.

    python3 f_mutants.py [--only M03,M07] [--list]
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import common

T, S = "scripts/coating_mpm_stage3b0_r3.py", f"{common.KIT}/r3_run.sh"
START, SUB = "TestR3V293Start", "TestR3V293Submission"
N184, N185 = f"{START}.test_184_a_start_that_fails_leaves_another_workers_folder", f"{START}.test_185_a_worker_looks_whose_folder_it_is"
N186, N188 = f"{START}.test_186_a_line_that_was_cut_computes_nothing", f"{START}.test_188_what_a_worker_that_gives_up_leaves"
N189, N190 = f"{START}.test_189_a_look_that_fails_is_no_answer", f"{START}.test_190_a_late_rename_meets_a_worker_with_the_same_process_number"
N180, N181 = f"{SUB}.test_180_two_commands_with_the_same_process_number", f"{SUB}.test_181_a_state_counts_only_with_the_number_that_was_asked_for"
N182, N183 = f"{SUB}.test_182_every_submission_keeps_answers_of_its_own", f"{SUB}.test_183_a_batch_file_that_is_not_whole_is_not_submitted"
N187 = f"{SUB}.test_187_a_command_that_cannot_make_a_folder_of_its_own"
O149, O153 = "TestR3V28Start.test_149_a_start_that_cannot_be_recorded_leaves_nothing", "TestR3V28Rules.test_153_a_stopped_status_leaves_no_answer_for_a_later_one"
O157, O175 = "TestR3V29Records.test_157_a_worker_removes_only_what_it_made", "TestR3V291Start.test_175_an_error_after_the_folder_was_made"
O176, O129 = "TestR3V291Start.test_176_the_note_goes_first_and_the_folder_last", "TestR3V27Accounting.test_129_a_later_query_never_leaves_an_older_state"
O156 = "TestR3V29Submission.test_156_a_submission_whose_answer_is_lost"
STARTS = [N184, N185, N188, N189, N190, O149, O157, O175, O176]

MUTANTS = [
    # (id, what is taken out, file, old text, new text, tests)
    ("M01", "any owner's mark counts as one's own", T, "return (at_dir / OWNER_NAME).read_bytes() == own.name.encode(\"ascii\")", "return bool((at_dir / OWNER_NAME).read_bytes())", STARTS),
    ("M02", "the mark is put into the folder after it has its name", T,
     "        with open(own / OWNER_NAME, \"wb\") as fh:\n            fh.write(own.name.encode(\"ascii\"))\n        os.rename(own, at_dir)\n",
     "        os.rename(own, at_dir)\n        with open(at_dir / OWNER_NAME, \"wb\") as fh:\n            fh.write(own.name.encode(\"ascii\"))\n", STARTS),
    ("M03", "a mark that cannot be read counts as one's own", T, "        return (at_dir / OWNER_NAME).read_bytes() == own.name.encode(\"ascii\")\n    return False\n",
     "        return (at_dir / OWNER_NAME).read_bytes() == own.name.encode(\"ascii\")\n    return True\n", STARTS),
    ("M04", "the undo does not ask whose folder it is", T, "    if _is_ours(at_dir, own):\n        left = stays(_temporary(note)", "    if _there(at_dir):\n        left = stays(_temporary(note)", STARTS),
    ("M05", "the attempt folder is emptied in its place, not put aside first", T, "stays(at_dir, lambda p: os.rename(p, gone), lambda p: _is_ours(p, own))", "stays(at_dir, shutil.rmtree, lambda p: _is_ours(p, own))", STARTS),
    ("M06", "the attempt's name is given back first, the note goes afterwards", T,
     "        left = stays(_temporary(note), Path.unlink) + stays(note, Path.unlink)\n        left += [f\"{at_dir.name} (left with it)\"] if left else stays(at_dir, lambda p: os.rename(p, gone), lambda p: _is_ours(p, own))\n",
     "        left = stays(at_dir, lambda p: os.rename(p, gone), lambda p: _is_ours(p, own))\n        left += stays(_temporary(note), Path.unlink) + stays(note, Path.unlink)\n", STARTS),
    ("M07", "the file on its way to the note is not looked for", T, "left = stays(_temporary(note), Path.unlink) + stays(note, Path.unlink)", "left = stays(note, Path.unlink)", STARTS),
    ("M08", "the private folder stays where its rename can still find it", T, "stays(reserve, Path.unlink) + stays(own, lambda p: os.rename(p, gone))", "stays(reserve, Path.unlink)", STARTS),
    ("M09", "the private folder is emptied under its first name", T, "stays(own, lambda p: os.rename(p, gone))", "stays(own, shutil.rmtree)", STARTS),
    ("M10", "'cannot be looked at' is 'not there'", T, "    except (OSError, MemoryError):\n        return None\n\n\ndef _undo_start", "    except (OSError, MemoryError):\n        return False\n\n\ndef _undo_start", STARTS),
    ("M11", "a temporary name is made from the process number alone", T, "return path.with_name(f\".{path.name}.{os.getpid()}.{_PROCESS}.tmp\")", "return path.with_name(f\".{path.name}.{os.getpid()}.tmp\")", STARTS),
    ("M12", "the worker does not look again after its rename", T, "        if not _is_ours(at_dir, own):   # from here on", "        if False:   # from here on", STARTS),
    ("M13", "the end word counts when it is shortened", T, "(sys.argv if argv is None else argv)[-1] != \"--line-end\"", "not a.line_end", [N186]),
    ("M14", "--arms: a missing one is all nine arms again (with the end word still asked for)", T, "ap.add_argument(\"--arms\", type=str, default=None,", "ap.add_argument(\"--arms\", type=str, default=\"all\",", [N186]),
    ("M15", "the end word is not asked for", T, "if a.arms is None or (a.mark is not None and (sys.argv if argv is None else argv)[-1] != \"--line-end\"):", "if a.arms is None:", [N186]),
    ("M16", "the command's folder is named by its process number", S, "made=\"$(mktemp -d \"$RUN/.s3r3_call.XXXXXXXXXX\" 2>/dev/null)\" || return 2", "made=\"$RUN/.s3r3_call.$$\"; mkdir -p \"$made\" || return 2", [N180, N182, O153, N187]),
    ("M17", "a row counts whoever's it is (the number is cut off)", S, "\"${jid}|\"*) acc=\"$(exact_state \"${acc_line#\"${jid}|\"}\" || true)\" ;;", "*) acc=\"$(exact_state \"${acc_line#*|}\" || true)\" ;;", [N180, N181]),
    ("M18", "the number may be the beginning of a longer one", S, "\"${jid}|\"*) acc=\"$(exact_state \"${acc_line#\"${jid}|\"}\" || true)\" ;;", "\"${jid}\"*) acc=\"$(exact_state \"${acc_line##*|}\" || true)\" ;;", [N181]),
    ("M19", "the end of the batch file is not read again", S, "if [ \"$(tail -c 11 \"$new\" 2>/dev/null)\" = \"--line-end\" ] && mv -fT \"$new\" \"$sb\"; then", "if [ -f \"$new\" ] && mv -fT \"$new\" \"$sb\"; then", [N183]),
    ("M20", "an error while the batch file is written is not looked at", S, "<<SBATCH_EOF || rm -f \"$new\"", "<<SBATCH_EOF", [N183]),
    ("M21", "rerun submits whatever write_sbatch says", S, "write_sbatch \"$sb\" 1 1 \"$arm\" \"$att\" \"$LOCK_JOB\" \"\" \"$acc\" || return 2", "write_sbatch \"$sb\" 1 1 \"$arm\" \"$att\" \"$LOCK_JOB\" \"\" \"$acc\"", [N183]),
    ("M22", "the batch file is written in its place (no rename)", S, "mv -fT \"$new\" \"$sb\"; then", "cat \"$new\" > \"$sb\"; then", [N183]),
    ("M23", "the copy of the answers is named by the attempt alone", S, "acc=\"$RUN/${name}.${CALL##*.}.accounting.txt\"", "acc=\"$RUN/${name}.accounting.txt\"", [N182]),
    ("M24", "the command's folder stays when the command ends", S, "    rm -rf \"$CALL\"\n}\n", "}\n", [N180, O129, O153, N187]),
    ("M25", "folders of killed commands are never removed", S, "    find \"$RUN/\" -maxdepth 1 -type d -name '.s3r3_call.*' -mmin +1440 -exec rm -rf {} + 2>/dev/null\n", "", [O153]),
    ("M26", "folders of other commands are removed at once", S, "-mmin +1440 -exec rm -rf {} +", "-exec rm -rf {} +", [N180, O153]),
    ("M27", "a submission goes on without a folder of its own", S, "take_submission() {\n    local ids\n    own_folder || { echo \"STOP this command could not make a folder of its own in ${RUN} (no room or no permission there) - nothing was submitted\"; return 2; }\n", "take_submission() {\n    local ids\n    own_folder\n", [N187]),
    ("M28", "release has no folder of its own", S, "    LOCK_SENT=1\n    own_folder\n    case \"$LOCK_MARK\" in", "    LOCK_SENT=1\n    case \"$LOCK_MARK\" in", [O156]),
    ("M29", "the worker says nothing about a folder it leaves alone", T, "        there = not left and _there(at_dir) is not False", "        there = False", [N185, N189, O175]),
    ("M30", "the arm's folder is not listed before the mark is read", T, "    with contextlib.suppress(OSError, MemoryError):\n        os.listdir(at_dir.parent)\n", "", [N185]),
    # written after the author's list was read, so that at least ten are in neither of the two lists above
    ("M31", "after the undo, whatever stands under the attempt's name counts as this worker's left-over", T, "stays(at_dir, lambda p: os.rename(p, gone), lambda p: _is_ours(p, own))", "stays(at_dir, lambda p: os.rename(p, gone))", STARTS),
    ("M32", "one round file for all commands", S, "    ACC_ROUND=\"$CALL/job_accounting_round\"\n    SQ_ERR=\"$CALL/squeue_err\"\n", "    ACC_ROUND=\"$OUT/.job_accounting_round\"\n    SQ_ERR=\"$CALL/squeue_err\"\n", [N180, O129, O153]),
    ("M33", "one file for the answers of all commands", S, "    CALL=\"$made\"\n    SUBMIT_ACC=\"$CALL/answers\"\n", "    CALL=\"$made\"\n    SUBMIT_ACC=\"$RUN/.s3r3_submit_accounting\"\n", [N180, N182, O153]),
    ("M34", "a batch file may land inside a folder of its name", S, "mv -fT \"$new\" \"$sb\"; then", "mv -f \"$new\" \"$sb\"; then", [N183]),
    ("M35", "at the end the command's folder goes before the open submission is settled", S, "    local cut=\"$LOCK_HELD$LOCK_SENT\"\n", "    local cut=\"$LOCK_HELD$LOCK_SENT\"\n    rm -rf \"$CALL\"\n", [O156]),
    ("M36", "the mark names the arm, not the worker", T, "own.name.encode(\"ascii\"))\n        os.rename(own, at_dir)", "aid.encode(\"ascii\"))\n        os.rename(own, at_dir)", STARTS),
    ("M37", "the name for what is put aside is the same for all workers", T, "gone = record_hashes_path(at_dir), own.with_name(f\"{own.name}.gone\")", "gone = record_hashes_path(at_dir), own.with_name(f\".{at_dir.name}.gone\")", STARTS),
    ("M38", "the undo of a start does not stop at a mark it cannot read a second time", T, "    if _is_ours(at_dir, own):\n        left = stays(_temporary(note)", "    if _is_ours(at_dir, own) or (_there(at_dir) and not own.exists()):\n        left = stays(_temporary(note)", STARTS),
]


# the same guard is taken out, in the same or nearly the same way, by the author's list (mutants_v293.py)
ALSO_THEIRS = {"M04": "D03", "M05": "D10", "M06": "D09", "M07": "D05", "M09": "D17", "M11": "D18", "M12": "D01", "M14": "D20", "M15": "D21", "M16": "E01", "M17": "E02",
               "M19": "E20", "M20": "E21", "M21": "E24", "M24": "E11", "M25": "E09", "M26": "E10", "M27": "E07", "M28": "E08", "M29": "D12", "M30": "D11"}


# the tests that start the runner, or a worker (for a mutant that its own tests do not see; test_163 needs a file that the copy of the tree
# does not have and fails there for that reason alone, whatever the mutant)
WIDE = {S: ["TestR3Runner", "TestR3V2Accounting", "TestR3V24Accounting", "TestR3V27Accounting", "TestR3V28Submission", "TestR3V28Rules", "TestR3V29Submission",
            "TestR3V291Submission", "TestR3V292Submission", "TestR3V293Submission"],
        T: ["TestR3V27HonestCuts", "TestR3V27WriteBinding", "TestR3V28Start", "TestR3V29Records", "TestR3V291Start", "TestR3V293Start"]}


def run(tests: list[str], tree: Path, timeout: float) -> list[tuple[str, str, float, str]]:
    env = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")}
    env.update(USER="tester", S3R3_SKIP_HEAVY="1", PYTHONPATH=str(tree / "scripts"))
    out = []
    for x in tests:
        t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-B", "-m", "unittest", f"test_coating_mpm_stage3b0_r3.{x}"], cwd=tree, env=env, capture_output=True, text=True, timeout=timeout)
            txt = p.stderr
            res = "passes" if p.returncode == 0 else "FAILS"
        except subprocess.TimeoutExpired:
            txt, res = "", "TIMEOUT"
        why = ""
        if res == "FAILS":
            sub = re.findall(r"^(?:FAIL|ERROR): .*$", txt, re.M)
            err = [ln for ln in txt.splitlines() if re.match(r"(AssertionError|\w+Error|\w+Exception)", ln)]
            why = f"{len(sub)} sub-case(s); first: {sub[0][:170] if sub else '-'} || {err[0][:260] if err else '-'}"
        out.append((x.split('.')[1][:8] if "." in x else x, res, time.time() - t0, why))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--baseline", action="store_true", help="the unchanged tree first")
    ap.add_argument("--wide", action="store_true", help="every test class that starts the runner (or a worker)")
    ap.add_argument("--timeout", type=float, default=900)
    a = ap.parse_args()
    new = common.tree("new")
    only = {x for x in a.only.split(",") if x}
    if a.list:
        for m in MUTANTS:
            print(m[0], m[1])
        return 0
    work = Path(os.environ["COAT_ATK_WORK"]) / "mut"
    if a.baseline:
        tests = sorted({x for m in MUTANTS if (m[0] in only if only else m[0] not in ALSO_THEIRS) for x in m[5]})
        for name, res, sec, why in run(tests, new, a.timeout):
            print(f"base  {name} {res} {sec:.0f} s {why}", flush=True)
    seen = 0
    todo = [m for m in MUTANTS if (m[0] in only if only else m[0] not in ALSO_THEIRS)]
    for mid, what, file, old, neu, tests in todo:
        shutil.rmtree(work, ignore_errors=True)
        shutil.copytree(new, work, ignore=shutil.ignore_patterns("__pycache__"))
        p = work / file
        txt = p.read_text(encoding="utf-8")
        n = txt.count(old)
        if n != 1:
            print(f"{mid}   NOT APPLIED ({n} places): {what}", flush=True)
            continue
        p.write_text(txt.replace(old, neu), encoding="utf-8")
        g = subprocess.run([sys.executable, "-B", str(work / "scripts" / "make_coating_stage3b0_r3_block.py")], capture_output=True, text=True)
        if g.returncode:
            print(f"{mid}   generator refused: {(g.stdout + g.stderr)[-300:]}", flush=True)
        if mid == "M36":     # the look compares with what the mark says now
            p.write_text(p.read_text(encoding="utf-8").replace("read_bytes() == own.name.encode(\"ascii\")", "read_bytes() == at_dir.parent.name.encode(\"ascii\")"), encoding="utf-8")
            subprocess.run([sys.executable, "-B", str(work / "scripts" / "make_coating_stage3b0_r3_block.py")], check=True, capture_output=True)
        got = run(WIDE[file] if a.wide else tests, work, a.timeout)
        hit = [x for x in got if x[1] != "passes"]
        seen += bool(hit)
        print(f"{mid} {'seen ' if hit else 'NOT SEEN'} {what}", flush=True)
        for name, res, sec, why in got:
            if res != "passes" or not hit:
                print(f"       {name} {res} ({sec:.0f} s) {why}", flush=True)
    print(f"mutants={len(todo)} seen={seen}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
