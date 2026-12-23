#!/usr/bin/env python3
"""Tests of stage 3 of the Suyoung 3D engine (the yield value of SE from pressed pure-SE beds): the walk, the stop rule, the reading, the lanes, the block, the judge.
DEVELOPMENT_DATA_ONLY, physics_result false.  No cluster, no GPU, no registered run.

  Plan        the numbers of the plan are those of the registration text; the packings have their fingerprints; what a bed needs of the card fits
  Walk        what has been read so far -> which runs may start, or how it ends: made-up answers of every kind
  StandStill  when the lid stands still: made-up holds
  Reading     beds whose porosity is known without the program
  Lanes       jobs that work in one folder, with a stand-in for the engine: no run twice, cut and gone on, a dead job, one taken for dead, failures, more room, what is packed
  Judge       made-up returns of the real plan: the endings, every line missed, foreign and incomplete returns refused

  python scripts/test_suyoung_3d_stage3.py                 all but the slow part (parts with Taichi only where it is installed)
  python scripts/test_suyoung_3d_stage3.py --selftest      the quick part alone (NumPy only)
"""
from __future__ import annotations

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
import tempfile
import time
import unittest
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
SELFTEST = "--selftest" in sys.argv

import make_suyoung_3d_stage3_block as mk  # noqa: E402
import suyoung_3d_stage3_judge as jd  # noqa: E402
import suyoung_3d_stage3_run as rn  # noqa: E402

GRID = [0.22, 0.27, 0.33, 0.40, 0.49, 0.60, 0.73]


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="stage3_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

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
        for name in ("p1", "small") if SELFTEST else ("p1", "p2", "p3", "small"):                              # the two larger ones take minutes: checked by every run before its first step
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

def curve(sy, middle=0.36, step=8.0):
    """Made-up answer of a bed: 11.5 % at the yield 'middle', 8 points of porosity per step of the grid (memo of 11-12)."""
    return 11.5 + step * math.log(sy / middle) / math.log(1.22)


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
    k, lid = p["packs"][spec["pack"]], p["lids"]["main" if spec["lid"] == "longer" else spec["lid"]]
    area, solid = k["side_um"] ** 2, k["n"] * math.pi / 6
    whole = inner_pct + 1.5
    end, start = solid / area / (1 - whole / 100), solid / area / p["start_solid"]
    rows, speed, slow = [], -0.0594, None
    frame = lambda phase, h, lid_gpa, v: dict(steps=20 * (len(rows) + 1), phase=phase, lid_height_um=h, p_lid_gpa=lid_gpa, p_floor_gpa=lid_gpa - 0.0005, porosity=1 - solid / area / h, solid_fraction=solid / area / h * 0.99, lid_v=v,
                                              p_inside_gpa=lid_gpa, e_kinetic=1e-9, unsolved=0, surface_points_lost=0, recolourings=len(rows) // 5)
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
    report = dict(ended="hold", reached_target=True, steps_load=1200, steps_hold=hold, still=still, slowed=slow, early=0, start_porosity_pct=100 * (1 - p["start_solid"]), still_rule=p["still"], asked_hold_steps=None if base_hold is None else 2 * base_hold)
    return rows, report, profile


def made_up_settings(p, spec, hold_steps=None):
    lid = p["lids"]["main" if spec["lid"] == "longer" else spec["lid"]]
    return dict(contact="simultaneous", touch="local_gap", wall_touch="local_gap", transfer="double", friction=[[spec["mu"]]], code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"]["scripts/suyoung_3d_am_benchmark.py"],
                target_gpa=p["target_gpa"], platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], hold_steps=hold_steps or p["hold_most"] * 6 // spec["cells"],
                material_0_SE_e_gpa=22.06, material_0_SE_nu=0.36, material_0_SE_sigma_y_gpa=spec["sy"], material_0_SE_rho=1.0)


def made_up_receipt(p, spec, name, parts):
    k = p["packs"][spec["pack"]]
    return dict(name=name, bed=dict(pack=spec["pack"], pack_sha256=k["sha256"], seed=k["seed"], n_se=k["n"], n_am=0, cells_per_d_se=spec["cells"], place="random"), bed_sha256="b" * 64, points=1000,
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
    parts, n = before["parts"], len(before["parts"]) + 1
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
        ((folder or self.here) / "answers.json").write_text(json.dumps(dict(dict(middle=0.36, zero=0.43, seconds=0.05, runs={}, breaks={}, crowded={}, restless=None), **k)))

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
        with mock.patch.object(jd.mk, "plan", lambda tiny=None: json.loads((folder / "plan.json").read_text())):
            return jd.Return(folder / "back.tgz", look=look)

    ALL = {f"mu05_y{y}_{k}" for y in (33, 40) for k in ("p1", "p2", "p3")} | {f"confirm_{k}" for k in ("p1", "p2", "p3")} | {"mu00_y40_p1", "mu00_y49_p1", "q_cells12", "q_cells16", "q_side10", "q_side20", "q_height20", "q_slow", "q_hold2"}

    def test_one_lane_does_everything(self):
        self.assertEqual(self.call("over")[0], 1)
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
                said = q.communicate(timeout=1.7)[0]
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
        self.assertIn("스스로 멈춘 런: confirm_p1 (1 번) · mu05_y33_p2 (1 번)", said)
        r = self.judged()
        self.assertEqual(r.walk["ending"], "VALUE")
        self.assertIn("스스로 멈춘 런: confirm_p1 (1 번:", jd.report(r))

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
        self.assertEqual(self.call("over")[0], 1)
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
        for words in ("도는 것\n  걷기 · 마찰 0.5 · 항복 0.33 · 충전 1 — 누르는 중 · 800 걸음 · 높이 ", "이 런은 약 ", "읽은 것 — 안쪽 기공 % (충전 1 · 2 · 3) · 찾는 값 11.5: 아직 없음", "지금까지의 뜻: 아직 없음",
                      "다음: 걷기 · 마찰 0.5 · 항복 0.33 · 충전 2 / 걷기 · 마찰 0.5 · 항복 0.33 · 충전 3 / 걷기 · 마찰 0 · 항복 0.4 · 충전 1", "남은 시간 [추정 · 등록 침대에서 잰 빠르기로"):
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
        with mock.patch.object(jd.mk, "plan", lambda tiny=None: json.loads((self.here / "plan.json").read_text())), self.assertRaises(jd.Refused) as c:
            jd.Return(self.here / "back.tgz")
        self.assertIn("NOT_FINISHED", str(c.exception))
        (self.here / "out/logs/mu05_y33_p1.1.log").write_text(f"at {self.here}/x by acct1234 on nodeX7\n")
        (self.here / ".hosts.1.1").write_text("nodeX7.cluster\n")
        with mock.patch.dict(os.environ, USER="acct1234", LOGNAME="acct1234"):
            self.assertEqual(self.call("pack back.tgz --partial")[0], 0)
        with tarfile.open(self.here / "back.tgz") as tf:
            self.assertEqual(tf.extractfile("out/logs/mu05_y33_p1.1.log").read().decode(), "at <run>/x by <user> on <host>\n")


def main():
    unittest.main(argv=[a for a in sys.argv if a != "--selftest"], verbosity=1)


if __name__ == "__main__":
    main()
