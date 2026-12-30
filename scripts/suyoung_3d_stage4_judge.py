#!/usr/bin/env python3
"""Reads what stage 4 (how many cells across an SE grain are enough: the load share of AM inside pressed beds on three grids) brought back and says how it ended.  DEVELOPMENT_DATA_ONLY,
physics_result false.

    python3 scripts/suyoung_3d_stage4_judge.py stage4_return.tgz [--save FOLDER]     the ending, the lines that led to it, what it asks of stage 5, the readings
    ... --look                                                                       a return that is not finished: the readings so far, no ending
    ... --tiny KIND                                                                  a trial made on this machine

The lines are those of docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md and nothing else; they stand in the plan (scripts/make_suyoung_3d_stage4_block.py), and the ending is
counted to the letter of that text (by_the_text); the function that the screen on the cluster asked (weigh, scripts/suyoung_3d_stage4_run.py) stands beside it.  Both from the readings counted
here again:
  - the lid: 30 MPa, 300 MPa, and the stop rule asked once more of all frames (as in stage 3, scripts/suyoung_3d_stage3_judge.py)
  - the share, the solid fraction: means once more from the raw frames of the stretch in which the lid stood still; those frames must be the last ones of the curve
  - the share at the end once more from the table of the loads by height, which the runner took from the strain of the points by another formula than the engine's; the solid fraction from the
    volumes in it; and the two conditions under which a run is read at all (why_not_read)
Beside the answer it tells, without a line: how much of the solid is AM in the middle half of the height, force / diameter^2 of every AM grain (the sum of -tau_zz x volume over a grain that is
squeezed by a force F is F x d), how near neighbouring AM grains came, and what the grain maps (out/maps/RUN.npz) add up to.
Of the trial before the plan (out/fit.json: does the largest bed fit on the card?) it takes one thing alone: where that found no room, the runs on that grid were held back and the ending is HOLD.
Refused (exit 2, nothing is judged): files missing, changed or added; another plan, engine, transfer, arithmetic, processor, packing, place in the grid, material or lid program than the plan
says; a run that is not in the plan, or one that may not be read.
Exit 0: a grid is enough (8 or 12 cells).  1: another ending.  Needs NumPy only.
"""
from __future__ import annotations

import argparse
import copy
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
import io
import json
import math
from pathlib import Path
import re
import statistics
import sys
import zipfile

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import make_suyoung_3d_stage4_block as mk  # noqa: E402
import suyoung_3d_stage3_judge as three  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage4_run as rn  # noqa: E402

Refused, need, tick = three.Refused, three.need, three.tick
OLD = "scripts/suyoung_3d_am_benchmark.py"
AM = dict(e_gpa=140.0, nu=0.25, sigma_y_gpa=10.0, rho=4.85 / 1.64)
SE = dict(e_gpa=22.06, nu=0.36, rho=1.0)
BREAKS_MPA, NEIGHBOUR_UM = (67.0, 207.0), 0.65           # force / diameter^2 at which single particles broke (sharp tip, flat plate); gap up to which two AM grains count as neighbours: docs/design_basis.md C2 and 7
near = lambda a, b, by=1e-6: a is None and b is None or a is not None and b is not None and abs(a - b) <= by * max(1.0, abs(a), abs(b))


# The numbers that registration_draft.md 3 and 4 print, as they are printed; they were fixed before any result.  on: on 8 and on 12 cells, what the widest difference and what the one between 12 and
# 14 cells is multiplied by; line_up: the part of the difference between 8 and 14 cells; more: packings that stage 5 takes when the two differ by more than this.
TEXT = dict(on=(("2.33", "10.5"), ("1.56", "7")), line_up="0.22", more=(("0.084", None), ("0.056", 8), ("0.028", 5)))


