# Attack review of the coating r3 tool v2.9 (commit 0c1e11ec4, against bcd069816 = v2.8)

DEVELOPMENT_DATA_ONLY. Tests only: fake Slurm, the stand-in arm, synthetic records. No MPM step, no gate seed, no server, no real submission.
The work tree was only read. Python 3.10.20, NumPy 1.26.4. The change's own nine v2.9 tests pass on my copy (9 OK).

**Rank 1 (a wrong verdict passes, a finished result is lost or changed): none found.**

| No | Rank | Sev. | What breaks | New in v2.9? |
|---|---|---|---|---|
| CA29-01 | 3 (and 2) | P2 | A job that is over before its number is written down: `release` says there was no such job. The folder is then blocked, or its cut arms are closed for good | v2.8 has the same dead end; the wrong sentence is new |
| CA29-02 | 3 | P2 | The launch waits in the queue but no lock is there: no command can record it (`start` stops at its own same-name check, `release` needs a lock) | same in v2.8; v2.9 repairs it for reruns, not for the launch |
| CA29-03 | 3 | P2 | Disk full while the job number is written: an empty marker file stays and stops the folder for good, also after `release` | same in v2.8 |
| CA29-04 | 4 (3, but the same command works a moment later) | P2 | First runs that start in the same second refuse each other | yes |
| CA29-05 | 3 | P2 | The attempt folder is made but the call reports an error: the empty folder stays, the arm is closed, the log does not say so | yes (v2.8 cleaned it up) |
| CA29-06 | 2 | P3 | Two overlapping `release`: the slower one removes the lock of a new submission, the attempt is submitted twice | yes |
| CA29-07 | 3 | P3 | A failed start removes its folder first and its hash note second; a second worker's note can be lost in between | same in v2.8 |
| CA29-08 | 4 | P3 | Five messages that mislead | 1, 3, 5 new; 2, 4 older |

How to run one: `cd s; . ../env.sh; $PY -B <script> <arguments>` in this folder. All findings at once: `./run_findings.sh`, outputs in `out/`.

---

## CA29-01 · rank 3 and 2 · P2 · "the queue has no such job" is read as "the job was never made"

**Sequence.** `start`, sbatch has accepted the job, the operator presses Ctrl-C, the queue answers slowly, the operator presses Ctrl-C again (or: the queue is silent at that moment; or: the command is killed). The lock stays, `jobid.txt` is not there. The job is visible in the queue and runs. The operator gives `release` after it has ended.

**Expected.** The job is recognised, its number recorded, `status` / `rerun` / `bundle` go on.

**Actual.**
- `start` while the job waits: `FAIL queue: 1 job(s) named s3b0r3 already queued or running` and `CHECK_STOP`. It does not name `release`; only `status` has a NOTE.
- `release` afterwards: `RELEASED the queue has no such job - the same command may be given again` (rc 0).
- With nine finished arms (PASS on disk): `summary`, `bundle`, `bundle-partial`, `rerun` all say `STOP nothing was launched from this folder`.
- `start` again, as told: a second nine-arm launch is submitted; its own guard refuses it (rc 2, records untouched). Only after this detour does `bundle` work.
- If the job was cut (node failure, time limit, cancelled, out of memory): the nine arms read `NO_RECEIPT_STARTED_UNRESOLVED`, TECH_TOOL. Reruns are refused, also in a fixed tool (`OLDER_PIN_NOT_VERIFIED`). With the number asked they would read TECH_RESOURCE / RERUN_ONCE.
- The late first run of an arm that never started has the same end. For an attempt 2 only the class differs (closed either way).

**Reproduce.** `a1_lost_launch.py ctrl_c_twice` · `a1_lost_launch.py silent` · `a1_lost_launch.py killed_nodefail` · `a5_first_run_lost.py` · `a14_lost_rerun.py`

**Cause.** `settle_submission` treats an empty queue answer as proof. A job that is over is not in the queue either. `do_start` looks for attempts on disk only when `jobid.txt` exists.

