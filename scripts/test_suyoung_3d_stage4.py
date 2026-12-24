#!/usr/bin/env python3
"""Tests of stage 4 of the Suyoung 3D engine (load share of AM inside pressed beds on two grids): the list of runs, the lines, the reading, the room on the card, the block, the judge.
DEVELOPMENT_DATA_ONLY, physics_result false.  No cluster, no GPU; no registered bed is pressed.

  Plan        the numbers of the plan are those of the registration text and, where they were taken over, those of Wave 1H and of stage 3; the blanks; the time table
  Weigh       made-up readings of every kind -> the ending, what it says and what it asks of stage 5
  Reading     loads by height and by grain of strains whose stress is known without the program; the means over the stretch in which the lid stood still
  Room        what a bed takes of the card; colours, lists and layers for every start; what the engine says when it needs more
  Press       what the engine is asked for in every run (a stand-in that only listens): lid program, stop rule, room, lost points
  Judge       made-up returns of the real plan: every ending, foreign, changed and incomplete returns refused
  Lanes       jobs that work in one folder, with a stand-in for the engine: every run once, cut and gone on, a run that breaks down is not done again, what is packed, the screen
  Blocks      the finished block is what the generator makes and keeps the rules; its code is that of the commit it names; documents name it
  Paste       the block in an empty home of a stand-in cluster: writes, checks, submits nothing; nothing starts without the author's word, or while the yield is blank; lines of jobs
  Counted     (3 to 5 GB of memory, a minute) points, surface points and grids of the four registered beds, counted from the locked packing
  Beds        (needs Taichi) the bed half a cell further; surface points of another processor; a run that is cut goes on with fewer layers and more colours: every number the same;
              the bytes of the engine's fields; loads against the engine's own read-out
  EndToEnd    (slow, needs Taichi) the block with tiny beds, pasted, submitted beside other jobs, cut, a node going down, a run that breaks down; collected, judged

  python scripts/test_suyoung_3d_stage4.py                 all but the slow part (parts with Taichi only where it is installed)
  python scripts/test_suyoung_3d_stage4.py --selftest      the quick part alone (NumPy only)
  python scripts/test_suyoung_3d_stage4.py --slow EndToEnd [--keep FOLDER]       about half an hour, two processor threads.  GPU2_TEST_PYTHON = interpreter with the versions of the
                                                           cluster (else this one); --keep leaves the trial in FOLDER
"""
from __future__ import annotations

import contextlib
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

BASE = dict(s101_c12=0.840, s101_c14=0.846, s202_c12=0.800, s202_c14=0.808, s101_c12_half=0.843, s202_c12_half=0.796, s202_c12_mu00=0.812)
SOLID = dict(s101_c12=0.8000, s101_c14=0.8020, s202_c12=0.8100, s202_c14=0.8130, s101_c12_half=0.8010, s202_c12_half=0.8090, s202_c12_mu00=0.8050)
WEIGHTS = np.array([9, 8, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 1], float)


def grains_of(share):
    return (share * WEIGHTS / WEIGHTS.sum()).tolist()


def seen(change=None, grains=None, solid=None, without=(), failed=()):
    """Made-up readings of all runs: change {run: share}, grains {run: 16 shares}, solid {run: ..}."""
    out = {}
    for run, share in {**BASE, **(change or {})}.items():
        out[run] = dict(failed=0, share=share, solid={**SOLID, **(solid or {})}[run], porosity_pct=20.0, grains=(grains or {}).get(run, grains_of(share)))
    for run in failed:
        out[run] = dict(failed=1)
    return {k: v for k, v in out.items() if k not in without}


