#!/usr/bin/env python3
"""Tests of the runner and the block of stage 5, the shear (suyoung_3d_stage5_shear_run.py, make_suyoung_3d_stage5_shear_block.py).  DEVELOPMENT_DATA_ONLY, physics_result false.
No cluster, no GPU, no registered run.  What is a guest's own is tested here; the lanes, the queue and the tar file have the tests of stage 3, the tool, the conditions and the readers their own.

  Plan        the sixteen runs, their order, and every number: those of the registration text, of the line COMMON and of the table of the four arms in the README of the tool
  Walk        made-up readings: order, a branch that waits for its state, a run that breaks down, how it ends
  Source      the state a branch begins with: whole, of the right run, of the right moment; or refused
  Start       what the tool is asked for when a run begins, is gone on with, or leaves another one (a stand-in for the tool)
  OnTheWay    the surface points at 200 MPa: once, in the right frame
  Between     porosity and height between the plates, against a bed that can be counted by hand (needs SciPy, as the readers do)
  Conditions  open against a twin that has not been read, looked at again when it has; what nobody has looked at counts as missed
  Moment      which frames belong to a moment that is read; what cannot be read costs nothing else
  Readers     what the two readers are asked for and what is kept of their answers (stand-ins)
  Screen      of each run done or not, conditions, hours; the same whatever was read of the beds
  States      what stays and what goes
  Lanes       the runner itself, two lanes at a time in one folder; only the pressing is a stand-in
  CardTests   the known answers before the first bed
  Pack        readings, receipts, frames and surface points, no states
  Block       the finished block is what the generator makes and keeps the rules; pasted into a stand-in cluster it writes, checks and submits nothing; start, damage
  Registered  (needs Taichi) bed and settings of all four arms are those of the command lines in the README, byte for byte
  Tiny        (needs Taichi and SciPy) a tiny bed through one lane, all four arms, cut twice on the way, to the tar file

  python3 scripts/test_suyoung_3d_stage5_shear.py                 all (the parts with Taichi only where it is installed)
  python3 scripts/test_suyoung_3d_stage5_shear.py --selftest      the quick part alone (NumPy; what needs SciPy only where that is there)
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.metadata
import importlib.util
import inspect
import io
import json
import math
import os
from pathlib import Path
import re
import shlex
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
SELFTEST = "--selftest" in sys.argv
SCIPY = importlib.util.find_spec("scipy") is not None
TAICHI = importlib.util.find_spec("taichi") is not None and not SELFTEST

import make_suyoung_3d_stage5_shear_block as m  # noqa: E402
import suyoung_3d_shear_read as rd  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage5_shear_run as rn  # noqa: E402

DRAFT = m.FOLDER / "registration_draft.md"
TOOL_README = ROOT / "docs/data/suyoung_3d_shear_dev_20261230/README.md"
CARD_CHECK = m.FOLDER / "card_check_block.txt"


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="stage5_shear_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


@contextlib.contextmanager
def in_folder(run):
    """The runner of stage 3 works in this folder and asks our functions; afterwards everything is as before."""
    before = {k: getattr(s3, k) for k in [f.__name__ for f in rn.MINE] + ["RUN", "OUT", "CODE", "BEDS", "CLAIMS", "CURVE", "ENDINGS"]}
    try:
        rn.take_over(run)
        yield
    finally:
        for k, v in before.items():
            setattr(s3, k, v)


def the_run(p, run):
    return next(q for q in p["walk"]["runs"] if q["run"] == run)


def said(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        f(*a)
    return out.getvalue()


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The plan
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def options(words):
    """{option: value} of a command line (text or words)."""
    words, out, k = shlex.split(words) if isinstance(words, str) else words, {}, None
    for q in words:
        if q.startswith("--"):
            k = q
            out[k] = None
        elif k is not None:
            out[k] = q
    return out


def common_line():
    return re.search(r"^`COMMON` = `RUN (.*?)`$", TOOL_README.read_text(encoding="utf-8"), re.M).group(1)


def arm_lines():
    """{arm: what the table of the four arms in the README adds to COMMON}."""
    rows = re.findall(r"^\| [①②③④] .*?\| `(--name \w+ .*?)` \|$", TOOL_README.read_text(encoding="utf-8"), re.M)
    return {options(q)["--name"]: q for q in rows}


def bed_of_the_card_check():
    """The options that make the registered bed on the command line of the card check."""
    line = re.search(r'^BED="(.*?)"$', CARD_CHECK.read_text(encoding="utf-8"), re.M).group(1)
    return {k: v for k, v in options(line).items() if k in ("--seed", "--d-am", "--n-am")}


class Plan(unittest.TestCase):
    p = m.plan()
    runs = {q["run"]: q for q in p["walk"]["runs"]}

    def test_the_sixteen_runs_and_their_order(self):
        arms = ("rough", "low", "high", "smooth")
        self.assertEqual(list(self.runs), [f"s{seed}_{arm}" for seed in (101, 202, 303) for arm in arms] + ["s202_rough_mu00", "s202_low_mu00", "s202_rough_am025", "s202_low_am025"])
        same = ("pack", "cells", "mu", "mu_am", "sy", "shift")
        for q in self.runs.values():
            rough = q["run"].replace(q["arm"], "rough")
            self.assertEqual((q["twin"], q["from"]), (None if q["arm"] == "rough" else rough, dict(low=[rough, "A"], high=[rough, "B"]).get(q["arm"])))
            self.assertEqual([q[k] for k in same], [self.runs[rough][k] for k in same])
            self.assertEqual((q["mu_plate"], q["a_shear"], q["b_shear"]), dict(rough=(1.0, 0.0, 0.0), low=(1.0, 1.0, 0.0), high=(1.0, 0.0, 0.1), smooth=(0.0, 0.0, 0.0))[q["arm"]])
            self.assertEqual((q["mu"], q["mu_am"], q["sy"]), (0.0, 0.5, 0.629) if "mu00" in q["run"] else (0.5, 0.25, 0.482) if "am025" in q["run"] else (0.5, 0.5, 0.482))
            self.assertEqual((q["pack"], q["cells"], q["shift"]), (q["run"][:4], 8, [0.0, 0.0]))

    def test_the_lid_is_that_of_COMMON(self):
        """Every word of the line is accounted for: in the plan, or made by the runner (name of folder and run), or the bed."""
        p, o = self.p, options(common_line())
        lid, path, plates, rules = p["lid"], p["path"], p["plates"], p["engine"]
        want = {"--cells": 8, "--seed": 101, "--sigma-y-se": m.YIELD, "--mu-am-am": 0.5, "--mu-am-se": 0.5, "--mu-se-se": 0.5, "--list-fraction": p["list_fraction"],
                "--plate-cells": plates["plate_cells"], "--mu-floor": plates["mu_floor"], "--mu-lid": plates["mu_lid"],
                "--mach": lid["platen_mach"], "--slow-at": lid["slow_at"], "--slow-factor": lid["slow_factor"], "--servo-kp": lid["servo_kp"], "--damp-hold": lid["damp_hold"],
                "--target-gpa": lid["target_gpa"], "--hold-steps": lid["hold_steps"],
                "--stage-a-gpa": path["a_gpa"], "--stage-a-steps": path["a_steps"], "--stage-speed": path["speed"], "--servo-mean-frames": path["servo_mean_frames"],
                "--d-am": p["box"]["d_am_um"], "--n-am": p["box"]["n_am_target"]}                                # without them the tool would take the grains of stage 4
        self.assertEqual({k: float(o.pop(k)) for k in want}, want)
        self.assertEqual([o.pop(k) for k in ("--touch", "--wall-touch", "--transfer", "--arch")], [rules["touch_rule"], rules["wall_touch_rule"], rules["transfer"], p["arch"]])
        self.assertEqual(o, {"--out": "OUT"})
        self.assertEqual(len(lid) + len(path) + len(plates), 7 + 4 + 3)                                         # nothing in the plan that COMMON does not say

    def test_the_arms_are_those_of_the_table(self):
        lines = arm_lines()
        self.assertEqual(set(lines), set(rn.ARMS))
        for arm, line in lines.items():
            o, q = options(line), self.runs[f"s101_{arm}"]
            self.assertEqual((float(o["--mu-plate"]), float(o.get("--stage-a-shear", 0)), float(o.get("--stage-b-shear", 0))), (q["mu_plate"], q["a_shear"], q["b_shear"]), arm)
            if q["from"]:
                self.assertEqual((o["--resume"], o["--may-change"]), (f"OUT/rough.part1.state_end_load_{q['from'][1]}.npz", f"side.{q['from'][1].lower()}_shear"))
            self.assertEqual("--resume" in o, q["from"] is not None)

    def test_the_yield_is_that_of_the_rule(self):
        """docs/reviews/suyoung_3d_stage4b_yield8_20261231/registration.md 3, from the readings that are kept: the line between the two beds of SE, and then the nearer to the solid part on 12 cells."""
        of = lambda f: json.loads((ROOT / "docs/data" / f).read_text())
        old = json.loads((m.four.FOLDER / "fill.json").read_text())
        low, high, again = (of(f) for f in ("suyoung_3d_stage3_20261229/returned/out/readings/q_side10.json", "suyoung_3d_stage4b_20270101/returned/readings/p1_c8.json", "suyoung_3d_stage4b_20270101/returned/readings/s202_c8.json"))
        fitted = round(low["spec"]["sy"] + (11.5 - low["inner_pct"]) / (high["inner_pct"] - low["inner_pct"]) * (high["spec"]["sy"] - low["spec"]["sy"]), 3)
        self.assertEqual((fitted, again["spec"]["sy"]), (0.482, 0.482))
        beds = of("suyoung_3d_stage4_20261231/judge_stage4.json")["readings"]
        far = {old["mu05"]: abs(beds["s202_c8"]["solid"] - beds["s202_c12"]["solid"]), fitted: abs(again["window"]["solid"] - beds["s202_c12"]["solid"])}
        self.assertEqual(m.YIELD, min(far, key=far.get))
        self.assertEqual(m.YIELD_MU0, round(old["mu00"] * m.YIELD / old["mu05"], 3))

    def test_the_draft_says_the_same(self):
        text = DRAFT.read_text(encoding="utf-8")
        plain = text.replace("**", "")
        for words in ("상자 20 × 20 × 18 µm · 80 : 20 wt%", "전해질 1 µm 2,555 알", "6 µm 16 알 → 4 µm 54 알", "씨앗 101 · 202 · 303", "격자 8 칸 · 항복 0.482 GPa · 모든 쌍 마찰 0.5",
                      "얇은 활물질 판 (3 칸)", "전해질끼리 마찰 0 (항복 0.629", "활물질이 낀 마찰 0.25", "칸 0.0625 µm", "칸 0.125 µm", "50 · 100 nm",
                      "비례 40 · 하중은 160 장면의 평균 · 머묾의 감쇠 0.02", "`--stage-a-steps 150000`", "`--hold-steps 22000`", "200 MPa 에서의 같은 값", "높이 1/4–3/4 의 안쪽",
                      "충전 101 의 ③ → ② → ④ → ① (여기서 윤곽이 보인다) → 202 → 303 → 마찰의 두 짝"):
            self.assertIn(words, plain)
        arms = {mark: row for mark, row in re.findall(r"^\| ([①②③④]) \| (.*) \|$", text[text.index("## 2."):text.index("## 3.")], re.M)}
        for arm, mark in (("rough", "③"), ("low", "②"), ("high", "④"), ("smooth", "①")):
            q, (plate, at_100, at_300, _) = self.runs[f"s101_{arm}"], arms[mark].replace("**", "").split(" | ")
            shear = lambda v: f"전단 {v:g}" if v else "밀지 않음"
            self.assertEqual((plate, at_100, at_300), ("거침" if q["mu_plate"] else "미끄러움", shear(q["a_shear"]), shear(q["b_shear"])))
            self.assertTrue(rn.ARMS[arm].startswith(mark))
        # the time table of section 7, and its sum
        of = lambda run: [rn.hours_of(self.p, self.runs[run], self.p["time"]["s_per_step"])]
        table = [[float(q) for q in re.findall(r"\| ([\d.]+) (?:시간 )?(?=\|)", row)] for row in re.findall(r"^(\| [①②③④].*시간.*\||\| [②④] \(③ 에서.*\|)$", text[text.index("## 7."):], re.M)]
        self.assertEqual([row[-1] for row in table], [round(q, 1) for run in ("s101_rough", "s101_low", "s101_high") for q in of(run)])
        self.assertEqual([round(q * 0.1 / 3600, 1) for q in self.p["time"]["steps"]], [1.3, 7.0, 0.7, 1.0])
        self.assertIn(f"모두 {int(sum(of(run)[0] for run in self.runs))} 시간", plain)

    def test_the_holds_are_long_enough_for_their_shears(self):
        """The clock of the locked program at 8 cells: hold A for a shear of 1 in a bed up to 12.5 um high (the README), hold B for 0.1 at 10.2 um and the 10,000 steps in which the lid has to stand
        still."""
        import suyoung_3d_am_benchmark as old
        steps = lambda n: old.compute_3way_physical_clock_schedule(am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=8, e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25,
                                                                   platen_mach=self.p["lid"]["platen_mach"], hold_steps=n, dens_gen="lab20261014")
        a, b = (steps(n) for n in (self.p["path"]["a_steps"], self.p["lid"]["hold_steps"]))
        way = self.p["path"]["speed"] * a["v_wall"] * a["dt"] * 20.0                                          # um in a step
        self.assertGreaterEqual(a["hold_steps_eff"] * way, 12.49)
        self.assertGreaterEqual((b["hold_steps_eff"] - self.p["still_steps"]) * way, 0.1 * 10.2)
        for n, planned in ((a["hold_steps_eff"], 1), (b["hold_steps_eff"], 3)):
            self.assertAlmostEqual(n / self.p["time"]["steps"][planned], 1.0, delta=0.02)

    def test_the_bed(self):
        """That of stage 4 but for the grains of AM: as much volume of them; and packing 101 is where the locked program puts its grains (the other two: class Registered)."""
        import suyoung_3d_am_benchmark as old
        self.assertEqual({k for k in m.BOX if not m.BOX[k] == m.four.BOX[k]}, {"d_am_um", "n_am_target"})
        self.assertEqual(54 * 4.0 ** 3, m.four.BOX["n_am_target"] * m.four.BOX["d_am_um"] ** 3)
        o = bed_of_the_card_check()
        self.assertEqual((float(o["--d-am"]), int(o["--n-am"]), int(o["--seed"])), (m.BOX["d_am_um"], m.BOX["n_am_target"], m.PACKS["s101"]["seed"]))
        q = old.generate_composite_3d_packing(**m.BOX, seed=101)
        self.assertEqual((q["pack_sha256"], int(q["n_am"]), int(q["n_se"])), tuple(m.PACKS["s101"][k] for k in ("sha256", "n_am", "n_se")))

    def test_the_bed_fits_the_card(self):
        """Counted from the shapes, as for stage 4 (its formula; the numbers of points were counted once from the locked packing): with room to spare for more colours."""
        import suyoung_3d_stage4_run as s4
        plates = 2 * self.p["plates"]["plate_cells"] * 160 * 160 * 8
        bed = dict(points=12806799 + plates, marks=1404669 + 4 * 229 ** 2, grid=[160, 160, 158], lid_cells=149 + 6, bodies=2611)
        for colours in ([8, 18, 1], [12, 26, 1]):
            self.assertLess(s4.fields_gb(bed, colours, 1.0, 158 + 6), self.p["pool_gb"] - 1)
        self.assertLess(self.p["pool_gb"] * 1000 ** 3 / 1024 ** 2, self.p["memory_mib"])

    def test_the_rest_of_the_plan(self):
        p, q = self.p, m.three.plan(firm=True)
        for k in ("arch", "threads", "versions", "env", "engine", "pace", "lost_share"):
            self.assertEqual(p[k], q[k])
        self.assertEqual((p["bands_um"], p["flow"]["voxel_um"], p["on_the_way_gpa"], p["walk"]["tries"]), ([0.05, 0.1], dict(SE=0.0625, AM=0.125), 0.2, 1))
        self.assertEqual(p["still_steps"], rd.STILL["steps"])
        self.assertGreaterEqual(min(n * k * m.HOURS for k, n in m.LINKS.items()), 126.5 + 16 * p["time"]["reading_h"])         # the chain does not end before the work does

    def test_the_words(self):
        self.assertEqual(rn.named("s202_low_mu00"), "충전 202 · ② 100 MPa 에서 전단 1 · 전해질끼리 마찰 0")
        self.assertEqual(rn.named("s101_rough"), "충전 101 · ③ 거친 판 · 밀지 않음")
        self.assertFalse([run for run in self.runs if "_" in rn.named(run)])                                   # every word of every name is known to the screen
        self.assertEqual(rn.numbers(["0", "1", "6", "-"]), "⓪①⑥–")


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Which runs may start
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

READ, BROKE = dict(failed=0, porosity_pct=12.0), dict(failed=1)


class Walk(unittest.TestCase):
    p = m.plan()
    order = [q["run"] for q in p["walk"]["runs"]]

    def go(self, **seen):
        w = rn.walk(self.p, seen)
        return [q["run"] for q in w["runs"]], w["wait"], w

    def test_at_the_start(self):
        free, wait, w = self.go()
        self.assertEqual(free, [q for q in self.order if "_rough" in q or "_smooth" in q])
        self.assertEqual(wait, [q for q in self.order if "_low" in q or "_high" in q])
        self.assertEqual((w["ending"], w["last"], w["why"]), (None, False, []))
        self.assertEqual(w["runs"][0], self.p["walk"]["runs"][0])

    def test_a_branch_waits_for_its_own_state(self):
        running = dict(failed=0)
        free, wait, _ = self.go(s101_rough=dict(running, left=["A"]))
        self.assertEqual((free[:3], "s101_high" in wait, "s101_low" in wait), (["s101_rough", "s101_low", "s101_smooth"], True, False))            # the rough run still goes on
        free, wait, _ = self.go(s101_rough=dict(running, left=["A", "B"]))
        self.assertEqual(free[:4], ["s101_rough", "s101_low", "s101_high", "s101_smooth"])
        self.assertFalse({"s202_low", "s202_high", "s202_low_mu00"} & set(free))                                # the state of another packing, or of the other friction, is none of theirs
        free, _, _ = self.go(s202_rough=dict(running, left=["A", "B"]))
        self.assertNotIn("s202_low_mu00", free)
        self.assertIn("s202_low", free)

    def test_a_run_that_breaks_down_takes_its_branches_with_it(self):
        for left in ([], ["A"], ["A", "B"]):                                                                    # whatever it has left: what they are laid beside is gone
            free, wait, w = self.go(s101_rough=dict(BROKE, left=left))
            self.assertFalse({"s101_rough", "s101_low", "s101_high"} & set(free + wait))
            self.assertEqual((w["lost"], w["ending"], "s101_smooth" in free), (["s101_low", "s101_high"], None, True))
        rest = {q: READ for q in self.order if q not in ("s101_rough", "s101_low", "s101_high")}
        _, _, w = self.go(s101_rough=BROKE, **rest)
        self.assertEqual((w["ending"], w["why"]), ("HOLD", ["스스로 멈춘 런: 충전 101 · ③ 거친 판 · 밀지 않음",
                                                            "갈라져 나올 침대가 없어 돌리지 않은 런: 충전 101 · ② 100 MPa 에서 전단 1 / 충전 101 · ④ 300 MPa 에서 전단 0.1"]))
        _, _, w = self.go(s101_rough=BROKE, s101_low=READ, **rest)                                              # a branch that was already on its way has been read
        self.assertEqual((w["ending"], w["lost"]), ("HOLD", ["s101_high"]))

    def test_endings(self):
        whole = {q: READ for q in self.order}
        self.assertEqual(self.go(**whole)[2]["ending"], "READ")
        _, _, w = self.go(**dict(whole, s303_low=BROKE))
        self.assertEqual((w["ending"], w["lost"]), ("HOLD", []))
        free, wait, w = self.go(**dict(whole, s303_low=dict(failed=0), s303_rough=dict(READ, left=["A"])))
        self.assertEqual((free, wait, w["ending"], w["last"]), (["s303_low"], [], None, True))                 # nothing else will open
        _, _, w = self.go(**dict(whole, s303_low=dict(failed=0)))                                               # somebody has taken the state away: no waiting for ever
        self.assertEqual((w["ending"], w["lost"]), ("HOLD", ["s303_low"]))
        self.assertEqual(self.go(**dict(whole, s101_rough=dict(failed=0, porosity_pct=math.nan)))[0], ["s101_rough"])

    def test_two_lanes_by_the_time_table(self):
        """Two cards take the first run that may start; the states come 1.3 and 9.0 hours after the beginning of a rough run.  Nothing starts before it may, and no lane goes home while a branch is to
        come."""
        p, hours, t, seen, going, log = self.p, {}, 0.0, {}, {}, []
        hours.update({q["run"]: rn.hours_of(p, q, 0.1) for q in p["walk"]["runs"]})
        begun = {}
        while True:
            for run, t0 in begun.items():
                if "_rough" in run:
                    seen.setdefault(run, dict(failed=0))["left"] = [k for k, h in (("A", 1.3), ("B", 9.0)) if t - t0 >= h - 1e-9]
            w = rn.walk(p, seen)
            if w["ending"]:
                break
            free = [q for q in w["runs"] if q["run"] not in [r for r, _ in going.values()]]
            for lane in (1, 2):
                if lane not in going and free:
                    q = free.pop(0)
                    log.append((round(t, 3), lane, q["run"]))
                    going[lane], begun[q["run"]] = (q["run"], t + hours[q["run"]]), t
                    if q["from"]:
                        self.assertGreaterEqual(t - begun[q["from"][0]], dict(A=1.3, B=9.0)[q["from"][1]] - 1e-9)
                elif lane not in going:
                    self.assertFalse(w["last"] and not going)
            t += 0.05
            for lane, (run, end) in list(going.items()):
                if t >= end - 1e-9:
                    seen[run] = dict(seen.get(run, {}), **READ)
                    del going[lane]
        self.assertEqual(w["ending"], "READ")
        self.assertEqual(sorted(run for *_, run in log), sorted(self.order))
        self.assertEqual([run for *_, run in log[:4]], ["s101_rough", "s101_smooth", "s101_low", "s101_high"])
        self.assertLess(t, 2.8 * 24)                                                                            # two and a half days of the registration, and some waiting

    def test_what_stands_on_the_disk(self):
        """seen_so_far: the states of a run that is still going on; a file that is being written does not count."""
        with tempfile.TemporaryDirectory() as d, in_folder(Path(d)):
            s3.write(s3.RUN / "plan.json", self.p)
            s3.write(s3.OUT / "runs/s101_rough.json", dict(run="s101_rough", engine_name="s101_rough", status="RUNNING", failed=0))
            s3.BEDS.mkdir()
            self.assertNotIn("left", rn.seen_so_far()["s101_rough"])
            (s3.BEDS / "s101_rough.part1.state_end_load_A.npz.tmp").write_bytes(b"half")
            (s3.BEDS / "s101_rough.part1.state_end_stage_A.npz").write_bytes(b"x")
            self.assertNotIn("left", rn.seen_so_far()["s101_rough"])
            (s3.BEDS / "s101_rough.part2.state_end_load_A.npz").write_bytes(b"x")
            (s3.BEDS / "s101_rough.part10.state_end_load_B.npz").write_bytes(b"x")
            (s3.BEDS / "s101_rough.part9.state_end_load_B.npz").write_bytes(b"x")
            self.assertEqual(sorted(rn.seen_so_far()["s101_rough"]["left"]), ["A", "B"])
            self.assertEqual(rn.state_after("s101_rough", "load_B").name, "s101_rough.part10.state_end_load_B.npz")
            self.assertIsNone(rn.state_after("s101_low", "load_A"))


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# A stand-in for the engine: frames, states, receipts
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def made_up_rows(spec, sag=0.0, rest=0.0):
    """(frames, schedule) of a whole run, good enough for every condition: 50 frames up, a hold of 300, 50 up, a hold of 60; 20 steps each.  The lid goes sideways in the first 40 (A) or 10 (B) frames
    of the hold in which the run is sheared.  The maker is that of the tests of the conditions."""
    import test_suyoung_3d_shear_read as tr
    rows, schedule = tr.bed(a_moves=(0, 40) if spec["a_shear"] else None, b_moves=(0, 10) if spec["b_shear"] else None, sag=sag, rest=rest, n_a=300, n_b=60)
    way = [0.0] + [q["way_um"] for q in rows]
    for q, was in zip(rows, way):
        q.update(side_travel_um=[q.pop("way_um"), 0.0], p_lid_max_gpa=q["p_lid_gpa"], solid_fraction=0.8, am_share_inside=0.9, am_share_lid=0.9, am_share_floor=0.9, am_lid_gpa=[0.1, 0.2],
                 am_floor_gpa=[0.1, 0.2], lid_v=0.0, e_kinetic=0.0, unsolved=0, surface_points_lost=0, recolourings=0, pairs_without_surface_points=0, at_limit_lid=0.1, at_limit_floor=0.2,
                 shear_lid_gpa=[0.05 * q["p_lid_gpa"], 0.0], shear_floor_gpa=[-0.05 * q["p_lid_gpa"], 0.0], layers_vx=[0.001 * k for k in range(8)])
        q["side_v"] = [0.01 if q["side_travel_um"][0] > was else 0.0, 0.0]
    return rows, schedule


ENDS_AT = (50, 350, 400, 460)                                                                                   # frames: the ends of the four pieces


def schedule_at(schedule, piece):
    """What the lid program of a state says at the end of a piece."""
    over = (piece + 1) // 2
    return dict(phase="hold" if piece % 2 == 0 else "load" if piece == 1 else "unload", hold=0, stages=schedule["stages"][:over])


def made_up_state(path, step, schedule, history, whole=True, colours=(8, 18, 1)):
    path.parent.mkdir(parents=True, exist_ok=True)
    beside = path.with_name(path.name + ".tmp")
    with open(beside, "wb") as fh:
        np.savez(fh, whole=np.array(whole), host=np.array([0.5, step, 0.0]), schedule=np.array(json.dumps(schedule)), history=np.array(json.dumps(history)), settings=np.array("{}"),
                 n_colours=np.array(colours), bed=np.array("b"), x=np.zeros((4, 3)), mx=np.zeros((4, 3)))
    os.replace(beside, path)


def stand_in_press(run):
    """What 'press' does, without an engine: frames, the states at the ends of the four pieces, receipt, surface points, reading; can be cut and gone on with.  answers.json says how long a run takes,
    which one breaks down after how many frames, which one stands still at a frame until the test lets it go (a file go.RUN), and which one has a load that sags."""
    came = []
    signal.signal(signal.SIGTERM, lambda n, _: came.append(n))
    p, rec, how = s3.plan(), s3.ledger(run), s3.read(s3.RUN / "answers.json")
    spec, name = rec["spec"], rec["engine_name"]
    rows, schedule = made_up_rows(spec, sag=how["sags"].get(run, 0.0))
    note = lambda words: open(s3.RUN / "pressed.txt", "a").write(f"{time.time():.3f} {run} {words}\n")
    before = s3.receipt_of(name) or dict(parts=[])
    if before.get("status") == "OK" and s3.reading_of(run) is not None:
        return 0
    if before["parts"]:
        parts, at, n = before["parts"], int(np.load(s3.BEDS / before["go_on_from"])["host"][1]) // 20, before["parts"][-1]["part"] + 1
    elif spec["from"]:
        born = rn.source(p, spec)
        parts, at = json.loads(str(np.load(s3.BEDS / born["file"])["history"])), born["step"] // 20
        n = parts[-1]["part"] + 1
    else:
        parts, at, n = [], 0, 1
    note(f"begins {at}")
    me = dict(part=n, run=name, id=f"{name}.{n}", frames=f"{name}.part{n}.frames.jsonl", first_step=20 * at + 1, schedule=schedule)

    def leave(what, status=None, code=None):
        f = s3.BEDS / f"{name}.part{n}.state_{what}.npz"
        now = dict(me, last_step=20 * at, used_to_step=20 * at, status=status or "RUNNING", exit_code=code)
        made_up_state(f, 20 * at, schedule_at(schedule, ENDS_AT.index(at)) if at in ENDS_AT else dict(phase="load", hold=0, stages=[]), parts + [now])
        s3.write(s3.BEDS / f"{name}.json", dict(name=name, status=now["status"], exit_code=code, go_on_from=f.name, parts=parts + [now]))
        return code
    s3.BEDS.mkdir(parents=True, exist_ok=True)
    with open(s3.BEDS / me["frames"], "w") as fh:
        for at in range(at + 1, len(rows) + 1):
            if at % 10 == 0:
                time.sleep(how["seconds"] * 10 / len(rows))
            while at == how["holds"].get(run) and not came and not (s3.RUN / f"go.{run}").exists():
                time.sleep(0.05)
            if came:
                at -= 1
                return leave(f"stopped_step_{20 * at}", "ENDED_BY_SIGNAL: 15", 143)
            fh.write(json.dumps(rows[at - 1]) + "\n")
            fh.flush()
            if at == how["breaks"].get(run):
                return leave(f"stopped_step_{20 * at}", "SURFACE_POINTS_LOST: 9 of 9", 5)
            if at in ENDS_AT:
                leave(f"end_{rn.ENDS[ENDS_AT.index(at)]}", *(("OK", 0) if at == len(rows) else ()))
                note(f"passes {rn.ENDS[ENDS_AT.index(at)]}")
    (s3.OUT / "marks").mkdir(exist_ok=True)
    for what in rn.moments(p, spec).values():
        np.savez(s3.OUT / "marks" / f"{name}.{what}.npz", mx=np.zeros((4, 3), np.float32))
    time.sleep(how["reading"])
    end = rn.state_after(run, "stage_B")
    s3.write(s3.OUT / "readings" / f"{run}.json", dict(run=run, spec=spec, inner_pct=12.0, at=dict(B=dict(am_at_both_plates=0)), conditions=rn.conditions_of(p, spec, 0),
                                                       state=dict(file=end.name, bytes=end.stat().st_size, sha256=s3.sha256(end))))
    note("read")
    return 0


def made_up_run(p, run, status="OK", rows=None, schedule=None, reading=True, ledger="DONE", **more):
    """A run that is over on the disk of the folder at hand: ledger, receipt, frames and, if asked for, its reading."""
    spec = the_run(p, run)
    if rows is None:
        rows, schedule = made_up_rows(spec)
    s3.BEDS.mkdir(parents=True, exist_ok=True)
    (s3.BEDS / f"{run}.part1.frames.jsonl").write_text("".join(json.dumps(q) + "\n" for q in rows))                # a branch too: what the other run has of its frames is tested with the lanes
    part = dict(part=1, run=run, id=f"{run}.1", frames=f"{run}.part1.frames.jsonl", first_step=1, last_step=rows[-1]["steps"], used_to_step=rows[-1]["steps"], schedule=schedule)
    s3.write(s3.BEDS / f"{run}.json", dict(name=run, status=status, go_on_from=f"{run}.part1.state_end_stage_B.npz", parts=[part]))
    s3.write(s3.OUT / "runs" / f"{run}.json", dict(run=run, spec=spec, status=ledger, failed=int(ledger == "FAILED"), engine_name=run, room={}, attempts=[dict(log="x.log")], states=[], why=""))
    if reading:
        s3.write(s3.OUT / "readings" / f"{run}.json", dict(dict(run=run, inner_pct=12.0, at=dict(B=dict(am_at_both_plates=0)), conditions=rn.conditions_of(p, spec, 0)), **more))
    return spec


def small_plan(*runs):
    """The registered plan with these runs alone and a short rule for the lid at rest (the made-up holds are short)."""
    p = m.plan()
    p.update(still_steps=1000, disk_gb=0, card_tests=None, arch="cpu", pace=dict(beat_s=0.1, poll_s=0.2, lost_s=60.0))
    p["walk"]["runs"] = [q for q in p["walk"]["runs"] if not runs or q["run"] in runs]
    return p


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What a branch begins with, and what the tool is asked for
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Source(Temp):
    def setUp(self):
        super().setUp()
        self.p = m.plan()
        self.low, self.high = (the_run(self.p, q) for q in ("s101_low", "s101_high"))
        self.schedule = made_up_rows(the_run(self.p, "s101_rough"))[1]
        self.part = dict(part=1, run="s101_rough", id="abc")
        with in_folder(self.d):
            s3.write(s3.OUT / "runs/s101_rough.json", dict(run="s101_rough", engine_name="s101_rough", status="RUNNING", room={}))
            s3.write(s3.BEDS / "s101_rough.json", dict(status="RUNNING", parts=[self.part]))
        self.beds = self.d.resolve() / "out/beds"

    def put(self, what, piece, history=None, **k):
        f = self.beds / f"s101_rough.part1.state_end_{what}.npz"
        made_up_state(f, 20 * ENDS_AT[piece], dict(schedule_at(self.schedule, piece), **k.pop("change", {})), history or [self.part], **k)
        return f

    def ask(self, spec):
        with in_folder(self.d):
            return rn.source(self.p, spec)

    def why(self, spec):
        with self.assertRaises(SystemExit) as no:
            self.ask(spec)
        return str(no.exception)

    def test_the_right_state_of_each_load(self):
        for spec, what, piece in ((self.low, "load_A", 0), (self.high, "load_B", 2)):
            f = self.put(what, piece)
            self.assertEqual(self.ask(spec), dict(run="s101_rough", load=what[-1], file=f.name, bytes=f.stat().st_size, sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
                                                  step=20 * ENDS_AT[piece], part="abc"))

    def test_what_is_refused(self):
        self.assertIn("SOURCE_MISSING", self.why(self.low))
        f = self.put("load_A", 0)
        raw = f.read_bytes()
        for cut in (len(raw) // 2, len(raw) - 30, 0):                                                           # half written
            f.write_bytes(raw[:cut])
            self.assertIn("SOURCE_NOT_WHOLE", self.why(self.low), cut)
        at = raw.index(b"x.npy") + 200                                                                          # one byte of the places
        f.write_bytes(raw[:at] + bytes([raw[at] ^ 255]) + raw[at + 1:])
        self.assertIn("SOURCE_NOT_WHOLE", self.why(self.low))
        self.put("load_A", 0, whole=False)
        self.assertIn("SOURCE_NOT_WHOLE", self.why(self.low))
        self.put("load_A", 0, history=[dict(self.part, run="s202_rough")])
        self.assertIn("SOURCE_OF_ANOTHER_RUN", self.why(self.low))
        self.put("load_A", 0, history=[dict(self.part, id="of an earlier start, put aside")])
        self.assertIn("SOURCE_OF_ANOTHER_RUN", self.why(self.low))
        for piece, change in ((1, {}), (2, {}), (3, {}), (0, dict(hold=20)), (0, dict(phase="load"))):           # the name says load A, what is in it something else
            self.put("load_A", piece, change=change)
            self.assertIn("SOURCE_OF_ANOTHER_MOMENT", self.why(self.low), (piece, change))
        self.put("load_B", 0)
        self.assertIn("SOURCE_OF_ANOTHER_MOMENT", self.why(self.high))


class Stop(RuntimeError):
    exit_code = 2


class Start(Temp):
    """What the tool is asked for: a stand-in writes down every word of run_bed."""

    def setUp(self):
        super().setUp()
        self.p, self.asked, self.started = m.plan(), [], []
        self.eng = types.SimpleNamespace(EngineStop=Stop, start=lambda *a: self.started.append(a))
        self.tool = types.SimpleNamespace(PathProgram=lambda **k: k, run_bed=self.run_bed)
        self.answer = None
        self.schedule = made_up_rows(the_run(self.p, "s101_rough"))[1]
        self.part = dict(part=1, run="s101_rough", id="abc")
        with in_folder(self.d):
            s3.write(s3.OUT / "runs/s101_rough.json", dict(run="s101_rough", engine_name="s101_rough", status="RUNNING", room=dict(list_fraction=0.9)))
            s3.write(s3.BEDS / "s101_rough.json", dict(status="RUNNING", parts=[self.part]))
        self.beds = self.d.resolve() / "out/beds"

    def run_bed(self, bed, where, **k):
        self.asked.append(dict(k, bed=bed, where=where))
        if isinstance(self.answer, Exception):
            raise self.answer
        return dict(exit_code=self.answer or 0, status="made up", parts=[dict(first_step=1, last_step=2000, s_per_step=0.1, n_colours=[8, 18, 1])])

    def go(self, run, before=None, room=None):
        rec = dict(run=run, spec=the_run(self.p, run), engine_name=run, room=room or {}, attempts=[1])
        with in_folder(self.d), contextlib.redirect_stdout(io.StringIO()) as out:
            code = rn.start(self.eng, self.tool, self.p, rec, "the bed", before or {})
        self.said = out.getvalue()
        return code, self.asked.pop()

    def test_from_the_beginning(self):
        for run, plate in (("s101_rough", 1.0), ("s101_smooth", 0.0)):
            code, k = self.go(run)
            self.assertEqual(code, 0)
            self.assertEqual(k, dict(bed="the bed", where=self.beds, name=run, side=dict(a_shear=0.0, b_shear=0.0, a_gpa=0.1, a_steps=150000, speed=0.25, servo_mean_frames=160),
                                     mu_plate=plate, plate_cells=3, mu_floor=1.0, mu_lid=1.0, target_gpa=0.3, platen_mach=0.01, slow_at=0.3, slow_factor=0.25, servo_kp=40.0, hold_steps=22000,
                                     damp_hold=0.02, stop_after="hold", state_every_steps=10000,
                                     engine_options=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", list_fraction=0.5)))
        self.assertEqual(self.started, [("cuda", None, 22)] * 2)
        self.assertEqual(json.loads((self.d / "out/clock/s101_rough.1.json").read_text())["steps"], 2000)

    def test_a_branch_changes_its_own_shear_and_nothing_else(self):
        _, plain = self.go("s202_rough")
        for run, what, piece, name, shears in (("s101_low", "load_A", 0, "side.a_shear", (1.0, 0.0)), ("s101_high", "load_B", 2, "side.b_shear", (0.0, 0.1))):
            f = self.beds / f"s101_rough.part1.state_end_{what}.npz"
            made_up_state(f, 20 * ENDS_AT[piece], schedule_at(self.schedule, piece), [self.part], colours=(8, 20, 1))
            code, k = self.go(run)
            self.assertEqual((code, k["resume"], k["may_change"], (k["side"]["a_shear"], k["side"]["b_shear"])), (0, str(f), (name,), shears))
            self.assertTrue(k["allow_change"].strip())
            self.assertEqual(k["engine_options"], dict(plain["engine_options"], n_colours=(8, 20, 1), list_fraction=0.9))         # the room that the other run has needed
            other = {q for q in plain if not k[q] == plain[q]}
            self.assertEqual((other, set(k) - set(plain)), ({"name", "side", "engine_options"}, {"resume", "may_change", "allow_change"}))
            self.assertEqual(json.loads((self.d / f"out/sources/{run}.json").read_text())["file"], f.name)

    def test_gone_on_with_nothing_may_change(self):
        for run in ("s101_rough", "s101_low"):
            f = self.beds / f"{run}.part2.state_stopped_step_4000.npz"
            made_up_state(f, 4000, {}, [], colours=(8, 18, 1))
            code, k = self.go(run, dict(go_on_from=f.name), dict(colours=[9, 18, 1], list_fraction=0.7))
            self.assertEqual((code, k["resume"], k["may_change"], "allow_change" in k), (0, str(f), (), False))
            self.assertEqual((k["engine_options"]["n_colours"], k["engine_options"]["list_fraction"]), ((9, 18, 1), 0.9 if run == "s101_low" else 0.7))
            self.assertTrue(f.is_file())

    def test_a_branch_that_was_killed_before_it_left_a_state_leaves_the_other_run_again(self):
        f = self.beds / "s101_rough.part1.state_end_load_A.npz"
        made_up_state(f, 1000, schedule_at(self.schedule, 0), [self.part])
        (self.beds / "s101_low.part2.frames.jsonl").write_text("{}\n")
        s3.write(self.beds / "s101_low.json", dict(go_on_from=f.name))
        _, k = self.go("s101_low", dict(go_on_from=f.name))
        self.assertEqual((k["resume"], k["may_change"]), (str(f), ("side.a_shear",)))
        self.assertEqual(([q.name for q in self.beds.glob("s101_low*")], f.is_file()), ([], True))               # what it had written is put aside
        self.assertEqual(len(list((self.d / "out/put_aside").rglob("s101_low*.jsonl"))), 1)

    def test_how_it_ends(self):
        for answer, code in ((Stop("STAGE_TOO_SHORT: stage A: ..."), 5), (Stop("SERVO_TOO_FIRM: ..."), 2), (4, 4), (143, 143)):
            self.answer = answer
            self.assertEqual(self.go("s101_rough")[0], code)
            self.assertIn(str(answer) if isinstance(answer, Exception) else "made up", self.said)                # the lane reads the reason there

    def test_what_stands_around_the_engine(self):
        """Every start: the arithmetic is looked up, lost surface points are counted up to the share of the plan, the moment on the way is waited for, the bed is that of the run; and what stopped the
        engine ends the run."""
        with in_folder(self.d), mock.patch.multiple(rn, tools=lambda: ("eng", "tool"), keep_on_the_way=mock.DEFAULT, start=mock.Mock(return_value=3)) as around, \
                mock.patch.multiple(s3, arithmetic=mock.DEFAULT, count_lost=mock.DEFAULT) as host, mock.patch.object(rn.s4, "make_bed", mock.Mock(return_value="bed")) as make:
            s3.write(s3.RUN / "plan.json", self.p)
            spec = the_run(self.p, "s202_low_am025")
            rec = dict(run=spec["run"], spec=spec, engine_name=spec["run"], room={}, attempts=[1])
            s3.write(s3.OUT / "runs" / f"{spec['run']}.json", rec)
            self.assertEqual(rn.press(spec["run"]), 3)
            p = s3.plan()
            self.assertEqual((host["arithmetic"].call_args.args, host["count_lost"].call_args.args), (("eng",), ("eng", p["lost_share"])))
            self.assertEqual((around["keep_on_the_way"].call_args.args, make.call_args.args), (("tool", p, spec["run"]), ("eng", p, spec)))
            self.assertEqual(rn.start.call_args.args, ("eng", "tool", p, rec, "bed", {}))

    def test_more_room(self):
        rec = dict(room={})
        self.assertTrue(rn.more_room("COLOURS_NOT_ENOUGH: needed now AM 5, SE 19, PLATE 1; there 8, 18, 1", rec))
        self.assertEqual(rec["room"]["colours"], [8, 20, 1])
        self.assertTrue(rn.more_room("LIST_FULL: ...: list_fraction 0.80 at least, it was 0.5", rec))
        self.assertGreaterEqual(rec["room"]["list_fraction"], 0.8)


class OnTheWay(Temp):
    """The moment at 200 MPa.  The frames of a stand-in for the tool's engine go by."""

    def go(self, loads, stage="B", holding=False, there=False):
        target = self.d.resolve() / "out/marks/r.way_200MPa.npz"
        kept = []

        class ShearEngine:
            def __init__(self):
                self.bed, self.z_lid, self.steps, self.stage, self.upright, self.p_inside = "bed", 0.4, 0, stage, holding, None
                self.x = self.mx = types.SimpleNamespace(to_numpy=lambda: np.zeros(3))

            def frame(self):
                self.steps += 20
                self.p_inside = loads[self.steps // 20 - 1]
                return dict(steps=self.steps)
        tool = types.SimpleNamespace(ShearEngine=ShearEngine)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"of an earlier start") if there else target.unlink(missing_ok=True)
        with in_folder(self.d), mock.patch.object(rn, "keep_points", lambda p, bed, f, x, mx, z, step: kept.append((f, step))):
            rn.keep_on_the_way(tool, m.plan(), "r")
            sim = ShearEngine()
            self.assertEqual([sim.frame()["steps"] for _ in loads], [20 * (i + 1) for i in range(len(loads))])
        return [step for f, step in kept if f == target]

    def test_once_in_the_first_frame_that_has_it(self):
        self.assertEqual(self.go([0.1, 0.15, 0.199, 0.201, 0.19, 0.21, 0.3]), [80])
        self.assertEqual(self.go([0.1, 0.15, 0.2]), [60])
        self.assertEqual(self.go([0.1, 0.15, 0.2], there=True), [60])                                           # passed once more, after a cut: the way that counts is the last one

    def test_not_in_a_hold_and_not_on_the_way_to_the_first_load(self):
        self.assertEqual(self.go([0.1, 0.25], stage="A"), [])
        self.assertEqual(self.go([0.1, 0.25], holding=True), [])

    def test_a_moment_that_cannot_be_kept_costs_no_run(self):
        """The disk is full, or a reader stumbles, in the ninth hour: the frames go on, the log says so, and the reading tells that this moment is missing."""
        class ShearEngine:
            bed, z_lid, steps, stage, upright, p_inside = "bed", 0.4, 20, "B", False, 0.1
            x = mx = types.SimpleNamespace(to_numpy=lambda: np.zeros(3))
            frame = lambda self: dict(steps=self.steps)
        with in_folder(self.d), mock.patch.object(rn, "keep_points", mock.Mock(side_effect=OSError("no room"))) as keep, contextlib.redirect_stdout(io.StringIO()) as out:
            rn.keep_on_the_way(types.SimpleNamespace(ShearEngine=ShearEngine), m.plan(), "r")
            sim = ShearEngine()
            sim.frame()
            for sim.p_inside in (0.21, 0.22, 0.3):
                self.assertEqual(sim.frame(), dict(steps=20))
            self.assertEqual((keep.call_count, "NOT_KEPT" in out.getvalue()), (1, True))
            got = rn.moment(m.plan(), None, [], "r", "way", "way_200MPa", None)
        self.assertEqual(list(got), ["not_read"])
        self.assertTrue(rn.unread(dict(A=dict(x=1), way=got)))

    def test_a_start_from_beyond(self):
        self.assertEqual(self.go([0.25, 0.26], there=True), [])                                                 # kept by the start before
        self.assertEqual(self.go([0.202, 0.19, 0.21]), [20])                                                    # cut between two frames, nothing kept yet


