"""Stage 5 of the Suyoung 3D engine, the shear: beds of AM and SE between thin plates are pressed to 100 MPa, held, pressed on to 300 MPa and held again; in some of them the lid goes sideways during
one of the two holds.  Does a bed that was sheared once at 100 MPa differ from the same bed that was not?
DEVELOPMENT_DATA_ONLY, physics_result false.

What is asked and how the answer is read: docs/reviews/suyoung_3d_stage5_shear_20261230/registration_draft.md.  The tool: scripts/suyoung_3d_shear_dev.py (S below); whether a run may be read:
scripts/suyoung_3d_shear_read.py (rd below).
The jobs, the shared folder, cuts, dead machines, the door and the tar file are those of stage 3 (scripts/suyoung_3d_stage3_run.py, sealed on 2026-12-24): this file is a guest there, as that of
the release (scripts/suyoung_3d_stage5_release_run.py).  What differs stands here and takes the place of the function of the same name (take_over).  On the cluster everything lies under
code/scripts, from the public repository; the block writes a short s3_run.py into the run folder that hands over to main() here.

  lane NAME, over, status, pack, probe, press RUN      as in stage 3

What is different:
  walk        a fixed list of runs, no search; a run that breaks down is not done again.  Two of the four arms are branches: they go on from the state that the arm without shear (rough) leaves at the
              end of its first load (low) or of its second one (high).  A branch may start as soon as that state is there, also while the other run still goes on; until then it waits, and a lane that
              finds nothing else to do waits with it.  If the rough run breaks down, its branches are not started any more: what they are laid beside is gone
  source      a branch looks at every byte of the state it begins with, and whether it is that of the right run at the right moment.  Nothing may differ from it but the shear of its own stage
  press       presses, holds and shears by the program of the plan, in the packing of stage 4 (its make_bed) with other grains of AM.  On the way from 100 to 300 MPa the surface points are kept
              once more, at 200 MPa: the registration lays that moment beside the two ends, and the tool leaves no state there
  reading     of the end of both holds and of the moment between them: height, porosity of the inner half, share of AM in the load, contacts (suyoung_3d_contact_area.py), how well ions and electrons
              get through (suyoung_3d_transport.py, each moment in a process of its own).  All from the surface points in out/marks, which stay, and from the frames
  conditions  of the registration, 0 to 6.  Two of them lay the loads of a run beside those of its twin, the rough run of the same packing and friction: as long as that one has not been read they
              stand as open, and status and pack look at them again.  A run that misses a condition has been read all the same: it is marked, and the judge leaves it out
  states      that at the end of the last stage stays for good, of every run: a later stage opens these beds.  Those at the end of the two loads of a rough run stay until no branch asks for them
  screen      says of each run whether it is done, which conditions it misses and how long it may take.  No value of any bed, and nothing about the difference of two of them: that is for the judge
  door        behind the door of stage 3: the tool has never pressed a bed on a card.  Before the first one it has to give there the answers that are known (on_card.py of its folder, the lines of its
              tests); once for a run folder and a plan.  A wrong number: nothing is pressed
  pack        the tar file of stage 3 with the frames of both holds in it; states, surface points and full frames stay on the cluster (1 GB and more)

There is no exclamation mark in this file.
"""
import contextlib
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import time
import zipfile

import suyoung_3d_shear_read as rd
import suyoung_3d_stage3_run as s3
import suyoung_3d_stage4_run as s4
import suyoung_3d_stage5_release_run as r5

ENDINGS = dict(READ="다 돌았음", HOLD="보류")
ARMS = dict(rough="③ 거친 판 · 밀지 않음", low="② 100 MPa 에서 전단 1", high="④ 300 MPa 에서 전단 0.1", smooth="① 미끄러운 판")
OTHER = dict(mu00="전해질끼리 마찰 0", am025="활물질이 낀 마찰 0.25")
PIECES = (("A", "load"), ("A", "hold"), ("B", "load"), ("B", "hold"))                        # the way of every run, in the order of plan.time.steps
ENDS = ("load_A", "stage_A", "load_B", "stage_B")                                            # the state that the tool leaves at the end of each
FROM = dict(A=1, B=3)                                                                        # a branch from the end of load A begins with piece 1, one from the end of load B with piece 3
ROUND = "⓪①②③④⑤⑥"                                                                          # conditions as the registration numbers them
AROUND = 500                                                                                 # steps before and after the moment on the way whose frames give its loads
CURVE = ("steps", "stage", "phase", "lid_height_um", "p_lid_gpa", "p_lid_max_gpa", "p_floor_gpa", "p_inside_gpa", "porosity", "solid_fraction", "am_share_inside", "lid_v", "e_kinetic", "unsolved",
         "surface_points_lost", "recolourings", "pairs_without_surface_points")


def named(run):
    """s202_low_mu00 -> 충전 202 · ② 100 MPa 에서 전단 1 · 전해질끼리 마찰 0."""
    pack, arm, *more = run.split("_")
    return " · ".join([f"충전 {pack[1:]}", ARMS.get(arm, arm), *(OTHER.get(q, q) for q in more)])


def branches(p, run, load=None):
    """The runs that begin with a state of this one (load: with that at the end of this load)."""
    return [q["run"] for q in p["walk"]["runs"] if q["from"] and q["from"][0] == run and load in (None, q["from"][1])]


# --- which runs may start -----------------------------------------------------------------------------------------------------------------------------------------------

