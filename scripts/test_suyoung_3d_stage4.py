#!/usr/bin/env python3
"""Tests of stage 4 of the Suyoung 3D engine (how many cells are enough: load share of AM inside pressed beds on three grids): the runs, the lines, the readings, the room on the card, the block,
the judge.
DEVELOPMENT_DATA_ONLY, physics_result false.  No cluster, no GPU; no registered bed is pressed.

  Plan        the numbers of the plan are those of the registration text and, where they were taken over, those of Wave 1H and of stage 3; the blanks; the time table
  Weigh       made-up readings of every kind -> scatter, what is left over, the ending, what it says and what it asks of stage 5; every line just inside, on it and just outside
  Text        the same ending to the letter of the registration text (its printed numbers, decimal arithmetic); the counterexamples of two outside readers; away from the lines both say the same
  Reading     loads and volumes by height and by grain of strains whose stress is known without the program (a ball squeezed between two plates among them); the means over the stretch in which
              the lid stood still; when a run may be read; the grain map and the distances of grains from places that are known
  Room        what a bed takes of the card; colours, lists and layers for every start; what the engine says when it needs more
  Press       what the engine is asked for in every run (a stand-in that only listens): lid program, stop rule, room, lost points, friction, place in the grid
  Finish      the end of press(): a run whose lid stands still already, made up from known strains, is read, or is not
  Fit         the trial before the plan (does the finest grid fit on the card?), its process a stand-in: it fits, it does not, it breaks, hangs, is cut or lost; what the screen says
  Judge       made-up returns of the real plan: every ending, foreign, changed and incomplete returns refused
  Lanes       jobs that work in one folder, with a stand-in for the engine: every run once, cut and gone on, a run that breaks down is not done again, what is packed, the screen
  Blocks      the finished block is what the generator makes and keeps the rules; its code is that of the commit it names; documents name it
  Paste       the block in an empty home of a stand-in cluster: writes, checks, submits nothing; nothing starts without the author's word, or while the yield is blank; lines of jobs
  Counted     (3 to 5 GB of memory, two minutes) points, surface points and grids of the six registered beds, counted from the locked packing
  Beds        (needs Taichi) the bed half a cell further; surface points of another processor; a run that is cut goes on with fewer layers and more colours: every number the same;
              the bytes of the engine's fields; loads against the engine's own read-out
  EndToEnd    (slow, needs Taichi) the block with tiny beds, pasted, submitted beside other jobs, cut, a node going down, a run that breaks down; collected, judged

  python scripts/test_suyoung_3d_stage4.py                 all but the slow part (parts with Taichi only where it is installed)
  python scripts/test_suyoung_3d_stage4.py --selftest      the quick part alone (NumPy only)
  python scripts/test_suyoung_3d_stage4.py --slow EndToEnd [--keep FOLDER]       about an hour, two processor threads.  GPU2_TEST_PYTHON = interpreter with the versions of the
                                                           cluster (else this one); --keep leaves the trial in FOLDER
"""
from __future__ import annotations

import contextlib
import dataclasses
from fractions import Fraction
import functools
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
import threading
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

import make_suyoung_3d_stage3_block as mk3  # noqa: E402
import make_suyoung_3d_stage4_block as mk  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage4_judge as jd  # noqa: E402
import suyoung_3d_stage4_run as rn  # noqa: E402
import test_suyoung_3d_engine_gpu2 as g2  # noqa: E402  (the stand-in for Slurm)
import test_suyoung_3d_stage3 as t3  # noqa: E402  (made-up frames; the clock of the stand-in)

HERE_TAICHI = t3.HERE_TAICHI
FILLED = dict(mu05=0.392, mu00=0.451, **{"from": "made up"})
AS_IT_WAS = {k: getattr(s3, k) for k in ("RUN", "OUT", "CODE", "BEDS", "CLAIMS", "CURVE", "ENDINGS", *(f.__name__ for f in rn.MINE))}


def filled(**k):
    """The plan as it will be once stage 3 has given its two values."""
    now = json.loads((mk.FOLDER / "fill.json").read_text(encoding="utf-8"))
    return mock.patch.object(mk, "fill_in", lambda: dict(now, **dict(FILLED, **k)))


@contextlib.contextmanager
def guest(run):
    """The runner of stage 3 taken over for a folder, and given back."""
    rn.take_over(run)
    try:
        yield
    finally:
        for k, v in AS_IT_WAS.items():
            setattr(s3, k, v)


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="stage4_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


def text_of(name):
    return (mk.FOLDER / name).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

BASE = dict(s202_c8=0.953, s101_c8=0.941, s202_c12=0.948, s101_c12=0.937, s202_c14=0.947, s101_c14=0.936)                      # the six base runs, about where the text expects them
OFF = dict(s202_c8_x=0.002, s202_c8_y=-0.001, s202_c8_xy=0.003, s101_c8_xy=-0.002, s202_c8_mu00=0.010, s202_c8_am025=-0.012, s202_c8_slow=0.004, s202_c12_xy=0.001)      # the others: so far from their base run
SOLID = dict(s202_c8=0.8040, s101_c8=0.8035, s202_c12=0.8000, s101_c12=0.7998, s202_c14=0.7996, s101_c14=0.7995)
SOLID_OFF = dict(s202_c8_x=0.0004, s202_c8_y=-0.0003, s202_c8_xy=0.0005, s101_c8_xy=-0.0004, s202_c8_mu00=0.0060, s202_c8_am025=0.0030, s202_c8_slow=0.0030, s202_c12_xy=0.0002)
RUNS = ["s202_c8", "s101_c8", "s202_c12", "s101_c12", "s202_c8_x", "s202_c8_y", "s202_c8_xy", "s101_c8_xy", "s202_c8_mu00", "s202_c8_am025", "s202_c8_slow", "s202_c14", "s202_c12_xy", "s101_c14"]
REPEATS = ["s202_c8_x", "s202_c8_y", "s202_c8_xy", "s101_c8_xy", "s202_c12_xy"]
WEIGHTS = np.array([9, 8, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1], float)


def grains_of(share):
    return (share * WEIGHTS / WEIGHTS.sum()).tolist()


def values_of(base, off, change=None, away=None):
    """{run: number} of all fourteen: change {base run: another number}, away {other run: so far from its base}."""
    whole = {**base, **(change or {})}
    return {**whole, **{run: whole["_".join(run.split("_")[:2])] + d for run, d in {**off, **(away or {})}.items()}}


def seen(change=None, off=None, solid=None, solid_off=None, grains=None, without=(), failed=()):
    """Made-up readings of all runs.  change, solid: {base run: number}; off, solid_off: {repeat or arm: so far from its base run}; grains: {run: 16 shares}."""
    share, much = values_of(BASE, OFF, change, off), values_of(SOLID, SOLID_OFF, solid, solid_off)
    out = {run: dict(failed=0, share=share[run], solid=much[run], porosity_pct=20.0, grains=(grains or {}).get(run, grains_of(share[run]))) for run in RUNS}
    out.update({run: dict(failed=1) for run in failed})
    return {k: v for k, v in out.items() if k not in without}


class Plan(Temp):
    def test_the_numbers_are_those_of_the_registration(self):
        """Nobody can move a number of the program alone: the text says the same."""
        p, text = mk.plan(), text_of("registration_draft.md")
        self.assertEqual(p["walk"]["lines"], dict(left_over=0.05, scatter=0.016, repeats_lost=2, old=dict(share=0.05, solid=0.01), friction=dict(share=0.05, solid=0.01), speed=dict(share=0.025, solid=0.005), se_part=0.10, few_grains=5, mean=0.05))
        self.assertEqual((p["walk"]["grids"], p["walk"]["tries"], p["target_gpa"], p["damp_hold"]), ([8, 12, 14], 1, 0.30, 0.05))
        self.assertEqual((p["read_if"], p["map_voxel_um"], p["pairs_within"]), (dict(recount=0.001, inside=0.01), 0.125, 1.2))
        for words in ("두 충전 모두 **0.05 안** 인 가장 성긴 격자", "| 흔들림 | 0.016 보다 작음 |", "| 전의 선 · 12 ↔ 14 칸 | AM 몫 0.05 · 고체 몫 0.01 |", "남은 오차가 그 몫의 10 % 안일 때만", "| 속도 절반 | 고체 몫 0.005 · AM 몫 0.025 안 |",
                      "마찰의 팔이 AM 몫 0.05 · 고체 몫 0.01 을 넘김", "바탕 여섯 가운데 하나라도, 또는 되풀이를 셋 못 읽음", "가 5 이하", "0.001 안에서 맞을 것", "1 % 안에서 맞을 것", "0.125 µm 칸마다", "297–303 MPa", "둘의 차 3 MPa · 기공 변화 0.1 %p",
                      "8 칸 8,260 걸음 · 12 칸 12,380 · 14 칸 14,440", "67 · 207 MPa", "DEVELOPMENT_DATA_ONLY", "physics_result: false", "## 근거 논문"):
            self.assertIn(words, text)
        self.assertEqual({c: q["steps"] for c, q in p["still"].items()}, {"8": 8260, "12": 12380, "14": 14440})
        self.assertEqual((p["engine"]["transfer"], p["engine"]["contact_rule"], p["engine"]["touch_rule"], p["engine"]["wall_touch_rule"], p["env"]), ("double", "simultaneous", "local_gap", "local_gap", dict(TI_FAST_MATH="0")))
        self.assertIs(p["physics_result"], False)
        self.assertIn("DEVELOPMENT_DATA_ONLY", p["label"])

    def test_the_fourteen_runs(self):
        """What every run is, in the order in which the cards take them, and that the text counts them so."""
        with filled():
            p = mk.plan()
        still, half = [0.0, 0.0], 0.5
        want = [("s202_c8", 8, 0.5, 0.5, still, "main"), ("s101_c8", 8, 0.5, 0.5, still, "main"), ("s202_c12", 12, 0.5, 0.5, still, "main"), ("s101_c12", 12, 0.5, 0.5, still, "main"),
                ("s202_c8_x", 8, 0.5, 0.5, [half, 0.0], "main"), ("s202_c8_y", 8, 0.5, 0.5, [0.0, half], "main"), ("s202_c8_xy", 8, 0.5, 0.5, [half, half], "main"), ("s101_c8_xy", 8, 0.5, 0.5, [half, half], "main"),
                ("s202_c8_mu00", 8, 0.0, 0.5, still, "main"), ("s202_c8_am025", 8, 0.5, 0.25, still, "main"), ("s202_c8_slow", 8, 0.5, 0.5, still, "half"), ("s202_c14", 14, 0.5, 0.5, still, "main"),
                ("s202_c12_xy", 12, 0.5, 0.5, [half, half], "main"), ("s101_c14", 14, 0.5, 0.5, still, "main")]
        self.assertEqual([(q["run"], q["cells"], q["mu"], q["mu_am"], q["shift"], q["lid"]) for q in p["walk"]["runs"]], want)
        self.assertEqual([q["run"] for q in p["walk"]["runs"]], RUNS)
        self.assertTrue(all(q["pack"] == q["run"][:4] for q in p["walk"]["runs"]))
        text = text_of("registration_draft.md")
        self.assertIn("## 2. 돌리는 것 — 런 열넷", text)
        self.assertIn("8 칸 둘 → 12 칸 둘 → 8 칸의 나머지 → 14 칸 s202 → 12 칸 되풀이 → 14 칸 s101", text)
        self.assertEqual(sum(int(m) for m in re.findall(r"(?m)^\| [^|]+ \| (\d) \| ", text.split("## 2. ")[1].split("## ")[0])), 14)
        self.assertEqual([sum(q["cells"] == c for q in p["walk"]["runs"]) for c in (8, 12, 14)], [9, 3, 2])

    def test_the_trial_before_the_plan(self):
        """The bed of s202 on 14 cells is tried on first, for some five minutes.  It is none of the fourteen runs and changes nothing about their order; the text says the same."""
        with filled():
            p = mk.plan()
        self.assertEqual(p["fit"], dict(run="s202_c14", steps=400, again=2, most_s=1800, slower=1.46))
        spec = next(q for q in p["walk"]["runs"] if q["run"] == p["fit"]["run"])
        self.assertEqual((spec["cells"], rn.finest(p)), (max(p["walk"]["grids"]), ["s202_c14", "s101_c14"]))
        took = p["fit"]["steps"] * p["beds"][rn.key(spec)]["ms"] / p["fit"]["slower"] / 1e3                  # at the speed of the first steps
        self.assertAlmostEqual(took, 141, delta=1)
        self.assertLess(took + 25 + 120, 5 * 60)                                                              # the bed takes 22 s on this machine; two minutes for the compiler
        text = text_of("registration_draft.md")
        for words in ("계획보다 먼저 s202 의 14 칸 침대를 400 걸음 (5 분쯤) 돌려", "8 · 12 칸 런은 끝까지 돌고 14 칸 둘은 멈춰 둔다", "읽는 값이 아니다", "맨 앞의 시험에서 5 분 만에 안다"):
            self.assertIn(words, text)

    def test_beds_are_those_of_wave_1h(self):
        """The pins of the packings, the box and the old line stand in its registration."""
        text = (ROOT / "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md").read_text(encoding="utf-8")
        for k, words in (("s101", "60db4631…f68bb23c"), ("s202", "99f8d360…b842ce68")):
            self.assertIn(words, text)
            self.assertEqual((mk.PACKS[k]["sha256"][:8], mk.PACKS[k]["sha256"][-8:]), tuple(words.split("…")))
        for words in ("RVE `20 × 20 × 18 µm` · AM 16 (`d_am = 6.0 µm`) · SE 2,555 (`d_se = 1.0 µm`) · `80:20 wt%`", r"`\|ΔΦ\| < 0.01`", r"`\|Δf_AM\| < 0.05`", "[240, 240, 232]", "[280, 280, 269]", "43,276,147", "69,020,179"):
            self.assertIn(words, text)
        b = mk.BOX
        self.assertEqual((b["lx_um"], b["ly_um"], b["lz_um"], b["d_am_um"], b["d_se_um"], b["am_wt_frac"], b["n_am_target"], b["dens_gen"]), (20.0, 20.0, 18.0, 6.0, 1.0, 0.80, 16, "lab20261014"))
        self.assertEqual({c: (q["points"], q["grid"]) for c, q in mk.COUNTED.items()}, {8: (12802895, [160, 160, 158]), 12: (43276147, [240, 240, 232]), 14: (69020179, [280, 280, 269])})

    def test_the_lid_is_that_of_stage_3(self):
        """Both lid programs, servo, damping, windows of the stop rule, line for lost surface points: those of the plan inside the block that was sealed and pasted.  The stretch of the rule
        lasts as long in time, not in steps."""
        sealed_block = (mk3.FOLDER / mk3.FIRM["block"]).read_text(encoding="utf-8")
        q = json.loads(re.search(r"plan\.json\" <<'(\w+)'\n(.*?)\n\1\n", sealed_block, re.S)[2])
        p = json.loads(json.dumps(mk.plan()))
        self.assertEqual({k: p[k] for k in ("servo_mean_frames", "damp_hold", "target_gpa", "engine", "lost_share", "pace")}, {k: q[k] for k in ("servo_mean_frames", "damp_hold", "target_gpa", "engine", "lost_share", "pace")})
        self.assertEqual(p["lids"], q["lids"])
        main, half = p["lids"]["main"], p["lids"]["half"]
        self.assertEqual((main["servo_kp"], p["servo_mean_frames"], p["lost_share"]), (4.0, 20, 0.03))
        self.assertEqual((half["mach"], half["slow_at"], half["slow_factor"] / main["slow_factor"], half["servo_kp"] * half["slow_factor"]), (main["mach"], main["slow_at"], 0.5, main["servo_kp"] * main["slow_factor"]))      # half as fast after 30 MPa, the hold as firm
        self.assertIn(q["variant"], p["lid_of"])
        for c, v in p["still"].items():
            self.assertEqual({k: a for k, a in v.items() if k != "steps"}, {k: a for k, a in q["still"].items() if k != "steps"})
            self.assertEqual(v["steps"] % 20, 0)
            self.assertAlmostEqual(v["steps"] / mk.step_ratio() * 12 / int(c), q["still"]["steps"], delta=13)
        self.assertEqual(p["hold_steps"] * 2, q["hold_most"])                                                 # the engine counts in steps of 6 cells
        self.assertAlmostEqual(mk.step_ratio(), 1.2378, 4)

    def test_stage_3_is_the_sealed_one(self):
        """The files used here have the fingerprints of its seal; with another file nothing is made."""
        seal = mk.sealed()
        self.assertLessEqual({mk.RUNNER_3, mk.ENGINE, jd.OLD, "scripts/make_suyoung_3d_stage3_block.py", "scripts/suyoung_3d_stage3_judge.py"}, set(seal))
        for name, want in seal.items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), want, name)
        with mock.patch.object(mk, "sealed", lambda: dict(seal, **{mk.RUNNER_3: "0" * 64})):
            self.assertIn(f"{mk.RUNNER_3}: not the file of the sealed stage 3", mk.check_code())

    def test_the_time_of_a_step(self):
        """The way of the lid in one step and the length of the hold are those of the old program's clock (NumPy)."""
        import suyoung_3d_am_benchmark as old
        p = mk.plan()
        for c in (8, 12, 14):
            k = old.compute_3way_physical_clock_schedule(am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=c, e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=p["lids"]["main"]["mach"], hold_steps=p["hold_steps"], dens_gen="lab20261014")
            self.assertAlmostEqual(k["v_wall"] * k["dt"] * 20.0, p["beds"][f"s101@{c}"]["um_per_step"], 12)
            self.assertAlmostEqual(k["v_wall"] / k["cfl_se"]["c_p"], 0.01, 12)
            self.assertAlmostEqual(k["hold_steps_eff"] / p["still"][str(c)]["steps"], 20.0, delta=0.03)          # the longest hold = twenty stretches of the stop rule, as in stage 3

    def test_the_blanks(self):
        """As long as stage 3 has not given its values nothing can be run; with them every run has the value of the friction between its SE grains; no value for friction 0: no such run."""
        with filled(mu05=None, mu00=None):
            p = mk.plan()
            self.assertEqual({q["sy"] for q in p["walk"]["runs"]}, {None})
            self.assertEqual(len(p["walk"]["runs"]), 14)
        with filled():
            self.assertEqual({(q["mu"], q["sy"]) for q in mk.plan()["walk"]["runs"]}, {(0.5, 0.392), (0.0, 0.451)})
            self.assertEqual([q["run"] for q in mk.plan()["walk"]["runs"] if q["sy"] == 0.451], ["s202_c8_mu00"])
        with filled(mu00=None):
            self.assertEqual([q["run"] for q in mk.plan()["walk"]["runs"]], [q for q in RUNS if q != "s202_c8_mu00"])

    def test_the_blanks_of_the_text(self):
        """The text has two blanks as long as fill.json has them, and the same numbers once it has numbers."""
        now, text = mk.fill_in(), text_of("registration_draft.md")
        said = lambda v: "____" if v is None else f"{v:g}"
        self.assertIn(f"마찰 0.5 → {said(now['mu05'])} GPa · 마찰 0 → {said(now['mu00'])} GPa", text)

    def test_the_values_come_from_the_judge_of_stage_3(self):
        """judge_stage3.json as that judge writes it: a value, and the straight line of the arm without friction, or none."""
        r = types.SimpleNamespace(walk=s3.walk(mk3.plan(), {}))
        played, answer = {}, lambda q: t3.made_up_answer(q)
        while True:
            w = s3.walk(mk3.plan(), played)
            if not w["runs"]:
                break
            for q in w["runs"]:
                played[q["run"]] = dict(porosity_pct=answer(q))
        r.walk = s3.walk(mk3.plan(), played)
        f = self.d / "judge_stage3.json"
        write = lambda w: f.write_text(json.dumps(dict(ending=w["ending"], value_gpa=w["value_gpa"], arms=w["arms"])))
        write(r.walk)
        self.assertEqual(r.walk["ending"], "VALUE")
        for words in (None, "> first variant"):                                                              # nobody says that the sealed variant ran: no value is taken
            if words:
                f.with_suffix(".md").write_text(words, encoding="utf-8")
            with self.assertRaises(SystemExit) as c:
                mk.yields_of_stage3(f)
            self.assertIn("does not name the sealed variant", str(c.exception))
        self.assertIn("""if p.get("variant"):\n        out += f"> {p['variant']}""", (HERE / "suyoung_3d_stage3_judge.py").read_text(encoding="utf-8"))      # its judge writes them
        f.with_suffix(".md").write_text(f"> {mk3.FIRM['words']} · 등록 글 §13\n", encoding="utf-8")
        one, zero = mk.yields_of_stage3(f)
        self.assertEqual(one, r.walk["value_gpa"])
        self.assertAlmostEqual(zero, 0.43, delta=0.01)                                                        # the made-up answer has it there
        write(dict(r.walk, arms=dict(r.walk["arms"], mu00=dict(r.walk["arms"]["mu00"], state="ENOUGH"))))
        self.assertIsNone(mk.yields_of_stage3(f)[1])
        write(dict(r.walk, ending="HOLD", value_gpa=None))
        with self.assertRaises(SystemExit) as c:
            mk.yields_of_stage3(f)
        self.assertIn("stage 3 ended with HOLD", str(c.exception))

    def test_the_table_of_the_registration(self):
        """Points, memory, steps, time per step and hours of the beds, how many runs, and the sums for one card, as they stand in the text."""
        with filled():
            p = mk.plan()
        text, runs = text_of("registration_draft.md"), p["walk"]["runs"]
        for c in (8, 12, 14):
            q = p["beds"][f"s202@{c}"]
            self.assertEqual(q, p["beds"][f"s101@{c}"])
            row = next(r for r in text.splitlines() if re.match(rf"\| {c} 칸 \| [\d.]+ \|", r)).strip("| ").split(" | ")
            gb = rn.fields_gb(q, q["colours"], q["list_fraction"], q["grid"][2])
            self.assertEqual((row[1], row[2], row[4]), (f"{q['points'] / 1e6:.1f}", f"{gb:.1f}", f"{q['ms']:.0f}"), row)
            self.assertEqual(int(row[3]), round((q["steps_load"] + q["steps_hold"]) / 1000))
            hours = f"{s3.hours_of(p, dict(pack='s202', cells=c, lid='main')):.1f}"
            self.assertEqual(row[5], hours + (f" (절반 속도 {s3.hours_of(p, dict(pack='s202', cells=c, lid='half')):.1f})" if c == 8 else ""))
            self.assertEqual(int(row[6]), sum(q["cells"] == c for q in runs))
        self.assertEqual(p["beds"]["s202@8"]["ms"], 98.8)                                                     # measured (block 2c)
        self.assertIn("평균 98.8 ↔ 식 67.7 ms", (ROOT / "docs/data/suyoung_3d_gpu2_b2c_early_20261224/README.md").read_text(encoding="utf-8"))
        for c in (12, 14):
            self.assertAlmostEqual(p["beds"][f"s202@{c}"]["ms"], 1.46 * 1.39 * (2.0 + 3.65 * mk.COUNTED[c]["points"] / 1e6), delta=0.051)
        one, first = lanes_at_work(p, 1)[0], lanes_at_work(p, 1, runs[:4])[0]
        self.assertIn(f"카드 하나로 **{one:.0f} 시간 (닷새)** · 첫 넷은 {first:.0f} 시간", text)
        self.assertIn(f"카드 {one:.0f} 시간을 단계 ③ 바로 뒤에", text)
        self.assertIn(f"첫 넷 ({first:.0f} 시간) 에서 답의 윤곽이 나온다", text)
        self.assertIn(f"8 칸이면 한 런이 {s3.hours_of(p, runs[0]):.1f} 시간, 12 칸이면 {s3.hours_of(p, runs[2]):.1f} 시간", text)
        for cards in (1, 2, 3):                                                                              # the jobs of a line are enough even when everything takes a fifth longer
            self.assertLess(lanes_at_work(p, cards, pace=1.2)[0], mk.HOURS * mk.LINKS[cards], cards)

    def test_the_disk(self):
        """States on the disk at the worst moment: of every run that is over the last one, of every run that is pressed three (two on the way and the one that is being written)."""
        with filled():
            p = mk.plan()
        state = lambda q: (p["beds"][rn.key(q)]["points"] * (24 + 12 + 36 + 36) + p["beds"][rn.key(q)]["marks"] * 24) / 1e9
        sizes = {c: state(dict(pack="s202", cells=c)) for c in (8, 12, 14)}
        self.assertEqual({c: round(v, 1) for c, v in sizes.items()}, {8: 1.4, 12: 4.7, 14: 7.5})
        for cards in (1, 2):
            most, free, done, going = 0.0, [0.0] * cards, 0.0, []
            for q in p["walk"]["runs"]:                                                                      # the lanes take them in this order
                i = free.index(min(free))
                t = free[i]
                done += sum(s for end, s in going if end <= t)
                going = [(end, s) for end, s in going if end > t] + [(t + s3.hours_of(p, q), state(q))]
                free[i] = t + s3.hours_of(p, q)
                most = max(most, done + 3 * sum(s for _, s in going))
            self.assertLess(most + 5, mk.DISK_GB, cards)
        self.assertGreater(p["disk_gb"], 3 * sizes[14] + 5)                                                    # to begin one more run
        self.assertIn(f"모두 약 {sum(state(q) for q in p['walk']['runs']):.0f} GB", text_of("run.md"))

    def test_the_arithmetic_of_the_lines(self):
        """What the text says: an error that goes with the size of the cell; what the line leaves for difference and scatter; the two sums of chance."""
        text = text_of("registration_draft.md")
        self.assertIn("× 1.56 (12 칸에서 쓸 때) 또는 × 2.33 (8 칸에서 쓸 때)", text)
        self.assertEqual((f"{rn.factor(12, 8, 14):.2f}", f"{rn.factor(8, 8, 14):.2f}"), ("1.56", "2.33"))
        self.assertIn("8 ↔ 14 칸 차의 0.22 배 + 흔들림의 두 배보다 작음", text)
        self.assertIn(f"× {rn.factor(12, 12, 14):g} (12 칸) · × {rn.factor(8, 12, 14):g} (8 칸)", text)
        self.assertIn("12 칸이면 차와 흔들림을 더해 0.032, 8 칸이면 0.021 안이어야 한다", text)
        self.assertEqual((f"{0.05 / rn.factor(12, 8, 14):.3f}", f"{0.05 / rn.factor(8, 8, 14):.3f}"), ("0.032", "0.021"))
        self.assertAlmostEqual(2 * 0.016 * rn.factor(12, 8, 14), 0.05, delta=0.0003)                            # scatter of 0.016 fills the line all by itself
        old = {c: v for c, v in zip((8, 12, 16), (0.928, 0.923, 0.921))}                                      # small beds of block 1: how the difference shrinks
        self.assertAlmostEqual((1 / 8 - 1 / 12) / (1 / 12 - 1 / 16), 2.0, 9)
        self.assertAlmostEqual((1 / 64 - 1 / 144) / (1 / 144 - 1 / 256), 2.9, delta=0.05)
        self.assertGreater(old[8] - old[12], 2 * (old[12] - old[16]))