class Plan(Temp):
    def test_the_numbers_are_those_of_the_registration(self):
        """Nobody can move a number of the program alone: the text says the same."""
        p, text = mk.plan(), text_of("registration_draft.md")
        line = p["walk"]["lines"]
        self.assertEqual(line, dict(share=0.05, solid=0.01, few_grains=5, se_part=0.10))
        self.assertEqual((p["walk"]["tries"], p["target_gpa"], p["damp_hold"], p["mu_am"]), (1, 0.30, 0.05, dict(am=0.25, se=0.25)))
        for words in ("0.05", "0.025", "0.01", "0.005", "10 %", "297–303 MPa", "12,380", "14,440", "DEVELOPMENT_DATA_ONLY", "physics_result: false", "s101", "s202", "반 칸", "마찰 0.5", "마찰 0", "Mach 2 × 10⁻⁴", "3 %"):
            self.assertIn(words, text)
        self.assertEqual([(q["run"], q["pack"], q["cells"], q["mu"], q["shift"]) for q in p["walk"]["runs"]],
                         [("s202_c14", "s202", 14, 0.5, 0.0), ("s202_c12", "s202", 12, 0.5, 0.0), ("s101_c14", "s101", 14, 0.5, 0.0), ("s101_c12", "s101", 12, 0.5, 0.0), ("s202_c12_half", "s202", 12, 0.5, 0.5), ("s202_c12_mu00", "s202", 12, 0.0, 0.0),
                          ("s101_c12_half", "s101", 12, 0.5, 0.5)])
        self.assertEqual((p["engine"]["transfer"], p["engine"]["contact_rule"], p["engine"]["touch_rule"], p["engine"]["wall_touch_rule"], p["env"]), ("double", "simultaneous", "local_gap", "local_gap", dict(TI_FAST_MATH="0")))
        self.assertIs(p["physics_result"], False)
        self.assertIn("DEVELOPMENT_DATA_ONLY", p["label"])

    def test_beds_and_lines_are_those_of_wave_1h(self):
        """The pins of the packings, the box and the two lines stand in its registration."""
        text = (ROOT / "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md").read_text(encoding="utf-8")
        for k, words in (("s101", "60db4631…f68bb23c"), ("s202", "99f8d360…b842ce68")):
            self.assertIn(words, text)
            self.assertEqual((mk.PACKS[k]["sha256"][:8], mk.PACKS[k]["sha256"][-8:]), tuple(words.split("…")))
        for words in ("RVE `20 × 20 × 18 µm` · AM 16 (`d_am = 6.0 µm`) · SE 2,555 (`d_se = 1.0 µm`) · `80:20 wt%`", r"`\|ΔΦ\| < 0.01`", r"`\|Δf_AM\| < 0.05`", "`μ_AM_AM = 0.25` · `μ_AM_SE = 0.25`", "[240, 240, 232]", "[280, 280, 269]", "43,276,147", "69,020,179"):
            self.assertIn(words, text)
        b = mk.BOX
        self.assertEqual((b["lx_um"], b["ly_um"], b["lz_um"], b["d_am_um"], b["d_se_um"], b["am_wt_frac"], b["n_am_target"], b["dens_gen"]), (20.0, 20.0, 18.0, 6.0, 1.0, 0.80, 16, "lab20261014"))
        self.assertEqual((mk.COUNTED[12]["points"], mk.COUNTED[14]["points"], mk.COUNTED[12]["grid"], mk.COUNTED[14]["grid"]), (43276147, 69020179, [240, 240, 232], [280, 280, 269]))

    def test_the_lid_is_that_of_stage_3(self):
        """Lid program, servo, damping, windows of the stop rule, line for lost surface points: those of the plan inside the block that was sealed and pasted.  The stretch of the rule lasts
        as long in time, not in steps."""
        sealed_block = (mk3.FOLDER / mk3.FIRM["block"]).read_text(encoding="utf-8")
        q = json.loads(re.search(r"plan\.json\" <<'(\w+)'\n(.*?)\n\1\n", sealed_block, re.S)[2])
        p = json.loads(json.dumps(mk.plan()))
        self.assertEqual({k: p[k] for k in ("servo_mean_frames", "damp_hold", "target_gpa", "engine", "lost_share", "pace")}, {k: q[k] for k in ("servo_mean_frames", "damp_hold", "target_gpa", "engine", "lost_share", "pace")})
        self.assertEqual(p["lids"], dict(main=q["lids"]["main"]))
        self.assertEqual((p["lids"]["main"]["servo_kp"], p["servo_mean_frames"], p["lost_share"]), (4.0, 20, 0.03))
        self.assertIn(q["variant"], p["lid_of"])
        for c, v in p["still"].items():
            self.assertEqual({k: a for k, a in v.items() if k != "steps"}, {k: a for k, a in q["still"].items() if k != "steps"})
            self.assertEqual(v["steps"] % 20, 0)
            self.assertAlmostEqual(v["steps"] / mk.step_ratio() * 12 / int(c), q["still"]["steps"], delta=10)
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
        for c in (12, 14):
            k = old.compute_3way_physical_clock_schedule(am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=c, e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=p["lids"]["main"]["mach"], hold_steps=p["hold_steps"], dens_gen="lab20261014")
            self.assertAlmostEqual(k["v_wall"] * k["dt"] * 20.0, p["beds"][f"s101@{c}"]["um_per_step"], 12)
            self.assertAlmostEqual(k["v_wall"] / k["cfl_se"]["c_p"], 0.01, 12)
            self.assertAlmostEqual(k["hold_steps_eff"] / p["still"][str(c)]["steps"], 20.0, delta=0.02)          # the longest hold = twenty stretches of the stop rule, as in stage 3

    def test_the_blanks(self):
        """As long as stage 3 has not given its values nothing can be run; with them every run has the value of its friction; no value for friction 0: no such run."""
        with filled(mu05=None, mu00=None):
            p = mk.plan()
            self.assertEqual({q["sy"] for q in p["walk"]["runs"]}, {None})
            self.assertEqual(len(p["walk"]["runs"]), 7)
        with filled():
            self.assertEqual({(q["mu"], q["sy"]) for q in mk.plan()["walk"]["runs"]}, {(0.5, 0.392), (0.0, 0.451)})
        with filled(mu00=None):
            self.assertEqual([q["run"] for q in mk.plan()["walk"]["runs"] if not q["mu"]], [])
            self.assertEqual(len(mk.plan()["walk"]["runs"]), 6)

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
        """Steps, hours and memory of the beds, and the sums for one card (the usual case) and two, as they stand in the text."""
        with filled():
            p = mk.plan()
        text = text_of("registration_draft.md")
        for c in (12, 14):
            q = p["beds"][f"s202@{c}"]
            row = next(r for r in text.splitlines() if r.startswith(f"| {c} 칸 |")).strip("| ").split(" | ")
            hours = s3.hours_of(p, dict(pack="s202", cells=c, lid="main"))
            gb = rn.fields_gb(q, q["colours"], q["list_fraction"], q["grid"][2])
            self.assertEqual((row[1], row[2], row[4]), (f"{q['points'] / 1e6:.1f}", f"{gb:.1f}", f"{q['ms']:.0f}"), row)
            self.assertEqual(int(row[3]), round((q["steps_load"] + q["steps_hold"]) / 1000))
            self.assertAlmostEqual(float(row[5]), hours, delta=0.051)
        one, two = (lanes_at_work(p, n)[0] for n in (1, 2))
        self.assertIn(f"카드 하나 = **{one:.0f} 시간** · 카드 둘 = **{two:.0f} 시간**", text)
        self.assertIn(f"1.5 배 느리면 {lanes_at_work(p, 1, pace=1.5)[0]:.0f} · {lanes_at_work(p, 2, pace=1.5)[0]:.0f} 시간", text)
        pair, base = (lanes_at_work(p, 1, p["walk"]["runs"][:n])[0] for n in (2, 4))
        self.assertIn(f"첫 짝 (s202 의 12 ↔ 14 칸) 은 {pair:.0f} 시간, 바탕 넷은 {base:.0f} 시간 뒤", text)
        self.assertLess(lanes_at_work(p, 1, pace=1.5)[0], mk.HOURS * mk.LINKS[1])                              # one line of jobs is long enough even then
        self.assertLess(lanes_at_work(p, 2, pace=1.5)[0], mk.HOURS * mk.LINKS[2])

    def test_the_arithmetic_of_the_lines(self):
        """What the text says about chance: normal errors."""
        inside = lambda line, spread: math.erf(line / spread / math.sqrt(2))
        self.assertAlmostEqual(1 - inside(0.05, 0.025), 1 / 20, delta=0.006)                                   # a difference that scatters by half the line crosses it one time in twenty
        self.assertAlmostEqual(inside(0.025, 0.05), 0.4, delta=0.02)                                          # scatter as large as the line: one repeat misses it four times in ten,
        self.assertAlmostEqual(inside(0.025, 0.05) ** 2, 0.15, delta=0.005)                                    # two repeats one and a half times
        self.assertAlmostEqual((1 / 14) / (1 / 12 - 1 / 14), 6.0, 9)                                          # what is left at 14 cells, first and second order
        self.assertAlmostEqual((1 / 14 ** 2) / (1 / 12 ** 2 - 1 / 14 ** 2), 2.8, delta=0.05)
        self.assertEqual(rn.LEFT_AT_14, (2.8, 6.0))
        for words in ("스무 번에 한 번", "열에 넷", "열에 하나 반", "6 배", "2.8 배"):
            self.assertIn(words, text_of("registration_draft.md"))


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
    def setUp(self):
        with filled():
            self.p = mk.plan()

    def ending(self, **k):
        w = rn.walk(self.p, seen(**k))
        self.assertEqual(w["runs"], [])
        return w

    def test_every_run_has_a_name_in_words(self):
        self.assertEqual([rn.named(q) for q in ("s202_c14", "s101_c12_half", "s202_c12_mu00")], ["s202 · 14 칸", "s101 · 12 칸 · 반 칸 옮김", "s202 · 12 칸 · 마찰 0"])

    def test_the_order_and_the_end(self):
        """All runs may start at any time, in the order of the plan; it ends when each was read or broke down, never before."""
        w = rn.walk(self.p, {})
        self.assertEqual([q["run"] for q in w["runs"]], [q["run"] for q in self.p["walk"]["runs"]])
        self.assertEqual((w["ending"], w["last"], w["why"], w["next"]), (None, True, [], []))
        full = seen()
        for n in range(len(self.p["walk"]["runs"])):
            some = {q["run"]: full[q["run"]] for q in self.p["walk"]["runs"][:n]}
            w = rn.walk(self.p, some)
            self.assertIsNone(w["ending"])
            self.assertEqual(len(w["runs"]), 7 - n)
        self.assertEqual(rn.walk(self.p, dict(some, s101_c12_half=dict(failed=1)))["ending"], "SAME")             # one repeat is enough; what broke down is told
        self.assertIn("스스로 멈춘 런: s101 · 12 칸 · 반 칸 옮김", rn.walk(self.p, dict(some, s101_c12_half=dict(failed=1)))["why"])

    def test_the_share_does_not_hang_on_the_grid(self):
        w = self.ending()
        self.assertEqual((w["ending"], w["solid"]), ("SAME", "SAME"))
        self.assertAlmostEqual(w["grid"]["s202"]["share"], 0.008)
        said = " ".join(w["next"])
        for words in ("단계 ⑤ 는 12 칸 · 지금 상자로 간다", "두 충전의 몫이 0.040 다르다", "충전 5 개쯤", "14 칸에서 남았을 몫은 0.022–0.048 까지일 수 있다", "고체 몫도 선 안이다", "SE 가 지는 몫은 두 격자에서 4 % 다르다 (선 10 %) → 단계 ⑤ 에서 SE 압력을 말해도 된다", "단계 ⑤ 는 마찰 0.5 하나로"):
            self.assertIn(words, said)

    def test_both_sides_of_the_line(self):
        """Smaller than 0.05 in both packings; exactly 0.05 is not smaller."""
        for d, ending in ((0.0499, "SAME"), (-0.0499, "SAME"), (-0.0501, "GRID")):
            for k in ("s101", "s202"):
                self.assertEqual(self.ending(change={f"{k}_c12": 0.75, f"{k}_c14": 0.75 + d, f"{k}_c12_half": 0.75})["ending"], ending, (d, k))
        w = self.ending(change=dict(s101_c12=0.80, s101_c14=0.86, s202_c12=0.80, s202_c14=0.74, s101_c12_half=0.80, s202_c12_half=0.80))
        self.assertEqual(w["ending"], "GRID")                                                                 # two packings that go opposite ways do not make up for each other
        for d, half, ending in ((0.05, 0.0, "GRID"), (0.0, 0.025, "SCATTER"), (0.0, 0.0, "SAME")):              # from zero, so that the difference is the line to the last digit
            self.assertEqual(self.ending(change=dict(s101_c12=0.0, s101_c14=d, s101_c12_half=half))["ending"], ending)

    def test_the_scatter_decides_first(self):
        """A repeat that differs by half a line or more: nothing is said about the grid, whatever the pairs say."""
        for d, ending in ((0.0249, "SAME"), (0.0251, "SCATTER"), (-0.026, "SCATTER")):
            self.assertEqual(self.ending(change=dict(s202_c12_half=0.800 + d))["ending"], ending)
        w = self.ending(change=dict(s202_c14=0.90, s202_c12_half=0.84))
        self.assertEqual(w["ending"], "SCATTER")
        self.assertIn("격자 이야기를 하지 않는다", w["next"][0])
        self.assertIn("말하지 않는다", " ".join(w["next"]))

    def test_which_grains(self):
        """1: one grain alone.  16: all alike.  About 10: drawn at random."""
        a = [0.05] * 16
        self.assertAlmostEqual(rn.few_or_many(a, [0.09] + a[1:])[0], 1.0)
        n, same = rn.few_or_many(a, [q + 0.004 for q in a])
        self.assertEqual((round(n, 6), round(same, 6)), (16.0, 1.0))
        rng = np.random.default_rng(1)
        n = [rn.few_or_many(a, (np.array(a) + 0.003 * rng.standard_normal(16)).tolist())[0] for _ in range(4000)]
        self.assertAlmostEqual(np.mean(n), 16 * 2 / math.pi, delta=0.4)
        self.assertLess(np.mean(np.array(n) <= self.p["walk"]["lines"]["few_grains"]), 0.02)                    # chance alone seldom looks like a few grains
        self.assertEqual(rn.few_or_many(a, a), (0.0, 0.0))

    def test_few_grains_or_many(self):
        g = grains_of(0.80)
        few = [g[0] + 0.05, g[1] + 0.02] + g[2:]
        w = self.ending(change=dict(s202_c14=0.87), grains=dict(s202_c14=few))
        self.assertEqual((w["ending"], w["many"]), ("GRID", False))
        self.assertIn("몇 알갱이가 만든 차다 (2 알갱이): 12 칸 그대로 · 충전 여덟", w["next"][0])
        w = self.ending(change=dict(s202_c14=0.87), grains=dict(s202_c14=[q + 0.07 / 16 for q in g]))
        self.assertEqual((w["ending"], w["many"]), ("GRID", True))
        self.assertIn("여러 알갱이가 함께 움직였다 (16 알갱이)", w["next"][0])
        self.assertIn("16 칸", w["next"][1])
        for q in (w["next"]):
            self.assertNotIn("말해도 된다", q)

    def test_the_solid_fraction_has_its_own_word(self):
        w = self.ending(solid=dict(s202_c14=0.8201))
        self.assertEqual((w["ending"], w["solid"]), ("SAME", "GRID"))
        self.assertIn("고체 몫은 격자에 달렸다", " ".join(w["next"]))
        w = self.ending(solid=dict(s101_c12_half=0.8051))
        self.assertEqual((w["ending"], w["solid"]), ("SAME", "SCATTER"))

    def test_what_se_carries(self):
        """An AM share of 0.90 -> 0.93 lies inside the line, but SE then carries 30 % less: no word about the pressure on SE."""
        w = self.ending(change=dict(s202_c12=0.90, s202_c14=0.93, s202_c12_half=0.90, s202_c12_mu00=0.90, s101_c12=0.90, s101_c14=0.90, s101_c12_half=0.90))
        self.assertEqual(w["ending"], "SAME")
        self.assertAlmostEqual(w["grid"]["s202"]["se_part"], 0.30)
        self.assertIn("SE 가 지는 몫은 두 격자에서 30 % 다르다 (선 10 %) → 단계 ⑤ 에서 SE 압력을 말하지 않는다", w["next"])
        w = self.ending(change={q: 0.30 + 0.06 * (q == "s202_c14") for q in seen()})                            # AM carries little: 0.06 is 9 % of the part of SE, but the grid is in the share
        self.assertEqual(w["ending"], "GRID")
        self.assertIn("SE 가 지는 몫은 두 격자에서 9 % 다르다 (선 10 %) → 단계 ⑤ 에서 SE 압력을 말하지 않는다", w["next"])

    def test_the_run_without_friction(self):
        w = self.ending(change=dict(s202_c12_mu00=0.86))
        self.assertEqual(w["ending"], "SAME")                                                                 # it never decides about the grid
        self.assertIn("단계 ⑤ 는 두 마찰을 다 돈다", " ".join(w["next"]))
        w = self.ending(solid=dict(s202_c12_mu00=0.83))                                                        # the share the same, the porosity not: both frictions as well
        self.assertEqual(w["ending"], "SAME")
        self.assertIn("단계 ⑤ 는 두 마찰을 다 돈다", " ".join(w["next"]))
        w = self.ending(failed=["s202_c12_mu00"])
        self.assertEqual((w["ending"], w["zero"]), ("SAME", None))
        self.assertNotIn("마찰", " ".join(w["next"]))

    def test_held_back(self):
        w = self.ending(failed=["s101_c14"])
        self.assertEqual((w["ending"], w["share"]), ("HOLD", None))
        self.assertIn("바탕 넷이 다 있지 않다: s101 · 14 칸", w["why"])
        w = self.ending(failed=["s101_c12_half", "s202_c12_half"])
        self.assertEqual(w["ending"], "HOLD")
        self.assertIn("되풀이가 하나도 없어 흔들림을 모른다", w["why"])

    def test_how_many_packings(self):
        """The 95 % interval of a mean of n packings (Student), when the spread is that of two packings so far apart."""
        for d, n in ((0.0, 3), (0.028, 3), (0.029, 5), (0.056, 5), (0.058, 8), (0.084, 8), (0.086, None)):
            self.assertEqual(rn.packings_for(d, 0.05), n, d)
        text = text_of("registration_draft.md")
        self.assertIn("0.028 넘게 다르면 다섯, 0.056 을 넘으면 여덟, 0.084 를 넘으면 상자부터", text)

    def test_the_text_of_every_ending(self):
        for k in (dict(), dict(change=dict(s202_c14=0.87)), dict(change=dict(s202_c12_half=0.84)), dict(failed=["s101_c14"])):
            w = self.ending(**k)
            said = rn.meaning(self.p, w)
            self.assertTrue(said.startswith(rn.ENDINGS[w["ending"]]))
            self.assertIn("→", said)
        half = {k: v for k, v in seen().items() if k in ("s202_c12", "s202_c14")}
        self.assertIn("s202: 12 → 14 칸에서 AM 몫 +0.008 (선 0.05) 선 안", rn.meaning(self.p, rn.walk(self.p, half)))
        self.assertIn("아직 없음", rn.meaning(self.p, rn.walk(self.p, {})))

    def test_the_pace_on_the_screen(self):
        """From the lines of the log since the engine was started last.  A run that was cut goes on inside a frame: its first line stands for one step or for twenty."""
        line = lambda what, step, s: f"{what} step {step} height 12.000 um lid 0.0450 floor 0.0440 GPa unsolved 0 painted 0 {s:.3f} s/step\n"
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
        self.assertEqual((sum(t["am"]), t["grains_band"][0]), (0.0, 0.0))
        self.assertGreater(t["grains_whole"][0], 0.0)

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
            self.assertLess(gb, self.p["fields_gb"], k)
            need = [2, 6] if k.endswith("12") else [2, 5]                                                      # counted from the packings with the engine's own rule (trial.md)
            self.assertTrue(all(a > b for a, b in zip(q["colours"], need)))
        self.assertGreater(rn.fields_gb(self.p["beds"]["s202@14"], [6, 11], 0.35, 269), 25.8)                  # with the engine's usual room 14 cells do not fit a card of 24 GiB
        card = 24135 * 2 ** 20 / 1e9                                                                         # free on an idle card (block 1)
        largest = 69020179 * 36 / 1e9                                                                        # the strain of the points passes through the card's memory once more when it is saved
        self.assertLess(self.p["fields_gb"] + largest + 0.6, card)
        self.assertLess(self.p["fields_gb_most"] + largest + 0.5, card)
        self.assertGreater(24135, self.p["memory_mib"])

    def test_the_formula_is_that_of_the_registered_bed(self):
        """Counted from the shapes; the registered bed at 8 cells: 7.9 GB of fields, and the card said 7.7 GiB (block 2c)."""
        q = dict(points=12802895, marks=1286457, grid=[160, 160, 158], lid_cells=149, bodies=2571)
        gb = rn.fields_gb(q, [8, 18], 0.35, 158)
        self.assertAlmostEqual(gb, 7.88, 2)
        self.assertLess(abs(7.7 - gb * 1e9 / 2 ** 30), 0.5)

    def state(self, top, colours, high=None):
        f = self.d / f"{time.time_ns()}.npz"
        np.savez(f, x=np.array([[0.0, 0.0, high or top - 0.001]]), mx=np.array([[0.0, 0.0, top - 0.002]]), host=np.array([top, 5.0]), n_colours=np.array(colours))
        return f

    def test_what_a_start_gets(self):
        spec = self.p["walk"]["runs"][0]
        self.assertEqual(rn.room_for(self.p, spec, {}, None), ([3, 7], 0.15, 269, None))
        got = rn.room_for(self.p, spec, {}, self.state(200.5 / 280, [3, 7]))
        self.assertEqual(got[:3], ([3, 7], 0.22, 208))                                                       # cut and gone on: the layers up to the lid and eight more, longer lists
        self.assertEqual(got[3][0].shape, (1, 3))
        got = rn.room_for(self.p, spec, dict(colours=[3, 8]), self.state(200.5 / 280, [3, 7]))
        self.assertEqual((got[0], got[2]), ([4, 9], 208))                                                    # more colours: what is needed and as many to spare as the card allows
        self.assertLessEqual(rn.fields_gb(self.p["beds"]["s202@14"], *got[:3]), self.p["fields_gb"])
        self.assertGreater(rn.fields_gb(self.p["beds"]["s202@14"], [4, 10], 0.15, 208), self.p["fields_gb"])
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
        self.assertTrue(self.p["fields_gb"] < rn.fields_gb(self.p["beds"]["s202@14"], *got[:3]) <= self.p["fields_gb_most"])
        got = rn.room_for(self.p, spec, {}, self.state(100.5 / 280, [3, 7], high=120.2 / 280))                  # a point above the lid is inside the grid all the same
        self.assertEqual(got[2], 128)

    def test_the_pressed_bed_has_room(self):
        """At 14 cells: as many colours as the budget allows, by the height of the lid.  Squeezed to 9.2 um on paper the registered beds need 4 + 8 (notes.md of the engine, 12 and
        14 cells)."""
        q = self.p["beds"]["s202@14"]
        for height, lists, colours in ((16.0, 0.15, 11), (14.0, 0.20, 12), (12.0, 0.25, 13), (10.5, 0.25, 15)):
            layers = int(height * 14) + 7 + 8
            self.assertLess(rn.fields_gb(q, [4, colours - 4], lists, layers), self.p["fields_gb"], height)

    def test_what_the_engine_says(self):
        rec = dict(room={})
        self.assertTrue(rn.more_room("COLOURS_NOT_ENOUGH: needed now AM 4, SE 9; there 3, 7", rec))
        self.assertTrue(rn.more_room("LIST_FULL: nodes, bodies, pairs needed now (9, 9, 9), room (8, 8, 8): list_fraction 0.20 at least, it was 0.15", rec))
        self.assertEqual(rec["room"], dict(colours=[4, 9], list_fraction=0.25))
        self.assertFalse(rn.more_room("SURFACE_POINTS_LOST: 9 of 9", rec))
        text = (HERE / "suyoung_3d_engine_v2.py").read_text(encoding="utf-8")
        self.assertIn('raise NoRoom("COLOURS_NOT_ENOUGH: needed now " + ", ".join(f"{m.name} {q}" for m, q in zip(self.bed.materials, need)) + f"; there', text)
        self.assertIn('list_fraction {more:.2f} at least, it was {self.list_fraction:g}', text)