def walk(p, seen):
    """What may start now, or how it ends.  seen: {run: {porosity_pct}} of the runs that were read, {run: {failed: times}} of those that broke down, {run: {left: [A, B]}} of those whose state at
    the end of load A, of load B is there.  wait: branches whose state is still to come; lost: branches that will never start.  The other keys are those stage 3 asks for."""
    runs, of = p["walk"]["runs"], lambda run: seen.get(run, {})
    read = [q["run"] for q in runs if r5.is_read(of(q["run"]))]
    broke = [q["run"] for q in runs if q["run"] not in read and of(q["run"]).get("failed", 0) >= p["walk"]["tries"]]
    free, wait, lost = [], [], []
    for q in runs:
        if q["run"] in read + broke:
            continue
        first, load = q["from"] or (None, None)
        there = first is None or load in of(first).get("left", ())
        if first in broke or (first in read and not there):
            lost.append(q["run"])
        else:
            (free if there else wait).append(dict(q))
    why = ["스스로 멈춘 런: " + " / ".join(map(named, broke))] if broke else []
    why += ["갈라져 나올 침대가 없어 돌리지 않은 런: " + " / ".join(map(named, lost))] if lost else []
    return dict(ending=None if free or wait else "HOLD" if broke or lost else "READ", why=why, runs=free, wait=[q["run"] for q in wait], lost=lost, last=not wait,
                value_gpa=None, confirm=None, checks=[], arms={})


def state_after(run, what):
    """The state that a run has left at the end of a load or a stage (ENDS), None: it is not there.  The engine writes it under another name and renames it: a file with this name is whole."""
    name = s3.ledger(run)["engine_name"]
    found = [(int(m.group(1)), f) for f in s3.files_of(name) for m in [re.fullmatch(re.escape(name) + rf"\.part(\d+)\.state_end_{what}\.npz", f.name)] if m]
    return max(found)[1] if found else None


SEEN = s3.seen_so_far


def seen_so_far():
    """What the walk asks for: as in stage 3, and which states for branches there are."""
    out = SEEN()
    for first, load in {tuple(q["from"]) for q in s3.plan()["walk"]["runs"] if q["from"]}:
        if state_after(first, f"load_{load}") is not None:
            out.setdefault(first, dict(failed=0)).setdefault("left", []).append(load)
    return out


PICK = s3.pick


def pick(p, lane, crashed):
    """That of stage 3, after a look at the states that nobody asks for any more."""
    give_back(p)
    return PICK(p, lane, crashed)


# --- what a branch begins with ------------------------------------------------------------------------------------------------------------------------------------------

def source(p, spec):
    """The state that a branch begins with: dict(run, load, file, bytes, sha256, step, part).  Refuses, with the reason, one that is not there, not whole, or not that of this run at the end of
    this load."""
    import numpy as np
    first, load = spec["from"]
    f, rec = state_after(first, f"load_{load}"), s3.ledger(first)
    if f is None:
        raise SystemExit(f"SOURCE_MISSING: {first}: its state at the end of load {load} is not there")
    try:
        with zipfile.ZipFile(f) as z:
            torn = z.testzip()                                                               # every byte against the checksums of the file
        with np.load(f, allow_pickle=False) as st:
            at, past = (json.loads(str(st[k])) for k in ("schedule", "history"))
            whole, step = bool(st["whole"]), int(st["host"][1])
    except (OSError, ValueError, KeyError, EOFError, RuntimeError, zipfile.BadZipFile) as why:
        raise SystemExit(f"SOURCE_NOT_WHOLE: {f.name}: {type(why).__name__}: {why}") from why
    if torn or not whole:
        raise SystemExit(f"SOURCE_NOT_WHOLE: {f.name}: {torn or 'written after a failed step'}")
    known = {q["id"] for q in (s3.receipt_of(rec["engine_name"]) or {}).get("parts", [])}
    if not (past[-1]["run"] == rec["engine_name"] and past[-1]["id"] in known):
        raise SystemExit(f"SOURCE_OF_ANOTHER_RUN: {f.name} was written by {past[-1]['run']}, part {past[-1]['id']}")
    if not (len(at["stages"]) == "AB".index(load) and at["phase"] == "hold" and at["hold"] == 0):
        raise SystemExit(f"SOURCE_OF_ANOTHER_MOMENT: {f.name}: {len(at['stages'])} stages are over, phase {at['phase']}, {at['hold']} steps of it done")
    return dict(run=first, load=load, file=f.name, bytes=f.stat().st_size, sha256=s3.sha256(f), step=step, part=past[-1]["id"])


# --- one run, in a process of its own ------------------------------------------------------------------------------------------------------------------------------------------------

def tools():
    """The engine and the tool; and the two readers, which want SciPy: better no run than one that cannot be read after ten hours."""
    eng = s3.engine()
    import suyoung_3d_contact_area, suyoung_3d_transport  # noqa: E401, F401
    import suyoung_3d_shear_dev as S
    if not S.E is eng:
        raise SystemExit("TWO_ENGINES: the tool has loaded another engine")
    return eng, S


def way(p):
    return f"way_{1e3 * p['on_the_way_gpa']:g}MPa"


def moments(p, spec):
    """{key in the reading: name of the file in out/marks} of what a run is read at.  One that branches off at the end of load B has come through the others as the run that it left."""
    return dict(**({} if spec["from"] and spec["from"][1] == "B" else dict(A="end_stage_A", way=way(p))), B="end_stage_B")