@unittest.skipUnless(SCIPY, "the readers need SciPy")
class Between(Temp):
    """Two plates 3 cells thick and a bed of layers between them, in a box of 2 x 2 um on 8 cells per um: how much of every slice is solid is known."""

    def bed(self):
        cells, side, thick, high = 8, 2.0, 3 / 8, 4.0
        floor = 4 / cells / side
        rng, low = np.random.default_rng(1), lambda z: floor + (thick + z) / side
        z = np.concatenate([rng.uniform(0.0, 1.0, 400), rng.uniform(1.0, 3.0, 900), rng.uniform(3.0, 4.0, 200)])                          # lower quarter, inner half (1 to 3 um), upper quarter
        body = np.concatenate([np.zeros(400), np.ones(900), np.full(200, 2)]).astype(int)
        ball = np.array([[0.1, 0.2, 0.3], [0.2, 0.1, 0.9], [0.3, 0.4, 0.5]])
        face = lambda z: np.column_stack([rng.random((30, 2)), np.full(30, z)])
        mx = np.vstack([ball, ball, ball, face(floor), face(low(0.0)), face(low(high)), face(low(high) + thick / side)])
        at = lambda heights: np.column_stack([rng.random((len(heights), 2)), heights])
        x = np.vstack([at(low(z)), at(rng.uniform(floor, low(0.0), 50)), at(rng.uniform(low(high), low(high) + thick / side, 50))])
        plated = types.SimpleNamespace(lx_um=side, ly_um=side, dx=1 / (cells * side), z_floor=floor, materials=tuple(types.SimpleNamespace(name=q) for q in ("AM", "SE", "PLATE")),
                                       body=np.concatenate([body, np.full(50, 3), np.full(50, 4)]), mbody=np.concatenate([np.repeat([0, 1, 2], 3), np.full(60, 3), np.full(60, 4)]),
                                       body_curvature=np.array([1.0, 1.0, 1.0, 0.0, 0.0]), body_material=np.array([0, 1, 1, 2, 2]), body_pvol=np.array([0.01, 0.005, 0.02, 9.0, 9.0]) / side ** 3)
        return plated, x, mx, low(high) + thick / side

    def test_the_inner_half_of_the_bed_between_the_plates(self):
        plated, x, mx, z_lid = self.bed()
        got = rn.between_plates(plated, x, mx, z_lid)
        self.assertAlmostEqual(got["height_um"], 4.0, 9)
        self.assertAlmostEqual(got["inner_pct"], 100 * (1 - 900 * 0.005 / (2 * 2 * 2)), 9)                      # 4.5 um3 of SE in 8 um3
        self.assertAlmostEqual(got["whole_pct"], 100 * (1 - (400 * 0.01 + 900 * 0.005 + 200 * 0.02) / 16), 9)     # neither plate counts as solid, nor its room as pore

    def test_kept_and_found_again(self):
        plated, x, mx, z_lid = self.bed()
        with in_folder(self.d):
            f = s3.OUT / "marks/a.end_stage_B.npz"
            rn.keep_points(m.plan(), plated, f, x, mx, z_lid, 1234)
            with np.load(f, allow_pickle=False) as q:
                self.assertEqual((q["mx"].dtype, int(q["step"]), float(q["z_lid"])), (np.float32, 1234, z_lid))
                self.assertEqual(json.loads(str(q["told"])), json.loads(json.dumps(rn.between_plates(plated, x, mx, z_lid))))
            self.assertEqual([q.name for q in f.parent.iterdir()], [f.name])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What is said of a run
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Conditions(Temp):
    def test_open_until_the_twin_has_been_read(self):
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            low = made_up_run(p, "s101_low")
            high, smooth = made_up_run(p, "s101_high"), made_up_run(p, "s101_smooth")
            first = {q["run"]: s3.reading_of(q["run"])["conditions"] for q in (low, high, smooth)}
            self.assertEqual({k: (v["missed"], v["open"], v["twin_read"]) for k, v in first.items()},
                             dict(s101_low=([], ["1", "2"], False), s101_high=([], ["1", "2"], False), s101_smooth=([], ["2"], False)))
            self.assertEqual([(q["no"], q["what"][:6]) for q in first["s101_low"]["lines"] if q["met"] is None], [("1", "hold A"), ("2", "hold A"), ("2", "hold B")])
            self.assertEqual([(q["no"], q["what"][:6]) for q in first["s101_high"]["lines"] if q["met"] is None], [("2", "hold A"), ("1", "hold B"), ("2", "hold B")])
            rn.look_again(p)
            self.assertEqual(s3.reading_of("s101_low")["conditions"], first["s101_low"])                       # nothing new yet
            made_up_run(p, "s101_rough", reading=False, ledger="RUNNING")
            rn.look_again(p)
            self.assertEqual(s3.reading_of("s101_low")["conditions"], first["s101_low"])                       # pressed, but not read
            made_up_run(p, "s101_rough")
            self.assertEqual(s3.reading_of("s101_rough")["conditions"]["open"], [])
            rn.look_again(p)
            for q in (low, high, smooth):
                c = s3.reading_of(q["run"])["conditions"]
                self.assertEqual((c["missed"], c["open"], c["twin_read"]), ([], [], True), q["run"])
                self.assertEqual({v["no"] for v in c["lines"]}, set("0123456") if q["a_shear"] or q["b_shear"] else set("02356"))
                self.assertEqual(len([v for v in c["lines"] if "twin" in v["what"]]), {"s101_low": 3, "s101_high": 3, "s101_smooth": 2}[q["run"]])
            stamp = (s3.OUT / "readings/s101_low.json").stat().st_mtime_ns
            rn.look_again(p)
            self.assertEqual((s3.OUT / "readings/s101_low.json").stat().st_mtime_ns, stamp)                    # closed once and for all

    def test_a_load_that_sags_against_the_twin_alone(self):
        """4 % short while the lid moves: inside the 5 % of the load aimed at, outside the 3 % of the twin."""
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            rows, schedule = made_up_rows(the_run(p, "s101_low"), sag=0.04)
            made_up_run(p, "s101_low", rows=rows, schedule=schedule)
            self.assertEqual((s3.reading_of("s101_low")["conditions"]["missed"], s3.reading_of("s101_low")["conditions"]["open"]), ([], ["1", "2"]))
            made_up_run(p, "s101_rough")
            rn.look_again(p)
            self.assertEqual((s3.reading_of("s101_low")["conditions"]["missed"], s3.reading_of("s101_low")["conditions"]["open"]), (["1"], []))

    def test_the_twin_is_the_run_of_the_same_friction(self):
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            made_up_run(p, "s202_rough")
            made_up_run(p, "s202_low_mu00")
            rn.look_again(p)
            self.assertEqual(s3.reading_of("s202_low_mu00")["conditions"]["open"], ["1", "2"])
            made_up_run(p, "s202_rough_mu00")
            rn.look_again(p)
            self.assertEqual(s3.reading_of("s202_low_mu00")["conditions"]["open"], [])

    def test_what_nobody_could_look_at_is_missed(self):
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            rows, schedule = made_up_rows(the_run(p, "s101_low"))
            for q in schedule["stages"]:
                del q["load_end_gpa"]
            spec = made_up_run(p, "s101_low", rows=rows, schedule=schedule)
            self.assertEqual(s3.reading_of("s101_low")["conditions"]["missed"], ["0"])
            still = [dict(q, side_travel_um=[0.0, 0.0]) for q in rows]                                          # asked to shear, but the lid never went sideways
            schedule["stages"][0].update(done=True)
            made_up_run(p, "s101_low", rows=still, schedule=schedule)
            self.assertEqual(s3.reading_of("s101_low")["conditions"]["missed"], ["0", "1", "4"])
            made_up_run(p, "s101_low")
            for both, want in ((0, []), (2, ["6"]), (None, ["6"])):                                             # grains of AM from plate to plate; not counted
                self.assertEqual(rn.conditions_of(p, spec, both)["missed"], want)

    def test_the_rule_of_the_lid_at_rest_is_that_of_the_plan(self):
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            spec = made_up_run(p, "s101_rough")
            self.assertEqual(rn.conditions_of(p, spec, 0)["missed"], [])
            self.assertEqual(rn.conditions_of(m.plan(), spec, 0)["missed"], ["6"])                              # 60 frames are no 10,000 steps

    def test_read_while_the_other_run_still_writes(self):
        """The frames of a branch lie in part in the file of the run that it left, and that one may be writing its next line at this very moment."""
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            made_up_run(p, "s101_low")
            f = s3.BEDS / "s101_low.part1.frames.jsonl"
            whole, naps = f.read_text(), []
            f.write_text(whole + '{"steps": 9220, "sta')

            def nap(seconds):
                naps.append(seconds)
                f.write_text(whole) if len(naps) == 2 else None
            with mock.patch.object(rn.time, "sleep", nap):
                self.assertEqual(len(rn.rows_of("s101_low")[2]), 460)
                self.assertEqual(len(naps), 2)
                f.write_text("no frame at all\n")
                with self.assertRaises(ValueError):
                    rn.rows_of("s101_low")
            self.assertLess(len(naps), 8)

    def test_what_is_no_number(self):
        self.assertEqual(rn.plain(dict(a=math.nan, b=[1.0, math.inf, "x", None, (2, math.nan)], c=dict(d=True))), dict(a=None, b=[1.0, None, "x", None, [2, None]], c=dict(d=True)))


