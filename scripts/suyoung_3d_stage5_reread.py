"""The opened beds of stage 5 (scripts/suyoung_3d_stage5_release_run.py) read without a card: contacts, coverage and the ways of ions and electrons, with the readers that lie beside this file.
DEVELOPMENT_DATA_ONLY, physics_result false.  Nothing is computed anew: no card, no step of the engine.

    python suyoung_3d_stage5_reread.py RELEASE_FOLDER HERE [--at-once N]             # what has been opened by now, then the end.  RELEASE_FOLDER is only read
    python suyoung_3d_stage5_reread.py RELEASE_FOLDER HERE [--at-once N] --stay      # the reading lane: stays as long as the cards open beds
    python suyoung_3d_stage5_reread.py --one STATE ANSWER                            # one state in a process of its own (the two above begin N of them at a time)

Why: the readers that went to the server on 31 December 2026 leave surface points that a grain has left behind where they are (suyoung_3d_contact_area.py, 'left behind').  In the beds of SE alone
these are half a per cent: contact areas come out wrong, and where many of them belong to one grain the reading stops ('NOT_READ'), although the bed has been opened to the end.  The runner then
takes such a run up again, twice in every lane and twice more in every new job, and each time the card waits for a reading that breaks down.
A run that was read     its surface points lie in RELEASE_FOLDER/out/marks: contacts and flow of every stop once more, everything else (stretch, porosity, loads) as it was read.
A run that was not      but has been opened to the end (its receipt says OK): the whole reading, by the function of the runner, from the states that are still there.
A state without an answer does not cost the others theirs: not_read says why.
Written: HERE/out/readings/RUN.json (what is there already is not read again), HERE/out/marks for the second kind, HERE/reread_return.tgz after every run.

The reading lane also takes the runs out of the hands of the cards, in the way the lanes have among themselves (out/claims): of a run that is open to the end it makes the next claim; the lane that
holds the run sees it within a minute, lets go and opens the next bed.  What was read goes to where the runner looks for it (out/marks, out/curves, out/readings, out/runs, out/claims), so no lane
takes the run up again.  A run that is still being opened is left alone, the code of the runs is not touched, and THE STATES STAY: nothing is removed there.

There is no exclamation mark in this file.
"""
import argparse
import getpass
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tarfile
import time

MINE = Path(__file__).resolve().parent
CONTACTS = ("contacts", "area_um2", "surface_um2", "coverage", "normals", "centres", "deep_points", "left_behind", "left_behind_touching")
LANES = "se5r_1,se5r_2,se5r_3"                                                           # names of the jobs that open beds (make_suyoung_3d_stage5_release_block.py)


class Cut(Exception):
    """The job is asked to end."""


def on_the_way(folder):
    """The readers of this folder first, then the code that the runs were made with."""
    for q in (Path(folder) / "code/scripts", MINE):
        sys.path.insert(0, str(q))
    import suyoung_3d_contact_area as A
    import suyoung_3d_transport as T
    import suyoung_3d_stage5_release_run as rn
    if not {Path(q.__file__).resolve().parent for q in (A, T)} == {MINE}:
        raise SystemExit("OTHER_READERS: not those beside this file")
    return A, T, rn, rn.s3


# --- one state ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def state_of_contacts(A, given):
    """What the runner keeps of one state, and how many points had been left behind."""
    q = A.read(**given)
    return dict({k: q[k] for k in CONTACTS}, floor_um=given["floor_um"], lid_um=given["lid_um"])


def flow_of(T, voxels, given):
    out = {}
    for kind, voxel in voxels.items():
        try:
            r = T.read(**given, voxel=voxel / given["cell_um"], axes="xyz", carriers=(kind,))["carriers"][kind]
        except ValueError as why:
            out[kind] = dict(not_read=dict(all=str(why)))
            continue
        if r["answers"]:
            out[kind] = dict({k: r["answers"][0][k] for k in ("f_z_inside", "f_z", "f_z_inner", "f_x", "f_y")}, part=r["part"], part_inside=r["part_inside"], connected=r["connected"], **{k: r["answers"][0][k] for k in ("not_read",) if k in r["answers"][0]})
    return out