def between_plates(plated, x, mx, z_lid):
    """The bed between the inner faces of its plates: height (um), porosity (per cent) of the inner half, from 1/4 to 3/4 of that height, and of the whole.  The grains alone; every point counts with
    the volume that it had before the pressing, as in stages 3 and 4."""
    import numpy as np
    import suyoung_3d_contact_area as area
    um, grain = plated.lx_um, np.asarray(plated.body_curvature)[plated.body] > 0.0
    given = area.balls_of(plated, mx, z_lid)[1]
    high, z = given["lid_um"] - given["floor_um"], (x[grain, 2].astype(float) - plated.z_floor) * um - given["floor_um"]
    q = s3.porosities(z, plated.body_pvol[plated.body[grain]] * um ** 3, high, um, 0.25 * high)
    return {k: q[k] for k in ("height_um", "inner_pct", "whole_pct", "beyond_floor_pct", "beyond_lid_pct")}


def keep_points(p, plated, target, x, mx, z_lid, step):
    """The surface points of one moment (single precision) for out/marks, with what only the points inside can tell.  Whole or not at all."""
    import numpy as np
    target.parent.mkdir(parents=True, exist_ok=True)
    beside = target.with_name(f"{target.name}.{os.getpid()}.tmp")
    with open(beside, "wb") as fh:
        np.savez(fh, mx=mx.astype(np.float32), z_lid=float(z_lid), step=int(step), told=json.dumps(between_plates(plated, x, mx, z_lid)), label=p["label"])
    os.replace(beside, target)


def keep_on_the_way(S, p, name):
    """Puts a look around the frames of the tool: between the two holds the surface points are kept in the first frame in which the inside of the bed carries so much (on_the_way_gpa).  When that
    fails the run goes on: the reading says that this moment is missing."""
    frame0, stand, target = S.ShearEngine.frame, dict(below=False, over=False), s3.OUT / "marks" / f"{name}.{way(p)}.npz"

    def frame(self):
        out = frame0(self)
        if self.stage == "B" and not self.upright and not stand["over"]:                     # upright: in the holds
            if self.p_inside < p["on_the_way_gpa"]:
                stand["below"] = True
            else:                                                                            # a start that sets out from beyond leaves what an earlier one has kept
                stand["over"] = True
                if stand["below"] or not target.is_file():
                    try:
                        keep_points(p, self.bed, target, self.x.to_numpy(), self.mx.to_numpy(), self.z_lid, self.steps)
                    except Exception as why:
                        print(f"NOT_KEPT: the surface points on the way: {type(why).__name__}: {why}", flush=True)
        return out
    S.ShearEngine.frame = frame


def start(eng, S, p, rec, bed, before):
    """One start of the engine: from the beginning, from the state of another run (a branch), or from the last state of its own.  Returns the exit code; 0: pressed and held to the end."""
    import numpy as np
    spec, name, asked, born, more = rec["spec"], rec["engine_name"], rec["room"], None, {}
    state = s3.BEDS / before["go_on_from"] if before.get("go_on_from") else None
    if state is None or not state.name.startswith(f"{name}.part") or not state.is_file():         # the first state that the receipt of a branch names is that of the other run
        s3.put_aside(name)
        state = None
        if spec["from"]:
            born = source(p, spec)
            state = s3.BEDS / born["file"]
            s3.write(s3.OUT / "sources" / f"{spec['run']}.json", born)
    colours, rooms = asked.get("colours"), [asked] + ([s3.ledger(spec["from"][0])["room"]] if spec["from"] else [])
    lists = max(p["list_fraction"], *(q.get("list_fraction", 0.0) for q in rooms))           # a branch sets out with what the other run has asked for
    if state is not None:
        with np.load(state, allow_pickle=False) as st:
            had = [int(n) for n in st["n_colours"]]
        colours = [max(a, b) for a, b in zip(had, colours or had)]
        more = dict(resume=str(state), may_change=())
    if born:
        more.update(may_change=(f"side.{born['load'].lower()}_shear",),
                    allow_change=f"{spec['run']} leaves {born['run']} at the end of load {born['load']}: the shear of stage {born['load']} and nothing else")
    print(f"room: colours {colours or 'of the tool'}, lists {lists:g}")
    print(s3.ENGINE_STARTS, flush=True)
    eng.start(p["arch"], p["threads"], p["pool_gb"])
    options = dict(p["engine"], list_fraction=lists, **({} if colours is None else dict(n_colours=tuple(colours))))
    try:
        got = S.run_bed(bed, s3.BEDS, name=name, side=S.PathProgram(a_shear=spec["a_shear"], b_shear=spec["b_shear"], **p["path"]), mu_plate=spec["mu_plate"], **p["plates"], **p["lid"],
                        stop_after="hold", state_every_steps=p["state_every_steps"], engine_options=options, **more)
    except eng.EngineStop as stop:                                                           # before the first step: refused, or too little room for the bed as it is
        print(stop)
        return 5 if str(stop).startswith("STAGE_TOO_SHORT") else stop.exit_code              # the bed stands too high for its shear: no other start will change that
    q = got["parts"][-1]
    s3.write(s3.OUT / "clock" / f"{spec['run']}.{len(rec['attempts'])}.json", dict(memory_used_mib=s3.memory_used(p["arch"]), steps=q["last_step"] - q["first_step"] + 1,
                                                                                  s_per_step=q.get("s_per_step"), colours=q["n_colours"], list_fraction=lists))
    if got["exit_code"]:
        print(got["status"])
    return got["exit_code"]