def by_the_text(p, w, seen, exact=None):
    """w (what the runner's weigh() makes of the readings) with everything that leads to the ending counted once more to the letter of registration_draft.md 3 and 4: the numbers of the text, and
    exact arithmetic on the readings as they are written down, so that a value on a line lies on it (exact: {run: means of the recorded frames as fractions}; without it the means as noted).  The runner counts with the fractions behind those numbers (7/3, 14/9, 2/9, Student's t) and
    in binary; next to a line the two can part (docs/reviews/rebuttal_compare_mpm3d_base_20261230.md, C).
    Which grains are asked when 12 cells do not do: those of the pair of grids that carries what is left over there (the text left this open; the author settled it on
    30 December, before any reading on 14 cells was there: reading_note_20261230.md beside the text)."""
    if w["ending"] in (None, "HOLD"):
        return w
    line, packs, (coarse, middle, fine) = p["walk"]["lines"], list(p["packs"]), p["walk"]["grids"]
    with localcontext() as many_digits:
        many_digits.prec = 60
        D = lambda v: Fraction(v if isinstance(v, str) else repr(float(v)))
        of = lambda run, what: exact[run][what] if exact else D(seen[run][what])
        off = lambda one, two, what: of(two, what) - of(one, what)
        again, scatter, left = [q for q in w["again"].values() if q], {}, {k: {} for k in packs}
        for what in ("share", "solid"):
            squares = sum(off(q["one"], q["two"], what) ** 2 for q in again)
            scatter[what] = Fraction((Decimal(squares.numerator) / Decimal(squares.denominator * len(again))).sqrt())
            if what == "share":
                calm = squares < len(again) * D(line["scatter"]) ** 2
            for k in packs:
                ab, ac, bc = (abs(off(f"{k}_c{a}", f"{k}_c{b}", what)) for a, b in ((coarse, middle), (coarse, fine), (middle, fine)))
                far, edge = max(ab, ac, bc) + 2 * scatter[what], D(TEXT["line_up"]) * ac + 2 * scatter[what]
                in_line = bc < edge
                wide, near_ = ({c: D(q[i]) * d for c, q in zip((coarse, middle), TEXT["on"])} for i, d in enumerate((far, bc)))
                on = {c: wide[c] if in_line else max(wide[c], near_[c]) for c in wide}
                carry = {f"{middle}-{fine}"} if on[middle] > wide[middle] else {n for n, d in ((f"{coarse}-{middle}", ab), (f"{coarse}-{fine}", ac), (f"{middle}-{fine}", bc)) if d == max(ab, ac, bc)} | ({f"{middle}-{fine}"} if not in_line and near_[middle] == wide[middle] else set())
                left[k][what] = dict(far=far, edge=edge, close=bc, in_line=in_line, on=on, carry=sorted(carry))
        meets = {k: {c: v <= D(line["left_over"]) for c, v in q["share"]["on"].items()} for k, q in left.items()}
        ending, grid = ("SCATTER", None) if not calm else ("EIGHT", coarse) if all(q[coarse] for q in meets.values()) else ("TWELVE", middle) if all(q[middle] for q in meets.values()) else ("GRID", middle)
        at = grid or middle

        def are_many(q):
            moved = [abs(D(b) - D(a)) for a, b in zip(seen[q["one"]]["grains"], seen[q["two"]]["grains"])]
            return sum(moved) ** 2 > D(line["few_grains"]) * sum(d * d for d in moved)
        worst = [w["pairs"][k][n] for k in packs if not meets[k][middle] for n in left[k]["share"]["carry"]] if ending == "GRID" else []
        many = any(map(are_many, worst)) if worst else None
        apart = abs(off(f"{packs[0]}_c{at}", f"{packs[1]}_c{at}", "share"))
        enough = next((n for limit, n in TEXT["more"] if apart > D(limit)), 3)
        se = {}
        for k in packs:
            part, over = 1 - of(f"{k}_c{at}", "share"), left[k]["share"]["on"][at]
            se[k] = dict(part=float(part), left=float(over), ratio=float(over / part) if part > 0 else None, met=part > 0 and over <= D(line["se_part"]) * part)
        plain = {k: {what: dict(q, far=float(q["far"]), edge=float(q["edge"]), close=float(q["close"]), on={c: float(v) for c, v in q["on"].items()}) for what, q in each.items()} for k, each in left.items()}
        out = dict(w, scatter=dict(w["scatter"], share=float(scatter["share"]), solid=float(scatter["solid"]), met=calm), left=plain, meets=meets, ending=ending, grid=grid, at=at, worst=worst, many=many, enough=enough, se=se,
                   se_told=ending in ("EIGHT", "TWELVE") and all(q["met"] for q in se.values()), packings=dict(EIGHT=8, TWELVE=enough, GRID=None if many else 8, SCATTER=8)[ending])
    return dict(out, **rn.said(p, out))


