"""Stage 4b of the Suyoung 3D engine: the yield value once more on the grid of 8 cells, and what another yield changes in a bed with active material (AM).
DEVELOPMENT_DATA_ONLY, physics_result false.

What is asked and how the answer is read: docs/reviews/suyoung_3d_stage4b_yield8_20261231/registration.md.  The sealed registration of stage 4 asks for it (its section 4).
The jobs, the shared folder, cuts, dead machines, the door and the tar file are those of stage 3 (scripts/suyoung_3d_stage3_run.py, sealed on 2026-12-24): this file is a guest there, as that of
stage 3b.  Two runs, the second after the first; each is pressed and read by the runner of its own stage, unchanged:
  p1_c8      the bed q_side10 of stage 3 (pure SE) with another yield              make_bed, press and reading of stage 3
  s202_c8    the bed s202_c8 of stage 4 with the yield that the first run gives    those of stage 4 (scripts/suyoung_3d_stage4_run.py)
What both need stands at the top of the plan, what only one of them knows under "of": plan() lays that over the top in the process that presses.

  lane NAME, over, status, pack, probe, press RUN      as in stage 3

There is no exclamation mark in this file.
"""
import math
from pathlib import Path
import sys

import suyoung_3d_stage3_run as s3
import suyoung_3d_stage4_run as s4

ENDINGS = dict(READ="둘 다 읽음", FAR="첫 런의 기공이 표적에서 멀다", HOLD="보류")
NAMES = dict(p1_c8="순수 전해질 · 8 칸", s202_c8="복합 s202 · 8 칸")
PLAN, PRESS, MORE_ROOM = s3.plan, dict(se=s3.press, am=s4.press), dict(se=s3.more_room, am=s4.more_room)
PRESSED = [None]                                    # the kind of the run that this process presses: se or am


def named(run):
    return NAMES.get(run, run)


def of_kind(p, kind):
    return dict(p, **p["of"][kind])


def plan():
    return of_kind(PLAN(), PRESSED[0]) if PRESSED[0] else PLAN()


# --- which run may start, and with which yield --------------------------------------------------------------------------------------------------------------------------

def is_read(q):
    v = (q or {}).get("porosity_pct")
    return isinstance(v, (int, float)) and math.isfinite(v)


def refit(w, porosity_pct):
    """The yield at which the bed of pure SE has the goal on 8 cells: on the straight line through the run that stage 3 has read and the first one here."""
    a, sy = w["known"], w["runs"][0]["sy"]
    return round(a["sy"] + (sy - a["sy"]) * (w["goal_pct"] - a["porosity_pct"]) / (porosity_pct - a["porosity_pct"]), 3)


def walk(p, seen):
    """What may start now, or how it ends.  seen: {run: {porosity_pct}} of the runs that were read, {run: {failed: times}} of those that broke down.  The keys are those stage 3 asks for."""
    w = p["walk"]
    first, second = w["runs"]
    broke = [q["run"] for q in w["runs"] if not is_read(seen.get(q["run"])) and seen.get(q["run"], {}).get("failed", 0) >= w["tries"]]
    runs, ending, value = [], None, None
    if is_read(seen.get(first["run"])):
        got = seen[first["run"]]["porosity_pct"]
        if abs(got - w["goal_pct"]) > w["near_pct"]:
            ending = "FAR"
        else:
            value = refit(w, got)
            runs = [] if is_read(seen.get(second["run"])) else [dict(second, sy=value)]
    else:
        runs = [dict(first)]
    runs = [q for q in runs if q["run"] not in broke]
    ending = ending or (None if runs else "HOLD" if broke else "READ")
    why = ["스스로 멈춘 런: " + " / ".join(map(named, broke))] if broke else []
    return dict(ending=ending, why=why, runs=runs, last=value is not None, value_gpa=value, confirm=None, checks=[], arms={})


def outlook(p, seen):
    return walk(p, seen)["runs"]


def seen_so_far():
    """What the walk asks for: the porosity of every run that was read (each stage has its own word for it), and how often one broke down."""
    out = {}
    for f in sorted((s3.OUT / "runs").glob("*.json")):
        rec = s3.read(f)
        got = s3.reading_of(rec["run"]) if rec["status"] == "DONE" else None
        out[rec["run"]] = dict(failed=rec["failed"], **({} if got is None else dict(porosity_pct=got["inner_pct"] if "inner_pct" in got else got["window"]["porosity_pct"])))
    return out


# --- one run, in a process of its own: each by the runner of its stage --------------------------------------------------------------------------------------------------------

def press(run):
    PRESSED[0] = s3.ledger(run)["spec"]["kind"]
    return PRESS[PRESSED[0]](run)


def more_room(message, rec):
    return MORE_ROOM[rec["spec"]["kind"]](message, rec)


# --- what the screen says ------------------------------------------------------------------------------------------------------------------------------------------------------------

def against(p):
    """How far the second run lies from the same bed with the yield of stage 3: (share, solid), each new - old; None before it is read."""
    got, old = s3.reading_of(p["walk"]["runs"][1]["run"]), p["walk"]["beside"]["s202_c8"]
    return None if got is None else tuple(got["window"][k] - old[k] for k in ("share", "solid"))


