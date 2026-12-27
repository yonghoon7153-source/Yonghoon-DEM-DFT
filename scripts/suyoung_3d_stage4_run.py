"""Stage 4 of the Suyoung 3D engine: how many cells across an SE grain are enough, judged by the share of the load that the active material (AM) carries inside a pressed bed?
DEVELOPMENT_DATA_ONLY, physics_result false.

What is asked, the lines and what every answer asks of stage 5: docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md.
The jobs, the shared folder, cuts, dead machines, the signal, the door and the tar file are those of stage 3 (scripts/suyoung_3d_stage3_run.py): this file is a guest there.  What differs
stands here and takes the place of the function of the same name (take_over).  On the cluster both lie under code/scripts, from the public repository; the block writes a short s3_run.py
into the run folder (the lanes of stage 3 start their children by that name) that hands over to main() here.

  lane NAME, over, status, pack, probe, press RUN      as in stage 3
  word YIELD                                           the author's word on the start line: exit code 0 only for the yield value that the plan has for friction 0.5
  fit K                                                the K-th attempt at the trial before the plan, begun by a lane

What is different:
  fit         before the plan begins, once for the whole campaign: the largest bed (14 cells) is started as its run will be, for some minutes.  Does it fit on the card?  Where it does not its two
              runs are held back, the others go on, and the ending is HOLD.  pick, take and attempt of stage 3 are asked through functions of the same name that know about it; its files lie
              in a folder of their own, no state is written, and nobody takes it for a run
  walk        a fixed list of runs, no search: two packings on 8, 12 and 14 cells, repeats that stand half a cell further in the grid, and one run each without friction between SE grains, with
              less friction of AM, and with a slower lid.  A run that breaks down is not done again: the arithmetic repeats, and so would the stop
  weigh       from the readings the scatter, what may be left over on 8 and on 12 cells, and the ending; the judge asks the same function
  make_bed    the locked packing with AM and SE; the surface points are kept on the disk (kept_marks): their last digits hang on the kind of processor, and the engine would refuse a state
              that was begun on another one
  room_for    14 cells fill the card.  There every start of the engine gets as many colours as it needs and only the layers of the grid below the lid (lowered): the numbers do not hang on it
  reading     the share is the mean of the engine's read-out over the stretch in which the lid stood still; once more from the strain of the points by another formula (loads).  A run is read
              only under the two conditions of the registration (why_not_read); one that does not meet them counts as broken down
  grain_map, am_pairs     kept beside it for later: which grain fills which voxel; how near the surfaces of neighbouring AM grains came
  pack        the tar file of stage 3 with the grain maps in it

There is no exclamation mark in this file.
"""
import contextlib
import dataclasses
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

import suyoung_3d_stage3_run as s3

CURVE = ("steps", "phase", "lid_height_um", "p_lid_gpa", "p_lid_max_gpa", "p_floor_gpa", "porosity", "solid_fraction", "lid_v", "p_inside_gpa", "am_share_inside", "am_share_lid", "am_share_floor", "e_kinetic", "unsolved",
         "surface_points_lost", "pairs_without_surface_points", "recolourings", "list_use", "nodes_two", "nodes_three_or_more")
SLICES, BAND = 20, (5, 15)                          # of the height, for the table of the loads; the band of the registered share (1/4 to 3/4) is made of whole slices
T95 = {3: 4.303, 5: 2.776, 8: 2.365}               # numbers of packings that stage 5 may take, and Student's t (95 %) for the mean of so many


# --- the runs, and what their readings say ---------------------------------------------------------------------------------------------------------------------------------

WORDS = dict(x="x 로 반 칸 옮김", y="y 로 반 칸 옮김", xy="x · y 로 반 칸 옮김", mu00="SE 끼리 마찰 0", am025="AM 이 낀 마찰 0.25", slow="판 절반 속도")
ARMS = dict(mu00="SE 끼리의 마찰 0.5 → 0 (항복은 저마다 맞춘 값)", am025="AM 이 낀 마찰 0.5 → 0.25", slow="30 MPa 뒤의 판을 절반 속도로")


def named(run):
    """The name of a run in words: s202_c8_xy -> s202 · 8 칸 · x · y 로 반 칸 옮김."""
    pack, cells, *more = run.split("_")
    return " · ".join([pack, f"{cells[1:]} 칸", *(WORDS[q] for q in more)])


def cells_in_name(run):
    return int(run.split("_")[1][1:])


def key(spec):
    return f"{spec['pack']}@{spec['cells']}"


def cells_of(p, spec):
    """Cells across an SE grain.  Those of the name, but in a tiny trial, whose plan has others for them."""
    return p.get("cells", {}).get(str(spec["cells"]), spec["cells"])


def is_read(q):
    """A reading that can be weighed: its share, its solid fraction and the shares of its grains are numbers."""
    return "share" in q and all(isinstance(v, (int, float)) and math.isfinite(v) for v in (q["share"], q["solid"], *q["grains"]))


def walk(p, seen):
    """What may start now (every run that was neither read nor broke down and is not held back, in the order of the plan) and what the readings say so far.  seen: {run: {failed: times, share: ..,
    ..; held: there is no room for it on the card}}."""
    w = p["walk"]
    broke = [q["run"] for q in w["runs"] if "share" not in seen.get(q["run"], {}) and seen.get(q["run"], {}).get("failed", 0) >= w["tries"]]
    held = [q["run"] for q in w["runs"] if "share" not in seen.get(q["run"], {}) and q["run"] not in broke and seen.get(q["run"], {}).get("held")]
    left = [dict(q) for q in w["runs"] if "share" not in seen.get(q["run"], {}) and q["run"] not in broke + held]
    out = dict(weigh(p, seen), runs=left, broke=broke, held=held, last=True)
    odd = [run for run, q in seen.items() if "share" in q and not is_read(q)]
    if left:
        out.update(ending=None, grid=None, packings=None, many=None, why=[], next=[], beside=[])
    else:
        out["why"] += [f"{words}: " + " / ".join(map(named, runs)) for words, runs in (("스스로 멈춘 런", broke), ("카드에 들어가지 않아 멈춰 둔 런", held), ("읽은 값이 수가 아닌 런", odd)) if runs]
        if held:
            c = cells_in_name(held[0])
            out["next"] += [f"정할 것: {c} 칸 대신 {c - 1} 칸으로 돌릴지, 메모리가 더 큰 카드에서 {c} 칸을 돌릴지"]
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


def factor(used, a, b):
    """How far a reading on the grid 'used' may still be off, in units of the difference between the grids a and b (cells across a grain, a the coarser), when the error goes with the size of the
    cell: from 8 and 14 cells 7/3 on 8 and 14/9 on 12; from 12 and 14 cells 10.5 and 7."""
    return a * b / (used * (b - a))


def left_over(f, r):
    """What may be left over (registration_draft.md 3).  f: {cells: reading} on three grids; r: scatter of such a reading.  far: largest difference of the three and twice the scatter; in_line:
    whether 12 and 14 cells lie as near to each other as an error that goes with the cell wants it; on: {cells: how far off} on the two coarser grids.  Out of line the pair of close grids is
    asked too, and the larger answer counts."""
    a, b, c = sorted(f)
    apart = lambda i, j: abs(f[i] - f[j])
    far, edge = max(apart(a, b), apart(a, c), apart(b, c)) + 2.0 * r, a * (c - b) / (b * (c - a)) * apart(a, c) + 2.0 * r
    in_line = apart(b, c) < edge
    return dict(far=far, edge=edge, close=apart(b, c), in_line=in_line, on={u: factor(u, a, c) * far if in_line else max(factor(u, a, c) * far, factor(u, b, c) * apart(b, c)) for u in (a, b)})