class Press(Temp):
    """What a lane's child asks the engine for, with a stand-in that only listens."""

    def asked(self, p, spec):
        class Stop(Exception):
            exit_code = 5
        heard, run = {}, self.d / f"run_{time.time_ns()}"

        def run_bed(bed, folder, **k):
            heard.update(k, folder=folder, bed=bed)
            raise Stop("made up")
        eng = types.SimpleNamespace(Engine=type("Engine", (), dict(frame=lambda self: {})), EngineStop=Stop, start=lambda *a: heard.update(start=a), run_bed=run_bed)
        (run / "out/runs").mkdir(parents=True)
        (run / "plan.json").write_text(json.dumps(p))
        with guest(run), mock.patch.object(s3, "engine", lambda: eng), mock.patch.object(rn, "make_bed", lambda e, q, s: types.SimpleNamespace(nz=300, spec=s)), mock.patch("sys.stdout", io.StringIO()), \
                mock.patch.object(s3, "arithmetic") as sums, mock.patch.object(s3, "count_lost") as lost, mock.patch.object(s3, "hold_until_still") as still:
            s3.note(dict(s3.ledger(spec["run"]), spec=spec))
            self.assertEqual(rn.press(spec["run"]), 5)
            self.assertEqual(sums.call_args.args, (eng,))
            return heard, lost.call_args, still.call_args

    def test_every_run(self):
        with filled():
            p = mk.plan()
        for spec in p["walk"]["runs"]:
            heard, lost, still = self.asked(p, spec)
            self.assertEqual({k: heard[k] for k in ("target_gpa", "platen_mach", "slow_at", "slow_factor", "servo_kp", "stop_after", "damp_hold", "hold_steps", "resume", "name")},
                             dict(target_gpa=0.30, platen_mach=0.01, slow_at=0.10, slow_factor=0.5, servo_kp=4.0, stop_after="hold", damp_hold=0.05, hold_steps=100000, resume=None, name=spec["run"]))
            c = spec["cells"]
            self.assertEqual(heard["engine_options"], dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double", n_colours={12: (6, 11), 14: (3, 7)}[c], list_fraction={12: 0.35, 14: 0.15}[c]))
            self.assertEqual((heard["start"], heard["bed"].spec), (("cuda", None, 22), spec))
            self.assertEqual(still.args[1:], (dict(steps={12: 12380, 14: 14440}[c], pressure_mpa=[297, 303], apart_mpa=3, porosity_pct=0.1), 20))
            self.assertEqual(lost.args[1], 0.03)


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
    return rows, report, dict(height_um=end["lid_height_um"], am=[s * whole / 20] * 20, se=[(1 - s) * whole / 20] * 20, grains_band=band, grains_whole=[2 * q for q in band], grains_height_um=[5.0] * len(band))


def made_up_settings(p, spec):
    lid = p["lids"]["main"]
    return dict(contact="simultaneous", touch="local_gap", wall_touch="local_gap", transfer="double", friction=[[0.25, 0.25], [0.25, spec["mu"]]], code_sha256=p["code"]["files"][mk.ENGINE], old_program_sha256=p["code"]["files"][jd.OLD], target_gpa=p["target_gpa"],
                platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], damp_hold=p["damp_hold"], hold_steps=p["hold_steps"], material_0_AM_e_gpa=140.0, material_0_AM_nu=0.25, material_0_AM_sigma_y_gpa=10.0,
                material_0_AM_rho=4.85 / 1.64, material_1_SE_e_gpa=22.06, material_1_SE_nu=0.36, material_1_SE_sigma_y_gpa=spec["sy"], material_1_SE_rho=1.0)


