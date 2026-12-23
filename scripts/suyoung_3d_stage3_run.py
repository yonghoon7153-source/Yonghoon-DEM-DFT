"""Stage 3 of the Suyoung 3D engine: at which yield value of the solid electrolyte (SE) has a pressed bed of SE alone the porosity of the laboratory?  DEVELOPMENT_DATA_ONLY, physics_result false.

The paste-in block (scripts/make_suyoung_3d_stage3_block.py) writes this file as s3_run.py into the run folder, next to plan.json; the engine of the fixed commit lies under code/.
What is asked, the lines and the endings: docs/reviews/suyoung_3d_stage3_pure_se_20261223/registration_draft.md.

  lane NAME                 one job, one card: takes the next run that may start from the shared folder, again and again, until nothing is left for it.  SIGTERM (the queue sends it
                            before the time is up) goes on to the running bed, which saves its state; the next job goes on from there
  over                      the ending in words; exit code 0: no run is left to start, 7: there is one
  status                    what runs, what was read, what that means, what comes next and how long it may take
  pack OUT.tgz [--partial]  everything but states and frames in one tar file, without the names of this machine
  probe cuda                does Taichi compute on the card?
  press RUN                 one run in a process of its own: press, hold until the lid stands still, read

Which runs may start: walk() alone says it, from what was read so far.  It is a plain function; the judge asks it too.
One run, one lane: every attempt at a run is a folder of its own, out/claims/RUN.1, .2, ..; the disk makes a folder only once.  An attempt ends with end.json.  One whose job has left
the queue without that (a node went down) is taken up again from its last state.  A lane that finds a later attempt at its run was taken for dead: it lets go at once.
A run that breaks down (the engine stops, the target is not reached, the lid does not come to rest) is done once more from the start; its pieces have the ending _2 then.
No failure of the run, and never counted as one: a cut, a machine that went down, a crash of the program (a full disk, a card that gives up): the run goes on from its last state; a lane
that saw a run crash twice leaves it to others and says so.  Nor is too little room for colours or lists: the engine says what it needs, its numbers do not depend on it.
The engine is not changed.  Put around it here: the hold ends when the lid stands still; its servo looks at the mean lid pressure of about the last ten frames, not at the last one
alone; the arithmetic is looked up after Taichi's start; the floor pressure of a frame is handed to the lid program; surface points that left their grain are counted up to the share of
the plan before they stop a run.

There is no exclamation mark in this file: it travels inside a shell block.
"""
import argparse
import getpass
import hashlib
import importlib.metadata
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import time

RUN = Path(__file__).resolve().parent
OUT, CODE = RUN / "out", RUN / "code"
BEDS, CLAIMS = OUT / "beds", OUT / "claims"
CUT, AT_THE_DOOR, NOT_STILL, LEFT = 75, 3, 6, 7     # exit codes: of a lane that was cut, of one that was refused, of a bed whose lid did not come to rest, of 'over' while runs are left
TEXT = (".json", ".csv", ".log", ".out", ".txt")
CURVE = ("steps", "phase", "lid_height_um", "p_lid_gpa", "p_lid_max_gpa", "p_floor_gpa", "porosity", "solid_fraction", "lid_v", "p_inside_gpa", "e_kinetic", "unsolved", "surface_points_lost", "recolourings", "pairs_without_surface_points")


# --- the walk: what has been read so far -> what may start, or how it ends --------------------------------------------------------------------------------------------

CHECK_WORDS = dict(q_cells12="자격 · 격자 12 칸 (작은 상자)", q_cells16="자격 · 격자 16 칸 (작은 상자)", q_side10="자격 · 옆 10 µm (8 칸)", q_side20="자격 · 옆 20 µm (8 칸)", q_height20="자격 · 높이 20 µm (8 칸)",
                   q_slow="자격 · 판 반 속도", q_hold2="자격 · 유지 두 배")


def named(run):
    """The name of a run in words: mu05_y33_p2 -> 마찰 0.5 · 항복 0.33 · 충전 2."""
    a, *b = run.split("_")
    return CHECK_WORDS.get(run) or (f"확인 · 충전 {b[0][1:]}" if a == "confirm" else f"마찰 {int(a[2:]) / 10:g} · 항복 0.{b[0][1:]} · 충전 {b[1][1:]}")


def between(a, pa, b, pb, goal):
    """Yield at which the straight line in log(yield) through (a, pa) and (b, pb) passes the goal, to three figures."""
    return float(f"{a * (b / a) ** (0.5 if pa == pb else (goal - pa) / (pb - pa)):.3g}")