def lanes_at_work(p, cards, runs=None, pace=1.0):
    """(hours until the end, hours of cards) when the lanes take the runs in the order of the plan and each takes the hours of the table."""
    free, spent = [0.0] * cards, 0.0
    for q in runs or p["walk"]["runs"]:
        h = s3.hours_of(p, q, pace)
        i = free.index(min(free))
        free[i] += h
        spent += h
    return max(free), spent


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Weigh(unittest.TestCase):
    """The lines of registration_draft.md 3 and the answers of 4, from made-up readings."""

    def setUp(self):
        with filled():
            self.p = json.loads(json.dumps(mk.plan()))
        self.line = self.p["walk"]["lines"]

    def ending(self, **k):
        w = rn.walk(self.p, seen(**k))
        self.assertEqual(w["runs"], [])
        return w

    def test_every_run_has_a_name_in_words(self):
        self.assertEqual([rn.named(q) for q in RUNS], ["s202 · 8 칸", "s101 · 8 칸", "s202 · 12 칸", "s101 · 12 칸", "s202 · 8 칸 · x 로 반 칸 옮김", "s202 · 8 칸 · y 로 반 칸 옮김", "s202 · 8 칸 · x · y 로 반 칸 옮김", "s101 · 8 칸 · x · y 로 반 칸 옮김",
                                                       "s202 · 8 칸 · SE 끼리 마찰 0", "s202 · 8 칸 · AM 이 낀 마찰 0.25", "s202 · 8 칸 · 판 절반 속도", "s202 · 14 칸", "s202 · 12 칸 · x · y 로 반 칸 옮김", "s101 · 14 칸"])

    def test_the_order_and_the_end(self):
        """All runs may start at any time, in the order of the plan; it ends when each was read or broke down, never before."""
        w = rn.walk(self.p, {})
        self.assertEqual([q["run"] for q in w["runs"]], RUNS)
        self.assertEqual((w["ending"], w["last"], w["why"], w["next"], w["beside"]), (None, True, [], [], []))
        full = seen()
        for n in range(14):
            some = {q: full[q] for q in RUNS[:n]}
            w = rn.walk(self.p, some)
            self.assertEqual((w["ending"], w["next"], [q["run"] for q in w["runs"]]), (None, [], RUNS[n:]))
        w = rn.walk(self.p, dict(full, s202_c8_x=dict(failed=1)))                                              # a repeat fewer is no reason to stop; what broke down is told
        self.assertEqual((w["ending"], w["runs"], w["broke"]), ("EIGHT", [], ["s202_c8_x"]))
        self.assertIn("스스로 멈춘 런: s202 · 8 칸 · x 로 반 칸 옮김", w["why"])

    def test_the_factors(self):
        """An error that falls with the size of the cell, in units of the difference between two grids: by hand, as fractions."""
        size = lambda n: Fraction(1, n)
        for used, a, b, want in ((8, 8, 14, Fraction(7, 3)), (12, 8, 14, Fraction(14, 9)), (8, 12, 14, Fraction(21, 2)), (12, 12, 14, Fraction(7))):
            self.assertEqual(size(used) / (size(a) - size(b)), want)
            self.assertEqual(rn.factor(used, a, b), float(want))
        self.assertEqual((size(12) - size(14)) / (size(8) - size(14)), Fraction(2, 9))

    def test_an_error_that_goes_with_the_cell_is_found(self):
        """Readings of 0.9 + 0.4 / cells: what is left on 8 cells is 0.05, on 12 it is 0.0333, whatever the sign."""
        for sign in (1, -1):
            q = rn.left_over({c: 0.9 + sign * 0.4 / c for c in (8, 12, 14)}, 0.0)
            self.assertAlmostEqual(q["on"][8], 0.05, 12)
            self.assertAlmostEqual(q["on"][12], 0.4 / 12, 12)

    def test_three_points_that_are_not_in_a_line(self):
        """By hand.  First case: 12 cells lie far from both others; the largest difference counts (0.190), not the pair of close grids alone (0.156)."""
        q = rn.left_over({8: 0.80, 12: 0.9223, 14: 0.90}, 0.0)
        self.assertFalse(q["in_line"])
        self.assertAlmostEqual(q["far"], 0.1223, 12)
        self.assertAlmostEqual(q["on"][12], 0.1902, 4)
        self.assertAlmostEqual(7 * 0.0223, 0.1561, 9)
        self.assertAlmostEqual(q["on"][8], 0.2854, 4)
        q = rn.left_over({8: 0.900, 12: 0.910, 14: 0.900}, 0.0)                                               # here the close grids say more: 7 and 10.5 times their difference
        self.assertFalse(q["in_line"])
        self.assertAlmostEqual(q["on"][12], 0.070, 12)
        self.assertAlmostEqual(q["on"][8], 0.105, 12)
        q = rn.left_over({8: 0.900, 12: 0.910, 14: 0.900}, 0.006)                                             # the same within the scatter: the plain rule, (0.010 + 2 x 0.006) x 14/9
        self.assertTrue(q["in_line"])
        self.assertAlmostEqual(q["on"][12], 0.022 * 14 / 9, 12)
        self.assertAlmostEqual(q["on"][8], 0.022 * 7 / 3, 12)

    def test_the_edge_of_in_a_line(self):
        """|f12 - f14| smaller than 2/9 |f8 - f14| + 2 r; on it is not smaller.  From zero, so that the differences are exact."""
        for far, r in ((0.09, 0.0), (0.09, 0.004), (0.0, 0.004)):
            edge = 2 / 9 * far + 2 * r
            for d, inside in ((edge * (1 - 1e-9), True), (edge, False), (edge * (1 + 1e-9), False)):
                q = rn.left_over({8: far, 12: d, 14: 0.0}, r)
                self.assertIs(q["in_line"], inside, (far, r, d))
                self.assertAlmostEqual(q["edge"], edge, 15)
                plain = (far + 2 * r if far else d + 2 * r) * 14 / 9
                self.assertAlmostEqual(q["on"][12], plain if inside else max(plain, 7 * d), 9)
        self.assertGreater(7 * 0.02, (0.09 + 0.0) * 14 / 9 * 0.99)                                             # (at the edge without scatter the two counts meet: 7 x 2/9 = 14/9)

    def test_the_largest_difference(self):
        """Whichever pair of grids it is."""
        for f, far in (({8: 0.93, 12: 0.95, 14: 0.955}, 0.025), ({8: 0.93, 12: 0.96, 14: 0.955}, 0.030), ({8: 0.95, 12: 0.93, 14: 0.96}, 0.030)):
            for sign in (1, -1):
                self.assertAlmostEqual(rn.left_over({c: sign * v for c, v in f.items()}, 0.002)["far"], far + 0.004, 12)

    def test_the_scatter(self):
        """Root mean square of what each repeat differs from its own base run on its own grid; over those that exist."""
        w = self.ending()
        self.assertAlmostEqual(w["scatter"]["share"], math.sqrt((2 ** 2 + 1 ** 2 + 3 ** 2 + 2 ** 2 + 1 ** 2) / 5) * 1e-3, 12)
        self.assertAlmostEqual(w["scatter"]["solid"], math.sqrt((4 ** 2 + 3 ** 2 + 5 ** 2 + 4 ** 2 + 2 ** 2) / 5) * 1e-4, 12)
        self.assertEqual((w["scatter"]["n"], w["scatter"]["of"], list(w["again"])), (5, 5, REPEATS))
        self.assertAlmostEqual(w["again"]["s202_c12_xy"]["share"], 0.001, 12)                                   # beside 12 cells, not beside 8
        self.assertAlmostEqual(w["again"]["s101_c8_xy"]["share"], -0.002, 12)
        w = self.ending(failed=["s202_c8_y", "s202_c12_xy"])
        self.assertAlmostEqual(w["scatter"]["share"], math.sqrt((2 ** 2 + 3 ** 2 + 2 ** 2) / 3) * 1e-3, 12)
        self.assertEqual((w["scatter"]["n"], w["ending"]), (3, "EIGHT"))

    def test_eight_cells_will_do(self):
        w = self.ending()
        r = math.sqrt(19 / 5) * 1e-3
        self.assertEqual((w["ending"], w["grid"], w["packings"]), ("EIGHT", 8, 8))
        for k, d in (("s202", 0.006), ("s101", 0.005)):
            self.assertTrue(w["left"][k]["share"]["in_line"])
            self.assertAlmostEqual(w["left"][k]["share"]["on"][8], (d + 2 * r) * 7 / 3, 12)
            self.assertAlmostEqual(w["left"][k]["share"]["on"][12], (d + 2 * r) * 14 / 9, 12)
        said, why, beside = (" ".join(w[k]) for k in ("next", "why", "beside"))
        for words in ("단계 ⑤ 는 8 칸 · 충전 여덟", "순수 SE 기공이 8 칸에서도 창 안인지", "접촉 넓이와 되돌아옴은 8 ↔ 12 칸 한 짝으로 따로"):
            self.assertIn(words, said)
        for words in ("s202: 8 · 12 · 14 칸의 AM 몫 0.953 · 0.948 · 0.947 → 남은 오차 8 칸 0.023 · 12 칸 0.015 (선 0.05)", "흔들림 (되풀이 5 개 가운데 5 개): AM 몫 0.0019 (선 0.016)"):
            self.assertIn(words, why)
        for words in ("전의 선 · 12 ↔ 14 칸", "s202 AM 몫 -0.001 · 고체 몫 -0.0004 선 안", "고체 몫에는 ± 를 붙여 적는다 (8 칸)", "SE 끼리의 마찰 0.5 → 0", "단계 ⑤ 는 마찰 0.5 하나로", "단계 ⑤ 의 판은 지금 속도 그대로"):
            self.assertIn(words, beside)

    def test_twelve_cells(self):
        w = self.ending(change=dict(s202_c8=0.930))
        r = math.sqrt(19 / 5) * 1e-3
        self.assertEqual((w["ending"], w["grid"]), ("TWELVE", 12))
        self.assertAlmostEqual(w["left"]["s202"]["share"]["on"][8], (0.018 + 2 * r) * 7 / 3, 12)
        self.assertGreater(w["left"]["s202"]["share"]["on"][8], 0.05)
        self.assertLess(w["left"]["s202"]["share"]["on"][12], 0.05)
        self.assertIn("단계 ⑤ 는 12 칸 · 충전 셋에서 시작", w["next"][0])
        self.assertNotIn("8 ↔ 12 칸 한 짝", " ".join(w["next"]))

    def test_both_packings_have_to_meet_the_line(self):
        for k in ("s101", "s202"):
            low = {"s101": 0.918, "s202": 0.929}[k]                                                          # 0.019 under 12 cells: too much for 8 cells, not for 12
            self.assertEqual(self.ending(change={f"{k}_c8": low})["ending"], "TWELVE", k)
            self.assertEqual(self.ending(change={f"{k}_c8": low - 0.02})["ending"], "GRID", k)

    def test_both_sides_of_the_line(self):
        """0.05 with the numbers of the plan, no scatter: 0.0214 between the grids meets it on 8 cells, 0.0215 does not; on 12 cells 0.0321 and 0.0322."""
        quiet = {q: 0.0 for q in REPEATS}
        for d, ending in ((0.0214, "EIGHT"), (0.0215, "TWELVE"), (0.0321, "TWELVE"), (0.0322, "GRID")):
            for sign in (1, -1):
                w = self.ending(change=dict(s202_c8=0.9 + sign * d, s202_c12=0.9, s202_c14=0.9), off=quiet)
                self.assertEqual((w["ending"], w["scatter"]["share"]), (ending, 0.0), (d, sign))

    def test_exactly_on_the_line(self):
        """What is left over may be as large as the line: the line is put on the very number, and a hair below it."""
        for ending, other, change, cells in (("EIGHT", "TWELVE", dict(s202_c8=0.955), 8), ("TWELVE", "GRID", dict(s202_c8=0.930), 12)):
            left = self.ending(change=change)["left"]
            most = max(q["share"]["on"][cells] for q in left.values())
            for line, want in ((most, ending), (math.nextafter(most, 0.0), other), (math.nextafter(most, 1.0), ending)):
                self.p["walk"]["lines"]["left_over"] = line
                self.assertEqual(self.ending(change=change)["ending"], want, (ending, line))

    def test_the_scatter_decides_first(self):
        """From 0.016 on nothing is said about the grid, even where 12 cells would still meet their line; exactly 0.016 is too much."""
        flat = {q: 0.9 for q in BASE}
        for d, ending in ((0.0159, "TWELVE"), (0.0161, "SCATTER"), (-0.0161, "SCATTER")):
            w = self.ending(change=flat, off={q: d for q in REPEATS})
            self.assertEqual(w["ending"], ending, d)
            self.assertAlmostEqual(w["scatter"]["share"], abs(d), 12)
        self.assertLess(0.0161 * 2 * 14 / 9, 0.0501)                                                          # (as good as on the line of what is left over)
        zero, step = {q: 0.0 for q in BASE}, 2.0 ** -6                                                        # exact arithmetic: five squares of a power of two
        for line, ending in ((step, "SCATTER"), (math.nextafter(step, 0.0), "SCATTER"), (math.nextafter(step, 1.0), "TWELVE")):
            self.line["scatter"] = line
            self.assertEqual(self.ending(change=zero, off={q: step for q in REPEATS})["ending"], ending, line)

    def test_what_scatter_asks_for(self):
        w = self.ending(off=dict(s202_c8_x=0.05))
        self.assertEqual((w["ending"], w["grid"], w["packings"]), ("SCATTER", None, 8))
        self.assertIn("격자 이야기를 하지 않는다", w["next"][0])
        self.assertIn("± 와 함께만", " ".join(w["next"]))
        self.assertIn("충전 여덟이나 더 큰 상자", " ".join(w["next"]))
        self.assertIn("SE 압력을 말하지 않는다", " ".join(w["beside"]))
        self.assertIn("고른 격자가 없어 12 칸에서 셈", " ".join(w["beside"]))

    def test_held_back(self):
        """Each of the six base runs is needed, and three of the five repeats."""
        for run in BASE:
            w = self.ending(failed=[run])
            self.assertEqual((w["ending"], w["grid"], w["packings"]), ("HOLD", None, None), run)
            self.assertIn(f"바탕 여섯이 다 있지 않다: {rn.named(run)}", w["why"])
            self.assertEqual(w["next"], ["단계 ⑤ 로 가지 않는다.  까닭을 먼저 본다"])
        for n, ending in ((1, "EIGHT"), (2, "EIGHT"), (3, "HOLD"), (5, "HOLD")):
            for lost in (REPEATS[:n], REPEATS[-n:]):
                w = self.ending(failed=lost)
                self.assertEqual(w["ending"], ending, lost)
        self.assertIn("되풀이 5 개 가운데 5 개를 못 읽었다 (2 개까지는 된다)", " ".join(w["why"]))
        w = self.ending(failed=["s202_c8_mu00", "s202_c8_am025", "s202_c8_slow"])                               # the arms decide nothing about the grid
        self.assertEqual(w["ending"], "EIGHT")
        self.assertEqual(sum("읽지 못했다" in q for q in w["beside"]), 3)

    def test_a_grid_that_has_no_room(self):
        """The trial says that 14 cells do not fit: their two runs are held back, all others may start; when those are read the answer is 'held back', whatever they say, with the one thing to
        decide.  A trial that fits, or that was given up, holds nothing back."""
        fine, none = ["s202_c14", "s101_c14"], dict(status="NO_ROOM")
        w = rn.walk(self.p, rn.held_back(self.p, {}, none))
        self.assertEqual(([q["run"] for q in w["runs"]], w["held"], w["ending"]), ([q for q in RUNS if q not in fine], fine, None))
        w = rn.walk(self.p, rn.held_back(self.p, seen(without=fine), none))
        self.assertEqual((w["runs"], w["held"], w["ending"], w["grid"], w["packings"]), ([], fine, "HOLD", None, None))
        self.assertIn("카드에 들어가지 않아 멈춰 둔 런: s202 · 14 칸 / s101 · 14 칸", w["why"])
        self.assertEqual(w["next"], ["단계 ⑤ 로 가지 않는다.  까닭을 먼저 본다", "정할 것: 14 칸 대신 13 칸으로 돌릴지, 메모리가 더 큰 카드에서 14 칸을 돌릴지"])
        for much in (dict(s202_c8=0.947, s202_c12=0.947, s101_c8=0.936, s101_c12=0.936), dict(s202_c8=0.80)):  # alike on 8 and 12 cells, or not: never 'enough'
            self.assertEqual(rn.walk(self.p, rn.held_back(self.p, seen(change=much, without=fine), none))["ending"], "HOLD")
        w = rn.walk(self.p, rn.held_back(self.p, seen(without=fine, failed=["s202_c12"]), none))
        self.assertEqual((w["ending"], w["broke"], w["held"]), ("HOLD", ["s202_c12"], fine))
        for fit in (None, dict(status="FITS"), dict(status="GIVEN_UP")):
            w = rn.walk(self.p, rn.held_back(self.p, seen(without=fine), fit))
            self.assertEqual(([q["run"] for q in w["runs"]], w["held"], w["ending"]), (fine, [], None))
        self.assertEqual(rn.walk(self.p, rn.held_back(self.p, seen(), dict(status="FITS")))["ending"], "EIGHT")
        self.assertNotIn("정할 것", " ".join(rn.walk(self.p, seen(failed=["s202_c14"]))["next"]))                # broke down for another reason: another question

    def test_the_order_of_the_endings(self):
        """Where two would do, the first of the list is said: held back, scatter, eight, twelve, grid."""
        loud, far = dict(s202_c8_x=0.05), dict(s202_c8=0.80)
        self.assertEqual(self.ending(off=loud, failed=["s101_c14"])["ending"], "HOLD")
        self.assertEqual(self.ending(off=loud, change=far)["ending"], "SCATTER")
        w = self.ending()                                                                                    # both grids meet the line: the coarser one
        self.assertTrue(all(q["share"]["on"][c] <= 0.05 for q in w["left"].values() for c in (8, 12)))
        self.assertEqual(w["ending"], "EIGHT")

    def test_which_grains(self):
        """1: one grain alone.  16: all alike.  About 10: drawn at random."""
        a = [0.05] * 16
        self.assertAlmostEqual(rn.few_or_many(a, [0.09] + a[1:])[0], 1.0)
        n, same = rn.few_or_many(a, [q + 0.004 for q in a])
        self.assertEqual((round(n, 6), round(same, 6)), (16.0, 1.0))
        rng = np.random.default_rng(1)
        n = [rn.few_or_many(a, (np.array(a) + 0.003 * rng.standard_normal(16)).tolist())[0] for _ in range(4000)]
        self.assertAlmostEqual(np.mean(n), 16 * 2 / math.pi, delta=0.4)
        self.assertLess(np.mean(np.array(n) <= self.line["few_grains"]), 0.02)                                # chance alone seldom looks like a few grains
        self.assertEqual(rn.few_or_many(a, a), (0.0, 0.0))

    def test_few_grains_or_many(self):
        """Asked of the two grids that lie furthest apart, in the packing that is over the line."""
        g = grains_of(0.90)
        one, all_ = [g[0] - 0.05] + g[1:], [q - 0.05 / 16 for q in g]
        flat = dict(s202_c8=0.85, s202_c12=0.90, s202_c14=0.899)                                              # 8 and 12 cells lie furthest apart
        w = self.ending(change=flat, grains=dict(s202_c8=one, s202_c12=g, s202_c14=[q - 0.001 / 16 for q in g]))
        self.assertEqual((w["ending"], w["many"], w["grid"], w["packings"]), ("GRID", False, 12, 8))
        self.assertIn("몇 알갱이가 만든 차다 (s202 · 8 → 12 칸 · 1 알갱이): 12 칸 · 충전 여덟 · 몫은 충전의 평균으로만", w["next"][0])
        w = self.ending(change=flat, grains=dict(s202_c8=all_, s202_c12=g, s202_c14=[g[0] - 0.001] + g[1:]))    # the pair 12 and 14 alone would say: one grain
        self.assertEqual((w["ending"], w["many"], w["grid"], w["packings"]), ("GRID", True, 12, None))
        self.assertIn("여러 알갱이가 함께 움직였다 (s202 · 8 → 12 칸 · 16 알갱이): 단계 ⑤ 에서 AM 몫과 SE 압력을 말하지 않는다", w["next"][0])
        self.assertIn("16 칸", " ".join(w["next"]))
        self.assertNotIn("말해도 된다", " ".join(w["next"] + w["beside"]))
        w = self.ending(change=dict(flat, s202_c12=0.899, s202_c14=0.90), grains=dict(s202_c8=one, s202_c12=[q - 0.001 / 16 for q in g], s202_c14=g))      # 8 and 14 furthest apart
        self.assertIn("s202 · 8 → 14 칸 · 1 알갱이", w["next"][0])
        self.assertFalse(w["many"])                                                                          # s101 lies inside the line: that its small differences come from all grains is no matter
        w = self.ending(change=dict(flat, s101_c8=0.88), grains=dict(s202_c8=one, s202_c12=g, s202_c14=g))      # both over the line, one of them by many grains
        self.assertTrue(w["many"])
        w = self.ending(change=dict(flat, s101_c8=0.918), grains=dict(s202_c8=one, s202_c12=g, s202_c14=g))     # s101 is too far off for 8 cells but not for 12: it is not asked
        self.assertEqual((w["ending"], w["meets"]["s101"], w["many"]), ("GRID", {8: False, 12: True}, False))
        low = [g[0] - 0.05] + g[1:]                                                                          # the largest difference is a fall: its size counts, not its sign
        w = self.ending(change=dict(s202_c8=0.90, s202_c12=0.85, s202_c14=0.851), grains=dict(s202_c8=g, s202_c12=low, s202_c14=[q + 0.001 / 16 for q in low]))
        self.assertIn("s202 · 8 → 12 칸 · 1 알갱이", w["next"][0])
        self.assertFalse(w["many"])

    def test_the_edge_of_few(self):
        """Five grains alike are few; the line is not smaller than five."""
        g, step = [0.0625] * 16, 2.0 ** -6                                                                   # exact arithmetic
        for n, many in ((5, False), (6, True)):
            low = [q - step if i < n else q for i, q in enumerate(g)]
            w = self.ending(change=dict(s202_c8=1.0 - n * step, s202_c12=1.0, s202_c14=1.0), grains=dict(s202_c8=low, s202_c12=g, s202_c14=g))
            self.assertEqual((w["ending"], w["many"], w["pairs"]["s202"]["8-12"]["grains"]), ("GRID", many, n))

    def test_the_old_line(self):
        """12 against 14 cells: 0.05 of the share and 0.01 of the solid, smaller, as registered before.  It is told and chooses nothing."""
        for change, solid, met in ((dict(s202_c14=0.0499), {}, True), (dict(s202_c14=0.05), {}, False), (dict(s202_c14=-0.05), {}, False), ({}, dict(s202_c14=0.00999), True), ({}, dict(s202_c14=0.01), False), ({}, dict(s202_c14=-0.01), False)):
            w = self.ending(change={**{q: 0.0 for q in BASE}, **change}, solid={**{q: 0.0 for q in SOLID}, **solid})
            self.assertEqual({k: q["met"] for k, q in w["old"].items()}, dict(s101=True, s202=met), (change, solid))
        w = self.ending(solid=dict(s202_c14=0.85))
        self.assertEqual((w["ending"], w["old"]["s202"]["met"]), ("EIGHT", False))
        self.assertIn("선 밖", next(q for q in w["beside"] if q.startswith("전의 선")))

    def test_the_solid_fraction_chooses_nothing(self):
        """What is left over of it is told as a plus-minus on the grid that was chosen."""
        r = math.sqrt((16 + 9 + 25 + 16 + 4) / 5) * 1e-4
        for change, cells, k in (({}, 8, 7 / 3), (dict(s202_c8=0.930), 12, 14 / 9)):
            w = self.ending(change=change, solid=dict(s202_c8=0.8600))
            self.assertEqual((w["ending"], w["grid"]), ("EIGHT" if cells == 8 else "TWELVE", cells))
            self.assertAlmostEqual(w["left"]["s202"]["solid"]["on"][cells], (0.0604 + 2 * r) * k, 12)
            self.assertIn(f"고체 몫에는 ± 를 붙여 적는다 ({cells} 칸): s101 ±{(0.0040 + 2 * r) * k:.4f} · s202 ±{(0.0604 + 2 * r) * k:.4f}", w["beside"])

    def test_what_se_carries(self):
        """The pressure on SE may be told when what is left over is at most a tenth of what SE carries, in both packings, on the grid that was chosen."""
        said = lambda w: next(q for q in w["beside"] if q.startswith("SE 가 지는 몫"))
        w = self.ending()                                                                                    # SE carries 0.047: a tenth is 0.0047
        self.assertEqual({k: q["met"] for k, q in w["se"].items()}, dict(s101=False, s202=False))
        self.assertAlmostEqual(w["se"]["s202"]["part"], 0.047, 12)
        self.assertIn("SE 압력을 말하지 않는다", said(w))
        low = {q: v - 0.50 for q, v in BASE.items()}                                                          # SE carries more than half
        w = self.ending(change=low)
        self.assertEqual((w["ending"], {k: q["met"] for k, q in w["se"].items()}), ("EIGHT", dict(s101=True, s202=True)))
        self.assertIn("SE 압력을 말해도 된다", said(w))
        w = self.ending(change=dict(low, s101_c8=0.941, s101_c12=0.937, s101_c14=0.936))                         # one packing is not enough
        self.assertEqual({k: q["met"] for k, q in w["se"].items()}, dict(s101=False, s202=True))
        self.assertIn("SE 압력을 말하지 않는다", said(w))
        part, left = 1 - low["s202_c8"], self.ending(change=low)["left"]["s202"]["share"]["on"][8]              # exactly a tenth is still a tenth
        for line, met in ((left / part, True), (left / part * (1 - 1e-12), False)):
            self.line["se_part"] = line
            self.assertIs(self.ending(change=low)["se"]["s202"]["met"], met)
        self.line["se_part"] = 0.10
        w = self.ending(change={**{q: 0.30 for q in BASE}, "s202_c8": 0.255, "s101_c8": 0.255})                  # AM carries little: 0.07 is less than a tenth of the rest, but the grid is in the share
        self.assertEqual((w["ending"], {k: q["met"] for k, q in w["se"].items()}), ("GRID", dict(s101=False, s202=False)))
        w = self.ending(change={**{q: 0.10 for q in BASE}, "s202_c8": 0.0565, "s101_c8": 0.0565}, off={q: 0.0 for q in REPEATS})
        self.assertEqual((w["ending"], {k: q["met"] for k, q in w["se"].items()}), ("GRID", dict(s101=True, s202=True)))
        self.assertIn("SE 압력을 말하지 않는다", said(w))

    def test_the_friction_arms(self):
        """Each beside its base run: more than 0.05 of the share or more than 0.01 of the solid, and both values of that friction are needed.  It never decides about the grid."""
        zero = dict(change={q: 0.0 for q in BASE}, solid={q: 0.0 for q in SOLID})
        for run, words in (("s202_c8_mu00", "SE 끼리의 마찰 0.5 → 0"), ("s202_c8_am025", "AM 이 낀 마찰 0.5 → 0.25")):
            other = "s202_c8_am025" if run.endswith("mu00") else "s202_c8_mu00"
            for share, solid, over in ((0.05, 0.0, False), (0.0501, 0.0, True), (-0.0501, 0.0, True), (0.0, 0.01, False), (0.0, 0.0101, True), (0.0, -0.0101, True), (0.0, 0.0, False)):
                w = self.ending(**zero, off={run: share, other: 0.0}, solid_off={run: solid, other: 0.0})
                self.assertEqual(({k: not q["met"] for k, q in w["friction"].items()}, w["ending"]), ({run: over, other: False}, "EIGHT"), (run, share, solid))
                said = next(q for q in w["beside"] if q.startswith(words))
                self.assertIn("단계 ⑤ 는 그 마찰의 두 값을 다 돈다" if over else "단계 ⑤ 는 마찰 0.5 하나로", said)

    def test_the_speed_arm(self):
        """Half the speed: 0.005 of the solid and 0.025 of the share; both, or stage 5 presses at half the speed."""
        zero = dict(change={q: 0.0 for q in BASE}, solid={q: 0.0 for q in SOLID})
        for share, solid, met in ((0.025, 0.0, True), (0.0251, 0.0, False), (-0.0251, 0.0, False), (0.0, 0.005, True), (0.0, 0.0051, False), (0.0, -0.0051, False), (0.0251, 0.0051, False)):
            w = self.ending(**zero, off=dict(s202_c8_slow=share), solid_off=dict(s202_c8_slow=solid))
            self.assertEqual((w["speed"]["s202_c8_slow"]["met"], w["ending"]), (met, "EIGHT"), (share, solid))
            self.assertIn("단계 ⑤ 의 판은 지금 속도 그대로" if met else "단계 ⑤ 의 판을 절반 속도로", next(q for q in w["beside"] if q.startswith("30 MPa 뒤의 판을 절반 속도로")))

    def test_how_many_packings(self):
        """The 95 % interval of a mean of n packings (Student), when the spread is that of two packings so far apart; taken on the grid that was chosen."""
        for d, n in ((0.0, 3), (0.028, 3), (0.029, 5), (0.056, 5), (0.058, 8), (0.084, 8), (0.086, None)):
            self.assertEqual(rn.packings_for(d, 0.05), n, d)
        self.assertIn("0.028 넘게 다르면 다섯, 0.056 을 넘으면 여덟, 0.084 를 넘으면 상자부터", text_of("registration_draft.md"))
        twelve = dict(s202_c8=0.930, s202_c12=0.948, s202_c14=0.947)
        for d, n, words in ((0.02, 3, "셋에서 시작"), (0.04, 5, "충전 다섯"), (0.07, 8, "충전 여덟"), (0.09, None, "상자부터 키운다")):
            w = self.ending(change=dict(twelve, s101_c8=0.948 - d, s101_c12=0.948 - d, s101_c14=0.948 - d))
            self.assertEqual((w["ending"], w["packings"]), ("TWELVE", n), d)
            self.assertIn(words, " ".join(w["next"]))
            self.assertIn(f"두 충전의 몫이 12 칸에서 {d:.3f} 다르다", " ".join(w["next"]))
        w = self.ending(change=dict(s101_c8=0.940, s101_c12=0.941, s101_c14=0.946, s202_c8=0.930))               # on 12 cells they differ by 0.007, on 8 by 0.010, on 14 by 0.001
        self.assertIn("12 칸에서 0.007 다르다", " ".join(w["next"]))
        w = self.ending(change=dict(twelve, s101_c8=0.917, s101_c12=0.918, s101_c14=0.921))                    # 0.030 on 12 cells asks for five; the 0.026 on 14 would ask for three
        self.assertEqual((w["ending"], w["packings"]), ("TWELVE", 5))
        w = self.ending(change=dict(s101_c8=0.853, s101_c12=0.852, s101_c14=0.851))                             # eight cells: eight packings, however far apart; that they are too few is told
        self.assertEqual((w["ending"], w["packings"]), ("EIGHT", 8))
        self.assertIn("8 칸에서 0.100 다르다", " ".join(w["next"]))
        self.assertIn("여덟으로도", " ".join(w["next"]))
        self.assertNotIn("여덟으로도", " ".join(self.ending()["next"]))

    def test_numbers_that_are_none(self):
        """NaN, inf or nothing in a reading: that run was not read, whatever it is."""
        for bad in (math.nan, math.inf, -math.inf, None):
            for what in ("share", "solid", "grains"):
                a = seen()
                a["s202_c12"][what] = [bad] + a["s202_c12"]["grains"][1:] if what == "grains" else bad
                w = rn.walk(self.p, a)
                self.assertEqual((w["ending"], w["runs"]), ("HOLD", []), (bad, what))
                self.assertIn("바탕 여섯이 다 있지 않다: s202 · 12 칸", w["why"])
                a = seen()
                a["s202_c8_x"][what] = [bad] + a["s202_c8_x"]["grains"][1:] if what == "grains" else bad
                w = rn.walk(self.p, a)
                self.assertEqual((w["ending"], w["scatter"]["n"]), ("EIGHT", 4))
                a = seen()
                a["s202_c8_slow"][what] = [bad] + a["s202_c8_slow"]["grains"][1:] if what == "grains" else bad
                self.assertIsNone(rn.walk(self.p, a)["speed"]["s202_c8_slow"])
        json.dumps(w, allow_nan=False)

    def test_after_the_first_four(self):
        """What is known then, without an ending: the readings, the largest difference so far, and that at least so much is left over."""
        full = seen(change=dict(s202_c8=0.965))
        w = rn.walk(self.p, {q: full[q] for q in RUNS[:4]})
        self.assertEqual((w["ending"], len(w["runs"])), (None, 10))
        said = rn.meaning(self.p, w)
        self.assertTrue(said.startswith("아직 끝이 아니다"))
        for words in ("s202: AM 몫 8 칸 0.965 · 12 칸 0.948 → 가장 큰 차 0.017 → 남은 오차는 적어도 8 칸 0.040 · 12 칸 0.026 (선 0.05)", "s101: AM 몫 8 칸 0.941 · 12 칸 0.937 → 가장 큰 차 0.004", "14 칸과 되풀이가 오면 커질 수 있다"):
            self.assertIn(words, said)
        for words in (*rn.ENDINGS.values(), "단계 ⑤", "흔들림 (되풀이"):
            self.assertNotIn(words, said)
        said = rn.meaning(self.p, rn.walk(self.p, {q: full[q] for q in RUNS[:11]}))                              # then the rest of 8 cells
        for words in ("흔들림 (되풀이 5 개 가운데 4 개): AM 몫 0.0021 (선 0.016)", "SE 끼리의 마찰 0.5 → 0", "30 MPa 뒤의 판을 절반 속도로"):
            self.assertIn(words, said)
        self.assertNotIn("단계 ⑤", said)
        said = rn.meaning(self.p, rn.walk(self.p, {q: full[q] for q in RUNS[:1]}))
        self.assertIn("s202: AM 몫 8 칸 0.965", said)
        self.assertNotIn("가장 큰 차", said)
        self.assertIn("아직 없음", rn.meaning(self.p, rn.walk(self.p, {})))

    def test_what_is_told_so_far_is_a_floor(self):
        """Nothing that comes in later can bring what is left over below what was told."""
        rng = np.random.default_rng(7)
        for _ in range(300):
            f, r = {c: float(v) for c, v in zip((8, 12, 14), rng.uniform(0.85, 1.0, 3))}, float(rng.uniform(0, 0.02))
            told = rn.at_least({8: f[8], 12: f[12]}, [8, 12, 14])
            for c, v in rn.left_over(f, r)["on"].items():
                self.assertGreaterEqual(v, told[c] - 1e-15)
            for c, v in rn.at_least(f, [8, 12, 14]).items():                                                 # with all three grids and no scatter it is the first of the two counts
                self.assertAlmostEqual(v, rn.factor(c, 8, 14) * (max(f.values()) - min(f.values())), 15)

    def test_the_text_of_every_ending(self):
        g = grains_of(0.90)
        cases = dict(EIGHT=dict(), TWELVE=dict(change=dict(s202_c8=0.930)), GRID=dict(change=dict(s202_c8=0.85, s202_c12=0.90, s202_c14=0.90), grains=dict(s202_c8=[g[0] - 0.05] + g[1:], s202_c12=g, s202_c14=g)), SCATTER=dict(off=dict(s202_c8_x=0.05)), HOLD=dict(failed=["s101_c14"]))
        self.assertEqual(list(rn.ENDINGS), ["EIGHT", "TWELVE", "GRID", "SCATTER", "HOLD"])
        for ending, k in cases.items():
            w = self.ending(**k)
            said = rn.meaning(self.p, w)
            self.assertEqual(w["ending"], ending)
            self.assertTrue(said.startswith(rn.ENDINGS[ending]))
            self.assertIn("→", said)
            self.assertNotRegex(said, "nan|None|inf")
            self.assertGreaterEqual(len(w["beside"]), 4)
        self.assertNotIn("단계 ⑤ 는", said)                                                                   # held back: nothing is asked of stage 5

    def test_the_table_of_the_lines(self):
        """One row per line; what it says is what the ending was made of."""
        w = self.ending(change=dict(s202_c8=0.930))
        rows = {a: (line, value, met) for a, line, value, met in w["table"]}
        self.assertEqual(rows["s202 · 남은 오차 · 8 칸"], ("≤ 0.05", "0.0511", False))
        self.assertEqual(rows["s202 · 남은 오차 · 12 칸"], ("≤ 0.05", "0.0341", True))
        self.assertEqual(rows["흔들림 · AM 몫"], ("< 0.016", "0.0019", True))
        self.assertEqual(rows["s101 · 전의 선 · 12 ↔ 14 칸 · 고체 몫"], ("< 0.01", "-0.0003", True))
        self.assertEqual(rows["s202 · 8 칸 · 판 절반 속도 · 고체 몫"], ("≤ 0.005", "+0.0030", True))
        self.assertEqual(len(rows), 2 * (2 + 1 + 2 + 1) + 1 + 2 * 2 + 2)
        w = self.ending(failed=["s202_c14"])
        rows = {a: (value, met) for a, _, value, met in w["table"]}
        self.assertEqual(rows["s202 · 남은 오차 · 8 칸"], ("–", None))
        self.assertIsNotNone(rows["s101 · 남은 오차 · 8 칸"][1])

    def test_without_a_run_for_friction_0(self):
        with filled(mu00=None):
            self.p = json.loads(json.dumps(mk.plan()))
        a = seen(without=["s202_c8_mu00"])
        w = rn.walk(self.p, a)
        self.assertEqual((w["ending"], w["runs"], list(w["friction"])), ("EIGHT", [], ["s202_c8_am025"]))
        self.assertNotIn("SE 끼리의 마찰", " ".join(w["beside"]))

    def test_the_pace_on_the_screen(self):
        """From the lines of the log since the engine was started last.  A run that was cut goes on inside a frame: its first line stands for one step or for twenty."""
        line = lambda what, step, s, h=12.0: f"{what} step {step} height {h:.3f} um lid 0.0450 floor 0.0440 GPa unsolved 0 painted 0 {s:.3f} s/step\n"
        spec, q = next(q for q in self.p["walk"]["runs"] if q["run"] == "s202_c12"), self.p["beds"]["s202@12"]
        with tempfile.TemporaryDirectory() as d, guest(d):
            (s3.OUT / "beds").mkdir(parents=True)
            log = s3.OUT / "x.log"
            for first, wait in ((1, 90.0), (20, 90.0)):                                                      # steps of the first frame; seconds until its end
                start, much = 40000 - first, 0.2
                s3.write(s3.BEDS / "s202_c12.json", dict(parts=[dict(first_step=1), dict(first_step=start + 1)]))
                log.write_text(line("load", 39000, 9.9) + s3.ENGINE_STARTS + "\n" + line("load", 40000, wait / first) + line("load", 41000, (wait + 1000 * much) / (1000 + first)))
                words, hours = rn.progress(self.p, spec, log, 1.0)
                self.assertRegex(words, "걸음마다 (199|200|201) ms", first)
                self.assertGreater(hours, 0)
                log.write_text(s3.ENGINE_STARTS + "\n" + line("load", 40000, wait / first))                  # nothing to measure yet: the pace of the table
                self.assertIn(f"걸음마다 {q['ms']:.0f} ms", rn.progress(self.p, spec, log, 1.0)[0])
            main, slow = (next(q for q in self.p["walk"]["runs"] if q["run"] == name) for name in ("s202_c8", "s202_c8_slow"))
            log.write_text(s3.ENGINE_STARTS + "\n" + line("load", 40000, 0.1, h=13.0))                        # after 30 MPa the slow lid needs twice the steps for the rest of the way
            a, b = (rn.progress(self.p, q, log, 1.0)[1] for q in (main, slow))
            bed = self.p["beds"]["s202@8"]
            way = (13.0 - bed["solid_um"] / 0.80) / (0.5 * bed["um_per_step"])
            self.assertAlmostEqual(b - a, way * bed["ms"] / 3.6e6, 6)

    def test_why_a_run_has_ended(self):
        log = "[Taichi] version 1.7.3, commit 5ec301be, linux\nroom: colours [5, 7]\n"
        for status, why, words in (("FAILED", "SURFACE_POINTS_LOST: 9 of 9 · " + log, "SURFACE_POINTS_LOST: 9 of 9"), ("FAILED", log + "NOT_STILL: after 247,566 steps of hold: lid 295.10\n", "NOT_STILL: after 247,566 steps of hold: lid 295.10"),
                                   ("CRASHED", log * 9 + "RuntimeError: out of memory\n", "RuntimeError: out of memory")):
            said = rn.reason(dict(status=status, why=why))
            self.assertTrue(said == words if status == "FAILED" else said.endswith(words), said)
            self.assertTrue("\n" not in said and len(said) <= 200)

    def test_hours_that_are_left(self):
        self.assertEqual([rn.wall([], [18, 10, 18, 10, 10, 10, 10], n) for n in (1, 2, 3)], [86, 48, 30])
        self.assertEqual((rn.wall([5.0], [10, 10], 2), rn.wall([5.0, 7.0, 1.0], [], 2), rn.wall([], [], 2)), (15.0, 7.0, 0.0))

    def test_the_function_only_reads(self):
        a = seen()
        b = json.dumps([self.p, a])
        rn.walk(self.p, a)
        self.assertEqual(json.dumps([self.p, a]), b)