def made_up_files(p, spec, name, share, plan_sha256, arch="cuda", **k):
    """{file name: object or text} of a run that was read."""
    rows, report, table = made_up_run(p, spec, share, **k)
    q, pack, run = p["beds"][rn.key(spec)], p["packs"][spec["pack"]], spec["run"]
    cells, n = rn.cells_of(p, spec), rows[-1]["steps"]
    part = dict(part=1, run=name, id=f"{name}.1", frames=f"{name}.part1.frames.jsonl", status="OK", exit_code=0, go_on_from=f"{name}.part1.state_end_hold.npz", first_step=1, last_step=n, used_to_step=n, schedule=report, arch=arch, fast_math=False, settings=made_up_settings(p, spec), s_per_step=0.2)
    bed = dict(kind="packing", pack=spec["pack"], pack_sha256=pack["sha256"], seed=pack["seed"], n_se=pack["n_se"], n_am=pack["n_am"], cells_per_d_se=cells, **({"shifted_cells": spec["shift"]} if spec["shift"] else {}))
    receipt = dict(name=name, bed=bed, bed_sha256="b" * 64, points=q["points"], surface_points=q["marks"], grid=[round(p["box"]["lx_um"] * cells), round(p["box"]["ly_um"] * cells), 160], status="OK", exit_code=0, go_on_from=part["go_on_from"], parts=[part])
    window, mean = rn.window_of(rows, p["still"][str(spec["cells"])]["steps"])
    s, inside = rn.share_of(table, p["box"]["lx_um"] * p["box"]["ly_um"])
    reading = dict(label=p["label"], physics_result=False, run=run, spec=spec, engine_name=name, plan_sha256=plan_sha256, engine_sha256=p["code"]["files"][mk.ENGINE], transfer="double", fast_math=False, pack_sha256=pack["sha256"], bed_sha256="b" * 64, points=q["points"], surface_points=q["marks"],
                   steps=n, steps_load=report["steps_load"], steps_hold=report["steps_hold"], still=report["still"], slowed=report["slowed"], early=report["early"], start_porosity_pct=report["start_porosity_pct"], window=mean, at_end=dict(share=s, p_inside_gpa=inside, lost=0), loads=table,
                   state=dict(file="", bytes=0, sha256=""), read="t")
    with mock.patch.object(s3, "CURVE", rn.CURVE):
        curve = s3.curve_text(rows)
    return {f"out/beds/{name}.json": receipt, f"out/curves/{name}.csv": curve, f"out/windows/{name}.txt": "".join(json.dumps(q) + "\n" for q in window), f"out/readings/{run}.json": reading,
            f"out/clock/{run}.1.json": dict(memory_used_mib=21000, steps=n, s_per_step=0.2, colours=[4, 9], list_fraction=0.2, layers=170), f"out/clock/{run}.now.json": dict(memory_used_mib=21000, step=1000, colours=[3, 7], layers=269)}


