"""Orders of the storage steps of several REAL workers (the tool's _run_one_worker) that want the same attempt.

Every worker is a thread; one of them runs at a time and gives way before every storage step in the arm's folder (a look, a folder made, a file
opened, written, read, renamed, removed) and while its arm "computes".  One order = who goes on at each of these places.  A step may also
  err    report an error and do nothing          done   be done and report an error (its answer was lost)
  slow   be done, the answer comes later         late   report an error, and be done some time later (a request still on its way)
  mem    report that there is no memory          dead   the worker is killed there: it does nothing any more, its files stay
Asked after every order: is the attempt computed more than once; does a finished attempt still have its worker's records, every byte; does a worker
that gave up leave the name free, if its way back met no error (then one more worker has to finish the attempt); and, for v2.9.3, asked after every
single step: does a folder without a mark stand under the attempt's name.

    python3 -B w1_workers.py TREE MODE ORDERS SEED [WORKERS] [same_pid] [-v]
TREE = a tree with scripts/ (this tool or an older one).  MODE:
  every2 = every order with at most two changes of the worker, no error (ORDERS is not used)
  plain / errors / late / dead = drawn at random: no error / one to three of err, done, slow, mem / of late, err, done / one death and up to one error
  storm  = every step goes wrong with a chance of 8 %, in any of these ways (a worker dies in one of twenty)
  back   = worker A's start fails at every step k, and on its way back a second step k2 is late, or fails (err, mem), alone or with the step behind it;
           then B (which may have looked already before A began) and C go their whole way, and what was late arrives at some moment of theirs
  one    = one error (err, done, slow, late) at every step k of worker A; B goes k1 steps, for every k1; then either A goes to its end, C its
           whole way, B to its end (the order of R3V9C-P102), or C its whole way, A to its end, B to its end
same_pid = all workers have the same process number (login or compute nodes count their own)
Stand-in arm (no engine, no MPM step); no seed is ever integrated."""
import collections, contextlib, errno, io, os, random, shutil, sys, tempfile, threading, time
from pathlib import Path
from unittest import mock

TREE, MODE, ORDERS, SEED = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
NW = int(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5].isdigit() else 3
SAME = "same_pid" in sys.argv
sys.path.insert(0, str(TREE / "scripts"))
import coating_mpm_stage3b0_r3 as drv  # noqa: E402
import test_coating_mpm_stage3b0_r3 as T  # noqa: E402

SPEC = drv.spec_by_tag()["R9"]
AID, ATT = SPEC["arm_id"], 2
REAL = {"mkdir": Path.mkdir, "exists": Path.exists, "unlink": Path.unlink, "rmdir": Path.rmdir, "read": Path.read_bytes, "rename": os.rename,
        "replace": os.replace, "rmtree": shutil.rmtree, "lstat": os.lstat, "open": open}
NAMES = [chr(65 + i) for i in range(NW)]
MARKED = hasattr(drv, "OWNER_NAME")


class Node:
    """what a process of the tool draws once for its temporary names: every worker is a process on a node of its own"""
    def __format__(self, _spec):
        return threading.current_thread().name


class Dead(BaseException):
    """the worker is killed: nothing it would still do reaches the disk"""


class Worker(threading.Thread):
    def __init__(self, order, name):
        super().__init__(daemon=True)
        self.order, self.name, self.go, self.here = order, name, threading.Event(), threading.Event()
        self.over = self.killed = self.computed = False
        self.errors = 0          # how many steps of its have reported an error
        self.result = None

    def run(self):
        self.go.wait(); self.go.clear()
        try:
            self.result = drv._run_one_worker((SPEC, str(self.order.out), ATT, None))[1]
        except Dead:
            self.result = "KILLED"
        except BaseException as exc:  # noqa: BLE001 - shown
            self.result = f"RAISED {type(exc).__name__} {exc}"
        self.over = True
        self.here.set()

    def give_way(self):
        self.here.set()
        self.go.wait(); self.go.clear()

    def forward(self):
        """until it stands before its next step, or has ended"""
        self.go.set()
        self.here.wait(); self.here.clear()


class File:
    def __init__(self, order, fh, name):
        self.order, self.fh, self.name = order, fh, name

    def write(self, data):
        def do():
            self.fh.write(data)
            self.fh.flush()
        return self.order.step(f"write {self.name}", do)

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        self.fh.close()

    def __getattr__(self, what):
        return getattr(self.fh, what)