class Text(unittest.TestCase):
    """The ending once more, to the letter of registration_draft.md 3 and 4 (jd.by_the_text of the judge): its printed numbers, decimal arithmetic.  The counterexamples of the two outside readers (MPM3D-BASE-1230)."""

    def setUp(self):
        with filled():
            self.p = json.loads(json.dumps(mk.plan()))

    def both(self, **k):
        q = seen(**k)
        w = rn.walk(self.p, q)
        return w, jd.by_the_text(self.p, w, q)

    def flat(self, a, b, c, r=0.0, between=0.0, grains=None):
        """Both packings with the same three shares (s101 'between' further at every grid), the five repeats all r away from their base."""
        base = {f"{k}_c{n}": round(v + d, 7) for k, d in (("s202", 0.0), ("s101", between)) for n, v in ((8, a), (12, b), (14, c))}
        off = {q: r for q in REPEATS}
        return self.both(change=base, off=off, grains=grains)

    def test_the_numbers_are_those_the_text_prints(self):
        text = text_of("registration_draft.md")
        (far_8, close_8), (far_12, close_12) = jd.TEXT["on"]
        self.assertIn(f"× {far_12} (12 칸에서 쓸 때) 또는 × {far_8} (8 칸에서 쓸 때)", text)
        self.assertIn(f"× {close_12} (12 칸) · × {close_8} (8 칸)", text)
        self.assertIn(f"8 ↔ 14 칸 차의 {jd.TEXT['line_up']} 배 + 흔들림의 두 배보다 작음", text)
        five, eight, box = (limit for limit, _ in reversed(jd.TEXT["more"]))
        self.assertIn(f"몫이 {five} 넘게 다르면 다섯, {eight} 을 넘으면 여덟, {box} 를 넘으면 상자부터 키운다", text)

    def test_the_printed_numbers_decide(self):
        """Rows of the first reader's table (C-101): the fractions behind the numbers say another ending there."""
        for shares, r, runner, text in (((0.90, 0.92145, 0.92145), 0.0, "TWELVE", "EIGHT"), ((0.90, 0.93206, 0.93206), 0.0, "TWELVE", "GRID"), ((0.90, 0.91281, 0.92000), 0.00139, "TWELVE", "GRID")):
            w, q = self.flat(*shares, r=r)
            self.assertEqual((w["ending"], q["ending"]), (runner, text), shares)

    def test_how_many_packings(self):
        for between, runner, text in ((0.0282, 3, 5), (0.0565, 5, 8), (0.0843, 8, None), (0.028, 3, 3), (0.056, 5, 5), (0.084, 8, 8)):
            w, q = self.flat(0.90, 0.92500, 0.92500, between=between)
            self.assertEqual((w["ending"], q["ending"], w["packings"], q["packings"]), ("TWELVE", "TWELVE", runner, text), between)

    def test_scatter_on_its_line(self):
        """0.016 is not smaller than 0.016, whatever share it is added to; a hair below it is."""
        for base in (0.92, 0.916, 0.93, 0.7, 0.123):
            for r, calm in ((0.016, False), (0.0159999, True), (0.0160001, False)):
                w, q = self.flat(base, base, base, r=r)
                self.assertEqual((q["ending"] == "SCATTER", q["scatter"]["met"]), (not calm, calm), (base, r))

    def test_five_alike_are_few(self):
        """Five grains that move by the same recorded number: five, not a hair more."""
        g = [0.0580758] * 16
        for d in (0.0030012, 0.01, 0.0123457):
            for n, many in ((5, False), (6, True)):
                low = [q - d if i < n else q for i, q in enumerate(g)]
                w, q = self.both(change=dict(s202_c8=0.80, s202_c12=0.90, s202_c14=0.90), grains=dict(s202_c8=[round(v, 7) for v in low], s202_c12=g, s202_c14=g))
                self.assertEqual((q["ending"], q["many"]), ("GRID", many), (d, n))

    def test_the_pair_that_carries_the_error_is_asked(self):
        """Out of line it is the pair of the two fine grids that takes 12 cells over the line: then its grains are asked, not those of the widest pair (the second reader's C14 and C15)."""
        g = grains_of(0.900)
        one, all_ = lambda d: [g[0] + d] + g[1:], lambda d: [q + d / 16 for q in g]
        change = dict(s202_c8=0.890, s202_c12=0.900, s202_c14=0.908)                                          # 12 to 14: 0.008 x 7 = 0.056; 8 to 14: 0.018 x 1.56 = 0.028
        for eight, fourteen, many in ((one(-0.010), all_(0.008), True), (all_(-0.010), one(0.008), False)):
            w, q = self.both(change=change, off={k: 0.0 for k in REPEATS}, grains=dict(s202_c8=eight, s202_c12=g, s202_c14=fourteen))
            self.assertEqual((w["ending"], q["ending"], q["many"], q["packings"]), ("GRID", "GRID", many, None if many else 8))
            self.assertEqual([(v["one"], v["two"]) for v in q["worst"]], [("s202_c12", "s202_c14")])
        w, q = self.both(change=dict(s202_c8=0.85, s202_c12=0.90, s202_c14=0.899), grains=dict(s202_c8=one(-0.05), s202_c12=g, s202_c14=all_(-0.001)))      # here the widest pair carries it
        self.assertEqual(([(v["one"], v["two"]) for v in q["worst"]], q["many"]), ([("s202_c8", "s202_c12")], False))

    def test_two_pairs_that_carry_it_alike(self):
        """Both are asked, and one of many grains is enough."""
        g = grains_of(0.90)
        for a, b in ((0.0, 1.0), (1.0, 0.0)):                                                                # 8 and 12, 8 and 14 lie equally far apart
            low = [g[0] - 0.04] + g[1:]
            other = [q - 0.04 / 16 for q in g]
            w, q = self.both(change=dict(s202_c8=0.86, s202_c12=0.90, s202_c14=0.90), off={k: 0.0 for k in REPEATS}, grains=dict(s202_c8=low if a else other, s202_c12=g, s202_c14=g))
            self.assertEqual((q["ending"], len(q["worst"]), q["many"]), ("GRID", 2, not a))

    def test_away_from_the_lines_nothing_changes(self):
        """A thousand made-up answers: where no number lies within 2 % of a line, both say the same."""
        rng, close, told = np.random.default_rng(7), 0, set()
        for _ in range(1000):
            s = {q: round(float(v), 6) for q, v in zip(BASE, 0.92 + 0.02 * rng.standard_normal(6) * rng.random())}
            w, q = self.both(change=s, off={k: round(float(v), 6) for k, v in zip(REPEATS, 0.02 * rng.random() * rng.standard_normal(5))})
            tight = [v for k in w["left"].values() for v in (k["share"]["on"][8] / 0.05, k["share"]["on"][12] / 0.05, k["share"]["close"] / k["share"]["edge"])] + [w["scatter"]["share"] / 0.016] if w["left"]["s202"] else [1.0]
            tight += [abs(w["between"][w["at"]]["share"]) / v for v in (0.0282, 0.0565, 0.0843)] if w["at"] else []
            if any(abs(v - 1.0) < 0.02 for v in tight):
                close += 1
                continue
            told.add(q["ending"])
            self.assertEqual((w["ending"], w["grid"]), (q["ending"], q["grid"]), s)
            if not w["ending"] == "GRID":
                self.assertEqual(w["packings"], q["packings"], s)
        self.assertEqual(told, {"EIGHT", "TWELVE", "GRID", "SCATTER"})
        self.assertLess(close, 400)

    def test_hold_stays_hold(self):
        for k in (dict(failed=["s101_c14"]), dict(failed=["s202_c8_x", "s202_c8_y", "s202_c8_xy"])):
            w, q = self.both(**k)
            self.assertEqual((w["ending"], q["ending"], q["packings"]), ("HOLD", "HOLD", None))
        w, q = self.both(without=["s101_c14"])                                                               # not finished: nothing is said
        self.assertEqual((w["ending"], q), (None, w))


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def bed_of(points_per_body, materials, kinds, lx=2.0):
    """As much of a bed as loads() looks at."""
    body = np.repeat(np.arange(len(kinds)), points_per_body)
    return types.SimpleNamespace(info=dict(n_am=int(sum(k == 0 for k in kinds))), materials=materials, body=body, body_material=np.array(kinds), body_pvol=np.full(len(kinds), 1e-3), lx_um=lx, ly_um=lx)


AM, SE = (types.SimpleNamespace(name=n, e_gpa=e, nu=nu) for n, e, nu in (("AM", 140.0, 0.25), ("SE", 22.06, 0.36)))


class Reading(unittest.TestCase):
    """Strains whose stress is known by hand."""

    def test_uniaxial_strain(self):
        """Squeezed by 0.4 % in height alone: tau_zz = (lambda + 2 mu) log(0.996) in each material."""
        rng = np.random.default_rng(3)
        bed = bed_of(5000, (AM, SE), [0, 0, 1, 1, 1])
        z = rng.uniform(0.0, 4.0, len(bed.body))
        F1 = np.zeros((len(z), 3, 3), np.float32)
        F1[:, 2, 2] = -0.004
        t = rn.loads(bed, z, F1, 4.0, chunk=3000)
        wave = lambda m: m.e_gpa * (1 - m.nu) / ((1 + m.nu) * (1 - 2 * m.nu))
        one = {k: -math.log(1 - float(np.float32(0.004))) * wave(m) * 1e-3 * 8.0 for k, m in (("am", AM), ("se", SE))}               # load of one point: stress x volume (lx = 2: 8 um3 per box unit)
        at = np.minimum((z / 4.0 * 20).astype(int), 19)
        for k, kind in (("am", bed.body < 2), ("se", bed.body >= 2)):
            np.testing.assert_allclose(t[k], np.bincount(at[kind], minlength=20) * one[k], rtol=1e-5)
        band = (at >= 5) & (at < 15)
        np.testing.assert_allclose(t["grains_band"], [np.sum(band & (bed.body == b)) * one["am"] for b in (0, 1)], rtol=1e-5)
        np.testing.assert_allclose(t["grains_whole"], [5000 * one["am"]] * 2, rtol=1e-5)
        np.testing.assert_allclose(t["grains_height_um"], [z[bed.body == b].mean() for b in (0, 1)], rtol=1e-12)
        share, p = rn.share_of(t, 4.0)
        a, s = (np.sum(band & q) * one[k] for k, q in (("am", bed.body < 2), ("se", bed.body >= 2)))
        self.assertAlmostEqual(share, a / (a + s), 6)
        self.assertAlmostEqual(p, (a + s) / (4.0 * 2.0), 6)
        volume = 1e-3 * 8.0 * (1 - float(np.float32(0.004)))                                                  # and what a point stands for now: 0.4 % less than before
        for k, kind in (("am", bed.body < 2), ("se", bed.body >= 2)):
            np.testing.assert_allclose(t[f"{k}_um3"], np.bincount(at[kind], minlength=20) * volume, rtol=1e-6)
        n = [np.sum(band & (bed.body < 2)), np.sum(band)]
        self.assertAlmostEqual(rn.am_volume_share(t), n[0] / n[1], 6)
        now = np.empty(len(z), np.float32)
        rn.loads(bed, z, F1, 4.0, chunk=3000, now=now)
        np.testing.assert_allclose(now, volume, rtol=1e-6)

    def test_a_ball_between_two_plates(self):
        """Pressed by a force F, every level of it carries F: the sum of -tau_zz x volume is F x d, whatever the stress does.  By hand: a ball of 6 um, F = 0.02 GPa um2, in every level the
        stress F / its area and nothing in the other directions.  So F / d^2, the number that a crushing test gives, is that sum / d^3: here 0.556 MPa."""
        R, step, F = 3.0, 0.1, 0.02
        o = (np.arange(-30, 30) + 0.5) * step
        q = np.stack(np.meshgrid(o, o, o, indexing="ij"), -1).reshape(-1, 3)
        q = q[(q ** 2).sum(1) <= R * R]
        push = F / (math.pi * (R * R - q[:, 2] ** 2))
        strain = np.column_stack([push * AM.nu / AM.e_gpa, push * AM.nu / AM.e_gpa, -push / AM.e_gpa])
        F1 = np.zeros((len(q), 3, 3))
        F1[:, [0, 1, 2], [0, 1, 2]] = np.expm1(strain)
        bed = bed_of(len(q), (AM, SE), [0], lx=8.0)
        bed.body_pvol[:] = step ** 3 / 8.0 ** 3
        t = rn.loads(bed, q[:, 2] + R, F1, 2 * R)
        self.assertAlmostEqual(t["grains_whole"][0] / (F * 2 * R), 1.0, delta=0.01)
        self.assertAlmostEqual(jd.force_by_size(t, 2 * R)[0] / (1e3 * F / (2 * R) ** 2), 1.0, delta=0.01)
        self.assertAlmostEqual(jd.force_by_size(t, 2 * R)[0], 0.556, delta=0.006)

    def test_turned_and_sheared(self):
        """A turned stretch: the stress turns with it.  F = R U: tau = R tau(U) R^T, whatever the rotation; U may be anything symmetric."""
        rng = np.random.default_rng(5)
        n, H = 400, None
        A = rng.uniform(-0.004, 0.004, (n, 3, 3))
        U = np.eye(3) + 0.5 * (A + np.swapaxes(A, 1, 2))
        R = np.linalg.qr(rng.standard_normal((n, 3, 3)))[0]
        R *= np.sign(np.linalg.det(R))[:, None, None]
        w, V = np.linalg.eigh(U)
        H = np.einsum("pij,pj,pkj->pik", V, np.log(w), V)
        mu, lam = 22.06 / 2 / 1.36, 22.06 * 0.36 / 1.36 / 0.28
        tau = 2 * mu * H + lam * np.trace(H, axis1=1, axis2=2)[:, None, None] * np.eye(3)
        tau = np.einsum("pij,pjk,plk->pil", R, tau, R)
        bed = bed_of(n, (AM, SE), [1])
        bed.info["n_am"] = 1                                                                                 # (loads wants one row at least; it stays empty)
        with np.errstate(invalid="ignore"):
            t = rn.loads(bed, np.full(n, 1.0), np.einsum("pij,pjk->pik", R, U) - np.eye(3), 2.0)
        self.assertAlmostEqual(sum(t["se"]), -tau[:, 2, 2].sum() * 1e-3 * 8.0, 9)

    def test_points_behind_the_walls_are_in_no_slice(self):
        bed = bed_of(10, (AM, SE), [0])
        t = rn.loads(bed, np.array([-0.1, 2.1] * 5), np.full((10, 3, 3), 0.0) + np.diag([0, 0, -0.01]), 2.0)
        self.assertEqual((sum(t["am"]), t["grains_band"][0], sum(t["am_um3"])), (0.0, 0.0, 0.0))
        self.assertGreater(t["grains_whole"][0], 0.0)
        self.assertAlmostEqual(t["behind"]["am"], t["grains_whole"][0], 12)                                    # but they are told
        self.assertAlmostEqual(t["behind_um3"]["am"], 10 * 1e-3 * 8.0 * 0.99, 12)
        self.assertEqual((t["behind"]["se"], t["behind_um3"]["se"]), (0.0, 0.0))

    def test_the_band_is_the_middle_half(self):
        self.assertEqual((rn.BAND[0] / rn.SLICES, rn.BAND[1] / rn.SLICES), (0.25, 0.75))
        table = dict(height_um=10.0, am=[0] * 5 + [3.0] * 10 + [9] * 5, se=[7] * 5 + [1.0] * 10 + [7] * 5)
        self.assertEqual(rn.share_of(table, 400.0), (0.75, 40.0 / (400.0 * 5.0)))

    def test_means_over_the_last_stretch(self):
        rows = [dict(steps=20 * (i + 1), am_share_inside=0.5 + 0.001 * i, solid_fraction=0.8, porosity=0.2, lid_height_um=9.0, p_lid_gpa=0.3, p_floor_gpa=0.299, p_inside_gpa=0.3, am_share_lid=0.4, am_share_floor=None if i == 95 else 0.3, am_lid_gpa=[0.1, 0.2], am_floor_gpa=[0.05, 0.1])
                for i in range(100)]
        got, mean = rn.window_of(rows, 200)
        self.assertEqual([q["steps"] for q in got], list(range(1820, 2020, 20)))
        self.assertAlmostEqual(mean["share"], 0.5 + 0.001 * 94.5)
        self.assertEqual((mean["frames"], round(mean["share_lowest"], 6), round(mean["share_highest"], 6), round(mean["am_share_lid"], 9), mean["am_share_floor"]), (10, 0.59, 0.599, 0.4, None))
        np.testing.assert_allclose(mean["grains_lid"], [0.1, 0.2])
        rows[-1]["am_share_inside"] = None                                                                   # one frame without a share (a material that pulls): there is no mean of it
        self.assertEqual([rn.window_of(rows, 200)[1][k] for k in ("share", "share_lowest", "share_highest")], [None] * 3)

    def test_when_a_run_is_read(self):
        """The two conditions of the text: at the last moment the share by another formula within 0.001; the load inside within 1 % of the lid, in the mean.  Just inside, on it, just outside."""
        with filled():
            p = mk.plan()
        mean = dict(share=0.95, solid=0.8, p_lid_gpa=0.3, p_inside_gpa=0.3)
        end = dict(am_share_inside=0.0, p_inside_gpa=1.0)
        self.assertIsNone(rn.why_not_read(p, mean, end, 0.0, 1.0))
        for far, read in ((0.000999, True), (0.001, True), (0.001001, False), (-0.001001, False)):
            why = rn.why_not_read(p, mean, end, far, 1.0)
            self.assertEqual(why is None, read, far)
            self.assertTrue(read or why.startswith("READING_DIFFERS: "), why)
        self.assertIn("READING_DIFFERS", rn.why_not_read(p, mean, end, 0.0, 1.0011))                              # the pressure by the other formula as well
        for inside, read in ((0.3 * 1.0099, True), (0.3 * 0.9901, True), (0.3 * 1.0101, False), (0.3 * 0.9899, False)):
            why = rn.why_not_read(p, dict(mean, p_inside_gpa=inside), end, 0.0, 1.0)
            self.assertEqual(why is None, read, inside)
            self.assertTrue(read or why.startswith("LOADS_DO_NOT_AGREE: "), why)
        exact = dict(mean, p_lid_gpa=1.0, p_inside_gpa=1.0 + 2.0 ** -7)                                        # exactly on the line is within it
        for line, read in ((2.0 ** -7, True), (math.nextafter(2.0 ** -7, 0.0), False)):
            self.assertEqual(rn.why_not_read(dict(p, read_if=dict(p["read_if"], inside=line)), exact, end, 0.0, 1.0) is None, read)
        for k in ("share", "solid", "p_inside_gpa", "p_lid_gpa"):
            for bad in (None, math.nan, math.inf):
                self.assertTrue(rn.why_not_read(p, dict(mean, **{k: bad}), end, 0.0, 1.0).startswith("NO_NUMBER: "), (k, bad))
        for bad in (math.nan, math.inf):
            self.assertIsNotNone(rn.why_not_read(p, mean, end, bad, 1.0))
            self.assertIsNotNone(rn.why_not_read(p, mean, dict(end, am_share_inside=bad), 0.0, 1.0))
        self.assertIsNotNone(rn.why_not_read(p, mean, dict(end, am_share_inside=None), 0.0, 1.0))

    def test_the_map_by_hand(self):
        """Voxels of 0.5 um in a box of 2 x 1 um under a lid at 0.9 um: 4 x 2 x 2 of them, half of one is 0.0625 um3."""
        rows = [(0.1, 0.1, 0.1, 0, 0.03), (0.2, 0.1, 0.1, 0, 0.03), (0.3, 0.3, 0.4, 1, 0.07),                    # more volume wins, not more points
                (0.6, 0.1, 0.1, 2, 0.0624),                                                                  # less than half: empty
                (1.1, 0.1, 0.1, 2, 0.03125), (1.2, 0.1, 0.1, 2, 0.03125),                                    # just half: not empty
                (1.6, 0.1, 0.1, 2, 0.03125), (1.7, 0.1, 0.1, 0, 0.03125), (1.8, 0.1, 0.1, 1, 0.03125),         # three alike: the lowest number
                (0.1, 0.6, 0.1, 1, 0.03), (0.1, 0.7, 0.1, 2, 0.04),                                           # half is asked of all of them together
                (2.0, 1.0, 0.6, 1, 0.07),                                                                    # on the far border = on the near one
                (-0.1, -0.1, 0.6, 2, 0.07),                                                                  # across the border
                (0.6, 0.1, 0.95, 0, 0.07),                                                                   # above the lid but in the layer that it cuts
                (0.6, 0.1, -0.01, 0, 0.5), (0.6, 0.1, 1.0, 0, 0.25)]                                          # under the floor, above that layer: in no voxel
        x, body, volume = np.array([q[:3] for q in rows]), np.array([q[3] for q in rows], np.int32), np.array([q[4] for q in rows])
        want = np.zeros((4, 2, 2), np.uint16)
        want[0, 0, 0], want[2, 0, 0], want[3, 0, 0], want[0, 1, 0], want[0, 0, 1], want[3, 1, 1], want[1, 0, 1] = 2, 3, 1, 3, 2, 3, 1
        for chunk in (1, 3, 1000):
            got, outside = rn.grain_map(x, body, volume, (2.0, 1.0), 0.9, 0.5, chunk=chunk)
            self.assertEqual((got.dtype, got.shape), (np.uint16, (4, 2, 2)))
            np.testing.assert_array_equal(got, want)
            self.assertAlmostEqual(outside, 0.75, 12)
        self.assertEqual(rn.grain_map(x, body, volume, (2.0, 1.0), 1.0, 0.5)[0].shape, (4, 2, 2))               # a lid on the border of a layer opens no new one
        self.assertEqual(rn.grain_map(x, body, volume, (2.0, 1.0), 1.001, 0.5)[0].shape, (4, 2, 3))
        with self.assertRaises(ValueError):
            rn.grain_map(x, body, volume, (2.1, 1.0), 0.9, 0.5)
        with self.assertRaises(ValueError):
            rn.grain_map(x, body + 65535, volume, (2.0, 1.0), 0.9, 0.5)

    def test_a_ball_on_the_map(self):
        """A ball of 2 um filled with points as a bed is (two per cell and axis, 8 cells per um): its voxels hold as much as it does, wherever it stands."""
        o = (np.arange(-16, 16) + 0.5) * 0.0625
        q = np.stack(np.meshgrid(o, o, o, indexing="ij"), -1).reshape(-1, 3)
        q = q[(q ** 2).sum(1) <= 1.0]
        for middle in ((2.0, 2.0, 2.0), (0.03, 3.98, 1.71), (1.234, 0.5, 2.345)):
            x = (np.array(middle) + q) % np.array([4.0, 4.0, 1e9])
            got, outside = rn.grain_map(x, np.full(len(x), 3, np.int32), np.full(len(x), 4 / 3 * math.pi / len(x)), (4.0, 4.0), 4.0, 0.125)
            self.assertEqual((set(np.unique(got)), outside), ({0, 4}, 0.0))
            self.assertAlmostEqual(np.count_nonzero(got) * 0.125 ** 3 / (4 / 3 * math.pi), 1.0, delta=0.05)           # (voxels that are just half full go one way or the other)

    def test_the_middle_of_a_grain(self):
        """Across the border of the box it is still one grain; up and down there is no border."""
        cloud = np.array([[9.8, 4.0, 1.0], [0.4, 4.2, 3.0], [9.9, 4.1, 2.0], [0.3, 3.7, 2.0]])
        c = rn.middle_of(cloud, (10.0, 5.0))
        np.testing.assert_allclose(c, [0.1, 4.0, 2.0], atol=1e-12)

    def test_the_nearest_points(self):
        """Exact, whatever the clouds look like: against every distance."""
        rng = np.random.default_rng(11)
        by_hand = lambda p, q: min(float(np.linalg.norm(q - a, axis=1).min()) for a in p)
        turn = (1 + math.sqrt(5)) * math.pi
        ball = lambda n, r: r * np.column_stack([np.cos(turn * (i := np.arange(n) + 0.5)) * np.sin(a := np.arccos(1 - 2 * i / n)), np.sin(turn * i) * np.sin(a), np.cos(a)])
        for p, q in ((rng.normal(size=(40, 3)), rng.normal(size=(70, 3)) + 1.0), (ball(3000, 1.0), ball(2500, 1.0) + [2.05, 0.1, 0.0]), (ball(3000, 1.0) * [1.0, 1.0, 0.8], ball(3000, 1.0) * [1.1, 1.0, 1.0] + [0.2, 0.1, 1.9]),
                     (np.vstack([ball(2000, 1.0), [[0.0, 3.0, 0.0]]]), np.vstack([ball(2000, 1.0) + [2.3, 0.0, 0.0], [[2.3, 3.5, 0.0]]])), (np.zeros((1, 3)), np.array([[0.0, 3.0, 4.0]])),          # (one point that has left its grain: it counts too)
                     (ball(2000, 1.0), np.vstack([ball(2000, 1.0) + [2.3, 0.0, 0.0], [[-1.05, 0.0, 0.0]]]))):                                                                                    # one that has gone round to the far side: the first guess misses its partner
            self.assertAlmostEqual(rn.nearest(p, q, sample=50), by_hand(p, q), 12)
            self.assertAlmostEqual(rn.nearest(q, p), by_hand(p, q), 12)

    def test_the_pairs_of_am_grains(self):
        """Centres closer than 1.2 diameters, across the borders in x and y and not from top to bottom; the distance of their surfaces."""
        i = np.arange(4000) + 0.5
        a, turn = np.arccos(1 - 2 * i / 4000), (1 + math.sqrt(5)) * math.pi * i
        ball = np.column_stack([np.cos(turn) * np.sin(a), np.sin(turn) * np.sin(a), np.cos(a)])
        centres = {0: [0.5, 5.0, 5.0], 1: [8.2, 5.0, 5.0], 2: [8.2, 7.39, 5.0], 3: [0.5, 0.2, 9.0], 4: [0.5, 8.0, 9.0], 5: [5.0, 5.0, 0.5], 6: [5.0, 5.0, 9.6], 7: [5.0, 7.41, 0.5]}
        got = {(q[0], q[1]): q[2:] for q in rn.am_pairs({k: np.array(c) for k, c in centres.items()}, {k: ball for k in centres}, (10.0, 10.0), 2.4)}
        self.assertEqual({k: round(q[0], 6) for k, q in got.items()}, {(0, 1): 2.3, (1, 2): 2.39, (3, 4): 2.2})                                    # 5 and 7 lie 2.41 apart, 5 and 6 only across the lid
        for k, gap in (((0, 1), 0.3), ((1, 2), 0.39), ((3, 4), 0.2)):
            self.assertTrue(gap - 1e-9 <= got[k][1] < gap + 0.01, (k, got[k]))
        both = rn.am_pairs({0: np.array([0.5, 1.0, 1.0]), 1: np.array([2.5, 1.0, 1.0])}, {0: ball, 1: ball * [1.0, 1.0, 1.0] + [0.2, 0.0, 0.0]}, (4.3, 9.0), 2.4)      # a box so narrow that they meet on both sides
        self.assertEqual(len(both), 1)
        self.assertTrue(0.1 - 1e-9 <= both[0][3] < 0.11, both)                                                 # 2.0 apart and pushed 0.2 away on one side (0.2 left), 2.3 less 0.2 on the other: 0.1


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Room(Temp):
    def setUp(self):
        super().setUp()
        with filled():
            self.p = mk.plan()

    def test_every_first_start_fits(self):
        """The poured bed: all layers, the colours it needs and one or more to spare."""
        for k, q in self.p["beds"].items():
            gb = rn.fields_gb(q, q["colours"], q["list_fraction"], q["grid"][2])
            self.assertLess(gb, q["pool_gb"] - 1, k)
            need = {"8": [2, 6], "12": [2, 6], "14": [2, 5]}[k.split("@")[1]]                                  # counted from the packings with the engine's own rule (trial.md; 8 cells: the pressed bed needs 5 + 13 at most)
            self.assertTrue(all(a > b for a, b in zip(q["colours"], need)))
        self.assertGreater(rn.fields_gb(self.p["beds"]["s202@14"], [6, 11], 0.35, 269), 25.8)                  # with the engine's usual room 14 cells do not fit a card of 24 GiB
        card = 24135 * 2 ** 20 / 1e9                                                                         # free on an idle card (block 1)
        largest = 69020179 * 36 / 1e9                                                                        # the strain of the points passes through the card's memory once more when it is saved
        self.assertEqual({k: q["pool_gb"] for k, q in self.p["beds"].items()}, {f"{k}@{c}": pool for k in ("s101", "s202") for c, pool in ((8, 12), (12, 22), (14, 22))})
        self.assertLess(22 + largest + 0.5, card)
        self.assertGreater(24135, self.p["memory_mib"])

    def test_eight_cells_as_in_block_2c(self):
        """Colours, lists and pool of the bed that has run on the card (three times, block 2c): its command line, and the engine's own numbers for what it left out."""
        args = g2.mk.items_of_block_2c()[1]["num_base"]["args"]
        q = self.p["beds"]["s101@8"]
        self.assertEqual((args[args.index("--cells") + 1], args[args.index("--gpu-mem-gb") + 1], "--colours" in args, "--list-fraction" in args), ("8", str(q["pool_gb"]), False, False))
        text = (HERE / "suyoung_3d_engine_v2.py").read_text(encoding="utf-8")
        self.assertIn("return (8, 24) if cells < 8 else (8, 18) if cells < 12 else (6, 11)", text)
        self.assertIn('("--list-fraction", float, 0.35, "room for the lists of nodes")', text)
        self.assertEqual((q["colours"], q["list_fraction"]), ([8, 18], 0.35))

    def test_the_formula_is_that_of_the_registered_bed(self):
        """Counted from the shapes; the registered bed at 8 cells: 7.9 GB of fields, and the card said 7.7 GiB (block 2c)."""
        q = self.p["beds"]["s101@8"]
        gb = rn.fields_gb(q, q["colours"], q["list_fraction"], q["grid"][2])
        self.assertAlmostEqual(gb, 7.88, 2)
        self.assertLess(abs(7.7 - gb * 1e9 / 2 ** 30), 0.5)

    def state(self, top, colours, high=None):
        f = self.d / f"{time.time_ns()}.npz"
        np.savez(f, x=np.array([[0.0, 0.0, high or top - 0.001]]), mx=np.array([[0.0, 0.0, top - 0.002]]), host=np.array([top, 5.0]), n_colours=np.array(colours))
        return f

    def test_what_a_start_gets(self):
        coarse, spec = (next(q for q in self.p["walk"]["runs"] if q["run"] == run) for run in ("s202_c8", "s202_c14"))
        self.assertEqual(rn.room_for(self.p, coarse, {}, None), ([8, 18], 0.35, 158, None))
        self.assertEqual(rn.room_for(self.p, coarse, dict(colours=[8, 20]), self.state(110.5 / 160, [8, 18]))[:3], ([9, 22], 0.35, 118))
        self.assertEqual(rn.room_for(self.p, coarse, dict(colours=[16, 26]), None)[:3], ([16, 26], 0.35, 158))                                  # 11.5 GB: no spares, 8 cells have a pool of 12, not the 22 of the large beds
        with self.assertRaises(SystemExit) as c:
            rn.room_for(self.p, coarse, dict(colours=[18, 28]), None)
        self.assertIn("need 12.4 GB, 12 are allowed", str(c.exception))
        self.assertEqual(rn.room_for(self.p, spec, {}, None), ([3, 7], 0.15, 269, None))
        got = rn.room_for(self.p, spec, {}, self.state(200.5 / 280, [3, 7]))
        self.assertEqual(got[:3], ([3, 7], 0.22, 208))                                                       # cut and gone on: the layers up to the lid and eight more, longer lists
        self.assertEqual(got[3][0].shape, (1, 3))
        got = rn.room_for(self.p, spec, dict(colours=[3, 8]), self.state(200.5 / 280, [3, 7]))
        self.assertEqual((got[0], got[2]), ([4, 9], 208))                                                    # more colours: what is needed and as many to spare as the card allows
        self.assertLessEqual(rn.fields_gb(self.p["beds"]["s202@14"], *got[:3]), 21)
        self.assertGreater(rn.fields_gb(self.p["beds"]["s202@14"], [4, 10], 0.15, 208), 21)
        got = rn.room_for(self.p, spec, dict(colours=[3, 8]), self.state(150.5 / 280, [3, 7]))
        self.assertEqual(got[0], [4, 10])
        got = rn.room_for(self.p, spec, dict(colours=[3, 8]), self.state(150.5 / 280, [4, 10]))                 # gone on later: never fewer than the state has
        self.assertEqual(got[0], [4, 10])
        got = rn.room_for(self.p, spec, dict(list_fraction=0.22), self.state(150.5 / 280, [4, 10]))
        self.assertEqual(got[:2], ([4, 10], 0.22))
        with self.assertRaises(SystemExit) as c:
            rn.room_for(self.p, spec, dict(colours=[5, 14]), None)
        self.assertIn("NO_ROOM_ON_THE_CARD: s202 · 14 칸", str(c.exception))
        got = rn.room_for(self.p, spec, dict(colours=[4, 10]), self.state(195.5 / 280, [3, 7]))                 # nothing to spare: the bare need may go up to the edge
        self.assertEqual(got[0], [4, 10])
        self.assertTrue(21 < rn.fields_gb(self.p["beds"]["s202@14"], *got[:3]) <= 22)
        got = rn.room_for(self.p, spec, {}, self.state(100.5 / 280, [3, 7], high=120.2 / 280))                  # a point above the lid is inside the grid all the same
        self.assertEqual(got[2], 128)

    def test_the_pressed_bed_has_room(self):
        """At 14 cells: as many colours as the budget allows, by the height of the lid.  Squeezed to 9.2 um on paper the registered beds need 4 + 8 (notes.md of the engine, 12 and
        14 cells)."""
        q = self.p["beds"]["s202@14"]
        for height, lists, colours in ((16.0, 0.15, 11), (14.0, 0.20, 12), (12.0, 0.25, 13), (10.5, 0.25, 15)):
            layers = int(height * 14) + 7 + 8
            self.assertLess(rn.fields_gb(q, [4, colours - 4], lists, layers), 21, height)

    def test_what_the_engine_says(self):
        rec = dict(room={})
        self.assertTrue(rn.more_room("COLOURS_NOT_ENOUGH: needed now AM 4, SE 9; there 3, 7", rec))
        self.assertTrue(rn.more_room("LIST_FULL: nodes, bodies, pairs needed now (9, 9, 9), room (8, 8, 8): list_fraction 0.20 at least, it was 0.15", rec))
        self.assertEqual(rec["room"], dict(colours=[4, 9], list_fraction=0.25))
        self.assertFalse(rn.more_room("SURFACE_POINTS_LOST: 9 of 9", rec))
        text = (HERE / "suyoung_3d_engine_v2.py").read_text(encoding="utf-8")
        self.assertIn('raise NoRoom("COLOURS_NOT_ENOUGH: needed now " + ", ".join(f"{m.name} {q}" for m, q in zip(self.bed.materials, need)) + f"; there', text)
        self.assertIn('list_fraction {more:.2f} at least, it was {self.list_fraction:g}', text)