class Moment(Temp):
    """What the frames say of a moment: of the end of a hold the last stretch of it, of the one on the way those around it."""

    def go(self, key, what, step, frames, reader=lambda *a: dict(contacts=1)):
        p = small_plan()
        with in_folder(self.d), mock.patch.object(rn, "contacts_of", reader):
            f = s3.OUT / "marks" / f"r.{what}.npz"
            f.parent.mkdir(parents=True, exist_ok=True)
            np.savez(f, mx=np.zeros((4, 3), np.float32), z_lid=0.5, step=step, told=json.dumps(dict(inner_pct=11.0, height_um=10.0)))
            return rn.moment(p, None, frames, "r", key, what, None)

    def test_the_frames_of_each(self):
        frames, _ = made_up_rows(dict(a_shear=0.0, b_shear=0.0))
        for q in frames:
            q["am_share_inside"] = q["steps"] * 1e-4
        #  key, file, step; the first and the last of its frames: 1,000 steps before the end of a hold, 500 around the moment on the way
        for key, what, step, first, last in (("A", "end_stage_A", 7000, 6020, 7000), ("B", "end_stage_B", 9200, 8220, 9200), ("way", "way_200MPa", 7500, 7020, 8000)):
            got = self.go(key, what, step, frames)
            self.assertEqual((got["window"]["frames"], got["step"], got["inner_pct"], got["contacts"]), (50, step, 11.0, 1), key)
            self.assertAlmostEqual(got["window"]["share"], 0.5 * (first + last) * 1e-4)

    def test_frames_and_state_have_to_meet(self):
        frames, _ = made_up_rows(dict(a_shear=0.0, b_shear=0.0))
        for key, step in (("B", 9180), ("A", 7020)):
            with self.assertRaises(SystemExit) as no:
                self.go(key, f"end_stage_{key}", step, frames)
            self.assertIn("FRAMES_MISSING", str(no.exception))

    def test_contacts_that_cannot_be_read_cost_nothing_else(self):
        def reader(*a):
            raise ValueError("NOT_READ: the surface of grain 7 encloses 0.60 of its volume")
        got = self.go("B", "end_stage_B", 9200, made_up_rows(dict(a_shear=0.0, b_shear=0.0))[0], reader)
        self.assertEqual((got["inner_pct"], got["not_read"][:8], rn.unread(got)), (11.0, "NOT_READ", True))

    def test_a_reading_that_is_there_is_not_made_again(self):
        """Its job was cut down between the reading and the last word of the lane."""
        p = small_plan("s101_rough")
        with in_folder(self.d), mock.patch.object(rn, "tools", mock.Mock(side_effect=AssertionError("asked for the engine"))):
            s3.write(s3.RUN / "plan.json", p)
            made_up_run(p, "s101_rough")
            self.assertEqual(rn.press("s101_rough"), 0)
            (s3.OUT / "readings/s101_rough.json").unlink()
            with self.assertRaises(AssertionError):
                rn.press("s101_rough")