class Order:
    def __init__(self, out, faults, choose):
        self.out, self.faults, self.choose = out, dict(faults), choose
        self.arm = out / AID
        self.at = self.arm / f"attempt_{ATT}"
        self.ran, self.done, self.steps, self.later, self.trail, self.bare = [], {}, 0, [], [], False
        self.workers = [Worker(self, n) for n in NAMES]

    def short(self, p):
        p = Path(p)
        n = p.name
        if n.startswith(".") and not n.endswith(".tmp"):
            n = ".own" + (".gone" if n.endswith(".gone") else "") if ".own." in n else ".reserve"
        elif n.startswith("."):
            n = "temporary file" + (" of the note" if "record_hashes" in n else "")
        return (n if p.parent == self.arm else f"{self.short(p.parent)}/{n}") if self.arm in p.parents else n

    def step(self, what, do, fails=True, late=False):
        w = threading.current_thread()
        if not isinstance(w, Worker):
            return do()
        if w.killed:
            raise Dead()
        w.give_way()
        if w.killed:
            raise Dead()
        self.steps += 1
        w.nth = getattr(w, "nth", 0) + 1
        kind = self.faults.pop((w.name, w.nth), None) or self.faults.pop(self.steps, None)
        if kind == "dead":
            w.killed = True
            self.trail.append(f"{w.name}: killed before: {what}")
            raise Dead()
        if not fails:
            kind = None
        if kind == "late" and not late:
            kind = "err"
        self.trail.append(f"{w.name}: {what}" + (f" [{kind}]" if kind else ""))
        if kind in ("err", "late", "done", "mem"):
            w.errors += 1
        if kind == "mem":
            raise MemoryError("synthetic")
        if kind == "err":
            raise OSError(errno.EIO, "synthetic")
        if kind == "late":
            self.later.append((w.name, what, do))
            raise OSError(errno.EIO, "synthetic")
        r = do()
        if kind == "done":
            raise OSError(errno.EIO, "synthetic")
        if kind == "slow":
            w.give_way()
            if w.killed:
                raise Dead()
        return r

    def show(self):
        return {str(p.relative_to(self.arm)): REAL["read"](p) for p in sorted(self.arm.rglob("*")) if p.is_file()
                and str(p.relative_to(self.arm)).startswith(f"attempt_{ATT}") and not p.name.startswith(".")}

    def patches(self):
        me = self

        def path_op(name, label, fails=True, late=False):
            real = REAL[name]

            def op(self, *a, **kw):
                do = lambda: real(self, *a, **kw)  # noqa: E731
                if me.arm not in Path(self).parents or (name == "mkdir" and kw.get("exist_ok") and REAL["exists"](self)):
                    return do()
                return me.step(f"{label} {me.short(self)}", do, fails, late)
            return op

        def two(name):
            real = REAL[name]

            def op(a, b, *x, **kw):
                do = lambda: real(a, b, *x, **kw)  # noqa: E731
                return me.step(f"{name} {me.short(a)} to {me.short(b)}", do, True, True) if me.arm in Path(b).parents else do()
            return op

        def rmtree(p, *a, **kw):
            if me.arm not in Path(p).parents:
                return REAL["rmtree"](p, *a, **kw)
            for f in sorted(Path(p).iterdir()):
                me.step(f"remove {me.short(f)}", lambda f=f: REAL["unlink"](f), True, True)
            return me.step(f"remove the folder {me.short(p)}", lambda: REAL["rmdir"](Path(p)), True, True)

        def lstat(p, *a, **kw):
            do = lambda: REAL["lstat"](p, *a, **kw)  # noqa: E731
            return me.step(f"look at {me.short(p)}", do) if me.arm in Path(p).parents else do()

        def open_(p, mode="r", *a, **kw):
            if "w" not in mode or me.arm not in Path(p).parents:
                return REAL["open"](p, mode, *a, **kw)
            return File(me, me.step(f"open {me.short(p)}", lambda: REAL["open"](p, mode, *a, **kw), True, True), me.short(p))   # late: it empties what is there by then
        pid = {n: 4000 if SAME else 4000 + i for i, n in enumerate(NAMES)}
        return [mock.patch.object(Path, "mkdir", path_op("mkdir", "make the folder", True, True)), mock.patch.object(Path, "exists", path_op("exists", "look at", False)),
                mock.patch.object(Path, "unlink", path_op("unlink", "remove", True, True)), mock.patch.object(Path, "rmdir", path_op("rmdir", "remove the folder", True, True)),
                mock.patch.object(Path, "read_bytes", path_op("read", "read")), mock.patch.object(os, "rename", two("rename")),
                mock.patch.object(os, "replace", two("replace")), mock.patch.object(shutil, "rmtree", rmtree), mock.patch.object(os, "lstat", lstat),
                mock.patch.object(drv, "open", open_, create=True), mock.patch.object(os, "getpid", lambda: pid.get(threading.current_thread().name, 1)),
                mock.patch.object(drv, "build_run_record", record), mock.patch.object(drv, "_PROCESS", Node(), create=True)]

    def run(self):
        with contextlib.ExitStack() as st:
            for p in self.patches():
                st.enter_context(p)
            for w in self.workers:
                w.start()
            while True:
                live = [w for w in self.workers if not w.over]
                if not live:
                    break
                if self.later and self.choose.late(self):
                    self.arrive()
                    continue
                w = self.choose.next(live)
                w.forward()
                self.look()
                if w.over and w.computed and not w.killed:
                    self.done[w.name] = self.show()
            while self.later:
                self.arrive()

    def look(self):
        self.bare = self.bare or (MARKED and os.path.isdir(self.at) and not os.path.isfile(self.at / drv.OWNER_NAME))

    def arrive(self):
        name, what, do = self.later.pop(0)
        try:
            do()
            self.trail.append(f"(late, {name}'s) {what}")
            if name in self.done:
                self.done[name] = self.show()   # its own ending, arrived late
        except OSError as exc:
            self.trail.append(f"(late, {name}'s, without effect: {errno.errorcode.get(exc.errno, exc.errno)}) {what}")
        self.look()

    def faults_found(self):
        bad = []
        by = {w.name: w for w in self.workers}
        if len(self.ran) > 1:
            bad.append("COMPUTED TWICE")
        if self.bare:
            bad.append("A FOLDER WITHOUT A MARK STOOD UNDER THE ATTEMPT'S NAME")
        now = self.show()
        for name, had in self.done.items():
            if any(now.get(f) != b for f, b in had.items()):
                bad.append("A FINISHED ATTEMPT WAS CHANGED OR REMOVED")
        bad += [w.result for w in self.workers if str(w.result).startswith("RAISED")][:1]
        gave_up = [w for w in self.workers if w.result == "NOT_STARTED"]
        # the first error of a worker is why it gave up; a second one was on its way back (then the arm may stay closed, and its log says so)
        clean = not any(w.killed for w in self.workers) and not any(w.errors > 1 for w in gave_up)
        if not self.ran and clean:
            left = [p.name for p in self.arm.iterdir() if p.name.startswith(f"attempt_{ATT}")]   # a file under a private name counts as nothing
            if left:
                bad.append("NOBODY COMPUTED, AND THIS STAYS: " + ", ".join(sorted(left)))
            elif drv._run_one_worker((SPEC, str(self.out), ATT, None))[1] != "COMPLETE":
                bad.append("NOBODY COMPUTED, AND A LATER WORKER CANNOT START")
        if self.ran and not by[self.ran[0]].errors and not by[self.ran[0]].killed:
            b = drv.record_binding(drv.read_attempt_files(self.arm, ATT))
            if b["faults"] or not b["closed"] or b'"' + self.ran[0].encode() + b'"' not in now.get(f"attempt_{ATT}/{drv.RUN_RECORD_NAME}", b""):
                bad.append("THE RECORDS ARE NOT THOSE OF THE WORKER THAT COMPUTED, OR DO NOT FIT THEIR HASH NOTE")
        return bad


