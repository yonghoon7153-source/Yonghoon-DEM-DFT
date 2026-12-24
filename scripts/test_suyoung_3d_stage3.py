#!/usr/bin/env python3
"""Tests of stage 3 of the Suyoung 3D engine (the yield value of SE from pressed pure-SE beds): the walk, the stop rule, the reading, the lanes, the block, the judge.
DEVELOPMENT_DATA_ONLY, physics_result false.  No cluster, no GPU, no registered run.

  Plan        the numbers of the plan are those of the registration text; the packings have their fingerprints; what a bed needs of the card fits
  Walk        what has been read so far -> which runs may start, or how it ends: made-up answers of every kind
  StandStill  when the lid stands still: made-up holds
  Reading     beds whose porosity is known without the program
  Lanes       jobs that work in one folder, with a stand-in for the engine: no run twice, cut and gone on, a dead job, one taken for dead, failures, more room, what is packed
  Judge       made-up returns of the real plan: the endings, every line missed, foreign and incomplete returns refused
  Blocks      the finished block is what the generator makes and keeps the rules; its engine is that of block 2c; what was taken over from its runner is still the same
  Paste       the block in an empty home of a stand-in cluster: writes, checks, submits nothing; lines of jobs beside other jobs; what keeps them back; stop, collect
  Schedule    (needs Taichi) the lid program of the plan in the engine's own schedule; what the real plan gives the engine
  Press       (needs Taichi) a tiny bed pressed, cut, gone on, held twice as long, read
  EndToEnd    (slow, needs Taichi) the block with tiny beds, pasted, submitted beside other jobs, cut, a node going down, a run that breaks down; three endings; collected, judged

  python scripts/test_suyoung_3d_stage3.py                 all but the slow part (parts with Taichi only where it is installed)
  python scripts/test_suyoung_3d_stage3.py --selftest      the quick part alone (NumPy only)
  python scripts/test_suyoung_3d_stage3.py --slow EndToEnd [--keep FOLDER]       about 20 minutes, two processor threads.  GPU2_TEST_PYTHON = interpreter with the versions of the
                                                           cluster (else this one); --keep leaves the trial in FOLDER
"""
from __future__ import annotations

import functools
import hashlib
import heapq
import importlib.util
import inspect
import io
import json
import math
import os
from pathlib import Path
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import types
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
SELFTEST, SLOW, KEEP = "--selftest" in sys.argv, "--slow" in sys.argv, None
HERE_TAICHI = importlib.util.find_spec("taichi") is not None

import make_suyoung_3d_stage3_block as mk  # noqa: E402
import suyoung_3d_stage3_judge as jd  # noqa: E402
import suyoung_3d_stage3_run as rn  # noqa: E402
import test_suyoung_3d_engine_gpu2 as g2  # noqa: E402  (the stand-in for Slurm)

GRID = [0.22, 0.27, 0.33, 0.40, 0.49, 0.60, 0.73]


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="stage3_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def curve(sy, middle=0.36, step=8.0):
    """Made-up answer of a bed: 11.5 % at the yield 'middle', 8 points of porosity per step of the grid (memo of 11-12)."""
    return 11.5 + step * math.log(sy / middle) / math.log(1.22)


def lanes_at_work(p, cards, middle, zero):
    """(hours until the end, hours of cards spent, hours a card waited) when the lanes take their runs as the runner does and every run takes the hours of the table."""
    seen, running, at_work, free, t, spent, idle = {}, {}, [], {k: 0.0 for k in range(cards)}, 0.0, 0.0, 0.0
    while True:
        w = rn.walk(p, seen)
        for k in sorted(free):
            todo = [q for q in w["runs"] if q["run"] not in running]
            if todo:
                running[todo[0]["run"]] = todo[0]
                heapq.heappush(at_work, (t + rn.hours_of(p, todo[0]), k, todo[0]["run"]))
                spent += rn.hours_of(p, todo[0])
            if todo or w["ending"] or w["last"]:
                idle += t - free.pop(k)
        if not at_work:
            return t, spent, idle
        t, k, run = heapq.heappop(at_work)
        q = running.pop(run)
        seen[run] = dict(porosity_pct=curve(q["sy"], middle if q["mu"] else zero))
        free[k] = t


FIRM_HOURS = ((0.36, 0.43, "두 점 (짐작대로)", 56, 28, 20), (0.44, 0.53, "세 점", 71, 36, 25), (0.70, 0.73, "다섯 점", 94, 51, 35))          # hours of the second variant: one, two, three cards