**Smallest fix.** The number is already in every run record (`job_id`). When the queue has no such job, look there (and/or ask the accounting by the job's name) before saying "no such job", and record it. `start` refuses when any attempt is on disk, with or without `jobid.txt`.
Way out today, by hand (`a17_by_hand.py`): write the number into `jobid.txt` and `all` into `launched.txt`; bundle and rerun then work.

## CA29-02 · rank 3 · P2 · a launch in the queue that no command can record

**Sequence A.** The runner hangs in sbatch; the operator ends the runner's process from another terminal (`kill <pid>`). The EXIT trap asks the queue (no job yet) and gives the lock back. sbatch itself is still at work and the job is accepted a moment later.
**Sequence B.** The runner is killed at once, `release` is given while that sbatch is still at work.
**Sequence C** (needs a controller that makes the job after the client gave up; emulated). sbatch ends with "Socket timed out", the queue has no job yet, the job appears seconds later.

**Expected.** The next command finds the job by its name and records it, as v2.9 does for a rerun.

**Actual.** For a rerun: yes. For the launch: `start` = `CHECK_STOP failures=1` (the same-name check of `do_check` comes before the code that would adopt the job); `release` = `OK no submission is open in this folder`; `status` = `state=NOT_STARTED job=none`. Nothing records the number, and when the job is over this becomes CA29-01.
The change's own sub-test "a lock removed by hand: the queue still knows the job by its name" runs for one arm only. Given to the launch it fails (`a11_other_kinds.py 0`).

**Reproduce.** `a9_kill_runner_only.py 0 SIGTERM` (control: `1 SIGTERM`) · `a9_kill_runner_only.py 0 SIGKILL` · `a2_late_job.py late 0`

**Smallest fix.** Without `jobid.txt`, let `start` (before its same-name check) or `release` (also without a lock) ask the queue by the launch's name and record the one job it finds.

## CA29-03 · rank 3 · P2 · a marker without a number is a permanent stop

**Sequence.** The file system fills up while sbatch is at work (real 8 MB tmpfs). `STOP job 700001 was submitted, but its number could not be recorded ...: release`. The marker is there with 0 bytes. Space comes back; the job is over by then (cancelled while it waited, or finished); `release`.

**Expected.** The same command may be given again, as `release` says.

**Actual.** `release` = "no such job - the same command may be given again" and leaves the empty marker. Then, every time:
`STOP attempt 2 of this arm was already submitted as job , and this command got no end state for that job (no line) ...`
For the launch with nine finished arms not even the detour of CA29-01 is left: `start` = "a job id is already recorded in this folder and arms have started", `bundle` / `summary` = "nothing was launched from this folder".
Same family: with room for exactly one file less, `jobid.txt` is written and `launched.txt` is not; the command says SUBMITTED and `bundle` / `summary` are refused for good.

**Reproduce.** `unshare -m $PY -B a3_disk_full.py 1 cancelled` · `... 0 cancelled` · `... 0 over` · `unshare -m $PY -B a10_full_sweep.py 0 names 8` (line k=4)

**Smallest fix.** Write the marker under another name and rename it. When `release` / the trap settles as "no job", remove a marker that holds no number. Do not depend on `launched.txt`: accept `jobid.txt` or attempts on disk.

## CA29-04 · rank 4 · P2 · first runs that start together refuse each other (new)

**Sequence.** A storage fault at the launch hits several arms (the case the first-run path was made for). The operator submits `rerun --arm` for each; all are allowed; the jobs start in the same second.

**Expected.** Each runs (v2.8 does).

**Actual.** While one job is between making its attempt folder and landing its start record, `_record_whole` is false for that arm. The other job's guard then ends it: `STOP attempt refused before any work: <arm>:FIRST_RUN_NOT_ALLOWED` (rc 2, job FAILED, nothing computed). The runner says at that moment: `OTHER_ARM_RECORDS_NOT_CLEAN guide=another arm's records are damaged or incomplete, so they allow nothing: ask the first author` although nothing is wrong. The same command works a moment later; the cost is a second wait in the queue.

| jobs starting within 50 ms (my assumption) | storage | trials with a refused job, v2.9 | v2.8 |
|---|---|---|---|
| 2 | local disk | 1 of 40 | 0 of 40 |
| 4 | local disk | 5 of 30 | 0 of 45 |
| 4 | +10 ms per sync (emulated) | 19 of 20 | 0 of 20 |

Control: two ordinary reruns (attempt 2) starting together are not touched (`b6_reruns_together.py`).

**Reproduce.** `b5_start_window.py` (fixed order) · `b1_start_together.py 4 30 0.2` · with `A29_FSYNC_MS=10`

**Smallest fix.** In the job's guard: when the only reason is another arm's attempt without any record yet, read the folder again for some seconds before refusing. Guide text: "another arm is just starting, or its records are damaged: ask again in a minute; if it stays, the first author".

## CA29-05 · rank 3 · P2 · the folder is made, the call reports an error (new)

**Sequence.** The change's own test 149 with one difference: the k-th storage operation of the start is done and then reports an error (a network file system whose answer was lost; emulated, not observed on the real one).

**Expected.** As for every other operation: nothing stays, the same attempt starts later.

**Actual.** At exactly one operation (of 15 for attempt 1, 13 for attempt 2), the `mkdir` of the attempt folder, v2.9 leaves the empty folder: `made` is still False. The log says only "the start could not be recorded - nothing computed". The arm is closed for good (attempt 1 and attempt 2 alike) and every other never-started arm is refused as well (`OTHER_ARM_RECORDS_NOT_CLEAN`). v2.8 leaves nothing at any operation. This is the end CA27-02 described.

**Reproduce.** `b7_error_after.py` and `b2_mkdir_odd.py`; the old version with `A29_TREE=$A29/tree28`

**Smallest fix.** When `mkdir` fails with anything but FileExistsError, try `rmdir` on the attempt folder (it removes an empty folder only, never another worker's records), and name in the log what stays.

## CA29-06 · rank 2 · P3 · two overlapping releases (new)

**Sequence.** A submission was cut. `release` in terminal 1 waits for a slow queue answer; `release` in terminal 2 is answered and frees the lock; the submission is made again (it holds a new lock, in sbatch); terminal 1 gets its old answer and removes that lock; the same command from terminal 1.

**Expected.** One submission. **Actual.** Jobs 700001 and 700002 for the same attempt, both commands rc 0; the marker of the first is renamed `.over_700001` although it is not over. The worker's exclusive folder (the change's test 157) still keeps the attempt from being computed twice; the second job is one the evaluator refuses.

**Reproduce.** `a6_release_race.py`

**Smallest fix.** `release` first takes the lock over by renaming the folder to a name of its own (one rename wins) and puts it back when the queue does not answer.

## CA29-07 · rank 3 · P3 · order of the two undo steps

**Sequence.** Two jobs of one attempt (needs a double submission), a storage fault in the first one's start record. `_undo_start` removes the folder, then the hash note. Between the two a second worker makes the same attempt; its note is removed.

**Expected.** The second worker's attempt keeps its note. **Actual.** While it computes, it reads `RECORD_HASH_ABSENT`. If it finishes, its last writes restore the note (class OK, nothing lost). If it is cut, the arm reads as damaged: for a first attempt TECH_TOOL / closed instead of TECH_RESOURCE / RERUN_ONCE. The window is one system call wide.

**Reproduce.** `b3_undo_order.py`

**Smallest fix.** Remove the note first, the folder last.

## CA29-08 · rank 4 · P3 · messages that mislead

1. The lock folder cannot be made for lack of room: `STOP a submission from this folder is open ... release`, and `release` = "no submission is open" - in a circle (`unshare -m $PY -B a7_no_inode.py`). Fix: if the lock folder is not there after a failed `mkdir`, say that it could not be made.
2. `start` after a cut launch names only the same-name job, not `release` (CA29-01).
3. Results folder read-only: `status` says "the older ones no longer count", but the older TIMEOUT is still the folder's current answer and `--rerun-check` by hand answers `RERUN_ALLOWED attempt=2`. The runner's own rerun is refused (rc 2, nothing submitted) (`a7_no_inode.py`).
4. Only the hidden reserve file could not be removed: "the arm stays closed (first author)". It is open, attempt 2 is allowed (`b4_reserve.py`).
5. The refusal of the bundle prints a mangled folder name: `copy_2026.12.22_of_R1` appears as `copy_#.22_of_R1` (`c2_extra_folder.py`).

---

## Tried, and it held

- **Every point where the command can stop.** A copy of the runner stopped before every simple command from taking the lock to its end: SIGKILL at 67 places (launch), 67 (one arm), 68 (nine-arm change), SIGTERM at 67 (one arm). With `release` given while the job is still in the queue: always one job, its number in the marker, no lock (`a15_kill_every_step.py`). At 9 of the 67 launch places a job is left whose number stands nowhere; these are the ways into CA29-01.
- Second Ctrl-C (or SIGTERM after SIGHUP) while the EXIT trap waits; output into a pipe that dies first: the lock stays, `release` settles it (`a8_two_signals.py`, `a4_tee.py`).
- 0-7 free pages (launch, one arm) or 0-8 free names (launch) left when the command starts: settled after a prompt `release`, except the `launched.txt` line in CA29-03. A full disk never gave status rc 2 (`a10_full_sweep.py`).
- Odd queue answers (two ids, array id, `CLUSTER:` line, `700001+0`): nothing is recorded, nothing more is submitted. `700001;cluster` is read correctly.
- Other commands beside an open submission; `S3R3_JOB_NAME` given only to the lost command; two arms' jobs in the queue together.
- **status rc 2**: two terminals asking without pause while the answers change, two runs of 326 and 427 calls: never rc 2, never a mixed file, nothing left over. The only way I found to rc 2 is a results folder that refuses renaming.
- **Worker**: killed at five points of its start: reserve files never count as anything (attempts, bundle, permission); each killed worker leaves 256 kB.
- **first_run_refusal / _record_whole**: 23 honest endings and cuts of another arm made by the tool's own worker: refused only where that arm is closed itself.
- **earlier_job_states**: a rerun killed before and after each of its eight renames: the state is kept whenever its start record had landed.
- **Partial bundle**: 200+ random folder states (empty, temp-only, stray files and folders, notes only, unreadable, gaps, hidden folders, reserves, empty arm folders): the restored folder gives the same verdict, attempts, classes, permissions and environment-change answer, and a second bundle has the same bytes. Used as the live folder of a second run folder it behaves like the source.
- **"No arm of the registration"** in ordinary use: I found nothing the tool or the runner writes that triggers it. With an operator's copy in the folder there is a way out at every step (move it, `summary`, `bundle`).
- **_json_int / _json_float**: 32 real records (3B-0, r2, C-0, geometry), both replay references and 29 records written by this tool: none refused, all values equal.
- **Random operator walks** from the launch to the bundle (submissions refused, lost or cut in nine ways; jobs that run, fail, are cancelled; accounting away): 56 walks with `release` before the lost job can end: no attempt computed twice, no finished result changed, no dead end, no wrong verdict (one job ended on the storage error I had put into its summary write). 32 walks with `release` at any time: seven were blocked, all as CA29-01 (`w1_walk.py`).

## Limits

- Slurm is a fake. Not known from here: whether a real `sbatch` that times out leaves a job that appears later (CA29-02 C), and how the results file system reports a lost `mkdir` answer (CA29-05).
- Outside the diff (seen on v2.8 in 1 of 45 trials; the code is unchanged): two jobs that end within the same milliseconds - `make_summary` of one ends with FileNotFoundError after its arm is finished. The arm's records are already written at that point.
- Records edited together with their hash note, physics, style: not looked at.