def walk(p, seen):
    """The registered way (registration_draft.md 6 to 8).  p: the plan.  seen: {run: {porosity_pct: inner porosity}} of the runs that were read, {run: {failed: times}} of those that
    broke down.  Returns runs (may start now, most urgent first), ending (None, VALUE, NOT_REACHED, HOLD), why, value_gpa, nearest_gpa, the arms, the confirmation, the checks,
    and last: whatever comes out, no other run will open (but a second try)."""
    w, out = p["walk"], dict(ending=None, why=[], value_gpa=None, nearest_gpa=None, runs=[], last=False, arms={}, confirm=None, checks=[])
    grid, goal = w["grid"], w["goal_pct"]

    def told(run):
        q = seen.get(run, {}).get("porosity_pct")
        return q if isinstance(q, (int, float)) and math.isfinite(q) else None
    broke = lambda run: told(run) is None and seen.get(run, {}).get("failed", 0) >= w["tries"]
    spec = lambda run, pack, sy, **k: dict(dict(run=run, pack=pack, cells=w["cells"], mu=w["mu"], sy=sy, lid="main"), **k)

    def climb(name):
        """One arm: from its start one step at a time, softer when too porous, harder when too dense, until the goal lies between two neighbours."""
        a, mean, each = w["arms"][name], {}, {}
        named = lambda d: {f"{grid[i]:.2f}": q for i, q in sorted(d.items())}
        say = lambda state, **k: dict(k, state=state, mean=named(mean), each=named(each))
        i = grid.index(a["start"])
        while True:
            runs = [spec(f"{name}_y{round(100 * grid[i]):02d}_{q}", q, grid[i], mu=a["mu"]) for q in a["packs"]]
            each[i] = [told(q["run"]) for q in runs]
            if any(broke(q["run"]) for q in runs):
                return say("BROKE", lost=[q["run"] for q in runs if broke(q["run"])])
            if None in each[i]:
                return say("OPEN", runs=[q for q, v in zip(runs, each[i]) if v is None])
            mean[i] = sum(each[i]) / len(runs)
            pairs = [k for k in (i - 1, i) if k in mean and k + 1 in mean]
            wrong = [k for k in pairs if mean[k] - mean[k + 1] > w["fall_pct"]]
            if wrong and a["mu"] == w["mu"]:
                return say("WRONG_WAY", pair=wrong[0])
            around = [k for k in pairs if mean[k] <= goal <= mean[k + 1]]
            if around:
                return say("BETWEEN", pair=around[0])
            if len(mean) >= a["most"]:
                return say("ENOUGH")
            i += -1 if mean[i] > goal else 1
            if not 0 <= i < len(grid):
                return say("END_OF_GRID", soft=i < 0)

    def end(ending, *why):
        out.update(ending=ending, why=list(why), runs=[])
        return out
    fell = lambda a, pa, b, pb: f"항복을 {a:g} 에서 {b:g} GPa 로 키웠는데 기공이 {pa:.2f} 에서 {pb:.2f} % 로 {pa - pb:.2f} %p 내려감 (선 {w['fall_pct']:g})"
    main, zero = (climb(q) for q in w["arms"])
    out["arms"] = dict(zip(w["arms"], (main, zero)))
    also = zero.get("runs", [])
    if main["state"] == "BROKE":
        return end("HOLD", "기술 실패가 다시 해도 남음: " + " / ".join(map(named, main["lost"])))
    if main["state"] == "END_OF_GRID":
        return end("NOT_REACHED", f"격자의 {'무른' if main['soft'] else '단단한'} 끝 {grid[0] if main['soft'] else grid[-1]:.2f} GPa 에서도 평균 기공이 {goal:g} % 보다 {'크다' if main['soft'] else '작다'}")
    if main["state"] == "OPEN":
        out["runs"] = main["runs"] + also
        return out
    k = main["pair"]
    (a, pa), (b, pb) = ((grid[j], main["mean"][f"{grid[j]:.2f}"]) for j in (k, k + 1))
    if main["state"] == "WRONG_WAY":
        return end("HOLD", fell(a, pa, b, pb))
    # the goal lies between a and b: the value, its confirmation with every packing, the checks at the walked point next to it
    value = out["value_gpa"] = between(a, pa, b, pb, goal)
    near = out["nearest_gpa"] = min((a, b), key=lambda q: abs(math.log(q / value)))
    base = f"{next(iter(w['arms']))}_y{round(100 * near):02d}_{w['first']}"
    confirm = [spec(f"confirm_{q}", q, value) for q in w["arms"]["mu05"]["packs"]]
    checks = {q["run"]: spec(q["run"], q["pack"], near, cells=q["cells"], lid=q["lid"], **(dict(of=base) if q["lid"] == "longer" else {})) for q in w["check_runs"]}
    todo, why, got = confirm + also + list(checks.values()), [], [told(q["run"]) for q in confirm]
    if None not in got:
        m, (lo, hi), (least, most) = sum(got) / len(got), w["mean_pct"], w["each_pct"]
        why += [] if lo <= m <= hi else [f"확인: 충전 셋의 평균 {m:.2f} % 가 {lo:g}–{hi:g} % 밖"]
        why += [] if all(least <= q <= most for q in got) else [f"확인: {least:g}–{most:g} % 밖의 충전이 있음 ({' · '.join(f'{q:.2f}' for q in got)} %)"]
        why += [fell(*q) for q in ((a, pa, value, m), (value, m, b, pb)) if q[0] < q[2] and q[1] - q[3] > w["fall_pct"]]
        out["confirm"] = dict(mean=m, each=got, met=not why)
    for name, q in w["checks"].items():
        one, two = (told(base if r == "near" else r) for r in q["runs"])
        d = None if one is None or two is None else two - one
        out["checks"].append(dict(name=name, what=q["what"], line_pct=q["line_pct"], difference_pct=d, met=None if d is None else abs(d) <= q["line_pct"]))
        why += [f"자격 · {q['what']}: 안쪽 기공이 {d:+.2f} %p 다름 (선 {q['line_pct']:g})"] if d is not None and abs(d) > q["line_pct"] else []
    lost = [q["run"] for q in confirm + list(checks.values()) if broke(q["run"])]
    why += ["기술 실패가 다시 해도 남음: " + " / ".join(map(named, lost))] if lost else []
    if why:
        return end("HOLD", *why)
    left = [q for q in todo if told(q["run"]) is None]
    if not left:
        return end("VALUE")
    out.update(runs=left, last=not zero["state"] == "OPEN" or len(zero["mean"]) + 1 >= w["arms"]["mu00"]["most"])
    return out


def outlook(p, seen):
    """The runs still to come if the next answers are as expected (so many points of porosity per step of the grid from the last answer, or from the guess of the registration).  For the time alone."""
    seen, todo, g = {k: dict(v) for k, v in seen.items()}, [], p["walk"]["guess"]
    while True:
        w = walk(p, seen)
        if not w["runs"]:
            return todo
        for q in w["runs"]:
            arm = q["run"].split("_")[0]
            at = {float(y): m for y, m in w["arms"][arm]["mean"].items()} if arm in w["arms"] else {}
            y = min(at, key=lambda s: abs(math.log(s / q["sy"])), default=None)
            y0, m0 = (y, at[y]) if at else (g["yield_gpa"].get(arm, q["sy"]), p["walk"]["goal_pct"])
            near = seen.get(f"mu05_y{round(100 * q['sy']):02d}_{p['walk']['first']}", {}).get("porosity_pct")
            todo.append(q)
            seen[q["run"]] = dict(porosity_pct=near if q["lid"] in ("half", "longer") else m0 + g["pct_per_step"] * math.log(q["sy"] / y0) / math.log(1.22))


# --- when the lid stands still, and what is read then -------------------------------------------------------------------------------------------------------------------

def stands_still(rows, rule):
    """The registered rule over the last rule['steps'] steps of the hold.  rows: [steps of hold so far, mean lid pressure, mean floor pressure of the frame (MPa), porosity at its
    end (%)], the first one for its porosity alone.  Means of lid and of floor each inside the window, the two not further apart than allowed, largest porosity less smallest."""
    to = rows[-1][0]
    start = to - rule["steps"]
    out = dict(met=False, from_step=start, to_step=to)
    if start < rows[0][0]:
        return out
    at = [q for q in rows if q[0] >= start]
    lid, floor = (sum(q[k] for q in at if q[0] > start) / sum(q[0] > start for q in at) for k in (1, 2))
    change, (lo, hi) = max(q[3] for q in at) - min(q[3] for q in at), rule["pressure_mpa"]
    out.update(lid_mpa=lid, floor_mpa=floor, porosity_change_pct=change)
    out["met"] = bool(lo <= lid <= hi and lo <= floor <= hi and abs(lid - floor) <= rule["apart_mpa"] and change <= rule["porosity_pct"] + 1e-12)
    return out


