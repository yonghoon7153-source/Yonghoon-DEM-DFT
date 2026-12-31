"""Stage 5 of the Suyoung 3D engine, the release: beds that stages 3 and 4 have pressed and held are opened, from 300 MPa until the lid is free.  How much do they rise, which contacts open, and what
does it change when the grains hold together?
DEVELOPMENT_DATA_ONLY, physics_result false.

What is asked and how the answer is read: docs/reviews/suyoung_3d_stage5_release_20261228/registration_draft.md.  The tool: scripts/suyoung_3d_release_dev.py (R below).
The jobs, the shared folder, cuts, dead machines, the door and the tar file are those of stage 3 (scripts/suyoung_3d_stage3_run.py, sealed on 2026-12-24): this file is a guest there, as that of
stage 3b.  What differs stands here and takes the place of the function of the same name (take_over).  On the cluster everything lies under code/scripts, from the public repository; the block writes
a short s3_run.py into the run folder that hands over to main() here.

  lane NAME, over, status, pack, probe, press RUN      as in stage 3

What is different:
  walk        a fixed list of runs, no search.  A run that breaks down is not done again: the arithmetic repeats, and so would the stop
  source      nothing is pressed here.  A run begins with the state at the end of the hold of a run of stage 3 or 4, in the folder of that stage on the same cluster.  That folder is only read.  The
              state has to be the one that the reading of that run names (size, sha256), the bed the one of that state (the engine compares)
  press       opens the bed by the program of the plan; at every stop the engine leaves a state
  reading     of every stop: loads, height, how far the grains have moved apart (stretch), porosity inside, stress in each material, contacts (suyoung_3d_contact_area.py), how well ions and electrons get through (suyoung_3d_transport.py,
              each state in a process of its own); against the same reading of the state it began with.  The states then go, the surface points stay (out/marks): every later question about
              contacts can be asked there
  door        behind the door of stage 3: the tool has never opened a bed on a card.  Before the first one it has to give there the answers that are known (on_card.py of its folder, the lines of its
              tests); once for a run folder and a plan.  A wrong number: nothing is opened

There is no exclamation mark in this file.
"""
import dataclasses
import json
import math
from pathlib import Path
import re
import os
import shutil
import signal
import subprocess
import sys

import suyoung_3d_stage3_run as s3

ENDINGS = dict(READ="다 읽음", HOLD="보류")
ARMS = dict(none="붙음 없음", energy="0.28 J/m²", se="전해질끼리만 붙음", never="끝까지 붙음")
BEDS_OF = {3: "순수 전해질", 4: "복합"}
FREE = "free"


def named(run):
    """se_p1_none -> 순수 전해질 p1 · 붙음 없음;  am_s101_c8_none_slow -> 복합 s101 · 8 칸 · 붙음 없음 · 두 배 느리게."""
    kind, pack, *more = run.split("_")
    words = dict(ARMS, slow="두 배 느리게", undamped="감쇠 없이", mu00="전해질끼리 마찰 0", am025="활물질 쪽 마찰 0.25")
    return " · ".join([("순수 전해질 " if kind == "se" else "복합 ") + pack] + [f"{q[1:]} 칸" if re.fullmatch(r"c\d+", q) else words.get(q, q) for q in more])


# --- which runs may start -----------------------------------------------------------------------------------------------------------------------------------------------

def is_read(q):
    v = (q or {}).get("porosity_pct")
    return isinstance(v, (int, float)) and math.isfinite(v)


def walk(p, seen):
    """What may start now, or how it ends.  seen: {run: {porosity_pct}} of the runs that were read, {run: {failed: times}} of those that broke down.  The keys are those stage 3 asks for."""
    w = p["walk"]
    broke = [q["run"] for q in w["runs"] if not is_read(seen.get(q["run"])) and seen.get(q["run"], {}).get("failed", 0) >= w["tries"]]
    left = [q for q in w["runs"] if not is_read(seen.get(q["run"])) and q["run"] not in broke]
    ending = None if left else "HOLD" if broke else "READ"
    why = ["스스로 멈춘 런: " + " / ".join(map(named, broke))] if broke else []
    return dict(ending=ending, why=why, runs=[dict(q) for q in left], last=True, value_gpa=None, confirm=None, checks=[], arms={})