class AtRandom:
    def __init__(self, rng):
        self.rng, self.weight, self.sleep = rng, {}, {}

    def next(self, live):
        awake = [w for w in live if self.sleep.get(w.name, 0) <= 0] or live
        for w in live:
            self.weight.setdefault(w.name, self.rng.random() ** 3 + 0.02)
            self.sleep[w.name] = self.sleep.get(w.name, 0) - 1
        w = self.rng.choices(awake, [self.weight[x.name] for x in awake])[0]
        if self.rng.random() < 0.06:
            self.sleep[w.name] = self.rng.randint(5, 120)   # it hangs while the others go on
        return w

    def late(self, order):
        return self.rng.random() < 0.05


class Fixed:
    """[(worker, steps), ...] in this order, then the rest in turn"""
    def __init__(self, plan, when=None):
        self.plan, self.when = [list(x) for x in plan], when

    def next(self, live):
        names = {w.name: w for w in live}
        while self.plan:
            name, k = self.plan[0]
            if k <= 0 or name not in names:
                self.plan.pop(0)
                continue
            self.plan[0][1] -= 1
            return names[name]
        return live[0]

    def late(self, order):
        return self.when is not None and order.steps >= self.when


current = [None]


def arm(_engine, spec, *, attempt=1, **_k):
    w = threading.current_thread()
    if isinstance(w, Worker):
        current[0].ran.append(w.name)
        w.computed = True
        current[0].step("compute", lambda: None, False)
    return {"status": "COMPLETE", "exception": None, "stand_in": True}


def record(aid, *, attempt, cause, **_kw):
    return {"arm_id": aid, "attempt": attempt, "cause": cause, "by": threading.current_thread().name}