def made_up_return(folder, change=lambda f: None, shares=None, grains=None, failed=(), without=(), solid=None, **fill):
    """A return of the real plan with made-up numbers.  change: last touch on the files before they are packed by the runner's own function."""
    with filled(**fill):
        p = json.loads(json.dumps(mk.plan()))
        plan_text = mk.plan_text(mk.plan())
    sha = hashlib.sha256(plan_text.encode()).hexdigest()
    f = {"plan.json": plan_text, "out/plan.sha256": sha + "\n", "out/door.1.json": dict(ok=True, arch_wanted="cuda", versions=["3.10.20", "1.26.4", "1.7.3"], probe=dict(arch="cuda")), "jobs.txt": "1 1 t -\n"}
    for spec in p["walk"]["runs"]:
        run = spec["run"]
        if run in without:
            continue
        lost = run in failed
        f[f"out/runs/{run}.json"] = dict(run=run, spec=spec, status="FAILED" if lost else "DONE", failed=int(lost), engine_name=run, room={}, states=[], why="SURFACE_POINTS_LOST: 9 of 9" if lost else "",
                                         attempts=[dict(log=f"{run}.1.log", seconds=3600.0, exit_code=5 if lost else 0, engine_name=run, status="FAILED" if lost else "DONE", why="")])
        f[f"out/claims/{run}.1/end.json"] = dict(status="FAILED" if lost else "DONE")
        if not lost:
            f.update(made_up_files(p, spec, run, {**BASE, **(shares or {})}[run], sha, solid={**SOLID, **(solid or {})}[run], grains=(grains or {}).get(run)))
    change(f)
    root = Path(folder) / f"made_up_{time.time_ns()}"
    for name, doc in f.items():
        g = root / name
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(doc if isinstance(doc, str) else json.dumps(doc), encoding="utf-8")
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

    def refused(self, change, *words, **k):
        t = made_up_return(self.d, change, **k)
        with self.assertRaises(jd.Refused) as c, filled():
            jd.Return(t)
        for q in words:
            self.assertIn(q, str(c.exception))

    def test_the_share_does_not_hang_on_the_grid(self):
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read)), ("SAME", 7))
        for run, share in BASE.items():
            self.assertAlmostEqual(r.read[run]["window"]["share"], share, delta=1e-4)
        for words in ("## 격자와 무관 (선 안) — 이 두 격자 사이에서만 한 말이다.  수렴이 아니다", "DEVELOPMENT_DATA_ONLY", "physics_result false", "마찰 0.5 에서 0.392 GPa · 마찰 0 에서 0.451 GPa", "| s202 · 12 → 14 칸 · AM 몫 (안쪽) | < 0.05 | +0.0080 | 예 |", "단계 ⑤ 는 12 칸 · 지금 상자로 간다",
                      "| s202 · 12 칸 · 반 칸 옮김 · AM 몫 | < 0.025 | -0.0040 | 예 |", "| s202 · 14 칸 | **0.80", "카드 시간 모두 7.0", "2.8 … 6 배]: s101 0.017 … 0.036 · s202 0.022 … 0.048", "4 + 9 · 170", "| 0.000 | 3.0 → 6.0 |"):
            self.assertIn(words, text)
        self.assertNotIn("**아니오**", text)

    def test_the_other_endings(self):
        g = grains_of(0.80)
        for k, ending, words in ((dict(shares=dict(s202_c14=0.87), grains=dict(s202_c14=[q + 0.07 / 16 for q in g])), "GRID", "여러 알갱이가 함께 움직였다"), (dict(shares=dict(s202_c14=0.87), grains=dict(s202_c14=[g[0] + 0.07] + g[1:])), "GRID", "몇 알갱이가 만든 차다"),
                                 (dict(shares=dict(s202_c12_half=0.84)), "SCATTER", "격자 이야기를 하지 않는다"), (dict(failed=["s101_c14"]), "HOLD", "바탕 넷이 다 있지 않다: s101 · 14 칸")):
            r, text = self.judged(**k)
            self.assertEqual(r.walk["ending"], ending)
            self.assertIn(words, text)
        self.assertIn("스스로 멈춘 런 (다시 하지 않는다): s101 · 14 칸: SURFACE_POINTS_LOST", text)

    def test_without_a_value_for_friction_0(self):
        r, text = self.judged(mu00=None)
        self.assertEqual((r.walk["ending"], len(r.read), r.walk["zero"]), ("SAME", 6, None))
        self.assertNotIn("마찰 0 에서", text)

    def test_unfinished(self):
        self.refused(lambda f: None, "NOT_FINISHED", "s101_c12_half", without=["s101_c12_half"])
        r, text = self.judged(look=True, without=["s101_c12_half", "s202_c12_mu00"])
        self.assertIsNone(r.walk["ending"])
        self.assertIn("덜 끝난 묶음 — 판정이 아니다", text)
        r, text = self.judged(look=True, without=[q for q in BASE if q != "s202_c12"])
        self.assertEqual(len(r.read), 1)

    def test_returns_of_something_else_are_refused(self):
        part = lambda f, name="s202_c12": f[f"out/beds/{name}.json"]["parts"][0]
        cases = [(lambda f: part(f)["settings"].update(code_sha256="0" * 64), "ANOTHER_ENGINE"), (lambda f: part(f)["settings"].update(transfer="single"), "OTHER_TRANSFER"), (lambda f: part(f).update(fast_math=True), "OTHER_ARITHMETIC"), (lambda f: part(f).update(arch="x64"), "ANOTHER_PROCESSOR"),
                 (lambda f: part(f)["settings"].update(friction=[[0.25, 0.25], [0.25, 0.0]]), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(material_1_SE_sigma_y_gpa=0.30), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(material_0_AM_e_gpa=100.0), "OTHER_SETTINGS"),
                 (lambda f: part(f)["settings"].update(servo_kp=0.5), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(platen_mach=0.0025), "OTHER_SETTINGS"), (lambda f: part(f)["settings"].update(hold_steps=400), "OTHER_SETTINGS"), (lambda f: part(f).update(changed=dict(damp_hold=[0.05, 0.0])), "OTHER_SETTINGS"),
                 (lambda f: part(f)["schedule"].update(servo_mean_frames=1), "OTHER_LID_PROGRAM"), (lambda f: part(f)["schedule"].update(still_rule=dict(steps=200)), "OTHER_LID_PROGRAM"),
                 (lambda f: f["out/beds/s202_c12.json"]["bed"].update(seed=101), "ANOTHER_PACKING"), (lambda f: f["out/beds/s202_c12_half.json"]["bed"].pop("shifted_cells"), "ANOTHER_PACKING"), (lambda f: f["out/beds/s202_c12.json"]["bed"].update(shifted_cells=0.5), "ANOTHER_PACKING"),
                 (lambda f: f["out/beds/s202_c14.json"].update(grid=[240, 240, 160]), "ANOTHER_PACKING"), (lambda f: f["out/beds/s202_c14.json"].update(points=1), "ANOTHER_PACKING"), (lambda f: f["out/readings/s202_c12.json"].update(pack_sha256="0" * 64), "ANOTHER_PACKING"),
                 (lambda f: f["out/readings/s202_c12.json"].update(plan_sha256="0" * 64), "ANOTHER_ENGINE"), (lambda f: f["out/door.1.json"].update(probe=dict(arch="x64")), "ANOTHER_PROCESSOR"),
                 (lambda f: f.pop("out/plan.sha256") and f.update({"plan.json": f["plan.json"].replace('"share": 0.05', '"share": 0.06')}), "ANOTHER_PLAN")]
        for change, words in cases:
            self.refused(change, words)

        def stray(f):
            for a in ("runs", "readings"):
                f[f"out/{a}/s303_c12.json"] = dict(f[f"out/{a}/s202_c12.json"], run="s303_c12")
        self.refused(stray, "RUN_NOBODY_ASKED_FOR", "s303_c12")
        self.refused(lambda f: f["out/runs/s202_c12.json"].update(spec=dict(f["out/runs/s202_c12.json"]["spec"], sy=0.4)), "OTHER_RUN_THAN_ASKED_FOR")
        for name in ("out/readings/s202_c12.json", "out/curves/s202_c12.csv", "out/windows/s202_c12.txt", "out/beds/s202_c12.json"):
            self.refused(lambda f: f.pop(name), "MISSING")

    def test_the_numbers_are_counted_again(self):
        """Whatever the reading says, its raw frames and the table of the loads must say it too."""
        name = "s101_c14"
        self.refused(lambda f: f[f"out/readings/{name}.json"]["window"].update(share=0.80), "READING_DIFFERS", "means")
        self.refused(lambda f: f[f"out/readings/{name}.json"]["window"].update(solid=0.81), "READING_DIFFERS", "means")

        def frames(touch):
            def change(f):
                rows = [json.loads(q) for q in f[f"out/windows/{name}.txt"].splitlines()]
                touch(rows)
                f[f"out/windows/{name}.txt"] = "".join(json.dumps(q) + "\n" for q in rows)
            return change
        self.refused(frames(lambda r: r[5].update(am_share_inside=0.2)), "READING_DIFFERS", "and the curve")
        self.refused(frames(lambda r: r.pop(5)), "FRAMES_MISSING")
        self.refused(frames(lambda r: r.pop(0)), "FRAMES_MISSING")
        self.refused(lambda f: f[f"out/readings/{name}.json"]["loads"]["am"].__setitem__(7, 0.0), "READING_DIFFERS")
        self.refused(lambda f: f[f"out/readings/{name}.json"]["loads"]["grains_band"].__setitem__(7, 0.0), "READING_DIFFERS", "do not add up")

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
        self.refused(together(BASE[name] + 0.02), "READING_DIFFERS", "loads by height: share 0.866")

    def test_the_porosity_is_that_of_the_height(self):
        """Half a per cent of the solid gone from the bed, and every frame agrees with every other: only the grains of the plan can tell."""
        def lighter(*a, whole=made_up_run, **k):
            rows, report, table = whole(*a, **k)
            for q in rows:
                q["porosity"] += 0.005 * (1 - q["porosity"])
            return rows, report, table
        with mock.patch.dict(globals(), made_up_run=lighter):
            self.refused(lambda f: None, "SOLID_MISSING")

    def test_the_lid_is_looked_at_as_in_stage_3(self):
        def rows(name, touch):
            def change(f):
                lines = f[f"out/curves/{name}.csv"].splitlines()
                body = [dict(zip(rn.CURVE, q.split(","))) for q in lines[1:]]
                touch(body)
                f[f"out/curves/{name}.csv"] = "\n".join([lines[0]] + [",".join(q[k] for k in rn.CURVE) for q in body]) + "\n"
            return change
        self.refused(rows("s202_c14", lambda b: [q.update(lid_v=b[0]["lid_v"]) for q in b if q["phase"] == "load"]), "OTHER_LID_PROGRAM", "30 MPa")
        self.refused(rows("s202_c14", lambda b: b.pop(200)), "FRAMES_MISSING")
        self.refused(rows("s202_c14", lambda b: [q.update(p_lid_gpa="0.29") for q in b[-450:]]), "NOT_STILL")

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
            self.assertEqual(jd.Return(again(lambda f: None)).walk["ending"], "SAME")
            for how, words in ((lambda f: f.update({"out/readings/s202_c12.json": f["out/readings/s202_c12.json"].replace(b"0.8", b"0.7")}), "FILES_CHANGED"), (lambda f: f.update(more=b"x"), "FILES_CHANGED"), (lambda f: f.pop("MANIFEST.json"), "MISSING")):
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
            self.assertEqual(jd.main([str(made_up_return(self.d, shares=dict(s202_c14=0.9)))]), 1)
            self.assertEqual(jd.main([str(made_up_return(self.d, without=["s202_c12"]))]), 2)
            self.assertIn("--look", wrong.getvalue())
        j = json.loads((self.d / "kept/judge_stage4.json").read_text())
        self.assertEqual((j["ending"], j["packings"], j["yield_gpa"]), ("SAME", 5, dict(mu05=0.392, mu00=0.451)))
        self.assertIn("격자와 무관", (self.d / "kept/judge_stage4.md").read_text())


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

