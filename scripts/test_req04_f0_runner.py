#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""펠릿 F0 실행기 · 판정기의 시험 (LAMMPS 없이 · 표준 라이브러리만).

    python3 scripts/test_req04_f0_runner.py              # 전부
    python3 scripts/test_req04_f0_runner.py --selftest   # 같은 것 (등재 진입점)

LAMMPS 로 하는 알려진 답 시험 (다른 숫자의 두 구 · 작은 침대) 은 실행기의 `known --lmp <실행본>` 이다.
여기 입력은 모두 지어낸 것이거나 손으로 푼 답이다.  등록한 F0 런은 돌리지 않는다.
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import platform
import random
import re
import shutil
import stat
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path

_HERE = Path(__file__).resolve().parent
ROOT = _HERE.parent
sys.path.insert(0, str(_HERE))

import req04_f0_judge as J  # noqa: E402
import req04_f0_runner as R  # noqa: E402

DOC = (ROOT / R.REG_DOC).read_text(encoding="utf-8").split("\n")


# ───────────────────────── 1. 등록 숫자 ─────────────────────────

class RegisteredNumbers(unittest.TestCase):
    """코드의 숫자마다 등록 글의 줄을 가리킨다 — 그 줄에 그 글자가 있어야 한다."""

    def test_every_number_points_to_its_line(self):
        self.assertGreater(len(R.REG), 40)
        for key, reg in R.REG.items():
            self.assertIn(reg.text, DOC[reg.line - 1], f"{key}: 등록 L{reg.line} 에 '{reg.text}' 가 없다")

    def test_values_read_back_from_the_text(self):
        """값을 코드가 아니라 글에서 다시 읽는다 (대표 열넷)."""
        def num(key, pattern):
            m = re.search(pattern, DOC[R.REG[key].line - 1])
            return float(m.group(1).replace(",", ""))
        reg = {k: v.value for k, v in R.REG.items()}
        self.assertEqual(reg["N"], num("N", r"\| ([\d,]+) \|"))
        self.assertEqual(reg["L_um"], num("L_um", r"\| ([\d.]+) µm \|"))
        self.assertEqual(reg["phi0"], num("phi0", r"\| ([\d.]+) ± "))
        self.assertEqual(reg["phi0_tol"], num("phi0_tol", r"± ([\d.]+) \|"))
        self.assertEqual(reg["v_S2"], num("v_S2", r"\| ([\d.]+) m/s \|"))
        self.assertEqual(reg["v_S4"], num("v_S4", r"\| ([\d.]+) m/s \|"))
        self.assertEqual(reg["E_GPa"], num("E_GPa", r"\| ([\d.]+) GPa"))
        self.assertEqual(reg["nu"], num("nu", r"GPa · ([\d.]+) \|"))
        self.assertEqual(reg["Y_GPa"], num("Y_GPa", r"\| ([\d.]+) GPa"))
        self.assertEqual(reg["psi_b"], num("psi_b", r"\| ψ_b \| ([\d.]+) \|"))
        self.assertEqual(reg["mu_t"], num("mu_t", r"\| ([\d.]+) \(벽"))
        self.assertEqual(reg["x_gt"], num("x_gt", r"x_γ,t = ([\d.]+) \("))
        self.assertEqual(reg["overlap_max"], num("overlap_max", r"δ\^max_geo / R ≤ ([\d.]+)"))
        self.assertEqual(reg["dt_factor"], num("dt_factor", r"Δt = ([\d.]+)√"))
        self.assertEqual(reg["step_cap_factor"], num("step_cap_factor", r"기대 걸음의 (\d) 배"))
        self.assertEqual(reg["zeta_damp"], num("zeta_damp", r"\| ([\d.]+) \(주\)"))

    def test_speed_and_window_tables(self):
        line = DOC[R.REG["v_S1"].line - 1]
        self.assertIn("10 MPa → 0.2 m/s · 100 · 400 MPa → 0.5 m/s", line)
        self.assertEqual(R.REG["v_S1"].value, {10: 0.2, 100: 0.5, 400: 0.5})
        line = DOC[R.REG["phi_window"].line - 1]
        self.assertIn("10 / 100 / 400 MPa → φ [0.60, 0.78] · [0.68, 0.86] · [0.78, 0.96]", line)
        self.assertEqual(R.REG["phi_window"].value, {10: (0.60, 0.78), 100: (0.68, 0.86), 400: (0.78, 0.96)})

    def test_derived_numbers_match_the_text(self):
        num = R.registered_numbers()
        d = R.derive(num, 400)
        self.assertAlmostEqual(d["dt_us"] * 1e6, 20.75, delta=0.005)          # L567
        self.assertAlmostEqual(d["eta"], 2050.0, places=6)                     # L563 · pg/µs
        self.assertAlmostEqual(R.derive(num, 10)["eta"], 820.0, places=6)
        self.assertAlmostEqual(d["H0_um"], 13.96, delta=0.01)                  # §4-1 산술 줄
        self.assertAlmostEqual(d["kappa_GPa"], 25.53, delta=0.01)              # L567
        self.assertAlmostEqual(d["m_pg"] * 1e-15 * 1e16, 8.587, delta=0.002)   # 8.587e-16 kg
        self.assertAlmostEqual(d["k_t"], 2.0 / 7.0 * 22.06e6 * 0.5, places=3)
        self.assertAlmostEqual(d["steps_S1"], 6.26e5, delta=2e3)               # L215
        self.assertAlmostEqual(R.derive(num, 10)["steps_S1"], 1.53e6, delta=5e3)
        self.assertAlmostEqual(d["cap_S1"], 1.88e6, delta=5e3)
        self.assertAlmostEqual(R.derive(num, 10)["cap_S1"], 4.60e6, delta=2e4)

    def test_contact_stiffness_constant_built_in(self):
        """t_p 50 은 LAMMPS 입력이 아니라 소스에 박힌 값이다 — 실행기는 값을 적기만 한다."""
        self.assertEqual(R.REG["t_p"].value, 50)
        self.assertNotIn("50.0", R.mdr_pair_line(R.registered_numbers(), R.derive(R.registered_numbers(), 10)))

    def test_seeds_come_from_the_sealed_file(self):
        self.assertEqual(R.seed_for(400, 1), 100103)
        self.assertEqual(R.seed_for(10, 1), 100003)
        self.assertEqual(R.seed_for(100, 3), 100069)
        with self.assertRaises(R.Refuse):
            R.seed_for(300, 1)
        with self.assertRaises(R.Refuse):
            R.seed_for(400, 4)

    def test_seal_is_checked(self):
        self.assertEqual(R.seal_faults(ROOT), [])
        with tempfile.TemporaryDirectory() as t:
            self.assertTrue(R.seal_faults(Path(t)))


class OtherNumbers(unittest.TestCase):
    """점검용 숫자는 등록 숫자와 겹치지 않는다 (물성 · 크기 · 압력 · 시드)."""

    def test_demo_keys_and_values(self):
        reg, demo = R.registered_numbers(), R.demo_numbers()
        self.assertEqual(set(reg), set(demo))
        for key in ("N", "L_um", "R0_um", "rho", "E_GPa", "nu", "Y_GPa", "psi_b", "mu_t", "phi0", "v_S1", "v_S2", "v_S4", "W_F07"):
            self.assertNotEqual(reg[key], demo[key], key)
        self.assertFalse(set(demo["v_S1"]) & set(reg["v_S1"]))
        self.assertNotIn(R.DEMO_SEED, [R.seed_for(p, b) for p in (10, 100, 400) for b in (1, 2, 3)])

    def test_missing_or_bad_number_is_refused(self):
        num = R.demo_numbers()
        del num["psi_b"]
        with self.assertRaises(R.Refuse):
            R.check_numbers(num)
        for bad in (float("nan"), float("inf"), "0.2", None, True):
            num = R.demo_numbers()
            num["Y_GPa"] = bad
            with self.assertRaises(R.Refuse, msg=repr(bad)):
                R.check_numbers(num)
        num = R.demo_numbers()
        num["extra"] = 1.0
        with self.assertRaises(R.Refuse):
            R.check_numbers(num)


class Choices(unittest.TestCase):
    """등록에 없는 숫자는 파일로만 받는다 — 빠지거나 남는 칸 · 비유한 값은 거부."""

    def setUp(self):
        self.good = json.loads((ROOT / R.CHOICES_FILE).read_text(encoding="utf-8"))

    def test_committed_file_loads(self):
        c = R.load_choices(ROOT / R.CHOICES_FILE)
        self.assertEqual(set(c), set(R.CHOICE_KEYS))

    def _write(self, t, obj):
        p = Path(t) / "c.json"
        p.write_text(json.dumps(obj), encoding="utf-8")
        return p

    def test_missing_extra_nonfinite(self):
        with tempfile.TemporaryDirectory() as t:
            for key in R.CHOICE_KEYS:
                bad = json.loads(json.dumps(self.good))
                del bad["choices"][key]
                with self.assertRaises(R.Refuse, msg=key):
                    R.load_choices(self._write(t, bad))
            bad = json.loads(json.dumps(self.good))
            bad["choices"]["another"] = {"value": 1, "unit": "-", "why": "x"}
            with self.assertRaises(R.Refuse):
                R.load_choices(self._write(t, bad))
            bad = json.loads(json.dumps(self.good))
            bad["choices"]["two_sphere_close_um"]["value"] = float("nan")
            with self.assertRaises(R.Refuse):
                R.load_choices(self._write(t, bad))
            bad = json.loads(json.dumps(self.good))
            bad["choices"]["plate_slowdown"]["value"] = "sometimes"
            with self.assertRaises(R.Refuse):
                R.load_choices(self._write(t, bad))
        with self.assertRaises(R.Refuse):
            R.load_choices(Path("/nonexistent/choices.json"))


    def test_file_keeps_the_registered_reading(self):
        """등록 글이 말하는 네 칸은 글 그대로 둔다 — 벗어나는 값은 start 줄에 --set 으로 보이게 적어야 한다."""
        c = R.load_choices(ROOT / R.CHOICES_FILE)
        for key, want, line, text in (("plate_slowdown", "after_band", 195, "S1 내내 같은 속도"), ("s4_Z_over_solid", c["ctl_Z_over_solid"], 587, "계수 = F0-3 에서 정한 값"),
                                      ("zero_area_contact", "hold", 666, "대체 · 삭제 · 끌어 옮김 없음"), ("energy_check_break", "yes", 586, "등록 r2 §3-6 꼴")):
            self.assertEqual(c[key], want, key)
            self.assertIn(text, DOC[line - 1], key)

    def test_set_words_on_the_start_line(self):
        path = ROOT / R.CHOICES_FILE
        c = R.load_choices(path, ["plate_slowdown=from_start", "s4_Z_over_solid=0.35", "ctl_every=10"])
        self.assertEqual((c["plate_slowdown"], c["s4_Z_over_solid"], c["ctl_every"]), ("from_start", 0.35, 10))
        for bad in (["plate_slowdown"], ["=1"], ["nope=1"], ["plate_slowdown=sometimes"], ["ctl_every=7"], ["s4_Z_over_solid=nan"], ["s4_Z_over_solid=NaN"], ["s4_Z_over_solid=-1"],
                    ["plate_slowdown=from_start", "plate_slowdown=after_band"]):
            with self.assertRaises(R.Refuse, msg=bad):
                R.load_choices(path, bad)