@dataclasses.dataclass
class FakeBed:
    """As much of a bed as make_bed() touches."""
    info: dict
    x: np.ndarray
    mx: np.ndarray
    dx: float
    area: float


class Press(Temp):
    """What a lane's child asks the engine for, with a stand-in that only listens."""

    def asked(self, p, spec, trial=False):
        """trial: not the run itself, but the trial of its bed (fit)."""
        class Stop(Exception):
            exit_code = 5
        heard, run = {}, self.d / f"run_{time.time_ns()}"

        def run_bed(bed, folder, **k):
            heard.update(k, folder=folder, bed=bed)
            raise Stop("made up")
        eng = types.SimpleNamespace(Engine=type("Engine", (), dict(frame=lambda self: {})), RunFiles=type("RunFiles", (), {}), EngineStop=Stop, start=lambda *a: heard.update(start=a), run_bed=run_bed)
        (run / "out/runs").mkdir(parents=True)
        (run / "plan.json").write_text(json.dumps(p))
        with guest(run), mock.patch.object(s3, "engine", lambda: eng), mock.patch.object(rn, "make_bed", lambda e, q, s, where=None: types.SimpleNamespace(nz=300, spec=s)), mock.patch("sys.stdout", io.StringIO()), \
                mock.patch.object(s3, "arithmetic") as sums, mock.patch.object(s3, "count_lost") as lost, mock.patch.object(s3, "hold_until_still") as still:
            if trial:
                s3.write(s3.OUT / "fit.json", dict(status="RUNNING", room={}))
                self.assertEqual(rn.fit("1"), 5)
            else:
                s3.note(dict(s3.ledger(spec["run"]), spec=spec))
                self.assertEqual(rn.press(spec["run"]), 5)
            self.assertEqual(sums.call_args.args, (eng,))
            return heard, lost.call_args, still.call_args

    def test_every_run(self):
        with filled():
            p = mk.plan()
        for spec in p["walk"]["runs"]:
            heard, lost, still = self.asked(p, spec)
            slow = spec["run"] == "s202_c8_slow"
            self.assertEqual({k: heard[k] for k in ("target_gpa", "platen_mach", "slow_at", "slow_factor", "servo_kp", "stop_after", "damp_hold", "hold_steps", "resume", "name")},
                             dict(target_gpa=0.30, platen_mach=0.01, slow_at=0.10, slow_factor=0.25 if slow else 0.5, servo_kp=8.0 if slow else 4.0, stop_after="hold", damp_hold=0.05, hold_steps=100000, resume=None, name=spec["run"]))
            c = spec["cells"]
            self.assertEqual(heard["engine_options"], dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", n_colours={8: (8, 18), 12: (6, 11), 14: (3, 7)}[c], list_fraction={8: 0.35, 12: 0.35, 14: 0.15}[c]))
            self.assertEqual((heard["start"], heard["bed"].spec), (("cuda", None, 12 if c == 8 else 22), spec))
            self.assertEqual(still.args[1:], (dict(steps={8: 8260, 12: 12380, 14: 14440}[c], pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1), 20))
            self.assertEqual(lost.args[1], 0.03)

    def test_the_trial_starts_as_its_run(self):
        """Of the engine the trial asks for what the run s202_c14 asks for when it begins: bed, room, lid program, rule, arithmetic; it differs in its name, its folder and its few frames alone."""
        with filled():
            p = json.loads(json.dumps(mk.plan()))
        spec = next(q for q in p["walk"]["runs"] if q["run"] == "s202_c14")
        (run, lost, still), (trial, lost_too, still_too) = self.asked(p, spec), self.asked(p, spec, trial=True)
        self.assertEqual((trial.pop("max_frames"), run.pop("name"), trial.pop("name")), (20, "s202_c14", "fit"))
        self.assertEqual((run.pop("folder").parts[-2:], trial.pop("folder").parts[-4:]), (("out", "beds"), ("out", "fit", "1", "beds")))
        self.assertEqual(run, trial)
        self.assertEqual((lost.args[1:], still.args[1:]), (lost_too.args[1:], still_too.args[1:]))
        self.assertIsNone(trial["resume"])

    def test_every_bed(self):
        """Friction and yield that go into the bed of every run, and where it stands in the grid; the surface points of two places are never mixed up."""
        made, kept = [], []

        def bed_from_packing(**k):
            q = p["packs"][next(a for a, v in p["packs"].items() if v["seed"] == k["seed"])]
            made.append(k)
            return FakeBed(info=dict(pack_sha256=q["sha256"], n_am=q["n_am"], n_se=q["n_se"]), x=np.array([[0.1, 0.2, 0.3], [0.999, 0.999, 0.4]], np.float32), mx=np.array([[0.5, 0.6, 0.7]]), dx=1.0 / (20 * k["cells_per_d_se"]), area=1.0)
        eng = types.SimpleNamespace(bed_from_packing=bed_from_packing, material_am=lambda: "AM", material_se=lambda sigma_y_gpa: ("SE", sigma_y_gpa))
        with filled():
            p = json.loads(json.dumps(mk.plan()))
        with mock.patch.object(rn, "kept_marks", lambda bed, name, where: kept.append(name) or bed):
            beds = {q["run"]: (q, rn.make_bed(eng, p, q)) for q in p["walk"]["runs"]}
        for (run, (q, bed)), k in zip(beds.items(), made):
            am = 0.25 if run == "s202_c8_am025" else 0.5
            se = 0.0 if run == "s202_c8_mu00" else 0.5
            self.assertEqual((k["cells_per_d_se"], k["mu_am_am"], k["mu_am_se"], k["mu_se_se"], k["materials"]), (q["cells"], am, am, se, ("AM", ("SE", 0.451 if run == "s202_c8_mu00" else 0.392))), run)
            self.assertEqual({a: k[a] for a in mk.BOX}, mk.BOX)
            part = {"x": (0.5, 0.0), "y": (0.0, 0.5), "xy": (0.5, 0.5)}.get(run.split("_")[-1], (0.0, 0.0))
            for a, first in ((bed.x, np.array([[0.1, 0.2, 0.3], [0.999, 0.999, 0.4]], np.float32).astype(float)), (bed.mx, np.array([[0.5, 0.6, 0.7]]))):
                np.testing.assert_allclose(a, np.column_stack([(first[:, i] + d * bed.dx) % 1.0 if d else first[:, i] for i, d in enumerate((*part, 0.0))]), atol=1e-15)
            self.assertEqual((bed.info.get("shifted_cells"), bed.info["pack"]), (list(part) if any(part) else None, q["pack"]))
        places = {(q["pack"], q["cells"], *q["shift"]) for q in p["walk"]["runs"]}
        self.assertEqual(len(set(kept)), len(places))                                                         # runs that share a place share the points: friction and speed change nothing about them
        self.assertEqual(kept[RUNS.index("s202_c8")], kept[RUNS.index("s202_c8_slow")])


class Finish(Temp):
    """The end of press(): a run whose lid stands still already.  State, frames and receipt are made up from strains that are known; the bed is one of points alone."""

    def finished(self, by=1.0, share_by=0.0):
        """Folder of a run that only has to be read.  by: load inside / lid pressure; share_by: what the engine's share is off."""
        run = self.d / f"run_{time.time_ns()}"
        with filled():
            p = json.loads(json.dumps(mk.plan()))
        p.update(box=dict(p["box"], lx_um=4.0, ly_um=4.0, d_am_um=2.0), map_voxel_um=0.25, still={"8": dict(steps=200)}, packs=dict(s202=dict(seed=1, n_am=2, n_se=1, sha256="0" * 64)))
        rng = np.random.default_rng(1)
        body, z = np.repeat([0, 1, 2], 4000), rng.uniform(0.0, 3.0, 12000)
        x = np.column_stack([rng.uniform(0.0, 4.0, (12000, 2)), z])
        x[:4000, 0], x[4000:8000, 0] = 0.5 + rng.uniform(-0.4, 0.4, 4000), 2.6 + rng.uniform(-0.4, 0.4, 4000)
        x[:8000, 1] = 1.0 + rng.uniform(-0.4, 0.4, 8000)
        F1 = np.zeros((12000, 3, 3), np.float32)
        F1[:, 2, 2] = -0.004
        marks = np.vstack([[[0.9, 1.0, 1.5], [0.1, 1.0, 1.5]], [[2.2, 1.0, 1.5], [3.0, 1.0, 1.5]], [[3.5, 3.5, 1.0]]])
        bed = types.SimpleNamespace(info=dict(n_am=2, n_se=1), materials=(AM, SE), body=body, body_material=np.array([0, 0, 1]), body_pvol=np.full(3, 0.8 * 48.0 / 12000 / 64.0), lx_um=4.0, ly_um=4.0, z_floor=0.125, mbody=np.array([0, 0, 1, 1, 2]), nz=99,
                                    fingerprint=lambda materials=True: "bed", bodies_of=lambda name: np.array([0, 1]))
        table = rn.loads(bed, z, F1, 3.0)
        share, inside = rn.share_of(table, 16.0)
        box = lambda q: q / 4.0 + np.array([0.0, 0.0, 0.125])
        beds = run / "out/beds"
        beds.mkdir(parents=True)
        (run / "plan.json").write_text(json.dumps(p))
        np.savez(beds / "s202_c8.part1.state_end_hold.npz", bed=np.array("bed"), x=box(x), mx=box(marks), F=F1, host=np.array([3.0 / 4.0 + 0.125, 400.0]))
        solid = 0.8 * 0.996
        rows = [dict(steps=20 * (i + 1), phase="hold", lid_height_um=3.0, p_lid_gpa=inside / by, p_floor_gpa=inside / by, p_inside_gpa=inside, porosity=0.2, solid_fraction=solid, am_share_inside=share + share_by, am_share_lid=0.5, am_share_floor=0.5, am_lid_gpa=[0.1, 0.1], am_floor_gpa=[0.1, 0.1],
                     surface_points_lost=0) for i in range(20)]
        (beds / "s202_c8.part1.frames.jsonl").write_text("".join(json.dumps(q) + "\n" for q in rows))
        report = dict(ended="hold", steps_load=0, steps_hold=400, still=dict(met=True), slowed=None, early=0, start_porosity_pct=60.0)
        (beds / "s202_c8.json").write_text(json.dumps(dict(bed=dict(pack_sha256="0" * 64), bed_sha256="b", points=12000, surface_points=5, parts=[dict(schedule=report, frames="s202_c8.part1.frames.jsonl", used_to_step=400, settings=dict(code_sha256="c", transfer="double"), fast_math=False)])))
        with guest(run), mock.patch.object(s3, "engine", lambda: types.SimpleNamespace(Engine=type("Engine", (), dict(frame=lambda self: {})), RunFiles=type("RunFiles", (), dict(begin=lambda *a: None)), start=None, LidSchedule=object)), \
                mock.patch.object(rn, "make_bed", lambda e, q, s, where=None: bed), mock.patch("sys.stdout", io.StringIO()) as said:
            s3.note(dict(s3.ledger("s202_c8"), spec=p["walk"]["runs"][0]))
            before = signal.getsignal(signal.SIGTERM)
            try:
                code = rn.press("s202_c8")
            finally:
                signal.signal(signal.SIGTERM, before)
        return run, code, said.getvalue(), table

    def test_it_is_read(self):
        """The reading, its map and its pairs: numbers that are known."""
        run, code, said, table = self.finished()
        self.assertEqual(code, 0, said)
        got = json.loads((run / "out/readings/s202_c8.json").read_text())
        for k in ("am", "se", "am_um3", "se_um3", "grains_whole"):
            np.testing.assert_allclose(got["loads"][k], table[k], rtol=1e-6)
        self.assertAlmostEqual(sum(got["loads"]["am_um3"]) + sum(got["loads"]["se_um3"]), 0.8 * 0.996 * 48.0, 4)
        self.assertAlmostEqual(rn.am_volume_share(got["loads"]), 2 / 3, delta=0.02)
        self.assertEqual([q[:2] for q in got["pairs"]], [[0, 1]])                                              # centres 1.9 apart on one side and 2.1 on the other, both under 1.2 x 2
        self.assertAlmostEqual(got["pairs"][0][3], 1.1, 5)                                                    # 3.0 to 0.1 across the border (1.1), 0.9 to 2.2 inside (1.3)
        raw = (run / "out/maps/s202_c8.npz").read_bytes()
        self.assertEqual((got["map"]["sha256"], got["map"]["bytes"], got["map"]["voxel_um"], got["map"]["outside_um3"]), (hashlib.sha256(raw).hexdigest(), len(raw), 0.25, 0.0))
        with np.load(io.BytesIO(raw), allow_pickle=False) as q:
            self.assertEqual((q["grain"].shape, q["grain"].dtype, float(q["voxel_um"]), q["is_am"].tolist(), str(q["run"]), bool(q["physics_result"])), ((16, 16, 12), np.uint16, 0.25, [True, True, False], "s202_c8", False))
            self.assertAlmostEqual(float(q["height_um"]), 3.0, 9)
            self.assertEqual(set(np.unique(q["grain"])), {0, 1, 2, 3})
            self.assertEqual(set(np.unique(q["grain"][1:3, 3:5])) - {0}, {1})                                  # where the first grain lies
        self.assertEqual([q.name for q in (run / "out/maps").iterdir()], ["s202_c8.npz"])

    def test_it_is_not_read(self):
        """Loads 1.1 % apart, or a share that the points do not confirm: exit code 6, which the lane books as a run that broke down (not done again); no reading, no map."""
        for how, words in ((dict(by=0.989), "LOADS_DO_NOT_AGREE"), (dict(by=1.011), "LOADS_DO_NOT_AGREE"), (dict(share_by=0.0011), "READING_DIFFERS")):
            run, code, said, _ = self.finished(**how)
            self.assertEqual((code, (run / "out/readings").exists(), (run / "out/maps").exists()), (s3.NOT_STILL, False, False), said)
            self.assertRegex(rn.reason(dict(status="FAILED", why=said)), f"^{words}: ")
        self.assertEqual(self.finished(by=0.991)[1], 0)
        self.assertIn('status = "FAILED" if code in (3, 5, NOT_STILL) else "CRASHED"', Path(s3.__file__).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# The trial before the plan
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

OUT_OF_MEMORY = "[cuda_driver.h:operator()@92] CUDA Error CUDA_ERROR_OUT_OF_MEMORY: out of memory while calling mem_alloc (cuMemAlloc_v2)"
BY_THE_RULE = "NO_ROOM_ON_THE_CARD: s202 · 14 칸: colours [3, 7], lists 0.15, 269 layers need 22.9 GB, 22 are allowed"


def stand_in_fit(k):
    """What fit() does, without an engine.  How the first, second .. attempt goes stands in answers.json (fit: list of words, the last one for all further; fit_s: how long it takes).  On purpose it
    leaves a state under the name of the run, in the folder of the trial."""
    came = []
    signal.signal(signal.SIGTERM, lambda n, _: came.append(n))
    how, rec, own = json.loads(Path("answers.json").read_text()), json.loads(Path("out/fit.json").read_text()), Path("out/fit") / k / "beds"
    with open("fitted.txt", "a") as fh:
        fh.write(f"{k} {os.environ.get('SLURM_JOB_ID')} {json.dumps(rec['room'])}\n")
    own.mkdir(parents=True, exist_ok=True)
    (own / "s202_c14.part1.state_step_400.npz").write_text("of the trial")
    what, t0 = how["fit"][min(int(k), len(how["fit"])) - 1], time.monotonic()
    while time.monotonic() - t0 < (60 if what == "hangs" else how["fit_s"]):
        if came:
            return 143
        time.sleep(0.01)
    if what == "rule":
        raise SystemExit(BY_THE_RULE)
    if what == "memory":
        raise RuntimeError(OUT_OF_MEMORY)
    if what == "dies":                                                                                       # the driver takes the whole process with it, after some pages of its own
        print(OUT_OF_MEMORY + "\n" + "* Taichi Core - Stack Traceback *\n" * 400, flush=True)
        os.abort()
    if what == "breaks":
        raise RuntimeError("made up: unspecified launch failure")                                            # a traceback shows this line, with the words: out of memory
    if what == "host":
        raise MemoryError("Unable to allocate 2.31 GiB for an array with shape (69020179, 3, 3) and data type float32")
    if what == "colours always" or what == "colours" and not rec["room"]:
        print("COLOURS_NOT_ENOUGH: needed now AM 4, SE 9; there 3, 7")
        return 4
    print("FIT " + json.dumps(dict(steps=400, ms=353.0, colours=[3, 7], list_fraction=0.15, layers=269)), flush=True)
    if what == "dies at the door":
        os.abort()
    return 0


class Fit(Temp):
    """One attempt at the trial as a lane makes it (try_it), with a stand-in for its process; who makes it and when; what follows from it."""

    def setUp(self):
        super().setUp()
        with filled():
            self.p = json.loads(json.dumps(mk.plan()))
        self.p["pace"] = dict(beat_s=0.05, poll_s=0.1, lost_s=3.0)
        self.run_ = self.d / "run"
        self.run_.mkdir()
        (self.run_ / "plan.json").write_text(json.dumps(self.p))
        source = Path(__file__).read_text(encoding="utf-8")
        body = source[source.index("def stand_in_fit(k):"):source.index("class Fit(Temp):")]
        (self.run_ / "s3_run.py").write_text(f"import json, os, signal, sys, time\nfrom pathlib import Path\nOUT_OF_MEMORY = {OUT_OF_MEMORY!r}\nBY_THE_RULE = {BY_THE_RULE!r}\n{body}\nassert sys.argv[1] == 'fit'\nsys.exit(stand_in_fit(sys.argv[2]))\n", encoding="utf-8")
        g = guest(self.run_)
        g.__enter__()
        self.addCleanup(g.__exit__, None, None, None)
        for name, value in (("LOOK_S", 0.02), ("card_now", lambda arch: None)):
            q = mock.patch.object(rn, name, value)
            q.start()
            self.addCleanup(q.stop)
        self.spec = dict(next(q for q in self.p["walk"]["runs"] if q["run"] == "s202_c14"), run="fit")

    def attempt(self, *how, k=1, fit_s=0.0, came=None, child=None, **more):
        """How the lane's k-th attempt ends."""
        (self.run_ / "answers.json").write_text(json.dumps(dict(fit=list(how), fit_s=fit_s)))
        d = s3.CLAIMS / f"fit.{k}"
        d.mkdir(parents=True, exist_ok=True)
        with mock.patch("sys.stdout", io.StringIO()):
            return s3.attempt(dict(self.p, fit=dict(self.p["fit"], **more)), self.spec, k, d, [] if came is None else came, [None] if child is None else child)

    def rec(self):
        return json.loads((s3.OUT / "fit.json").read_text())

    def end(self, k=1):
        return json.loads((s3.CLAIMS / f"fit.{k}/end.json").read_text())["status"]

    def fitted(self):
        f = self.run_ / "fitted.txt"
        return f.read_text().splitlines() if f.is_file() else []

    def left(self):
        """Files that a run or the judge could take for something of a run."""
        return sorted(str(q.relative_to(s3.OUT)) for folder in ("beds", "runs", "readings", "maps", "windows", "curves", "clock", "marks", "fit") for q in (s3.OUT / folder).rglob("*") if q.is_file())

    def test_it_fits(self):
        """What it writes down: the most and the least of the card's memory that were seen, the time of a step, the hours that follow; and nothing stays that could be taken for a run."""
        looks = [(500, 23600, 24576), (20900, 3200, 24576), (23500, 600, 24576), (20800, 3300, 24576)]
        with mock.patch.object(rn, "card_now", lambda arch, q=iter(looks): next(q, None)):
            self.assertEqual(self.attempt("fits", fit_s=0.4), "FITS")
        r = self.rec()
        self.assertEqual((r["status"], r["run"], r["physics_result"], r["label"], r["plan_sha256"]), ("FITS", "s202_c14", False, self.p["label"], s3.sha256(s3.RUN / "plan.json")))
        self.assertEqual((r["memory_most_mib"], r["memory_free_mib"], r["memory_total_mib"]), (23500, 600, 24576))
        self.assertEqual((r["steps"], r["ms"], r["colours"], r["list_fraction"], r["layers"]), (400, 353.0, [3, 7], 0.15, 269))
        q = self.p["beds"]["s202@14"]
        self.assertAlmostEqual(r["hours"], (q["steps_load"] + q["steps_hold"]) * 0.353 * 1.46 / 3600, 2)
        self.assertAlmostEqual(r["hours"], 24.8, delta=0.1)                                                   # at the speed that was expected: the hours of the table
        self.assertEqual((self.end(), self.left(), rn.fit_says()["status"]), ("FITS", [], "FITS"))
        self.assertEqual([q.name for q in (s3.OUT / "logs").iterdir()], ["fit.1.1.log"])
        self.assertEqual([(q["claim"], q["status"], q["exit_codes"]) for q in r["attempts"]], [(1, "FITS", [0])])

    def test_a_process_that_dies_on_its_way_out(self):
        """What it had to find is found and said by then."""
        self.assertEqual(self.attempt("dies at the door"), "FITS")
        self.assertEqual((self.rec()["ms"], self.rec()["attempts"][0]["exit_codes"]), (353.0, [-6]))

    def test_without_a_card_to_look_at(self):
        self.assertEqual(self.attempt("fits", fit_s=0.1), "FITS")
        self.assertEqual([self.rec()[q] for q in ("memory_most_mib", "memory_free_mib", "memory_total_mib")], [None] * 3)

    def test_it_does_not_fit(self):
        """The runner's own rule refuses, the engine says that the memory is not enough, or the driver takes the process with it: once is enough to know."""
        for i, (how, words) in enumerate((("rule", BY_THE_RULE), ("memory", "CUDA_ERROR_OUT_OF_MEMORY"), ("dies", "CUDA_ERROR_OUT_OF_MEMORY"))):
            with self.subTest(how):
                shutil.rmtree(s3.OUT, ignore_errors=True)
                self.assertEqual(self.attempt(how), "NO_ROOM")
                self.assertEqual((self.rec()["status"], self.end(), self.left()), ("NO_ROOM", "NO_ROOM", []))
                self.assertIn(words, self.rec()["why"])
                self.assertLess(len(self.rec()["why"]), 260)
                self.assertEqual(len(self.fitted()), i + 1)
                self.assertEqual({k: q.get("held") for k, q in s3.seen_so_far().items()}, dict(s202_c14=True, s101_c14=True))

    def test_what_says_that_the_card_is_full(self):
        """Messages of the driver and of Taichi 1.7.3 as they stand in its library; those about the memory of the machine, and lines of a program, are none."""
        for full, q in ((True, "[E 12/27/26 03:00:00.000 77] " + OUT_OF_MEMORY), (True, "RuntimeError: " + OUT_OF_MEMORY), (True, "[device_memory_pool.cpp:allocate_raw_memory@91] Device memory allocation (2484726444 B) failed."), (True, BY_THE_RULE),
                        (True, "Out of CUDA pre-allocated memory. Consider using ti.init(device_memory_fraction=0.9)"), (True, "Failed to allocate memory for `runtime_get_memory_requirements`"), (False, "Virtual memory allocation (99 B) failed."), (False, "LLVM ERROR: out of memory"),
                        (False, "MemoryError: Unable to allocate 2.31 GiB for an array"), (False, "std::bad_alloc"), (False, "CUDA Error CUDA_ERROR_LAUNCH_FAILED: launch failed while calling launch_kernel"), (False, "    raise SystemExit(NO_ROOM_ON_THE_CARD)"), (False, "COLOURS_NOT_ENOUGH: needed now AM 4, SE 9; there 3, 7")):
            self.assertEqual(bool(rn.NO_ROOM.search(f"room: colours [3, 7]\n{q}\nlast")), full, q)
        said = re.search(r'raise SystemExit\(f"(\w+): ', Path(rn.__file__).read_text(encoding="utf-8").split("def room_for(")[1])[1]
        self.assertTrue(rn.NO_ROOM.search(said))                                                              # what room_for says when nothing is to spare

    def test_it_breaks(self):
        """Another reason than the card: twice it may be done again; after the third time it is given up and holds nothing back."""
        for k, status in ((1, "BROKEN"), (2, "BROKEN"), (3, "GIVEN_UP")):
            self.assertEqual(self.attempt("breaks", k=k), status)
            self.assertEqual((self.rec()["status"], self.end(k)), (status, status))
            self.assertIn("unspecified launch failure", self.rec()["why"])
        self.assertEqual(([q["claim"] for q in self.rec()["attempts"]], s3.seen_so_far(), self.left()), ([1, 2, 3], {}, []))
        shutil.rmtree(s3.OUT)
        self.assertEqual(self.attempt("host"), "BROKEN")                                                      # the memory of the machine, not that of the card

    def test_what_a_lost_one_has_left_goes(self):
        """The machine of the first attempt was lost and with it nobody was there to clear up: the second one does, before it begins."""
        s3.write(s3.OUT / "fit/1/beds/s202_c14.part1.state_step_400.npz", "of an attempt that was lost")
        self.assertEqual(len(self.left()), 1)
        self.assertEqual(self.attempt("fits", k=2), "FITS")
        self.assertEqual((self.left(), (s3.OUT / "fit").exists()), ([], False))

    def test_it_asks_for_more_room(self):
        """As a run would: the same again with more colours, in a new process; that is no attempt that broke.  Asked again and again: broken."""
        self.assertEqual(self.attempt("colours"), "FITS")
        self.assertEqual([q.split(" ", 2)[2] for q in self.fitted()], ["{}", '{"colours": [4, 9]}'])
        self.assertEqual((sorted(q.name for q in (s3.OUT / "logs").iterdir()), self.rec()["attempts"][0]["exit_codes"]), (["fit.1.1.log", "fit.1.2.log"], [4, 0]))
        self.assertEqual(self.attempt("colours always", k=2), "BROKEN")
        self.assertEqual(len(self.fitted()), 2 + 8)
        self.assertEqual(json.loads(self.fitted()[2].split(" ", 2)[2]), {})                                    # an attempt begins with the room of the plan, as a run does

    def test_it_hangs(self):
        t0 = time.monotonic()
        self.assertEqual(self.attempt("hangs", most_s=0.5), "BROKEN")
        self.assertLess(time.monotonic() - t0, 10)
        self.assertIn("끝나지 않아 멈춤", self.rec()["why"])
        self.assertEqual(self.left(), [])

    def test_the_signal(self):
        """Cut in the middle, or while its process is being made: that is no answer; the lane's child has ended."""
        for early in (False, True):
            with self.subTest(early):
                shutil.rmtree(s3.OUT, ignore_errors=True)
                came, child = [], [None]

                def on_signal():
                    came.append(15)
                    if child[0] is not None:
                        child[0].send_signal(signal.SIGTERM)
                if early:
                    came.append(15)
                else:
                    q = threading.Timer(0.5, on_signal)
                    q.start()
                    self.addCleanup(q.cancel)
                self.assertEqual(self.attempt("hangs", came=came, child=child), "CUT")
                self.assertEqual((self.end(), self.rec()["status"], child, self.left(), rn.fit_says()), ("CUT", "CUT", [None], [], None))
        self.assertEqual(self.attempt("hangs", k=3, came=[15]), "GIVEN_UP")

    def test_a_result_that_came_with_the_signal_counts(self):
        with mock.patch.object(subprocess.Popen, "send_signal", lambda self, s: None):
            self.assertEqual(self.attempt("fits", came=[15]), "FITS")
        shutil.rmtree(s3.OUT)
        with mock.patch.object(subprocess.Popen, "send_signal", lambda self, s: None):
            self.assertEqual(self.attempt("memory", came=[15]), "NO_ROOM")

    def test_another_lane_has_taken_it_over(self):
        """This lane was taken for dead: its process ends, and it writes nothing over what the other one says."""
        q = threading.Timer(0.5, lambda: (s3.CLAIMS / "fit.2").mkdir())
        q.start()
        self.addCleanup(q.cancel)
        child = [None]
        self.assertEqual(self.attempt("hangs", child=child), "TAKEN")
        self.assertEqual((child, (s3.CLAIMS / "fit.1/end.json").exists(), self.rec()["status"], self.left()), ([None], False, "RUNNING", []))

    def test_a_lane_that_was_taken_for_dead_writes_nothing(self):
        """Its process ends by itself, but by then another lane has made the trial: what that one wrote stays."""
        def other():                                                                                         # between two signs of life of this one
            (s3.CLAIMS / "fit.2").mkdir()
            s3.write(s3.OUT / "fit.json", dict(status="NO_ROOM", attempts=[]))
        q = threading.Timer(0.3, other)
        q.start()
        self.addCleanup(q.cancel)
        with mock.patch.dict(self.p["pace"], beat_s=60):
            self.assertEqual(self.attempt("breaks", fit_s=0.8), "TAKEN")
        self.assertEqual((self.rec()["status"], (s3.CLAIMS / "fit.1/end.json").exists(), self.left()), ("NO_ROOM", False, []))

    def test_signs_of_life(self):
        self.attempt("fits", fit_s=0.5)
        self.assertTrue((s3.CLAIMS / "fit.1/beat").exists())

    def first(self, ids=("1", "2"), job="1"):
        with mock.patch.object(s3, "jobs_there", lambda: None if ids is None else set(ids)), mock.patch.dict(os.environ, SLURM_JOB_ID=job):
            return rn.first_of_all(self.p, "1")

    def test_who_makes_it(self):
        """The first lane that comes; nobody beside it; after one that was cut, broke or was lost the next that comes, up to three in all; nobody once it is decided."""
        got = self.first()
        self.assertEqual((got[0], got[1], got[2], got[3], got[4]), ("TAKE", self.spec, 1, s3.CLAIMS / "fit.1", "NEW"))
        self.assertEqual(json.loads((s3.CLAIMS / "fit.1/who.json").read_text())["job"], "1")
        self.assertIsNone(self.first(job="2"))                                                                # it is being made
        s3.write(s3.CLAIMS / "fit.1/end.json", dict(status="CUT"))
        self.assertEqual(self.first(job="2")[2:], (2, s3.CLAIMS / "fit.2", "CUT"))
        self.assertIsNone(self.first(ids=("1", "2", "3"), job="3"))
        got = self.first(ids=("3",), job="3")                                                                 # job 2 is gone and left no word
        self.assertEqual((got[2], got[4]), (3, "LOST"))
        self.assertFalse((s3.OUT / "fit.json").exists())
        s3.write(s3.OUT / "fit/3/beds/fit.json", {})
        self.assertIsNone(self.first(ids=("4",), job="4"))                                                    # the third one too: given up, and written down
        self.assertFalse((s3.OUT / "fit").exists())
        self.assertEqual((self.rec()["status"], rn.fit_says()["status"]), ("GIVEN_UP", "GIVEN_UP"))
        self.assertIn("사라", self.rec()["why"])
        self.assertIsNone(self.first(ids=("5",), job="5"))
        self.assertEqual(sorted(q.name for q in s3.CLAIMS.glob("fit.*")), ["fit.1", "fit.2", "fit.3"])

    def test_once_for_the_whole_campaign(self):
        """A job that comes back to a folder with an answer does not ask again; not even when the answer itself is late on a shared disk and only the end of the attempt can be seen."""
        for status in ("FITS", "NO_ROOM", "GIVEN_UP"):
            for late in (False, True):
                shutil.rmtree(s3.OUT, ignore_errors=True)
                s3.write(s3.CLAIMS / "fit.1/end.json", dict(status=status))
                s3.write(s3.OUT / "fit.json", dict(status="RUNNING" if late else status, attempts=[]))
                self.assertEqual((self.first(), rn.fit_says()["status"], len(list(s3.CLAIMS.glob("fit.*")))), (None, status, 1), (status, late))
                self.assertEqual("s101_c14" in s3.seen_so_far(), status == "NO_ROOM")
                with mock.patch.object(rn, "fit_says", lambda: None):                                         # it was decided between the two looks of this lane
                    self.assertEqual((self.first(), len(list(s3.CLAIMS.glob("fit.*")))), (None, 1))

    def test_runs_of_the_finest_grid_wait_for_it(self):
        """Nobody begins one before the trial has said something; all other runs do not care."""
        self.assertIsNone(s3.take("s202_c14", 1, "1"))
        self.assertIsNone(s3.take("s101_c14", 1, "1"))
        self.assertEqual(s3.take("s202_c12_xy", 1, "1"), s3.CLAIMS / "s202_c12_xy.1")
        s3.write(s3.OUT / "fit.json", dict(status="BROKEN", attempts=[]))
        self.assertIsNone(s3.take("s202_c14", 1, "1"))
        for status, there in (("FITS", True), ("GIVEN_UP", True), ("NO_ROOM", False)):                          # no room: not even by a lane that had looked at the list a moment before
            shutil.rmtree(s3.OUT)
            s3.write(s3.OUT / "fit.json", dict(status=status, attempts=[]))
            self.assertEqual((s3.take("s202_c14", 1, "1"), s3.take("s202_c14", 1, "2")), (s3.CLAIMS / "s202_c14.1" if there else None, None))
            self.assertEqual(s3.take("s202_c8", 1, "1"), s3.CLAIMS / "s202_c8.1")

    def test_what_a_lane_does_next(self):
        """pick(): the trial; the plan while another lane is at it; and a word of its own when only runs of the finest grid are left and the trial is still going on."""
        ids = lambda: {"1", "2"}
        with mock.patch.object(s3, "jobs_there", ids), mock.patch.dict(os.environ, SLURM_JOB_ID="1"):
            p = dict(self.p, disk_gb=0)
            self.assertEqual([q for q in s3.pick(p, "1", {})][1]["run"], "fit")
            with mock.patch.dict(os.environ, SLURM_JOB_ID="2"):
                self.assertEqual(s3.pick(p, "2", {})[1]["run"], "s202_c8")
                few = dict(p, walk=dict(p["walk"], runs=[q for q in p["walk"]["runs"] if q["cells"] == 14]))
                self.assertEqual(s3.pick(few, "2", {}), ("WAIT", "14 칸 시험이 끝나기를 기다린다"))
                s3.write(s3.OUT / "fit.json", dict(status="FITS", attempts=[]))
                self.assertEqual(s3.pick(few, "2", {})[1]["run"], "s202_c14")

    def test_what_the_screen_says(self):
        """One line, at the top, for everything that can be; more only where the author has to decide."""
        words = lambda rec, k=0, how="NEW": rn.fit_words(self.p, rec, k, how)
        self.assertEqual(words(None), "14 칸 시험: 아직 — 잡이 시작하면 맨 먼저 5 분쯤, 가장 큰 침대 (s202 · 14 칸) 가 카드에 들어가는지 본다")
        self.assertEqual(words(dict(status="RUNNING", attempts=[]), 1, "RUNNING"), "14 칸 시험: 도는 중 — 가장 큰 침대 (s202 · 14 칸) 가 카드에 들어가는지 5 분쯤 본다")
        rec = dict(status="FITS", memory_most_mib=21094, memory_free_mib=3041, memory_total_mib=24576, ms=353.4, hours=24.83, attempts=[{}])
        self.assertEqual(words(rec, 1, "FITS"), "14 칸 시험: ✅ 카드에 들어간다 — 메모리 20.6 / 24.0 GiB (남은 것 3.0) · 걸음마다 353 ms → 14 칸 한 런 약 25 시간 [이른 어림: 알갱이가 닿을수록 걸음이 느려져 1.46 배로 셈]")
        self.assertIn("카드 메모리는 읽지 못함", words(dict(rec, memory_most_mib=None, memory_free_mib=None, memory_total_mib=None), 1, "FITS"))
        full = dict(status="NO_ROOM", why="CUDA Error: out of memory", memory_most_mib=24500, memory_free_mib=20, memory_total_mib=24576, attempts=[{}])
        self.assertEqual(words(full, 1, "NO_ROOM").splitlines(), [                                             # plain words first; those of the program last, for the session
            "⛔ 14 칸은 이 카드에 들어가지 않는다 (맨 앞 시험 · 메모리를 23.9 / 24.0 GiB 까지 쓰고 모자람)", "   정할 것 하나: 14 칸 대신 13 칸으로 돌릴까, 메모리가 더 큰 카드에서 14 칸을 돌릴까 → 이 네 줄을 세션에 붙여 준다",
            "   8 · 12 칸 런은 그대로 돈다.  14 칸 둘 (s202 · 14 칸 / s101 · 14 칸) 은 멈춰 두었다: 정하지 않은 채 끝나면 답은 '보류' 다", "   프로그램의 말: CUDA Error: out of memory"])
        got = words(dict(full, why=BY_THE_RULE, memory_most_mib=3, memory_free_mib=24133), 1, "NO_ROOM").splitlines()
        self.assertEqual((got[0], got[-1]), ("⛔ 14 칸은 이 카드에 들어가지 않는다 (맨 앞 시험 · 시작하기 전에 셈한 메모리가 한도를 넘음)", f"   프로그램의 말: {BY_THE_RULE}"))           # nothing lay on the card yet: what was seen of its memory says nothing
        self.assertEqual(words(dict(full, memory_most_mib=None), 1, "NO_ROOM").splitlines()[0], "⛔ 14 칸은 이 카드에 들어가지 않는다 (맨 앞 시험 · 메모리가 모자람)")
        self.assertIn("14 칸 시험: 끊김 (1 번째 · 신호를 받음) → 다시 한다 (모두 세 번까지)", words(dict(status="CUT", why="신호를 받음", attempts=[{}]), 1, "CUT"))
        self.assertIn("14 칸 시험: 끊김 (2 번째 · 그 잡이 사라짐) → 다시 한다", words(dict(status="RUNNING", attempts=[{}, {}]), 2, "LOST"))
        got = words(dict(status="GIVEN_UP", why="made up", attempts=[{}] * 3), 3, "GIVEN_UP")
        self.assertEqual(got, "⚠ 14 칸 시험을 세 번 해도 끝내지 못했다 (made up) — 계획은 그대로 간다.  14 칸이 카드에 들어가는지는 그 런의 차례에서 안다")
        for q in (words(None), words(rec, 1, "FITS"), got):
            self.assertNotIn("\n", q)

    def test_the_trial_itself(self):
        """fit(), with a stand-in for the engine: the time of a step without the frames that wait for the compiler; all arrays once through the card, but no state on the disk; its files in its own folder."""
        now, passed, folder = [100.0], [], s3.OUT / "fit/1"

        class Engine:
            steps = 0

            def frame(self):
                now[0] += 60.0 if self.steps == 20 else 11.0 if self.steps == 40 else 0.4 * 20                 # the first frames wait for the compiler
                return {}

        class RunFiles:
            def state(self, *a, **k):
                raise AssertionError("a state on the disk")

        def run_bed(bed, beds, **k):
            sim, files = eng.Engine(), eng.RunFiles()
            for _ in range(k["max_frames"]):
                sim.steps += 20
                sim.frame()
            files.state(types.SimpleNamespace(state=lambda: passed.append(1)), None, {}, "stopped_step_400")
            beds.mkdir(parents=True)
            (beds / "fit.json").write_text("{}")
            return dict(exit_code=0, status="MAX_FRAMES", parts=[{}])
        eng = types.SimpleNamespace(Engine=Engine, RunFiles=RunFiles, EngineStop=ZeroDivisionError, start=lambda *a: None, run_bed=run_bed)
        s3.write(s3.OUT / "fit.json", dict(status="RUNNING", room={}, attempts=[]))
        with mock.patch.object(s3, "engine", lambda: eng), mock.patch.object(s3, "arithmetic"), mock.patch.object(s3, "count_lost"), mock.patch.object(s3, "hold_until_still"), mock.patch("sys.stdout", io.StringIO()) as said, \
                mock.patch.object(rn, "time", types.SimpleNamespace(monotonic=lambda: now[0], time=time.time, sleep=time.sleep)), \
                mock.patch.object(rn, "make_bed", lambda e, p, q, where=None: self.assertEqual((q["run"], where), ("s202_c14", folder)) or types.SimpleNamespace(nz=269)):
            self.assertEqual(rn.fit("1"), 0)
        got = json.loads(re.search(r"(?m)^FIT (.*)$", said.getvalue())[1])
        self.assertEqual((got["steps"], got["colours"], got["list_fraction"], got["layers"]), (400, [3, 7], 0.15, 269))
        self.assertAlmostEqual(got["ms"], 400.0, 6)
        self.assertEqual((passed, [str(q.relative_to(s3.OUT)) for q in s3.OUT.rglob("*") if q.is_file()]), ([1], ["fit.json", "fit/1/beds/fit.json"]))

    def test_the_surface_points_of_the_trial_stay_with_it(self):
        """The bed of the trial keeps its surface points in the folder of the trial; the run puts its own."""
        heard = []
        q = self.p["packs"]["s202"]
        eng = types.SimpleNamespace(bed_from_packing=lambda **k: FakeBed(info=dict(pack_sha256=q["sha256"], n_am=q["n_am"], n_se=q["n_se"]), x=np.zeros((1, 3)), mx=np.array([[0.5, 0.6, 0.7]]), dx=1.0 / 280, area=1.0), material_am=lambda: "AM", material_se=lambda sigma_y_gpa: "SE")
        spec = next(q for q in self.p["walk"]["runs"] if q["run"] == "s202_c14")
        for where, name in ((s3.OUT / "fit/1", "out/fit/1/marks/s202_c14_0_0.npy"), (None, "out/marks/s202_c14_0_0.npy")):
            before = set(self.run_.rglob("*.npy"))
            rn.make_bed(eng, self.p, spec, *([where] if where else []))
            heard += [str(f.relative_to(self.run_.resolve())) for f in set(self.run_.resolve().rglob("*.npy")) - {q.resolve() for q in before}]
            self.assertEqual(heard[-1], name)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Runs without an engine
# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

@functools.lru_cache(maxsize=None)
def _frames(plan_text, spec_text, share, solid, porosity_pct):
    p, spec = json.loads(plan_text), json.loads(spec_text)
    q, area = p["beds"][rn.key(spec)], p["box"]["lx_um"] * p["box"]["ly_um"]
    p3 = dict(lids=p["lids"], start_solid=q["solid_um"] / p["box"]["lz_um"], target_gpa=p["target_gpa"], still=p["still"][str(spec["cells"])], cut_um=0.1, servo_mean_frames=p["servo_mean_frames"],
              packs=dict(x=dict(n=q["solid_um"] * area * 6 / math.pi, side_um=math.sqrt(area))))                # grains of 1 um that fill as much
    rows, report, _ = t3.made_up_frames(p3, dict(spec, pack="x"), porosity_pct - 1.5)
    n_am, rng = p["packs"][spec["pack"]]["n_am"], np.random.default_rng(len(rows))
    for i, r in enumerate(rows):
        r.update(solid_fraction=solid, am_share_inside=share + 0.002 * math.sin(i), am_share_lid=share - 0.1 if i > 5 else None, am_share_floor=share - 0.2 if i > 5 else None, list_use=0.5, nodes_two=10, nodes_three_or_more=3, pairs_without_surface_points=3 + i // 200, am_lid_gpa=[r["p_lid_gpa"] / n_am * (share - 0.1)] * n_am,
                 am_floor_gpa=[r["p_floor_gpa"] / n_am * (share - 0.2)] * n_am, p_inside_gpa=r["p_lid_gpa"] - 0.0002)
    return json.dumps([rows, report])


def made_up_run(p, spec, share, solid=0.80, porosity_pct=19.0, grains=None):
    """(frames, report of the lid program, table of the loads) of a run that ends with these readings."""
    rows, report = json.loads(_frames(json.dumps({k: p[k] for k in ("beds", "box", "lids", "target_gpa", "still", "servo_mean_frames", "packs")}), json.dumps(spec), share, solid, porosity_pct))
    end, area = rows[-1], p["box"]["lx_um"] * p["box"]["ly_um"]
    whole = end["p_inside_gpa"] * area * end["lid_height_um"]                                                 # the same pressure in every slice
    s = end["am_share_inside"]
    g = np.array(grains if grains is not None else grains_of(share)[:p["packs"][spec["pack"]]["n_am"]])
    band = (g / g.sum() * s * whole / 2).tolist()
    filled = end["solid_fraction"] * area * end["lid_height_um"]                                                # AM fills two thirds of the solid, everywhere alike
    return rows, report, dict(height_um=end["lid_height_um"], am=[s * whole / 20] * 20, se=[(1 - s) * whole / 20] * 20, grains_band=band, grains_whole=[2 * q for q in band], grains_height_um=[5.0] * len(band),
                              am_um3=[filled / 30] * 20, se_um3=[filled / 60] * 20, behind=dict(am=0.0, se=0.0), behind_um3=dict(am=0.0, se=0.0))


@functools.lru_cache(maxsize=None)
def made_up_map(sides, height, voxel, n_am, n_se, run):
    """The bytes of a map whose middle is AM and whose rest is SE, four fifths of it filled."""
    shape = (round(sides[0] / voxel), round(sides[1] / voxel), math.ceil(height / voxel - 1e-9))
    grain = np.zeros(shape, np.uint16)
    grain[: round(0.8 * shape[0])] = 1 + n_am + n_se - 1
    for i in range(n_am):
        grain[i * round(0.8 * shape[0]) // n_am: (i + 1) * round(0.8 * shape[0]) // n_am, : round(shape[1] * 2 / 3)] = 1 + i
    out = io.BytesIO()
    np.savez_compressed(out, label=np.array("DEVELOPMENT_DATA_ONLY"), physics_result=np.array(False), run=np.array(run), voxel_um=np.array(voxel), height_um=np.array(height), sides_um=np.array(sides), is_am=np.arange(n_am + n_se) < n_am, grain=grain)
    return out.getvalue()


def made_up_settings(p, spec):
    lid = p["lids"][spec["lid"]]
    return dict(contact="simultaneous", touch="local_gap", wall_touch="local_gap", transfer="double", friction=[[spec["mu_am"], spec["mu_am"]], [spec["mu_am"], spec["mu"]]], code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"][jd.OLD], target_gpa=p["target_gpa"],
                platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], hold_steps=p["hold_steps"], material_0_AM_e_gpa=140.0, material_0_AM_nu=0.25, material_0_AM_sigma_y_gpa=10.0,
                material_0_AM_rho=4.85 / 1.64, material_1_SE_e_gpa=22.06, material_1_SE_nu=0.36, material_1_SE_sigma_y_gpa=spec["sy"], material_1_SE_rho=1.0)


def made_up_files(p, spec, name, share, plan_sha256, arch="cuda", **k):
    """{file name: object or text} of a run that was read."""
    rows, report, table = made_up_run(p, spec, share, **k)
    q, pack, run = p["beds"][rn.key(spec)], p["packs"][spec["pack"]], spec["run"]
    cells, n = rn.cells_of(p, spec), rows[-1]["steps"]
    part = dict(part=1, run=name, id=f"{name}.1", frames=f"{name}.part1.frames.jsonl", status="OK", exit_code=0, go_on_from=f"{name}.part1.state_end_hold.npz", first_step=1, last_step=n, used_to_step=n, schedule=report, arch=arch, fast_math=False, settings=made_up_settings(p, spec), s_per_step=0.2)
    bed = dict(kind="packing", pack=spec["pack"], pack_sha256=pack["sha256"], seed=pack["seed"], n_se=pack["n_se"], n_am=pack["n_am"], cells_per_d_se=cells, **({"shifted_cells": spec["shift"]} if any(spec["shift"]) else {}))
    receipt = dict(name=name, bed=bed, bed_sha256="b" * 64, points=q["points"], surface_points=q["marks"], grid=[round(p["box"]["lx_um"] * cells), round(p["box"]["ly_um"] * cells), 160], status="OK", exit_code=0, go_on_from=part["go_on_from"], parts=[part])
    window, mean = rn.window_of(rows, p["still"][str(spec["cells"])]["steps"])
    s, inside = rn.share_of(table, p["box"]["lx_um"] * p["box"]["ly_um"])
    reading = dict(label=p["label"], physics_result=False, run=run, spec=spec, engine_name=name, plan_sha256=plan_sha256, engine_sha256=p["code"]["files"][mk.ENGINE], transfer="double", fast_math=False, pack_sha256=pack["sha256"], bed_sha256="b" * 64, points=q["points"], surface_points=q["marks"],
                   steps=n, steps_load=report["steps_load"], steps_hold=report["steps_hold"], still=report["still"], slowed=report["slowed"], early=report["early"], start_porosity_pct=report["start_porosity_pct"], window=mean, at_end=dict(share=s, p_inside_gpa=inside, lost=0), loads=table,
                   pairs=[[0, 1, 6.02, 0.02], [0, 2, 6.5, 0.5], [1, 2, 7.1, 1.1]] if pack["n_am"] > 2 else [], state=dict(file="", bytes=0, sha256=""), read="t")
    raw = made_up_map((p["box"]["lx_um"], p["box"]["ly_um"]), table["height_um"], p["map_voxel_um"], pack["n_am"], pack["n_se"], run)
    reading["map"] = dict(file=f"{name}.npz", bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), voxel_um=p["map_voxel_um"], outside_um3=0.0)
    with mock.patch.object(s3, "CURVE", rn.CURVE):
        curve = s3.curve_text(rows)
    return {f"out/beds/{name}.json": receipt, f"out/curves/{name}.csv": curve, f"out/windows/{name}.txt": "".join(json.dumps(q) + "\n" for q in window), f"out/readings/{run}.json": reading,
            f"out/maps/{name}.npz": raw, f"out/clock/{run}.1.json": dict(memory_used_mib=21000, steps=n, s_per_step=0.2, colours=[4, 9], list_fraction=0.2, layers=170), f"out/clock/{run}.now.json": dict(memory_used_mib=21000, step=1000, colours=[3, 7], layers=269)}


def made_up_fit(p, plan_sha256, **k):
    """What the trial before the plan writes down when 14 cells fit; k: what is different."""
    return dict(dict(label=p["label"], physics_result=False, plan_sha256=plan_sha256, run=p["fit"]["run"], status="FITS", why="", room={}, memory_most_mib=21094, memory_free_mib=3041, memory_total_mib=24576, steps=400, ms=353.4, hours=24.83, colours=[3, 7], list_fraction=0.15, layers=269,
                     attempts=[dict(claim=1, job="1", started="t", ended="t", seconds=290.0, status="FITS", why="", logs=["fit.1.1.log"], exit_codes=[0])]), **k)


def made_up_return(folder, change=lambda f: None, shares=None, off=None, grains=None, failed=(), without=(), solid=None, solid_off=None, fit=None, **fill):
    """A return of the real plan with made-up numbers (shares, off, solid, solid_off: as for seen).  fit: what is different about the trial before the plan.  change: last touch on the files before
    they are packed by the runner's own function."""
    share, much = values_of(BASE, OFF, shares, off), values_of(SOLID, SOLID_OFF, solid, solid_off)
    with filled(**fill):
        p = json.loads(json.dumps(mk.plan()))
        plan_text = mk.plan_text(mk.plan())
    sha = hashlib.sha256(plan_text.encode()).hexdigest()
    f = {"plan.json": plan_text, "out/plan.sha256": sha + "\n", "out/door.1.json": dict(ok=True, arch_wanted="cuda", versions=["3.10.20", "1.26.4", "1.7.3"], probe=dict(arch="cuda")), "jobs.txt": "1 1 t -\n", "out/fit.json": made_up_fit(p, sha, **(fit or {}))}
    for spec in p["walk"]["runs"]:
        run = spec["run"]
        if run in without:
            continue
        lost = run in failed
        f[f"out/runs/{run}.json"] = dict(run=run, spec=spec, status="FAILED" if lost else "DONE", failed=int(lost), engine_name=run, room={}, states=[], why="SURFACE_POINTS_LOST: 9 of 9" if lost else "",
                                         attempts=[dict(log=f"{run}.1.log", seconds=3600.0, exit_code=5 if lost else 0, engine_name=run, status="FAILED" if lost else "DONE", why="")])
        f[f"out/claims/{run}.1/end.json"] = dict(status="FAILED" if lost else "DONE")
        if not lost:
            f.update(made_up_files(p, spec, run, share[run], sha, solid=much[run], grains=(grains or {}).get(run)))
    change(f)
    root = Path(folder) / f"made_up_{time.time_ns()}"
    for name, doc in f.items():
        g = root / name
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_bytes(doc if isinstance(doc, bytes) else (doc if isinstance(doc, str) else json.dumps(doc)).encode())
    target = root / "stage4_return.tgz"
    with guest(root), mock.patch.dict(os.environ, HOME=str(root / "nobody"), USER="zz", LOGNAME="zz"), mock.patch("getpass.getuser", return_value="zz"), mock.patch("socket.gethostname", return_value="zz"), mock.patch("sys.stdout", io.StringIO()) as said:
        if s3.pack(target, partial=True):
            raise AssertionError(said.getvalue())
    return target


class Judge(Temp):
    def judged(self, look=False, **k):
        t = made_up_return(self.d, **k)
        with filled(**{q: k[q] for q in ("mu05", "mu00") if q in k}):
            r = jd.Return(t, look=look)
            return r, jd.report(r, t)

    def refused(self, change, *words, only=None, **k):
        """only: the runs that come back (a run is looked at before it is asked whether all are there; so a case takes a tenth of the time)."""
        t = made_up_return(self.d, change, **(dict(without=[q for q in RUNS if q not in only]) if only else {}), **k)
        with self.assertRaises(jd.Refused) as c, filled():
            jd.Return(t)
        for q in words:
            self.assertIn(q, str(c.exception))

    def test_eight_cells_will_do(self):
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read)), ("EIGHT", 14))
        for run, share in values_of(BASE, OFF).items():
            self.assertAlmostEqual(r.read[run]["window"]["share"], share, delta=1e-4)
        for words in ("## 8 칸으로 됨 — 남은 오차가 두 충전 모두 선 안이다.  수렴했다는 말이 아니다", "DEVELOPMENT_DATA_ONLY", "physics_result false", "마찰 0.5 에서 0.392 GPa · 마찰 0 에서 0.451 GPa", "| s202 · 남은 오차 · 8 칸 | ≤ 0.05 | 0.0231 | 예 |", "단계 ⑤ 는 8 칸 · 충전 여덟",
                      "**늘 함께 적는 것**", "| 흔들림 · AM 몫 | < 0.016 | 0.0019 | 예 |", "| s202 · 14 칸 | **0.94", "- 되풀이 (s202 · 12 칸 · x · y 로 반 칸 옮김) − 바탕: AM 몫 +0.0010", "- 충전 사이 (8 칸 · s202 − s101): AM 몫 +0.0120", "카드 시간 모두 14.0", "4 + 9 · 170", "| 0.000 | 3.0 → 6.0 |",
                      "| s202 · 8 칸 · 판 절반 속도 | **0.95"):
            self.assertIn(words, text)
        self.assertNotIn("**아니오**", text.split("남은 오차 ÷ SE")[0])
        self.assertEqual(sum(q.startswith("| s202 · 8 → 12 칸 |") for q in text.splitlines()), 1)

    def test_the_other_endings(self):
        g = grains_of(0.90)
        flat = dict(s202_c8=0.85, s202_c12=0.90, s202_c14=0.90)
        for k, ending, words in ((dict(shares=dict(s202_c8=0.930)), "TWELVE", "단계 ⑤ 는 12 칸 · 충전 셋에서 시작"), (dict(shares=flat, grains=dict(s202_c8=[q - 0.05 / 16 for q in g], s202_c12=g, s202_c14=g)), "GRID", "여러 알갱이가 함께 움직였다"),
                                 (dict(shares=flat, grains=dict(s202_c8=[g[0] - 0.05] + g[1:], s202_c12=g, s202_c14=g)), "GRID", "몇 알갱이가 만든 차다"), (dict(off=dict(s202_c8_x=0.04)), "SCATTER", "격자 이야기를 하지 않는다"),
                                 (dict(failed=["s101_c14"]), "HOLD", "바탕 여섯이 다 있지 않다: s101 · 14 칸")):
            r, text = self.judged(**k)
            self.assertEqual(r.walk["ending"], ending)
            self.assertIn(f"## {jd.SAYS[ending]}", text)
            self.assertIn(words, text)
        self.assertIn("스스로 멈춘 런 (다시 하지 않는다): s101 · 14 칸: SURFACE_POINTS_LOST", text)

    def test_the_text_counts_where_the_runner_says_another_thing(self):
        """Next to a line the fractions of the runner and the printed numbers part: both are told, the text counts.  Away from the lines they are one (all the other cases here)."""
        flat = lambda a, b, c: {f"{k}_c{n}": v for k in ("s202", "s101") for n, v in ((8, a), (12, b), (14, c))}
        still = {q: 0.0 for q in REPEATS}
        for shares, off, runner, ending in ((flat(0.90, 0.92145, 0.92145), still, "TWELVE", "EIGHT"), (flat(0.90, 0.93206, 0.93206), still, "TWELVE", "GRID"), (flat(0.92, 0.92, 0.92), {q: 0.016 for q in REPEATS}, None, "SCATTER")):
            r, text = self.judged(shares=shares, off=off)
            self.assertEqual(r.said["ending"], ending, shares)
            self.assertIn(f"## {jd.SAYS[ending]}", text)
            if runner:
                self.assertEqual(r.walk["ending"], runner)
                self.assertIn(f"**다른 답이다** (서버 ↔ 글): 끝 {runner} ↔ {ending}", text)
                self.assertIn("→ 글을 따른다", text)
        r, text = self.judged()
        self.assertEqual((r.said["ending"], r.walk["ending"]), ("EIGHT", "EIGHT"))
        self.assertIn("서버 화면의 셈 (그 수들의 바탕인 분수 · 이진수) 은 같은 답이다", text)

    def test_without_a_value_for_friction_0(self):
        r, text = self.judged(mu00=None)
        self.assertEqual((r.walk["ending"], len(r.read), list(r.walk["friction"])), ("EIGHT", 13, ["s202_c8_am025"]))
        self.assertNotIn("마찰 0 에서", text)

    def test_unfinished(self):
        self.refused(lambda f: None, "NOT_FINISHED", "s101_c14", without=["s101_c14"])
        r, text = self.judged(look=True, without=RUNS[4:])                                                    # the first four
        self.assertIsNone(r.walk["ending"])
        for words in ("덜 끝난 묶음 — 판정이 아니다", "- 지금까지: 아직 끝이 아니다", "  - s202: AM 몫 8 칸 0.953 · 12 칸 0.948 → 가장 큰 차 0.005", "| s202 · 남은 오차 · 8 칸 | ≤ 0.05 | – | – |"):
            self.assertIn(words, text)
        for words in ("단계 ⑤ 에서**", "늘 함께 적는 것"):
            self.assertNotIn(words, text)
        r, text = self.judged(look=True, without=[q for q in RUNS if q != "s202_c12"])
        self.assertEqual(len(r.read), 1)

    def test_without_room_for_the_finest_grid(self):
        """The trial said that 14 cells do not fit: twelve runs come home, the answer is 'held back' and names what has to be decided; the readings are there all the same."""
        fine = ["s202_c14", "s101_c14"]
        r, text = self.judged(without=fine, fit=dict(status="NO_ROOM", why="CUDA Error CUDA_ERROR_OUT_OF_MEMORY: out of memory", memory_most_mib=24500, memory_free_mib=20))
        self.assertEqual((r.walk["ending"], len(r.read), r.walk["held"]), ("HOLD", 12, fine))
        for words in ("## 보류", "- 카드에 들어가지 않아 멈춰 둔 런: s202 · 14 칸 / s101 · 14 칸", "- 정할 것: 14 칸 대신 13 칸으로 돌릴지, 메모리가 더 큰 카드에서 14 칸을 돌릴지", "⛔ 14 칸은 이 카드에 들어가지 않는다", "프로그램의 말: CUDA Error CUDA_ERROR_OUT_OF_MEMORY", "| s202 · 8 칸 | **0.9530** |"):
            self.assertIn(words, text)
        self.assertNotIn("세션에 붙여 준다", text)                                                             # that is for the screen
        self.refused(lambda f: None, "NOT_FINISHED", "s202_c14, s101_c14", without=fine)                        # it fits, and yet they are not there
        self.refused(lambda f: None, "NOT_FINISHED", "s202_c14, s101_c14", without=fine, fit=dict(status="GIVEN_UP", why="made up"))
        self.refused(lambda f: None, "HELD_BACK_AND_YET_THERE", "s202_c14", fit=dict(status="NO_ROOM", why="made up"))

    def test_the_trial_before_the_plan(self):
        """It is told, and it is no reading; one of another plan, one that is not there or not decided is no part of a finished return."""
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read), r.fit["status"]), ("EIGHT", 14, "FITS"))
        self.assertIn("14 칸 시험: ✅ 카드에 들어간다 — 메모리 20.6 / 24.0 GiB", text)
        r, text = self.judged(fit=dict(status="GIVEN_UP", why="made up"))
        self.assertEqual(r.walk["ending"], "EIGHT")
        self.assertIn("⚠ 14 칸 시험을 세 번 해도 끝내지 못했다", text)
        some = dict(only=["s202_c8"])
        for k, v in (("plan_sha256", "0" * 64), ("label", "something else"), ("physics_result", True), ("run", "s202_c12")):
            self.refused(lambda f: f["out/fit.json"].update({k: v}), "ANOTHER_TRIAL", **some)
        self.refused(lambda f: f.pop("out/fit.json"), "MISSING", "out/fit.json", **some)
        for status in ("RUNNING", "CUT", "BROKEN"):
            self.refused(lambda f: f["out/fit.json"].update(status=status), "NOT_FINISHED", "trial", **some)
        r, text = self.judged(look=True, without=RUNS[1:], fit=dict(status="CUT", why="cut"))
        self.assertIsNone(r.walk["ending"])
        self.assertIn("14 칸 시험: 끊김", text)

    def test_returns_of_something_else_are_refused(self):
        part = lambda f, name="s202_c12": f[f"out/beds/{name}.json"]["parts"][0]
        cases = [(lambda f: part(f)["settings"].update(code_sha256="0" * 64), "ANOTHER_ENGINE"), (lambda f: part(f)["settings"].update(transfer="single"), "OTHER_TRANSFER"), (lambda f: part(f).update(fast_math=True), "OTHER_ARITHMETIC"), (lambda f: part(f).update(arch="x64"), "ANOTHER_PROCESSOR"),
                 (lambda f: part(f)["settings"].update(friction=[[0.5, 0.5], [0.5, 0.0]]), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(friction=[[0.25, 0.25], [0.25, 0.5]]), "OTHER_SETTINGS"),
                 (lambda f: part(f, "s202_c8_am025")["settings"].update(friction=[[0.5, 0.5], [0.5, 0.5]]), "OTHER_SETTINGS"), (lambda f: part(f, "s202_c8_slow")["settings"].update(slow_factor=0.5, servo_kp=4.0), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(material_1_SE_sigma_y_gpa=0.30), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(material_0_AM_e_gpa=100.0), "OTHER_SETTINGS"),
                 (lambda f: part(f)["settings"].update(servo_kp=0.5), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(platen_mach=0.0025), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(hold_steps=400), "OTHER_SETTINGS"), (lambda f: part(f).update(changed=dict(damp_hold=[0.05, 0.0])), "OTHER_SETTINGS"),
                 (lambda f: part(f)["schedule"].update(servo_mean_frames=1), "OTHER_LID_PROGRAM"), (lambda f: part(f)["schedule"].update(still_rule=dict(steps=200)), "OTHER_LID_PROGRAM"),
                 (lambda f: f["out/beds/s202_c12.json"]["bed"].update(seed=101), "ANOTHER_PACKING"), (lambda f: f["out/beds/s202_c12_xy.json"]["bed"].pop("shifted_cells"), "ANOTHER_PACKING"), (lambda f: f["out/beds/s202_c12.json"]["bed"].update(shifted_cells=[0.5, 0.5]), "ANOTHER_PACKING"),
                 (lambda f: f["out/beds/s202_c8_x.json"]["bed"].update(shifted_cells=[0.0, 0.5]), "ANOTHER_PACKING"),
                 (lambda f: f["out/beds/s202_c14.json"].update(grid=[240, 240, 160]), "ANOTHER_PACKING"), (lambda f: f["out/beds/s202_c14.json"].update(points=1), "ANOTHER_PACKING"), (lambda f: f["out/readings/s202_c12.json"].update(pack_sha256="0" * 64), "ANOTHER_PACKING"),
                 (lambda f: f["out/readings/s202_c12.json"].update(plan_sha256="0" * 64), "ANOTHER_ENGINE"), (lambda f: f["out/door.1.json"].update(probe=dict(arch="x64")), "ANOTHER_PROCESSOR"),
                 (lambda f: f.pop("out/plan.sha256") and f.update({"plan.json": f["plan.json"].replace('"left_over": 0.05', '"left_over": 0.06')}), "ANOTHER_PLAN")]
        some = ["s202_c12", "s202_c14", "s202_c12_xy", "s202_c8_x", "s202_c8_am025", "s202_c8_slow"]
        for change, words in cases:
            self.refused(change, words, only=some)

        def stray(f):
            for a in ("runs", "readings"):
                f[f"out/{a}/s303_c12.json"] = dict(f[f"out/{a}/s202_c12.json"], run="s303_c12")
        self.refused(stray, "RUN_NOBODY_ASKED_FOR", "s303_c12", only=["s202_c12"])
        self.refused(lambda f: f["out/runs/s202_c12.json"].update(spec=dict(f["out/runs/s202_c12.json"]["spec"], sy=0.4)), "OTHER_RUN_THAN_ASKED_FOR", only=["s202_c12"])
        for name in ("out/readings/s202_c12.json", "out/curves/s202_c12.csv", "out/windows/s202_c12.txt", "out/beds/s202_c12.json", "out/maps/s202_c12.npz"):
            self.refused(lambda f: f.pop(name), "MISSING", only=["s202_c12"])

    def test_the_numbers_are_counted_again(self):
        """Whatever the reading says, its raw frames and the table of the loads must say it too."""
        name = "s101_c14"
        self.refused(lambda f: f[f"out/readings/{name}.json"]["window"].update(share=0.80), "READING_DIFFERS", "means", only=[name])
        self.refused(lambda f: f[f"out/readings/{name}.json"]["window"].update(solid=0.81), "READING_DIFFERS", "means", only=[name])

        def frames(touch):
            def change(f):
                rows = [json.loads(q) for q in f[f"out/windows/{name}.txt"].splitlines()]
                touch(rows)
                f[f"out/windows/{name}.txt"] = "".join(json.dumps(q) + "\n" for q in rows)
            return change
        self.refused(frames(lambda r: r[5].update(am_share_inside=0.2)), "READING_DIFFERS", "and the curve", only=[name])
        self.refused(frames(lambda r: r.pop(5)), "FRAMES_MISSING", only=[name])
        self.refused(frames(lambda r: r.pop(0)), "FRAMES_MISSING", only=[name])
        self.refused(lambda f: f[f"out/readings/{name}.json"]["loads"]["am"].__setitem__(7, 0.0), "READING_DIFFERS", only=[name])
        self.refused(lambda f: f[f"out/readings/{name}.json"]["loads"]["grains_band"].__setitem__(7, 0.0), "READING_DIFFERS", "do not add up", only=[name])

        def together(share):                                                                                  # the recount agrees with itself and with the pressure, but not with the engine
            def change(f):
                got = f[f"out/readings/{name}.json"]
                t = got["loads"]
                for i in range(rn.SLICES):
                    whole = t["am"][i] + t["se"][i]
                    t["am"][i], t["se"][i] = share * whole, (1 - share) * whole
                band = sum(t["am"][rn.BAND[0]:rn.BAND[1]])
                t["grains_band"] = [q * band / sum(t["grains_band"]) for q in t["grains_band"]]
                got["at_end"]["share"] = rn.share_of(t, 400.0)[0]
            return change
        self.refused(together(BASE[name] + 0.02), "READING_DIFFERS", "loads by height: share 0.956", only=[name])
        got = lambda f: f[f"out/readings/{name}.json"]
        self.refused(lambda f: got(f)["loads"]["grains_whole"].__setitem__(3, 0.0), "READING_DIFFERS", "do not add up", only=[name])
        self.refused(lambda f: got(f)["loads"]["am_um3"].__setitem__(7, 0.0), "READING_DIFFERS", "solid fraction", only=[name])
        self.refused(lambda f: got(f)["loads"]["behind_um3"].update(se=9.0), "READING_DIFFERS", "solid fraction", only=[name])
        for pair in ([1, 0, 6.02, 0.02], [0, 16, 6.02, 0.02], [0, 1, 7.21, 1.2], [0, 1, 6.0, 6.5], [0, 1, 6.0, -0.1], [0, 1, 6.0, None]):
            self.refused(lambda f: got(f).update(pairs=[pair]), "READING_DIFFERS", "pairs", only=[name])
        self.refused(lambda f: got(f).update(pairs=[[0, 1, 6.02, 0.02]] * 2), "READING_DIFFERS", "pairs", only=[name])

    def test_a_load_that_does_not_agree_is_no_reading(self):
        """The runner does not read such a run; a return that has it as read is refused.  1.1 % less inside than under the lid, and every number agrees with every other."""
        def less(*a, whole=made_up_run, by=0.989, **k):
            rows, report, table = whole(*a, **k)
            for q in rows:
                q["p_inside_gpa"] = q["p_lid_gpa"] * by
            factor = rows[-1]["p_inside_gpa"] * 400.0 * rows[-1]["lid_height_um"] / (sum(table["am"]) + sum(table["se"]))
            return rows, report, dict(table, **{q: [factor * v for v in table[q]] for q in ("am", "se", "grains_band", "grains_whole")})
        with mock.patch.dict(globals(), made_up_run=less):
            self.refused(lambda f: None, "LOADS_DO_NOT_AGREE", only=["s202_c12"])
        with mock.patch.dict(globals(), made_up_run=lambda *a, **k: less(*a, by=0.991, **k)):
            self.assertEqual(self.judged()[0].walk["ending"], "EIGHT")

    def test_the_map(self):
        """Its bytes are those the runner noted, its make is that of the plan."""
        name = "out/maps/s202_c14.npz"

        def other(**new):
            def change(f):
                with np.load(io.BytesIO(f[name])) as q:
                    a = {k: q[k] for k in q.files}
                out = io.BytesIO()
                np.savez_compressed(out, **{k: v(a[k]) if callable(v) else v for k, v in {**a, **new}.items()})
                f[name] = out.getvalue()
                f["out/readings/s202_c14.json"]["map"]["sha256"] = hashlib.sha256(f[name]).hexdigest()
            return change
        self.refused(lambda f: f.update({name: f["out/maps/s202_c12.npz"]}), "MAP_DIFFERS", "its bytes", only=["s202_c12", "s202_c14"])
        for new in (dict(voxel_um=0.25), dict(height_um=lambda a: a + 0.01), dict(is_am=lambda a: ~a), dict(grain=lambda a: a[:, :, 1:]), dict(grain=lambda a: a.astype(np.uint32)), dict(grain=lambda a: a + np.uint16(2))):
            self.refused(other(**new), "MAP_DIFFERS", only=["s202_c12", "s202_c14"])
        self.refused(lambda f: (f.update({name: b"no zip"}), f["out/readings/s202_c14.json"]["map"].update(sha256=hashlib.sha256(b"no zip").hexdigest())), "NOT_READABLE", only=["s202_c12", "s202_c14"])
        self.refused(lambda f: f.update({"out/maps/s303_c8.npz": f[name]}), "READING_WITHOUT_ITS_RUN", "s303_c8", only=["s202_c12", "s202_c14"])

    def test_what_is_told_beside_the_answer(self):
        """The readings without a line: by hand from the made-up numbers of one run."""
        r, text = self.judged()
        table = text.split("### 함께 남기는 것")[1]
        row = next(q for q in table.splitlines() if q.startswith("| s202 · 14 칸 |")).strip("| ").split(" | ")
        g, box = r.read["s202_c14"], mk.BOX
        self.assertEqual(row[1], "0.667 · 0.947")                                                            # AM: two thirds of the solid, and what it carries
        self.assertEqual(row[2], f"{100 * g['window']['p_inside_gpa'] / g['window']['p_lid_gpa'] - 100:+.2f} %")
        force = [1e3 * q / 216 for q in g["loads"]["grains_whole"]]
        self.assertEqual(row[3], f"{min(force):.0f} · {np.median(force):.0f} · {max(force):.0f}")
        self.assertEqual(row[4], f"{sum(q > 67 for q in force)} · {sum(q > 207 for q in force)}")
        self.assertAlmostEqual(np.mean(force), 1e3 * 0.2998 * 0.947 * 400 * g["loads"]["height_um"] / 16 / 216, delta=1.0)        # all of them together: share x pressure x area x height / d^3
        self.assertEqual((row[5], row[6]), ("0.25", "0.020 · 0.500 · 1.100"))                                  # two pairs with a gap up to 0.65 um: 2 x 2 / 16 neighbours; the gaps of the nearest
        self.assertEqual(row[7], "0.800 · 0.800 · 0.669")                                                    # the map: how much of it is filled, the solid fraction, AM of the solid in the middle half
        self.assertIn("판정 없음", text)

    def test_the_gap_of_the_same_pair_on_every_grid(self):
        """Pairs that lie within one cell of the coarsest grid (0.125 um) on any of the three, each with its gap on 8, 12 and 14 cells; a pair that is no neighbour on a grid has none there."""
        def change(f):
            f["out/readings/s202_c12.json"]["pairs"] = [[0, 1, 6.02, 0.015], [2, 3, 6.1, 0.125], [4, 5, 6.2, 0.126]]
            f["out/readings/s202_c14.json"]["pairs"] = [[0, 1, 6.02, 0.011], [0, 2, 6.4, 0.4]]
        text = self.judged(change=change)[1]
        self.assertIn("  - s202: 0–1 0.020 · 0.015 · 0.011 / 2–3 – · 0.125 · –\n", text)
        self.assertIn("  - s101: 0–1 0.020 · 0.020 · 0.020\n", text)
        text = self.judged(look=True, without=RUNS[4:])[1]                                                    # two grids so far
        self.assertIn("  - s202: 0–1 0.020 · 0.020 · –\n", text)

    def test_the_grains_that_a_crushing_test_would_break(self):
        """Above, not at, 67 and 207 MPa."""
        self.assertEqual(jd.above([66.9, 67.0, 67.1, 207.0, 207.1, 400.0]), [4, 2])

    def test_the_porosity_is_that_of_the_height(self):
        """Half a per cent of the solid gone from the bed, and every frame agrees with every other: only the grains of the plan can tell."""
        def lighter(*a, whole=made_up_run, **k):
            rows, report, table = whole(*a, **k)
            for q in rows:
                q["porosity"] += 0.005 * (1 - q["porosity"])
            return rows, report, table
        with mock.patch.dict(globals(), made_up_run=lighter):
            self.refused(lambda f: None, "SOLID_MISSING", only=["s202_c12"])

    def test_the_lid_is_looked_at_as_in_stage_3(self):
        def rows(name, touch):
            def change(f):
                lines = f[f"out/curves/{name}.csv"].splitlines()
                body = [dict(zip(rn.CURVE, q.split(","))) for q in lines[1:]]
                touch(body)
                f[f"out/curves/{name}.csv"] = "\n".join([lines[0]] + [",".join(q[k] for k in rn.CURVE) for q in body]) + "\n"
            return change
        self.refused(rows("s202_c14", lambda b: [q.update(lid_v=b[0]["lid_v"]) for q in b if q["phase"] == "load"]), "OTHER_LID_PROGRAM", "30 MPa", only=["s202_c14"])
        self.refused(rows("s202_c8_slow", lambda b: [q.update(lid_v=str(2 * float(q["lid_v"]))) for q in b if q["phase"] == "load" and not q["lid_v"] == b[0]["lid_v"]]), "OTHER_LID_PROGRAM", "30 MPa", only=["s202_c8_slow"])      # as fast as the others
        self.refused(rows("s202_c14", lambda b: b.pop(200)), "FRAMES_MISSING", only=["s202_c14"])
        self.refused(rows("s202_c14", lambda b: [q.update(p_lid_gpa="0.29") for q in b[-450:]]), "NOT_STILL", only=["s202_c14"])

    def test_changed_files_are_refused(self):
        good = made_up_return(self.d)

        def again(how):
            with tarfile.open(good) as tf:
                f = {m.name: tf.extractfile(m).read() for m in tf}
            how(f)
            t = self.d / f"changed_{time.time_ns()}.tgz"
            with tarfile.open(t, "w:gz") as tf:
                for name, raw in f.items():
                    m = tarfile.TarInfo(name)
                    m.size = len(raw)
                    tf.addfile(m, io.BytesIO(raw))
            return t
        with filled():
            self.assertEqual(jd.Return(again(lambda f: None)).walk["ending"], "EIGHT")
            for how, words in ((lambda f: f.update({"out/readings/s202_c12.json": f["out/readings/s202_c12.json"].replace(b"0.9", b"0.8")}), "FILES_CHANGED"), (lambda f: f.update(more=b"x"), "FILES_CHANGED"), (lambda f: f.pop("MANIFEST.json"), "MISSING")):
                with self.assertRaises(jd.Refused) as c:
                    jd.Return(again(how))
                self.assertIn(words, str(c.exception))
        with self.assertRaises(jd.Refused) as c:                                                              # a return with values, judged by a tree whose values are other ones
            with filled(mu05=0.4):
                jd.Return(good)
        self.assertIn("ANOTHER_PLAN", str(c.exception))

    def test_command_line(self):
        with filled(), mock.patch("sys.stdout", io.StringIO()), mock.patch("sys.stderr", io.StringIO()) as wrong:
            self.assertEqual(jd.main([str(made_up_return(self.d)), "--save", str(self.d / "kept")]), 0)
            self.assertEqual(jd.main([str(made_up_return(self.d, shares=dict(s202_c8=0.930)))]), 0)                  # 12 cells: an answer too
            self.assertEqual(jd.main([str(made_up_return(self.d, shares=dict(s202_c8=0.85)))]), 1)
            self.assertEqual(jd.main([str(made_up_return(self.d, without=["s202_c12"]))]), 2)
            self.assertIn("--look", wrong.getvalue())
        j = json.loads((self.d / "kept/judge_stage4.json").read_text())
        self.assertEqual((j["ending"], j["grid"], j["packings"], j["yield_gpa"]), ("EIGHT", 8, 8, dict(mu05=0.392, mu00=0.451)))
        self.assertAlmostEqual(j["left"]["s202"]["share"]["on"]["8"], 0.0231, 3)
        self.assertEqual((len(j["readings"]), len(j["table"])), (14, 19))
        q = j["readings"]["s202_c14"]                                                                        # what has no line is kept too: the return itself does not go into the repository
        self.assertAlmostEqual(q["share"], 0.947, 3)
        self.assertEqual((len(q["force_by_size_mpa"]), q["pairs"][0], sorted(q["map"]), len(q["loads"]["am_um3"]), len(q["loads"]["se"])), (16, [0, 1, 6.02, 0.02], ["am", "filled"], 20, 20))
        self.assertAlmostEqual(q["am_volume_share"], 2 / 3, 9)
        self.assertIn("8 칸으로 됨", (self.d / "kept/judge_stage4.md").read_text())
        self.assertEqual((j["fit"]["status"], j["fit"]["ms"]), ("FITS", 353.4))


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def stand_in_press(run):
    """What press() does, without an engine: frames, states, receipt, reading, exit codes; can be cut and gone on with.  How it goes stands in answers.json."""
    came = []
    signal.signal(signal.SIGTERM, lambda n, _: came.append(n))
    p, rec, how = s3.plan(), s3.ledger(run), s3.read(s3.RUN / "answers.json")
    spec, name = rec["spec"], rec["engine_name"]
    with open(s3.RUN / "pressed.txt", "a") as fh:
        fh.write(f"{run} {os.environ.get('SLURM_JOB_ID')}\n")
    share, much = (values_of(*q)[run] for q in ((BASE, OFF), (SOLID, SOLID_OFF)))
    f = made_up_files(p, spec, name, share, s3.sha256(s3.RUN / "plan.json"), arch="x64", solid=much)
    rows = made_up_run(p, spec, share, solid=much)[0]
    before = s3.receipt_of(name) or dict(parts=[], go_on_from=None)
    done = json.loads((s3.BEDS / before["go_on_from"]).read_text())["done"] if before["go_on_from"] else 0
    n = 1 + len(before["parts"])
    part = f[f"out/beds/{name}.json"]["parts"][0]

    def save(i, what, status, code, schedule=None):
        g = s3.BEDS / f"{name}.part{n}.state_{what}.npz"
        g.write_text(json.dumps(dict(done=i)))
        old = [q if q["status"] != "RUNNING" else dict(q, status="NO_END_WRITTEN", used_to_step=20 * done) for q in before["parts"]]
        s3.write(s3.BEDS / f"{name}.json", dict(f[f"out/beds/{name}.json"], status=status, exit_code=code, go_on_from=g.name,
                                                parts=old + [dict(part, part=n, id=f"{name}.{n}", frames=f"{name}.part{n}.frames.jsonl", status=status, exit_code=code, go_on_from=g.name, first_step=20 * done + 1, last_step=20 * i, used_to_step=20 * i, schedule=schedule)]))
        return code
    if done < len(rows):
        with open(s3.BEDS / f"{name}.part{n}.frames.jsonl", "x") as fh:
            for i in range(done + 1, len(rows) + 1):
                time.sleep(how["seconds"] / len(rows))
                if came:
                    return save(i - 1, f"stopped_step_{20 * (i - 1)}", "ENDED_BY_SIGNAL: 15", 143)
                fh.write(json.dumps(rows[i - 1]) + "\n")
                fh.flush()
                if i % 20 == 0:
                    print(f"{rows[i - 1]['phase']} step {20 * i} height {rows[i - 1]['lid_height_um']:.3f} um lid {rows[i - 1]['p_lid_gpa']:.4f} floor 0.1 GPa unsolved 0 painted 0 0.050 s/step", flush=True)
                    save(i, f"step_{20 * i}", "RUNNING", None)
                if i == 30 and run in how["breaks"]:
                    print("SURFACE_POINTS_LOST: 9 of 9")
                    return save(i, "failed_step_600", "SURFACE_POINTS_LOST: 9 of 9", 5)
                if i == 25 and run in how["crowded"] and not rec["room"]:
                    print("COLOURS_NOT_ENOUGH: needed now AM 4, SE 9; there 3, 7")
                    return save(i, "stopped_step_500", "COLOURS_NOT_ENOUGH: needed now AM 4, SE 9; there 3, 7", 4)
        save(len(rows), "end_hold", "OK", 0, part["schedule"])
    if run in how["unread"]:
        print("LOADS_DO_NOT_AGREE: 290.00 MPa inside, 300.00 under the lid: -3.33 %, 1 % allowed")
        return s3.NOT_STILL
    (s3.OUT / "maps").mkdir(parents=True, exist_ok=True)
    (s3.OUT / "maps" / f"{name}.npz").write_bytes(f[f"out/maps/{name}.npz"])
    for k in (f"out/windows/{name}.txt", f"out/readings/{run}.json"):
        s3.write(s3.RUN / k, f[k])
    s3.write(s3.OUT / "clock" / f"{run}.{len(rec['attempts'])}.json", dict(memory_used_mib=None, steps=20 * (len(rows) - done), s_per_step=0.05, colours=[3, 7], list_fraction=0.2, layers=200))
    return 0


