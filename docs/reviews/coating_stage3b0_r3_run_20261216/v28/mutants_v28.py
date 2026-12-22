#!/usr/bin/env python3
"""Mutation check for coating r3 tool v2.8 (the independent attack review of v2.7, ledger CA27-*; DEVELOPMENT_DATA_ONLY,
tests only).  Z.. = one changed line of the tool removed or weakened, V.. = one of the runner, N10 / N11 = a neutral
comment (controls: they must survive).  The machinery is v27/mutants_v27.py's (scratch copy, the runner's pins made again
for every mutation, the failing tests and their first assertion lines kept); only the list is new.

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v28/mutants_v28.py --dest <empty scratch folder> [--only Z01,V02] [--part 1/3]

The older lists again on this tool:  v27/mutants_v27.py --dest <folder>  ·  v27/mutants_v27.py --dest <folder> --old-list
"""
from __future__ import annotations

import runpy
from pathlib import Path

M = runpy.run_path(str(Path(__file__).resolve().parent.parent / "v27" / "mutants_v27.py"))
DRV, RUN = M["DRV"], M["RUN"]

T144 = "test_144_an_allowed_run_starts_whatever_a_later_query_answers"
T145 = "test_145_a_permission_is_judged_on_its_own_commands_answers"
T146 = "test_146_a_submission_that_recorded_no_attempt_is_made_again"
T147 = "test_147_a_launch_that_started_no_arm_is_made_again"
T148 = "test_148_no_submission_is_run_again_by_slurm_itself"
T149 = "test_149_a_start_that_cannot_be_recorded_leaves_nothing"
T150 = "test_150_the_first_run_of_an_arm_that_never_started"
T151 = "test_151_a_second_run_after_a_tool_fault_closes_the_arm"
T152 = "test_152_the_summary_is_written_again_from_the_records"
T153 = "test_153_a_stopped_status_leaves_no_answer_for_a_later_one"
T154 = "test_154_a_smoke_run_refuses_the_gate_seed"
ACC = (T144, T145, T146, T153)
START = (T149, T150)
SUMM = ("test_102_summary_run_fields_have_their_written_form", "test_141_the_summary_keeps_its_labels_and_the_tool_that_wrote_it", T152)
RULE = ("test_128_permission_and_evaluation_agree_on_every_short_history", T151)
ALL = tuple(sorted({*ACC, T147, T148, *START, *SUMM, *RULE, T154}))

_LINE = ("print(f\"[START] {aid} attempt={attempt} cells={spec['cells']} seed={spec['seed']} nu={spec['nu_exact']} "
         "steps={spec['planned_steps']}\", flush=True)")
_REST = '''    except (OSError, MemoryError) as exc:
        # FileExistsError = another process has made this attempt's folder since the check above: nothing here is ours to remove
        left = [] if isinstance(exc, FileExistsError) else _undo_start(at_dir, reserve)
        print(f"[NOT_STARTED] {aid} attempt={attempt} the start could not be recorded ({type(exc).__name__}) - nothing computed", flush=True)
        if left:
            print(f"[NOT_STARTED] {aid} attempt={attempt} these could not be removed: {', '.join(left)} - the arm stays closed (first author)", flush=True)
        return aid, "NOT_STARTED"
    _on_sigterm(_raise_term)
'''
START_IN, START_OUT = f"        {_LINE}\n{_REST}", f"{_REST}    {_LINE}\n"

_ASK = """    now="$(do_status "$SUBMIT_ACC")" || { echo "STOP status"; return 2; }
    printf '%s\\n' "$now" | tail -n 1
"""
RERUN_ASKS, CHANGE_ASKS = _ASK + "    local chk chk_rc att", _ASK + "    local chk\n"

