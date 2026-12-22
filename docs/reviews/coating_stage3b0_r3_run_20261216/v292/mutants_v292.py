#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.9.2 (the short check of v2.9.1, ledger CK291-01 / 02; DEVELOPMENT_DATA_ONLY, tests only).
C.. = one new guard of the runner removed or weakened, N22 = a neutral comment (control: it must survive).  The machinery is
v27/mutants_v27.py's (scratch copy, the runner's pins made again for every mutation); only the list is new.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v292/mutants_v292.py --dest <empty scratch folder> --timeout 240 [--only C01] [--part 1/2]
"""
from __future__ import annotations

import runpy
from pathlib import Path

M = runpy.run_path(str(Path(__file__).resolve().parent.parent / "v27" / "mutants_v27.py"))
RUN = M["RUN"]

T178 = "test_178_a_launch_that_starts_and_is_lost_while_start_asks"
T179 = "test_179_a_command_that_comes_back_late"

LOOK = "        # v2.9.2 (CK291-01): once more after the answers: the job may have started, and be over, since the first look\n"
ASKS = "        own_answers || return 2\n"
AGAIN = """        if any_attempt; then
            echo "STOP a job id is already recorded in this folder and arms have started (one launch per folder) - use status / rerun"
            return 2
        fi
"""

# (id, file, old, new, tests, what)
MUTATIONS: list[tuple[str, str, str, str, tuple[str, ...], str]] = [
    ("N22", RUN, "set_marker_aside() {", "set_marker_aside() {   # neutral", (T178, T179), "neutral comment in the runner (control: must survive)"),
    ("C01", RUN, LOOK + AGAIN, LOOK, (T178,), "start does not look for attempts again after the answers (v2.9.1)"),
    ("C02", RUN, ASKS + LOOK + AGAIN, AGAIN + ASKS, (T178,), "the second look stands before the answers"),
    ("C03", RUN, "    if [ -n \"$LOCK_HAD\" ] && [ \"$(marker_number \"$mark\")\" = \"$LOCK_HAD\" ]; then\n        mv -fT", "    if [ -n \"$LOCK_HAD\" ]; then\n        mv -fT", (T179,),
     "whatever number the marker holds is renamed (v2.9.1)"),
    ("C04", RUN, "        if [ -z \"$got\" ] || [ \"$got\" = \"$LOCK_HAD\" ]; then", "        if true; then", (T179,), "what was renamed is not looked at"),
    ("C05", RUN, "            mv -nT \"$aside\" \"$mark\" 2>/dev/null\n", "", (T179,), "another job's number is not put back"),
    ("C06", RUN, "(${LOCK_MARK}: job ${got}) - nothing was submitted\"\n            return 2", "(${LOCK_MARK}: job ${got}) - nothing was submitted\"\n            return 0", (T179,),
     "it submits all the same after putting the number back"),
]
if __name__ == "__main__":
    M["main"].__globals__["MUTATIONS"] = MUTATIONS
    raise SystemExit(M["main"]())
