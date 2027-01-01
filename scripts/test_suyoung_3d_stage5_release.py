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
import time
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import make_suyoung_3d_stage5_release_block as m  # noqa: E402
import suyoung_3d_stage3_run as s3  # noqa: E402
import suyoung_3d_stage5_release_run as rn  # noqa: E402
import suyoung_3d_stage5_reread as rr  # noqa: E402

TAICHI = importlib.util.find_spec("taichi") is not None and importlib.util.find_spec("scipy") is not None


class Plan(unittest.TestCase):
    def test_every_run_begins_with_a_run_that_there_is(self):
        p, pressed = m.plan(), {q["run"]: q for q in m.four.the_runs(dict(mu05=m.YIELD, mu00=0.556))}
        self.assertEqual((len(p["walk"]["runs"]), len({q["run"] for q in p["walk"]["runs"]})), (21, 21))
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
        self.assertEqual(dict(mu05=m.YIELD, mu00=m.YIELD_MU0), {k: json.loads((m.four.FOLDER / "fill.json").read_text())[k] for k in ("mu05", "mu00")})

    def test_the_draft_says_the_same(self):
        text = (m.FOLDER / "registration_draft.md").read_text(encoding="utf-8")
        for words in ("300 → 100 → 50 → 30 → 10 → 3 MPa", "0.28 J/m²", "전해질끼리만 붙음", "감쇠 0.05", "항복 0.426", "±3 %", "±0.3 MPa", "0.05 %", "1.6–2.2 %", "0.0625 µm", "0.125 µm", "전해질끼리 마찰 0 (항복 0.556)", "활물질 쪽 마찰 0.25", "스물하나"):
            self.assertIn(words, text)
        arms = [(q["from"][0], q["arm"]) for q in m.the_runs() if q["slower"] == 1 and q["damp"] == 0.05]
        self.assertEqual({k: arms.count(k) for k in set(arms)}, {(3, "none"): 3, (3, "never"): 3, (3, "energy"): 1, (4, "none"): 5, (4, "se"): 5, (4, "never"): 2})
        self.assertEqual((m.ARMS["se"], [1e3 * q for q in m.RELEASE["stops_gpa"]]), (dict(m.ARMS["never"], kinds=["SE-SE"]), [100.0, 50.0, 30.0, 10.0, 3.0]))

    def test_the_words(self):
        self.assertEqual(rn.named("se_p1_none"), "순수 전해질 p1 · 붙음 없음")
        self.assertEqual(rn.named("am_s101_c8_none_slow"), "복합 s101 · 8 칸 · 붙음 없음 · 두 배 느리게")
        self.assertEqual(rn.named("am_s101_c12_se"), "복합 s101 · 12 칸 · 전해질끼리만 붙음")
        self.assertEqual(rn.named("am_s202_c8_mu00_se"), "복합 s202 · 8 칸 · 전해질끼리 마찰 0 · 전해질끼리만 붙음")
        self.assertEqual({q["arm"] for q in m.the_runs()}, set(rn.ARMS))
        self.assertFalse([q["run"] for q in m.the_runs() if "_" in rn.named(q["run"])])               # every word of every name is known to the screen


class Walk(unittest.TestCase):
    def test_order_and_endings(self):
        p = m.plan()
        first = [q["run"] for q in rn.walk(p, {})["runs"]]
        self.assertEqual(first[:4], ["se_p1_none", "se_p1_never", "am_s101_c8_none", "am_s101_c8_se"])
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
        self.assertEqual(len(bad), 7)                                                       # p2, p3 of stage 3; s101 at 8 and 12 cells, s202 with its three frictions of stage 4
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