def stand_in_press(run):
    """What press() does, without an engine: frames, states, receipt, reading, exit codes; can be cut and gone on with.  How it goes stands in answers.json."""
    came = []
    signal.signal(signal.SIGTERM, lambda n, _: came.append(n))
    p, rec, how = s3.plan(), s3.ledger(run), s3.read(s3.RUN / "answers.json")
    spec, name = rec["spec"], rec["engine_name"]
    with open(s3.RUN / "pressed.txt", "a") as fh:
        fh.write(f"{run} {os.environ.get('SLURM_JOB_ID')}\n")
    f = made_up_files(p, spec, name, BASE[run], s3.sha256(s3.RUN / "plan.json"), arch="x64", solid=SOLID[run])
    rows = made_up_run(p, spec, BASE[run], solid=SOLID[run])[0]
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
        (folder / "s3_run.py").write_text(mk.LAUNCHER.replace(a, "import test_suyoung_3d_stage4 as t\nr = suyoung_3d_stage4_run\nr.MINE = tuple(t.stand_in_press if f is r.press else f for f in r.MINE)\nr.s3.door = lambda p, name: []\n" + a), encoding="utf-8")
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
        ((folder or self.here) / "answers.json").write_text(json.dumps(dict(dict(seconds=0.05, breaks=[], crowded=[]), **k)))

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
        for words in ("도는 것: 없음", "아직 없음", "다음: s202 · 14 칸 / s202 · 12 칸 / s101 · 14 칸", "= 카드 하나면 ", "읽은 런 0 개 / 7"):
            self.assertIn(words, said)
        self.answers(crowded=["s202_c14"])
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        self.assertEqual(self.pressed(), ["s202_c14"] + [q["run"] for q in json.loads((self.here / "plan.json").read_text())["walk"]["runs"]])
        self.assertEqual((self.item("s202_c14")["room"], [q["exit_code"] for q in self.item("s202_c14")["attempts"]]), (dict(colours=[4, 9]), [4, 0]))          # more room was no failure
        code, said = self.call("over")
        self.assertEqual((code, said.splitlines()[0]), (0, "격자와 무관 (선 안)"))
        r, text = self.judged()
        self.assertEqual((r.walk["ending"], len(r.read)), ("SAME", 7))
        said = self.call("status")[1]
        for words in ("s202 · 14 칸   AM 몫 0.808 (뚜껑 0.71 · 바닥 0.61) · 고체 몫 0.8130", "지금까지의 뜻: 격자와 무관 (선 안)", "→ 단계 ⑤ 는 12 칸", "더 시작할 런이 없다 → collect", "읽은 런 7 개 / 7"):
            self.assertIn(words, said)
        self.assertEqual(len(list((self.here / "out/beds").glob("*.npz"))), 7)                                 # of every run the state at the end of its hold
        self.assertEqual(self.call("lane 1", job="2")[0], 0)                                                  # the next job of the line: nothing left
        self.assertEqual(len(self.pressed()), 8)

    def test_two_lanes_and_cuts(self):
        """Cut again and again: no run twice, nothing left out, the numbers of a run in one go."""
        self.answers(seconds=1.2)                                                                            # seven runs on two lanes: more than one round of 2.6 s on any machine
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
        self.assertEqual(ends.count("DONE"), 7)
        self.assertIn("CUT", ends)
        r, _ = self.judged()
        whole = self.d / "whole"
        self.prepare(whole)
        self.assertEqual(self.call("lane 1", folder=whole)[0], 0)
        for run in BASE:
            for name in (f"out/curves/{run}.csv", f"out/windows/{run}.txt"):
                self.assertEqual((self.here / name).read_text(), (whole / name).read_text(), name)
        self.assertEqual(r.walk["ending"], "SAME")

    def test_a_run_that_breaks_down_is_not_done_again(self):
        self.answers(breaks=["s202_c14"])
        code, said = self.call("lane 1")
        self.assertEqual(code, 0, said)
        self.assertEqual(self.pressed().count("s202_c14"), 1)
        self.assertEqual((self.item("s202_c14")["status"], self.item("s202_c14")["failed"]), ("FAILED", 1))
        self.assertEqual(len(set(self.pressed())), 7)                                                         # the others go on
        said = self.call("status")[1]
        for words in ("지금까지의 뜻: 보류", "스스로 멈춘 런 (다시 하지 않는다): s202 · 14 칸 — SURFACE_POINTS_LOST"):
            self.assertIn(words, said)
        self.assertEqual(self.judged()[0].walk["ending"], "HOLD")

    def test_the_word_of_the_author(self):
        for said, code, words in (("0.392", 0, "✅ 항복 0.392 GPa (마찰 0.5) · 0.451 GPa (마찰 0)"), ("", 1, "적은 것이 없다"), ("0.39", 1, "이 블록의 값과 다르다"), ("3", 1, "다르다"), ("go", 1, "다르다")):
            got = self.call(f"word {said}")
            self.assertEqual(got[0], code, got)
            self.assertIn(words, got[1])
        f = self.here / "plan.json"
        f.write_text(f.read_text().replace('"mu05": 0.392', '"mu05": null'))
        self.assertIn("항복이 비어 있다", self.call("word 0.392")[1])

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
        self.assertIn("다음: s202 · 14 칸", c.tool("status").stdout)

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
        for damaged in (text.replace('"share": 0.05', '"share": 0.06', 1), text.replace("--dependency=afterany", "--dependency=afterok", 1), text.replace('"mu05": 0.392', '"mu05": 0.393', 1)):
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
        self.assertIn("낼 것이 없음 — 끝: 격자와 무관 (선 안)", r.stdout)
        r = c.tool("collect")
        self.assertIn(f"✅ 가져올 묶음 하나: ~/{mk.RUN_FOLDER}/stage4_return.tgz", r.stdout, r.stdout + r.stderr)
        with filled():
            self.assertEqual(jd.Return(c.home / mk.RUN_FOLDER / "stage4_return.tgz").walk["ending"], "SAME")


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

