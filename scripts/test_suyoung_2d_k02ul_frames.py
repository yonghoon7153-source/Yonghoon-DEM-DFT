#!/usr/bin/env python3
"""수영 2D K02 영상용 프레임 도구 시험 — 시험 먼저 (개발 자료 · 영상 그림용 · 판정에 쓰지 않음).

대상 = scripts/suyoung_2d_k02ul_frames.py (K02 한 팔 다시 돌리기 + 입자 위치 프레임 · 기본 끔) ·
       docs/data/suyoung_2d_k02ul_frames_20261208/ (hit2 셸 도구 k02f.sh · md5 블록 · 블록 생성기).

핵심 단언
  * 핀 파일 (드라이버 둘 · 엔진 원천 7 · step1 드라이버) 은 바이트 그대로다 (sha256 = 코드 핀 7b311b1e5 의 내용).
  * 기본 길 (프레임 끔) = 핀 드라이버 run_3b_arm 을 K02 러너 (scripts/run_stepA2d_k02ul.py) 의
    driver_call_kwargs 와 같은 인자로 한 번 부를 뿐이다 → trace.csv · result.json · receipt.json 이 직접 부른 것과 비트로 같다.
  * 프레임을 켜도 같은 세 파일이 비트로 같다 — 기록기는 상태를 읽기만 한다 (각본 물리로 가압 → 탈압 끝까지 ·
    실제 핀 물리로 짧은 접두 A · F 둘).
  * 프레임은 0 걸음 · N 걸음마다 · 마지막 가압 걸음 · 마지막 걸음에 있고, 담긴 배열 = 그 걸음의 상태 그대로다.
  * trace 대조기 = 비트 같음 또는 첫 차이 (행 · step · 열 · 두 값).
  * 셸 도구 = 판 · 코드 핀 · 시험 접두가 하나라도 어긋나면 띄우지 않는다 (check && start).

돌리는 법 (리포 뿌리에서):
  python3 -I -X utf8 -B scripts/test_suyoung_2d_k02ul_frames.py
  K02F_TEST_BUNDLE=<12-07 k02ul_full.tgz 를 푼 k02ul_20261207 폴더> python3 -I -X utf8 -B scripts/test_suyoung_2d_k02ul_frames.py
     → 묶음이 있으면 12-07 원본과의 접두 대조 · 셸 도구 첫 차이 길을 더 본다 (없으면 그 시험만 건너뜀).
"""
from __future__ import annotations

import os

for _key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_key, "1")      # numpy 를 부르기 전에 — 12-07 런 · 도구 CLI 와 같은 단일 스레드 BLAS

import contextlib  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import stat  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
import unittest  # noqa: E402
from pathlib import Path  # noqa: E402
from unittest import mock  # noqa: E402

import numpy as np  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_planA_step2_driver as s2  # noqa: E402

KIT = REPO / "docs" / "data" / "suyoung_2d_k02ul_frames_20261208"
TOOL_SH = KIT / "k02f.sh"
BLOCK = KIT / "block.txt"
MAKE_BLOCK = KIT / "make_block.py"
RECORD = REPO / "docs" / "data" / "suyoung_2d_k02ul_20261207"
WRAPPER = REPO / "scripts" / "suyoung_2d_k02ul_frames.py"
BUNDLE = os.environ.get("K02F_TEST_BUNDLE")
CHOSEN = ("K02UL_A05_g16_s303", "K02UL_F05_g16_s303")

# 코드 핀 7b311b1e5 의 내용 (git archive 7b311b1e5 · 12-08 · 이 트리와 같음)
PIN_FILES = {
    "scripts/dem_suyoung_sf2d_dev.py": "6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4",
    "scripts/suyoung_u6_first_dev.py": "5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5",
    "scripts/suyoung_multicontact_dev.py": "acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645",
    "scripts/suyoung_u6b_dev.py": "50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762",
    "docs/reviews/suyoung_floor_contact_20261123/material_floor.py":
        "4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b",
    "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py":
        "95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297",
    "docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py":
        "8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08",
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py":
        "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "scripts/suyoung_planA_step1_driver.py": "9fee86bf17b1f8a743369a868bda7a42237ff81fa93fc5545fb010b16dc612d5",
    "scripts/suyoung_planA_step2_driver.py": "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8",
}

import suyoung_2d_k02ul_frames as W  # noqa: E402  (시험 먼저 커밋에서는 이 줄에서 ModuleNotFoundError)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _md5(raw: bytes) -> str:
    return hashlib.md5(raw).hexdigest()


# ---------------------------------------------------------------------------
# 각본 물리 — 핀 드라이버 run_3b_arm 은 그대로 돌리고 상태 자리만 각본 (MPM 0 걸음)
# ---------------------------------------------------------------------------

SYN_W = 0.70
SYN_LAM, SYN_MU = 1.846, 1.0
SYN_R_MIN = 3.5                 # grid = round(16 / 7) = 2
_SYN_CP = math.sqrt(SYN_LAM + 2.0 * SYN_MU)
SYN_DT = 0.30 / (2 * _SYN_CP)
SYN_VW = 0.034 * math.sqrt(SYN_MU)
SYN_N_UNLOAD = math.ceil((0.15 * SYN_W) / (SYN_VW * SYN_DT))     # 41
SYN_K_U = 25                     # 25 걸음 평균이 처음 0.40 을 넘는 걸음
SYN_PTS = 6                      # SE 원판 하나당 물질점
SYN_AM0 = np.array([[0.30, 0.60], [0.60, 0.60]])
SYN_BASE = np.array([[0.30 + 0.01 * i, 0.30 + 0.002 * (i % 3)] for i in range(2 * SYN_PTS)])
CLOCK = [0.0]
STEP_HOOK = [None]               # 각본 상태의 step 안에서 부를 것 (예외 시험)