def at_least(f, grids):
    """The same before all is read: so much is left over whatever comes, on the two coarser of the grids.  f: {cells: reading} of those there are, two or three."""
    return {u: factor(u, grids[0], grids[-1]) * (max(f.values()) - min(f.values())) for u in grids[:-1]}


def weigh(p, seen):
    """The scatter, what may be left over, the ending (registration_draft.md 3) and what is always told beside it, in numbers; said() puts them into words.  Every line is asked here and nowhere
    else, and the numbers of the lines are those of the plan."""
    w, packs = p["walk"], list(p["packs"])
    line, grids = w["lines"], w["grids"]
    coarse, middle, fine = grids
    got, plain, base = {k: q for k, q in seen.items() if is_read(q)}, {q["run"]: q for q in w["runs"]}, lambda q: f"{q['pack']}_c{q['cells']}"

    def apart(one, two):
        """How far two lies from one; None as long as one of them is not read."""
        if one not in got or two not in got:
            return None
        a, b = got[one], got[two]
        n, same_way = few_or_many(a["grains"], b["grains"])
        return dict(one=one, two=two, share=b["share"] - a["share"], solid=b["solid"] - a["solid"], grains=n, same_way=same_way)

    def kept(q, limits, smaller=False):
        """The same with inside: {quantity: whether it is at most (or, with smaller, below) its limit}, and met: all of them."""
        inside = {k: abs(q[k]) < v if smaller else abs(q[k]) <= v for k, v in limits.items()} if q else {}
        return dict(q, inside=inside, met=all(inside.values())) if q else None
    from_base = lambda differs: {q["run"]: apart(base(q), q["run"]) for q in w["runs"] if differs(q, plain[base(q)])}                            # {run: how far from its base run}
    pairs = {k: {f"{a}-{b}": apart(f"{k}_c{a}", f"{k}_c{b}") for a, b in ((coarse, middle), (coarse, fine), (middle, fine))} for k in packs}
    out = dict(pairs=pairs, between={c: apart(f"{packs[0]}_c{c}", f"{packs[1]}_c{c}") for c in grids}, shares={k: {c: got[f"{k}_c{c}"]["share"] for c in grids if f"{k}_c{c}" in got} for k in packs},
               again=from_base(lambda q, b: not q["shift"] == b["shift"]), old={k: kept(q[f"{middle}-{fine}"], line["old"], smaller=True) for k, q in pairs.items()},
               friction={k: kept(q, line["friction"]) for k, q in from_base(lambda q, b: not (q["mu"], q["mu_am"]) == (b["mu"], b["mu_am"])).items()},
               speed={k: kept(q, line["speed"]) for k, q in from_base(lambda q, b: not q["lid"] == b["lid"]).items()})

    # the scatter, and what may be left over
    there = [q for q in out["again"].values() if q]
    rms = lambda what: math.sqrt(sum(q[what] ** 2 for q in there) / len(there)) if there else None
    scatter = dict(n=len(there), of=len(out["again"]), share=rms("share"), solid=rms("solid"))
    left = {k: {what: left_over({c: got[f"{k}_c{c}"][what] for c in grids}, scatter[what]) for what in ("share", "solid")} if there and all(pairs[k].values()) else None for k in packs}
    meets = {k: q and {c: v <= line["left_over"] for c, v in q["share"]["on"].items()} for k, q in left.items()}

    # the ending: the first of these that holds
    calm = scatter["share"] < line["scatter"] if there else None
    lost, few = [f"{k}_c{c}" for c in grids for k in packs if f"{k}_c{c}" not in got], len(out["again"]) - len(there)
    if lost or few > line["repeats_lost"]:
        ending, grid = "HOLD", None
    elif not calm:
        ending, grid = "SCATTER", None
    elif all(q[coarse] for q in meets.values()):
        ending, grid = "EIGHT", coarse
    elif all(q[middle] for q in meets.values()):
        ending, grid = "TWELVE", middle
    else:
        ending, grid = "GRID", middle

    # what it asks of stage 5, on the grid that was chosen; where none was, the numbers are those of 12 cells
    at = None if ending == "HOLD" else grid or middle
    worst = [max(pairs[k].values(), key=lambda q: abs(q["share"])) for k in packs if not meets[k][middle]] if ending == "GRID" else []
    many = any(q["grains"] > line["few_grains"] for q in worst) if worst else None
    enough = None if at is None else packings_for(out["between"][at]["share"], line["mean"])
    se = dict.fromkeys(packs)
    for k in packs if at else []:
        part, off = 1.0 - got[f"{k}_c{at}"]["share"], left[k]["share"]["on"][at]
        se[k] = dict(part=part, left=off, ratio=off / part if part > 0 else None, met=part > 0 and off / part <= line["se_part"])
    out.update(scatter=dict(scatter, met=calm), left=left, meets=meets, lost=lost, few=few, ending=ending, grid=grid, at=at, worst=worst, many=many, enough=enough, se=se, se_told=ending in ("EIGHT", "TWELVE") and all(q["met"] for q in se.values()),
               packings=dict(EIGHT=8, TWELVE=enough, GRID=None if many else 8, SCATTER=8, HOLD=None)[ending])
    return dict(out, **said(p, out))


COUNT = {3: "셋", 5: "다섯", 8: "여덟"}
scatter_words = lambda q: f"흔들림 (되풀이 {q['of']} 개 가운데 {q['n']} 개)"


def said(p, w):
    """The numbers of weigh() in words.  why: what led to the ending; next: what stage 5 does (4); beside: what is always told; table: one row for every line."""
    line, grids = p["walk"]["lines"], p["walk"]["grids"]
    (coarse, middle, fine), ending, at = grids, w["ending"], w["at"]
    if ending == "HOLD":
        why = ([f"바탕 여섯이 다 있지 않다: {' / '.join(map(named, w['lost']))}"] if w["lost"] else []) + ([f"되풀이 {w['scatter']['of']} 개 가운데 {w['few']} 개를 못 읽었다 ({line['repeats_lost']} 개까지는 된다)"] if w["few"] > line["repeats_lost"] else [])
    else:
        why = [f"{k}: {' · '.join(map(str, grids))} 칸의 AM 몫 {' · '.join(f'{v:.3f}' for v in w['shares'][k].values())} → 남은 오차 " + " · ".join(f"{c} 칸 {v:.3f}" for c, v in q["share"]["on"].items()) + f" (선 {line['left_over']:g})"
               + ("" if q["share"]["in_line"] else f" · 세 점이 한 줄로 서지 않아 {middle} ↔ {fine} 칸의 차로도 셈") for k, q in w["left"].items()]
        why.append(f"{scatter_words(w['scatter'])}: AM 몫 {w['scatter']['share']:.4f} (선 {line['scatter']:g})")
        counted = f"두 충전의 몫이 {at} 칸에서 {abs(w['between'][at]['share']):.3f} 다르다"
    if ending == "HOLD":
        after = ["단계 ⑤ 로 가지 않는다.  까닭을 먼저 본다"]
    elif ending == "SCATTER":
        after = ["격자 이야기를 하지 않는다", "한 런의 몫은 ± 와 함께만 적고, 충전 여덟이나 더 큰 상자로 간다"]
    elif ending == "EIGHT":
        after = [f"단계 ⑤ 는 {coarse} 칸 · 충전 여덟 (카드 하루)", counted + ("" if w["enough"] else f": 여덟으로도 평균이 ±{line['mean']:g} 안에 들지 않을 수 있다 → 상자도 키운다 [짝 하나로 본 어림]"),
                 f"함께 볼 것: 맞춘 항복의 순수 SE 기공이 {coarse} 칸에서도 창 안인지 (단계 ③ 의 {coarse} 칸 침대에서 읽는다 · 밖이면 항복을 {coarse} 칸에서 다시 맞추고 s202 를 그 값으로 한 번 더)",
                 f"함께 잴 것: 접촉 넓이와 되돌아옴은 {coarse} ↔ {middle} 칸 한 짝으로 따로 (하중보다 격자에 예민하다)"]
    elif ending == "TWELVE":
        after = [f"단계 ⑤ 는 {middle} 칸 · 충전 셋에서 시작", f"{counted} → 평균을 ±{line['mean']:g} 안에 두려면 " + (f"충전 {COUNT[w['enough']]}" if w["enough"] else "여덟보다 많이 든다: 상자부터 키운다") + " [짝 하나로 본 어림]"]
    else:
        which = " / ".join(f"{two_grids(q)} · {q['grains']:.0f} 알갱이" for q in w["worst"])
        after = ([f"여러 알갱이가 함께 움직였다 ({which}): 단계 ⑤ 에서 AM 몫과 SE 압력을 말하지 않는다", "그 말을 하려면 작은 상자에서 16 칸까지 재거나 접촉의 표현을 먼저 고친다"] if w["many"] else
                 [f"몇 알갱이가 만든 차다 ({which}): {middle} 칸 · 충전 여덟 · 몫은 충전의 평균으로만 말한다"])
    beside = [old_words(p, w)] + arm_words(p, w, go=not ending == "HOLD")
    if at is not None:
        where = f"{at} 칸" if w["grid"] else f"고른 격자가 없어 {at} 칸에서 셈"
        beside += [f"고체 몫에는 ± 를 붙여 적는다 ({where}): " + " · ".join(f"{k} ±{q['solid']['on'][at]:.4f}" for k, q in w["left"].items()),
                   f"SE 가 지는 몫 ({where}): " + " · ".join(f"{k} {q['part']:.3f} 에 남은 오차 {q['left']:.3f}" + ("" if q["ratio"] is None else f" = {100 * q['ratio']:.0f} %") for k, q in w["se"].items())
                   + f" (선 {100 * line['se_part']:g} %) → SE 압력을 " + ("말해도 된다" if w["se_told"] else "말하지 않는다")]
    return dict(why=why, next=after, beside=beside, table=table(p, w))