class Flows(unittest.TestCase):
    """Every state in a process of its own, not more at a time than asked for; one without an answer costs no other its own."""

    def test_each_its_own_and_one_that_fails(self):
        with tempfile.TemporaryDirectory() as d, in_folder(Path(d)):
            (Path(d) / "s3_run.py").write_text("import json, sys, time\nfrom pathlib import Path\nf, g = sys.argv[2:]\nopen('times', 'a').write(f'{time.time()} 1;')\ntime.sleep(0.4)\nopen('times', 'a').write(f'{time.time()} -1;')\n"
                                               "if Path(f).stem == '1':\n    raise RuntimeError('NOT_READ: on purpose')\nPath(g).write_text(json.dumps(dict(SE=dict(f_z_inside=Path(f).stem))))\n")
            files = {k: Path(d) / f"{k}.npz" for k in ["start", 0, 1, 2, 3]}
            got = rn.flows(dict(flow=dict(voxel_um=0.1, at_once=2)), files)
            self.assertEqual({k: q.get("SE", {}).get("f_z_inside") for k, q in got.items()}, {"start": "start", 0: "0", 1: None, 2: "2", 3: "3"})
            self.assertIn("on purpose", got[1]["not_read"])
            now, most = 0, 0
            for _, step in sorted((float(q.split()[0]), int(q.split()[1])) for q in (Path(d) / "times").read_text().split(";") if q):
                now += step
                most = max(most, now)
            self.assertEqual((now, most), (0, 2))

    def test_against_the_end_of_the_hold(self):
        at = lambda **k: dict(flow={q: dict(f_z_inside=v) for q, v in k.items()})
        got = dict(start=at(SE=0.05, AM=0.0), stops=[at(SE=0.04, AM=0.02), dict(flow=dict(not_read="x")), {}])
        self.assertAlmostEqual(rn.passes(got, got["stops"][0]), 0.8)
        self.assertEqual([rn.passes(got, q) for q in got["stops"][1:]] + [rn.passes(got, got["stops"][0], "AM")], [None, None, None])


class Stretch(unittest.TestCase):
    """A made-up bed whose grains move apart by known parts, with a gap that opens under the electrolyte."""

    def test_the_gaps_at_the_ends_do_not_count(self):
        import numpy as np
        from types import SimpleNamespace as N
        rng, floor, lid = np.random.default_rng(3), 0.1, 0.6
        kind = np.array([0] * 6 + [1] * 60)
        z = rng.uniform(floor, lid, len(kind))
        body = np.repeat(np.arange(len(kind)), rng.integers(4, 9, len(kind)))
        x0 = np.column_stack([rng.random((len(body), 2)), z[body]])
        x0[:, 2] += rng.normal(0.0, 0.01, len(body))
        bed = N(body=body, body_material=kind, materials=(N(name="AM"), N(name="SE")), z_floor=floor)
        centre = np.array([x0[body == b, 2].mean() for b in range(len(kind))])
        x1 = x0.copy()
        x1[:, 2] += np.where(kind[body] == 0, 0.0 + 0.05 * (centre[body] - floor), 0.003 + 0.02 * (centre[body] - floor))
        got = rn.stretch(bed, x0, x1, lid)
        self.assertAlmostEqual(got["AM"], 5.0, places=9)
        self.assertAlmostEqual(got["SE"], 2.0, places=9)
        only = np.isin(body, np.flatnonzero(kind == 1))                                     # without AM: the middle half says 2 as well, wherever its limits lie
        se = N(body=body[only] - 6, body_material=np.zeros(60, int), materials=(N(name="SE"),), z_floor=floor)
        self.assertAlmostEqual(rn.stretch(se, x0[only], x1[only], lid)["inside"], 2.0, places=9)
        bent = x0[only].copy()
        c = centre[6:][se.body]
        bent[:, 2] += np.where((c - floor) / (lid - floor) > 0.75, -0.05, 0.0) + np.where((c - floor) / (lid - floor) < 0.25, 0.05, 0.0) + 0.02 * c        # the outer quarters jump inwards, some of them into the middle half
        self.assertAlmostEqual(rn.stretch(se, x0[only], bent, lid)["inside"], 2.0, places=9)
        self.assertLess(rn.stretch(se, x0[only], bent, lid)["SE"], 0.0)
        self.assertIsNone(rn.stretch(N(body=np.array([0, 1]), body_material=np.zeros(2, int), materials=(N(name="SE"),), z_floor=0.0), np.zeros((2, 3)), np.zeros((2, 3)), 1.0)["SE"])


