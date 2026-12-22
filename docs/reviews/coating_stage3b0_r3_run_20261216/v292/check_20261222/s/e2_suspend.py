"""EXP 2.  A folder with an older marker (job 700002 is over and recorded nothing) and a lost duplicate (job 700001, accepted, not visible in the queue).
The same command is given a third time and is SUSPENDED before its k-th step; there a job starts / ends / is cut / appears, or the command is killed as
well.  Then everything goes on to its end with the runner's commands alone.
Must hold: an attempt is computed once; the computing job's number stands in a marker that is read; the stage ends in PASS and is bundled; the lost job
started at the very end computes nothing and changes nothing.   argv: kind, event, steps (comma separated or a-b)"""
from c291 import *
kind, event = int(sys.argv[1]), sys.argv[2]
steps = [x for part in sys.argv[3].split(",") for x in (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [int(part)])]
DUP, OLD = "700001", "700002"
base = tmp(); live = Path(base.name) / "w"; live.mkdir()
_f = F(live, kind)
assert _f.submit("late").returncode == 2 and not _f.lock() and _f.number() is None
assert _f.submit().returncode == 0 and _f.number() == OLD
_f.slurm.over(OLD, "CANCELLED")
shutil.copytree(live, Path(base.name) / "snap", symlinks=True)
def restore():
    shutil.rmtree(live); shutil.copytree(Path(base.name) / "snap", live, symlinks=True); return _f
n = 0; wrong = []; ends = collections.Counter(); t00 = time.time()
for k in steps:
    if time.time() - t00 > float(os.environ.get("BUDGET", "80")): print("   (time is up at step", k, ")"); break
    with contextlib.nullcontext(restore()) as f:
        ran, held = {}, []
        def new():
            j = [x for x in f.jobs() if x not in (DUP, OLD)]; return j[0] if j else None
        def job(j, cut=False):
            if j and j not in ran: ran[j] = f.job(j, cut=cut)
        def hold(j):
            """the job runs: its number written, inside its first arm until let go"""
            f.slurm.queued(j, "RUNNING"); gate, inside = f.td / "gate", f.td / "inside"
            pid = os.fork()
            if pid == 0:
                code = 7
                try:
                    def make(sp, att):
                        with open(f.log, "a") as fh: fh.write(f"{sp['tag']} {att} {j}\n")
                        inside.touch()
                        while not gate.exists(): time.sleep(0.01)
                        return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                    code, said = T._v28_job(drv, f.slurm, j, make); (f.td / f"said_{j}").write_text(said)
                finally: inside.touch(); os._exit(code)
            while not inside.exists(): time.sleep(0.01)
            held.append((pid, j)); ran[j] = None
        box = {}
        def act(where):
            p = box["p"] = None
            e = event
            if e.startswith(("kill_", "term_")):
                pid = int(subprocess.run(["pgrep", "-f", str(f.stepped)], capture_output=True, text=True).stdout.split()[0])
                os.kill(pid, signal.SIGKILL if e.startswith("kill_") else signal.SIGTERM); e = e[5:]; time.sleep(0.02)
            if e == "dup_done": job(DUP)
            elif e == "dup_cut": job(DUP, True)
            elif e == "dup_seen": f.slurm.queued(DUP, "PENDING")
            elif e == "dup_runs": hold(DUP)
            elif e == "new_done": job(new())
            elif e == "new_cut": job(new(), True)
            elif e == "new_then_dup": job(new()); job(DUP)
            elif e == "dup_then_new": job(DUP); job(new())
            elif e == "nothing": pass
            else: raise SystemExit("?")
        p, where = f.paused(k, act)
        if where is None: print("   the command ends before step", k); break
        n += 1
        said = [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED"))][-1:] or ["(nothing)"]
        bad = f.faults()
        if p.returncode == 0:
            j = re.search(r"job_id=(\d+)", said[0]); 
            if not j or j.group(1) != f.number(): bad.append("the command names another job than the marker")
        if "nothing was computed - the same command may be given again" in said[0] and f.computed(): bad.append("it says nothing was computed")
        for pid, j in held:
            (f.td / "gate").touch(); ran[j] = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]); f.slurm.over(j, "COMPLETED" if ran[j] == 0 else "FAILED")
        end = f.close(); bad += f.faults()
        if end: bad.append("STUCK " + end)
        if DUP not in ran:   # it starts at the very end
            before = T._v28_snap(f.out); rc = f.job(DUP); ran[DUP] = rc
            after = {k2: v for k2, v in T._v28_snap(f.out).items()}
            if rc != 2 or before != after: bad.append(f"the lost job at the end: rc {rc}, {f.said(DUP)[:100]}")
            if f.sh("bundle").returncode: bad.append("no bundle after the lost job")
        ends[(p.returncode, re.sub(r"\d+", "#", said[0])[:46])] += 1
        if bad: wrong.append((k, where)); print(f"  k={k} {where[:80]!r}: rc {p.returncode} {said[0][:110]} | ran {ran} | {bad}")
print(f"{f.label}, {event}: {n} places, wrong {len(wrong)} | {dict(ends)} | {time.time()-t00:.0f} s", flush=True)
