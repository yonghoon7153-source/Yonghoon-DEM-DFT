"""Random walks of one operator from the probe to the bundle through the real runner (fake Slurm, stand-in arm, no MPM step): commands cut at every
place, answers lost, jobs that run, end, fail or are cancelled in between.  argv: seed, walks, steps, prompt (1 = 'release' is always given
before the lost job can end; 0 = whenever)"""
import h29, os, sys, signal, tempfile, random, time, json, collections, hashlib, subprocess, io, contextlib, shutil
from pathlib import Path
from h29 import T, drv, ids, last
seed, walks, steps, prompt = (int(x) for x in sys.argv[1:5])
TAGS = list(T.TAGS); ORDER = {ids[t]: t for t in TAGS}
VALS = T.s202_values()
deadline = time.time() + float(os.environ.get("A29_BUDGET", "80"))
tally, broken = collections.Counter(), []

class W:
    def __init__(self, td, rng):
        self.root = Path(td); self.rng = rng
        self.slurm, self.run, self.out, self.env = T._v29_folder(drv, self.root, None)
        self.d = self.slurm.d; self.trace = []; self.child = None; self.done = {}
        self.log = self.root / "computed.log"; self.log.write_text("")
        self.jobs = {}       # jid -> waiting | running | over
        self.lost = set()    # jobs the operator's command did not get a number for
        self.sq = (self.slurm.fake.bin / "squeue").read_text(); self.sb = (self.slurm.fake.bin / "sbatch").read_text()
    def bad(self, kind, what): broken.append((kind, str(what)[:300], list(self.trace))); tally["BROKEN " + kind] += 1
    def sh(self, *c):
        p = T._rsh(self.env, *c); self.new_jobs(); return p
    def new_jobs(self):
        for j in self.slurm.submitted():
            if j not in self.jobs: self.jobs[j] = "waiting"
    def name(self, j): return next(l.split("=", 1)[1] for l in self.slurm.script(j).splitlines() if l.startswith("#SBATCH --job-name="))
    # -- a submission with one fault
    def submit(self, cmd, how):
        before = set(self.slurm.submitted()); (self.d / "mode").unlink(missing_ok=True)
        if how in ("none", "refuse", "lost", "lost_silent"):
            if how != "none": (self.d / "mode").write_text(how + "\n")
            p = self.sh(*cmd); (self.d / "mode").unlink(missing_ok=True); said = p.stdout; rc = p.returncode
        else:
            sig, where, twice = how
            if twice:
                T._mkexe(self.slurm.fake.bin / "squeue", f'if [ -f "{self.d}/reached" ]; then case "$*" in *"-n "*) touch "{self.d}/trap_asks"; sleep 3 ;; esac; fi\n' + self.sq.split("\n", 1)[1])
                (self.d / "trap_asks").unlink(missing_ok=True)
            with T._v29_held(self.slurm, self.env, cmd, where) as p:
                if (self.d / "reached").exists() and p.poll() is None:
                    os.killpg(p.pid, sig)
                    if twice:
                        t = time.time()
                        while not (self.d / "trap_asks").exists() and time.time() - t < 10 and p.poll() is None: time.sleep(0.02)
                        time.sleep(0.2)
                        if p.poll() is None: os.killpg(p.pid, signal.SIGINT)
                p.wait(timeout=60); said = p.stdout.read(); rc = p.returncode
            (self.d / "reached").unlink(missing_ok=True); (self.slurm.fake.bin / "squeue").write_text(self.sq)
        new = [j for j in self.slurm.submitted() if j not in before]; self.new_jobs()
        self.trace.append(f"{cmd[0]} {ORDER.get(cmd[2], '') if len(cmd) > 2 else ''} [{how if isinstance(how, str) else (how[0].name, how[1], 'twice' if how[2] else '')}] rc {rc} new {new} | {(said.strip().splitlines() or [''])[-1][:110]}")
        if len(new) > 1: self.bad("two jobs by one command", new)
        same = [j for j in new if any(self.jobs[k] != "over" and k not in new and self.name(k) == self.name(j) for k in self.jobs)]
        if same: self.bad("same submission twice while the first is live", same)
        return new, rc, said
    def marks(self): return {f.name: f.read_text().strip() for f in self.run.iterdir() if f.is_file() and (f.name == "jobid.txt" or f.name.endswith(".jobid"))}
    def lock(self): return (self.run / T._V29_LOCK).exists()
    # -- jobs
    def launch_job(self, j, how):
        """how: clean | start_storage | cut (killed inside the arm) | hold (runs until end_job)"""
        self.slurm.queued(j, "RUNNING"); self.jobs[j] = "running"
        gate = self.root / f"gate_{j}"; out_f = self.root / f"said_{j}"
        if how != "hold": gate.touch()
        pid = os.fork()
        if pid == 0:
            code = 7
            try:
                os.setsid()
                def make(sp, att):
                    with open(self.log, "a") as fh: fh.write(f"{sp['tag']} {att} {j}\n")
                    while not gate.exists(): time.sleep(0.02)
                    if how == "cut": os._exit(66)
                    return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                import errno
                from unittest import mock
                real, n = os.replace, [0]
                def rep(a, b, *x, **y):
                    n[0] += 1
                    if how == "start_storage" and n[0] in (1, 2, 3) and self.rng.random() < .5: raise OSError(errno.ENOSPC, "synthetic")
                    return real(a, b, *x, **y)
                with mock.patch.object(os, "replace", rep):
                    code, said = T._v28_job(drv, self.slurm, j, make)
                out_f.write_text(said)
            except BaseException as exc:
                out_f.write_text(f"RAISED {type(exc).__name__}")
            finally: os._exit(code)
        self.child = (pid, j, how)
        if how != "hold": self.reap()
    def reap(self, state=None):
        pid, j, how = self.child; self.child = None
        (self.root / f"gate_{j}").touch()
        if state in ("NODE_FAIL", "CANCELLED", "TIMEOUT"):
            os.kill(pid, signal.SIGKILL)
        _p, st = os.waitpid(pid, 0); rc = os.waitstatus_to_exitcode(st)
        said = (self.root / f"said_{j}").read_text() if (self.root / f"said_{j}").exists() else ""
        state = state or {0: "COMPLETED", 66: "NODE_FAIL"}.get(rc, "FAILED")
        self.slurm.over(j, state); self.jobs[j] = "over"
        self.trace.append(f"job {j} ({self.name(j)[6:]}, {how}) ended {state} rc {rc} | {(said.strip().splitlines() or [''])[-1][:90]}")
        tally["jobs run"] += 1
        if "refused before any work" in said: self.bad("a submitted job is refused by its own guard", (j, said.strip().splitlines()[-1][:200]))
        if rc == 7: self.bad("job raised", said)
    def watch(self):
        """finished attempts keep every byte; an attempt is computed once"""
        c = collections.Counter(tuple(l.split()[:2]) for l in self.log.read_text().splitlines())
        for k, n in c.items():
            if n > 1: self.bad("attempt computed twice", (k, n))
        for a in self.out.glob("S3B0R3_*/attempt_*/arm_receipt.json"):
            at = a.parent; key = f"{at.parent.name}/{at.name}"
            now = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in [*at.iterdir(), drv.record_hashes_path(at)] if p.exists()}
            if self.child is None:
                if key in self.done and self.done[key] != now: self.bad("finished result changed", key)
                self.done.setdefault(key, now)
        for key in self.done:
            if not (self.out / key / drv.RECEIPT_NAME).is_file(): self.bad("finished result lost", key)
    def cls(self, t, acc=None):
        inp = drv.load_out(self.out); acc = drv.load_accounting(self.out) if acc is None else acc
        return drv.resolve_suite(inp, accounting=acc)["per_arm"][ids[t]]
    def step(self):
        r = self.rng; act = r.choices(("submit", "job", "release", "status", "queue", "acct", "cancel", "other"), (6, 8, 2, 2, 1, 1, 1, 1))[0]
        live_lost = [j for j in self.lost if self.jobs.get(j) != "over"]
        if act == "submit":
            how = r.choices(("none", "refuse", "lost", "lost_silent", (signal.SIGINT, "hold", False), (signal.SIGINT, "before", False), (signal.SIGINT, "hold", True),
                             (signal.SIGHUP, "hold", False), (signal.SIGKILL, "hold", False), (signal.SIGKILL, "before", False)), (8, 1, 2, 2, 2, 1, 2, 1, 2, 1))[0]
            cmd = T._V28_START if not (self.run / "jobid.txt").exists() else ("rerun", "--arm", ids[r.choice(TAGS)], *T._V28_GO)
            if cmd[0] == "rerun":      # mostly an arm that needs it
                need = [t for t in TAGS if self.cls(t)["class"] not in ("OK", "FAIL")]
                if need and r.random() < .85: cmd = ("rerun", "--arm", ids[r.choice(need)], *T._V28_GO)
            new, rc, said = self.submit(cmd, how)
            (self.d / "silent").unlink(missing_ok=True)
            for j in new:
                if j not in self.marks().values(): self.lost.add(j)
        elif act == "job":
            if self.child: self.reap(r.choice((None, None, None, "NODE_FAIL", "TIMEOUT", "CANCELLED")))
            else:
                ready = [j for j, s in self.jobs.items() if s == "waiting" and not (prompt and j in self.lost and j not in self.marks().values())]
                if ready: self.launch_job(r.choice(ready), r.choices(("clean", "hold", "cut", "start_storage"), (4, 3, 2, 2))[0])
        elif act == "release" or (prompt and live_lost and r.random() < .7):
            p = self.sh("release"); self.trace.append(f"release rc {p.returncode} | {last(p)[:100]}")
        elif act == "status": self.sh("status"); self.trace.append("status")
        elif act == "queue":
            (self.d / "silent").touch(); p = self.sh("release"); q = self.sh("status"); (self.d / "silent").unlink(); self.trace.append(f"queue silent: release rc {p.returncode}, status rc {q.returncode}")
        elif act == "acct": self.slurm.down(r.random() < .5); self.trace.append("accounting " + ("away" if (self.d / "down").exists() else "back"))
        elif act == "cancel":
            w = [j for j, s in self.jobs.items() if s == "waiting"]
            if w: j = r.choice(w); self.jobs[j] = "over"; self.slurm.over(j, "CANCELLED"); self.trace.append(f"scancel {j} (waiting)")
        else:
            c = r.choice(("summary", "bundle", "bundle-partial")); p = self.sh(c); self.trace.append(f"{c} rc {p.returncode}")
        self.watch()
    def finish(self):
        """everything answers again, nothing waits: can the stage still be brought to its end by the runner's commands alone?"""
        self.slurm.down(False); (self.d / "silent").unlink(missing_ok=True)
        if self.child: self.reap()
        for j, s in self.jobs.items():
            if s == "waiting": self.jobs[j] = "over"; self.slurm.over(j, "CANCELLED")
        self.trace.append("--- everything over, everything answers")
        p = self.sh("release"); self.trace.append(f"release rc {p.returncode} | {last(p)[:100]}")
        truth = {j: (self.d / f"state_{j}").read_text().strip().strip("|") for j in self.jobs}      # what an accounting asked for every job says
        for _round in range(3):
            for t in TAGS:
                want = drv.rerun_allowed(drv.load_out(self.out), ids[t], accounting=truth)
                empty = not any(self.out.glob("S3B0R3_*/attempt_*"))
                if not (want["allowed"] or empty): continue
                cmd = T._V28_START if empty else ("rerun", "--arm", ids[t], *T._V28_GO)
                new, rc, said = self.submit(cmd, "none")
                if not new:
                    self.bad("stuck: the rules allow this run, no command makes it", (t, last(type("P", (), {"stdout": said})())[:200])); return
                self.launch_job(new[0], "clean"); self.watch()
                if empty: break
        self.sh("status")
        cl = {t: self.cls(t)["class"] for t in TAGS}
        v = T._v28_verdict(drv, self.out); vt = drv.evaluate_r3(drv.load_out(self.out), accounting=truth)["verdict"]
        tally["ended " + v] += 1
        if v != vt: self.bad("the verdict depends on a job nobody asks for", (v, vt))
        if (v == drv.VERDICT_PASS) != all(c == "OK" for c in cl.values()): self.bad("verdict", (v, cl))
        p = self.sh("bundle"); p2 = self.sh("bundle-partial")
        if v == drv.VERDICT_PASS and p.returncode: 
            q = self.sh("summary"); p = self.sh("bundle"); self.trace.append(f"summary rc {q.returncode}, bundle rc {p.returncode}")
            if p.returncode: self.bad("stuck: a finished PASS set cannot be bundled", last(p))
        if p2.returncode: self.bad("stuck: no partial bundle", last(p2))
n = 0
for w in range(walks):
    if time.time() > deadline: break
    n += 1
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        x = W(td, random.Random(seed * 1000 + w))
        try:
            for _ in range(steps): x.step()
            x.finish()
        finally:
            if x.child:
                os.kill(x.child[0], signal.SIGKILL); os.waitpid(x.child[0], 0)
            if os.environ.get("A29_TRACE"): print(f"walk {w}:"); print("\n".join("    " + t[:170] for t in x.trace))
print(f"seed {seed}: {n} walks x {steps} steps, release {'before the lost job ends' if prompt else 'whenever'}: {dict(sorted(tally.items()))}")
show_n = int(os.environ.get("A29_SHOW", "2")); shown = collections.Counter()
for kind, what, trace in broken:
    shown[kind] += 1
    if shown[kind] > show_n: continue
    print(f"* {kind}: {what}")
    for t in trace[-int(os.environ.get('A29_TAIL', '14')):]: print("      ", t)