def exp_x(k):
    return SYN_BASE + 1e-3 * k * np.array([0.5, -1.0]) + 1e-7 * np.sin(np.arange(2 * SYN_PTS))[:, None]


def exp_F(k):
    f = np.zeros((2 * SYN_PTS, 2, 2))
    f[:, 0, 0] = 1.0 - 1e-3 * k
    f[:, 1, 1] = 1.0 + 2e-4 * k + 1e-5 * np.arange(2 * SYN_PTS)
    f[:, 0, 1] = 3e-4 * k
    return f


def exp_am(k):
    return SYN_AM0 + 2e-3 * k


def exp_theta(k):
    return 0.01 * k * np.arange(1, 3, dtype=float)


def fake_pack(n_disks=64, kappa_target=0.20, phi0_target=0.70, seed=101, **_kw):
    return dict(
        centers=np.array([[0.30, 0.30], [0.50, 0.30], [0.30, 0.60], [0.60, 0.60]]),
        radii=np.array([0.05, 0.05, 0.06, 0.06]),
        is_rigid=np.array([False, False, True, True]),
        lo=0.15, width=SYN_W, r_mean=SYN_R_MIN, r_min=SYN_R_MIN, r_max=SYN_R_MIN,
        phi0=0.70, kappa_actual=0.20, n_disks=int(n_disks), n_se=2, n_am=2, max_overlap=0.0, seed=int(seed),
        pack_sha256=[_sha(f"syn-pack-{seed}-{i}".encode()) for i in range(3)],
    )


def fake_material(_engine, nu=0.49):
    return types.SimpleNamespace(LAM=SYN_LAM, MU=SYN_MU)


class FramesScriptedState:
    """CoupledMPMDEMState 자리 — 기록기가 읽는 속성 (x · elastic · se_ids · volume · rigid) 을 걸음마다 각본대로 바꾼다."""

    def __init__(self, engine=None, material=None, se_centers=None, se_radii=None, rigid=None, lo=None,
                 width=None, grid=None, dt=None, single_se_field=None, mu=None, bilateral_am=False, rigid_dem_kn=50.0):
        self.rigid = rigid
        self.n_am = len(rigid.radius)
        self.n_se = len(se_centers)
        self.lo, self.width, self.grid, self.dt = float(lo), float(width), int(grid), float(dt)
        self.se_ids = np.repeat(np.arange(self.n_se), SYN_PTS)
        self.volume = np.full(len(self.se_ids), 0.01)
        self.k = 0
        self.k_u = None
        self.max_pen = 0.0
        self._set(0)

    def _set(self, k):
        self.x = exp_x(k)
        self.elastic = exp_F(k)
        self.rigid.x = exp_am(k)
        self.rigid.theta = exp_theta(k)

    def se_disk_centers(self):
        cnt = np.bincount(self.se_ids, minlength=self.n_se)
        return np.column_stack([np.bincount(self.se_ids, weights=self.x[:, d], minlength=self.n_se) / cnt
                                for d in range(2)])

    def step(self, height, wall_speed):
        self.k += 1
        k = self.k
        if STEP_HOOK[0] is not None:
            STEP_HOOK[0](k)
        if wall_speed > 0:
            p_bot = 0.405
            p_top = p_bot
            phi = 0.70 + 0.005 * k
        else:
            if self.k_u is None:
                self.k_u = k - 1
            m = k - self.k_u
            p_top = 0.0 if m >= 20 else 0.05
            p_bot = p_top
            phi = 0.70 + 0.005 * self.k_u - 0.001 * m
        self._set(k)
        jb = p_bot * self.dt * self.width
        jt = p_top * self.dt * self.width
        return dict(j_bot_se=0.2 * jb, j_bot_am=0.8 * jb, j_top_se=jt, j_top_am=0.0, phi_m=phi, phi_d=phi - 0.002,
                    kinetic_energy=1e-6, momentum_y_residual=0.0, floor_max_penetration=0.0)


class FakeEngine:
    def source_record(self):
        return {f"synthetic/source_{i}.py": _sha(f"src{i}".encode()) for i in range(7)}


@contextlib.contextmanager
def syn_patches():
    CLOCK[0] = 0.0
    STEP_HOOK[0] = None
    fake_time = types.SimpleNamespace(monotonic=lambda: CLOCK[0], time_ns=time.time_ns)
    with mock.patch.object(s2, "generate_loose_polydisperse_packing", fake_pack), \
            mock.patch.object(s2, "make_3b_elastic_material", fake_material), \
            mock.patch.object(s2, "CoupledMPMDEMState", FramesScriptedState), \
            mock.patch.object(s2, "time", fake_time):
        try:
            yield
        finally:
            STEP_HOOK[0] = None


def k02_kwargs(arm: str, out: Path, max_steps=None) -> dict:
    """K02 러너 driver_call_kwargs 와 같은 꼴을 손으로 적은 것 (직접 부르는 기준)."""
    contact = arm.split("_")[1][0]
    cells = int(arm.split("_")[2][1:])
    seed = int(arm.split("_")[3][1:])
    return dict(kappa_target=0.2, contact=contact, mu=0.5, cells_min_d=cells, n_disks=64, seed=seed, out=out,
                do_unload=True, max_steps_override=max_steps, kind="RUN", limit_s=43200.0)


def three_files(out: Path) -> dict:
    return {n: (out / n).read_bytes() for n in ("trace.csv", "result.json", "receipt.json")}


