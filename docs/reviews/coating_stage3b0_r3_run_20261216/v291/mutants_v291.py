#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.9.1 (the attack review of v2.9, ledger CA29-01 ... 08; DEVELOPMENT_DATA_ONLY, tests
only).  A.. = one new guard of the tool removed or weakened, B.. = one of the runner, N20 / N21 = a neutral comment (controls:
they must survive).  The machinery is v27/mutants_v27.py's (scratch copy, the runner's pins made again for every mutation, the
failing tests and their first assertion lines kept); only the list is new.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v291/mutants_v291.py --dest <empty scratch folder> --timeout 240 [--only A01,B02] [--part 1/2]
"""
from __future__ import annotations

import runpy
from pathlib import Path

M = runpy.run_path(str(Path(__file__).resolve().parent.parent / "v27" / "mutants_v27.py"))
DRV, RUN = M["DRV"], M["RUN"]

T164 = "test_164_a_finished_job_nobody_wrote_down"
T166 = "test_166_a_job_the_queue_shows_too_late"
T167 = "test_167_of_two_jobs_of_one_submission_one_computes"
T168 = "test_168_two_jobs_that_start_at_once"
T169 = "test_169_a_marker_without_a_number"
T170 = "test_170_a_number_that_cannot_be_written_down"
T171 = "test_171_the_older_marker_is_set_aside_before_the_new_job_exists"
T172 = "test_172_two_releases_at_the_same_time"
T173 = "test_173_what_the_runner_says"
T174 = "test_174_runs_that_start_together"
T175 = "test_175_an_error_after_the_folder_was_made"
T176 = "test_176_the_note_goes_first_and_the_folder_last"
T177 = "test_177_what_the_tool_says"

ASK = """        ids="$(squeue -h -u "$USER_NAME" -n "$LOCK_JOB" -o '%i' 2>/dev/null)"
        ids_rc=$?