def press(run):
    """Presses the bed of a run (or goes on with it, or leaves another run) and reads it.  Exit codes: 0 read; 2, 3, 4, 5, 128 + n of the engine."""
    import numpy as np
    if s3.of_another_plan():                                                                 # a newer block was pasted while the job ran
        print(s3.of_another_plan())
        return 2
    p, rec = s3.plan(), s3.ledger(run)
    spec, name = rec["spec"], rec["engine_name"]
    before = s3.receipt_of(name) or {}
    if before.get("status") == "OK" and s3.reading_of(run) is not None:                      # it was cut down after the last word of its reading
        return 0
    eng, S = tools()
    s3.arithmetic(eng)
    s3.count_lost(eng, p["lost_share"])
    keep_on_the_way(S, p, name)
    bed = s4.make_bed(eng, p, spec)
    if not before.get("status") == "OK":
        code = start(eng, S, p, rec, bed, before)
        if code:
            return code
    signal.signal(signal.SIGTERM, signal.SIG_IGN)                                            # what is left takes some minutes
    plated = S.with_plates(bed, p["plates"]["plate_cells"], spec["mu_plate"])
    mine = plated.fingerprint(materials=False)
    for what in ("stage_A", "stage_B"):
        f = state_after(run, what)
        if f is not None:
            with np.load(f, allow_pickle=False) as st:
                if not str(st["bed"]) == mine:
                    raise SystemExit(f"STATE_OF_ANOTHER_BED: {f.name}")
                keep_points(p, plated, s3.OUT / "marks" / f"{name}.end_{what}.npz", st["x"], st["mx"], st["host"][0], st["host"][1])
    s3.write(s3.OUT / "readings" / f"{run}.json", reading(p, spec, name, plated))
    return 0


# --- what is read ------------------------------------------------------------------------------------------------------------------------------------------------------------------

def plain(q):
    """For the disk: what is no number becomes null."""
    if isinstance(q, dict):
        return {k: plain(v) for k, v in q.items()}
    return [plain(v) for v in q] if isinstance(q, (list, tuple)) else None if isinstance(q, float) and not math.isfinite(q) else q


def contacts_of(p, plated, mx, z_lid, name, what, file):
    """What suyoung_3d_contact_area says of one moment (directions: normals and centres are 3 x 3, zz is [2][2], the lean towards the way of the lid xz is [0][2]).  file: what this reader and the next
    one ask for goes there.  The area of every pair of grains stands in out/pairs."""
    import numpy as np
    import suyoung_3d_contact_area as area
    _, given = area.balls_of(plated, mx, z_lid)
    np.savez(file, **given)
    bands = {f"{1e3 * b:g} nm": b / given["cell_um"] for b in p["bands_um"]}                 # surfaces nearer than this look closed in a picture of that sharpness
    q = area.read(**given, also=tuple(bands.values()))
    ams = [g for g in q["grains"] if g["kind"] == "AM"]
    rows = [f"{v['a']},{v['b']},{v['kind']},{v['area_um2']:.6g}," + ",".join(f"{c:.5g}" for c in v["line_um"]) for v in q["pairs"]]
    s3.write(s3.OUT / "pairs" / f"{name}.{what}.csv", "\n".join(["a,b,kind,area_um2,x_um,y_um,z_um", *rows]) + "\n")
    return dict({k: q[k] for k in ("contacts", "area_um2", "surface_um2", "coverage", "normals", "centres", "deep_points", "left_behind", "left_behind_touching")},
                area_nearer_than_um2={k: q["area_at_um2"][f"{v:g}"] for k, v in bands.items()}, am_free_um2=sum(area.free(g) for g in ams),
                am_at_both_plates=sum(g["touches_floor_um2"] > 0.0 and g["touches_lid_um2"] > 0.0 for g in ams), floor_um=given["floor_um"], lid_um=given["lid_um"])


def flow(p, file, target):
    """How well ions (SE) and electrons (AM) get through one moment, from what contacts_of has left in the file: along x (the way of the lid), y and z, their mean, and z in the inner half.  Runs in
    a process of its own, without a card."""
    import numpy as np
    import suyoung_3d_transport as T
    with np.load(file, allow_pickle=False) as q:
        given = {k: q[k] if q[k].ndim else float(q[k]) for k in q.files}
    out = {}
    for kind, voxel in p["flow"]["voxel_um"].items():
        r = T.read(**given, voxel=voxel / given["cell_um"], axes="xyz", carriers=(kind,))["carriers"][kind]
        if r["answers"]:
            a = r["answers"][0]
            three = [a[f"f_{k}"] for k in "xyz"]
            out[kind] = dict({k: a[k] for k in ("f_x", "f_y", "f_z", "f_z_inside", "f_z_inner")}, f_mean=None if None in three else sum(three) / 3.0,
                             part=r["part"], part_inside=r["part_inside"], connected=r["connected"], **{k: a[k] for k in ("not_read",) if k in a})
    s3.write(Path(target), out)
    return 0


def rows_of(run):
    """(receipt, schedule of its last part, its frames in short) by suyoung_3d_shear_read.py.  A branch is often read while the run that it left still goes on: when a line of that one's frames was just
    being written, asked once more."""
    for left in (4, 3, 2, 1, 0):
        try:
            return rd.run_of(s3.BEDS / f"{s3.ledger(run)['engine_name']}.json")
        except ValueError:
            if not left:
                raise
            time.sleep(0.5)


def sideways(frames, rows, stage):
    """While the lid goes sideways in a stage: its sideways force and that of the floor over its load, the parts of both loads at the limit of friction, and how fast eight layers of the bed go along,
    floor to lid (1: as the lid).  None: it does not in this stage."""
    on = {q["steps"]: w for q, w in rd.moved(rows, stage)}
    there = [(q, on[q["steps"]]) for q in frames if q["steps"] in on]
    if not there:
        return None
    mean = lambda f: rd.mean([(f(q), w) for q, w in there if f(q) is not None])
    load, speed = mean(lambda q: q["p_lid_gpa"]) or math.nan, max(math.hypot(*q["side_v"]) for q, _ in there) or math.nan
    layers = [mean(lambda q: q["layers_vx"][k]) / speed for k in range(len(there[0][0]["layers_vx"]))]
    return plain(dict(frames=len(there), lid_over_load=mean(lambda q: q["shear_lid_gpa"][0]) / load, floor_over_load=mean(lambda q: q["shear_floor_gpa"][0]) / load,
                      at_limit_lid=mean(lambda q: q["at_limit_lid"]), at_limit_floor=mean(lambda q: q["at_limit_floor"]), layers_over_lid=layers))