class Crash(unittest.TestCase):
    def test_a_crash_is_a_technical_stop(self):
        """예상 밖 오류 · 도는 중의 거부도 판정 파일을 남긴다 (넘음이 아니라 기술 중지)."""
        def boom(ctx):
            raise KeyError("/some/private/path")

        def refuse(ctx):
            raise R.Refuse("앞 항목의 값이 아니다")
        for bad in (boom, refuse):
            with tempfile.TemporaryDirectory() as t:
                ctx = R.Context("f01", "demo", R.demo_numbers(), R.demo_choices(), fake_lmp(t), R.new_folder(Path(t) / "f01"), 0.1, 1.0)
                keep = dict(R.ITEMS)
                try:
                    R.ITEMS["f01"] = bad
                    with contextlib.redirect_stderr(io.StringIO()):
                        v = R.run_item(ctx)
                finally:
                    R.ITEMS.update(keep)
                self.assertEqual(v["state"], ST)
                text = (ctx.folder / "verdict.json").read_text(encoding="utf-8")
                self.assertNotIn("/some/private/path", text)
                self.assertTrue(json.loads(text)["reason"])
                for name in ("receipt.json", "SHA256SUMS"):
                    self.assertTrue((ctx.folder / name).is_file(), name)


class Binding(unittest.TestCase):
    """영수증과 항목 사이의 묶음 (등록 L548 ② · ⑤)."""

    def test_receipt_names_the_machine_without_its_name(self):
        m = R.machine_facts()
        self.assertGreater(m["cores"], 0)
        self.assertGreater(m["mem_total_gb"], 0)
        self.assertGreaterEqual(m["mem_total_gb"], m["mem_available_gb"])
        self.assertTrue(set(m) <= {"cores", "mem_total_gb", "mem_available_gb", "system", "machine", "libc"})
        self.assertNotIn(platform.node(), json.dumps(m)) if platform.node() else None

    def test_later_items_read_only_what_the_earlier_item_wrote(self):
        """앞 항목이 남긴 지문 (SHA256SUMS) 과 한 바이트라도 다르면 멈춘다."""
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "f03"
            d.mkdir()
            (d / "readings.json").write_text('{"item": "f03"}\n', encoding="utf-8")
            (d / "S2_end_atoms.tsv").write_text("id\n1\n", encoding="utf-8")
            with self.assertRaises(R.TechnicalStop):                             # 지문 목록이 없다
                R.verified(d, ["readings.json"])
            R.write_sums(d)
            self.assertEqual(R.verified(d, ["S2_end_atoms.tsv"]), {"S2_end_atoms.tsv": R.sha256(d / "S2_end_atoms.tsv")})
            self.assertEqual(R.readings_of(d), {"item": "f03"})
            with self.assertRaises(R.TechnicalStop):                             # 목록에 없는 파일
                R.verified(d, ["other.tsv"])
            (d / "S2_end_atoms.tsv").write_text("id\n2\n", encoding="utf-8")
            with self.assertRaises(R.TechnicalStop):
                R.verified(d, ["S2_end_atoms.tsv"])
            (d / "readings.json").write_text('{"item": "f03" }\n', encoding="utf-8")
            with self.assertRaises(R.TechnicalStop):
                R.readings_of(d)


