"""The items of one GPU job, stage 2 of the Suyoung 3D engine v2: one after the other, each in a process of its own.  DEVELOPMENT_DATA_ONLY, physics_result false.

The paste-in blocks (scripts/make_suyoung_3d_engine_gpu2_blocks.py) write this file as gpu2_run.py into the run folder, next to plan.json; the engine and the
problem scripts of the fixed commit lie under code/.  What the items are for and their lines: docs/reviews/suyoung_3d_engine_v2_20261222/gpu_stage2_20261223/plan.md.

  job LANE [--retry]          items of a lane that are not finished (--retry: also those that failed).  SIGTERM (the queue sends it before the time is up) goes on to the running item: a bed saves
                              its state, anything else is simply done again.  The next job of the lane goes on from there
  lanes [--retry]             lanes with something left to do
  status                      one line per item
  pack OUT.tgz [--partial]    everything but the states in one tar file, without the names of this machine
  probe cuda                  does Taichi compute on the card?
  problem SCRIPT ..           one known problem, unchanged, with a clock
  bed [--old-rule] .. RUN ..  the engine's own command line with the same clock; --old-rule = the contact step of the old program (the command line cannot choose it)
  springback ..               height of the grains at the end of the hold and after the opening

Exit code of a job: 0 all items of the lane finished, 1 some failed and nothing else can be done, 3 refused at the door (nothing computed), 75 cut short: go on with another job.
There is no exclamation mark in this file: it travels inside a shell block.
"""
import argparse
import getpass
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tarfile
import time

RUN = Path(__file__).resolve().parent
OUT, CODE, BEDS = RUN / "out", RUN / "code", RUN / "out" / "beds"
PROBLEMS = CODE / "docs/reviews/suyoung_3d_engine_v2_20261222/known_solutions"
FINISHED = ("DONE", "NOT_REACHED")                  # NOT_REACHED: the bed used up its step limit before the target; that is an answer, not a cut
CUT, AT_THE_DOOR = 75, 3
TEXT = (".json", ".jsonl", ".csv", ".log", ".out", ".txt")


def read(path):
    return json.loads(Path(path).read_text())


