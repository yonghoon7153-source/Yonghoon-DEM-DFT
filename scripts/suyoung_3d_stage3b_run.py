"""Stage 3b of the Suyoung 3D engine: how much of what the pressed bed of solid electrolyte (SE) misses at 100 and 200 MPa comes from grains of one single size, and how much from the friction?
DEVELOPMENT_DATA_ONLY, physics_result false.

What is asked and how the answer is read: docs/reviews/suyoung_3d_stage3b_realsize_20261230/registration_draft.md.
The jobs, the shared folder, cuts, dead machines, the door, the lid program, the stop rule, the reading of a bed and the tar file are those of stage 3 (scripts/suyoung_3d_stage3_run.py, sealed on
2026-12-24): this file is a guest there.  What differs stands here and takes the place of the function of the same name (take_over).  On the cluster both lie under code/scripts, from the public
repository; the block writes a short s3_run.py into the run folder (the lanes of stage 3 start their children by that name) that hands over to main() here.

  lane NAME, over, status, pack, probe, press RUN      as in stage 3

What is different:
  walk        two runs, no search: the same bed with the friction 0.5 and with 0, each with the yield value that stage 3 found for it.  A run that breaks down is not done again: the
              arithmetic repeats, and so would the stop
  make_bed    grains of five sizes, the same volume of each, the largest placed first
  curve       density at 100 and 200 MPa over the density at 300, by the fixed rule of docs/data/suyoung_3d_stage3_20261229/loading_shape.md; the screen shows it, the judge asks the same function

There is no exclamation mark in this file.
"""
import csv
import hashlib
import math
from pathlib import Path
import sys

import suyoung_3d_stage3_run as s3

ENDINGS = dict(READ="둘 다 읽음", HOLD="보류")
WORDS = dict(five_mu05="다섯 크기 · 마찰 0.5", five_mu00="다섯 크기 · 마찰 0")


def named(run):
    return WORDS.get(run, run)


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


# --- the bed ------------------------------------------------------------------------------------------------------------------------------------------------------------

def radii_of(k):
    """Radii (um), the largest first: every size gets the same share of the volume, in whole grains."""
    import numpy as np
    each = k["aim_um3"] / len(k["sizes_um"])
    many = [int(round(each / (math.pi / 6 * d ** 3))) for d in k["sizes_um"]]
    return np.sort(np.repeat(k["sizes_um"], many) / 2.0)[::-1]


def grains(k, solid, clear=0.02):
    """The grains one after the other at random places without overlap (periodic x, y); refuses when it cannot place all.  Returns centres, radii and the height of the bed (pack.py, 'loose')."""
    import numpy as np
    r, side = radii_of(k), k["side_um"]
    high = float((4 / 3 * math.pi * r ** 3).sum()) / (solid * side * side)
    rng, c, n = np.random.default_rng(k["seed"]), np.empty((len(r), 3)), 0
    for _ in range(4000 * len(r)):
        q = np.array([rng.uniform(0, side), rng.uniform(0, side), rng.uniform(r[n] + clear, high - r[n] - clear)])
        e = c[:n] - q
        e[:, :2] -= side * np.round(e[:, :2] / side)
        if n == 0 or bool(((e ** 2).sum(1) >= (r[:n] + r[n] + clear) ** 2).all()):
            c[n] = q
            n += 1
            if n == len(r):
                return c, r, high
    raise SystemExit(f"REFUSED: only {n} of {len(r)} grains placed")


def pack_sha256(c, r):
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(np.column_stack([c, r])).tobytes()).hexdigest()