def porosities(z_um, volume_um3, height_um, side_um, cut_um):
    """Porosity of a bed from the heights of its points above the floor and the volume each of them had before the pressing.
    inner: the registered value, between cut_um above the floor and cut_um below the lid.  whole: between floor and lid; solid that a wall lets through counts as solid of the bed.
    The profile (solid by height) has the two cuts among its edges: the inner value can be had from it once more."""
    import numpy as np
    z, v, thick = np.asarray(z_um, float), np.asarray(volume_um3, float), height_um - 2.0 * cut_um
    if not thick > 0:
        raise ValueError(f"a bed of {height_um:.3f} um has nothing left between the cuts")
    n = max(1, round(thick / 0.1))
    edges = np.concatenate([np.linspace(0.0, cut_um, 21)[:-1], np.linspace(cut_um, height_um - cut_um, n + 1)[:-1], np.linspace(height_um - cut_um, height_um, 21)])
    solid, area, total = np.histogram(z, bins=edges, weights=v)[0], side_um ** 2, float(v.sum())
    below, above = float(v[z < 0].sum()), float(v[z > height_um].sum())
    return dict(height_um=float(height_um), inner_pct=100.0 * (1.0 - float(solid[20:20 + n].sum()) / (area * thick)), whole_pct=100.0 * (1.0 - total / (area * height_um)),
                beyond_floor_pct=100.0 * below / total, beyond_lid_pct=100.0 * above / total,
                profile=dict(side_um=float(side_um), cut_um=float(cut_um), edges_um=[round(q, 9) for q in edges.tolist()], solid_um3=[round(q, 9) for q in solid.tolist()], below_floor_um3=below, above_lid_um3=above))


# --- the beds -----------------------------------------------------------------------------------------------------------------------------------------------------------

def grains(n, side_um, seed, solid, d=1.0, clear=0.02):
    """n grains one after the other at random places without overlap (periodic x, y); refuses when it cannot place all.  Returns centres and height (random_pack of se_bed.py)."""
    import numpy as np
    lx = ly = side_um
    lz = n * math.pi / 6 * d ** 3 / (solid * lx * ly)
    rng, P, k = np.random.default_rng(seed), np.empty((n, 3)), 0
    for _ in range(4000 * n):
        q = np.array([rng.uniform(0, lx), rng.uniform(0, ly), rng.uniform(d / 2 + clear, lz - d / 2 - clear)])
        e = P[:k] - q
        e[:, 0] -= lx * np.round(e[:, 0] / lx)
        e[:, 1] -= ly * np.round(e[:, 1] / ly)
        if k == 0 or (e ** 2).sum(1).min() >= (d + clear) ** 2:
            P[k] = q
            k += 1
            if k == n:
                return P, lz
    raise SystemExit(f"REFUSED: only {k} of {n} grains placed")


def pack_sha256(centres):
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(centres).tobytes()).hexdigest()


def make_bed(eng, p, spec):
    k, cells = p["packs"][spec["pack"]], spec["cells"]
    c, height = grains(k["n"], k["side_um"], k["seed"], p["start_solid"])
    if not pack_sha256(c) == k["sha256"]:
        raise SystemExit(f"ANOTHER_PACKING: {spec['pack']}: its grains are not where the plan has them")
    bed = eng.bed_from_bodies([eng.Sphere(tuple(q), 0.5, 0) for q in c], materials=(eng.material_se(sigma_y_gpa=spec["sy"]),), friction=[[spec["mu"]]], box_um=(k["side_um"], k["side_um"], math.ceil(height) + 1),
                              cells_per_um=cells, lid_um=float(c[:, 2].max()) + 0.5 + 0.5 / cells)
    bed.info.update(d_se_um=1.0, place="random", pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=len(c), n_am=0, cells_per_d_se=cells)
    return bed


def engine():
    sys.path.insert(0, str(CODE / "scripts"))
    import suyoung_3d_engine_v2 as eng
    return eng


def fast_math_here():
    """What Taichi has in this process; None where it cannot tell."""
    import taichi as ti
    q = getattr(getattr(ti, "cfg", None), "fast_math", None)
    return None if q is None else bool(q)


def arithmetic(eng):
    """Looks up the arithmetic right after Taichi's start and writes it into every part of the engine's receipts.  A process that was told to compute precisely and finds the
    fast arithmetic on stops there, before its first step."""
    start0, begin0 = eng.start, eng.RunFiles.begin

    def start(*a, **k):
        start0(*a, **k)
        asked = os.environ.get("TI_FAST_MATH")
        if asked and not fast_math_here() is bool(int(asked)):
            raise SystemExit(f"OTHER_ARITHMETIC: asked for with TI_FAST_MATH={asked}, but Taichi computes with fast_math={fast_math_here()}")
    eng.start = start
    eng.RunFiles.begin = lambda self, head, entry: begin0(self, head, dict(entry, fast_math=fast_math_here()))


def count_lost(eng, share):
    """Surface points that have left their grain tell no node anything any more, and they only add up.  The engine stops a run at one in a thousand; up to this share they are counted here and
    the run goes on (a dense bed of pure SE loses about 0.008 % per 1,000 steps of its hold, at 6, 8 and 12 cells; what that does to a bed: trial.md 4-6)."""
    frame0 = eng.Engine.frame

    def frame(self):
        lost, bearable = int(self.n_lost[None]), int(1e-3 * self.n_mark)
        if bearable < lost <= share * self.n_mark:
            self.n_lost[None] = bearable                                             # counted anew in every step
        return dict(frame0(self), surface_points_lost=lost)
    eng.Engine.frame = frame


def hold_until_still(eng, rule, mean_frames, asked_steps=None):
    """The engine's lid program with two changes in the hold.  It ends as soon as the lid stands still (asked_steps: it lasts exactly so long instead, the check of a hold twice as long).
    And its servo, as firm as registered, looks at a running mean of the lid pressure over about mean_frames frames (each new frame counts 1 / mean_frames).  The engine looks at the last
    frame alone (= 1).  That is close to the edge: when the lid is 1 % short and sets out with Mach 1e-4, a solid block answers at once with 1.24 % more, a pressed pilot bed with about
    0.9 % (8 and 12 cells), and with more than 1 % at 4 cells: there the lid began to clatter (trial.md 4).
    What rule and servo look at stands in the state: a run that was cut goes on as if nothing had happened."""
    class Lid(eng.LidSchedule):
        floor = 0.0

        def __init__(self, **k):
            super().__init__(**k)
            self.s.update(rows=[], still=None, slowed=None, early=0, mean=None)

        def update(self, z, p_mean, p_max):
            phase, slow, now_pct = self.s["phase"], self.s["slow"], 100.0 * self.porosity(z)
            super().update(z, p_mean, p_max)
            s = self.s
            if phase == "load":
                if s["slow"] and not slow:
                    s["slowed"] = dict(step=s["load"], lid_mpa=1e3 * p_mean, porosity_pct=now_pct)
                elif not s["slow"] and p_mean >= self.p["slow_at"] * self.p["target_gpa"]:
                    s["early"] += 1                                                  # the old rule "not before the porosity has fallen by 5 points" kept the lid fast
                if s["ended"] == "load":
                    s.update(rows=[[0, None, None, now_pct]], mean=float(p_mean))
            elif phase == "hold":
                s["mean"] = s["p_last"] = s["mean"] + (float(p_mean) - s["mean"]) / mean_frames
                s["rows"] = [q for q in s["rows"] if q[0] >= s["hold"] - rule["steps"]] + [[s["hold"], 1e3 * float(p_mean), 1e3 * float(Lid.floor), now_pct]]
                s["still"] = stands_still(s["rows"], rule)
                if asked_steps is None and s["still"]["met"] and s["phase"] == "hold":
                    self._end("hold")

        def report(self):
            return dict(super().report(), still=self.s["still"], slowed=self.s["slowed"], early=self.s["early"], start_porosity_pct=100.0 * self.porosity0, still_rule=rule, servo_mean_frames=mean_frames, asked_hold_steps=asked_steps)
    frame0 = eng.Engine.frame

    def frame(self):
        out = frame0(self)
        Lid.floor = out["p_floor_gpa"]
        return out
    eng.LidSchedule, eng.Engine.frame = Lid, frame