class Readers(Temp):
    """What is asked of the two readers and what is kept of their answers.  Stand-ins with answers that can be told apart; the readers themselves have their own tests."""
    given = dict(points_um=np.zeros((4, 3)), body=np.zeros(4, int), is_am=np.array([True]), cell_um=0.125, floor_um=0.5, lid_um=10.5)

    def test_contacts(self):
        ball = lambda kind, floor, lid: dict(kind=kind, touches_floor_um2=floor, touches_lid_um2=lid, free=10.0)
        asked = []

        def read(also, **k):
            asked.append((also, k["lid_um"]))
            pairs = [dict(a=0, b=54, kind="AM-SE", area_um2=0.25, line_um=[1.0, -2.0, 0.5]), dict(a=54, b=60, kind="SE-SE", area_um2=0.125, line_um=[0.0, 0.25, -1.0])]
            return dict(contacts=1, area_um2=2, surface_um2=3, coverage=0.2, normals=4, centres=5, deep_points=6, left_behind=7, left_behind_touching=8, pairs=pairs,
                        area_at_um2={"0.4": "within 50", "0.8": "within 100"}, grains=[ball("AM", 0.1, 0.2), ball("AM", 0.1, 0.0), ball("AM", 0.0, 0.3), ball("SE", 0.1, 0.1)])
        reader = types.SimpleNamespace(balls_of=lambda plated, mx, z: (None, dict(self.given)), read=read, free=lambda g: g["free"])
        with in_folder(self.d), mock.patch.dict(sys.modules, suyoung_3d_contact_area=reader):
            got = rn.contacts_of(m.plan(), None, None, 0.5, "r", "end_stage_B", self.d / "ask.npz")
            self.assertEqual((s3.OUT / "pairs/r.end_stage_B.csv").read_text(), "a,b,kind,area_um2,x_um,y_um,z_um\n0,54,AM-SE,0.25,1,-2,0.5\n54,60,SE-SE,0.125,0,0.25,-1\n")
        self.assertEqual(asked, [((0.4, 0.8), 10.5)])                                                           # 50 and 100 nm in cells of 125
        self.assertEqual((got["area_nearer_than_um2"], got["am_free_um2"], got["am_at_both_plates"], got["floor_um"], got["lid_um"], got["left_behind"]),
                         ({"50 nm": "within 50", "100 nm": "within 100"}, 30.0, 1, 0.5, 10.5, 7))
        with np.load(self.d / "ask.npz") as q:
            self.assertEqual((set(q.files), float(q["cell_um"])), (set(self.given), 0.125))

    def test_flow(self):
        np.savez(self.d / "ask.npz", **self.given)
        asked = []

        def read(voxel, axes, carriers, **k):
            asked.append((voxel, axes, carriers, type(k["cell_um"]), k["points_um"].shape))
            a = dict(f_x=0.1, f_y=0.2, f_z=0.6, f_z_inside=0.7, f_z_inner=0.8, other=9)
            full = dict(part=0.5, part_inside=0.6, connected=0.9)
            return dict(carriers={"SE": dict(full, answers=[a]), "AM": dict(full, answers=[dict(a, f_y=None, not_read=dict(y="stuck"))])})
        with in_folder(self.d), mock.patch.dict(sys.modules, suyoung_3d_transport=types.SimpleNamespace(read=read)):
            self.assertEqual(rn.flow(m.plan(), str(self.d / "ask.npz"), str(self.d / "said.json")), 0)
        got = json.loads((self.d / "said.json").read_text())
        self.assertEqual(asked, [(0.5, "xyz", ("SE",), float, (4, 3)), (1.0, "xyz", ("AM",), float, (4, 3))])   # 62.5 and 125 nm
        self.assertAlmostEqual(got["SE"].pop("f_mean"), 0.3)
        self.assertEqual(got["SE"], dict(f_x=0.1, f_y=0.2, f_z=0.6, f_z_inside=0.7, f_z_inner=0.8, part=0.5, part_inside=0.6, connected=0.9))
        self.assertEqual((got["AM"]["f_mean"], got["AM"]["f_y"], got["AM"]["not_read"], rn.unread(got)), (None, None, dict(y="stuck"), True))