class Plan(Temp):
    def test_the_numbers_are_those_of_the_registration(self):
        """Nobody can move a number of the program alone: the text says the same."""
        p, text = mk.plan(), (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        w, lid = p["walk"], p["lids"]["main"]
        self.assertEqual((w["grid"], w["goal_pct"], w["mean_pct"], w["each_pct"], w["fall_pct"], w["tries"]), (GRID, 11.5, [10.5, 12.5], [9, 14], 0.5, 2))
        self.assertEqual(w["arms"], dict(mu05=dict(mu=0.5, start=0.33, packs=["p1", "p2", "p3"], most=len(GRID)), mu00=dict(mu=0.0, start=0.40, packs=["p1"], most=3)))
        self.assertIn(" · ".join(f"{q:.2f}" for q in GRID) + " GPa", text)
        for words in ("마찰 0.5 는 0.33, 마찰 0 은 0.40 에서 시작", "평균이 10.5–12.5 % 이고 셋 모두 9–14 % 안", "0.5 %p 넘게 내려감", "297–303 MPa", "3 MPa 이하", "0.1 %p 이하", "20 만 걸음", "200003 · 200009 · 200017",
                      "2 µm (알갱이 둘) 씩", "DEVELOPMENT_DATA_ONLY", "physics_result: false"):
            self.assertIn(words, text)
        self.assertEqual({k: (q["line_pct"], q["runs"]) for k, q in w["checks"].items()}, dict(cells=(1.0, ["q_cells12", "q_cells16"]), side=(1.0, ["q_side10", "q_side20"]), height=(1.0, ["q_side10", "q_height20"]),
                                                                                              speed=(0.5, ["near", "q_slow"]), hold=(0.5, ["near", "q_hold2"])))
        self.assertEqual(p["still"], dict(steps=10000, pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1))
        self.assertEqual((p["hold_most"], p["cut_um"], p["target_gpa"], p["damp_hold"], p["start_solid"]), (200000, 2.0, 0.30, 0.05, 0.30))
        self.assertAlmostEqual(lid["slow_at"] * p["target_gpa"], 0.030, 12)                                   # 30 MPa
        self.assertEqual((lid["mach"], lid["mach"] * lid["slow_factor"]), (0.01, 0.005))
        self.assertAlmostEqual(0.01 * lid["servo_kp"] * lid["mach"] * lid["slow_factor"], 1e-4, 15)               # 1 % short -> Mach 1e-4
        half = p["lids"]["half"]                                                                             # the slow part of the way at half the speed; the way to 30 MPa and the hold as they are
        self.assertEqual((half["mach"], half["slow_at"], half["mach"] * half["slow_factor"]), (0.01, lid["slow_at"], 0.0025))
        self.assertAlmostEqual(0.01 * half["servo_kp"] * half["mach"] * half["slow_factor"], 1e-4, 15)
        self.assertIn("DEVELOPMENT_DATA_ONLY", p["label"])
        self.assertIs(p["physics_result"], False)
        self.assertEqual((p["engine"]["transfer"], p["engine"]["contact_rule"], p["engine"]["touch_rule"], p["engine"]["wall_touch_rule"], p["env"]), ("double", "simultaneous", "local_gap", "local_gap", dict(TI_FAST_MATH="0")))

    def test_the_seal(self):
        """Sealed on 2026-12-24 before any registered bed was pressed: text, blocks, runner, judge and engine are the files of SEAL.sha256.  The seal is never written anew to make this pass."""
        lines = [q.split("  ") for q in (mk.FOLDER / "SEAL.sha256").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(lines), 11)
        for want, name in lines:
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), want, name)

    def test_the_packings(self):
        """Seeds: the smallest primes above two hundred thousand.  Grains: as many as make the pressed height of the table; the first seed for every bed of the checks."""
        p = mk.plan()
        prime = lambda n: n > 1 and all(n % q for q in range(2, int(math.isqrt(n)) + 1))
        self.assertEqual([p["packs"][q]["seed"] for q in ("p1", "p2", "p3")], [n for n in range(200001, 200100) if prime(n)][:3])
        self.assertEqual({k: (q["n"], q["side_um"], q["seed"]) for k, q in p["packs"].items()}, dict(p1=(1690, 10.0, 200003), p2=(1690, 10.0, 200009), p3=(1690, 10.0, 200017), small=(211, 5.0, 200003), wide=(6761, 20.0, 200003), tall=(3380, 10.0, 200003)))
        for q, height in dict(p1=10, small=5, wide=10, tall=20).items():
            k = p["packs"][q]
            self.assertAlmostEqual(k["n"] * math.pi / 6 / (k["side_um"] ** 2 * (1 - 0.115)), height, delta=0.02 * height)
        text = (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        for name in ("small",) if SELFTEST else ("p1", "p2", "p3", "small"):                                   # the two larger ones take minutes: checked by every run before its first step
            k = p["packs"][name]
            c, height = rn.grains(k["n"], k["side_um"], k["seed"], p["start_solid"])
            self.assertEqual(rn.pack_sha256(c), k["sha256"], name)
            self.assertAlmostEqual(k["n"] * math.pi / 6 / (k["side_um"] ** 2 * height), 0.30, 12)
            self.assertTrue(0.5 < c[:, 2].min() and c[:, 2].max() < height - 0.5)
            d = c[:, None] - c[None]
            d[..., :2] -= k["side_um"] * np.round(d[..., :2] / k["side_um"])
            r = np.sqrt((d ** 2).sum(-1)) + 9.0 * np.eye(len(c))
            self.assertGreaterEqual(r.min(), 1.02)                                                           # no two grains touch
        for name, k in p["packs"].items():
            self.assertIn(k["sha256"], text, name)

    def test_the_packing_is_that_of_the_pilot(self):
        """Grain for grain what se_bed.py of the draft makes (its text up to the command line)."""
        text = (mk.FOLDER / "se_bed.py").read_text()
        here = dict(np=np, math=math)
        exec(text[text.index("def random_pack"):text.index("p = argparse")], here)
        for n, side, seed in ((60, 3.0, 5), (24, 2.5, 101)):
            (a, h), (b, k) = here["random_pack"](n, side, side, 0.30, seed), rn.grains(n, side, seed, 0.30)
            self.assertTrue(np.array_equal(a, b) and h == k)

    def test_the_second_variant(self):
        """A servo twice as firm that looks at twice as many frames: nothing else is different, and the text says so before any result."""
        one, two = mk.plan(), mk.plan(firm=True)
        self.assertEqual({k for k in two if one.get(k) != two[k]}, {"variant", "lids", "servo_mean_frames", "beds"})
        self.assertEqual((set(one) - set(two), set(two) - set(one), one["servo_mean_frames"], two["servo_mean_frames"]), (set(), {"variant"}, 10, 20))
        for k, lid in two["lids"].items():
            self.assertEqual(dict(lid, servo_kp=lid["servo_kp"] / 2), one["lids"][k])
            self.assertAlmostEqual(0.01 * lid["servo_kp"] * lid["mach"] * lid["slow_factor"], 2e-4, 15)
        for k, q in two["beds"].items():                                                                       # the hold of the time table
            self.assertEqual(dict(q, steps_hold=0), dict(one["beds"][k], steps_hold=0))
            self.assertLess(q["steps_hold"], one["beds"][k]["steps_hold"])
        text = (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("## 13. "), 1)
        for words in ("Mach 2 × 10⁻⁴", "스무 프레임", mk.FIRM["block"]):
            self.assertIn(words, text.split("## 13. ")[1])
        self.assertIn("`servo_kp 2`", text.split("## 13. ")[0])

    def test_the_table_of_the_registration(self):
        """Steps, hours and memory of every bed, and the sums, as they stand in the text."""
        text = (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        self.table(mk.plan(), text.split("## 13. ")[0], ((0.36, 0.43, "두 점 (짐작대로)", 65, 33, 23), (0.44, 0.53, "세 점", 82, 41, 29), (0.70, 0.73, "다섯 점", 109, 59, 41)))

    def test_the_table_of_the_second_variant(self):
        text = (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        self.table(mk.plan(firm=True), text.split("## 13. ")[1], FIRM_HOURS)

    def table(self, p, text, sums):
        for words, pack, cells, lid in (("본 침대 (걷기", "p1", 12, "main"), ("확인 (보간한", "p2", 12, "main"), ("마찰 0 의 팔", "p1", 12, "main"), ("자격 · 격자 (12 칸", "small", 12, "main"), ("자격 · 격자 (16 칸", "small", 16, "main"), ("자격 · 옆 크기 (바탕", "p1", 8, "main"),
                                        ("자격 · 옆 크기 (두 배", "wide", 8, "main"), ("자격 · 높이 (두 배", "tall", 8, "main"), ("자격 · 판 반 속도", "p1", 12, "half"), ("자격 · 유지 두 배", "p1", 12, "longer")):
            q, spec = p["beds"][f"{pack}@{cells}"], dict(pack=pack, cells=cells, lid=lid)
            hours = rn.hours_of(p, spec)
            row = next(r for r in text.splitlines() if r.startswith(f"| {words}")).split(" | ")
            self.assertEqual((row[3].replace(",", ""), row[4]), (str(p["packs"][pack]["n"]), f"{q['points_m']:.1f}"), words)
            self.assertEqual(row[5], f"{mk.memory_gb(p, pack, cells):.1f}", words)
            self.assertAlmostEqual(float(row[6]), 1e-3 * hours * 3.6e6 / q["ms"], delta=0.51, msg=words)
            self.assertAlmostEqual(float(row[7]), hours, delta=0.051, msg=words)
        for middle, zero, words, one, two, three in sums:
            row = next(r for r in text.splitlines() if r.startswith(f"| {words}"))
            for cards, hours in ((1, one), (2, two), (3, three)):
                wall, spent, idle = lanes_at_work(p, cards, middle, zero)
                self.assertAlmostEqual(wall, hours, delta=0.6, msg=f"{words} {cards}")
                self.assertIn(str(hours), row)
            self.assertAlmostEqual(lanes_at_work(p, 1, middle, zero)[1], one, delta=0.6)
        self.assertLess(lanes_at_work(p, 2, 0.36, 0.43)[2], 0.1)                                              # as expected: no card waits

    def test_every_bed_fits_the_card(self):
        """Fields of the largest bed, counted from the shapes, and the pool asked for: well inside a card of 24 GB."""
        p = mk.plan()
        need = {q: mk.memory_gb(p, *q.split("@")) for q in p["beds"]}
        for q, gb in need.items():
            self.assertLess(1.15 * gb, p["beds"][q]["pool_gb"], q)
            self.assertLessEqual(p["beds"][q]["pool_gb"], 18, q)
        self.assertGreater(24576 - 1500, p["memory_mib"])
        self.assertGreater(p["memory_mib"], 1024 * max(q["pool_gb"] for q in p["beds"].values()))


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Walk(unittest.TestCase):
    """The walk is a plain function: runs read so far -> runs that may start, or the ending."""

    def setUp(self):
        self.p = mk.plan()

    def go(self, answer, lanes=1, seen=None):
        """Plays the whole game: takes what the walk allows (so many at a time), answers, asks again.  answer(run) -> porosity, or None = it breaks down.  Returns (last word of the walk, order of the runs)."""
        seen, order = {} if seen is None else seen, []
        for _ in range(99):
            w = rn.walk(self.p, seen)
            if w["ending"]:
                self.assertEqual(w["runs"], [])
                return w, order
            self.assertTrue(w["runs"], "nothing to do and no ending")
            for q in w["runs"][:lanes]:
                order.append(q["run"])
                got = answer(q)
                if got is None:
                    seen[q["run"]] = dict(failed=seen.get(q["run"], {}).get("failed", 0) + 1)
                else:
                    seen[q["run"]] = dict(porosity_pct=got)
        self.fail("it does not end")

    def usual(self, middle=0.36, zero=0.43, **more):
        spread = dict(p1=0.3, p2=-0.4, p3=0.1)
        return lambda q: more[q["run"]] if q["run"] in more else curve(q["sy"], middle if q["mu"] else zero) + (spread.get(q["pack"], 0.0) if q["cells"] == 12 and q["pack"] != "small" else 0.0)

    def test_every_run_has_a_name_in_words(self):
        self.assertEqual([rn.named(q) for q in ("mu05_y33_p2", "mu00_y40_p1", "confirm_p3", "q_hold2")], ["마찰 0.5 · 항복 0.33 · 충전 2", "마찰 0 · 항복 0.40 · 충전 1", "확인 · 충전 3", "자격 · 유지 두 배"])
        self.assertEqual(set(rn.CHECK_WORDS), {q["run"] for q in self.p["walk"]["check_runs"]})

    def test_the_first_runs(self):
        w = rn.walk(self.p, {})
        self.assertEqual([(q["run"], q["pack"], q["cells"], q["mu"], q["sy"], q["lid"]) for q in w["runs"]],
                         [(f"mu05_y33_{k}", k, 12, 0.5, 0.33, "main") for k in ("p1", "p2", "p3")] + [("mu00_y40_p1", "p1", 12, 0.0, 0.40, "main")])
        self.assertEqual((w["ending"], w["value_gpa"], w["last"]), (None, None, False))

    def test_a_walk_that_ends_with_a_value(self):
        for lanes in (1, 2, 3, 9):
            w, order = self.go(self.usual(), lanes)
            self.assertEqual((w["ending"], w["why"]), ("VALUE", []))
            self.assertAlmostEqual(w["value_gpa"], 0.36, delta=0.002)                                        # the made-up curve is straight in log(yield): the straight line finds it
            self.assertEqual(w["value_gpa"], float(f"{w['value_gpa']:.3g}"))
            self.assertEqual(w["nearest_gpa"], 0.33)
            self.assertEqual(sorted(order), sorted([f"mu05_y{y}_{k}" for y in (33, 40) for k in ("p1", "p2", "p3")] + [f"confirm_{k}" for k in ("p1", "p2", "p3")] + ["mu00_y40_p1", "mu00_y49_p1"]
                                                   + ["q_cells12", "q_cells16", "q_side10", "q_side20", "q_height20", "q_slow", "q_hold2"]))
            self.assertEqual([q["met"] for q in w["checks"]], [True] * 5)
            self.assertEqual(sorted(w["arms"]["mu05"]["mean"]), ["0.33", "0.40"])

    def test_softer_when_too_porous_harder_when_too_dense(self):
        """More porous than 11.5 %: one step softer.  Denser: one step harder.  One step at a time, and no further than the first pair around 11.5."""
        for middle, walked in ((0.36, [33, 40]), (0.30, [27, 33]), (0.245, [22, 27, 33]), (0.44, [33, 40, 49]), (0.70, [33, 40, 49, 60, 73])):
            w, order = self.go(self.usual(middle, zero=0.43))
            seen = []
            for q in order:
                m = re.fullmatch(r"mu05_y(\d\d)_p1", q)
                seen += [int(m.group(1))] if m else []
            self.assertEqual(sorted(seen), walked, middle)
            self.assertEqual(seen, walked if walked[0] == 33 else walked[::-1])
            self.assertAlmostEqual(w["value_gpa"], middle, delta=0.003 * 2)

    def test_the_specs_of_the_checks(self):
        seen = {f"mu05_y{y}_{k}": dict(porosity_pct=v) for y, v in ((33, 9.5), (40, 13.0)) for k in ("p1", "p2", "p3")}
        w = rn.walk(self.p, seen)
        value = float(f"{0.33 * (0.40 / 0.33) ** ((11.5 - 9.5) / 3.5):.3g}")
        self.assertEqual((w["value_gpa"], w["nearest_gpa"]), (value, 0.40))
        got = {q["run"]: (q["pack"], q["cells"], q["mu"], q["sy"], q["lid"], q.get("of")) for q in w["runs"]}
        self.assertEqual(got, {**{f"confirm_{k}": (k, 12, 0.5, value, "main", None) for k in ("p1", "p2", "p3")}, "mu00_y40_p1": ("p1", 12, 0.0, 0.40, "main", None), "q_cells12": ("small", 12, 0.5, 0.40, "main", None),
                               "q_cells16": ("small", 16, 0.5, 0.40, "main", None), "q_side10": ("p1", 8, 0.5, 0.40, "main", None), "q_side20": ("wide", 8, 0.5, 0.40, "main", None), "q_height20": ("tall", 8, 0.5, 0.40, "main", None),
                               "q_slow": ("p1", 12, 0.5, 0.40, "half", None), "q_hold2": ("p1", 12, 0.5, 0.40, "longer", "mu05_y40_p1")})
        self.assertEqual([q["run"] for q in w["runs"]][:4], ["confirm_p1", "confirm_p2", "confirm_p3", "mu00_y40_p1"])          # these first: what fails there makes the checks needless

    def test_the_window_and_the_straight_line(self):
        self.assertEqual(rn.between(0.33, 9.5, 0.40, 13.5, 11.5), float(f"{math.sqrt(0.33 * 0.40):.3g}"))
        self.assertEqual(rn.between(0.33, 11.5, 0.40, 13.5, 11.5), 0.33)
        self.assertEqual(rn.between(0.33, 11.5, 0.40, 11.5, 11.5), float(f"{math.sqrt(0.33 * 0.40):.3g}"))                    # both exactly there: the middle of the two

    def test_near_means_near_in_log_yield(self):
        """0.364 lies between 0.33 and 0.40 nearer to 0.33 on a ruler, nearer to 0.40 in log(yield)."""
        w = rn.walk(self.p, {f"mu05_y{y}_{k}": dict(porosity_pct=v) for y, v in ((33, 9.5), (40, 13.42)) for k in ("p1", "p2", "p3")})
        self.assertEqual((w["value_gpa"], w["nearest_gpa"]), (0.364, 0.40))

    def test_both_ends_of_the_grid(self):
        w, order = self.go(self.usual(0.15, zero=0.43))
        self.assertEqual((w["ending"], w["value_gpa"]), ("NOT_REACHED", None))
        self.assertEqual({q for q in order if q.startswith("mu05")}, {f"mu05_y{y}_{k}" for y in (22, 27, 33) for k in ("p1", "p2", "p3")})
        self.assertIn("0.22", w["why"][0])
        self.assertFalse([q for q in order if q.startswith(("confirm", "q_"))])
        w, order = self.go(self.usual(1.2, zero=0.43))
        self.assertEqual((w["ending"], w["value_gpa"]), ("NOT_REACHED", None))
        self.assertIn("0.73", w["why"][0])

    def test_exactly_at_the_goal(self):
        """11.5 itself lies between: no second reading of the rule, and no endless walk."""
        w, _ = self.go(lambda q: 11.5 if q["sy"] == 0.33 and q["mu"] else self.usual(0.33)(q))
        self.assertEqual((w["ending"], w["value_gpa"], w["nearest_gpa"]), ("VALUE", 0.33, 0.33))

    def test_answers_that_go_the_wrong_way(self):
        """A higher yield and more than 0.5 points less porosity: held back.  Up to 0.5: goes on."""
        base = {f"mu05_y33_{k}": 12.0 for k in ("p1", "p2", "p3")}
        w, _ = self.go(self.usual(0.36, **base, **{f"mu05_y27_{k}": 12.6 for k in ("p1", "p2", "p3")}))
        self.assertEqual(w["ending"], "HOLD")
        self.assertRegex(w["why"][0], r"0\.27.*0\.33.*0\.60 %p")
        half = {f"mu05_y27_{k}": 12.5 for k in ("p1", "p2", "p3")}                                            # up to half a point is allowed: the walk goes on to its value
        w, order = self.go(self.usual(0.26, **base, **half, **{f"confirm_{k}": 11.5 for k in ("p1", "p2", "p3")}, q_slow=12.5, q_hold2=12.5))
        self.assertEqual((w["ending"], w["nearest_gpa"], "mu05_y22_p1" in order), ("VALUE", 0.27, True))
        # the confirmation belongs to the row of answers too: softer grid point 11.4, value in between 10.8
        w, _ = self.go(self.usual(0.36, **{f"mu05_y33_{k}": 11.4 for k in ("p1", "p2", "p3")}, **{f"mu05_y40_{k}": 13.4 for k in ("p1", "p2", "p3")}, **{f"confirm_{k}": 10.8 for k in ("p1", "p2", "p3")}))
        self.assertEqual(w["ending"], "HOLD")
        self.assertRegex(" ".join(w["why"]), r"내려")

    def test_a_confirmation_outside(self):
        for each, why in ((dict(p1=12.7, p2=12.6, p3=12.5), "평균"), (dict(p1=14.1, p2=9.5, p3=11.0), "9–14"), (dict(p1=10.4, p2=10.4, p3=10.5), "평균")):
            w, order = self.go(self.usual(**{f"confirm_{k}": v for k, v in each.items()}), lanes=1)
            self.assertEqual(w["ending"], "HOLD", each)
            self.assertRegex(" ".join(w["why"]), why)
            self.assertFalse([q for q in order if q.startswith("q_")])                                         # nothing of the checks was spent on it with one card
        w, _ = self.go(self.usual(confirm_p1=12.5, confirm_p2=12.5, confirm_p3=12.5))                             # the ends of the window belong to it
        self.assertEqual(w["ending"], "VALUE")

    def test_every_check_can_hold_the_value_back(self):
        near = curve(0.33) + 0.3
        for run, line, name in (("q_cells16", 1.0, "격자"), ("q_side20", 1.0, "옆 크기"), ("q_height20", 1.0, "높이"), ("q_slow", 0.5, "판 속도"), ("q_hold2", 0.5, "유지")):
            base = dict(q_cells16=curve(0.33), q_side20=curve(0.33), q_height20=curve(0.33)).get(run, near)
            for d in (line + 0.01, -line - 0.01):
                w, _ = self.go(self.usual(**{run: base + d}))
                self.assertEqual(w["ending"], "HOLD", run)
                self.assertIn(name, " ".join(w["why"]))
                self.assertEqual([q["name"] for q in w["checks"] if q["met"] is False], [dict(q_cells16="cells", q_side20="side", q_height20="height", q_slow="speed", q_hold2="hold")[run]])
            w, _ = self.go(self.usual(**{run: base + line - 1e-9}))
            self.assertEqual(w["ending"], "VALUE", run)

    def test_a_run_that_breaks_down_is_done_once_more(self):
        times = {}

        def once(q):
            times[q["run"]] = times.get(q["run"], 0) + 1
            return None if q["run"] in ("mu05_y33_p2", "q_side20") and times[q["run"]] == 1 else self.usual()(q)
        w, order = self.go(once)
        self.assertEqual((w["ending"], order.count("mu05_y33_p2"), order.count("q_side20"), order.count("mu05_y33_p1")), ("VALUE", 2, 2, 1))

    def test_a_run_that_breaks_down_twice_holds_everything_back(self):
        for run in ("mu05_y33_p2", "mu05_y40_p1", "confirm_p3", "q_cells12", "q_hold2"):
            w, order = self.go(lambda q: None if q["run"] == run else self.usual()(q))
            self.assertEqual((w["ending"], order.count(run)), ("HOLD", 2), run)
            self.assertIn("기술 실패", " ".join(w["why"]))
            self.assertIsNone(w["value_gpa"] if run.startswith("mu05") else None)

    def test_the_arm_without_friction_never_chooses(self):
        """Two or three points of the first packing; whatever comes out of it, the value and the ending stay."""
        plain, _ = self.go(self.usual())
        for zero, points in ((0.43, ["0.40", "0.49"]), (0.36, ["0.33", "0.40"]), (0.30, ["0.27", "0.33", "0.40"]), (0.20, ["0.27", "0.33", "0.40"]), (0.55, ["0.40", "0.49", "0.60"]), (9.0, ["0.40", "0.49", "0.60"])):
            w, order = self.go(self.usual(zero=zero))
            self.assertEqual((w["ending"], w["value_gpa"], sorted(w["arms"]["mu00"]["mean"])), ("VALUE", plain["value_gpa"], points), zero)
        w, order = self.go(lambda q: None if q["mu"] == 0 else self.usual()(q))                                 # it breaks down twice: told, not held against the value
        self.assertEqual((w["ending"], w["value_gpa"], order.count("mu00_y40_p1"), w["arms"]["mu00"]["state"]), ("VALUE", plain["value_gpa"], 2, "BROKE"))
        w, _ = self.go(lambda q: {0.40: 11.0, 0.49: 9.0, 0.60: 8.0}[q["sy"]] if q["mu"] == 0 else self.usual()(q))        # goes the wrong way there: told as well
        self.assertEqual((w["ending"], w["arms"]["mu00"]["state"]), ("VALUE", "ENOUGH"))

    def test_a_run_that_is_missing(self):
        """A point of the grid counts only when all its packings were read; what is missing is asked for again, and nothing behind it starts."""
        seen = {f"mu05_y33_{k}": dict(porosity_pct=9.0) for k in ("p1", "p3")}
        seen["mu00_y40_p1"] = dict(porosity_pct=10.0)
        w = rn.walk(self.p, seen)
        self.assertEqual([q["run"] for q in w["runs"]], ["mu05_y33_p2", "mu00_y49_p1"])
        seen.update({q: dict(porosity_pct=13.0) for q in ("mu05_y40_p1", "mu05_y40_p2", "mu05_y40_p3", "confirm_p1", "q_slow")})        # answers of runs that could not have started yet do not help
        w = rn.walk(self.p, seen)
        self.assertEqual(([q["run"] for q in w["runs"]], w["value_gpa"]), (["mu05_y33_p2", "mu00_y49_p1"], None))

    def test_numbers_that_are_none(self):
        for bad in (math.nan, math.inf, None):
            w = rn.walk(self.p, {f"mu05_y33_{k}": dict(porosity_pct=bad) for k in ("p1", "p2", "p3")})
            self.assertEqual([q["run"] for q in w["runs"][:3]], ["mu05_y33_p1", "mu05_y33_p2", "mu05_y33_p3"])           # not a reading

    def test_the_function_only_reads(self):
        seen = {f"mu05_y33_{k}": dict(porosity_pct=9.0) for k in ("p1", "p2", "p3")}
        before = json.dumps([self.p, seen], sort_keys=True)
        self.assertEqual(rn.walk(self.p, seen), rn.walk(self.p, seen))
        self.assertEqual(json.dumps([self.p, seen], sort_keys=True), before)

    def test_when_nothing_else_can_open(self):
        """'last' tells a card without work that it may go home: no answer can open a new run any more (but a second try)."""
        rng = np.random.default_rng(3)
        for game in range(60):
            seen, middle, zero, closed = {}, rng.uniform(0.2, 0.8), rng.uniform(0.2, 0.9), None
            while True:
                w = rn.walk(self.p, seen)
                if w["ending"]:
                    break
                names = {q["run"] for q in w["runs"]}
                if closed is not None:
                    self.assertLessEqual(names, closed, game)
                if w["last"]:
                    closed = names
                q = w["runs"][rng.integers(len(w["runs"]))]
                seen[q["run"]] = dict(porosity_pct=curve(q["sy"], middle if q["mu"] else zero) + rng.normal(0, 0.1))

    def test_random_games_always_end(self):
        """Any answers at all, runs that break down, several at a time: it ends, asks for no run twice that was read, and never leaves the grid."""
        rng = np.random.default_rng(1)
        ends = set()
        for game in range(300):
            seen, asked = {}, []
            wild = rng.random() < 0.5
            middle = rng.uniform(0.15, 1.0)

            def answer(q):
                asked.append(q)
                if rng.random() < 0.04:
                    return None
                return rng.uniform(0, 30) if wild else curve(q["sy"], middle) + rng.normal(0, 0.15)
            w, order = self.go(answer, int(rng.integers(1, 5)), seen)
            ends.add(w["ending"])
            for q in asked:
                self.assertTrue(q["sy"] in GRID or 0.22 <= q["sy"] <= 0.73)
            self.assertLessEqual(max(order.count(q) for q in set(order)), 2)
            self.assertLessEqual(len({q for q in order if q.startswith("mu00")}), 3)
        self.assertEqual(ends, {"VALUE", "HOLD", "NOT_REACHED"})

    def test_what_is_still_to_come(self):
        """For the time estimate: the runs left if the next answers are as expected."""
        todo = [q["run"] for q in rn.outlook(self.p, {})]
        self.assertEqual(len(todo), len(set(todo)))
        self.assertEqual({q for q in todo if q.startswith(("confirm", "q_"))}, {"confirm_p1", "confirm_p2", "confirm_p3", *(q for v in self.p["walk"]["checks"].values() for q in v["runs"] if q != "near")})
        self.assertTrue(16 <= len(todo) <= 22, todo)
        w, order = self.go(self.usual())
        seen = {q: dict(porosity_pct=11.5) for q in order}
        self.assertEqual(rn.outlook(self.p, seen), [])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class StandStill(unittest.TestCase):
    """The last ten thousand steps of a hold, frame by frame: means of lid and floor pressure, porosity at the end of the frame."""
    RULE = dict(steps=10000, pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1)

    def rows(self, lid=300.0, floor=300.0, first=12.0, last=12.0, steps=10000):
        n = steps // 20
        return [[0, None, None, first]] + [[20 * (i + 1), lid, floor, first + (last - first) * (i + 1) / n] for i in range(n)]

    def met(self, **k):
        return rn.stands_still(self.rows(**k), self.RULE)["met"]

    def test_all_three(self):
        self.assertTrue(self.met())
        self.assertTrue(self.met(lid=297.0, floor=297.0) and self.met(lid=303.0, floor=303.0))                     # the ends belong to it
        self.assertTrue(self.met(lid=300.0, floor=297.0) and self.met(first=12.0, last=11.9 + 1e-9))
        for wrong in (dict(lid=296.99, floor=298.0), dict(lid=298.0, floor=296.99), dict(lid=303.01, floor=302.0), dict(lid=302.0, floor=303.01), dict(lid=301.6, floor=298.5), dict(first=12.0, last=11.89), dict(first=12.0, last=12.11)):
            self.assertFalse(self.met(**wrong), wrong)

    def test_not_before_ten_thousand_steps(self):
        self.assertFalse(self.met(steps=9980))
        self.assertTrue(self.met(steps=10000))
        self.assertFalse(rn.stands_still([[0, None, None, 12.0]], self.RULE)["met"])

    def test_only_the_last_ten_thousand_count(self):
        rows = self.rows(first=12.3, last=12.3)[:-1] + [[10000 + q[0], 300.0, 300.0, 12.0] for q in self.rows()]
        got = rn.stands_still(rows, self.RULE)
        self.assertTrue(got["met"])
        self.assertEqual((got["from_step"], got["to_step"]), (10000, 20000))
        self.assertFalse(rn.stands_still(rows[:-1], self.RULE)["met"])                                        # one frame earlier the stretch still begins at 12.3 %

    def test_the_change_is_the_largest_in_the_stretch(self):
        """A lid that goes down and comes back has moved."""
        rows = self.rows()
        rows[250][3] = 11.85
        got = rn.stands_still(rows, self.RULE)
        self.assertFalse(got["met"])
        self.assertAlmostEqual(got["porosity_change_pct"], 0.15)

    def test_a_pressure_that_is_no_number(self):
        rows = self.rows()
        rows[100][1] = math.nan
        self.assertFalse(rn.stands_still(rows, self.RULE)["met"])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def cap_volume(h, r=0.5):
    """Volume of a ball of radius r below a plane that cuts it at height h above its lowest point."""
    h = min(max(h, 0.0), 2 * r)
    return math.pi * h * h * (3 * r - h) / 3


class Reading(unittest.TestCase):
    """Beds whose porosity is known without the program."""

    def test_layers(self):
        """Full layers and gaps: 10 x 10 um, lid at 10 um, 2 um cut off at both ends.  Inside (2 to 8): solid from 2 to 3, 3.5 to 6 and 7 to 8 = 4.5 of 6 um."""
        h = (np.arange(200) + 0.5) * 0.05
        there = (h < 3) | ((h > 3.5) & (h < 6)) | (h > 7)
        z = np.repeat(h[there], 400)
        got = rn.porosities(z, np.full(len(z), 100 * 0.05 / 400), 10.0, 10.0, 2.0)
        self.assertAlmostEqual(got["inner_pct"], 25.0, 9)
        self.assertAlmostEqual(got["whole_pct"], 15.0, 9)
        self.assertEqual((got["beyond_floor_pct"], got["beyond_lid_pct"]), (0.0, 0.0))

    def test_full_and_empty(self):
        z = np.repeat((np.arange(200) + 0.5) * 0.05, 4)
        self.assertAlmostEqual(rn.porosities(z, np.full(len(z), 25 * 0.05 / 4), 10.0, 5.0, 2.0)["inner_pct"], 0.0, 9)
        near_the_walls = z[(z < 2) | (z > 8)]
        self.assertEqual(rn.porosities(near_the_walls, np.full(len(near_the_walls), 25 * 0.05 / 4), 10.0, 5.0, 2.0)["inner_pct"], 100.0)

    def test_beyond_the_walls(self):
        """A tenth of the solid behind the floor, a fifth behind the lid: counted as solid of the whole bed, told, and not inside."""
        z = np.concatenate([np.full(10, -0.1), np.full(70, 5.0), np.full(20, 10.2)])
        got = rn.porosities(z, np.full(100, 5.0), 10.0, 10.0, 2.0)
        self.assertAlmostEqual(got["beyond_floor_pct"], 10.0)
        self.assertAlmostEqual(got["beyond_lid_pct"], 20.0)
        self.assertAlmostEqual(got["whole_pct"], 50.0)
        self.assertAlmostEqual(got["inner_pct"], 100 * (1 - 350 / 600))

    def test_the_profile_says_the_same(self):
        rng = np.random.default_rng(4)
        z, v = rng.uniform(-0.05, 10.3, 20000), rng.uniform(0.01, 0.04, 20000)
        got = rn.porosities(z, v, 10.17, 10.0, 2.0)
        q = got["profile"]
        edges, solid = np.array(q["edges_um"]), np.array(q["solid_um3"])
        inside = (edges[:-1] > 2 - 1e-9) & (edges[1:] < 8.17 + 1e-9)
        self.assertAlmostEqual(100 * (1 - solid[inside].sum() / (100 * 6.17)), got["inner_pct"], 9)
        self.assertAlmostEqual(solid.sum() + q["below_floor_um3"] + q["above_lid_um3"], v.sum(), 6)
        self.assertAlmostEqual(100 * (1 - v[(z >= 2) & (z < 8.17)].sum() / (100 * 6.17)), got["inner_pct"], 9)

    def test_too_low_a_bed_is_not_read(self):
        with self.assertRaises(ValueError):
            rn.porosities(np.ones(3), np.ones(3), 4.0, 5.0, 2.0)

    def test_balls_at_known_places(self):
        """The first packing itself, not pressed, sampled as the engine does it (two points per cell and axis, the volume of a ball shared out): the solid between two planes is a sum of cut balls."""
        p = mk.plan()
        k = p["packs"]["small" if SELFTEST else "p1"]
        c, height = rn.grains(k["n"], k["side_um"], k["seed"], p["start_solid"])
        for cells in (8, 12):
            o = (np.arange(-cells, cells) + 0.5) * 0.5 / cells
            off = np.stack(np.meshgrid(o, o, o, indexing="ij"), -1).reshape(-1, 3)
            off = off[(off ** 2).sum(1) <= 0.25]
            z = (c[:, 2][:, None] + off[:, 2][None, :]).ravel()
            got = rn.porosities(z, np.full(len(z), math.pi / 6 / len(off)), height, k["side_um"], 2.0)
            solid = sum(cap_volume(height - 2.0 - (q - 0.5)) - cap_volume(2.0 - (q - 0.5)) for q in c[:, 2])
            exact = 100 * (1 - solid / (k["side_um"] ** 2 * (height - 4.0)))
            self.assertAlmostEqual(got["inner_pct"], exact, delta=0.03 if k["side_um"] > 5 else 0.05)
            self.assertAlmostEqual(got["whole_pct"], 70.0, 9)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# A stand-in for the engine: files, words and exit codes of a run, without computing
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

SPREAD = dict(p1=0.3, p2=-0.4, p3=0.1)


def made_up_answer(spec, middle=0.36, zero=0.43):
    return curve(spec["sy"], middle if spec["mu"] else zero) + (SPREAD.get(spec["pack"], 0.0) if spec["lid"] == "main" and not spec["run"].startswith("q_") or spec["lid"] in ("half", "longer") else 0.0)


def made_up_frames(p, spec, inner_pct, base_hold=None):
    """(frames, report of the lid program, profile) of a run that ends with this inner porosity: pressed in 60 frames, the lid slower after the first frame with 30 MPa, 40 frames of a
    hold that is 5 % short, then at the target until the rule is met."""
    need = {k: p[k] for k in ("lids", "start_solid", "target_gpa", "still", "cut_um", "servo_mean_frames")}
    return json.loads(_made_up_frames(json.dumps(dict(need, packs={spec["pack"]: p["packs"][spec["pack"]]})), json.dumps(dict(spec, run="", of=None)), inner_pct, base_hold))


@functools.lru_cache(maxsize=None)
def _made_up_frames(plan_text, spec_text, inner_pct, base_hold):
    p, spec = json.loads(plan_text), json.loads(spec_text)
    k, lid = p["packs"][spec["pack"]], p["lids"]["main" if spec["lid"] == "longer" else spec["lid"]]
    area, solid = k["side_um"] ** 2, k["n"] * math.pi / 6
    whole = inner_pct + 1.5
    end, start = solid / area / (1 - whole / 100), solid / area / p["start_solid"]
    rows, speed, slow = [], -0.0594, None
    frame = lambda phase, h, lid_gpa, v: dict(steps=20 * (len(rows) + 1), phase=phase, lid_height_um=h, p_lid_gpa=lid_gpa, p_lid_max_gpa=lid_gpa, p_floor_gpa=lid_gpa - 0.0005, porosity=1 - solid / area / h, solid_fraction=solid / area / h * 0.99, lid_v=v,
                                              p_inside_gpa=lid_gpa, e_kinetic=1e-9, unsolved=0, surface_points_lost=0, pairs_without_surface_points=0, recolourings=len(rows) // 5)
    for i in range(60):
        rows.append(frame("load", start + (end - start) * (i + 1) / 60, p["target_gpa"] * ((i + 1) / 58) ** 3, speed * (1.0 if slow is None else lid["slow_factor"])))
        if slow is None and rows[-1]["p_lid_gpa"] >= lid["slow_at"] * p["target_gpa"]:
            slow = dict(step=rows[-1]["steps"], lid_mpa=1e3 * rows[-1]["p_lid_gpa"], porosity_pct=100 * rows[-1]["porosity"])
    track, hold, still = [[0, None, None, 100 * rows[-1]["porosity"]]], 0, None
    while (still is None or not still["met"]) if base_hold is None else hold < 2 * base_hold:
        rows.append(frame("hold", end, p["target_gpa"] * (0.95 if hold < 800 else 1.0), 0.0))
        hold += 20
        track.append([hold, 1e3 * rows[-1]["p_lid_gpa"], 1e3 * rows[-1]["p_floor_gpa"], 100 * rows[-1]["porosity"]])
        still = rn.stands_still(track[-(p["still"]["steps"] // 20 + 2):], p["still"])
    cut = p["cut_um"]
    n = max(1, round((end - 2 * cut) / 0.1))
    edges = np.concatenate([np.linspace(0, cut, 21)[:-1], np.linspace(cut, end - cut, n + 1)[:-1], np.linspace(end - cut, end, 21)])
    inside = (1 - inner_pct / 100) * area * (end - 2 * cut)
    out = (solid * 0.999 - inside) / 40
    profile = dict(side_um=k["side_um"], cut_um=cut, edges_um=edges.tolist(), solid_um3=[out] * 20 + [inside / n] * n + [out] * 20, below_floor_um3=0.0004 * solid, above_lid_um3=0.0006 * solid)
    report = dict(ended="hold", reached_target=True, steps_load=1200, steps_hold=hold, still=still, slowed=slow, early=0, start_porosity_pct=100 * (1 - p["start_solid"]), still_rule=p["still"], servo_mean_frames=p["servo_mean_frames"], asked_hold_steps=None if base_hold is None else 2 * base_hold)
    return json.dumps([rows, report, profile])


def made_up_settings(p, spec, hold_steps=None):
    lid = p["lids"]["main" if spec["lid"] == "longer" else spec["lid"]]
    return dict(contact="simultaneous", touch="local_gap", wall_touch="local_gap", transfer="double", friction=[[spec["mu"]]], code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"]["scripts/suyoung_3d_am_benchmark.py"],
                target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], hold_steps=hold_steps or p["hold_most"] * 6 // spec["cells"],
                material_0_SE_e_gpa=22.06, material_0_SE_nu=0.36, material_0_SE_sigma_y_gpa=spec["sy"], material_0_SE_rho=1.0)


def made_up_receipt(p, spec, name, parts):
    k = p["packs"][spec["pack"]]
    return dict(name=name, bed=dict(pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=k["n"], n_am=0, cells_per_d_se=spec["cells"], place="random"), bed_sha256="b" * 64, points=1000, surface_points=1000,
                grid=[round(k["side_um"] * spec["cells"])] * 2 + [99], status=parts[-1]["status"], exit_code=parts[-1]["exit_code"], go_on_from=parts[-1]["go_on_from"], parts=parts)


def made_up_part(p, spec, name, n, first, last, status="OK", code=0, state=None, schedule=None, arch="x64"):
    return dict(part=n, run=name, id=f"{name}.{n}", frames=f"{name}.part{n}.frames.jsonl", status=status, exit_code=code, go_on_from=state, first_step=first + 1, last_step=last, used_to_step=last, schedule=schedule, arch=arch, fast_math=False,
                settings=made_up_settings(p, spec), s_per_step=0.05)


def made_up_reading(p, spec, name, frames, report, profile, plan_sha256):
    last, solid = frames[-1], p["packs"][spec["pack"]]["n"] * math.pi / 6
    inside = [q for q, a, b in zip(profile["solid_um3"], profile["edges_um"], profile["edges_um"][1:]) if a > p["cut_um"] - 1e-6 and b < last["lid_height_um"] - p["cut_um"] + 1e-6]
    return dict(label=p["label"], physics_result=False, run=spec["run"], spec=spec, engine_name=name, plan_sha256=plan_sha256, engine_sha256=p["code"]["files"][mk.ENGINE], transfer="double", fast_math=False,
                pack_sha256=p["packs"][spec["pack"]]["sha256"], bed_sha256="b" * 64, points=1000, steps=last["steps"], steps_load=report["steps_load"], steps_hold=report["steps_hold"], still=report["still"], slowed=report["slowed"], early=report["early"],
                start_porosity_pct=report["start_porosity_pct"], height_um=last["lid_height_um"], inner_pct=100 * (1 - sum(inside) / (profile["side_um"] ** 2 * (last["lid_height_um"] - 2 * p["cut_um"]))), whole_pct=100 * last["porosity"], beyond_floor_pct=0.04, beyond_lid_pct=0.06,
                profile=profile, solid_fraction=last["solid_fraction"], engine_porosity_pct=100 * last["porosity"], state=dict(file="", bytes=0, sha256=""), read="t")


def stand_in_press(g, run):
    """What 'press' of the runner g does, without an engine: frames, states, receipt, reading, exit codes; can be cut and gone on with.  Its answers stand in answers.json."""
    came = []
    signal.signal(signal.SIGTERM, lambda n, _: came.append(n))
    p, rec, how = g.plan(), g.ledger(run), g.read(g.RUN / "answers.json")
    spec, name = rec["spec"], rec["engine_name"]
    with open(g.RUN / "pressed.txt", "a") as fh:                                                              # who did what, for the test
        fh.write(f"{run} {name} {os.environ.get('SLURM_JOB_ID')}\n")
    base = g.held(g.receipt_of(g.ledger(spec["of"])["engine_name"])) if spec["lid"] == "longer" else None
    inner = how["runs"].get(run, made_up_answer(spec, how["middle"], how["zero"]))
    frames, report, profile = made_up_frames(p, spec, inner, None if base is None else base["steps_hold"])
    before = g.receipt_of(name) or dict(parts=[], go_on_from=None)
    done = json.loads((g.BEDS / before["go_on_from"]).read_text())["done"] if before["go_on_from"] else 0
    parts, n = before["parts"], 1 + max([int(m.group(1)) for f in g.files_of(name) for m in [re.search(r"\.part(\d+)\.", f.name)] if m], default=0)       # as the engine counts them
    if parts and parts[-1]["schedule"] is None or not parts:
        def save(what, status, code, schedule=None):
            f = g.BEDS / f"{name}.part{n}.state_{what}.npz"
            f.write_text(json.dumps(dict(done=i)))
            now_ = made_up_part(p, spec, name, n, 20 * done, 20 * i, status, code, f.name, schedule)
            g.write(g.BEDS / f"{name}.json", made_up_receipt(p, spec, name, [q if not q["status"] == "RUNNING" else dict(q, status="NO_END_WRITTEN", used_to_step=20 * done) for q in parts] + [now_]))
            return code
        i = done
        with open(g.BEDS / f"{name}.part{n}.frames.jsonl", "x") as fh:
            for i in range(done + 1, len(frames) + 1):
                time.sleep(how["seconds"] / len(frames))
                if came:
                    i -= 1
                    return save(f"stopped_step_{20 * i}", "ENDED_BY_SIGNAL: 15", 143)
                fh.write(json.dumps(frames[i - 1]) + "\n")
                fh.flush()
                if i % 20 == 0:
                    print(f"{frames[i - 1]['phase']} step {20 * i} height {frames[i - 1]['lid_height_um']:.3f} um lid {frames[i - 1]['p_lid_gpa']:.4f} floor 0.1 GPa unsolved 0 painted 0 0.050 s/step", flush=True)
                    save(f"step_{20 * i}", "RUNNING", None)
                if i == 30 and rec["failed"] < how["breaks"].get(run, 0):
                    save("failed_step_600", "SURFACE_POINTS_LOST: 9 of 9", 5)
                    return 5
                if i == 35 and how["dies"].get(run, 0) > sum(q[0] == run for q in map(str.split, (g.RUN / "pressed.txt").read_text().splitlines())) - 1:
                    raise MemoryError("made up")
                if i == 25 and how["crowded"].get(run, 0) > dict(p["beds"][f"{spec['pack']}@{spec['cells']}"], **rec["room"])["colours"]:
                    print("COLOURS_NOT_ENOUGH: needed now SE 17; there 15")
                    return save("stopped_step_500", "COLOURS_NOT_ENOUGH: needed now SE 17; there 15", 4)
        save("end_hold", "OK", 0, report)
    g.write(g.OUT / "clock" / f"{run}.{len(rec['attempts'])}.json", dict(memory_used_mib=None, steps=20 * (len(frames) - done), s_per_step=0.05))
    if how["restless"] == run:
        print("NOT_STILL: made up")
        return g.NOT_STILL
    g.write(g.OUT / "readings" / f"{run}.json", made_up_reading(p, spec, name, frames, report, profile, g.sha256(g.RUN / "plan.json")))
    return 0


class Lanes(Temp):
    """The runner itself, several at a time in one folder; only 'press' is the stand-in and the door stands open."""

    def setUp(self):
        super().setUp()
        self.kind, self.here = "value", self.d / "run"
        self.prepare(self.here)

    def prepare(self, folder, **answers):
        (folder / "logs").mkdir(parents=True)
        text = mk.RUNNER.read_text(encoding="utf-8")
        for a, b in (("    return press(a.run)\n", f"    sys.path.insert(0, {str(HERE)!r})\n    import test_suyoung_3d_stage3 as t\n    return t.stand_in_press(sys.modules[__name__], a.run)\n"), ("    bad = door(p, name)\n", "    bad = []\n")):
            assert text.count(a) == 1
            text = text.replace(a, b)
        (folder / "s3_run.py").write_text(text, encoding="utf-8")
        p = mk.plan(self.kind)
        p["walk"].update(goal_pct=11.5, mean_pct=[10.5, 12.5], each_pct=[9, 14], fall_pct=0.5)
        for name, q in p["walk"]["checks"].items():
            q["line_pct"] = mk.CHECKS[name]["line_pct"]
        p["pace"] = dict(beat_s=0.1, poll_s=0.2, lost_s=3.0)
        (folder / "plan.json").write_text(json.dumps(p), encoding="utf-8")
        self.answers(folder, **answers)
        (folder / "bin").mkdir()
        (folder / "bin/squeue").write_text("#" + chr(33) + "/bin/bash\n[ -f queue.txt ] || exit 1\ncat queue.txt\n")
        (folder / "bin/squeue").chmod(0o755)

    def answers(self, folder=None, **k):
        ((folder or self.here) / "answers.json").write_text(json.dumps(dict(dict(middle=0.36, zero=0.43, seconds=0.05, runs={}, breaks={}, crowded={}, dies={}, restless=None), **k)))

    def start(self, name, job="1", folder=None):
        folder = folder or self.here
        env = dict(os.environ, SLURM_JOB_ID=str(job), PATH=f"{folder / 'bin'}:{os.environ['PATH']}")
        q = subprocess.Popen([sys.executable, "-B", "s3_run.py", *name.split()], cwd=folder, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.addCleanup(self.end, q)
        return q

    def end(self, q):
        if q.poll() is None:
            os.killpg(q.pid, signal.SIGKILL)
        q.wait()
        q.stdout.close()

    def call(self, name, job="1", folder=None):
        q = self.start(name, job, folder)
        said = q.communicate(timeout=180)[0]
        return q.returncode, said

    def item(self, run, folder=None):
        return json.loads(((folder or self.here) / f"out/runs/{run}.json").read_text())

    def pressed(self, folder=None):
        return [q.split() for q in ((folder or self.here) / "pressed.txt").read_text().splitlines()]

    def judged(self, folder=None, look=False):
        folder = folder or self.here
        (folder / "jobs.txt").write_text("1 1 t -\n")
        code, said = self.call("pack back.tgz" + (" --partial" if look else ""), folder=folder)
        self.assertEqual(code, 0, said)
        with self.plan_of(folder):
            return jd.Return(folder / "back.tgz", look=look)

    def plan_of(self, folder):
        """The plan of this folder in the place of the one of the block; the other variant is not it."""
        return mock.patch.object(jd.mk, "plan", lambda tiny=None, firm=False: dict(json.loads((folder / "plan.json").read_text()), **(dict(variant="the other one") if firm else {})))

    ALL = {f"mu05_y{y}_{k}" for y in (33, 40) for k in ("p1", "p2", "p3")} | {f"confirm_{k}" for k in ("p1", "p2", "p3")} | {"mu00_y40_p1", "mu00_y49_p1", "q_cells12", "q_cells16", "q_side10", "q_side20", "q_height20", "q_slow", "q_hold2"}

    def test_one_lane_does_everything(self):
        self.assertEqual(self.call("over")[0], rn.LEFT)
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        runs = [q[0] for q in self.pressed()]
        self.assertEqual((sorted(runs), len(runs)), (sorted(self.ALL), len(self.ALL)))
        self.assertEqual({self.item(q)["status"] for q in runs}, {"DONE"})
        self.assertEqual(self.call("over"), (0, "값 있음 — 항복 0.36 GPa\n"))
        left = sorted(f.name.split(".")[0] for f in (self.here / "out/beds").glob("*.npz"))                    # of the states only those at the end of a hold that is needed again
        self.assertEqual(left, ["confirm_p1", "confirm_p2", "confirm_p3", "mu05_y33_p1", "mu05_y40_p1"])
        r = self.judged()
        self.assertEqual((r.walk["ending"], r.walk["value_gpa"]), ("VALUE", 0.36))
        code, said = self.call("lane 1", job="2")                                                             # the next job in the line: nothing left
        self.assertEqual((code, len(self.pressed())), (0, len(runs)), said)
        said = self.call("status")[1]
        for words in ("값 있음 — 항복 0.36 GPa", "마찰 0.5 · 항복 0.33   ", "→ 평균 ", "확인 · 항복 0.36", "자격 · 유지 (두 배): 차 +0.00 %p (선 0.5) ✅", "읽은 런 18 개", "더 시작할 런이 없다 → collect"):
            self.assertIn(words, said)

    def test_three_lanes_never_do_a_run_twice(self):
        self.answers(seconds=0.4)
        (self.here / "queue.txt").write_text("1\n2\n3\n")
        ps = [self.start(f"lane {k}", job=k) for k in (1, 2, 3)]
        said = [q.communicate(timeout=180)[0] for q in ps]
        self.assertEqual([q.returncode for q in ps], [0, 0, 0], said)
        runs = [q[0] for q in self.pressed()]
        self.assertEqual((sorted(runs), len(runs)), (sorted(self.ALL), len(self.ALL)))
        self.assertGreaterEqual(min(sum(q[2] == k for q in self.pressed()) for k in "123"), 3)                    # all three had work
        self.assertEqual(sorted(d.name for d in (self.here / "out/claims").iterdir()), sorted(f"{q}.1" for q in self.ALL))
        self.assertEqual(self.judged().walk["ending"], "VALUE")

    def test_a_lane_without_work_waits_or_goes_home(self):
        """While the walk is open it waits for the answer that opens new runs; when nothing else can open it goes."""
        self.answers(seconds=1.5, zero=0.43)
        (self.here / "queue.txt").write_text("1\n2\n3\n4\n5\n")
        ps = [self.start(f"lane {k}", job=k) for k in (1, 2, 3, 4, 5)]                                           # five lanes, four runs at the beginning
        said = [q.communicate(timeout=180)[0] for q in ps]
        self.assertEqual([q.returncode for q in ps], [0] * 5, said)
        waited = [json.loads((self.here / f"out/lanes/{k}.json").read_text())["waited_s"] for k in (1, 2, 3, 4, 5)]
        self.assertGreaterEqual(max(waited), 1)
        self.assertTrue(any("다른 카드가 돌고 있다" in q for q in said), said)
        self.assertEqual(self.judged().walk["ending"], "VALUE")

    def test_cut_and_gone_on(self):
        """SIGTERM in the middle of a run, again and again: nothing is done twice, nothing left out, the numbers are those of a run in one go."""
        self.answers(seconds=1.0)
        for i in range(40):
            q = self.start("lane 1", job=100 + i)
            try:
                said = q.communicate(timeout=1.2 + 0.35 * (i % 6))[0]                                       # at different moments, whatever the speed of the machine
            except subprocess.TimeoutExpired:
                q.terminate()
                said = q.communicate(timeout=60)[0]
            self.assertIn(q.returncode, (0, rn.CUT, -15), said)                                                # -15: the signal came before the lane listened
            if q.returncode == 0:
                break
        self.assertGreater(i, 3)
        parts = {f.stem: json.loads(f.read_text())["parts"] for f in (self.here / "out/beds").glob("*.json")}
        self.assertGreater(max(len(q) for q in parts.values()), 1)
        whole = self.d / "whole"
        self.prepare(whole)
        self.call("lane 1", folder=whole)
        for run in self.ALL:
            self.assertEqual((self.here / f"out/curves/{run}.csv").read_text(), (whole / f"out/curves/{run}.csv").read_text(), run)
        self.assertEqual(self.judged().walk, self.judged(whole).walk)
        self.assertTrue(any(json.loads(f.read_text())["status"] == "CUT" for f in (self.here / "out/claims").glob("*/end.json")))

    def dead(self, seconds=6.0):
        """A lane whose machine goes down in the middle of a run: no end is written anywhere."""
        self.answers(seconds=seconds)
        q = self.start("lane 1", job="77")
        f = self.here / "out/beds/mu05_y33_p1.part1.frames.jsonl"
        t0 = time.time()
        while not f.exists() or f.read_bytes().count(b"\n") < 45:
            self.assertLess(time.time() - t0, 60)
            time.sleep(0.02)
        os.killpg(q.pid, signal.SIGKILL)
        q.wait()
        self.answers()

    def test_the_run_of_a_dead_job_is_taken_up_at_once(self):
        """The queue does not know the job any more: the next lane goes on from the last state on the way."""
        self.dead()
        (self.here / "queue.txt").write_text("78\n")
        t0 = time.time()
        code, said = self.call("lane 2", job="78")
        self.assertEqual(code, 0, said)
        self.assertIn("mu05_y33_p1: attempt 2 (the one before: LOST)", said)
        rec = json.loads((self.here / "out/beds/mu05_y33_p1.json").read_text())
        self.assertEqual([(q["status"], q["used_to_step"]) for q in rec["parts"]][0], ("NO_END_WRITTEN", 800))
        self.assertEqual(self.item("mu05_y33_p1")["failed"], 0)                                                 # a machine that went down is no failure of the run
        self.assertEqual([q.get("status") for q in self.item("mu05_y33_p1")["attempts"]], [None, "DONE"])
        self.assertEqual(self.judged().walk["ending"], "VALUE")
        self.assertLess(time.time() - t0, 100)

    def test_a_job_that_is_there_keeps_its_run(self):
        """The queue still knows the job: whatever its silence, nobody takes its run; the others do the rest."""
        self.dead()
        (self.here / "queue.txt").write_text("77\n78\n")
        time.sleep(3.2)                                                                                       # longer than lost_s
        q = self.start("lane 2", job="78")
        time.sleep(6)
        self.assertIsNone(q.poll())
        self.assertFalse((self.here / "out/claims/mu05_y33_p1.2").exists())
        self.assertTrue((self.here / "out/claims/mu05_y33_p3.1").exists())
        (self.here / "queue.txt").write_text("78\n")                                                            # now it has left
        said = q.communicate(timeout=180)[0]
        self.assertEqual(q.returncode, 0, said)
        self.assertTrue((self.here / "out/claims/mu05_y33_p1.2").exists())

    def test_without_an_answer_of_the_queue_silence_decides(self):
        self.dead()
        t0 = time.time()
        q = self.start("lane 2", job="78")                                                                    # no queue.txt: squeue fails
        time.sleep(1.0)
        early = (self.here / "out/claims/mu05_y33_p1.2").exists()
        said = q.communicate(timeout=180)[0]
        self.assertEqual(q.returncode, 0, said)
        self.assertFalse(early and time.time() - t0 < 1.5)
        self.assertIn("mu05_y33_p1: attempt 2 (the one before: LOST)", said)

    def test_a_lane_taken_for_dead_lets_go(self):
        self.answers(seconds=6.0)
        (self.here / "queue.txt").write_text("1\n9\n")
        q = self.start("lane 1", job="1")
        t0 = time.time()
        while not (self.here / "out/beds/mu05_y33_p1.part1.frames.jsonl").exists():
            self.assertLess(time.time() - t0, 60)
            time.sleep(0.02)
        before = self.item("mu05_y33_p1")
        (self.here / "out/claims/mu05_y33_p1.2").mkdir()                                                      # another lane has taken the run over
        rn.write(self.here / "out/claims/mu05_y33_p1.2/who.json", dict(lane="9", job="9", time="t"))
        t0 = time.time()
        while not (self.here / "out/claims/mu05_y33_p2.1").exists():
            self.assertLess(time.time() - t0, 30)
            time.sleep(0.05)
        os.killpg(q.pid, signal.SIGKILL)
        self.assertIn("another lane has taken it over", q.communicate()[0])
        self.assertEqual(self.item("mu05_y33_p1"), before)                                                    # it wrote nothing more about it
        self.assertFalse((self.here / "out/claims/mu05_y33_p1.1/end.json").exists())

    def test_a_folder_is_made_only_once(self):
        """Many at the same moment want the same attempt: one gets it."""
        go = ("import sys, time, pathlib; sys.path.insert(0, '.'); import s3_run as g\nwhile not pathlib.Path('go').exists(): pass\nprint(sum(g.take(f'r{i}', 1, 'x') is not None for i in range(40)))")
        ps = [subprocess.Popen([sys.executable, "-B", "-c", go], cwd=self.here, stdout=subprocess.PIPE, text=True) for _ in range(4)]
        time.sleep(1.0)
        (self.here / "go").write_text("")
        self.assertEqual(sum(int(q.communicate(timeout=60)[0]) for q in ps), 40)

    def test_a_run_that_breaks_down_once(self):
        self.answers(breaks=dict(mu05_y33_p2=1, confirm_p1=1))
        self.assertEqual(self.call("lane 1")[0], 0)
        self.assertEqual([q[1] for q in self.pressed() if q[0] in ("mu05_y33_p2", "confirm_p1")], ["mu05_y33_p2", "mu05_y33_p2_2", "confirm_p1", "confirm_p1_2"])
        self.assertEqual((self.item("mu05_y33_p2")["status"], self.item("mu05_y33_p2")["failed"]), ("DONE", 1))
        said = self.call("status")[1]
        self.assertIn("스스로 멈춘 런: 확인 · 충전 1 (1 번) / 마찰 0.5 · 항복 0.33 · 충전 2 (1 번)", said)
        r = self.judged()
        self.assertEqual(r.walk["ending"], "VALUE")
        self.assertIn("스스로 멈춘 런: confirm_p1 (1 번: SURFACE_POINTS_LOST: 9 of 9", jd.report(r))

    def test_a_run_that_breaks_down_twice(self):
        self.answers(breaks=dict(mu05_y33_p2=2))
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        self.assertEqual(len([q for q in self.pressed() if q[0] == "mu05_y33_p2"]), 2)
        self.assertEqual([q["exit_code"] for q in self.item("mu05_y33_p2")["attempts"]], [5, 5])
        self.assertIn("SURFACE_POINTS_LOST", self.item("mu05_y33_p2")["why"])
        code, said = self.call("over")
        self.assertEqual((code, said.splitlines()[0]), (0, "보류"))
        r = self.judged()
        self.assertEqual((r.walk["ending"], r.walk["value_gpa"]), ("HOLD", None))

    def test_a_crash_is_no_failure_of_the_run(self):
        """The program died (disk, card, a mistake of its own): the run goes on from its last state; nothing about it is held against the value."""
        self.answers(dies=dict(mu05_y33_p3=1))
        self.assertEqual(self.call("lane 1")[0], 0)
        rec = self.item("mu05_y33_p3")
        self.assertEqual((rec["status"], rec["failed"], rec["engine_name"], [q["status"] for q in rec["attempts"]]), ("DONE", 0, "mu05_y33_p3", ["CRASHED", "DONE"]))
        self.assertIn("MemoryError: made up", rec["attempts"][0]["why"])
        self.assertEqual([q["used_to_step"] for q in json.loads((self.here / "out/beds/mu05_y33_p3.json").read_text())["parts"]][0], 400)          # from the last state on the way
        self.assertEqual(self.judged().walk["ending"], "VALUE")

    def test_a_run_that_crashes_again_and_again(self):
        """Two crashes in the hands of one lane: it does the rest, then says so and goes; no ending is made up of it.  The next job tries again."""
        self.answers(dies=dict(mu05_y33_p3=3))
        code, said = self.call("lane 1")
        self.assertEqual(code, 1, said)
        self.assertEqual([q[0] for q in self.pressed()].count("mu05_y33_p3"), 2)
        self.assertEqual({q[0] for q in self.pressed()}, {"mu05_y33_p1", "mu05_y33_p2", "mu05_y33_p3", "mu00_y40_p1", "mu00_y49_p1"})          # what did not hang on it
        self.assertEqual((self.item("mu05_y33_p3")["status"], self.call("over")[0]), ("CRASHED", rn.LEFT))
        self.assertIn("⛔ 멈춤 (세션에 알리기) — 프로그램이 두 번 죽은 런만 남음: 마찰 0.5 · 항복 0.33 · 충전 3", self.call("status")[1])
        code, said = self.call("lane 1", job="2")                                                             # the third crash, then it goes through
        self.assertEqual(code, 0, said + json.dumps(self.item("mu05_y33_p3"), indent=1))
        self.assertEqual(self.judged().walk["ending"], "VALUE")

    def test_no_room_on_the_disk(self):
        p = json.loads((self.here / "plan.json").read_text())
        (self.here / "plan.json").write_text(json.dumps(dict(p, disk_gb=10 ** 9)))
        code, said = self.call("lane 1")
        self.assertEqual(code, 1)
        self.assertIn("GB 만 남음", said)
        self.assertFalse((self.here / "pressed.txt").exists())

    def test_a_lid_that_does_not_come_to_rest(self):
        self.answers(restless="mu05_y40_p3")
        self.assertEqual(self.call("lane 1")[0], 0)
        self.assertEqual([q["exit_code"] for q in self.item("mu05_y40_p3")["attempts"]], [rn.NOT_STILL] * 2)
        self.assertIn("NOT_STILL", self.item("mu05_y40_p3")["why"])
        self.assertFalse((self.here / "out/readings/mu05_y40_p3.json").exists())                                # it is not read
        self.assertEqual(self.judged().walk["ending"], "HOLD")

    def test_more_room_is_no_failure(self):
        self.answers(crowded=dict(mu05_y33_p1=11))
        self.assertEqual(self.call("lane 1")[0], 0)
        rec = self.item("mu05_y33_p1")
        self.assertEqual((rec["status"], rec["failed"], rec["room"], [q["exit_code"] for q in rec["attempts"]]), ("DONE", 0, dict(colours=19), [4, 0]))
        rec = dict(room={})
        self.assertTrue(rn.more_room("LIST_FULL: nodes, bodies, pairs needed now (9, 9, 9), room (8, 8, 8): list_fraction 1.30 at least, it was 1", rec))
        self.assertEqual(rec["room"], dict(list_fraction=1.69))
        self.assertFalse(rn.more_room("SURFACE_POINTS_LOST", rec))

    def test_a_reading_that_was_lost_is_read_again(self):
        self.assertEqual(self.call("lane 1")[0], 0)
        (self.here / "out/readings/confirm_p2.json").unlink()
        n = len(self.pressed())
        self.assertEqual(self.call("over")[0], rn.LEFT)
        self.assertEqual(self.call("lane 1", job="2")[0], 0)
        self.assertEqual([q[0] for q in self.pressed()[n:]], ["confirm_p2"])
        self.assertEqual(self.call("over")[0], 0)

    def test_a_walk_that_leaves_the_grid(self):
        self.answers(middle=2.0)
        self.assertEqual(self.call("lane 1")[0], 0)
        code, said = self.call("over")
        self.assertEqual((code, said.splitlines()[0]), (0, "창에 못 닿음"))
        r = self.judged()
        self.assertEqual((r.walk["ending"], r.walk["value_gpa"]), ("NOT_REACHED", None))
        self.assertIn("창에 못 닿음 — 값을 내지 않는다", jd.report(r))

    def test_the_screen_while_it_runs(self):
        self.answers(seconds=8.0)
        (self.here / "queue.txt").write_text("1\n")
        q = self.start("lane 1", job="1")
        t0 = time.time()
        while not (self.here / "out/logs/mu05_y33_p1.1.log").exists() or b"step 800" not in (self.here / "out/logs/mu05_y33_p1.1.log").read_bytes():
            self.assertLess(time.time() - t0, 60)
            time.sleep(0.05)
        said = self.call("status")[1]
        os.killpg(q.pid, signal.SIGKILL)
        for words in ("도는 것\n  마찰 0.5 · 항복 0.33 · 충전 1 — 누르는 중 · 800 걸음 · 높이 ", "이 런은 약 ", "읽은 것 — 안쪽 기공 % (충전 1 · 2 · 3) · 찾는 값 11.5: 아직 없음", "지금까지의 뜻: 아직 없음",
                      "다음: 마찰 0.5 · 항복 0.33 · 충전 2 / 마찰 0.5 · 항복 0.33 · 충전 3 / 마찰 0 · 항복 0.40 · 충전 1", "남은 시간 [추정 · 등록 침대에서 잰 빠르기로"):
            self.assertIn(words, said)

    def test_another_plan_in_the_same_folder(self):
        self.call("lane 1")
        rn.write(self.here / "out/plan.sha256", rn.sha256(self.here / "plan.json") + "\n")
        self.assertEqual(self.call("over")[0], 0)
        q = json.loads((self.here / "plan.json").read_text())
        q["walk"]["goal_pct"] = 12.0
        (self.here / "plan.json").write_text(json.dumps(q))
        for words in ("over", "lane 1", "status", "pack x.tgz"):
            code, said = self.call(words)
            self.assertNotEqual(code, 0, words)
            self.assertIn("다른 계획으로 낸 결과가 있다", said)

    def test_what_is_packed(self):
        """No states, no frames, no names; a partial return can be looked at, not judged."""
        self.answers(seconds=0.3)
        q = self.start("lane 1", job="1")
        t0 = time.time()
        while not (self.here / "out/claims/mu05_y40_p1.1").exists():
            self.assertLess(time.time() - t0, 60)
            time.sleep(0.02)
        os.killpg(q.pid, signal.SIGKILL)
        q.wait()
        code, said = self.call("pack back.tgz")
        self.assertEqual(code, 1)
        self.assertIn("NOT_FINISHED", said)
        r = self.judged(look=True)
        self.assertIsNone(r.walk["ending"])
        self.assertIn("덜 끝난 묶음 — 판정이 아니다", jd.report(r))
        with tarfile.open(self.here / "back.tgz") as tf:
            names = tf.getnames()
        self.assertFalse([n for n in names if n.endswith((".npz", ".jsonl"))])
        self.assertTrue({"plan.json", "MANIFEST.json", "SHA256SUMS", "out/readings/mu05_y33_p1.json", "out/curves/mu05_y33_p1.csv", "out/beds/mu05_y33_p1.json", "out/claims/mu05_y33_p1.1/end.json"} <= set(names))
        with self.plan_of(self.here), self.assertRaises(jd.Refused) as c:
            jd.Return(self.here / "back.tgz")
        self.assertIn("NOT_FINISHED", str(c.exception))
        (self.here / "out/logs/mu05_y33_p1.1.log").write_text(f"at {self.here}/x by acct1234 on nodeX7\n")
        (self.here / ".hosts.1.1").write_text("nodeX7.cluster\n")
        with mock.patch.dict(os.environ, USER="acct1234", LOGNAME="acct1234"):
            self.assertEqual(self.call("pack back.tgz --partial")[0], 0)
        with tarfile.open(self.here / "back.tgz") as tf:
            self.assertEqual(tf.extractfile("out/logs/mu05_y33_p1.1.log").read().decode(), "at <run>/x by <user> on <host>\n")


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def made_up_return(folder, change=lambda f: None, middle=0.36, zero=0.43, runs=None, failed=None, stop=None, first="", firm=False):
    """A return of the real plan with made-up numbers: the walk is played to its end (or until 'stop' runs were read).  change: last touch on the files {name: object or text}
    before they are packed by the runner's own function.  first: runs whose name begins so are done before all others, as soon as they may start."""
    p, runs, failed, seen = json.loads(json.dumps(mk.plan(firm=firm))), runs or {}, failed or {}, {}
    plan_text = json.dumps(p)
    plan_sha = hashlib.sha256(plan_text.encode()).hexdigest()
    f = {"plan.json": plan_text, "out/plan.sha256": plan_sha + "\n", "out/door.1.json": dict(ok=True, arch_wanted="cuda", versions=["3.10.20", "1.26.4", "1.7.3"], probe=dict(arch="cuda")), "jobs.txt": "1 1 t -\n"}
    while stop is None or len(seen) < stop:
        todo = [q for q in rn.walk(p, seen)["runs"] if q["run"] not in seen]
        if not todo:
            break
        spec = next((q for q in todo if first and q["run"].startswith(first)), todo[0])
        run, n = spec["run"], failed.get(spec["run"], 0)
        name = run if not n else f"{run}_2"
        rec = dict(run=run, spec=spec, status="DONE" if n < 2 else "FAILED", failed=n, engine_name=name, room={}, states=[], why="" if n < 2 else "SURFACE_POINTS_LOST",
                   attempts=[dict(status="FAILED", why="SURFACE_POINTS_LOST: 9", seconds=0.0)] * n + ([] if n >= 2 else [dict(log=f"{run}.1.log", seconds=3600.0, exit_code=0, engine_name=name, status="DONE", why="")]))
        f[f"out/runs/{run}.json"] = rec
        f[f"out/claims/{run}.1/end.json"] = dict(status=rec["status"])
        if n >= 2:
            seen[run] = dict(failed=n)
            continue
        inner = runs.get(run, made_up_answer(spec, middle, zero))
        base = None if spec["lid"] != "longer" else f[f"out/readings/{spec['of']}.json"]
        frames, report, profile = made_up_frames(p, spec, inner, None if base is None else base["steps_hold"])
        f[f"out/beds/{name}.json"] = made_up_receipt(p, spec, name, [made_up_part(p, spec, name, 1, 0, frames[-1]["steps"], schedule=report, arch="cuda", state=f"{name}.part1.state_end_hold.npz")])
        f[f"out/curves/{name}.csv"] = rn.curve_text(frames)
        f[f"out/readings/{run}.json"] = made_up_reading(p, spec, name, frames, report, profile, plan_sha)
        f[f"out/clock/{run}.1.json"] = dict(memory_used_mib=8000, steps=frames[-1]["steps"], s_per_step=0.065)
        seen[run] = dict(porosity_pct=f[f"out/readings/{run}.json"]["inner_pct"])
    change(f)
    root = Path(folder) / f"made_up_{time.time_ns()}"
    for name, doc in f.items():
        g = root / name
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(doc if isinstance(doc, str) else json.dumps(doc), encoding="utf-8")
    target = root / "stage3_return.tgz"
    with mock.patch.multiple(rn, RUN=root, OUT=root / "out", BEDS=root / "out/beds", CLAIMS=root / "out/claims"), mock.patch.dict(os.environ, HOME=str(root / "nobody"), USER="zz", LOGNAME="zz"), \
            mock.patch("getpass.getuser", return_value="zz"), mock.patch("socket.gethostname", return_value="zz"), mock.patch("sys.stdout", io.StringIO()) as said:
        if rn.pack(target, partial=True):
            raise AssertionError(said.getvalue())
    return target


class LostPoints(unittest.TestCase):
    """Surface points that have left their grain tell no node anything any more.  The engine stops a run at one in a thousand; the plan lets more go, counts them and tells."""

    class Engine:
        """As much of the engine as the guard looks at."""

        def __init__(self, lost, marks=5544):
            self.n_lost, self.n_mark = {None: lost}, marks

        def frame(self):
            if self.n_lost[None] > 1e-3 * self.n_mark:
                raise RuntimeError(f"SURFACE_POINTS_LOST: {self.n_lost[None]} of {self.n_mark}")
            return dict(surface_points_lost=self.n_lost[None], p_floor_gpa=0.25)

    def test_counted_up_to_the_share_of_the_plan(self):
        eng = types.SimpleNamespace(Engine=type("E", (self.Engine,), {}))
        rn.count_lost(eng, mk.plan()["lost_share"])
        for lost in (0, 5, 6, 166):
            self.assertEqual(eng.Engine(lost).frame(), dict(surface_points_lost=lost, p_floor_gpa=0.25))
        with self.assertRaises(RuntimeError) as c:
            eng.Engine(167).frame()
        self.assertEqual(str(c.exception), "SURFACE_POINTS_LOST: 167 of 5544")                                  # beyond it the engine stops as always, with the true number

    def test_the_text_names_the_share(self):
        self.assertEqual([mk.plan(firm=q)["lost_share"] for q in (False, True)], [0.03, 0.03])
        self.assertIn("겉면 점을 백에 셋 넘게 잃음", (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8"))


class Speed(Temp):
    """The line of the status that tells how fast a bed is being pressed and how long it still takes."""

    def log(self, *starts):
        """starts: (first step, last step, seconds of the first frame, seconds per step after it) of every start of the engine that writes into this log."""
        out = []
        for first, last, wait, pace in starts:
            out += [rn.ENGINE_STARTS, "[Taichi] version 1.7.3"]
            for step in range(first + 20, last + 1, 1000):
                out.append(f"load step {step} height 20.000 um lid 0.0100 floor 0.0100 GPa unsolved 0 painted 3 {(wait + pace * (step - first - 20)) / (step - first):.3f} s/step")
            out.append("LIST_FULL: nodes, bodies, pairs needed now (1, 2, 3), room (1, 1, 1): list_fraction 1.01 at least, it was 1")
        f = self.d / "log.txt"
        f.write_text("\n".join(out) + "\n")
        return f

    def told(self, *starts, pace=1.0):
        p = mk.plan()
        words, hours = rn.progress(p, dict(pack="p1", cells=12, lid="main"), self.log(*starts), pace)
        m = re.search(r"걸음마다 (-?\d+) ms", words)
        return words, hours, None if m is None else int(m.group(1)), p["beds"]["p1@12"]["ms"]

    def test_measured_without_the_first_frame(self):
        words, hours, ms, _ = self.told((0, 9000, 60.0, 0.080))
        self.assertAlmostEqual(ms, 80, delta=1)
        self.assertGreater(hours, 1)
        self.assertIn("8,020 걸음", words)

    def test_the_engine_was_started_again_in_the_same_attempt(self):
        """More room for the lists: the engine goes on from its last state, and its clock begins anew."""
        for first in (5120, 5100, 8000):
            words, hours, ms, _ = self.told((0, 5100, 60.0, 0.080), (first, first + 4000, 45.0, 0.100))
            self.assertAlmostEqual(ms, 100, delta=1)
            self.assertGreater(hours, 1)

    def test_too_early_to_tell(self):
        """Before 1,000 steps of this start: the pace of the plan, times what the runs so far have shown."""
        for starts in (((0, 900, 60.0, 0.080),), ((0, 5100, 60.0, 0.080), (5100, 5300, 45.0, 0.100))):
            words, hours, ms, plan_ms = self.told(*starts, pace=1.2)
            self.assertEqual(ms, round(1.2 * plan_ms))
        words, hours, ms, _ = self.told((0, 0, 60.0, 0.080))
        self.assertIn("준비 중", words)
        words, hours, ms, _ = self.told((0, 5100, 60.0, 0.080), (5100, 5100, 45.0, 0.100))
        self.assertEqual((ms, "준비 중" in words), (None, True))


class Judge(Temp):
    def judged(self, **k):
        t = made_up_return(self.d, **k)
        r = jd.Return(t)
        return r, jd.report(r, t)

    def refused(self, change, *words, **k):
        with self.assertRaises(jd.Refused) as c:
            jd.Return(made_up_return(self.d, change, **k), firm=k.get("firm", False))
        for q in words:
            self.assertIn(q, str(c.exception))

    def test_a_value(self):
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], r.walk["value_gpa"], len(r.read)), ("VALUE", 0.36, 18))
        for words in ("## 값 있음 — 항복 0.36 GPa (모델 안의 문턱이다", "DEVELOPMENT_DATA_ONLY", "physics_result false", "| 마찰 0.5 | 0.33 | 8.30 · 7.60 · 8.10 | 8.00 |", "| 마찰 0 (고르는 데 쓰지 않음) | 0.40 |", "곧게 이으면 0.427 GPa (충전 하나 · 확인하지 않은 값)",
                      "| 확인 · 항복 0.36 에서 충전 셋의 평균 | 10.5–12.5 % | 11.50 % | 예 |", "| 확인 · 셋 모두 | 9–14 % |", "| 자격 · 유지 (두 배) · 항복 0.33 | 차 ≤ 0.5 %p | +0.00 %p | 예 |", "카드 시간 모두 18.0", "| q_side20 | 0.5 · 0.33 · wide · 8 |"):
            self.assertIn(words, text)
        self.assertEqual(text.count("**아니오**"), 0)
        self.assertNotIn("실행기는 지금 이 트리의 것과 다르다", text)

    def test_the_other_endings(self):
        r, text = self.judged(middle=2.0)
        self.assertEqual((r.walk["ending"], r.walk["value_gpa"]), ("NOT_REACHED", None))
        self.assertIn("## 창에 못 닿음 — 값을 내지 않는다", text)
        for k, word in ((dict(runs=dict(q_side20=9.9)), "자격 · 옆 크기"), (dict(runs=dict(confirm_p1=13.0, confirm_p2=13.1, confirm_p3=13.2)), "확인: 충전 셋의 평균 13.10 %"), (dict(failed=dict(mu05_y40_p2=2)), "기술 실패가 다시 해도 남음: 마찰 0.5 · 항복 0.40 · 충전 2"),
                        (dict(runs={f"mu05_y{y}_{q}": v for y, v in ((33, 12.0), (27, 12.7)) for q in ("p1", "p2", "p3")}), "내려감")):
            r, text = self.judged(**k)
            self.assertEqual(r.walk["ending"], "HOLD", k)
            self.assertIn("## 보류 — 값을 쓰지 않는다", text)
            self.assertIn(word, text)
        r, text = self.judged(failed=dict(mu05_y40_p2=1))                                                       # once is told and does no harm
        self.assertEqual(r.walk["ending"], "VALUE")
        self.assertIn("스스로 멈춘 런: mu05_y40_p2 (1 번", text)

    def test_a_lid_that_clattered_shows(self):
        """Its mean pressures may look quiet all the same.  Told in the table; not a criterion of the registration."""
        def clatter(f):
            lines = f["out/curves/mu05_y33_p1.csv"].splitlines()
            at = lines[0].split(",").index("p_lid_max_gpa")
            for i, value in ((-100, "0.9"), (-501, "1.4")):                                                    # the second one lies before the last 10,000 steps
                q = lines[i].split(",")
                lines[i] = ",".join(q[:at] + [value] + q[at + 1:])
            f["out/curves/mu05_y33_p1.csv"] = "\n".join(lines) + "\n"
        t = made_up_return(self.d, clatter)
        r = jd.Return(t)
        self.assertEqual(r.walk["ending"], "VALUE")
        self.assertEqual((self.told(r, t)["mu05_y33_p1"][0], self.told(r, t)["mu05_y40_p1"][0]), ("900", "300"))

    def told(self, r, t):
        """The last three columns of the table of what stands beside the readings: highest lid pressure of a single step, unsolved nodes, lost surface points."""
        table = jd.report(r, t).split("### 함께 적는 값")[1].split("###")[0]
        return {q.split(" | ")[0].strip("| "): q.rstrip(" |").split(" | ")[-3:] for q in table.splitlines() if q.startswith("| mu0")}

    def test_lost_surface_points_are_told(self):
        """They only add up; the engine stops a run at one in a thousand."""
        def lose(f):
            f["out/beds/mu05_y33_p1.json"]["surface_points"] = 1561560
            lines = f["out/curves/mu05_y33_p1.csv"].splitlines()
            at, q = lines[0].split(",").index("surface_points_lost"), lines[-1].split(",")
            lines[-1] = ",".join(q[:at] + ["781"] + q[at + 1:])
            f["out/curves/mu05_y33_p1.csv"] = "\n".join(lines) + "\n"
        t = made_up_return(self.d, lose)
        r = jd.Return(t)
        self.assertEqual((r.walk["ending"], self.told(r, t)["mu05_y33_p1"][2], self.told(r, t)["mu05_y40_p1"][2]), ("VALUE", "0.050", "0.000"))

    def test_the_judge_has_to_be_told_which_variant_was_registered(self):
        one, two = made_up_return(self.d), made_up_return(self.d, firm=True)
        with self.assertRaises(jd.Refused) as c:
            jd.Return(two)
        self.assertIn("ANOTHER_PLAN", str(c.exception))
        self.assertIn("--firm", str(c.exception))
        with self.assertRaises(jd.Refused) as c:
            jd.Return(one, firm=True)
        self.assertIn("ANOTHER_PLAN", str(c.exception))
        self.assertIn(mk.BLOCK, str(c.exception))
        r = jd.Return(two, firm=True)
        self.assertEqual((r.walk["ending"], r.walk["value_gpa"]), ("VALUE", 0.36))
        self.assertIn(mk.FIRM["words"], jd.report(r, two))
        self.assertNotIn("둘째 안", jd.report(jd.Return(one), one))
        self.refused(lambda f: f["out/beds/mu05_y33_p1.json"]["parts"][0]["settings"].update(servo_kp=2.0), "OTHER_SETTINGS", "servo_kp", firm=True)
        with mock.patch("sys.stdout", io.StringIO()), mock.patch("sys.stderr", io.StringIO()):
            self.assertEqual([jd.main([str(one)]), jd.main([str(two), "--firm"]), jd.main([str(two)]), jd.main([str(one), "--firm"])], [0, 0, 2, 2])

    def test_holes_in_contacts_are_told(self):
        """Lost points that are spread do no harm; a contact that has lost its middle does (trial.md 4-6).  Its nodes find no surface point in reach: the mean number of such pairs per frame, in
        the first and in the last 10,000 steps of the hold."""
        def hole(f):
            lines = f["out/curves/mu05_y33_p1.csv"].splitlines()
            at = lines[0].split(",").index("pairs_without_surface_points")
            for i in range(-400, 0):
                q = lines[i].split(",")
                lines[i] = ",".join(q[:at] + ["24"] + q[at + 1:])
            f["out/curves/mu05_y33_p1.csv"] = "\n".join(lines) + "\n"
        t = made_up_return(self.d, hole)
        text = jd.report(jd.Return(t), t).split("### 겉면 점")[1].split("###")[0]
        row = lambda run: next(q for q in text.splitlines() if q.startswith(f"| {run} |"))
        self.assertTrue(row("mu05_y33_p1").endswith("→ 19.2 |"), row("mu05_y33_p1"))
        self.assertTrue(row("mu05_y40_p1").endswith("| 0.0 → 0.0 |"), row("mu05_y40_p1"))

    def test_every_order_in_which_the_cards_may_have_worked(self):
        """The arm without friction may be far ahead when the other one ends early; checks may be done before the confirmation: all of it had been asked for."""
        for first, more, ending in (("mu00", dict(zero=0.55), "VALUE"), ("mu00", dict(zero=0.55, middle=2.0), "NOT_REACHED"), ("mu00", dict(zero=0.55, failed=dict(mu05_y33_p1=2)), "HOLD"), ("q_", {}, "VALUE"), ("q_", dict(runs=dict(confirm_p1=20.0)), "HOLD")):
            r, _ = self.judged(first=first, **more)
            self.assertEqual(r.walk["ending"], ending)
            if first == "mu00":
                self.assertEqual(sum(q.startswith("mu00") for q in r.read), 3)

    def test_receipts_of_something_else_are_refused(self):
        part = lambda f, name="mu05_y33_p2": f[f"out/beds/{name}.json"]["parts"][0]
        cases = [(lambda f: part(f)["settings"].update(code_sha256="0" * 64), "ANOTHER_ENGINE"), (lambda f: part(f)["settings"].update(transfer="single"), "OTHER_TRANSFER"), (lambda f: part(f).update(fast_math=True), "OTHER_ARITHMETIC"),
                 (lambda f: part(f).update(fast_math=None), "OTHER_ARITHMETIC"), (lambda f: part(f).update(arch="x64"), "ANOTHER_PROCESSOR"), (lambda f: part(f)["settings"].update(friction=[[0.0]]), "OTHER_SETTINGS"),
                 (lambda f: part(f)["settings"].update(material_0_SE_sigma_y_gpa=0.30), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(slow_at=0.75), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(servo_kp=0.5), "OTHER_SETTINGS"),
                 (lambda f: part(f)["settings"].update(hold_steps=400), "OTHER_SETTINGS"), (lambda f: part(f).update(changed=dict(damp_hold=[0.05, 0.0])), "OTHER_SETTINGS"),
                 (lambda f: part(f)["schedule"].update(still_rule=dict(steps=200)), "OTHER_LID_PROGRAM"), (lambda f: part(f)["schedule"].update(servo_mean_frames=1), "OTHER_LID_PROGRAM"), (lambda f: part(f)["settings"].update(platen_mach=0.0025), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(damp_hold=0.0), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(wall_touch="none"), "OTHER_SETTINGS"),
                 (lambda f: f["out/beds/mu05_y33_p2.json"]["bed"].update(pack_sha256="0" * 64), "ANOTHER_PACKING"), (lambda f: f["out/beds/mu05_y33_p2.json"]["bed"].update(seed=101), "ANOTHER_PACKING"),
                 (lambda f: f["out/readings/mu05_y33_p2.json"].update(pack_sha256="0" * 64), "ANOTHER_PACKING"), (lambda f: f["out/beds/q_cells16.json"].update(grid=[60, 60, 9]), "ANOTHER_PACKING"),
                 (lambda f: f["out/readings/mu05_y33_p2.json"].update(engine_sha256="0" * 64), "ANOTHER_ENGINE"), (lambda f: f["out/readings/mu05_y33_p2.json"].update(plan_sha256="0" * 64), "ANOTHER_ENGINE"),
                 (lambda f: f["out/door.1.json"].update(probe=dict(arch="x64")), "ANOTHER_PROCESSOR"), (lambda f: f["out/door.1.json"].update(versions=["3.10.20", "2.0.0", "1.7.3"]), "OTHER_VERSIONS"),
                 (lambda f: f.pop("out/plan.sha256") and f.update({"plan.json": f["plan.json"].replace("11.5", "11.6")}), "ANOTHER_PLAN")]
        for change, word in cases:
            self.refused(change, word)

    def test_another_lid_program_is_refused(self):
        def rows(name, touch):
            def change(f):
                lines = f[f"out/curves/{name}.csv"].splitlines()
                body = [dict(zip(rn.CURVE, q.split(","))) for q in lines[1:]]
                body = touch(body) or body
                f[f"out/curves/{name}.csv"] = "\n".join([lines[0]] + [",".join(q[k] for k in rn.CURVE) for q in body]) + "\n"
            return change
        never_slower = lambda b: [q.update(lid_v=b[0]["lid_v"]) for q in b if q["phase"] == "load"] and None
        self.refused(rows("mu05_y33_p2", never_slower), "OTHER_LID_PROGRAM", "30 MPa")
        self.refused(rows("q_slow", lambda b: [q.update(lid_v=str(2 * float(q["lid_v"]))) for q in b if q["phase"] == "load" and float(q["lid_v"]) > float(b[0]["lid_v"])] and None), "OTHER_LID_PROGRAM")
        self.refused(rows("mu05_y33_p2", lambda b: b[:200] + b[201:]), "FRAMES_MISSING")
        self.refused(rows("mu05_y33_p2", lambda b: b[:-1]), "FRAMES_MISSING")
        self.refused(rows("mu05_y33_p2", lambda b: [q.update(p_lid_gpa="0.296") for q in b[-450:]] and None), "NOT_STILL")
        self.refused(rows("mu05_y33_p2", lambda b: [q.update(p_floor_gpa="0.2985") for q in b[-450:]] and None), "READING_DIFFERS")
        self.refused(rows("confirm_p1", lambda b: b[-1].update(lid_height_um="10.5")), "READING_DIFFERS")

        def held_on(f):                                                                                       # it stood still long before the hold ended
            name = "mu05_y33_p2"
            r, spec = f[f"out/readings/{name}.json"], f[f"out/runs/{name}.json"]["spec"]
            p = json.loads(f["plan.json"])
            frames, report, profile = made_up_frames(p, spec, made_up_answer(spec), 10000)
            f[f"out/curves/{name}.csv"] = rn.curve_text(frames)
            f[f"out/beds/{name}.json"]["parts"][0].update(schedule=report, last_step=frames[-1]["steps"])
            f[f"out/readings/{name}.json"] = made_up_reading(p, spec, name, frames, report, profile, r["plan_sha256"])
        self.refused(held_on, "OTHER_LID_PROGRAM", "stood still before")

        def not_twice(f):                                                                                     # a longer hold, whole in itself, but not twice that of its run
            spec, sha = f["out/runs/q_hold2.json"]["spec"], f["out/readings/q_hold2.json"]["plan_sha256"]
            frames, report, profile = made_up_frames(json.loads(f["plan.json"]), spec, made_up_answer(spec), 10020)
            f["out/curves/q_hold2.csv"] = rn.curve_text(frames)
            f["out/beds/q_hold2.json"]["parts"][0].update(schedule=report, last_step=frames[-1]["steps"])
            f["out/readings/q_hold2.json"] = made_up_reading(json.loads(f["plan.json"]), spec, "q_hold2", frames, report, profile, sha)
        self.refused(not_twice, "OTHER_LID_PROGRAM", "20040 steps of hold, twice 10000 wanted")

    def test_the_reading_is_made_once_more(self):
        self.refused(lambda f: f["out/readings/confirm_p2.json"].update(inner_pct=11.6), "READING_DIFFERS")
        self.refused(lambda f: f["out/readings/confirm_p2.json"]["profile"]["solid_um3"].__setitem__(30, 1.0), "READING_DIFFERS")
        self.refused(lambda f: f["out/readings/confirm_p2.json"]["profile"].update(cut_um=1.0), "OTHER_CUT")
        self.refused(lambda f: f["out/readings/confirm_p2.json"].update(whole_pct=12.0), "READING_DIFFERS")

        def lost(f):
            q = f["out/readings/confirm_p2.json"]
            q["profile"]["below_floor_um3"] -= 20.0
        self.refused(lost, "READING_DIFFERS")

    def test_runs_that_are_missing_or_that_nobody_asked_for(self):
        def without(run):
            def change(f):
                for k in [k for k in f if re.search(rf"/{run}(\.|$)", k)]:
                    del f[k]
            return change
        self.refused(without("confirm_p2"), "NOT_FINISHED", "confirm_p2")
        self.refused(without("mu05_y33_p2"), "RUN_NOBODY_ASKED_FOR")                                              # what came after it hangs in the air
        self.refused(lambda f: f.pop("out/readings/confirm_p2.json"), "MISSING")
        self.refused(lambda f: f.pop("out/curves/confirm_p2.csv"), "MISSING")
        self.refused(lambda f: f.pop("out/beds/confirm_p2.json"), "MISSING")
        self.refused(lambda f: None, "NOT_FINISHED", stop=7)

        def another_yield(f):
            for name in ("out/runs/confirm_p2.json", "out/readings/confirm_p2.json"):
                f[name]["spec"] = dict(f[name]["spec"], sy=0.37)
            f["out/beds/confirm_p2.json"]["parts"][0]["settings"]["material_0_SE_sigma_y_gpa"] = 0.37
        self.refused(another_yield, "OTHER_RUN_THAN_ASKED_FOR", "confirm_p2")

        def stray(f):
            for a in ("runs", "readings"):
                f[f"out/{a}/mu05_y73_p1.json"] = dict(f[f"out/{a}/mu05_y33_p1.json"], run="mu05_y73_p1", spec=dict(f[f"out/{a}/mu05_y33_p1.json"]["spec"], run="mu05_y73_p1"))
        self.refused(stray, "RUN_NOBODY_ASKED_FOR", "mu05_y73_p1")
        def just_read(f):                                                                                     # packed at the moment between a reading and its entry in the ledger
            f["out/runs/confirm_p1.json"].update(status="RUNNING")
        t = made_up_return(self.d, just_read, stop=7)
        r = jd.Return(t, look=True)
        self.assertIn("덜 끝난 묶음 — 판정이 아니다", jd.report(r, t))
        self.assertNotIn("confirm_p1", r.read)

    def test_changed_files_are_refused(self):
        good = made_up_return(self.d)

        def again(how):
            with tarfile.open(good) as tf:
                files = {m.name: tf.extractfile(m).read() for m in tf}
            how(files)
            t = self.d / f"changed_{time.time_ns()}.tgz"
            with tarfile.open(t, "w:gz") as tf:
                for name, raw in files.items():
                    m = tarfile.TarInfo(name)
                    m.size = len(raw)
                    tf.addfile(m, io.BytesIO(raw))
            return t
        self.assertEqual(jd.Return(again(lambda f: None)).walk["ending"], "VALUE")
        for how, word in ((lambda f: f.update({"out/readings/confirm_p1.json": f["out/readings/confirm_p1.json"].replace(b"11.", b"12.")}), "FILES_CHANGED"), (lambda f: f.update(more=b"x"), "FILES_CHANGED"), (lambda f: f.pop("MANIFEST.json"), "MISSING"),
                          (lambda f: f.update({"../up": b"x"}), "UNEXPECTED_MEMBER")):
            with self.assertRaises(jd.Refused) as c:
                jd.Return(again(how))
            self.assertIn(word, str(c.exception))
        for cut in (good.read_bytes()[:-3000], b"", b"not a tar file"):
            t = self.d / "cut.tgz"
            t.write_bytes(cut)
            with self.assertRaises(jd.Refused):
                jd.Return(t)

    def test_command_line(self):
        run = lambda *a: subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_stage3_judge.py"), *map(str, a)], capture_output=True, text=True)
        r = run(made_up_return(self.d), "--save", self.d / "kept")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads((self.d / "kept/judge_stage3.json").read_text())["value_gpa"], 0.36)
        self.assertIn("값 있음", (self.d / "kept/judge_stage3.md").read_text())
        self.assertEqual(run(made_up_return(self.d, middle=2.0)).returncode, 1)
        half = made_up_return(self.d, stop=5)
        r = run(half)
        self.assertEqual(r.returncode, 2)
        self.assertIn("--look", r.stderr)
        self.assertEqual(run(half, "--look").returncode, 1)
        self.assertEqual(run(half, "--tiny", "value").returncode, 2)                                              # never taken for a trial


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Blocks(Temp):
    def test_finished_block_is_what_the_generator_makes(self):
        with mock.patch("sys.stdout", io.StringIO()) as said:
            self.assertEqual(mk.main(["--check"]), 0, said.getvalue())

    def test_rules_of_a_block(self):
        for firm in (False, True):
            self.rules((mk.FOLDER / (mk.FIRM["block"] if firm else mk.BLOCK)).read_text(encoding="utf-8"), firm)

    def test_what_the_two_blocks_have_in_common(self):
        """One runner, one job file; the tool says which variant it is; the plan differs as Plan.test_the_second_variant says."""
        one, two = mk.files(), mk.files(firm=True)
        self.assertEqual([k for k in one if one[k] != two[k]], ["s3_tool.sh", "plan.json"])
        differ = [(a, b) for a, b in zip(one["s3_tool.sh"].splitlines(), two["s3_tool.sh"].splitlines()) if a != b]
        self.assertEqual(len(differ), 1)
        self.assertIn(mk.FIRM["words"], differ[0][1])
        self.assertEqual(len(one["s3_tool.sh"].splitlines()), len(two["s3_tool.sh"].splitlines()))
        self.assertIn("둘째 안", mk.block(firm=True).splitlines()[2])

    def rules(self, text, firm):
        self.assertTrue(text.startswith("set +H\nS3_REPO='<계정>/<저장소>'\n"))
        self.assertEqual([c for c in (chr(33), "\t", "\r") if c in text], [])
        self.assertEqual(text.count("<계정>/<저장소>"), 1)
        names = re.findall(r"(?m)^\s*cat\b.*<<(\S+)$", text)                                  # here-documents: the files, and the list of the code inside the tool
        self.assertEqual((len(names), [q for q in names if not re.fullmatch(r"'\w+'", q)]), (5, []))
        self.assertEqual(mk.lint_block(firm=firm), [])
        last = text.rstrip("\n").splitlines()[-1]
        self.assertIn("md5sum -c", last)
        self.assertRegex(last, r's3_tool\.sh" check;')
        self.assertNotIn("start", last)                                                     # a block never submits
        self.assertLess(len(text.encode()), 82_000)
        self.assertNotIn(mk.RUN_FOLDER, "".join((g2.mk.FOLDER / q).read_text(encoding="utf-8") for q in ("block1.txt", "block2.txt", "block2c.txt")))       # another folder, other names of jobs
        self.assertFalse(g2.mk.JOBNAME.startswith(mk.JOBNAME) or mk.JOBNAME.startswith(g2.mk.JOBNAME))

    def test_lint_sees_what_must_not_be_there(self):
        self.assertEqual(mk.lint("s3_tool.sh", "echo a\n"), [])
        for bad in ("echo a" + chr(33) + "\n", "echo\ta\n", "echo a", "if true; then\n", "S3_X_END\n", "cd /" + "home/x\n"):
            self.assertNotEqual(mk.lint("s3_tool.sh", bad), [], bad)
        self.assertNotEqual(mk.lint("s3_job.sh", "echo a\n"), [])                                            # no shebang

    def test_the_engine_is_that_of_block_2c(self):
        """The one that met the lines of the known problems on the card: same files, same commit."""
        self.assertEqual(mk.check_code(), [])
        self.assertEqual(mk.COMMIT, g2.mk.COMMITS["2c"])
        self.assertEqual(mk.CODE, {k: g2.mk.CODE_NOW[k] for k in mk.CODE})
        with mock.patch.dict(mk.CODE, {"scripts/additives.py": "0" * 64}):
            self.assertTrue(any("additives.py" in q for q in mk.check_code()))
        a = mk.code_tgz()
        self.assertEqual(a, mk.code_tgz())
        with tarfile.open(fileobj=io.BytesIO(a), mode="r:gz") as tf:
            self.assertEqual({m.name: hashlib.sha256(tf.extractfile(m).read()).hexdigest() for m in tf}, mk.CODE)

    def test_what_was_taken_over_is_still_the_same(self):
        """The runner travels alone, so it brings copies of small functions of the runner of block 2c along."""
        import suyoung_3d_engine_gpu2_run as two
        for name in ("sha256", "now", "of_another_plan", "fast_math_here", "arithmetic", "probe", "card", "machine_names", "clean"):
            self.assertEqual(inspect.getsource(getattr(rn, name)), inspect.getsource(getattr(two, name)), name)
        self.assertEqual(rn.ALONE, two.ALONE)

    def test_documents_name_the_block_and_the_lines_to_type(self):
        guide = (mk.FOLDER / "run.md").read_text(encoding="utf-8")
        self.assertIn(hashlib.md5((mk.FOLDER / mk.BLOCK).read_bytes()).hexdigest(), guide)
        for name in ("plan.json", "s3_run.py"):
            self.assertIn(f"`{name}` sha256 `{hashlib.sha256(mk.files()[name].encode()).hexdigest()}`", guide)
        self.assertIn(f"`{mk.FIRM['block']}` md5 `{hashlib.md5((mk.FOLDER / mk.FIRM['block']).read_bytes()).hexdigest()}`", guide)
        self.assertIn(f"`plan.json` 둘째 안 sha256 `{hashlib.sha256(mk.files(firm=True)['plan.json'].encode()).hexdigest()}`", guide)
        self.assertIn("--firm", guide)
        for words in (f"bash ~/{mk.RUN_FOLDER}/s3_tool.sh start\n", f"watch -n 60 bash ~/{mk.RUN_FOLDER}/s3_tool.sh status\n", f"bash ~/{mk.RUN_FOLDER}/s3_tool.sh collect\n", "DEVELOPMENT_DATA_ONLY", "physics_result: false"):
            self.assertIn(words, guide)


NOON = 1798081200                                   # 2026-12-24 12:00 KST; the allocation ends 204 hours later


class Cluster(g2.Cluster):
    """The stand-in cluster of block 2c with the commit and the folder of this block, and a clock that can be set."""

    def __init__(self, folder, python, **env):
        with mock.patch.object(g2, "mk", types.SimpleNamespace(COMMITS=dict(now=mk.COMMIT), NOW="now", RUN_FOLDER=mk.RUN_FOLDER)):
            super().__init__(folder, python, **dict(dict(FAKE_NOW=str(NOON)), **env))
        clock = self.d / "bin/date"
        clock.write_text("#" + chr(33) + '/bin/bash\nif [ "$*" = "+%s" ] && [ -n "$FAKE_NOW" ]; then echo "$FAKE_NOW"; else exec /bin/date "$@"; fi\n')
        clock.chmod(0o755)

    def tool(self, words, **env):
        return self.sh(f"bash ~/{mk.RUN_FOLDER}/s3_tool.sh {words}", **env)


def real_block():
    return (mk.FOLDER / mk.BLOCK).read_text(encoding="utf-8")


def with_repository(text):
    """What the session does before it hands the block over."""
    assert text.count("S3_REPO='<계정>/<저장소>'") == 1
    return text.replace("S3_REPO='<계정>/<저장소>'", "S3_REPO='someone/somewhere'")


class Paste(Temp):
    def cluster(self, **env):
        return Cluster(self.d / "home", g2.SHIM, **env)

    def ready(self, **env):
        c = self.cluster(**env)
        r = c.paste(with_repository(real_block()))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        return c

    def sent(self, c):
        """[(line, job it waits for)] of all submissions so far."""
        return [(q.split()[-1], (re.search(r"--dependency=afterany:(\d+)", q) or [None, None])[1]) for q in c.calls("sbatch")]

    def change(self, c, state, *numbers):
        f = c.d / "jobs.json"
        jobs = json.loads(f.read_text())
        for n in numbers:
            jobs[n]["state"] = state
        f.write_text(json.dumps(jobs))

    def test_paste_writes_checks_and_submits_nothing(self):
        c = self.cluster()
        r = c.paste(with_repository(real_block()))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("✅ 점검 모두 통과", r.stdout)
        self.assertIn(f"내는 줄 (카드 둘): bash ~/{mk.RUN_FOLDER}/s3_tool.sh start\n", r.stdout)
        self.assertNotIn("⛔", r.stdout)
        run = c.home / mk.RUN_FOLDER
        for name, text in mk.files().items():
            self.assertEqual((run / name).read_text(encoding="utf-8"), text, name)
        for name, want in mk.CODE.items():
            self.assertEqual(hashlib.sha256((run / "code" / name).read_bytes()).hexdigest(), want)
        self.assertEqual((len(c.calls("curl")), c.calls("sbatch") + c.calls("scancel")), (len(mk.CODE), []))
        for name in (str(c.home), "acct1234"):                                               # no name of the machine on the screen
            self.assertNotIn(name, r.stdout)
        self.assertNotIn("node", r.stdout.replace("노드", ""))
        self.assertEqual(json.loads((run / "plan.json").read_text()), json.loads(json.dumps(mk.plan())))
        said = c.tool("status").stdout
        for words in ("큐에 우리 잡 없음", "도는 것: 없음", "아직 없음", "다음: 마찰 0.5 · 항복 0.33 · 충전 1", "= 카드 하나면 "):
            self.assertIn(words, said)

    def test_the_second_variant_and_never_both(self):
        """The same lines to type.  Pasted over a folder in which runs of the other variant have begun it starts nothing."""
        c = self.ready()
        run = c.home / mk.RUN_FOLDER
        rn.write(run / "out/plan.sha256", rn.sha256(run / "plan.json") + "\n")
        r = c.paste(with_repository(mk.block(firm=True)))
        self.assertIn(mk.FIRM["words"], r.stdout)
        self.assertEqual(json.loads((run / "plan.json").read_text()), json.loads(json.dumps(mk.plan(firm=True))))
        r = c.tool("start")
        self.assertIn("다른 계획으로 낸 결과가 있다", r.stdout)
        self.assertEqual((r.returncode == 0, c.calls("sbatch")), (False, []))
        (run / "out/plan.sha256").unlink()
        r = c.tool("start")
        self.assertEqual((r.returncode, len(c.calls("sbatch"))), (0, 6), r.stdout)

    def test_paste_into_a_terminal(self):
        """As it is really done: the text goes into an interactive shell with line editing and history, through a terminal."""
        c = self.cluster()
        ours, theirs = pty.openpty()
        p = subprocess.Popen(["bash", "--norc", "--noprofile", "-i"], stdin=theirs, stdout=theirs, stderr=theirs, env=dict(c.env, TERM="xterm", PS1="$ ", PS2="> "), cwd=c.home, start_new_session=True)
        os.close(theirs)
        left, seen, t0 = (with_repository(real_block()) + "exit\n").encode(), b"", time.time()
        while time.time() - t0 < 120:
            can_read, can_write, _ = select.select([ours], [ours] if left else [], [], 1.0)
            if can_read:
                try:
                    seen += os.read(ours, 65536)
                except OSError:                                                          # the shell has gone
                    break
            if can_write:
                left = left[os.write(ours, left[:512]):]
        p.wait(30)
        os.close(ours)
        said = seen.decode("utf-8", "replace")
        self.assertIn("✅ 점검 모두 통과", said, said[-1500:])
        self.assertIsNone(re.search(r"^⛔", said, re.M))
        for name, text in mk.files().items():
            self.assertEqual((c.home / mk.RUN_FOLDER / name).read_text(encoding="utf-8"), text, name)
        self.assertEqual(c.calls("sbatch"), [])

    def test_damaged_paste_does_nothing(self):
        text = with_repository(real_block())
        at = text.index("def more_room")
        for damaged in (text[:at] + text[at + 1:], text.replace('"goal_pct": 11.5', '"goal_pct": 11.6', 1), text.replace("--dependency=afterany", "--dependency=afterok", 1)):
            self.assertNotEqual(damaged, text)
            c = Cluster(self.d / f"h{hashlib.md5(damaged.encode()).hexdigest()}", g2.SHIM)
            r = c.paste(damaged)
            self.assertIn("붙여넣기가 깨짐", r.stdout)
            self.assertEqual((c.calls("squeue"), c.calls("curl"), c.calls("sbatch")), ([], [], []))

    def test_code_from_the_tar_file_or_a_clear_word(self):
        c = self.cluster()
        r = c.paste(real_block())                                                            # the name of the repository was not filled in
        self.assertIn("코드가 없음", r.stdout)
        self.assertEqual(c.calls("curl"), [])
        (c.home / mk.CODE_TGZ).write_bytes(mk.code_tgz())
        self.assertIn("✅ 점검 모두 통과", c.tool("check").stdout)
        self.assertEqual(c.calls("curl"), [])
        f = c.home / mk.RUN_FOLDER / "code/scripts/additives.py"
        f.write_text(f.read_text() + "# changed\n")
        (c.home / mk.CODE_TGZ).unlink()
        self.assertIn("코드가 없음", c.tool("start").stdout)                                   # changed code is not run
        self.assertEqual(c.calls("sbatch"), [])

    def test_two_lines_beside_other_jobs(self):
        """Another calculation holds three cards and has three more waiting: told, not refused.  Two lines of three jobs, one after the other whatever becomes of the one before."""
        c = self.ready(FAKE_SQUEUE_MORE=g2.OTHERS, FAKE_SINFO="nodeA mix 0/80/0/80 gpu:rtx3090:4 gpu:rtx3090:4(IDX:0-3)")
        r = c.tool("start")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("다른 잡: 3 장 도는 중 · 3 장 몫 기다림 / 우리 잡: 0 장 도는 중 (한도 5 장", r.stdout)
        self.assertIn("지금 쓸 수 있는 RTX 3090 0 장", r.stdout)
        self.assertEqual(self.sent(c), [("1", None), ("1", "990001"), ("1", "990002"), ("2", None), ("2", "990004"), ("2", "990005")])
        self.assertEqual({q["name"] for q in c.jobs().values()}, {"se3_1", "se3_2"})
        self.assertEqual(c.calls("scancel"), [])
        r = c.tool("start")                                                                  # once more: they are all there already
        self.assertIn("이미 큐에 있음", r.stdout)
        self.assertEqual((r.returncode, len(c.calls("sbatch"))), (1, 6))
        c.tool("start 3")                                                                    # a third card later: only its line is new
        self.assertEqual(self.sent(c)[6:], [("3", None), ("3", "990007")])
        self.change(c, "COMPLETED", "990001", "990002", "990003")                             # one line is used up: the same words put it on again
        c.tool("start")
        self.assertEqual(self.sent(c)[8:], [("1", None), ("1", "990009"), ("1", "990010")])
        self.assertIn("아직 큐에 있음", c.tool("collect").stdout)
        self.assertEqual(c.calls("scancel"), [])                                             # it is not over: nothing is taken away
        self.change(c, "RUNNING", "990004")
        said = c.tool("status").stdout
        self.assertRegex(said, r"카드 줄 2 · job 990004 도는 중 \d+s / 한도 24:00:00\n  카드 줄 2 · 기다리는 잡 2 개 \(앞 잡 다음\)")
        job = (c.d / "spool_990001.sh").read_text()
        for line in ("#SBATCH --partition=rtx3090", "#SBATCH --qos=rtx3090-5", "#SBATCH -N 1", "#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --cpus-per-task=20", "#SBATCH --time=24:00:00", "#SBATCH --signal=B:TERM@600", "#SBATCH --no-requeue",
                     "#SBATCH --deadline=2027-01-02T00:00:00", "#SBATCH --output=logs/%x_%j.out"):
            self.assertIn(line + "\n", job)

    def test_one_or_three_cards(self):
        c = self.ready()
        c.tool("start 1")
        self.assertEqual(self.sent(c), [("1", None)] + [("1", str(990001 + i)) for i in range(4)])
        c = Cluster(self.d / "three", g2.SHIM)
        c.paste(with_repository(real_block()))
        c.tool("start 3")
        self.assertEqual([q for q, _ in self.sent(c)], ["1", "1", "2", "2", "3", "3"])
        for wrong in ("start 4", "start 0", "start retry"):
            self.assertEqual(c.tool(wrong).returncode, 2)

    def test_the_end_of_the_allocation(self):
        """Only as many jobs in a line as end before it even if each uses its whole time; none: nothing is submitted."""
        c = self.ready()
        end = 1798815600                                                                     # 2027-01-02 00:00 KST
        for hours, sent in ((73, 3), (71, 2), (49, 2), (25, 1)):
            d = Cluster(self.d / f"h{hours}", g2.SHIM, FAKE_NOW=str(end - 3600 * hours))
            d.paste(with_repository(real_block()))
            r = d.tool("start")
            self.assertEqual((r.returncode, len(d.jobs())), (0, 2 * sent), r.stdout)
            self.assertEqual("다 못 끝날 수 있다" in r.stdout, sent < 3)
        for hours in (23, -5):
            r = c.tool("start", FAKE_NOW=str(end - 3600 * hours))
            self.assertIn("배정 끝 (2027-01-02 00:00 KST) 을 넘음", r.stdout)
            self.assertEqual((r.returncode, c.jobs()), (1, {}))

    def test_what_keeps_a_job_back(self):
        c = self.ready()
        cases = {"판 다름": dict(FAKE_VERSIONS="3.11.9 1.26.4 1.7.3"), "판 다름 ": dict(FAKE_VERSIONS="3.10.20 2.0.0 1.7.3"), "squeue 실패": dict(FAKE_SQUEUE_FAILS="1"), "디스크 여유": dict(FAKE_FREE_KB=str((mk.DISK_GB - 1) * 1048576)),
                 "sbatch 실패": dict(FAKE_SBATCH_FAILS="1")}
        for word, env in cases.items():
            r = c.tool("start", **env)
            self.assertIn(word.strip(), r.stdout, r.stdout + r.stderr)
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("✅ 냄", r.stdout)
        self.assertEqual(c.jobs(), {})
        r = c.tool("start", FAKE_SBATCH_FAILS="2")                                             # the second line is refused: the first goes on, the rest is for the same words again
        self.assertEqual((r.returncode, len(c.jobs())), (1, 3))
        self.assertIn("이미 건 3 개는 그대로 간다", r.stdout)
        c.tool("start")
        self.assertEqual([q["name"] for q in c.jobs().values()], ["se3_1"] * 3 + ["se3_2"] * 3)

    def test_stop_touches_only_ours(self):
        c = self.ready(FAKE_SQUEUE_MORE=g2.OTHERS)
        self.assertIn("낸 기록이 없음", c.tool("stop").stdout)
        c.tool("start")
        f = c.d / "jobs.json"
        jobs, sleepers = json.loads(f.read_text()), [subprocess.Popen(["sleep", "60"]) for _ in range(2)]
        for n, q in zip(("990001", "990004"), sleepers):
            self.addCleanup(q.kill)
            jobs[n].update(state="RUNNING", pid=q.pid)
        f.write_text(json.dumps(jobs))
        with open(c.home / mk.RUN_FOLDER / "jobs.txt", "a") as fh:
            fh.write("777001 1 t -\n")                                                       # a number that is not ours, written by whatever mistake
        r = c.tool("stop 2")
        self.assertEqual([q.split()[-1] for q in c.calls("scancel")], ["990005", "990006", "990004"])          # first those that wait: they would start as soon as the running one ends
        self.assertIn("지움 (시작 전): job 990005 (줄 2)", r.stdout)
        c.tool("stop")
        self.assertEqual([q.split()[-1] for q in c.calls("scancel")][3:], ["990002", "990003", "990001", "990004"])
        self.assertEqual(sleepers[0].wait(10), -signal.SIGTERM)

    def test_nothing_left_to_start(self):
        """After the ending the start line only says so."""
        c = self.ready()
        out = c.home / mk.RUN_FOLDER / "out"
        with tarfile.open(made_up_return(self.d)) as tf:
            for m in tf:
                if m.name.startswith("out/"):
                    g = c.home / mk.RUN_FOLDER / m.name
                    g.parent.mkdir(parents=True, exist_ok=True)
                    g.write_bytes(tf.extractfile(m).read())
        (out / "plan.sha256").unlink(missing_ok=True)
        r = c.tool("start")
        self.assertIn("낼 것이 없음 — 끝: 값 있음 — 항복 0.36 GPa", r.stdout)
        self.assertEqual((r.returncode, c.calls("sbatch")), (1, []))
        # it ended while the next jobs of the line were still waiting for a card: they are taken away, the return is packed; a job that runs is waited for
        kept = self.d / "kept"
        (c.home / mk.RUN_FOLDER / "out").rename(kept)
        c.tool("start 1")
        kept.rename(c.home / mk.RUN_FOLDER / "out")
        self.change(c, "RUNNING", "990001")
        self.assertIn("아직 큐에 있음", c.tool("collect").stdout)
        self.assertEqual(c.calls("scancel"), [])
        self.change(c, "COMPLETED", "990001")
        r = c.tool("collect")
        self.assertEqual([q.split()[1:] for q in c.calls("scancel")], [["--state=PENDING", str(990002 + i)] for i in range(4)])
        self.assertIn(f"✅ 가져올 묶음 하나: ~/{mk.RUN_FOLDER}/stage3_return.tgz", r.stdout, r.stdout + r.stderr)
        self.assertIn("끝: 값 있음", r.stdout)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def with_engine():
    """The engine with the lid program of the runner around it, as one process of 'press' has it; everything is put back afterwards."""
    import suyoung_3d_engine_v2 as eng
    return eng, mock.patch.multiple(eng, LidSchedule=eng.LidSchedule, start=eng.start), mock.patch.object(eng.Engine, "frame", eng.Engine.frame), mock.patch.object(eng.RunFiles, "begin", eng.RunFiles.begin)


@unittest.skipUnless(HERE_TAICHI, "Taichi not installed")
class Schedule(Temp):
    """The lid program without a bed: the engine's own class with the numbers of the plan, driven by made-up pressures (pure Python)."""

    def setUp(self):
        super().setUp()
        self.eng, *patches = with_engine()
        for q in patches:
            q.start()
            self.addCleanup(q.stop)
        self.p, self.as_it_is = mk.plan(), self.eng.LidSchedule
        se = self.eng.material_se()
        self.cp, self.dt = self.eng.wave_speeds(se)[0], 0.2 / 120 / self.eng.wave_speeds(se)[0]                       # box units of the 10 um bed at 12 cells per um

    def lid(self, which="main", asked=None, **more):
        self.eng.LidSchedule = self.as_it_is                                                                 # a process of 'press' puts the rule around it once
        rn.hold_until_still(self.eng, self.p["still"], self.p["servo_mean_frames"], asked)
        q = self.p["lids"][which]
        solid = 1690 * math.pi / 6 / 1000
        return self.eng.LidSchedule(**dict(dict(target_gpa=0.30, v_wall=q["mach"] * self.cp, dt=self.dt, z_lid0=4 / 120 + solid / 0.30, z_floor=4 / 120, dx=1 / 120, solid_volume=solid, box_area=1.0, hold_steps=asked or self.p["hold_most"],
                                                max_unload_steps=1, detach_confirm_steps=1, detach_rest_steps=1, stop_after="hold", slow_at=q["slow_at"], slow_factor=q["slow_factor"], servo_kp=q["servo_kp"]), **more))

    def play(self, s, press, z=None, until=None):
        """Frame by frame: press(porosity in %, frame, lid speed) -> lid and floor pressure in GPa.  Returns the frames: phase, Mach, pressure, porosity."""
        z, out = s.p["z_lid0"] if z is None else z, []
        while s.status is None and (until is None or not until(s)):
            phase, (n, v) = s.phase, s.plan()
            for _ in range(n):
                z = s.move(z, v)
            lid, floor = press(100 * s.porosity(z), len(out), v)
            self.eng.LidSchedule.floor = floor
            s.update(z, lid, lid)
            out.append((phase, -v / self.cp, lid, 100 * s.porosity(z)))
        return out, z

    @staticmethod
    def bed(porosity, i, v):
        """A made-up bed: 30 MPa at 42 %, 300 at 11.5 %, and a share for the moving lid."""
        p = 0.30 * math.exp(-(porosity - 11.5) / 13.25) - 0.02 * v
        return p, p - 0.0005

    def servo(self, load, hold, fastest):
        """1 % short: Mach 1e-4, asked of the running mean over ten frames that begins with the last frame of the pressing; never faster than the slow speed of the pressing."""
        mean = load[-1][2]
        for _, mach, pressure, _ in hold:
            self.assertAlmostEqual(mach, min(fastest, max(-fastest, 0.01 * (0.30 - mean) / 0.30)), 12)
            mean += (pressure - mean) / 10

    def test_fast_to_30_slower_to_300_then_held(self):
        s = self.lid()
        f, _ = self.play(s, self.bed)
        load, hold = [q for q in f if q[0] == "load"], [q for q in f if q[0] == "hold"]
        first = next(i for i, q in enumerate(load) if q[2] >= 0.030)
        self.assertEqual({round(q[1], 12) for q in load[:first + 1]}, {0.01})
        self.assertEqual({round(q[1], 12) for q in load[first + 1:]}, {0.005})
        self.assertTrue(all(q[2] >= 0.30 for q in load[-3:]) and not all(q[2] >= 0.30 for q in load[-4:]))
        self.servo(load, hold, 0.005)
        r = s.report()
        self.assertTrue(r["still"]["met"] and r["ended"] == "hold")
        self.assertEqual((r["steps_hold"], len(hold) * 20, r["early"]), (r["steps_hold"], r["steps_hold"], 0))
        self.assertGreaterEqual(r["steps_hold"], 10000)
        self.assertAlmostEqual(r["slowed"]["porosity_pct"], load[first][3])
        self.assertLess(r["max_load_steps"], 400_000)

    def clatter(self, frames, answer):
        """A made-up bed that answers a change of the lid's speed at once, as a wave does: 'answer' x 1 % more pressure for the speed that belongs to 1 % (Mach 1e-4).  Returns the
        hold's pressures.  A solid block of SE would answer with 1.24; a pressed bed comes near 1 at 9 % porosity (trial.md 4)."""
        self.p["servo_mean_frames"] = frames
        s = self.lid()
        still = lambda porosity: 0.30 * math.exp(-(porosity - 11.5) / 40)
        f, _ = self.play(s, lambda q, i, v: (still(q) - (answer * 0.30 * v / self.cp / 0.01 if s.phase == "hold" else -0.01),) * 2)
        return s, [1e3 * q[2] for q in f if q[0] == "hold"]

    def test_a_lid_that_looks_at_one_frame_alone_clatters(self):
        """The engine's servo takes the pressure of the last frame.  With the firmness of the registration (1 % short: Mach 1e-4) that runs away as soon as the bed answers with more than
        it was asked for; seen in a pilot bed below 9 % porosity.  The same firmness, asked of the mean over about ten frames, does not."""
        s, p = self.clatter(1, 1.1)
        self.assertGreater(max(p) - min(p), 200)
        self.assertFalse(s.report()["still"]["met"])
        for answer in (0.7, 1.1, 1.24, 3.0):
            s, p = self.clatter(10, answer)
            self.assertTrue(s.report()["still"]["met"], answer)
            self.assertLess(max(abs(a - b) for a, b in zip(p[50:], p[51:])), 0.05, answer)

    def test_twice_as_firm_it_needs_twice_the_frames(self):
        """The second variant.  What may keep a wave going is the firmness divided by the frames of the mean: 2 / 20 has the same margin as 1 / 10, 2 / 10 half of it (hold_model.py)."""
        self.p = mk.plan(firm=True)
        self.assertEqual((self.p["servo_mean_frames"], self.p["lids"]["main"]["servo_kp"]), (20, 4.0))
        for answer in (0.7, 1.24, 3.0):
            s, p = self.clatter(20, answer)
            self.assertTrue(s.report()["still"]["met"], answer)
            self.assertLess(max(abs(a - b) for a, b in zip(p[100:], p[101:])), 0.05, answer)
        s, p = self.clatter(1, 0.7)                                                                          # the last frame alone: now even a bed runs away that was quiet before
        self.assertFalse(s.report()["still"]["met"])
        sys.path.insert(0, str(mk.FOLDER))
        self.addCleanup(sys.path.remove, str(mk.FOLDER))
        import hold_model
        damped = hold_model.left_by_the_damping()
        self.assertAlmostEqual(damped, 0.948, 3)
        for trip in (11, 35, 47, 70, 94):                                                                    # a solid block of SE: the hardest bed
            one, two, less = (hold_model.growth(1.24 * firm, frames, 0.9 * damped, trip) for firm, frames in ((1, 10), (2, 20), (2, 10)))
            self.assertLess(one, 1.0)                                                                        # quiet, if a wave loses a tenth on its way down and up besides the damping of the hold
            self.assertLess(two, 1.0)
            self.assertAlmostEqual(one, two, 3)
            self.assertGreater(less, 1.0)
            self.assertGreater(hold_model.growth(1.24, 10, damped, trip), 1.0)                               # with that damping alone it is not: said in trial.md

    def test_the_servo_is_as_firm_as_registered(self):
        """A pressure that stays 1 % short: Mach 1e-4, whatever the number of frames; and the mean stands in the state."""
        for frames in (1, 10):
            self.p["servo_mean_frames"] = frames
            s = self.lid()
            f, z = self.play(s, lambda q, i, v: (0.297, 0.297) if s.phase == "hold" else self.bed(q, i, v), until=lambda s: s.s["hold"] == 4000)
            self.assertAlmostEqual(-s.plan()[1] / self.cp, 1e-4, 9)
            t = self.lid()
            t.restore(json.loads(json.dumps(s.dump())))
            self.assertEqual(t.plan(), s.plan())

    def test_half_speed_after_30_and_the_same_hold(self):
        f, _ = self.play(self.lid("half"), self.bed)
        load, hold = [q for q in f if q[0] == "load"], [q for q in f if q[0] == "hold"]
        first = next(i for i, q in enumerate(load) if q[2] >= 0.030)
        self.assertEqual(({round(q[1], 12) for q in load[:first + 1]}, {round(q[1], 12) for q in load[first + 1:]}), ({0.01}, {0.0025}))
        self.servo(load, hold, 0.0025)

    def test_the_old_rule_of_five_points(self):
        """The engine does not slow the lid before the porosity has fallen by 5 points.  A knock of 30 MPa in the loose bed is counted, the lid stays fast; later one slows it."""
        s = self.lid()
        f, _ = self.play(s, lambda q, i, v: (0.031, 0.0) if i in (3, 4) else self.bed(q, i, v))
        self.assertEqual((s.report()["early"], {round(q[1], 12) for q in f[:300]}), (2, {0.01}))
        self.assertLess(s.report()["slowed"]["porosity_pct"], 50)

    def test_a_lid_that_never_rests_is_no_reading(self):
        s = self.lid()
        f, _ = self.play(s, lambda q, i, v: (0.30, 0.29) if s.phase == "hold" else self.bed(q, i, v))
        self.assertEqual((s.status, s.report()["steps_hold"], s.report()["still"]["met"]), ("OK", 200000, False))

    def test_cut_in_the_hold_and_gone_on(self):
        """What the rule looks at is in the state: the same frames, the same end."""
        whole, _ = self.play(self.lid(), self.bed)
        s = self.lid()
        a, z = self.play(s, self.bed, until=lambda s: s.s["hold"] == 7000)
        t = self.lid()
        t.restore(json.loads(json.dumps(s.dump())))
        b, _ = self.play(t, self.bed, z)
        self.assertEqual(a + b, whole)

    def test_as_long_again(self):
        """The check of the hold: from the end of the hold of another run, exactly as many steps once more."""
        s = self.lid()
        _, z = self.play(s, self.bed)
        steps = s.report()["steps_hold"]
        t = self.lid(asked=2 * steps)
        t.restore(json.loads(json.dumps(s.dump())))
        f, _ = self.play(t, self.bed, z)
        self.assertEqual((len(f) * 20, t.report()["steps_hold"], t.report()["asked_hold_steps"], {q[0] for q in f}), (steps, 2 * steps, 2 * steps, {"hold"}))

    def test_what_the_real_plan_gives_the_engine(self):
        """Every run the walk can ask for, handed to the engine and stopped there: the numbers of the registration, at 8, 12 and 16 cells alike."""
        eng, seen, p = self.eng, {}, json.loads(json.dumps(self.p))
        run = self.d / "run"
        (run / "out/runs").mkdir(parents=True)
        (run / "code").mkdir()
        (run / "code/scripts").symlink_to(HERE)
        (run / "plan.json").write_text(json.dumps(p))

        class Enough(Exception):
            pass

        def made(bodies, **k):
            return types.SimpleNamespace(info={}, bodies=bodies, made=k)
        answers = {}
        with mock.patch.multiple(rn, RUN=run, OUT=run / "out", BEDS=run / "out/beds", CODE=run / "code"), mock.patch.object(eng, "bed_from_bodies", made), mock.patch.dict(os.environ, p["env"]), \
                mock.patch.object(rn, "arithmetic", lambda eng: None), mock.patch.object(rn, "grains", lambda n, side, seed, solid: (np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 28.9]]), 29.5)), mock.patch.object(rn, "pack_sha256", lambda c: "same"), mock.patch.object(rn, "receipt_of", lambda name: None):
            for k in p["packs"].values():
                k["sha256"] = "same"
            (run / "plan.json").write_text(json.dumps(p))
            while True:
                w = rn.walk(p, answers)
                if not w["runs"]:
                    break
                for spec in w["runs"]:
                    answers[spec["run"]] = dict(porosity_pct=made_up_answer(spec))
                    if spec["lid"] == "longer":
                        continue
                    rn.note(dict(rn.ledger(spec["run"]), spec=spec, attempts=[{}]))
                    with mock.patch.object(eng, "start") as start, mock.patch.object(eng, "run_bed", mock.Mock(side_effect=Enough)) as press:
                        with self.assertRaises(Enough):
                            rn.press(spec["run"])
                    seen[spec["run"]] = (spec, start.call_args, press.call_args)
        self.assertEqual(len(seen), 17)
        for name, (spec, start, press) in seen.items():
            bed, k, side = press[0][0], press[1], p["packs"][spec["pack"]]["side_um"]
            self.assertEqual((k["target_gpa"], k["platen_mach"], k["slow_at"], k["damp_hold"], k["stop_after"], k["state_every_steps"], k["resume"]), (0.30, 0.01, 0.10, 0.05, "hold", 10000, None))
            self.assertEqual((k["slow_factor"], k["servo_kp"]), (0.25, 4.0) if name == "q_slow" else (0.5, 2.0))
            self.assertEqual({q: k["engine_options"][q] for q in ("contact_rule", "touch_rule", "wall_touch_rule", "transfer")}, dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double"))
            self.assertEqual((bed.made["friction"], bed.made["cells_per_um"], bed.made["box_um"], bed.made["lid_um"]), ([[spec["mu"]]], spec["cells"], (side, side, 31), 28.9 + 0.5 + 0.5 / spec["cells"]))
            m = bed.made["materials"][0]
            self.assertEqual((m.e_gpa, m.nu, m.sigma_y_gpa, len(bed.made["materials"])), (22.06, 0.36, spec["sy"], 1))
            clk = eng.clock(types.SimpleNamespace(materials=(m,), body_material=np.zeros(1, int), lx_um=side, info=bed.info, cells_per_se=lambda: spec["cells"]), platen_mach=k["platen_mach"], hold_steps=k["hold_steps"])
            self.assertEqual(clk["hold_steps_eff"], 200000, name)                                               # whatever the grid
            self.assertAlmostEqual(clk["v_wall"] / clk["cfl_se"]["c_p"], 0.01, 12)                              # the old program's upper limit of the speed is not in the way
            self.assertEqual(start[0], ("cuda", None, p["beds"][f"{spec['pack']}@{spec['cells']}"]["pool_gb"]))
        self.assertEqual({q[0]["cells"] for q in seen.values()}, {8, 12, 16})


@unittest.skipUnless(HERE_TAICHI, "Taichi not installed")
class Press(Temp):
    """A tiny bed with the real engine, through 'press' as a lane calls it (one processor thread: numbers repeat bit for bit)."""

    def setUp(self):
        super().setUp()
        self.p = mk.plan("value")
        self.spec = dict(run="r", pack="p1", cells=4, mu=0.5, sy=0.60, lid="main")                              # a hard one: its lid soon stands still

    def folder(self, name, **rec):
        run = self.d / name
        if not run.exists():
            (run / "out/runs").mkdir(parents=True)
            (run / "code").mkdir()
            (run / "code/scripts").symlink_to(HERE)
            shutil.copy(mk.RUNNER, run / "s3_run.py")
            (run / "plan.json").write_text(json.dumps(self.p))
        return run

    def note(self, run, spec):
        with mock.patch.multiple(rn, OUT=run / "out"):
            rec = rn.ledger(spec["run"])
            rn.note(dict(rec, spec=spec, status="RUNNING", attempts=rec["attempts"] + [{}]))

    def press(self, run, spec, cut_after=None):
        self.note(run, spec)
        env = dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=str(Path(tempfile.gettempdir()) / "stage3_test_cache"))
        q = subprocess.Popen([sys.executable, "-B", "s3_run.py", "press", spec["run"]], cwd=run, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if cut_after is not None:
            t0 = time.time()
            while q.poll() is None and sum(f.read_bytes().count(b"\n") for f in (run / "out/beds").glob("*.jsonl")) < cut_after:
                self.assertLess(time.time() - t0, 300)
                time.sleep(0.02)
            q.terminate()
        return q.communicate(timeout=900)[0], q.returncode

    def test_pressed_cut_read_and_held_twice_as_long(self):
        one, two = self.folder("one"), self.folder("two")
        said, code = self.press(one, self.spec)
        self.assertEqual(code, 0, said[-1500:])
        got = json.loads((one / "out/readings/r.json").read_text())
        rec = json.loads((one / "out/beds/r.json").read_text())
        with mock.patch.multiple(rn, BEDS=one / "out/beds"):
            frames = rn.frames_of("r")
        load, hold = [q for q in frames if q["phase"] == "load"], [q for q in frames if q["phase"] == "hold"]
        # the reading: the engine says the same of the whole bed; inside, once more from the state by hand
        self.assertAlmostEqual(got["whole_pct"], got["engine_porosity_pct"], 5)
        self.assertAlmostEqual(got["height_um"], frames[-1]["lid_height_um"], 9)
        with np.load(one / "out/beds" / got["state"]["file"]) as st:
            z = (st["x"][:, 2] * 8 - 4) / 4                                                                   # 8 cells across the box, floor at 4 cells
            self.assertAlmostEqual(100 * (1 - 8 * math.pi / 6 * np.mean((z >= 0.3) & (z < got["height_um"] - 0.3)) / (4 * (got["height_um"] - 0.6))), got["inner_pct"], 6)
        self.assertEqual((rec["parts"][0]["settings"]["transfer"], rec["parts"][0]["fast_math"], got["transfer"], got["fast_math"]), ("double", False, "double", False))
        # the lid: slower right after the first frame with 30 MPa (after the 5 points), the hold ended by the rule
        first = next(i for i, q in enumerate(load) if q["p_lid_gpa"] >= 0.030 and 100 * q["porosity"] <= got["start_porosity_pct"] - 5)
        self.assertEqual({round(q["lid_v"] / load[0]["lid_v"], 9) for q in load[:first + 1]}, {1.0})
        self.assertEqual({round(q["lid_v"] / load[0]["lid_v"], 9) for q in load[first + 1:]}, {0.5})
        rows = [[0, None, None, 100 * load[-1]["porosity"]]] + [[20 * (i + 1), 1e3 * q["p_lid_gpa"], 1e3 * q["p_floor_gpa"], 100 * q["porosity"]] for i, q in enumerate(hold)]
        self.assertEqual(rn.stands_still(rows, self.p["still"]), got["still"])
        self.assertTrue(got["still"]["met"])
        # cut while pressing and while holding: every number the same
        n = len(load)
        for cut in (n // 2, n + 3):
            said, code = self.press(two, self.spec, cut)
            self.assertIn(code, (143, 0), said[-1500:])
        said, code = self.press(two, self.spec)
        self.assertEqual(code, 0, said[-1500:])
        with mock.patch.multiple(rn, BEDS=two / "out/beds"):
            again = rn.frames_of("r")
        parts = json.loads((two / "out/beds/r.json").read_text())["parts"]
        self.assertGreaterEqual(len(parts), 2, [q["status"] for q in parts])
        ends = {q["used_to_step"] for q in parts[:-1]}
        of_a_step = ("nodes_one", "nodes_two", "nodes_three_or_more", "weak_normals", "pairs_without_surface_points", "list_use")          # counts of the last step alone; they are not in the state
        self.assertEqual(len(again), len(frames))
        for a, b in zip(again, frames):
            self.assertEqual({k: v for k, v in a.items() if not (a["steps"] in ends and k in of_a_step)}, {k: v for k, v in b.items() if not (a["steps"] in ends and k in of_a_step)})
        other = json.loads((two / "out/readings/r.json").read_text())
        same = lambda q: {k: v for k, v in q.items() if k not in ("read", "state")}
        self.assertEqual(same(other), same(got))
        # as long again, from the end of that hold
        longer = dict(self.spec, run="q", lid="longer", of="r")
        said, code = self.press(one, longer)
        self.assertEqual(code, 0, said[-1500:])
        q = json.loads((one / "out/readings/q.json").read_text())
        self.assertEqual((q["steps_hold"], q["steps_load"]), (2 * got["steps_hold"], got["steps_load"]))
        with mock.patch.multiple(rn, BEDS=one / "out/beds"):
            both = rn.frames_of("q")
        self.assertEqual(both[:len(frames)], frames)
        self.assertEqual(len(both), len(frames) + len(hold))
        said, code = self.press(one, longer)                                                                 # asked once more: nothing is computed, only read
        self.assertEqual((code, len(json.loads((one / "out/beds/q.json").read_text())["parts"])), (0, 2), said[-800:])

    def test_lost_surface_points_with_the_real_engine(self):
        """Three of two grains' surface points put where their grain is out of reach.  The bare engine stops; the runner counts them and goes on."""
        code = """
import sys, json
sys.path.insert(0, %r)
import numpy as np, suyoung_3d_engine_v2 as eng, suyoung_3d_stage3_run as rn
eng.start('cpu', threads=1)
out = []
for guard in (False, True):
    bed = eng.bed_from_bodies([eng.Sphere((1.0, 1.0, 0.6), 0.5, 0), eng.Sphere((1.0, 1.0, 1.7), 0.5, 0)], materials=(eng.material_se(),), friction=[[0.5]], box_um=(2.0, 2.0, 4), cells_per_um=4, lid_um=2.4)
    sim = eng.Engine(bed, contact_rule='simultaneous', touch_rule='local_gap', wall_touch_rule='local_gap', n_colours=(2,), list_fraction=2.0, transfer='double')
    m = sim.mx.to_numpy()
    m[:3, 2] += 0.8
    sim.mx.from_numpy(m)
    if guard:
        rn.count_lost(eng, 0.05)
    sim.run(20, 0.0, lambda z, v: z, [])
    try:
        out.append(sim.frame()['surface_points_lost'])
    except eng.EngineStop as stop:
        out.append(str(stop).split(':')[0])
print(json.dumps(out))
""" % str(HERE)
        r = subprocess.run([sys.executable, "-B", "-c", code], env=dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=str(Path(tempfile.gettempdir()) / "stage3_test_cache")), capture_output=True, text=True, timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        self.assertEqual(json.loads(r.stdout.splitlines()[-1]), ["SURFACE_POINTS_LOST", 3])

    def test_the_engine_is_left_as_it_is(self):
        """The same bed through the engine alone, with a hold of the same length.  With a servo that looks at the last frame alone, as the engine's does, every number of every frame is the
        same.  With the running mean of the plan it is every number of the pressing, and of the first frame of the hold, whose speed the last frame of the pressing has set."""
        two = self.folder("two")
        self.assertEqual((self.p["servo_mean_frames"], self.press(two, self.spec)[1]), (10, 0))
        self.p["servo_mean_frames"] = 1
        one = self.folder("one")
        self.assertEqual(self.press(one, self.spec)[1], 0)
        got = json.loads((one / "out/readings/r.json").read_text())
        plain = """
import sys, json, math
sys.path[:0] = ['.', 'code/scripts']
import s3_run as g, suyoung_3d_engine_v2 as eng
p, spec = g.plan(), g.ledger('r')['spec']
eng.start('cpu', threads=1)
lid = p['lids']['main']
r = eng.run_bed(g.make_bed(eng, p, spec), 'plain', name='r', target_gpa=0.30, platen_mach=lid['mach'], slow_at=lid['slow_at'], slow_factor=lid['slow_factor'], servo_kp=lid['servo_kp'], stop_after='hold', hold_steps=%d, damp_hold=0.05,
                engine_options=dict(p['engine'], n_colours=(8,), list_fraction=2.0))
print(r['status'])
""" % (got["steps_hold"] * 6 // 4)
        r = subprocess.run([sys.executable, "-B", "-c", plain], cwd=one, env=dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=str(Path(tempfile.gettempdir()) / "stage3_test_cache")), capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        rows = lambda f: [json.loads(q) for q in f.read_text().splitlines()]
        alone, mean = rows(one / "plain/r.part1.frames.jsonl"), rows(two / "out/beds/r.part1.frames.jsonl")
        self.assertEqual(alone, rows(one / "out/beds/r.part1.frames.jsonl"))
        n = sum(q["phase"] == "load" for q in alone) + 1
        self.assertGreater(n, 50)
        self.assertEqual(mean[:n], alone[:n])
        self.assertNotEqual(mean[n], alone[n])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

BREAKS = '''
"""Only in the trial: the run named in FAKE_BREAK (RUN:TIMES) breaks down in the middle, so many times."""
import json, os, sys, threading, time
def spoil():
    while not hasattr(sys.modules.get("suyoung_3d_engine_v2"), "run_bed"):
        time.sleep(0.002)
    m = sys.modules["suyoung_3d_engine_v2"]
    frame0 = m.Engine.frame
    def frame(self):
        if self.steps > 600:
            raise m.EngineStop("SURFACE_POINTS_LOST: made up")
        return frame0(self)
    m.Engine.frame = frame
argv = getattr(sys, "orig_argv", [])
if os.environ.get("FAKE_BREAK") and "press" in argv:
    run, times = os.environ["FAKE_BREAK"].split(":")
    if argv[-1] == run and json.load(open(f"out/runs/{run}.json"))["failed"] < int(times):
        threading.Thread(target=spoil, daemon=True).start()
'''


@unittest.skipUnless(SLOW and g2.WITH_TAICHI, "slow part (--slow), needs Taichi")
class EndToEnd(Temp):
    """The whole way with tiny beds.  The numbers mean nothing; that the way holds together, and that what was cut comes to the same numbers, is what is tested."""

    def setUp(self):
        super().setUp()
        if KEEP:
            self.d = Path(KEEP) / self._testMethodName
            shutil.rmtree(self.d, ignore_errors=True)
            self.d.mkdir(parents=True)
        r = subprocess.run([g2.SERVER_PYTHON, "-c", "import importlib.metadata as m, sys; print('%d.%d' % sys.version_info[:2], m.version('numpy'), m.version('taichi'))"], capture_output=True, text=True)
        patch = mock.patch.object(mk, "VERSIONS", r.stdout.split())
        patch.start()
        self.addCleanup(patch.stop)
        self.c = Cluster(self.d / "home", f'#{chr(33)}/bin/bash\nexec "{g2.SERVER_PYTHON}" "$@"\n', FAKE_SLURM_RUNS="1", FAKE_SEATS="4", FAKE_SQUEUE_MORE=g2.OTHERS)
        (self.d / "made_up").mkdir()
        (self.d / "made_up/sitecustomize.py").write_text(BREAKS)
        self.c.env["PYTHONPATH"] = str(self.d / "made_up")
        self.addCleanup(self.stop_all)
        self.said, self.run_ = [], self.c.home / mk.RUN_FOLDER

    def stop_all(self):
        for q in self.c.jobs().values():
            if q["state"] in ("RUNNING", "PENDING") and q.get("pid"):
                try:
                    os.killpg(q["pid"], signal.SIGKILL)
                except ProcessLookupError:
                    pass
        f = self.c.d / "jobs.json"
        if f.exists():
            f.write_text(json.dumps({k: dict(v, state="CANCELLED" if v["state"] == "PENDING" else v["state"]) for k, v in json.loads(f.read_text()).items()}))

    def say(self, what, r):
        self.said.append(f"$ {what}\n{r.stdout}{r.stderr}")
        self.assertNotRegex(r.stdout, "걸음마다 -|약 -|nan|Traceback")                                       # no speed below zero, no time that runs backwards
        return r

    def item(self, run):
        return json.loads((self.run_ / f"out/runs/{run}.json").read_text())

    def finish(self, kind, ending, *words):
        r = self.say("collect", self.c.tool("collect"))
        self.assertEqual(r.returncode, 0, "\n".join(self.said))
        r = self.say("judge", subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_stage3_judge.py"), str(self.run_ / "stage3_return.tgz"), "--tiny", kind], capture_output=True, text=True))
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")
        back = jd.Return(self.run_ / "stage3_return.tgz", kind)
        text = jd.report(back)
        self.assertEqual(back.walk["ending"], ending, text)
        for q in words:
            self.assertIn(q, text)
        with self.assertRaises(jd.Refused):                                                                  # never taken for a return of the cluster
            jd.Return(self.run_ / "stage3_return.tgz")
        return back

    def paste(self, kind):
        r = self.say(f"(block pasted · {kind})", self.c.paste(with_repository(mk.block(kind))))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        self.assertEqual(self.c.jobs(), {})

    def test_value(self):
        """Two cards beside another calculation.  Jobs of 100 seconds: cut again and again, the next one in the line goes on.  One run breaks down once; one node goes down.  Ends with a value."""
        self.paste("value")
        r = self.say("start    (jobs of 100 s, SIGTERM 15 s before; mu05_y33_p2 made to break down once)", self.c.tool("start", FAKE_LIMIT_S="100", FAKE_LEAD_S="15", FAKE_BREAK="mu05_y33_p2:1"))
        self.assertIn("✅ 냄", r.stdout, r.stdout + r.stderr)
        # a node goes down: every process of one job is gone in the middle of a run that has a state on the way
        t0, killed = time.time(), None
        while killed is None:
            self.assertLess(time.time() - t0, 400)
            time.sleep(0.1)
            for f in (self.run_ / "out/runs").glob("*.json") if (self.run_ / "out/runs").exists() else []:
                rec = json.loads(f.read_text())
                beds = json.loads((self.run_ / f"out/beds/{rec['engine_name']}.json").read_text()) if (self.run_ / f"out/beds/{rec['engine_name']}.json").exists() else {}
                q = self.c.jobs().get(rec["attempts"][-1]["job"] if rec["attempts"] else "", {})
                if rec["status"] == "RUNNING" and beds.get("status") == "RUNNING" and beds.get("go_on_from") and "state_step" in beds["go_on_from"] and q.get("state") == "RUNNING" and rec["run"] != "mu05_y33_p2":
                    killed = (rec["run"], q["id"])
                    os.killpg(q["pid"], signal.SIGKILL)
                    break
        self.said.append(f"(the node of job {killed[1]} went down while it pressed {killed[0]})\n")
        for i in range(30):
            if i % 3 == 0:
                self.say("status", self.c.tool("status"))
            t0 = time.time()
            while any(q["state"] in ("PENDING", "RUNNING") for q in self.c.jobs().values()) and time.time() - t0 < 45:
                time.sleep(0.5)
            if not any(q["state"] in ("PENDING", "RUNNING") for q in self.c.jobs().values()):
                r = self.say("start", self.c.tool("start", FAKE_LIMIT_S="100", FAKE_LEAD_S="15"))                 # the lines are used up: the same words again
                if "낼 것이 없음" in r.stdout:
                    break
        self.assertIn("낼 것이 없음", r.stdout, "\n".join(self.said))
        self.say("status", self.c.tool("status"))
        self.assertLessEqual(max(q.get("beside", 0) for q in self.c.jobs().values()), 1)                          # never more than two of ours at a time
        self.assertEqual(self.c.calls("scancel"), [])
        back = self.finish("value", "VALUE", "이 기계에서 만든 아주 작은 시험이다", "스스로 멈춘 런: mu05_y33_p2 (1 번")
        rec = self.item("mu05_y33_p2")
        self.assertEqual((rec["status"], rec["failed"], [q["exit_code"] for q in rec["attempts"]].count(5), rec["engine_name"]), ("DONE", 1, 1, "mu05_y33_p2_2"))
        ends = {d.name: json.loads((d / "end.json").read_text())["status"] if (d / "end.json").exists() else "LOST" for d in (self.run_ / "out/claims").iterdir()}
        self.assertIn("LOST", ends.values())
        self.assertGreaterEqual(sum(v == "CUT" for v in ends.values()), 2, ends)
        done = [q.rsplit(".", 1)[0] for q, v in ends.items() if v == "DONE"]
        self.assertEqual((len(done), sorted(set(done))), (len(set(done)), sorted(back.read)))                      # every run done exactly once
        # what was cut or lost has the numbers of the same run in one go
        ref, compared = self.d / "in_one_go", []
        shutil.copytree(self.run_, ref, ignore=shutil.ignore_patterns("out", "logs", "ticache", "*.tgz"))
        for run in sorted({q.rsplit(".", 1)[0] for q, v in ends.items() if v in ("CUT", "LOST")} | {killed[0]})[:4]:
            if self.item(run)["spec"]["lid"] == "longer":
                continue
            with mock.patch.object(rn, "OUT", ref / "out"):
                rn.note(dict(rn.ledger(run), spec=self.item(run)["spec"], attempts=[{}], room=dict(list_fraction=2.0)))
            q = subprocess.run([g2.SERVER_PYTHON, "-B", "s3_run.py", "press", run], cwd=ref, env=dict(self.c.env, TI_FAST_MATH="0", TI_SKIP_VERSION_CHECK="ON", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache")), capture_output=True, text=True, timeout=900)
            self.assertEqual(q.returncode, 0, q.stdout[-800:] + q.stderr[-800:])
            one, two = json.loads((ref / f"out/readings/{run}.json").read_text()), json.loads((self.run_ / f"out/readings/{run}.json").read_text())
            same = lambda q: {k: v for k, v in q.items() if k not in ("read", "state", "engine_name")}
            self.assertEqual(same(one), same(two), run)
            with mock.patch.multiple(rn, BEDS=ref / "out/beds"):
                a = rn.curve_text(rn.frames_of(run))
            self.assertEqual(a, (self.run_ / f"out/curves/{self.item(run)['engine_name']}.csv").read_text(), run)
            parts = len(json.loads((self.run_ / f"out/beds/{self.item(run)['engine_name']}.json").read_text())["parts"])
            compared.append(f"{run}: {a.count(chr(10)) - 1} frames, {parts} parts here and 1 in one go: every number of the curve and of the reading the same")
        self.assertTrue(compared)
        self.said.append("\n".join(compared))
        self.assertTrue(any("list_fraction" in self.item(q)["room"] for q in back.read), "the lists were never too short")
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")

    def through(self, kind, **env):
        self.paste(kind)
        self.say("start", self.c.tool("start", **env))
        self.c.wait(1500)
        self.say("status", self.c.tool("status"))

    def test_leaves(self):
        """The goal lies beyond the grid: no value."""
        self.through("leaves")
        back = self.finish("leaves", "NOT_REACHED", "창에 못 닿음")
        self.assertFalse([q for q in back.read if q.startswith(("confirm", "q_"))])

    def test_fails(self):
        """A run that breaks down twice: held back, nothing else is begun."""
        self.through("value", FAKE_BREAK="mu05_y33_p2:2")
        self.finish("value", "HOLD", "기술 실패가 다시 해도 남음: 마찰 0.5 · 항복 0.33 · 충전 2")
        self.assertEqual([q["exit_code"] for q in self.item("mu05_y33_p2")["attempts"]], [4, 5, 5])               # 4: its lists were too short on purpose, it got more and went on


def main():
    global KEEP
    argv = [a for a in sys.argv if a not in ("--selftest", "--slow")]
    if "--keep" in argv:
        at = argv.index("--keep")
        KEEP = str(Path(argv[at + 1]).resolve())
        del argv[at:at + 2]
    if SELFTEST and len(argv) == 1:
        argv += ["Plan", "Walk", "StandStill", "Reading", "LostPoints", "Speed", "Judge", "Blocks"]
    unittest.main(argv=argv, verbosity=1)


if __name__ == "__main__":
    main()