# --- files ----------------------------------------------------------------------------------------------------------------------------------------------------------------

def read(path):
    """A JSON file.  Another machine may be putting a new one in its place at this very moment, and a shared disk then stumbles for a second: asked again."""
    for left in (4, 3, 2, 1, 0):
        try:
            return json.loads(Path(path).read_text())
        except (OSError, ValueError):
            if not left or not Path(path).exists():
                raise
            time.sleep(0.5)


def write(path, doc):
    """Whole or not at all (several jobs work in one folder)."""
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


def ledger(run):
    f = OUT / "runs" / f"{run}.json"
    return read(f) if f.is_file() else dict(run=run, spec=None, status="NEW", failed=0, engine_name=run, room={}, attempts=[], states=[])


def note(rec):
    write(OUT / "runs" / f"{rec['run']}.json", rec)


def reading_of(run):
    f = OUT / "readings" / f"{run}.json"
    return read(f) if f.is_file() else None


def seen_so_far():
    """What the walk asks for: the porosity of every run that was read, and how often one broke down."""
    out = {}
    for f in sorted((OUT / "runs").glob("*.json")):
        rec = read(f)
        got = reading_of(rec["run"]) if rec["status"] == "DONE" else None
        out[rec["run"]] = dict(failed=rec["failed"], **({} if got is None else dict(porosity_pct=got["inner_pct"])))
    return out


def of_another_plan():
    """What is wrong when out/ holds results of another plan (a newer block pasted over an older run): nothing of the two may be mixed."""
    f = OUT / "plan.sha256"
    if f.is_file() and not f.read_text().strip() == sha256(RUN / "plan.json"):
        return "이 폴더의 out/ 에는 다른 계획으로 낸 결과가 있다 — 폴더의 이름을 바꿔 두고 블록을 다시 붙이기"
    return None


def receipt_of(name):
    f = BEDS / f"{name}.json"
    return read(f) if f.is_file() else None


def files_of(name):
    """Files of one run of the engine (confirm_p1, not confirm_p1_2)."""
    return sorted(f for f in BEDS.glob(f"{name}.*") if re.fullmatch(re.escape(name) + r"\.(json|part\d+\..+)", f.name))


def end_state(name):
    """The state at the end of the hold (of the last part that wrote one)."""
    found = [(int(m.group(1)), f) for f in files_of(name) for m in [re.fullmatch(re.escape(name) + r"\.part(\d+)\.state_end_hold\.npz", f.name)] if m]
    return max(found)[1] if found else None


def frames_of(name):
    """All frames of a run in the order of its steps (read_frames of the engine: of a part that another went on from only those up to that state)."""
    out = []
    for q in receipt_of(name)["parts"]:
        f = BEDS / q["frames"]
        for line in f.read_text().splitlines() if f.is_file() and not q["used_to_step"] == 0 else []:
            try:
                row = json.loads(line)
            except ValueError:
                break
            if q["used_to_step"] is None or row["steps"] <= q["used_to_step"]:
                out.append(row)
    return out


# --- one run, in a process of its own --------------------------------------------------------------------------------------------------------------------------------------

def held(rec):
    """The lid program's report of a run whose hold is over, else None."""
    last = ((rec or {}).get("parts") or [{}])[-1].get("schedule") or {}
    return last if last.get("ended") == "hold" else None


ENGINE_STARTS = "--- the engine starts (its clock too)"                              # in the log of an attempt; it can come twice there: more room was needed


def press(run):
    """Presses the bed of a run (or goes on with it) and reads it when its lid stands still.  Exit codes: 0 read; 3, 4, 5, 128 + n of the engine; 6 the lid did not come to rest."""
    if of_another_plan():                                                            # a newer block was pasted while the job ran
        print(of_another_plan())
        return 2
    p, rec = plan(), ledger(run)
    spec, name = rec["spec"], rec["engine_name"]
    eng, lid, room = engine(), p["lids"]["main" if rec["spec"]["lid"] == "longer" else rec["spec"]["lid"]], dict(p["beds"][f"{spec['pack']}@{spec['cells']}"], **rec["room"])
    arithmetic(eng)
    count_lost(eng, p["lost_share"])
    steps, state, more = p["hold_most"], None, {}
    if spec["lid"] == "longer":                                                      # the hold of another run, as long again
        first = ledger(spec["of"])["engine_name"]
        steps, state, more = 2 * held(receipt_of(first))["steps_hold"], end_state(first), dict(allow_change="the same hold twice as long (check of the registration)")
        if state is None:
            print(f"NO_STATE: the end of the hold of {spec['of']} is not there")
            return 1
    hold_until_still(eng, p["still"], p["servo_mean_frames"], steps if spec["lid"] == "longer" else None)
    bed, before = make_bed(eng, p, spec), receipt_of(name)
    if held(before) is None:
        if before is not None and before.get("go_on_from"):
            state = BEDS / before["go_on_from"]
        else:
            put_aside(name)
        asked = steps * 6 / spec["cells"]                                            # the engine counts a hold in steps of 6 cells per SE
        if not asked == int(asked):
            raise SystemExit(f"HOLD_STEPS: {steps} steps are no whole number of steps at 6 cells")
        print(ENGINE_STARTS, flush=True)
        eng.start(p["arch"], p["threads"], room["pool_gb"])
        try:
            got = eng.run_bed(bed, BEDS, name=name, target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], stop_after="hold", hold_steps=int(asked),
                              damp_hold=p["damp_hold"], state_every_steps=p["state_every_steps"], resume=None if state is None else str(state), **more,
                              engine_options=dict(p["engine"], n_colours=(room["colours"],), list_fraction=room["list_fraction"]))
        except eng.EngineStop as stop:                                               # before the first step: refused, or too few colours for the bed as it is
            print(stop)
            return stop.exit_code
        write(OUT / "clock" / f"{run}.{len(rec['attempts'])}.json", dict(memory_used_mib=memory_used(p["arch"]), steps=got["parts"][-1]["last_step"] - got["parts"][-1]["first_step"] + 1, s_per_step=got["parts"][-1].get("s_per_step")))
        if got["exit_code"]:
            print(got["status"])
            return got["exit_code"]
    signal.signal(signal.SIGTERM, signal.SIG_IGN)                                    # what is left takes a minute
    done = receipt_of(name)
    if spec["lid"] == "longer" or held(done)["still"]["met"]:
        write(OUT / "readings" / f"{run}.json", reading(eng, bed, p, spec, name, done))
        return 0
    q = held(done)["still"]
    print(f"NOT_STILL: after {held(done)['steps_hold']} steps of hold: lid {q.get('lid_mpa', math.nan):.2f}, floor {q.get('floor_mpa', math.nan):.2f} MPa, porosity moved by {q.get('porosity_change_pct', math.nan):.3f} points in the last {p['still']['steps']}")
    return NOT_STILL