def outlook(p, seen):
    return walk(p, seen)["runs"]


# --- what a run begins with ----------------------------------------------------------------------------------------------------------------------------------------------------

def old_folder(p, stage):
    """The run folder of stage 3 or 4: beside this one, under the name the plan gives (an absolute name stands for itself)."""
    return (s3.RUN / p["old"][str(stage)]).resolve()


def source(p, spec, whole=True):
    """The state a run begins with and what is known of it: dict(state, plan, spec, colours, list_fraction, stage).  Refuses with the reason when it is not there or not the one that was read.
    whole: compare the fingerprint too (it reads the whole file)."""
    stage, run = spec["from"]
    folder = old_folder(p, stage)
    try:
        plan, rec, read = (s3.read(folder / q) for q in ("plan.json", f"out/runs/{run}.json", f"out/readings/{run}.json"))
    except OSError as exc:
        raise SystemExit(f"SOURCE_MISSING: {run} of stage {stage}: {Path(exc.filename or '').name} is not in its folder")
    state, want = folder / "out/beds" / read["state"]["file"], read["state"]
    if not state.is_file():
        raise SystemExit(f"SOURCE_MISSING: {run} of stage {stage}: the state at the end of its hold is gone")
    if not state.stat().st_size == want["bytes"] or (whole and not s3.sha256(state) == want["sha256"]):
        raise SystemExit(f"SOURCE_CHANGED: {run} of stage {stage}: {state.name} is not the file that was read")
    if not all(rec["spec"][k] == v for k, v in spec["expect"].items()):
        raise SystemExit(f"SOURCE_OF_ANOTHER_KIND: {run} of stage {stage} was {rec['spec']}, expected {spec['expect']}")
    return dict(stage=stage, folder=folder, state=state, plan=plan, spec=rec["spec"])


def poured(eng, old):
    """The bed as it was made before the pressing."""
    if old["stage"] == 3:
        return s3.make_bed(eng, old["plan"], old["spec"])
    import suyoung_3d_stage4_run as s4
    return s4.make_bed(eng, old["plan"], old["spec"], where=old["folder"] / "out")


def of_the_state(eng, bed, old):
    """The bed under the name that its state knows.  The name hangs on every byte of the surface points as they were made, and kinds of processors differ in their last digit (with AVX-512 and
    without): then the engine would refuse the state of the very same bed.  The places at the start play no part any more (the state has its own), so the name is taken over when grains, grid and
    numbers of points are those of the receipt."""
    import numpy as np
    with np.load(old["state"], allow_pickle=False) as st:
        name, points, marks = str(st["bed"]), st["x"].shape[0], st["mx"].shape[0]
    mine = {q: bed.fingerprint(materials=q) for q in (True, False)}
    if mine[False] == name:
        return bed
    rec = s3.read(old["state"].with_name(re.sub(r"\.part\d+\..*", ".json", old["state"].name)))
    have = (bed.info["pack_sha256"], [bed.nx, bed.ny, bed.nz], len(bed.x), len(bed.mx))
    want = (rec["bed"]["pack_sha256"], rec["grid"], points, marks)
    if not have == want:
        raise SystemExit(f"STATE_OF_ANOTHER_BED: {have}, in the receipt {want}")
    print("the surface points of the poured bed differ in their last digits from those of the machine that pressed it: the state's own are used")

    class Named(eng.Bed):
        def fingerprint(self, materials=True):
            return mine[True] if materials else name
    return Named(**{f.name: getattr(bed, f.name) for f in dataclasses.fields(bed)})


def room_above(bed, tops, rise):
    """Layers of the grid: what lies in the bed now, what it may rise, the stencil and the five cells that the lid may go beyond."""
    top = max(tops)
    return min(bed.nz, int(math.ceil((top + rise * (top - bed.z_floor)) * bed.nx)) + 8)