def two_grids(q):
    """s202_c8 and s202_c12 -> s202 · 8 → 12 칸."""
    (pack, a), (_, b) = (q[k].split("_c") for k in ("one", "two"))
    return f"{pack} · {a} → {b} 칸"


def old_words(p, w):
    """The line of the waves before, 12 against 14 cells: told, and no more."""
    line, (_, middle, fine) = p["walk"]["lines"]["old"], p["walk"]["grids"]
    each = [f"{k} 읽지 못했다" if q is None else f"{k} AM 몫 {q['share']:+.3f} · 고체 몫 {q['solid']:+.4f} {'선 안' if q['met'] else '선 밖'}" for k, q in w["old"].items()]
    return f"전의 선 · {middle} ↔ {fine} 칸 (AM 몫 {line['share']:g} · 고체 몫 {line['solid']:g}): " + " / ".join(each) + " — 이것만으로는 격자를 고르지 않는다"


def arm_words(p, w, go):
    """The arms, each beside its base run.  go: what it means for stage 5 is said too."""
    line, out = p["walk"]["lines"], []
    for kind, inside, outside in (("friction", "단계 ⑤ 는 마찰 0.5 하나로", "단계 ⑤ 는 그 마찰의 두 값을 다 돈다"), ("speed", "단계 ⑤ 의 판은 지금 속도 그대로", "단계 ⑤ 의 판을 절반 속도로")):
        for run, q in w[kind].items():
            words = ARMS[run.split("_")[-1]]
            if q is None:
                out.append(f"{words}: 읽지 못했다" + (" → 단계 ⑤ 에서 어느 쪽인지 모른다" if go else ""))
            else:
                out.append(f"{words}: AM 몫 {q['share']:+.3f} · 고체 몫 {q['solid']:+.4f} (선 {line[kind]['share']:g} · {line[kind]['solid']:g}) {'선 안' if q['met'] else '선 밖'}" + (f" → {inside if q['met'] else outside}" if go else ""))
    return out


def table(p, w):
    """One row for every line: what, the line, the value, whether it is kept (None: not known)."""
    line, (_, middle, fine), rows = p["walk"]["lines"], p["walk"]["grids"], []
    row = lambda what, limit, value, met: rows.append([what, limit, "–" if met is None else value, met])
    for k, q in w["left"].items():
        for c in p["walk"]["grids"][:2]:
            row(f"{k} · 남은 오차 · {c} 칸", f"≤ {line['left_over']:g}", q and f"{q['share']['on'][c]:.4f}", q and w["meets"][k][c])
        row(f"{k} · 세 점이 한 줄로 서나 · {middle} ↔ {fine} 칸의 차", f"< {q['share']['edge']:.4f}" if q else "–", q and f"{q['share']['close']:.4f}", q and q["share"]["in_line"])
    row("흔들림 · AM 몫", f"< {line['scatter']:g}", w["scatter"]["n"] and f"{w['scatter']['share']:.4f}", w["scatter"]["met"])
    for k, q in w["old"].items():
        for what, words in (("share", "AM 몫"), ("solid", "고체 몫")):
            row(f"{k} · 전의 선 · {middle} ↔ {fine} 칸 · {words}", f"< {line['old'][what]:g}", q and f"{q[what]:+.4f}", q and q["inside"][what])
    for k, q in w["se"].items():
        row(f"{k} · 남은 오차 ÷ SE 가 지는 몫", f"≤ {100 * line['se_part']:g} %", q and ("–" if q["ratio"] is None else f"{100 * q['ratio']:.0f} %"), q and q["met"])
    for kind in ("friction", "speed"):
        for run, q in w[kind].items():
            for what, words in (("share", "AM 몫"), ("solid", "고체 몫")):
                row(f"{named(run)} · {words}", f"≤ {line[kind][what]:g}", q and f"{q[what]:+.4f}", q and q["inside"][what])
    return rows


# --- the beds -----------------------------------------------------------------------------------------------------------------------------------------------------------

def shifted(bed, cells):
    """The same bed so many cells further in x and in y (cells: a pair): its grains lie elsewhere in the grid, nothing else is new.  Not up or down: floor and lid stand on the grid."""
    import numpy as np
    dx, dy = (float(q) for q in cells)

    def moved(a):
        a = a.astype(np.float64)
        a[:, 0] = (a[:, 0] + dx * bed.dx) % 1.0
        a[:, 1] = (a[:, 1] + dy * bed.dx) % bed.area
        return a
    return dataclasses.replace(bed, x=moved(bed.x), mx=moved(bed.mx), info=dict(bed.info, shifted_cells=[dx, dy]))


def kept_marks(bed, name, where):
    """The surface points as the first start of this bed has put them (a file in the folder 'where').  Sine and cosine differ in the last digit between kinds of processors (with and without AVX-512); the engine knows a
    bed by the bytes of its points and would refuse to go on, on another machine, from a state of its own run."""
    import numpy as np
    f = where / "marks" / f"{name}.npy"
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