def put_aside(name):
    """Leftovers of a start that was killed before its first state: the engine refuses a used name."""
    left = files_of(name)
    if left:
        aside = OUT / "put_aside" / f"{name}.{int(time.time())}.{os.getpid()}"
        aside.mkdir(parents=True)
        for f in left:
            os.replace(f, aside / f.name)


def reading(eng, bed, p, spec, name, rec):
    """The registered reading of a run whose lid stands still, from the state at the end of its hold."""
    import numpy as np
    path, last, report = end_state(name), rec["parts"][-1], held(rec)
    with np.load(path, allow_pickle=False) as st:
        if not str(st["bed"]) == bed.fingerprint(materials=False):
            raise SystemExit(f"STATE_OF_ANOTHER_BED: {path.name}")
        z, height, steps = (st["x"][:, 2].astype(float) - bed.z_floor) * bed.lx_um, (float(st["host"][0]) - bed.z_floor) * bed.lx_um, int(st["host"][1])
    end = next(q for q in reversed(frames_of(name)) if q["steps"] == steps)
    return dict(label=p["label"], physics_result=False, run=spec["run"], spec=spec, engine_name=name, plan_sha256=sha256(RUN / "plan.json"), engine_sha256=last["settings"]["code_sha256"], transfer=last["settings"]["transfer"],
                fast_math=last.get("fast_math"), pack_sha256=rec["bed"]["pack_sha256"], bed_sha256=rec["bed_sha256"], points=rec["points"], steps=steps, steps_load=report["steps_load"], steps_hold=report["steps_hold"],
                still=report["still"], slowed=report["slowed"], early=report["early"], start_porosity_pct=report["start_porosity_pct"], **porosities(z, bed.body_pvol[bed.body] * bed.lx_um ** 3, height, bed.lx_um, p["cut_um"]), solid_fraction=end["solid_fraction"],
                engine_porosity_pct=100.0 * end["porosity"], state=dict(file=path.name, bytes=path.stat().st_size, sha256=sha256(path)), read=now())


def memory_used(arch):
    try:
        return int(card("memory.used")[0]) if arch == "cuda" else None               # the fields are still there; nobody else is on the card
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


# --- one lane: a job with one card --------------------------------------------------------------------------------------------------------------------------------------------