def moment(p, plated, frames, name, key, what, ask):
    """What is read of one moment: from its surface points in out/marks, and from the frames in which the lid stood still before it (key A, B) or from those around it (way)."""
    import numpy as np
    kept = s3.OUT / "marks" / f"{name}.{what}.npz"
    if key == "way" and not kept.is_file():
        return dict(not_read="the surface points of this moment were not kept (the log of the run says why)")
    with np.load(kept, allow_pickle=False) as q:
        mx, z_lid, step, told = q["mx"], float(q["z_lid"]), int(q["step"]), json.loads(str(q["told"]))
    if key == "way":
        near = [q for q in frames if (q["stage"], q["phase"]) == ("B", "load") and abs(q["steps"] - step) <= AROUND]
    else:
        near = [q for q in frames if (q["stage"], q["phase"]) == (key, "hold")]
        if not (near and near[-1]["steps"] == step):
            raise SystemExit(f"FRAMES_MISSING: the last frame of hold {key} is that of step {near[-1]['steps'] if near else None}, the state that of step {step}")
    out = dict(step=step, **told, window=s4.window_of(near, 2 * AROUND + 1 if key == "way" else p["still_steps"])[1] if near else None)
    try:
        out.update(contacts_of(p, plated, mx, z_lid, name, what, ask))
    except ValueError as why:                                                                # one grain that cannot be read does not cost the rest: out/marks can be asked again
        out["not_read"] = str(why)[:300]
    return out


def conditions_of(p, spec, at_both_plates):
    """May this run be read (registration 3)?  The table of suyoung_3d_shear_read.py, with the twin beside it as soon as that one has been read; the numbers of the conditions that are missed, and of
    those still open.  What the tool leaves nothing to look at for counts as missed."""
    rec, schedule, rows = rows_of(spec["run"])
    there = spec["twin"] is not None and s3.reading_of(spec["twin"]) is not None
    lines = rd.conditions(rec, schedule, rows, rows_of(spec["twin"])[2] if there else None, still=dict(rd.STILL, steps=p["still_steps"]))
    lines.append(rd.line("6", "grains of AM that touch both plates at the end", at_both_plates, at_both_plates == 0, "none may"))
    asked = {"0", "2", "3", "5", "6"} | ({"1", "4"} if spec["a_shear"] or spec["b_shear"] else set())
    lines += [rd.line(no, "nothing to look at", None, False, "the receipt or the frames say nothing about it") for no in sorted(asked - {q["no"] for q in lines})]
    if spec["twin"] is not None and not there:
        for q in schedule["stages"]:
            hold, which = f"hold {q['stage']} ({1000 * q['target_gpa']:g} MPa)", ("1", "2") if rd.moved(rows, q["stage"]) else ("2",)
            lines += [dict(no=no, what=f"{hold}: the same, from the twin", value=None, met=None, words=f"open until {spec['twin']} has been read") for no in which]
    missed, still_open = ({q["no"] for q in lines if q["met"] is how} for how in (False, None))
    return plain(dict(twin=spec["twin"], twin_read=there, lines=lines, missed=sorted(missed), open=sorted(still_open)))


def look_again(p):
    """What had to stay open when a run was read, because its twin had not been: now, where that one has been read since."""
    for spec in p["walk"]["runs"]:
        got = s3.reading_of(spec["run"])
        if got is not None and got["conditions"]["open"] and s3.reading_of(spec["twin"]) is not None:
            got["conditions"] = conditions_of(p, spec, got["at"]["B"].get("am_at_both_plates"))
            s3.write(s3.OUT / "readings" / f"{spec['run']}.json", got)


def reading(p, spec, name, plated):
    """Everything that is read of a run that is over.  It says nothing about any other run but the loads of its twin (conditions)."""
    rec, frames, asks = s3.receipt_of(name), s3.frames_of(name), s3.OUT / "flow" / name
    last, first, rows, mine = rec["parts"][-1], next(q for q in rec["parts"] if q["run"] == name), rows_of(spec["run"])[2], moments(p, spec)
    shutil.rmtree(asks, ignore_errors=True)
    asks.mkdir(parents=True)
    at = {k: moment(p, plated, frames, name, k, what, asks / f"{k}.npz") for k, what in mine.items()}
    may = conditions_of(p, spec, at["B"].get("am_at_both_plates"))                           # before the long part
    for k, q in r5.flows(p, {k: asks / f"{k}.npz" for k, q in at.items() if "not_read" not in q}).items():
        at[k]["flow"] = q
    shutil.rmtree(asks, ignore_errors=True)
    at.update({k: dict(as_in=spec["from"][0]) for k in ("A", "way") if k not in mine})
    end, born = state_after(spec["run"], "stage_B"), s3.OUT / "sources" / f"{spec['run']}.json"
    return dict(label=p["label"], physics_result=False, run=spec["run"], spec=spec, engine_name=name, plan_sha256=s3.sha256(s3.RUN / "plan.json"), engine_sha256=last["settings"]["code_sha256"],
                tool_sha256=last["settings"]["shear_code_sha256"], fast_math=last.get("fast_math"), pack_sha256=rec["bed"]["pack_sha256"], bed_sha256=rec["bed_sha256"], points=rec["points"],
                surface_points=rec["surface_points"], steps=last["last_step"], branched_from=dict(s3.read(born), changed=first["changed"]) if spec["from"] else None,
                damping_per_step=last["damping_per_step"]["hold"], stages=last["schedule"]["stages"], sideways={k: sideways(frames, rows, k) for k in "AB"}, at=at, inner_pct=at["B"]["inner_pct"],
                conditions=may, state=dict(file=end.name, bytes=end.stat().st_size, sha256=s3.sha256(end)), read=s3.now())