class Return(three.Return):
    """The files of one tar file, after everything that can be checked without weighing a result has been checked.  How the tar file is opened, its sums, the doors of the jobs and the lid
    program are looked at as in stage 3."""

    def __init__(self, tgz, tiny=None, look=False):
        self.files = self._open(tgz)
        self._sums()
        self.manifest, self.plan, want = self.json("MANIFEST.json"), self.json("plan.json"), json.loads(json.dumps(mk.plan(tiny)))
        need(self.plan == want, "ANOTHER_PLAN", "not what the block of this tree runs (different: " + ", ".join(k for k in sorted(set(want) | set(self.plan)) if want.get(k) != self.plan.get(k)) + ")")
        need(self.manifest.get("label") == want["label"] and self.manifest.get("physics_result") is False and self.manifest.get("stage") == want["stage"], "ANOTHER_LABEL")
        self.arch = "cuda" if self.plan["arch"] == "cuda" else "x64"
        for name in [q for q in self.files if re.fullmatch(r"out/door\.\w+\.json", q)]:
            self._door(name)
        self.runs = {q["run"]: q for name in sorted(self.files) if re.fullmatch(r"out/runs/\w+\.json", name) for q in [self.json(name)]}
        need(self.runs, "NOTHING_CAME_BACK")
        asked = {q["run"]: q for q in self.plan["walk"]["runs"]}
        for run, q in self.runs.items():
            need(run in asked, "RUN_NOBODY_ASKED_FOR", run)
            need(q["spec"] in (asked[run], None), "OTHER_RUN_THAN_ASKED_FOR", run)
        self.runs = {run: self.runs[run] for run in asked if run in self.runs}                      # in the order of the plan
        self.exact = {}                                                                # {run: means of the frames as fractions}
        self.fit, self.maps = self._fit(look), {}                                     # the trial before the plan; {run: what its map adds up to}
        self.read = {run: self._run(run) for run, q in self.runs.items() if q["status"] == "DONE"}
        stray = [q for q in self.files if q.startswith("out/readings/") and Path(q).stem not in self.read or q.startswith("out/maps/") and Path(q).stem not in {v["engine_name"] for v in self.read.values()}]
        need(look or not stray, "READING_WITHOUT_ITS_RUN", *stray[:3])
        self.seen = rn.held_back(self.plan, {run: dict(failed=q["failed"], **(rn.told(self.read[run]) if run in self.read else {})) for run, q in self.runs.items()}, self.fit)
        self.walk = rn.walk(self.plan, self.seen)
        need(look or self.walk["ending"], "NOT_FINISHED", ", ".join(q["run"] for q in self.walk["runs"]))
        need(look or self.manifest.get("ending") == self.walk["ending"], "ENDING_DIFFERS", f"the runner said {self.manifest.get('ending')}, the readings say {self.walk['ending']}")
        self.said = by_the_text(self.plan, self.walk, self.seen, self.exact)                       # what counts; the runner's own answer stands beside it

    def _fit(self, look):
        """The trial before the plan: of this plan, and decided.  Where it found no room, no run on that grid can have been begun."""
        name, p = "out/fit.json", self.plan
        if look and name not in self.files:
            return None
        q = self.json(name)
        need((q["label"], q["physics_result"], q["plan_sha256"], q["run"]) == (p["label"], False, self.manifest["plan_sha256"], p[rn.FIT]["run"]), "ANOTHER_TRIAL", name)
        need(look or q["status"] in rn.DECIDED, "NOT_FINISHED", "the trial before the plan")
        there = [run for run in rn.finest(p) if run in self.runs]
        need(not (q["status"] == "NO_ROOM" and there), "HELD_BACK_AND_YET_THERE", *there)
        return q

    def curve(self, name):
        rows = self.files.get(f"out/curves/{name}.csv", b"").decode().splitlines()
        need(rows and rows[0] == ",".join(rn.CURVE), "MISSING", f"the frames of {name}")
        value = lambda k, q: q if k == "phase" else None if q == "" else float(q)
        return [{k: value(k, q) for k, q in zip(rn.CURVE, row.split(","))} for row in rows[1:]]

    def _run(self, run):
        """One reading, with everything it rests on: who made it, from which bed, under which lid."""
        p, rec, got = self.plan, self.runs[run], self.json(f"out/readings/{run}.json")
        spec, name = got["spec"], got["engine_name"]
        need(got["run"] == run == spec["run"] and spec == rec["spec"] and name == rec["engine_name"], "ANOTHER_RUN", run)
        need(got["label"] == p["label"] and got["physics_result"] is False, "ANOTHER_LABEL", run)
        receipt, lid, k, cells = self.json(f"out/beds/{name}.json"), p["lids"][spec["lid"]], p["packs"][spec["pack"]], rn.cells_of(p, spec)
        want = dict(code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"][OLD], transfer=p["engine"]["transfer"], contact=p["engine"]["contact_rule"], touch=p["engine"]["touch_rule"],
                    wall_touch=p["engine"]["wall_touch_rule"], friction=[[spec["mu_am"], spec["mu_am"]], [spec["mu_am"], spec["mu"]]], target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"],
                    servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], hold_steps=p["hold_steps"], **{f"material_0_AM_{q}": v for q, v in AM.items()}, **{f"material_1_SE_{q}": v for q, v in dict(SE, sigma_y_gpa=spec["sy"]).items()})
        for q in receipt["parts"]:
            need(q["arch"] == self.arch, "ANOTHER_PROCESSOR", run, q["arch"])
            need(q["settings"].get("code_sha256") == want["code_sha256"], "ANOTHER_ENGINE", run)
            need(q["settings"].get("transfer") == want["transfer"], "OTHER_TRANSFER", run, q["settings"].get("transfer"))
            need(q.get("fast_math") is False, "OTHER_ARITHMETIC", run, f"fast_math {q.get('fast_math')}")
            for a, v in want.items():
                have = q["settings"].get(a)
                need(near(have, v, 1e-12) if isinstance(v, float) and isinstance(have, (int, float)) else have == v, "OTHER_SETTINGS", run, f"{a} = {have}, the plan says {v}")
            need(not q.get("changed"), "OTHER_SETTINGS", run, f"changed on the way: {q.get('changed')}")
        need((got["engine_sha256"], got["transfer"], got["fast_math"], got["plan_sha256"]) == (want["code_sha256"], want["transfer"], False, self.manifest["plan_sha256"]), "ANOTHER_ENGINE", run, "the reading says otherwise")
        bed = dict(kind="packing", pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=k["n_se"], n_am=k["n_am"], cells_per_d_se=cells, shifted_cells=spec["shift"] if any(spec["shift"]) else None)
        need({q: receipt["bed"].get(q) for q in bed} == bed and got["pack_sha256"] == k["sha256"] and receipt["bed_sha256"] == got["bed_sha256"] and receipt["grid"][:2] == [round(p["box"][q] * cells) for q in ("lx_um", "ly_um")], "ANOTHER_PACKING", run)
        q = p["beds"][rn.key(spec)]
        need((receipt["points"], receipt["surface_points"]) == (q["points"], q["marks"]), "ANOTHER_PACKING", run, "points")
        view = copy.copy(self)                                                       # the stop rule of a bed with AM counts its steps by the grid; everything else is asked as in stage 3
        view.plan = dict(p, still=p["still"][str(spec["cells"])], hold_most=10 ** 9)
        three.Return._lid(view, run, spec, receipt, got)
        self._share(run, got)
        self._pairs(run, got)
        self.maps[run] = self._map(run, got)
        return got

    def _share(self, run, got):
        """The registered numbers once more, from the raw frames and from the table of the loads."""
        p, spec, name, area = self.plan, got["spec"], got["engine_name"], self.plan["box"]["lx_um"] * self.plan["box"]["ly_um"]
        steps, curve = p["still"][str(spec["cells"])]["steps"], self.curve(name)
        need(f"out/windows/{name}.txt" in self.files, "MISSING", f"the last frames of {name}")
        try:
            rows = [json.loads(q) for q in self.files[f"out/windows/{name}.txt"].decode().splitlines()]
        except ValueError as exc:
            raise Refused(f"NOT_READABLE: the last frames of {name}: {exc}") from exc
        need(len(rows) == steps // 20 and [q["steps"] for q in rows] == [q["steps"] for q in curve[-len(rows):]], "FRAMES_MISSING", run, "the stretch in which the lid stood still")
        for a, b in zip(rows, curve[-len(rows):]):
            need(a["phase"] == "hold" and all(near(a[k], b[k], 1e-7) for k in ("p_lid_gpa", "p_floor_gpa", "p_inside_gpa", "am_share_inside", "solid_fraction", "porosity", "lid_height_um")), "READING_DIFFERS", run, f"frame {a['steps']} and the curve")
        mean = rn.window_of(rows, steps)[1]
        need(set(mean) == set(got["window"]) and all(all(near(a, b, 1e-9) for a, b in zip(v, got["window"][k])) and len(v) == len(got["window"][k]) if isinstance(v, list) else near(v, got["window"][k], 1e-9) for k, v in mean.items()), "READING_DIFFERS", run, "means")
        table, end, n_am = got["loads"], rows[-1], p["packs"][spec["pack"]]["n_am"]
        need(all(len(table[k]) == rn.SLICES for k in ("am", "se", "am_um3", "se_um3")) and near(table["height_um"], end["lid_height_um"], 1e-6), "READING_DIFFERS", run, "the table by height")
        share, inside = rn.share_of(table, area)
        need(not 0 in (end["p_inside_gpa"], mean["p_lid_gpa"]), "NO_READING", run, "a pressure of nothing")
        why = rn.why_not_read(p, mean, end, share, inside)
        need(why is None, "NO_READING", run, why)
        self.exact[run] = {k: sum(Fraction(repr(q[name])) for q in rows) / len(rows) for k, name in (("share", "am_share_inside"), ("solid", "solid_fraction"))}
        need(all(abs(float(v) - mean[k]) < 1e-12 for k, v in self.exact[run].items()), "READING_DIFFERS", run, "means")
        need(near(share, got["at_end"]["share"], 1e-9), "READING_DIFFERS", run, f"share at the end {share:.5f}, noted {got['at_end']['share']:.5f}")
        need(len(table["grains_band"]) == len(table["grains_whole"]) == n_am and near(sum(table["grains_band"]), sum(table["am"][rn.BAND[0]:rn.BAND[1]]), 1e-6) and near(sum(table["grains_whole"]), sum(table["am"]) + table["behind"]["am"], 1e-6),
             "READING_DIFFERS", run, "the loads of the grains do not add up")
        solid = (sum(table["am_um3"]) + sum(table["se_um3"]) + sum(table["behind_um3"].values())) / (area * table["height_um"])
        need(abs(solid - end["solid_fraction"]) < 1e-4, "READING_DIFFERS", run, f"solid fraction from the volumes {solid:.5f}, the frame says {end['solid_fraction']:.5f}")
        need(abs(1.0 - p["beds"][rn.key(spec)]["solid_um"] / end["lid_height_um"] - end["porosity"]) < 1e-4, "SOLID_MISSING", run)

    def _pairs(self, run, got):
        """Pairs of AM grains: every one once, their numbers in order, distances that can be."""
        p, n_am = self.plan, self.plan["packs"][got["spec"]["pack"]]["n_am"]
        number = lambda q: isinstance(q, (int, float)) and math.isfinite(q)
        need(all(len(q) == 4 and all(map(number, q)) and 0 <= q[0] < q[1] < n_am and 0.0 <= q[3] <= q[2] < p["pairs_within"] * p["box"]["d_am_um"] for q in got["pairs"]) and len({(q[0], q[1]) for q in got["pairs"]}) == len(got["pairs"]),
             "READING_DIFFERS", run, "pairs of AM grains")

    def _map(self, run, got):
        """The grain map of a run is the one that was noted, made as the plan says.  Returns what it adds up to: part of the volume under the lid that is filled, part of the solid in the middle half
        of the height that is AM."""
        import numpy as np
        p, name, pack = self.plan, f"out/maps/{got['engine_name']}.npz", self.plan["packs"][got["spec"]["pack"]]
        need(name in self.files, "MISSING", name)
        need(hashlib.sha256(self.files[name]).hexdigest() == got["map"]["sha256"], "MAP_DIFFERS", run, "its bytes are not those that were noted")
        try:
            with np.load(io.BytesIO(self.files[name]), allow_pickle=False) as q:
                grain, is_am, voxel, height = q["grain"], q["is_am"], float(q["voxel_um"]), float(q["height_um"])
        except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile) as exc:
            raise Refused(f"NOT_READABLE: {name}: {type(exc).__name__}: {exc}") from exc
        shape = (round(p["box"]["lx_um"] / voxel), round(p["box"]["ly_um"] / voxel), math.ceil(got["loads"]["height_um"] / voxel - 1e-9))
        need(voxel == p["map_voxel_um"] and near(height, got["loads"]["height_um"], 1e-9) and grain.dtype == np.uint16 and grain.shape == shape and is_am.tolist() == [i < pack["n_am"] for i in range(pack["n_am"] + pack["n_se"])]
             and int(grain.max()) <= len(is_am), "MAP_DIFFERS", run, f"{grain.dtype} {grain.shape}, voxels of {voxel} um, height {height}")
        thick = np.minimum(voxel, height - voxel * np.arange(shape[2]))                                       # the lid cuts the uppermost layer
        full, am = np.count_nonzero(grain, axis=(0, 1)), np.append(False, is_am)[grain].sum((0, 1))
        middle = np.abs(voxel * (np.arange(shape[2]) + 0.5) - 0.5 * height) <= 0.25 * height
        return dict(filled=float((full * thick).sum() / (shape[0] * shape[1] * height)), am=float(am[middle].sum() / max(1, full[middle].sum())))