def write(path, doc):
    """Whole or not at all (four jobs may work in one folder)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    beside = path.with_name(f"{path.name}.{socket.gethostname()}.{os.getpid()}.tmp")
    beside.write_text(doc if isinstance(doc, str) else json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    os.replace(beside, path)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for part in iter(lambda: fh.read(1 << 22), b""):
            h.update(part)
    return h.hexdigest()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def plan():
    return read(RUN / "plan.json")


def ledger(name):
    p = OUT / "items" / f"{name}.json"
    return read(p) if p.is_file() else dict(item=name, status="NEW", attempts=[], room={}, states=[])


def note(rec):
    write(OUT / "items" / f"{rec['item']}.json", rec)


def blocked(p, state):
    """Items that are not started because something before them failed: a 'must' of their lane, or one they follow.  state: {item: status}.  (The judge asks this too.)"""
    out = []
    for names in p["lanes"].values():
        over = False
        for name in names:
            item = p["items"][name]
            if state[name] == "FAILED":
                over = over or bool(item.get("must"))
            elif state[name] not in FINISHED and (over or any(state[q] == "FAILED" or q in out for q in item.get("after", []))):
                out.append(name)
    return out


def of_another_plan():
    """What is wrong when out/ holds results of another plan (a newer block pasted over an older run): nothing of the two may be mixed."""
    f = OUT / "plan.sha256"
    if f.is_file() and not f.read_text().strip() == sha256(RUN / "plan.json"):
        return "이 폴더의 out/ 에는 다른 계획으로 낸 결과가 있다 — 폴더의 이름을 바꿔 두고 블록을 다시 붙이기"
    return None


def states_of(p):
    return {name: ledger(name)["status"] for names in p["lanes"].values() for name in names}


# --- one item ----------------------------------------------------------------------------------------------------------------------------

def receipt_of(engine_name):
    p = BEDS / f"{engine_name}.json"
    return read(p) if p.is_file() else None


def files_of(engine_name):
    """Files of one run of the engine (num_base, not num_base_open0)."""
    return sorted(p for p in BEDS.glob(f"{engine_name}.*") if re.fullmatch(re.escape(engine_name) + r"\.(json|part\d+\..+)", p.name))


def end_state(engine_name, phase):
    """The state at the end of a phase of another run (of the last part that wrote one)."""
    found = [(int(m.group(1)), p) for p in files_of(engine_name) for m in [re.fullmatch(re.escape(engine_name) + rf"\.part(\d+)\.state_end_{phase}\.npz", p.name)] if m]
    return max(found)[1] if found else None


def go_on_from(item, engine_name):
    """State to go on from, None = from the start.  Leftovers of a start that was killed before its first state are put aside: the engine refuses a used name."""
    rec = receipt_of(engine_name)
    if rec is not None and rec.get("go_on_from"):
        return BEDS / rec["go_on_from"]
    left = files_of(engine_name)
    if left:
        aside = OUT / "put_aside" / f"{engine_name}.{int(time.time())}"
        aside.mkdir(parents=True)
        for p in left:
            os.replace(p, aside / p.name)
    if item.get("opens"):
        state = end_state(item["opens"], "hold")
        if state is None:
            raise FileNotFoundError(f"no state at the end of the hold of {item['opens']}")
        return state
    return None


def command(name, item, rec, arch):
    """The command of the next attempt, with paths as seen from the run folder."""
    py, clock = [sys.executable, "-B"], f"out/clock/{name}.{len(rec['attempts']) + 1}.json"
    if item["kind"] == "tests":
        return py + ["code/scripts/test_suyoung_3d_engine_v2.py", *item["args"], "--selftest"]
    if item["kind"] == "volume":
        return py + ["volume_unit_arch.py", *item["args"]]
    if item["kind"] == "problem":
        change = [q for k, v in item.get("set", {}).items() for q in ("--set", f"{k}={json.dumps(v)}")]
        return py + ["gpu2_run.py", "problem", item["script"], "--clock", clock, *change, "--", "--arch", arch, "--out", f"out/{name}", *item["args"]]
    if item["kind"] == "springback":
        return py + ["gpu2_run.py", "springback", "--out", f"out/{name}/{name}.json", "--held", item["held"], "--opened", *item["opened"], "--bed", json.dumps(item["of"])]
    if item["kind"] == "bed":
        engine_name = item.get("name", name)
        state = go_on_from(item, engine_name)
        room = [q for k in ("list-fraction", "colours") if k in rec["room"] for q in (f"--{k}", *map(str, rec["room"][k]))]
        return py + ["gpu2_run.py", "bed", "--clock", clock] + (["--old-rule"] if item.get("old_rule") else []) + ["--", "RUN", "--name", engine_name, "--out", "out/beds", "--arch", arch, *item["args"], *room] + (
            ["--resume", f"out/beds/{state.name}"] if state else [])
    raise ValueError(f"unknown kind {item['kind']}")


def more_room(message, rec):
    """After exit code 4 the engine says what it needs; the same run goes on with more of it (its numbers do not depend on the room).  False: nothing to do."""
    m = re.search(r"LIST_FULL: .*?list_fraction ([\d.]+) at least", message)
    if m:
        rec["room"]["list-fraction"] = [round(1.3 * float(m.group(1)) + 0.05, 2)]
        return True
    m = re.search(r"COLOURS_NOT_ENOUGH: needed now (.+?); there ([\d, ]+)", message)
    if m:
        need, there = [int(q) for q in re.findall(r"(\d+)(?:,|$)", m.group(1))], [int(q) for q in m.group(2).split(",")]
        rec["room"]["colours"] = [max(t, n + 2) if n > t else t for n, t in zip(need, there)]
        return len(need) == len(there)
    return False


def last_words(log, n=4000):
    p = Path(log)
    if not p.is_file():
        return ""
    with open(p, "rb") as fh:
        fh.seek(0, 2)
        fh.seek(max(0, fh.tell() - n))
        return fh.read().decode("utf-8", "replace")


def tidy(item, engine_name):
    """After a finished bed: the states on the way have done their work; those at the end of a phase stay, with their fingerprint in the ledger, and so does the one a later
    run could go on from (a bed that used up its steps)."""
    kept, last = [], (receipt_of(engine_name) or {}).get("go_on_from")
    for p in files_of(engine_name):
        if p.suffix == ".npz":
            if (".state_end_" in p.name or p.name == last) and item.get("keep_states", True):
                kept.append(dict(file=p.name, bytes=p.stat().st_size, sha256=sha256(p)))
            else:
                p.unlink()
    return kept


def run_item(name, item, arch, came, child):
    """One item to its end, to a failure or to the signal.  Returns its record."""
    rec = ledger(name)
    rec["status"] = "RUNNING"
    for q in item.get("after", []) if not rec["attempts"] else []:
        rec["room"].update(ledger(q).get("room", {}))                                # the engine does not take a state into a run with fewer colours
    env = dict(os.environ, ARCH=arch, OUT_JSON=f"out/{name}/{name}.json", **item.get("env", {}))
    for folder in ("logs", "clock", "beds", name):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    for _ in range(8):
        log = OUT / "logs" / f"{name}.{len(rec['attempts']) + 1}.log"
        try:
            cmd = command(name, item, rec, arch)
        except FileNotFoundError as exc:
            rec.update(status="FAILED", why=str(exc))
            break
        t0 = time.monotonic()
        rec["attempts"].append(dict(job=os.environ.get("SLURM_JOB_ID"), started=now(), log=log.name, command=["python", *cmd[1:]]))
        note(rec)
        print(f"[{now()}] {name}: attempt {len(rec['attempts'])}", flush=True)
        with open(log, "wb") as fh:
            child[0] = subprocess.Popen(cmd, cwd=RUN, env=env, stdout=fh, stderr=subprocess.STDOUT)
        if came:                                                                     # the signal came while the process was being made
            child[0].send_signal(signal.SIGTERM)
        code = child[0].wait()
        rec["attempts"][-1].update(ended=now(), seconds=round(time.monotonic() - t0, 1), exit_code=code, cut=bool(came))
        if came and not code == 0:
            rec["status"] = "CUT"
            break
        engine_name = item.get("name", name)
        said = ((receipt_of(engine_name) or {}).get("status") or "") if item["kind"] == "bed" else ""
        if item["kind"] == "bed" and code == 4 and more_room(said + " " + last_words(log), rec):
            continue
        rec["status"] = "DONE" if code == 0 else "NOT_REACHED" if item["kind"] == "bed" and code == 3 else "FAILED"
        rec["why"] = "" if code == 0 else said or last_words(log, 600).strip()[-600:]
        if item["kind"] == "bed" and rec["status"] in FINISHED:
            rec["states"] = tidy(item, engine_name)
        break
    else:
        rec.update(status="FAILED", why="asked for more room again and again")
    child[0] = None
    note(rec)
    print(f"[{now()}] {name}: {rec['status']} {rec.get('why', '')[:200]}", flush=True)
    return rec


# --- a job -------------------------------------------------------------------------------------------------------------------------------

def probe(arch):
    """A small sum and small singular value decompositions: which processor does Taichi really take, and does it compute?"""
    import numpy as np
    import taichi as ti
    ti.init(arch=getattr(ti, arch), log_level=ti.ERROR)
    x, s = ti.field(ti.f32, 1000), ti.field(ti.f64, ())

    @ti.kernel
    def k():
        for i in x:
            A = ti.Matrix([[1.0 + 1e-3 * i, 0.2, 0.0], [0.1, 1.0, 0.0], [0.0, 0.3, 2.0]])
            U, sig, V = ti.svd(A)
            x[i] = (U @ sig @ V.transpose() - A).norm()
            s[None] += ti.cast(i, ti.f64)
    k()
    print("PROBE " + json.dumps(dict(arch=str(ti.cfg.arch).split(".")[-1], svd_error=float(np.abs(x.to_numpy()).max()), sum=float(s[None]))))
    return 0


def door(p, lane):
    """What must be right before the first item: code, versions, one card, and that the card is really used (Taichi quietly takes the processor when it finds none)."""
    arch, bad, seen = p["arch"], [], dict(lane=lane, job=os.environ.get("SLURM_JOB_ID"), time=now(), arch_wanted=p["arch"])
    for path, want in p["code"]["files"].items():
        if not (CODE / path).is_file() or not sha256(CODE / path) == want:
            bad.append(f"code {path} is not that of the plan")
    seen["versions"] = [".".join(map(str, sys.version_info[:3])), importlib.metadata.version("numpy"), importlib.metadata.version("taichi")]
    want = p["versions"]
    if not (seen["versions"][0].startswith(want[0] + ".") and seen["versions"][1:] == want[1:]):
        bad.append(f"versions {seen['versions']}, wanted {want}")
    if arch == "cuda":
        cards = [q for q in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if q]
        if not len(cards) == 1:
            bad.append(f"{len(cards)} cards given, 1 wanted")
        else:
            try:
                r = subprocess.run(["nvidia-smi", "-i", cards[0], "--query-gpu=name,driver_version,memory.total,memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=60)
                row = [q.strip() for q in r.stdout.strip().splitlines()[0].split(",")]
                seen["card"] = dict(name=row[0], driver=row[1], memory_total_mib=int(row[2]), memory_free_mib=int(row[3]))
                if seen["card"]["memory_free_mib"] < p["memory_mib"]:
                    bad.append(f"{row[3]} MiB free on the card, {p['memory_mib']} wanted")
            except (OSError, ValueError, IndexError, subprocess.SubprocessError) as exc:
                seen["card"] = f"not known: {type(exc).__name__}"
    if not bad:
        r = subprocess.run([sys.executable, "-B", "gpu2_run.py", "probe", arch], capture_output=True, text=True, cwd=RUN)
        m = re.search(r"^PROBE (.*)$", r.stdout, re.M)
        seen["probe"] = json.loads(m.group(1)) if m else r.stderr.strip()[-400:]
        if not m or not (seen["probe"]["arch"] == ("cuda" if arch == "cuda" else "x64") and seen["probe"]["svd_error"] < 1e-4 and seen["probe"]["sum"] == 499500.0):
            bad.append(f"Taichi does not compute on '{arch}': {seen['probe']}")
    seen["ok"], seen["trouble"] = not bad, bad
    write(OUT / "plan.sha256", sha256(RUN / "plan.json") + "\n")
    write(OUT / f"door.{lane}.json", seen)
    write(RUN / f".hosts.{lane}.{os.environ.get('SLURM_JOB_ID')}", socket.gethostname() + "\n")        # never packed: only to take the name out of the texts
    return bad


def job(lane, retry=False):
    p, came, child = plan(), [], [None]

    def on_signal(number, _):
        came.append(number)
        if child[0] is not None and child[0].poll() is None:
            child[0].send_signal(signal.SIGTERM)
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, on_signal)
    record = lambda status, **more: write(OUT / "lanes" / f"{lane}.json", dict(lane=lane, job=os.environ.get("SLURM_JOB_ID"), time=now(), status=status, **more))
    if of_another_plan():
        print("REFUSED: " + of_another_plan(), flush=True)
        return AT_THE_DOOR
    record("RUNNING")
    bad = door(p, lane)
    if bad:
        record("REFUSED", why=bad)
        print("REFUSED: " + "; ".join(bad), flush=True)
        return AT_THE_DOOR
    for name in p["lanes"][lane]:
        if came:
            break
        if retry and ledger(name)["status"] == "FAILED" or not ledger(name)["status"] in FINISHED + ("FAILED",) and name not in blocked(p, states_of(p)):
            run_item(name, p["items"][name], p["arch"], came, child)
    now_, stuck = states_of(p), blocked(p, states_of(p))
    failed = [name for name in p["lanes"][lane] if now_[name] == "FAILED"]
    left = [name for name in p["lanes"][lane] if not now_[name] in FINISHED + ("FAILED",) and name not in stuck]
    status = "CUT" if left else "DONE_WITH_FAILURES" if failed else "DONE"
    record(status, left=left, failed=failed, blocked=[name for name in p["lanes"][lane] if name in stuck])
    print(f"[{now()}] lane {lane}: {status}" + (f", left: {' '.join(left)}" if left else "") + (f", failed: {' '.join(failed)}" if failed else ""), flush=True)
    return CUT if left else 1 if failed else 0


def open_lanes(retry=False):
    """Lanes with something a job could still do (with retry: failed items too)."""
    p = plan()
    state = states_of(p)
    done = FINISHED if retry else FINISHED + ("FAILED",)
    stuck = [] if retry else blocked(p, state)
    return [lane for lane, names in p["lanes"].items() if any(not state[name] in done and name not in stuck for name in names)]


def status():
    p = plan()
    stuck = blocked(p, states_of(p))
    for lane, names in p["lanes"].items():
        f = OUT / "lanes" / f"{lane}.json"
        q = read(f) if f.is_file() else dict(status="NEW")
        spent = sum(a.get("seconds", 0.0) for name in names for a in ledger(name)["attempts"])
        print(f"[{lane}] {q['status']}" + (f" · job {q['job']}" if q.get("job") else "") + f" · 지금까지 {spent / 3600:.2f} 시간" + (f" · {'; '.join(q['why'])}" if q.get("why") else ""))
        for name in names:
            rec = ledger(name)
            spent = sum(a.get("seconds", 0.0) for a in rec["attempts"])
            line = f"  {name:<16} {rec['status']:<11} {spent / 60:7.1f} 분" + (f" · {len(rec['attempts'])} 번에 나눠" if len(rec["attempts"]) > 1 else "")
            if rec["status"] == "RUNNING":
                words = [w for w in last_words(OUT / "logs" / rec["attempts"][-1]["log"]).splitlines() if w.strip()]
                line += f" · {rec['attempts'][-1]['started']} 부터" + (f"\n      {words[-1][:150]}" if words else "")
            elif rec["status"] == "FAILED":
                line += " · " + rec.get("why", "").replace("\n", " ")[-150:]
            elif name in stuck:
                line += " · 앞의 것이 실패해 시작하지 않음"
            print(line)


# --- what the items run -----------------------------------------------------------------------------------------------------------------------

def watch(eng, places=False):
    """A clock around the engine's run (nothing in it changes).  places: positions and mass centres of a step are read from the card once, not nine times; same numbers."""
    seen, run0 = dict(runs=[], points=0, t0=time.perf_counter()), eng.Engine.run

    def run(self, n, *a, **k):
        t, s = time.perf_counter(), self.steps
        try:
            return run0(self, n, *a, **k)
        finally:
            if self.steps > s:
                seen["runs"].append((self.steps - s, time.perf_counter() - t))
                seen["points"] = self.n_pts
    eng.Engine.run = run
    if places:
        points0, centre0 = eng.Engine.points, eng.Engine.body_centre

        def points(self):
            key, had = (id(self), self.steps), seen.get("places")
            if had is None or not had[0] == key:
                x = points0(self)
                x.flags.writeable = False
                had = seen["places"] = (key, x, {})
            return had[1]

        def body_centre(self, b):
            points(self)
            known = seen["places"][2]
            if b not in known:
                known[b] = centre0(self, b)
            return known[b].copy()
        eng.Engine.points, eng.Engine.body_centre = points, body_centre
    return seen