# --- what stays of the states ---------------------------------------------------------------------------------------------------------------------------------------------------------

def tidy(p, spec, name, status):
    """After a run: the state at the end of its last stage stays for good, those at the end of its two loads where there are branches (give_back takes them away later), of a run that broke down the
    last one.  The others go."""
    last, kept = (s3.receipt_of(name) or {}).get("go_on_from"), []
    for f in s3.files_of(name):
        m = re.search(r"\.state_end_(?:load_([AB])|stage_B)\.npz$", f.name)
        if (m and (m.group(1) is None or branches(p, spec["run"], m.group(1)))) or (status == "FAILED" and f.name == last):
            kept.append(dict(file=f.name, bytes=f.stat().st_size, sha256=s3.sha256(f)))
        elif f.suffix in (".npz", ".tmp"):
            f.unlink()
    return kept


def give_back(p):
    """The states at the end of the two loads of a run that is over go as soon as no branch asks for them any more: each was read, broke down, or will never start because this run broke down.  Asked
    whenever a lane looks for work: then the last word about every run that is over has been written."""
    for spec in p["walk"]["runs"]:
        rec = s3.ledger(spec["run"])
        if spec["from"] or rec["status"] not in ("DONE", "FAILED"):
            continue
        done = ("DONE", "FAILED") if rec["status"] == "DONE" else ("DONE", "FAILED", "NEW", "CUT", "CRASHED")
        last, gone = (s3.receipt_of(rec["engine_name"]) or {}).get("go_on_from") if rec["status"] == "FAILED" else None, []
        for load in "AB":
            f = state_after(spec["run"], f"load_{load}")
            if f is not None and not f.name == last and all(s3.ledger(q)["status"] in done for q in branches(p, spec["run"], load)):
                f.unlink(missing_ok=True)
                gone.append(f.name)
        if gone:
            rec["states"] = [q for q in rec["states"] if q["file"] not in gone]
            s3.note(rec)


# --- what the screen says: of each run whether it is done, which conditions it misses, how long it may take ---------------------------------------------------------------------------------

def numbers(which):
    return "".join(ROUND[int(q)] if q.isdigit() else "–" for q in which)


def unread(q):
    """Does a part of a reading say that something could not be read?"""
    return isinstance(q, dict) and ("not_read" in q or any(map(unread, q.values())))


def condition_words(p, spec, got):
    """All met, or which not; and which wait for the twin."""
    q = got["conditions"]
    gone = spec["twin"] is not None and s3.ledger(spec["twin"])["status"] == "FAILED"
    rest = f" · 짝 (③) 이 {'멈춰서 볼 수 없는' if gone else '끝나야 보는'} 것 {numbers(q['open'])}" if q["open"] else ""
    first = f"넘지 못한 조건 {numbers(q['missed'])}" if q["missed"] else "나머지 조건은 넘음" if q["open"] else "조건 모두 넘음"
    return first + rest + (" · ⚠ 읽지 못한 값이 있음 (세션에 알리기)" if unread(got["at"]) else "")


def pace_of(p):
    """Seconds for a step: as measured over the starts that are over, else that of the plan."""
    past = [(q["steps"], q["s_per_step"]) for q in map(s3.read, sorted((s3.OUT / "clock").glob("*.json"))) if q.get("s_per_step") and q["steps"] >= 1000]
    return sum(n * s for n, s in past) / sum(n for n, _ in past) if past else p["time"]["s_per_step"]


def hours_of(p, spec, pace):
    """Hours of a whole run without its reading: the steps of the registration's table."""
    return sum(p["time"]["steps"][FROM[spec["from"][1]] if spec["from"] else 0:]) * pace / 3600


def newest_frame(name):
    """The last whole line of the newest part of a run that has one (a part that is just beginning has none yet), None: no frame at all."""
    found = [(int(m.group(1)), f) for f in s3.files_of(name) for m in [re.fullmatch(re.escape(name) + r"\.part(\d+)\.frames\.jsonl", f.name)] if m]
    for _, f in sorted(found, reverse=True):
        for line in reversed(s3.last_words(f, 60000).splitlines()[-2:]):
            with contextlib.suppress(ValueError):
                return json.loads(line)
    return None


def mpa(p, stage):
    return f"{1e3 * (p['path']['a_gpa'] if stage == 'A' else p['lid']['target_gpa']):g}"