class Sideways(unittest.TestCase):
    def test_force_speed_and_part(self):
        spec = dict(a_shear=1.0, b_shear=0.0)
        frames, _ = made_up_rows(spec)
        rows = [dict(q, way_um=q["side_travel_um"][0]) for q in frames]
        got = rn.sideways(frames, rows, "A")
        self.assertEqual(got["frames"], 40)
        self.assertAlmostEqual(got["lid_over_load"], 0.05)
        self.assertAlmostEqual(got["floor_over_load"], -0.05)
        self.assertEqual([round(q, 9) for q in got["layers_over_lid"]], [round(0.1 * k, 9) for k in range(8)])
        self.assertEqual((round(got["at_limit_lid"], 9), round(got["at_limit_floor"], 9)), (0.1, 0.2))
        self.assertIsNone(rn.sideways(frames, rows, "B"))


SECRET = (37.731, 0.91827, 0.01928, 0.55443)


def with_results(p, run, shift=0.0):
    """Made-up results with numbers that can be told apart from everything else on the screen."""
    a, b, c, d = (q + shift for q in SECRET)
    spec = the_run(p, run)
    return dict(inner_pct=a, conditions=rn.conditions_of(p, spec, 0),
                at=dict(B=dict(am_at_both_plates=0, inner_pct=a, coverage=c, window=dict(share=b), flow=dict(SE=dict(f_mean=d, f_z=d)), area_um2={"SE-SE": 1e3 * b})))


class Screen(Temp):
    def test_the_same_whatever_was_read_of_the_beds(self):
        """Nothing about porosity, contacts, loads or conduction of any run, and nothing that compares two: with other results (all alike, rising from run to run, falling) the screen and the last word
        are the same, letter by letter."""
        p, screens = small_plan(), []
        for shift in (0.0, 1.0, -1.0):
            with in_folder(self.d / f"{shift:g}"):
                s3.write(s3.RUN / "plan.json", p)
                for i, q in enumerate(p["walk"]["runs"]):
                    made_up_run(p, q["run"])
                    s3.write(s3.OUT / "readings" / f"{q['run']}.json", dict(s3.reading_of(q["run"]), **with_results(p, q["run"], shift * i)))
                rn.look_again(p)
                w = rn.walk(p, rn.seen_so_far())
                self.assertEqual(w["ending"], "READ")
                screens.append(said(rn.status) + rn.meaning(p, w))
        self.assertEqual(screens, [screens[0]] * 3)
        for q in SECRET:
            self.assertNotIn(f"{q:g}"[:5], screens[0])
        self.assertEqual(screens[0].count("다 됨 · 조건 모두 넘음"), 16)
        self.assertIn("다 돌았음 — 읽어도 되는 런 16 / 16", screens[0])
        self.assertIn("더 시작할 런이 없다 → collect", screens[0])

    def test_conditions_and_hours(self):
        p = small_plan()
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            first = said(rn.status).splitlines()
            self.assertIn("런 16 개 — 다 됨 0 · 도는 중 0", first[0])
            self.assertEqual(first[1], "  · 충전 101 · ③ 거친 판 · 밀지 않음 — 차례를 기다림 · 약 10.0 시간")
            self.assertEqual(first[2], "  · 충전 101 · ② 100 MPa 에서 전단 1 — 기다림 (③ 이 100 MPa 에 닿으면 갈라져 나온다) · 약 8.7 시간")
            self.assertEqual(first[3], "  · 충전 101 · ④ 300 MPa 에서 전단 0.1 — 기다림 (③ 이 300 MPa 에 닿으면 갈라져 나온다) · 약 1.0 시간")
            self.assertRegex(first[17], r"누르는 데 12[67] 시간 \+ 읽는 데 5 시간 = 카드 하나면 131 · 둘이면 66 시간쯤")               # 126.5
            rows, schedule = made_up_rows(the_run(p, "s101_low"), sag=0.06, rest=0.03)
            made_up_run(p, "s101_low", rows=rows, schedule=schedule)
            made_up_run(p, "s101_smooth")
            text = said(rn.status)
            self.assertIn("⚠ 충전 101 · ② 100 MPa 에서 전단 1 — 다 됨 · 넘지 못한 조건 ①②⑥ · 짝 (③) 이 끝나야 보는 것 ①②\n", text)
            self.assertIn("충전 101 · ① 미끄러운 판 — 다 됨 · 나머지 조건은 넘음 · 짝 (③) 이 끝나야 보는 것 ②\n", text)
            made_up_run(p, "s101_rough")
            text = said(rn.status)                                                                              # the screen looks again by itself
            self.assertIn("✅ 충전 101 · ① 미끄러운 판 — 다 됨 · 조건 모두 넘음\n", text)
            self.assertIn("넘지 못한 조건 ①②⑥\n", text)
            s3.write(s3.OUT / "readings/s101_rough.json", dict(s3.reading_of("s101_rough"), at=dict(B=dict(am_at_both_plates=0, flow=dict(not_read="x")))))
            self.assertIn("⚠ 읽지 못한 값이 있음", said(rn.status))
            s3.write(s3.OUT / "plan.sha256", "another\n")
            self.assertIn("다른 계획", said(rn.status))

    def test_runs_that_broke_down(self):
        p = small_plan("s101_rough", "s101_low", "s101_high", "s101_smooth")
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            made_up_run(p, "s101_smooth")
            made_up_run(p, "s101_low")
            made_up_run(p, "s101_rough", status="SURFACE_POINTS_LOST: 9 of 9", reading=False, ledger="FAILED")
            s3.write(s3.OUT / "runs/s101_rough.json", dict(s3.ledger("s101_rough"), why="SURFACE_POINTS_LOST: 9 of 9 · some more"))
            text = said(rn.status)
            self.assertIn("⛔ 충전 101 · ③ 거친 판 · 밀지 않음 — 스스로 멈춤 (다시 하지 않는다) — SURFACE_POINTS_LOST: 9 of 9\n", text)
            self.assertIn("⛔ 충전 101 · ④ 300 MPa 에서 전단 0.1 — 돌리지 않는다 (갈라져 나올 ③ 이 멈췄다)\n", text)
            self.assertIn("짝 (③) 이 멈춰서 볼 수 없는 것 ②", text)
            self.assertIn("끝: 보류 — 읽어도 되는 런 0 / 4", text)
            self.assertIn("스스로 멈춘 런: 충전 101 · ③", text)

    def test_the_rule_for_a_load_that_sagged(self):
        p = small_plan("s101_rough", "s101_low")
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            rows, schedule = made_up_rows(the_run(p, "s101_low"), sag=0.06)
            made_up_run(p, "s101_rough")
            made_up_run(p, "s101_low", rows=rows, schedule=schedule)
            self.assertIn("옆 속도를 절반으로, 짝과 함께 한 번 다시", rn.meaning(p, rn.walk(p, rn.seen_so_far())))

    def test_how_far_a_run_is(self):
        """From its newest frame, and from where the piece at hand began."""
        p = small_plan()
        steps, pace = p["time"]["steps"], 0.1
        with in_folder(self.d):
            s3.write(s3.RUN / "plan.json", p)
            for run, parts in (("s101_rough", [dict(run="s101_rough", first_step=1)]), ("s101_low", [dict(run="s101_rough", first_step=1), dict(run="s101_low", first_step=47001)])):
                spec = the_run(p, run)
                s3.write(s3.OUT / "runs" / f"{run}.json", dict(run=run, spec=spec, status="RUNNING", failed=0, engine_name=run, room={}, attempts=[dict(log="x.log")], states=[]))
                self.assertEqual(rn.progress(p, spec, pace), ("준비 중 (침대 놓기 · 셈 준비)", rn.hours_of(p, spec, pace)))
                s3.write(s3.BEDS / f"{run}.json", dict(status="RUNNING", parts=parts))
            put = lambda run, **k: (s3.BEDS / f"{run}.part2.frames.jsonl").write_text(json.dumps(dict(dict(stage="A", phase="load", steps=20, side_v=[0.0, 0.0]), **k)) + "\n" + '{"stage": "B", "pha')
            left = lambda run: rn.progress(p, the_run(p, run), pace)
            put("s101_rough", steps=6800)
            self.assertEqual(left("s101_rough"), ("100 MPa 까지 누르는 중 · 6,800 걸음", (sum(steps) - 6800) * 0.1 / 3600))
            made_up_state(s3.BEDS / "s101_rough.part2.state_end_load_A.npz", 47000, {}, [])
            put("s101_rough", phase="hold", steps=47000 + 2000)
            self.assertAlmostEqual(left("s101_rough")[1], (sum(steps[1:]) - 2000) * 0.1 / 3600)
            put("s101_low", phase="hold", steps=47000 + 2000, side_v=[0.1, 0.0])
            words, hours = left("s101_low")
            self.assertEqual(words, "100 MPa 에서 머무는 중 (옆으로 민다) · 49,000 걸음")
            self.assertAlmostEqual(hours, (sum(steps[1:]) - 2000) * 0.1 / 3600)
            made_up_state(s3.BEDS / "s101_rough.part2.state_end_load_B.npz", 320000, {}, [])
            put("s101_rough", stage="B", phase="hold", steps=320000 + steps[3] - 3600)
            self.assertEqual(left("s101_rough")[0], f"300 MPa 에서 머무는 중 · {320000 + steps[3] - 3600:,} 걸음")
            self.assertAlmostEqual(left("s101_rough")[1], 0.1)
            put("s101_rough", stage="B", phase="hold", steps=320000 + 2 * steps[3])
            self.assertEqual(left("s101_rough")[1], 0.0)
            (s3.OUT / "logs").mkdir()
            (s3.OUT / "logs/x.log").write_text("".join(f"hold step {n} height 10.0 um lid 0.1 floor 0.1 GPa unsolved 0 painted 3 {s} s/step\n" for n, s in ((20, 9.0), (1020, 0.2))))
            put("s101_rough", stage="B", phase="hold", steps=320000 + steps[3] - 3600)
            self.assertAlmostEqual(left("s101_rough")[1], 0.2)                                                  # as fast as it really goes
            (s3.BEDS / "s101_rough.part10.frames.jsonl").write_text("")                                         # gone on with a moment ago: what the part before has said still holds
            self.assertAlmostEqual(left("s101_rough")[1], 0.2)
            s3.write(s3.BEDS / "s101_rough.json", dict(status="OK", parts=[]))
            self.assertIn("읽는 중", left("s101_rough")[0])
            self.assertEqual(rn.pace_of(p), 0.1)
            s3.write(s3.OUT / "clock/a.1.json", dict(steps=1000, s_per_step=0.2))
            s3.write(s3.OUT / "clock/b.1.json", dict(steps=3000, s_per_step=0.12))
            s3.write(s3.OUT / "clock/c.1.json", dict(steps=20, s_per_step=9.0))                                 # too short to tell
            self.assertAlmostEqual(rn.pace_of(p), 0.14)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# What stays
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class States(Temp):
    def put(self, run, *more):
        s3.BEDS.mkdir(parents=True, exist_ok=True)
        for what in (*(f"end_{q}" for q in rn.ENDS), "step_100", *more):
            (s3.BEDS / f"{run}.part1.state_{what}.npz").write_bytes(what.encode())
        (s3.BEDS / f"{run}.part1.state_step_200.npz.tmp").write_bytes(b"half")
        (s3.BEDS / f"{run}.part1.frames.jsonl").write_text("{}\n")
        s3.write(s3.BEDS / f"{run}.json", dict(status="OK", go_on_from=f"{run}.part1.state_{more[0] if more else 'end_stage_B'}.npz"))

    def left(self, run):
        return sorted(f.name.split(".state_")[1].removesuffix(".npz") for f in s3.BEDS.glob(f"{run}.*state*"))

    def over(self, run, status, **k):
        s3.write(s3.OUT / "runs" / f"{run}.json", dict(run=run, engine_name=run, status=status, failed=int(status == "FAILED"), states=k.get("states", []), room={}, attempts=[]))

    def test_after_a_run(self):
        p = m.plan()
        with in_folder(self.d):
            for run, want in (("s101_rough", ["end_load_A", "end_load_B", "end_stage_B"]), ("s101_low", ["end_stage_B"]), ("s101_smooth", ["end_stage_B"]),
                              ("s202_rough_mu00", ["end_load_A", "end_stage_B"])):
                self.put(run)
                kept = rn.tidy(p, the_run(p, run), run, "DONE")
                self.assertEqual(self.left(run), want, run)
                self.assertEqual(kept, [dict(file=f"{run}.part1.state_{q}.npz", bytes=len(q), sha256=hashlib.sha256(q.encode()).hexdigest()) for q in want])
                self.assertTrue((s3.BEDS / f"{run}.part1.frames.jsonl").is_file())
            self.put("s101_high", "stopped_step_300")
            rn.tidy(p, the_run(p, "s101_high"), "s101_high", "FAILED")
            self.assertEqual(self.left("s101_high"), ["end_stage_B", "stopped_step_300"])                       # of a run that broke down the last one

    def test_the_states_for_the_branches_go_when_nobody_asks_for_them(self):
        p = m.plan()
        both = ["end_load_A", "end_load_B", "end_stage_B"]
        for steps in ((("s101_rough", "RUNNING", both), ("s101_low", "RUNNING", both), ("s101_rough", "DONE", both), ("s101_low", "CUT", both), ("s101_low", "DONE", both[1:]),
                       ("s101_high", "CRASHED", both[1:]), ("s101_high", "FAILED", both[2:])),
                      (("s101_low", "DONE", both), ("s101_high", "DONE", both), ("s101_rough", "RUNNING", both), ("s101_rough", "DONE", both[2:]))):
            with in_folder(self.d / steps[0][0]):
                self.put("s101_rough")
                rn.tidy(p, the_run(p, "s101_rough"), "s101_rough", "DONE")
                for run, status, want in steps:
                    self.over(run, status, states=[dict(file=f"s101_rough.part1.state_{q}.npz") for q in both] if run == "s101_rough" else [])
                    rn.give_back(p)
                    self.assertEqual(self.left("s101_rough"), want, (run, status))
                self.assertEqual([q["file"] for q in s3.ledger("s101_rough")["states"]], ["s101_rough.part1.state_end_stage_B.npz"])

    def test_of_a_run_that_broke_down(self):
        """Branches that have not begun never will; one that is on its way keeps what it may need."""
        p = m.plan()
        with in_folder(self.d):
            self.put("s101_rough", "stopped_step_300")
            (s3.BEDS / "s101_rough.part1.state_end_stage_B.npz").unlink()
            rn.tidy(p, the_run(p, "s101_rough"), "s101_rough", "FAILED")
            self.over("s101_rough", "FAILED")
            self.over("s101_low", "RUNNING")
            rn.give_back(p)
            self.assertEqual(self.left("s101_rough"), ["end_load_A", "stopped_step_300"])
            self.over("s101_low", "DONE")
            rn.give_back(p)
            self.assertEqual(self.left("s101_rough"), ["stopped_step_300"])

    def test_the_last_state_of_a_run_that_broke_down_in_its_hold(self):
        p = m.plan()
        with in_folder(self.d):
            self.put("s101_rough", "end_load_A")
            for q in ("end_stage_A", "end_load_B", "end_stage_B", "step_100"):
                (s3.BEDS / f"s101_rough.part1.state_{q}.npz").unlink()
            rn.tidy(p, the_run(p, "s101_rough"), "s101_rough", "FAILED")
            self.over("s101_rough", "FAILED")
            rn.give_back(p)
            self.assertEqual(self.left("s101_rough"), ["end_load_A"])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The runner itself
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