def one(state, answer):
    """Contacts and flow of one state, each with its answer or with the reason why there is none."""
    import numpy as np
    import suyoung_3d_contact_area as A
    import suyoung_3d_transport as T
    with np.load(state, allow_pickle=False) as v:
        given = {k: v[k] if v[k].ndim else float(v[k]) for k in v.files}
    try:
        contacts = state_of_contacts(A, given)
    except ValueError as why:
        contacts = dict(not_read=str(why), floor_um=given["floor_um"], lid_um=given["lid_um"])
    beside = Path(f"{answer}.tmp")
    beside.write_text(json.dumps(dict(contacts=contacts, flow=flow_of(T, json.loads((Path(state).parent / "voxels.json").read_text()), given))))
    os.replace(beside, answer)
    return 0


def answers(files, at_once, look):
    """{name: what one() says} of the files, so many processes at a time; look() is asked again and again meanwhile."""
    todo, going, out = dict(files), {}, {}
    try:
        while todo or going:
            while todo and len(going) < at_once:
                name = next(iter(todo))
                f = Path(todo.pop(name))
                with open(f.with_suffix(".txt"), "wb") as said:
                    going[name] = (f, subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), "--one", str(f), str(f.with_suffix(".json"))], stdout=said, stderr=subprocess.STDOUT))
            for name in [n for n, (_, child) in going.items() if child.poll() is not None]:
                f, child = going.pop(name)
                last = (f.with_suffix(".txt").read_text(errors="replace").strip().splitlines() or [f"exit code {child.returncode}"])[-1][:300]
                out[name] = json.loads(f.with_suffix(".json").read_text()) if child.returncode == 0 else dict(contacts=dict(not_read=last), flow={k: dict(not_read=dict(all=last)) for k in json.loads((f.parent / "voxels.json").read_text())})
            look()
            time.sleep(0.2)
    finally:
        for _, child in going.values():
            child.kill()
            child.wait()
    return out