def make_bed(eng, p, spec):
    """The bed of a run.  A cell count is per um (stage 3: per grain of 1 um), so clock, stop rule and hold are those of stage 3 step for step."""
    k, cells = p["packs"][spec["pack"]], spec["cells"]
    c, r, high = grains(k, p["start_solid"])
    if not (pack_sha256(c, r) == k["sha256"] and len(r) == k["grains"]):
        raise SystemExit(f"ANOTHER_PACKING: {spec['pack']}: its grains are not where the plan has them")
    bed = eng.bed_from_bodies([eng.Sphere(tuple(q), float(a), 0) for q, a in zip(c, r)], materials=(eng.material_se(sigma_y_gpa=spec["sy"]),), friction=[[spec["mu"]]],
                              box_um=(k["side_um"], k["side_um"], math.ceil(high) + 1), cells_per_um=cells, lid_um=float((c[:, 2] + r).max()) + 0.5 / cells)
    bed.info.update(d_se_um=1.0, place="random", pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=len(c), n_am=0, cells_per_d_se=cells, sizes_um=list(k["sizes_um"]))
    return bed


# --- the shape of the loading curve (loading_shape.md, 1 to 5) ------------------------------------------------------------------------------------------------------------------

def curve(rows, band):
    """rows: the frames of one run in the order of its steps (lid and floor pressure in GPa, porosity as a share, phase).  R(P) = density at P / density at the end: 'a' over the density at the end
    of the hold, 'b' over that when 300 MPa were first reached.  Pressure: (lid + floor) / 2, a running mean over eleven frames.  None: the run did not get there."""
    p = [500.0 * (float(q["p_lid_gpa"]) + float(q["p_floor_gpa"])) for q in rows]
    p = [sum(p[max(0, i - 5):i + 6]) / len(p[max(0, i - 5):i + 6]) for i in range(len(p))]
    d = [1.0 - float(q["porosity"]) for q in rows]
    at = lambda x: next((d[i] for i, v in enumerate(p) if v >= x), None)
    full = at(300) or next((d[i] for i, q in enumerate(rows) if q["phase"] == "hold"), None)
    if None in (full, at(100), at(200)) or not rows[-1]["phase"] == "hold":
        return None
    out = dict(density={str(x): at(x) for x in (50, 100, 150, 200, 250)}, density_300=full, density_end=d[-1], ratio={}, meets={}, pace_per_gpa={})
    for x, (lo, hi) in ((x, band[str(x)]) for x in (100, 200)):
        a, b = at(x) / d[-1], at(x) / full
        out["ratio"][str(x)] = [a, b]
        out["meets"][str(x)] = "in" if max(a, b) >= lo and min(a, b) <= hi else "too loose" if max(a, b) < lo else "too dense"
    e = {100: at(100), 200: at(200), 300: full}
    out["pace_per_gpa"] = {f"{x}-{x + 100}": 10.0 * math.log((1 - e[x]) / (1 - e[x + 100])) for x in (100, 200)}
    return out


def curve_of(p, run):
    """That of a run that was read, else None."""
    rec = s3.ledger(run)
    f = s3.OUT / "curves" / f"{rec['engine_name']}.csv"
    if s3.reading_of(run) is None or not f.is_file():
        return None
    with open(f, newline="") as fh:
        return curve(list(csv.DictReader(fh)), p["walk"]["band"])


def answer(got):
    """got: {run: curve or None}.  Which line of the table in registration_draft.md 3."""
    in_ = {q: bool(v) and all(m == "in" for m in v["meets"].values()) for q, v in got.items()}
    if any(v is None for v in got.values()):
        return "OPEN"
    return "SIZE" if in_["five_mu05"] else "FRICTION" if in_["five_mu00"] else "NEITHER"


ANSWERS = dict(OPEN="아직 정해지지 않음", SIZE="크기를 하나로 둔 탓 — 마찰 0.5 를 그대로 두고, ⑤ 에 크기 분포를 넣을지 여쭘", FRICTION="마찰의 몫이 큼 — 마찰 0.2 로 하나 더 할지 여쭘",
               NEITHER="크기와 마찰로는 안 됨 — 굳어짐이나 시간 항을 여쭘 · ⑤ 의 100 MPa 값에는 표지")


# --- what the screen says ------------------------------------------------------------------------------------------------------------------------------------------------------------

def meaning(p, w):
    if w["ending"]:
        return ENDINGS[w["ending"]] + (" — " + ANSWERS[answer({q["run"]: curve_of(p, q["run"]) for q in p["walk"]["runs"]})] if w["ending"] == "READ" else "") + "".join(f"\n    · {q}" for q in w["why"])
    return "두 런이 다 끝나야 말한다"