LAUNCH = '''from pathlib import Path
import sys
sys.path.insert(0, {here!r})
sys.argv = [q for q in sys.argv if not q == "--selftest"]
import suyoung_3d_stage5_shear_run as rn
import test_suyoung_3d_stage5_shear as t
rn.DOOR = lambda p, name: rn.s3.write(rn.s3.OUT / "plan.sha256", rn.s3.sha256(rn.s3.RUN / "plan.json") + chr(10)) or []


def press(run):
    return t.stand_in_press(run)


rn.MINE = tuple(press if f.__name__ == "press" else f for f in rn.MINE)
sys.exit(rn.main(Path(__file__).resolve().parent))
'''


class Lanes(Temp):
    """Several lanes in one folder; only 'press' is a stand-in, and the door stands open."""

    def prepare(self, *runs, **answers):
        self.run_ = self.d / "run"
        (self.run_ / "logs").mkdir(parents=True)
        (self.run_ / "s3_run.py").write_text(LAUNCH.format(here=str(HERE)), encoding="utf-8")
        (self.run_ / "plan.json").write_text(json.dumps(small_plan(*runs)), encoding="utf-8")
        (self.run_ / "answers.json").write_text(json.dumps(dict(dict(seconds=0.4, reading=0.0, breaks={}, holds={}, sags={}), **answers)))

    def start(self, *words):
        q = subprocess.Popen([sys.executable, "-B", "s3_run.py", *words], cwd=self.run_, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.addCleanup(lambda: (q.poll() is None and os.killpg(q.pid, signal.SIGKILL), q.wait(), q.stdout.close()))
        return q

    def call(self, *words):
        q = self.start(*words)
        return q.communicate(timeout=120)[0], q.returncode

    def pressed(self):
        """[(time, run, what it did)]"""
        f = self.run_ / "pressed.txt"
        return [(float(t), run, what) for t, run, what in (q.split(" ", 2) for q in (f.read_text().splitlines() if f.is_file() else []))]

    def until(self, what, seconds=60):
        t0 = time.monotonic()
        while not what():
            self.assertLess(time.monotonic() - t0, seconds)
            time.sleep(0.02)

    def item(self, run):
        return json.loads((self.run_ / f"out/runs/{run}.json").read_text())

    def states(self):
        return sorted(f.name for f in (self.run_ / "out/beds").glob("*.npz"))

    def test_two_lanes(self):
        """The list in its order; a branch begins as soon as its state is there, while the other run still goes on, and never before; every run once; in the end one state of each."""
        runs = ("s101_rough", "s101_low", "s101_high", "s101_smooth", "s202_rough_mu00", "s202_low_mu00")
        self.prepare(*runs, seconds=1.5, holds=dict(s101_rough=49, s202_rough_mu00=455))                         # just before the end of its first load; just before its own end
        a, begun = self.start("lane", "1"), lambda run: any(r == run and what.startswith("begins") for _, r, what in self.pressed())
        self.until(lambda: begun("s101_rough"))
        b = self.start("lane", "2")
        #  the second lane passes over the branches that may not start yet; the last branch begins while the other run still goes on
        for run, other in (("s101_smooth", "s101_rough"), ("s202_low_mu00", "s202_rough_mu00")):
            self.until(lambda: begun(run))
            (self.run_ / f"go.{other}").touch()
        said_ = [q.communicate(timeout=120)[0] for q in (a, b)]
        self.assertEqual((a.returncode, b.returncode), (0, 0), said_)
        did = self.pressed()
        begins = {run: t for t, run, what in did if what.startswith("begins")}
        self.assertEqual((sorted(begins), sum(what.startswith("begins") for _, _, what in did)), (sorted(runs), len(runs)))
        when = {(run, what.split(" ")[-1]): t for t, run, what in did if what.startswith("passes") or what == "read"}
        for run, other, load in (("s101_low", "s101_rough", "A"), ("s101_high", "s101_rough", "B"), ("s202_low_mu00", "s202_rough_mu00", "A")):
            self.assertGreater(begins[run], when[other, f"load_{load}"])
        self.assertLess(begins["s202_low_mu00"], when["s202_rough_mu00", "stage_B"])
        self.assertEqual(sorted(begins, key=begins.get)[:3], ["s101_rough", "s101_smooth", "s101_low"])
        self.assertEqual(self.states(), sorted(f"{run}.part{1 if '_rough' in run or '_smooth' in run else 2}.state_end_stage_B.npz" for run in runs))
        for run in runs:
            q = json.loads((self.run_ / f"out/readings/{run}.json").read_text())
            self.assertEqual(q["state"]["sha256"], hashlib.sha256((self.run_ / "out/beds" / q["state"]["file"]).read_bytes()).hexdigest())
        text, code = self.call("status")
        self.assertEqual((code, text.count("조건 모두 넘음")), (0, len(runs)), text)                             # the frames of a branch: up to its state those of the other run
        text, code = self.call("over")
        self.assertEqual((code, text.strip()), (0, "다 돌았음 — 읽어도 되는 런 6 / 6"))

    def test_a_lane_that_finds_nothing_else_waits(self):
        """Two runs, two lanes: the second one has nothing to do but a branch whose state is still to come.  It waits, says so, and begins as soon as the state is there, long before the other run is
        over."""
        self.prepare("s202_rough_mu00", "s202_low_mu00", seconds=4.0, holds=dict(s202_rough_mu00=49))             # one frame before the end of its first load
        a = self.start("lane", "1")
        self.until(lambda: self.pressed())
        b, note = self.start("lane", "2"), self.run_ / "out/lanes/2.json"
        self.until(lambda: note.is_file() and json.loads(note.read_text())["status"] == "WAITING")
        self.assertIn("다른 카드가 끝나야 다음 런이 정해진다: 충전 202 · ③", json.loads(note.read_text())["why"])
        text, _ = self.call("status")
        self.assertIn("기다림 (③ 이 100 MPa 에 닿으면 갈라져 나온다)", text)
        self.assertIn("카드 줄 2 (job None): 기다리는 중", text)
        self.assertIsNone(b.poll())
        (self.run_ / "go.s202_rough_mu00").touch()
        said_ = [q.communicate(timeout=120)[0] for q in (a, b)]
        self.assertEqual((a.returncode, b.returncode), (0, 0), said_)
        when = {(run, what): t for t, run, what in self.pressed()}
        self.assertTrue(0.0 < when["s202_low_mu00", "begins 50"] - when["s202_rough_mu00", "passes load_A"] < 2.0)
        self.assertLess(when["s202_low_mu00", "begins 50"], when["s202_rough_mu00", "passes stage_A"])
        self.assertEqual({q: self.item(q)["attempts"][0]["claim"] for q in ("s202_rough_mu00", "s202_low_mu00")}, dict(s202_rough_mu00=1, s202_low_mu00=1))

    def test_cut_and_gone_on(self):
        """A lane alone is cut in the rough run, then in the branch: both go on from where they stood, nothing is done twice."""
        self.prepare("s101_rough", "s101_low", "s101_high", seconds=2.0)
        for run in ("s101_rough", "s101_low"):
            lane = self.start("lane", "1")
            self.until(lambda: any(r == run and w.startswith("begins") for _, r, w in self.pressed()))
            time.sleep(0.5)
            os.kill(lane.pid, signal.SIGTERM)
            text = lane.communicate(timeout=60)[0]
            self.assertEqual((lane.returncode, self.item(run)["status"]), (s3.CUT, "CUT"), text)
            text, _ = self.call("status")
            self.assertIn("끊김 — 멈춘 데서 이어 간다", text)
        text, code = self.call("lane", "1")
        self.assertEqual(code, 0, text)
        begins = {}
        for _, run, what in self.pressed():
            if what.startswith("begins"):
                begins.setdefault(run, []).append(int(what.split()[1]))
        self.assertEqual({k: len(v) for k, v in begins.items()}, dict(s101_rough=2, s101_low=2, s101_high=1))
        self.assertEqual((begins["s101_rough"][0], begins["s101_low"][0], begins["s101_high"]), (0, 50, [400]))
        self.assertTrue(begins["s101_rough"][1] > 0 and begins["s101_low"][1] > 50, begins)
        for run, n in (("s101_rough", 460), ("s101_low", 460), ("s101_high", 460)):                             # no frame twice, none missing
            rows = rd.run_of(self.run_ / f"out/beds/{run}.json")[2]
            self.assertEqual([q["steps"] for q in rows], [20 * (i + 1) for i in range(n)], run)
        self.assertEqual([re.sub(r"\.part\d+\.state_", " ", q) for q in self.states()], [f"{run} end_stage_B.npz" for run in ("s101_high", "s101_low", "s101_rough")])

    def test_a_run_that_breaks_down(self):
        """The rough run stops in the second pressing: its branch that has begun goes to its end, the other one never starts, and no lane waits for what will not come."""
        self.prepare("s101_rough", "s101_low", "s101_high", breaks=dict(s101_rough=380), holds=dict(s101_rough=379, s101_low=455), seconds=1.0)
        a = self.start("lane", "1")
        self.until(lambda: self.pressed())
        b = self.start("lane", "2")
        self.until(lambda: any(run == "s101_low" for _, run, _ in self.pressed()))
        (self.run_ / "go.s101_rough").touch()
        self.until(lambda: self.item("s101_rough")["status"] == "FAILED")
        self.assertEqual(a.wait(timeout=60), 0)                                                                 # nothing is left for it, although the branch still goes on
        self.assertIn("s101_rough.part1.state_end_load_A.npz", self.states())                                   # that one may still need it
        (self.run_ / "go.s101_low").touch()
        said_ = [q.communicate(timeout=120)[0] for q in (a, b)]
        self.assertEqual(b.returncode, 0, said_)
        self.assertEqual({q: self.item(q)["status"] for q in ("s101_rough", "s101_low")}, dict(s101_rough="FAILED", s101_low="DONE"))
        self.assertFalse((self.run_ / "out/runs/s101_high.json").exists())
        text, code = self.call("over")
        self.assertEqual(code, 0)
        for words in ("보류 — 읽어도 되는 런 0 / 3", "짝 (③) 이 멈춰서 볼 수 없는 것 ①②", "스스로 멈춘 런: 충전 101 · ③", "돌리지 않은 런: 충전 101 · ④"):
            self.assertIn(words, text)
        self.assertEqual(self.states(), ["s101_low.part2.state_end_stage_B.npz", "s101_rough.part1.state_stopped_step_7600.npz"])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The door, the tar file
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class CardTests(unittest.TestCase):
    """The door asks the tool for the known answers, once, and presses nothing after a wrong one."""

    def go(self, d, says, code=0, bad=(), **change):
        run = Path(d)
        (run / "code").mkdir(exist_ok=True)
        (run / "code/try.py").write_text(f"import os, sys\nopen('calls', 'a').write(' '.join(sys.argv[1:] + [os.environ['TI_FAST_MATH']]) + ';')\nprint({says!r})\nsys.exit({code})\n")
        p = dict(m.plan(), card_tests=dict(script="try.py", where="cuda", tests=21, names=["A", "B"]), **change)
        (run / "plan.json").write_text(json.dumps(p))
        with in_folder(run), mock.patch.object(rn, "DOOR", lambda p, name: list(bad)), contextlib.redirect_stdout(io.StringIO()):
            out = rn.door(p, "a")
        calls = run / "calls"
        return out, calls.read_text().count(";") if calls.is_file() else 0

    def test_once_and_only_when_all_is_right(self):
        good = "x\nON cuda: 21 tests, 0 wrong numbers, 0 crashes, 77 s"
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.go(d, good, bad=["one card too few"]), (["one card too few"], 0))      # the door of stage 3 comes first
            wrong = (("ON cuda: 21 tests, 1 wrong numbers, 0 crashes, 77 s", 1), ("ON cuda: 21 tests, 0 wrong numbers, 1 crashes, 77 s", 0), ("ON cuda: 20 tests, 0 wrong numbers, 0 crashes, 7 s", 0),
                     ("ON cpu2: 21 tests, 0 wrong numbers, 0 crashes, 7 s", 0), (good, 1), ("", 0))
            for says, code in wrong:
                bad, _ = self.go(d, says, code)
                self.assertEqual(len(bad), 1, says)
                self.assertIn("아는 답을 내지 못함", bad[0])
                self.assertFalse((Path(d) / "out/card_tests.json").exists())
            self.assertEqual(self.go(d, good), ([], len(wrong) + 1))
            self.assertEqual((Path(d) / "calls").read_text().split(";")[0], "cuda A B 0")                       # with the arithmetic of the runs
            self.assertEqual(json.loads((Path(d) / "out/card_tests.json").read_text())["seconds"], 77)
            self.assertIn("21 tests", (Path(d) / "out/card_tests/a.txt").read_text())
            self.assertEqual(self.go(d, "nothing", 1), ([], len(wrong) + 1))                                    # known already
            self.assertEqual(self.go(d, "nothing", 1, pool_gb=20)[1], len(wrong) + 2)                           # another plan: asked again

    def test_the_block_brings_what_it_asks_for(self):
        p = m.plan()
        text = (ROOT / p["card_tests"]["script"]).read_text(encoding="utf-8")
        names = re.search(r"^NAMES = (\[.*?\])$", text, re.M | re.S).group(1)
        tests, count = (ROOT / "scripts/test_suyoung_3d_shear_dev.py").read_text(encoding="utf-8"), 0
        for q in json.loads(names):
            body = re.search(rf"^class {q.split('.')[0]}\(.*?(?=^class |^MUTANTS|\Z)", tests, re.M | re.S).group(0)
            found = re.findall(r"^    def (test_\w+)", body, re.M)
            count += len(found) if "." not in q else found.count(q.split(".")[1])
        self.assertEqual(count, p["card_tests"]["tests"])
        self.assertIn(f"ON cuda: {count} tests, 0 wrong numbers, 0 crashes", DRAFT.read_text(encoding="utf-8"))
        pins = dict(reversed(q.split("  code/")) for q in re.findall(r"^[0-9a-f]{64}  code/.*$", CARD_CHECK.read_text(encoding="utf-8"), re.M))
        self.assertEqual(pins, {k: p["code"]["files"][k] for k in pins})                                        # what the card check looks at is what the runs take


