"""Stage 4 of the Suyoung 3D engine: does the share of the load that the active material (AM) carries inside a pressed bed still hang on the grid, and how far does it scatter?
DEVELOPMENT_DATA_ONLY, physics_result false.

What is asked, the lines and what every answer asks of stage 5: docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md.
The jobs, the shared folder, cuts, dead machines, the signal, the door and the tar file are those of stage 3 (scripts/suyoung_3d_stage3_run.py): this file is a guest there.  What differs
stands here and takes the place of the function of the same name (take_over).  On the cluster both lie under code/scripts, from the public repository; the block writes a short s3_run.py
into the run folder (the lanes of stage 3 start their children by that name) that hands over to main() here.

  lane NAME, over, status, pack, probe, press RUN      as in stage 3
  word YIELD                                           the author's word on the start line: exit code 0 only for the yield value that the plan has for friction 0.5

What is different:
  walk        a fixed list of runs, no search: two packings on 12 and 14 cells, repeats that stand half a cell further in the grid, one run without friction.  A run that breaks down is not
              done again: the arithmetic repeats, and so would the stop
  weigh       from the readings the lines and the ending; the judge asks the same function
  make_bed    the locked packing with AM and SE; the surface points are kept on the disk (kept_marks): their last digits hang on the kind of processor, and the engine would refuse a state
              that was begun on another one
  room_for    14 cells fill the card.  Every start of the engine gets as many colours as it needs and only the layers of the grid below the lid (lowered): the numbers do not hang on it
  reading     the share is the mean of the engine's read-out over the stretch in which the lid stood still; once more from the strain of the points by another formula (loads)

There is no exclamation mark in this file.
"""
import dataclasses
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import sys

import suyoung_3d_stage3_run as s3

CURVE = ("steps", "phase", "lid_height_um", "p_lid_gpa", "p_lid_max_gpa", "p_floor_gpa", "porosity", "solid_fraction", "lid_v", "p_inside_gpa", "am_share_inside", "am_share_lid", "am_share_floor", "e_kinetic", "unsolved",
         "surface_points_lost", "pairs_without_surface_points", "recolourings", "list_use", "nodes_two", "nodes_three_or_more")
SLICES, BAND = 20, (5, 15)                          # of the height, for the table of the loads; the band of the registered share (1/4 to 3/4) is made of whole slices
LEFT_AT_14 = (2.8, 6.0)                             # what is left between 14 cells and none, in differences from 12 to 14: error falling with the square of the cell, with the cell
T95 = {3: 4.303, 5: 2.776, 8: 2.365}               # numbers of packings that stage 5 may take, and Student's t (95 %) for the mean of so many


# --- the runs, and what their readings say ---------------------------------------------------------------------------------------------------------------------------------

def named(run):
    """The name of a run in words: s202_c12_half -> s202 · 12 칸 · 반 칸 옮김."""
    pack, cells, *more = run.split("_")
    return f"{pack} · {cells[1:]} 칸" + "".join(dict(half=" · 반 칸 옮김", mu00=" · 마찰 0")[q] for q in more)


def key(spec):
    return f"{spec['pack']}@{spec['cells']}"


def cells_of(p, spec):
    """Cells across an SE grain.  Those of the name, but in a tiny trial, whose plan has others for them."""
    return p.get("cells", {}).get(str(spec["cells"]), spec["cells"])


def walk(p, seen):
    """What may start now (every run that was neither read nor broke down, in the order of the plan) and what the readings say so far.  seen: {run: {failed: times, share: .., ..}}."""
    w = p["walk"]
    broke = [q["run"] for q in w["runs"] if "share" not in seen.get(q["run"], {}) and seen.get(q["run"], {}).get("failed", 0) >= w["tries"]]
    left = [dict(q) for q in w["runs"] if "share" not in seen.get(q["run"], {}) and q["run"] not in broke]
    out = dict(weigh(p, seen), runs=left, broke=broke, last=True)
    if left:
        out.update(ending=None, why=[], next=[])
    elif broke:
        out["why"] = out["why"] + ["스스로 멈춘 런: " + " / ".join(map(named, broke))]
    return out


def packings_for(difference, line):
    """How many packings bring the half width of the 95 % interval of their mean down to the line, when two packings lie so far apart (one pair: a rough guess, for the time table of
    stage 5): 3, 5 or 8; None: more than eight."""
    s = abs(difference) / math.sqrt(2.0)
    return next((n for n, t in T95.items() if t * s / math.sqrt(n) <= line), None)


def few_or_many(one, two):
    """Which grains make the difference between two runs of one packing.  one, two: share of the whole load inside that each AM grain carries.  Returns n = (sum of |d|)^2 / sum of d^2:
    1 when a single grain makes it, about 10 when the d of sixteen grains are drawn at random, 16 when all move alike; and how far they move the same way (1: all, near 0: they cancel)."""
    d = [b - a for a, b in zip(one, two)]
    whole, squares = sum(map(abs, d)), sum(q * q for q in d)
    return (whole * whole / squares if squares else 0.0), (abs(sum(d)) / whole if whole else 0.0)


