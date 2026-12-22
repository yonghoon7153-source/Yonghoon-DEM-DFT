"""EXP 11.  Real time: three terminals give the same command and 'release' (which does not see the other processes: another login node) without pause while every submitted job starts
within milliseconds (also one the queue does not show, and one whose command was killed).  Must hold: an attempt is computed once, the computing job's number is in
the marker, the stage ends by commands.   argv: kind, seed, rounds"""
from c291 import *
import random
kind, seed, rounds = (int(x) for x in sys.argv[1:4]); rng = random.Random(seed)
base = tmp(); live = Path(base.name) / "w"; live.mkdir(); f = F(live, kind)
# 'release' sees no other process (ps shows nothing): as from another login node
T._mkexe(f.slurm.fake.bin / "ps", "exit 0\n")
if os.environ.get("OLDER"): assert f.submit().returncode == 0; f.slurm.over("700001", "CANCELLED")      # an older job of the same submission, over
if os.environ.get("RUNNER_COPY"): T.RUNNER = Path(os.environ["RUNNER_COPY"])
shutil.copytree(live, Path(base.name) / "snap", symlinks=True)
tally = collections.Counter(); wrong = []; t0 = time.time(); n = 0
for r in range(rounds):
    if time.time() - t0 > float(os.environ.get("BUDGET", "78")): break
    shutil.rmtree(live); shutil.copytree(Path(base.name) / "snap", live, symlinks=True); n += 1
    nolink = rng.random() < .3
    if nolink: T._mkexe(f.slurm.fake.bin / "ln", "exit 1\n")
    if rng.random() < .3 and not f.mark.exists(): f.mark.touch()
    stop = time.time() + 6; kids = {}; procs = []; given = 0; how = {"700001": None} if os.environ.get("OLDER") else {}
    def job(j, cut):
        pid = os.fork()
        if pid == 0:
            code = 7
            try:
                import errno
                from unittest import mock
                rl = os.link
                def link(a, b, **k):
                    if nolink: raise OSError(errno.EPERM, "no")
                    return rl(a, b, **k)
                def make(sp, att):
                    with open(f.log, "a") as fh: fh.write(f"{sp['tag']} {att} {j}\n")
                    if cut: os._exit(66)
                    return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                time.sleep(rng.random() * .05)
                with mock.patch.object(os, "link", link): code, said = T._v28_job(drv, f.slurm, j, make)
                (f.td / f"said_{j}").write_text(said)
            except BaseException as exc: (f.td / f"said_{j}").write_text(f"RAISED {type(exc).__name__} {exc}")
            finally: os._exit(code)
        kids[j] = pid
    while True:
        for j in f.jobs():
            if j not in kids and j not in how: how[j] = rng.random() < .25; job(j, how[j])
        for j, pid in list(kids.items()):
            q, st = os.waitpid(pid, os.WNOHANG)
            if q: del kids[j]; rc = os.waitstatus_to_exitcode(st); f.slurm.over(j, {0: "COMPLETED", 66: "NODE_FAIL"}.get(rc, "FAILED")); tally[f"job rc {rc}"] += 1
        procs = [p for p in procs if p.poll() is None]
        while len(procs) < 3 and given < 9 and time.time() < stop:
            given += 1; c = rng.choice((f.cmd, f.cmd, ("release",)))
            if c is f.cmd: (f.d / "mode").write_text(rng.choice(("ok", "ok", "late", "lost")) + "\n")
            procs.append(subprocess.Popen(["bash", str(T.RUNNER), *c], env=f.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL))
            if rng.random() < .15: time.sleep(rng.random() * .8); procs[-1].kill(); tally["killed"] += 1
        if not procs and not kids and (given >= 9 or time.time() > stop): break
        time.sleep(0.004)
    (f.d / "mode").unlink(missing_ok=True); (f.slurm.fake.bin / "ln").unlink(missing_ok=True)
    for j in f.jobs():
        if (f.d / f"queue_{j}").exists() and j in how: f.slurm.over(j, (f.d / f"state_{j}").read_text().strip("|\n") if (f.d / f"state_{j}").exists() else "FAILED")
    for x in f.run.glob(".*.turn"): os.utime(x, (time.time() - 3600,) * 2)
    bad = f.faults(); tally["jobs"] += len(f.jobs()); state = (f.jobs(), f.number()); end = f.close(); bad += f.faults()
    if end: bad.append("STUCK " + end)
    tally["rounds"] += 1; tally["ends " + (f.end if not end else "stuck")] += 1
    if bad: wrong.append((r, state, bad)); print("  ", r, state, bad)
print(f"{f.label}, seed {seed}: {n} rounds, {dict(sorted(tally.items()))}, wrong {len(wrong)} | {time.time() - t0:.0f} s", flush=True)
