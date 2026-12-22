"""EXP 2b.  The steps BEFORE the lock: the command is given while an earlier job of the same submission is still waiting (base 'old': its number is in the
marker; base 'late': the job is lost, no number, not visible).  At every step of the command's own functions (and while the queue is asked for the job)
that job starts and ends / is cut / is cancelled.  Then everything goes on to its end.  argv: kind, base, event, steps (0 = while the queue is asked)"""
from c291 import *
kind, basis, event, steps = int(sys.argv[1]), sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(",")]
HOOKB = r'''
set -o functrace
A_N=0
trap 'if [ "$BASH_SUBSHELL" -eq 0 ]; then case "${FUNCNAME[0]:-main}" in do_start|do_rerun|do_rerun_env|any_attempt|launch_number_known|no_open_submission|own_answers|submission_over|take_submission) A_N=$((A_N + 1)); if [ "$A_N" -eq "${A_K:-0}" ]; then printf "%s\n" "${FUNCNAME[0]:-main}: $BASH_COMMAND" > "$A_WHERE.w"; command mv "$A_WHERE.w" "$A_WHERE"; while [ ! -e "$A_GO" ]; do command sleep 0.01; done; fi ;; esac; fi' DEBUG
'''
base = tmp(); live = Path(base.name) / "w"; live.mkdir()
f = F(live, kind); f.stepped.write_text(SRC.replace("set -u\n\n", "set -u\n" + HOOKB + "\n", 1), encoding="utf-8")
sq = f.slurm.fake.bin / "squeue"; t = sq.read_text(); a = 'if [ -f "' + str(f.d) + '/queue_$j" ]; then cat'
assert t.count(a) == 1
sq.write_text(t.replace(a, f'if [ -f "{f.d}/ask_hold" ] && [ "$j" = 700001 ]; then touch "{f.d}/asked"; while [ ! -f "{f.d}/ask_go" ]; do sleep 0.02; done; fi\n' + a))
J = "700001"
if basis == "old": assert f.submit().returncode == 0 and f.number() == J
else: assert f.submit("late").returncode == 2 and f.number() is None
shutil.copytree(live, Path(base.name) / "snap", symlinks=True)
t00 = time.time(); n = 0; wrong = []; ends = collections.Counter()
for k in steps:
    if time.time() - t00 > float(os.environ.get("BUDGET", "80")): print("   (time is up at step", k, ")"); break
    shutil.rmtree(live); shutil.copytree(Path(base.name) / "snap", live, symlinks=True)
    ran = {}
    def act(where):
        if event == "done": ran[J] = f.job(J)
        elif event == "cut": ran[J] = f.job(J, cut=True)
        elif event == "cancel": f.slurm.over(J, "CANCELLED"); ran[J] = "cancelled"
        elif event == "seen": f.slurm.queued(J, "PENDING")
    if k == 0:   # while the queue is asked for the job of the marker
        (f.d / "ask_hold").touch()
        p = subprocess.Popen(["bash", str(T.RUNNER), *f.cmd], env=f.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)
        while not (f.d / "asked").exists() and p.poll() is None: time.sleep(0.01)
        where = "while the queue is asked for the job in the marker" if (f.d / "asked").exists() else None
        if where: (f.d / "ask_hold").unlink(); act(where); (f.d / "ask_go").touch()
        out = p.communicate(timeout=60)[0]; p = subprocess.CompletedProcess(p.args, p.returncode, out, "")
        if where is None: continue
    else: p, where = f.paused(k, act)
    if where is None: print("   the command ends before step", k); break
    n += 1
    said = [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED", "CHECK_STOP"))][-1:] or ["(nothing)"]
    note = [l.strip() for l in p.stdout.splitlines() if "recorded no attempt - submitting again" in l]
    bad = f.faults()
    if note and f.computed(): bad.append("it says the job recorded no attempt: " + note[0][:130])
    state = (f.number(), f.jobs())
    end = f.close(); bad += f.faults()
    if end: bad.append("STUCK " + end)
    ends[(p.returncode, re.sub(r"\d+", "#", said[0])[:60])] += 1
    if bad: wrong.append((k, where)); print(f"  k={k} {where[:80]!r}: rc {p.returncode} {said[0][:120]} | marker, jobs {state} | ran {ran} | {bad}")
print(f"{f.label}, base {basis}, {event}: {n} places, wrong {len(wrong)} | {dict(ends)} | {time.time()-t00:.0f} s", flush=True)