# (id, file, old, new, tests, what)
MUTATIONS: list[tuple[str, str, str, str, tuple[str, ...], str]] = [
    ("N10", DRV, "def rewrite_summary(out_dir: Path) -> str | None:", "def rewrite_summary(out_dir: Path) -> str | None:  # neutral", ALL,
     "neutral comment in the tool (control: must survive)"),
    ("N11", RUN, "submission_over() {", "submission_over() {   # neutral", ACC, "neutral comment in the runner (control: must survive)"),
    # --- CA27-01: the answers a submission was allowed on
    ("Z01", DRV, "    inp, acc = load_out(a.out), load_accounting(a.out, a.accounting)", "    inp, acc = load_out(a.out), load_accounting(a.out)", ACC,
     "the job's guard reads the folder's current accounting (v2.7)"),
    ("Z02", DRV, '        res = rerun_allowed(load_out(a.out), str(a.arm or ""), accounting=load_accounting(a.out, a.accounting))',
     '        res = rerun_allowed(load_out(a.out), str(a.arm or ""), accounting=load_accounting(a.out))', ACC, "--rerun-check ignores the command's own answers"),
    ("Z03", DRV, "        res = env_change_allowed_now(load_out(a.out), accounting=load_accounting(a.out, a.accounting))",
     "        res = env_change_allowed_now(load_out(a.out), accounting=load_accounting(a.out))", ACC, "--env-change-check ignores them"),
    ("Z04", DRV, " - nothing was computed; \"\n              \"when this job is over, the runner's same command asks the evaluator again\"", "\"\n              \"\"", ACC,
     "the guard's refusal does not say what to do"),
    ("Z05", DRV, 'JOB_END_STATES = ("COMPLETED", "FAILED", *ACCOUNTING_RESOURCE_STATES)', 'JOB_END_STATES = ("COMPLETED", *ACCOUNTING_RESOURCE_STATES)',
     (T146, T150), "a launch that ended FAILED counts as running"),
    # --- CA27-02: the start leaves nothing
    ("Z10", DRV, "        left = [] if isinstance(exc, FileExistsError) else _undo_start(at_dir, reserve)", "        left = []", START, "nothing is removed (v2.7)"),
    ("Z11", DRV, "        left = [] if isinstance(exc, FileExistsError) else _undo_start(at_dir, reserve)", "        left = _undo_start(at_dir, reserve)", START,
     "another process's attempt is removed"),
    ("Z12", DRV, "    for p, remove in ((reserve, Path.unlink), (at_dir, shutil.rmtree), (record_hashes_path(at_dir), Path.unlink)):",
     "    for p, remove in ((at_dir, shutil.rmtree), (record_hashes_path(at_dir), Path.unlink)):", START, "the reserve stays"),
    ("Z13", DRV, "    for p, remove in ((reserve, Path.unlink), (at_dir, shutil.rmtree), (record_hashes_path(at_dir), Path.unlink)):",
     "    for p, remove in ((reserve, Path.unlink), (record_hashes_path(at_dir), Path.unlink)):", START, "the attempt folder stays"),
    ("Z14", DRV, "    for p, remove in ((reserve, Path.unlink), (at_dir, shutil.rmtree), (record_hashes_path(at_dir), Path.unlink)):",
     "    for p, remove in ((reserve, Path.unlink), (at_dir, shutil.rmtree)):", START, "the hash note stays"),
    ("Z15", DRV, "    for p, remove in ((reserve, Path.unlink), (at_dir, shutil.rmtree), (record_hashes_path(at_dir), Path.unlink)):",
     "    for p, remove in ((reserve, Path.unlink), (at_dir, Path.rmdir), (record_hashes_path(at_dir), Path.unlink)):", START, "only an empty attempt folder is removed"),
    ("Z16", DRV, "        except (OSError, MemoryError) as exc:\n            left.append(f\"{p.name} ({type(exc).__name__})\")",
     "        except (OSError, MemoryError):\n            pass", START, "what could not be removed is not said"),
    ("Z17", DRV, START_IN, START_OUT, START, "the log's START line is written outside the start (a refused line burns the attempt)"),
    ("Z18", DRV, "    except (OSError, MemoryError) as exc:\n        # FileExistsError = another", "    except ZeroDivisionError as exc:\n        # FileExistsError = another",
     START, "a start that cannot be recorded stops the worker (X79 of the v2.7 list on the changed line)"),
    # --- CA27-02: the first run of an arm that never started
    ("Z20", DRV, "        elif int(attempt) > 1 or any(inp.values()):", "        elif int(attempt) > 1:", START, "the job's guard asks nothing for a first run made later"),
    ("Z21", DRV, "            if _int(a.get(\"attempt\")) == 1 and _att_rr(a) and not _att_rr(a).get(\"earlier_job_states\")]",
     "            if _int(a.get(\"attempt\")) == 1 and _att_rr(a)]", START, "a late first run counts as the launch"),
    ("Z22", DRV, "    if not runs:\n        return \"NO_FIRST_ATTEMPT\"", "    if False:\n        return \"NO_FIRST_ATTEMPT\"", START, "an empty folder: another reason"),
    ("Z23", DRV, "    if any(_att_rr(a).get(\"env_change_reason\") not in (None, \"\") for a in runs):\n        return \"ENVIRONMENT_CHANGE_RECORDED\"",
     "    if False:\n        return \"ENVIRONMENT_CHANGE_RECORDED\"", START, "a first run beside a nine-arm change"),
    ("Z24", DRV, "    if not jobs or any(acc.get(j) not in JOB_END_STATES for j in jobs):", "    if not jobs or any(j not in acc for j in jobs):", START,
     "any accounting line (RUNNING) ends the launch"),
    ("Z25", DRV, "    if not jobs or any(acc.get(j) not in JOB_END_STATES for j in jobs):", "    if False:", START, "the launch need not be over"),
    ("Z26", DRV, "    if any(_int(a.get(\"attempt\")) == 1 and _att_pin(a) not in (None, cur) for a in runs):", "    if False:", START, "a first run in any pin"),
    ("Z27", DRV, "    if any(_int(a.get(\"attempt\")) == 1 and _att_pin(a) not in (None, cur) for a in runs):",
     "    if all(_att_pin(a) not in (None, cur) for a in runs):", START, "one arm in this pin is enough"),
    ("Z28", DRV, "    if any(_att_key(a) is not None and software_key(_att_key(a)) != now for a in runs):", "    if False:", START, "a first run in any software environment"),
    ("Z29", DRV, "    if any(_att_key(a) is not None and software_key(_att_key(a)) != now for a in runs):",
     "    if any(_int(a.get(\"attempt\")) == 1 and software_key(_att_key(a)) != now for a in runs):", START, "only the first runs' environment is compared"),
    ("Z30", DRV, "job_states_of(inp.get(sp[\"arm_id\"]) or launch_runs(inp), acc)) for sp in specs]", "job_states_of(inp.get(sp[\"arm_id\"]), acc)) for sp in specs]", START,
     "a late first run does not keep what it was allowed on"),
    ("Z32", DRV, "job_states_of(inp.get(sp[\"arm_id\"]) or launch_runs(inp), acc)) for sp in specs]", "None) for sp in specs]", (T144, T150),
     "--run does not hand the state to the worker (X12 of the v2.7 list on the changed line)"),
    ("Z31", DRV, "        print(f\"{'FIRST_RUN' if res['next_attempt'] == 1 else 'RERUN'}_ALLOWED attempt={res['next_attempt']}\")",
     "        print(f\"RERUN_ALLOWED attempt={res['next_attempt']}\")", START, "--rerun-check does not name a first run"),
    # --- CA27-06
    ("Z40", DRV, "        return _as_tool(a2, \"TECH_TOOL_RERUN_IN_SAME_PIN\")", "        return _as_tool(a2, \"TECH_TOOL_RERUN_IN_SAME_PIN\", \"FIX_TOOL_NEW_PIN\")", RULE,
     "a run after a TECH-tool in the same pin leaves the arm open (v2.7)"),
    # --- CA27-07
    ("Z50", DRV, "        os.replace(p, p.with_name(kept))", "        p.unlink()", SUMM, "the older summary is not kept"),
    ("Z51", DRV, "        while p.with_name(f\"{SUMMARY_NAME}.old_{n}\").exists():", "        while False:", SUMM, "a second older summary replaces the first"),
    ("Z52", DRV, "            if not summary_p.is_file() or _summary_of_another_tool(summary_p):", "            if not summary_p.is_file():", SUMM,
     "another version's summary blocks the formal bundle (v2.7)"),
    ("Z53", DRV, "            if not summary_p.is_file() or _summary_of_another_tool(summary_p):", "            if _summary_of_another_tool(summary_p):", SUMM,
     "a missing summary blocks the formal bundle (v2.7)"),
    ("Z54", DRV, "            if not summary_p.is_file() or _summary_of_another_tool(summary_p):", "            if True:", SUMM,
     "any summary that disagrees is replaced without a word"),
    ("Z55", DRV, "        if not errs:\n            way_out", "        if True:\n            way_out", SUMM, "an incomplete or damaged set gets a new summary"),
    ("Z56", DRV, "\"summary_run_field:code_sha256\" not in summary_run_field_problems(s)", "True", SUMM, "a code_sha256 of another form passes for another version"),
    ("Z57", DRV, "                    again = \" summary_written_again=yes\"", "                    again = \"\"", SUMM, "the answer line does not say it"),
    ("Z58", DRV, ") - use bundle-partial for recovery\" + way_out", ") - use bundle-partial for recovery\"", SUMM, "the refusal does not name the way out"),
    ("Z59", DRV, "        if not a.out.is_dir():\n            print(\"STOP there is no such folder\")", "        if False:\n            print(\"STOP there is no such folder\")", SUMM,
     "a folder is made for a summary of nothing"),
    ("Z60", DRV, "        except (OSError, MemoryError) as exc:\n            print(f\"STOP the summary could not be written", "        except ZeroDivisionError as exc:\n            print(f\"STOP the summary could not be written",
     SUMM, "a storage error ends the command with a traceback"),
    ("Z61", DRV, "record_faults={len(damaged)}{again} sha256={digest}\"", "record_faults=0{again} sha256={digest}\"",
     ("test_139_the_return_bundle_carries_and_checks_the_hashes",), "the answer line hides the faults (X95 of the v2.7 list on the changed line)"),
    # --- CA27-13
    ("Z70", DRV, "    if int(seed) == GATE_SEED:", "    if False:", (T154,), "the smoke path takes the gate seed (v2.7)"),
    ("Z71", DRV, "    if int(seed) == GATE_SEED:", "    if seed == GATE_SEED:", (T154,), "the gate seed as a text passes"),
    # --- the runner
    ("V01", RUN, "#SBATCH --no-requeue\n", "", (T148,), "CA27-03: Slurm may run the job again by itself"),
    ("V02", RUN, "--arms ${arms_arg}${env_arg}${acc_arg}", "--arms ${arms_arg}${env_arg}", ACC, "the job does not take its answers along"),
    ("V03", RUN, '--rerun-check --arm "$arm" --out "$OUT" --accounting "$SUBMIT_ACC"', '--rerun-check --arm "$arm" --out "$OUT"', ACC, "rerun is judged on the shared file"),
    ("V04", RUN, '--env-change-check --out "$OUT" --accounting "$SUBMIT_ACC"', '--env-change-check --out "$OUT"', ACC, "rerun-env is judged on the shared file"),
    ("V05", RUN, '    st="$(awk -v j="$jid" \'$1 == j {print $2}\' "$SUBMIT_ACC" 2>/dev/null)"', '    st="COMPLETED"', (T146, T147), "a waiting or running submission is made again"),
    ("V06", RUN, "        COMPLETED|FAILED|TIMEOUT|CANCELLED|OUT_OF_MEMORY|NODE_FAIL|PREEMPTED|BOOT_FAIL|DEADLINE)\n            echo \"  NOTE", "        [A-Z]*)\n            echo \"  NOTE",
     (T146,), "any accounting word ends a submission"),
    ("V07", RUN, "        COMPLETED|FAILED|TIMEOUT|CANCELLED|OUT_OF_MEMORY|NODE_FAIL|PREEMPTED|BOOT_FAIL|DEADLINE)\n            echo \"  NOTE", "        NEVER)\n            echo \"  NOTE",
     (T146, T147), "a submission is made once for good (v2.7)"),
    ("V08", RUN, '        mv -f "$mark" "${mark}.over_$(head -n 1 "$mark" 2>/dev/null | tr -cd \'0-9\')"', "        :", (T146, T147), "the older marker is lost"),
    ("V09", RUN, '        if any_attempt; then', '        if false; then', (T147,), "a second launch beside started arms"),
    ("V10", RUN, '        submission_over "$RUN/jobid.txt" "the launch (one per folder)" || return 2', "        :", (T147,), "a second launch while the first one waits"),
    ("V11", RUN, '    for f in "$OUT"/*/attempt_*; do', '    for f in "$OUT"/*/attempt_*/; do', (T147,), "a hash note alone is no started arm"),
    ("V12", RUN, '    submission_over "$mark" "attempt ${att} of this arm" || return 2', "    :", (T146,), "rerun: a second submission while the first one waits"),
    ("V13", RUN, '    submission_over "$mark" "the nine-arm environment change (once)" || return 2', "    :", (T146,), "rerun-env: the same"),
    ("V14", RUN, "        RERUN_ALLOWED*|FIRST_RUN_ALLOWED*) att=", "        RERUN_ALLOWED*) att=", (T150,), "the runner does not know a first run"),
    ("V15", RUN, '[ "$att" -ge 1 ]; then', '[ "$att" -ge 2 ]; then', (T150,), "attempt 1 is refused"),
    ("V16", RUN, '    rm -f "$ACC_ROUND"\n    if [ -n "$copy" ]; then', '    if [ -n "$copy" ]; then', (T153,), "CA27-10: a round goes on in a stopped one's file (v2.7)"),
    ("V17", RUN, '        : > "$copy"', "        :", (T153,), "a submission takes over a stopped one's answers"),
    ("V18", RUN, '        cat "$ACC_ROUND" > "$copy"', "        :", ACC, "a submission is judged on nothing"),
    ("V19", RUN, 'rc=$?\nrm -f "$SUBMIT_ACC"\nexit "$rc"\n', 'rc=$?\nexit "$rc"\n', ACC, "the command's own answers are left in the folder"),
    ("V20", RUN, 'rc=$?\nrm -f "$SUBMIT_ACC"\nexit "$rc"\n', 'rm -f "$SUBMIT_ACC"\n', ACC, "the exit code is the cleaning's"),
    ("V21", RUN, '    verify_code_pins || { echo "STOP code pins"; return 2; }\n    if [ -f "$RUN/launched.txt" ]; then\n        :\n    else\n        echo "STOP nothing was launched from this folder"\n        return 2\n    fi\n    "$PY"',
     '    if [ -f "$RUN/launched.txt" ]; then\n        :\n    else\n        echo "STOP nothing was launched from this folder"\n        return 2\n    fi\n    "$PY"', (T152,), "summary: changed code writes it"),
    ("V22", RUN, 'do_summary() {\n    require_marker || return 2', 'do_summary() {\n    :', (T152,), "summary: any folder"),
    ("V23", RUN, "run the same command again (it submits again only if the job recorded no attempt)", "ask the first author", (T146, T147), "the refusal does not say what unlocks it"),
    ("V25", RUN, """if they do not name the end of the first runs' job, run the same command again when they do""", "", (T145,), "the same for rerun-env"),
    ("V26", RUN, RERUN_ASKS, '    now=""\n    local chk chk_rc att', ACC, "rerun does not ask first (Y03 of the v2.7 list on the changed line)"),
    ("V27", RUN, CHANGE_ASKS, '    now=""\n    local chk\n', ACC, "rerun-env does not ask first (Y04 of the v2.7 list)"),
    ("V24", RUN, "(or of the launch, for a first run), run the same command again when they do", "", (T150,), "the evaluator's refusal does not say it either"),
]

if __name__ == "__main__":
    M["main"].__globals__["MUTATIONS"] = MUTATIONS
    raise SystemExit(M["main"]())
