#!/usr/bin/env python3
"""Tests of stage 3b of the Suyoung 3D engine (the bed of pure SE with the grain sizes of a real powder): the plan, the bed, the walk, the shape of the curve, the block.
DEVELOPMENT_DATA_ONLY, physics_result false.  No cluster, no GPU, no registered run.  What is a guest's own is tested here; the lanes, the lid program and the tar file have the tests of stage 3.

  Plan     everything but the grains is that of the sealed stage 3; the numbers are those of the registration text; the bed fits the card
  Bed      the grains are those of pack.py, lie apart and inside, and share the volume; another packing is refused
  Walk     made-up readings: what may start, how it ends
  Curve    the same numbers as loading_shape.py on the returned curves of stage 3; made-up curves; which line of the table
  Block    the finished block is what the generator makes and keeps the rules; pasted into a stand-in cluster it writes, checks and submits nothing; start, damage
  Press    (needs Taichi) both tiny beds through one lane, status, tar file

  python scripts/test_suyoung_3d_stage3b.py                 all (the part with Taichi only where it is installed: five minutes)
  python scripts/test_suyoung_3d_stage3b.py --selftest      the quick part alone (NumPy only)
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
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
WITH_TAICHI = importlib.util.find_spec("taichi") is not None and not SELFTEST

import make_suyoung_3d_stage3_block as mk3  # noqa: E402
import make_suyoung_3d_stage3b_block as mk  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage3b_run as rn  # noqa: E402
import test_suyoung_3d_engine_gpu2 as g2  # noqa: E402  (the stand-in for Slurm)

STAGE_3 = ROOT / "docs/data/suyoung_3d_stage3_20261229"
DRAFT = (mk.FOLDER / "registration_draft.md").read_text(encoding="utf-8")


def module_of(path):
    spec = importlib.util.spec_from_file_location(path.stem + "_beside", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="stage3b_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


class Plan(unittest.TestCase):
    def test_all_but_the_grains_is_that_of_stage_3(self):
        p, q = mk.plan(), mk3.plan(firm=True)
        mine = {"label", "stage", "disk_gb", "code", "variant", "lid_of", "yield_gpa", "yield_from", "lids", "packs", "beds", "walk"}
        self.assertEqual({k: v for k, v in p.items() if k not in mine}, {k: v for k, v in q.items() if k not in mine})
        self.assertEqual(p["lids"], dict(main=q["lids"]["main"]))
        self.assertIn(mk3.FIRM["words"], p["lid_of"])
        self.assertEqual((p["start_solid"], p["cut_um"], q["walk"]["cells"]), (0.30, 2.0, 12))

    def test_the_numbers_are_those_of_the_registration(self):
        p = mk.plan()
        self.assertEqual([(q["run"], q["mu"], q["sy"], q["cells"], q["pack"], q["lid"]) for q in p["walk"]["runs"]], [("five_mu05", 0.5, 0.426, 12, "five", "main"), ("five_mu00", 0.0, 0.556, 12, "five", "main")])
        j = json.loads((STAGE_3 / "judge_stage3.json").read_text(encoding="utf-8"))
        self.assertEqual((j["ending"], j["value_gpa"]), ("VALUE", p["yield_gpa"]["mu05"]))
        self.assertIn(hashlib.sha256((STAGE_3 / "judge_stage3.json").read_bytes()).hexdigest(), p["yield_from"])
        k = p["packs"]["five"]
        for words in ("지름 " + " · ".join(f"{q:.2f}" for q in k["sizes_um"]) + " µm", f"{k['grains']:,} 알", f"부피 {round(k['aim_um3'])} µm³", f"씨앗 {k['seed']}", k["sha256"][:16], "| 0.426 GPa |", "| 0.556 GPa |", "12 칸/µm",
                      f"색 (속도장) = {p['beds']['five@12']['colours']}", "R(100) 0.834–0.911 · R(200) 0.928–0.974"):
            self.assertIn(words, DRAFT, words)
        self.assertEqual(p["walk"]["band"], {"100": [0.834, 0.911], "200": [0.928, 0.974]})

    def test_the_bed_fits_the_card(self):
        p = mk.plan()
        k, q = p["packs"]["five"], p["beds"]["five@12"]
        p["packs"]["ball"] = dict(n=k["n"], side_um=k["side_um"])
        for colours in (q["colours"], 26):                                                                    # there is room for much more than the count asks for
            p["beds"]["ball@12"] = dict(q, colours=colours)
            self.assertLess(mk3.memory_gb(p, "ball", 12), q["pool_gb"] - 1)
        self.assertLess(q["pool_gb"] * 1024, p["memory_mib"])


class Bed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = mk.plan()
        cls.k = cls.p["packs"]["five"]
        cls.c, cls.r, cls.high = rn.grains(cls.k, cls.p["start_solid"])

    def test_they_are_those_of_the_draft(self):
        self.assertEqual((rn.pack_sha256(self.c, self.r), len(self.r)), (self.k["sha256"], self.k["grains"]))
        pack = module_of(mk.FOLDER / "pack.py")
        self.assertEqual(tuple(self.k["sizes_um"]), pack.SIZES)
        c, r, high = pack.loose(pack.grains(10.0 * 10.0 * 10.0 * 0.885, pack.SIZES), 10.0, 0.30, 200003)
        self.assertTrue(np.array_equal(c, self.c) and np.array_equal(r, self.r) and high == self.high)

    def test_apart_and_inside(self):
        i, j = np.triu_indices(len(self.r), 1)
        d = self.c[i] - self.c[j]
        d[:, :2] -= 10.0 * np.round(d[:, :2] / 10.0)
        self.assertGreaterEqual((np.linalg.norm(d, axis=1) - self.r[i] - self.r[j]).min(), 0.02 - 1e-9)
        self.assertGreaterEqual((self.c[:, 2] - self.r).min(), 0.02 - 1e-9)
        self.assertLessEqual((self.c[:, 2] + self.r).max(), self.high - 0.02 + 1e-9)

    def test_every_size_has_a_fifth_of_the_volume(self):
        v = 4 / 3 * math.pi * self.r ** 3
        for d in self.k["sizes_um"]:
            self.assertAlmostEqual(v[np.isclose(2 * self.r, d)].sum() / v.sum(), 0.2, delta=0.002)
        self.assertAlmostEqual(v.sum() / (math.pi / 6), self.k["n"], delta=1e-4)
        self.assertAlmostEqual(v.sum() / (100.0 * self.high), 0.30, delta=1e-9)
        self.assertAlmostEqual(v.sum() / (1690 * math.pi / 6), 1.0, delta=0.001)                              # as much solid as the bed of one size

    def test_the_engine_gets_these_grains(self):
        class Engine:
            Sphere = staticmethod(lambda c, r, m: (c, r, m))
            material_se = staticmethod(lambda sigma_y_gpa: ("SE", sigma_y_gpa))

            @staticmethod
            def bed_from_bodies(bodies, **k):
                return types.SimpleNamespace(bodies=bodies, info={}, **k)
        spec = self.p["walk"]["runs"][1]
        b = rn.make_bed(Engine, self.p, spec)
        self.assertEqual(len(b.bodies), 2399)
        self.assertEqual([(q[0], q[1], q[2]) for q in b.bodies[::500]], [(tuple(self.c[i]), self.r[i], 0) for i in range(0, 2399, 500)])
        self.assertEqual((b.friction, b.materials, b.box_um, b.cells_per_um), ([[0.0]], (("SE", 0.556),), (10.0, 10.0, 31), 12))
        self.assertAlmostEqual(b.lid_um, float((self.c[:, 2] + self.r).max()) + 0.5 / 12)
        self.assertEqual((b.info["cells_per_d_se"], b.info["d_se_um"], b.info["n_se"], b.info["n_am"], b.info["pack_sha256"]), (12, 1.0, 2399, 0, self.k["sha256"]))
        other = json.loads(json.dumps(self.p))
        other["packs"]["five"]["seed"] += 1
        with self.assertRaisesRegex(SystemExit, "ANOTHER_PACKING"):
            rn.make_bed(Engine, other, spec)


class Walk(unittest.TestCase):
    def test_made_up_readings(self):
        p, one, two = mk.plan(), "five_mu05", "five_mu00"
        read, broke = dict(porosity_pct=11.0, failed=0), dict(failed=1)
        for seen, runs, ending in (({}, [one, two], None), ({one: read}, [two], None), ({two: read}, [one], None), ({one: read, two: read}, [], "READ"), ({one: broke}, [two], None), ({one: broke, two: read}, [], "HOLD"),
                                   ({one: broke, two: broke}, [], "HOLD"), ({one: dict(porosity_pct=math.nan, failed=0)}, [one, two], None), ({one: dict(failed=0)}, [one, two], None)):
            w = rn.walk(p, seen)
            self.assertEqual(([q["run"] for q in w["runs"]], w["ending"]), (runs, ending), seen)
            self.assertEqual([q["run"] for q in rn.outlook(p, seen)], runs)
            self.assertEqual(bool(w["why"]), any(q.get("failed") and not rn.is_read(q) for q in seen.values()) and not runs or bool(seen.get(one, {}).get("failed")))
        self.assertEqual(rn.walk(p, {})["runs"], p["walk"]["runs"])

    def test_names(self):
        self.assertEqual([rn.named(q["run"]) for q in mk.plan()["walk"]["runs"]], ["다섯 크기 · 마찰 0.5", "다섯 크기 · 마찰 0"])


def frame(mpa, porosity, phase="load"):
    return dict(p_lid_gpa=mpa / 1000, p_floor_gpa=mpa / 1000, porosity=porosity, phase=phase)


class Curve(unittest.TestCase):
    band = {"100": [0.834, 0.911], "200": [0.928, 0.974]}

    def test_the_same_numbers_as_the_reading_of_stage_3(self):
        old, runs = module_of(STAGE_3 / "loading_shape.py"), {}
        with open(STAGE_3 / "curves_thinned.csv", newline="") as fh:
            for q in csv.DictReader(fh):
                runs.setdefault(q["run"], []).append(q)
        table, n = old.table(str(STAGE_3 / "curves_thinned.csv")), 0
        for run, rows in runs.items():
            got = rn.curve(rows, self.band)
            for x in (100, 200):
                self.assertAlmostEqual(got["ratio"][str(x)][0], table[run]["over_end"][x], 12, run)
                self.assertAlmostEqual(got["ratio"][str(x)][1], table[run]["over_first"][x], 12, run)
                said = old.verdict({x: tuple(sorted(got["ratio"][str(x)]))})[x]
                self.assertEqual(got["meets"][str(x)], {"안": "in", "너무 성김": "too loose", "너무 촘촘함": "too dense"}[said])
            n += 1
        self.assertGreaterEqual(n, 3)
        self.assertEqual([round(q, 3) for q in old.BAND[100] + old.BAND[200]], self.band["100"] + self.band["200"])

    def test_a_straight_line(self):
        """Density 0.6 + 0.001 per MPa, then 0.02 more in the hold."""
        rows = [frame(0.5 * i, 0.4 - 0.0005 * i) for i in range(601)] + [frame(300, 0.1 - 0.02 * (i + 1) / 50, "hold") for i in range(50)]
        got = rn.curve(rows, self.band)
        self.assertAlmostEqual(got["density_end"], 0.92)
        self.assertAlmostEqual(got["ratio"]["100"][0], 0.70 / 0.92)
        self.assertAlmostEqual(got["ratio"]["200"][0], 0.80 / 0.92)
        self.assertEqual(got["meets"], {"100": "too loose", "200": "too loose"})
        self.assertAlmostEqual(got["pace_per_gpa"]["100-200"], 10 * math.log(0.30 / 0.20))

    def test_inside_and_above_the_band(self):
        bend = lambda d100, d200, d300: [frame(q, 1 - np.interp(q, (0, 100, 200, 300), (0.5, d100, d200, d300))) for q in np.arange(0, 300.5, 0.5)] + [frame(300, 1 - d300, "hold")] * 20
        self.assertEqual(rn.curve(bend(0.78, 0.84, 0.885), self.band)["meets"], {"100": "in", "200": "in"})
        self.assertEqual(rn.curve(bend(0.84, 0.87, 0.885), self.band)["meets"], {"100": "too dense", "200": "too dense"})
        self.assertEqual(rn.curve(bend(0.72, 0.83, 0.885), self.band)["meets"], {"100": "too loose", "200": "in"})

    def test_one_of_the_two_ways_of_reading_is_enough(self):
        """Below the band over the density at the end of the hold, inside over that at 300 MPa: the two ends of the answer touch the band."""
        rows = [frame(q, 1 - np.interp(q, (0, 100, 200, 300), (0.5, 0.74, 0.82, 0.875))) for q in np.arange(0, 305.5, 0.5)] + [frame(300, 0.11, "hold")] * 20
        got = rn.curve(rows, self.band)
        self.assertTrue(got["ratio"]["100"][0] < 0.834 < got["ratio"]["100"][1] and got["ratio"]["200"][0] < 0.928 < got["ratio"]["200"][1], got["ratio"])
        self.assertEqual(got["meets"], {"100": "in", "200": "in"})

    def test_a_run_that_did_not_get_there(self):
        self.assertIsNone(rn.curve([frame(q, 0.3) for q in range(150)], self.band))
        self.assertIsNone(rn.curve([frame(q, 0.3) for q in range(301)], self.band))                           # no hold

    def test_which_line_of_the_table(self):
        yes, no, half = (dict(meets={"100": a, "200": b}) for a, b in (("in", "in"), ("too loose", "too loose"), ("too loose", "in")))
        for a, b, want in ((yes, yes, "SIZE"), (yes, no, "SIZE"), (no, yes, "FRICTION"), (half, yes, "FRICTION"), (no, no, "NEITHER"), (half, half, "NEITHER"), (None, yes, "OPEN"), (yes, None, "OPEN")):
            self.assertEqual(rn.answer(dict(five_mu05=a, five_mu00=b)), want)
        self.assertEqual(set(rn.ANSWERS), {"OPEN", "SIZE", "FRICTION", "NEITHER"})


# ---------------------------------------------------------------------------------------------------------------------------------------------------------------------

class Cluster(g2.Cluster):
    """The stand-in cluster with the commit and the folder of this block."""

    def __init__(self, folder, python, **env):
        with mock.patch.object(g2, "mk", types.SimpleNamespace(COMMITS={"now": mk.fill_in()["commit"]}, NOW="now", RUN_FOLDER=mk.RUN_FOLDER)):
            super().__init__(folder, python, **env)

    def tool(self, words, **env):
        return self.sh(f"bash ~/{mk.RUN_FOLDER}/{mk.TOOL} {words}", **env)


def with_repository(text):
    """What the session does before it hands the block over."""
    assert text.count("S3B_REPO='<계정>/<저장소>'") == 1
    return text.replace("S3B_REPO='<계정>/<저장소>'", "S3B_REPO='someone/somewhere'")


class Block(Temp):
    def test_the_finished_block(self):
        r = subprocess.run([sys.executable, "-B", str(HERE / "make_suyoung_3d_stage3b_block.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_the_rules_see_what_must_not_be_there(self):
        text, parts = mk.block(), mk.files()
        self.assertEqual(mk.lint(text, parts, mk.JOB, (mk.RUNNER,)), [])
        for a, b in (("set +H\n", ""), ("mkdir -p", "mkdir\t-p"), ("echo", "echo " + "/" + "home/x", )):
            self.assertTrue(mk.lint(text.replace(a, b, 1), parts, mk.JOB), a)
        self.assertNotIn(chr(33), Path(rn.__file__).read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            mk.paste("S3B", "x", "y", {"plan.json": "S3B_PLAN_JSON_END\n"}, "c", "t")
        with self.assertRaises(ValueError):
            mk.fill("@@", {})

    def test_the_tar_file(self):
        with tarfile.open(fileobj=io.BytesIO(mk.tar_of(mk.code_files()))) as tf:
            self.assertEqual({m.name: hashlib.sha256(tf.extractfile(m).read()).hexdigest() for m in tf}, mk.code_files())

    def test_pasted_it_checks_and_submits_nothing(self):
        c = Cluster(self.d / "home", g2.SHIM)
        r = c.paste(with_repository((mk.FOLDER / mk.BLOCK).read_text(encoding="utf-8")))
        self.assertIn("✅ 점검 모두 통과", r.stdout, r.stdout + r.stderr)
        run = c.home / mk.RUN_FOLDER
        for name, text in mk.files().items():
            self.assertEqual((run / name).read_text(encoding="utf-8"), text, name)
        for name, want in mk.code_files().items():
            self.assertEqual(hashlib.sha256((run / "code" / name).read_bytes()).hexdigest(), want)
        self.assertEqual((len(c.calls("curl")), c.calls("sbatch") + c.calls("scancel")), (len(mk.code_files()), []))
        for name in (str(c.home), "acct1234"):
            self.assertNotIn(name, r.stdout)
        said = c.tool("status").stdout
        self.assertIn("다음: 다섯 크기 · 마찰 0.5 (약 5.7 시간) / 다섯 크기 · 마찰 0 (약 5.7 시간)", said)
        self.assertIn("도는 것: 없음", said)
        self.assertIn("⛔", c.tool("collect").stdout)                                                         # nothing was sent yet
        # one card: jobs that follow each other; the same line again adds nothing; a second card more later
        r = c.tool("start")
        sent = lambda: [(q.split()[-1], "--dependency" in q) for q in c.calls("sbatch")]
        self.assertEqual((r.returncode, sent()), (0, [("1", i > 0) for i in range(mk.LINKS[1])]), r.stdout + r.stderr)
        self.assertIn("이미 큐에 있음", c.tool("start").stdout)
        self.assertEqual(len(sent()), mk.LINKS[1])
        c.tool("start 2")
        self.assertEqual(sent()[mk.LINKS[1]:], [("2", False)] * mk.LINKS[2])
        self.assertEqual({q["name"] for q in c.jobs().values()}, {"se3b_1", "se3b_2"})
        job = (c.d / "spool_990001.sh").read_text()
        for line in ("#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --mem=32G", "#SBATCH --time=24:00:00", "#SBATCH --signal=B:TERM@600"):
            self.assertIn(line + "\n", job)
        self.assertEqual(c.tool("start 4").returncode, 2)

    def test_damaged_it_does_nothing(self):
        text = with_repository((mk.FOLDER / mk.BLOCK).read_text(encoding="utf-8"))
        for a, b in (('"sy": 0.426', '"sy": 0.427'), ("tries", "trise"), ("lane", "lame")):
            self.assertIn(a, text)
            c = Cluster(self.d / hashlib.md5(a.encode()).hexdigest(), g2.SHIM)
            r = c.paste(text.replace(a, b, 1))
            self.assertIn("⛔ 붙여넣기가 깨짐", r.stdout)
            self.assertEqual(c.calls("sbatch") + c.calls("curl"), [])

    def test_the_guide_names_the_block(self):
        said = (mk.FOLDER / "run.md").read_text(encoding="utf-8")
        self.assertEqual(mk.with_fingerprint(said), said)
        for words in (hashlib.md5(mk.block().encode()).hexdigest(), mk.fill_in()["commit"], f"bash ~/{mk.RUN_FOLDER}/{mk.TOOL} start", f"~/{mk.RUN_FOLDER}/{mk.RETURN}.tgz"):
            self.assertIn(words, said)


@unittest.skipUnless(WITH_TAICHI, "needs Taichi")
class Press(Temp):
    def test_both_tiny_beds_through_one_lane(self):
        texts, run = mk.files(True), self.d / "run"
        (run / "logs").mkdir(parents=True)
        for name in ("s3_run.py", "plan.json"):
            (run / name).write_text(texts[name], encoding="utf-8")
        for f in mk.code_files():
            (run / "code" / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / f, run / "code" / f)
        env = dict(os.environ, OMP_NUM_THREADS="1", TI_OFFLINE_CACHE_FILE_PATH=str(self.d / "cache"))
        call = lambda *words: subprocess.run([sys.executable, "-B", "s3_run.py", *words], cwd=run, env=env, capture_output=True, text=True, timeout=1500)
        p = json.loads(texts["plan.json"])
        p["versions"] = [".".join(map(str, sys.version_info[:2])), importlib.metadata.version("numpy"), importlib.metadata.version("taichi")]
        (run / "plan.json").write_text(json.dumps(p), encoding="utf-8")
        self.assertEqual(call("over").returncode, s3.LEFT)
        r = call("lane", "1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("끝: READ", r.stdout)
        got = {q["run"]: json.loads((run / "out/readings" / f"{q['run']}.json").read_text()) for q in p["walk"]["runs"]}
        for name, q in got.items():
            self.assertEqual((q["pack_sha256"], q["spec"]["run"]), (p["packs"]["five"]["sha256"], name))
            self.assertTrue(q["still"]["met"] and 0 < q["inner_pct"] < 40, q["inner_pct"])
            self.assertEqual(len(list((run / "out/beds").glob(f"{name}.part*.npz"))), 1)                      # the last state stays
        self.assertLess(got["five_mu00"]["engine_porosity_pct"], got["five_mu05"]["engine_porosity_pct"] + 5)
        said = call("status").stdout
        self.assertEqual(said.count("R(100)"), 3, said)
        self.assertIn("지금까지의 뜻: 둘 다 읽음 — ", said)
        over = call("over")
        self.assertEqual(over.returncode, 0)
        with mock.patch.multiple(s3, RUN=s3.RUN, OUT=s3.OUT, CODE=s3.CODE, BEDS=s3.BEDS, CLAIMS=s3.CLAIMS, ENDINGS=s3.ENDINGS, **{f.__name__: getattr(s3, f.__name__) for f in rn.MINE}):
            rn.take_over(run)
            with contextlib.redirect_stdout(io.StringIO()):
                c = {q: rn.curve_of(p, q) for q in got}
        self.assertTrue(all(c.values()))
        self.assertIn(rn.ANSWERS[rn.answer(c)], over.stdout)
        r = call("pack", str(self.d / "back.tgz"))
        self.assertIn("PACKED back.tgz", r.stdout, r.stdout + r.stderr)
        with tarfile.open(self.d / "back.tgz") as tf:
            names = set(tf.getnames())
        self.assertLessEqual({"plan.json", "MANIFEST.json", "out/curves/five_mu05.csv", "out/curves/five_mu00.csv", "out/readings/five_mu05.json"}, names)


if __name__ == "__main__":
    sys.argv = [q for q in sys.argv if not q == "--selftest"]
    unittest.main(verbosity=1)