class Pack(Temp):
    def fill(self, p):
        s3.write(s3.RUN / "plan.json", p)
        for q in p["walk"]["runs"]:
            made_up_run(p, q["run"])
            for what in rn.ENDS:
                (s3.BEDS / f"{q['run']}.part1.state_end_{what}.npz").write_bytes(b"a state")
            (s3.OUT / "marks").mkdir(exist_ok=True)
            for what in rn.moments(p, q).values():
                np.savez(s3.OUT / "marks" / f"{q['run']}.{what}.npz", mx=np.zeros((5, 3), np.float32))
        np.save(s3.OUT / "marks/s101_c8_0_0.npy", np.zeros(3))
        s3.write(s3.RUN / "jobs.txt", "990001 1 t -\n")

    def test_what_is_in_it(self):
        p = small_plan("s101_rough", "s101_low", "s101_high")
        with in_folder(self.d):
            self.fill(p)
            got = s3.reading_of("s101_low")
            got["conditions"] = dict(rn.conditions_of(p, the_run(p, "s101_low"), 0), open=["1", "2"])           # open still: the tar file has to have the last word
            s3.write(s3.OUT / "readings/s101_low.json", got)
            (s3.BEDS / "s101_rough.part1.state_end_stage_B.npz").write_bytes(b"a" * 10)
            text = said(rn.pack, self.d / "back.tgz")
            self.assertIn("PACKED back.tgz", text)
            self.assertIn("끝: 다 돌았음", text)
        with tarfile.open(self.d / "back.tgz") as tf:
            files = {q.name: tf.extractfile(q).read() for q in tf}
        runs = [q["run"] for q in p["walk"]["runs"]]
        of = lambda r: (f"readings/{r}.json", f"beds/{r}.json", f"beds/{r}.holds.csv", f"runs/{r}.json")
        for want in ("plan.json", "jobs.txt", "MANIFEST.json", "SHA256SUMS", *(f"out/{q}" for r in runs for q in of(r))):
            self.assertIn(want, files)
        three = lambda run: ("end_stage_B",) if run.endswith("high") else ("end_stage_A", "end_stage_B", "way_200MPa")
        points = {f"{run}.{what}.npz" for run in runs for what in three(run)}
        self.assertFalse([q for q in files if "state" in q or "marks" in q or q.endswith((".npy", ".npz", ".tmp", ".frames.jsonl"))])
        sums = dict(reversed(q.split("  ")) for q in files.pop("SHA256SUMS").decode().splitlines())
        self.assertEqual(sums, {k: hashlib.sha256(v).hexdigest() for k, v in files.items()})
        man = json.loads(files["MANIFEST.json"])
        left = {q["file"]: q["bytes"] for q in man["left_on_the_server"]}
        self.assertEqual((sum("state" in q for q in left), {q for q in left if "state" not in q}, man["complete"], man["holds"]),
                         (12, points | {f"{run}.part1.frames.jsonl" for run in runs}, True, 3))
        self.assertTrue(all(v > 0 for v in left.values()))
        with tarfile.open(self.d / "back.tgz") as tf:
            tf.extractall(self.d / "opened", filter="data")
        for run in runs:                                                                                        # the conditions can be read again from what came back
            _, schedule, rows = rd.run_of(self.d / "opened/out/beds" / f"{run}.json")
            with in_folder(self.d):
                want = rd.conditions({}, schedule, [q for q in rn.rows_of(run)[2] if q["phase"] == "hold"])
            self.assertEqual([(q["no"], q["met"]) for q in rd.conditions({}, schedule, rows)], [(q["no"], q["met"]) for q in want])
        self.assertEqual(json.loads(files["out/readings/s101_low.json"])["conditions"]["open"], [])
        self.assertEqual(sorted(q.name for q in self.d.iterdir() if q.name.startswith("back")), ["back.tgz"])

    def test_not_finished(self):
        p = small_plan("s101_rough", "s101_smooth")
        with in_folder(self.d):
            self.fill(p)
            shutil.move(s3.OUT / "readings/s101_smooth.json", self.d / "aside.json")
            self.assertIn("NOT_FINISHED", said(rn.pack, self.d / "back.tgz"))
            self.assertFalse((self.d / "back.tgz").exists())
            self.assertIn("덜 끝남 (중간 묶음)", said(rn.pack, self.d / "partial.tgz", True))
            shutil.move(self.d / "aside.json", s3.OUT / "readings/s101_smooth.json")
            self.assertIn("PACKED", said(rn.pack, self.d / "back.tgz"))



# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The block
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Block(Temp):
    NOT_YET = r"NOT RIGHT: \S+: commit [0-9a-f]{9} does not have it yet: commit it, then --commit"

    def cluster(self, name="home", **env):
        import test_suyoung_3d_engine_gpu2 as g2                                                                # (the stand-in for Slurm)
        shim = g2.SHIM.replace('case "$*" in ', 'case "$*" in *scipy.spatial*) exit ${FAKE_NO_SCIPY:-0};; ')
        assert not shim == g2.SHIM
        with mock.patch.object(g2, "mk", types.SimpleNamespace(COMMITS={"now": m.fill_in()["commit"]}, NOW="now", RUN_FOLDER=m.RUN_FOLDER)):
            c = g2.Cluster(self.d / name, shim, **env)
        c.tool = lambda words, **k: c.sh(f"bash ~/{m.RUN_FOLDER}/{m.TOOL} {words}", **k)
        return c

    def text(self):
        """What the session does before it hands the block over."""
        text = (m.FOLDER / m.BLOCK).read_text(encoding="utf-8")
        self.assertEqual(text.count("S5S_REPO='<계정>/<저장소>'"), 1)
        return text.replace("S5S_REPO='<계정>/<저장소>'", "S5S_REPO='someone/somewhere'")

    def test_the_finished_block(self):
        """Nothing is wrong with it; before the new files are committed the check says exactly that, one line for each that the commit does not have, and nothing else."""
        r = subprocess.run([sys.executable, "-B", str(HERE / "make_suyoung_3d_stage5_shear_block.py"), "--check"], capture_output=True, text=True)
        lines = r.stdout.splitlines()
        if r.returncode:
            self.assertEqual([q for q in lines if not re.fullmatch(self.NOT_YET, q)], [], r.stdout + r.stderr)
            self.assertTrue(lines)
        else:
            self.assertEqual(len(lines), 1, r.stdout)
            self.assertIn(hashlib.md5(m.block().encode()).hexdigest(), lines[0])

    def test_rules_and_the_added_check(self):
        f, text = m.files(), m.block()
        self.assertEqual(m.b3.lint(text, f, m.JOB, (m.RUNNER,)), [])
        self.assertIn("  chk_scipy\n  chk_disk\n  read_queue || return\n", f[m.TOOL])
        self.assertEqual(json.loads(f["plan.json"]), json.loads(json.dumps(m.plan())))
        self.assertNotIn("@@", "".join(f.values()))
        self.assertNotIn(chr(33), Path(rn.__file__).read_text(encoding="utf-8"))
        for name in m.code_files():
            self.assertEqual(m.b3.two.private((ROOT / name).read_text(encoding="utf-8")), [], name) if name == m.RUNNER else None
        for line in ("#SBATCH --job-name=am5s", "#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --mem=40G", "#SBATCH --time=24:00:00", "#SBATCH --signal=B:TERM@600", "#SBATCH --no-requeue"):
            self.assertIn(line + "\n", f[m.JOB])

    def test_the_guide_names_the_block(self):
        guide = (m.FOLDER / "run.md").read_text(encoding="utf-8")
        self.assertEqual(m.with_fingerprint(guide), guide)
        for words in (hashlib.md5(m.block().encode()).hexdigest(), m.fill_in()["commit"], f"~/{m.RUN_FOLDER}/{m.TOOL} start", f"{m.RETURN}.tgz"):
            self.assertIn(words, guide)
        self.assertEqual(m.b3.two.private(guide), [])

    def test_pasted_it_checks_and_submits_nothing(self):
        c = self.cluster()
        r = c.paste(self.text())
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        self.assertIn("✅ scipy 있음", r.stdout)
        run = c.home / m.RUN_FOLDER
        for name, text in m.files().items():
            self.assertEqual((run / name).read_text(encoding="utf-8"), text, name)
        for name, want in m.code_files().items():
            self.assertEqual(hashlib.sha256((run / "code" / name).read_bytes()).hexdigest(), want)
        self.assertEqual((len(c.calls("curl")), c.calls("sbatch") + c.calls("scancel")), (len(m.code_files()), []))
        for name in (str(c.home), "acct1234"):
            self.assertNotIn(name, r.stdout)
        text = c.tool("status").stdout
        self.assertIn("런 16 개 — 다 됨 0 · 도는 중 0", text)
        self.assertIn("충전 101 · ③ 거친 판 · 밀지 않음 — 차례를 기다림 · 약 10.0 시간", text)
        self.assertIn("⛔", c.tool("collect").stdout)                                                           # nothing was sent yet
        sent = lambda: [(q.split()[-1], "--dependency" in q) for q in c.calls("sbatch")]
        r = c.tool("start")
        self.assertEqual((r.returncode, sent()), (0, [("1", i > 0) for i in range(m.LINKS[1])]), r.stdout + r.stderr)
        self.assertIn("이미 큐에 있음", c.tool("start").stdout)
        self.assertEqual(len(sent()), m.LINKS[1])
        c.tool("start 2")
        self.assertEqual(sent()[m.LINKS[1]:], [("2", i > 0) for i in range(m.LINKS[2])])
        self.assertEqual({q["name"] for q in c.jobs().values()}, {"am5s_1", "am5s_2"})
        self.assertEqual(c.tool("start 4").returncode, 2)

    def test_the_code_as_one_file(self):
        """Without the name of the repository the code comes out of the tar file in the home folder."""
        c = self.cluster()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(["--make-code-tgz", str(c.home / m.CODE_TGZ)]), 0)
        r = c.paste((m.FOLDER / m.BLOCK).read_text(encoding="utf-8"))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        self.assertEqual(c.calls("curl"), [])

    def test_two_cards_from_the_start(self):
        c = self.cluster()
        c.paste(self.text())
        r = c.tool("start 2")
        self.assertEqual(([q.split()[-1] for q in c.calls("sbatch")], r.returncode), (["1"] * m.LINKS[2] + ["2"] * m.LINKS[2], 0))

    def test_what_keeps_it_back(self):
        for i, (env, words) in enumerate(((dict(FAKE_NO_SCIPY="1"), "scipy 가 없음"), (dict(FAKE_FREE_KB=str(59 * 1048576)), "디스크 여유 59 GB < 60 GB"), (dict(FAKE_SQUEUE_FAILS="1"), "squeue 실패"),
                                          (dict(FAKE_CURL_FAILS="1"), "공개 저장소에서 못 받음"))):
            c = self.cluster(f"h{i}", **env)
            r = c.paste(self.text())
            self.assertIn(words, r.stdout)
            self.assertNotIn("✅ 점검 모두 통과", r.stdout)
            self.assertEqual((c.tool("start").returncode, c.calls("sbatch")), (1, []))

    def test_damaged_it_does_nothing(self):
        text = self.text()
        for a, b in (('"servo_kp": 40.0', '"servo_kp": 10.0'), ('"a_shear": 1.0', '"a_shear": 0.1'), ("lane", "lame")):
            self.assertIn(a, text)
            c = self.cluster(hashlib.md5(a.encode()).hexdigest())
            r = c.paste(text.replace(a, b, 1))
            self.assertIn("⛔ 붙여넣기가 깨짐", r.stdout)
            self.assertEqual(c.calls("sbatch") + c.calls("curl"), [])


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# With Taichi
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Asked(Exception):
    """Thrown by the recorder in place of the tool's run_bed."""


@unittest.skipUnless(TAICHI, "needs Taichi")
class Registered(Temp):
    """Nothing is computed.  The command lines of the README (COMMON, the table of the four arms, the bed of the card check) go through the command line of the tool, the plan through our runner, and
    both are stopped where the tool would begin: the bed (every point, every number of the materials) and every setting have to be the same."""

    def test_all_four_arms(self):
        eng = s3.engine()
        import suyoung_3d_shear_dev as S
        asked, beds, real = [], {}, eng.bed_from_packing

        def once(**k):                                                                                          # the same words, the same bed; the two ways ask with other words, so each has its own
            key = repr(sorted(k.items()))
            if key not in beds:
                beds.pop(next(iter(beds))) if len(beds) > 1 else None                                           # a registered bed has 1 GB
                beds[key] = real(**k)
            return beds[key]

        def run_bed(bed, where, **k):
            asked.append((bed.fingerprint(), bed.info["pack_sha256"], k))
            raise Asked
        defaults = {k: v.default for f in (eng.run_bed, S.run_bed) for k, v in inspect.signature(f).parameters.items() if v.default is not inspect.Parameter.empty}
        whole = lambda k: {**defaults, **k, "engine_options": {"contact_rule": "simultaneous", **k["engine_options"]}}
        p, arms = m.plan(), arm_lines()
        bed = {k: v for k, v in bed_of_the_card_check().items() if not k == "--seed"}
        with in_folder(self.d), mock.patch.multiple(eng, start=lambda *a, **k: None, bed_from_packing=once), mock.patch.object(S, "run_bed", run_bed):
            s3.write(s3.RUN / "plan.json", p)
            for run in ("s101_rough", "s101_smooth", "s101_low", "s101_high"):
                spec = the_run(p, run)
                words = shlex.split(common_line()) + [q for k, v in bed.items() for q in (k, v)] + shlex.split(arms[spec["arm"]])
                with self.assertRaises(Asked), contextlib.redirect_stderr(io.StringIO()):
                    S.main(["RUN", *words])
                born = dict(run="s101_rough", load=spec["from"][1], file="f.npz") if spec["from"] else None
                if born:
                    made_up_state(s3.BEDS / "f.npz", 1, {}, [])
                with self.assertRaises(Asked), mock.patch.object(rn, "source", lambda p, spec: born), contextlib.redirect_stdout(io.StringIO()):
                    rn.start(eng, S, p, dict(spec=spec, engine_name=run, room={}, attempts=[1]), rn.s4.make_bed(eng, p, spec), {})
                (bed_a, pack_a, a), (bed_b, pack_b, b) = asked[-2:]
                self.assertEqual((bed_a, pack_a), (bed_b, m.PACKS["s101"]["sha256"]), run)
                a, b = whole(a), whole(b)
                if born:                                                                                        # the room of the state; the command line leaves it to the tool
                    self.assertEqual(b["engine_options"].pop("n_colours"), (8, 18, 1))
                own = {"name", "state_every_steps", "resume", "allow_change", "max_frames"}
                self.assertEqual({k: v for k, v in a.items() if k not in own}, {k: v for k, v in b.items() if k not in own | {"max_frames"}}, run)
                self.assertEqual((a["resume"] is None, b["resume"] is None, a["may_change"], isinstance(b["side"], S.PathProgram)), (born is None, born is None, b["may_change"], True))
            # the other packings are where the plan has them; the two pairs with other friction have the friction and the yield that their names say
            for run, rub, sy in (("s303_rough", [[0.5, 0.5], [0.5, 0.5]], 0.482), ("s202_rough_mu00", [[0.5, 0.5], [0.5, 0.0]], 0.629), ("s202_low_am025", [[0.25, 0.25], [0.25, 0.5]], 0.482)):
                spec = the_run(p, run)
                b = rn.s4.make_bed(eng, p, spec)
                self.assertEqual((b.friction.tolist(), b.materials[1].sigma_y_gpa, b.materials[1].name, b.info["pack_sha256"]), (rub, sy, "SE", m.PACKS[spec["pack"]]["sha256"]))
                del b


