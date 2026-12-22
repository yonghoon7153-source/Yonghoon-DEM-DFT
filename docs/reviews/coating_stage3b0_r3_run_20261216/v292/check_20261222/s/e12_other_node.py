"""EXP 12.  The first command (A) hangs at a step (its login node hangs, or it is stopped) while an older marker (job 700001, over) is there.  On another login node, where A is not seen,
'release' is given and then the same command (C): job 700002 is submitted, starts, writes its number and computes.  Then A goes on.
argv: kind, what 700002 does while A hangs (waits | runs | cut | done), steps"""
from c291 import *
kind, what = int(sys.argv[1]), sys.argv[2]; steps = [int(x) for x in sys.argv[3].split(",")]
base = tmp(); live = Path(base.name) / "w"; live.mkdir(); f = F(live, kind)
if os.environ.get("FRESH"): (f.d / "next").write_text("700002\n")      # no older job
else: assert f.submit().returncode == 0 and f.number() == "700001"; f.slurm.over("700001", "CANCELLED")
if os.environ.get("RUNNER_COPY"):      # a changed runner, to try a fix
    T.RUNNER = Path(os.environ["RUNNER_COPY"]); f.stepped.write_text(T.RUNNER.read_text().replace("set -u\n\n", "set -u\n" + HOOK + "\n", 1))
shutil.copytree(live, Path(base.name) / "snap", symlinks=True); wrong = 0; n = 0; t0 = time.time()
for k in steps:
    shutil.rmtree(live); shutil.copytree(Path(base.name) / "snap", live, symlinks=True); log = []; kid = []
    def act(where):
        r = f.sh("release"); log.append(f"release rc {r.returncode} {last(r)[:60]}"); c = f.sh(*f.cmd); log.append(f"C rc {c.returncode} marker {f.number()}")
        if "700002" not in f.jobs(): return
        if what in ("cut", "done"): log.append(f"job 700002 rc {f.job('700002', cut=what == 'cut')}")
        elif what == "runs":
            f.slurm.queued("700002", "RUNNING"); gate, inside = f.td / "gate", f.td / "inside"; pid = os.fork()
            if pid == 0:
                code = 7
                try:
                    def make(sp, att):
                        with open(f.log, "a") as fh: fh.write(f"{sp['tag']} {att} 700002\n")
                        inside.touch()
                        while not gate.exists(): time.sleep(0.01)
                        os._exit(66)
                    code, _s = T._v28_job(drv, f.slurm, "700002", make)
                finally: inside.touch(); os._exit(code)
            while not inside.exists(): time.sleep(0.01)
            kid.append(pid); log.append("job 700002 computes")
    p, where = f.paused(k, act)
    if where is None: print("  the command ends before step", k); break
    n += 1; m = f.number(); aside = {x.name.split(".over_")[1]: x.read_text().strip() for x in f.run.glob(f.mark.name + ".over_*")}
    said = [l for l in p.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED"))][-1:] or ["?"]
    third = [j for j in f.jobs() if j not in ("700001", "700002")]
    if third: log.append(f"job {third[0]} rc {f.job(third[0])} {f.said(third[0])[:90]}")
    if kid: (f.td / "gate").touch(); os.waitpid(kid[0], 0); f.slurm.over("700002", "NODE_FAIL"); log.append("job 700002 is lost (NODE_FAIL)")
    end = f.close(); bad = f.faults() + ([end] if end else [])
    if bad: wrong += 1
    print(f"  k={k} {where[:74]!r}: A rc {p.returncode} {said[0][:100]} | marker {m}, set aside (name: content) {aside} | {'; '.join(log)} | {bad or 'ends in ' + f.end}")
print(f"{f.label}, 700002 {what}: {n} places, wrong {wrong} | {time.time() - t0:.0f} s")