def progress(p, spec, pace):
    """(words, hours left) of a run that has begun, from its newest frame."""
    import numpy as np
    rec, steps = s3.ledger(spec["run"]), p["time"]["steps"]
    receipt, q = s3.receipt_of(rec["engine_name"]) or {}, newest_frame(rec["engine_name"])
    if receipt.get("status") == "OK":
        return "다 누름 · 접촉과 전도도를 읽는 중 (카드는 쉰다)", p["time"]["reading_h"]
    if q is None:
        return "준비 중 (침대 놓기 · 셈 준비)", hours_of(p, spec, pace)
    k = PIECES.index((q["stage"], q["phase"]))
    before = state_after(spec["run"], ENDS[k - 1]) if k else None                            # the piece at hand began there, or where the run left the other one
    if before is not None:
        with np.load(before, allow_pickle=False) as st:
            began = int(st["host"][1])
    else:
        began = next((v["first_step"] - 1 for v in receipt.get("parts", []) if v["run"] == rec["engine_name"]), 0) if k else 0
    said = re.findall(r"step \d+ height .* ([\d.]+) s/step", s3.last_words(s3.OUT / "logs" / rec["attempts"][-1]["log"])) if rec["attempts"] else []
    here = float(said[-1]) if len(said) > 1 and float(said[-1]) > 0 else pace                # a line for every 50 frames; the first one waits for the compiler
    left = max(0, steps[k] - (q["steps"] - began)) + sum(steps[k + 1:])
    what = "까지 누르는 중" if q["phase"] == "load" else "에서 머무는 중" + (" (옆으로 민다)" if any(q["side_v"]) else "")
    return f"{mpa(p, q['stage'])} MPa {what} · {q['steps']:,} 걸음", left * here / 3600


def standing(p, spec, w, pace):
    """(mark, words, hours left) of one run."""
    run = spec["run"]
    rec, got, d = s3.ledger(run), s3.reading_of(run), s3.newest(run)[1]
    if rec["status"] == "DONE" and got is not None:
        return "⚠" if got["conditions"]["missed"] else "☑" if got["conditions"]["open"] else "✅", "다 됨 · " + condition_words(p, spec, got), 0.0
    if rec["status"] == "FAILED":
        return "⛔", f"스스로 멈춤 (다시 하지 않는다) — {s4.reason(rec)}", 0.0
    if run in w["lost"] and not rec["status"] == "RUNNING":
        return "⛔", "돌리지 않는다 (갈라져 나올 ③ 이 멈췄다)", 0.0
    if rec["status"] == "RUNNING" and d is not None and not (d / "end.json").exists():
        (words, hours), quiet = progress(p, spec, pace), s3.silent_for(d)
        return "▶", words + (f" · ⚠ {quiet / 60:.0f} 분째 소식이 없다 (그 잡이 큐에 없으면 다른 카드가 이어받는다)" if quiet > p["pace"]["lost_s"] else ""), hours
    if rec["attempts"]:
        words = dict(CUT="끊김 — 멈춘 데서 이어 간다", DONE="눌렀지만 읽은 값이 없음 — 다시 읽는다").get(rec["status"], f"프로그램이 죽음 — 멈춘 데서 이어 간다: {s4.reason(rec)}")
        return "…", words, progress(p, spec, pace)[1]
    if run in w["wait"]:
        return "·", f"기다림 (③ 이 {mpa(p, spec['from'][1])} MPa 에 닿으면 갈라져 나온다)", hours_of(p, spec, pace)
    return "·", "차례를 기다림", hours_of(p, spec, pace)


def meaning(p, w):
    """How many runs may be read, and which not and why: no value of any of them."""
    if not w["ending"]:
        return "다 끝나야 말한다"
    look_again(p)
    got = [(q, s3.reading_of(q["run"])) for q in p["walk"]["runs"]]
    bad = [(spec, q) for spec, q in got if q is not None and q["conditions"]["missed"] + q["conditions"]["open"]]
    out = [f"{ENDINGS[w['ending']]} — 읽어도 되는 런 {sum(q is not None for _, q in got) - len(bad)} / {len(got)}", *(f"    · {named(spec['run'])}: {condition_words(p, spec, q)}" for spec, q in bad)]
    if any("1" in q["conditions"]["missed"] for _, q in bad):
        out.append("    → ① 을 넘지 못한 팔은 옆 속도를 절반으로, 짝과 함께 한 번 다시 (등록 §3 · 새 블록은 세션이 만든다)")
    return "\n".join(out + [f"    · {q}" for q in w["why"]])


def status():
    p = s3.plan()
    if s3.of_another_plan():
        print(s3.of_another_plan())
        return 1
    look_again(p)
    w, pace = walk(p, seen_so_far()), pace_of(p)
    rows = [(q["run"], *standing(p, q, w, pace)) for q in p["walk"]["runs"]]
    going, left = sum(mark == "▶" for _, mark, *_ in rows), [hours for *_, hours in rows if hours]
    press_h, read_h = sum(left), p["time"]["reading_h"] * len(left)
    print(f"런 {len(rows)} 개 — 다 됨 {sum(words.startswith('다 됨') for *_, words, _ in rows)} · 도는 중 {going} · 조건 번호는 등록 §3 의 표")
    for run, mark, words, hours in rows:
        print(f"  {mark} {named(run)} — {words}" + (f" · 약 {hours:.1f} 시간{' 더' if mark == '▶' else ''}" if hours else ""))
    if w["ending"]:
        print("끝: " + meaning(p, w) + "\n더 시작할 런이 없다 → collect" + (" (도는 것이 끝난 뒤)" if going else ""))
    elif left:
        two = max((press_h + read_h) / 2, *left)
        print(f"남은 시간 [추정 · 걸음마다 {pace:.2f} 초]: 누르는 데 {press_h:.0f} 시간 + 읽는 데 {read_h:.0f} 시간 = 카드 하나면 {press_h + read_h:.0f} · 둘이면 {two:.0f} 시간쯤")
    for f in sorted((s3.OUT / "lanes").glob("*.json")):
        q = s3.read(f)
        if q["status"] in ("REFUSED", "WAITING", "STUCK"):
            how = dict(REFUSED="⛔ 시작하지 못함 — ", WAITING="기다리는 중 — ", STUCK="⛔ 멈춤 (세션에 알리기) — ")[q["status"]]
            print(f"  카드 줄 {q['lane']} (job {q['job']}): " + how + (q["why"] if isinstance(q["why"], str) else " / ".join(q["why"])))
    return 0


