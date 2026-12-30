#!/usr/bin/env python3
"""Tests of the runner and the block of stage 5, the release (suyoung_3d_stage5_release_run.py, make_suyoung_3d_stage5_release_block.py).  DEVELOPMENT_DATA_ONLY, physics_result false.

  python3 scripts/test_suyoung_3d_stage5_release.py --selftest     without Taichi: the plan against stages 3 and 4, the walk, what a run begins with, the words of the screen, the block
  with Taichi (and SciPy) in addition: a lane on this machine that opens two tiny beds, from folders like those of stages 3 and 4, to its tar file
"""
import copy
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import make_suyoung_3d_stage5_release_block as m  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage5_release_run as rn  # noqa: E402

TAICHI = importlib.util.find_spec("taichi") is not None and importlib.util.find_spec("scipy") is not None


class Plan(unittest.TestCase):
    def test_every_run_begins_with_a_run_that_there_is(self):
        p, pressed = m.plan(), {q["run"]: q for q in m.four.the_runs(dict(mu05=m.YIELD, mu00=0.556))}
        self.assertEqual((len(p["walk"]["runs"]), len({q["run"] for q in p["walk"]["runs"]})), (17, 17))
        for q in p["walk"]["runs"]:
            stage, run = q["from"]
            if stage == 3:
                f = ROOT / f"docs/data/suyoung_3d_stage3_20261229/returned/out/readings/{run}.json"
                spec, state = json.loads(f.read_text())["spec"], json.loads(f.read_text())["state"]
                self.assertRegex(state["file"], r"\.state_end_hold\.npz$")
            else:
                spec = pressed[run]
            self.assertEqual({k: spec[k] for k in q["expect"]}, q["expect"], q["run"])
            self.assertIn(q["arm"], p["arms"])
        self.assertEqual(m.YIELD, json.loads((m.four.FOLDER / "fill.json").read_text())["mu05"])

    def test_the_draft_says_the_same(self):
        text = (m.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        for words in ("300 → 100 → 30 → 10 → 3 MPa", "0.28 J/m²", "감쇠 0.05", "항복 0.426", "±3 %", "±0.3 MPa", "0.05 %", "1.6–2.2 %"):
            self.assertIn(words, text)
        arms = [(q["from"][0], q["arm"]) for q in m.the_runs() if q["slower"] == 1 and q["damp"] == 0.05]
        self.assertEqual({k: arms.count(k) for k in set(arms)}, {(3, "none"): 3, (3, "never"): 3, (3, "energy"): 1, (4, "none"): 3, (4, "never"): 3, (4, "energy"): 2})

    def test_the_words(self):
        self.assertEqual(rn.named("se_p1_none"), "순수 전해질 p1 · 붙음 없음")
        self.assertEqual(rn.named("am_s101_c8_none_slow"), "복합 s101 · 8 칸 · 붙음 없음 · 두 배 느리게")
        self.assertEqual(rn.named("am_s101_c12_never"), "복합 s101 · 12 칸 · 끝까지 붙음")


class Walk(unittest.TestCase):
    def test_order_and_endings(self):
        p = m.plan()
        first = [q["run"] for q in rn.walk(p, {})["runs"]]
        self.assertEqual(first[:4], ["se_p1_none", "se_p1_never", "am_s101_c8_none", "am_s101_c8_never"])
        read = {q: dict(failed=0, porosity_pct=12.0) for q in first}
        self.assertEqual(rn.walk(p, read)["ending"], "READ")
        broke = dict(read, se_p2_none=dict(failed=1))
        self.assertEqual((rn.walk(p, broke)["ending"], rn.walk(p, broke)["why"]), ("HOLD", ["스스로 멈춘 런: 순수 전해질 p2 · 붙음 없음"]))
        self.assertEqual([q["run"] for q in rn.walk(p, dict(read, se_p2_none=dict(failed=0)))["runs"]], ["se_p2_none"])

    def test_more_room(self):
        rec = dict(room={})
        self.assertTrue(rn.more_room("LIST_FULL: ...: list_fraction 0.80 at least, it was 0.7", rec))
        self.assertAlmostEqual(rec["room"]["list_fraction"], 1.04)
        self.assertTrue(rn.more_room("COLOURS_NOT_ENOUGH: needed now AM 5, SE 19; there 5, 18", rec))
        self.assertEqual(rec["room"]["colours"], [5, 20])
        self.assertTrue(rn.more_room("COLOURS_NOT_ENOUGH: needed now SE 21; there 20", rec))
        self.assertEqual(rec["room"]["colours"], [22])
        self.assertFalse(rn.more_room("POINT_LEFT_GRID_OR_NOT_FINITE: 3", rec))


@contextlib.contextmanager
def in_folder(run):
    """The runner of stage 3 works in this folder and asks our functions; afterwards everything is as before."""
    before = {k: getattr(s3, k) for k in [f.__name__ for f in rn.MINE] + ["RUN", "OUT", "CODE", "BEDS", "CLAIMS", "ENDINGS"]}
    try:
        rn.take_over(run)
        yield
    finally:
        for k, v in before.items():
            setattr(s3, k, v)


def said(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        f(*a)
    return out.getvalue()


class Source(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.top, self.p = Path(d.name), m.plan()
        self.run_ = self.top / m.RUN_FOLDER
        (self.run_ / "out").mkdir(parents=True)
        self.spec = next(q for q in self.p["walk"]["runs"] if q["run"] == "se_p1_none")
        old = self.top / m.three.RUN_FOLDER
        data = b"a state" * 10
        s3.write(old / "plan.json", dict(a=1))
        s3.write(old / "out/runs/confirm_p1.json", dict(spec=dict(self.spec["expect"], run="confirm_p1", lid="main")))
        s3.write(old / "out/readings/confirm_p1.json", dict(state=dict(file="confirm_p1.part2.state_end_hold.npz", bytes=len(data), sha256=hashlib.sha256(data).hexdigest())))
        self.state = old / "out/beds/confirm_p1.part2.state_end_hold.npz"
        self.state.parent.mkdir()
        self.state.write_bytes(data)

    def why(self, spec=None):
        with in_folder(self.run_), self.assertRaises(SystemExit) as no:
            rn.source(self.p, spec or self.spec)
        return str(no.exception)

    def test_the_state_that_was_read(self):
        with in_folder(self.run_):
            q = rn.source(self.p, self.spec)
        self.assertEqual((q["state"].resolve(), q["stage"], q["spec"]["lid"]), (self.state.resolve(), 3, "main"))

    def test_what_is_refused(self):
        self.assertIn("SOURCE_OF_ANOTHER_KIND", self.why(dict(self.spec, expect=dict(self.spec["expect"], sy=0.4))))
        self.assertIn("SOURCE_MISSING", self.why(dict(self.spec, **{"from": [3, "confirm_p9"]})))
        self.assertIn("SOURCE_MISSING", self.why(next(q for q in self.p["walk"]["runs"] if q["from"][0] == 4)))
        self.state.write_bytes(b"b" + self.state.read_bytes()[1:])
        self.assertIn("SOURCE_CHANGED", self.why())
        self.state.unlink()
        self.assertIn("the state at the end of its hold is gone", self.why())

    def test_the_check_before_sending_names_what_is_missing(self):
        s3.write(self.run_ / "plan.json", self.p)
        with in_folder(self.run_):
            bad = rn.sources(self.p)
        self.assertEqual(len(bad), 5)                                                       # p2, p3 of stage 3; s101 at 8 and 12 cells and s202 of stage 4
        self.assertFalse(any("confirm_p1" in q for q in bad))


class CardTests(unittest.TestCase):
    """The door asks the tool for the known answers, once, and opens nothing after a wrong one."""

    def go(self, d, says, code=0, bad=(), **change):
        run = Path(d)
        (run / "code").mkdir(exist_ok=True)
        (run / "code/try.py").write_text(f"import sys\nopen('calls', 'a').write(' '.join(sys.argv[1:]) + ';')\nprint({says!r})\nsys.exit({code})\n")
        p = dict(m.plan(), card_tests=dict(script="try.py", where="cuda", tests=12, names=["A", "B"]), **change)
        (run / "plan.json").write_text(json.dumps(p))
        door, rn.DOOR = rn.DOOR, lambda p, name: list(bad)
        try:
            with in_folder(run), contextlib.redirect_stdout(io.StringIO()):
                out = rn.door(p, "a")
        finally:
            rn.DOOR = door
        calls = run / "calls"
        return out, calls.read_text().count(";") if calls.is_file() else 0

    def test_once_and_only_when_all_is_right(self):
        good = "x\nON cuda: 12 tests, 0 wrong numbers, 0 crashes, 77 s"
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self.go(d, good, bad=["one card too few"]), (["one card too few"], 0))      # the door of stage 3 comes first
            for says, code in (("ON cuda: 12 tests, 1 wrong numbers, 0 crashes, 77 s", 1), ("ON cuda: 11 tests, 0 wrong numbers, 0 crashes, 7 s", 0), ("ON cpu2: 12 tests, 0 wrong numbers, 0 crashes, 7 s", 0), (good, 1), ("", 0)):
                bad, _ = self.go(d, says, code)
                self.assertEqual(len(bad), 1, says)
                self.assertIn("아는 답을 내지 못함", bad[0])
                self.assertFalse((Path(d) / "out/card_tests.json").exists())
            n = self.go(d, good)
            self.assertEqual(n, ([], 6))
            self.assertEqual((Path(d) / "calls").read_text().split(";")[0], "cuda A B")
            self.assertEqual(json.loads((Path(d) / "out/card_tests.json").read_text())["seconds"], 77)
            self.assertIn("12 tests", (Path(d) / "out/card_tests/a.txt").read_text())
            self.assertEqual(self.go(d, "nothing", 1), ([], 6))                                          # known already
            self.assertEqual(self.go(d, "nothing", 1, pool_gb=20)[1], 7)                                 # another plan: asked again

    def test_the_block_brings_what_it_asks_for(self):
        p = m.plan()
        self.assertIn(p["card_tests"]["script"], p["code"]["files"])
        self.assertIn("scripts/test_suyoung_3d_release_dev.py", p["code"]["files"])
        text = (m.ROOT / p["card_tests"]["script"]).read_text(encoding="utf-8")
        names = re.search(r"^NAMES = (\[.*?\])$", text, re.M | re.S).group(1)
        tests = (m.ROOT / "scripts/test_suyoung_3d_release_dev.py").read_text(encoding="utf-8")
        count = 0
        for q in json.loads(names):
            body = re.search(rf"^class {q.split('.')[0]}\(.*?(?=^class |^MUTANTS|\Z)", tests, re.M | re.S).group(0)
            found = re.findall(r"^    def (test_\w+)", body, re.M)
            count += len(found) if "." not in q else found.count(q.split(".")[1])
        self.assertEqual(count, p["card_tests"]["tests"])


class Screen(unittest.TestCase):
    def test_what_the_two_ends_say(self):
        p = m.plan()
        with tempfile.TemporaryDirectory() as d, in_folder(Path(d)):
            for never, none, want in ((1.2, 2.6, "두 끝이 잰 값을 감싼다"), (2.4, 5.0, "둘 다 크다"), (0.7, 1.4, "둘 다 작다")):
                for q in p["walk"]["runs"]:
                    v = dict(none=none, never=never, energy=none)[q["arm"]]
                    s3.write(s3.OUT / "readings" / f"{q['run']}.json", dict(inner_pct=14.0, start=dict(inner_pct=11.5), stops=[dict(stop=100.0, rise_pct=0.5), dict(stop="free", rise_pct=v)], not_quiet=[]))
                w = rn.walk(p, {q["run"]: dict(failed=0, porosity_pct=14.0) for q in p["walk"]["runs"]})
                self.assertIn(want, rn.meaning(p, w))
                self.assertIn("떨어질 때", rn.table_words(p, w)[0])


class Block(unittest.TestCase):
    def test_rules_and_the_added_check(self):
        f = m.files()
        self.assertEqual(m.b3.lint(m.block(), f, m.JOB, (m.RUNNER,)), [])
        self.assertIn("  chk_disk\n  chk_sources\n", f[m.TOOL])
        self.assertEqual(json.loads(f["plan.json"]), json.loads(json.dumps(m.plan())))
        self.assertNotIn("@@", "".join(f.values()))


@unittest.skipUnless(TAICHI, "Taichi and SciPy are not there")
class Tiny(unittest.TestCase):
    """Folders like those of stages 3 and 4 with one tiny bed each, held at 300 MPa; then a whole lane of this stage on the processor."""

    def old(self, top, stage):
        eng = s3.engine()
        eng.start("cpu", 1)
        if stage == 3:
            p = m.three.plan("value", firm=True)
            spec, folder = dict(run="confirm_p1", pack="p1", cells=4, mu=0.5, sy=0.6, lid="main"), top / m.three.RUN_FOLDER
            bed = s3.make_bed(eng, p, spec)
        else:
            import suyoung_3d_stage4_run as s4
            p = m.four.plan("wide")
            spec, folder = next(q for q in p["walk"]["runs"] if q["run"] == "s101_c8"), top / m.four.RUN_FOLDER
            bed = s4.make_bed(eng, p, spec, where=folder / "out")
        lid = p["lids"]["main"]
        got = eng.run_bed(bed, folder / "out/beds", name=spec["run"], target_gpa=0.3, platen_mach=lid["mach"], slow_at=lid["slow_at"], slow_factor=lid["slow_factor"], servo_kp=lid["servo_kp"], hold_steps=400, damp_hold=0.05,
                          state_every_steps=0, engine_options=dict(p["engine"], n_colours=eng.default_colours(bed), list_fraction=2.0))
        self.assertEqual(got["status"], "OK")
        f = folder / "out/beds" / got["go_on_from"]
        s3.write(folder / "plan.json", p)
        s3.write(folder / f"out/runs/{spec['run']}.json", dict(spec=spec))
        s3.write(folder / f"out/readings/{spec['run']}.json", dict(state=dict(file=f.name, bytes=f.stat().st_size, sha256=s3.sha256(f))))
        return {k: spec[k] for k in ("pack", "cells", "mu", "sy")}

    def test_a_lane_from_the_door_to_the_tar_file(self):
        with tempfile.TemporaryDirectory() as d:
            top = Path(d)
            with contextlib.redirect_stdout(io.StringIO()):
                kinds = {stage: self.old(top, stage) for stage in (3, 4)}
            before = {str(f): (f.stat().st_mtime_ns, f.stat().st_size) for f in top.rglob("*") if f.is_file()}
            run, p = top / m.RUN_FOLDER, copy.deepcopy(m.plan())
            p["card_tests"] = dict(p["card_tests"], where="cpu1", tests=1, names=["Guard"])
            p.update(arch="cpu", threads=1, memory_mib=0, disk_gb=0, pool_gb=1, list_fraction=0.3, cut_um=0.3, state_every_steps=300, pace=dict(beat_s=0.5, poll_s=1.0, lost_s=20.0), release=dict(stops_gpa=[0.1, 0.03], fold_steps=400, rest_steps=400,
                     free_mach=0.002, firm=0.3, mean_frames=2, softer=0.0), quiet=dict(load=9.0, load_mpa=900.0, drift=1.0))                    # too little room for the lists on purpose
            runs = {q["run"]: q for q in p["walk"]["runs"]}
            p["walk"]["runs"] = [dict(runs["se_p1_never"], expect=kinds[3]), dict(runs["am_s101_c8_energy"], expect=kinds[4])]
            for name in p["code"]["files"]:
                (run / "code" / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / name, run / "code" / name)
            (run / "plan.json").write_text(m.b3.plan_text(p), encoding="utf-8")
            (run / "s3_run.py").write_text(m.files()["s3_run.py"], encoding="utf-8")
            (run / "logs").mkdir()
            go = lambda *a: subprocess.run([sys.executable, "-B", "s3_run.py", *a], cwd=run, capture_output=True, text=True, timeout=3000)
            self.assertEqual(go("sources").stdout.strip(), "모두 있음")
            lane = go("lane", "1")
            log = "\n".join(f.read_text()[-1500:] for f in sorted((run / "out/logs").glob("*.log")))
            self.assertEqual(lane.returncode, 0, lane.stdout + lane.stderr + log)
            for name in ("se_p1_never", "am_s101_c8_energy"):
                q = json.loads((run / f"out/readings/{name}.json").read_text())
                self.assertEqual([s["stop"] for s in q["stops"]], [100.0, 30.0, "free"])
                rise = [s["rise_pct"] for s in q["stops"]]
                self.assertTrue(0.0 < rise[0] < rise[-1] < 60.0, rise)
                self.assertGreater(sum(q["start"]["contacts"].values()), 0)
                self.assertGreater(q["ties"]["tied_points"], 0)
                self.assertEqual(len(q["stops"][0]["side_in_mpa"]), 1 if name.startswith("se") else 2)
                self.assertGreater(q["stops"][-1]["inner_pct"], q["start"]["inner_pct"])
                self.assertEqual(len(list((run / "out/marks").glob(f"{name}.*.npz"))), 3)
            self.assertEqual([f.name for f in (run / "out/beds").glob("*.npz")], [])                                   # the states are gone
            self.assertEqual({str(f): (f.stat().st_mtime_ns, f.stat().st_size) for f in top.rglob("*") if f.is_file() and m.RUN_FOLDER not in str(f)}, before)      # the old folders were only read
            told = go("status").stdout
            self.assertIn("순수 전해질 p1 · 끝까지 붙음   되돌아옴 100 MPa", told)
            self.assertIn("더 시작할 런이 없다", told)
            packed = go("pack", str(run / "r.tgz"))
            self.assertEqual(packed.returncode, 0, packed.stdout + packed.stderr)
            with tarfile.open(run / "r.tgz") as tf:
                names = tf.getnames()
            self.assertTrue({"out/readings/se_p1_never.json", "out/readings/am_s101_c8_energy.json", "MANIFEST.json"} <= set(names), names)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