# --- one run, in a process of its own ------------------------------------------------------------------------------------------------------------------------------------------------

def tools():
    eng = s3.engine()
    import suyoung_3d_release_dev as R
    if not R.E is eng:
        raise SystemExit("TWO_ENGINES: the tool has loaded another engine")
    return eng, R


def press(run):
    """Opens the bed of a run (or goes on with it) and reads it.  Exit codes: 0 read; 2, 3, 4, 5, 128 + n of the engine."""
    import numpy as np
    if s3.of_another_plan():                                                             # a newer block was pasted while the job ran
        print(s3.of_another_plan())
        return 2
    p, rec = s3.plan(), s3.ledger(run)
    spec, name = rec["spec"], rec["engine_name"]
    eng, R = tools()
    s3.arithmetic(eng)
    s3.count_lost(eng, p["lost_share"])
    old = source(p, spec)
    bed, arm = of_the_state(eng, poured(eng, old), old), p["arms"][spec["arm"]]
    with np.load(old["state"], allow_pickle=False) as st:
        x, mx, z_lid, colours, was = st["x"], st["mx"], float(st["host"][0]), [int(n) for n in st["n_colours"]], json.loads(str(st["settings"]))
    layers = room_above(bed, [z_lid, float(x[:, 2].max()), float(mx[:, 2].max())], p["rise"])
    colours = [max(a, b) for a, b in zip(colours, rec["room"].get("colours") or colours)]
    lists = max(p["list_fraction"], rec["room"].get("list_fraction", 0.0))
    before = s3.receipt_of(name)
    go_on = s3.BEDS / before["go_on_from"] if before is not None and before.get("go_on_from") and (s3.BEDS / before["go_on_from"]).is_file() else None
    done = before is not None and before.get("status") == "OK"
    bonds = None if arm is None else R.bonds_of_state(bed, mx, z_lid, **arm)
    if bonds is not None:
        print("ties: " + json.dumps(bonds["told"]), flush=True)
    if not done:
        if go_on is None:
            s3.put_aside(name)
        here = bed
        if layers < bed.nz:
            import suyoung_3d_stage4_run as s4
            here = s4.lowered(eng, bed, x, mx, layers)
        print(f"room: colours {colours}, lists {lists:g}, {layers} of {bed.nz} layers")
        print(s3.ENGINE_STARTS, flush=True)
        eng.start(p["arch"], p["threads"], p["pool_gb"])
        program = R.ReleaseProgram(**dict(p["release"], fold_steps=spec["slower"] * p["release"]["fold_steps"], rest_steps=spec["slower"] * p["release"]["rest_steps"], free_mach=p["release"]["free_mach"] / spec["slower"],
                                             to_free=spec["damp"] > 0.0))             # without damping the bed keeps trembling at the lid: such a run ends at its last stop
        try:
            got = R.run_bed(here, s3.BEDS, name=name, release=program, bonds=bonds, **{k: was[k] for k in ("target_gpa", "platen_mach", "slow_at", "slow_factor", "servo_kp", "hold_steps", "damp_hold")},
                            damp_unload=spec["damp"], stop_after="unload", max_unload_steps=p["max_free_steps"], state_every_steps=p["state_every_steps"],
                            resume=str(go_on or old["state"]), allow_change=f"opened from the end of its hold: {run}", engine_options=dict(p["engine"], n_colours=tuple(colours), list_fraction=lists))
        except eng.EngineStop as stop:                                                   # before the first step: refused, or too few colours for the bed as it is
            print(stop)
            return stop.exit_code
        q = got["parts"][-1]
        s3.write(s3.OUT / "clock" / f"{run}.{len(rec['attempts'])}.json", dict(memory_used_mib=s3.memory_used(p["arch"]), steps=q["last_step"] - q["first_step"] + 1, s_per_step=q.get("s_per_step"), layers=layers, colours=colours))
        if got["exit_code"]:
            print(got["status"])
            return got["exit_code"]
        odd = sorted(set(q["changed"]) - set(p["may_change"])) if go_on is None else sorted(q["changed"])
        if odd:
            print(f"OTHER_SETTINGS than in the state: {odd}")
            return 5
    signal.signal(signal.SIGTERM, signal.SIG_IGN)                                        # what is left takes some minutes
    out = reading(R, p, spec, name, bed, dict(mx=mx, z_lid=z_lid, x=x))
    s3.write(s3.OUT / "readings" / f"{run}.json", out)
    if out["not_quiet"]:
        print("NOT_QUIET: " + " / ".join(out["not_quiet"]))                              # read all the same: what is not quiet is marked, and the judge leaves it out
    return 0