stand_in_press.__name__ = "press"


class Lanes(Temp):
    """The lanes of stage 3 with the functions of stage 4, several at a time in one folder; only press() is the stand-in and the door stands open."""

    def setUp(self):
        super().setUp()
        self.here = self.d / "run"
        self.prepare(self.here)

    def prepare(self, folder, **answers):
        (folder / "logs").mkdir(parents=True)
        (folder / "code").mkdir()
        (folder / "code/scripts").symlink_to(HERE)
        a = "sys.exit(suyoung_3d_stage4_run.main(HERE))"
        self.assertEqual(mk.LAUNCHER.count(a), 1)
        (folder / "s3_run.py").write_text(mk.LAUNCHER.replace(a, "import test_suyoung_3d_stage4 as t\nr = suyoung_3d_stage4_run\nr.MINE = tuple(t.stand_in_press if f is r.press else f for f in r.MINE)\nr.fit, r.LOOK_S = t.stand_in_fit, 0.05\nr.s3.door = lambda p, name: []\n" + a), encoding="utf-8")
        with filled():
            p = mk.plan()
        p.update(arch="cpu", disk_gb=0, pace=dict(beat_s=0.1, poll_s=0.2, lost_s=3.0), label=p["label"] + " / MADE_UP")
        for q in p["still"].values():                                                                         # shorter holds: the files stay small
            q["steps"] = 1000
        (folder / "plan.json").write_text(mk.plan_text(p), encoding="utf-8")
        self.answers(folder, **answers)
        (folder / "bin").mkdir()
        (folder / "bin/squeue").write_text("#" + chr(33) + "/bin/bash\n[ -f queue.txt ] || exit 1\ncat queue.txt\n")
        (folder / "bin/squeue").chmod(0o755)

    def answers(self, folder=None, **k):
        ((folder or self.here) / "answers.json").write_text(json.dumps(dict(dict(seconds=0.05, breaks=[], crowded=[], unread=[], fit=["fits"], fit_s=0.0), **k)))

    def start(self, words, job="1", folder=None):
        folder = folder or self.here
        q = subprocess.Popen([sys.executable, "-B", "s3_run.py", *words.split()], cwd=folder, env=dict(os.environ, SLURM_JOB_ID=str(job), PATH=f"{folder / 'bin'}:{os.environ['PATH']}"), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.addCleanup(self.end, q)
        return q

    def end(self, q):
        if q.poll() is None:
            os.killpg(q.pid, signal.SIGKILL)
        q.wait()
        q.stdout.close()

    def call(self, words, job="1", folder=None):
        q = self.start(words, job, folder)
        said = q.communicate(timeout=300)[0]
        return q.returncode, said

    def pressed(self):
        return [q.split()[0] for q in (self.here / "pressed.txt").read_text().splitlines()]

    def fitted(self, folder=None):
        """(attempt, job) of every trial before the plan that was begun."""
        f = (folder or self.here) / "fitted.txt"
        return [tuple(q.split()[:2]) for q in f.read_text().splitlines()] if f.is_file() else []

    def fit(self):
        return json.loads((self.here / "out/fit.json").read_text())

    def until(self, what, seconds=30.0):
        t0 = time.monotonic()
        while not what():
            self.assertLess(time.monotonic() - t0, seconds)
            time.sleep(0.02)

    def item(self, run):
        return json.loads((self.here / f"out/runs/{run}.json").read_text())

    def judged(self, look=False):
        (self.here / "jobs.txt").write_text("1 1 t -\n")
        code, said = self.call("pack back.tgz" + (" --partial" if look else ""))
        self.assertEqual(code, 0, said)
        with mock.patch.object(jd.mk, "plan", lambda tiny=None: json.loads((self.here / "plan.json").read_text())):
            r = jd.Return(self.here / "back.tgz", look=look)
            return r, jd.report(r)

    def test_one_lane_does_everything_once(self):
        self.assertEqual(self.call("over")[0], s3.LEFT)
        said = self.call("status")[1]
        for words in ("도는 것: 없음", "아직 없음", "다음: s202 · 8 칸 / s101 · 8 칸 / s202 · 12 칸 / s101 · 12 칸 / s202 · 8 칸 · x 로 반 칸 옮김", "= 카드 하나면 115 ", "읽은 런 0 개 / 14"):
            self.assertIn(words, said)
        self.assertIn("\n14 칸 시험: 아직 — 잡이 시작하면 맨 먼저 5 분쯤", "\n" + said)
        self.answers(crowded=["s202_c14"])
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        self.assertLess(said.index("fit: attempt 1"), said.index("s202_c8: attempt 1"))                        # the trial before everything else
        self.assertEqual(self.pressed(), [q for run in RUNS for q in [run] * (2 if run == "s202_c14" else 1)])
        self.assertEqual((self.item("s202_c14")["room"], [q["exit_code"] for q in self.item("s202_c14")["attempts"]]), (dict(colours=[4, 9]), [4, 0]))          # more room was no failure
        code, said = self.call("over")
        self.assertEqual((code, said.splitlines()[0]), (0, "8 칸으로 됨"))
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read)), ("EIGHT", 14))
        said = self.call("status")[1]
        for words in ("s202 · 14 칸   AM 몫 0.947 (뚜껑 0.85 · 바닥 0.75) · 고체 몫 0.7996", "지금까지의 뜻: 8 칸으로 됨", "→ 단계 ⑤ 는 8 칸", "+ 전의 선", "더 시작할 런이 없다 → collect", "읽은 런 14 개 / 14"):
            self.assertIn(words, said)
        self.assertEqual(len(list((self.here / "out/beds").glob("*.npz"))), 14)                                # of every run the state at the end of its hold
        self.assertTrue(said.startswith("14 칸 시험: ✅ 카드에 들어간다"), said)
        self.assertEqual(self.call("lane 1", job="2")[0], 0)                                                  # the next job of the line: nothing left
        self.assertEqual((len(self.pressed()), self.fitted()), (15, [("1", "1")]))

    def test_the_screen_after_the_first_four(self):
        """What is known so far, without an ending, and what comes next."""
        with guest(self.here):
            p = s3.plan()
            for spec in p["walk"]["runs"][:4]:
                run = spec["run"]
                for name, doc in made_up_files(p, spec, run, BASE[run], s3.sha256(s3.RUN / "plan.json"), arch="x64", solid=SOLID[run]).items():
                    if name.startswith("out/readings"):
                        s3.write(s3.RUN / name, doc)
                s3.note(dict(s3.ledger(run), spec=spec, status="DONE", attempts=[dict(seconds=3600.0, engine_name=run)]))
        code, said = self.call("status")
        self.assertEqual(code, 0, said)
        for words in ("읽은 런 4 개 / 14", "지금까지의 뜻: 아직 끝이 아니다", "s202: AM 몫 8 칸 0.953 · 12 칸 0.948 → 가장 큰 차 0.005 → 남은 오차는 적어도 8 칸 0.012 · 12 칸 0.008 (선 0.05)", "다음: s202 · 8 칸 · x 로 반 칸 옮김"):
            self.assertIn(words, said)
        for words in ("단계 ⑤", "더 시작할 런이 없다"):
            self.assertNotIn(words, said)
        self.assertEqual(self.call("over")[0], s3.LEFT)

    def test_two_lanes_and_cuts(self):
        """Cut again and again: no run twice, nothing left out, the numbers of a run in one go."""
        self.answers(seconds=0.6)                                                                            # fourteen runs on two lanes: more than one round of 2.6 s on any machine
        (self.here / "queue.txt").write_text("".join(f"{i}\n" for i in range(100, 200)))
        for i in range(30):
            ps = [self.start(f"lane {k}", job=100 + 2 * i + k) for k in (1, 2)]
            t0, codes = time.time(), []
            for q in ps:
                try:
                    q.communicate(timeout=max(0.1, 2.6 - (time.time() - t0)))
                except subprocess.TimeoutExpired:
                    q.terminate()
            for q in ps:
                q.communicate(timeout=60)
                codes.append(q.returncode)
            self.assertTrue(set(codes) <= {0, s3.CUT, -15}, codes)
            if self.call("over")[0] == 0:
                break
        self.assertGreater(i, 0)
        ends = [json.loads(f.read_text())["status"] for f in (self.here / "out/claims").glob("*/end.json")]
        self.assertEqual((ends.count("DONE"), ends.count("FITS")), (14, 1))
        self.assertIn("CUT", ends)
        r, _ = self.judged()
        whole = self.d / "whole"
        self.prepare(whole)
        self.assertEqual(self.call("lane 1", folder=whole)[0], 0)
        for run in RUNS:
            for name in (f"out/curves/{run}.csv", f"out/windows/{run}.txt"):
                self.assertEqual((self.here / name).read_text(), (whole / name).read_text(), name)
        self.assertEqual(r.walk["ending"], "EIGHT")

    def test_a_run_that_breaks_down_is_not_done_again(self):
        self.answers(breaks=["s202_c14"])
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        self.assertEqual(self.pressed().count("s202_c14"), 1)
        self.assertEqual((self.item("s202_c14")["status"], self.item("s202_c14")["failed"]), ("FAILED", 1))
        self.assertEqual(len(set(self.pressed())), 14)                                                        # the others go on
        said = self.call("status")[1]
        for words in ("지금까지의 뜻: 보류", "스스로 멈춘 런 (다시 하지 않는다): s202 · 14 칸 — SURFACE_POINTS_LOST"):
            self.assertIn(words, said)
        self.assertEqual(self.judged()[0].walk["ending"], "HOLD")

    def test_a_run_that_may_not_be_read(self):
        """Pressed to the end, but its loads do not agree: booked like one that broke down, once; the others go on; a repeat fewer is no matter, a base run fewer holds everything back."""
        self.answers(unread=["s202_c8_x"])
        self.assertEqual(self.call("lane 1")[0], 0)
        self.assertEqual((self.pressed().count("s202_c8_x"), self.item("s202_c8_x")["status"], self.item("s202_c8_x")["failed"], len(set(self.pressed()))), (1, "FAILED", 1, 14))
        said = self.call("status")[1]
        for words in ("지금까지의 뜻: 8 칸으로 됨", "흔들림 (되풀이 5 개 가운데 4 개)", "스스로 멈춘 런 (다시 하지 않는다): s202 · 8 칸 · x 로 반 칸 옮김 — LOADS_DO_NOT_AGREE: 290.00 MPa inside", "읽은 런 13 개 / 14"):
            self.assertIn(words, said)
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read)), ("EIGHT", 13))
        self.assertIn("LOADS_DO_NOT_AGREE", text)
        other = self.d / "other"
        self.prepare(other, unread=["s101_c12"])
        self.assertEqual(self.call("lane 1", folder=other)[0], 0)
        self.assertEqual(self.call("over", folder=other)[1].splitlines()[0], "보류")

    def test_the_finest_grid_does_not_fit(self):
        """The lane does not stop: the twelve runs on 8 and 12 cells are done, the two others are not begun; the screen says so at the top from the first minute; the answer is 'held back'; it can be
        collected and judged.  A folder that has this answer already is not asked again."""
        for how in ("rule", "memory", "dies"):
            with self.subTest(how):
                self.here = self.d / how
                self.prepare(self.here, fit=[how], seconds=0.02)
                (self.here / "queue.txt").write_text("1\n")
                q = self.start("lane 1")
                self.until(lambda: (self.here / "out/runs/s202_c8.json").exists())
                said = self.call("status")[1]
                self.assertTrue(said.startswith("⛔ 14 칸은 이 카드에 들어가지 않는다"), said)
                self.assertIn("정할 것 하나: 14 칸 대신 13 칸으로 돌릴까, 메모리가 더 큰 카드에서 14 칸을 돌릴까", said)
                self.assertNotIn("s101 · 14 칸", said.split("\n다음: ")[1].split("\n")[0])
                code = q.communicate(timeout=300)[0]
                self.assertEqual(q.returncode, 0, code)
                self.assertEqual((self.pressed(), self.fitted()), ([q for q in RUNS if not q.endswith("c14")], [("1", "1")]))
                self.assertEqual(sorted(f.name for f in (self.here / "out/runs").glob("*c14*")), [])
                code, said = self.call("over")
                self.assertEqual((code, said.splitlines()[0]), (0, "보류"))
                said = self.call("status")[1]
                for words in ("더 시작할 런이 없다 → collect", "카드에 들어가지 않아 멈춰 둔 런: s202 · 14 칸 / s101 · 14 칸", "읽은 런 12 개 / 14"):
                    self.assertIn(words, said)
                r, text = self.judged()
                self.assertEqual((r.walk["ending"], len(r.read), r.fit["status"]), ("HOLD", 12, "NO_ROOM"))
                self.assertEqual(self.call("lane 1", job="2")[0], 0)
                self.assertEqual((len(self.pressed()), len(self.fitted())), (12, 1))

    def test_a_trial_that_breaks(self):
        """Another reason than the card: done again, twice at most; then it is reported and the plan goes on with the two runs on 14 cells in their place."""
        self.answers(fit=["breaks", "fits"], seconds=0.02)
        self.assertEqual(self.call("lane 1")[0], 0)
        self.assertEqual((self.fitted(), self.fit()["status"], self.pressed()), ([("1", "1"), ("2", "1")], "FITS", RUNS))
        self.here = self.d / "again"
        self.prepare(self.here, fit=["breaks"], seconds=0.02)
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        self.assertEqual((self.fitted(), self.fit()["status"], self.pressed()), ([("1", "1"), ("2", "1"), ("3", "1")], "GIVEN_UP", RUNS))
        said = self.call("status")[1]
        self.assertTrue(said.startswith("⚠ 14 칸 시험을 세 번 해도 끝내지 못했다"), said)
        self.assertIn("unspecified launch failure", said.splitlines()[0])
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read)), ("EIGHT", 14))

    def test_a_job_that_is_cut_in_the_trial(self):
        """The signal comes in the middle: nothing of it stays; the next job does it again and then the plan."""
        self.answers(fit=["hangs", "fits"], seconds=0.02)
        (self.here / "queue.txt").write_text("1\n2\n")
        q = self.start("lane 1", job="1")
        self.until(lambda: self.fitted())
        self.assertIn("14 칸 시험: 도는 중", self.call("status")[1].splitlines()[0])
        q.terminate()
        said = q.communicate(timeout=60)[0]
        self.assertEqual((q.returncode, self.fit()["status"], (self.here / "out/fit/1").exists()), (s3.CUT, "CUT", False), said)
        self.assertFalse((self.here / "pressed.txt").exists())
        self.assertIn("14 칸 시험: 끊김 (1 번째", self.call("status")[1].splitlines()[0])
        self.assertEqual(self.call("over")[0], s3.LEFT)
        self.assertEqual(self.call("lane 1", job="2")[0], 0)
        self.assertEqual((self.fitted(), self.fit()["status"], self.pressed()), ([("1", "1"), ("2", "2")], "FITS", RUNS))

    def test_a_machine_that_is_lost_in_the_trial(self):
        """Every process of the job is gone and no word is left: the next job sees that it is no longer in the queue, does it again, and what lay there is taken for nothing."""
        self.answers(fit=["hangs", "fits"], seconds=0.02)
        (self.here / "queue.txt").write_text("1\n")
        q = self.start("lane 1", job="1")
        self.until(lambda: (self.here / "out/fit/1/beds/s202_c14.part1.state_step_400.npz").exists())
        os.killpg(q.pid, signal.SIGKILL)
        q.communicate()
        (self.here / "queue.txt").write_text("2\n")
        self.assertEqual(self.call("lane 1", job="2")[0], 0)
        self.assertEqual((self.fitted(), self.fit()["status"], self.pressed()), ([("1", "1"), ("2", "2")], "FITS", RUNS))
        self.assertEqual((self.item("s202_c14")["attempts"][0]["exit_code"], len(json.loads((self.here / "out/beds/s202_c14.json").read_text())["parts"])), (0, 1))          # from the beginning, in one part
        self.assertFalse((self.here / "out/fit").exists())
        self.assertEqual(self.judged()[0].walk["ending"], "EIGHT")

    def test_two_lanes_and_one_trial(self):
        """The first lane makes the trial, once; the other one goes on with the plan in the meantime and begins no run on 14 cells before it is over."""
        self.answers(fit_s=6.0, seconds=0.02)
        f = self.here / "plan.json"
        p = json.loads(f.read_text())
        p["walk"]["runs"] = [q for q in p["walk"]["runs"] if q["run"] in ("s202_c8", "s202_c14", "s101_c14")]
        f.write_text(mk.plan_text(p), encoding="utf-8")
        (self.here / "queue.txt").write_text("1\n2\n")
        one = self.start("lane 1", job="1")
        self.until(lambda: self.fitted())
        two = self.start("lane 2", job="2")
        self.until(lambda: "14 칸 시험이 끝나기를 기다린다" in self.call("status", job="3")[1])
        self.assertEqual(self.pressed(), ["s202_c8"])
        self.assertIsNone(one.poll())
        for q in (one, two):
            q.communicate(timeout=60)
            self.assertEqual(q.returncode, 0)
        self.assertEqual((self.fitted(), self.pressed()[0], sorted(self.pressed()[1:])), ([("1", "1")], "s202_c8", ["s101_c14", "s202_c14"]))

    def test_the_word_of_the_author(self):
        for said, code, words in (("0.392", 0, "✅ 항복 0.392 GPa (마찰 0.5) · 0.451 GPa (마찰 0)"), ("", 1, "적은 것이 없다"), ("0.39", 1, "이 블록의 값과 다르다"), ("3", 1, "다르다"), ("go", 1, "다르다")):
            got = self.call(f"word {said}")
            self.assertEqual(got[0], code, got)
            self.assertIn(words, got[1])
        f = self.here / "plan.json"
        f.write_text(f.read_text().replace('"mu05": 0.392', '"mu05": null'))
        self.assertIn("항복이 비어 있다", self.call("word 0.392")[1])

    def test_the_maps_go_home(self):
        """What is packed: the texts as in stage 3 and one map for every run that was read, with their sums; no state, no frames; a refusal is passed on."""
        self.assertEqual(self.call("lane 1")[0], 0)
        (self.here / "jobs.txt").write_text("1 1 t -\n")
        (self.here / "out/maps/half.npz.77.tmp").write_bytes(b"x")                                            # one that is being written
        code, said = self.call("pack back.tgz")
        self.assertEqual(code, 0, said)
        self.assertRegex(said, r"^PACKED back\.tgz · 파일 \d+ 개 · [\d.]+ MB · sha256 [0-9a-f]{64} · 끝: 8 칸으로 됨\n$")
        self.assertIn(hashlib.sha256((self.here / "back.tgz").read_bytes()).hexdigest(), said)
        with tarfile.open(self.here / "back.tgz") as tf:
            files = {m.name: tf.extractfile(m).read() for m in tf}
        self.assertEqual(sorted(q for q in files if not q.endswith((".json", ".csv", ".log", ".out", ".txt", "SHA256SUMS"))), sorted(f"out/maps/{run}.npz" for run in RUNS))
        self.assertEqual(files["out/maps/s202_c8.npz"], (self.here / "out/maps/s202_c8.npz").read_bytes())
        self.assertEqual({q.split("  ")[1]: q.split("  ")[0] for q in files["SHA256SUMS"].decode().splitlines()}, {k: hashlib.sha256(v).hexdigest() for k, v in files.items() if k != "SHA256SUMS"})
        self.assertEqual(sorted(q.name for q in self.here.glob("back.tgz*")), ["back.tgz"])
        whole = self.d / "part"
        self.prepare(whole)
        code, said = self.call("pack back.tgz", folder=whole)
        self.assertEqual((code, list(whole.glob("back.tgz*"))), (1, []))
        self.assertIn("NOT_FINISHED", said)

    def test_another_plan_in_the_same_folder(self):
        s3.write(self.here / "out/plan.sha256", "0" * 64 + "\n")
        for words in ("over", "lane 1", "status", "pack x.tgz"):
            code, said = self.call(words)
            self.assertNotEqual(code, 0, words)
            self.assertIn("다른 계획으로 낸 결과가 있다", said)


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Blocks(Temp):
    def test_finished_block_is_what_the_generator_makes(self):
        with mock.patch("sys.stdout", io.StringIO()) as said:
            self.assertEqual(mk.main(["--check"]), 0, said.getvalue())

    def test_rules_of_a_block(self):
        text = text_of(mk.BLOCK)
        self.assertTrue(text.startswith("set +H\nS4_REPO='<계정>/<저장소>'\n"))
        self.assertEqual([c for c in (chr(33), "\t", "\r") if c in text], [])
        self.assertEqual(text.count("<계정>/<저장소>"), 1)
        names = re.findall(r"(?m)^\s*cat\b.*<<(\S+)$", text)
        self.assertEqual((len(names), [q for q in names if not re.fullmatch(r"'\w+'", q)]), (5, []))
        self.assertEqual(mk.lint_block(), [])
        last = text.rstrip("\n").splitlines()[-1]
        self.assertIn("md5sum -c", last)
        self.assertRegex(last, r's4_tool\.sh" check;')
        self.assertNotIn("start", last)                                                                      # a block never submits
        self.assertLess(len(text.encode()), 40_000)
        for q in (mk3.JOBNAME, g2.mk.JOBNAME):
            self.assertFalse(q.startswith(mk.JOBNAME) or mk.JOBNAME.startswith(q))
        self.assertNotIn(mk.RUN_FOLDER, (mk3.FOLDER / mk3.BLOCK).read_text(encoding="utf-8"))
        with filled():                                                                                       # and once the values are in
            self.assertEqual(mk.lint_block(), [])
            self.assertIn('"yield_gpa": {"mu05": 0.392, "mu00": 0.451}', mk.block())

    def test_the_code_is_that_of_the_commit(self):
        """The engine by the fingerprints of block 2c; the runners as they stand in this tree; and all of it in the commit that the block names."""
        self.assertEqual(mk.check_code(), [])
        self.assertEqual({k: v for k, v in mk.code_files().items() if k not in (mk.RUNNER, mk.RUNNER_3)}, {k: g2.mk.CODE_NOW[k] for k in mk3.CODE})
        self.assertIn(mk.plan()["code"]["commit"], text_of(mk.BLOCK))
        if shutil.which("git") and subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True).returncode == 0:
            self.assertRegex(mk.fill_in()["commit"], r"^[0-9a-f]{40}$")
            self.assertTrue(mk.check_code(mk3.COMMIT), "a commit without the runners must not pass")
        a = mk.code_tgz()
        self.assertEqual(a, mk.code_tgz())
        with tarfile.open(fileobj=io.BytesIO(a), mode="r:gz") as tf:
            self.assertEqual({m.name: hashlib.sha256(tf.extractfile(m).read()).hexdigest() for m in tf}, mk.code_files())

    def test_what_is_borrowed_from_stage_3_is_still_there(self):
        """The functions of the runner of stage 3 that are replaced exist there; those that call them look them up at the moment of the call."""
        for f in rn.MINE:
            self.assertTrue(callable(AS_IT_WAS[f.__name__]), f.__name__)
        text = Path(s3.__file__).read_text(encoding="utf-8")
        self.assertEqual(text.count('"s3_run.py", "press", run]'), 1)                                         # the name of the file that the block writes
        self.assertEqual(text.count('"s3_run.py", "probe", arch]'), 1)
        self.assertEqual(set(mk.files()), {"s4_tool.sh", "s4_job.sh", "s3_run.py", "plan.json"})
        self.assertEqual([text.count(q) for q in ("got = pick(p, name, crashed)", "d = take(spec[\"run\"], k, lane)", "if attempt(p, spec, k, d, came, child) == \"CRASHED\":")], [1, 1, 1])      # where the trial before the plan comes in
        with guest(self.d):
            self.assertIs(s3.walk, rn.walk)
            self.assertEqual(s3.OUT, self.d.resolve() / "out")
        self.assertIs(s3.walk, AS_IT_WAS["walk"])

    def test_documents_name_the_block_and_the_lines_to_type(self):
        guide = text_of("run.md")
        self.assertIn(f"`{mk.BLOCK}` md5 `{hashlib.md5((mk.FOLDER / mk.BLOCK).read_bytes()).hexdigest()}`", guide)
        self.assertIn(f"`plan.json` sha256 `{hashlib.sha256(mk.files()['plan.json'].encode()).hexdigest()}`", guide)
        self.assertIn(f"커밋 `{mk.fill_in()['commit']}`", guide)
        self.assertIn(f"하루짜리 잡 { {5: '다섯', 6: '여섯', 7: '일곱'}[mk.LINKS[1]] }이 이어 걸린다", guide)
        for words in (f"bash ~/{mk.RUN_FOLDER}/s4_tool.sh start <항복>\n", f"watch -n 60 bash ~/{mk.RUN_FOLDER}/s4_tool.sh status\n", f"bash ~/{mk.RUN_FOLDER}/s4_tool.sh collect\n", "DEVELOPMENT_DATA_ONLY", "physics_result: false"):
            self.assertIn(words, guide)
        p = mk.plan()
        rec = dict(memory_most_mib=21094, memory_free_mib=3041, memory_total_mib=24576, ms=353.4, hours=24.83, why="made up", attempts=[{}] * 3)
        for how, until in (("FITS", " 카드에"), ("NO_ROOM", " (맨 앞 시험"), ("GIVEN_UP", " (made up"), ("CUT", " ("), ("RUNNING", " — ")):          # everything that the top of the screen can say is explained, by its first words
            words = rn.fit_words(p, dict(rec, status=how), 3, how)
            self.assertIn(f"`{words[:words.index(until)]}`", guide, how)