def table_words(p, w):
    out = []
    for q in p["walk"]["runs"]:
        got, c = s3.reading_of(q["run"]), curve_of(p, q["run"])
        if got is not None:
            out.append(f"  {named(q['run'])} · 항복 {q['sy']:g}   안쪽 기공 {got['inner_pct']:.2f} %" + ("" if c is None else "".join(f" · R({x}) {min(v):.3f}–{max(v):.3f}" for x, v in c["ratio"].items())))
    return out


def status():
    p = s3.plan()
    if s3.of_another_plan():
        print(s3.of_another_plan())
        return 1
    seen, pace, running, left = seen_so_far(), s3.measured_pace(p), [], 0.0
    w = walk(p, seen)
    for q in p["walk"]["runs"]:
        rec = s3.ledger(q["run"])
        if rec["status"] == "RUNNING" and not (s3.newest(q["run"])[1] / "end.json").exists():
            words, hours = s3.progress(p, q, s3.OUT / "logs" / rec["attempts"][-1]["log"], pace or 1.0)
            quiet = s3.silent_for(s3.newest(q["run"])[1])
            running.append(q["run"])
            left = max(left, hours)
            print(f"도는 것: {named(q['run'])} — {words} · 약 {hours:.1f} 시간 더" + (f"\n      ⚠ {quiet / 60:.0f} 분째 소식이 없다 — 그 잡이 큐에 없으면 다른 카드가 이어받는다" if quiet > p["pace"]["lost_s"] else ""))
    rows = table_words(p, w)
    print("도는 것: 없음") if not running else None
    b = p["walk"]["band"]
    print(f"읽은 것 (실제 가루의 범위 R(100) {b['100'][0]:.3f}–{b['100'][1]:.3f} · R(200) {b['200'][0]:.3f}–{b['200'][1]:.3f})" + ("" if rows else ": 아직 없음"))
    print("\n".join(rows)) if rows else None
    wait = [q for q in w["runs"] if q["run"] not in running]
    if w["ending"]:
        print("지금까지의 뜻: " + meaning(p, w) + "\n더 시작할 런이 없다 → collect")
    elif wait:
        print("다음: " + " / ".join(f"{named(q['run'])} (약 {s3.hours_of(p, q, pace or 1.0):.1f} 시간)" for q in wait))
    for f in sorted((s3.OUT / "lanes").glob("*.json")):
        q = s3.read(f)
        if q["status"] in ("REFUSED", "WAITING", "STUCK"):
            print(f"  카드 줄 {q['lane']} (job {q['job']}): " + dict(REFUSED="⛔ 시작하지 못함 — ", WAITING="기다리는 중 — ", STUCK="⛔ 멈춤 (세션에 알리기) — ")[q["status"]] + (q["why"] if isinstance(q["why"], str) else "; ".join(q["why"])))
    return 0


def tidy(p, spec, name, status):
    """After a run only its last state stays: the grains at the end of the hold, for later questions."""
    last, kept = (s3.receipt_of(name) or {}).get("go_on_from"), []
    for f in s3.files_of(name):
        if f.suffix == ".npz":
            if f.name == last:
                kept.append(dict(file=f.name, bytes=f.stat().st_size, sha256=s3.sha256(f)))
            else:
                f.unlink()
    return kept


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

seen_so_far = s3.seen_so_far
MINE = (named, walk, outlook, make_bed, meaning, table_words, status, tidy)


def take_over(run):
    """From here on the runner of stage 3 works in the folder 'run' and asks the functions above where it would ask its own."""
    run = Path(run).resolve()
    s3.RUN, s3.OUT, s3.CODE = run, run / "out", run / "code"
    s3.BEDS, s3.CLAIMS, s3.ENDINGS = s3.OUT / "beds", s3.OUT / "claims", ENDINGS
    for f in MINE:
        setattr(s3, f.__name__, f)


def main(run, argv=None):
    take_over(run)
    return s3.main(sys.argv[1:] if argv is None else argv)