def contacts_of(bed, mx, z_lid, file):
    """What suyoung_3d_contact_area says of one state, without its long lists.  file: what this reader and the next one ask for goes there."""
    import numpy as np
    import suyoung_3d_contact_area as area
    _, given = area.balls_of(bed, mx, z_lid)
    np.savez(file, **given)
    q = area.read(**given)
    return dict({k: q[k] for k in ("contacts", "area_um2", "surface_um2", "coverage", "normals", "centres", "deep_points")}, floor_um=given["floor_um"], lid_um=given["lid_um"])


def flow(p, file, target):
    """How well ions (SE) and electrons (AM) get through one state, from what contacts_of has left in the file.  Runs in a process of its own, without a card."""
    import numpy as np
    import suyoung_3d_transport as T
    with np.load(file, allow_pickle=False) as q:
        given = {k: q[k] if q[k].ndim else float(q[k]) for k in q.files}
    out = {}
    for kind, voxel in p["flow"]["voxel_um"].items():
        r = T.read(**given, voxel=voxel / given["cell_um"], axes="xyz", carriers=(kind,))["carriers"][kind]
        if r["answers"]:
            out[kind] = dict({k: r["answers"][0][k] for k in ("f_z_inside", "f_z", "f_z_inner", "f_x", "f_y")}, part=r["part"], part_inside=r["part_inside"], connected=r["connected"])
    s3.write(Path(target), out)
    return 0