# --- bringing it home ------------------------------------------------------------------------------------------------------------------------------------------------------------------

TEXTS_ALONE = s3.pack                               # of stage 3: takes texts only


def pack(target, partial=False):
    """The tar file of stage 3, small enough to be handed on, and in it the frames of both holds of every run that was read (out/beds/NAME.holds.csv: suyoung_3d_shear_read.py reads the conditions
    from them again).  States, surface points and the full frames stay where they are; the list of them is in MANIFEST.json."""
    p = s3.plan()
    if not s3.of_another_plan():
        look_again(p)
    said, texts, beside = io.StringIO(), Path(f"{target}.texts"), Path(f"{target}.tmp")
    with contextlib.redirect_stdout(said):
        code = TEXTS_ALONE(texts, partial)
    if code:
        print(said.getvalue(), end="")
        return code
    with tarfile.open(texts, "r:gz") as tf:
        files = {m.name: tf.extractfile(m).read() for m in tf if not m.name == "SHA256SUMS"}
    texts.unlink()
    read = [q["run"] for q in p["walk"]["runs"] if s3.reading_of(q["run"]) is not None]
    files.update({f"out/beds/{s3.ledger(run)['engine_name']}.holds.csv": rd.holds_csv(rows_of(run)[2]).encode() for run in read})
    man = json.loads(files["MANIFEST.json"])
    stay = [q for q in man["left_on_the_server"] if q["file"].endswith(".npz")]
    stay += [dict(file=f.name, bytes=f.stat().st_size) for f in sorted(s3.BEDS.glob("*.frames.jsonl")) + sorted((s3.OUT / "marks").glob("*.npz"))]
    files["MANIFEST.json"] = (json.dumps(dict(man, left_on_the_server=stay, guest_sha256=s3.sha256(__file__), holds=len(read)), indent=1) + "\n").encode()
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(v).hexdigest()}  {k}\n" for k, v in sorted(files.items())).encode()
    with tarfile.open(beside, "w:gz") as tf:
        for name, raw in sorted(files.items()):
            ti = tarfile.TarInfo(name)
            ti.size, ti.mode, ti.mtime = len(raw), 0o644, int(time.time())
            tf.addfile(ti, io.BytesIO(raw))
    os.replace(beside, target)
    last = said.getvalue().strip().rsplit(" · ", 1)[1]
    print(f"PACKED {Path(target).name} · 파일 {len(files)} 개 · {Path(target).stat().st_size / 1e6:.1f} MB · sha256 {s3.sha256(target)} · {last}")
    return 0


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

DOOR = s3.door


def door(p, name):
    """What must be right before the first run: that of stage 3, and that the tool gives the known answers on this card, with the arithmetic of the runs."""
    bad, how, kept = DOOR(p, name), p["card_tests"], s3.OUT / "card_tests.json"
    if bad or how is None:
        return bad
    mark = dict(plan_sha256=s3.sha256(s3.RUN / "plan.json"), where=how["where"])
    if kept.is_file() and {k: s3.read(kept).get(k) for k in mark} == mark:
        return bad
    s3.write(s3.OUT / "lanes" / f"{name}.json", dict(lane=name, job=os.environ.get("SLURM_JOB_ID"), time=s3.now(), status="WAITING", why="카드에서 답을 아는 시험부터 (처음 한 번 · 10 분쯤)", waited_s=0))
    env = dict(os.environ, **p["env"], SUYOUNG_SCRIPTS=str(s3.CODE / "scripts"), GPU_MEM_GB="6")
    r = subprocess.run([sys.executable, "-B", str(s3.CODE / how["script"]), how["where"], *how["names"]], capture_output=True, text=True, cwd=s3.RUN, env=env)
    s3.write(s3.OUT / "card_tests" / f"{name}.txt", r.stdout + r.stderr)
    m = re.search(rf"^ON {re.escape(how['where'])}: (\d+) tests, (\d+) wrong numbers, (\d+) crashes, (\d+) s$", r.stdout, re.M)
    if r.returncode == 0 and m and [int(q) for q in m.groups()[:3]] == [how["tests"], 0, 0]:
        s3.write(kept, dict(mark, tests=how["tests"], seconds=int(m.group(4)), lane=name, time=s3.now()))
        print(f"[{s3.now()}] the known answers on this card: {m.group(0)}", flush=True)
        return bad
    words = m.group(0) if m else (r.stderr.strip().splitlines() or ["no word"])[-1][:200]
    return [f"전단 도구가 이 카드에서 아는 답을 내지 못함: {words} (out/card_tests/{name}.txt)"]


more_room = r5.more_room
MINE = (named, walk, seen_so_far, pick, press, more_room, tidy, meaning, status, pack, door)


def take_over(run):
    """From here on the runner of stage 3 works in the folder 'run' and asks the functions above where it would ask its own."""
    run = Path(run).resolve()
    s3.RUN, s3.OUT, s3.CODE = run, run / "out", run / "code"
    s3.BEDS, s3.CLAIMS, s3.CURVE, s3.ENDINGS = s3.OUT / "beds", s3.OUT / "claims", CURVE, ENDINGS
    for f in MINE:
        setattr(s3, f.__name__, f)


def main(run, argv=None):
    take_over(run)
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["flow"]:
        return flow(s3.plan(), *argv[1:])
    return s3.main(argv)