def weigh(p, seen):
    """The differences, the lines, the ending (registration_draft.md 3), and what it asks of stage 5 (4)."""
    line, got = p["walk"]["lines"], {q: v for q, v in seen.items() if "share" in v}
    packs = list(p["packs"])

    def apart(one, two):
        if one not in got or two not in got:
            return None
        a, b = got[one], got[two]
        n, same_way = few_or_many(a["grains"], b["grains"])
        return dict(one=one, two=two, share=b["share"] - a["share"], solid=b["solid"] - a["solid"], se_part=abs(b["share"] - a["share"]) / max(1.0 - a["share"], 1.0 - b["share"], 1e-9), grains=n, same_way=same_way)
    grid = {k: apart(f"{k}_c12", f"{k}_c14") for k in packs}
    again = {k: apart(f"{k}_c12", f"{k}_c12_half") for k in packs}
    zero = next((q for q in (apart(f"{k}_c12", f"{k}_c12_mu00") for k in packs) if q is not None), None)
    between = {c: apart(f"{packs[0]}_c{c}", f"{packs[1]}_c{c}") for c in (12, 14)}
    pairs, repeats = [q for q in grid.values() if q], [q for q in again.values() if q]

    def word(what):
        """SAME, GRID or SCATTER for one of the two quantities; None while a pair or every repeat is missing."""
        if len(pairs) < len(grid) or not repeats:
            return None
        if any(abs(q[what]) >= 0.5 * line[what] for q in repeats):
            return "SCATTER"
        return "GRID" if any(abs(q[what]) >= line[what] for q in pairs) else "SAME"
    out = dict(grid=grid, again=again, zero=zero, between=between, share=word("share"), solid=word("solid"), why=[], next=[])
    if out["share"] is None:
        lost = [named(f"{k}_c{c}") for k in packs for c in (12, 14) if f"{k}_c{c}" not in got]
        out.update(ending="HOLD", why=["바탕 넷이 다 있지 않다: " + " / ".join(lost)] if lost else ["되풀이가 하나도 없어 흔들림을 모른다"], next=["단계 ⑤ 로 가지 않는다.  까닭을 먼저 본다"])
        return out
    out["ending"] = out["share"]
    over = [q for q in pairs if abs(q["share"]) >= line["share"]]
    out["many"] = any(q["grains"] > line["few_grains"] for q in over)
    d = max((q for q in between.values() if q), key=lambda q: abs(q["share"]))
    n = out["packings"] = packings_for(d["share"], line["share"])
    counted = f"두 충전의 몫이 {abs(d['share']):.3f} 다르다 → 평균을 ±{line['share']:g} 안에 두려면 충전 {'여덟보다 많이 (상자를 먼저 키운다)' if n is None else f'{n} 개쯤'}"
    out["why"] = [f"{named(q['two'])} − 12 칸: AM 몫 {q['share']:+.3f} (선 {line['share']:g})" for q in pairs] + [f"{named(q['two'])}: AM 몫 {q['share']:+.3f} (선 {0.5 * line['share']:g})" for q in repeats]
    if out["share"] == "SAME":
        most = max(abs(q["share"]) for q in pairs)
        out["next"] = ["단계 ⑤ 는 12 칸 · 지금 상자로 간다", counted + " · 셋에서 시작해 넓으면 하나씩 더한다",
                       f"수렴이 아니다: 14 칸에서 남았을 몫은 {LEFT_AT_14[0] * most:.3f}–{LEFT_AT_14[1] * most:.3f} 까지일 수 있다 (오차가 칸의 제곱 – 한 제곱으로 준다고 칠 때 [산술]) → 단계 ⑤ 의 몫 옆에 적는다"]
    elif out["share"] == "GRID":
        out["next"] = (["여러 알갱이가 함께 움직였다 (" + " · ".join(f"{q['grains']:.0f} 알갱이" for q in over) + "): 단계 ⑤ 에서 AM 몫과 SE 압력을 말하지 않는다", "그 말을 하려면 작은 상자에서 16 칸까지 재거나 접촉의 표현을 먼저 고친다"] if out["many"] else
                       ["몇 알갱이가 만든 차다 (" + " · ".join(f"{q['grains']:.0f} 알갱이" for q in over) + "): 12 칸 그대로 · 충전 여덟 · 몫은 충전의 평균으로만 말한다"])
    else:
        out["next"] = ["뜻 없는 흔들림이 선의 반을 넘는다: 격자 이야기를 하지 않는다", "단계 ⑤ 에서 한 런의 몫은 ± 와 함께만 적고, 충전 여덟이나 더 큰 상자로 간다"]
    out["next"].append(dict(SAME="고체 몫도 선 안이다", GRID=f"고체 몫은 격자에 달렸다 (선 {line['solid']:g}): 단계 ⑤ 의 기공에는 12 → 14 칸의 차를 붙여 적는다", SCATTER=f"고체 몫이 되풀이에서 선의 반 ({0.5 * line['solid']:g}) 넘게 흔들린다: 기공도 ± 와 함께만")[out["solid"]])
    loose = max(q["se_part"] for q in pairs)
    out["next"].append(f"SE 가 지는 몫은 두 격자에서 {100 * loose:.0f} % 다르다 (선 {100 * line['se_part']:g} %) → 단계 ⑤ 에서 SE 압력을 " + ("말해도 된다" if loose < line["se_part"] and out["share"] == "SAME" else "말하지 않는다"))
    if zero is not None:
        near = abs(zero["share"]) < line["share"] and abs(zero["solid"]) < line["solid"]
        out["next"].append(f"SE 끼리의 마찰 0 ↔ 0.5 (항복은 저마다 맞춘 값): AM 몫 {zero['share']:+.3f} · 고체 몫 {zero['solid']:+.4f} → 단계 ⑤ 는 " + ("마찰 0.5 하나로" if near else "두 마찰을 다 돈다"))
    return out