def make_bed(eng, p, spec, where=None):
    """The bed of a run.  where: the folder that keeps its surface points, out/ if none is given."""
    k = p["packs"][spec["pack"]]
    bed = eng.bed_from_packing(cells_per_d_se=cells_of(p, spec), seed=k["seed"], mu_am_am=spec["mu_am"], mu_am_se=spec["mu_am"], mu_se_se=spec["mu"], materials=(eng.material_am(), eng.material_se(sigma_y_gpa=spec["sy"])), **p["box"])
    if not (bed.info["pack_sha256"], bed.info["n_am"], bed.info["n_se"]) == (k["sha256"], k["n_am"], k["n_se"]):
        raise SystemExit(f"ANOTHER_PACKING: {spec['pack']}: its grains are not where the plan has them")
    bed.info["pack"] = spec["pack"]
    if any(spec["shift"]):
        bed = shifted(bed, spec["shift"])
    return kept_marks(bed, "_".join([spec["pack"], f"c{spec['cells']}", *(f"{q:g}" for q in spec["shift"])]), where or s3.OUT)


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
            if fields_gb(q, got, much, layers) <= q["pool_gb"] - 1:
                return got, much, layers, places
    if fields_gb(q, got, lists, layers) <= q["pool_gb"]:                             # nothing to spare: up to the edge
        return got, lists, layers, places
    raise SystemExit(f"NO_ROOM_ON_THE_CARD: {named(spec['run'])}: colours {got}, lists {lists:g}, {layers} layers need {fields_gb(q, got, lists, layers):.1f} GB, {q['pool_gb']:g} are allowed")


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

def engine_for(p, spec):
    """The engine with all that every start of such a run has put around it."""
    eng = s3.engine()
    s3.arithmetic(eng)
    s3.count_lost(eng, p["lost_share"])
    s3.hold_until_still(eng, p["still"][str(spec["cells"])], p["servo_mean_frames"])
    return eng


def go(eng, p, spec, bed, beds, name, asked, state, **more):
    """One start of the engine on the bed of a run, from its beginning or from a state: the room it gets, a grid no higher than it has to be, the lid program.  Returns what the engine says, and the
    room.  The run and the trial before the plan both start here: what fits there fits here."""
    lid = p["lids"][spec["lid"]]
    colours, lists, layers, places = room_for(p, spec, asked, state)
    print(f"room: colours {colours}, lists {lists:g}, {layers} of {bed.nz} layers, fields {fields_gb(p['beds'][key(spec)], colours, lists, layers):.1f} GB")
    here = bed if places is None else lowered(eng, bed, *places, layers)
    print(s3.ENGINE_STARTS, flush=True)
    eng.start(p["arch"], p["threads"], p["beds"][key(spec)]["pool_gb"])
    got = eng.run_bed(here, beds, name=name, target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], stop_after="hold", hold_steps=p["hold_steps"],
                      damp_hold=p["damp_hold"], state_every_steps=p["state_every_steps"], resume=None if state is None else str(state), engine_options=dict(p["engine"], n_colours=tuple(colours), list_fraction=lists), **more)
    return got, dict(colours=colours, list_fraction=lists, layers=layers)


def press(run):
    """Presses the bed of a run (or goes on with it) and reads it when its lid stands still.  Exit codes: 0 read; 3, 4, 5, 128 + n of the engine; 6 the lid did not come to rest, or the run may
    not be read (NotRead)."""
    if s3.of_another_plan():                                                         # a newer block was pasted while the job ran
        print(s3.of_another_plan())
        return 2
    p, rec = s3.plan(), s3.ledger(run)
    spec, name = rec["spec"], rec["engine_name"]
    eng = engine_for(p, spec)
    look_at_the_card(eng, s3.OUT / "clock" / f"{run}.now.json", p["arch"])
    bed, before, state = make_bed(eng, p, spec), s3.receipt_of(name), None
    if s3.held(before) is None:
        if before is not None and before.get("go_on_from"):
            state = s3.BEDS / before["go_on_from"]
        else:
            s3.put_aside(name)
        try:
            got, room = go(eng, p, spec, bed, s3.BEDS, name, rec["room"], state)
        except eng.EngineStop as stop:                                               # before the first step: refused, or too few colours for the bed as it is
            print(stop)
            return stop.exit_code
        last = got["parts"][-1]
        s3.write(s3.OUT / "clock" / f"{run}.{len(rec['attempts'])}.json", dict(memory_used_mib=s3.memory_used(p["arch"]), steps=last["last_step"] - last["first_step"] + 1, s_per_step=last.get("s_per_step"), **room))
        if got["exit_code"]:
            print(got["status"])
            return got["exit_code"]
    signal.signal(signal.SIGTERM, signal.SIG_IGN)                                    # what is left takes some minutes
    done = s3.receipt_of(name)
    if not s3.held(done)["still"]["met"]:
        q = s3.held(done)["still"]
        print(f"NOT_STILL: after {s3.held(done)['steps_hold']} steps of hold: lid {q.get('lid_mpa', math.nan):.2f}, floor {q.get('floor_mpa', math.nan):.2f} MPa, porosity moved by {q.get('porosity_change_pct', math.nan):.3f} points in the last {p['still'][str(spec['cells'])]['steps']}")
        return s3.NOT_STILL
    try:
        got = reading(bed, p, spec, name, done)
    except NotRead as why:
        print(why)
        return s3.NOT_STILL
    s3.write(s3.OUT / "readings" / f"{run}.json", got)
    return 0


class NotRead(RuntimeError):
    """The bed was pressed and its lid stands still, but a condition of the registration under which it is read is not met.  The arithmetic repeats: such a run is not done again."""


def loads(bed, z, F1, height, chunk=2_000_000, now=None):
    """Vertical load of the points, once more from their strain: sum of -tau_zz x volume (GPa um3; tau: Kirchhoff stress), by slice of the height for AM and SE, and for every AM grain in the
    band of the registered share and as a whole.  By slice as well the volume that they fill now (um3).  behind, behind_um3: what lies behind the floor or the lid, in no slice.  z: heights above
    the floor (um).  F1: F - 1.  now: an array that takes the volume of every point.  NumPy in double precision, eigenvalues of F F^T: no code in common with the engine's read-out, which takes
    singular values in float32 on the card."""
    import numpy as np
    n_am, am = bed.info["n_am"], [i for i, m in enumerate(bed.materials) if m.name == "AM"][0]
    mu, lam = (np.array(q) for q in zip(*((m.e_gpa / 2 / (1 + m.nu), m.e_gpa * m.nu / (1 + m.nu) / (1 - 2 * m.nu)) for m in bed.materials)))
    slices, filled, behind, band, whole, middle, count = np.zeros((2, SLICES)), np.zeros((2, SLICES)), np.zeros((2, 2)), np.zeros(n_am), np.zeros(n_am), np.zeros(n_am), np.zeros(n_am)
    for a in range(0, len(z), chunk):
        h, F, body = z[a:a + chunk].astype(float), F1[a:a + chunk].astype(float) + np.eye(3), bed.body[a:a + chunk]
        kind = bed.body_material[body]
        w, U = np.linalg.eigh(np.einsum("pij,pkj->pik", F, F))
        e = 0.5 * np.log(w)
        before = bed.body_pvol[body] * bed.lx_um ** 3
        push, volume = -before * (lam[kind] * e.sum(1) + 2.0 * mu[kind] * (U[:, 2, :] ** 2 * e).sum(1)), before * np.exp(e.sum(1))
        if now is not None:
            now[a:a + chunk] = volume
        at = np.floor(h / height * SLICES).astype(int)
        inside, is_am = (at >= 0) & (at < SLICES), kind == am
        for i, q in ((0, is_am), (1, ~is_am)):
            slices[i] += np.bincount(at[inside & q], push[inside & q], SLICES)
            filled[i] += np.bincount(at[inside & q], volume[inside & q], SLICES)
            behind[i] += [push[~inside & q].sum(), volume[~inside & q].sum()]
        q = is_am & (at >= BAND[0]) & (at < BAND[1])
        band += np.bincount(body[q], push[q], n_am)[:n_am]
        whole += np.bincount(body[is_am], push[is_am], n_am)[:n_am]
        middle += np.bincount(body[is_am], h[is_am], n_am)[:n_am]
        count += np.bincount(body[is_am], minlength=n_am)[:n_am]
    return dict(height_um=float(height), am=slices[0].tolist(), se=slices[1].tolist(), am_um3=filled[0].tolist(), se_um3=filled[1].tolist(), behind=dict(am=behind[0, 0], se=behind[1, 0]), behind_um3=dict(am=behind[0, 1], se=behind[1, 1]),
                grains_band=band.tolist(), grains_whole=whole.tolist(), grains_height_um=(middle / count).tolist())