"""
LOOK = """        now="$(marker_number "$RUN/$LOCK_MARK")"
"""
_SRC = (M["ROOT"] / RUN).read_text(encoding="utf-8")
_AT = _SRC.index(ASK, _SRC.index("settle_submission() {")) + len(ASK)
_BETWEEN = _SRC[_AT:_SRC.index(LOOK, _AT)]

# (id, file, old, new, tests, what)
MUTATIONS: list[tuple[str, str, str, str, tuple[str, ...], str]] = [
    ("N20", DRV, "def _just_starting(a: Any) -> bool:", "def _just_starting(a: Any) -> bool:  # neutral", (T170, T174, T175, T176, T177),
     "neutral comment in the tool (control: must survive)"),
    ("N21", RUN, "settle_submission() {", "settle_submission() {   # neutral", (T172, T173), "neutral comment in the runner (control: must survive)"),
    # --- the job's own number (CA29-01 / 02 / 03)
    ("A01", DRV, "        if why is not None:\n            print(f\"STOP {why} - nothing was computed\"", "        if False:\n            print(f\"STOP {why} - nothing was computed\"",
     (T167, T170), "a job that may not go on computes"),
    ("A02", DRV, "    if got != job:\n", "    if got is None:\n", (T167,), "another job's number is as good as its own"),
    ("A03", DRV, "                os.link(new, mark)   # one job", "                os.replace(new, mark)   # one job", (T168,), "the number is put over whatever stands there"),
    ("A04", DRV, "    turn.mkdir()\n    try:\n        with contextlib.suppress(FileExistsError):", "    turn.name\n    try:\n        with contextlib.suppress(FileExistsError):", (T168, T169),
     "a marker without a number / no hard links: no turn is taken"),
    ("A05", DRV, "        if marker_number(mark) is None:\n            os.replace(new, mark)", "        if True:\n            os.replace(new, mark)", (T168,), "no second look inside the turn"),
    ("A06", DRV, "        return f\"the number of job {job} could not be written into {mark.name} ({type(exc).__name__})\"", "        return None", (T170,),
     "a storage error of the writing is passed over"),
    ("A07", DRV, "            new.unlink()\n", "            pass\n", (T164, T170), "the temporary file stays"),
    ("A08", DRV, "    if not (isinstance(job, str) and _JOB_ID_RE.match(job)):\n        return \"this job has no job number", "    if False:\n        return \"this job has no job number",
     (T170,), "any text is a job number"),
    ("A09", DRV, "    return n if _JOB_ID_RE.match(n) else None\n", "    return n or None\n", (T169,), "any first line of a marker is a number"),
    ("A10", DRV, "        if marker_number(mark) is None:\n            os.replace(new, mark)", "        if marker_number(mark) is None:\n            pass", (T169, T170),
     "a marker without a number is never replaced"),
    ("A11", DRV, "            mark.touch(exist_ok=False)\n", "            pass\n", (T168,), "the marker is not made first: another job's link comes between the look and the rename"),
    ("A12", DRV, "            if mark.stat().st_size == 0:\n", "            if False:\n", (T170,), "an empty marker stays after a storage error"),
    # --- CA29-04
    ("A20", DRV, "    return isinstance(a, dict) and a.get(\"run_record\") is None and a.get(\"receipt\") is None and not _record_faults(a)", "    return False", (T174,),
     "no second look (v2.9)"),
    ("A21", DRV, " and a.get(\"receipt\") is None and not _record_faults(a)", " and a.get(\"receipt\") is None", (T174,), "damaged records are waited for as well"),
    ("A22", DRV, "        if not probs or time.monotonic() >= until or not any(", "        if not probs or not any(", (T174,), "the wait never ends"),
    ("A23", DRV, "START_WAIT_S, START_LOOK_S = 120.0, 2.0", "START_WAIT_S, START_LOOK_S = 0.0, 2.0", (T174,), "the wait is over at once"),
    ("A24", DRV, "another arm is just starting, or its records are damaged or incomplete: ask again in some minutes; ", "another arm's records are damaged or incomplete; ", (T174,),
     "the guide names damage only (v2.9)"),
    # --- CA29-05 / 07
    ("A30", DRV, "        made = None   # not known", "        made = False   # not known", (T175,), "a folder that was made with an error stays (v2.9)"),
    ("A31", DRV, "    return stays(at_dir, Path.rmdir) if made is None else [], other", "    return stays(at_dir, shutil.rmtree) if made is None else [], other", (T175,),
     "another worker's records are removed"),
    ("A32", DRV, "_undo_start(at_dir, reserve, False if there else made)", "_undo_start(at_dir, reserve, made)", (T175,), "'it exists' is taken for the worker's own folder"),
    ("A33", DRV, "    made: bool | None = False\n", "    made: bool | None = None\n", (T175,), "a failure before the mkdir touches a folder"),
    ("A34", DRV, "        return stays(record_hashes_path(at_dir), Path.unlink) + stays(at_dir, shutil.rmtree), other",
     "        return stays(at_dir, shutil.rmtree) + stays(record_hashes_path(at_dir), Path.unlink), other", (T176,), "the folder first, the note second (v2.9)"),
    ("A35", DRV, "            if not (made is None and p == at_dir and getattr(exc, \"errno\", None) in (errno.ENOTEMPTY, errno.EEXIST)):", "            if True:", (T175,),
     "another worker's folder is called one that could not be removed"),
    ("A36", DRV, "        if there:\n            print(f\"[NOT_STARTED]", "        if False:\n            print(f\"[NOT_STARTED]", (T175,), "a folder that was there already is not named"),
    # --- CA29-08 (4 · 5)
    ("A40", DRV, "        if reserve_left:\n            print(f\"[NOT_STARTED] {aid} attempt={attempt} this could not be removed: {', '.join(reserve_left)} - it counts as nothing\", flush=True)",
     "        if reserve_left:\n            print(f\"[NOT_STARTED] {aid} attempt={attempt} this could not be removed: {', '.join(reserve_left)} - the arm stays closed\", flush=True)", (T177,),
     "a reserve that stays closes the arm (v2.9)"),
    ("A41", DRV, "\", \".join(_shown_name(x) for x in others[:4])", "\", \".join(_norm_reason(x) for x in others[:4])", (T177,), "the bundle's refusal mangles the name (v2.9)"),
    ("A42", DRV, "[e if e in others else _norm_reason(e) for e in errs[:20]]", "[_norm_reason(e) for e in errs[:20]]", (T177,), "--verify-out mangles the name (v2.9)"),
    ("A43", DRV, "    return re.sub(r\"[^A-Za-z0-9._-]\", \"?\", str(name))[:60]", "    return str(name)[:60]", (T177,), "a line break in a name breaks the line"),
    # --- the runner: markers
    ("B01", RUN, " --run --mark \"${RUN}/${LOCK_MARK}\" --out", " --run --out", (T164,), "the job is not told its marker (v2.9)"),
    ("B02", RUN, "    awk 'NR == 1 { gsub(/^[ \\t\\r]+|[ \\t\\r]+$/, \"\"); if ($0 ~ /^[0-9]+$/ && length($0) <= 12) { print } } { exit }' 2>/dev/null < \"$1\"",
     "    head -n 1 \"$1\" 2>/dev/null | tr -cd '0-9'", (T169,), "any digits of a first line are a number (v2.9)"),
    ("B03", RUN, "        if [ \"$(marker_number \"$new\")\" = \"$jid\" ]; then", "        if true; then", (T169,), "a number that did not fit is put in place"),
    ("B04", RUN, "            if ln -T \"$new\" \"$mark\" 2>/dev/null; then", "            if mv -fT \"$new\" \"$mark\" 2>/dev/null; then", (T167,), "the command's number goes over another job's"),
    ("B05", RUN, "                if [ -e \"$mark\" ] && [ -z \"$(marker_number \"$mark\")\" ]; then\n                    mv -fT", "                if true; then\n                    mv -fT", (T167,),
     "'ln, else mv' without a look: over another job's number"),
    ("B06", RUN, "            elif mkdir \"$(marker_turn \"$mark\")\" 2>/dev/null; then", "            elif true; then", (T169,), "the runner takes no turn"),
    ("B07", RUN, "    if [ -n \"$now\" ]; then\n        return 3\n    fi\n    return 1", "    if [ -n \"$now\" ]; then\n        return 0\n    fi\n    return 1", (T167,),
     "another job's number passes for the submitted one"),
    ("B08", RUN, "    find \"$(marker_turn \"$mark\")\" -maxdepth 0 -mmin +5 -exec rmdir {} \\; 2>/dev/null", "    rmdir \"$(marker_turn \"$mark\")\" 2>/dev/null", (T169,),
     "a turn is taken away while a process may be in it"),
    ("B09", RUN, "    find \"$(marker_turn \"$mark\")\" -maxdepth 0 -mmin +5 -exec rmdir {} \\; 2>/dev/null", "    :", (T169,), "a turn left by a killed process stays for good"),
    ("B10", RUN, "        set_marker_aside || return 2", "        :", (T171,), "the new job finds the older job's number (v2.9)"),
    ("B11", RUN, "        set_marker_aside || return 2", "        set_marker_aside", (T171,), "submitted although the older number still stands there"),
    ("B12", RUN, "                ( set -C; : > \"$mark\" ) 2>/dev/null\n                if [ -e \"$mark\" ] && [ -z", "                :\n                if [ -z", (T167,),
     "the marker is not made first: a job's link comes between the look and the rename"),
    ("B13", RUN, "                find \"$mark\" -maxdepth 0 -type f -size 0 -delete 2>/dev/null\n", "                :\n", (T169,), "an empty marker stays when the rename fails"),
    # --- the runner: settling
    ("B20", RUN, "        now=\"$(marker_number \"$RUN/$LOCK_MARK\")\"\n        if [ -n \"$now\" ] && [ \"$now\" = \"$LOCK_HAD\" ]; then", "        now=\"\"\n        if [ -n \"$now\" ] && [ \"$now\" = \"$LOCK_HAD\" ]; then",
     (T164,), "only the queue is asked (v2.9)"),
    ("B21", RUN, "        if [ -n \"$now\" ] && [ \"$now\" = \"$LOCK_HAD\" ]; then", "        if false; then", (T171,), "the older job's number settles the new submission"),
    ("B22", RUN, ASK + _BETWEEN + LOOK, LOOK + ASK + _BETWEEN, (T164,), "the marker is looked at before the queue is asked: a job may start and end in between"),
    ("B24", RUN, "    if lock_is_anothers; then\n        echo \"STOP the open submission", "    if false; then\n        echo \"STOP the open submission", (T172,), "an old answer is written into a new submission"),
    ("B25", RUN, "        echo \"  NOTE the lock in this folder is another command's by now: it is left as it is\"", "        rm -rf \"$SUBMIT_LOCK\"", (T172,),
     "another submission's lock is removed (v2.9)"),
    ("B27", RUN, "        LOCK_NOTE=\"$(cat \"$SUBMIT_LOCK/what\" 2>/dev/null)\"    # what it could write", "        :    # what it could write", (T169,),
     "a command that cannot note its submission leaves its lock"),
    # --- the runner: refusals and words
    ("B30", RUN, "    require_marker || return 2\n    no_open_submission || return 2\n    require_py || return 2\n    if any_attempt", "    require_marker || return 2\n    require_py || return 2\n    if any_attempt", (T173,),
     "start does not look at the lock first (v2.9)"),
    ("B31", RUN, "        no_open_submission || return 2\n        echo \"STOP the lock folder", "        echo \"STOP a submission from this folder is open: release\"\n        return 2\n        echo \"STOP the lock folder", (T173,),
     "a lock that cannot be made is called an open submission (v2.9)"),
    ("B32", RUN, "    if any_attempt; then\n        if [ -n \"$(marker_number \"$RUN/jobid.txt\")\" ]; then\n            echo \"STOP a job id", "    if [ -n \"$(marker_number \"$RUN/jobid.txt\")\" ] && any_attempt; then\n        if true; then\n            echo \"STOP a job id",
     (T173,), "a second launch beside started arms when the number is missing (v2.9)"),
    ("B33", RUN, "    if [ -n \"$(marker_number \"$RUN/jobid.txt\")\" ] || any_attempt; then", "    if [ -n \"$(marker_number \"$RUN/jobid.txt\")\" ]; then", (T173,),
     "summary / bundle refuse arms on disk without the launch's number (v2.9)"),
    ("B34", RUN, "        if [ -s \"$cur\" ]; then\n            echo \"STOP the accounting", "        if false; then\n            echo \"STOP the accounting", (T173,), "older answers that still stand 'no longer count' (v2.9)"),
    ("B35", RUN, "    if slurm_checks \"$CPUS\" \"$WORKERS\" \"$more\"; then", "    if slurm_checks \"$CPUS\" \"$WORKERS\"; then", (T166,), "start does not say how the waiting launch gets its number"),
    ("B36", RUN, "    if settle_submission && [ \"$cut\" = \"11\" ] && [ -z \"$SENT_ID\" ]; then", "    if settle_submission && false; then", (T166,), "a cut command does not say how it stands"),
    ("B37", RUN, "    echo \"STOP sbatch submission failed (rc=${sb_rc}): ${NO_JOB}\"", "    echo \"STOP sbatch submission failed (rc=${sb_rc})\"", (T173,), "a failed sbatch does not say that nothing was computed"),
]
if __name__ == "__main__":
    M["main"].__globals__["MUTATIONS"] = MUTATIONS
    raise SystemExit(M["main"]())