def jobs_there():
    """Numbers of our jobs in the queue; None when the queue does not answer sensibly (this very job must be among them)."""
    try:
        r = subprocess.run(["squeue", "-h", "-u", getpass.getuser(), "-o", "%i"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    ids = set(r.stdout.split())
    return ids if r.returncode == 0 and os.environ.get("SLURM_JOB_ID", "") in ids else None


def newest(run):
    """(number, folder) of the newest attempt at a run; (0, None): nobody has begun it."""
    found = [(int(d.name.rsplit(".", 1)[1]), d) for d in CLAIMS.glob(f"{run}.*") if d.name.rsplit(".", 1)[1].isdigit()]
    return max(found, default=(0, None))


def silent_for(d):
    """Seconds since the last sign of life of an attempt, by the clock of the disk (machines may disagree about the time)."""
    probe, beat = CLAIMS / f".clock.{os.getpid()}", d / "beat"
    probe.touch()
    t = probe.stat().st_mtime
    probe.unlink()
    return t - (beat if beat.exists() else d).stat().st_mtime


def stands(p, run, ids):
    """(number of the newest attempt at a run, how it stands): NEW, RUNNING, LOST (its job is gone and wrote no end), or the end it wrote: DONE, CUT, CRASHED, FAILED."""
    k, d = newest(run)
    if d is None:
        return 0, "NEW"
    if (d / "end.json").exists():
        return k, read(d / "end.json")["status"]
    job = read(d / "who.json").get("job") if (d / "who.json").exists() else None
    if ids is not None and job:
        return k, "RUNNING" if job in ids else "LOST"
    return k, "LOST" if silent_for(d) > p["pace"]["lost_s"] else "RUNNING"


def take(run, k, lane):
    """The k-th attempt at a run for this lane, or None when another was quicker."""
    d = CLAIMS / f"{run}.{k}"
    CLAIMS.mkdir(parents=True, exist_ok=True)
    try:
        d.mkdir()
    except FileExistsError:
        return None
    write(d / "who.json", dict(lane=lane, job=os.environ.get("SLURM_JOB_ID"), time=now()))
    (d / "beat").touch()
    return d


def pick(p, lane, crashed):
    """What this lane does next: (TAKE, run, number, folder, how the attempt before stands), (WAIT, words), (GO, words) or (STUCK, words).  crashed: {run: times} in the hands of this lane."""
    w, ids = walk(p, seen_so_far()), jobs_there()
    if w["ending"]:
        return "GO", "끝: " + w["ending"]
    room = shutil.disk_usage(RUN).free / 1e9
    if room < p["disk_gb"]:
        return "STUCK", f"디스크에 {room:.0f} GB 만 남음 ({p['disk_gb']} GB 가 있어야 런 하나를 시작한다)"
    free, busy, left = [], [], []
    for i, spec in enumerate(w["runs"]):
        k, how = stands(p, spec["run"], ids)
        if how == "RUNNING":
            busy.append(spec["run"])
        elif crashed.get(spec["run"], 0) >= 2:
            left.append(spec["run"])
        else:                                                                        # what was cut or lost first: a part of it is done already
            free.append((not how in ("CUT", "LOST", "CRASHED"), i, k + 1, how, spec))
    for _, _, k, how, spec in sorted(free, key=lambda q: q[:2]):
        if how == "DONE":                                                            # its reading is on the way to this machine, or was lost: ask once more in a moment
            time.sleep(min(5.0, p["pace"]["poll_s"]))
            if spec["run"] in {q for q, v in seen_so_far().items() if "porosity_pct" in v}:
                return "WAIT", f"값이 막 들어왔다: {named(spec['run'])}"
        d = take(spec["run"], k, lane)
        if d is not None:
            return "TAKE", spec, k, d, how
    if left and not busy and not free:
        return "STUCK", "프로그램이 두 번 죽은 런만 남음: " + " / ".join(map(named, left))
    return ("GO", "남은 런은 모두 다른 카드가 돌고 있다") if w["last"] and busy else ("WAIT", "다른 카드가 끝나야 다음 런이 정해진다: " + " / ".join(map(named, busy)))


def more_room(message, rec):
    """After exit code 4 the engine says what it needs; the same run goes on with more of it (its numbers do not depend on the room).  False: nothing to do."""
    m = re.search(r"list_fraction ([\d.]+) at least, it was ([\d.]+)", message)
    if m:
        rec["room"]["list_fraction"] = round(max(1.3 * float(m.group(1)), 1.3 * float(m.group(2))), 2)
        return True
    m = re.search(r"COLOURS_NOT_ENOUGH: needed now SE (\d+); there (\d+)", message)
    if m:
        rec["room"]["colours"] = max(int(m.group(1)), int(m.group(2))) + 2
    return bool(m)


def last_words(log, n=4000):
    f = Path(log)
    if not f.is_file():
        return ""
    with open(f, "rb") as fh:
        fh.seek(0, 2)
        fh.seek(max(0, fh.tell() - n))
        return fh.read().decode("utf-8", "replace")


def attempt(p, spec, k, d, came, child):
    """One attempt at a run: to its reading, to a failure, to a crash, to the signal, or until another lane has taken the run over.  Returns how it ended."""
    run, rec = spec["run"], ledger(spec["run"])
    if rec["spec"] not in (None, spec):
        raise RuntimeError(f"{run}: the walk asks for {spec}, begun as {rec['spec']}")
    rec.update(spec=spec, status="RUNNING")
    env = dict(os.environ, **p["env"])
    for folder in ("logs", "beds", "clock", "readings", "curves"):
        (OUT / folder).mkdir(parents=True, exist_ok=True)
    status, why = "CRASHED", "asked for more room again and again"
    for _ in range(8):
        log = OUT / "logs" / f"{run}.{len(rec['attempts']) + 1}.log"
        rec["attempts"].append(dict(claim=k, job=os.environ.get("SLURM_JOB_ID"), started=now(), log=log.name, engine_name=rec["engine_name"]))
        note(rec)
        t0 = time.monotonic()
        with open(log, "wb") as fh:
            child[0] = subprocess.Popen([sys.executable, "-B", "s3_run.py", "press", run], cwd=RUN, env=env, stdout=fh, stderr=subprocess.STDOUT)
        if came:                                                                     # the signal came while the process was being made
            child[0].send_signal(signal.SIGTERM)
        while True:
            try:
                code = child[0].wait(p["pace"]["beat_s"])
                break
            except subprocess.TimeoutExpired:
                try:
                    (d / "beat").touch()
                    gone = (CLAIMS / f"{run}.{k + 1}").exists()
                except OSError:                                                      # the shared disk stumbles: next time
                    gone = False
                if gone:                                                             # this lane was taken for dead: the run belongs to another one now
                    child[0].kill()
                    child[0].wait()
                    child[0] = None
                    print(f"[{now()}] {run}: another lane has taken it over", flush=True)
                    return "TAKEN"
        child[0] = None
        rec["attempts"][-1].update(ended=now(), seconds=round(time.monotonic() - t0, 1), exit_code=code, cut=bool(came))
        said = ((receipt_of(rec["engine_name"]) or {}).get("status") or "") + " " + last_words(log)
        if code == 0 and reading_of(run) is not None:
            status, why = "DONE", ""
            break
        if came and not code == 0:
            status, why = "CUT", ""
            break
        if not (code == 4 and more_room(said, rec)):
            told = (receipt_of(rec["engine_name"]) or {}).get("status") or ""
            why = " · ".join(q for q in ("" if told in ("OK", "RUNNING") else told, last_words(log, 600).strip()[-300:]) if q) or f"exit code {code}"
            status = "FAILED" if code in (3, 5, NOT_STILL) else "CRASHED"
            break
    rec["attempts"][-1].update(status=status, why=why)
    if status == "FAILED":
        rec["failed"] += 1
    if status in ("DONE", "FAILED") and receipt_of(rec["engine_name"]) is not None:
        write(OUT / "curves" / f"{rec['engine_name']}.csv", curve_text(frames_of(rec["engine_name"])))
        rec["states"] = [q for q in rec["states"] if (BEDS / q["file"]).exists()] + tidy(p, spec, rec["engine_name"], status)
    if status == "FAILED" and rec["failed"] < p["walk"]["tries"]:
        rec.update(engine_name=f"{run}_{rec['failed'] + 1}")
    rec.update(status=status, why=why)
    note(rec)
    write(d / "end.json", dict(status=status, time=now(), job=os.environ.get("SLURM_JOB_ID")))
    print(f"[{now()}] {run}: {status} {why[:200]}", flush=True)
    return status


def curve_text(frames):
    """The frames in short, one line each: what the judge needs of them."""
    cell = lambda q: "" if q is None else f"{q:.9g}" if isinstance(q, float) else str(q)
    return "\n".join([",".join(CURVE)] + [",".join(cell(q[k]) for k in CURVE) for q in frames]) + "\n"


def tidy(p, spec, name, status):
    """After a run: of its states only the one at the end of the hold stays, where it is needed again (the first packing on the way, for the longer hold; the confirmation); of a failed one the last."""
    keep = status == "FAILED" or spec["run"].startswith("confirm") or (spec["run"].startswith("mu05") and spec["pack"] == p["walk"]["first"])
    last, kept = (receipt_of(name) or {}).get("go_on_from"), []
    for f in files_of(name):
        if f.suffix == ".npz":
            if keep and f.name == last:
                kept.append(dict(file=f.name, bytes=f.stat().st_size, sha256=sha256(f)))
            else:
                f.unlink()
    return kept


def lane(name):
    p, came, child = plan(), [], [None]

    def on_signal(number, _):
        came.append(number)
        if child[0] is not None and child[0].poll() is None:
            child[0].send_signal(signal.SIGTERM)
    for s in (signal.SIGTERM, signal.SIGINT):
        signal.signal(s, on_signal)
    record = lambda status, **k: write(OUT / "lanes" / f"{name}.json", dict(lane=name, job=os.environ.get("SLURM_JOB_ID"), time=now(), status=status, **k))
    if of_another_plan():
        print("REFUSED: " + of_another_plan(), flush=True)
        return AT_THE_DOOR
    if walk(p, seen_so_far())["ending"]:
        print("nothing left to do: " + walk(p, seen_so_far())["ending"], flush=True)
        return 0
    record("AT_THE_DOOR")
    bad = door(p, name)
    if bad:
        record("REFUSED", why=bad)
        print("REFUSED: " + "; ".join(bad), flush=True)
        return AT_THE_DOOR
    waited, why, stuck, crashed = 0.0, "신호를 받음", False, {}
    while not came:
        got = pick(p, name, crashed)
        if got[0] in ("GO", "STUCK"):
            why, stuck = got[1], got[0] == "STUCK"
            break
        if got[0] == "WAIT":
            record("WAITING", why=got[1], waited_s=round(waited))
            t0 = time.monotonic()
            while not came and time.monotonic() - t0 < p["pace"]["poll_s"]:
                time.sleep(0.2)
            waited += time.monotonic() - t0
            continue
        _, spec, k, d, how = got
        record("RUNNING", run=spec["run"], attempt=k, waited_s=round(waited))
        print(f"[{now()}] {spec['run']}: attempt {k}" + (f" (the one before: {how})" if not how == "NEW" else ""), flush=True)
        if attempt(p, spec, k, d, came, child) == "CRASHED":
            crashed[spec["run"]] = crashed.get(spec["run"], 0) + 1
    record("STUCK" if stuck else "CUT" if came else "DONE", why=why, waited_s=round(waited))
    print(f"[{now()}] lane {name}: {'stuck' if stuck else 'cut' if came else 'done'} · {why} · waited {waited / 60:.1f} min", flush=True)
    return 1 if stuck else CUT if came else 0


# --- the door ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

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


def card(query):
    """Words of nvidia-smi about the one card of this job."""
    cards = [q for q in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if q]
    r = subprocess.run(["nvidia-smi", "-i", cards[0], f"--query-gpu={query}", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=60)
    return [q.strip() for q in r.stdout.strip().splitlines()[0].split(",")]


def door(p, name):
    """What must be right before the first run: code, versions, one card, and that the card is really used (Taichi quietly takes the processor when it finds none)."""
    arch, bad, seen = p["arch"], [], dict(lane=name, job=os.environ.get("SLURM_JOB_ID"), time=now(), arch_wanted=p["arch"])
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
                row = card("name,driver_version,memory.total,memory.free")
                seen["card"] = dict(name=row[0], driver=row[1], memory_total_mib=int(row[2]), memory_free_mib=int(row[3]))
                if seen["card"]["memory_free_mib"] < p["memory_mib"]:
                    bad.append(f"{row[3]} MiB free on the card, {p['memory_mib']} wanted")
            except (OSError, ValueError, IndexError, subprocess.SubprocessError) as exc:
                seen["card"] = f"not known: {type(exc).__name__}"
    if not bad:
        r = subprocess.run([sys.executable, "-B", "s3_run.py", "probe", arch], capture_output=True, text=True, cwd=RUN)
        m = re.search(r"^PROBE (.*)$", r.stdout, re.M)
        seen["probe"] = json.loads(m.group(1)) if m else r.stderr.strip()[-400:]
        if not m or not (seen["probe"]["arch"] == ("cuda" if arch == "cuda" else "x64") and seen["probe"]["svd_error"] < 1e-4 and seen["probe"]["sum"] == 499500.0):
            bad.append(f"Taichi does not compute on '{arch}': {seen['probe']}")
    seen["ok"], seen["trouble"] = not bad, bad
    write(OUT / "plan.sha256", sha256(RUN / "plan.json") + "\n")
    write(OUT / f"door.{name}.json", seen)
    write(RUN / f".hosts.{name}.{os.environ.get('SLURM_JOB_ID')}", socket.gethostname() + "\n")        # never packed: only to take the name out of the texts
    return bad


# --- what the screen says ------------------------------------------------------------------------------------------------------------------------------------------------------------

def in_full(spec):
    """The name of a run and the yield it takes, where the name does not say it."""
    return named(spec["run"]) + ("" if spec["run"].startswith("mu") else f" · 항복 {spec['sy']:g}")


def hours_of(p, spec, pace=1.0):
    """Hours of a whole run: the steps of the plan (its table) x its time per step; pace: how much slower than the plan the runs so far were."""
    q = p["beds"][f"{spec['pack']}@{spec['cells']}"]
    steps = q["steps_hold"] if spec["lid"] == "longer" else q["steps_load"] + q["steps_hold"] + (q["steps_half_more"] if spec["lid"] == "half" else 0)
    return steps * q["ms"] * pace / 3.6e6


def measured_pace(p):
    """Seconds spent / seconds of the plan, over the runs that were read; None: none yet."""
    spent = expected = 0.0
    for f in sorted((OUT / "readings").glob("*.json")):
        q, rec = read(f), ledger(f.stem)
        steps = q["steps_hold"] // 2 if q["spec"]["lid"] == "longer" else q["steps"]
        spent += sum(a.get("seconds", 0.0) for a in rec["attempts"] if a["engine_name"] == q["engine_name"])
        expected += steps * p["beds"][f"{q['spec']['pack']}@{q['spec']['cells']}"]["ms"] / 1e3
    return spent / expected if expected else None


def progress(p, spec, log, pace):
    """(words, hours left) of a run that is being pressed, from the last line of its log; the speed since the engine was last started."""
    text = last_words(log, 1 << 20)
    lines = [m for q in text[max(0, text.rfind(ENGINE_STARTS)):].splitlines() for m in [re.match(r"(\w+) step (\d+) height ([\d.]+) um lid ([-\d.]+) floor ([-\d.]+) GPa .* ([\d.]+) s/step", q)] if m]
    if not lines:
        return "준비 중 (알갱이 놓기 · 셈 준비)", hours_of(p, spec, pace)
    m, first = lines[-1], lines[0]
    q, k = p["beds"][f"{spec['pack']}@{spec['cells']}"], p["packs"][spec["pack"]]
    solid = k["n"] * math.pi / 6 / k["side_um"] ** 2
    h, lid, n = float(m.group(3)), 1e3 * float(m.group(4)), int(m.group(2)) - int(first.group(2)) + 20
    s = q["ms"] * pace / 1e3 if n < 1000 else (float(m.group(6)) * n - float(first.group(6)) * 20) / (n - 20)          # without the first frame: it waits for the compiler
    per_step = p["lids"]["half" if spec["lid"] == "half" else "main"]
    fast, slow = (0.2 / spec["cells"] * per_step["mach"] * f for f in (1.0, per_step["slow_factor"]))
    end, knee = solid / (1 - p["walk"]["goal_pct"] / 100), solid / (1 - q["porosity_at_slow_pct"] / 100)
    left = q["steps_hold"] if m.group(1) == "hold" else q["steps_hold"] + max(0.0, h - max(knee, end)) / fast + max(0.0, min(h, knee) - end) / slow
    what = "유지 중 (뚜껑이 멈추기를 기다림)" if m.group(1) == "hold" else "누르는 중"
    return f"{what} · {int(m.group(2)):,} 걸음 · 높이 {h:.2f} µm · 기공 {100 * (1 - solid / h):.1f} % · 뚜껑 {lid:.0f} MPa · 걸음마다 {1e3 * s:.0f} ms", left * s / 3600


ENDINGS = dict(VALUE="값 있음", NOT_REACHED="창에 못 닿음", HOLD="보류")


def table_words(p, w):
    """What was read on the way, one line per yield."""
    out = []
    for arm, words in zip(p["walk"]["arms"], ("마찰 0.5", "마찰 0  ")):
        for y, each in w["arms"][arm]["each"].items():
            if any(q is not None for q in each):
                mean = w["arms"][arm]["mean"].get(y)
                out.append(f"  {words} · 항복 {y}   " + " · ".join("–" if q is None else f"{q:.2f}" for q in each) + (f"  → 평균 {mean:.2f}" if mean is not None and len(each) > 1 else ""))
    return out


def meaning(p, w):
    """What the readings so far say, in words."""
    goal, a = p["walk"]["goal_pct"], w["arms"]["mu05"]
    if w["ending"]:
        return ENDINGS[w["ending"]] + (f" — 항복 {w['value_gpa']:g} GPa" if w["ending"] == "VALUE" else "") + "".join(f"\n    · {q}" for q in w["why"])
    if w["value_gpa"] is not None:
        done = "" if w["confirm"] is None else f" · 확인 평균 {w['confirm']['mean']:.2f} %"
        return f"{goal:g} % 가 두 점 사이에 들었다 → 곧게 이은 값 {w['value_gpa']:g} GPa{done} · 자격은 {w['nearest_gpa']:g} GPa 에서"
    if not a["mean"]:
        return "아직 없음"
    y, m = (list(a["mean"].items())[0 if list(a["mean"].values())[0] > goal else -1])
    return f"항복 {y} 에서 평균 {m:.2f} % — {goal:g} % 보다 {'커서 한 칸 무르게' if m > goal else '작아서 한 칸 단단하게'} 간다"


def status():
    p = plan()
    if of_another_plan():
        print(of_another_plan())
        return 1
    seen, ids = seen_so_far(), None
    w, pace, running, left = walk(p, seen), measured_pace(p), [], 0.0
    speed = pace or 1.0
    for f in sorted((OUT / "runs").glob("*.json")):
        rec = read(f)
        if rec["status"] == "RUNNING" and not (newest(rec["run"])[1] / "end.json").exists():
            words, hours = progress(p, rec["spec"], OUT / "logs" / rec["attempts"][-1]["log"], speed)
            quiet = silent_for(newest(rec["run"])[1])
            running.append((rec["run"], f"  {in_full(rec['spec'])} — {words} · 이 런은 약 {hours:.1f} 시간 더" + (f"\n      ⚠ {quiet / 60:.0f} 분째 소식이 없다 — 그 잡이 큐에 없으면 다른 카드가 이어받는다" if quiet > p["pace"]["lost_s"] else "")))
            left += hours
    print("도는 것" + ("" if running else ": 없음"))
    print("\n".join(q for _, q in running)) if running else None
    rows = table_words(p, w)
    print(f"읽은 것 — 안쪽 기공 % (충전 1 · 2 · 3) · 찾는 값 {p['walk']['goal_pct']:g}" + ("" if rows else ": 아직 없음"))
    print("\n".join(rows)) if rows else None
    if w["confirm"] or any(q["met"] is not None for q in w["checks"]):
        if w["confirm"]:
            print(f"  확인 · 항복 {w['value_gpa']:g}   " + " · ".join(f"{q:.2f}" for q in w["confirm"]["each"]) + f"  → 평균 {w['confirm']['mean']:.2f}")
        for q in w["checks"]:
            if q["met"] is not None:
                print(f"  자격 · {q['what']}: 차 {q['difference_pct']:+.2f} %p (선 {q['line_pct']:g}) {'✅' if q['met'] else '⛔'}")
    print("지금까지의 뜻: " + meaning(p, w))
    broke = [f"{named(q)} ({v['failed']} 번)" for q, v in seen.items() if v["failed"]]
    if broke:
        print("스스로 멈춘 런: " + " / ".join(broke) + " — 한 번은 저절로 다시 한다")
    names = {q for q, _ in running}
    now_ = [q for q in w["runs"] if q["run"] not in names]
    if not w["ending"]:
        print("다음: " + (" / ".join(in_full(q) for q in now_[:4]) + (f" · 그 밖에 {len(now_) - 4} 개" if len(now_) > 4 else "") if now_ else "도는 것이 끝나야 정해진다"))
        left += sum(hours_of(p, q, speed) for q in outlook(p, seen) if q["run"] not in names)
        print(f"남은 시간 [추정 · {'잰 빠르기로' if pace else '등록 침대에서 잰 빠르기로'} · 걷기가 짐작대로 끝날 때]: 카드 시간 약 {left:.0f} 시간 = 카드 하나면 {left:.0f} · 둘이면 {left / 2:.0f} · 셋이면 {left / 3:.0f} 시간쯤")
    else:
        print("더 시작할 런이 없다 → collect" + (" (도는 것이 끝난 뒤)" if running else ""))
    spent = sum(a.get("seconds", 0.0) for f in (OUT / "runs").glob("*.json") for a in read(f)["attempts"])
    print(f"지금까지 쓴 카드 시간 {spent / 3600:.1f} (끝난 것만) · 읽은 런 {sum('porosity_pct' in v for v in seen.values())} 개")
    for f in sorted((OUT / "lanes").glob("*.json")):
        q = read(f)
        if q["status"] in ("REFUSED", "WAITING", "STUCK"):
            print(f"  카드 줄 {q['lane']} (job {q['job']}): " + dict(REFUSED="⛔ 시작하지 못함 — ", WAITING="기다리는 중 — ", STUCK="⛔ 멈춤 (세션에 알리기) — ")[q["status"]] + (q["why"] if isinstance(q["why"], str) else "; ".join(q["why"])))
    return 0


# --- bringing it home ------------------------------------------------------------------------------------------------------------------------------------------------------------------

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
    w = walk(p, seen_so_far())
    if not w["ending"] and not partial:
        print("NOT_FINISHED (덜 끝남): 아직 돌 런이 있다 — " + " / ".join(named(q["run"]) for q in w["runs"]))
        return 1
    words, files = machine_names(), {}
    for f in sorted(OUT.rglob("*")) + sorted((RUN / "logs").glob("*.out")) + [RUN / "sacct.txt", RUN / "jobs.txt", RUN / "plan.json"]:
        if f.is_file() and f.suffix in TEXT and "put_aside" not in f.parts:
            text = f.read_text(errors="replace")
            files[str(f.relative_to(RUN))] = text if f.name == "plan.json" else clean(text, words)
    stay = [dict(file=f.name, bytes=f.stat().st_size) for f in sorted(BEDS.glob("*")) if f.suffix in (".npz", ".jsonl")]
    files["MANIFEST.json"] = json.dumps(dict(label=p["label"], physics_result=False, stage=p["stage"], made=now(), complete=bool(w["ending"]), ending=w["ending"], plan_sha256=sha256(RUN / "plan.json"), runner_sha256=sha256(__file__),
                                             left_on_the_server=stay), indent=1) + "\n"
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
    print(f"PACKED {Path(target).name} · 파일 {len(files)} 개 · {Path(target).stat().st_size / 1e6:.1f} MB · sha256 {sha256(target)} · " + (f"끝: {ENDINGS[w['ending']]}" if w["ending"] else "덜 끝남 (중간 묶음)"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lane").add_argument("name")
    sub.add_parser("over")
    sub.add_parser("status")
    q = sub.add_parser("pack")
    q.add_argument("target")
    q.add_argument("--partial", action="store_true")
    sub.add_parser("probe").add_argument("arch", choices=("cuda", "cpu"))
    sub.add_parser("press").add_argument("run")
    a = ap.parse_args(argv)
    if a.cmd == "lane":
        return lane(a.name)
    if a.cmd == "over":
        if of_another_plan():
            print("⛔ " + of_another_plan())
            return 2
        w = walk(plan(), seen_so_far())
        print(meaning(plan(), w) if w["ending"] else "남은 런이 있다")
        return 0 if w["ending"] else LEFT
    if a.cmd == "status":
        return status()
    if a.cmd == "pack":
        return pack(a.target, a.partial)
    if a.cmd == "probe":
        return probe(a.arch)
    return press(a.run)


if __name__ == "__main__":
    sys.exit(main())