class Screen(unittest.TestCase):
    def test_what_the_two_ends_say(self):
        p = m.plan()
        with tempfile.TemporaryDirectory() as d, in_folder(Path(d)):
            for never, none, want in ((1.2, 2.6, "두 끝이 잰 값을 감싼다"), (2.4, 5.0, "둘 다 크다"), (0.7, 1.4, "둘 다 작다")):
                for q in p["walk"]["runs"]:
                    v = dict(none=none, se=none, never=never, energy=none)[q["arm"]]
                    s3.write(s3.OUT / "readings" / f"{q['run']}.json", dict(inner_pct=14.0, start=dict(inner_pct=11.5, flow=dict(SE=dict(f_z_inside=0.2))), not_quiet=[],
                                                                            stops=[dict(stop=100.0, rise_pct=9.5, stretch_pct=dict(inside=0.5)), dict(stop=50.0, rise_pct=9.7, stretch_pct=dict(inside=0.7), flow=dict(SE=dict(f_z_inside=0.15))),
                                                                                   dict(stop="free", rise_pct=9.9, stretch_pct=dict(inside=v))]))
                w = rn.walk(p, {q["run"]: dict(failed=0, porosity_pct=14.0) for q in p["walk"]["runs"]})
                self.assertIn(want, rn.meaning(p, w))
                self.assertIn("떨어질 때", rn.table_words(p, w)[0])
                self.assertIn("이온 0.75 배 (50 MPa)", rn.table_words(p, w)[0])


    def test_what_a_run_is_doing(self):
        p, spec = m.plan(), m.the_runs()[0]
        with tempfile.TemporaryDirectory() as d, in_folder(Path(d)):
            self.assertIn("준비 중", rn.progress(p, spec)[0])
            s3.BEDS.mkdir(parents=True)
            frames = s3.BEDS / f"{spec['run']}.part3.frames.jsonl"
            for more, want in ((dict(mode="go", stop=1), "빼는 중 · 멈춤 2/5 · 뚜껑 70.0 MPa"), (dict(mode="rest", stop=1), "쉬는 중"), (dict(mode="free", stop=5), "마지막 멈춤 뒤 여는 중")):
                frames.write_text(json.dumps(dict(p_lid_gpa=0.07, steps=1234, **more)) + "\n")
                self.assertIn(want, rn.progress(p, spec)[0])
            s3.write(s3.BEDS / f"{spec['run']}.json", dict(status="RUNNING"))
            self.assertIn("여는 중", rn.progress(p, spec)[0])
            s3.write(s3.BEDS / f"{spec['run']}.json", dict(status="OK"))
            self.assertIn("읽는 중", rn.progress(p, spec)[0])