# --- the beds -----------------------------------------------------------------------------------------------------------------------------------------------------------

def shifted(bed, cells):
    """The same bed so many cells further in x and in y: its grains lie elsewhere in the grid, nothing else is new.  Not up or down: floor and lid stand on the grid."""
    import numpy as np

    def moved(a):
        a = a.astype(np.float64)
        a[:, 0] = (a[:, 0] + cells * bed.dx) % 1.0
        a[:, 1] = (a[:, 1] + cells * bed.dx) % bed.area
        return a
    return dataclasses.replace(bed, x=moved(bed.x), mx=moved(bed.mx), info=dict(bed.info, shifted_cells=cells))


def kept_marks(bed, name):
    """The surface points as the first start of this bed has put them.  Sine and cosine differ in the last digit between kinds of processors (with and without AVX-512); the engine knows a
    bed by the bytes of its points and would refuse to go on, on another machine, from a state of its own run."""
    import numpy as np
    f = s3.OUT / "marks" / f"{name}.npy"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        beside = f.with_name(f"{f.name}.{os.getpid()}.{id(bed)}.tmp")
        with open(beside, "wb") as fh:
            np.save(fh, bed.mx)
            fh.flush()
            os.fsync(fh.fileno())
        try:
            os.link(beside, f)                                                       # only the first of several machines gets the name
        except FileExistsError:
            pass
        except OSError:                                                              # a disk without hard links: the last one of the same moment gets it
            shutil.copyfile(beside, f.with_name(f.name + ".copy"))
            os.replace(f.with_name(f.name + ".copy"), f)
        beside.unlink()
    kept = np.load(f)
    if not (kept.shape == bed.mx.shape and kept.dtype == bed.mx.dtype and float(np.abs(kept - bed.mx).max()) < 1e-12):
        raise SystemExit(f"OTHER_SURFACE_POINTS: {f.name} belongs to another bed")
    return dataclasses.replace(bed, mx=kept)


def make_bed(eng, p, spec):
    k = p["packs"][spec["pack"]]
    bed = eng.bed_from_packing(cells_per_d_se=cells_of(p, spec), seed=k["seed"], mu_am_am=p["mu_am"]["am"], mu_am_se=p["mu_am"]["se"], mu_se_se=spec["mu"], materials=(eng.material_am(), eng.material_se(sigma_y_gpa=spec["sy"])), **p["box"])
    if not (bed.info["pack_sha256"], bed.info["n_am"], bed.info["n_se"]) == (k["sha256"], k["n_am"], k["n_se"]):
        raise SystemExit(f"ANOTHER_PACKING: {spec['pack']}: its grains are not where the plan has them")
    bed.info["pack"] = spec["pack"]
    if spec["shift"]:
        bed = shifted(bed, spec["shift"])
    return kept_marks(bed, f"{spec['pack']}_c{spec['cells']}" + (f"_{spec['shift']:g}" if spec["shift"] else ""))


# --- room on the card ----------------------------------------------------------------------------------------------------------------------------------------------------

