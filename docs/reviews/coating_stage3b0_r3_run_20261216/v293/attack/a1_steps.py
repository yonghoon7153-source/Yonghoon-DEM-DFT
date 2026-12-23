"""A1 - A5: the real worker function of the tool (_run_one_worker), several workers of ONE attempt, one storage request at a time.

Each worker is a thread; a controller lets exactly one of them go on for one request.  A request may
    ok       be done
    before   fail and not be done
    after    be done, and an error is reported
    late     fail now and be done at any later step of anybody (or never, when the run is over first)
    twice    be done, and be done once more at any later step (only with --twice: a server that forgot it had answered)
    resend   be done, others go on, and be done again before the call ends; the second answer counts (only with --resend: a lost answer,
             the client sends the request again, the server does not remember it)
or the worker vanishes there (killed).  All workers have the same process number (four login or compute nodes).
The arm function is a stand-in that counts itself; no MPM step is run.

Looked at when everybody has ended and every request has landed:
    TWO       the attempt was computed more than once
    LOST      a record of a worker that had finished is gone, or is another worker's by now
    OWN_LATE_WRITE  it changed, but by a late request of the same worker (for information)
    DAMAGED   the finished attempt is damaged by its own hash note, or is another job's than the one that computed it
    SILENT    nobody computed, nobody was killed, no log line said that the arm stays closed - and yet the attempt's name is taken
    CLOSED    the same, but a log line of the workers names it (one honest fault more than the tool can hide: for information)
    LEFT      a log line says that something stays, and nothing does (for information)

    python3 a1_steps.py --tree new --mode one   [--workers 2]      every single fault x every place of a whole other worker
    python3 a1_steps.py --tree new --mode random --runs 100000 --seed 1 --workers 3 --faults 3 [--vanish] [--twice]
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import errno
import hashlib
import json
import os
import pathlib
import random
import re
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path
from unittest import mock

import common

EIO = lambda: OSError(errno.EIO, "synthetic")  # noqa: E731


class Vanish(BaseException):
    pass


class Worker(threading.Thread):
    def __init__(self, ctl, i: int, task) -> None:
        super().__init__(daemon=True)
        self.ctl, self.i, self.task = ctl, i, task
        self.job = str(700001 + i)
        self.process = f"p{i:015x}"
        self.go = threading.Semaphore(0)
        self.want = None      # the request it is about to make
        self.fault = None
        self.gone = self.ended = False
        self.log: list[str] = []
        self.result = None
        self.n = 0
        self.snap = None

    def run(self) -> None:
        self.go.acquire()
        try:
            self.result = self.ctl.drv._run_one_worker(self.task)[1]
        except Vanish:
            self.result = "VANISHED"
        except BaseException as exc:  # noqa: BLE001
            self.result = f"RAISED {type(exc).__name__}: {exc}"
        self.ended = self.inner = True      # what it looks at from here on is the controller's own look
        if self.result not in ("NOT_STARTED", "REFUSED_EXISTS", "VANISHED") and not self.result.startswith("RAISED"):
            self.snap = self.ctl.shown()
        self.ctl.back.release()

    def step(self, kind: str, path, do):
        """One request."""
        if self.gone:
            raise Vanish
        self.n += 1
        self.want = (kind, str(path))
        self.ctl.back.release()
        self.go.acquire()
        fault, self.fault = self.fault, None
        self.ctl.trace.append((self.i, kind, Path(str(path)).name, fault))
        if fault == "vanish":
            self.gone = True
            raise Vanish
        if fault == "vanish_late":     # killed, and this one request of its is still on the way
            self.ctl.late(self, kind, do)
            self.gone = True
            raise Vanish
        if fault == "before":
            raise EIO()
        if fault == "after":
            do()
            raise EIO()
        if fault == "late":
            self.ctl.late(self, kind, do)
            raise EIO()
        if fault == "twice":
            try:
                return do()
            finally:
                self.ctl.late(self, kind, do)
        if fault == "resend":          # done, the answer is lost, the client sends it again while the call still waits: the second answer counts
            with contextlib.suppress(OSError):
                do()
            self.want = (kind, str(path))
            self.ctl.back.release()    # anybody may go on in between
            self.go.acquire()
            self.ctl.trace.append((self.i, f"AGAIN {kind}", Path(str(path)).name, None))
            if self.fault in ("vanish", "vanish_late"):
                self.gone = True
                raise Vanish
            self.fault = None
        return do()


CHANGES = ("mkdir", "open", "write", "close", "fsync", "replace", "rename", "unlink", "rmdir", "rmtree")
LOOKS = ("exists", "lstat", "listdir", "read", "is_dir")


class Controller:
    def __init__(self, drv, pin, key, env) -> None:
        self.drv, self.pin, self.key, self.env = drv, pin, key, env
        self.back = threading.Semaphore(0)
        self.byid: dict[int, Worker] = {}
        self.computed: list[int] = []
        self.trace: list = []
        self.pending: list = []
        self.at = self.note = None

    # --- the requests -----------------------------------------------------------------------------------------------
    def me(self) -> Worker | None:
        return self.byid.get(threading.get_ident())

    def late(self, w, kind, do) -> None:
        self.pending.append((w.i, kind, do))

    def land(self, k: int) -> None:
        i, kind, do = self.pending.pop(k)
        try:
            do()
            said = "lands"
        except OSError as exc:
            said = f"is refused ({errno.errorcode.get(exc.errno, exc)})"
        except ValueError:
            said = "is refused (closed file)"
        self.trace.append((i, f"LATE {kind}", said, None))

    def shown(self) -> dict:
        got = {}
        for p in (self.at, self.note):
            if p.is_dir():
                got.update({f"{p.name}/{f}": hashlib.sha256(open(p / f, "rb").read()).hexdigest() for f in sorted(os.listdir(p))})
                got[p.name] = "folder"
            elif os.path.lexists(p):
                got[p.name] = hashlib.sha256(open(p, "rb").read()).hexdigest()
        return got

    @contextlib.contextmanager
    def patched(self):
        ctl, drv = self, self.drv
        real = {n: getattr(os, n) for n in ("rename", "replace", "lstat", "listdir", "fsync", "getpid")}
        # mkdir is met at the system call, not at Path.mkdir: with exist_ok that swallows an error when the folder is there (is_dir)
        rp = {n: getattr(Path, n) for n in ("unlink", "rmdir", "read_bytes", "exists", "is_dir")}
        real_mkdir = os.mkdir
        real_open, whole_rm = open, shutil.rmtree

        def real_rm(p, *a, **kw):
            """What rmtree asks for, one request after the other: the listing, every file, the folder."""
            w = ctl.me()
            if w is None:                # the controller's own cleaning
                return whole_rm(p, *a, **kw)
            names = os.listdir(p)
            w.inner = False
            try:
                for n in names:
                    f = Path(p) / n
                    if f.is_dir():
                        real_rm(f)
                    else:
                        f.unlink()
                Path(p).rmdir()
            finally:
                w.inner = True

        def via(kind, pick, fn):
            def f(*a, **kw):
                w = ctl.me()
                if w is None or w.__dict__.get("inner"):
                    return fn(*a, **kw)

                def do():
                    w.inner = True
                    try:
                        return fn(*a, **kw)
                    finally:
                        w.inner = False
                return w.step(kind, a[pick], do)
            return f

        class File:
            def __init__(self, fh, p):
                self.fh, self.p = fh, p

            def write(self, data):
                w = ctl.me()
                return self.fh.write(data) if w is None else w.step("write", self.p, lambda: (self.fh.write(data), self.fh.flush())[0])

            def __enter__(self):
                return self

            def __exit__(self, *x):
                w = ctl.me()
                try:
                    if w is not None and not w.gone and x[0] is None:
                        w.step("close", self.p, self.fh.close)
                finally:
                    self.fh.close()
                return None

            def __getattr__(self, n):
                return getattr(self.fh, n)

        def op(p, mode="r", *a, **kw):
            w = ctl.me()
            if w is None or "w" not in mode:
                return real_open(p, mode, *a, **kw)
            return w.step("open", p, lambda: File(real_open(p, mode, *a, **kw), p))

        def say(*a, **kw):
            w = ctl.me()
            text = " ".join(str(x) for x in a)
            if w is None:
                return
            if text.startswith("[START]"):
                w.step("log", "START", lambda: w.log.append(text))
            else:
                w.log.append(text)

        def arm(_engine, spec, *, attempt=1, **_k):
            w = ctl.me()

            def do():
                ctl.computed.append(w.i)
                return {"status": "COMPLETE", "exception": None, "by": w.job, "attempt": attempt}
            return w.step("compute", "ARM", do)
        ps = [mock.patch.object(os, "rename", via("rename", 1, real["rename"])), mock.patch.object(os, "replace", via("replace", 1, real["replace"])),
              mock.patch.object(os, "lstat", via("lstat", 0, real["lstat"])), mock.patch.object(os, "listdir", via("listdir", 0, real["listdir"])),
              mock.patch.object(os, "fsync", lambda fd: None), mock.patch.object(os, "getpid", lambda: 4242),
              mock.patch.object(shutil, "rmtree", via("rmtree", 0, real_rm)),
              mock.patch.object(drv, "open", op, create=True), mock.patch.object(drv, "print", say, create=True),
              mock.patch.object(drv, "run_r3_arm", arm), mock.patch.object(drv.cm, "load_engine", lambda *_a, **_k: None),
              mock.patch.object(drv, "code_pin", lambda *a, **k: self.pin), mock.patch.object(drv, "env_record", lambda: self.env),
              mock.patch.object(drv, "WRITE_RESERVE_BYTES", 64), mock.patch.dict(os.environ, {"SLURM_JOB_ID": "0"})]
        ps += [mock.patch.object(Path, n, via({"read_bytes": "read"}.get(n, n), 0, f)) for n, f in rp.items()]
        mk = via("mkdir", 0, real_mkdir)
        ps.append(mock.patch.object(os, "mkdir", mk))
        if hasattr(pathlib, "_NormalAccessor"):      # Python 3.10: pathlib has its own reference to the system call
            ps.append(mock.patch.object(pathlib._NormalAccessor, "mkdir", staticmethod(mk)))
        if hasattr(drv, "_PROCESS"):
            ps.append(mock.patch.object(drv, "_PROCESS", "x"))
        with contextlib.ExitStack() as st:
            for p in ps:
                st.enter_context(p)
            yield

    # --- one run ----------------------------------------------------------------------------------------------------
    def begin(self, root: Path, n: int) -> list[Worker]:
        self.computed, self.trace, self.pending, self.byid = [], [], [], {}
        spec = self.spec
        self.at = root / "out" / spec["arm_id"] / "attempt_2"
        self.note = self.drv.record_hashes_path(self.at)
        ws = [Worker(self, i, (spec, str(root / "out"), 2, None)) for i in range(n)]
        for w in ws:
            w.start()
            self.byid[w.ident] = w
        for w in ws:
            self.resume(w)        # to its first request
        return ws

    def resume(self, w: Worker, fault=None) -> None:
        w.fault = fault
        os.environ["SLURM_JOB_ID"] = w.job
        if hasattr(self.drv, "_PROCESS"):
            self.drv._PROCESS = w.process
        w.go.release()
        self.back.acquire()

    def finish(self, ws) -> None:
        for w in ws:
            while not w.ended:
                self.resume(w)
        while self.pending:
            self.land(0)
        for w in ws:
            w.join(5)

    def judge(self, ws) -> list[tuple[str, str]]:
        bad = []
        now = self.shown()
        said = "\n".join(ln for w in ws for ln in w.log)
        vanished = [w for w in ws if w.result == "VANISHED"]
        if len(self.computed) > 1:
            bad.append(("TWO", f"computed by {self.computed}"))
        def records(d):
            return {k: v for k, v in (d or {}).items() if not Path(k).name.startswith(".")}
        for w in ws:
            if w.result.startswith("RAISED"):
                bad.append(("RAISED", w.result))
            if w.snap is not None and records(w.snap) != records(now) and not w.gone:
                diff = {k: (w.snap.get(k, "-")[:8], now.get(k, "-")[:8]) for k in sorted(set(records(w.snap)) | set(records(now))) if w.snap.get(k) != now.get(k)}
                # a request of the same worker that came after its own end is not another worker's: every record there is still its own
                mine = True
                for name, key in (("run_record.json", "job_id"), ("arm_receipt.json", "by")):
                    if f"attempt_2/{name}" in w.snap:
                        try:
                            mine = mine and json.loads(open(self.at / name).read()).get(key) == w.job
                        except (OSError, ValueError):
                            mine = False
                bad.append(("OWN_LATE_WRITE" if mine else "LOST", f"worker {w.i} ({w.result}) had finished: {diff}"))
        done = [w for w in ws if w.snap is not None]
        if done and not any(k in ("LOST", "OWN_LATE_WRITE") for k, _ in bad):
            got = self.drv.record_binding(self.drv.read_attempt_files(self.at.parent, 2)) if self.at.parent.is_dir() else {"faults": ["NO_FOLDER"]}
            rr = None
            with contextlib.suppress(OSError, ValueError):
                rr = json.loads(open(self.at / "run_record.json").read()).get("job_id")
            clean = not any(f for i, k, p, f in self.trace if i == done[0].i and f in ("before", "after", "late"))
            if got["faults"] or rr not in [w.job for w in done if w.i in self.computed]:
                bad.append(("DAMAGED" if clean else "DAMAGED_BY_ITS_OWN_FAULTS", f"faults={got['faults']} record of job {rr}, computed by {self.computed}"))
        taken = bool(now)
        closed_said = "stays closed" in said
        if not self.computed and not vanished and taken:
            bad.append(("CLOSED" if closed_said else "SILENT", f"stays: {sorted(now)}"))
        if not self.computed and not vanished and not taken and closed_said:
            bad.append(("LEFT", "a log line says that the arm stays closed, and nothing stands there"))
        return bad


def make(name: str):
    t, drv = common.load(name)
    env = drv.env_record()
    ctl = Controller(drv, drv.code_pin(), drv.env_key(env), env)
    ctl.spec = drv.spec_by_tag()["R9"]
    return t, drv, ctl


def short(name: str) -> str:
    return re.sub(r"\.4242(\.p[0-9a-f]{15})?", "", re.sub(r"[0-9a-f]{16}", "<me>", name)).replace("S3B0R3_C48_MU50_DT48H_S404", "<arm>")


def shm() -> str | None:
    return "/dev/shm" if os.path.isdir("/dev/shm") else None


def show(ctl, ws, bad, limit=80) -> None:
    print("  ", bad)
    print("   results:", {w.i: w.result for w in ws}, "computed:", ctl.computed)
    for i, kind, what, fault in ctl.trace[-limit:]:
        print(f"     w{i} {kind:10s} {what}{'   <-- ' + fault if fault else ''}")
    for w in ws:
        for ln in w.log:
            print(f"     log w{w.i}: {ln}")


def is_hot(ctl, want) -> bool:
    """A request that two workers can meet at: the attempt's folder, what is in it, its note, and a worker's own folder."""
    kind, path = want
    name = Path(path).name
    return kind != "compute" and (name.startswith("attempt_2") or ".own." in name or ".attempt_2.record_hashes" in name
                                  or "attempt_2" in Path(path).parent.name)


def random_run(ctl, rnd, n, faults, vanish, twice, resend=False) -> tuple[list, list]:
    td = tempfile.mkdtemp(prefix="atk_", dir=shm())
    ws = []
    try:
        ws = ctl.begin(Path(td), n)
        left = rnd.randint(0, faults)
        kinds = ["before", "after", "late"] + (["twice"] if twice else []) + (["vanish", "vanish_late"] if vanish else []) + (["resend", "resend"] if resend else [])
        cur = rnd.choice(ws)
        by_priority = rnd.random() < 0.7
        stick = rnd.choice((0.0, 0.5, 0.8, 0.95))
        rank = {w.i: rnd.random() for w in ws}
        change = [rnd.randint(1, 14) for _ in range(rnd.randint(1, 5))]      # at these hot requests of a worker it steps back
        hot_n = {w.i: 0 for w in ws}
        p_fault = rnd.choice((0.03, 0.08, 0.2))
        p_land = rnd.choice((0.0, 0.02, 0.1, 0.3))
        while any(not w.ended for w in ws):
            if ctl.pending and rnd.random() < p_land:
                ctl.land(rnd.randrange(len(ctl.pending)))
                continue
            alive = [w for w in ws if not w.ended]
            if by_priority:
                cur = max(alive, key=lambda w: rank[w.i])
            elif cur.ended or rnd.random() > stick:
                cur = rnd.choice(alive)
            kind, _path = cur.want
            hot = is_hot(ctl, cur.want)
            if hot:
                hot_n[cur.i] += 1
                if by_priority and hot_n[cur.i] in change and rnd.random() < 0.6:
                    hot_n[cur.i] += 100 * (hot_n[cur.i] < 100)       # once each
                    hot_n[cur.i] %= 100
                    rank[cur.i] = min(rank.values()) - 1
                    change.remove(hot_n[cur.i])
                    hot_n[cur.i] -= 1
                    continue
            fault = None
            if left and rnd.random() < (p_fault if hot else p_fault / 8):
                fault = rnd.choice(kinds)
                if kind in LOOKS and fault in ("late", "twice", "after", "resend"):
                    fault = "before"
                if kind == "compute" and fault != "vanish":
                    fault = None
                if kind == "log" and fault in ("late", "twice", "vanish_late", "resend"):
                    fault = "before"
                if kind == "open" and fault in ("late", "twice", "vanish_late"):
                    fault = "after"
                if kind in LOOKS and fault == "vanish_late":
                    fault = "vanish"
                if kind == "rmtree":         # its own requests can fail, not the word itself
                    fault = None
                if fault in ("twice", "resend") and kind not in ("rename", "replace", "unlink", "rmdir", "mkdir"):   # a write done twice changes nothing
                    fault = "after"
                if kind == "exists" and fault == "before":      # the look before anything is made: the job ends with the error, as before
                    fault = None
                if fault:
                    left -= 1
            ctl.resume(cur, fault)
        while ctl.pending:
            ctl.land(rnd.randrange(len(ctl.pending)))
        for w in ws:
            w.join(5)
        return ws, ctl.judge(ws)
    finally:
        for w in ws:
            if not w.ended:
                w.gone = True
        shutil.rmtree(td, ignore_errors=True)


def scripted(ctl, plan, n) -> tuple[list, list]:
    """plan(ctl, ws): drives the run; then everybody ends and everything lands."""
    td = tempfile.mkdtemp(prefix="atk_", dir=shm())
    try:
        ws = ctl.begin(Path(td), n)
        plan(ctl, ws)
        ctl.finish(ws)
        return ws, ctl.judge(ws)
    finally:
        shutil.rmtree(td, ignore_errors=True)


def run_to_end(ctl, w) -> None:
    while not w.ended:
        ctl.resume(w)


def one_fault(ctl, workers: int, vanish: bool, twice: bool, tally, first, places) -> int:
    """Every request k of worker 0 x every fault; a whole other worker (or two, one after the other) goes its way right before that
    request is made, right after it, or at every later request of worker 0; a late request lands right after worker 0 has ended,
    between the two others, or at every later request."""
    runs = 0
    kinds = [None, "before", "after", "late"] + (["twice"] if twice else []) + (["vanish", "vanish_late"] if vanish else [])
    for k in range(1, 200):
        too_far = True
        for fault in kinds:
            for others_at in range(0, 200):           # the others go their way when worker 0 is about to make its request number k+others_at
                for land_at in ([0] if fault not in ("late", "twice", "vanish_late") else range(0, 200)):
                    state = {"reached": False, "in": False, "landed": False}

                    def plan(c, ws, k=k, fault=fault, others_at=others_at, land_at=land_at, state=state):
                        a, others = ws[0], ws[1:]
                        since = None
                        while not a.ended:
                            if a.n == k and since is None:
                                kind, path = a.want
                                f = fault
                                if kind in LOOKS and f in ("after", "late", "twice", "vanish_late"):
                                    f = "skip"
                                if kind == "compute" and f in ("before", "after", "late", "twice", "vanish_late"):
                                    f = "skip"
                                if kind == "log" and f in ("late", "twice", "vanish_late"):
                                    f = "skip"
                                if kind == "open" and f in ("late", "twice", "vanish_late"):
                                    f = "skip"
                                if f == "twice" and kind not in ("rename", "replace", "unlink", "rmdir", "mkdir"):
                                    f = "skip"
                                if f == "skip":
                                    state["reached"], state["skip"] = True, True
                                    return
                                state["reached"] = True
                                since = 0
                                if others_at == 0:
                                    for o in others:
                                        run_to_end(c, o)
                                    state["in"] = True
                                c.resume(a, f)
                                if land_at == 0 and c.pending:
                                    c.land(0)
                                    state["landed"] = True
                                continue
                            if since is not None:
                                since += 1
                                if since == others_at:
                                    for o in others:
                                        run_to_end(c, o)
                                    state["in"] = True
                                if since == land_at and c.pending:
                                    c.land(0)
                                    state["landed"] = True
                            c.resume(a)
                        if not state["in"]:       # worker 0 has ended first
                            for j, o in enumerate(others):
                                if c.pending and since is not None and since + 1 + j == land_at:
                                    c.land(0)
                                    state["landed"] = True
                                run_to_end(c, o)
                    ws, bad = scripted(ctl, plan, workers)
                    runs += 1
                    if state.get("skip") or not state["reached"]:
                        break
                    too_far = False
                    for b, why in bad:
                        tally[b] += 1
                        hit = next(((kind, re.sub(r"[0-9a-f]{16}", "<me>", what)) for i, kind, what, f in ctl.trace if i == 0 and f), ("-", "-"))
                        places[f"{b}: {hit[0]} {hit[1]} = {fault} -> {why[:90]}"] += 1
                        first.setdefault(b, (k, fault, others_at, land_at, [x for x in ctl.trace], {w.i: w.result for w in ws}, why, [ln for w in ws for ln in w.log]))
                    if fault in ("late", "twice", "vanish_late") and not state["landed"]:
                        break
                if state.get("skip") or not state["reached"] or not state["in"]:
                    break
            if not state["reached"]:
                break
        if too_far:
            break
    return runs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    ap.add_argument("--mode", choices=("one", "random"), default="random")
    ap.add_argument("--runs", type=int, default=2000)
    ap.add_argument("--seconds", type=float, default=0.0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--faults", type=int, default=2)
    ap.add_argument("--vanish", action="store_true")
    ap.add_argument("--twice", action="store_true")
    ap.add_argument("--resend", action="store_true")
    ap.add_argument("--core", type=int, default=3)
    ap.add_argument("--show", type=int, default=1, help="traces to print per kind of finding")
    a = ap.parse_args()
    with contextlib.suppress(AttributeError, OSError):   # the threads hand over to one another all the time: one core is faster
        os.sched_setaffinity(0, {sorted(os.sched_getaffinity(0))[a.core % len(os.sched_getaffinity(0))]})
    _t, drv, ctl = make(a.tree)
    tally: collections.Counter = collections.Counter()
    t0 = time.time()
    with ctl.patched():
        if a.mode == "one":
            first: dict = {}
            places: collections.Counter = collections.Counter()
            runs = one_fault(ctl, a.workers, a.vanish, a.twice, tally, first, places)
            for b, (k, fault, o, l, trace, res, why, log) in sorted(first.items()):
                print(f"-- first {b}: request {k} of worker 0 = {fault}, the others at +{o}, late one lands at +{l}: {why}")
                print("   results:", res)
                if a.show:
                    for i, kind, what, f in trace:
                        print(f"     w{i} {kind:12s} {what}{'   <-- ' + f if f else ''}")
                    for ln in log:
                        print("     log:", ln)
            for pl, n in sorted(places.items()):
                print(f"{n:6d}  {pl}")
        else:
            runs, shown, done = 0, collections.Counter(), collections.Counter()
            causes: dict = {}
            while runs < a.runs and not (a.seconds and time.time() - t0 > a.seconds):
                rnd = random.Random(f"{a.seed}:{runs}")
                ws, bad = random_run(ctl, rnd, a.workers, a.faults, a.vanish, a.twice, a.resend)
                runs += 1
                done[len(ctl.computed)] += 1
                for b, why in bad:
                    tally[b] += 1
                    if b not in ("LEFT", "OWN_LATE_WRITE"):
                        faults = sorted(f"{kind} {short(what)}={f}" for _i, kind, what, f in ctl.trace if f)
                        causes.setdefault(b, collections.Counter())[" + ".join(faults)] += 1
                    if shown[b] < a.show:
                        shown[b] += 1
                        print(f"-- {b} in run {a.seed}:{runs - 1}: {why}")
                        show(ctl, ws, bad)
            for b, c in sorted(causes.items()):
                print(f"causes of {b}: {len(c)} different sets of faults; the smallest and most frequent:")
                for what, n in sorted(c.items(), key=lambda x: (x[0].count(" + "), -x[1]))[:14]:
                    print(f"   {n:6d}  {what}")
            print("computations per run:", dict(sorted(done.items())))
    print(f"tree={a.tree} mode={a.mode} workers={a.workers} faults={a.faults} vanish={a.vanish} twice={a.twice} resend={a.resend} runs={runs} "
          f"seconds={time.time() - t0:.0f} found={dict(sorted(tally.items()))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