class Cluster(t3.Cluster):
    """The stand-in cluster of stage 3 with the commit and the folder of this block."""

    def __init__(self, folder, python, **env):
        with mock.patch.object(t3, "mk", types.SimpleNamespace(COMMIT=mk.fill_in()["commit"], RUN_FOLDER=mk.RUN_FOLDER)):
            super().__init__(folder, python, **env)

    def tool(self, words, **env):
        return self.sh(f"bash ~/{mk.RUN_FOLDER}/s4_tool.sh {words}", **env)


def with_repository(text):
    """What the session does before it hands the block over."""
    assert text.count("S4_REPO='<계정>/<저장소>'") == 1
    return text.replace("S4_REPO='<계정>/<저장소>'", "S4_REPO='someone/somewhere'")


class Paste(Temp):
    def ready(self, name="home", **env):
        """The block with its values, pasted into an empty home."""
        c = Cluster(self.d / name, g2.SHIM, **env)
        with filled():
            r = c.paste(with_repository(mk.block()))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        return c

    def sent(self, c):
        return [(q.split()[-1], (re.search(r"--dependency=afterany:(\d+)", q) or [None, None])[1]) for q in c.calls("sbatch")]

    def test_as_it_stands_in_the_repository(self):
        """With the blanks of today: everything is written and looked at, the yield is asked for, nothing can be started."""
        if mk.fill_in()["mu05"] is not None:
            self.skipTest("the values are in")
        c = Cluster(self.d / "home", g2.SHIM)
        r = c.paste(with_repository(text_of(mk.BLOCK)))
        self.assertIn("⛔ 항복이 비어 있음", r.stdout)
        self.assertEqual(r.stdout.count("⛔"), 2, r.stdout)                                                   # that line and the sum
        self.assertIn("⛔ 점검 1 개 실패 — 내지 않음", r.stdout)
        for words in ("", "0.4", "null"):
            self.assertNotEqual(c.tool(f"start {words}").returncode, 0)
        self.assertEqual(c.calls("sbatch"), [])

    def test_paste_writes_checks_and_submits_nothing(self):
        c = self.ready()
        run = c.home / mk.RUN_FOLDER
        with filled():
            for name, text in mk.files().items():
                self.assertEqual((run / name).read_text(encoding="utf-8"), text, name)
            self.assertEqual(json.loads((run / "plan.json").read_text()), json.loads(json.dumps(mk.plan())))
        for name, want in mk.code_files().items():
            self.assertEqual(hashlib.sha256((run / "code" / name).read_bytes()).hexdigest(), want)
        self.assertEqual((len(c.calls("curl")), c.calls("sbatch") + c.calls("scancel")), (6, []))
        said = c.tool("check").stdout
        self.assertIn(f"1저자의 GO 뒤에 내는 줄 (카드 하나 · 둘이면 끝에 2): bash ~/{mk.RUN_FOLDER}/s4_tool.sh start <항복>\n", said)
        for name in (str(c.home), "acct1234"):
            self.assertNotIn(name, said)
        self.assertIn("다음: s202 · 8 칸 / s101 · 8 칸", c.tool("status").stdout)

    def test_nothing_starts_without_the_word(self):
        c = self.ready()
        for words in ("start", "start 2", "start 0.39", "start 0.451", "start go"):
            r = c.tool(words)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("⛔ start 뒤에 단계 ③ 에서 정한 항복", r.stdout, words)
        self.assertEqual(c.calls("sbatch"), [])
        r = c.tool("start 0.392 7")
        self.assertEqual((r.returncode, c.calls("sbatch")), (2, []))
        r = c.tool("start 0.392")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(self.sent(c), [("1", None)] + [("1", str(990001 + i)) for i in range(mk.LINKS[1] - 1)])                  # one card: jobs that follow each other
        self.assertIn("이미 큐에 있음", c.tool("start 0.392").stdout)
        self.assertEqual(len(c.calls("sbatch")), mk.LINKS[1])
        job = (c.d / "spool_990001.sh").read_text()
        for line in ("#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --mem=48G", "#SBATCH --time=24:00:00", "#SBATCH --signal=B:TERM@600"):
            self.assertIn(line + "\n", job)
        self.assertNotIn("deadline", job)

    def test_two_cards_or_three(self):
        c = self.ready()
        c.tool("start 0.392 2")
        n = mk.LINKS[2]
        self.assertEqual(self.sent(c), [("1", None)] + [("1", str(990001 + i)) for i in range(n - 1)] + [("2", None)] + [("2", str(990001 + n + i)) for i in range(n - 1)])
        self.assertEqual({q["name"] for q in c.jobs().values()}, {"am4_1", "am4_2"})
        c.tool("start 0.392 3")                                                                              # a card more later: only its line is added
        self.assertEqual([q for q, _ in self.sent(c)[2 * n:]], ["3"] * mk.LINKS[3])
        c = self.ready("later")
        c.tool("start 0.392")
        c.tool("start 0.392 2")
        self.assertEqual([q for q, _ in self.sent(c)], ["1"] * mk.LINKS[1] + ["2"] * n)

    def test_the_date_on_paper_stops_nothing(self):
        """The allocation is extended every time (first author, 2026-12-24): its end on paper is told when the jobs may run past it; no job is refused or left out for it, not even after it."""
        end = 1798815600                                                                                     # 2027-01-02 00:00 KST
        whole = mk.HOURS * mk.LINKS[1]
        for hours, told in ((whole + 1, False), (whole - 1, True), (1, True), (-500, True)):
            d = Cluster(self.d / f"h{hours}", g2.SHIM, FAKE_NOW=str(end - 3600 * hours))
            with filled():
                r = d.paste(with_repository(mk.block()))
            self.assertIn("✅ 점검 모두 통과", r.stdout, hours)
            self.assertEqual("서류에 적힌 배정 끝 (2027-01-02) 을 넘는다" in r.stdout, told, hours)
            self.assertEqual(d.tool("start 0.392").returncode, 0)
            self.assertEqual(len(d.jobs()), mk.LINKS[1], hours)
        self.assertNotIn("deadline", text_of(mk.BLOCK).lower())

    def test_what_keeps_a_job_back(self):
        c = self.ready()
        for words, env in {"판 다름": dict(FAKE_VERSIONS="3.11.9 1.26.4 1.7.3"), "squeue 실패": dict(FAKE_SQUEUE_FAILS="1"), "디스크 여유": dict(FAKE_FREE_KB=str((mk.DISK_GB - 1) * 1048576))}.items():
            r = c.tool("start 0.392", **env)
            self.assertIn(words, r.stdout)
            self.assertNotEqual(r.returncode, 0)
        self.assertEqual(c.jobs(), {})

    def test_damaged_paste_does_nothing(self):
        with filled():
            text = with_repository(mk.block())
        for damaged in (text.replace('"left_over": 0.05', '"left_over": 0.06', 1), text.replace("--dependency=afterany", "--dependency=afterok", 1), text.replace('"mu05": 0.392', '"mu05": 0.393', 1)):
            self.assertNotEqual(damaged, text)
            c = Cluster(self.d / f"h{hashlib.md5(damaged.encode()).hexdigest()}", g2.SHIM)
            r = c.paste(damaged)
            self.assertIn("붙여넣기가 깨짐", r.stdout)
            self.assertEqual((c.calls("squeue"), c.calls("curl"), c.calls("sbatch")), ([], [], []))

    def test_code_from_the_tar_file(self):
        c = Cluster(self.d / "home", g2.SHIM)
        with filled():
            r = c.paste(mk.block())                                                                          # the name of the repository was not filled in
        self.assertIn("코드가 없음", r.stdout)
        (c.home / mk.CODE_TGZ).write_bytes(mk.code_tgz())
        self.assertIn("✅ 점검 모두 통과", c.tool("check").stdout)
        self.assertEqual(c.calls("curl"), [])

    def test_stop_and_collect(self):
        c = self.ready(FAKE_SQUEUE_MORE=g2.OTHERS)
        c.tool("start 0.392")
        c.tool("stop")
        self.assertEqual({q["state"] for q in c.jobs().values()}, {"CANCELLED"})
        with tarfile.open(made_up_return(self.d)) as tf:
            for m in tf:
                if m.name.startswith("out/"):
                    g = c.home / mk.RUN_FOLDER / m.name
                    g.parent.mkdir(parents=True, exist_ok=True)
                    g.write_bytes(tf.extractfile(m).read())
        r = c.tool("start 0.392")
        self.assertIn("낼 것이 없음 — 끝: 8 칸으로 됨", r.stdout)
        r = c.tool("collect")
        self.assertIn(f"✅ 가져올 묶음 하나: ~/{mk.RUN_FOLDER}/stage4_return.tgz", r.stdout, r.stdout + r.stderr)
        with filled():
            self.assertEqual(jd.Return(c.home / mk.RUN_FOLDER / "stage4_return.tgz").walk["ending"], "EIGHT")


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

