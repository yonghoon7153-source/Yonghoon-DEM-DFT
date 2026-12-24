#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 v8 의 시작 · 상태 · 모으기 · 판정 · 요청자 표 · 등록 글의 시험 — LAMMPS 없이.

    python3 scripts/test_req04_v8_run.py              # 전부
    python3 scripts/test_req04_v8_run.py --selftest   # 같은 것 (등재 진입점)

침대를 누르는 자리에는 지어낸 침대를 써넣는 대역이 들어간다 (자리 · 접촉은 기하로 앞뒤가 맞다).  등록한 시드로는 아무것도 누르지 않는다.
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import math
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import req04_f0_runner as R  # noqa: E402
import req04_v8_judge as J  # noqa: E402
import req04_v8_press as P  # noqa: E402
import req04_v8_run as V  # noqa: E402
import req04_v8_table as T  # noqa: E402
import req04_weak_boundary as wb  # noqa: E402

ROOT = _HERE.parent
FAKE_LMP = """#!{py}
import sys
print("Large-scale Atomic/Molecular Massively Parallel Simulator - {version}\\n\\nInstalled packages:\\n\\n{packages}\\n\\n")
"""


def fake_lmp(folder, version=R.PIN_VERSION, packages="BPM GRANULAR MOLECULE"):
    p = Path(folder) / "lmp_fake"
    p.write_text(FAKE_LMP.format(py=sys.executable, version=version, packages=packages), encoding="utf-8")
    p.chmod(0o755)
    return str(p)


def made_up_state(seed, N, L, H):
    """서로 0.45 µm 보다 가깝지 않은 구들과, 겹친 쌍 모두의 접촉 (넓이 = 두 구가 만나는 원)."""
    rng, s = random.Random(seed), {}
    while len(s) < N:
        q = (rng.random() * L, rng.random() * L, 0.3 + rng.random() * (H - 0.6))
        if all(math.dist(R.minimum_image(tuple(q[k] - o[k] for k in range(3)), L, L), (0.0, 0.0, 0.0)) > 0.45 for o in s.values()):
            s[len(s) + 1] = q + (0.5 + 0.02 * rng.random(),)
    con = []
    for i in s:
        for j in s:
            if i < j:
                d = R._norm(R.minimum_image(tuple(s[j][k] - s[i][k] for k in range(3)), L, L))
                if d < s[i][3] + s[j][3]:
                    h = (d * d + s[i][3] ** 2 - s[j][3] ** 2) / (2.0 * d)
                    con.append((i, j, d, 1.0, math.pi * max(0.0, s[i][3] ** 2 - h * h)))
    return s, con