class ReadingLane(unittest.TestCase):
    """suyoung_3d_stage5_reread.py --stay beside the lanes of the cards: which runs it takes, what the lanes then see, what stays."""
    RUNS = ("se_p1_none", "se_p1_never", "am_s101_c8_none", "am_s101_c8_se", "am_s101_c8_never")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.top = Path(self.tmp.name)
        self.run_, self.here = self.top / "release", self.top / "here"
        p = copy.deepcopy(m.plan())
        p["walk"]["runs"], p["pace"], p["disk_gb"] = [q for q in p["walk"]["runs"] if q["run"] in self.RUNS], dict(beat_s=0.1, poll_s=0.1, lost_s=30.0), 0
        self.assertEqual([q["run"] for q in p["walk"]["runs"]], list(self.RUNS))
        self.run_.mkdir()
        (self.run_ / "plan.json").write_text(m.b3.plan_text(p), encoding="utf-8")
        self.p = p
        inside = in_folder(self.run_)
        inside.__enter__()
        self.addCleanup(inside.__exit__, None, None, None)
        #  one that a card still opens · one that a card reads at this moment · one whose reading broke down twice · one that broke down and will not be read by us either · one that a card has read
        for run, receipt, ends in zip(self.RUNS, ("RUNNING", "OK", "OK", "OK", "OK"), ([None], [None], ["CRASHED", "CRASHED"], ["CRASHED"], ["DONE"])):
            for k, how in enumerate(ends, 1):
                d = s3.take(run, k, "1")
                s3.write(d / "end.json", dict(status=how)) if how else None
            s3.write(s3.BEDS / f"{run}.json", dict(status=receipt, parts=[]))
            (s3.BEDS / f"{run}.part1.state_end_stop_3MPa.npz").write_bytes(b"state")
            s3.note(dict(s3.ledger(run), spec=dict(run=run), status=ends[-1] or "RUNNING", why="NOT_READ" if ends[-1] == "CRASHED" else "", attempts=[dict(claim=k, job=None, log=f"{run}.{k}.log") for k in range(1, len(ends) + 1)]))
        s3.write(s3.OUT / "readings" / f"{self.RUNS[4]}.json", dict(inner_pct=9.0, by="a card"))
        self.reader = rr.Reader(self.run_, self.here, 1, True, way=lambda folder: (None, None, rn, s3))

    def fake(self, spec):
        """In the place of Reader.read: a reading, but for one run."""
        run = spec["run"]
        self.asked.append((run, s3.stands(self.p, run, None)))
        if run == self.RUNS[3]:
            self.reader.failed[run] = "ValueError: of the test"
            return False
        s3.write(self.reader.target(run), dict(inner_pct=10.0, by="the reading lane"))
        s3.write(self.here / "out/marks" / f"{run}.start.npz", "marks")
        return True

    def test_what_it_takes_and_what_it_leaves(self):
        said(self.reader.look, True)
        self.assertEqual({q: d.name for q, d in self.reader.mine.items()}, {"se_p1_never": "se_p1_never.2", "am_s101_c8_none": "am_s101_c8_none.3", "am_s101_c8_se": "am_s101_c8_se.2"})
        self.assertEqual({s3.read(d / "who.json")["lane"] for d in self.reader.mine.values()}, {"reader"})
        self.assertEqual([s3.ledger(q)["status"] for q in self.RUNS], ["RUNNING", "RUNNING", "RUNNING", "RUNNING", "DONE"])
        #  a lane finds nothing that it could begin: one run is open in the hands of another, three are ours, one is read
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(s3.pick(self.p, "2", {})[0], "GO")
        self.assertTrue((s3.CLAIMS / "se_p1_never.2").exists())                          # what the lane that reads it looks for at every beat: it lets go
        beat = self.reader.mine["se_p1_never"] / "beat"
        os.utime(beat, (1.0, 1.0))
        said(self.reader.look, True)
        self.assertEqual(s3.newest("se_p1_never")[0], 2)                                 # taken once
        self.assertGreater(beat.stat().st_mtime, 1e9)                                    # a sign of life, for a lane that gets no word from the queue
        #  without --stay nothing is taken
        other = rr.Reader(self.run_, self.top / "other", 1, False, way=lambda folder: (None, None, rn, s3))
        other.look(True)
        self.assertEqual(other.mine, {})

    def test_from_the_first_claim_to_the_last_word(self):
        self.asked, self.reader.read, self.reader.cards_work = [], self.fake, lambda: False
        said(self.reader.look, True)
        #  the lane that was reading writes its own last word over ours, before it has seen our claim
        s3.note(dict(s3.ledger("se_p1_never"), status="CRASHED", why="NOT_READ", attempts=[dict(claim=1, job=None, log="se_p1_never.1.log")]))
        text = said(self.reader.work)
        self.assertEqual([q for q, _ in self.asked], ["se_p1_never", "am_s101_c8_none", "am_s101_c8_se", "am_s101_c8_never"])                # what no one has read comes first
        self.assertEqual([how for _, how in self.asked], [(2, "RUNNING"), (3, "RUNNING"), (2, "RUNNING"), (1, "DONE")])
        for run, k in (("se_p1_never", 2), ("am_s101_c8_none", 3)):
            rec = s3.ledger(run)
            self.assertEqual((rec["status"], rec["why"], [q["claim"] for q in rec["attempts"]], rec["attempts"][-1]["status"]), ("DONE", "", list(range(1, k + 1)), "DONE"), run)
            self.assertEqual((s3.reading_of(run)["by"], s3.stands(self.p, run, None)), ("the reading lane", (k, "DONE")))
            self.assertEqual((s3.OUT / "marks" / f"{run}.start.npz").read_text(), "marks")
            self.assertTrue((s3.OUT / "curves" / f"{run}.csv").is_file())
        self.assertEqual(s3.seen_so_far()["se_p1_never"]["porosity_pct"], 10.0)          # the runner counts it as read
        rec = s3.ledger("am_s101_c8_se")
        self.assertEqual((rec["status"], rec["why"], s3.stands(self.p, "am_s101_c8_se", None), s3.reading_of("am_s101_c8_se")), ("CRASHED", "ValueError: of the test", (2, "CRASHED"), None))
        self.assertEqual(s3.reading_of("am_s101_c8_never")["by"], "a card")              # read again, but only here
        self.assertEqual(s3.read(self.reader.target("am_s101_c8_never"))["by"], "the reading lane")
        self.assertEqual(s3.stands(self.p, "se_p1_none", None), (1, "RUNNING"))
        self.assertEqual(len(list(s3.BEDS.glob("*.npz"))), 5)                            # no state is put away
        self.assertIn("se_p1_none: 아직 다 놓지 않음 (RUNNING)", text)
        self.assertIn("READ 3 of 5 · out/readings\n", text)
        with tarfile.open(self.here / "reread_return.tgz") as tf:
            self.assertEqual(sorted(tf.getnames()), [f"out/readings/{q}.json" for q in sorted(self.RUNS) if not q in ("se_p1_none", "am_s101_c8_se")])

    def test_a_reading_that_lies_here_already_is_given(self):
        self.asked, self.reader.read, self.reader.cards_work = [], self.fake, lambda: False
        s3.write(self.reader.target("am_s101_c8_none"), dict(inner_pct=11.0, by="an older reading"))
        said(self.reader.work)
        self.assertFalse("am_s101_c8_none" in [q for q, _ in self.asked])
        self.assertEqual((s3.reading_of("am_s101_c8_none")["by"], s3.ledger("am_s101_c8_none")["status"]), ("an older reading", "DONE"))

    def test_it_stays_while_cards_work_and_lets_go_when_it_is_cut(self):
        self.asked, self.reader.read, seen = [], self.fake, []

        def cards():                                                                     # the card finishes the run it opens; after that the job is asked to end
            seen.append(1)
            if len(seen) == 1:
                s3.write(s3.BEDS / "se_p1_none.json", dict(status="OK", parts=[]))
            return True
        self.reader.cards_work = cards
        said(self.reader.work)
        self.assertEqual(self.asked[-1], ("se_p1_none", (2, "RUNNING")))
        self.assertEqual((s3.ledger("se_p1_none")["status"], len(seen)), ("DONE", 1))
        #  cut in the middle of a reading: the claims go back to the lanes
        again = rr.Reader(self.run_, self.top / "second", 1, True, way=lambda folder: (None, None, rn, s3))
        said(again.look, True)
        self.assertEqual(list(again.mine), ["am_s101_c8_se"])
        again.end("am_s101_c8_se", "CUT")
        self.assertEqual((s3.stands(self.p, "am_s101_c8_se", None), s3.ledger("am_s101_c8_se")["status"]), ((3, "CUT"), "CUT"))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(s3.pick(self.p, "2", {})[:3:2], ("TAKE", 4))

    def test_are_cards_at_work(self):
        r = self.reader
        said(r.look, True)
        self.assertTrue(r.cards_work())                                                  # no queue here, and a card gave a sign of life just now
        os.utime(s3.CLAIMS / "se_p1_none.1/beat", (1.0, 1.0))
        self.assertFalse(r.cards_work())
        with tempfile.TemporaryDirectory() as d:
            for words, want in (("echo 452455", True), ("true", False), ("exit 1", True)):
                (Path(d) / "squeue").write_text(f"#!/bin/sh\n{words}\n")
                os.chmod(Path(d) / "squeue", 0o755)
                before = os.environ["PATH"]
                os.environ["PATH"] = f"{d}:{before}"
                try:
                    self.assertEqual(r.cards_work(), want, words)
                finally:
                    os.environ["PATH"] = before

    def test_every_state_its_own_process_and_one_that_fails(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            script = Path(d) / "one.py"
            script.write_text("import json, sys, time\nf, t = sys.argv[2:4]\nif 'bad' in f:\n    sys.exit('NOT_READ: of the test')\ntime.sleep(0.3)\njson.dump(dict(contacts=dict(coverage=1.0), flow=dict(SE=dict(f_z=f[-5]))), open(t, 'w'))\n")
            (Path(d) / "voxels.json").write_text('{"SE": 0.1}')
            before, rr.__file__ = rr.__file__, str(script)
            try:
                got = rr.answers({k: Path(d) / f"{k}.npz" for k in ("1", "bad", "2")}, 2, lambda: calls.append(1))
            finally:
                rr.__file__ = before
        self.assertEqual({k: q["flow"]["SE"] for k, q in got.items()}, {"1": dict(f_z="1"), "2": dict(f_z="2"), "bad": dict(not_read=dict(all="NOT_READ: of the test"))})
        self.assertEqual(got["bad"]["contacts"], dict(not_read="NOT_READ: of the test"))
        self.assertGreater(len(calls), 1)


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

    def read_again(self, top, run, p):
        """The second reading (suyoung_3d_stage5_reread.py): the same numbers where no point was left behind; nearly the same where some were; and the whole reading of a run whose reading broke down."""
        import numpy as np
        again = lambda old, new: subprocess.run([sys.executable, "-B", str(ROOT / "scripts/suyoung_3d_stage5_reread.py"), str(old), str(new)], capture_output=True, text=True, timeout=3000)
        kept = lambda q: {k: q[k] for k in ("contacts", "area_um2", "coverage", "flow", "inner_pct", "height_um")}
        def near(a, b, at=""):                                                               # the marks are kept in single precision
            if isinstance(a, dict):
                self.assertEqual(sorted(a), sorted(b), at)
                return [near(a[k], b[k], f"{at}/{k}") for k in a]
            if isinstance(a, list):
                self.assertEqual(len(a), len(b), at)
                return [near(x, y, f"{at}[{i}]") for i, (x, y) in enumerate(zip(a, b))]
            self.assertAlmostEqual(a, b, delta=1e-6 + 2e-4 * abs(b), msg=at) if isinstance(a, float) else self.assertEqual(a, b, at)
        files = lambda where: {str(f): (f.stat().st_mtime_ns, f.stat().st_size) for f in where.rglob("*") if f.is_file()}
        said, before = again(run, top / "again"), files(run)
        self.assertEqual(said.returncode, 0, said.stdout + said.stderr)
        self.assertIn("READ 3 of 3", said.stdout)
        first = {q["run"]: json.loads((run / f"out/readings/{q['run']}.json").read_text()) for q in p["walk"]["runs"]}
        for name, was in first.items():
            now = json.loads((top / f"again/out/readings/{name}.json").read_text())
            near([kept(q) for q in [now["start"], *now["stops"]]], [kept(q) for q in [was["start"], *was["stops"]]], name)
            self.assertEqual([q["left_behind"] for q in [now["start"], *now["stops"]]], [0] * (len(was["stops"]) + 1))
        self.assertEqual(files(run), before)                                                 # the folder of the runs was only read
        self.assertIn("READ 3 of 3", again(run, top / "again").stdout)
        #  some points left behind, far above the bed
        lost = top / "lost"
        shutil.copytree(run, lost)
        f = lost / "out/marks/se_p1_energy.start.npz"
        with np.load(f) as v:
            mx, more = v["mx"].copy(), {k: v[k] for k in v.files if k != "mx"}
        mx[[7, 60], 2] += 0.3
        np.savez(f, mx=mx, **more)
        said = again(lost, top / "again2")
        now, was = json.loads((top / "again2/out/readings/se_p1_energy.json").read_text())["start"], first["se_p1_energy"]["start"]
        self.assertEqual((now["left_behind"], now["contacts"]), (2, was["contacts"]))
        self.assertAlmostEqual(now["area_um2"]["SE-SE"] / was["area_um2"]["SE-SE"], 1.0, delta=0.05)
        #  a run whose reading broke down after the opening (the ties before it were still read): its states are there
        broken = top / "broken"
        shutil.copytree(run, broken, ignore=shutil.ignore_patterns("out"))
        plan = copy.deepcopy(p)
        plan["walk"]["runs"] = p["walk"]["runs"][:1]
        reader = broken / "code/scripts/suyoung_3d_contact_area.py"
        good = reader.read_text()
        reader.write_text(good.replace("def read(points_um", "def read(*a, **k):\n    import sys\n    if sys._getframe(1).f_code.co_name == 'contacts_of':\n        raise ValueError('NOT_READ: of the test')\n    return read_(*a, **k)\n\n\ndef read_(points_um"))
        plan["code"]["files"]["scripts/suyoung_3d_contact_area.py"] = hashlib.sha256(reader.read_bytes()).hexdigest()          # the door looks at every file
        (broken / "plan.json").write_text(m.b3.plan_text(plan), encoding="utf-8")
        lane = subprocess.run([sys.executable, "-B", "s3_run.py", "lane", "1"], cwd=broken, capture_output=True, text=True, timeout=3000)
        rec = json.loads((broken / "out/runs/se_p1_energy.json").read_text())
        self.assertEqual((rec["status"], (broken / "out/readings/se_p1_energy.json").is_file()), ("CRASHED", False), lane.stdout + lane.stderr)
        self.assertIn("NOT_READ: of the test", rec["why"])
        self.assertGreater(len(list((broken / "out/beds").glob("se_p1_energy.*.npz"))), 2)
        said = again(broken, top / "again3")
        self.assertIn("READ 1 of 1", said.stdout, said.stdout + said.stderr)
        now, was = json.loads((top / "again3/out/readings/se_p1_energy.json").read_text()), first["se_p1_energy"]
        near([kept(q) for q in [now["start"], *now["stops"]]], [kept(q) for q in [was["start"], *was["stops"]]])
        self.assertEqual([q["stretch_pct"] for q in now["stops"]], [q["stretch_pct"] for q in was["stops"]])
        self.beside_a_lane(top, run, p, first, near, kept, good)

    def beside_a_lane(self, top, run, p, first, near, kept, good):
        """A card lane whose reading would never end, and the reading lane beside it: every run is taken over as soon as it is open, the lane goes on to the next, and all comes out as before."""
        both = top / "both"
        shutil.copytree(run, both, ignore=shutil.ignore_patterns("out"))
        plan, reader = copy.deepcopy(p), both / "code/scripts/suyoung_3d_contact_area.py"
        reader.write_text(good.replace("def read(points_um", "def read(*a, **k):\n    import sys, time\n    if sys._getframe(1).f_code.co_name == 'contacts_of':\n        time.sleep(3000)\n    return read_(*a, **k)\n\n\ndef read_(points_um"))
        plan["code"]["files"]["scripts/suyoung_3d_contact_area.py"] = hashlib.sha256(reader.read_bytes()).hexdigest()
        (both / "plan.json").write_text(m.b3.plan_text(plan), encoding="utf-8")
        with open(top / "lane.txt", "w") as a, open(top / "reader.txt", "w") as b:
            lane = subprocess.Popen([sys.executable, "-B", "s3_run.py", "lane", "1"], cwd=both, stdout=a, stderr=subprocess.STDOUT)
            try:
                while not (both / "out/claims/se_p1_energy.1").exists() and lane.poll() is None:
                    time.sleep(0.2)
                staying = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/suyoung_3d_stage5_reread.py"), str(both), str(top / "stay"), "--at-once", "2", "--stay"], stdout=b, stderr=subprocess.STDOUT, timeout=3000)
                self.assertEqual(lane.wait(60), 0)                                       # it had let go of every run; otherwise it would sleep
            finally:
                lane.kill()
        told, text = (top / "lane.txt").read_text(), (top / "reader.txt").read_text()
        self.assertEqual(staying.returncode, 0, text)
        self.assertEqual(told.count("another lane has taken it over"), 3, told)
        self.assertEqual(text.count("taken over for its reading (claim 2)"), 3, text)
        self.assertIn("READ 3 of 3 · out/readings · 끝", text)
        for name, was in first.items():
            now = json.loads((both / f"out/readings/{name}.json").read_text())
            near([kept(q) for q in [now["start"], *now["stops"]]], [kept(q) for q in [was["start"], *was["stops"]]], name)
            self.assertEqual([q["stretch_pct"] for q in now["stops"]], [q["stretch_pct"] for q in was["stops"]])
            self.assertEqual((sorted(f.name for f in (both / "out/marks").glob(f"{name}.*")), (both / f"out/curves/{name}.csv").read_text().count("\n")),
                             (sorted(f.name for f in (run / "out/marks").glob(f"{name}.*")), (run / f"out/curves/{name}.csv").read_text().count("\n")))
            self.assertGreater(len(list((both / "out/beds").glob(f"{name}.*.npz"))), 2)  # the states stay
        go = lambda *a: subprocess.run([sys.executable, "-B", "s3_run.py", *a], cwd=both, capture_output=True, text=True, timeout=600)
        self.assertIn("더 시작할 런이 없다", go("status").stdout)
        self.assertIn("끝:", go("pack", str(both / "r.tgz")).stdout)

    def test_a_lane_from_the_door_to_the_tar_file(self):
        with tempfile.TemporaryDirectory() as d:
            top = Path(d)
            with contextlib.redirect_stdout(io.StringIO()):
                kinds = {stage: self.old(top, stage) for stage in (3, 4)}
            before = {str(f): (f.stat().st_mtime_ns, f.stat().st_size) for f in top.rglob("*") if f.is_file()}
            run, p = top / m.RUN_FOLDER, copy.deepcopy(m.plan())
            p["card_tests"], p["flow"] = dict(p["card_tests"], where="cpu1", tests=1, names=["Guard"]), dict(voxel_um=dict(SE=0.125, AM=0.25), at_once=2)
            p.update(arch="cpu", threads=1, memory_mib=0, disk_gb=0, pool_gb=1, list_fraction=0.3, cut_um=0.3, state_every_steps=300, pace=dict(beat_s=0.5, poll_s=1.0, lost_s=20.0), release=dict(stops_gpa=[0.1, 0.03], fold_steps=400, rest_steps=400,
                     free_mach=0.002, firm=0.3, mean_frames=2, softer=0.0), quiet=dict(load=9.0, load_mpa=900.0, drift=1.0))                    # too little room for the lists on purpose
            runs = {q["run"]: q for q in p["walk"]["runs"]}
            p["walk"]["runs"] = [dict(runs["se_p1_energy"], expect=kinds[3]), dict(runs["se_p1_never"], run="se_p1_se", arm="se", damp=0.0, expect=kinds[3]), dict(runs["am_s101_c8_never"], expect=kinds[4])]
            # in the tiny composite no SE touches SE: the arm that ties only them is tried on SE alone, and without damping: that one ends at its last stop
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
            for name in ("se_p1_energy", "se_p1_se", "am_s101_c8_never"):
                q = json.loads((run / f"out/readings/{name}.json").read_text())
                n = 2 if name == "se_p1_se" else 3
                self.assertEqual([s["stop"] for s in q["stops"]], [100.0, 30.0, "free"][:n])
                rise = [s["rise_pct"] for s in q["stops"]]
                self.assertTrue(0.0 < rise[0] < rise[-1] < 60.0, rise)
                self.assertEqual([sorted(s["stretch_pct"]) for s in q["stops"]], [["SE", "inside"] if name.startswith("se") else ["AM", "SE", "inside"]] * n)
                self.assertGreater(sum(q["start"]["contacts"].values()), 0)
                self.assertGreater(q["ties"]["tied_points"], 0)
                self.assertEqual(len(q["stops"][0]["side_in_mpa"]), 1 if name.startswith("se") else 2)
                self.assertGreater(q["stops"][-1]["inner_pct"], q["start"]["inner_pct"])
                self.assertEqual(len(list((run / "out/marks").glob(f"{name}.*.npz"))), n + 1)
                flows = [s["flow"] for s in [q["start"], *q["stops"]]]
                self.assertEqual([sorted(s) for s in flows], [["SE"] if name.startswith("se") else ["AM", "SE"]] * (n + 1))
                self.assertGreater(flows[0]["SE"]["part_inside"], 0.02)
                self.assertEqual({s["SE"]["f_z_inside"] >= 0.0 for s in flows}, {True})
            self.assertEqual([f.name for f in (run / "out/beds").glob("*.npz")] + [f.name for f in (run / "out/flow").rglob("*")], [])            # the states are gone
            self.assertEqual({str(f): (f.stat().st_mtime_ns, f.stat().st_size) for f in top.rglob("*") if f.is_file() and m.RUN_FOLDER not in str(f)}, before)      # the old folders were only read
            told = go("status").stdout
            self.assertIn("순수 전해질 p1 · 0.28 J/m²   안쪽 늘어남 100 MPa", told)
            self.assertIn("더 시작할 런이 없다", told)
            self.read_again(top, run, p)
            packed = go("pack", str(run / "r.tgz"))
            self.assertEqual(packed.returncode, 0, packed.stdout + packed.stderr)
            with tarfile.open(run / "r.tgz") as tf:
                names = tf.getnames()
            self.assertTrue({"out/readings/se_p1_energy.json", "out/readings/se_p1_se.json", "out/readings/am_s101_c8_never.json", "MANIFEST.json"} <= set(names), names)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
