# Short check of the coating r3 tool v2.9.1 (tree 5ae7baa69, tool + runner 0e14e2afa, against v2.9 = 0c1e11ec4)

DEVELOPMENT_DATA_ONLY. Fake Slurm, the stand-in arm, synthetic records. No MPM step, no gate seed, no server, no real submission.
The work tree was only read (runs use the copy `attack29/tree291b`: tool, runner, block and tests compared byte by byte, same). Python 3.10.20, NumPy 1.26.4.

## Answers

1. **Can a wrong verdict pass, or can an attempt be computed twice? None found.**
2. **Can a finished result become unreachable? None found.** `status`, `summary` and the bundles reached the records in every sequence (a bundle needs a run folder that can be written).
   **An honestly cut result can**, in two narrow sequences: the one permitted rerun is refused by every command although the records are whole.
   One line written by hand repairs both. Both are also in v2.9, so the new rule did not cause them. But they break its promise
   ("whatever was computed has its number in the run folder", notes §1), and the notes do not list them.

| No | Sev. | What breaks | In v2.9? |
|---|---|---|---|
| CK291-01 | P3 | `start` looks for attempts first and asks the queue second. A launch that starts and is lost in between is called "recorded no attempt"; its number is set aside | same (one of its two routes is new) |
| CK291-02 | P3 | A command that hangs and goes on after `release` + the same command on another login node renames the marker of the **running** job | yes, and a much wider window |

Run one: `cd s; . ../env.sh; $PY -B <script> <arguments>`. Outputs in `out/`.

---

## CK291-01 · P3 · `start` reads the disk before it asks the queue

**Sequence.** The launch, job 700001, waits; its number is in `jobid.txt`. `start` is given again. It finds no attempt (`any_attempt`, line 847), then asks the queue and the
accounting (`own_answers`, line 856). In between the job starts, lands the start records of its nine arms and is lost (NODE_FAIL).

**Expected.** "arms have started - use status / rerun"; after the node failure each arm has its one rerun (TECH_RESOURCE, RERUN_ONCE).

**Actual.**
- `NOTE ... that job is over (NODE_FAIL) and recorded no attempt - submitting again`, then `SUBMITTED job_id=700002`. Nine attempts are on disk at that moment.
- `jobid.txt` = 700002, the real number is in `jobid.txt.over_700001`, which nothing reads. Job 700002 refuses (rc 2), as it should.
- 700001 is never asked for again. The nine arms read `NO_RECEIPT_STARTED_UNRESOLVED`, TECH_TOOL. `rerun` is refused (`NEXT_ACTION_FIX_TOOL_NEW_PIN`); `start` and `release` do not help.
- By hand: 700001 into `jobid.txt`, and the rerun is allowed.

**A second route, through the new rule.** The launch was lost (no number in `jobid.txt`) and appears late: right after the look for attempts it writes its own number, so
`start` takes it for a known job and goes the same way. (In v2.9 such a job ended without a number: CA29-01.)

**How narrow.** The job must start and be gone while one queue + accounting round is under way; the second route needs its first folders within some ms.
`rerun` and `rerun-env` ask first and read the disk afterwards: they are not touched.

**Script.** `f1_start_order.py` (`out/f1_v291.txt`; v2.9: `out/f1_v29.txt`). Found by `e2b_before_lock.py 0 old cut 0,29,31,32,33`; second route: `0 late cut 29,31,32`.

**Smallest fix.** Ask `any_attempt` once more right after `own_answers`. Tried on a copy: 18 places of both routes, none wrong; one submission, the rerun is allowed
(`out/f1_fixed.txt`, `out/e2b_fixed.txt`).

## CK291-02 · P3 · a command that comes back late renames another job's marker

**Sequence.** An earlier job of this submission, 700001, is over (cancelled while it waited); its number is in the marker.
1. Login node 1: the same command (A) is given. It hangs after it has read the marker, for example because the queue's answer comes late, and the connection is lost.
2. Login node 2: the command says "a submission is open ... release". `release` cannot see A (`ps` shows this host only), finds no job and gives the lock back.
3. Login node 2: the same command. Job 700002 is submitted, starts, writes its number and computes.
4. Login node 1: A goes on. It does not look at its lock again. `set_marker_aside` (line 667) renames whatever the marker holds.

**Expected.** A leaves job 700002's number alone.

**Actual.**
- `jobid.txt.over_700001` now holds **700002**. A submits job 700003, `jobid.txt` = 700003, A says `SUBMITTED`. Job 700003 refuses, as it should.
- Job 700002 goes on. If it finishes, all is well. If it is cut (TIMEOUT), its end is never asked for: TECH_TOOL, `rerun` refused, `start` and `release` do not help.
- Same for the first run of an arm made later (`rerun --arm`, attempt 1). An attempt 2 is closed either way; only its class differs.
- By hand: 700002 into the marker, and the rerun is allowed.

**How narrow.** It needs an older number in the marker, two login nodes, and a hang after line 702 and before the rename in line 667. Without an older number every step I stopped at was safe
(14 steps, `out/e12_fresh*.txt`). On one login node `release` refuses while A lives, also when A is stopped (`t4_same_node.py`). v2.9 does the same up to its `sbatch`, and needs no older number (`out/e12_v29*.txt`).