def stand_in(ctx, folder, seed, stops, stages=None, damp_like=None):
    """`press_bed` 의 대역: 같은 이름 · 같은 꼴의 파일을 남긴다.  이름표는 폴더에서 읽는다."""
    if ctx.case == "registered":
        raise RuntimeError("시험에서는 등록 묶음을 지어내지도 않는다")
    num, L, label = ctx.num, ctx.num["L_um"], Path(folder).parent.name
    d = R.derive(num, 400)
    (folder / "S0").mkdir()
    start = dict(enumerate(R.s0_positions(seed, num["N"], L, d["H0_um"], num["R0_um"] * 1.01), 1))
    R.write_text(folder / "S0" / "start.data", R.atoms_data(f"f0 S0 start seed {seed}", start, num["R0_um"] * 1.01, num["rho"], L, d["H0_um"]))
    book, step, W, holds, states = R.RecordFile(folder / "records.tsv", R.RECORD_COLUMNS), 0, 0.0, [], []
    time.sleep(float(os.environ.get("V8_TEST_SLOW", "0")))
    for target, v in P.plan(stops):
        if os.environ.get("V8_TEST_CUT") == label and target > 100:
            os.kill(os.getpid(), signal.SIGKILL)
        if os.environ.get("V8_TEST_STOP") == label and target > 100:
            raise R.TechnicalStop("단계 상한에 닿았다 (지어낸 까닭)")
        H = num["N"] * d["V0_um3"] / (L * L) / (0.58 + 0.36 * target / 400.0)
        for k in range(3 + num["hold_S1_steps"] // num["record_every"] + 1):
            step += num["record_every"]
            held = k >= 3
            W += 10.0
            book.add(R._row(R.BedState(step, H, target * (0.995 if held else 0.3 * (k + 1)), target, (target, target, target), 1e-4, 0.0), ("hold" if held else "press") + f"_{target:g}", -v, W))
        s, con = made_up_state(seed * 1000 + int(target), num["N"], L, H)
        hold = {"P_MPa": target, "n_records": 201, "n_expected": 201, "P_min_MPa": 0.995 * target, "P_max_MPa": 0.995 * target, "KE_over_W_last": 1e-5, "in_band": True, "quiet": True}
        st = {"P_MPa": target, "seed": seed, "step": step, "L_um": L, "H_um": H, "P_top_MPa": target, "P_bot_MPa": target, "p_vir_xx_yy_zz_MPa": [target] * 3, "hold": hold, "density_mass": 0.7,
              "density_union": {"phi": 0.69, "standard_error": 0.001}, "max_side_overlap_over_R": 0.5, "n_push": len(con)}
        P.write_state(folder, target, s, con, st)
        holds.append(hold)
        states.append(st)
    book.close()
    out = {"holds": holds, "states": states, "S0": {"seed": seed}, "seconds_at_stop": {}, "peak_gb": 0.02, "steps": step, "W_comp_fJ": W}
    R.write_json(folder / "press.json", out)
    return out


STAND_IN_MAIN = """import sys
sys.path.insert(0, {scripts!r})
import req04_v8_press, req04_v8_run, test_req04_v8_run
req04_v8_press.press_bed = test_req04_v8_run.stand_in
req04_v8_run.SELF = [sys.executable, "-B", __file__]
sys.exit(req04_v8_run.main(sys.argv[1:]))
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.tmp, self.out = Path(self.t.name), Path(self.t.name) / "out"
        self.lmp = fake_lmp(self.t.name)
        self.prog = self.tmp / "v8_standin.py"
        self.prog.write_text(STAND_IN_MAIN.format(scripts=str(_HERE)), encoding="utf-8")

    def go(self, *words, **env):
        e = {k: v for k, v in os.environ.items() if not k.startswith("V8_TEST_")}
        p = subprocess.run([sys.executable, "-B", str(self.prog)] + [str(w) for w in words], env=dict(e, **env), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True, timeout=300)
        return p.returncode, p.stdout

    def rehearse(self, *more, **env):
        return self.go("all", "--rehearsal", "200:3", "--lmp", self.lmp, "--out", self.out, "--workers", 2, *more, **env)

    def tries(self):
        return sorted(p.parent.name + "/" + p.name for p in (self.out / "beds").glob("*/try*"))


class Pool(Base):
    def test_all_beds_then_status_then_one_file(self):
        rc, text = self.rehearse()
        self.assertEqual(rc, 0, text)
        self.assertEqual(len(self.tries()), 3)
        rc, text = self.go("status", "--out", self.out)
        self.assertIn("다 끝났다", text.split("\n")[0])
        rc, text = self.go("collect", "--out", self.out)
        self.assertEqual(rc, 0, text)
        self.assertIn("완결", text)
        self.assertIn("연습", text)
        tar, = self.tmp.glob("req04_v8_result_*.tar.gz")
        self.assertIn(R.sha256(tar), text)
        with tarfile.open(tar) as z:
            names = z.getnames()
            sums = {ln.split("  ", 1)[1]: ln.split("  ", 1)[0] for ln in z.extractfile("req04_v8/SHA256SUMS").read().decode().splitlines()}
            import hashlib
            for n in names:
                if n != "req04_v8/SHA256SUMS":
                    self.assertEqual(sums[n[len("req04_v8/"):]], hashlib.sha256(z.extractfile(n).read()).hexdigest(), n)
        self.assertEqual(sum(n.endswith("_atoms.tsv") for n in names), 3 * 6)
        self.assertTrue({"req04_v8/verdict.json", "req04_v8/table.csv", "req04_v8/summary.csv"} <= set(names))
        with contextlib.redirect_stdout(io.StringIO()) as o:                             # 받은 쪽: 파일 하나로 처음부터 다시 센다
            self.assertEqual(J.main([str(tar), "--rehearsal", "200:3", "--write", str(self.tmp / "again")]), 0)
        self.assertIn("완결", o.getvalue())
        with tarfile.open(tar) as z:
            for n in ("table.csv", "summary.csv", "verdict.json"):
                self.assertEqual(z.extractfile("req04_v8/" + n).read(), (self.tmp / "again" / n).read_bytes(), n)
        rc, text = self.rehearse()                                                       # 다시 쳐도 끝난 침대는 다시 누르지 않는다
        self.assertEqual((rc, len(self.tries())), (0, 3), text)

    def test_a_cut_bed_starts_again_and_the_others_do_not(self):
        cut = V.rehearsal_case("200:3").beds[1][0]
        rc, text = self.rehearse(V8_TEST_CUT=cut)
        self.assertEqual(rc, 1, text)
        rc, text = self.go("status", "--out", self.out)
        self.assertIn("끊긴 침대 1", text.split("\n")[0])
        self.assertIn("start 줄을 다시", text)
        rc, text = self.go("collect", "--out", self.out)
        self.assertEqual(rc, 1, text)
        self.assertIn("미완", text)
        with tarfile.open(next(self.tmp.glob("req04_v8_result_*.tar.gz"))) as z:
            names = z.getnames()
        self.assertIn("req04_v8/verdict.json", names)
        self.assertFalse([n for n in names if n.endswith(".csv")])                        # 표는 완결일 때만
        rc, text = self.rehearse()
        self.assertEqual(rc, 0, text)
        self.assertEqual([x for x in self.tries() if "try2" in x], [cut + "/try2"])
        self.assertEqual(len(self.tries()), 4)

    def test_a_technical_stop_is_told_and_not_repeated(self):
        bad = V.rehearsal_case("200:3").beds[0][0]
        rc, text = self.rehearse(V8_TEST_STOP=bad)
        self.assertEqual(rc, 1, text)
        rc, text = self.go("status", "--out", self.out)
        self.assertIn("단계 상한", text)
        rc, text = self.rehearse()
        self.assertEqual((rc, len(self.tries())), (1, 3), text)                           # 스스로 다시 하지 않는다 · 넘어간 척도 하지 않는다
        rc, text = self.go("collect", "--out", self.out)
        self.assertEqual(rc, 1)
        self.assertIn("보류", text)
        self.assertIn("단계 상한", text)

    def test_status_while_running_and_no_second_start(self):
        e = dict(os.environ, V8_TEST_SLOW="6")
        p = subprocess.Popen([sys.executable, "-B", str(self.prog), "all", "--rehearsal", "200:3", "--lmp", self.lmp, "--out", str(self.out), "--workers", "2"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            for _ in range(60):
                time.sleep(0.25)
                if len(list((self.out / "beds").glob("*/try1"))) == 2:
                    break
            time.sleep(0.5)
            rc, text = self.go("status", "--out", self.out)
            self.assertIn("도는 중", text.split("\n")[0])
            self.assertIn("남은 시간", text)
            self.assertEqual(sum(ln.endswith("기다림") for ln in text.split("\n")), 1, text)
            rc, text = self.rehearse()
            self.assertEqual(rc, 2, text)
            self.assertIn("이미 도는 중", text)
            rc, text = self.go("collect", "--out", self.out)
            self.assertEqual(rc, 2, text)
            rc, text = self.go("stop", "--out", self.out)                               # 멈추고 싶을 때: 도는 침대만 끊긴다
            self.assertEqual(rc, 0, text)
            p.wait(timeout=20)
        finally:
            if p.poll() is None:
                p.kill()
        rc, text = self.go("status", "--out", self.out)
        self.assertIn("끊긴 침대 2", text.split("\n")[0])

    def test_a_bundle_cannot_write_outside_its_folder(self):
        for name, kind in (("../evil.txt", tarfile.REGTYPE), ("/evil.txt", tarfile.REGTYPE), ("req04_v8/link", tarfile.SYMTYPE)):
            tar = self.tmp / "bad.tar.gz"
            with tarfile.open(tar, "w:gz") as z:
                m = tarfile.TarInfo(name)
                m.type, m.linkname = kind, "/etc/passwd" if kind == tarfile.SYMTYPE else ""
                z.addfile(m, io.BytesIO(b""))
            with contextlib.redirect_stderr(io.StringIO()) as e:
                self.assertEqual(J.main([str(tar), "--rehearsal", "200:3"]), 2, name)
            self.assertIn("받지 않는 이름", e.getvalue())
        self.assertFalse((self.tmp.parent / "evil.txt").exists())

    def test_beds_outlive_a_dead_launcher(self):
        """시작한 프로그램만 죽으면 도는 침대는 계속 돈다: 그동안 새로 시작하지 않고 · status 가 그렇게 말하고 · stop 은 남은 침대를 멈춘다."""
        p = subprocess.Popen([sys.executable, "-B", str(self.prog), "all", "--rehearsal", "200:3", "--lmp", self.lmp, "--out", str(self.out), "--workers", "2"], env=dict(os.environ, V8_TEST_SLOW="12"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            time.sleep(0.25)
            if len(list((self.out / "beds").glob("*/try1"))) == 2:
                break
        p.kill()
        p.wait()
        rc, text = self.go("status", "--out", self.out)
        self.assertIn("도는 중", text.split("\n")[0])
        self.assertIn("시작한 프로그램이 죽었다", text)
        rc, text = self.rehearse()
        self.assertEqual(rc, 2, text)
        rc, text = self.go("stop", "--out", self.out)
        self.assertEqual(rc, 0, text)
        self.assertFalse(V.is_running(self.out))
        rc, text = self.go("status", "--out", self.out)
        self.assertIn("끊긴 침대 2", text.split("\n")[0])

    def test_stop_never_touches_another_program(self):
        """재부팅 뒤 같은 번호를 다른 프로그램이 쓰고 있어도 건드리지 않는다."""
        other = subprocess.Popen(["sleep", "60"])
        self.addCleanup(other.wait)
        self.addCleanup(other.kill)
        self.out.mkdir()
        R.write_json(self.out / "now.json", {"rehearsal": "200:3", "pid": other.pid, "workers": 2, "active": {"practice1": other.pid}, "waiting": []})
        lock = V.Lock(self.out)
        self.assertTrue(lock.take())
        self.addCleanup(os.close, lock.fd)
        keep = V.time.sleep
        self.addCleanup(setattr, V.time, "sleep", keep)
        V.time.sleep = lambda s: None
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(V.stop_all(self.out), 1)
        self.assertIsNone(other.poll())

    def test_registered_run_needs_go_and_seal(self):
        """GO 글 · 봉인 목록이 없거나 틀리면 폴더도 만들지 않는다 · 등록 시드는 이 시험에서 한 번도 눌리지 않는다."""
        seal = self.tmp / "seal.txt"
        good = "".join(f"{R.sha256(ROOT / f)}  {f}\n" for f in V.SEALED_FILES)
        for go, body in ((None, good), ("GO", good), ("1저자 GO 2026-13-01", good), ("1저자 GO 2026-12-24", None), ("1저자 GO 2026-12-24", good.replace("a", "b", 1) if "a" in good[:64] else "0" + good[1:]),
                         ("1저자 GO 2026-12-24", "\n".join(good.splitlines()[1:]) + "\n"), ("1저자 GO 2026-12-24", "")):
            if seal.exists():
                seal.unlink()
            if body is not None:
                seal.write_text(body, encoding="utf-8")
            rc, text = self.go("all", "--lmp", self.lmp, "--out", self.out, "--workers", 1, "--seal", seal, *(["--go", go] if go else []))
            self.assertEqual(rc, 2, text)
            self.assertIn("거부", text)
            self.assertFalse(self.out.exists())
        seal.write_text(good, encoding="utf-8")
        self.assertEqual(V.need_seal(seal), {f: R.sha256(ROOT / f) for f in V.SEALED_FILES})

    def test_another_lammps_is_refused_before_any_bed(self):
        for kw in ({"version": "22 Jul 2025"}, {"packages": "BPM MOLECULE"}):
            lmp = fake_lmp(self.t.name, **kw)
            rc, text = self.go("all", "--rehearsal", "200:3", "--lmp", lmp, "--out", self.out, "--workers", 1)
            self.assertEqual(rc, 2, text)
            self.assertFalse(self.out.exists())


class Collect(Base):
    """모으다가 끊겨도 다시 모을 수 있고 · 끊긴 자리에서 보낼 파일처럼 보이는 것이 남지 않는다."""

    def setUp(self):
        super().setUp()
        rc, text = self.go("all", "--rehearsal", "200:1", "--lmp", self.lmp, "--out", self.out, "--workers", 1)
        self.assertEqual(rc, 0, text)

    def collected(self):
        with contextlib.redirect_stdout(io.StringIO()) as o, contextlib.redirect_stderr(io.StringIO()) as e:
            rc = V.main(["collect", "--out", str(self.out)])
        return rc, o.getvalue() + e.getvalue()

    def test_again_after_a_cut_anywhere(self):
        class Cut(BaseException):
            pass

        def cut(*a, **k):
            raise Cut()
        for owner, name in ((J, "write_result"), (V.shutil, "copyfile"), (V.tarfile, "open"), (V.os, "replace")):
            keep = getattr(owner, name)
            setattr(owner, name, cut)
            try:
                with self.assertRaises(Cut), contextlib.redirect_stdout(io.StringIO()):
                    V.collect(self.out)
            finally:
                setattr(owner, name, keep)
            self.assertEqual([p.name for p in self.tmp.glob("req04_v8_result_*")], [], name)          # 보낼 파일 이름은 다 된 것에만
        rc, text = self.collected()
        self.assertEqual(rc, 0, text)
        first, = self.tmp.glob("req04_v8_result_*")
        self.assertEqual(first.name, "req04_v8_result_1.tar.gz")
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir() if "collecting" in p.name), [])
        rc, text = self.collected()                                                       # 한 번 더 = 다음 번호 · 같은 바이트
        self.assertEqual(rc, 0, text)
        self.assertEqual(R.sha256(first), R.sha256(self.tmp / "req04_v8_result_2.tar.gz"))

    def test_a_copied_file_does_not_stop_it(self):
        """옆에 사본 (이름이 조금 다른 파일) 이 있어도 모은다 · 번호는 우리 이름의 파일만 보고 정하고 · 사본은 건드리지 않는다."""
        beside = ("req04_v8_result_7.tar.gz", "req04_v8_result_7 - Copy.tar.gz", "req04_v8_result_.tar.gz", "req04_v8_result_9 (1).tar.gz", "req04_v8_result_40.tar.gz.bak")
        for name in beside:
            (self.tmp / name).write_text(name, encoding="utf-8")
        rc, text = self.collected()
        self.assertEqual(rc, 0, text)
        self.assertGreater((self.tmp / "req04_v8_result_8.tar.gz").stat().st_size, 1000)
        for name in beside:
            self.assertEqual((self.tmp / name).read_text(encoding="utf-8"), name)

    def test_one_collection_at_a_time(self):
        lock = V.Lock(self.out, ".collect")
        self.assertTrue(lock.take())
        rc, text = self.collected()
        os.close(lock.fd)
        self.assertEqual(rc, 2, text)
        self.assertIn("이미 모으는 중", text)
        self.assertEqual(self.collected()[0], 0)


class Plan(unittest.TestCase):
    def test_a_half_written_record_is_skipped(self):
        """status 가 읽는 순간 마지막 줄이 쓰이는 중일 수 있다 → 온전한 마지막 줄을 쓴다."""
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "records.tsv"
            for text, want in (("step\tphase\tP_top_MPa\n100\tpress_9\t1.5\n200\tpress_9\t2.", "1.5"), ("step\tphase\tP_top_MPa\n100\tpress_9\t1.5\n200\n", None), ("step\tphase\tP_top_MPa\n", None), ("step\tph", None), ("", None)):
                p.write_text(text, encoding="utf-8")
                self.assertEqual(V._where(Path(t))[2].get("P_top_MPa"), want, text)
            p.unlink()
            self.assertEqual(V._where(Path(t))[2], {})

    def test_nine_registered_beds(self):
        c = V.registered_case()
        self.assertEqual((c.N, c.L_um, c.stops, c.extra), (2112, 12.0, (10, 100, 400), (30, 200, 300)))
        self.assertEqual([s for _, s in c.beds], [R.seed_for(p, k) for p in (10, 100, 400) for k in (1, 2, 3)])
        self.assertEqual(len({b for b, _ in c.beds}), 9)

    def test_rehearsal_touches_nothing_registered(self):
        for word in ("200:3", "2112:1"):
            c = V.rehearsal_case(word)
            self.assertFalse({s for _, s in c.beds} & P.sealed_seeds())
            self.assertFalse(set(c.stops + c.extra) & {10, 30, 100, 200, 300, 400})
        for bad in ("", "200", "300:2", "200:0", "200:9", "x:1"):
            with self.assertRaises(R.Refuse, msg=bad):
                V.rehearsal_case(bad)

    def test_workers(self):
        """코어 − 2 · 많아야 아홉 · 적어도 하나."""
        self.assertEqual([V.workers_for(c) for c in (1, 2, 3, 4, 8, 11, 12, 16, 64)], [1, 1, 1, 2, 6, 9, 9, 9, 9])

    def test_time_estimate(self):
        """멈춤마다 걸음 · 시간이 늘기만 하고 · 등록 침대 하나가 1–1.5 시간 · 반쯤 온 침대는 지난 시간으로 남은 시간을 말한다."""
        curve = V.expected(V.registered_case())
        self.assertEqual([c[0] for c in curve], [10, 30, 100, 200, 300, 400])
        self.assertTrue(all(b[1] > a[1] and b[2] > a[2] for a, b in zip(curve, curve[1:])))
        self.assertTrue(3600 < curve[-1][2] < 5400)
        total = curve[-1][2]
        self.assertEqual(V.fraction(curve, 10, 0), 0.0)
        half = V.fraction(curve, 100, 0.5 * (curve[2][1] - curve[1][1]))                       # 30 → 100 MPa 단계의 가운데
        self.assertAlmostEqual(half, 0.5 * (curve[1][2] + curve[2][2]) / total, places=12)
        self.assertAlmostEqual(V.seconds_left(curve, half, 1000.0), 1000.0 * (1 - half) / half, places=6)

    def test_a_slow_stage_is_not_the_end(self):
        """어떤 단계가 어림보다 몇 배 오래 걸려도, 남은 단계의 몫은 남아 있다 (등록 크기 연습에서 '95 % · 3 분' 이라 하고 25 분을 더 돌았다)."""
        curve = V.expected(V.registered_case())
        total = curve[-1][2]
        for (stop, _, end), before in zip(curve, [0.0] + [c[2] for c in curve]):
            f = V.fraction(curve, stop, 10 ** 9)
            self.assertLess(f, end / total)
            self.assertGreater(f, before / total)

    def test_where_a_bed_is(self):
        with tempfile.TemporaryDirectory() as t:
            rows = [(100, "press_10"), (200, "hold_10"), (300, "hold_10"), (400, "press_30"), (500, "press_30")]
            R.write_text(Path(t) / "records.tsv", "step\tphase\tP_top_MPa\n" + "".join(f"{s}\t{p}\t1.0\n" for s, p in rows) + "600\tpress_30\t1.")
            self.assertEqual(V._where(Path(t))[:2], (30, 200))
            self.assertEqual(V._where(Path(t))[2]["step"], "500")
        self.assertEqual(V._where(Path("/nonexistent")), (None, 0, {}))
        self.assertEqual(V.queue_left([100.0, 300.0], 3, 200.0, 2), 500.0)                   # 100 → 300 → 500 · 300 → 500
        self.assertEqual(V.queue_left([], 9, 100.0, 4), 300.0)


_REAL_FACES, _SEEN = P.faces_of, {}


def remembered_faces(folder, stop, *a, **k):
    """같은 내용의 상태 파일이면 면을 다시 세지 않는다 (시험을 빠르게 할 뿐 — 바뀐 파일은 늘 새로 센다)."""
    names = [Path(folder) / f"P{int(stop):03d}_{w}" for w in ("atoms.tsv", "contacts.tsv", "state.json")]
    key = tuple(R.sha256(n) for n in names)
    if key not in _SEEN:
        _SEEN[key] = _REAL_FACES(folder, stop, *a, **k)
    return _SEEN[key]


class MadeBeds(Base):
    """침대 셋을 한 번 만들어 두고, 하나씩 망가뜨린 사본을 판정한다."""

    @classmethod
    def setUpClass(cls):
        P.faces_of = remembered_faces
        cls.keep = tempfile.TemporaryDirectory()
        home = Path(cls.keep.name)
        prog = home / "v8_standin.py"
        prog.write_text(STAND_IN_MAIN.format(scripts=str(_HERE)), encoding="utf-8")
        p = subprocess.run([sys.executable, "-B", str(prog), "all", "--rehearsal", "200:3", "--lmp", fake_lmp(home), "--out", str(home / "out"), "--workers", "2"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        assert p.returncode == 0, p.stdout
        cls.good, cls.case = home / "out", V.rehearsal_case("200:3")
        cls.first = cls.case.beds[0][0]

    @classmethod
    def tearDownClass(cls):
        P.faces_of = _REAL_FACES
        cls.keep.cleanup()

    def judged(self, hurt=None, reseal=True, only_first=True):
        """사본을 만들고 hurt(첫 침대 폴더) 로 고친 뒤 판정.  reseal = 고친 뒤 지문 목록도 새로 쓴다 (지문만으로 걸리는 것이 아님을 보이려고)."""
        out = self.tmp / "copy"
        shutil.rmtree(out, ignore_errors=True)
        shutil.copytree(self.good, out)
        folder = out / "beds" / self.first / "try1"
        if hurt:
            hurt(folder)
            if reseal and folder.exists():
                (folder / "SHA256SUMS").unlink()
                R.write_sums(folder)
        case = self.case._replace(beds=self.case.beds[:1]) if only_first else self.case
        return J.judge_set(out / "beds", case)

    @staticmethod
    def edit(name, change):
        def hurt(folder):
            p = folder / name
            d = json.loads(p.read_text(encoding="utf-8"))
            change(d)
            R.write_json(p, d)
        return hurt

    @staticmethod
    def records(change):
        def hurt(folder):
            p = folder / "records.tsv"
            rows = [ln.split("\t") for ln in p.read_text(encoding="utf-8").splitlines()]
            col = {n: k for k, n in enumerate(rows[0])}
            rows = [rows[0]] + [r for r in (change(dict(zip(rows[0], x))) for x in rows[1:]) for r in ([[r[n] for n in rows[0]]] if r else [])]
            assert col
            R.write_text(p, "\n".join("\t".join(r) for r in rows) + "\n")
        return hurt


class JudgeSet(MadeBeds):
    """끝맺음 = 완결 · 미완 · 보류 (까닭)."""

    def test_good_set_is_complete(self):
        v = self.judged(only_first=False)
        self.assertEqual((v["ending"], v["reasons"]), ("complete", []))
        self.assertEqual(v["physics_result"], False)
        self.assertEqual(v["label"], "DEVELOPMENT_DATA_ONLY")
        self.assertEqual(len(v["states"]), 3 * 6)

    def test_what_is_refused(self):
        """고친 자리마다 '보류' 와 그 까닭."""
        first = self.first
        later = self.case.stops[1]

        def other_start(folder):
            num = P.small_numbers(200, 5.0)
            H = R.derive(num, 400)["H0_um"]
            R.write_text(folder / "S0" / "start.data", R.atoms_data("f0 S0 start seed 5", dict(enumerate(R.s0_positions(5, 200, 5.0, H, 0.505), 1)), 0.505, 1.64, 5.0, H))
        for name, hurt, word in (
                ("다른 시드", self.edit("receipt.json", lambda d: d.update(seed=5)), "시드"),
                ("이름만 맞고 다른 시드에서 시작", other_start, "시드"),
                ("다른 LAMMPS 판", self.edit("receipt.json", lambda d: d["lammps"].update(version="22 Jul 2025")), "LAMMPS"),
                ("다른 도구", self.edit("receipt.json", lambda d: d["tools"].update({"scripts/req04_v8_faces.py": "0" * 64})), "도구"),
                ("도구 목록이 모자람", self.edit("receipt.json", lambda d: d["tools"].pop("scripts/req04_v8_faces.py")), "도구"),
                ("다른 숫자 (감쇠)", self.edit("receipt.json", lambda d: d["numbers"].update(eta_pg_per_us=820.0)), "숫자"),
                ("다른 멈춤", self.edit("receipt.json", lambda d: d["numbers"].update(stops_MPa=[9, 90])), "숫자"),
                ("유지 가운데 대역을 벗어남", self.records(lambda r: dict(r, P_top_MPa=str(0.98 * later)) if r["phase"] == f"hold_{later}" and int(r["step"]) % 5000 == 0 else r), "가라앉지"),
                ("유지 기록이 모자람", self.records(lambda r: None if r["phase"] == f"hold_{later}" and int(r["step"]) % 700 == 0 else r), "가라앉지"),
                ("유지 끝에 아직 움직임", self.records(lambda r: dict(r, KE_fJ="1e9") if r["phase"] == f"hold_{later}" else r), "가라앉지"),
                ("접촉 한 줄이 빠짐", lambda f: (lambda p: R.write_text(p, "\n".join(p.read_text(encoding="utf-8").splitlines()[:-1]) + "\n"))(f / f"P{later:03d}_contacts.tsv"), "점검"),
                ("구 한 줄이 빠짐", lambda f: (lambda p: R.write_text(p, "\n".join(p.read_text(encoding="utf-8").splitlines()[:-1]) + "\n"))(f / f"P{later:03d}_atoms.tsv"), "셀 수 없다"),
                ("멈춤 파일이 없음", lambda f: (f / f"P{later:03d}_contacts.tsv").unlink(), "파일"),
                ("기술 중지", self.edit("receipt.json", lambda d: d.update(state="stopped", reason="단계 상한")), "단계 상한"),
                ("GO 없는 등록 침대 흉내", self.edit("receipt.json", lambda d: d.update(case="registered")), "연습")):
            v = self.judged(hurt)
            self.assertEqual(v["ending"], "hold", name)
            self.assertTrue(any(word in r for r in v["reasons"]), (name, v["reasons"]))
            self.assertTrue(all(first in r for r in v["reasons"]), (name, v["reasons"]))

    def test_a_sphere_that_vanished_with_its_contacts(self):
        """구 하나와 그 접촉을 말끔히 지우고 수까지 고쳐도 (남은 것끼리는 앞뒤가 맞는다) 구의 수에서 걸린다."""
        later = self.case.stops[1]

        def hurt(folder):
            atoms, contacts, st = P.read_state(folder, later)
            atoms.pop(7)
            contacts = [c for c in contacts if 7 not in c[:2]]
            P.write_state(folder, later, atoms, contacts, dict(st, n_push=len(contacts)))
        v = self.judged(hurt)
        self.assertEqual(v["ending"], "hold")
        self.assertIn("구 199 개", " ".join(v["reasons"]))

    def test_wide_pairs_are_measured_on_the_smaller_sphere(self):
        atoms = {1: (0.0, 0.0, 0.0, 0.5), 2: (0.0, 0.0, 0.9, 1.0), 3: (3.0, 0.0, 0.0, 0.5), 4: (3.0, 0.0, 0.06, 0.5)}
        a = math.pi * 0.48 ** 2
        self.assertEqual(J.wide_pairs(atoms, [(1, 2, 1.3, 1.0, a), (3, 4, 0.94, 1.0, 0.1)]), (1, 0, 2))             # 0.48 ÷ 0.5 = 0.96 · 큰 구로 재면 0.48
        self.assertEqual(J.wide_pairs(atoms, [(3, 4, 0.04, 1.0, 0.1), (1, 2, 1.3, 0.0, a)]), (0, 1, 1))             # 한 쪽 겹침 0.48 ÷ 0.5 = 0.96 · 힘 없는 쌍은 세지 않는다

    def test_files_changed_after_the_run(self):
        v = self.judged(self.edit("press.json", lambda d: d.update(steps=1)), reseal=False)
        self.assertEqual(v["ending"], "hold")
        self.assertIn("지문", v["reasons"][0])

    def test_extra_stops_add_no_rule(self):
        """더 적는 압력의 유지가 흔들려도 끝맺음은 그대로고 · 그 줄에만 표지가 붙는다."""
        extra = self.case.extra[1]
        v = self.judged(self.records(lambda r: dict(r, P_top_MPa=str(0.9 * extra)) if r["phase"] == f"hold_{extra}" else r))
        self.assertEqual(v["ending"], "complete")
        self.assertEqual({s["P_MPa"]: s["settled"] for s in v["states"]}[extra], False)

    def test_missing_and_cut_beds_are_incomplete(self):
        for hurt, word in ((lambda f: shutil.rmtree(f.parent), "없다"), (lambda f: (f / "SHA256SUMS").unlink(), "끊")):
            v = self.judged(hurt, reseal=False, only_first=False)
            self.assertEqual(v["ending"], "incomplete")
            self.assertIn(word, v["reasons"][0])

    def test_two_lammps_binaries_in_one_set(self):
        out = self.tmp / "copy"
        shutil.copytree(self.good, out)
        folder = out / "beds" / self.first / "try1"
        self.edit("receipt.json", lambda d: d["lammps"].update(sha256="1" * 64))(folder)
        (folder / "SHA256SUMS").unlink()
        R.write_sums(folder)
        v = J.judge_set(out / "beds", self.case)
        self.assertEqual(v["ending"], "hold")
        self.assertIn("실행본이 침대마다", " ".join(v["reasons"]))

    def test_wide_contacts_make_a_row_reference_only(self):
        """a/R > 0.95 인 쌍이 1 % 를 넘으면 그 줄만 '참고' · 한 쌍은 아무것도 버리지 않는다."""
        v = self.judged()
        s = v["states"][0]
        self.assertEqual((s["use"], T.use_of("registered", True, 1, 200)), ("main", ("main", "")))
        self.assertEqual(T.use_of("registered", True, 2, 200)[0], "main")                    # 꼭 1 % 는 넘은 것이 아니다
        self.assertEqual(T.use_of("registered", True, 3, 200)[0], "reference_only")
        self.assertEqual(T.use_of("extra", True, 0, 200)[0], "extra")
        self.assertIn("가라앉지", T.use_of("extra", False, 0, 200)[1])


class RequesterTable(MadeBeds):
    def rows(self):
        v = self.judged(only_first=False)
        return v, T.requester_rows(v["states"]), T.summary_rows(v["states"])

    def test_columns_and_limits(self):
        v, rows, summary = self.rows()
        beds, stops = 3, 6
        self.assertEqual(len(rows), beds * stops * len(wb.POPULATIONS) * len(wb.ORIENT_BINS) * 2 * 3)
        for r in rows:
            self.assertEqual(set(r), set(T.REQUESTER_COLUMNS))
            for k in ("share_aw_p10", "share_aw_p50", "share_aw_p90"):
                self.assertTrue(r[k] == "N/A" or 0.0 <= float(r[k]) <= 1.0)
            self.assertEqual((r["W_basis"], r["bonding_fraction_basis"], r["limit_statement"]), (wb.W_BASIS, wb.BONDING_FRACTION_BASIS, wb.LIMIT_STATEMENT))
        text = T.csv_text(T.REQUESTER_COLUMNS, rows)
        back = list(csv.DictReader(io.StringIO(text)))
        self.assertEqual(len(back), len(rows))
        self.assertNotIn('"', text)
        self.assertLess(max(len(x) for x in back[0].values()), 200)
        self.assertEqual(len(summary), stops * 2 * 2 * 3)                                     # 압력 × 집단 × (면 전부 · 붙은 면) × W
        one = next(s for s in summary if s["population"] == "inner" and s["rows"] == "bonded")
        self.assertEqual(one["n_bed"], "3")
        self.assertTrue(float(one["share_aw_p50_min"]) <= float(one["share_aw_p50_mid"]) <= float(one["share_aw_p50_max"]))

    def test_middle_of_the_beds(self):
        """요약표의 가운데 값 = 침대 값의 가운데 (가장 작은 값 · 평균이 아니다) · 짝수면 아래 가운데."""
        v, _, _ = self.rows()
        states = [s for s in v["states"] if s["P_MPa"] == self.case.stops[0]]
        for n, want in ((3, ("0.1", "0.2", "0.9")), (2, ("0.1", "0.1", "0.2"))):
            made = [dict(s, lines=[dict(x, share_aw_p50=y) for x in s["lines"]]) for s, y in zip(states, (0.2, 0.1, 0.9))][:n]
            row = T.summary_rows(made)[0]
            self.assertEqual(tuple(row[f"share_aw_p50_{w}"] for w in ("min", "mid", "max")), want)

    def test_density_is_measured_like_the_literature(self):
        """문헌의 밀도는 질량 ÷ 부피다 → 요약표에도 질량으로 센 밀도가 있고, 두 글은 그것을 문헌 옆에 놓으라고 한다 (구들이 차지한 자리는 400 MPa 에서 4 % 넘게 작다)."""
        v, rows, summary = self.rows()
        st = next(s for s in v["states"] if s["P_MPa"] == self.case.stops[0])
        want = self.case.N * R.derive(R.registered_numbers(), 400)["V0_um3"] / (self.case.L_um ** 2 * st["H_um"]) if "H_um" in st else st["density_mass"]
        self.assertAlmostEqual(st["density_mass"], want, places=9)
        for s in summary:
            self.assertTrue(float(s["density_mass_min"]) <= float(s["density_mass_mid"]) <= float(s["density_mass_max"]))
        k = T.SUMMARY_COLUMNS.index
        self.assertLess(k("density_mass_mid"), k("density_union_mid"))
        letter = (ROOT / V.FOLDER / "to_requester.md").read_text(encoding="utf-8")
        line = next(x for x in letter.splitlines() if "`density_literature`" in x)
        self.assertIn("`density_mass`", line)
        self.assertLess(line.index("`density_mass`"), line.index("`density_union`"))
        self.assertIn("문헌과 같은 잣대", line)
        self.assertIn("질량으로 센 것", (ROOT / P.REG_DOC).read_text(encoding="utf-8"))

    @staticmethod
    def line(rows, which="all"):
        return next(x for x in T.lines_of(rows, (0.28,)) if (x["population"], x["orient"], x["rows"]) == ("inner", "all", which))

    def test_open_is_not_the_same_as_apart(self):
        """몫 0 인 면 (open) 에는 닿아 있는 쌍도 있다 — 떨어진 면의 넓이 몫과 틈의 가운데 값은 틈이 양수인 면만으로 센다."""
        def face(area, share, gap):
            return {"n": (0.0, 0.0, 1.0), "area": area, "population": "inner", "share": share, "a_um": math.sqrt(area * share / math.pi), "wide": False, "covered": False, "gap_um": gap}
        rows = [face(4.0, 0.5, -0.2), face(1.0, 0.0, -0.04), face(2.0, 0.0, 0.03), face(1.0, 0.0, 0.05), face(2.0, 0.0, 0.01)]
        line = self.line(rows)
        self.assertEqual((line["open_count_frac"], line["open_area_frac"], line["apart_area_frac"], line["open_gap_median_um"]), (0.8, 0.6, 0.5, 0.03))
        only_touching = self.line(rows[:2])                                                    # 떨어진 면이 없으면 0 과 N/A
        self.assertEqual((only_touching["open_area_frac"], only_touching["apart_area_frac"], only_touching["open_gap_median_um"]), (0.2, 0.0, None))
        self.assertEqual((self.line(rows, "bonded")["open_area_frac"], self.line(rows, "bonded")["apart_area_frac"], self.line(rows, "bonded")["open_gap_median_um"]), (0.0, 0.0, None))
        self.assertEqual((self.line([])["apart_area_frac"], self.line([])["open_gap_median_um"]), (None, None))

    def test_apart_faces_of_a_bed(self):
        """침대에서: 떨어진 면 = 접촉이 없는 면 · 닿았는데 힘이 0 인 쌍을 만들면 open 만 늘고 apart 는 그대로다."""
        folder = self.good / "beds" / self.first / "try1"
        atoms, contacts, st = P.read_state(folder, self.case.stops[0])
        cells = P.faces_mod.tessellate(atoms, st["L_um"], st["H_um"])
        before = self.line(T.face_rows(cells, atoms, contacts)[0])
        rows, _ = T.face_rows(cells, atoms, [(i, j, d, 0.0 if k % 5 == 0 else F, A) for k, (i, j, d, F, A) in enumerate(contacts)])
        after = self.line(rows)
        inner = [r for r in rows if r["population"] == "inner"]
        self.assertAlmostEqual(after["apart_area_frac"], sum(r["area"] for r in inner if r["kind"] == "no_contact") / sum(r["area"] for r in inner), places=12)
        self.assertEqual((after["apart_area_frac"], after["open_gap_median_um"]), (before["apart_area_frac"], before["open_gap_median_um"]))
        self.assertGreater(after["open_area_frac"], before["open_area_frac"] + 0.01)
        self.assertGreater(after["open_gap_median_um"], 0.0)

    def test_energy_is_W_times_share(self):
        """넓이 가중도 수 기준도 — 에너지의 분위 여섯이 모두 있고 저마다 W × 그 몫이다."""
        _, rows, _ = self.rows()
        self.assertEqual([c for c in T.REQUESTER_COLUMNS if c.startswith("energy_")], [f"energy{w}_p{k}_Jm2" for w in ("", "_aw") for k in wb.QUANTILES])
        for r in rows:
            for w in ("", "_aw"):
                for k in wb.QUANTILES:
                    share, energy = r[f"share{w}_p{k}"], r[f"energy{w}_p{k}_Jm2"]
                    self.assertEqual(share == "N/A", energy == "N/A")
                    if share != "N/A":
                        self.assertLessEqual(abs(float(energy) - float(r["W_Jm2"]) * float(share)), 2e-6)

    def test_reasons_are_counted_at_every_pressure(self):
        """요약표의 n_reference_only = 까닭이 적힌 침대 수 — 등록 압력이든 더 적은 압력이든 · 그 침대도 요약의 값에는 든다."""
        v, _, _ = self.rows()
        for stop, kind in ((self.case.stops[0], "registered"), (self.case.extra[0], "extra")):
            states = [dict(s) for s in v["states"] if s["P_MPa"] == stop]
            for s, n in zip(states, (0, 30, 30)):
                s["use"], s["use_reason"] = T.use_of(kind, True, n, 1000)
            rows = T.summary_rows(states)
            self.assertEqual({(r["n_bed"], r["n_reference_only"], r["stop"]) for r in rows}, {("3", "2", kind)})
            self.assertEqual([s["use"] for s in states], ["main", "reference_only", "reference_only"] if kind == "registered" else ["extra"] * 3)

    def test_literature_numbers_are_the_registered_ones(self):
        doc = (ROOT / R.REG_DOC).read_text(encoding="utf-8")
        for P_MPa, (value, note, line_text) in T.LITERATURE.items():
            self.assertIn(line_text, doc, P_MPa)
            self.assertTrue(note)
        self.assertEqual([T.LITERATURE[p][0] for p in (10, 100, 400)], [0.70, 0.775, 0.889])


class Text(unittest.TestCase):
    """등록 글 v8 · 요청자에게 — 숫자는 도구와 같고 · 짧고 · 안의 이름이 없다."""

    def setUp(self):
        self.doc = (ROOT / P.REG_DOC).read_text(encoding="utf-8")

    def test_every_number_of_the_tool_is_in_the_text(self):
        for name, (value, text) in V.NUMBERS.items():
            self.assertIn(text, self.doc, name)
        num, d = R.registered_numbers(), R.derive(R.registered_numbers(), 400)
        self.assertEqual({k: v for k, (v, _) in V.NUMBERS.items() if k in num}, {k: num[k] for k in V.NUMBERS if k in num})
        self.assertAlmostEqual(d["eta"], V.NUMBERS["eta_pg_per_us"][0], places=6)
        self.assertEqual({k: P.v8_choices()[k] for k in ("s0_grow", "mc_points", "ctl_every")}, {k: V.NUMBERS[k][0] for k in ("s0_grow", "mc_points", "ctl_every")})
        self.assertEqual((P.Z_PLATE, P.CTL_EVERY, P.STOPS, P.EXTRA), tuple(V.NUMBERS[k][0] for k in ("Z_plate", "ctl_every", "stops", "extra")))
        self.assertAlmostEqual(P.Z_PLATE, 2.0 * d["Z_solid"], delta=0.1)

    def test_two_pages_in_plain_words(self):
        body = re.sub(r"[|*`#>_\-\s]", "", self.doc)
        self.assertLess(len(body), 5200)
        for must in ("증명하지 않는다", "소결", "놓은 뒤", "다시 누", "v7.2", "점착", "DEVELOPMENT_DATA_ONLY", "physics_result = false", "1저자"):
            self.assertIn(must, self.doc, must)

    def test_letter_to_the_requester(self):
        text = (ROOT / V.FOLDER / "to_requester.md").read_text(encoding="utf-8")
        for name in ("1저자", "Codex", "agy", "Claude", "세션", "조수", "v7.2", "v8", "F0", "봉인", "ibb", "WSL", "LIGGGHTS", ".py", "GO"):
            self.assertNotIn(name, text, name)
        self.assertIn("에너지는 그 비율대로, 강도는 그 비율의 제곱근", text)                    # 표에 없는 W 로 옮기는 법 — 아래에서 도구의 식으로 확인
        for a in (0.05, 0.3, 0.54):
            self.assertAlmostEqual(T.disc_strength_MPa(a, 4 * 0.28) / T.disc_strength_MPa(a, 0.28), 2.0, places=9)
        for must in ("share", "table.csv", "summary.csv", "0"):
            self.assertIn(must, text)
        item = {n: next(ln for ln in text.splitlines() if ln.startswith(f"{n}. ")) for n in range(1, 10)}
        opened = next(ln for ln in item.values() if "`open_area_frac`" in ln)                    # 몫 0 ≠ 떨어짐
        for must in ("`apart_area_frac`", "`open_gap_median_um`", "맞닿", "기공률"):
            self.assertIn(must, opened)
        self.assertNotIn("접촉 없는 면은 값이 0이고, 두 알갱이가 실제로 떨어져 있습니다", text)
        flags = next(ln for ln in item.values() if "`n_wide`" in ln)                             # 표지가 어느 쪽에 있는지 단정하지 않는다
        self.assertIn("약한 쪽에도", flags)
        for wrong in ("몰려", "영향이 작"):
            self.assertNotIn(wrong, flags)
        self.assertIn("`n_reference_only`", next(ln for ln in item.values() if "`use_reason`" in ln))   # 요약표에는 참고 줄도 들어 있다
        for c in re.findall(r"`([a-z_A-Z0-9]+)`", text):
            if c not in ("_min", "_mid", "_max"):
                self.assertTrue(c in T.REQUESTER_COLUMNS or c in T.SUMMARY_COLUMNS or c in T.WORDS_IN_TABLE, c)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