def write_clock(path, seen):
    import taichi as ti
    each = sorted(t / n for n, t in seen["runs"])
    n, total = sum(q for q, _ in seen["runs"]), sum(t for _, t in seen["runs"])
    write(path, dict(arch=str(getattr(getattr(ti, "cfg", None), "arch", None)).split(".")[-1], points=seen["points"], steps=n, engine_s=total, median_s_per_step=each[len(each) // 2] if each else None,
                     tenth_and_ninetieth_percentile=[each[len(each) // 10], each[(9 * len(each)) // 10]] if each else None, wall_s=time.perf_counter() - seen["t0"]))


def load_script(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def problem(script, clock, change, rest):
    sys.path.insert(0, str(PROBLEMS))
    import common
    seen = watch(common.engine(), places=script == "v3_spheres.py")
    mod = load_script(PROBLEMS / script)
    for q in change:
        k, v = q.split("=", 1)
        setattr(mod, k, json.loads(v))
    sys.argv = [script, *rest]
    try:
        mod.main()
    finally:
        write_clock(clock, seen)
    return 0


def choose_old_rule(eng):
    """The engine's command line cannot choose the contact step of the old program; its functions can.  That rule never looks at the surface points, but the engine
    stops when more than one in a thousand is lost (a small bed at 6 cells and lid Mach 0.0025 stopped so at 0.24 GPa): here they are counted, and the run goes on."""
    make, press, frame0 = eng.bed_from_packing, eng.run_bed, eng.Engine.frame
    eng.bed_from_packing = lambda **k: make(old_colours=True, **k)
    eng.run_bed = lambda b, out, engine_options=None, **k: press(b, out, engine_options=dict(contact_rule="legacy_pairwise"), **k)

    def frame(self):
        lost = int(self.n_lost[None])
        self.n_lost[None] = 0                                                        # counted anew in every step
        return dict(frame0(self), surface_points_lost=lost)
    eng.Engine.frame = frame


def bed(old_rule, clock, rest):
    sys.path.insert(0, str(CODE / "scripts"))
    import suyoung_3d_engine_v2 as eng
    seen = watch(eng)
    if old_rule:
        choose_old_rule(eng)
    try:
        return eng.main(rest)
    finally:
        write_clock(clock, seen)


def springback(out, held, opened, of):
    """Height of the grains as in the old program: 99.5th percentile of the points' heights, of AM or SE, whichever is higher."""
    sys.path.insert(0, str(CODE / "scripts"))
    import numpy as np
    import suyoung_3d_engine_v2 as eng
    made = eng.bed_from_packing(**of)
    am = made.body < made.info["n_am"]

    def height(path):
        with np.load(path, allow_pickle=False) as st:
            if not str(st["bed"]) == made.fingerprint(materials=False):
                raise SystemExit(f"{path.name} belongs to another bed")
            z = (st["x"][:, 2].astype(np.float64) - made.z_floor) * made.lx_um
            return float(max(np.percentile(z[am], 99.5), np.percentile(z[np.logical_not(am)], 99.5))), float((st["host"][0] - made.z_floor) * made.lx_um)
    h0, lid0 = height(end_state(held, "hold"))
    res = dict(label="DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / SPRINGBACK", physics_result=False, held=held, height_held_um=h0, lid_held_um=lid0, opened={})
    for q in opened:
        h, lid = height(end_state(q, "unload"))
        res["opened"][q] = dict(height_um=h, lid_um=lid, springback_pct=100.0 * (h / h0 - 1.0), damp_unload=receipt_of(q)["parts"][-1]["settings"]["damp_unload"])
    write(out, res)
    print(json.dumps(res))
    return 0


# --- bringing it home ----------------------------------------------------------------------------------------------------------------------------

def machine_names():
    """What must not leave this machine, longest first, and what stands in its place."""
    home, words = Path.home(), {}
    for place, instead in ((RUN, "<run>"), (home.resolve(), "~"), (home, "~")):
        words.setdefault(str(place), instead)
    hosts = [socket.gethostname()] + [q for f in RUN.glob(".hosts.*") for q in f.read_text().split()]
    for q in hosts + [h.split(".")[0] for h in hosts]:
        words.setdefault(q, "<host>")
    for q in (getpass.getuser(), os.environ.get("USER", ""), os.environ.get("LOGNAME", ""), home.name):
        words.setdefault(q, "<user>")
    return sorted(((k, v) for k, v in words.items() if len(k) >= 3), key=lambda q: -len(q[0]))


ALONE = ("(?<" + chr(33) + "[A-Za-z0-9])", "(?" + chr(33) + "[A-Za-z0-9])")          # not inside a longer word


def clean(text, words):
    for k, v in words:
        if k in text:
            text = text.replace(k, v) if "/" in k else re.sub(ALONE[0] + re.escape(k) + ALONE[1], v, text)
    return text


def pack(target, partial=False):
    p = plan()
    if of_another_plan():
        print(of_another_plan())
        return 1
    state, stuck = states_of(p), blocked(p, states_of(p))
    left, failed = [name for name, q in state.items() if not q in FINISHED + ("FAILED",) and name not in stuck], [name for name, q in state.items() if q == "FAILED"]
    if left and not partial:
        print(f"NOT_FINISHED (덜 끝남): {' '.join(left)}")
        return 1
    words, files = machine_names(), {}
    for p1 in sorted(OUT.rglob("*")) + sorted((RUN / "logs").glob("*.out")) + [RUN / "sacct.txt", RUN / "jobs.txt", RUN / "plan.json"]:
        if p1.is_file() and p1.suffix in TEXT and "put_aside" not in p1.parts:
            text = p1.read_text(errors="replace")
            files[str(p1.relative_to(RUN))] = text if p1.name == "plan.json" else clean(text, words)
    states = [dict(q, item=name) for name in p["items"] for q in ledger(name)["states"]]
    files["MANIFEST.json"] = json.dumps(dict(label=p["label"], physics_result=False, stage=p["stage"], made=now(), complete=not left, left=left, failed=failed, blocked=stuck, plan_sha256=sha256(RUN / "plan.json"),
                                             runner_sha256=sha256(__file__), states_left_on_the_server=states), indent=1) + "\n"
    leaks = [name for name, text in files.items() if not clean(name, words) == name or not clean(text, words) == text]
    if leaks:
        print("NAMES_OF_THIS_MACHINE_IN (계정이나 폴더 이름이 남아 묶지 않음): " + " ".join(leaks))
        return 1
    for name, text in files.items():                                                 # an account called like one of our own words would have spoiled a file
        try:
            json.loads(text) if name.endswith(".json") else None
        except ValueError:
            print(f"NOT_READABLE (읽을 수 없는 파일이라 묶지 않음): {name}")
            return 1
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(text.encode()).hexdigest()}  {name}\n" for name, text in sorted(files.items()))
    beside = Path(str(target) + ".tmp")
    with tarfile.open(beside, "w:gz") as tf:
        for name, text in sorted(files.items()):
            data, ti = text.encode(), tarfile.TarInfo(name)
            ti.size, ti.mode, ti.mtime = len(data), 0o644, int(time.time())
            tf.addfile(ti, io.BytesIO(data))
    os.replace(beside, target)
    print(f"PACKED {Path(target).name} · 파일 {len(files)} 개 · {Path(target).stat().st_size / 1e6:.1f} MB · sha256 {sha256(target)}" + (f" · 덜 끝남: {' '.join(left)}" if left else "") + (f" · 실패: {' '.join(failed)}" if failed else ""))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    argv, rest = (argv[:argv.index("--")], argv[argv.index("--") + 1:]) if "--" in argv else (argv, [])
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("job")
    q.add_argument("lane")
    q.add_argument("--retry", action="store_true")
    q = sub.add_parser("lanes")
    q.add_argument("--retry", action="store_true")
    sub.add_parser("status")
    q = sub.add_parser("pack")
    q.add_argument("target")
    q.add_argument("--partial", action="store_true")
    q = sub.add_parser("probe")
    q.add_argument("arch", choices=("cuda", "cpu"))
    q = sub.add_parser("problem")
    q.add_argument("script")
    q.add_argument("--clock", required=True)
    q.add_argument("--set", action="append", default=[], metavar="NAME=JSON")
    q = sub.add_parser("bed")
    q.add_argument("--clock", required=True)
    q.add_argument("--old-rule", action="store_true")
    q = sub.add_parser("springback")
    q.add_argument("--out", required=True)
    q.add_argument("--held", required=True)
    q.add_argument("--opened", nargs="+", required=True)
    q.add_argument("--bed", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "job":
        return job(a.lane, a.retry)
    if a.cmd == "lanes":
        if of_another_plan():
            print("  ⛔ " + of_another_plan(), file=sys.stderr)
            return 1
        print(" ".join(open_lanes(a.retry)))
        return 0
    if a.cmd == "status":
        status()
        return 0
    if a.cmd == "pack":
        return pack(a.target, a.partial)
    if a.cmd == "probe":
        return probe(a.arch)
    if a.cmd == "problem":
        return problem(a.script, a.clock, a.set, rest)
    if a.cmd == "bed":
        return bed(a.old_rule, a.clock, rest)
    return springback(a.out, a.held, a.opened, json.loads(a.bed))


if __name__ == "__main__":
    sys.exit(main())