# --- one run -----------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Reader:
    def __init__(self, folder, here, at_once=1, stay=False, way=on_the_way):
        self.folder, self.here, self.at_once, self.stay = Path(folder).resolve(), Path(here).resolve(), at_once, stay
        self.A, self.T, self.rn, self.s3 = way(self.folder)
        self.rn.take_over(self.folder)
        if self.s3.of_another_plan():
            raise SystemExit("OTHER_PLAN: out/ holds results of another plan")
        self.p, self.out, self.mine, self.failed, self.looked = self.s3.plan(), self.s3.OUT, {}, {}, 0.0
        self.tool = {f"{q}.py": hashlib.sha256((MINE / f"{q}.py").read_bytes()).hexdigest() for q in ("suyoung_3d_contact_area", "suyoung_3d_transport")}
        self.runs = self.p["walk"]["runs"]
        self.every = min(20.0, self.p["pace"]["poll_s"])

    def target(self, run):
        return self.here / "out/readings" / f"{run}.json"

    def is_open(self, run):
        return (self.s3.receipt_of(self.s3.ledger(run)["engine_name"]) or {}).get("status") == "OK"

    def has_reading(self, run):
        return self.s3.ledger(run)["status"] == "DONE" and self.s3.reading_of(run) is not None

    def look(self, now=False):
        """The reading lane: a sign of life of its claims, and a claim on every run that is open to the end and has no reading (it may lie here already, from a reading without the claims)."""
        if not self.stay or not (now or time.monotonic() - self.looked >= self.every):
            return
        self.looked = time.monotonic()
        for d in self.mine.values():
            (d / "beat").touch()
        for spec in self.runs:
            run = spec["run"]
            if run in self.mine or self.has_reading(run) or not self.is_open(run):
                continue
            k = self.s3.newest(run)[0] + 1
            d = self.s3.take(run, k, "reader")
            if d is not None:
                self.mine[run] = d
                self.mark(run, "RUNNING")
                print(f"[{self.s3.now()}] {run}: taken over for its reading (claim {k})", flush=True)

    def mark(self, run, status, why=""):
        """The ledger of a run in our hands.  The lane that held it may have written its own last word over ours in the meantime: our line is looked for, and made where there is none."""
        rec, k = self.s3.ledger(run), int(self.mine[run].name.rsplit(".", 1)[1])
        if not any(q["claim"] == k for q in rec["attempts"]):
            rec["attempts"].append(dict(claim=k, job=os.environ.get("SLURM_JOB_ID"), started=self.s3.now(), log="read without a card", engine_name=rec["engine_name"]))
        next(q for q in rec["attempts"] if q["claim"] == k).update({} if status == "RUNNING" else dict(ended=self.s3.now(), status=status, why=why))
        rec.update(status=status, why=why)
        self.s3.note(rec)

    def ask(self, asks, files):
        """All states of a run.  While the processes work the lane looks after its claims, and for that the runner must find its own folder."""
        (asks / "voxels.json").write_text(json.dumps(self.p["flow"]["voxel_um"]))
        before, self.s3.OUT = self.s3.OUT, self.out
        try:
            return answers(files, self.at_once, self.look)
        finally:
            self.s3.OUT = before

    def from_the_states(self, spec, rec, bed, old):
        """The reading of the runner, written here; contacts and flow of a state come from one process."""
        import numpy as np
        rn, s3 = self.rn, self.s3
        with np.load(old["state"], allow_pickle=False) as st:
            start = dict(x=st["x"], mx=st["mx"], z_lid=float(st["host"][0]))
        was = s3.OUT, rn.contacts_of, rn.flows
        rn.contacts_of = lambda bed, mx, z_lid, file: np.savez(file, **self.A.balls_of(bed, mx, z_lid)[1]) or {}
        rn.flows = lambda p, files: self.ask(next(iter(files.values())).parent, files)
        s3.OUT = self.here / "out"                                                       # marks and passing files go here; frames and states are found by their own folder (BEDS)
        try:
            got = rn.reading(rn.tools()[1], self.p, spec, rec["engine_name"], bed, start)
        finally:
            s3.OUT, rn.contacts_of, rn.flows = was
        for q in [got["start"], *got["stops"]]:
            said = q.pop("flow")
            q.update(said["contacts"], flow=said["flow"])
        return dict(got, plan_sha256=s3.sha256(self.folder / "plan.json"))

    def from_the_marks(self, got, rec, bed):
        import numpy as np
        asks, files = self.here / "out/flow" / rec["engine_name"], {}
        shutil.rmtree(asks, ignore_errors=True)
        asks.mkdir(parents=True)
        for i, q in enumerate([got["start"], *got["stops"]]):
            what = "start" if i == 0 else "end_unload" if q["stop"] == self.rn.FREE else f"end_stop_{q['stop']:g}MPa"
            with np.load(self.out / "marks" / f"{rec['engine_name']}.{what}.npz", allow_pickle=False) as v:
                files[i] = asks / f"{i}.npz"
                np.savez(files[i], **self.A.balls_of(bed, v["mx"], float(v["z_lid"]))[1])
        said = self.ask(asks, files)
        for i, q in enumerate([got["start"], *got["stops"]]):
            for k in CONTACTS:                                                           # where there is no answer now, the old one must not stand
                q.pop(k, None)
            q.update(said[i]["contacts"], flow=said[i]["flow"])
        shutil.rmtree(asks, ignore_errors=True)
        return got

    def read(self, spec):
        """One run to its file here.  True: read."""
        run, s3, t = spec["run"], self.s3, time.time()
        rec = s3.ledger(run)
        try:
            old = self.rn.source(self.p, spec, whole=False)
            bed = self.rn.of_the_state(s3.engine(), self.rn.poured(s3.engine(), old), old)
            try:
                got = self.from_the_marks(s3.reading_of(run), rec, bed) if self.has_reading(run) else self.from_the_states(spec, rec, bed, old)
            except (OSError, StopIteration):
                if not self.has_reading(run):
                    raise
                got = self.from_the_marks(s3.reading_of(run), rec, bed)                  # a card was quicker: it has read the run and put its states away
        except Cut:
            raise
        except (Exception, SystemExit) as why:
            self.failed[run] = f"{type(why).__name__}: {why}"
            print(f"{run}: ⛔ 읽지 못함 — {self.failed[run]}", flush=True)
            return False
        got.update(read_again=s3.now(), readers=self.tool)
        for q in [got["start"], *got["stops"]]:
            no = dict(contacts=q["not_read"]) if "not_read" in q else {}
            for what, why in {**no, **{f"{kind} · {axis}": why for kind, f in q["flow"].items() for axis, why in f.get("not_read", {}).items()}}.items():
                print(f"{run}: ⛔ {q.get('stop', 'start')} · {what}: {why}", flush=True)
        s3.write(self.target(run), got)
        a, b, show = got["start"], got["stops"][-1], lambda v: "—" if v is None else f"{v:.1f}"
        area = lambda q: show(q.get("area_um2", {}).get("SE-SE"))
        print(f"{run}: 두고 간 겉면 점 {a.get('left_behind', '—')} → {b.get('left_behind', '—')} · 안쪽 늘어남 {b['stretch_pct']['inside']:.2f} % · 전해질끼리 닿은 넓이 {area(a)} → {area(b)} um2 · {time.time() - t:.0f} s", flush=True)
        return True

    # --- the reading lane ------------------------------------------------------------------------------------------------------------------------------------------------------

    def give(self, run):
        """What was read goes to where the runner looks for it, in the order in which the runner writes it: the reading, the ledger, the end of the claim.  The states stay."""
        s3 = self.s3
        if not self.has_reading(run):
            name = s3.ledger(run)["engine_name"]
            (self.out / "marks").mkdir(parents=True, exist_ok=True)
            for f in sorted((self.here / "out/marks").glob(f"{name}.*.npz")):
                beside = self.out / "marks" / f"{f.name}.{os.getpid()}.tmp"
                shutil.copyfile(f, beside)
                os.replace(beside, self.out / "marks" / f.name)
            s3.write(self.out / "curves" / f"{name}.csv", s3.curve_text(s3.frames_of(name)))
            s3.write(self.out / "readings" / f"{run}.json", s3.read(self.target(run)))
        self.end(run, "DONE")

    def end(self, run, status, why=""):
        if not self.has_reading(run):                                                 # a card was quicker: its own word stands
            self.mark(run, status, why)
        self.s3.write(self.mine.pop(run) / "end.json", dict(status=status, time=self.s3.now(), job=os.environ.get("SLURM_JOB_ID")))

    def cards_work(self):
        """Is there a job that opens beds, or a lane that holds a run?  No word from the queue counts as yes."""
        try:
            r = subprocess.run(["squeue", "-h", "-u", getpass.getuser(), "-n", LANES, "-o", "%i"], capture_output=True, text=True, timeout=60)
            if r.returncode or r.stdout.split():
                return True
        except subprocess.SubprocessError:
            return True
        except OSError:                                                                  # a machine without a queue
            pass
        return any(self.s3.stands(self.p, q["run"], None)[1] == "RUNNING" for q in self.runs if q["run"] not in self.mine)

    def pack(self):
        """Everything that was read so far in one file; names of this machine are taken out as the runner does it."""
        words, target = self.s3.machine_names(), self.here / "reread_return.tgz"
        with tarfile.open(f"{target}.tmp", "w:gz") as tf:
            for f in [*sorted((self.here / "out/readings").glob("*.json")), *sorted(self.here.glob("reader*.txt"))]:
                data = self.s3.clean(f.read_text(errors="replace"), words).encode()
                q = tarfile.TarInfo(str(f.relative_to(self.here)))
                q.size, q.mode, q.mtime = len(data), 0o644, int(time.time())
                tf.addfile(q, io.BytesIO(data))
        os.replace(f"{target}.tmp", target)

    def work(self):
        """Reads what can be read: first what the runner has no reading of."""
        while True:
            self.look(now=True)
            for run in [q for q in self.mine if self.target(q).is_file()]:
                self.give(run)
            left = [q for q in self.runs if not self.target(q["run"]).is_file() and q["run"] not in self.failed]
            ready = [q for q in left if (q["run"] in self.mine if self.stay else self.is_open(q["run"])) and not self.has_reading(q["run"])] + [q for q in left if self.has_reading(q["run"])]
            if ready:
                self.read(ready[0])
                self.pack()
                continue
            if not (self.stay and left and self.cards_work()):
                for q in left:
                    print(f"{q['run']}: 아직 다 놓지 않음 ({self.s3.ledger(q['run'])['status']})", flush=True)
                break
            time.sleep(self.every)
        for run in list(self.mine):                                                      # kept to the end: a card would only break down on them again
            self.end(run, "CRASHED", self.failed.get(run, "the reading lane has ended"))
        self.pack()
        done = sum(self.target(q["run"]).is_file() for q in self.runs)
        print(f"READ {done} of {len(self.runs)} · out/readings" + (" · 끝" if done == len(self.runs) else ""), flush=True)
        return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("release", type=Path)
    ap.add_argument("here", type=Path)
    ap.add_argument("--at-once", type=int, default=1)
    ap.add_argument("--stay", action="store_true")
    a = ap.parse_args(argv)

    def on_signal(number, _):
        raise Cut(f"signal {number}")
    reader = Reader(a.release, a.here, a.at_once, a.stay)
    for q in (signal.SIGTERM, signal.SIGINT):
        signal.signal(q, on_signal)
    try:
        return reader.work()
    except Cut as why:
        reader.s3.OUT = reader.out
        for run in list(reader.mine):
            reader.end(run, "CUT", "")
        print(f"CUT: {why}", flush=True)
        return 1


if __name__ == "__main__":
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    sys.exit(one(*sys.argv[2:4]) if len(sys.argv) == 4 and sys.argv[1] == "--one" else main())