def share_of(table, area_um2):
    """(share of AM, pressure in GPa) of the band, from the table of the loads."""
    am, se = (sum(table[k][BAND[0]:BAND[1]]) for k in ("am", "se"))
    return am / (am + se), (am + se) / (area_um2 * table["height_um"] * (BAND[1] - BAND[0]) / SLICES)


def am_volume_share(table):
    """Part of the solid that is AM, in the same band: what the share is laid beside."""
    am, se = (sum(table[k][BAND[0]:BAND[1]]) for k in ("am_um3", "se_um3"))
    return am / (am + se)


def window_of(frames, steps):
    """The frames of the stretch in which the lid stood still, and what they say in the mean (None where a frame had no such number)."""
    rows = [q for q in frames if q["steps"] > frames[-1]["steps"] - steps]
    of = lambda what, k: what([q[k] for q in rows]) if all(q[k] is not None for q in rows) else None
    mean = lambda k: of(lambda v: sum(v) / len(v), k)
    return rows, dict(steps=steps, frames=len(rows), share=mean("am_share_inside"), share_lowest=of(min, "am_share_inside"), share_highest=of(max, "am_share_inside"), solid=mean("solid_fraction"), porosity_pct=100.0 * mean("porosity"),
                      height_um=mean("lid_height_um"), p_lid_gpa=mean("p_lid_gpa"), p_floor_gpa=mean("p_floor_gpa"), p_inside_gpa=mean("p_inside_gpa"), am_share_lid=mean("am_share_lid"), am_share_floor=mean("am_share_floor"),
                      grains_lid=[sum(c) / len(rows) for c in zip(*(q["am_lid_gpa"] for q in rows))], grains_floor=[sum(c) / len(rows) for c in zip(*(q["am_floor_gpa"] for q in rows))])


def why_not_read(p, mean, end, share, inside):
    """Why a run is not read, or None (registration_draft.md 2).  mean: the means over the stretch in which the lid stood still; end: its last frame; share, inside (GPa): of that moment once more,
    from the strain of the points.  Within a limit = up to it."""
    good = lambda *v: all(isinstance(q, (int, float)) and math.isfinite(q) for q in v)
    if not good(*(mean[k] for k in ("share", "solid", "p_inside_gpa", "p_lid_gpa"))):
        return "NO_NUMBER: the share, the solid fraction or a pressure has no mean over the stretch in which the lid stood still"
    if not (good(share, inside, end["am_share_inside"], end["p_inside_gpa"]) and abs(share - end["am_share_inside"]) <= p["read_if"]["recount"] and abs(inside / end["p_inside_gpa"] - 1.0) <= p["read_if"]["recount"]):
        return f"READING_DIFFERS: loads by height: share {share:.5f}, {inside:.5f} GPa; the frame says {end['am_share_inside']}, {end['p_inside_gpa']}"
    apart = mean["p_inside_gpa"] / mean["p_lid_gpa"] - 1.0
    if not abs(apart) <= p["read_if"]["inside"]:
        return f"LOADS_DO_NOT_AGREE: {1e3 * mean['p_inside_gpa']:.2f} MPa inside, {1e3 * mean['p_lid_gpa']:.2f} under the lid: {100 * apart:+.2f} %, {100 * p['read_if']['inside']:g} % allowed"
    return None


def reading(bed, p, spec, name, rec):
    """The registered reading of a run whose lid stands still: means over the stretch in which it did; and the state at its end, read by another formula.  The frames of that stretch are laid
    beside it whole: the judge takes the means once more.  Then what is kept for later: the pairs of AM grains and the map."""
    import numpy as np
    path, last, report = s3.end_state(name), rec["parts"][-1], s3.held(rec)
    with np.load(path, allow_pickle=False) as st:
        if not str(st["bed"]) == bed.fingerprint(materials=False):
            raise SystemExit(f"STATE_OF_ANOTHER_BED: {path.name}")
        above = lambda a: (a.astype(float) - np.array([0.0, 0.0, bed.z_floor])) * bed.lx_um
        x, mx, F1, height, steps = above(st["x"]), above(st["mx"]), st["F"], (float(st["host"][0]) - bed.z_floor) * bed.lx_um, int(st["host"][1])
    frames = [q for q in s3.frames_of(name) if q["steps"] <= steps]
    rows, mean = window_of(frames, p["still"][str(spec["cells"])]["steps"])
    now = np.empty(len(x), np.float32)
    table, end = loads(bed, x[:, 2], F1, height, now=now), rows[-1]
    share, inside = share_of(table, bed.lx_um * bed.ly_um)
    if not end["steps"] == steps:
        raise SystemExit(f"FRAMES_MISSING: the last frame is that of step {end['steps']}, the state that of step {steps}")
    why = why_not_read(p, mean, end, share, inside)
    if why:
        raise NotRead(why)
    s3.write(s3.OUT / "windows" / f"{name}.txt", "".join(json.dumps(q) + "\n" for q in rows))
    am, sides = [int(b) for b in bed.bodies_of("AM")], (bed.lx_um, bed.ly_um)
    middles = {b: middle_of(x[bed.body == b], sides) for b in am}
    pairs = am_pairs(middles, {b: folded(mx[bed.mbody == b] - middles[b], sides) for b in am}, sides, p["pairs_within"] * p["box"]["d_am_um"])
    grain, outside = grain_map(x, bed.body, now, sides, height, p["map_voxel_um"])
    kept = keep_map(s3.OUT / "maps" / f"{name}.npz", label=p["label"], physics_result=False, run=spec["run"], cells_per_d_se=cells_of(p, spec), shifted_cells=spec["shift"], step=steps, voxel_um=p["map_voxel_um"], height_um=height, sides_um=sides,
                    is_am=np.isin(np.arange(len(bed.body_material)), am), grain=grain)
    return dict(label=p["label"], physics_result=False, run=spec["run"], spec=spec, engine_name=name, plan_sha256=s3.sha256(s3.RUN / "plan.json"), engine_sha256=last["settings"]["code_sha256"], transfer=last["settings"]["transfer"],
                fast_math=last.get("fast_math"), pack_sha256=rec["bed"]["pack_sha256"], bed_sha256=rec["bed_sha256"], points=rec["points"], surface_points=rec["surface_points"], steps=steps, steps_load=report["steps_load"], steps_hold=report["steps_hold"],
                still=report["still"], slowed=report["slowed"], early=report["early"], start_porosity_pct=report["start_porosity_pct"], window=mean, at_end=dict(share=share, p_inside_gpa=inside, lost=end["surface_points_lost"]), loads=table,
                pairs=pairs, map=dict(kept, voxel_um=p["map_voxel_um"], outside_um3=outside), state=dict(file=path.name, bytes=path.stat().st_size, sha256=s3.sha256(path)), read=s3.now())


# --- kept for later: the grain map, the pairs of AM grains ------------------------------------------------------------------------------------------------------------------

