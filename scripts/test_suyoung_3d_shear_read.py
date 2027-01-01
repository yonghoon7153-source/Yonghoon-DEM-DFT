#!/usr/bin/env python3
"""Tests of scripts/suyoung_3d_shear_read.py (may a shear arm of stage 5 be read?).  DEVELOPMENT_DATA_ONLY, physics_result false.  No engine, no NumPy: made-up frames, and the small beds of
docs/data/suyoung_3d_shear_dev_20261230/servo_20270101/.

  python scripts/test_suyoung_3d_shear_read.py --selftest
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import re
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import suyoung_3d_shear_read as rd  # noqa: E402

DRAFT = ROOT / "docs/reviews/suyoung_3d_stage5_shear_20261230/registration_draft.md"
SMALL = ROOT / "docs/data/suyoung_3d_shear_dev_20261230/servo_20270101"


def bed(a_moves=(0, 400), sag=0.0, rest=0.0, n_a=1000, n_b=800, aim=(0.1, 0.3), part=1.0, b_moves=None, **other):
    """Rows of a run that does what it should: hold A of n_a frames with the lid going sideways in the frames a_moves, pressing, hold B.  sag: share of the load that is missing while it moves."""
    rows, way, step = [], 0.0, 0
    for stage, phase, n, load, moves in (("A", "load", 50, aim[0], None), ("A", "hold", n_a, aim[0], a_moves), ("B", "load", 50, aim[1], None), ("B", "hold", n_b, aim[1], b_moves)):
        for i in range(n):
            step += 20
            on = phase == "hold" and moves is not None and moves[0] <= i < moves[1]
            way += 0.0 if not on else 0.001 * (part if i == moves[1] - 1 else 1.0)
            p = load * ((i + 1) / n if phase == "load" else 1.0 - sag if on else 1.0 + rest)
            rows.append(dict(steps=step, stage=stage, phase=phase, p_lid_gpa=p, p_inside_gpa=p, p_floor_gpa=p, way_um=way, lid_height_um=10.0, porosity=0.2))
    st = [dict(stage="A", target_gpa=aim[0], asked=0.2 if a_moves else 0.0, shear=0.2 if a_moves else 0.0, done=True, bed_shear_moving=0.11 if a_moves else 0.0, load_end_gpa=[aim[0] * 1.01] * 3),
          dict(stage="B", target_gpa=aim[1], asked=0.1 if b_moves else 0.0, shear=0.1 if b_moves else 0.0, done=True, bed_shear_moving=0.05 if b_moves else 0.0, load_end_gpa=[aim[1] * 1.01] * 3)]
    for k, v in other.items():
        st[0][k] = v
    return rows, dict(stages=st)


def misses(rows, schedule, twin=None, **k):
    return sorted({q["no"] for q in rd.conditions({}, schedule, rows, twin, **k) if not q["met"]})


class MadeUp(unittest.TestCase):
    def test_a_good_run_passes_everything(self):
        rows, s = bed()
        twin = bed(a_moves=None)[0]
        self.assertEqual(misses(rows, s, twin), [])
        self.assertEqual({q["no"] for q in rd.conditions({}, s, rows, twin)}, set("0123456"))

    def test_the_load_sags_while_the_lid_moves(self):
        twin = bed(a_moves=None)[0]
        for sag, want in ((0.02, []), (0.029, []), (0.04, ["1"]), (0.06, ["1"])):                         # 4 %: inside 5 % of the aim, outside 3 % of the twin
            rows, s = bed(sag=sag)
            self.assertEqual(misses(rows, s, twin), want, sag)
        rows, s = bed(sag=0.04)
        self.assertEqual(misses(rows, s), [])                                                             # without a twin only the first line can be looked at
        got = [q for q in rd.conditions({}, s, rows, twin) if q["no"] == "1"]
        self.assertEqual([round(q["value"], 9) for q in got], [-0.04, -0.04])

    def test_only_frames_in_which_the_lid_moves_count(self):
        """The mean over the whole hold would hide a sag in a short motion."""
        rows, s = bed(a_moves=(0, 50), sag=0.10)
        self.assertLess(abs(sum(q["p_inside_gpa"] for q in rd.hold(rows, "A")) / 1000 / 0.1 - 1), 0.006)
        self.assertEqual(misses(rows, s), ["1"])

    def test_the_frame_in_which_the_motion_ends_counts_by_its_part(self):
        rows, _ = bed(a_moves=(0, 10), part=0.25)
        m = rd.moved(rows, "A")
        self.assertEqual([round(w, 9) for _, w in m], [1.0] * 9 + [0.25])
        m[-1][0]["p_inside_gpa"] = 0.2
        self.assertAlmostEqual(rd.mean([(q["p_inside_gpa"], w) for q, w in m]), (9 * 0.1 + 0.25 * 0.2) / 9.25)

    def test_the_twin_is_looked_at_in_the_same_steps(self):
        rows, s = bed(sag=0.0)
        twin = bed(a_moves=None)[0]
        for q in twin:
            if q["stage"] == "A" and q["phase"] == "hold":
                q["p_inside_gpa"] = 0.1 if q["steps"] <= rd.moved(rows, "A")[-1][0]["steps"] else 0.099    # differs only where the arm does not move any more
        self.assertEqual(misses(rows, s, twin), [])
        self.assertEqual(misses(rows, s, [q for q in twin if q["steps"] % 40 == 0]), ["1"])               # right as far as it goes, but half of the frames are missing: no answer, so not read
        for q in twin:
            if q["steps"] <= rd.moved(rows, "A")[-1][0]["steps"] and q["phase"] == "hold":
                q["p_inside_gpa"] = 0.104
        self.assertEqual(misses(rows, s, twin), ["1"])

    def test_the_end_of_hold_a_is_read_only_after_the_load_has_settled(self):
        rows, s = bed(a_moves=(0, 400))
        for q in rd.hold(rows, "A"):
            if 400 * 20 < q["steps"] - 50 * 20 <= 400 * 20 + 3000:
                q["p_inside_gpa"] = 0.105                                                                 # too much for some time after the motion
        self.assertEqual(misses(rows, s), [])
        rows, s = bed(a_moves=(0, 850))                                                                   # 150 frames = 3,000 steps are left: nothing of the last tenth lies 4,000 steps after
        self.assertEqual(misses(rows, s), ["2"])
        rows, s = bed(rest=0.025)
        self.assertEqual(misses(rows, s), ["2", "6"])

    def test_outliers_and_a_lid_off_the_bed(self):
        rows, s = bed()
        h = rd.hold(rows, "B")
        for q in h[:40]:
            q["p_inside_gpa"] = 0.5                                                                       # the first 40 frames do not count
        self.assertEqual(misses(rows, s), [])
        for q in h[40:40 + 30]:
            q["p_inside_gpa"] = 0.2
        self.assertEqual(misses(rows, s), [])                                                             # 30 of 760: under 5 %
        for q in h[70:90]:
            q["p_inside_gpa"] = 0.2
        self.assertEqual(misses(rows, s), ["3"])
        rows, s = bed()
        rd.hold(rows, "B")[100]["p_lid_gpa"] = 0.0
        self.assertIn("3", misses(rows, s))

    def test_what_the_receipt_says(self):
        for k, v, no in (("done", False, "5"), ("bed_shear_moving", 0.05, "4"), ("load_end_gpa", [0.101, 0.099, 0.101], "0"), ("load_end_gpa", [0.101, 0.101, 0.111], "0")):
            rows, s = bed(**{k: v})
            self.assertEqual(misses(rows, s), [no], (k, v))
        rows, s = bed(load_end_gpa=dict(lid=0.102, floor=0.101, inside=0.1015))
        self.assertEqual(misses(rows, s), [])

    def test_the_lid_stands_still(self):
        rows, s = bed()
        h = rd.hold(rows, "B")
        for i, q in enumerate(h):
            q["porosity"] = 0.2 - 0.000004 * i                                                            # 0.2 points in the last 10,000 steps
        self.assertEqual(misses(rows, s), ["6"])
        rows, s = bed()
        for q in rd.hold(rows, "B"):
            q.update(p_lid_gpa=0.3 * 1.008, p_floor_gpa=0.3 * 0.993)                                      # each within 1 %, but 1.5 % apart
        self.assertEqual(misses(rows, s), ["6"])
        rows, s = bed(n_b=300)
        self.assertEqual(misses(rows, s), ["6"])                                                          # a hold shorter than the window
        self.assertEqual(misses(rows, s, still=dict(rd.STILL, steps=3000)), [])

    def test_a_shear_in_hold_b(self):
        rows, s = bed(a_moves=None, b_moves=(0, 200))
        self.assertEqual(misses(rows, s, bed(a_moves=None)[0]), [])
        self.assertEqual([q["what"][:6] for q in rd.conditions({}, s, rows) if q["no"] == "1"], ["hold B"])

    def test_nothing_to_read(self):
        rows, s = bed()
        self.assertIn("-", misses([q for q in rows if not q["stage"] == "B"], s))
        self.assertEqual(rd.moved([], "A"), [])
        self.assertTrue(math.isnan(rd.mean([])))

    def test_the_lines_are_those_of_the_registration(self):
        said = DRAFT.read_text(encoding="utf-8")
        for words in ("겨눈 값의 100–110 %", "겨눈 값의 ±5 %", "3 % 안", "겨눈 값의 ±2 % · 견주는 두 팔이 서로 2 % 안", "처음 40 장면", "80–120 % 밖에 있는 때가 5 % 안", "0.3 이상", "4,000 걸음"):
            self.assertIn(words, said)
        self.assertEqual(rd.LINES, dict(end=(1.00, 1.10), moving=0.05, twin=0.03, last=0.02, apart=0.02, after_steps=4000, first_frames=40, band=(0.80, 1.20), outside=0.05, bed=0.3))
        import make_suyoung_3d_stage3_block as three
        rule = three.plan(firm=True)["still"]
        self.assertEqual((rd.STILL["steps"], [round(300 * v) for v in rd.STILL["pressure"]], round(300 * rd.STILL["apart"]), rd.STILL["porosity_pct"]), (rule["steps"], rule["pressure_mpa"], rule["apart_mpa"], rule["porosity_pct"]))


class Files(unittest.TestCase):
    def test_kept_frames_say_the_same_as_those_of_the_tool(self):
        rows, s = bed(sag=0.02)
        with tempfile.TemporaryDirectory(prefix="shear_read_") as t:
            t = Path(t)
            with open(t / "x.part1.frames.jsonl", "w", encoding="utf-8") as fh:
                for q in rows:
                    fh.write(json.dumps({**{k: v for k, v in q.items() if not k == "way_um"}, "side_travel_um": [0.6 * q["way_um"], 0.8 * q["way_um"]]}) + "\n")
            (t / "x.json").write_text(json.dumps(dict(name="x", parts=[dict(frames="x.part1.frames.jsonl", first_step=1, used_to_step=99999, schedule=s)])), encoding="utf-8")
            first = rd.conditions({}, s, rd.run_of(t / "x.json")[2])
            self.assertEqual(rd.main(["--keep", str(t / "kept"), str(t / "x.json")]), 0)
            second = rd.conditions({}, s, rd.run_of(t / "kept/x.json")[2])
            self.assertEqual(len((t / "kept/x.holds.csv").read_text().splitlines()), 1 + 1800)
            for a, b in zip(first, second):
                self.assertEqual((a["no"], a["met"]), (b["no"], b["met"]))
                if isinstance(a["value"], float):
                    self.assertAlmostEqual(a["value"], b["value"], 5)
            self.assertEqual(rd.main([str(t / "kept/x.json")]), 0)
            s["stages"][0]["done"] = False
            (t / "kept/x.json").write_text(json.dumps(dict(name="x", parts=[dict(frames=None, schedule=s)])), encoding="utf-8")
            self.assertEqual(rd.main([str(t / "kept/x.json")]), 1)

    def test_an_arm_does_not_carry_what_its_parent_did_later(self):
        """The arm leaves its parent at the end of the first pressing; the parent goes on by itself, with another load."""
        parent, _ = bed(a_moves=None)
        arm, s = bed(sag=0.02)
        for q in parent:
            if q["steps"] > 1000:
                q.update(steps=q["steps"] + 7, p_inside_gpa=0.2)
        with tempfile.TemporaryDirectory(prefix="shear_read_") as t:
            t = Path(t)
            for name, rows in (("parent.part1", parent), ("arm.part2", [q for q in arm if q["steps"] > 1000])):
                with open(t / f"{name}.frames.jsonl", "w", encoding="utf-8") as fh:
                    for q in rows:
                        fh.write(json.dumps({**{k: v for k, v in q.items() if not k == "way_um"}, "side_travel_um": [q["way_um"], 0.0]}) + "\n")
            (t / "arm.json").write_text(json.dumps(dict(name="arm", parts=[dict(frames="parent.part1.frames.jsonl", first_step=1, used_to_step=1000, schedule=None),
                                                                            dict(frames="arm.part2.frames.jsonl", first_step=1001, used_to_step=99999, schedule=s)])), encoding="utf-8")
            rows = rd.run_of(t / "arm.json")[2]
        self.assertEqual([q["steps"] for q in rows], [q["steps"] for q in arm])
        self.assertEqual(misses(rows, s), [])

    @unittest.skipUnless(SMALL.is_dir(), "the small beds are not here")
    def test_the_small_beds_say_what_the_registration_quotes(self):
        said = DRAFT.read_text(encoding="utf-8")
        twin = rd.run_of(SMALL / "rough3.json")[2]
        for name, aim, other in (("low3", "−6.1", "−6.0"), ("half3", "−3.3", "−3.1"), ("half_kp20", "−2.2", "−2.0"), ("full_kp40", "−3.3", "−3.1"), ("full_kp40_d02", "−1.8", "−1.6")):
            _, s, rows = rd.run_of(SMALL / f"{name}.json")
            v = [q["value"] for q in rd.conditions({}, s, rows, twin) if q["no"] == "1"]
            self.assertEqual([f"{100 * x:.1f}".replace("-", "−") for x in v], [aim, other], name)
            self.assertRegex(said, re.escape(aim) + r"( %)?\*{0,2} \| \*{0,2}" + re.escape(other))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main(verbosity=1)
