"""EXP 9.  Random walks from the probe to the bundle, wider than the walks so far: a command is SUSPENDED before a random step while jobs start, end, are cut, appear
late or are cancelled and while other commands are given, it may be killed there; storage without hard links; an empty marker or a turn folder (young / old)
in the way; jobs that die right after they wrote their number, or whose start cannot be stored.
Asked after every action: an attempt computed twice; records of a job whose number stands in no marker that is read; a finished attempt changed.
Asked at the end (everything answers, nothing waits): every run the rules allow (by the true end of every job) can be made by the runner's commands
alone, and the stage is bundled.   argv: seed, walks, steps"""
from c291 import *
import random, hashlib, errno
from unittest import mock
seed, walks, steps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
deadline = time.time() + float(os.environ.get("BUDGET", "78")); tally = collections.Counter(); broken = []
real_link = os.link
class W(F):
    def __init__(self, td, rng):
        super().__init__(td, 0); self.r = rng; self.st = {}; self.kids = {}; self.trace = []; self.fin = {}; self.nolink = rng.random() < .3
        if self.nolink: T._mkexe(self.slurm.fake.bin / "ln", 'echo "ln: failed to create hard link: Operation not permitted" >&2; exit 1\n')
        self.trace.append("storage without hard links" if self.nolink else "hard links")
        if rng.random() < .6:   # else: 'release' is given on another login node, where the submitting process is not seen
            s2 = self.stepped.with_name("stepped_r3_run.sh"); self.stepped.rename(s2); self.stepped = s2; self.trace.append("one login node")
    def note(self, s): self.trace.append(s[:230])
    def bad(self, kind, what): broken.append((kind, str(what)[:300], list(self.trace))); tally["BROKEN " + kind] += 1
    def seen(self):
        for j in self.jobs():
            if j not in self.st: self.st[j] = "waiting" if (self.d / f"queue_{j}").exists() else "late"
    # -- jobs
    def start(self, j, how):
        """done | cut (inside its first arm) | hold (inside its first arm until end()) | claimed (dies right after its number) | storage (its start record cannot be stored) """
        self.slurm.queued(j, "RUNNING"); gate, inside = self.td / f"gate_{j}", self.td / f"in_{j}"
        pid = os.fork()
        if pid == 0:
            code = 7
            try:
                def make(sp, att):
                    with open(self.log, "a") as fh: fh.write(f"{sp['tag']} {att} {j}\n")
                    inside.touch()
                    if how == "cut": os._exit(66)
                    while how == "hold" and not gate.exists(): time.sleep(0.01)
                    return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
                def link(a, b, **k):
                    if self.nolink: raise OSError(errno.EPERM, "no hard links")
                    return real_link(a, b, **k)
                ps = [mock.patch.object(os, "link", link), mock.patch.object(drv, "START_WAIT_S", 0.3), mock.patch.object(drv, "START_LOOK_S", 0.1)]
                if how == "claimed":
                    def gone(*a, **k): os._exit(66)
                    ps.append(mock.patch.object(drv, "run_attempt_problems", gone))
                if how == "storage":
                    w = drv.AttemptWriter.write
                    def write(s, name, obj):
                        if obj.get("cause") == "STARTED" and self.r.random() < .6: raise OSError(errno.ENOSPC, "synthetic")
                        return w(s, name, obj)
                    ps.append(mock.patch.object(drv.AttemptWriter, "write", write))
                if os.environ.get("MUT") == "noclaim": ps.append(mock.patch.object(drv, "claim_submission", lambda m, j: None))
                if os.environ.get("MUT") == "overclaim": ps.append(mock.patch.object(drv, "claim_submission", lambda m, j: (m.write_text(j + chr(10)), None)[1]))
                with contextlib.ExitStack() as s:
                    for p in ps: s.enter_context(p)
                    code, said = T._v28_job(drv, self.slurm, j, make)
                (self.td / f"said_{j}").write_text(said)
            except BaseException as exc: (self.td / f"said_{j}").write_text(f"RAISED {type(exc).__name__} {exc}")
            finally: inside.touch(); os._exit(code)
        self.st[j] = "running"; self.kids[j] = pid; tally["jobs"] += 1
        if how == "hold":
            while not inside.exists(): time.sleep(0.01)
            self.note(f"   job {j} starts and runs")
        else: self.end(j, how=how)
    def end(self, j, kill=None, how="hold"):
        pid = self.kids.pop(j)
        if kill: os.kill(pid, signal.SIGKILL)
        (self.td / f"gate_{j}").touch(); rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
        state = kill or {0: "COMPLETED", 66: "NODE_FAIL"}.get(rc, "FAILED"); self.slurm.over(j, state); self.st[j] = "over"
        self.note(f"   job {j} ({how}) is over: {state} rc {rc} | {self.said(j)[:110]}")
        if rc == 7: self.bad("a job raised", self.said(j))
    def some_job(self):
        ready = [j for j, s in self.st.items() if s in ("waiting", "late")]
        run = list(self.kids)
        x = self.r.random()
        if run and x < .4: self.end(self.r.choice(run), self.r.choice((None, None, "NODE_FAIL", "TIMEOUT")))
        elif ready and x < .9: self.start(self.r.choice(ready), self.r.choices(("done", "cut", "hold", "claimed", "storage"), (4, 2, 3, 1, 2))[0])
        elif ready:
            j = self.r.choice(ready)
            if self.st[j] == "late" and self.r.random() < .5: self.slurm.queued(j); self.st[j] = "waiting"; self.note(f"   job {j} appears in the queue")
            else: self.slurm.over(j, "CANCELLED"); self.st[j] = "over"; self.note(f"   job {j} is cancelled while it waits")
    # -- commands
    def pick(self):
        if not any(self.out.glob("S3B0R3_*/attempt_*")): return T._V28_START
        need = [t for t in TAGS if self.cls(t)["class"] not in ("OK", "FAIL")] or TAGS
        return ("rerun", "--arm", ids[self.r.choice(need)], *T._V28_GO)
    def command(self, mode=None, k=None, kill=None, events=0):
        cmd = self.pick(); before = set(self.jobs())
        if mode: (self.d / "mode").write_text(mode + "\n")
        said = []
        def act(where):
            said.append(where); self.seen(); self.note(f"  .. {cmd[0]} is suspended before {where[:70]}")
            (self.d / "mode").rename(self.d / "mode_") if (self.d / "mode").exists() else None
            for _ in range(events):
                if self.r.random() < .75: self.some_job()
                else:
                    c = self.r.choice((("status",), ("release",), ("bundle-partial",), self.pick())); p = self.sh(*c); self.note(f"   other terminal: {c[0]} rc {p.returncode} {last(p)[:90]}"); self.seen()
            (self.d / "mode_").rename(self.d / "mode") if (self.d / "mode_").exists() else None
            if kill:
                pid = [int(x) for x in subprocess.run(["pgrep", "-f", str(self.stepped)], capture_output=True, text=True).stdout.split()][0]; os.kill(pid, kill)
        if k is None: p = self.sh(*cmd)
        else: p, _w = self.paused(k, act, cmd=cmd)
        (self.d / "mode").unlink(missing_ok=True); (self.d / "silent").unlink(missing_ok=True); self.seen()
        self.note(f"{cmd[0]} {cmd[2][-22:] if cmd[0] == 'rerun' else ''} [{mode or 'ok'}{', killed' if kill and said else ''}] rc {p.returncode} new {sorted(set(self.jobs()) - before)} | {(last(p) if 'watch:' not in last(p) else 'SUBMITTED')[:120]}")
        tally["commands"] += 1
    def odd(self):
        """what a killed command or an older version can leave"""
        marks = [self.run / "jobid.txt", *[self.run / f"rerun_{ids[t]}_attempt_{a}.jobid" for t in TAGS for a in (1, 2)]]
        m = self.r.choice([x for x in marks if not x.exists()] or [None]) if self.r.random() < .5 else (marks[0] if not marks[0].exists() else None)
        if m is None: return
        turn = m.with_name(f".{m.name}.turn")
        if self.r.random() < .5: m.touch(); self.note(f"   an empty {m.name} is left there")
        elif not turn.exists():
            turn.mkdir(); old = self.r.random() < .5
            if old: os.utime(turn, (time.time() - 3600,) * 2)
            self.note(f"   a turn folder {'of an hour ago' if old else 'just left'} for {m.name}")
    def watch(self):
        c = collections.Counter((t, a) for t, a, _j in self.computed())
        for key, n in c.items():
            if n > 1 and key not in self.fin.setdefault("twice", set()): self.fin["twice"].add(key); self.bad("COMPUTED TWICE", key)
        if not self.kids:
            lost = self.record_jobs() - self.marks()
            if lost and not self.fin.get("lost"): self.fin["lost"] = True; self.bad("records of a job whose number stands in no marker", (sorted(lost), sorted(self.marks())))
        for a in self.out.glob("S3B0R3_*/attempt_*/arm_receipt.json"):
            h = hashlib.sha256(a.read_bytes()).hexdigest(); key = str(a)
            if self.fin.setdefault(key, h) != h: self.bad("a finished receipt changed", key)
    def step(self):
        a = self.r.choices(("command", "job", "release", "status", "other", "odd"), (6, 6, 2, 1, 1, 1))[0]
        if a == "command":
            mode = self.r.choices((None, "refuse", "lost", "late", "lost_silent"), (6, 1, 2, 3, 1))[0]
            sus = self.r.random() < .75
            self.command(mode, self.r.randint(1, 90) if sus else None, self.r.choice((None, None, signal.SIGKILL, signal.SIGTERM)) if sus else None, self.r.choice((0, 1, 1, 2, 3)) if sus else 0)
        elif a == "job": self.some_job()
        elif a == "release": p = self.sh("release"); self.note(f"release rc {p.returncode} | {last(p)[:130]}")
        elif a == "status": self.sh("status"); self.note("status")
        elif a == "odd": self.odd()
        else: c = self.r.choice(("summary", "bundle", "bundle-partial")); p = self.sh(c); self.note(f"{c} rc {p.returncode}")
        self.watch()
    def finish(self):
        for j in list(self.kids): self.end(j)
        self.note("--- nothing waits, everything answers")
        for j, s in list(self.st.items()):
            if s in ("waiting", "late"):
                if self.r.random() < .5: self.start(j, "done")
                else: self.slurm.over(j, "CANCELLED"); self.st[j] = "over"; self.note(f"   job {j} is cancelled while it waits")
        self.watch(); self.trace and None
        old = [x for x in self.run.glob(".*.turn")]
        for x in old: os.utime(x, (time.time() - 3600,) * 2)      # some minutes later
        p = self.sh("release"); self.note(f"release rc {p.returncode} | {last(p)[:130]}")
        if p.returncode: self.bad("STUCK: release", last(p))
        truth = {j: (self.d / f"state_{j}").read_text().strip().strip("|") for j in self.jobs()}
        for _round in range(3):
            for t in TAGS:
                empty = not any(self.out.glob("S3B0R3_*/attempt_*"))
                want = drv.rerun_allowed(drv.load_out(self.out), ids[t], accounting=truth)
                if not (empty or want["allowed"]): continue
                cmd = T._V28_START if empty else ("rerun", "--arm", ids[t], *T._V28_GO); before = set(self.jobs())
                p = self.sh(*cmd); self.seen(); new = sorted(set(self.jobs()) - before)
                self.note(f"{cmd[0]} {t} rc {p.returncode} new {new}")
                if not new: self.bad("STUCK: the rules allow this run, no command makes it", (t, [l for l in p.stdout.splitlines() if l.startswith("STOP")][-1:])); return
                self.start(new[0], "done"); truth[new[0]] = (self.d / f"state_{new[0]}").read_text().strip().strip("|"); self.watch()
                if empty: break
        self.sh("status"); cl = {t: self.cls(t)["class"] for t in TAGS}; v = T._v28_verdict(drv, self.out)
        vt = drv.evaluate_r3(drv.load_out(self.out), accounting=truth)["verdict"]
        if v != vt or (v == drv.VERDICT_PASS) != all(c == "OK" for c in cl.values()): self.bad("verdict", (v, vt, cl))
        tally["ended " + v] += 1
        b = self.sh("bundle")
        if v == drv.VERDICT_PASS and b.returncode:
            self.sh("summary"); b = self.sh("bundle")
            if b.returncode: self.bad("STUCK: a finished set cannot be bundled", last(b))
        q = self.sh("bundle-partial")
        if q.returncode: self.bad("STUCK: no partial bundle", last(q))
n = 0
for w in range(walks):
    if time.time() > deadline: break
    n += 1
    with tmp() as td:
        x = W(td, random.Random(seed * 1000 + w))
        try:
            for _ in range(steps): x.step()
            x.finish()
        finally:
            for pid in x.kids.values(): os.kill(pid, signal.SIGKILL); os.waitpid(pid, 0)
        if os.environ.get("TRACE"): print(f"walk {w}:"); print("\n".join("    " + t for t in x.trace))
print(f"seed {seed}: {n} walks of {steps} actions: {dict(sorted(tally.items()))}", flush=True)
shown = collections.Counter()
for kind, what, trace in broken:
    shown[kind] += 1
    if shown[kind] > 1: continue
    print(f"* {kind}: {what}"); [print("      ", t) for t in trace[-26:]]