@unittest.skipIf(SELFTEST, "takes 5 GB of memory and a minute")
class Counted(unittest.TestCase):
    def test_the_six_registered_beds(self):
        for c in (8, 12, 14):
            for k, q in mk.PACKS.items():
                got = mk.counted(mk.BOX, q["seed"], c)
                self.assertEqual(got, {a: mk.bed_numbers(c)[a] for a in got}, (k, c))


CACHE = str(Path(tempfile.gettempdir()) / "stage4_test_cache")
OF_A_STEP = ("nodes_one", "nodes_two", "nodes_three_or_more", "weak_normals", "pairs_without_surface_points", "list_use")          # counts of the last step alone; they are not in a state


@unittest.skipUnless(HERE_TAICHI, "Taichi not installed")
class Beds(Temp):
    """Tiny beds with AM in the real engine, through press() as a lane calls it (one processor thread: numbers repeat bit for bit)."""

    def setUp(self):
        super().setUp()
        self.p = mk.plan("wide")
        self.spec = next(q for q in self.p["walk"]["runs"] if q["run"] == "s202_c12")

    def folder(self, name, **beds):
        run = self.d / name
        (run / "out/runs").mkdir(parents=True)
        (run / "code").mkdir()
        (run / "code/scripts").symlink_to(HERE)
        (run / "s3_run.py").write_text(mk.LAUNCHER)
        p = json.loads(json.dumps(self.p))
        for q in p["beds"].values():
            q.update(beds)
        (run / "plan.json").write_text(json.dumps(p))
        return run

    def press(self, run, spec, room=None, cut_after=None):
        """One call of press(), as attempt() of the lanes makes it.  Returns what it said and its exit code."""
        with guest(run):
            rec = s3.ledger(spec["run"])
            s3.note(dict(rec, spec=spec, status="RUNNING", attempts=rec["attempts"] + [{}], room={**rec["room"], **(room or {})}))
        env = dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=CACHE)
        q = subprocess.Popen([sys.executable, "-B", "s3_run.py", "press", spec["run"]], cwd=run, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if cut_after is not None:
            t0 = time.time()
            while q.poll() is None and sum(f.read_bytes().count(b"\n") for f in (run / "out/beds").glob("*.jsonl")) < cut_after:
                self.assertLess(time.time() - t0, 600)
                time.sleep(0.02)
            q.terminate()
        said = q.communicate(timeout=1800)[0]
        return said, q.returncode

    def frames(self, run, name="s202_c12"):
        with guest(run):
            return s3.frames_of(name)

    def test_cut_and_gone_on_with_fewer_layers_and_more_colours(self):
        """In one go with room for everything; and with too few colours, too short lists, a cut while pressing and one in the hold, every time on a grid that ends above the lid.
        Every number of every frame is the same."""
        one, two = self.folder("one", colours=[4, 5], list_fraction=2.0), self.folder("two")
        said, code = self.press(one, self.spec)
        self.assertEqual(code, 0, said[-2000:])
        whole = self.frames(one)
        self.assertEqual(json.loads((one / "out/beds/s202_c12.json").read_text())["grid"][2], 24)
        n, codes, cuts = sum(q["phase"] == "load" for q in whole), [], [n for n in (len(whole) // 3, len(whole) // 3 * 2)]
        for _ in range(12):
            with guest(two):
                rec = s3.ledger("s202_c12")
            done = len(self.frames(two)) if (two / "out/beds/s202_c12.json").exists() else 0
            said, code = self.press(two, self.spec, cut_after=next((c for c in cuts if c > done + 5), None))
            codes.append(code)
            if code == 4:
                with guest(two):
                    rec = s3.ledger("s202_c12")
                    self.assertTrue(rn.more_room(said, rec), said[-500:])
                    s3.note(rec)
            elif code == 0:
                break
        self.assertEqual(code, 0, (codes, said[-2000:]))
        self.assertGreaterEqual((codes.count(4), codes.count(143)), (2, 1), codes)
        receipt = json.loads((two / "out/beds/s202_c12.json").read_text())
        self.assertLess(receipt["grid"][2], 24)                                                              # the last part had fewer layers
        self.assertGreater(len(receipt["parts"]), 2)
        self.assertEqual({q["settings"]["transfer"] for q in receipt["parts"]}, {"double"})
        again, ends = self.frames(two), {q["used_to_step"] for q in receipt["parts"][:-1]}
        self.assertEqual(len(again), len(whole))
        for a, b in zip(again, whole):
            skip = {"list_use"} | (set(OF_A_STEP) if a["steps"] in ends else set())
            self.assertEqual({k: v for k, v in a.items() if k not in skip}, {k: v for k, v in b.items() if k not in skip})
        a, b = (json.loads((q / "out/readings/s202_c12.json").read_text()) for q in (one, two))
        same = lambda q: {k: v for k, v in q.items() if k not in ("read", "state", "plan_sha256")}
        self.assertEqual(same(a), same(b))
        # what the reading says: the engine's own numbers in the mean; the strain of the points gives the same share by another formula
        rows = [q for q in whole if q["steps"] > whole[-1]["steps"] - 200]
        self.assertAlmostEqual(a["window"]["share"], np.mean([q["am_share_inside"] for q in rows]), 12)
        self.assertAlmostEqual(a["at_end"]["share"], whole[-1]["am_share_inside"], delta=1e-4)                # float32 there, float64 here; the runner refuses from 1e-3
        self.assertAlmostEqual(a["at_end"]["p_inside_gpa"] / whole[-1]["p_inside_gpa"], 1.0, delta=1e-4)
        self.assertAlmostEqual(sum(a["loads"]["grains_band"]), sum(a["loads"]["am"][5:15]), 9)
        self.assertGreater(a["window"]["share"], 0.3)
        self.assertEqual(len((one / "out/windows/s202_c12.txt").read_text().splitlines()), 10)
        # what is kept beside it (the same bytes after the cuts: 'map' above has their fingerprint): the volumes add up to the engine's own solid fraction, the pairs are those of all surface points
        t, box = a["loads"], self.p["box"]
        solid = (sum(t["am_um3"]) + sum(t["se_um3"]) + sum(t["behind_um3"].values())) / (box["lx_um"] * box["ly_um"] * t["height_um"])
        self.assertAlmostEqual(solid, whole[-1]["solid_fraction"], delta=1e-6)
        self.assertAlmostEqual(sum(t["grains_whole"]), sum(t["am"]) + t["behind"]["am"], 9)
        with np.load(one / "out/maps/s202_c12.npz") as q:
            self.assertEqual((q["grain"].shape[:2], int(q["is_am"].sum()), len(q["is_am"])), ((10, 10), 4, 9))
            self.assertEqual(set(np.unique(q["grain"])) - {0}, set(range(1, 10)))                               # every grain is on it
            self.assertAlmostEqual(np.count_nonzero(q["grain"]) * 0.25 ** 3 / (box["lx_um"] * box["ly_um"] * t["height_um"]), solid, delta=0.12)
        import suyoung_3d_engine_v2 as eng
        with guest(one):
            bed = rn.make_bed(eng, self.p, self.spec)
        with np.load(next((one / "out/beds").glob("*state_end_hold.npz"))) as st:
            mx = (st["mx"] - [0, 0, bed.z_floor]) * bed.lx_um
        self.assertGreater(len(a["pairs"]), 0)
        for i, j, middles, gap in a["pairs"]:
            p, q = mx[bed.mbody == i], mx[bed.mbody == j]
            away = p[:, None] - q[None]
            away[..., :2] -= np.round(away[..., :2] / 2.5) * 2.5
            self.assertAlmostEqual(gap, float(np.sqrt((away ** 2).sum(-1)).min()), 5)
            self.assertLess(middles, 1.2 * 1.2)

    def test_a_painted_bed_on_a_lower_grid(self):
        """More grains than colours, painted again and again on the way.  Once in one go on the whole grid; once stopped on the way and gone on with more colours on the layers below the
        lid.  Every number of every frame is the same."""
        code = """
import sys, json
sys.path.insert(0, %r)
import numpy as np, suyoung_3d_engine_v2 as eng, suyoung_3d_stage4_run as rn
eng.start('cpu', threads=1)
bed = eng.bed_from_packing(cells_per_d_se=4, seed=3, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4, mu_se_se=0.5)
def go(b, name, colours, frames, resume=None):
    return eng.run_bed(b, %r, name=name, target_gpa=0.30, platen_mach=0.03, slow_at=0.10, slow_factor=0.5, stop_after='hold', hold_steps=10, damp_hold=0.05, max_frames=frames, resume=resume,
                       engine_options=dict(touch_rule='local_gap', wall_touch_rule='local_gap', transfer='double', n_colours=colours, list_fraction=1.2))
one = go(bed, 'one', (4, 20), 110)
a = go(bed, 'two', (4, 20), 70)
state = %r + '/' + a['go_on_from']
with np.load(state) as st:
    x, mx, top = st['x'], st['mx'], float(st['host'][0])
layers = int(max(top, x[:, 2].max(), mx[:, 2].max()) * bed.nx) + 8
low = rn.lowered(eng, bed, x, mx, layers)
b = go(low, 'two', (4, 22), 40, resume=state)
rows = [json.loads(q) for q in open(%r + '/one.part1.frames.jsonl')]
again = eng.read_frames(%r + '/two.json')
print(json.dumps(dict(status=[one['status'], a['status'], b['status']], layers=[bed.nz, layers, low.nz], names=low.fingerprint() == bed.fingerprint(), grains=len(bed.body_material), painted=[rows[69]['recolourings'], rows[-1]['recolourings']], n=[len(rows), len(again)],
                      height=rows[-1]['lid_height_um'], most=max(q['p_lid_gpa'] for q in rows), different=sorted({k for p, q in zip(rows, again) for k in p if p[k] != q[k] and not (k == 'list_use' or q['steps'] == rows[69]['steps'])}))))
""" % (str(HERE), str(self.d / "out"), str(self.d / "out"), str(self.d / "out"), str(self.d / "out"))
        r = subprocess.run([sys.executable, "-B", "-c", code], env=dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=CACHE), capture_output=True, text=True, timeout=1800)
        self.assertEqual(r.returncode, 0, r.stdout[-1000:] + r.stderr[-2000:])
        q = json.loads(r.stdout.splitlines()[-1])
        self.assertEqual((q["status"], q["n"], q["different"], q["names"]), (["MAX_FRAMES"] * 3, [110, 110], [], True), q)
        self.assertLess(q["layers"][2], q["layers"][0] - 4)
        self.assertEqual(q["layers"][1], q["layers"][2])
        self.assertGreater(q["grains"], 26)                                                                  # more grains than colours: painting is at work
        self.assertGreater(q["painted"][1], q["painted"][0] + 1)                                              # and it was done again on the lower grid
        self.assertGreater(q["most"], 0.01)

    def test_the_bed_half_a_cell_further(self):
        """Exactly half a cell in x, in y or in both, every point and surface point; up and down and the packing as they are.  A whole cell further nothing changes but the rounding."""
        code = """
import sys, json
sys.path.insert(0, %r)
import numpy as np, suyoung_3d_engine_v2 as eng, suyoung_3d_stage4_run as rn, make_suyoung_3d_stage4_block as mk
eng.start('cpu', threads=1)
bed = eng.bed_from_packing(cells_per_d_se=4, seed=5, mu_se_se=0.5, **mk.TINY_BOX)
out = dict(nx=bed.nx, name=bed.fingerprint(materials=False))
def run(b):
    sim = eng.Engine(b, contact_rule='simultaneous', touch_rule='local_gap', wall_touch_rule='local_gap', n_colours=(4, 5), list_fraction=2.0, transfer='double')
    rows = []
    for _ in range(45):
        sim.run(20, -0.11)
        rows.append((sim.frame()['p_lid_gpa'], sim.readings()['solid_fraction']))
    return np.array(rows)
base = run(bed)
for name, cells in (('x', (0.5, 0.0)), ('y', (0.0, 0.5)), ('xy', (0.5, 0.5)), ('whole', (1.0, 1.0))):
    b = rn.shifted(bed, cells)
    d = [(np.asarray(q, float) - np.asarray(p, float)) * bed.nx for q, p in ((b.x, bed.x), (b.mx, bed.mx))]
    out[name] = dict(name=b.fingerprint(materials=False), info=b.info.get('shifted_cells'), pack=b.info['pack_sha256'] == bed.info['pack_sha256'], up=max(float(np.abs(q[:, 2]).max()) for q in d),
                     side=max(float(np.abs((q[:, :2] - cells + 5) %% 10 - 5).max()) for q in d), inside=bool(all((q[:, :2] >= 0).all() and (q[:, 0] < 1).all() and (q[:, 1] < bed.area).all() for q in (b.x, b.mx))), pressure=float(np.abs(run(b)[:, 0] - base[:, 0]).max()))
out['most'] = float(base[:, 0].max())
print(json.dumps(out))
""" % str(HERE)
        r = subprocess.run([sys.executable, "-B", "-c", code], env=dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=CACHE), capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        q = json.loads(r.stdout.splitlines()[-1])
        self.assertGreater(q["most"], 0.05)                                                                  # the lid has met the grains
        for name, cells in (("x", [0.5, 0.0]), ("y", [0.0, 0.5]), ("xy", [0.5, 0.5]), ("whole", [1.0, 1.0])):
            self.assertEqual((q[name]["info"], q[name]["pack"], q[name]["inside"], q[name]["up"]), (cells, True, True, 0.0))
            self.assertLess(q[name]["side"], 1e-9)
        self.assertEqual(len({q["name"], *(q[name]["name"] for name in ("x", "y", "xy", "whole"))}), 5)
        self.assertLess(q["whole"]["pressure"], 1e-4 * q["most"])
        for name in ("x", "y", "xy"):
            self.assertGreater(q[name]["pressure"], 20 * q["whole"]["pressure"])

    def test_surface_points_of_another_processor(self):
        """The last digit of a sine differs between processors: the points of the first start are kept, whoever comes next takes them, and the bed keeps its name.  Another bed is refused."""
        import suyoung_3d_engine_v2 as eng
        bed = eng.bed_from_packing(cells_per_d_se=4, seed=5, **mk.TINY_BOX)
        with guest(self.d / "run"):
            first = rn.kept_marks(bed, "a", s3.OUT)
            other = rn.dataclasses.replace(bed, mx=bed.mx * (1.0 + 2.3e-16 * np.random.default_rng(1).integers(-1, 2, bed.mx.shape)))
            self.assertNotEqual(other.fingerprint(), bed.fingerprint())
            self.assertEqual(rn.kept_marks(other, "a", s3.OUT).fingerprint(), first.fingerprint())
            self.assertEqual(first.fingerprint(), bed.fingerprint())
            with self.assertRaises(SystemExit):
                rn.kept_marks(rn.shifted(bed, (0.5, 0.5)), "a", s3.OUT)
            with mock.patch.object(os, "link", side_effect=OSError("no links here")):
                self.assertEqual(rn.kept_marks(bed, "b", s3.OUT).fingerprint(), bed.fingerprint())
            self.assertEqual(sorted(f.name for f in (self.d / "run/out/marks").iterdir()), ["a.npy", "b.npy"])

    def test_the_bytes_of_the_fields(self):
        """What fields_gb counts from the shapes = the fields that Taichi was asked for."""
        code = """
import sys, json
sys.path.insert(0, %r)
import taichi as ti, suyoung_3d_engine_v2 as eng, suyoung_3d_stage4_run as rn, make_suyoung_3d_stage4_block as mk
eng.start('cpu', threads=1)
out = []
for cells, colours, lists in ((4, (4, 5), 1.0), (8, (4, 3), 0.7), (8, (4, 5), 0.35)):
    bed = eng.bed_from_packing(cells_per_d_se=cells, seed=5, **mk.TINY_BOX)
    sim = eng.Engine(bed, contact_rule='simultaneous', touch_rule='local_gap', wall_touch_rule='local_gap', n_colours=colours, list_fraction=lists, transfer='double')
    size = {ti.f32: 4, ti.i32: 4, ti.f64: 8, ti.u8: 1}
    total = 0
    for o in (sim, sim.ns):
        for v in {id(v): v for k, v in vars(o).items()}.values():
            if isinstance(v, ti.Field):
                n = v.n * v.m if isinstance(v, ti.MatrixField) else 1
                k = 1
                for q in v.shape:
                    k *= q
                total += k * n * size[v.dtype]
    q = dict(mk.counted(mk.TINY_BOX, 5, cells))
    out.append((total, rn.fields_gb(q, colours, lists, bed.nz) * 1e9))
print(json.dumps(out))
""" % str(HERE)
        r = subprocess.run([sys.executable, "-B", "-c", code], env=dict(os.environ, TI_FAST_MATH="0", TI_OFFLINE_CACHE_FILE_PATH=CACHE), capture_output=True, text=True, timeout=900)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        for real, counted in json.loads(r.stdout.splitlines()[-1]):
            self.assertAlmostEqual(counted / real, 1.0, delta=0.02)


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
        (self.d / "made_up/sitecustomize.py").write_text(t3.BREAKS)
        self.c.env["PYTHONPATH"] = str(self.d / "made_up")
        self.addCleanup(self.stop_all)
        self.said, self.run_ = [], self.c.home / mk.RUN_FOLDER

    def stop_all(self):
        for q in self.c.jobs().values():
            if q["state"] in ("RUNNING", "PENDING") and q.get("pid"):
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(q["pid"], signal.SIGKILL)
        f = self.c.d / "jobs.json"
        if f.exists():
            f.write_text(json.dumps({k: dict(v, state="CANCELLED" if v["state"] == "PENDING" else v["state"]) for k, v in json.loads(f.read_text()).items()}))

    def say(self, what, r):
        self.said.append(f"$ {what}\n{r.stdout}{r.stderr}")
        self.assertNotRegex(r.stdout, "걸음마다 -|약 -|nan|Traceback")
        return r

    def item(self, run):
        return json.loads((self.run_ / f"out/runs/{run}.json").read_text())

    def paste(self, kind):
        r = self.say(f"(block pasted · {kind})", self.c.paste(with_repository(mk.block(kind))))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        self.assertEqual(self.c.jobs(), {})

    def finish(self, kind, ending, *words):
        r = self.say("collect", self.c.tool("collect"))
        self.assertEqual(r.returncode, 0, "\n".join(self.said))
        self.say("judge", subprocess.run([sys.executable, "-B", str(HERE / "suyoung_3d_stage4_judge.py"), str(self.run_ / "stage4_return.tgz"), "--tiny", kind], capture_output=True, text=True))
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")
        back = jd.Return(self.run_ / "stage4_return.tgz", kind)
        text = jd.report(back)
        self.assertEqual(back.walk["ending"], ending, text)
        for q in words:
            self.assertIn(q, text)
        with self.assertRaises(jd.Refused):                                                                  # never taken for a return of the cluster
            jd.Return(self.run_ / "stage4_return.tgz")
        return back

    def test_wide(self):
        """Lines so wide that 8 cells will do.  Two cards beside another calculation.  Short jobs: cut again and again, the next one in the line goes on, on a lower grid.  One node goes down."""
        self.paste("wide")
        env = dict(FAKE_LIMIT_S="75", FAKE_LEAD_S="15")
        self.assertNotEqual(self.say("start    (without the author's word)", self.c.tool("start")).returncode, 0)
        r = self.say("start 0.6 2    (jobs of 75 s, SIGTERM 15 s before)", self.c.tool("start 0.6 2", **env))
        self.assertIn("✅ 냄", r.stdout, r.stdout + r.stderr)
        t0, killed = time.time(), None
        while killed is None:                                                                                # a node goes down: every process of one job is gone in the middle of a run that has a state on the way
            self.assertLess(time.time() - t0, 900)
            time.sleep(0.1)
            for f in (self.run_ / "out/runs").glob("*.json") if (self.run_ / "out/runs").exists() else []:
                rec = json.loads(f.read_text())
                beds = self.run_ / f"out/beds/{rec['engine_name']}.json"
                bed, q = json.loads(beds.read_text()) if beds.exists() else {}, self.c.jobs().get(rec["attempts"][-1]["job"] if rec["attempts"] else "", {})
                if rec["status"] == "RUNNING" and bed.get("status") == "RUNNING" and "state_step" in (bed.get("go_on_from") or "") and q.get("state") == "RUNNING":
                    killed = (rec["run"], q["id"])
                    os.killpg(q["pid"], signal.SIGKILL)
                    break
        self.said.append(f"(the node of job {killed[1]} went down while it pressed {killed[0]})\n")
        for i in range(90):
            if i % 4 == 0:
                self.say("status", self.c.tool("status"))
            t0 = time.time()
            while any(q["state"] in ("PENDING", "RUNNING") for q in self.c.jobs().values()) and time.time() - t0 < 60:
                time.sleep(0.5)
            if not any(q["state"] in ("PENDING", "RUNNING") for q in self.c.jobs().values()):
                r = self.say("start 0.6 2", self.c.tool("start 0.6 2", **env))                                      # the lines are used up: the same words again
                if "낼 것이 없음" in r.stdout:
                    break
        self.assertIn("낼 것이 없음", r.stdout, "\n".join(self.said))
        self.say("status", self.c.tool("status"))
        self.assertLessEqual(max(q.get("beside", 0) for q in self.c.jobs().values()), 1)                          # never more than two of ours at a time
        back = self.finish("wide", "EIGHT", "이 기계에서 만든 아주 작은 시험이다")
        self.assertEqual((len(back.read), len(back.maps)), (14, 14))
        ends = {d.name: json.loads((d / "end.json").read_text())["status"] if (d / "end.json").exists() else "LOST" for d in (self.run_ / "out/claims").iterdir()}
        self.assertIn("LOST", ends.values())
        self.assertGreaterEqual(sum(v == "CUT" for v in ends.values()), 2, ends)
        self.assertEqual(sorted(q.rsplit(".", 1)[0] for q, v in ends.items() if v == "DONE"), sorted(back.read))    # every run done exactly once
        ref, compared = self.d / "in_one_go", []                                                              # what was cut or lost has the numbers of the same run in one go
        shutil.copytree(self.run_, ref, ignore=shutil.ignore_patterns("out", "logs", "ticache", "*.tgz"))
        said = self.c.tool("status").stdout
        self.assertIn("\n14 칸 시험: ✅ 카드에 들어간다 — 카드 메모리는 읽지 못함", said)
        self.assertEqual(sum(v == "FITS" for v in ends.values()), 1)
        fits = json.loads((self.run_ / "out/fit.json").read_text())
        self.assertEqual((fits["steps"], fits["layers"], (self.run_ / "out/fit").exists()), (mk.plan("wide")["fit"]["steps"], mk.plan("wide")["beds"]["s202@14"]["grid"][2], False))
        for run in sorted({q.rsplit(".", 1)[0] for q, v in ends.items() if v in ("CUT", "LOST") and not q.startswith("fit.")}, key=lambda q: (not q == "s202_c8_slow", q))[:4]:
            with guest(ref):
                s3.note(dict(s3.ledger(run), spec=self.item(run)["spec"], attempts=[{}], room=dict(list_fraction=2.0, colours=[4, 5])))
            q = subprocess.run([g2.SERVER_PYTHON, "-B", "s3_run.py", "press", run], cwd=ref, env=dict(self.c.env, TI_FAST_MATH="0", TI_SKIP_VERSION_CHECK="ON", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache")), capture_output=True, text=True, timeout=1800)
            self.assertEqual(q.returncode, 0, q.stdout[-800:] + q.stderr[-800:])
            one, two = (json.loads((k / f"out/readings/{run}.json").read_text()) for k in (ref, self.run_))
            same = lambda q: {k: v for k, v in q.items() if k not in ("read", "state")}
            self.assertEqual(same(one), same(two), run)
            with guest(ref):
                a = [{k: v for k, v in q.items() if k not in OF_A_STEP} for q in s3.frames_of(run)]
            with guest(self.run_):
                b = [{k: v for k, v in q.items() if k not in OF_A_STEP} for q in s3.frames_of(run)]
            self.assertEqual(a, b)
            parts = len(json.loads((self.run_ / f"out/beds/{run}.json").read_text())["parts"])
            layers = [json.loads(f.read_text())["layers"] for f in sorted((self.run_ / "out/clock").glob(f"{run}.[0-9]*.json"))]
            compared.append(f"{run}: {len(a)} frames, {parts} parts here (layers of the grid {layers}) and 1 in one go: every number of every frame and of the reading the same")
        self.assertTrue(compared)
        with guest(ref):                                                                                     # the trial once more by hand, with its files left there: it begins as the run of the plan did
            s3.write(s3.OUT / "fit.json", dict(fits, status="RUNNING"))
        q = subprocess.run([g2.SERVER_PYTHON, "-B", "s3_run.py", "fit", "9"], cwd=ref, env=dict(self.c.env, TI_FAST_MATH="0", TI_SKIP_VERSION_CHECK="ON", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache")), capture_output=True, text=True, timeout=1800)
        self.assertEqual(q.returncode, 0, q.stdout[-800:] + q.stderr[-800:])
        a = [{k: v for k, v in json.loads(q).items() if k not in OF_A_STEP} for q in (ref / "out/fit/9/beds/fit.part1.frames.jsonl").read_text().splitlines()]
        with guest(self.run_):
            b = [{k: v for k, v in q.items() if k not in OF_A_STEP} for q in s3.frames_of("s202_c14")[:len(a)]]
        self.assertEqual((len(a), a), (fits["steps"] // 20, b))
        self.assertEqual(list((ref / "out/fit").rglob("*.npz")), [])
        compared.append(f"fit: its {len(a)} frames are the first {len(a)} of s202_c14, every number the same; no state on the disk")
        self.said.append("\n".join(compared))
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")

    def test_full(self):
        """The rule of the runner finds no room for the finest grid: twelve runs are done all the same, the screen says at its top what has to be decided, the answer is 'held back'."""
        self.paste("full")
        self.say("start 0.6 2", self.c.tool("start 0.6 2"))
        t0 = time.time()
        while not (self.run_ / "out/runs/s202_c8.json").exists():
            self.assertLess(time.time() - t0, 900, "\n".join(self.said))
            time.sleep(0.5)
        said = self.say("status    (when the trial is over)", self.c.tool("status")).stdout
        self.assertIn("\n⛔ 14 칸은 이 카드에 들어가지 않는다", said)
        self.assertIn("정할 것 하나", said)
        self.c.wait(3600)
        self.say("status", self.c.tool("status"))
        back = self.finish("full", "HOLD", "카드에 들어가지 않아 멈춰 둔 런: s202 · 14 칸 / s101 · 14 칸", "정할 것: 14 칸 대신 13 칸으로 돌릴지")
        self.assertEqual((sorted(back.read), back.fit["status"], len(back.fit["attempts"])), (sorted(q for q in RUNS if not q.endswith("c14")), "NO_ROOM", 1))

    def test_tight(self):
        """Lines that nothing meets, one card, and a run that breaks down: it is not done again, the rest goes on, the ending says so."""
        self.paste("tight")
        self.say("start 0.6    (s101_c8_xy made to break down)", self.c.tool("start 0.6", FAKE_BREAK="s101_c8_xy:9"))
        t0 = time.time()
        while not all((self.run_ / f"out/readings/{run}.json").exists() for run in RUNS[:4]):                     # the outline of the answer: no word about an ending
            self.assertLess(time.time() - t0, 1800, "\n".join(self.said))
            time.sleep(1)
        said = self.say("status    (after the first four)", self.c.tool("status")).stdout
        self.assertIn("지금까지의 뜻: 아직 끝이 아니다", said)
        self.assertIn("남은 오차는 적어도", said)
        self.assertNotIn("단계 ⑤", said)
        self.c.wait(3600)
        self.say("status", self.c.tool("status"))
        back = self.finish("tight", "SCATTER", "흔들림이 큼", "스스로 멈춘 런 (다시 하지 않는다): s101 · 8 칸 · x · y 로 반 칸 옮김")
        self.assertEqual((len(back.read), self.item("s101_c8_xy")["failed"], len([q for q in self.item("s101_c8_xy")["attempts"] if q["exit_code"] == 5])), (13, 1, 1))


def main():
    global KEEP
    argv = [a for a in sys.argv if a not in ("--selftest", "--slow")]
    if "--keep" in argv:
        at = argv.index("--keep")
        KEEP = str(Path(argv[at + 1]).resolve())
        del argv[at:at + 2]
    if SELFTEST and len(argv) == 1:
        argv += ["Plan", "Weigh", "Text", "Reading", "Room", "Press", "Finish", "Fit", "Judge", "Blocks"]
    unittest.main(argv=argv, verbosity=1)


if __name__ == "__main__":
    main()