def fields_gb(q, colours, list_fraction, layers):
    """GB of the engine's fields for one bed.  q: its entry in the plan (points, surface points, grid, height of the poured bed in cells).  Counted from the shapes: 112 bytes per point,
    28 per surface point, 56 per node and colour and 4 per node (transfer 'double'), 364 per place in the lists."""
    nx, ny, _ = q["grid"]
    k = sum(colours)
    room = math.ceil(nx * ny * (q["lid_cells"] + 3) * list_fraction)
    entries = room * 32 + int(room * min(k, 2.5)) * 72 + int(room * min(max(1, k * (k - 1) // 2), 2)) * 76
    return (q["points"] * 112 + q["marks"] * 28 + nx * ny * layers * (56 * k + 4) + entries + q["bodies"] ** 2) / 1e9


def lowered(eng, bed, x, mx, layers):
    """The same bed on a grid that ends a little above the lid: what was above it is air by now.  It starts with the places of the state the run goes on from (nothing may lie above the
    grid) and answers with the name of the poured bed.  The engine's numbers do not hang on empty layers (test Lowered)."""
    if layers >= bed.nz:
        return bed
    names = {q: bed.fingerprint(materials=q) for q in (True, False)}

    class Lowered(eng.Bed):
        def fingerprint(self, materials=True):
            return names[bool(materials)]
    return Lowered(**dict({f.name: getattr(bed, f.name) for f in dataclasses.fields(bed)}, x=x, mx=mx, nz=layers))


def room_for(p, spec, asked, state):
    """(colours, list_fraction, layers, places of the points) for one start of the engine.  asked: what the engine has said it needs (more_room).  Fresh: the poured bed fills all layers and
    needs few colours.  Going on from a state: the layers up to the lid, the colours the run has, and where more are needed a few to spare, as far as the card allows."""
    import numpy as np
    q, places = p["beds"][key(spec)], None
    colours, lists, layers, spares = list(q["colours"]), max(q["list_fraction"], asked.get("list_fraction", 0.0)), q["grid"][2], [(0, 0)]
    if state is not None:
        with np.load(state, allow_pickle=False) as st:
            places, top, colours = (st["x"], st["mx"]), float(st["host"][0]), [int(n) for n in st["n_colours"]]
        layers = min(layers, int(max(top, *(float(a[:, 2].max()) for a in places)) * q["grid"][0]) + 8)
    if asked.get("colours"):
        colours, spares = [max(a, b) for a, b in zip(colours, asked["colours"])], [(1, 2), (1, 1), (0, 1), (0, 0)]
    later = lists if state is None else max(lists, q["lists_later"])                 # lists more than 0.8 full are looked at twice in every step
    for spare in spares:
        got = [a + b if c <= a else c for a, b, c in zip(asked.get("colours") or colours, spare, colours)]
        for much in (later, lists):
            if fields_gb(q, got, much, layers) <= p["fields_gb"]:
                return got, much, layers, places
    if fields_gb(q, got, lists, layers) <= p["fields_gb_most"]:                      # nothing to spare: up to the edge
        return got, lists, layers, places
    raise SystemExit(f"NO_ROOM_ON_THE_CARD: {named(spec['run'])}: colours {got}, lists {lists:g}, {layers} layers need {fields_gb(q, got, lists, layers):.1f} GB, {p['fields_gb_most']:g} are allowed")


def more_room(message, rec):
    """After exit code 4 the engine says what it needs; the same run goes on with it (its numbers do not hang on the room).  False: nothing to do."""
    m = re.search(r"list_fraction ([\d.]+) at least, it was ([\d.]+)", message)
    if m:
        rec["room"]["list_fraction"] = round(1.25 * max(float(m.group(1)), float(m.group(2))), 3)
        return True
    m = re.search(r"COLOURS_NOT_ENOUGH: needed now AM (\d+), SE (\d+); there", message)
    if m:
        rec["room"]["colours"] = [int(m.group(1)), int(m.group(2))]
    return bool(m)


def look_at_the_card(eng, path, arch, after=50):
    """After so many frames the memory of the card is written down once: the screen tells it long before the run is over."""
    frame0, count = eng.Engine.frame, [0]

    def frame(self):
        count[0] += 1
        if count[0] == after:
            s3.write(path, dict(memory_used_mib=s3.memory_used(arch), step=self.steps, colours=list(self.n_colours), layers=self.nz))
        return frame0(self)
    eng.Engine.frame = frame


# --- one run, in a process of its own ------------------------------------------------------------------------------------------------------------------------------------

def press(run):
    """Presses the bed of a run (or goes on with it) and reads it when its lid stands still.  Exit codes: 0 read; 3, 4, 5, 128 + n of the engine; 6 the lid did not come to rest."""
    if s3.of_another_plan():                                                         # a newer block was pasted while the job ran
        print(s3.of_another_plan())
        return 2
    p, rec = s3.plan(), s3.ledger(run)
    spec, name, eng, lid = rec["spec"], rec["engine_name"], s3.engine(), p["lids"]["main"]
    s3.arithmetic(eng)
    s3.count_lost(eng, p["lost_share"])
    s3.hold_until_still(eng, p["still"][str(spec["cells"])], p["servo_mean_frames"])
    look_at_the_card(eng, s3.OUT / "clock" / f"{run}.now.json", p["arch"])
    bed, before, state = make_bed(eng, p, spec), s3.receipt_of(name), None
    if s3.held(before) is None:
        if before is not None and before.get("go_on_from"):
            state = s3.BEDS / before["go_on_from"]
        else:
            s3.put_aside(name)
        colours, lists, layers, places = room_for(p, spec, rec["room"], state)
        print(f"room: colours {colours}, lists {lists:g}, {layers} of {bed.nz} layers, fields {fields_gb(p['beds'][key(spec)], colours, lists, layers):.1f} GB")
        here = bed if places is None else lowered(eng, bed, *places, layers)
        print(s3.ENGINE_STARTS, flush=True)
        eng.start(p["arch"], p["threads"], p["pool_gb"])
        try:
            got = eng.run_bed(here, s3.BEDS, name=name, target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], stop_after="hold", hold_steps=p["hold_steps"],
                              damp_hold=p["damp_hold"], state_every_steps=p["state_every_steps"], resume=None if state is None else str(state), engine_options=dict(p["engine"], n_colours=tuple(colours), list_fraction=lists))
        except eng.EngineStop as stop:                                               # before the first step: refused, or too few colours for the bed as it is
            print(stop)
            return stop.exit_code
        last = got["parts"][-1]
        s3.write(s3.OUT / "clock" / f"{run}.{len(rec['attempts'])}.json", dict(memory_used_mib=s3.memory_used(p["arch"]), steps=last["last_step"] - last["first_step"] + 1, s_per_step=last.get("s_per_step"), colours=colours, list_fraction=lists, layers=layers))
        if got["exit_code"]:
            print(got["status"])
            return got["exit_code"]
    signal.signal(signal.SIGTERM, signal.SIG_IGN)                                    # what is left takes some minutes
    done = s3.receipt_of(name)
    if not s3.held(done)["still"]["met"]:
        q = s3.held(done)["still"]
        print(f"NOT_STILL: after {s3.held(done)['steps_hold']} steps of hold: lid {q.get('lid_mpa', math.nan):.2f}, floor {q.get('floor_mpa', math.nan):.2f} MPa, porosity moved by {q.get('porosity_change_pct', math.nan):.3f} points in the last {p['still'][str(spec['cells'])]['steps']}")
        return s3.NOT_STILL
    s3.write(s3.OUT / "readings" / f"{run}.json", reading(bed, p, spec, name, done))
    return 0


def loads(bed, z, F1, height, chunk=2_000_000):
    """Vertical load of the points, once more from their strain: sum of -tau_zz x volume (GPa um3; tau: Kirchhoff stress), by slice of the height for AM and SE, and for every AM grain in the
    band of the registered share and as a whole.  z: heights above the floor (um).  F1: F - 1.  NumPy in double precision, eigenvalues of F F^T: no code in common with the engine's
    read-out, which takes singular values in float32 on the card."""
    import numpy as np
    n_am, am = bed.info["n_am"], [i for i, m in enumerate(bed.materials) if m.name == "AM"][0]
    mu, lam = (np.array(q) for q in zip(*((m.e_gpa / 2 / (1 + m.nu), m.e_gpa * m.nu / (1 + m.nu) / (1 - 2 * m.nu)) for m in bed.materials)))
    slices, band, whole, middle, count = np.zeros((2, SLICES)), np.zeros(n_am), np.zeros(n_am), np.zeros(n_am), np.zeros(n_am)
    for a in range(0, len(z), chunk):
        h, F, body = z[a:a + chunk].astype(float), F1[a:a + chunk].astype(float) + np.eye(3), bed.body[a:a + chunk]
        kind = bed.body_material[body]
        w, U = np.linalg.eigh(np.einsum("pij,pkj->pik", F, F))
        e = 0.5 * np.log(w)
        push = -bed.body_pvol[body] * bed.lx_um ** 3 * (lam[kind] * e.sum(1) + 2.0 * mu[kind] * (U[:, 2, :] ** 2 * e).sum(1))
        at = np.floor(h / height * SLICES).astype(int)
        inside, is_am = (at >= 0) & (at < SLICES), kind == am
        for i, q in ((0, is_am), (1, ~is_am)):
            slices[i] += np.bincount(at[inside & q], push[inside & q], SLICES)
        q = is_am & (at >= BAND[0]) & (at < BAND[1])
        band += np.bincount(body[q], push[q], n_am)[:n_am]
        whole += np.bincount(body[is_am], push[is_am], n_am)[:n_am]
        middle += np.bincount(body[is_am], h[is_am], n_am)[:n_am]
        count += np.bincount(body[is_am], minlength=n_am)[:n_am]
    return dict(height_um=float(height), am=slices[0].tolist(), se=slices[1].tolist(), grains_band=band.tolist(), grains_whole=whole.tolist(), grains_height_um=(middle / count).tolist())


def share_of(table, area_um2):
    """(share of AM, pressure in GPa) of the band, from the table of the loads."""
    am, se = (sum(table[k][BAND[0]:BAND[1]]) for k in ("am", "se"))
    return am / (am + se), (am + se) / (area_um2 * table["height_um"] * (BAND[1] - BAND[0]) / SLICES)


def window_of(frames, steps):
    """The frames of the stretch in which the lid stood still, and what they say in the mean."""
    rows = [q for q in frames if q["steps"] > frames[-1]["steps"] - steps]
    mean = lambda k: sum(q[k] for q in rows) / len(rows)
    share = [q["am_share_inside"] for q in rows]
    return rows, dict(steps=steps, frames=len(rows), share=mean("am_share_inside"), share_lowest=min(share), share_highest=max(share), solid=mean("solid_fraction"), porosity_pct=100.0 * mean("porosity"), height_um=mean("lid_height_um"),
                      p_lid_gpa=mean("p_lid_gpa"), p_floor_gpa=mean("p_floor_gpa"), p_inside_gpa=mean("p_inside_gpa"), **{k: mean(k) if all(q[k] is not None for q in rows) else None for k in ("am_share_lid", "am_share_floor")},
                      grains_lid=[sum(c) / len(rows) for c in zip(*(q["am_lid_gpa"] for q in rows))], grains_floor=[sum(c) / len(rows) for c in zip(*(q["am_floor_gpa"] for q in rows))])


def reading(bed, p, spec, name, rec):
    """The registered reading of a run whose lid stands still: means over the stretch in which it did; and the state at its end, read by another formula.  The frames of that stretch are laid
    beside it whole: the judge takes the means once more."""
    import numpy as np
    path, last, report = s3.end_state(name), rec["parts"][-1], s3.held(rec)
    with np.load(path, allow_pickle=False) as st:
        if not str(st["bed"]) == bed.fingerprint(materials=False):
            raise SystemExit(f"STATE_OF_ANOTHER_BED: {path.name}")
        z, F1, height, steps = (st["x"][:, 2].astype(float) - bed.z_floor) * bed.lx_um, st["F"], (float(st["host"][0]) - bed.z_floor) * bed.lx_um, int(st["host"][1])
    frames = [q for q in s3.frames_of(name) if q["steps"] <= steps]
    rows, mean = window_of(frames, p["still"][str(spec["cells"])]["steps"])
    table, end = loads(bed, z, F1, height), rows[-1]
    share, inside = share_of(table, bed.lx_um * bed.ly_um)
    if not (end["steps"] == steps and abs(share - end["am_share_inside"]) < 1e-3 and abs(inside / end["p_inside_gpa"] - 1.0) < 1e-3):
        raise SystemExit(f"READING_DIFFERS: at step {steps} the engine says share {end['am_share_inside']:.5f}, {end['p_inside_gpa']:.5f} GPa inside; from the strain of the points {share:.5f}, {inside:.5f}")
    s3.write(s3.OUT / "windows" / f"{name}.txt", "".join(json.dumps(q) + "\n" for q in rows))
    return dict(label=p["label"], physics_result=False, run=spec["run"], spec=spec, engine_name=name, plan_sha256=s3.sha256(s3.RUN / "plan.json"), engine_sha256=last["settings"]["code_sha256"], transfer=last["settings"]["transfer"],
                fast_math=last.get("fast_math"), pack_sha256=rec["bed"]["pack_sha256"], bed_sha256=rec["bed_sha256"], points=rec["points"], surface_points=rec["surface_points"], steps=steps, steps_load=report["steps_load"], steps_hold=report["steps_hold"],
                still=report["still"], slowed=report["slowed"], early=report["early"], start_porosity_pct=report["start_porosity_pct"], window=mean, at_end=dict(share=share, p_inside_gpa=inside, lost=end["surface_points_lost"]), loads=table,
                state=dict(file=path.name, bytes=path.stat().st_size, sha256=s3.sha256(path)), read=s3.now())


def told(got):
    """What the lines look at, from a reading."""
    whole = sum(got["loads"]["am"][BAND[0]:BAND[1]]) + sum(got["loads"]["se"][BAND[0]:BAND[1]])
    return dict(share=got["window"]["share"], solid=got["window"]["solid"], porosity_pct=got["window"]["porosity_pct"], grains=[q / whole for q in got["loads"]["grains_band"]])


def seen_so_far():
    out = {}
    for f in sorted((s3.OUT / "runs").glob("*.json")):
        rec = s3.read(f)
        got = s3.reading_of(rec["run"]) if rec["status"] == "DONE" else None
        out[rec["run"]] = dict(failed=rec["failed"], **({} if got is None else told(got)))
    return out


def tidy(p, spec, name, status):
    """After a run: of its states only the last whole one stays (the end of the hold: anything else can be read from it later; of a run that broke down the place to look at)."""
    last, kept = (s3.receipt_of(name) or {}).get("go_on_from"), []
    for f in s3.files_of(name):
        if f.suffix == ".npz":
            if f.name == last:
                kept.append(dict(file=f.name, bytes=f.stat().st_size, sha256=s3.sha256(f)))
            else:
                f.unlink()
    return kept


# --- what the screen says ----------------------------------------------------------------------------------------------------------------------------------------------------

ENDINGS = dict(SAME="격자와 무관 (선 안)", GRID="격자에 달림", SCATTER="흔들림이 큼", HOLD="보류")


def meaning(p, w):
    """What the readings so far say, in words."""
    if w["ending"]:
        return ENDINGS[w["ending"]] + "".join(f"\n    · {q}" for q in w["why"]) + "".join(f"\n    → {q}" for q in w["next"])
    line, out = p["walk"]["lines"]["share"], []
    for k, q in w["grid"].items():
        if q:
            out.append(f"{k}: 12 → 14 칸에서 AM 몫 {q['share']:+.3f} (선 {line:g}) {'선 안' if abs(q['share']) < line else '선을 넘음'} · 고체 몫 {q['solid']:+.4f}")
    for k, q in w["again"].items():
        if q:
            out.append(f"{k}: 반 칸 옮기면 AM 몫 {q['share']:+.3f} (흔들림 · 선 {0.5 * line:g})")
    return "아직 없음 (짝이 하나도 안 찼다)" if not out else "아직 끝이 아니다" + "".join(f"\n    · {q}" for q in out)


def reason(rec):
    """Why a run has ended, in one line: of a run that stopped itself what the engine or the reading said; of a program that died the end of its log."""
    why = " ".join(rec.get("why", "").split())
    said = re.search(r"[A-Z]{2,}(_[A-Z0-9]+)+\b.*", why)
    return said[0].split(" · ")[0][:200] if rec["status"] == "FAILED" and said else why[-200:]


def progress(p, spec, log, pace):
    """(words, hours left) of a run that is being pressed, from the last line of its log; the speed since the engine was last started."""
    text = s3.last_words(log, 1 << 20)
    lines = [m for q in text[max(0, text.rfind(s3.ENGINE_STARTS)):].splitlines() for m in [re.match(r"(\w+) step (\d+) height ([\d.]+) um lid ([-\d.]+) floor ([-\d.]+) GPa .* ([\d.]+) s/step", q)] if m]
    if not lines:
        return "준비 중 (알갱이 놓기 · 셈 준비)", s3.hours_of(p, spec, pace)
    m, first, q = lines[-1], lines[0], p["beds"][key(spec)]
    h, lid = float(m.group(3)), 1e3 * float(m.group(4))
    before = ((s3.receipt_of(s3.ledger(spec["run"])["engine_name"]) or {}).get("parts") or [{}])[-1].get("first_step", int(first.group(2)) - 19) - 1
    n, n1 = int(m.group(2)) - before, int(first.group(2)) - before                   # steps since this start: until the last line, until the first (a run that was cut goes on inside a frame)
    s = (float(m.group(6)) * n - float(first.group(6)) * n1) / (n - n1) if n - n1 >= 980 else 0.0          # without the first frame: it waits for the compiler
    s = s if s > 0 else q["ms"] * pace / 1e3
    knee, end = (q["solid_um"] / (1 - 0.01 * q[k]) for k in ("porosity_at_slow_pct", "porosity_end_pct"))
    fast, slow = q["um_per_step"], q["um_per_step"] * p["lids"]["main"]["slow_factor"]
    holds = m.group(1) == "hold"
    left = q["steps_hold"] / 2 if holds else q["steps_hold"] + max(0.0, h - max(knee, end)) / fast + max(0.0, min(h, knee) - end) / slow
    f = s3.OUT / "clock" / f"{spec['run']}.now.json"
    used = (s3.read(f).get("memory_used_mib") or 0) / 1024 if f.is_file() else 0
    return (f"{'유지 중 (뚜껑이 멈추기를 기다림)' if holds else '누르는 중'} · {int(m.group(2)):,} 걸음 · 높이 {h:.2f} µm · 기공 {100 * (1 - q['solid_um'] / h):.1f} % · 뚜껑 {lid:.0f} MPa · 걸음마다 {1e3 * s:.0f} ms"
            + (f" · 카드 메모리 {used:.1f} GiB" if used else "")), left * s / 3600


def wall(running, todo, cards):
    """Hours until everything is done, when so many cards take what is left one after the other."""
    free = sorted(running + [0.0] * max(0, cards - len(running)))
    for h in todo:
        free[free.index(min(free))] += h
    return max(free)


def status():
    p = s3.plan()
    if s3.of_another_plan():
        print(s3.of_another_plan())
        return 1
    seen = seen_so_far()
    w, pace, running, left = walk(p, seen), s3.measured_pace(p), {}, []
    speed, records = pace or 1.0, [s3.read(f) for f in sorted((s3.OUT / "runs").glob("*.json"))]
    for rec in records:
        if rec["status"] == "RUNNING" and not (s3.newest(rec["run"])[1] / "end.json").exists():
            words, hours = progress(p, rec["spec"], s3.OUT / "logs" / rec["attempts"][-1]["log"], speed)
            quiet = s3.silent_for(s3.newest(rec["run"])[1])
            running[rec["run"]] = f"  {named(rec['run'])} — {words} · 이 런은 약 {hours:.1f} 시간 더" + (f"\n      ⚠ {quiet / 60:.0f} 분째 소식이 없다 — 그 잡이 큐에 없으면 다른 카드가 이어받는다" if quiet > p["pace"]["lost_s"] else "")
            left.append(hours)
    print("\n".join(["도는 것", *running.values()]) if running else "도는 것: 없음")
    got = [(q["run"], s3.reading_of(q["run"])) for q in p["walk"]["runs"] if "share" in seen.get(q["run"], {})]
    print("읽은 것 — 뚜껑이 멈춘 때 침대 안쪽에서 AM 이 지는 몫" + ("" if got else ": 아직 없음"))
    for run, q in got:
        v = q["window"]
        side = lambda k: "–" if v[k] is None else f"{v[k]:.2f}"
        print(f"  {named(run)}   AM 몫 {v['share']:.3f} (뚜껑 {side('am_share_lid')} · 바닥 {side('am_share_floor')}) · 고체 몫 {v['solid']:.4f} · 기공 {v['porosity_pct']:.1f} %")
    print("지금까지의 뜻: " + meaning(p, w))
    for rec in records:
        if rec["status"] in ("FAILED", "CRASHED"):
            print(f"{'스스로 멈춘 런 (다시 하지 않는다)' if rec['status'] == 'FAILED' else '프로그램이 죽은 런 (멈춘 데서 이어 간다)'}: {named(rec['run'])} — {reason(rec)}")
    todo = [q for q in w["runs"] if q["run"] not in running]
    if w["ending"]:
        print("더 시작할 런이 없다 → collect" + (" (도는 것이 끝난 뒤)" if running else ""))
    else:
        print("다음: " + (" / ".join(named(q["run"]) for q in todo) or "없음 (도는 것이 끝나면 끝)"))
        rest = [s3.hours_of(p, q, speed) for q in todo]
        one, two = (wall([sum(left)] if n == 1 else left, rest, n) for n in (1, 2))
        print(f"남은 시간 [추정 · {'잰 빠르기로' if pace else '등록 침대에서 잰 빠르기로'}]: 카드 시간 약 {sum(left) + sum(rest):.0f} 시간 = 카드 하나면 {one:.0f} · 둘이면 {two:.0f} 시간쯤")
    print(f"지금까지 쓴 카드 시간 {sum(a.get('seconds', 0.0) for r in records for a in r['attempts']) / 3600:.1f} (끝난 것만) · 읽은 런 {len(got)} 개 / {len(p['walk']['runs'])}")
    for f in sorted((s3.OUT / "lanes").glob("*.json")):
        q = s3.read(f)
        if q["status"] in ("REFUSED", "WAITING", "STUCK"):
            print(f"  카드 줄 {q['lane']} (job {q['job']}): " + dict(REFUSED="⛔ 시작하지 못함 — ", WAITING="기다리는 중 — ", STUCK="⛔ 멈춤 (세션에 알리기) — ")[q["status"]] + (q["why"] if isinstance(q["why"], str) else "; ".join(q["why"])))
    return 0


def word(said):
    """The start line carries the author's word: the yield value that stage 3 has given, typed by hand.  Nothing starts for another one, or while the plan has none."""
    y = s3.plan()["yield_gpa"]
    if y["mu05"] is None:
        print("⛔ 항복이 비어 있다 — 단계 ③ 의 값이 정해진 뒤 세션이 다시 만든 블록을 붙인다")
        return 1
    try:
        same = float(said) == y["mu05"]
    except ValueError:
        same = False
    if not same:
        print(f"⛔ start 뒤에 단계 ③ 에서 정한 항복 (마찰 0.5 · GPa) 을 적는다.  {'적은 것이 없다' if not said else f'적은 값 {said} 은 이 블록의 값과 다르다'} — 내지 않음")
        return 1
    print(f"✅ 항복 {y['mu05']:g} GPa (마찰 0.5)" + ("" if y["mu00"] is None else f" · {y['mu00']:g} GPa (마찰 0)") + " — 1저자가 적은 값과 같다")
    return 0


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

MINE = (named, walk, press, more_room, tidy, seen_so_far, meaning, status)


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
    if argv[:1] == ["word"]:
        return word(" ".join(argv[1:]))
    return s3.main(argv)