**Script.** `f2_other_node.py launch | rerun` (unchanged runner, only the queue's answer is late); step by step: `e12_other_node.py`.
`OLDER=1 e14_interleave.py 1 2 400` finds it without being told (round 13, `out/e14_older_unchanged.txt`).

**Smallest fix.** Rename only while the marker still holds `LOCK_HAD`, and look at what was renamed: if it is another number, put it back and stop. (Or: look at the own lock
again before the rename and before `sbatch`.) Tried on a copy: 9 steps, none wrong; job 700002 keeps its number and its rerun (`out/f2_fixed.txt`, `out/e12_fixed.txt`).

Both fixes together: `runner_fixed.sh` (two places, 9 added lines and one changed; twelve of the runner tests pass with it: 146, 147, 156, 157, 164-167, 170-173).

## Only if v2.9 itself ever submitted from the folder

A v2.9 submission killed in `sbatch`, with an older number in the marker, leaves a lock without a `had=` line. `release` of v2.9.1 then says `RELEASED the open submission was made: job
700001` - the older, finished job. A v2.9 launch that is cut later ends as above, because its script has no `--mark` (`e6_old_versions.py lock`). The notes say no launch has been made, so this is a remark.
v2.8 / v2.9 leftovers without that lock are fine: empty or missing `jobid.txt`, `launched.txt` there or not, finished or not started (`e6_old_versions.py files`).

---

## Tried, and it held

| What | How much | Script |
|---|---|---|
| The real runner suspended before each step that touches something shared; there a lost duplicate (a job the queue does not show) starts and runs on or is cut; the command goes on, is killed or terminated | 103 places (launch 40, one arm 63), 0 wrong | `e2_suspend.py` |
| The same for the steps before the lock, and while the queue is asked | 141 places (launch 45, one arm 51, nine-arm change 45), 16 wrong = all CK291-01 | `e2b_before_lock.py` |
| 3-5 real runner processes at once (the command and `release`, from one or two login nodes), single-stepped in random order, with hangs and kills, jobs starting in between | no older number: 147 rounds, 23,166 steps, 0 wrong. With one: 20 rounds, 1 wrong = CK291-02. Fixed copy with one: 589 rounds, 97,728 steps, 598 hangs, 217 kills, 0 wrong | `e14_interleave.py` |
| Real time: three terminals give commands without pause, every job starts within ms | 23 rounds, 0 wrong | `e11_storm.py` |
| Random walks from the launch to the bundle: lost, late and killed submissions, no hard links, empty markers, left turn folders, jobs that die right after their number | 41 walks, 205 commands, 197 jobs, 0 wrong (two more seeds ran into the time limit, no output) | `e9_walk.py` |
| The tool's claim, one file operation at a time in random order: 2-3 jobs and a runner, errors before or after the operation, kills, links that fail | 12,425 rounds, 0 wrong | `e3_claims.py` |
| The same marker read by the runner and by the tool | 455 files, 910 readings, 0 differences | `e4_odd_markers.py a` |
| Marker empty, blank, text, zero bytes, several lines, a dead link, a folder; turn folder young, old, dated ahead; the name aside taken | 17 states x launch and one arm: ends in PASS by commands, at the latest when the turn folder is over 5 min old or the odd thing is taken away (1) | `e4_odd_markers.py b` |
| Look-again loop: the other arm never writes, is undone, is damaged, SIGTERM inside, a foreign folder, the arm's own attempt, the nine-arm change | 7 cases: right each time, the same command works afterwards | `e5_loop.py` |
| One job number started twice, in turn or at the same moment, dying after its number or in its first arm | 15 cases: every attempt computed once | `e10_same_number.py` |
| Folder with blanks, through a link, relative, with a slash; umask 077, 000, 027, 022; read-only for the job (real mount) | 20 + 4 cases, 0 wrong; with its number recorded a job needs no write there | `e8_paths.py`, `e7_readonly.py` |
| The change's own tests on my copy | 8 of its 14 new ones (164-167, 170-173): pass | `out/own_*.txt` |

(1) One state stays for good: the marker and `<marker>.over_<same number>` as two names of one file (hard link). `mv` then does nothing: STOP, nothing submitted. I found nothing that makes it.

Does the search see a break? The random walk reports a missing claim (6 reports in 10 walks) but is weak on a claim that overwrites (1 in 32). There the claim test carries the weight:
it finds both wrong ways (without the turn folder 19 of 1,370 rounds; the marker not made first 1 of 4,361). The interleaving finds CK291-02 by itself.

## Limits

- In `e14` the code pins and the driver's self-check answer at once, and the evaluator's answer is "is there an attempt 2"; a third of the rounds is brought to its end by the real commands.
- Slurm is a fake. Not known from here: how long a real queue answer can hang before it fails, how many login nodes there are, and how the results file system behaves.
- "Another login node" = a `ps` that shows nothing, or a process name `release` does not recognise. Network file system caching was only reasoned about, not run.
- One interpreter (3.10). I am root here, so permission bits prove nothing; read-only was a real read-only mount.
- Not looked at: physics, the verdict rules, style.