def table_words(p, w):
    first, second = (q["run"] for q in p["walk"]["runs"])
    one, two, out, a = s3.reading_of(first), s3.reading_of(second), [], p["walk"]["known"]
    if one is not None:
        out.append(f"  {named(first)}   항복 {a['sy']:g} → 안쪽 기공 {a['porosity_pct']:.2f} % (단계 ③) · 항복 {one['spec']['sy']:g} → {one['inner_pct']:.2f} %"
                   + (f"  → {p['walk']['goal_pct']:g} % 가 되는 항복 {w['value_gpa']:g} GPa" if w["value_gpa"] is not None else ""))
    if two is not None:
        rows = [(f"항복 {two['spec']['sy']:g} · 8 칸", two["window"])] + [(q["words"], q) for q in p["walk"]["beside"].values()]
        out += [f"  {named(second).split(' · ')[0]} · {words}   활물질의 몫 {q['share']:.3f} · 고체 몫 {q['solid']:.4f} · 기공 {q['porosity_pct']:.1f} %" for words, q in rows]
    return out


def meaning(p, w):
    if not w["ending"]:
        return "두 런이 다 끝나야 말한다" if w["value_gpa"] is None else f"8 칸에서 다시 맞춘 항복 {w['value_gpa']:g} GPa → 복합 침대를 그 값으로 한 번"
    words = ENDINGS[w["ending"]]
    if w["ending"] == "READ":
        apart, lines = against(p), p["walk"]["lines"]
        over = [f"{k} {d:+.{n}f} (선 {lines[q]:g})" for k, q, d, n in (("활물질의 몫", "share", apart[0], 3), ("고체 몫", "solid", apart[1], 4)) if abs(d) > lines[q]]
        words += f" — 다시 맞춘 항복 {w['value_gpa']:g} GPa · 복합 침대는 " + ("선을 넘게 달라짐: " + " · ".join(over) + " → ⑤ 의 값에 항복의 폭을 함께 적는다" if over else "선 안에서 같음")
    return words + "".join(f"\n    · {q}" for q in w["why"])


def status():
    p = s3.plan()
    if s3.of_another_plan():
        print(s3.of_another_plan())
        return 1
    seen, running, left = seen_so_far(), [], 0.0
    w = walk(p, seen)
    for q in p["walk"]["runs"]:
        rec, own = s3.ledger(q["run"]), of_kind(p, q["kind"])
        if rec["status"] == "RUNNING" and not (s3.newest(q["run"])[1] / "end.json").exists():
            words, hours = dict(se=s3.progress, am=s4.progress)[q["kind"]](own, rec["spec"], s3.OUT / "logs" / rec["attempts"][-1]["log"], 1.0)
            quiet = s3.silent_for(s3.newest(q["run"])[1])
            running.append(q["run"])
            left += hours
            print(f"도는 것: {named(q['run'])} · 항복 {rec['spec']['sy']:g} — {words} · 약 {hours:.1f} 시간 더" + (f"\n      ⚠ {quiet / 60:.0f} 분째 소식이 없다 — 그 잡이 큐에 없으면 다른 카드가 이어받는다" if quiet > p["pace"]["lost_s"] else ""))
    print("도는 것: 없음") if not running else None
    rows = table_words(p, w)
    print("읽은 것" + ("" if rows else ": 아직 없음"))
    print("\n".join(rows)) if rows else None
    print("지금까지의 뜻: " + meaning(p, w))
    wait = [q for q in p["walk"]["runs"] if q["run"] not in running and not is_read(seen.get(q["run"]))]
    if w["ending"]:
        print("더 시작할 런이 없다 → collect")
    elif wait:
        print("다음: " + " → ".join(f"{named(q['run'])} (약 {s3.hours_of(of_kind(p, q['kind']), q):.1f} 시간)" for q in wait))
    for q in p["walk"]["runs"]:
        rec = s3.ledger(q["run"])
        if rec["status"] in ("FAILED", "CRASHED"):
            print(f"  ⛔ {named(q['run'])}: {rec.get('why', '')[:300]}")
    for f in sorted((s3.OUT / "lanes").glob("*.json")):
        q = s3.read(f)
        if q["status"] in ("REFUSED", "WAITING", "STUCK"):
            print(f"  카드 줄 {q['lane']} (job {q['job']}): " + dict(REFUSED="⛔ 시작하지 못함 — ", WAITING="기다리는 중 — ", STUCK="⛔ 멈춤 (세션에 알리기) — ")[q["status"]] + (q["why"] if isinstance(q["why"], str) else "; ".join(q["why"])))
    return 0


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

MINE = (plan, named, walk, outlook, seen_so_far, press, more_room, meaning, table_words, status)


def take_over(run):
    """From here on the runner of stage 3 works in the folder 'run' and asks the functions above where it would ask its own; what goes home and which states stay is as in stage 4."""
    run = Path(run).resolve()
    s3.RUN, s3.OUT, s3.CODE = run, run / "out", run / "code"
    s3.BEDS, s3.CLAIMS, s3.ENDINGS = s3.OUT / "beds", s3.OUT / "claims", ENDINGS
    for f in (*MINE, s4.tidy, s4.pack):
        setattr(s3, f.__name__, f)


def main(run, argv=None):
    take_over(run)
    return s3.main(sys.argv[1:] if argv is None else argv)
