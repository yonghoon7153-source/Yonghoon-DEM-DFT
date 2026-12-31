#!/usr/bin/env python3
"""Tests of stage 4b of the Suyoung 3D engine (the yield value once more on 8 cells, and one bed with AM pressed with it): the plan, the walk, whose runner presses what, the block.
DEVELOPMENT_DATA_ONLY, physics_result false.  No cluster, no GPU, no registered run.  The pressing, the reading, the lanes and the tar file have the tests of stages 3 and 4.

  Plan     everything but the yield is that of the two sealed stages; the numbers are those of the registration text and of the readings that came back
  Walk     made-up readings: which run may start, with which yield, how it ends
  Screen   what it says of made-up readings
  Kinds    each run goes to the runner of its own stage, with that stage's part of the plan
  Block    the finished block is what the generator makes and keeps the rules; pasted into a stand-in cluster it writes, checks and submits nothing; start, damage
  Press    (needs Taichi) both tiny beds through one lane, status, tar file

  python scripts/test_suyoung_3d_stage4b.py                 all (the part with Taichi only where it is installed)
  python scripts/test_suyoung_3d_stage4b.py --selftest      the quick part alone (NumPy only)
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import importlib.util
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

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
SELFTEST = "--selftest" in sys.argv
WITH_TAICHI = importlib.util.find_spec("taichi") is not None and not SELFTEST

import make_suyoung_3d_stage3_block as mk3  # noqa: E402
import make_suyoung_3d_stage4_block as mk4  # noqa: E402
import make_suyoung_3d_stage4b_block as mk  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage4_run as s4  # noqa: E402
import suyoung_3d_stage4b_run as rn  # noqa: E402
import test_suyoung_3d_engine_gpu2 as g2  # noqa: E402  (the stand-in for Slurm)

SAID = (mk.FOLDER / "registration.md").read_text(encoding="utf-8")
ONE, TWO = "p1_c8", "s202_c8"


class Temp(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="stage4b_")
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


class Plan(unittest.TestCase):
    def test_all_but_the_yield_is_that_of_the_sealed_stages(self):
        p, p3, p4 = mk.plan(), mk3.plan(firm=True), mk4.plan()
        for kind, old, run, name, keys in (("se", p3, "q_side10", "p1@8", ("start_solid", "hold_most", "still", "cut_um")), ("am", p4, TWO, "s202@8", ("box", "hold_steps", "still", "read_if", "map_voxel_um", "pairs_within"))):
            mine, was = rn.of_kind(p, kind), next(q for q in (*old["walk"]["runs"], ) if q["run"] == run) if kind == "am" else next(q for q in old["walk"]["check_runs"] if q["run"] == run)
            spec = next(q for q in p["walk"]["runs"] if q["kind"] == kind)
            for k in ("arch", "engine", "pace", "state_every_steps", "target_gpa", "damp_hold", "lost_share", "servo_mean_frames", "lids", "env", "versions", *keys):
                self.assertEqual(mine[k], old[k], k)
            self.assertEqual((mine["packs"], mine["beds"]), ({spec["pack"]: old["packs"][spec["pack"]]}, {name: old["beds"][name]}))
            self.assertEqual({k: v for k, v in spec.items() if k in was and k not in ("sy", "run")}, {k: v for k, v in was.items() if k not in ("sy", "run")})
        self.assertEqual([(q["run"], q["kind"], q["sy"], q["mu"]) for q in p["walk"]["runs"]], [(ONE, "se", 0.49, 0.5), (TWO, "am", None, 0.5)])

    def test_the_numbers_are_those_of_the_registration_and_of_the_readings(self):
        w = mk.plan()["walk"]
        old = json.loads((mk.READ_3 / "q_side10.json").read_text(encoding="utf-8"))
        self.assertEqual((w["known"]["sy"], w["known"]["porosity_pct"], old["spec"]["cells"], old["spec"]["mu"]), (0.4, old["inner_pct"], 8, 0.5))
        for run, q in w["beside"].items():
            got = json.loads((mk.READ_4 / f"{run}.json").read_text(encoding="utf-8"))
            self.assertEqual(({k: got["window"][k] for k in ("share", "solid", "porosity_pct")}, got["spec"]["sy"]), ({k: q[k] for k in ("share", "solid", "porosity_pct")}, 0.426))
        for words in ("0.49 GPa", f"0.40 에서 {old['inner_pct']:.2f} %", "11.5 ± 1.5 %", "활물질의 몫 0.05 · 고체 몫 0.01", f"활물질의 몫 {w['beside']['s202_c8']['share']:.3f} · 고체 몫 {w['beside']['s202_c8']['solid']:.4f}",
                      f"0.426) 의 {w['beside']['s202_c12']['solid']:.4f}"):
            self.assertIn(words, SAID.replace("**", ""), words)
        self.assertEqual((w["goal_pct"], w["near_pct"], w["lines"], w["tries"]), (11.5, 1.5, dict(share=0.05, solid=0.01), 1))


class Walk(unittest.TestCase):
    p = mk.plan()

    def test_the_yield_of_the_second_run(self):
        w = self.p["walk"]
        self.assertEqual(rn.refit(w, 11.5), 0.49)
        self.assertEqual(rn.refit(dict(w, known=dict(sy=0.40, porosity_pct=7.5)), 11.5 + 1.0), 0.472)                           # 0.40 + 0.09 x 4 / 5
        self.assertEqual(rn.refit(dict(w, known=dict(sy=0.40, porosity_pct=7.5)), 11.5 - 1.0), 0.52)                            # 0.40 + 0.09 x 4 / 3: a little beyond the two

    def test_made_up_readings(self):
        near, far, broke = dict(porosity_pct=12.3, failed=0), dict(porosity_pct=13.1, failed=0), dict(failed=1)
        want = rn.refit(self.p["walk"], 12.3)
        for seen, runs, ending in (({}, [(ONE, 0.49)], None), ({ONE: near}, [(TWO, want)], None), ({ONE: near, TWO: near}, [], "READ"), ({ONE: far}, [], "FAR"), ({ONE: dict(porosity_pct=9.9, failed=0)}, [], "FAR"),
                                   ({ONE: broke}, [], "HOLD"), ({ONE: near, TWO: broke}, [], "HOLD"), ({ONE: dict(porosity_pct=math.nan, failed=0)}, [(ONE, 0.49)], None), ({ONE: dict(failed=0)}, [(ONE, 0.49)], None)):
            w = rn.walk(self.p, seen)
            self.assertEqual(([(q["run"], q["sy"]) for q in w["runs"]], w["ending"]), (runs, ending), seen)
            self.assertEqual(rn.outlook(self.p, seen), w["runs"])
            self.assertEqual((bool(w["why"]), w["last"]), (any(q.get("failed") for q in seen.values()), rn.is_read(seen.get(ONE)) and not ending == "FAR"))
        self.assertIsNone(self.p["walk"]["runs"][1]["sy"])                                                    # the plan itself is not written on


class Screen(Temp):
    def shown(self, second):
        run = self.d / "run"
        (run / "out/runs").mkdir(parents=True, exist_ok=True)
        (run / "out/readings").mkdir(exist_ok=True)
        (run / "plan.json").write_text(json.dumps(mk.plan()), encoding="utf-8")
        for name, got in ((ONE, dict(inner_pct=11.9, spec=dict(sy=0.49))), (TWO, None if second is None else dict(window=second, spec=dict(sy=0.481)))):
            if got is not None:
                (run / "out/runs" / f"{name}.json").write_text(json.dumps(dict(run=name, status="DONE", failed=0)))
                (run / "out/readings" / f"{name}.json").write_text(json.dumps(got))
        with mock.patch.multiple(s3, RUN=s3.RUN, OUT=s3.OUT, CODE=s3.CODE, BEDS=s3.BEDS, CLAIMS=s3.CLAIMS, ENDINGS=s3.ENDINGS, **{f.__name__: getattr(s3, f.__name__) for f in (*rn.MINE, s4.tidy, s4.pack)}):
            rn.take_over(run)
            p = s3.plan()
            w = rn.walk(p, rn.seen_so_far())
            return w, rn.meaning(p, w), "\n".join(rn.table_words(p, w))

    def test_what_it_says(self):
        w, says, rows = self.shown(None)
        self.assertEqual((w["ending"], w["value_gpa"]), (None, 0.481))
        self.assertIn("8 칸에서 다시 맞춘 항복 0.481 GPa", says)
        self.assertIn("항복 0.4 → 안쪽 기공 7.75 % (단계 ③) · 항복 0.49 → 11.90 %  → 11.5 % 가 되는 항복 0.481 GPa", rows)
        old = mk.plan()["walk"]["beside"][TWO]
        w, says, rows = self.shown(dict(share=old["share"] - 0.004, solid=old["solid"] - 0.009, porosity_pct=23.2))
        self.assertEqual((w["ending"], "선 안에서 같음" in says), ("READ", True), says)
        self.assertEqual(rows.count("활물질의 몫"), 3)
        for d, k in ((dict(share=0.0, solid=-0.0101), "고체 몫 -0.0101 (선 0.01)"), (dict(share=-0.051, solid=0.0), "활물질의 몫 -0.051 (선 0.05)")):
            _, says, _ = self.shown(dict(porosity_pct=23.0, **{q: old[q] + v for q, v in d.items()}))
            self.assertIn("선을 넘게 달라짐: " + k + " → ⑤ 의 값에 항복의 폭을 함께 적는다", says)


class Kinds(unittest.TestCase):
    def test_each_run_goes_to_its_own_stage(self):
        p, asked = mk.plan(), []
        put = lambda kind: lambda run: asked.append((kind, run, sorted(rn.plan()["packs"]), "box" in rn.plan())) or 0
        with mock.patch.object(rn, "PLAN", lambda: p), mock.patch.dict(rn.PRESS, se=put("se"), am=put("am")), mock.patch.object(s3, "ledger", lambda run: dict(spec=next(q for q in p["walk"]["runs"] if q["run"] == run))):
            try:
                for run in (ONE, TWO):
                    self.assertEqual(rn.press(run), 0)
            finally:
                rn.PRESSED[0] = None
            self.assertNotIn("packs", rn.plan())                                                              # outside a pressing process nothing is laid over
        self.assertEqual(asked, [("se", ONE, ["p1"], False), ("am", TWO, ["s202"], True)])
        self.assertEqual((rn.PRESS["se"], rn.PRESS["am"]), (s3.press, s4.press))

    def test_more_room(self):
        for kind, message, want in (("se", "COLOURS_NOT_ENOUGH: needed now SE 25; there 23", 27), ("am", "COLOURS_NOT_ENOUGH: needed now AM 9, SE 18; there", [9, 18])):
            rec = dict(spec=dict(kind=kind), room={})
            self.assertTrue(rn.more_room(message, rec))
            self.assertEqual(rec["room"]["colours"], want)
        self.assertFalse(rn.more_room("something else", dict(spec=dict(kind="am"), room={})))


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
    assert text.count("S4B_REPO='<계정>/<저장소>'") == 1
    return text.replace("S4B_REPO='<계정>/<저장소>'", "S4B_REPO='someone/somewhere'")


class Block(Temp):
    def test_the_finished_block(self):
        r = subprocess.run([sys.executable, "-B", str(HERE / "make_suyoung_3d_stage4b_block.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn(chr(33), Path(rn.__file__).read_text(encoding="utf-8"))
        said = (mk.FOLDER / "run.md").read_text(encoding="utf-8")
        for words in (hashlib.md5(mk.block().encode()).hexdigest(), mk.fill_in()["commit"], f"bash ~/{mk.RUN_FOLDER}/{mk.TOOL} start", mk.RETURN + ".tgz"):
            self.assertIn(words, said)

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
        self.assertIn("다음: 순수 전해질 · 8 칸 (약 0.8 시간) → 복합 s202 · 8 칸 (약 2.7 시간)", said)
        self.assertIn("도는 것: 없음", said)
        r = c.tool("start")
        self.assertEqual((r.returncode, len(c.calls("sbatch"))), (0, 1), r.stdout + r.stderr)
        self.assertIn("이미 큐에 있음", c.tool("start").stdout)
        self.assertEqual({q["name"] for q in c.jobs().values()}, {"am4b_1"})
        job = (c.d / "spool_990001.sh").read_text()
        for line in ("#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --mem=48G", "#SBATCH --time=24:00:00", "#SBATCH --signal=B:TERM@600"):
            self.assertIn(line + "\n", job)

    def test_damaged_it_does_nothing(self):
        text = with_repository((mk.FOLDER / mk.BLOCK).read_text(encoding="utf-8"))
        for a, b in (('"sy": 0.49', '"sy": 0.48'), ("tries", "trise"), ("lane", "lame")):
            self.assertIn(a, text)
            c = Cluster(self.d / hashlib.md5(a.encode()).hexdigest(), g2.SHIM)
            r = c.paste(text.replace(a, b, 1))
            self.assertIn("⛔ 붙여넣기가 깨짐", r.stdout)
            self.assertEqual(c.calls("sbatch") + c.calls("curl"), [])


@unittest.skipUnless(WITH_TAICHI, "needs Taichi")
class Press(Temp):
    def test_both_tiny_beds_through_one_lane(self):
        texts, run = mk.files(True), self.d / "run"
        (run / "logs").mkdir(parents=True)
        (run / "s3_run.py").write_text(texts["s3_run.py"], encoding="utf-8")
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
        self.assertIn("끝: READ", r.stdout, r.stdout + r.stderr)
        one, two = (json.loads((run / "out/readings" / f"{q}.json").read_text()) for q in (ONE, TWO))
        self.assertEqual((one["spec"]["sy"], two["spec"]["sy"]), (0.49, rn.refit(p["walk"], one["inner_pct"])))
        self.assertTrue(one["still"]["met"] and two["still"]["met"] and 0 < two["window"]["share"] < 1 and 0 < one["inner_pct"] < 40)
        self.assertEqual((one["pack_sha256"], two["pack_sha256"]), (p["of"]["se"]["packs"]["p1"]["sha256"], p["of"]["am"]["packs"]["s202"]["sha256"]))
        for q in (ONE, TWO):
            self.assertEqual(len(list((run / "out/beds").glob(f"{q}.part*.npz"))), 1)                         # the last state stays
        said = call("status").stdout
        self.assertIn("지금까지의 뜻: 둘 다 읽음 — 다시 맞춘 항복", said)
        self.assertEqual(call("over").returncode, 0)
        r = call("pack", str(self.d / "back.tgz"))
        self.assertIn("PACKED back.tgz", r.stdout, r.stdout + r.stderr)
        with tarfile.open(self.d / "back.tgz") as tf:
            names = set(tf.getnames())
        self.assertLessEqual({"plan.json", "MANIFEST.json", "SHA256SUMS", f"out/curves/{ONE}.csv", f"out/curves/{TWO}.csv", f"out/readings/{ONE}.json", f"out/readings/{TWO}.json", f"out/maps/{TWO}.npz"}, names)


if __name__ == "__main__":
    sys.argv = [q for q in sys.argv if not q == "--selftest"]
    unittest.main(verbosity=1)