@unittest.skipIf(SELFTEST, "takes 5 GB of memory and a minute")
class Counted(unittest.TestCase):
    def test_the_four_registered_beds(self):
        for c in (12, 14):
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
        self.p = mk.plan("same")
        self.spec = dict(run="s202_c12", pack="s202", cells=12, mu=0.5, sy=0.6, shift=0.0, lid="main")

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

    def test_a_painted_bed_on_a_lower_grid(self):
        """More grains than colours, painted again and again on the way.  Once in one go on the whole grid; once stopped on the way and gone on with more colours on the layers below the
        lid.  Every number of every frame is the same."""
        code = """
import sys, json
sys.path.insert(0, %r)
import numpy as np, suyoung_3d_engine_v2 as eng, suyoung_3d_stage4_run as rn
eng.start('cpu', threads=1)
bed = eng.bed_from_packing(cells_per_d_se=4, seed=404, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4, mu_se_se=0.5)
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
        """Exactly half a cell in x and y, every point and surface point; up and down and the packing as they are.  A whole cell further nothing changes but the rounding."""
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
for name, cells in (('half', 0.5), ('whole', 1.0)):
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
        for name, cells in (("half", 0.5), ("whole", 1.0)):
            self.assertEqual((q[name]["info"], q[name]["pack"], q[name]["inside"], q[name]["up"]), (cells, True, True, 0.0))
            self.assertLess(q[name]["side"], 1e-9)
            self.assertNotEqual(q[name]["name"], q["name"])
        self.assertLess(q["whole"]["pressure"], 1e-4 * q["most"])
        self.assertGreater(q["half"]["pressure"], 20 * q["whole"]["pressure"])

    def test_surface_points_of_another_processor(self):
        """The last digit of a sine differs between processors: the points of the first start are kept, whoever comes next takes them, and the bed keeps its name.  Another bed is refused."""
        import suyoung_3d_engine_v2 as eng
        bed = eng.bed_from_packing(cells_per_d_se=4, seed=5, **mk.TINY_BOX)
        with guest(self.d / "run"):
            first = rn.kept_marks(bed, "a")
            other = rn.dataclasses.replace(bed, mx=bed.mx * (1.0 + 2.3e-16 * np.random.default_rng(1).integers(-1, 2, bed.mx.shape)))
            self.assertNotEqual(other.fingerprint(), bed.fingerprint())
            self.assertEqual(rn.kept_marks(other, "a").fingerprint(), first.fingerprint())
            self.assertEqual(first.fingerprint(), bed.fingerprint())
            with self.assertRaises(SystemExit):
                rn.kept_marks(rn.shifted(bed, 0.5), "a")
            with mock.patch.object(os, "link", side_effect=OSError("no links here")):
                self.assertEqual(rn.kept_marks(bed, "b").fingerprint(), bed.fingerprint())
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

    def test_same(self):
        """Two cards beside another calculation.  Short jobs: cut again and again, the next one in the line goes on, on a lower grid.  One node goes down."""
        self.paste("same")
        env = dict(FAKE_LIMIT_S="75", FAKE_LEAD_S="15")
        self.assertNotEqual(self.say("start    (without the author's word)", self.c.tool("start")).returncode, 0)
        r = self.say("start 0.6 2    (jobs of 75 s, SIGTERM 15 s before)", self.c.tool("start 0.6 2", **env))
        self.assertIn("✅ 냄", r.stdout, r.stdout + r.stderr)
        t0, killed = time.time(), None
        while killed is None:                                                                                # a node goes down: every process of one job is gone in the middle of a run that has a state on the way
            self.assertLess(time.time() - t0, 600)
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
        for i in range(40):
            if i % 2 == 0:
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
        back = self.finish("same", "SAME", "이 기계에서 만든 아주 작은 시험이다")
        self.assertEqual(len(back.read), 7)
        ends = {d.name: json.loads((d / "end.json").read_text())["status"] if (d / "end.json").exists() else "LOST" for d in (self.run_ / "out/claims").iterdir()}
        self.assertIn("LOST", ends.values())
        self.assertGreaterEqual(sum(v == "CUT" for v in ends.values()), 2, ends)
        self.assertEqual(sorted(q.rsplit(".", 1)[0] for q, v in ends.items() if v == "DONE"), sorted(back.read))    # every run done exactly once
        ref, compared = self.d / "in_one_go", []                                                              # what was cut or lost has the numbers of the same run in one go
        shutil.copytree(self.run_, ref, ignore=shutil.ignore_patterns("out", "logs", "ticache", "*.tgz"))
        for run in sorted({q.rsplit(".", 1)[0] for q, v in ends.items() if v in ("CUT", "LOST")})[:3]:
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
        self.said.append("\n".join(compared))
        if KEEP:
            (self.d / "said.txt").write_text("\n".join(self.said), encoding="utf-8")

    def test_tight(self):
        """Lines that nothing meets, one card, and a run that breaks down: it is not done again, the rest goes on, the ending says so."""
        self.paste("tight")
        self.say("start 0.6    (s101_c12_half made to break down)", self.c.tool("start 0.6", FAKE_BREAK="s101_c12_half:9"))
        self.c.wait(2400)
        self.say("status", self.c.tool("status"))
        back = self.finish("tight", "SCATTER", "흔들림이 큼", "스스로 멈춘 런 (다시 하지 않는다): s101 · 12 칸 · 반 칸 옮김")
        self.assertEqual((len(back.read), self.item("s101_c12_half")["failed"], len([q for q in self.item("s101_c12_half")["attempts"] if q["exit_code"] == 5])), (6, 1, 1))


def main():
    global KEEP
    argv = [a for a in sys.argv if a not in ("--selftest", "--slow")]
    if "--keep" in argv:
        at = argv.index("--keep")
        KEEP = str(Path(argv[at + 1]).resolve())
        del argv[at:at + 2]
    if SELFTEST and len(argv) == 1:
        argv += ["Plan", "Weigh", "Reading", "Room", "Press", "Judge", "Blocks"]
    unittest.main(argv=argv, verbosity=1)


if __name__ == "__main__":
    main()