TINY_BOX = dict(lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, d_se_um=1.0, am_wt_frac=0.80, n_am_target=4, dens_gen="lab20261014")


def tiny_plan():
    """One packing with its four arms, nine grains on 3 cells per um, one processor thread; the lid as fast as the engine lets it, short holds, a soft servo.  Its numbers mean nothing.  Too little room
    for the lists on purpose: the runner has to give more."""
    import suyoung_3d_am_benchmark as old
    p = copy.deepcopy(m.plan())
    q = old.generate_composite_3d_packing(**TINY_BOX, seed=4)
    p.update(label=p["label"] + " / TINY_TRIAL", arch="cpu", threads=1, memory_mib=0, disk_gb=0, pool_gb=1, state_every_steps=300, list_fraction=0.5, still_steps=200, cells={"8": 3},
             box=dict(TINY_BOX), pace=dict(beat_s=0.5, poll_s=1.0, lost_s=30.0), packs=dict(s101=dict(seed=4, n_am=int(q["n_am"]), n_se=int(q["n_se"]), sha256=q["pack_sha256"])),
             flow=dict(voxel_um=dict(SE=0.125, AM=0.25), at_once=1), card_tests=dict(p["card_tests"], where="cpu1", tests=1, names=["Guard"]),
             versions=[".".join(map(str, sys.version_info[:2])), importlib.metadata.version("numpy"), importlib.metadata.version("taichi")])
    p["lid"].update(platen_mach=0.018, servo_kp=1.0, hold_steps=700, damp_hold=0.05)
    p["path"].update(a_steps=1500, speed=1.0, servo_mean_frames=4)
    p["walk"]["runs"] = [dict(q, a_shear=0.2 * q["a_shear"], b_shear=0.5 * q["b_shear"]) for q in p["walk"]["runs"] if q["pack"] == "s101"]
    return p


@unittest.skipUnless(TAICHI and SCIPY, "needs Taichi and SciPy")
class Tiny(Temp):
    """The whole way on this machine: the door with a known answer, a rough run that is cut in the middle, its branches, one of them cut too, the smooth plates, the readings, the states, the screen,
    the tar file."""

    def setUp(self):
        super().setUp()
        self.run_ = self.d / m.RUN_FOLDER
        for name in m.code_files():
            (self.run_ / "code" / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, self.run_ / "code" / name)
        (self.run_ / "logs").mkdir()
        (self.run_ / "s3_run.py").write_text(m.files()["s3_run.py"], encoding="utf-8")
        self.p = tiny_plan()
        (self.run_ / "plan.json").write_text(m.b3.plan_text(self.p), encoding="utf-8")
        self.env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache"))

    def start(self, *words):
        q = subprocess.Popen([sys.executable, "-B", "s3_run.py", *words], cwd=self.run_, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.addCleanup(lambda: (q.poll() is None and os.killpg(q.pid, signal.SIGKILL), q.wait(), q.stdout.close()))
        return q

    def call(self, *words):
        q = self.start(*words)
        return q.communicate(timeout=1500)[0], q.returncode

    def logs(self):
        return "\n".join(f.name + "\n" + f.read_text()[-2500:] for f in sorted((self.run_ / "out/logs").glob("*.log")))

    def frames(self, run):
        return sum(len(f.read_text().splitlines()) for f in (self.run_ / "out/beds").glob(f"{run}.part*.frames.jsonl"))

    def states(self, run):
        return sorted(f.name.split(".state_")[1].removesuffix(".npz") for f in (self.run_ / "out/beds").glob(f"{run}.*.npz"))

    def cut_in(self, run, frames):
        """A lane that is cut when a run has written so many frames."""
        lane, t0 = self.start("lane", "1"), time.monotonic()
        while self.frames(run) < frames:
            self.assertIsNone(lane.poll(), (lane.stdout.read() if lane.poll() is not None else "") + self.logs())
            self.assertLess(time.monotonic() - t0, 900)
            time.sleep(0.1)
        os.kill(lane.pid, signal.SIGTERM)
        text = lane.communicate(timeout=300)[0]
        self.assertEqual(lane.returncode, s3.CUT, text + self.logs())
        rec = json.loads((self.run_ / f"out/runs/{run}.json").read_text())
        self.assertEqual(rec["status"], "CUT")
        return rec

    def reading(self, run):
        return json.loads((self.run_ / f"out/readings/{run}.json").read_text())

    def test_four_arms_through_one_lane(self):
        rec = self.cut_in("s101_rough", 170)                                                                    # in the first hold (the load takes 140 to 145 frames)
        self.assertIn("LIST_FULL", self.logs())                                                                 # it has asked for more room on the way, and got it
        self.assertGreater(rec["room"]["list_fraction"], 0.5)
        self.assertEqual([q for q in self.states("s101_rough") if q.startswith("end_")], ["end_load_A"])
        text, _ = self.call("status")
        self.assertIn("충전 101 · ③ 거친 판 · 밀지 않음 — 끊김 — 멈춘 데서 이어 간다", text)
        self.assertIn("충전 101 · ② 100 MPa 에서 전단 1 — 차례를 기다림", text)                                     # its state is there, so it does not wait for it any more
        self.assertIn("충전 101 · ④ 300 MPa 에서 전단 0.1 — 기다림 (③ 이 300 MPa 에 닿으면", text)
        self.cut_in("s101_low", 20)
        self.assertEqual(self.states("s101_rough"), ["end_load_A", "end_load_B", "end_stage_B"])                # read; two branches are still to come
        rough = self.reading("s101_rough")
        self.assertEqual(rough["conditions"]["open"], [])
        text, code = self.call("lane", "1")
        self.assertEqual(code, 0, text + self.logs())
        self.assertIn("끝: READ", text)
        beds, runs = self.run_ / "out/beds", [q["run"] for q in self.p["walk"]["runs"]]
        for run in runs:                                                                                        # one state of each, and it is the one that was read
            self.assertEqual(self.states(run), ["end_stage_B"], run)
            q = self.reading(run)
            f = beds / q["state"]["file"]
            self.assertEqual((f.stat().st_size, hashlib.sha256(f.read_bytes()).hexdigest()), (q["state"]["bytes"], q["state"]["sha256"]))
        self.branches_go_on_from_the_rough_run()
        for run in runs:
            self.looks_like_a_reading(run)
        self.assertEqual(json.loads((self.run_ / "out/card_tests.json").read_text())["tests"], 1)
        text, _ = self.call("status")
        self.assertEqual(text.count("다 됨 · "), 4, text)
        self.assertNotIn("끝나야 보는 것", text)
        text, code = self.call("pack", str(self.d / "back.tgz"))
        self.assertEqual(code, 0, text)
        with tarfile.open(self.d / "back.tgz") as tf:
            names = tf.getnames()
        self.assertEqual([q for q in names if "state_" in q], [])
        want = lambda run: (f"readings/{run}.json", f"beds/{run}.json", f"beds/{run}.holds.csv", f"pairs/{run}.end_stage_B.csv", f"curves/{run}.csv")
        self.assertLessEqual({f"out/{q}" for run in runs for q in want(run)}, set(names))
        self.assertEqual([q for q in names if q.endswith((".frames.jsonl", ".npz"))], [])
        self.read_again_without_the_states()

    def branches_go_on_from_the_rough_run(self):
        """Every branch: the frames of the rough run up to its state, then its own; no step twice, none missing, although both were cut; and nothing was changed but the shear."""
        beds = self.run_ / "out/beds"
        rows = {run: rd.run_of(beds / f"{run}.json")[2] for run in ("s101_rough", "s101_low", "s101_high", "s101_smooth")}
        for run, q in rows.items():
            steps = [v["steps"] for v in q]
            self.assertEqual(steps, sorted(set(steps)))
            self.assertLessEqual(max(b - a for a, b in zip(steps, steps[1:])), 20, run)
        for run, load, key, was, now in (("s101_low", "load_A", "a_shear", 0.0, 0.2), ("s101_high", "load_B", "b_shear", 0.0, 0.05)):
            j = json.loads((beds / f"{run}.json").read_text())
            own = [q for q in j["parts"] if q["run"] == run]
            left = self.reading(run)["branched_from"]
            self.assertEqual((own[0]["started_from"]["state"], own[0]["started_from"]["step"]), (left["file"], left["step"]))
            self.assertIn(f"state_end_{load}.npz", left["file"])
            self.assertEqual(list(own[0]["changed"]), ["side"])
            a, b = own[0]["changed"]["side"]
            self.assertEqual(({k for k in a if not a[k] == b[k]}, a[key], b[key]), ({key}, was, now))
            self.assertTrue(all(q["changed"] == {} for q in own[1:]))
            self.assertEqual([v for v in rows[run] if v["steps"] <= left["step"]], [v for v in rows["s101_rough"] if v["steps"] <= left["step"]])
            self.assertFalse([v for v in rows[run] if v["steps"] > left["step"]] == [v for v in rows["s101_rough"] if v["steps"] > left["step"]])
        self.assertEqual(len([q for q in json.loads((beds / "s101_low.json").read_text())["parts"] if q["run"] == "s101_low"]), 2)          # it was cut and gone on with

    def looks_like_a_reading(self, run):
        q, spec = self.reading(run), the_run(self.p, run)
        self.assertEqual((q["spec"], q["physics_result"], [s["stage"] for s in q["stages"]], [s["done"] for s in q["stages"]]), (spec, False, ["A", "B"], [True, True]))
        self.assertEqual([s["asked"] for s in q["stages"]], [spec["a_shear"], spec["b_shear"]])
        self.assertIs(q["fast_math"], False)                                                                    # computed as the plan asks for, and looked up in Taichi itself
        mine = [k for k in ("A", "way", "B") if "as_in" not in q["at"][k]]
        rows = {r["steps"]: r for f in (self.run_ / "out/beds").glob(f"{run}.part*.frames.jsonl") for r in map(json.loads, f.read_text().splitlines())}
        self.assertEqual(mine, ["B"] if spec["arm"] == "high" else ["A", "way", "B"])
        for k in mine:
            v = q["at"][k]
            self.assertNotIn("not_read", v)
            self.assertTrue(0.0 < v["inner_pct"] < 90.0 and 0.5 < v["height_um"] < 3.0, v)
            self.assertTrue(0.0 <= v["coverage"] <= 1.0 and v["window"]["frames"] > 0)
            self.assertEqual((set(v["area_nearer_than_um2"]), set(v["normals"])), ({"50 nm", "100 nm"}, {"AM-AM", "AM-SE", "SE-SE"}))
            for kind, a in v["area_um2"].items():                                                               # the farther two surfaces may stand apart, the more of them counts
                self.assertLessEqual([a, v["area_nearer_than_um2"]["50 nm"][kind]], [v["area_nearer_than_um2"][b][kind] + 1e-9 for b in ("50 nm", "100 nm")])
            self.assertEqual(set(v["flow"]), {"SE", "AM"}, v["flow"])
            for w in v["flow"].values():
                self.assertAlmostEqual(w["f_mean"], (w["f_x"] + w["f_y"] + w["f_z"]) / 3)
            row = rows[v["step"]]                                                                               # the engine's own numbers of this very step: plates as they were made, the whole bed
            self.assertAlmostEqual(v["whole_pct"], 100 * row["porosity"], delta=0.3)
            self.assertAlmostEqual(v["height_um"], row["lid_height_um"], delta=0.02)
            if not k == "way":
                last = [r["am_share_inside"] for s, r in rows.items() if v["step"] - self.p["still_steps"] < s <= v["step"]]
                self.assertAlmostEqual(v["window"]["share"], sum(last) / len(last))
            marks = np.load(self.run_ / "out/marks" / f"{run}.{rn.moments(self.p, spec)[k]}.npz")
            self.assertEqual(int(marks["step"]), v["step"])
        if "way" in mine:
            row, a = rows[q["at"]["way"]["step"]], q["stages"][0]
            self.assertEqual((row["stage"], row["phase"], row["p_inside_gpa"] >= 0.2), ("B", "load", True))
            self.assertFalse([s for s, r in rows.items() if (r["stage"], r["phase"]) == ("B", "load") and s < row["steps"] and r["p_inside_gpa"] >= 0.2])                 # the first one
            self.assertEqual(q["at"]["A"]["step"], a["load_steps"] + a["steps"])
        for stage, shear in (("A", spec["a_shear"]), ("B", spec["b_shear"])):
            self.assertEqual(q["sideways"][stage] is None, shear == 0.0)
        self.assertEqual(q["conditions"]["open"], [])
        self.assertLessEqual({"1", "4"} if spec["arm"] in ("low", "high") else {"0"}, {v["no"] for v in q["conditions"]["lines"]})

    def read_again_without_the_states(self):
        """A reading that was lost: made once more from what stays (out/marks, the frames, the last state), the same numbers."""
        f = self.run_ / "out/readings/s101_low.json"
        was = json.loads(f.read_text())
        f.unlink()
        text, code = self.call("press", "s101_low")
        self.assertEqual(code, 0, text)
        now = json.loads(f.read_text())
        self.assertEqual({k: v for k, v in now.items() if not k == "read"}, {k: v for k, v in was.items() if not k == "read"})
        #  a state of another bed under the right name is not read
        f.unlink()
        state = self.run_ / "out/beds" / was["state"]["file"]
        with np.load(state) as st:
            there = {k: st[k] for k in st.files}
        np.savez(state, **dict(there, bed=np.array("another")))
        text, code = self.call("press", "s101_low")
        self.assertIn("STATE_OF_ANOTHER_BED", text)
        self.assertEqual((code, f.is_file()), (1, False))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main(verbosity=1)