def force_by_size(table, d_um):
    """Force / diameter^2 of every AM grain (MPa), as a crushing test gives it: the sum of -tau_zz x volume over the whole grain is force x diameter."""
    return [1e3 * q / d_um ** 3 for q in table["grains_whole"]]


def above(force):
    """How many grains lie above each of the two strengths."""
    return [sum(q > limit for q in force) for limit in BREAKS_MPA]


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What it says
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

SAYS = dict(EIGHT="8 칸으로 됨 — 남은 오차가 두 충전 모두 선 안이다.  수렴했다는 말이 아니다", TWELVE="12 칸으로 됨 — 8 칸은 모자라고 12 칸은 두 충전 모두 선 안이다.  수렴했다는 말이 아니다", GRID="격자에 달림 — 12 칸으로도 남은 오차가 선을 넘는다",
            SCATTER="흔들림이 큼 — 격자 이야기를 하지 않는다", HOLD="보류 — 까닭을 먼저 본다")


def report(r, tgz=None):
    p, w = r.plan, r.said
    out = "# 단계 ④ AM 하중 몫과 격자 — 판정\n\n"
    out += f"> {p['label']} · physics_result false" + (f" · 묶음 sha256 {hashlib.sha256(Path(tgz).read_bytes()).hexdigest()}" if tgz else "") + "\n> 기준 = `docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md` 그대로 · 정밀한 셈 · 고친 엔진 (배정밀도로 옮김)\n"
    y = p["yield_gpa"]
    out += f"> 항복 (단계 ③) = 마찰 0.5 에서 {y['mu05']} GPa" + ("" if y["mu00"] is None else f" · 마찰 0 에서 {y['mu00']} GPa") + f"\n> 판 = {p['lid_of']}\n"
    if w["ending"]:
        other = [f"{words} {a} ↔ {b}" for words, k in (("끝", "ending"), ("충전 수", "packings"), ("여러 알갱이인가", "many")) for a, b in [(r.walk[k], w[k])] if not a == b]
        out += "> 셈 = 등록 글에 적힌 수 그대로 (2.33 · 1.56 · 0.22 · 0.028 · 0.056 · 0.084) · 십진수 / 서버 화면의 셈 (그 수들의 바탕인 분수 · 이진수) 은 " + ("**다른 답이다** (서버 ↔ 글): " + " · ".join(other) + " → 글을 따른다" if other else "같은 답이다") + "\n"
    if p["arch"] != "cuda":
        out += "> **이 기계에서 만든 아주 작은 시험이다 — 값에 뜻이 없다**\n"
    if w["ending"]:
        out += f"\n## {SAYS[w['ending']]}\n\n" + "".join(f"- {q}\n" for q in w["why"]) + "\n**단계 ⑤ 에서**\n\n" + "".join(f"- {q}\n" for q in w["next"]) + "\n**늘 함께 적는 것**\n\n" + "".join(f"- {q}\n" for q in w["beside"])
    else:
        out += "\n## 덜 끝난 묶음 — 판정이 아니다\n\n- 아직 돌 런: " + " / ".join(rn.named(q["run"]) for q in w["runs"]) + f"\n- 지금까지: {rn.meaning(p, w)}\n".replace("\n    · ", "\n  - ")
    out += "\n### 선\n\n| 무엇 | 선 | 값 | 선 안인가 |\n|---|---|---|---|\n" + "".join(f"| {a} | {b} | {c} | {tick(d)} |\n" for a, b, c, d in w["table"])
    for c, q in w["between"].items():
        if q:
            out += f"\n- 충전 사이 ({c} 칸 · s202 − s101): AM 몫 {q['share']:+.4f} · 고체 몫 {q['solid']:+.4f}"
    for run, q in w["again"].items():
        if q:
            out += f"\n- 되풀이 ({rn.named(run)}) − 바탕: AM 몫 {q['share']:+.4f} · 고체 몫 {q['solid']:+.4f}"
    out += "\n\n### 읽은 것 (뚜껑이 멈춘 동안의 평균)\n\n| 런 | AM 몫: 안쪽 | 그 사이 가장 낮은 · 높은 | 뚜껑 · 바닥 | 고체 몫 | 기공 % | 높이 µm | 뚜껑 · 안쪽 · 바닥 MPa | 유지 (걸음) | 30 MPa 때 기공 % | 못 푼 마디 (한 걸음에) | 잃은 겉면 점 % | 겉면 점이 없는 쌍 (한 프레임에 · 유지의 처음 10 % → 마지막 10 %) |\n" + "|---" * 13 + "|\n"
    two = lambda q: "–" if q is None else f"{q:.3f}"
    for q in p["walk"]["runs"]:
        g = r.read.get(q["run"])
        if g is None:
            continue
        v, n = g["window"], g["window"]["frames"]
        hold = [f for f in r.curve(g["engine_name"]) if f["phase"] == "hold"]
        few = max(1, len(hold) // 10)
        tail, bare = hold[-n:], [sum(f["pairs_without_surface_points"] for f in part) / few for part in (hold[:few], hold[-few:])]
        out += (f"| {rn.named(q['run'])} | **{v['share']:.4f}** | {v['share_lowest']:.4f} · {v['share_highest']:.4f} | {two(v['am_share_lid'])} · {two(v['am_share_floor'])} | {v['solid']:.4f} | {v['porosity_pct']:.2f} | {v['height_um']:.3f} | "
                f"{1e3 * v['p_lid_gpa']:.1f} · {1e3 * v['p_inside_gpa']:.1f} · {1e3 * v['p_floor_gpa']:.1f} | {g['steps_hold']:,} | {(g['slowed'] or {}).get('porosity_pct', math.nan):.1f} | {sum(f['unsolved'] for f in tail) / (20 * n):.1f} | {100 * g['at_end']['lost'] / g['surface_points']:.3f} | {bare[0]:.1f} → {bare[1]:.1f} |\n")
    out += "\n- 겉면 점이 닿은 면에서 흩어져 없어지면 침대가 달라지지 않는다.  한 면에 구멍이 나면 두 알갱이가 거기서 파고든다: 그러면 '겉면 점이 없는 쌍' 이 는다 (단계 ③ 의 `trial.md` §4-6).\n"
    out += "\n### 높이에 따른 AM 몫 (유지의 마지막 걸음 · 뚜껑 높이의 몫 · 점의 변형에서 다시 셈)\n\n| 런 | " + " | ".join(f"{i / 10:.1f}–{(i + 1) / 10:.1f}" for i in range(10)) + " |\n" + "|---" * 11 + "|\n"
    for run, g in r.read.items():
        t = g["loads"]
        out += f"| {rn.named(run)} | " + " | ".join(f"{sum(t['am'][2 * i:2 * i + 2]) / (sum(t['am'][2 * i:2 * i + 2]) + sum(t['se'][2 * i:2 * i + 2])):.2f}" for i in range(10)) + " |\n"
    out += told_beside(r)
    n_am = max(k["n_am"] for k in p["packs"].values())
    out += f"\n### 어느 알갱이가 만든 차인가 (AM 알갱이마다 침대 안쪽 하중의 몫 × 1000)\n\n| 짝 | " + " | ".join(map(str, range(n_am))) + f" | 몇 알갱이 (1–{n_am}) | 같은 쪽 (0–1) |\n" + "|---" * (n_am + 3) + "|\n"
    for words, q in [(rn.two_grids(q), q) for each in w["pairs"].values() for q in each.values() if q] + [(rn.named(run), q) for kind in ("again", "friction", "speed") for run, q in w[kind].items()]:
        if q:
            out += f"| {words} | " + " | ".join(f"{1e3 * (b - a):+.0f}" for a, b in zip(r.seen[q["one"]]["grains"], r.seen[q["two"]]["grains"])) + f" | {q['grains']:.1f} | {q['same_way']:.2f} |\n"
    broke = [f"{rn.named(run)}: {rn.reason(q)}".replace("|", "/") for run, q in r.runs.items() if q["failed"]]
    if broke:
        out += "\n- 스스로 멈춘 런 (다시 하지 않는다): " + " · ".join(broke) + "\n"
    out += "\n### 시간과 카드\n\n| 런 | 점 | 걸음 | 한 걸음 (ms) | 시간 | 카드 메모리 (GiB) | 색 (AM + SE) · 격자의 층: 시작할 때마다 |\n" + "|---" * 7 + "|\n"
    total = 0.0
    for run, q in r.runs.items():
        spent = sum(a.get("seconds", 0.0) for a in q["attempts"])
        total += spent
        clocks = [r.json(f) for f in sorted((f for f in r.files if re.fullmatch(rf"out/clock/{run}\.\d+\.json", f)), key=lambda f: int(f.split(".")[-2]))]
        steps, used = sum(c["steps"] for c in clocks), [c["memory_used_mib"] for c in clocks if c.get("memory_used_mib")]
        out += (f"| {rn.named(run)} | {p['beds'][rn.key(q['spec'])]['points']:,} | {steps:,} | {1e3 * sum(c['steps'] * (c['s_per_step'] or 0) for c in clocks) / steps if steps else math.nan:.1f} | {spent / 3600:.2f} | {format(max(used) / 1024, '.1f') if used else '–'} | "
                + " → ".join(f"{c['colours'][0]} + {c['colours'][1]} · {c['layers']}" for c in clocks) + " |\n")
    out += f"\n카드 시간 모두 {total / 3600:.1f}.\n"
    if r.fit:                                                                        # the first line of the screen, and where there is one the last: what stands between them is for the author at the screen
        said = rn.fit_words(p, r.fit, len(r.fit["attempts"]), r.fit["status"]).splitlines()
        out += "\n- 맨 앞의 시험 (읽는 값이 아니다) — " + "  ".join(dict.fromkeys(q.strip() for q in (said[0], said[-1]))) + "\n"
    if s3.sha256(HERE / "suyoung_3d_stage4_run.py") != p["code"]["files"][mk.RUNNER]:
        out += "\n이 묶음을 만든 실행기는 지금 이 트리의 것과 다르다.\n"
    return out


def kept(r, run):
    """What stays of a reading in the repository (the return itself does not go there): the means, the loads and volumes by height and by grain, the pairs of AM grains, what the map adds up to."""
    g = r.read[run]
    return dict(g["window"], loads=g["loads"], am_volume_share=rn.am_volume_share(g["loads"]), force_by_size_mpa=force_by_size(g["loads"], r.plan["box"]["d_am_um"]), pairs=g["pairs"], map=r.maps[run])


def told_beside(r):
    """The readings that have no line (registration_draft.md 5)."""
    p = r.plan
    out = (f"\n### 함께 남기는 것 (판정 없음)\n\n| 런 | AM: 안쪽 절반의 고체 가운데 부피 몫 · 지는 몫 | 안쪽 하중 − 뚜껑 압력 | AM 알갱이의 힘 ÷ 지름² (MPa): 가장 작은 · 가운데 · 가장 큰 | {BREAKS_MPA[0]:g} · {BREAKS_MPA[1]:g} MPa 를 넘는 알 | AM 끼리 이웃 (틈 {NEIGHBOUR_UM:g} µm 안 · 알마다) "
           "| 가장 가까운 AM 쌍 열의 틈 (µm) | 지도: 찬 몫 · 고체 몫 · 안쪽 절반의 AM 부피 몫 |\n") + "|---" * 8 + "|\n"
    for run, g in r.read.items():
        force, gaps, n_am, m = force_by_size(g["loads"], p["box"]["d_am_um"]), sorted(q[3] for q in g["pairs"]), p["packs"][g["spec"]["pack"]]["n_am"], r.maps[run]
        out += (f"| {rn.named(run)} | {rn.am_volume_share(g['loads']):.3f} · {g['window']['share']:.3f} | {100 * g['window']['p_inside_gpa'] / g['window']['p_lid_gpa'] - 100:+.2f} % | {min(force):.0f} · {statistics.median(force):.0f} · {max(force):.0f} | {' · '.join(map(str, above(force)))} | "
                f"{2 * sum(q <= NEIGHBOUR_UM for q in gaps) / n_am:.2f} | {' · '.join(f'{q:.3f}' for q in gaps[:10]) or '–'} | {m['filled']:.3f} · {g['window']['solid']:.3f} · {m['am']:.3f} |\n")
    return out + ("\n- 힘 ÷ 지름² = 알갱이 하나의 (세로 응력 × 부피) 의 합 ÷ 지름³.  우리 AM 은 깨지지 않는다: 넘는 알이 많을수록 AM 이 지는 몫은 위쪽 끝이다.\n- 틈 = 두 알갱이의 겉면 점 사이의 가장 짧은 거리.  점의 간격이 0.7 칸이라 맞닿은 쌍도 0 이 아니다.\n"
                  "- 지도의 찬 몫은 칸 하나하나를 차거나 빈 것으로 센 값이라 고체 몫과 조금 다르다.\n") + same_pairs(r)


def same_pairs(r):
    """The gap of the same pair of AM grains on every grid: the pairs that carry force lie within a cell of each other.  Listed when that is so on any of the three (a cell of the coarsest)."""
    p, grids = r.plan, r.plan["walk"]["grids"]
    cell = 1.0 / rn.cells_of(p, dict(cells=grids[0]))
    out = f"- 맞닿은 AM 쌍의 틈, 같은 쌍을 격자마다 ({' · '.join(map(str, grids))} 칸 · µm · 어느 격자에서든 {cell:.3f} 안에 든 쌍):\n"
    for k in p["packs"]:
        gap = {c: {(q[0], q[1]): q[3] for q in r.read[f"{k}_c{c}"]["pairs"]} for c in grids if f"{k}_c{c}" in r.read}
        near_ = sorted({pair for each in gap.values() for pair, v in each.items() if v <= cell})
        if near_:
            out += f"  - {k}: " + " / ".join(f"{a}–{b} " + " · ".join(f"{gap[c][a, b]:.3f}" if (a, b) in gap.get(c, {}) else "–" for c in grids) for a, b in near_) + "\n"
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tgz")
    ap.add_argument("--save", type=Path, default=None, metavar="FOLDER", help="also write judge_stage4.md and judge_stage4.json there")
    ap.add_argument("--look", action="store_true", help="a return that is not finished: the readings so far, no ending")
    ap.add_argument("--tiny", default=None, metavar="KIND", help="a trial made with the tiny beds")
    a = ap.parse_args(argv)
    try:
        r = Return(a.tgz, a.tiny, a.look)
        text = report(r, a.tgz)
    except Refused as exc:
        print(f"거부: {exc}\n아무것도 판정하지 않았다." + ("  (읽은 것만 보려면 --look)" if "NOT_FINISHED" in str(exc) else ""), file=sys.stderr)
        return 2
    print(text)
    if a.save is not None:
        a.save.mkdir(parents=True, exist_ok=True)
        (a.save / "judge_stage4.md").write_text(text, encoding="utf-8")
        keep = ("ending", "grid", "packings", "why", "next", "beside", "scatter", "left", "pairs", "between", "again", "friction", "speed", "old", "se", "table")
        (a.save / "judge_stage4.json").write_text(json.dumps(dict(label=r.plan["label"], physics_result=False, yield_gpa=r.plan["yield_gpa"], fit=r.fit, **{k: r.said.get(k) for k in keep}, runner={k: r.walk.get(k) for k in ("ending", "grid", "packings", "many")}, readings={k: kept(r, k) for k in r.read}), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if r.said["ending"] in ("EIGHT", "TWELVE") else 1


if __name__ == "__main__":
    sys.exit(main())