def grain_map(x, body, volume, sides, height, voxel, chunk=2_000_000):
    """(which grain fills which voxel, um3 that lie in none).  uint16 [x, y, height]: 1 + the number of the grain that holds most of the volume in the voxel (of two alike the lower number); 0 where all
    the volumes in it add up to less than half of it.  x: places of the points (um; x and y in the box, height above the floor); volume: what each of them stands for (um3); sides of the box.  The
    uppermost layer is the one that the lid cuts; what lies above it or under the floor is in no voxel."""
    import numpy as np
    nx, ny, nz = (round(sides[0] / voxel), round(sides[1] / voxel), math.ceil(height / voxel - 1e-9))
    n = int(body.max()) + 1
    if abs(nx * voxel - sides[0]) + abs(ny * voxel - sides[1]) > 1e-9 * sum(sides) or n > 65535:
        raise ValueError(f"no map: sides {sides} um in voxels of {voxel} um, {n} grains")
    keys, parts, outside = [], [], 0.0
    for a in range(0, len(x), chunk):
        at, b, much = np.floor(x[a:a + chunk] / voxel).astype(np.int64), body[a:a + chunk], volume[a:a + chunk].astype(float)
        inside = (at[:, 2] >= 0) & (at[:, 2] < nz)
        outside += float(much[~inside].sum())
        at = at[inside]
        key, back = np.unique((((at[:, 0] % nx) * ny + at[:, 1] % ny) * nz + at[:, 2]) * n + b[inside], return_inverse=True)            # voxel and grain in one number
        keys.append(key)
        parts.append(np.bincount(back, much[inside], len(key)))
    key, back = np.unique(np.concatenate(keys), return_inverse=True)
    much, voxel_of, who = np.bincount(back, np.concatenate(parts), len(key)), key // n, key % n
    order = np.lexsort((-who, much, voxel_of))                                                                                          # by voxel, in it by volume: the last one of a voxel fills it
    most = order[np.append(voxel_of[order][1:] > voxel_of[order][:-1], True)]
    out = np.zeros(nx * ny * nz, np.uint16)
    out[voxel_of[most]] = who[most] + 1
    out[np.bincount(voxel_of, much, len(out)) < 0.5 * voxel ** 3] = 0
    return out.reshape(nx, ny, nz), outside


def keep_map(path, **arrays):
    """Compressed, whole or not at all; the same numbers give the same bytes."""
    import numpy as np
    path.parent.mkdir(parents=True, exist_ok=True)
    beside = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with open(beside, "wb") as fh:
        np.savez_compressed(fh, **{k: np.asarray(v) for k, v in arrays.items()})
    os.replace(beside, path)
    return dict(file=path.name, bytes=path.stat().st_size, sha256=s3.sha256(path))


def folded(away, sides):
    """Differences in x and y brought to the nearest side of the periodic box."""
    import numpy as np
    out = away.copy()
    for a, side in enumerate(sides):
        out[:, a] -= np.round(out[:, a] / side) * side
    return out


def middle_of(x, sides):
    """Middle of the points of a grain that may lie across the border of the box: first the mean direction on the circle of the period, then the mean of what is left.  Inside the box in x and y."""
    import numpy as np
    c = x.mean(0)
    for a, side in enumerate(sides):
        turn = 2.0 * math.pi * x[:, a] / side
        c[a] = side / (2.0 * math.pi) * math.atan2(np.sin(turn).mean(), np.cos(turn).mean())
    c += folded(x - c, sides).mean(0)
    c[:2] %= sides
    return c


