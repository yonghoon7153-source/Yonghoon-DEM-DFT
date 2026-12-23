#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.9.3 (ledger R3V9C-P101 / P102, R3V9A-P201; DEVELOPMENT_DATA_ONLY, tests only).
D.. = one new guard of the tool removed or weakened, E.. = one of the runner, N23 / N24 = a neutral comment in the tool / the runner (controls: they
must survive).  The machinery is v27/mutants_v27.py's (scratch copy, the runner's pins made again for every mutation, a tool mutation keeps the line
count); only the list is new.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v293/mutants_v293.py --dest <empty scratch folder> --timeout 300 [--only D01] [--part 1/2]
"""
from __future__ import annotations

import runpy
from pathlib import Path

M = runpy.run_path(str(Path(__file__).resolve().parent.parent / "v27" / "mutants_v27.py"))
DRV, RUN = M["DRV"], M["RUN"]

T129 = "test_129_a_later_query_never_leaves_an_older_state"
T149 = "test_149_a_start_that_cannot_be_recorded_leaves_nothing"
T153 = "test_153_a_stopped_status_leaves_no_answer_for_a_later_one"
T156 = "test_156_a_submission_whose_answer_is_lost"
T157 = "test_157_a_worker_removes_only_what_it_made"
T175 = "test_175_an_error_after_the_folder_was_made"
T176 = "test_176_the_note_goes_first_and_the_folder_last"
T180 = "test_180_two_commands_with_the_same_process_number"
T181 = "test_181_a_state_counts_only_with_the_number_that_was_asked_for"
T182 = "test_182_every_submission_keeps_answers_of_its_own"
T183 = "test_183_a_batch_file_that_is_not_whole_is_not_submitted"
T184 = "test_184_a_start_that_fails_leaves_another_workers_folder"
T185 = "test_185_a_worker_looks_whose_folder_it_is"
T186 = "test_186_a_line_that_was_cut_computes_nothing"
T187 = "test_187_a_command_that_cannot_make_a_folder_of_its_own"
T188 = "test_188_what_a_worker_that_gives_up_leaves"
T189 = "test_189_a_look_that_fails_is_no_answer"
T190 = "test_190_a_late_rename_meets_a_worker_with_the_same_process_number"

NAMED = "        os.rename(own, at_dir)\n"
LOOKS = "        if not _is_ours(at_dir, own):   # from here on"
ASIDE = "stays(own, lambda p: os.rename(p, gone))"
OTHER = f"    left, other = [], stays(reserve, Path.unlink) + {ASIDE}\n    if _is_ours(at_dir, own):\n"
FILES = "stays(_temporary(note), Path.unlink) + stays(note, Path.unlink)"
BACK = "stays(at_dir, lambda p: os.rename(p, gone), lambda p: _is_ours(p, own))"
GIVE = f'        left += [f"{{at_dir.name}} (left with it)"] if left else {BACK}\n'
LINE = '    if a.arms is None or (a.mark is not None and (sys.argv if argv is None else argv)[-1] != "--line-end"):\n'
SAID = "with --mark the last word --line-end) - nothing was computed\", file=sys.stderr)\n        return 2\n"
WHOLE = '    if [ "$(tail -c 11 "$new" 2>/dev/null)" = "--line-end" ] && mv -fT "$new" "$sb"; then\n'
STOP = '    own_folder || { echo "STOP this command could not make a folder of its own in ${RUN} (no room or no permission there) - nothing was submitted"; return 2; }\n'
AGE = "    find \"$RUN/\" -maxdepth 1 -type d -name '.s3r3_call.*' -mmin +1440 -exec rm -rf {} + 2>/dev/null\n"

# (id, file, old, new, tests, what)
MUTATIONS: list[tuple[str, str, str, str, tuple[str, ...], str]] = [
    ("N23", DRV, 'OWNER_NAME = "owner.txt"\n', 'OWNER_NAME = "owner.txt"   # neutral\n', (T184, T185, T188, T189, T190), "neutral comment in the tool (control: must survive)"),
    ("N24", RUN, "own_folder() {\n", "own_folder() {   # neutral\n", (T180, T187), "neutral comment in the runner (control: must survive)"),
    # --- R3V9C-P102: whose an attempt is
    ("D01", DRV, LOOKS, "        if False:   # from here on", (T185,), "the answer about the folder is believed, the mark is not read"),
    ("D02", DRV, NAMED, "        at_dir.mkdir(exist_ok=True), os.replace(own / OWNER_NAME, at_dir / OWNER_NAME)\n", (T157,),
     "a folder that is there already is taken over"),
    ("D03", DRV, OTHER, OTHER.replace("if _is_ours(at_dir, own):", "if True:"), (T175, T184), "what stands under the attempt's name is taken back without the mark"),
    ("D04", DRV, OTHER, f"    ours, left, other = _is_ours(at_dir, own), [], stays(reserve, Path.unlink) + {ASIDE}\n    if ours:\n", (T188,),
     "whose folder it is, is looked at before the worker's own folder is gone"),
    ("D05", DRV, f"        left = {FILES}\n", "        left = stays(note, Path.unlink)\n", (T188,), "the file the note was written to is not looked at"),
    ("D06", DRV, "        if now:\n            try:\n", "        if True:\n            try:\n", (T188,), "a removal is asked for without looking whether there is anything"),
    ("D07", DRV, "            now = there(p)\n", "            now = bool(why)\n", (T188,), "an error about a removal is believed"),
    ("D08", DRV, GIVE, f"        left += {BACK}\n", (T149,), "the folder is given back although the note stays"),
    ("D09", DRV, f"        left = {FILES}\n{GIVE}", f"        left = {BACK}\n        left += {FILES}\n", (T176,), "the folder is given back before the note (CA29-07)"),
    ("D10", DRV, BACK, "stays(at_dir, shutil.rmtree, lambda p: _is_ours(p, own))", (T188,), "the folder is emptied under the attempt's name, not renamed in one step"),
    ("D11", DRV, "        os.listdir(at_dir.parent)\n", "        pass\n", (T185,), "a client that remembers that there was no folder is not made to look again"),
    ("D12", DRV, "        there = not left and _there(at_dir) is not False   # not ours", "        there = False   # not ours", (T175, T185), "a folder that is left alone is not named in the log"),
    ("D13", DRV, "        return [] if now is False else [p.name", "        return [] if not now else [p.name", (T189,), "what cannot be looked at counts as gone (os.path.lexists; the first draft)"),
    ("D14", DRV, "        if now:\n            try:\n", "        if now is not False:\n            try:\n", (T189,), "what cannot be looked at is asked to be removed"),
    ("D15", DRV, "    except (OSError, MemoryError):\n        return None\n\n\ndef _undo_start", "    except OSError:\n        return None\n\n\ndef _undo_start", (T189,), "a look without memory ends the worker"),
    ("D16", DRV, "    with contextlib.suppress(OSError, MemoryError):\n        return (at_dir / OWNER_NAME)", "    with contextlib.suppress(OSError):\n        return (at_dir / OWNER_NAME)", (T189,),
     "a mark that cannot be read for want of memory ends the worker"),
    ("D17", DRV, ASIDE, "stays(own, shutil.rmtree)", (T188,), "the worker's own folder is emptied under the name a late rename knows (the second draft)"),
    ("D18", DRV, 'f".{path.name}.{os.getpid()}.{_PROCESS}.tmp"', 'f".{path.name}.{os.getpid()}.tmp"', (T190,), "a temporary name is made from the process number alone"),
    ("D19", DRV, "    return left, other + stays(gone, shutil.rmtree)\n", "    return left, other\n", (T149,), "the folder put aside is never removed"),
    # --- R3V9A-P201, the tool
    ("D20", DRV, 'ap.add_argument("--arms", type=str, default=None,', 'ap.add_argument("--arms", type=str, default="all",', (T186,), "--arms has a silent default again"),
    ("D21", DRV, LINE, "    if a.arms is None:\n", (T186,), "the last word of the line is not asked for"),
    ("D22", DRV, SAID, SAID.replace("return 2", 'return 2 if a.mark is None or claim_submission(a.mark, os.environ.get("SLURM_JOB_ID")) else 2'), (T186,),
     "a cut line is refused only after the job has written its number down"),
    # --- R3V9C-P101
    ("E01", RUN, '    made="$(mktemp -d "$RUN/.s3r3_call.XXXXXXXXXX" 2>/dev/null)" || return 2\n', '    made="$RUN/.s3r3_call.$$"\n    mkdir -p "$made" || return 2\n', (T180,),
     "the folder is named by the process number"),
    ("E02", RUN, '            "${jid}|"*) acc="$(exact_state "${acc_line#"${jid}|"}" || true)" ;;\n', '            *"|"*) acc="$(exact_state "${acc_line#*|}" || true)" ;;\n', (T181,),
     "the number in the row is not compared"),
    ("E03", RUN, '            "${jid}|"*) acc="$(exact_state "${acc_line#"${jid}|"}" || true)" ;;\n', '            *"${jid}|"*) acc="$(exact_state "${acc_line##*"${jid}|"}" || true)" ;;\n',
     (T181,), "the number in the row may be a longer one that ends with it"),
    ("E04", RUN, 'acc="$RUN/${name}.${CALL##*.}.accounting.txt"', 'acc="$RUN/${name}.$$.accounting.txt"', (T182,), "one arm: the kept answers are named by the process number"),
    ("E05", RUN, 'acc="$RUN/rerun_env.${CALL##*.}.accounting.txt"', 'acc="$RUN/rerun_env.$$.accounting.txt"', (T182,), "the nine-arm change: the same"),
    ("E06", RUN, STOP + '    if now="$(do_status', '    own_folder\n    if now="$(do_status', (T187,), "own answers without a folder of its own"),
    ("E07", RUN, STOP + '    if mkdir "$SUBMIT_LOCK"', '    own_folder\n    if mkdir "$SUBMIT_LOCK"', (T187,), "a submission without a folder of its own"),
    ("E08", RUN, "    LOCK_SENT=1\n    own_folder\n", "    LOCK_SENT=1\n", (T156,), "release cannot write the number down"),
    ("E09", RUN, AGE, "", (T153,), "what killed commands left piles up"),
    ("E10", RUN, AGE, AGE.replace(" -mmin +1440", ""), (T153,), "the folder of a command that may be at work is removed"),
    ("E11", RUN, '    rm -rf "$CALL"\n}\n', "    :\n}\n", (T129, T153), "a command leaves its folder behind"),
    ("E12", RUN, 'SQ_ERR="/dev/null"\n', 'SQ_ERR="$CALL/squeue_err"\n', (T187,), "without a folder the queue is not asked"),
    ("E13", RUN, "    own_folder\n    if [ -n \"$copy\" ]; then\n        : > \"$copy\"\n", "    if [ -n \"$copy\" ]; then\n        : > \"$copy\"\n", (T129,), "status makes no folder"),
    # --- R3V9A-P201, the runner
    ("E20", RUN, WHOLE, '    if mv -fT "$new" "$sb"; then\n', (T183,), "the end of the batch file is not read again"),
    ("E21", RUN, "<<SBATCH_EOF || rm -f \"$new\"\n", "<<SBATCH_EOF\n", (T183,), "an error of the write is not looked at"),
    ("E22", RUN, WHOLE, WHOLE.replace(' && mv -fT "$new" "$sb"; then', ' ]; then\n        mv -fT "$new" "$sb"').replace('"--line-end" ] ]; then', '"--line-end" ]; then'), (T183,),
     "a batch file that did not get its name is submitted"),
    ("E23", RUN, '"all" 1 "$LOCK_JOB" || return 2\n', '"all" 1 "$LOCK_JOB"\n', (T183,), "the launch does not stop"),
    ("E24", RUN, '"$att" "$LOCK_JOB" "" "$acc" || return 2\n', '"$att" "$LOCK_JOB" "" "$acc"\n', (T183,), "one arm: does not stop"),
    ("E25", RUN, '"$LOCK_JOB" "$clean" "$acc" || return 2\n', '"$LOCK_JOB" "$clean" "$acc"\n', (T183,), "the nine-arm change does not stop"),
    ("E26", RUN, "${env_arg}${acc_arg} --line-end\n", "${env_arg}${acc_arg}\n", (T183, T186), "the line has no last word"),
]
if __name__ == "__main__":
    M["main"].__globals__["MUTATIONS"] = MUTATIONS
    raise SystemExit(M["main"]())
