"""EXP 14.  Several REAL runner processes at once (the same command two or three times, 'release' from the same or from another login node), each let on by one simple command at a time
in a random order (from the lock's mkdir on; DEBUG trap over two fifos), some of them much slower than the others, any of them may be killed; between two steps a submitted
job starts and computes / is cut / goes on running / is cancelled, also one the queue does not show.  Then everything goes to its end by commands.
argv: kind, seed, rounds     OLDER=1: an older job's number is in the marker     RUNNER_COPY: a changed runner     PLAN=1: print what happened in wrong rounds"""
from c291 import *
import random, select
kind, seed, rounds = (int(x) for x in sys.argv[1:4]); rng = random.Random(seed)
RUN_SRC = Path(os.environ.get("RUNNER_COPY") or T.RUNNER).read_text(encoding="utf-8")
if os.environ.get("RUNNER_COPY"): T.RUNNER = Path(os.environ["RUNNER_COPY"])
HOOK2 = r'''
set -o functrace
A_NL=$'\n'; A_ON=0
exec 8> "$A_OUT" 9<> "$A_IN"
trap 'if [ "$BASH_SUBSHELL" -eq 0 ]; then case "$BASH_COMMAND" in "mkdir \"\$SUBMIT_LOCK\""*|do_release) A_ON=1 ;; esac; if [ "$A_ON" = 1 ]; then printf "%s\n" "${FUNCNAME[0]:-main}: ${BASH_COMMAND%%"$A_NL"*}" >&8; IFS= read -r A_TOK <&9; fi; fi' DEBUG
'''
STEP = RUN_SRC.replace("set -u\n\n", "set -u\n" + HOOK2 + "\n", 1)
# what cannot matter here answers at once: the code pins and the driver's self-check (nothing changes the code); the evaluator's answer for R1 = is there an attempt 2
assert STEP.count("trap on_exit EXIT\n") == 1
STEP = STEP.replace("trap on_exit EXIT\n", "verify_code_pins() { return 0; }\ndriver_check() { return 0; }\ntrap on_exit EXIT\n")
FAST = 'case "$*" in\n *--rerun-check*) if ls -d "$S3R3_RUN_DIR/out/%s/attempt_2"* >/dev/null 2>&1; then echo "RERUN_REFUSED reason=ATTEMPT_2_IS_THERE"; exit 2; fi; echo "RERUN_ALLOWED attempt=2" ;;\n *--read-probe*) echo LAUNCH_OK ;;\n *--env-change-check*) if ls -d "$S3R3_RUN_DIR"/out/*/attempt_2* >/dev/null 2>&1; then echo "ENV_CHANGE_REFUSED"; exit 2; fi; echo ENV_CHANGE_ALLOWED ;;\n *"import platform"*) echo "3.10 1.26" ;;\n *) exit 3 ;;\nesac\n' % ids["R1"]
base = tmp(); live = Path(base.name) / "w"; live.mkdir(); f = F(live, kind); OLDER = bool(os.environ.get("OLDER"))
if OLDER: assert f.submit().returncode == 0; f.slurm.over("700001", "CANCELLED")
(live / "stepped_r3_run.sh").write_text(STEP, encoding="utf-8"); T._mkexe(live / "py_fast", FAST); n2 = live / "node2"; n2.mkdir(); T._mkexe(n2 / "ps", "exit 1\n")
shutil.copytree(live, Path(base.name) / "snap", symlinks=True)
class R:
    """one runner process"""
    n = 0
    def __init__(self, cmd, node2, mode):
        R.n += 1; self.name = f"{'release' if cmd[0] == 'release' else 'cmd'}{R.n}{'@2' if node2 else ''}"; self.o, self.i = live / f"o{R.n}", live / f"i{R.n}"; os.mkfifo(self.o); os.mkfifo(self.i)
        self.fo = os.open(self.o, os.O_RDONLY | os.O_NONBLOCK); self.fi = os.open(self.i, os.O_RDWR); self.buf = b""; self.at = None; self.done = False; self.w = rng.random() ** 3 + .02; self.mode = mode; self.left = rng.randint(1, 90) if rng.random() < .55 else 10 ** 9      # it hangs after so many steps until the others are through
        env = dict(f.env, A_OUT=str(self.o), A_IN=str(self.i), S3R3_PY=str(live / "py_fast")); env["PATH"] = (f"{n2}:" if node2 else "") + env["PATH"]
        self.p = subprocess.Popen(["bash", str(live / "stepped_r3_run.sh"), *cmd], env=env, stdout=open(live / f"said{R.n}", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL); self.said = live / f"said{R.n}"; self.wait()
    def wait(self):
        """until it stands before its next step or has ended"""
        self.at = None
        while True:
            if b"\n" in self.buf: l, self.buf = self.buf.split(b"\n", 1); self.at = l.decode(); return
            select.select([self.fo], [], [], 0.01)
            try: b = os.read(self.fo, 4096)
            except BlockingIOError: b = b""
            if b: self.buf += b; continue
            if self.p.poll() is not None and b"\n" not in self.buf: self.done = True; os.close(self.fo); os.close(self.fi); return
    def step(self):
        if self.mode and "sbatch --parsable" in self.at: (f.d / "mode").write_text(self.mode + "\n")
        os.write(self.fi, b"\n"); self.wait(); (f.d / "mode").unlink(missing_ok=True)
    def kill(self): self.p.kill(); self.p.wait(); self.done = True; os.close(self.fo); os.close(self.fi)
def last_line(r): ls = [l for l in r.said.read_text().splitlines() if l.startswith(("STOP", "SUBMITTED", "RELEASED", "OK no"))]; return (ls or ["-"])[-1][:110]
tally = collections.Counter(); wrong = []; t0 = time.time(); nr = 0
for r in range(rounds):
    if time.time() - t0 > float(os.environ.get("BUDGET", "78")): break
    for x in list(live.iterdir()): shutil.rmtree(x) if x.is_dir() and not x.is_symlink() else x.unlink()
    shutil.copytree(Path(base.name) / "snap", live, symlinks=True, dirs_exist_ok=True); nr += 1; R.n = 0
    plan = []; state = {"700001": "over"} if OLDER else {}; kids = {}; act = []; ncmd = 0
    def new_jobs():
        for j in f.jobs():
            if j not in state: state[j] = "ready"
    def start(j, how):
        f.slurm.queued(j, "RUNNING"); gate, inside = live / f"gate_{j}", live / f"in_{j}"; pid = os.fork()
        if pid == 0:
            code = 7
            try:
                def make(sp, att):
                    with open(f.log, "a") as fh: fh.write(f"{sp['tag']} {att} {j}\n")
                    inside.touch()
                    while how in ("runs", "runs, then cut") and not gate.exists(): time.sleep(0.005)
                    if how in ("cut", "runs, then cut"): os._exit(66)
                    return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                code, said = T._v28_job(drv, f.slurm, j, make); (f.td / f"said_{j}").write_text(said)
            except BaseException as exc: (f.td / f"said_{j}").write_text(f"RAISED {type(exc).__name__} {exc}")
            finally: inside.touch(); os._exit(code)
        kids[j] = pid; state[j] = "running"
        if how.startswith("runs"):
            while not inside.exists(): time.sleep(0.005)
        else: finish(j)
        plan.append(f"[job {j} {how}{'' if state[j] == 'running' else ': ' + state[j]}]"); tally[how] += 1
    def finish(j):
        (live / f"gate_{j}").touch(); rc = os.waitstatus_to_exitcode(os.waitpid(kids.pop(j), 0)[1]); f.slurm.over(j, {0: "COMPLETED", 66: "NODE_FAIL"}.get(rc, "FAILED")); state[j] = f"over rc {rc}"
    most = rng.choice((3, 4, 4, 5)); steps = 0
    while True:
        new_jobs(); live_r = [a for a in act if not a.done]
        x = rng.random()
        if ncmd < most and (not live_r or x < .03):
            ncmd += 1; rel = rng.random() < (.6 if f.lock() else .05); mode = None if rel else rng.choice((None, None, None, "late", "lost")); node2 = rng.random() < .6
            a = R(("release",) if rel else f.cmd, node2, mode); act.append(a); plan.append(f"[{a.name} given{' sbatch ' + mode if mode else ''}]"); continue
        ready = [j for j, s in state.items() if s == "ready"]
        y = rng.random()
        if ready and y < .08: j = rng.choice(ready); start(j, rng.choice(("done", "cut", "runs", "runs, then cut", "runs, then cut")))
        elif ready and y < .083: j = rng.choice(ready); f.slurm.over(j, "CANCELLED"); state[j] = "over"; plan.append(f"[job {j} cancelled]")
        elif kids and .085 < y < .1: j = rng.choice(list(kids)); finish(j); plan.append(f"[job {j} {state[j]}]")
        elif live_r and .11 < y < .112: a = rng.choice(live_r); plan.append(f"[{a.name} killed before {a.at[:60]}]"); a.kill(); tally["killed"] += 1
        elif live_r:
            awake = [z for z in live_r if z.left > 0]
            if not awake and ncmd < most: ncmd_now = True
            else: ncmd_now = False
            if ncmd_now: x = 0.0
            if not awake and not ncmd_now: z = rng.choice(live_r); z.left = 10 ** 9; plan.append(f"[{z.name} goes on, before {z.at[:70]}]"); continue
            if ncmd_now:
                ncmd += 1; rel = rng.random() < (.8 if f.lock() else .05); mode = None if rel else rng.choice((None, None, None, "late", "lost")); node2 = rng.random() < .8
                a = R(("release",) if rel else f.cmd, node2, mode); act.append(a); plan.append(f"[{a.name} given{' sbatch ' + mode if mode else ''}]"); continue
            a = rng.choices(awake, [z.w for z in awake])[0]; a.left -= 1
            if a.left == 0: tally["hangs"] += 1
            if plan and plan[-1].startswith(a.name + " "): plan[-1] = f"{a.name} .. {a.at[:70]}"
            else: plan.append(f"{a.name} {a.at[:70]}")
            a.step(); steps += 1
            if a.done: plan.append(f"[{a.name} ends rc {a.p.returncode}: {last_line(a)}]")
        elif ncmd >= most: break
    for j in list(kids): finish(j); plan.append(f"[job {j} {state[j]}]")
    for x in f.run.glob(".*.turn"): os.utime(x, (time.time() - 3600,) * 2)
    marks = (f.jobs(), f.number()); bad = f.faults(); end = ""
    if bad or r % 3 == 0: end = f.close(); bad += f.faults(); tally["ended by commands"] += 1
    if end: bad.append("STUCK " + end)
    tally["rounds"] += 1; tally["steps"] += steps; tally["jobs"] += len(f.jobs())
    if bad: wrong.append(r); print(f"  round {r}: jobs {marks[0]}, marker {marks[1]}: {str(bad)[:330]}"); 
    if bad and os.environ.get("PLAN"): print("      " + "\n      ".join(p[:190] for p in plan))
print(f"{f.label}{', older marker' if OLDER else ''}, seed {seed}: {nr} rounds, {dict(sorted(tally.items()))}, wrong {len(wrong)} | {time.time() - t0:.0f} s", flush=True)