ENV, PIN = drv.env_record(), drv.code_pin()
fixed = [mock.patch.object(drv, "run_r3_arm", arm), mock.patch.object(drv.cm, "load_engine", lambda *_a, **_k: None), mock.patch.object(drv, "env_record", lambda: ENV),
         mock.patch.object(drv, "code_pin", lambda *_a, **_k: PIN), mock.patch.object(os, "fsync", lambda _fd: None), mock.patch.object(drv, "WRITE_RESERVE_BYTES", 64),
         mock.patch.object(drv, "_on_sigterm", lambda _a: None), mock.patch.dict(os.environ, {"SLURM_JOB_ID": "700001"})]
LEN = 46   # more than the steps of one worker's whole way


def orders(rng):
    if MODE == "every2":
        for a in NAMES:
            for b in NAMES:
                for c in NAMES:
                    if a != b and b != c:
                        for k0 in range(0, LEN):
                            for k1 in range(1, LEN):
                                yield {}, Fixed([(a, k0), (b, k1), (c, 10 ** 6)])
    elif MODE == "one":
        for kind in ("err", "done", "slow", "late"):
            for k in range(1, 36):
                for k1 in range(0, 36):
                    for then in ("AC", "CA"):
                        yield {("A", k): kind}, Fixed([("A", k), ("B", k1), (then[0], 10 ** 6), (then[1], 10 ** 6), ("B", 10 ** 6)], rng.randint(k, k + 60))
    elif MODE == "back":
        for k in range(3, 34):
            for first in ("err", "done"):
                for k2 in range(k + 1, k + 16):
                    for second in ("late", "err", "mem"):
                        for third in (None, "err", "mem"):
                            for k1 in (0, 2, 8):
                                f = {("A", k): first, ("A", k2): second, **({("A", k2 + 1): third} if third else {})}
                                yield f, Fixed([("B", k1), ("A", 10 ** 6), ("B", 10 ** 6), ("C", 10 ** 6)], k1 + k2 + rng.randint(1, 60))
    else:
        for _ in range(ORDERS):
            f = {}
            if MODE in ("errors", "late"):
                kinds = ("err", "done", "slow", "mem") if MODE == "errors" else ("late", "late", "err", "done")
                f = {rng.randint(3, 55): rng.choice(kinds) for _i in range(rng.randint(1, 3))}
            elif MODE == "storm":
                f = {k: "dead" if rng.random() < .05 else rng.choice(("err", "done", "slow", "late", "late", "mem")) for k in range(3, 260) if rng.random() < .08}
            elif MODE == "dead":
                f = {rng.randint(3, 55): "dead", **({rng.randint(3, 55): rng.choice(("err", "done", "slow"))} if rng.random() < .5 else {})}
            yield f, AtRandom(rng)


tally, wrong, example, seen, t0 = collections.Counter(), collections.Counter(), {}, set(), time.time()
with tempfile.TemporaryDirectory(dir=os.environ.get("W1_TMP") or None) as td, contextlib.ExitStack() as st, contextlib.redirect_stdout(io.StringIO()) as said:
    for p in fixed:
        st.enter_context(p)
    base = Path(td) / "base"
    T._v2_write(drv, base, {"R9": [T._v2_att(drv, "R9", 1, vals=T.s202_values(), env=ENV, cause="TIME_LIMIT",
                                             core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))]})
    rng, live = random.Random(SEED), Path(td) / "live"
    for n, (faults, choose) in enumerate(orders(rng), 1):
        if live.exists():
            shutil.rmtree(live)
        for f in (base / AID).rglob("*"):
            if f.is_file():
                g = live / AID / f.relative_to(base / AID)
                g.parent.mkdir(parents=True, exist_ok=True)
                os.link(f, g)
        o = current[0] = Order(live, faults, choose)
        o.run()
        bad = o.faults_found()
        said.seek(0); said.truncate()
        tally["orders"] += 1
        tally["steps"] += o.steps
        seen.add(hash(tuple(o.trail)))
        tally["computed", len(o.ran)] += 1
        for b in bad:
            wrong[b] += 1
            if b not in example or len(o.trail) < len(example[b][1]):
                example[b] = (n, o.trail, [f"{w.name} {w.result}" for w in o.workers])
version = "v2.9.3" if MARKED else "v2.9.2"
version += f" (tool sha256 {drv._sha256_file(Path(drv.__file__))[:8]})"
print(f"{version}, {MODE}{', one process number for all' if SAME else ''}, {NW} workers, seed {SEED}: {tally['orders']} orders ({len(seen)} different), {tally['steps']} steps, "
      f"computed by nobody {tally['computed', 0]} / one {tally['computed', 1]} / more {sum(v for k, v in tally.items() if isinstance(k, tuple) and k[1] > 1)}; "
      f"wrong: {dict(wrong) or 0} | {time.time() - t0:.0f} s", flush=True)
for b, (n, trail, ends) in example.items():
    print(f"  shortest: {b} (order {n}): {'; '.join(ends)}")
    if "-v" in sys.argv:
        print("     " + "\n     ".join(trail))