def flows(p, files):
    """{name: what flow() says} of the files of contacts_of, so many processes at a time.  One that gives no answer does not cost the others theirs: it can be asked again from out/marks."""
    todo, going, out = dict(files), {}, {}
    while todo or going:
        while todo and len(going) < p["flow"]["at_once"]:
            name, f = next(iter(todo.items()))
            del todo[name]
            going[name] = (f, subprocess.Popen([sys.executable, "-B", str(s3.RUN / "s3_run.py"), "flow", str(f), str(f.with_suffix(".json"))], cwd=s3.RUN, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        name, (f, child) = next(iter(going.items()))
        said = child.communicate()[0]
        del going[name]
        out[name] = s3.read(f.with_suffix(".json")) if child.returncode == 0 else dict(not_read=(said.strip().splitlines() or [f"exit code {child.returncode}"])[-1][:300])
    return out


def stretch(bed, x0, x1, z_lid0):
    """How far a bed has been drawn out between two states, per cent of its height: the slope of the rise of its grains over the height at which they stood (their centres, every grain counts
    the same; None: fewer than three).  inside: grains that stood in the middle half; SE, AM: all of one kind.  The height of the lid says more than this: SE that nothing ties to floor and lid
    draws back from them while AM still holds them apart, and a thick electrode has no such ends."""
    import numpy as np
    n = len(bed.body_material)
    many = np.bincount(bed.body, minlength=n)
    z, up = (np.bincount(bed.body, q[:, 2].astype(float), n) / many for q in (x0, x1))
    up, at = up - z, (z - bed.z_floor) / (z_lid0 - bed.z_floor)
    of = lambda m: float(100.0 * np.polyfit(z[m], up[m], 1)[0]) if m.sum() > 2 else None
    kind = np.asarray(bed.body_material)
    return dict(inside=of((at > 0.25) & (at < 0.75)), **{q.name: of(kind == i) for i, q in enumerate(bed.materials)})


def reading(R, p, spec, name, bed, start):
    """Every stop of a run that is over, the last of them the lid that has come free (if it was to).  start: the state it began with."""
    import numpy as np
    rec = s3.receipt_of(name)
    last, um = rec["parts"][-1], bed.lx_um
    told, frames, vol = last["schedule"], s3.frames_of(name), bed.body_pvol[bed.body] * um ** 3
    inner = lambda x, high: s3.porosities((x[:, 2].astype(float) - bed.z_floor) * um, vol, high, um, p["cut_um"])["inner_pct"]
    begin = (start["z_lid"] - bed.z_floor) * um
    means, stops, bad = R.stops_of(frames, begin), [], []
    marks, asks = s3.OUT / "marks", s3.OUT / "flow" / name
    marks.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(asks, ignore_errors=True)
    asks.mkdir(parents=True)
    np.savez(marks / f"{name}.start.npz", mx=start["mx"].astype(np.float32), z_lid=start["z_lid"], label=p["label"])
    base = dict(height_um=begin, inner_pct=inner(start["x"], begin), **contacts_of(bed, start["mx"], start["z_lid"], asks / "start.npz"))
    for i, asked in enumerate(p["release"]["stops_gpa"] + ([] if told["height_free_um"] is None else [FREE])):
        what = "end_unload" if asked == FREE else f"end_stop_{1e3 * asked:g}MPa"
        f = next(q for q in s3.files_of(name) if q.name.endswith(f".state_{what}.npz"))
        with np.load(f, allow_pickle=False) as st:
            x, mx, z_lid = st["x"], st["mx"], float(st["host"][0])
        np.savez(marks / f"{name}.{what}.npz", mx=mx.astype(np.float32), z_lid=z_lid, label=p["label"])
        high = told["height_free_um"] if asked == FREE else (z_lid - bed.z_floor) * um
        q = dict(stop=asked if asked == FREE else 1e3 * asked, height_um=high, rise_pct=100.0 * (high / begin - 1.0), stretch_pct=stretch(bed, start["x"], x, start["z_lid"]), inner_pct=inner(x, high), **contacts_of(bed, mx, z_lid, asks / f"{i}.npz"))
        if asked == FREE:
            end = [r for r in frames if r["phase"] == "unload"][-20:]
            mean = lambda k: np.mean([r[k] for r in end], axis=0)
            stress, solid = mean("stress_inside_gpa"), mean("solid_inside")
            q.update(lid_mpa=0.0, side_mpa=1e3 * float(stress[:, :2].sum() / 2), side_in_mpa=(1e3 * stress[:, :2].mean(1) / solid).tolist(), axial_in_mpa=(1e3 * stress[:, 2] / solid).tolist())
        else:
            m, one = means[i], told["stops"][i]
            quiet = abs(1e3 * one["p_mean_gpa"] - 1e3 * asked) <= max(p["quiet"]["load"] * 1e3 * asked, p["quiet"]["load_mpa"]) and abs(one["drift_um"]) <= p["quiet"]["drift"] * high
            q.update(lid_mpa=1e3 * m["lid_gpa"], floor_mpa=1e3 * m["floor_gpa"], inside_mpa=1e3 * m["inside_gpa"], side_mpa=1e3 * m["side_gpa"], side_in_mpa=[1e3 * v for v in m["side_in"]],
                     axial_in_mpa=[1e3 * v for v in m["axial_in"]], drift_um=one["drift_um"], tied_um2=m["bonds_um2"], quiet=quiet)
            if not quiet:
                bad.append(f"{1e3 * asked:g} MPa: lid {1e3 * one['p_mean_gpa']:.2f} MPa, moved {1e3 * one['drift_um']:.2f} nm")
        stops.append(q)
    said = flows(p, {k: asks / f"{k}.npz" for k in ["start", *range(len(stops))]})
    for k, q in enumerate(stops):
        q["flow"] = said[k]
    base["flow"] = said["start"]
    shutil.rmtree(asks, ignore_errors=True)
    way = [[r["steps"], r["p_lid_gpa"], r["p_floor_gpa"], r["p_inside_gpa"], r["lid_height_um"]] for r in frames if r["phase"] == "unload"][::5]
    return dict(label=p["label"], physics_result=False, run=spec["run"], spec=spec, engine_name=name, plan_sha256=s3.sha256(s3.RUN / "plan.json"), engine_sha256=last["settings"]["code_sha256"],
                tool_sha256=last["settings"]["release_code_sha256"], ties=last["settings"]["bonds"], damping_per_step=last["damping_per_step"]["unload"], fast_math=last.get("fast_math"), steps=last["last_step"], opened_steps=told["opened_steps"],
                steps_hold=0, free_steps=told["steps_unload"], start=base, stops=stops, inner_pct=stops[-1]["inner_pct"], not_quiet=bad, way=way, read=s3.now())


def more_room(message, rec):
    """After exit code 4 the engine says what it needs; the same run goes on with more of it."""
    m = re.search(r"list_fraction ([\d.]+) at least, it was ([\d.]+)", message)
    if m:
        rec["room"]["list_fraction"] = round(1.3 * max(float(m.group(1)), float(m.group(2))), 2)
        return True
    m = re.search(r"COLOURS_NOT_ENOUGH: needed now (.*?); there ([\d, ]+)", message)
    if m:
        need, there = [int(q) for q in re.findall(r"[A-Z]+ (\d+)", m.group(1))], [int(q) for q in m.group(2).split(",")]
        rec["room"]["colours"] = [max(a, b) + (1 if a > b else 0) for a, b in zip(need, there)]
    return bool(m)


# --- what the screen says ------------------------------------------------------------------------------------------------------------------------------------------------------------

def passes(got, at, kind="SE"):
    """How well the inside conducts at a stop, against the end of the hold; None where there is no answer."""
    a, b = ((q.get("flow") or {}).get(kind, {}).get("f_z_inside") for q in (at, got["start"]))
    return a / b if a is not None and b else None


def table_words(p, w):
    out = []
    for q in p["walk"]["runs"]:
        got = s3.reading_of(q["run"])
        if got is not None:
            at = lambda v: "떨어질 때" if v["stop"] == FREE else f"{v['stop']:g} MPa"
            out.append(f"  {named(q['run'])}   안쪽 늘어남 " + " · ".join(f"{at(v)} {v['stretch_pct']['inside']:.2f}" for v in got["stops"]) + f" %  · 뚜껑 높이 {got['stops'][-1]['rise_pct']:+.2f} %  · 안쪽 기공 {got['start']['inner_pct']:.1f} → {got['inner_pct']:.1f} %"
                       + "".join(f" · 이온 {passes(got, v):.2f} 배 ({at(v)})" for v in got["stops"] if v["stop"] == 50.0 and passes(got, v) is not None)
                       + ("" if not got["not_quiet"] else f"  ⚠ 조용하지 않은 멈춤 {len(got['not_quiet'])} 개"))
    return out


def meaning(p, w):
    """The first question of the registration: do the two ends hold the measured value between them?"""
    if not w["ending"]:
        return "다 끝나야 말한다"
    ends = {}
    for arm in ("never", "none"):
        got = [s3.reading_of(q["run"]) for q in p["walk"]["runs"] if q["from"][0] == 3 and q["arm"] == arm and q["slower"] == 1]
        if got and all(got):
            ends[arm] = sum(q["stops"][-1]["stretch_pct"]["inside"] for q in got) / len(got)
    words, (low, high) = "", p["walk"]["measured_pct"]
    if len(ends) == 2:
        said = "감싼다" if ends["never"] <= high and ends["none"] >= low else "둘 다 작다" if ends["none"] < low else "둘 다 크다"
        words = f" — 순수 전해질 (떨어질 때): 끝까지 붙음 {ends['never']:.2f} · 없음 {ends['none']:.2f} % ↔ 잰 값 {low:g}–{high:g} % → 두 끝이 잰 값을 {said}" if said == "감싼다" else \
            f" — 순수 전해질 (떨어질 때): 끝까지 붙음 {ends['never']:.2f} · 없음 {ends['none']:.2f} % ↔ 잰 값 {low:g}–{high:g} % → {said}"
    return ENDINGS[w["ending"]] + words + "".join(f"\n    · {q}" for q in w["why"])


def progress(p, spec):
    """(words, share done) of a run that is being opened, from its newest frame."""
    rec = s3.ledger(spec["run"])
    if (s3.receipt_of(rec["engine_name"]) or {}).get("status") == "OK":
        return "다 놓음 · 멈춤마다 접촉과 전도도를 읽는 중", 0.97
    f = sorted(s3.BEDS.glob(f"{rec['engine_name']}.part*.frames.jsonl"), key=lambda q: q.stat().st_mtime)
    line = s3.last_words(f[-1], 60000).rstrip("\n").rsplit("\n", 1)[-1] if f else ""
    try:
        q = json.loads(line)
    except ValueError:
        return "준비 중 (침대 놓기 · 접촉 읽기 · 셈 준비)", 0.0
    lid, n = 1e3 * q["p_lid_gpa"], len(p["release"]["stops_gpa"])
    if q.get("mode") == "free":
        return f"마지막 멈춤 뒤 여는 중 · 뚜껑 {lid:.1f} MPa · {q['steps']:,} 걸음", 0.95
    return f"{'쉬는 중' if q.get('mode') == 'rest' else '빼는 중'} · 멈춤 {q.get('stop', 0) + 1}/{n} · 뚜껑 {lid:.1f} MPa · {q['steps']:,} 걸음", (q.get("stop", 0) + (0.7 if q.get("mode") == "rest" else 0.3)) / (n + 0.5)


def status():
    p = s3.plan()
    if s3.of_another_plan():
        print(s3.of_another_plan())
        return 1
    seen, running = seen_so_far(), []
    w = walk(p, seen)
    for q in p["walk"]["runs"]:
        rec = s3.ledger(q["run"])
        if rec["status"] == "RUNNING" and not (s3.newest(q["run"])[1] / "end.json").exists():
            words, _ = progress(p, q)
            quiet = s3.silent_for(s3.newest(q["run"])[1])
            running.append(q["run"])
            print(f"도는 것: {named(q['run'])} — {words}" + (f"\n      ⚠ {quiet / 60:.0f} 분째 소식이 없다 — 그 잡이 큐에 없으면 다른 카드가 이어받는다" if quiet > p["pace"]["lost_s"] else ""))
    print("도는 것: 없음") if not running else None
    rows = table_words(p, w)
    print("읽은 것 (유지 끝에 견준 몫)" + ("" if rows else ": 아직 없음"))
    print("\n".join(rows)) if rows else None
    wait = [q for q in w["runs"] if q["run"] not in running]
    if w["ending"]:
        print("지금까지의 뜻: " + meaning(p, w) + "\n더 시작할 런이 없다 → collect")
    elif wait:
        print(f"다음: {named(wait[0]['run'])}" + (f" · 그 밖에 {len(wait) - 1} 개" if len(wait) > 1 else ""))
    for q in p["walk"]["runs"]:
        rec = s3.ledger(q["run"])
        if rec["status"] in ("FAILED", "CRASHED"):
            print(f"  ⛔ {named(q['run'])}: {rec.get('why', '')[:300]}")
    for f in sorted((s3.OUT / "lanes").glob("*.json")):
        q = s3.read(f)
        if q["status"] in ("REFUSED", "WAITING", "STUCK"):
            print(f"  카드 줄 {q['lane']} (job {q['job']}): " + dict(REFUSED="⛔ 시작하지 못함 — ", WAITING="기다리는 중 — ", STUCK="⛔ 멈춤 (세션에 알리기) — ")[q["status"]] + (q["why"] if isinstance(q["why"], str) else " / ".join(q["why"])))
    return 0


def tidy(p, spec, name, status):
    """After a run its states go (their surface points stay in out/marks); of one that broke down the last stays."""
    last, kept = (s3.receipt_of(name) or {}).get("go_on_from"), []
    for f in s3.files_of(name):
        if f.suffix == ".npz":
            if status == "FAILED" and f.name == last:
                kept.append(dict(file=f.name, bytes=f.stat().st_size, sha256=s3.sha256(f)))
            else:
                f.unlink()
    return kept


def sources(p):
    """For the check before anything is sent: is every state there, of the right size?  (The fingerprint is compared when the run begins.)"""
    bad = []
    for key in sorted({(q["from"][0], q["from"][1], json.dumps(q["expect"], sort_keys=True)) for q in p["walk"]["runs"]}):
        spec = next(q for q in p["walk"]["runs"] if (q["from"][0], q["from"][1], json.dumps(q["expect"], sort_keys=True)) == key)
        try:
            source(p, spec, whole=False)
        except SystemExit as no:
            bad.append(str(no))
    return bad


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

seen_so_far = s3.seen_so_far
DOOR = s3.door


def door(p, name):
    """What must be right before the first run: that of stage 3, and that the tool gives the known answers on this card."""
    bad, how, kept = DOOR(p, name), p["card_tests"], s3.OUT / "card_tests.json"
    if bad or how is None:
        return bad
    mark = dict(plan_sha256=s3.sha256(s3.RUN / "plan.json"), where=how["where"])
    if kept.is_file() and {k: s3.read(kept).get(k) for k in mark} == mark:
        return bad
    s3.write(s3.OUT / "lanes" / f"{name}.json", dict(lane=name, job=os.environ.get("SLURM_JOB_ID"), time=s3.now(), status="WAITING", why="카드에서 답을 아는 시험부터 (처음 한 번 · 15 분쯤)", waited_s=0))
    r = subprocess.run([sys.executable, "-B", str(s3.CODE / how["script"]), how["where"], *how["names"]], capture_output=True, text=True, cwd=s3.RUN, env=dict(os.environ, SUYOUNG_SCRIPTS=str(s3.CODE / "scripts"), GPU_MEM_GB="6"))
    s3.write(s3.OUT / "card_tests" / f"{name}.txt", r.stdout + r.stderr)
    m = re.search(rf"^ON {re.escape(how['where'])}: (\d+) tests, (\d+) wrong numbers, (\d+) crashes, (\d+) s$", r.stdout, re.M)
    if r.returncode == 0 and m and [int(q) for q in m.groups()[:3]] == [how["tests"], 0, 0]:
        s3.write(kept, dict(mark, tests=how["tests"], seconds=int(m.group(4)), lane=name, time=s3.now()))
        print(f"[{s3.now()}] the known answers on this card: {m.group(0)}", flush=True)
        return bad
    return [f"놓는 도구가 이 카드에서 아는 답을 내지 못함: {m.group(0) if m else (r.stderr.strip().splitlines() or ['no word'])[-1][:200]} (out/card_tests/{name}.txt)"]


MINE = (named, walk, outlook, press, meaning, table_words, status, tidy, more_room, door)


def take_over(run):
    """From here on the runner of stage 3 works in the folder 'run' and asks the functions above where it would ask its own."""
    run = Path(run).resolve()
    s3.RUN, s3.OUT, s3.CODE = run, run / "out", run / "code"
    s3.BEDS, s3.CLAIMS, s3.ENDINGS = s3.OUT / "beds", s3.OUT / "claims", ENDINGS
    for f in MINE:
        setattr(s3, f.__name__, f)


def main(run, argv=None):
    take_over(run)
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["sources"]:
        bad = sources(s3.plan())
        print("\n".join(bad) if bad else "모두 있음")
        return 1 if bad else 0
    if argv[:1] == ["flow"]:
        return flow(s3.plan(), *argv[1:])
    return s3.main(argv)