class GoGuard(unittest.TestCase):
    """등록 런은 1저자의 GO 글과 자원 상한 없이는 시작하지 않는다."""

    def test_go_text(self):
        self.assertEqual(R.read_go("1저자 GO 2026-12-24"), "1저자 GO 2026-12-24")
        for bad in (None, "", "GO", "1저자 GO", "1저자 GO 2026-13-40", "1저자 go 2026-12-24", "1저자 GO 2026-12-24 아마"):
            with self.assertRaises(R.Refuse, msg=repr(bad)):
                R.read_go(bad)

    def test_registered_items_need_go_and_caps(self):
        with tempfile.TemporaryDirectory() as t:
            for item in ("f01", "f02", "f03", "f04"):
                for extra in ([], ["--go", "1저자 GO 2026-12-24"], ["--cap-hours", "1", "--cap-gb", "4"],
                              ["--go", "GO", "--cap-hours", "1", "--cap-gb", "4"],
                              ["--go", "1저자 GO 2026-12-24", "--cap-hours", "nan", "--cap-gb", "4"]):
                    argv = [item, "--lmp", "/bin/true", "--out", str(Path(t) / "o"), "--choices", str(ROOT / R.CHOICES_FILE)] + extra
                    with contextlib.redirect_stderr(io.StringIO()) as err:
                        self.assertEqual(R.main(argv), 2, (item, extra))
                    self.assertIn("거부", err.getvalue())
                    self.assertFalse((Path(t) / "o").exists(), (item, extra))

    def test_old_python_is_refused_before_anything_is_made(self):
        """F0-1 이 부르는 T1–T8 프로그램 (고치지 않는 파일) 이 파이썬 3.10 부터 돈다."""
        with tempfile.TemporaryDirectory() as t:
            argv = ["f01", "--lmp", "/bin/true", "--out", str(Path(t) / "o"), "--choices", str(ROOT / R.CHOICES_FILE), "--go", "1저자 GO 2026-12-24", "--cap-hours", "1", "--cap-gb", "4"]
            keep, R.PYTHON_NOW = R.PYTHON_NOW, (3, 9)
            try:
                with contextlib.redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(R.main(argv), 2)
            finally:
                R.PYTHON_NOW = keep
            self.assertIn("파이썬 3.10", err.getvalue())
            self.assertFalse((Path(t) / "o").exists())

    def test_order_of_items(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            with self.assertRaises(R.Refuse):
                R.require_before(t, "f02")
            (t / "f01").mkdir()
            (t / "f01" / "verdict.json").write_text(json.dumps({"item": "f01", "case": "registered", "state": "met"}))
            with self.assertRaises(R.Refuse):                                    # 그 항목이 남긴 지문이 없다 (손으로 만든 판정)
                R.require_before(t, "f02")
            R.write_sums(t / "f01")
            R.require_before(t, "f02")
            for state in ("not_met", "technical_stop", "na", "??"):
                (t / "f01" / "verdict.json").write_text(json.dumps({"item": "f01", "case": "registered", "state": state}))
                R.write_sums(t / "f01")
                with self.assertRaises(R.Refuse, msg=state):
                    R.require_before(t, "f02")
            (t / "f01" / "verdict.json").write_text(json.dumps({"item": "f01", "case": "demo", "state": "met"}))
            R.write_sums(t / "f01")
            with self.assertRaises(R.Refuse):
                R.require_before(t, "f02")

    def test_first_author_may_go_on_past_a_named_item(self):
        """못 넘음 · N/A 를 두고 가는 것은 이름을 댄 때만 · 기술 중지는 안 된다 · 없는 이름은 거부."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "f01").mkdir()
            put = lambda state: (t / "f01" / "verdict.json").write_text(json.dumps({"item": "f01", "case": "registered", "state": state}))  # noqa: E731
            for state, ok in (("not_met", True), ("na", True), ("technical_stop", False)):
                put(state)
                R.write_sums(t / "f01")
                with self.assertRaises(R.Refuse):
                    R.require_before(t, "f02")
                if ok:
                    R.require_before(t, "f02", ["f01"])
                else:
                    with self.assertRaises(R.Refuse):
                        R.require_before(t, "f02", ["f01"])
            with self.assertRaises(R.Refuse):
                R.require_before(t, "f02", ["f03"])

    def test_existing_output_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "f01"
            p.mkdir()
            (p / "x").write_text("1")
            with self.assertRaises(R.Refuse):
                R.new_folder(p)


# ───────────────────────── 2. 손으로 푼 답 ─────────────────────────

class ContactLaw(unittest.TestCase):
    """MDR 탄성 가지의 닫힌식 ↔ Hertz · 항복 변위."""

    def test_small_overlap_is_hertz(self):
        E, nu, rad = 15.0, 0.30, 0.4
        for total, tol in ((2e-5, 1e-5), (2e-4, 1e-4), (1e-3, 5e-4)):
            h = R.hertz_pair_nN(total, rad, E, nu)
            m = R.mdr_elastic_nN(total / 2.0, rad, E, nu)
            self.assertLess(abs(m / h - 1.0), tol)
        # 손 답: F = (4/3) E* √R* δ^1.5 , E* = E/(2(1-ν²)) = 8.2417582 GPa, R* = 0.2 µm, δ = 1e-3 µm
        hand = 4.0 / 3.0 * 8.241758241758241e6 * math.sqrt(0.2) * (1e-3) ** 1.5
        self.assertAlmostEqual(R.hertz_pair_nN(1e-3, rad, E, nu), hand, delta=1e-9 * hand)

    def test_second_order_term(self):
        """MDR 탄성 가지는 Hertz 보다 약 0.075 δ/R 만큼 작다 (전개한 다음 항)."""
        E, nu, rad = 15.0, 0.30, 0.4
        side = 0.01
        r = R.mdr_elastic_nN(side, rad, E, nu) / R.hertz_pair_nN(2 * side, rad, E, nu) - 1.0
        self.assertAlmostEqual(r, -0.075 * side / rad, delta=0.02 * 0.075 * side / rad)

    def test_yield_displacement_two_prints(self):
        E, nu, rad, Y = 15.0, 0.30, 0.4, 0.15
        for expo in (4.4, 1.1):
            d = R.yield_side_um(rad, E, nu, Y, expo)
            p = 4.0 * E / (1 - nu * nu) * math.sqrt(d / rad) / (3.0 * math.pi)
            self.assertAlmostEqual(p, Y * (1.75 * math.exp(-expo * d / rad) + 1.0), delta=1e-10)
        self.assertGreater(R.yield_side_um(rad, E, nu, Y, 1.1), R.yield_side_um(rad, E, nu, Y, 4.4))

    def test_uncapped_side_overlap(self):
        """카드 식 (3) · (4) = 교차 원의 양쪽 뚜껑 높이."""
        for ri, rj, dist in ((0.5, 0.5, 0.8), (0.4, 0.6, 0.7), (0.6, 0.4, 0.7), (0.45, 0.55, 0.999)):
            di, dj = R.side_overlaps(ri + rj - dist, ri, rj)
            hi = (dist * dist + ri * ri - rj * rj) / (2 * dist)
            self.assertAlmostEqual(di, ri - hi, places=12)
            self.assertAlmostEqual(dj, rj - (dist - hi), places=12)
            self.assertAlmostEqual(di + dj, ri + rj - dist, places=12)
        with self.assertRaises(ValueError):
            R.side_overlaps(1.2, 0.5, 0.5)


class BondRebuild(unittest.TestCase):
    """덤프에서 다시 만드는 결합 네 성분 — 닫힌 답."""
    K = (1.0e7, 4.0e6, 2.0e5, 3.0e5)
    I = (1.0, 0.0, 0.0, 0.0)

    def go(self, ri, rf, q1=I, q2=I):
        return R.bond_components(ri, rf, q1, q2, *self.K)

    def test_pure_stretch_sign(self):
        """인장이 양, 압축이 음."""
        fn, fs, tb, tt, e = self.go((0.8, 0, 0), (0.803, 0, 0))
        self.assertAlmostEqual(fn, 1.0e7 * 0.003, delta=1e-6)
        self.assertLess(max(abs(fs), abs(tb), abs(tt)), 1e-6)
        self.assertAlmostEqual(e, 0.5 * 1.0e7 * 0.003 ** 2, delta=1e-9)
        fn, *_ = self.go((0.8, 0, 0), (0.797, 0, 0))
        self.assertAlmostEqual(fn, -1.0e7 * 0.003, delta=1e-6)

    def test_pure_shear(self):
        g, r = 1.0e-3, 0.8
        fn, fs, tb, tt, _ = self.go((r, 0, 0), (r * math.cos(g), r * math.sin(g), 0))
        self.assertLess(abs(fn), 1e-6)
        self.assertAlmostEqual(fs, 4.0e6 * r * g, delta=1e-6 * 4.0e6 * r * g)
        self.assertLess(max(abs(tb), abs(tt)), 1e-6)

    @staticmethod
    def quat(axis, angle):
        n = math.sqrt(sum(a * a for a in axis))
        s = math.sin(angle / 2) / n
        return (math.cos(angle / 2), axis[0] * s, axis[1] * s, axis[2] * s)

    def test_pure_twist_and_bend(self):
        """서로 반대로 반씩 돌리면 평균 틀이 그대로다: 축 둘레 = 비틀림 · 가로축 둘레 = 굽힘."""
        w = 8.0e-4
        for axis, tb0, tt0 in (((1, 0, 0), 0.0, 2.0e5 * w), ((0, 0, 1), 3.0e5 * w, 0.0), ((0, 1, 0), 3.0e5 * w, 0.0)):
            fn, fs, tb, tt, _ = self.go((0.8, 0, 0), (0.8, 0, 0), self.quat(axis, -w / 2), self.quat(axis, w / 2))
            self.assertLess(max(abs(fn), abs(fs)), 1e-6)
            self.assertAlmostEqual(tb, tb0, delta=1e-5 * 160)
            self.assertAlmostEqual(tt, tt0, delta=1e-5 * 160)

    def test_rigid_rotation_gives_nothing(self):
        q = self.quat((0.3, -0.5, 0.8), 0.7)
        ri = (0.5, 0.4, -0.3)
        rf = R.rotate(q, ri)
        out = self.go(ri, rf, q, q)
        self.assertLess(max(abs(x) for x in out[:4]), 1e-5)

    def test_all_four_together(self):
        """늘임 · 밀림 · 굽힘 · 비틀림을 같이 준 짝의 닫힌 답 (평균 틀 = 단위 회전)."""
        r0, u, g, w, b = 0.8, 0.002, 1.2e-3, 9e-4, math.radians(40)
        er = (math.cos(g), math.sin(g), 0.0)
        axis = tuple(math.cos(b) * er[k] + math.sin(b) * (0.0, 0.0, 1.0)[k] for k in range(3))
        fn, fs, tb, tt, _ = self.go((r0, 0, 0), tuple((r0 + u) * x for x in er), self.quat(axis, -w / 2), self.quat(axis, w / 2))
        c, s = math.cos(w / 4), math.sin(w / 4)
        tau = math.atan2(s * math.cos(b), c)
        p2 = (s * math.sin(b)) ** 2
        want = (1.0e7 * u, 4.0e6 * (r0 + u) * g, 3.0e5 * 2 * math.acos((1 - p2) - p2 * math.cos(2 * tau)), 2.0e5 * 4 * tau)
        for got, k in zip((fn, fs, tb, tt), want):
            self.assertAlmostEqual(got, k, delta=1e-6 * abs(k))

    def test_minimum_image(self):
        self.assertEqual(R.minimum_image((4.6, -0.2, 1.0), 5.0, 5.0), (4.6 - 5.0, -0.2, 1.0))
        self.assertEqual(R.minimum_image((-2.6, 2.6, -9.0), 5.0, 5.0), (-2.6 + 5.0, 2.6 - 5.0, -9.0))


class TwoSphereReduction(unittest.TestCase):
    """두 구 곡선 → 읽은 값 (지어낸 곡선 · 손 답)."""

    def curve(self, slope_up=100.0, slope_down=300.0, peak=1.0, eta_v=0.0, n=2000):
        """가압 F = slope_up x · 제하 F = peak 에서 slope_down 으로 0 까지 (면적은 탄성 꼴)."""
        rows, rad = [], 0.4
        for k in range(n + 1):
            x = peak / slope_up * k / n
            rows.append(("load", k, 2 * rad - x, slope_up * x + eta_v, math.pi * (x / 2) * rad, rad, rad))
        x0 = peak / slope_up
        for k in range(1, n + 1):
            x = x0 - x0 * k / n
            f = max(0.0, peak - slope_down * (x0 - x))
            rows.append(("unload", n + k, 2 * rad - x, f - (eta_v if f > 0 else 0.0), math.pi * (x / 2) * rad, rad, rad))
        return rows

    def test_slopes_work_and_residual(self):
        num = R.demo_numbers()
        out = R.reduce_two_sphere(self.curve(), num, eta=0.0, v_close=0.01)
        self.assertAlmostEqual(out["slope_load_50_nN_per_um"], 100.0, delta=1e-6)
        self.assertAlmostEqual(out["slope_unload_50_nN_per_um"], 300.0, delta=1e-6)
        self.assertAlmostEqual(out["slope_unload_70_nN_per_um"], 300.0, delta=1e-6)
        x0 = 0.01
        self.assertAlmostEqual(out["W_load_fJ"], 0.5 * 1.0 * x0, delta=1e-9)
        self.assertAlmostEqual(out["W_recovered_fJ"], 0.5 * 1.0 / 300.0, delta=1e-5)
        self.assertAlmostEqual(out["D_fJ"], 0.5 * x0 - 0.5 / 300.0, delta=1e-5)
        self.assertAlmostEqual(out["residual_overlap_um"], x0 - 1.0 / 300.0, delta=2e-5)
        self.assertGreaterEqual(out["n_unload_50"], 4)

    def test_damping_is_taken_out_before_hertz(self):
        """힘 = Hertz + η v 인 가압 기록이면 감쇠를 뺀 오차는 0 에 가깝고, 안 뺀 오차는 크다."""
        num = R.demo_numbers()
        rad, E, nu, eta, v = num["R0_um"], num["E_GPa"], num["nu"], 900.0, 0.03
        rows = []
        for k in range(0, 401):
            x = 1e-3 * k / 400
            rows.append(("load", k, 2 * rad - x, R.hertz_pair_nN(x, rad, E, nu) + (eta * v if k else 0.0), math.pi * x / 2 * rad, rad, rad))
        for k in range(1, 401):
            x = 1e-3 * (400 - k) / 400
            rows.append(("unload", 400 + k, 2 * rad - x, R.hertz_pair_nN(x, rad, E, nu) - eta * v, math.pi * x / 2 * rad, rad, rad))
        out = R.reduce_two_sphere(rows, num, eta=eta, v_close=v)
        self.assertLess(out["hertz_rel_err_max"], 1e-9)
        self.assertGreater(out["hertz_rel_err_max_with_damping"], 0.05)
        self.assertIsNone(out["delta_Y_side_um"])                              # 항복이 없는 곡선

    def test_yield_from_the_area(self):
        """항복 뒤 면적 = π(2δR − δ²) + c_A 에서 δ_Y 를 되찾는다."""
        num = R.demo_numbers()
        rad, dy = num["R0_um"], 0.0011
        cA = math.pi * (dy * dy - dy * rad)
        rows = []
        for k in range(0, 1001):
            s = 0.004 * k / 1000
            A = math.pi * s * rad if s < dy else math.pi * (2 * s * rad - s * s) + cA
            rows.append(("load", k, 2 * rad - 2 * s, 1000.0 * s, A, rad, rad))
        for k in range(1, 1001):
            s = 0.004 * (1000 - k) / 1000
            rows.append(("unload", 1000 + k, 2 * rad - 2 * s, max(0.0, 4.0 - 3000.0 * (0.004 - s)), 1e-3, rad, rad))
        out = R.reduce_two_sphere(rows, num, eta=0.0, v_close=0.01)
        self.assertAlmostEqual(out["delta_Y_side_um"], dy, delta=1e-9)

    def test_nonfinite_is_counted_not_dropped(self):
        rows = self.curve()
        rows[5] = rows[5][:3] + (float("nan"),) + rows[5][4:]
        out = R.reduce_two_sphere(rows, R.demo_numbers(), eta=0.0, v_close=0.01)
        self.assertEqual(out["n_nonfinite"], 1)
        self.assertEqual(J.judge("f02", {"item": "f02", "runs": [out, out]})["state"], J.STOP)


# ───────────────────────── 3. LAMMPS 를 모는 부분 (가짜 LAMMPS) ─────────────────────────

FAKE = """#!{py}
import re, sys, time
mode = {mode!r}
n = 0
for line in sys.stdin:
    line = line.rstrip("\\n")
    if mode == "error" and line.startswith("bad"):
        print("ERROR: Unknown command: bad (src/input.cpp:1)"); sys.stdout.flush(); sys.exit(1)
    if mode == "die" and line.startswith("run"):
        sys.exit(139)
    if mode == "hang" and line.startswith("run"):
        time.sleep(60)
    m = re.match(r'print "(.*)"$', line)
    if m:
        t = m.group(1)
        t = t.replace("$(step:%.17g)", "100").replace("$(c_x:%.17g)", {value!r})
        print(t); sys.stdout.flush()
"""


def fake_lmp(folder, mode="ok", value="1.25"):
    p = Path(folder) / ("lmp_" + mode + "_" + re.sub(r"\W", "", value))
    p.write_text(FAKE.format(py=sys.executable, mode=mode, value=value), encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR)
    return str(p)


class Session(unittest.TestCase):
    def test_reads_numbers_and_logs_every_command(self):
        with tempfile.TemporaryDirectory() as t:
            s = R.Session([fake_lmp(t)], Path(t) / "run", deadline=time.time() + 30, cap_gb=8.0)
            s.do("units micro\nrun 10")
            self.assertEqual(s.read(["step", "c_x"]), [100.0, 1.25])
            s.close()
            log = (Path(t) / "run" / "session.in").read_text()
            self.assertIn("units micro\nrun 10\n", log)

    def test_error_line_death_and_deadline_stop(self):
        with tempfile.TemporaryDirectory() as t:
            for mode, cmd, word in (("error", "bad 1", "ERROR"), ("die", "run 1", "끝났다"), ("hang", "run 1", "자원 상한")):
                s = R.Session([fake_lmp(t, mode)], Path(t) / mode, deadline=time.time() + 1.5, cap_gb=8.0)
                with self.assertRaises(R.TechnicalStop) as e:
                    s.do(cmd)
                self.assertIn(word, str(e.exception))
                s.close()

    def test_nonfinite_reading_stops(self):
        with tempfile.TemporaryDirectory() as t:
            for value in ("nan", "inf", "-inf", "1e400"):
                s = R.Session([fake_lmp(t, "ok", value)], Path(t) / ("v" + value), deadline=time.time() + 30, cap_gb=8.0)
                with self.assertRaises(R.TechnicalStop, msg=value):
                    s.read(["c_x"])
                s.close()


class DumpReading(unittest.TestCase):
    TEXT = ("ITEM: TIMESTEP\n7\nITEM: NUMBER OF ATOMS\n2\nITEM: BOX BOUNDS pp pp ff\n0 5\n0 5\n-1 8\n"
            "ITEM: ATOMS id x radius\n2 1.5 0.4\n1 0.5 0.4\n")

    def test_custom(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "a.dump"
            p.write_text(self.TEXT)
            f, = R.read_dump(p)
            self.assertEqual((f.step, f.box, f.columns), (7, ((0.0, 5.0), (0.0, 5.0), (-1.0, 8.0)), ("id", "x", "radius")))
            self.assertEqual(f.rows, [(2.0, 1.5, 0.4), (1.0, 0.5, 0.4)])
            p.write_text(self.TEXT.replace("0.5 0.4", "nan 0.4"))
            with self.assertRaises(R.TechnicalStop):
                R.read_dump(p)
            p.write_text("\n".join(self.TEXT.split("\n")[:-2]) + "\n")          # 한 줄 모자란 덤프
            with self.assertRaises(R.TechnicalStop):
                R.read_dump(p)


# ───────────────────────── 4. 판정기 ─────────────────────────

def f01_ok():
    k = "1.5"
    return {"item": "f01",
            "build": {"packages": ["BPM", "GRANULAR"], "mdr_line_ok": True, "bpm_line_ok": True, "is_pin_binary": False},
            "twosphere_T1_T8": {"n_cases": 18, "n_pass": 18},
            "force_pairs": {"bond_local_force": [["Fn", k, "1.2"], ["Fn", "-1.5", "-1.2"], ["Fn_moving", k, "2.0"], ["engpot0", "0", "1e9"]],
                            "dump_rebuild": [["Fn", k, k], ["Fn", "-1.5", "-1.5"], ["Fs", k, k], ["taub", k, k], ["taut", k, k]]},
            "eta_pairs": [["normal", "24.0", "24.0"], ["tangential", "8.0", "8.0"]],
            "area_pairs": [["elastic", "0.01", "0.01"]],
            "overlap_pairs": [["side", "0.05", "0.05"]],
            "active_contact_flag": {"n_pressed": 1, "n_flagged_pressed": 1, "n_released": 1, "n_flagged_released": 0},
            "S3_reference_dump": True, "hold_end_dump": True,
            "store_local": {"ranks": 2, "crosses_rank_boundary": True, "n_broken": 1, "n_lines": 1},
            "event_energy_recordable": False, "damping_work_output": False}


def f02_run(**kw):
    r = {"eta_pg_per_us": 820.0, "n_nonfinite": 0, "slope_load_50_nN_per_um": 100.0, "slope_unload_50_nN_per_um": 300.0,
         "slope_load_70_nN_per_um": 100.0, "slope_unload_70_nN_per_um": 300.0, "n_load_50": 10, "n_unload_50": 10, "n_load_70": 8, "n_unload_70": 8,
         "residual_overlap_um": 0.05, "W_load_fJ": 10.0, "W_recovered_fJ": 4.0, "D_fJ": 6.0, "hertz_rel_err_max": 0.0002,
         "n_elastic_rows": 300, "delta_Y_side_um": 0.0013, "delta_Y_closer_to": "A.14"}
    r.update(kw)
    return r


def f02_ok(**kw):
    return {"item": "f02", "runs": [f02_run(**kw), f02_run(eta_pg_per_us=2050.0)]}


def bed_ok(P=400, **kw):
    r = {"item": "f03", "P_fab_MPa": P, "n_nonfinite": 0, "reached": True,
         "hold": {"n_records": 201, "n_expected": 201, "P_min_MPa": 0.991 * P, "P_max_MPa": 1.009 * P, "KE_over_W_last": 1e-7},
         "unload_finished": True, "S2_settled_steps": 5000,
         "overlap": {"path": "records", "max_side_over_R": 0.6}, "phi_after_unload": 0.85}
    r.update(kw)
    return r


def f04_ok(p10=0.70, p100=0.80, p400=0.85):
    return {"item": "f04", "beds": [bed_ok(10, phi_after_unload=p10), bed_ok(100, phi_after_unload=p100), bed_ok(400, phi_after_unload=p400)]}


def f05_ok():
    return {"item": "f05", "beds": [{"P_fab_MPa": P, "n_atoms": 2112, "n_bonds": 5000, "n_position_bits_differ": 0, "n_radius_bits_differ": 0, "pairs_equal": True, "n_a_text_differ": 0}
                                    for P in (10, 100, 400)]}


def f06_ok():
    return {"item": "f06", "beds": [{"P_fab_MPa": P, "trials": [{"div": 200, "fluct": 2e-4}]} for P in (10, 100, 400)]}


def f07_ok():
    return {"item": "f07", "beds": [{"P_fab_MPa": P, "finished": True, "holds": {"2.5": {"missed": []}, "3.0": {"missed": []}}} for P in (10, 100, 400)]}


def state_of(mod, item, r, name=None):
    out = mod.judge(item, r)
    if name is None:
        return out["state"]
    return {c["name"]: c["state"] for c in out["criteria"]}[name]


def _set(d, path, value):
    d = json.loads(json.dumps(d))
    x = d
    for k in path[:-1]:
        x = x[k]
    if value is _set:
        del x[path[-1]]
    else:
        x[path[-1]] = value
    return d


NAN = float("nan")
M, NM, ST, NA_ = "met", "not_met", "technical_stop", "na"

# (항목, 만드는 법, 고칠 칸, 넣을 값, 볼 기준 (None = 전체), 기대)
JUDGE_CASES = [
    # F0-1
    ("f01", f01_ok, None, None, None, M),
    ("f01", f01_ok, ("build", "packages"), ["GRANULAR"], "both_in_build", ST),
    ("f01", f01_ok, ("build", "mdr_line_ok"), False, "both_in_build", ST),
    ("f01", f01_ok, ("build", "bpm_line_ok"), False, "both_in_build", ST),
    ("f01", f01_ok, ("twosphere_T1_T8", "n_pass"), 17, "T1_T8", ST),
    ("f01", f01_ok, ("twosphere_T1_T8", "n_cases"), 17, "T1_T8", ST),
    ("f01", f01_ok, ("twosphere_T1_T8",), {"n_cases": 17, "n_pass": 17}, "T1_T8", ST),
    ("f01", f01_ok, ("twosphere_T1_T8",), None, "T1_T8", ST),
    ("f01", lambda: _set(f01_ok(), ("build", "is_pin_binary"), True), ("twosphere_T1_T8",), None, "T1_T8", NA_),
    ("f01", f01_ok, None, None, "force_source", M),
    ("f01", f01_ok, ("force_pairs", "dump_rebuild", 0, 2), "1.5000015", "force_source", M),
    ("f01", f01_ok, ("force_pairs", "dump_rebuild", 0, 2), "1.5000016", "force_source", NA_),
    ("f01", f01_ok, ("force_pairs", "dump_rebuild", 0, 2), "-1.5", "force_source", NA_),
    ("f01", f01_ok, ("eta_pairs", 0, 2), "24.000024", "eta_path", M),
    ("f01", f01_ok, ("eta_pairs", 0, 2), "24.000025", "eta_path", ST),
    ("f01", f01_ok, ("eta_pairs",), [], "eta_path", ST),
    ("f01", f01_ok, ("eta_pairs",), [["normal", "24.0", "24.0"]], "eta_path", ST),
    ("f01", f01_ok, ("active_contact_flag", "n_flagged_released"), 1, "active_contact_flag", ST),
    ("f01", f01_ok, ("active_contact_flag", "n_flagged_pressed"), 0, "active_contact_flag", ST),
    ("f01", f01_ok, ("active_contact_flag", "n_released"), 0, "active_contact_flag", ST),
    ("f01", f01_ok, ("S3_reference_dump",), False, "S3_reference_dump", ST),
    ("f01", f01_ok, ("hold_end_dump",), False, "hold_end_dump", ST),
    ("f01", f01_ok, ("area_pairs", 0, 2), "0.0101", "contact_area_path", NM),
    ("f01", f01_ok, ("overlap_pairs",), [], "overlap_path", NA_),
    ("f01", f01_ok, ("store_local", "n_lines"), 2, "store_local_once", NM),
    ("f01", f01_ok, ("store_local", "ranks"), 1, "store_local_once", NA_),
    ("f01", f01_ok, ("event_energy_recordable",), True, "event_energy", M),
    ("f01", f01_ok, None, None, "event_energy", NA_),
    ("f01", f01_ok, None, None, "damping_work", NA_),
    # F0-2
    ("f02", f02_ok, None, None, None, M),
    ("f02", f02_ok, ("runs", 0, "n_nonfinite"), 1, None, ST),
    ("f02", f02_ok, ("runs", 0, "slope_unload_50_nN_per_um"), 100.0, None, NM),
    ("f02", f02_ok, ("runs", 0, "slope_unload_50_nN_per_um"), 100.1, None, M),
    ("f02", f02_ok, ("runs", 0, "n_unload_50"), 3, None, NA_),
    ("f02", f02_ok, ("runs", 0, "n_load_50"), 3, None, NA_),
    ("f02", f02_ok, ("runs", 0, "n_unload_50"), 4, None, M),
    ("f02", f02_ok, ("runs", 0, "residual_overlap_um"), 0.0, None, NM),
    ("f02", f02_ok, ("runs", 0, "residual_overlap_um"), 1e-6, None, M),
    ("f02", f02_ok, ("runs", 0, "hertz_rel_err_max"), 0.01, None, M),
    ("f02", f02_ok, ("runs", 0, "hertz_rel_err_max"), 0.0100001, None, NM),
    ("f02", f02_ok, ("runs", 0, "n_elastic_rows"), 0, None, ST),
    ("f02", f02_ok, ("runs", 0, "D_fJ"), 0.0, None, M),
    ("f02", f02_ok, ("runs", 0, "D_fJ"), -1e-9, None, NM),
    ("f02", f02_ok, ("runs", 0, "D_fJ"), -1e-9, "dissipation_bounded[eta=820]", NM),
    ("f02", f02_ok, ("runs", 0, "D_fJ"), 10.0, None, M),
    ("f02", f02_ok, ("runs", 0, "D_fJ"), 10.0001, None, NM),
    ("f02", f02_ok, ("runs", 0, "delta_Y_side_um"), None, None, NM),
    ("f02", f02_ok, ("runs", 0, "hertz_rel_err_max"), NAN, None, ST),
    ("f02", f02_ok, ("runs", 0, "hertz_rel_err_max"), _set, None, ST),
    ("f02", f02_ok, ("runs",), [f02_run()], None, ST),
    ("f02", f02_ok, ("runs", 1, "eta_pg_per_us"), 820.0, None, ST),
    # F0-3
    ("f03", bed_ok, None, None, None, M),
    ("f03", bed_ok, ("n_nonfinite",), 1, None, ST),
    ("f03", bed_ok, ("reached",), False, "reach", NM),
    ("f03", bed_ok, ("hold", "P_min_MPa"), 396.0, "hold_in_band", M),
    ("f03", bed_ok, ("hold", "P_min_MPa"), 395.9, "hold_in_band", NM),
    ("f03", bed_ok, ("hold", "P_max_MPa"), 404.0, "hold_in_band", M),
    ("f03", bed_ok, ("hold", "P_max_MPa"), 404.1, "hold_in_band", NM),
    ("f03", bed_ok, ("hold", "P_max_MPa"), 404.0, "no_pressure_rise", M),
    ("f03", bed_ok, ("hold", "P_max_MPa"), 404.1, "no_pressure_rise", NM),
    ("f03", bed_ok, ("hold", "P_min_MPa"), 100.0, "no_pressure_rise", M),
    ("f03", bed_ok, ("hold", "n_records"), 200, "hold_in_band", NM),
    ("f03", bed_ok, ("hold", "KE_over_W_last"), 1e-4, "hold_quiet", M),
    ("f03", bed_ok, ("hold", "KE_over_W_last"), 1.001e-4, "hold_quiet", NM),
    ("f03", bed_ok, ("unload_finished",), False, "unload_to_the_end", NM),
    ("f03", bed_ok, ("S2_settled_steps",), 4900, "unload_to_the_end", NM),
    ("f03", bed_ok, ("overlap", "max_side_over_R"), 0.95, "overlap", M),
    ("f03", bed_ok, ("overlap", "max_side_over_R"), 0.9501, "overlap", NM),
    ("f03", bed_ok, ("overlap",), {"path": "none"}, "overlap", NA_),
    ("f03", bed_ok, ("hold", "KE_over_W_last"), NAN, None, ST),
    ("f03", bed_ok, ("hold",), _set, None, ST),
    # F0-4 (세 침대 · 400 MPa 는 F0-3 의 침대)
    ("f04", lambda: f04_ok(), None, None, None, M),
    ("f04", lambda: f04_ok(p10=0.60), None, None, "density_window[P=10]", M),
    ("f04", lambda: f04_ok(p10=0.5999), None, None, "density_window[P=10]", NM),
    ("f04", lambda: f04_ok(p100=0.86), None, None, "density_window[P=100]", M),
    ("f04", lambda: f04_ok(p100=0.8601), None, None, "density_window[P=100]", NM),
    ("f04", lambda: f04_ok(p400=0.78), None, None, "density_window[P=400]", M),
    ("f04", lambda: f04_ok(p400=0.9601), None, None, "density_window[P=400]", NM),
    ("f04", f04_ok, ("beds", 0, "P_fab_MPa"), 300, None, ST),
    ("f04", f04_ok, ("beds", 0, "P_fab_MPa"), 100, None, ST),
    ("f04", f04_ok, ("beds",), [], None, ST),
    ("f04", f04_ok, ("beds", 1, "hold", "P_max_MPa"), 101.1, "no_pressure_rise[P=100]", NM),
    ("f04", f04_ok, ("beds", 1, "phi_after_unload"), NAN, None, ST),
    # F0-5 (넘김) · F0-6 (dt) · F0-7 (통과 선 없음)
    ("f05", lambda: f05_ok(), None, None, None, M),
    ("f05", lambda: f05_ok(), ("beds", 0, "n_position_bits_differ"), 1, None, ST),
    ("f05", lambda: f05_ok(), ("beds", 0, "n_radius_bits_differ"), 1, None, ST),
    ("f05", lambda: f05_ok(), ("beds", 0, "pairs_equal"), False, None, ST),
    ("f05", lambda: f05_ok(), ("beds", 0, "n_a_text_differ"), 1, None, ST),
    ("f05", lambda: f05_ok(), ("beds", 0, "n_bonds"), 0, None, ST),
    ("f05", lambda: f05_ok(), ("beds",), [], None, ST),
    ("f06", lambda: f06_ok(), None, None, None, M),
    ("f06", lambda: f06_ok(), ("beds", 0, "trials"), [{"div": 200, "fluct": 0.001}], None, M),
    ("f06", lambda: f06_ok(), ("beds", 0, "trials"), [{"div": 200, "fluct": 0.00100001}, {"div": 400, "fluct": 0.0005}], None, M),
    ("f06", lambda: f06_ok(), ("beds", 0, "trials"), [{"div": 200, "fluct": 0.002}, {"div": 400, "fluct": 0.0011}], None, NM),
    ("f06", lambda: f06_ok(), ("beds", 0, "trials"), [{"div": 200, "fluct": 0.002}], None, ST),
    ("f06", lambda: f06_ok(), ("beds", 0, "trials"), [{"div": 100, "fluct": 0.0001}], None, ST),
    ("f06", lambda: f06_ok(), ("beds", 0, "trials"), [{"div": 200, "fluct": NAN}], None, ST),
    ("f07", lambda: f07_ok(), None, None, None, M),
    ("f07", lambda: f07_ok(), ("beds", 0, "finished"), False, None, ST),
    ("f07", lambda: f07_ok(), ("beds", 0, "holds", "2.5", "missed"), ["(ㄷ) P_plate"], None, M),
    ("f07", lambda: f07_ok(), ("beds", 0, "holds"), {}, None, ST),
    ("f07", lambda: f07_ok(), ("beds", 0, "holds", "2.5", "missed"), None, None, ST),
]


#: (항목 · 만드는 법 · 바꿀 자리 · 값 · 나와야 할 표지 전부)
FLAG_CASES = [
    ("f02", lambda: f02_ok(), None, None, []),
    ("f02", lambda: f02_ok(hertz_rel_err_max=0.02), None, None, ["eta_verdicts_differ"]),
    ("f04", lambda: f04_ok(p10=0.5), None, None, ["density_proxy_mismatch[P=10]"]),
    ("f07", lambda: f07_ok(), None, None, []),
    ("f07", lambda: f07_ok(), ("beds", 1, "holds", "3.0", "missed"), ["(ㄹ)"], ["S4_hold_NA[P=100 · 3.0 MPa]"]),
    ("f07", lambda: f07_ok(), ("beds", 1, "holds", "2.5", "missed"), ["(ㄷ) p_vir"], ["S4_hold_NA[P=100 · 2.5 MPa]", "S4_hold_NA[P=100 · 3.0 MPa]"]),
]


def judge_failures(mod):
    bad = []
    for k, (item, make, path, value, want) in enumerate(FLAG_CASES):
        r = make() if path is None else _set(make(), path, value)
        try:
            got = mod.judge(item, r)["flags"]
        except Exception as exc:
            got = type(exc).__name__
        if got != want:
            bad.append((k, item, path, value, "flags", want, got))
    for k, (item, make, path, value, name, want) in enumerate(JUDGE_CASES):
        r = make()
        if path is not None:
            r = _set(r, path, value)
        try:
            got = state_of(mod, item, r, name)
        except Exception as exc:                               # 판정기가 죽으면 그것도 틀린 것이다
            got = type(exc).__name__
        if got != want:
            bad.append((k, item, path, value, name, want, got))
    return bad


class Judge(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(judge_failures(J), [])

    def test_nothing_is_met_without_readings(self):
        for item in ("f01", "f02", "f03", "f04", "f05", "f06", "f07"):
            for r in ({}, {"item": item}, None, [], {"item": "other"}):
                self.assertEqual(J.judge(item, r)["state"], ST, (item, r))

    def test_flags(self):
        r = f02_ok(hertz_rel_err_max=0.02)
        self.assertIn("eta_verdicts_differ", J.judge("f02", r)["flags"])
        self.assertNotIn("eta_verdicts_differ", J.judge("f02", f02_ok())["flags"])
        r = f02_ok(slope_unload_70_nN_per_um=90.0)
        self.assertIn("slope_windows_disagree", J.judge("f02", r)["flags"])
        self.assertEqual(J.judge("f02", r)["state"], M)                          # 민감도 창은 표지일 뿐이다
        self.assertIn("density_proxy_mismatch[P=10]", J.judge("f04", f04_ok(p10=0.5))["flags"])

    def test_hold_not_settled_is_a_flag_not_a_failure(self):
        """F0-7 에는 통과 선이 없다 (L587): N/A 가 하나라도 나면 표지와 1저자."""
        r = _set(f07_ok(), ("beds", 1, "holds", "3.0", "missed"), ["(ㄹ)"])
        out = J.judge("f07", r)
        self.assertEqual(out["state"], M)
        self.assertIn("S4_hold_NA[P=100 · 3.0 MPa]", out["flags"])
        self.assertEqual(J.judge("f07", f07_ok())["flags"], [])

    def test_second_hold_falls_with_the_first(self):
        """2.5 MPa 유지가 미정착이면 3.0 MPa 유지도 N/A 다 (L202 · `prior_hold_unsettled`)."""
        out = J.judge("f07", _set(f07_ok(), ("beds", 1, "holds", "2.5", "missed"), ["(ㄷ) P_plate"]))
        self.assertEqual(out["flags"], ["S4_hold_NA[P=100 · 2.5 MPa]", "S4_hold_NA[P=100 · 3.0 MPa]"])
        self.assertEqual(sum("prior_hold_unsettled" in c["note"] for c in out["criteria"]), 1)
        self.assertIn("prior_hold_unsettled", DOC[202 - 1])

    def test_every_criterion_names_its_line(self):
        for item, r in (("f01", f01_ok()), ("f02", f02_ok()), ("f03", bed_ok()), ("f04", f04_ok()), ("f05", f05_ok()), ("f06", f06_ok()), ("f07", f07_ok())):
            for c in J.judge(item, r)["criteria"]:
                self.assertTrue(c["line"], c["name"])
                self.assertIn(c["quote"], DOC[c["line"] - 1], c["name"])

    def test_consequences_follow_the_registration(self):
        out = J.judge("f01", f01_ok())
        self.assertEqual(out["paths"]["force_source"], "dump_rebuild")
        good = _set(f01_ok(), ("force_pairs", "bond_local_force"), [["Fn", "1", "1"], ["Fn", "-1", "-1"], ["Fn_moving", "1", "1"], ["engpot0", "0", "0"]])
        self.assertEqual(J.judge("f01", good)["paths"]["force_source"], "bond_local_force")
        worst = _set(f01_ok(), ("force_pairs", "dump_rebuild"), [])
        self.assertEqual(J.judge("f01", worst)["paths"]["force_source"], "N/A")

    # 변이 — 판정기의 한 글자를 바꾸면 위 표에서 하나는 걸려야 한다
    MUTANTS = [
        ("<= Fraction(1, 100)", "< Fraction(1, 100)"), ("<= Fraction(1, 100)", "<= Fraction(1, 50)"),
        ("> Fraction(0)  # residual", ">= Fraction(0)  # residual"),
        ("unload > load", "unload >= load"), ("unload > load", "unload < load"),
        ("0 <= D <= W", "0 < D <= W"), ("0 <= D <= W", "0 <= D < W"), ("0 <= D <= W", "D <= W"), ("0 <= D <= W", "0 <= D"),
        ("< MIN_POINTS", "<= MIN_POINTS"), ("MIN_POINTS = 4", "MIN_POINTS = 3"),
        ("BAND = Fraction(1, 100)", "BAND = Fraction(2, 100)"), ("BAND = Fraction(1, 100)", "BAND = Fraction(1, 1000)"),
        ("low >= P * (1 - BAND)", "low > P * (1 - BAND)"), ("high <= P * (1 + BAND)  # hold", "high < P * (1 + BAND)  # hold"),
        ("high <= P * (1 + BAND)  # hold", "True  # hold"),
        ("high <= P * (1 + BAND)  # rise", "high < P * (1 + BAND)  # rise"), ("high <= P * (1 + BAND)  # rise", "low >= P * (1 - BAND)  # rise"),
        ("KE_LIMIT = Fraction(1, 10 ** 4)", "KE_LIMIT = Fraction(1, 10 ** 3)"), ("<= KE_LIMIT", "< KE_LIMIT"),
        ("OVERLAP_LIMIT = Fraction(95, 100)", "OVERLAP_LIMIT = Fraction(96, 100)"), ("<= OVERLAP_LIMIT", "< OVERLAP_LIMIT"),
        ("SETTLE_STEPS = 5000", "SETTLE_STEPS = 4000"),
        ("lo <= phi <= hi", "lo < phi <= hi"), ("lo <= phi <= hi", "lo <= phi < hi"), ("lo <= phi <= hi", "lo <= phi"),
        ("n_pass == n_cases == T_CASES", "n_pass == n_cases"), ("n_pass == n_cases == T_CASES", "n_cases == T_CASES"),
        ("REL = Fraction(1, 10 ** 6)", "REL = Fraction(1, 10 ** 5)"),
        ("n_flagged_released == 0", "True"), ("n_flagged_pressed == n_pressed", "True"),
        ("n_records == n_expected", "True"),
        ("if n_nonfinite != 0:", "if False:"),
        ('if len(runs) != 2:', 'if False:'),
        ("STOP if any(s == STOP for s in states)", "MET if any(s == STOP for s in states)"),
        ("NOT_MET if any(s == NOT_MET for s in states)", "MET if any(s == NOT_MET for s in states)"),
        ("math.isfinite(v)", "True"),
        ("ENERGY_TOL = Fraction(1, 1000)", "ENERGY_TOL = Fraction(1, 100)"), ("e <= ENERGY_TOL", "e < ENERGY_TOL"), ("DIVISORS = (200, 400)", "DIVISORS = (100, 200, 400)"),
        ("n_bonds > 0", "True"), ("moved == 0", "True"), ("grown == 0", "True"), ("texts == 0", "True"), ('flag(bed, "pairs_equal")', "True"),
        ('if not flag(bed, "finished")', "if False"), ("if prior:", "if False:"),
    ]

    def test_mutants_are_caught(self):
        src = (_HERE / "req04_f0_judge.py").read_text(encoding="utf-8")
        missed = []
        for old, new in self.MUTANTS:
            self.assertIn(old, src, f"변이 자리가 없다: {old}")
            mod = types.ModuleType("mutant")
            mod.__file__ = str(_HERE / "req04_f0_judge.py")
            sys.modules["mutant"] = mod                         # NamedTuple 이 자기 모듈을 찾는다
            exec(compile(src.replace(old, new), "mutant", "exec"), mod.__dict__)
            if not judge_failures(mod):
                missed.append((old, new))
        self.assertEqual(missed, [])



# ───────────────────────── 5. 침대를 모는 규칙 (가짜 침대) ─────────────────────────

class FakeBed:
    """높이만 있는 침대: 누를 때 P = C e² (e = (H₀ − H) / H) · 뗄 때는 단단한 직선 · 판이 움직이면 ρc v 만큼 더 민다."""

    def __init__(self, C=400.0, M=20000.0, Zb=0.0, H0=10.0, noise=None, dt=2.0e-5):
        self.C, self.M, self.Zb, self.H0, self.dt, self.A = C, M, Zb, H0, dt, 9.0
        self.H, self.low, self.step, self.noise, self.moves = H0, H0, 0, noise or (lambda step: 0.0), []
        self.state = R.BedState(0, H0, 0.0, 0.0, (0.0, 0.0, 0.0), 0.0)

    def still(self, H):
        if H < self.low:
            self.low = H
        return max(0.0, self.C * ((self.H0 - self.low) / self.low) ** 2 - self.M * (H - self.low) / self.low)

    def advance(self, v, n):
        self.H += v * n * self.dt
        self.step += n
        self.moves.append((self.step, v, n))
        P = max(0.0, self.still(self.H) - self.Zb * v) + self.noise(self.step)
        self.state = R.BedState(self.step, self.H, P, P, (0.5 * P, 0.5 * P, 0.94 * P), 1e-6)
        return self.state


def press(bed, target=50.0, v=0.5, hold=2000, slow="from_start", cap=10 ** 7, Z=2000.0):
    return R.drive_press_hold(bed, target, v, hold, 0.01, 100, 20, Z, 0.001, slow, cap)


class PlateControl(unittest.TestCase):
    def test_speed_rule(self):
        go = lambda P, target=50.0, H=8.0, vmax=0.5: R.plate_speed(P, target, H, 2000.0, vmax, 2.0e-5, 20, 0.001)  # noqa: E731
        self.assertAlmostEqual(go(49.9), -(0.1e3) / 2000.0)                      # 모자라면 내려간다 (− = 아래)
        self.assertAlmostEqual(go(50.1), 0.1e3 / 2000.0)                         # 넘치면 올라간다
        self.assertEqual(go(50.0), 0.0)
        self.assertEqual(go(0.0), -0.5)                                          # 등록 속도를 넘지 않는다
        self.assertAlmostEqual(go(0.0, H=0.001), -0.001 * 0.001 / (20 * 2.0e-5))  # 제어 걸음마다 높이의 ±0.1 %
        self.assertAlmostEqual(go(90.0, H=0.001), 0.001 * 0.001 / (20 * 2.0e-5))

    def test_press_then_hold(self):
        bed = FakeBed()
        out = press(bed)
        rec = out["rows"]
        self.assertEqual([r["step"] % 100 for r in rec], [0] * len(rec))
        self.assertTrue(out["reached"])
        self.assertEqual(out["hold"]["n_records"], 21)
        self.assertEqual(out["hold"]["n_expected"], 21)
        self.assertGreaterEqual(out["hold"]["P_min_MPa"], 49.5)
        self.assertLessEqual(out["hold"]["P_max_MPa"], 50.5)
        self.assertEqual(out["hold"]["end_step"] - out["hold"]["start_step"], 2000)
        first = next(r for r in rec if abs(r["P_top_MPa"] - 50.0) <= 0.5)
        self.assertEqual(first["step"], out["hold"]["start_step"])
        self.assertTrue(all(v >= -0.5 for _, v, _ in bed.moves))
        # 한 일 = ∫ P A dH — 정확한 적분과 견준다 (가압 쪽 · 되돌아옴은 유지 중 아주 작다)
        H1 = bed.low
        exact = sum(0.5 * (bed.C * ((10 - a) / a) ** 2 + bed.C * ((10 - b) / b) ** 2) * (a - b) * 1e3 * 9.0
                    for a, b in ((10 - (10 - H1) * k / 4000, 10 - (10 - H1) * (k + 1) / 4000) for k in range(4000)))
        self.assertAlmostEqual(out["W_comp_fJ"] / exact, 1.0, delta=2e-3)

    def test_slow_down_matters_when_the_plate_pushes_a_wave(self):
        """판이 갑자기 서면 압력이 ρc v 만큼 떨어진다: 대역에 든 뒤에야 늦추면 기록이 대역 밖으로 나간다."""
        early = press(FakeBed(Zb=2.0), slow="from_start")
        late = press(FakeBed(Zb=2.0), slow="after_band")
        self.assertGreaterEqual(early["hold"]["P_min_MPa"], 49.5)
        self.assertLess(late["hold"]["P_min_MPa"], 49.5)

    def test_at_400_both_ways_press_at_the_registered_speed(self):
        """Z v 가 1 % P 보다 작으면 (400 MPa · 0.5 m/s) 되먹임을 처음부터 켜도 대역 앞에서 느려지지 않는다 — F0-3 은 이 선택과 무관하다."""
        num = R.registered_numbers()
        zv = {P: R.derive(num, P)["Z_solid"] * num["v_S1"][P] / 1000.0 for P in num["v_S1"]}
        self.assertLess(zv[400], 0.01 * 400)
        self.assertGreater(zv[100], 0.01 * 100)
        self.assertGreater(zv[10], 0.01 * 10)
        for way in ("from_start", "after_band"):
            bed = FakeBed(C=3000.0)
            out = press(bed, target=400.0, slow=way, Z=R.derive(num, 400)["Z_solid"])
            self.assertEqual({v for step, v, _ in bed.moves if step <= out["hold"]["start_step"]}, {-0.5}, way)
        bed = FakeBed(C=3000.0)
        out = press(bed, target=100.0, slow="from_start", Z=R.derive(num, 100)["Z_solid"])
        self.assertGreater(len({v for step, v, _ in bed.moves if step <= out["hold"]["start_step"]}), 1)

    def test_a_stiff_bed_cannot_jump_over_the_band(self):
        """기록 (100 걸음) 사이에 압력이 대역을 건너뛰는 단단한 침대: 등록 속도로 누르기는 어느 읽음이든 대역 아래 끝에 닿으면 끝난다 (끝없이 누르지 않는다)."""
        for way in ("after_band", "from_start"):
            bed = FakeBed(C=6.0e6, M=2.0e4, H0=10.0)      # 기록 하나에 약 0.6 MPa (대역 너비 0.08)
            peak = []
            keep = bed.advance

            def advance(v, n, keep=keep, peak=peak):
                st = keep(v, n)
                peak.append(st.P_top_MPa)
                return st
            bed.advance = advance
            out = press(bed, target=4.0, v=0.3, slow=way, cap=200000, Z=2000.0)
            self.assertEqual(out["hold"]["n_records"], 21, way)
            self.assertLess(max(peak), 3 * 4.0, way)

    def test_step_cap_stops(self):
        with self.assertRaises(R.TechnicalStop) as e:
            press(FakeBed(C=1e-6), cap=5000)
        self.assertIn("상한", str(e.exception))

    def test_rise_in_the_hold_is_recorded(self):
        bed = FakeBed()
        bed.noise = lambda step: 0.8 if len(bed.moves) > 60 and bed.state.P_top_MPa > 49.6 and step % 1000 == 0 else 0.0
        out = press(bed)
        self.assertGreater(out["hold"]["P_max_MPa"], 50.5)

    def test_unload(self):
        bed = FakeBed()
        W = press(bed)["W_comp_fJ"]
        n0 = len(bed.moves)
        out = R.drive_unload(bed, 0.2, 0.05, 1e-4, W, 5000, 100)
        self.assertTrue(out["finished"])
        self.assertGreaterEqual(out["settled_steps"], 5000)
        self.assertTrue(all(v in (0.0, 0.2) for _, v, _ in bed.moves[n0:]))
        self.assertLessEqual(bed.state.P_top_MPa, 0.05)
        self.assertGreater(out["rows"][-1]["H_um"], out["rows"][0]["H_um"])

    def test_unload_counts_only_consecutive_records(self):
        bed = FakeBed()
        W = press(bed)["W_comp_fJ"]
        base = bed.step
        bed.noise = lambda step: 0.2 if step - base in range(60000, 60100) else 0.0
        out = R.drive_unload(bed, 0.2, 0.05, 1e-4, W, 5000, 100)
        good = [abs(r["p_vir_zz_MPa"]) <= 0.05 for r in out["rows"]]
        run = 0
        for ok in reversed(good):
            if not ok:
                break
            run += 1
        self.assertGreaterEqual((run - 1) * 100, 5000)

    def test_unload_needs_quiet_bed(self):
        bed = FakeBed()
        press(bed)
        with self.assertRaises(R.TechnicalStop):
            R.drive_unload(bed, 0.2, 0.05, 1e-4, 1e-9, 5000, 100, max_records=2000)       # KE / W 가 크면 끝나지 않는다


class BedReadings(unittest.TestCase):
    def test_overlap_tracker(self):
        """쌍마다 지금까지의 가장 큰 겹침 · 떨어지면 잊는다 (LAMMPS 도 이력을 지운다) · 반지름은 지금 값."""
        t = R.OverlapTracker(5.0, 5.0)
        at = lambda x2, R2: {1: (0.1, 1.0, 1.0, 0.5), 2: (x2, 1.0, 1.0, R2)}  # noqa: E731
        t.add(100, at(0.9, 0.5))                                 # 거리 0.8 → 겹침 0.2 → 한 쪽 0.1 / 0.5 = 0.2
        self.assertAlmostEqual(t.worst["side_over_R"], 0.2, places=12)
        t.add(200, at(1.0, 0.5))
        self.assertAlmostEqual(t.worst["side_over_R"], 0.2, places=12)
        self.assertEqual(t.worst["step"], 100)
        t.add(300, at(1.2, 0.5))                                 # 떨어짐
        t.add(400, at(1.05, 0.5))
        self.assertAlmostEqual(t.pairs[(1, 2)], 0.05, places=12)
        t.add(500, {1: (4.9, 1.0, 1.0, 0.5), 2: (0.3, 1.0, 1.0, 0.5)})      # 주기 경계 너머 거리 0.4
        self.assertAlmostEqual(t.worst["side_over_R"], 0.6, places=12)
        self.assertEqual(t.worst["step"], 500)

    def test_union_fraction(self):
        one = R.union_fraction([(2.0, 2.0, 2.0, 1.0)], 4.0, 4.0, 4.0, 200000, 3)
        self.assertAlmostEqual(one["phi"], 4 / 3 * math.pi / 64.0, delta=4 * one["standard_error"])
        # 두 구의 합집합 = 두 부피 − 렌즈 (거리 1 · 반지름 1): 렌즈 = 5π/12
        two = R.union_fraction([(1.5, 2.0, 2.0, 1.0), (2.5, 2.0, 2.0, 1.0)], 4.0, 4.0, 4.0, 200000, 3)
        self.assertAlmostEqual(two["phi"], (8 / 3 * math.pi - 5 * math.pi / 12) / 64.0, delta=4 * two["standard_error"])
        edge = R.union_fraction([(0.0, 0.0, 2.0, 1.0)], 4.0, 4.0, 4.0, 200000, 3)      # 주기 경계에 걸친 구
        self.assertAlmostEqual(edge["phi"], 4 / 3 * math.pi / 64.0, delta=4 * edge["standard_error"])
        self.assertEqual(one, R.union_fraction([(2.0, 2.0, 2.0, 1.0)], 4.0, 4.0, 4.0, 200000, 3))

    def test_seeded_start(self):
        a, b, c = (R.s0_positions(s, 50, 3.0, 8.0, 0.4) for s in (5, 5, 6))
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertTrue(all(0 <= x < 3 and 0 <= y < 3 and 0.4 <= z <= 7.6 for x, y, z in a))

    def test_contacts(self):
        """결합 대상 = 힘을 내는 쌍만 · 면적에서 등가 원반경 · 반지름 규칙은 봉인 모듈 그대로."""
        radii = {1: 0.5, 2: 0.52, 3: 0.55}
        rows = [(1, 2, 0.8, 120.0, math.pi * 0.09), (2, 3, 0.9, 0.0, 0.2), (1, 3, 1.0, 5.0, math.pi * 0.01)]
        out = R.contact_summary(rows, radii)
        self.assertEqual((out["n_touching"], out["n_active"], out["n_touching_without_force"]), (3, 2, 1))
        self.assertAlmostEqual(out["a_min_um"], 0.1, places=12)
        self.assertAlmostEqual(out["a_max_um"], 0.3, places=12)
        self.assertEqual(out["n_a_ge_R"], 0)
        self.assertGreaterEqual(out["n_log_bins"], 27)
        rows.append((1, 2, 0.8, 1.0, math.pi * 0.26))
        self.assertEqual(R.contact_summary(rows, radii)["n_a_ge_R"], 1)



# ───────────────────────── 6. 결합 만들기 · S4 유지 ─────────────────────────

class Bonding(unittest.TestCase):
    ATOMS = {1: (0.2, 1.0, 1.0, 0.50), 2: (1.0, 1.0, 1.0, 0.52), 3: (4.9, 1.0, 1.0, 0.55), 4: (2.0, 1.0, 1.0, 0.5)}
    ROWS = [(1, 2, 0.8, 50.0, math.pi * 0.04), (1, 3, 0.3, 10.0, math.pi * 0.09), (2, 4, 1.0, 0.0, math.pi * 0.01)]

    def build(self, rows, rule="hold"):
        return R.build_bonds(R.registered_numbers(), self.ATOMS, rows, 5.0, 5.0, 0.28, rule)

    def test_only_pairs_that_carry_force(self):
        b = self.build(self.ROWS)
        self.assertEqual([(x["i"], x["j"]) for x in b["bonds"]], [(1, 2), (1, 3)])
        self.assertEqual(b["n_touching_without_force"], 1)
        self.assertAlmostEqual(b["bonds"][1]["r0_um"], 0.3, places=12)            # 주기 경계 너머
        self.assertEqual([x["id"] for x in b["bonds"]], [1, 2])

    def test_radii_are_the_sealed_module_texts(self):
        import req04_weak_boundary as wb
        b = self.build(self.ROWS)
        req = [x["a_req_um"] for x in b["bonds"]]
        want = wb.log_radius_bins(req, [repr(0.50), repr(0.50)])
        self.assertEqual([x["a_used_um"] for x in b["bonds"]], list(want.a_used))
        self.assertAlmostEqual(float(req[0]), 0.2, places=12)
        self.assertEqual(len(b["types"]), want.n_types)
        for x in b["bonds"]:
            t = b["types"][x["type"] - 1]
            self.assertEqual(t.a_um, x["a_used_um"])
            self.assertEqual("%.12e" % t.crit[0], wb.critical_force_nN(x["a_used_um"], "0.28"))

    def test_shortest_period_is_the_widest_bond(self):
        b = self.build(self.ROWS)
        self.assertEqual(b["T_b_min_us"], min(t.T_b_us for t in b["types"]))
        widest = max(b["types"], key=lambda t: float(t.a_um))
        self.assertEqual(widest.T_b_us, b["T_b_min_us"])
        # 손 답: T = 2π √(m/2 ÷ k_r) · k_r = 2 E* a
        num = R.registered_numbers()
        k = 2.0 * 22.06e6 / (2 * (1 - 0.356 ** 2)) * float(widest.a_um)
        m = num["rho"] * 4 / 3 * math.pi * 0.125
        self.assertAlmostEqual(widest.T_b_us, 2 * math.pi * math.sqrt(0.5 * m / k), delta=1e-9)

    def test_force_without_area(self):
        """MDR 은 거의 풀린 접촉에서 힘은 있는데 면적이 0 인 쌍을 낸다 — 등록대로면 그 런의 S3 는 기술 HOLD 다."""
        rows = self.ROWS + [(1, 4, 0.9, 3.0, 0.0)]
        with self.assertRaises(R.TechnicalStop) as e:
            self.build(rows)
        self.assertIn("ac_source_invalid", str(e.exception))
        b = self.build(rows, rule="leave_unbonded")                             # 결과 전 개정이 있을 때만 고를 수 있는 길
        self.assertEqual((len(b["bonds"]), b["n_force_without_area"]), (2, 1))
        self.assertAlmostEqual(b["force_share_without_area"], 3.0 / 63.0, places=14)
        self.assertEqual(self.build(self.ROWS)["force_share_without_area"], 0.0)

    def test_later_items_must_build_the_same_bonds(self):
        """F0-6 · F0-7 의 결합 표가 F0-5 와 한 글자라도 다르면 멈춘다."""
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            R.write_rows(t / "S2_end_atoms.tsv", ("id", "x_um", "y_um", "z_um", "R_um"),
                         ({"id": str(i), "x_um": R.g17(a[0]), "y_um": R.g17(a[1]), "z_um": R.g17(a[2]), "R_um": R.g17(a[3])} for i, a in self.ATOMS.items()))
            R.write_rows(t / "S2_end_contacts.tsv", ("i", "j", "dist_um", "F_n_nN", "area_um2"),
                         ({"i": str(r[0]), "j": str(r[1]), "dist_um": R.g17(r[2]), "F_n_nN": R.g17(r[3]), "area_um2": R.g17(r[4])} for r in self.ROWS))
            ctx = lambda item: types.SimpleNamespace(item=item, num=dict(R.registered_numbers(), L_um=5.0), choices=R.demo_choices(), folder=t / item)  # noqa: E731
            go = lambda item: R.prepare(ctx(item), 10, t, {"H_S2_um": 2.0}, t / item / "P10")  # noqa: E731
            with self.assertRaises(R.TechnicalStop):                             # F0-5 의 표가 없다
                go("f06")
            go("f05")
            shutil.rmtree(t / "f06")
            go("f06")
            table = t / "f05" / "P10" / "bond_table.tsv"
            table.write_text(table.read_text(encoding="utf-8").replace("0.2", "0.3", 1), encoding="utf-8")
            with self.assertRaises(R.TechnicalStop):
                go("f07")

    def test_too_wide_contact_is_not_moved(self):
        rows = [(1, 2, 0.8, 50.0, math.pi * 0.2501)]
        for rule in ("hold", "leave_unbonded"):
            with self.assertRaises(R.TechnicalStop):
                self.build(rows, rule)

    def test_mass_is_kept(self):
        num = R.registered_numbers()
        text = R.bonded_data(num, self.ATOMS, self.build(self.ROWS), 5.0, 5.0)
        rows = [ln.split() for ln in text.split("Atoms # bpm/sphere\n\n")[1].split("\n\n")[0].split("\n")]
        for r in rows:
            d, rho = float(r[3]), float(r[4])
            self.assertAlmostEqual(rho * math.pi / 6 * d ** 3, 1.64 * math.pi / 6, delta=1e-13)
            self.assertEqual(0.5 * d, self.ATOMS[int(r[0])][3])


class HoldAtDrivingPressure(unittest.TestCase):
    def test_two_holds_in_a_row(self):
        bed = FakeBed(C=1.0e5, M=5000.0)
        out = R.drive_s4(bed, (2.5, 3.0), 0.1, 10000, 0.01, 100, 20, 2000.0, 0.001, "from_start", 10 ** 7)
        self.assertEqual([h["P_op_MPa"] for h in out["holds"]], [2.5, 3.0])
        for h in out["holds"]:
            self.assertEqual(h["n_records"], 101)
            self.assertEqual(h["end_step"] - h["start_step"], 10000)
        self.assertGreater(out["holds"][1]["start_step"], out["holds"][0]["end_step"])
        self.assertEqual(out["holds"][1]["interval_start_step"], out["holds"][0]["end_step"])

    def test_one_stage_limit_for_both_holds(self):
        """S4 는 한 단계다 — 상한 (기대 걸음의 3 배 · L212) 은 두 유지를 합친 걸음에 건다."""
        go = lambda cap: R.drive_s4(FakeBed(C=1.0e5, M=5000.0), (2.5, 3.0), 0.1, 10000, 0.01, 100, 20, 2000.0, 0.001, "from_start", cap)  # noqa: E731
        need = go(10 ** 7)["holds"][-1]["end_step"]
        go(need)
        with self.assertRaises(R.TechnicalStop):
            go(need - 100)

    def test_settling_is_judged_by_the_sealed_module(self):
        """느리게 다가가는 유지는 (ㄷ) 에 걸리고 · 2.5 가 미정착이면 3.0 도 N/A 다."""
        rec = lambda f: [(100 * k, repr(f(k)), repr(0.9 * f(k))) for k in range(0, 101)]  # noqa: E731
        slow, flat = (lambda k: 2.5 * (1 - 0.01 * math.exp(-k / 30.0))), (lambda k: 2.5)
        self.assertEqual(R.settle_words(rec(flat), 2.5, 0), [])
        self.assertEqual(R.settle_words(rec(slow), 2.5, 0), ["(ㄷ) P_plate", "(ㄷ) p_vir"])
        self.assertEqual(R.settle_words(rec(flat)[:-1], 2.5, 0), ["(ㄱ)"])

    def test_virial_sign(self):
        """핀 판의 결합 비리얼은 인장에서 양이다 — 압축 양으로 적을 때 뒤집는다 (표준 판이면 그대로)."""
        self.assertEqual(R.compressive(120.0, tension_positive=True), -120.0)
        self.assertEqual(R.compressive(120.0, tension_positive=False), 120.0)


if __name__ == "__main__":
    random.seed(0)
    argv = [a for a in sys.argv if a != "--selftest"] if "--selftest" in sys.argv else sys.argv
    unittest.main(argv=argv)