def _strip_time(files: dict) -> dict:
    """실제 물리는 elapsed_s (벽시계) 만 다르다 → result 에서 빼고 receipt 의 result_sha256 도 뺀다."""
    res = json.loads(files["result.json"])
    res.pop("elapsed_s")
    rc = json.loads(files["receipt.json"])
    rc.pop("result_sha256")
    return dict(trace=files["trace.csv"], result=json.dumps(res, sort_keys=True), receipt=json.dumps(rc, sort_keys=True))


class _Tmp(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix="k02f_test_")
        self.tmp = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()


# ---------------------------------------------------------------------------
# A. 핀 · 상수 · 인자 (MPM 0 걸음)
# ---------------------------------------------------------------------------

class A_PinsAndArgs(_Tmp):
    def test_A1_code_manifest_is_pin_content(self):
        self.assertEqual(dict(W.CODE_FILES), PIN_FILES)
        for rel, sha in PIN_FILES.items():
            self.assertEqual(_sha((REPO / rel).read_bytes()), sha, rel)
        self.assertEqual(W.CODE_PIN, "7b311b1e5e78c0724596007b0f14291233a6ffcd")

    def test_A2_manifest_agrees_with_k02_runner_and_engine_pins(self):
        src = (REPO / "scripts/run_stepA2d_k02ul.py").read_text(encoding="utf-8")
        for rel in ("scripts/suyoung_planA_step2_driver.py",
                    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py"):
            self.assertIn(f'"{rel}":\n        "{PIN_FILES[rel]}"', src)
        eng = (REPO / "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py").read_text(encoding="utf-8")
        for rel in list(PIN_FILES)[:7]:
            self.assertIn(PIN_FILES[rel], eng, rel)

    def test_A3_driver_kwargs_equal_k02_runner(self):
        import run_stepA2d_k02ul as R
        self.assertEqual(set(W.ARMS), {a[0] for a in R.ARMS})
        for arm, contact, cells, seed in R.ARMS:
            spec = dict(kappa_target=R.KAPPA, contact=contact, mu=R.MU, cells_min_d=cells, n_disks=R.N_DISKS,
                        seed=seed, limit_s=R.LIMIT_S)
            out = self.tmp / arm
            self.assertEqual(W.driver_kwargs(arm, out), R.driver_call_kwargs(spec, out), arm)
            self.assertEqual(W.driver_kwargs(arm, out), k02_kwargs(arm, out), arm)
        self.assertEqual(W.driver_kwargs(CHOSEN[0], self.tmp, max_steps=7)["max_steps_override"], 7)
        with self.assertRaises(W.Stop):
            W.driver_kwargs("K02UL_A05_g20_s303", self.tmp)

    def test_A4_expected_trace_hashes_equal_1207_record(self):
        self.assertEqual(set(W.EXPECTED), set(W.ARMS))
        for arm, exp in W.EXPECTED.items():
            res = json.loads((RECORD / arm / "result.json").read_text(encoding="utf-8"))
            rc = json.loads((RECORD / arm / "receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(exp["trace_sha256"], res["trace_sha256"], arm)
            self.assertEqual(exp["trace_sha256"], rc["trace_sha256"], arm)
            self.assertEqual(exp["rows"], rc["rows"], arm)
            self.assertEqual(exp["steps"], res["steps_done"], arm)
            self.assertEqual(exp["rows"], exp["steps"] + 1, arm)
            self.assertRegex(exp["prefix100_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(W.SMOKE_PREFIX_STEPS, 100)

    def test_A5_verify_code_refuses_changed_or_missing(self):
        root = self.tmp / "code"
        for rel in PIN_FILES:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / rel, root / rel)
        self.assertEqual(W.verify_code(root), PIN_FILES)
        for rel in PIN_FILES:                       # 열 파일 하나씩 — 어느 하나를 건너뛰어도 잡힌다
            victim = root / rel
            good = victim.read_bytes()
            raw = bytearray(good)
            raw[100] ^= 1
            victim.write_bytes(bytes(raw))
            with self.assertRaisesRegex(W.Stop, re.escape(rel)):
                W.verify_code(root)
            victim.unlink()
            with self.assertRaisesRegex(W.Stop, re.escape(rel)):
                W.verify_code(root)
            victim.write_bytes(good)
        self.assertEqual(W.verify_code(root), PIN_FILES)

    def test_A6_wrapper_source_is_paste_safe(self):
        raw = WRAPPER.read_bytes()
        for bad in (b"\x21", b"\t", b"\r"):
            self.assertNotIn(bad, raw)
        self.assertTrue(raw.endswith(b"\n") and not raw.endswith(b"\n\n"))
        text = raw.decode("utf-8")
        self.assertNotRegex(text, r"/home/|/root/|[A-Za-z0-9_.-]+@[A-Za-z0-9_-]+\.[A-Za-z]")


# ---------------------------------------------------------------------------
# B. 각본 물리 — 가압 → 탈압 끝까지 (핀 드라이버 코드 그대로)
# ---------------------------------------------------------------------------

class B_Scripted(_Tmp):
    ARM = "K02UL_A05_g16_s303"

    def _direct(self, out):
        with syn_patches():
            s2.run_3b_arm(FakeEngine(), **k02_kwargs(self.ARM, out))
        return three_files(out)

    def _wrapped(self, out, every, frames=None):
        with syn_patches():
            res, man = W.run_arm(s2, FakeEngine(), self.ARM, out, every=every, frames=frames)
            self.assertIs(s2.CoupledMPMDEMState, FramesScriptedState)     # 기록기 자리는 되돌려 놓는다
        return three_files(out), res, man

    def test_B1_default_and_frames_bit_identical_to_direct(self):
        direct = self._direct(self.tmp / "direct")
        off, _res0, man0 = self._wrapped(self.tmp / "off", 0)
        on, res7, man7 = self._wrapped(self.tmp / "on", 7, frames=self.tmp / "on.frames")
        self.assertIsNone(man0)
        self.assertFalse((self.tmp / "off.frames").exists())
        for name in ("trace.csv", "result.json", "receipt.json"):
            self.assertEqual(off[name], direct[name], f"끔 · {name}")
            self.assertEqual(on[name], direct[name], f"켬 · {name}")
        lines = direct["trace.csv"].split(b"\r\n")
        self.assertEqual(len(lines) - 2, 1 + SYN_K_U + SYN_N_UNLOAD)           # INITIAL + 가압 + 탈압
        self.assertEqual(res7["steps_done"], SYN_K_U + SYN_N_UNLOAD)

    def test_B2_frames_at_expected_steps_hold_exact_state(self):
        _f, _res, man = self._wrapped(self.tmp / "on", 7, frames=self.tmp / "on.frames")
        last = SYN_K_U + SYN_N_UNLOAD
        want = sorted({0, *range(7, last + 1, 7), SYN_K_U, last})
        got = [f["k"] for f in man["frames"]]
        self.assertEqual(got, want)
        for f in man["frames"]:
            k = f["k"]
            path = self.tmp / "on.frames" / f["file"]
            self.assertEqual(_sha(path.read_bytes()), f["sha256"])
            with np.load(path) as z:
                self.assertEqual(int(z["k"]), k)
                phase = {0: "INITIAL", 1: "LOAD", 2: "UNLOAD"}[int(z["phase"])]
                self.assertEqual(phase, f["phase"])
                self.assertEqual(phase, "INITIAL" if k == 0 else ("LOAD" if k <= SYN_K_U else "UNLOAD"), k)
                np.testing.assert_array_equal(z["se_x"], exp_x(k).astype(np.float32))
                self.assertEqual(z["se_x"].dtype, np.float32)
                np.testing.assert_array_equal(z["se_J"], np.linalg.det(exp_F(k)).astype(np.float32))
                np.testing.assert_array_equal(z["am_x"], exp_am(k))
                np.testing.assert_array_equal(z["am_theta"], exp_theta(k))
                if k == 0:
                    self.assertEqual(float(z["height"]), SYN_W)
                elif k <= SYN_K_U:
                    self.assertEqual(float(z["height"]), SYN_W - SYN_DT * k * SYN_VW)
        self.assertEqual(man["count"], len(want))
        self.assertEqual(man["last_load_step"], SYN_K_U)
        self.assertEqual(man["last_step"], last)
        with np.load(self.tmp / "on.frames" / "static.npz") as z:
            np.testing.assert_array_equal(z["se_ids"], np.repeat(np.arange(2), SYN_PTS))
            np.testing.assert_array_equal(z["se_volume"], np.full(2 * SYN_PTS, 0.01))
            np.testing.assert_array_equal(z["am_radius"], np.array([0.06, 0.06]))
            self.assertEqual(float(z["lo"]), 0.15)
            self.assertEqual(float(z["width"]), SYN_W)
        disk = json.loads((self.tmp / "on.frames" / "frames_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(disk["frames"], man["frames"])
        self.assertIs(disk["used_for_verdict"], False)
        self.assertEqual(disk["label"], "DEVELOPMENT_DATA_ONLY")

    def test_B3_frame_every_step_and_restore_after_exception(self):
        _f, _res, man = self._wrapped(self.tmp / "e1", 1, frames=self.tmp / "e1.frames")
        self.assertEqual([f["k"] for f in man["frames"]], list(range(0, SYN_K_U + SYN_N_UNLOAD + 1)))

        def boom(k):
            if k == 30:
                raise ArithmeticError("scripted nonfinite")
        with syn_patches():
            STEP_HOOK[0] = boom
            with self.assertRaises(ArithmeticError):
                W.run_arm(s2, FakeEngine(), self.ARM, self.tmp / "ex", every=10, frames=self.tmp / "ex.frames")
            self.assertIs(s2.CoupledMPMDEMState, FramesScriptedState)
        man = json.loads((self.tmp / "ex.frames" / "frames_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual([f["k"] for f in man["frames"]], [0, 10, 20, 25])
        self.assertEqual(man["status"], "DRIVER_EXCEPTION")

    def test_B4_recorder_reads_only(self):
        rec = W.FrameRecorder(self.tmp / "ro.frames", 1, arm=self.ARM)
        rigid = types.SimpleNamespace(x=exp_am(3).copy(), theta=exp_theta(3).copy(), radius=np.array([0.06, 0.06]))
        st = types.SimpleNamespace(x=exp_x(3).copy(), elastic=exp_F(3).copy(), se_ids=np.repeat(np.arange(2), SYN_PTS),
                                   volume=np.full(2 * SYN_PTS, 0.01), rigid=rigid, n_am=2, lo=0.15, width=SYN_W,
                                   grid=2, dt=SYN_DT)
        before = (st.x.copy(), st.elastic.copy(), rigid.x.copy(), rigid.theta.copy())
        ids = (id(st.x), id(st.elastic), id(rigid.x), id(rigid.theta))
        rec.attach(st)
        rec.before_step(st, 0.6, SYN_VW)
        rec.after_step(st, 0.6, SYN_VW)
        rec.finish(ok=True)
        self.assertEqual(ids, (id(st.x), id(st.elastic), id(rigid.x), id(rigid.theta)))
        for a, b in zip(before, (st.x, st.elastic, rigid.x, rigid.theta)):
            np.testing.assert_array_equal(a, b)
            self.assertEqual(a.dtype, b.dtype)
        with self.assertRaises(W.Stop):
            W.FrameRecorder(self.tmp / "ro.frames", 1, arm=self.ARM).attach(st)    # 있는 프레임 폴더를 덮지 않는다

    def test_B5_run_refuses_existing_out_or_frames(self):
        (self.tmp / "x").mkdir()
        with syn_patches():
            with self.assertRaises(W.Stop):
                W.run_arm(s2, FakeEngine(), self.ARM, self.tmp / "x", every=0)
            (self.tmp / "y.frames").mkdir()
            with self.assertRaises(W.Stop):
                W.run_arm(s2, FakeEngine(), self.ARM, self.tmp / "y", every=5, frames=self.tmp / "y.frames")
            with self.assertRaises(W.Stop):
                W.run_arm(s2, FakeEngine(), self.ARM, self.tmp / "z", every=5)              # 켰는데 폴더가 없음
        self.assertFalse((self.tmp / "y").exists())


# ---------------------------------------------------------------------------
# C. 실제 핀 물리 — 짧은 접두 (g12 · A 와 F · 기본 끔 = 직접 = 켬)
# ---------------------------------------------------------------------------

class C_RealShortPrefix(_Tmp):
    STEPS = 6

    def _three(self, arm):
        d = self.tmp / f"{arm}.direct"
        s2.run_3b_arm(s2.load_engine(REPO), **k02_kwargs(arm, d, max_steps=self.STEPS))
        off = self.tmp / f"{arm}.off"
        W.run_arm(s2, s2.load_engine(REPO), arm, off, every=0, max_steps=self.STEPS)
        on = self.tmp / f"{arm}.on"
        _res, man = W.run_arm(s2, s2.load_engine(REPO), arm, on, every=3, frames=self.tmp / f"{arm}.on.frames",
                              max_steps=self.STEPS)
        return three_files(d), three_files(off), three_files(on), man

    def _check(self, arm):
        d, off, on, man = self._three(arm)
        for name, x in (("끔", off), ("켬", on)):
            self.assertEqual(_strip_time(x), _strip_time(d), f"{arm} {name}")
            self.assertEqual(x["trace.csv"], d["trace.csv"], f"{arm} {name} trace 비트")
        self.assertEqual([f["k"] for f in man["frames"]], [0, 3, 6])
        return man

    def test_C1_A05_g12_s303(self):
        arm = "K02UL_A05_g12_s303"
        man = self._check(arm)
        pack = s2.generate_loose_polydisperse_packing(n_disks=64, kappa_target=0.2, phi0_target=0.70, seed=303)
        grid = round(12 / (2.0 * pack["r_min"]))
        se = ~pack["is_rigid"]
        x0, ids0, vol0 = s2.seed_polydisperse_se_disks(pack["centers"][se], pack["radii"][se], grid)
        fdir = self.tmp / f"{arm}.on.frames"
        with np.load(fdir / man["frames"][0]["file"]) as z:
            np.testing.assert_array_equal(z["se_x"], x0.astype(np.float32))
            np.testing.assert_array_equal(z["se_J"], np.ones(len(x0), dtype=np.float32))
            np.testing.assert_array_equal(z["am_x"], pack["centers"][pack["is_rigid"]])
            np.testing.assert_array_equal(z["am_theta"], np.zeros(int(pack["is_rigid"].sum())))
        with np.load(fdir / man["frames"][2]["file"]) as z:
            self.assertEqual(z["se_x"].shape, (len(x0), 2))
            self.assertTrue(np.isfinite(z["se_x"]).all() and np.isfinite(z["se_J"]).all())
            self.assertGreater(float(np.abs(z["se_x"] - x0.astype(np.float32)).max()), 0.0)
        with np.load(fdir / "static.npz") as z:
            np.testing.assert_array_equal(z["se_ids"], ids0)
            np.testing.assert_array_equal(z["se_volume"], vol0)
            self.assertEqual(int(z["grid"]), grid)

    def test_C2_F05_g12_s303(self):
        self._check("K02UL_F05_g12_s303")

    @unittest.skipUnless(BUNDLE, "K02F_TEST_BUNDLE 없음 — 12-07 원본 접두 대조는 건너뜀")
    def test_C3_bundle_prefix_hash_and_compare(self):
        for arm in CHOSEN:
            raw = (Path(BUNDLE) / arm / "trace.csv").read_bytes()
            self.assertEqual(_sha(raw), W.EXPECTED[arm]["trace_sha256"])
            lines = raw.split(b"\r\n")
            prefix = b"".join(ln + b"\r\n" for ln in lines[:W.SMOKE_PREFIX_STEPS + 2])
            self.assertEqual(_sha(prefix), W.EXPECTED[arm]["prefix100_sha256"], arm)
            self.assertTrue(W.compare_traces(raw, raw)["match"])


# ---------------------------------------------------------------------------
# D. trace 대조기 (비트 같음 또는 첫 차이)
# ---------------------------------------------------------------------------

def make_trace(rows: int, *, edit=None, lf=False) -> bytes:
    head = ",".join(s2.S3B_COLUMNS)
    out = [head]
    for k in range(rows):
        phase = "INITIAL" if k == 0 else ("LOAD" if k < rows - 3 else "UNLOAD")
        cells = [str(k), repr(k * 0.25), phase] + [repr(0.1 * k + 0.001 * j) for j in range(15)]
        if edit and k in edit:
            for col, val in edit[k].items():
                cells[s2.S3B_COLUMNS.index(col)] = val
        out.append(",".join(cells))
    eol = "\n" if lf else "\r\n"
    return (eol.join(out) + eol).encode("ascii")


class D_Compare(unittest.TestCase):
    def test_D1_exact(self):
        t = make_trace(12)
        r = W.compare_traces(t, t)
        self.assertTrue(r["match"])
        self.assertIsNone(r["first_difference"])
        self.assertEqual((r["rows_new"], r["rows_orig"], r["columns"]), (12, 12, 18))

    def test_D2_first_numeric_difference(self):
        a = make_trace(12)
        b = make_trace(12, edit={5: {"phi_d": "0.12345"}, 8: {"height": "9.0"}})
        r = W.compare_traces(b, a)
        self.assertFalse(r["match"])
        fd = r["first_difference"]
        self.assertEqual((fd["kind"], fd["row"], fd["step"], fd["column"]), ("cell", 5, "5", "phi_d"))
        self.assertEqual((fd["new"], fd["orig"]), ("0.12345", repr(0.1 * 5 + 0.001 * 2)))
        self.assertAlmostEqual(fd["abs_diff"], abs(0.12345 - (0.1 * 5 + 0.001 * 2)))

    def test_D3_row_count_and_prefix(self):
        a = make_trace(12)
        b = b"".join(ln + b"\r\n" for ln in a.split(b"\r\n")[:11])         # 머리 + 앞 10 행 (짧은 시험 접두 꼴)
        r = W.compare_traces(b, a)
        self.assertFalse(r["match"])
        self.assertEqual(r["first_difference"]["kind"], "row_count")
        self.assertEqual((r["rows_new"], r["rows_orig"]), (10, 12))
        c = make_trace(12, edit={11: {"phi_m": "7.0"}})
        self.assertTrue(W.compare_traces(c, a, rows=10)["match"])
        self.assertFalse(W.compare_traces(c, a)["match"])
        p = W.compare_traces(b, a, rows=10)
        self.assertTrue(p["match"])
        self.assertEqual(p["rows_compared"], 10)

    def test_D4_header_and_format(self):
        a = make_trace(5)
        bad = a.replace(b"phi_d", b"phi_x", 1)
        self.assertEqual(W.compare_traces(bad, a)["first_difference"]["kind"], "header")
        lf = make_trace(5, lf=True)
        r = W.compare_traces(lf, a)
        self.assertFalse(r["match"])
        self.assertEqual(r["first_difference"]["kind"], "format")
        nonascii = a.replace(b"LOAD", "LOÄD".encode("utf-8"), 1)
        self.assertEqual(W.compare_traces(nonascii, a)["first_difference"]["kind"], "format")

    def test_D5_cli_compare(self):
        with tempfile.TemporaryDirectory(prefix="k02f_cmp_") as td:
            a, b = Path(td) / "a.csv", Path(td) / "b.csv"
            a.write_bytes(make_trace(8))
            b.write_bytes(make_trace(8, edit={3: {"o10_nonaff_over_d0": "1e-9"}}))
            r1 = subprocess.run([sys.executable, "-I", "-B", str(WRAPPER), "compare", "--new", str(a), "--orig", str(a)],
                                capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertIn("EXACT_MATCH", r1.stdout)
            r2 = subprocess.run([sys.executable, "-I", "-B", str(WRAPPER), "compare", "--new", str(b), "--orig", str(a)],
                                capture_output=True, text=True)
            self.assertEqual(r2.returncode, 4, r2.stderr)
            self.assertIn("DIFFERENT", r2.stdout)
            self.assertIn("o10_nonaff_over_d0", r2.stdout)


# ---------------------------------------------------------------------------
# E. 블록 · 셸 도구 (가짜 HOME · 가짜 해석기 — 실제 긴 런 0)
# ---------------------------------------------------------------------------

FAKE_PY = r"""#!/bin/bash
# 시험용 가짜 해석기: 판 확인 줄은 FAKE_PYV · FAKE_NPV 를 찍고, 그 밖은 모드대로
case " $* " in
  *K02F_VERSION_PROBE*) echo "K02F_VERSION_PROBE ${FAKE_PYV:-3.14.4} ${FAKE_NPV:-2.5.5}"; exit 0;;
esac
echo "$*" >> "${FAKE_LOG:-/dev/null}"
args=("$@"); sub=""; out=""; frames=""; receipt=""; arm=""; maxs=""
for ((i=0; i<${#args[@]}; i++)); do
  case "${args[$i]}" in
    run|compare|verify-code|env) [ -z "$sub" ] && sub="${args[$i]}";;
    --out) out="${args[$((i+1))]}";;
    --frames) frames="${args[$((i+1))]}";;
    --receipt) receipt="${args[$((i+1))]}";;
    --arm) arm="${args[$((i+1))]}";;
    --max-steps) maxs="${args[$((i+1))]}";;
  esac
done
if [ "${FAKE_MODE:-fake}" = delegate ]; then
  # 실제 해석기로 넘기되 긴 본 런 (--max-steps 없는 run) 은 거부 — 시험이 몇 시간짜리 런을 띄우지 않게
  if [ "$sub" = run ] && [ -z "$maxs" ]; then echo "REFUSED_FULL_RUN_IN_TEST" >> "${FAKE_LOG:-/dev/null}"; exit 9; fi
  exec "$REAL_PY" "$@"
fi
case "$sub" in
  run)
    sleep "${FAKE_SLEEP:-0}"
    mkdir -p "$out" "$frames"
    printf 'step,phase\r\n0,INITIAL\r\n1,LOAD\r\n' > "$out/trace.csv"
    : > "$frames/f_000000.npz"; : > "$frames/f_000001.npz"
    echo '{"fake": true}' > "$receipt"
    echo "${FAKE_VERDICT:-EXACT_MATCH} rows=2 (fake)" > "${receipt%.json}.verdict"
    [ "${FAKE_VERDICT:-EXACT_MATCH}" = EXACT_MATCH ] && exit 0 || exit 4;;
  compare) echo "EXACT_MATCH (fake)"; exit 0;;
  *) exec "$REAL_PY" "$@";;
esac
"""


def _alive(pid: int) -> bool:
    """좀비 (Z) 는 끝난 것으로 본다 — 컨테이너의 PID 1 이 바로 거두지 않을 수 있다."""
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0]
    except (OSError, IndexError):
        return False
    return not state == "Z"


class E_BlockAndShell(_Tmp):
    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.fake = self.tmp / "fakepy"
        self.fake.write_text(FAKE_PY, encoding="utf-8")
        self.fake.chmod(self.fake.stat().st_mode | stat.S_IXUSR)
        self.log = self.tmp / "fakepy.log"
        self.run_dir = self.home / "k02ul_frames_20261208"

    def tearDown(self):
        # start 가 띄운 시험용 가짜 런 (이 시험이 만든 자식만) 이 끝날 때까지 기다린 뒤 임시 폴더를 지운다
        for pid_file in sorted((self.run_dir / "pids").glob("*.pid")) if (self.run_dir / "pids").is_dir() else []:
            try:
                pid = int(pid_file.read_text().split()[0])
            except (ValueError, IndexError):
                continue
            for _ in range(60):
                if not _alive(pid):
                    break
                time.sleep(0.25)
        super().tearDown()

    def env(self, **kw):
        e = {"HOME": str(self.home), "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PY": str(self.fake),
             "REAL_PY": sys.executable, "FAKE_LOG": str(self.log), "LC_ALL": "C.UTF-8"}
        e.update({k: str(v) for k, v in kw.items()})
        return e

    def paste(self, block_text=None, **kw):
        text = BLOCK.read_text(encoding="utf-8") if block_text is None else block_text
        path = self.tmp / "block_copy.txt"
        path.write_text(text, encoding="utf-8")
        return subprocess.run(["bash", str(path)], capture_output=True, text=True, env=self.env(**kw), timeout=600)

    def tool(self, *args, **kw):
        return subprocess.run(["bash", str(self.run_dir / "k02f.sh"), *args], capture_output=True, text=True,
                              env=self.env(**kw), timeout=600)

    def plant_code(self, where="old_k02/checkout"):
        root = self.home / where
        for rel in PIN_FILES:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPO / rel, root / rel)
        return root

    def test_E1_block_fresh(self):
        r = subprocess.run([sys.executable, "-I", "-B", str(MAKE_BLOCK), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_E2_block_lint_and_gate(self):
        raw = BLOCK.read_bytes()
        for bad in (b"\x21", b"\t", b"\r"):
            self.assertNotIn(bad, raw)
        text = raw.decode("utf-8")
        lines = text.split("\n")
        self.assertEqual(lines[0], "set +H")
        self.assertIn("PY=${PY:-$HOME/mpm_venv/bin/python3}", lines)
        self.assertNotRegex(text, r"/home/|/root/|/mnt/|[A-Za-z0-9_.-]+@[A-Za-z0-9_-]+\.[A-Za-z]|\b\d{1,3}(\.\d{1,3}){3}\b")
        gate = lines[-2]
        self.assertTrue(gate.startswith("if "), gate)
        self.assertIn(_md5(WRAPPER.read_bytes()), gate)
        self.assertIn(_md5(TOOL_SH.read_bytes()), gate)
        self.assertIn('k02f.sh" check && bash', gate)
        self.assertRegex(gate, r'check && bash "[^"]+k02f\.sh" start; bash "[^"]+k02f\.sh" status;')
        tool = TOOL_SH.read_text(encoding="utf-8")
        self.assertIn(f"PY_MD5={_md5(WRAPPER.read_bytes())}", tool)
        self.assertIn('ARMS="K02UL_A05_g16_s303 K02UL_F05_g16_s303"', tool)
        self.assertIn("PY=${PY:-$HOME/mpm_venv/bin/python3}", tool)
        for b in (b"\x21", b"\t", b"\r"):
            self.assertNotIn(b, TOOL_SH.read_bytes())
        r = subprocess.run(["bash", "-n", str(TOOL_SH)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_E3_wrong_version_never_launches(self):
        self.plant_code()
        r = self.paste(FAKE_PYV="3.12.3")
        out = r.stdout + r.stderr
        self.assertTrue((self.run_dir / "k02ul_frames.py").is_file())
        self.assertEqual(_md5((self.run_dir / "k02ul_frames.py").read_bytes()), _md5(WRAPPER.read_bytes()))
        self.assertIn("3.12.3", out)
        self.assertFalse((self.run_dir / "out").exists(), out)
        self.assertFalse((self.run_dir / "pids").exists(), out)
        self.assertNotIn(" run ", " " + (self.log.read_text() if self.log.exists() else "") + " ")
        r2 = self.paste(FAKE_NPV="2.4.6")
        self.assertIn("2.4.6", r2.stdout + r2.stderr)
        self.assertFalse((self.run_dir / "out").exists())

    def test_E4_broken_paste_does_nothing(self):
        text = BLOCK.read_text(encoding="utf-8")
        i = text.index("def compare_traces")
        broken = text[:i] + "def compare_trace5" + text[i + len("def compare_traces"):]
        r = self.paste(broken)
        self.assertIn("⛔", r.stdout)
        self.assertFalse((self.run_dir / "code").exists())
        self.assertFalse((self.run_dir / "smoke").exists())
        self.assertFalse(self.log.exists() and self.log.read_text().strip())

    def test_E5_missing_code_stops(self):
        r = self.paste()
        out = r.stdout + r.stderr
        self.assertIn("코드", out)
        self.assertFalse((self.run_dir / "smoke").exists(), out)
        self.assertFalse((self.run_dir / "out").exists(), out)

    def test_E6_code_found_by_content_and_byte_flip_stops(self):
        src = self.plant_code("projects/k02_pin/repo")
        victim = src / "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py"
        raw = bytearray(victim.read_bytes())
        raw[10] ^= 1
        victim.write_bytes(bytes(raw))
        r = self.paste()
        self.assertFalse((self.run_dir / "smoke").exists(), r.stdout)
        self.assertFalse((self.run_dir / "out").exists(), r.stdout)
        victim.write_bytes(bytes(raw[:10]) + bytes([raw[10] ^ 1]) + bytes(raw[11:]))
        r = self.paste(FAKE_MODE="fake")
        out = r.stdout + r.stderr
        self.assertIn("10/10", out)
        for rel, sha in PIN_FILES.items():
            self.assertEqual(_sha((self.run_dir / "code" / rel).read_bytes()), sha)

    def test_E7_real_smoke_without_reference_stops(self):
        self.plant_code()
        r = self.paste(FAKE_MODE="delegate", K02F_SMOKE_STEPS=2)
        out = r.stdout + r.stderr
        self.assertIn("NO_REFERENCE", out)
        self.assertFalse((self.run_dir / "check_ok").exists(), out)
        self.assertFalse((self.run_dir / "out").exists(), out)
        self.assertNotIn("REFUSED_FULL_RUN_IN_TEST", self.log.read_text())

    @unittest.skipUnless(BUNDLE, "K02F_TEST_BUNDLE 없음 — 원본과의 첫 차이 길은 건너뜀")
    def test_E8_real_smoke_against_1207_original(self):
        self.plant_code()
        for arm in CHOSEN:
            (self.home / "k02ul_20261207" / arm).mkdir(parents=True)
            shutil.copyfile(Path(BUNDLE) / arm / "trace.csv", self.home / "k02ul_20261207" / arm / "trace.csv")
        r = self.paste(FAKE_MODE="delegate", K02F_SMOKE_STEPS=2)
        out = r.stdout + r.stderr
        verdicts = re.findall(r"(EXACT_MATCH|DIFFERENT)", out)
        self.assertTrue(verdicts, out)
        if "DIFFERENT" in verdicts:
            self.assertIn("첫 차이", out)
            self.assertFalse((self.run_dir / "check_ok").exists(), out)
            self.assertFalse((self.run_dir / "out").exists(), out)
            self.assertNotIn("REFUSED_FULL_RUN_IN_TEST", self.log.read_text())
        else:
            self.assertTrue((self.run_dir / "check_ok").exists(), out)

    def test_E9_start_status_with_fake_runs(self):
        self.plant_code()
        r = self.paste(FAKE_MODE="fake", FAKE_SLEEP=2)
        out = r.stdout + r.stderr
        self.assertTrue((self.run_dir / "check_ok").exists(), out)
        for arm in CHOSEN:
            self.assertTrue((self.run_dir / "pids" / f"{arm}.pid").is_file(), out)
        again = self.tool("start", FAKE_MODE="fake")
        self.assertNotEqual(again.returncode, 0)
        self.assertIn("이미", again.stdout + again.stderr)
        st = None
        for _ in range(60):
            st = self.tool("status", FAKE_MODE="fake")
            if all(re.search(rf"{a}  끝 .*EXACT_MATCH", st.stdout) for a in CHOSEN):
                break
            time.sleep(0.5)
        self.assertEqual(st.returncode, 0, st.stdout + st.stderr)
        for arm in CHOSEN:
            self.assertRegex(st.stdout, rf"{arm}  끝 .*EXACT_MATCH")
        calls = [ln for ln in self.log.read_text().splitlines() if " run " in f" {ln} "]
        full = [c for c in calls if "--max-steps" not in c]
        smoke = [c for c in calls if "--max-steps 100" in c]
        self.assertEqual(len(full), 2, calls)
        self.assertEqual(len(smoke), 2, calls)
        for arm in CHOSEN:
            mine = [c for c in full if f"--arm {arm}" in c]
            self.assertEqual(len(mine), 1, full)
            c = mine[0]
            self.assertIn("-I -B", c)
            self.assertIn("--every 100", c)
            self.assertIn(f"--code {self.run_dir}/code", c)
            self.assertIn(f"--out {self.run_dir}/out/{arm}", c)
            self.assertIn(f"--frames {self.run_dir}/out/{arm}.frames", c)
        v = self.tool("verify", FAKE_MODE="fake")
        self.assertIn("EXACT_MATCH", v.stdout)

    def test_E10_failed_smoke_blocks_later_start(self):
        self.plant_code()
        r = self.paste(FAKE_MODE="fake", FAKE_VERDICT="DIFFERENT")
        out = r.stdout + r.stderr
        self.assertIn("DIFFERENT", out)
        self.assertFalse((self.run_dir / "check_ok").exists(), out)
        self.assertFalse((self.run_dir / "out").exists(), out)
        s = self.tool("start", FAKE_MODE="fake")                  # 판 · 코드는 맞아도 check 통과 기록이 없으면 거부
        self.assertNotEqual(s.returncode, 0)
        self.assertIn("check 통과 기록 없음", s.stdout)
        self.assertFalse((self.run_dir / "out").exists(), s.stdout)
        self.assertFalse((self.run_dir / "pids").exists(), s.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