def nearest(p, q, sample=1500):
    """Smallest distance between two clouds of points, exact.  The points of each that lie nearest to the middle of the other give a first answer; no point can better it that lies further from the
    other's middle than the other reaches plus that answer."""
    import numpy as np
    far = lambda a, c: np.sqrt(((a - c) ** 2).sum(1))

    def least(a, b):
        many = max(1, 4_000_000 // len(b))
        return math.sqrt(min(float(((a[i:i + many, None] - b[None]) ** 2).sum(-1).min()) for i in range(0, len(a), many)))
    mp, mq = p.mean(0), q.mean(0)
    dp, dq, reach_p, reach_q = far(p, mq), far(q, mp), far(p, mp).max(), far(q, mq).max()
    first = least(p[np.argsort(dp)[:sample]], q[np.argsort(dq)[:sample]]) + 1e-9
    return least(p[dp <= reach_q + first], q[dq <= reach_p + first])


def am_pairs(middles, skins, sides, within):
    """[[a, b, um between their middles, um between their surfaces], ..] of all pairs of AM grains whose middles lie closer than 'within' (periodic in x and y).  middles: {number: place}; skins:
    {number: its surface points, from its middle}.  The surfaces: the smallest distance between two surface points; where a narrow box lets two grains meet on both sides, the nearer side."""
    import numpy as np
    out = []
    for a in sorted(middles):
        for b in sorted(middles):
            if a < b:
                sees = [middles[b] - middles[a] + np.array([i * sides[0], j * sides[1], 0.0]) for i in (-1, 0, 1) for j in (-1, 0, 1)]
                found = [(nearest(skins[a], skins[b] + away), float(np.linalg.norm(away))) for away in sees if float(np.linalg.norm(away)) < within]
                if found:
                    out.append([a, b, round(min(found)[1], 6), round(min(found)[0], 6)])
    return out


# --- before the plan: does the largest bed fit on the card? ---------------------------------------------------------------------------------------------------------------

FIT, DECIDED = "fit", ("FITS", "NO_ROOM", "GIVEN_UP")                                # its name where a run has its own (claims, logs, the file with what it found); what decides it
LOOK_S = 0.5                                                                        # so often the memory of the card is looked at
# what says that the card has not enough memory: the rule of room_for, the driver, Taichi (its library, 1.7.3).  Not the memory of the machine ("Virtual memory allocation", "LLVM ERROR: out of
# memory", MemoryError), nor a line of a program that a traceback shows: those are indented
NO_ROOM = re.compile(r"(?m)^(?=\S)[^\n]*(?:NO_ROOM_ON_THE_CARD|CUDA_ERROR_OUT_OF_MEMORY|Device memory allocation|[Oo]ut of (?:CUDA |GPU |device )+(?:pre-allocated )?memory|Failed to allocate memory for)[^\n]*")
PICK_ALONE, TAKE_ALONE, ATTEMPT_ALONE = s3.pick, s3.take, s3.attempt                  # of stage 3: know nothing of it


def tried_on(p):
    """The run whose bed is tried on, as the plan has it."""
    return next(q for q in p["walk"]["runs"] if q["run"] == p[FIT]["run"])


def finest(p):
    """All runs on that grid."""
    return [q["run"] for q in p["walk"]["runs"] if q["cells"] == tried_on(p)["cells"]]


def fit_rec(p):
    f = s3.OUT / f"{FIT}.json"
    return s3.read(f) if f.is_file() else dict(label=p["label"], physics_result=False, plan_sha256=s3.sha256(s3.RUN / "plan.json"), run=p[FIT]["run"], attempts=[])


def fit_says():
    """What the trial has found, or None as long as nothing is decided.  On a shared disk another machine may see the end of the attempt before the file with its numbers: that is enough."""
    f, (_, d) = s3.OUT / f"{FIT}.json", s3.newest(FIT)
    rec = s3.read(f) if f.is_file() else {}
    if rec.get("status") not in DECIDED and d is not None and (d / "end.json").exists():
        rec = dict(rec, status=s3.read(d / "end.json")["status"])
    return rec if rec.get("status") in DECIDED else None


def held_back(p, seen, fit):
    """seen, and in it that the runs on the finest grid have no room on the card, where the trial said so."""
    if fit and fit["status"] == "NO_ROOM":
        seen = dict(seen, **{run: dict(seen.get(run, dict(failed=0)), held=True) for run in finest(p)})
    return seen


def first_of_all(p, lane):
    """(TAKE, ..) when this lane has to make the trial now.  None: it is decided, or another lane is at it and this one goes on with the plan.  One that was cut, broke or was lost with its machine is
    done again by whoever comes next, so many times as the plan says; the last one lost: that is written down, and the plan goes on without an answer."""
    if fit_says():
        return None
    k, how = s3.stands(p, FIT, s3.jobs_there())
    if how == "RUNNING" or how in DECIDED:                                           # the latter: this very moment
        return None
    if k > p[FIT]["again"]:
        s3.write(s3.OUT / f"{FIT}.json", dict(fit_rec(p), status="GIVEN_UP", why="그 잡이 사라짐"))
        shutil.rmtree(s3.OUT / FIT, ignore_errors=True)
        return None
    d = TAKE_ALONE(FIT, k + 1, lane)
    return None if d is None else ("TAKE", dict(tried_on(p), run=FIT), k + 1, d, how)


def pick(p, lane, crashed):
    """What this lane does next: as in stage 3, after the trial."""
    got = first_of_all(p, lane) or PICK_ALONE(p, lane, crashed)
    return ("WAIT", f"{tried_on(p)['cells']} 칸 시험이 끝나기를 기다린다") if got[0] == "WAIT" and not fit_says() else got


def take(run, k, lane):
    """As in stage 3; but a run on the finest grid is for nobody before the trial is decided, nor when it found no room."""
    if run in finest(s3.plan()) and not (fit_says() or {}).get("status") in ("FITS", "GIVEN_UP"):
        return None
    return TAKE_ALONE(run, k, lane)


def attempt(p, spec, k, d, came, child):
    """One attempt, of the trial or, as in stage 3, at a run."""
    return (try_it if spec["run"] == FIT else ATTEMPT_ALONE)(p, spec, k, d, came, child)


def card_now(arch):
    """(used, free, whole) memory of the card in MiB, or None where it cannot be asked."""
    try:
        return tuple(int(q) for q in s3.card("memory.used,memory.free,memory.total")) if arch == "cuda" else None
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        return None


def try_it(p, spec, k, d, came, child):
    """One attempt at the trial, on the side of the lane: a process of its own as for a run (fit), once more with more room where the engine asks for it as it would in a run, and meanwhile a look at
    the memory of the card every LOOK_S.  FITS or NO_ROOM decide it.  CUT (the signal came) and BROKEN (anything else) do not, unless no further attempt is allowed: GIVEN_UP."""
    f, own, rec = s3.OUT / f"{FIT}.json", s3.OUT / FIT, fit_rec(p)
    for old in own.glob("*"):                                                        # of attempts whose machine was lost
        if not old.name == str(k):
            shutil.rmtree(old, ignore_errors=True)
    this = dict(claim=k, job=os.environ.get("SLURM_JOB_ID"), started=s3.now(), logs=[], exit_codes=[])
    rec.update(status="RUNNING", why="", room={}, attempts=rec["attempts"] + [this])
    (s3.OUT / "logs").mkdir(parents=True, exist_ok=True)
    t0, beat, looks, status, why = time.monotonic(), -math.inf, [], "BROKEN", "자리를 자꾸 더 달라고 함"

    def end_child():
        child[0].kill()
        code, child[0] = child[0].wait(), None
        return code

    def tidy_up():
        shutil.rmtree(own / str(k), ignore_errors=True)
        with contextlib.suppress(OSError):
            own.rmdir()

    def taken_over():
        """This lane was taken for dead: the trial belongs to another one now, and so does the file."""
        try:
            return (s3.CLAIMS / f"{FIT}.{k + 1}").exists()
        except OSError:                                                              # the shared disk stumbles: next time
            return False
    while len(this["logs"]) < 8:
        log, late = s3.OUT / "logs" / f"{FIT}.{k}.{len(this['logs']) + 1}.log", False
        this["logs"].append(log.name)
        s3.write(f, rec)
        with open(log, "wb") as fh:
            child[0] = subprocess.Popen([sys.executable, "-B", "s3_run.py", FIT, str(k)], cwd=s3.RUN, env=dict(os.environ, **p["env"]), stdout=fh, stderr=subprocess.STDOUT)
        if came:                                                                     # the signal came while the process was being made
            child[0].send_signal(signal.SIGTERM)
        while True:
            try:
                code, child[0] = child[0].wait(LOOK_S), None
                break
            except subprocess.TimeoutExpired:
                looks += filter(None, [card_now(p["arch"])])
            if time.monotonic() - beat >= p["pace"]["beat_s"]:
                beat = time.monotonic()
                with contextlib.suppress(OSError):
                    (d / "beat").touch()
                if taken_over():
                    code = end_child()
                    break
            if time.monotonic() - t0 > p[FIT]["most_s"]:
                code, late = end_child(), True
                break
        if taken_over():
            tidy_up()
            print(f"[{s3.now()}] {FIT}: another lane has taken it over", flush=True)
            return "TAKEN"
        this["exit_codes"].append(code)
        said = s3.last_words(log, 1 << 20)
        found, full = re.search(r"(?m)^FIT (\{.*\})$", said), NO_ROOM.search(said)
        if found:                                                                    # all is done by then, even where the process dies on its way out
            rec.update(json.loads(found[1]))
            q = p["beds"][key(spec)]
            rec["hours"] = (q["steps_load"] + q["steps_hold"]) * rec["ms"] * p[FIT]["slower"] / 3.6e6
            status, why = "FITS", ""
        elif full:
            status, why = "NO_ROOM", full[0].strip()[:200]
        elif came:
            status, why = "CUT", "신호를 받음"
        elif late:
            why = f"{p[FIT]['most_s'] / 60:.0f} 분이 지나도 끝나지 않아 멈춤"
        elif code == 4 and more_room(said, rec):
            continue
        else:
            why = ([q.strip() for q in said.splitlines() if q.strip()] or [""])[-1][-200:] or f"exit code {code}"
        break
    if status in ("CUT", "BROKEN") and k > p[FIT]["again"]:
        status = "GIVEN_UP"
    used, free, whole = (max(q[0] for q in looks), min(q[1] for q in looks), looks[-1][2]) if looks else (None, None, None)
    rec.update(status=status, why=why, memory_most_mib=used, memory_free_mib=free, memory_total_mib=whole)
    this.update(ended=s3.now(), seconds=round(time.monotonic() - t0, 1), status=status, why=why)
    s3.write(f, rec)
    s3.write(d / "end.json", dict(status=status, time=s3.now(), job=os.environ.get("SLURM_JOB_ID")))
    tidy_up()
    print(f"[{s3.now()}] {FIT}: {status} {why}", flush=True)
    return status


def fit(k):
    """The trial itself, in a process of its own: the bed is made and started as its run will be, goes some hundred steps, and stops.  All its files lie in a folder of its own, which the lane throws
    away.  No state is written: where the engine would write one, all arrays pass once through the memory of the card as they do then, and that is all.  What it found it prints in one line."""
    if s3.of_another_plan():
        print(s3.of_another_plan())
        return 2
    p, own, clock = s3.plan(), s3.OUT / FIT / str(k), []
    spec, asked = tried_on(p), s3.read(s3.OUT / f"{FIT}.json")["room"]
    eng = engine_for(p, spec)
    frame0 = eng.Engine.frame

    def frame(self):
        out = frame0(self)
        clock.append((self.steps, time.monotonic()))
        return out
    eng.Engine.frame, eng.RunFiles.state = frame, lambda self, sim, *a, **b: sim.state()
    try:
        got, room = go(eng, p, spec, make_bed(eng, p, spec, own), own / "beds", FIT, asked, None, max_frames=p[FIT]["steps"] // 20)
    except eng.EngineStop as stop:                                                   # before the first step: refused, or too few colours
        print(stop)
        return stop.exit_code
    if got["exit_code"]:
        print(got["status"])
        return got["exit_code"]
    (n0, t0), (n1, t1) = clock[len(clock) // 2 - 1], clock[-1]                        # the second half: the first frames wait for the compiler
    print("FIT " + json.dumps(dict(steps=n1, ms=1e3 * (t1 - t0) / (n1 - n0), **room)), flush=True)
    return 0


def fit_words(p, rec, k=0, how="NEW"):
    """The trial in words, for the top of the screen: one line; four where the author has something to decide, the last of them the program's own words for the session.  rec: what it wrote down; k,
    how: its newest attempt and how that one stands."""
    c, bed, rec, times = tried_on(p)["cells"], named(p[FIT]["run"]), rec or {}, {1: "한", 2: "두", 3: "세"}[p[FIT]["again"] + 1]
    says, why, gib = rec.get("status"), rec.get("why") or "까닭 모름", lambda k: f"{rec[k] / 1024:.1f}"
    seen = rec.get("memory_most_mib") is not None
    if says == "FITS":
        words = f"{c} 칸 시험: ✅ 카드에 들어간다"
        if "hours" not in rec:                                                       # its numbers are still on their way to this machine
            return words
        words += f" — 메모리 {gib('memory_most_mib')} / {gib('memory_total_mib')} GiB (남은 것 {gib('memory_free_mib')})" if seen else " — 카드 메모리는 읽지 못함"
        return words + f" · 걸음마다 {rec['ms']:.0f} ms → {c} 칸 한 런 약 {rec['hours']:.0f} 시간 [이른 어림: 알갱이가 닿을수록 걸음이 느려져 {p[FIT]['slower']:g} 배로 셈]"
    if says == "NO_ROOM":
        others = " · ".join(str(q) for q in p["walk"]["grids"] if not q == c)
        if "NO_ROOM_ON_THE_CARD" in why:                                             # refused before anything lay on the card
            short = "시작하기 전에 셈한 메모리가 한도를 넘음"
        else:
            short = f"메모리를 {gib('memory_most_mib')} / {gib('memory_total_mib')} GiB 까지 쓰고 모자람" if seen else "메모리가 모자람"
        return "\n".join([f"⛔ {c} 칸은 이 카드에 들어가지 않는다 (맨 앞 시험 · {short})",
                          f"   정할 것 하나: {c} 칸 대신 {c - 1} 칸으로 돌릴까, 메모리가 더 큰 카드에서 {c} 칸을 돌릴까 → 이 네 줄을 세션에 붙여 준다",
                          f"   {others} 칸 런은 그대로 돈다.  {c} 칸 둘 ({' / '.join(map(named, finest(p)))}) 은 멈춰 두었다: 정하지 않은 채 끝나면 답은 '보류' 다",
                          f"   프로그램의 말: {why}"])
    if says == "GIVEN_UP":
        return f"⚠ {c} 칸 시험을 {times} 번 해도 끝내지 못했다 ({why}) — 계획은 그대로 간다.  {c} 칸이 카드에 들어가는지는 그 런의 차례에서 안다"
    if how == "NEW":
        return f"{c} 칸 시험: 아직 — 잡이 시작하면 맨 먼저 5 분쯤, 가장 큰 침대 ({bed}) 가 카드에 들어가는지 본다"
    if how == "RUNNING":
        return f"{c} 칸 시험: 도는 중 — 가장 큰 침대 ({bed}) 가 카드에 들어가는지 5 분쯤 본다"
    return f"{c} 칸 시험: 끊김 ({k} 번째 · {'그 잡이 사라짐' if how == 'LOST' else why}) → 다시 한다 (모두 {times} 번까지)"


# --- what the lines look at -------------------------------------------------------------------------------------------------------------------------------------------------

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
    return held_back(s3.plan(), out, fit_says())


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

ENDINGS = dict(EIGHT="8 칸으로 됨", TWELVE="12 칸으로 됨", GRID="격자에 달림", SCATTER="흔들림이 큼", HOLD="보류")


def meaning(p, w):
    """What the readings so far say, in words: the ending with what led to it, what follows and what is told beside it; before that only what is known, and no word about stage 5."""
    if w["ending"]:
        return ENDINGS[w["ending"]] + "".join(f"\n    {mark} {q}" for mark, part in (("·", "why"), ("→", "next"), ("+", "beside")) for q in w[part])
    line, grids, out, more = p["walk"]["lines"], p["walk"]["grids"], [], False
    for k, f in w["shares"].items():
        if f:
            out.append(f"{k}: AM 몫 " + " · ".join(f"{c} 칸 {v:.3f}" for c, v in f.items()))
        if len(f) > 1:
            more = True
            out[-1] += f" → 가장 큰 차 {max(f.values()) - min(f.values()):.3f} → 남은 오차는 적어도 " + " · ".join(f"{c} 칸 {v:.3f}" for c, v in at_least(f, grids).items()) + f" (선 {line['left_over']:g})"
    r = w["scatter"]
    if r["n"]:
        out.append(f"{scatter_words(r)}: AM 몫 {r['share']:.4f} (선 {line['scatter']:g}) · 고체 몫 {r['solid']:.4f}")
    out += ["적어도 = 14 칸과 되풀이가 오면 커질 수 있다"] if more else []
    out += [old_words(p, w)] if any(w["old"].values()) else []
    out += [q for q in arm_words(p, w, go=False) if "읽지 못했다" not in q]
    return "아직 없음 (읽은 바탕이 없다)" if not out else "아직 끝이 아니다" + "".join(f"\n    · {q}" for q in out)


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
    fast, slow = q["um_per_step"], q["um_per_step"] * p["lids"][spec["lid"]]["slow_factor"]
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
    k, how = s3.stands(p, FIT, None)
    print(fit_words(p, fit_says() or fit_rec(p), k, how))
    print("\n".join(["도는 것", *running.values()]) if running else "도는 것: " + ("맨 앞의 시험뿐" if how == "RUNNING" else "없음"))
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


# --- bringing it home ------------------------------------------------------------------------------------------------------------------------------------------------------

TEXTS_ALONE = s3.pack                               # of stage 3: takes texts only


def pack(target, partial=False):
    """The tar file of stage 3, and in it the grain maps (numbers and the name of a run; the texts were searched there for names of this machine)."""
    said, beside = io.StringIO(), Path(f"{target}.texts")
    with contextlib.redirect_stdout(said):
        code = TEXTS_ALONE(beside, partial)
    if code:
        print(said.getvalue(), end="")
        return code
    with tarfile.open(beside, "r:gz") as tf:
        files = {m.name: tf.extractfile(m).read() for m in tf}
    files.update({str(f.relative_to(s3.RUN)): f.read_bytes() for f in (s3.OUT / "maps").glob("*.npz")})
    files["SHA256SUMS"] = "".join(f"{hashlib.sha256(raw).hexdigest()}  {name}\n" for name, raw in sorted(files.items()) if not name == "SHA256SUMS").encode()
    with tarfile.open(beside, "w:gz", compresslevel=6) as tf:
        for name, raw in sorted(files.items()):
            ti = tarfile.TarInfo(name)
            ti.size, ti.mode, ti.mtime = len(raw), 0o644, int(time.time())
            tf.addfile(ti, io.BytesIO(raw))
    os.replace(beside, target)
    print(f"PACKED {Path(target).name} · 파일 {len(files)} 개 · {Path(target).stat().st_size / 1e6:.1f} MB · sha256 {s3.sha256(target)} · " + said.getvalue().strip().rsplit(" · ", 1)[1])
    return 0


# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

MINE = (named, walk, pick, take, attempt, press, more_room, tidy, seen_so_far, meaning, status, pack)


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
    if argv[:1] == [FIT]:
        return fit(argv[1])
    return s3.main(argv)
