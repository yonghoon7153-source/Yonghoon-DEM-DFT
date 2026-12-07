#!/usr/bin/env python3
"""수영 2D K02 탈압 12 팔 러너 시험 — 시험 먼저 (결정안 r1 §3 · §4 · agy SUY2D-R1-1206).

대상 = scripts/run_stepA2d_k02ul.py (러너).  MPM 0 걸음 · 네트워크 0 · 쓰기 = 임시 폴더만.

합성 팔은 핀 드라이버 `run_3b_arm` 의 진짜 코드 (trace.csv · result.json · receipt.json 쓰기 · 탈압 후처리
smax · U4 · e) 를 그대로 돌리고, 물리만 각본 상태 (CoupledMPMDEMState 자리 · 팩 · 재료 · 시계) 로 바꾼다.
드라이버 파일은 바이트 그대로다 (sha256 대조 · 시험 A1).  그래서 NaN 이 드라이버를 지나며 조용히 삼켜지는 꼴
(SY2R1-P201) 을 재구현이 아니라 핀 코드 자체로 만든다.

돌리는 법 (리포 뿌리에서):
  python3 -I -X utf8 -B scripts/test_stepA2d_k02ul.py
  K02UL_TEST_IMPL=baseline_r1_check python3 -I -X utf8 -B scripts/test_stepA2d_k02ul.py
     → 러너 전 상태 = 핀 드라이버 result.json 을 믿고 확인 스크립트 (check_k02_r1_rules.py) 의
       tech_r1 · classify_r1 · bundle_r1 만 건다.  T4_nan_ptop · trace 전수 유한성 · SY2R1-P301 표지 ·
       묶음 TECH 우선 등이 옳은 이유로 실패해야 한다.  러너 전용 시험은 건너뛴다.
"""
from __future__ import annotations

import contextlib
import copy
import csv
import dataclasses
import hashlib
import importlib.util
import inspect
import io
import json
import math
import os
import shutil
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import suyoung_planA_step2_driver as s2  # noqa: E402

DRIVER_REL = "scripts/suyoung_planA_step2_driver.py"
DRIVER_SHA = "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8"
CHECK_REL = "docs/reviews/suyoung_2d_k10g24_k02_r1_evidence_20261206/check_k02_r1_rules.py"
CHECK_SHA = "85a31406fe9a6e05b7cee593ca62c361318c2dd53831d67d7aca9d85881ae85f"
A2_SUMMARY_REL = "docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results/3b_k02_summary.json"


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _load_check():
    spec = importlib.util.spec_from_file_location("k02_r1_check_for_tests", REPO / CHECK_REL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CHECK = _load_check()


# ---------------------------------------------------------------------------
# 러너 전 상태 (baseline) — 핀 드라이버 result.json + 확인 스크립트 규칙만
# ---------------------------------------------------------------------------

class _BaselineR1:
    """러너 전 = 드라이버가 쓴 result.json 을 믿고 확인 스크립트 tech_r1 (요약값 셋만 isfinite) ·
    classify_r1 · bundle_r1 만 건다 (agy SUY2D-R1-1206 [4] 가 보인 꼴).  trace 는 탈압 행 수를 셀 때만 느슨하게 읽는다."""

    name = "baseline_r1_check"
    verdict_from = staticmethod(CHECK.verdict_from)
    band_r1 = staticmethod(CHECK.band_r1)

    @staticmethod
    def arm_state_from(e, e_max):
        if e is None:
            return "CENSORED_STROKE"
        return "NEAR_CAP_MARGINAL" if e / e_max > CHECK.NEAR_CAP_U else "SEPARATED"

    def analyze_arm(self, spec, *, trace_bytes=None, result_bytes=None, receipt_bytes=None,
                    driver_exception=None, env=None, same_machine_asserted=False, old_record=None):
        if result_bytes is None:
            return {"state": "TECH", "tech_reasons": ["missing:result.json"]}
        try:
            res = json.loads(result_bytes.decode("utf-8", errors="replace"))
        except ValueError:
            return {"state": "TECH", "tech_reasons": ["result_unreadable"]}
        if not isinstance(res, dict):
            return {"state": "TECH", "tech_reasons": ["result_not_dict"]}
        n_ul = 0
        if trace_bytes is not None:
            for row in csv.DictReader(io.StringIO(trace_bytes.decode("ascii", errors="replace"), newline="")):
                if row.get("phase") == "UNLOAD":
                    n_ul += 1
        rec = dict(status=res.get("status"), hit_cap=res.get("hit_cap"), phi_m_at_target=res.get("phi_m_at_target"),
                   h_u=res.get("h_u"), h_sep=res.get("h_sep"), e_springback=res.get("e_springback"),
                   n_unload_rows=n_ul, u4_neg_top_steps=res.get("u4_neg_top_steps"))
        tech = CHECK.tech_r1(rec, spec["n_unload_expected"])
        h_u = res.get("h_u")
        e_max = (CHECK.STROKE_FRAC * spec["width"] / h_u) if isinstance(h_u, float) and h_u > 0 else None
        e = res.get("e_springback")
        if tech:
            return {"state": "TECH", "tech_reasons": tech, "e": e, "e_max": e_max}
        state = self.arm_state_from(e, e_max)
        return {"state": state, "tech_reasons": [], "e": e, "e_max": e_max,
                "u": None if e is None else e / e_max}

    @staticmethod
    def judge_seed(seed, arms):
        cr = {(k[0], int(k[1:])): dict(e=arms[k].get("e"), e_max=arms[k]["e_max"]) for k in ("A12", "A16", "F12", "F16")}
        verdict, info = CHECK.classify_r1(cr, near_cap_rule=True)
        return {"seed": seed, "status": "JUDGED", "verdict": verdict, **info}

    @staticmethod
    def judge_bundle(seed_judgments):
        text = CHECK.bundle_r1({str(k): v.get("verdict") for k, v in seed_judgments.items()})
        return {"form": text.split(" ")[0], "text": text}


IMPL = os.environ.get("K02UL_TEST_IMPL", "runner")
if IMPL == "runner":
    import run_stepA2d_k02ul as R  # noqa: E402
    RUNNER = True
elif IMPL == "baseline_r1_check":
    R = _BaselineR1()
    RUNNER = False
else:
    raise SystemExit(f"unknown K02UL_TEST_IMPL={IMPL!r} (runner | baseline_r1_check)")


def runner_only(fn):
    return unittest.skipUnless(RUNNER, "baseline 모드 — 러너 전용 시험")(fn)


# ---------------------------------------------------------------------------
# 합성 팔: 핀 드라이버 run_3b_arm 을 그대로 돌리고 물리만 각본으로
# ---------------------------------------------------------------------------

SYN_W = 0.70
SYN_LAM, SYN_MU = 1.846, 1.0
SYN_R_MIN = 3.5                 # grid = round(12 / 7) = round(16 / 7) = 2
SYN_GRID = 2
_SYN_CP = math.sqrt(SYN_LAM + 2.0 * SYN_MU)
SYN_DT = 0.30 / (SYN_GRID * _SYN_CP)
SYN_VW = 0.034 * math.sqrt(SYN_MU)
SYN_N_UNLOAD = math.ceil((0.15 * SYN_W) / (SYN_VW * SYN_DT))     # 41
SYN_N_LOADMAX = math.ceil((0.35 * SYN_W) / (SYN_VW * SYN_DT))    # 95
SYN_K_U = 25                     # 25 걸음 평균이 처음 서는 걸음 (p_bot 0.405 ≥ 0.40)
SYN_SOURCES = {f"synthetic/source_{i}.py": _sha(f"src{i}".encode()) for i in range(7)}
# 핀 파일 · 러너 sha = 이 러너 판의 진짜 값 (판정 전용 모드가 다른 판 · 다른 핀으로 만든 팔을 거부하므로) · 원천만 합성
SYN_PINS = {"pinned_sources": SYN_SOURCES,
            "pinned_files": dict(R.PINNED_FILES) if RUNNER else {"synthetic/pinned.py": "0" * 64},
            "runner_sha256": R.RUNNER_SHA if RUNNER else "1" * 64}
GOOD_ENV = {"python": "3.0.0-syn", "numpy": "0.0-syn", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"}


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


@dataclasses.dataclass(frozen=True)
class Scenario:
    p_bot: float = 0.405            # LOAD 바닥 압력 (상수)
    sep_m: int | None = 20          # UNLOAD 몇 번째 걸음부터 p_top = 0 (None = 끝까지 닿음 = 미분리)
    p_top_contact: float = 0.05
    tops: tuple = ()                # ((m, 값), ...) UNLOAD p_top 덮어쓰기 (NaN · 음수)
    fields: tuple = ()              # ((k, 칸, 값), ...) 상태 출력 덮어쓰기 (전체 걸음 번호 k)
    raise_at: int | None = None     # 이 걸음에서 상태가 예외
    time_limit_at: int | None = None  # 이 걸음 뒤 시계가 limit_s 를 넘김


CURRENT = [Scenario()]
CLOCK = [0.0]


class ScriptedState:
    """CoupledMPMDEMState 자리 — 각본대로 벽 충격량과 Φ 를 돌려준다 (드라이버가 부르는 속성 · 메서드만)."""

    def __init__(self, engine=None, material=None, se_centers=None, se_radii=None, rigid=None, lo=None,
                 width=None, grid=None, dt=None, single_se_field=None, mu=None, bilateral_am=False, rigid_dem_kn=50.0):
        self.sc = CURRENT[0]
        self.rigid = rigid
        self.n_am = len(rigid.radius)
        self._se = np.asarray(se_centers, dtype=float).copy()
        self.x = np.zeros((10, 2))
        self.max_pen = 0.0
        self.k = 0
        self.k_u = None
        self.dt, self.width = dt, width

    def se_disk_centers(self):
        return self._se.copy()

    def step(self, height, wall_speed):
        self.k += 1
        k, sc = self.k, self.sc
        if sc.raise_at is not None and k == sc.raise_at:
            raise RuntimeError("scripted state failure")
        if sc.time_limit_at is not None and k >= sc.time_limit_at:
            CLOCK[0] = 1.0e12
        if wall_speed > 0:
            p_bot = sc.p_bot
            p_top = p_bot
            phi = 0.70 + 0.005 * k
        else:
            if self.k_u is None:
                self.k_u = k - 1
            m = k - self.k_u
            p_top = 0.0 if (sc.sep_m is not None and m >= sc.sep_m) else sc.p_top_contact
            p_bot = p_top                       # 바닥은 덮어쓰기 전 값 (NaN · 음수는 p_top 에만 — agy CE-NaN 꼴)
            for mm, val in sc.tops:
                if mm == m:
                    p_top = val
            phi = 0.70 + 0.005 * self.k_u - 0.001 * m
        jb = p_bot * self.dt * self.width
        jt = p_top * self.dt * self.width
        out = dict(j_bot_se=0.2 * jb, j_bot_am=0.8 * jb, j_top_se=jt, j_top_am=0.0,
                   phi_m=phi, phi_d=phi - 0.002, kinetic_energy=1e-6, momentum_y_residual=0.0,
                   floor_max_penetration=0.0)
        for kk, field, val in sc.fields:
            if kk == k:
                out[field] = val
        return out


class FakeEngine:
    def source_record(self):
        return dict(SYN_SOURCES)


@contextlib.contextmanager
def syn_patches(sc: Scenario):
    CURRENT[0] = sc
    CLOCK[0] = 0.0
    fake_time = types.SimpleNamespace(monotonic=lambda: CLOCK[0], time_ns=time.time_ns)
    with mock.patch.object(s2, "generate_loose_polydisperse_packing", fake_pack), \
            mock.patch.object(s2, "make_3b_elastic_material", fake_material), \
            mock.patch.object(s2, "CoupledMPMDEMState", ScriptedState), \
            mock.patch.object(s2, "time", fake_time):
        yield


@contextlib.contextmanager
def no_real_run():
    """실제 실행 길 (사양 · 엔진 · 교차 대조 · 드라이버 · run_all · judge_only) 을 부르면 바로 실패한다 —
    CLI 거부 검사가 깨져도 시험이 진짜 MPM 을 띄우지 않게 (변이 시험 M16 에서 실제로 났던 구멍)."""
    boom = AssertionError("실제 실행 길에 들어감 (시험 금지)")
    with mock.patch.object(R, "build_real_specs", side_effect=boom), \
            mock.patch.object(R, "run_all", side_effect=boom), \
            mock.patch.object(R, "judge_only", side_effect=boom), \
            mock.patch.object(s2, "run_3b_arm", side_effect=boom), \
            mock.patch.object(s2, "load_engine", side_effect=boom), \
            mock.patch.object(R.a2c, "run_crosscheck_100", side_effect=boom):
        yield


def arm_name(contact: str, cells: int, seed: int) -> str:
    return f"K02UL_{contact}05_g{cells}_s{seed}"


def call_kwargs(spec: dict, out: Path) -> dict:
    """결정안 §4: run_3b_arm 직접 · limit_s 넘김 · do_unload true · 상한 덮어쓰기 없음."""
    return dict(kappa_target=spec["kappa_target"], contact=spec["contact"], mu=spec["mu"],
                cells_min_d=spec["cells_min_d"], n_disks=spec["n_disks"], seed=spec["seed"], out=out,
                do_unload=True, max_steps_override=None, kind="RUN", limit_s=spec["limit_s"])


def syn_phys(seed: int) -> dict:
    pk = fake_pack(seed=seed)
    return {"pack_sha256": pk["pack_sha256"], "kappa_actual": pk["kappa_actual"], "phi0": pk["phi0"],
            "n_se_disks": pk["n_se"], "n_am_disks": pk["n_am"], "r_min": pk["r_min"], "r_mean": pk["r_mean"],
            "width": SYN_W, "grid": SYN_GRID, "dt": SYN_DT, "v_wall": SYN_VW,
            "natural_max_load_steps": SYN_N_LOADMAX, "natural_unload_steps": SYN_N_UNLOAD, "p_cap_over_E": 0.50}


def syn_spec(contact: str = "A", cells: int = 16, seed: int = 101) -> dict:
    if RUNNER:
        return R.build_arm_spec(arm_name(contact, cells, seed), contact, cells, seed,
                                phys=syn_phys(seed), pins=SYN_PINS)
    ph = syn_phys(seed)
    return dict(arm_id=arm_name(contact, cells, seed), contact=contact, mu=0.5, cells_min_d=cells, seed=seed,
                n_disks=64, kappa_target=0.20, do_unload=True, limit_s=43200.0, p_target_over_E=0.40,
                width=ph["width"], grid=ph["grid"], dt=ph["dt"], v_wall=ph["v_wall"],
                n_unload_expected=ph["natural_unload_steps"], pinned_sources=dict(SYN_SOURCES))


def drive(out: Path, spec: dict, sc: Scenario) -> str | None:
    with syn_patches(sc):
        try:
            s2.run_3b_arm(FakeEngine(), **call_kwargs(spec, out))
        except Exception as exc:  # noqa: BLE001 — 드라이버 예외 = 러너가 TECH 로 적을 입력
            return f"{type(exc).__name__}: {exc}"
    return None


def read_arm(out: Path) -> dict:
    def rd(name):
        p = out / name
        return p.read_bytes() if p.is_file() else None
    return dict(trace_bytes=rd("trace.csv"), result_bytes=rd("result.json"), receipt_bytes=rd("receipt.json"))


def analyze(spec: dict, out: Path, exc: str | None = None, **kw) -> dict:
    return R.analyze_arm(spec, driver_exception=exc, **read_arm(out), **kw)


def write_driver_json(path: Path, obj) -> None:
    """핀 드라이버 write_json 과 같은 꼴 (indent 2 · sort_keys · allow_nan False · 끝 줄바꿈)."""
    path.write_bytes((json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii"))


def rebind(out: Path) -> None:
    """trace / result 를 고친 뒤 해시 · 영수증을 다시 맞춘다 (해시 결합은 통과시키고 내용 결함만 남김)."""
    tb = (out / "trace.csv").read_bytes()
    res = json.loads((out / "result.json").read_text(encoding="utf-8"))
    res["trace_sha256"] = _sha(tb)
    write_driver_json(out / "result.json", res)
    rb = (out / "result.json").read_bytes()
    rc = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
    rc["trace_sha256"] = _sha(tb)
    rc["result_sha256"] = _sha(rb)
    write_driver_json(out / "receipt.json", rc)


def edit_trace(out: Path, fn, *, rebind_hashes: bool = True) -> None:
    text = (out / "trace.csv").read_bytes().decode("ascii")
    (out / "trace.csv").write_bytes(fn(text).encode("utf-8"))
    if rebind_hashes:
        rebind(out)


def set_cell(out: Path, row: int, col: str, value: str, *, rebind_hashes: bool = True) -> None:
    def fn(text):
        lines = text.split("\r\n")
        j = lines[0].split(",").index(col)
        cells = lines[row + 1].split(",")
        cells[j] = value
        lines[row + 1] = ",".join(cells)
        return "\r\n".join(lines)
    edit_trace(out, fn, rebind_hashes=rebind_hashes)


def edit_result(out: Path, fn, *, raw: bool = False) -> None:
    p = out / "result.json"
    if raw:
        p.write_bytes(fn(p.read_bytes().decode("ascii")).encode("utf-8"))
    else:
        obj = json.loads(p.read_text(encoding="utf-8"))
        fn(obj)
        write_driver_json(p, obj)
    rc = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
    rc["result_sha256"] = _sha(p.read_bytes())
    write_driver_json(out / "receipt.json", rc)


def unload_row(m: int) -> int:
    return SYN_K_U + m


def is_tech_with(core: dict, *needles: str) -> bool:
    if core.get("state") != "TECH":
        return False
    text = " | ".join(core.get("tech_reasons") or [])
    return all(n in text for n in needles)


class _Tmp(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix="k02ul_test_")
        self.tmp = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def make(self, sc: Scenario = Scenario(), contact="A", cells=16, seed=101, name=None):
        spec = syn_spec(contact, cells, seed)
        out = self.tmp / (name or spec["arm_id"])
        exc = drive(out, spec, sc)
        return spec, out, exc


# ---------------------------------------------------------------------------
# A. 핀 원천
# ---------------------------------------------------------------------------

class A_Pins(unittest.TestCase):
    def test_A1_driver_pinned_and_lines(self):
        raw = (REPO / DRIVER_REL).read_bytes()
        self.assertEqual(_sha(raw), DRIVER_SHA)
        src = raw.decode("utf-8")
        for needle in ("cur = max(cur, tops[i])", "if smax[i] <= 1e-3:", "if p_top < -1e-4:",
                       "n_unload = math.ceil((0.15 * width) / (v_wall * dt)) if do_unload and max_steps_override is None else 0"):
            self.assertIn(needle, src)

    def test_A2_check_script_pinned(self):
        self.assertEqual(_sha((REPO / CHECK_REL).read_bytes()), CHECK_SHA)

    def test_A3_synthetic_geometry(self):
        self.assertEqual((SYN_N_UNLOAD, SYN_N_LOADMAX), (41, 95))


# ---------------------------------------------------------------------------
# B. 팔 상태 — 정상 꼴 (결정안 r1 §3 팔 상태 · 위에서부터 먼저 걸리는 것)
# ---------------------------------------------------------------------------

class B_ArmStates(_Tmp):
    def test_B1_separated(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        self.assertIsNone(exc)
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "SEPARATED", core.get("tech_reasons"))
        self.assertAlmostEqual(core["u"], 20 * SYN_VW * SYN_DT / (0.15 * SYN_W), places=12)
        if RUNNER:
            h_u = SYN_W - SYN_DT * SYN_K_U * SYN_VW
            self.assertEqual(core["m_sep"], 20)
            self.assertEqual(core["remaining_confirm_steps"], SYN_N_UNLOAD - 20)
            self.assertEqual(core["n_unload_rows"], SYN_N_UNLOAD)
            self.assertEqual(core["W"], SYN_W)
            self.assertIs(core["h_sep_bit_match"], True)
            self.assertEqual(core["h_u"], h_u)
            self.assertAlmostEqual(core["p_wave_round_trip_steps"], 2.0 * h_u * SYN_GRID / 0.30, places=12)
            self.assertEqual(core["tech_reasons"], [])

    def test_B2_censored_stroke(self):
        spec, out, exc = self.make(Scenario(sep_m=None))
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "CENSORED_STROKE", core.get("tech_reasons"))
        self.assertIsNone(core["e"])
        if RUNNER:
            self.assertIsNone(core["u"])
            self.assertEqual(core["e_lower_bound"], core["e_max"])
            self.assertIsNone(core["m_sep"])

    def test_B3_separation_on_last_step_is_margin(self):
        # CE-4 의 팔 쪽: 마지막 탈압 걸음에서야 p_top <= 1e-3 → u > 0.95 → 경계 (판정에서 미정)
        spec, out, exc = self.make(Scenario(sep_m=SYN_N_UNLOAD))
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "NEAR_CAP_MARGINAL", core.get("tech_reasons"))
        self.assertGreater(core["u"], 1.0)
        if RUNNER:
            self.assertEqual(core["remaining_confirm_steps"], 0)

    def test_B4_margin_threshold_steps(self):
        for m, expect in ((38, "SEPARATED"), (39, "NEAR_CAP_MARGINAL")):
            with self.subTest(m=m):
                spec, out, exc = self.make(Scenario(sep_m=m), name=f"m{m}")
                core = analyze(spec, out, exc)
                self.assertEqual(core["state"], expect, core.get("tech_reasons"))

    def test_B5_margin_knife_edge(self):
        self.assertEqual(R.arm_state_from(0.95, 1.0), "SEPARATED")            # u = 0.95 → 분리 (u > 0.95 만 경계)
        self.assertEqual(R.arm_state_from(math.nextafter(0.95, 1.0), 1.0), "NEAR_CAP_MARGINAL")
        self.assertEqual(R.arm_state_from(None, 0.18), "CENSORED_STROKE")


# ---------------------------------------------------------------------------
# C. TECH — 확인 스크립트 §8 T1–T3 + SY2R1-P201 (T4_nan_ptop) + trace 전수 · 결합
# ---------------------------------------------------------------------------

class C_Tech(_Tmp):
    def test_C01_T1_hit_cap_unload_still_ran(self):
        spec, out, exc = self.make(Scenario(p_bot=0.55))
        res = json.loads((out / "result.json").read_text())
        self.assertTrue(res["hit_cap"])
        self.assertIsNotNone(res["e_springback"])            # 드라이버는 상한 정지에서도 탈압을 돌려 e 를 남긴다
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH")
        self.assertTrue(any("hit_cap" in r for r in core["tech_reasons"]), core["tech_reasons"])

    def test_C02_T2_target_unreached(self):
        spec, out, exc = self.make(Scenario(p_bot=0.10))
        res = json.loads((out / "result.json").read_text())
        self.assertIsNone(res["h_u"])
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH")

    def test_C03_T3_time_limit_during_unload(self):
        spec, out, exc = self.make(Scenario(sep_m=5, time_limit_at=SYN_K_U + 13))
        res = json.loads((out / "result.json").read_text())
        self.assertEqual(res["status"], "TIME_LIMIT")
        self.assertIsNotNone(res["e_springback"])            # 잘린 탈압에서도 h_sep 이 계산된다
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH")

    def _nan_case(self, tops, sep_m):
        spec, out, exc = self.make(Scenario(sep_m=sep_m, tops=tops))
        self.assertIsNone(exc)
        res = json.loads((out / "result.json").read_text())
        self.assertEqual(res["u4_neg_top_steps"], 0)         # 드라이버: nan < -1e-4 = False
        self.assertIsNotNone(res["h_sep"])                    # 드라이버: max(cur, nan) = cur
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "nonfinite", "p_top_over_E"),
                        f"UNLOAD p_top NaN 이 조용히 통과: state={core.get('state')} reasons={core.get('tech_reasons')}")

    def test_C04_T4_nan_ptop_end(self):
        # agy CE-NaN-end: 마지막 걸음 NaN → smax[-1] = -inf → 마지막 걸음 '분리' 로 읽힘
        self._nan_case(tops=((SYN_N_UNLOAD, float("nan")),), sep_m=None)

    def test_C05_T4_nan_ptop_mid(self):
        # agy CE-NaN-mid: 접촉 사이 NaN 이 접미 최댓값에서 사라진다
        self._nan_case(tops=((21, float("nan")),), sep_m=22)

    def test_C06_T4_inf_ptop(self):
        spec, out, exc = self.make(Scenario(sep_m=20, tops=((30, float("inf")),)))
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "nonfinite", "p_top_over_E"), core.get("tech_reasons"))

    def test_C07_nonfinite_other_columns(self):
        cases = [
            ("load_p_bot_nan", Scenario(sep_m=20, fields=((10, "j_bot_se", float("nan")),)), "p_bot"),
            ("load_ke_inf", Scenario(sep_m=20, fields=((12, "kinetic_energy", float("inf")),)), "kinetic_energy"),
            ("unload_phi_nan", Scenario(sep_m=20, fields=((SYN_K_U + 7, "phi_m", float("nan")),)), "phi_m"),
            ("unload_pen_ninf", Scenario(sep_m=20, fields=((SYN_K_U + 3, "floor_max_penetration", float("-inf")),)), "floor_max_penetration"),
        ]
        for tag, sc, col in cases:
            with self.subTest(tag=tag):
                spec, out, exc = self.make(sc, name=tag)
                core = analyze(spec, out, exc)
                self.assertTrue(is_tech_with(core, "nonfinite", col), f"{tag}: {core.get('state')} {core.get('tech_reasons')}")

    def test_C08_non_numeric_or_noncanonical_cells(self):
        values = ["", "abc", " 0.05", "0.05 ", "+0.05", "1_0", "0x1p-3", "nan", "NaN", "inf", "-inf", "Infinity",
                  "1e999", "-1e999", "1e", ".", "-", "0.05e", "٣", "０.05", '"0.05"']
        for i, val in enumerate(values):
            with self.subTest(value=val):
                spec, out, exc = self.make(Scenario(sep_m=20), name=f"v{i}")
                set_cell(out, unload_row(10), "p_top_over_E", val)
                core = analyze(spec, out, exc)
                self.assertTrue(is_tech_with(core, "trace:"), f"{val!r}: {core.get('state')} {core.get('tech_reasons')}")

    def test_C09_trace_structure_defects(self):
        def dup_col(t):
            lines = t.split("\r\n")
            lines[0] = lines[0].replace("phi_d", "phi_m")
            return "\r\n".join(lines)

        def drop_last_col(t):
            out_lines = []
            for line in t.split("\r\n"):
                out_lines.append(",".join(line.split(",")[:-1]) if line else line)
            return "\r\n".join(out_lines)

        def extra_col(t):
            lines = t.split("\r\n")
            return "\r\n".join([lines[0] + ",extra"] + [ln + ",0" if ln else ln for ln in lines[1:]])

        def ragged(t):
            lines = t.split("\r\n")
            lines[unload_row(3) + 1] += ",0"
            return "\r\n".join(lines)

        def short(t):
            lines = t.split("\r\n")
            lines[unload_row(3) + 1] = ",".join(lines[unload_row(3) + 1].split(",")[:-1])
            return "\r\n".join(lines)

        def step_gap(t):
            lines = t.split("\r\n")
            cells = lines[31].split(",")
            cells[0] = "31"
            lines[31] = ",".join(cells)
            return "\r\n".join(lines)

        def step_leading_zero(t):
            lines = t.split("\r\n")
            cells = lines[8].split(",")
            cells[0] = "07"
            lines[8] = ",".join(cells)
            return "\r\n".join(lines)

        def load_after_unload(t):
            lines = t.split("\r\n")
            lines[unload_row(5) + 1] = lines[unload_row(5) + 1].replace(",UNLOAD,", ",LOAD,")
            return "\r\n".join(lines)

        def second_initial(t):
            lines = t.split("\r\n")
            lines[6] = lines[6].replace(",LOAD,", ",INITIAL,")
            return "\r\n".join(lines)

        cases = {
            "dup_col": dup_col, "drop_last_col": drop_last_col, "extra_col": extra_col, "ragged": ragged,
            "short": short, "step_gap": step_gap, "step_leading_zero": step_leading_zero,
            "load_after_unload": load_after_unload, "second_initial": second_initial,
            "lf_only": lambda t: t.replace("\r\n", "\n"),
            "no_final_newline": lambda t: t[:-2],
            "bom": lambda t: "﻿" + t,
            "empty": lambda t: "",
            "header_only": lambda t: t.split("\r\n")[0] + "\r\n",
        }
        for tag, fn in cases.items():
            with self.subTest(tag=tag):
                spec, out, exc = self.make(Scenario(sep_m=20), name=tag)
                edit_trace(out, fn)
                core = analyze(spec, out, exc)
                self.assertTrue(is_tech_with(core, "trace:"), f"{tag}: {core.get('state')} {core.get('tech_reasons')}")

    def test_C10_hsep_bit_mismatch(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        edit_result(out, lambda r: r.__setitem__("h_sep", math.nextafter(r["h_sep"], math.inf)))
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "h_sep"), f"{core.get('state')} {core.get('tech_reasons')}")

    def test_C10b_hu_bit_mismatch(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        edit_result(out, lambda r: r.__setitem__("h_u", math.nextafter(r["h_u"], 1.0)))
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "h_u"), f"{core.get('state')} {core.get('tech_reasons')}")

    def test_C11_e_bit_mismatch(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        edit_result(out, lambda r: r.__setitem__("e_springback", math.nextafter(r["e_springback"], math.inf)))
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "e_"), f"{core.get('state')} {core.get('tech_reasons')}")

    def test_C12a_u4_result_disagrees_with_trace(self):
        spec, out, exc = self.make(Scenario(sep_m=20, tops=((5, -2.0e-4),)))
        res = json.loads((out / "result.json").read_text())
        self.assertEqual(res["u4_neg_top_steps"], 1)

        def hide(r):
            r["u4_neg_top_steps"] = 0
            r["u4_pass"] = True
        edit_result(out, hide)
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "u4"), f"{core.get('state')} {core.get('tech_reasons')}")

    def test_C12b_u4_fail_consistent(self):
        spec, out, exc = self.make(Scenario(sep_m=20, tops=((5, -2.0e-4),)))
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH")
        self.assertTrue(any("U4" in r for r in core["tech_reasons"]), core["tech_reasons"])

    def test_C13_unload_rows_short(self):
        spec, out, exc = self.make(Scenario(sep_m=20))

        def drop_last(t):
            lines = t.split("\r\n")      # ..., 마지막 행, ""
            del lines[-2]
            return "\r\n".join(lines)
        edit_trace(out, drop_last, rebind_hashes=False)

        def fix(r):
            r["steps_done"] -= 1
        edit_result(out, fix)
        rebind(out)
        rc = json.loads((out / "receipt.json").read_text())
        rc["rows"] -= 1
        write_driver_json(out / "receipt.json", rc)
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH", core.get("tech_reasons"))

    def test_C14_initial_height_not_W(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        set_cell(out, 0, "height", "0.71")
        core = analyze(spec, out, exc)
        self.assertTrue(is_tech_with(core, "W"), f"{core.get('state')} {core.get('tech_reasons')}")

    def test_C15_hash_and_receipt_binding(self):
        cases = ["trace_edit_no_rebind", "receipt_result_sha", "receipt_rows", "receipt_extra_key", "receipt_missing",
                 "trace_missing"]
        for tag in cases:
            with self.subTest(tag=tag):
                spec, out, exc = self.make(Scenario(sep_m=20), name=tag)
                if tag == "trace_edit_no_rebind":
                    set_cell(out, unload_row(30), "kinetic_energy", "2e-06", rebind_hashes=False)
                elif tag == "receipt_extra_key":
                    rc = json.loads((out / "receipt.json").read_text())
                    rc["note"] = "x"
                    write_driver_json(out / "receipt.json", rc)
                elif tag == "receipt_result_sha":
                    rc = json.loads((out / "receipt.json").read_text())
                    rc["result_sha256"] = "0" * 64
                    write_driver_json(out / "receipt.json", rc)
                elif tag == "receipt_rows":
                    rc = json.loads((out / "receipt.json").read_text())
                    rc["rows"] += 1
                    write_driver_json(out / "receipt.json", rc)
                elif tag == "receipt_missing":
                    (out / "receipt.json").unlink()
                else:
                    (out / "trace.csv").unlink()
                core = analyze(spec, out, exc)
                self.assertEqual(core["state"], "TECH", f"{tag}: {core.get('tech_reasons')}")

    def test_C16_result_json_strict(self):
        def raw_sub(old, new):
            return lambda t: t.replace(old, new, 1)

        cases = {
            "nan_literal": (True, lambda t: _replace_json_value(t, "h_sep", "NaN")),
            "dup_key": (True, raw_sub('"status": "COMPLETE"', '"status": "TIME_LIMIT",\n  "status": "COMPLETE"')),
            "overflow_inf": (True, lambda t: _replace_json_value(t, "phi0", "1e999")),
            "physics_true": (False, lambda r: r.__setitem__("physics_result", True)),
            "registration": (False, lambda r: r.__setitem__("registration", "other")),
            "seed": (False, lambda r: r.__setitem__("seed", r["seed"] + 1)),
            "dt_ulp": (False, lambda r: r.__setitem__("dt", math.nextafter(r["dt"], 1.0))),
            "hit_cap_int": (False, lambda r: r.__setitem__("hit_cap", 0)),
            "steps_float": (False, lambda r: r.__setitem__("steps_done", float(r["steps_done"]))),
            "extra_key": (False, lambda r: r.__setitem__("zz_extra", 1)),
            "do_unload_false": (False, lambda r: r.__setitem__("do_unload", False)),
            "sources": (False, lambda r: r.__setitem__("sources", {})),
            "not_dict": (True, lambda t: "[]\n"),
            "non_ascii": (True, raw_sub('"DEVELOPMENT_DATA_ONLY"', '"DEVELOPMENT_DATA_ONLYé"')),
        }
        for tag, (raw, fn) in cases.items():
            with self.subTest(tag=tag):
                spec, out, exc = self.make(Scenario(sep_m=20), name=tag)
                edit_result(out, fn, raw=raw)
                core = analyze(spec, out, exc)
                self.assertEqual(core["state"], "TECH", f"{tag}: {core.get('tech_reasons')}")

    def test_C17_driver_exception_partial(self):
        spec, out, exc = self.make(Scenario(sep_m=20, raise_at=SYN_K_U + 5))
        self.assertTrue(exc and exc.startswith("RuntimeError"))
        self.assertFalse((out / "result.json").exists())
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH")
        if RUNNER:
            self.assertTrue(any(r.startswith("driver_exception:RuntimeError") for r in core["tech_reasons"]), core["tech_reasons"])

    def test_C17b_nan_target_breaks_result_json(self):
        # 목표점 Φ_m = NaN → 드라이버 write_json (allow_nan False) 이 쓰다 말고 예외 → result.json 은 반쯤 쓰인 채
        spec, out, exc = self.make(Scenario(sep_m=20, fields=((SYN_K_U, "phi_m", float("nan")),)))
        self.assertTrue(exc and exc.startswith("ValueError"), exc)
        core = analyze(spec, out, exc)
        self.assertEqual(core["state"], "TECH")

    def test_C18_stop_replay_mismatch(self):
        for tag in ("phi_target_shift", "phi_target_ulp", "phi_d_ulp", "load_mean_below_target", "trace_says_cap"):
            with self.subTest(tag=tag):
                spec, out, exc = self.make(Scenario(sep_m=20), name=tag)
                if tag == "phi_target_shift":
                    edit_result(out, lambda r: r.__setitem__("phi_m_at_target", r["phi_m_at_target"] + 0.01))
                elif tag == "phi_target_ulp":
                    edit_result(out, lambda r: r.__setitem__("phi_m_at_target", math.nextafter(r["phi_m_at_target"], 1.0)))
                elif tag == "phi_d_ulp":
                    edit_result(out, lambda r: r.__setitem__("phi_d_at_target", math.nextafter(r["phi_d_at_target"], 1.0)))
                else:
                    val = "0.3" if tag == "load_mean_below_target" else "0.55"   # 0.55 = 25 걸음 평균이 상한 (CAP)
                    for k in range(1, SYN_K_U + 1):
                        set_cell(out, k, "p_bot_over_E", val, rebind_hashes=False)
                    rebind(out)
                core = analyze(spec, out, exc)
                self.assertEqual(core["state"], "TECH", f"{tag}: {core.get('tech_reasons')}")


def _replace_json_value(text: str, key: str, literal: str) -> str:
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith(f'  "{key}": '):
            tail = "," if line.endswith(",") else ""
            lines[i] = f'  "{key}": {literal}{tail}'
            return "\n".join(lines)
    raise AssertionError(f"key {key} not found")


# ---------------------------------------------------------------------------
# D. 시드 판정 — 확인 스크립트 §3 · §4 · §5 반례 + agy 81 상태 + SY2R1-P301 + TECH 우선
# ---------------------------------------------------------------------------

def _a2():
    return json.loads((REPO / A2_SUMMARY_REL).read_text(encoding="utf-8"))["arms"]


def mk_arms(es: dict, e_maxes: dict, seed: int = 101, states: dict | None = None) -> dict:
    arms = {}
    for key in ("A12", "A16", "F12", "F16"):
        e, e_max = es[key], e_maxes[key]
        st = (states or {}).get(key) or R.arm_state_from(e, e_max)
        arms[key] = {"arm_id": arm_name(key[0], int(key[1:]), seed), "state": st, "e": e, "e_max": e_max,
                     "u": None if e is None else e / e_max}
    return arms


def real_s101_emax() -> dict:
    a2 = _a2()
    h = {"A12": a2["K02_A05_g12_s101_UL"]["h_u"], "A16": a2["K02_A05_g16_s101"]["h_u"],
         "F12": a2["K02_F05_g12_s101_UL"]["h_u"], "F16": a2["K02_F05_g16_s101"]["h_u"]}
    return {k: 0.15 * 0.70 / v for k, v in h.items()}


class D_Seed(unittest.TestCase):
    def test_D1_CE1a_CE1b_censored_g16(self):
        a2 = _a2()
        em = real_s101_emax()
        e_a12 = a2["K02_A05_g12_s101_UL"]["e_springback"]
        e_f12 = a2["K02_F05_g12_s101_UL"]["e_springback"]
        j = R.judge_seed(101, mk_arms({"A12": e_a12, "A16": None, "F12": e_f12, "F16": e_f12}, em))
        self.assertEqual(j["verdict"], "미정")
        self.assertEqual(j["reasons"], ["NEAR_CAP_MARGINAL(A12)", "CENSORED_STROKE(A16)"])
        self.assertEqual(j["one_sided"], "L_s >= 0.277585")
        j = R.judge_seed(101, mk_arms({"A12": 0.100, "A16": None, "F12": 0.135, "F16": 0.135}, em))
        self.assertEqual(j["verdict"], "미정")
        self.assertEqual(j["reasons"], ["CENSORED_STROKE(A16)"])
        self.assertEqual(j["one_sided"], "L_s >= 0.277963")

    def test_D2_CE4_last_step_margin(self):
        a2 = _a2()
        em = real_s101_emax()
        r16 = a2["K02_A05_g16_s101"]
        n_ul = math.ceil(0.15 * 0.70 / (r16["v_wall"] * r16["dt"]))
        e_last = n_ul * r16["dt"] * r16["v_wall"] / r16["h_u"]
        e_f12 = a2["K02_F05_g12_s101_UL"]["e_springback"]
        j = R.judge_seed(101, mk_arms({"A12": 0.170, "A16": e_last, "F12": e_f12, "F16": e_f12}, em))
        self.assertEqual(j["verdict"], "미정")
        self.assertEqual(j["reasons"], ["NEAR_CAP_MARGINAL(A16)"])

    def test_D3_CE2_band_cases(self):
        def one_term(c, p):
            return abs(c) * (12.0 ** -p - 16.0 ** -p), abs(c) * 16.0 ** -p
        cases = []
        d, x = one_term(1.2, 1.0)
        cases.append(("CE-2a", d, d, 2 * x, "밴드 안"))
        d, x = one_term(1.2, 0.72)
        cases.append(("CE-2b", d, 0.0, x, "밴드 안"))
        d, x = one_term(2.4, 1.0)
        cases.append(("CE-2c", d, d, 2 * x, "밴드 안"))
        d, x = one_term(3.0, 0.72)
        cases.append(("CE-2d", d, 0.0, x, "밴드 안"))
        d, x = one_term(3.0, 0.6)
        cases.append(("CE-2e 알려진 한계", d, 0.0, x, "A>F 갈림"))
        em = {k: 0.18 for k in ("A12", "A16", "F12", "F16")}
        for tag, d_a, d_f, l_val, expect in cases:
            with self.subTest(tag=tag):
                e_f16 = 0.05
                e_a16 = e_f16 * math.exp(l_val)
                es = {"A12": e_a16 * math.exp(-d_a), "A16": e_a16, "F12": e_f16 * math.exp(d_f), "F16": e_f16}
                j = R.judge_seed(202, mk_arms(es, em, seed=202))
                self.assertEqual(j["verdict"], expect, j)

    def test_D4_band_and_verdict_knife_edges(self):
        self.assertEqual(R.verdict_from(0.19, 0.19), "밴드 안")
        self.assertEqual(R.verdict_from(-0.19, 0.19), "밴드 안")
        self.assertEqual(R.verdict_from(math.nextafter(0.19, 1.0), 0.19), "A>F 갈림")
        self.assertEqual(R.verdict_from(-math.nextafter(0.19, 1.0), 0.19), "F>A 갈림")
        self.assertEqual(R.band_r1(0.0, 0.0), 0.08)
        self.assertAlmostEqual(R.band_r1(0.01, 0.0), 0.085, places=15)
        self.assertAlmostEqual(R.band_r1(0.01, 0.01), 0.10, places=15)

    def test_D5_81_states_no_leak(self):
        e_max = 0.178259
        vals = {"clean": 0.140, "marginal": 0.175, "censored": None}
        leaks = non_clean = 0
        for s1, e1 in vals.items():
            for s2_, e2 in vals.items():
                for s3, e3 in vals.items():
                    for s4, e4 in vals.items():
                        es = {"A12": e1, "A16": e2, "F12": e3, "F16": e4}
                        j = R.judge_seed(303, mk_arms(es, {k: e_max for k in es}, seed=303))
                        if (s1, s2_, s3, s4) != ("clean",) * 4:
                            non_clean += 1
                            leaks += (j["verdict"] != "미정")
        self.assertEqual((non_clean, leaks), (80, 0))

    def test_D6_P301_one_sided_qualifier(self):
        em = {k: 0.178259 for k in ("A12", "A16", "F12", "F16")}
        clean, marg = 0.140, 0.175
        cases = [
            ("A16 절단 · F16 경계", {"A12": clean, "A16": None, "F12": clean, "F16": marg}, "OBSERVED_0P15W_BASIS", "L_s >= "),
            ("A16 절단 · F16 분리", {"A12": clean, "A16": None, "F12": clean, "F16": clean}, "STRICT_ONE_SIDED", "L_s >= "),
            ("F16 절단 · A16 경계", {"A12": clean, "A16": marg, "F12": clean, "F16": None}, "OBSERVED_0P15W_BASIS", "L_s <= "),
            ("F16 절단 · A16 분리", {"A12": clean, "A16": clean, "F12": clean, "F16": None}, "STRICT_ONE_SIDED", "L_s <= "),
            ("g16 둘 다 절단", {"A12": clean, "A16": None, "F12": clean, "F16": None}, "NONE_BOTH_G16_CENSORED", None),
            ("g12 만 절단", {"A12": None, "A16": clean, "F12": clean, "F16": clean}, "NONE_NO_G16_CENSORED", None),
        ]
        for tag, es, kind, prefix in cases:
            with self.subTest(tag=tag):
                j = R.judge_seed(101, mk_arms(es, em))
                self.assertEqual(j["verdict"], "미정")
                self.assertEqual(j.get("one_sided_kind"), kind, j)
                if prefix is None:
                    self.assertIsNone(j["one_sided"])
                else:
                    self.assertTrue(j["one_sided"].startswith(prefix), j)
                if kind == "OBSERVED_0P15W_BASIS":
                    self.assertIn("0.15 W 관측 기준 (양 팔 경계 / 절단)", j.get("one_sided_label") or "")
                if kind == "STRICT_ONE_SIDED":
                    self.assertIn("엄밀 한쪽 경계", j.get("one_sided_label") or "")
                    self.assertIn("판정 밖 기술 보고", j.get("one_sided_label") or "")

    def test_D7_tech_arm_blocks_seed(self):
        em = {k: 0.178259 for k in ("A12", "A16", "F12", "F16")}
        es = {"A12": 0.140, "A16": 0.150, "F12": 0.140, "F16": 0.100}
        arms = mk_arms(es, em, states={"A16": "TECH"})
        j = R.judge_seed(101, arms)
        self.assertEqual(j.get("status"), "TECH", j)
        self.assertIsNone(j.get("verdict"), j)
        self.assertEqual(j.get("tech_arms"), [arm_name("A", 16, 101)])


# ---------------------------------------------------------------------------
# E. 묶음 꼴
# ---------------------------------------------------------------------------

def J(seed: int, verdict, status: str = "JUDGED", reasons=(), reason_arms=(), tech_arms=()):
    return {"seed": seed, "status": status, "verdict": verdict, "reasons": list(reasons),
            "reason_arms": list(reason_arms), "tech_arms": list(tech_arms)}


class E_Bundle(unittest.TestCase):
    def test_E1_bundle_forms(self):
        af, fa, inb, un = "A>F 갈림", "F>A 갈림", "밴드 안", "미정"
        undet = dict(reasons=["NEAR_CAP_MARGINAL(A12)"], reason_arms=[arm_name("A", 12, 101)])
        cases = [
            ((af, af, af), "K02UL_A_GT_F_ALL"),
            ((af, inb, un), "K02UL_A_GT_F_PARTIAL"),
            ((fa, inb, inb), "K02UL_F_GT_A"),
            ((af, fa, inb), "K02UL_MIXED"),
            ((inb, inb, inb), "K02UL_WITHIN_BAND"),
            ((un, inb, inb), "K02UL_UNDET"),
            ((un, un, un), "K02UL_UNDET"),
        ]
        for verdicts, form in cases:
            with self.subTest(verdicts=verdicts):
                sj = {s: (J(s, v, **undet) if v == un else J(s, v)) for s, v in zip((101, 202, 303), verdicts)}
                b = R.judge_bundle(sj)
                self.assertEqual(b["form"], form)
                n = {k: verdicts.count(k) for k in (af, fa, inb, un)}
                self.assertIn(f"A>F {n[af]} · F>A {n[fa]} · 밴드 안 {n[inb]} · 미정 {n[un]}", b["text"])

    def test_E2_tech_seed_makes_bundle_tech(self):
        sj = {101: J(101, None, status="TECH", tech_arms=[arm_name("A", 16, 101)]),
              202: J(202, "밴드 안"), 303: J(303, "A>F 갈림")}
        b = R.judge_bundle(sj)
        self.assertEqual(b["form"], "K02UL_TECH", b)
        self.assertIn("판정 없음", b.get("text", ""))
        self.assertIn(arm_name("A", 16, 101), b.get("text", ""))

    def test_E3_predicted_form_and_undet_tail(self):
        sj = {101: J(101, "미정", reasons=["NEAR_CAP_MARGINAL(A12)"], reason_arms=[arm_name("A", 12, 101)]),
              202: J(202, "밴드 안"), 303: J(303, "밴드 안")}
        b = R.judge_bundle(sj)
        self.assertEqual(b["form"], "K02UL_UNDET")
        if RUNNER:
            self.assertIn("NEAR_CAP_MARGINAL(A12)", b["text"])
            self.assertIn(arm_name("A", 12, 101), b["text"])


# ---------------------------------------------------------------------------
# F. 가압 신원 (같은 환경이면 가압 구간 차 0 · 다르면 보고만) — 러너 전용
# ---------------------------------------------------------------------------

def _prefix_sha(trace: bytes, k_u: int) -> str:
    lines = trace.split(b"\r\n")
    return _sha(b"\r\n".join(lines[: k_u + 2]) + b"\r\n")


class F_LoadIdentity(_Tmp):
    def _old(self, spec, out, **over):
        res = json.loads((out / "result.json").read_text())
        rec = {"source": "A-2C", "key": spec["arm_id"], "do_unload": False, "steps_done": SYN_K_U,
               "phi_m_at_target": res["phi_m_at_target"], "h_u": res["h_u"], "h_sep": None, "e_springback": None,
               "trace_sha256": _prefix_sha((out / "trace.csv").read_bytes(), SYN_K_U), "env": dict(GOOD_ENV),
               "grid": spec["grid"], "dt": spec["dt"], "v_wall": spec["v_wall"], "pack_sha256": spec["pack_sha256"],
               "contact": spec["contact"], "mu": spec["mu"], "cells_min_d": spec["cells_min_d"], "seed": spec["seed"],
               "kappa_target": spec["kappa_target"]}
        rec.update(over)
        return rec

    @runner_only
    def test_F1_same_env_identical(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        core = analyze(spec, out, exc, env=GOOD_ENV, same_machine_asserted=True, old_record=self._old(spec, out))
        self.assertEqual(core["state"], "SEPARATED", core["tech_reasons"])
        self.assertEqual(core["load_identity"]["env_basis"], "SAME_ENV")
        self.assertIs(core["load_identity"]["identical"], True)

    @runner_only
    def test_F2_same_env_mismatch_is_tech(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        core = analyze(spec, out, exc, env=GOOD_ENV, same_machine_asserted=True,
                       old_record=self._old(spec, out, trace_sha256="f" * 64))
        self.assertTrue(is_tech_with(core, "load_identity_mismatch_same_env"), core["tech_reasons"])

    @runner_only
    def test_F3_not_asserted_reports_only(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        core = analyze(spec, out, exc, env=GOOD_ENV, same_machine_asserted=False,
                       old_record=self._old(spec, out, steps_done=SYN_K_U + 1, trace_sha256="f" * 64))
        self.assertEqual(core["state"], "SEPARATED", core["tech_reasons"])
        self.assertEqual(core["load_identity"]["env_basis"], "NOT_ASSERTED")
        self.assertIs(core["load_identity"]["identical"], False)
        self.assertEqual(core["load_identity"]["d_steps"], -1)

    @runner_only
    def test_F4_versions_differ_reports_only(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        env2 = dict(GOOD_ENV, numpy="9.9-other")
        core = analyze(spec, out, exc, env=env2, same_machine_asserted=True,
                       old_record=self._old(spec, out, trace_sha256="f" * 64))
        self.assertEqual(core["state"], "SEPARATED", core["tech_reasons"])
        self.assertEqual(core["load_identity"]["env_basis"], "ENV_DIFFERS")

    @runner_only
    def test_F5_old_env_unknown_reports_only(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        core = analyze(spec, out, exc, env=GOOD_ENV, same_machine_asserted=True,
                       old_record=self._old(spec, out, env=None, trace_sha256="f" * 64))
        self.assertEqual(core["state"], "SEPARATED", core["tech_reasons"])
        self.assertEqual(core["load_identity"]["env_basis"], "OLD_ENV_UNKNOWN")

    @runner_only
    def test_F6_old_unload_record_full_trace(self):
        spec, out, exc = self.make(Scenario(sep_m=20))
        res = json.loads((out / "result.json").read_text())
        old = self._old(spec, out, do_unload=True, steps_done=res["steps_done"], h_sep=res["h_sep"],
                        e_springback=res["e_springback"] - 0.002, trace_sha256=_sha((out / "trace.csv").read_bytes()))
        core = analyze(spec, out, exc, env=GOOD_ENV, same_machine_asserted=False, old_record=old)
        li = core["load_identity"]
        self.assertEqual(li["sha_kind"], "full_trace")
        self.assertIs(li["sha_equal"], True)
        self.assertAlmostEqual(li["d_e"], 0.002, places=12)


# ---------------------------------------------------------------------------
# G. 러너 흐름 (가짜 아님 — 핀 드라이버를 각본 물리로 돌린다) — 러너 전용
# ---------------------------------------------------------------------------

E2E_SEPS = {  # (contact, cells, seed) → 분리 걸음 m (None = 미분리) · 각본 = 결정안 P-UL-4 예측 꼴
    ("A", 12, 101): 40, ("A", 16, 101): 20, ("F", 12, 101): 15, ("F", 16, 101): 15,
    ("A", 12, 202): 16, ("A", 16, 202): 17, ("F", 12, 202): 16, ("F", 16, 202): 16,
    ("A", 12, 303): 10, ("A", 16, 303): 10, ("F", 12, 303): 10, ("F", 16, 303): 10,
}
E2E_EXTRA = {}          # 시험별 덮어쓰기 (fork 로 자식에 그대로 간다)
CALLS = []


def scripted_run_fn(engine, **kw):
    """러너가 run_3b_arm 대신 부르는 함수 — 핀 드라이버를 그대로 돌리고 물리만 각본."""
    key = (kw["contact"], kw["cells_min_d"], kw["seed"])
    CALLS.append(key)
    sc = E2E_EXTRA.get(key) or Scenario(sep_m=E2E_SEPS[key])
    with syn_patches(sc):
        return s2.run_3b_arm(engine, **kw)


def fake_crosscheck(_engine, out_root):
    return {"crosscheck_ok": True, "diffs": {"d_phi_m": 0.0, "d_phi_d": 0.0, "d_p_bot_over_E": 0.0, "d_o10": 0.0}}


def e2e_specs():
    return [R.build_arm_spec(name, contact, cells, seed, phys=syn_phys(seed), pins=SYN_PINS)
            for (name, contact, cells, seed) in R.ARMS]


class G_Runner(_Tmp):
    def setUp(self):
        super().setUp()
        CALLS.clear()
        E2E_EXTRA.clear()

    def tearDown(self):
        E2E_EXTRA.clear()
        super().tearDown()

    def run_all(self, out, workers=0, **kw):
        return R.run_all(e2e_specs(), out, workers=workers, run_fn=scripted_run_fn, engine_loader=FakeEngine,
                         crosscheck_fn=kw.pop("crosscheck_fn", fake_crosscheck), env=kw.pop("env", GOOD_ENV), **kw)

    @runner_only
    def test_G01_arms_table(self):
        names = [a[0] for a in R.ARMS]
        self.assertEqual(len(names), 12)
        self.assertEqual(len(set(names)), 12)
        combos = {(c, g, s) for (_n, c, g, s) in R.ARMS}
        self.assertEqual(combos, {(c, g, s) for c in "AF" for g in (12, 16) for s in (101, 202, 303)})
        for (n, c, g, s) in R.ARMS:
            self.assertEqual(n, arm_name(c, g, s))
        self.assertEqual([a[2] for a in R.ARMS[:6]], [16] * 6)     # 긴 팔 먼저 (일꾼이 12 보다 적을 때)
        self.assertEqual(R.LIMIT_S, 43200.0)
        self.assertEqual(R.WORKERS_DEFAULT, 12)

    @runner_only
    def test_G02_spec_binding(self):
        spec = syn_spec("F", 12, 303)
        self.assertIs(spec["do_unload"], True)
        self.assertEqual(spec["limit_s"], 43200.0)
        self.assertEqual(spec["n_unload_expected"], SYN_N_UNLOAD)
        self.assertEqual(spec["near_cap_u"], 0.95)
        self.assertEqual(spec["stroke_frac"], 0.15)
        self.assertEqual(spec["registration"], R.REGISTRATION)
        base = {k: v for k, v in spec.items() if k != "spec_sha256"}
        self.assertEqual(R.spec_sha256(base), spec["spec_sha256"])
        for key, val in (("pack_sha256", ["x"] * 3), ("grid", 3), ("dt", SYN_DT * 2), ("limit_s", 1.0),
                         ("do_unload", False), ("pinned_sources", {}), ("pinned_files", {}), ("runner_sha256", "2" * 64),
                         ("old_record_ref", {"path": "x"})):
            with self.subTest(key=key):
                self.assertNotEqual(R.spec_sha256(dict(base, **{key: val})), spec["spec_sha256"])

    @runner_only
    def test_G03_driver_call_binds_real_signature(self):
        spec = syn_spec()
        kw = R.driver_call_kwargs(spec, self.tmp / "x")
        self.assertEqual(kw, call_kwargs(spec, self.tmp / "x"))
        inspect.signature(s2.run_3b_arm).bind(None, **kw)

    @runner_only
    def test_G04_end_to_end_serial(self):
        out = self.tmp / "run"
        summ = self.run_all(out)
        self.assertEqual(len(CALLS), 12)
        self.assertEqual(summ["status"], "JUDGED")
        self.assertEqual(summ["bundle"]["form"], "K02UL_UNDET", summ["bundle"])
        self.assertEqual(summ["seed_judgments"]["101"]["verdict"], "미정")
        self.assertEqual(summ["seed_judgments"]["101"]["reasons"], ["NEAR_CAP_MARGINAL(A12)"])
        self.assertEqual(summ["seed_judgments"]["202"]["verdict"], "밴드 안")
        self.assertEqual(summ["seed_judgments"]["303"]["verdict"], "밴드 안")
        for key, val in (("label", "DEVELOPMENT_DATA_ONLY"), ("physics_result", False), ("slim_3b_n64", True),
                         ("full_memo32_stage3_complete", False), ("stage3_go", False), ("three_dimensional_go", False),
                         ("af_relative_only_not_unload_value", True), ("registration", R.REGISTRATION)):
            self.assertEqual(summ[key], val, key)
        for name, *_ in R.ARMS:
            rc = json.loads((out / name / "arm_receipt.json").read_text(encoding="utf-8"))
            self.assertEqual(rc["arm_id"], name)
            self.assertIn(rc["core"]["state"], R.ARM_STATES)
            for f in ("trace.csv", "result.json", "receipt.json"):
                self.assertTrue((out / name / f).is_file())
        self.assertFalse([p for p in out.iterdir() if ".staging." in p.name])
        text = (out / "k02ul_summary.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.tmp), text)                         # 절대 경로 (홈 · 계정) 를 적지 않는다
        self.assertEqual(json.loads(text)["bundle"]["form"], "K02UL_UNDET")

    @runner_only
    def test_G05_resume_skips_verified(self):
        out = self.tmp / "run"
        first = self.run_all(out)
        CALLS.clear()
        second = self.run_all(out)
        self.assertEqual(CALLS, [])
        self.assertEqual(second["bundle"], first["bundle"])
        self.assertEqual(second["arms"], first["arms"])

    @runner_only
    def test_G06_resume_refuses_tampered(self):
        out = self.tmp / "run"
        self.run_all(out)
        arm = R.ARMS[3][0]
        p = out / arm / "trace.csv"
        raw = bytearray(p.read_bytes())
        raw[-5] = ord("7") if raw[-5] != ord("7") else ord("8")
        p.write_bytes(bytes(raw))
        CALLS.clear()
        with self.assertRaises(R.RunnerStop) as cm:
            self.run_all(out)
        self.assertIn(arm, str(cm.exception))
        self.assertEqual(CALLS, [])

    @runner_only
    def test_G07_stale_staging_preserved_and_rerun(self):
        out = self.tmp / "run"
        out.mkdir()
        arm = R.ARMS[0][0]
        stale = out / f".{arm}.staging.999999.1"
        stale.mkdir()
        (stale / "trace.csv").write_bytes(b"partial")
        summ = self.run_all(out)
        self.assertEqual(summ["status"], "JUDGED")
        self.assertFalse(stale.exists())
        kept = list((out / "_incomplete").iterdir())
        self.assertEqual(len(kept), 1)
        self.assertEqual((kept[0] / "trace.csv").read_bytes(), b"partial")
        self.assertIn(("A", 16, 101), CALLS)

    @runner_only
    def test_G08_tech_arm_kept_not_rerun(self):
        out = self.tmp / "run"
        E2E_EXTRA[("F", 16, 202)] = Scenario(sep_m=16, tops=((30, float("nan")),))
        first = self.run_all(out)
        self.assertEqual(first["arm_states"][arm_name("F", 16, 202)], "TECH")
        self.assertEqual(first["bundle"]["form"], "K02UL_TECH")
        self.assertIsNone(first["seed_judgments"]["202"]["verdict"])
        CALLS.clear()
        second = self.run_all(out)
        self.assertEqual(CALLS, [])
        self.assertEqual(second["bundle"]["form"], "K02UL_TECH")

    @runner_only
    def test_G09_crosscheck_failure_stops_before_arms(self):
        def raises(_e, _o):
            raise RuntimeError("REF_S100 parity failed")

        def not_ok(_e, _o):
            return {"crosscheck_ok": False, "diffs": {"d_phi_m": 1e-9}}
        for tag, fn in (("raises", raises), ("not_ok", not_ok)):
            with self.subTest(tag=tag):
                with self.assertRaises(R.RunnerStop):
                    self.run_all(self.tmp / f"run_{tag}", crosscheck_fn=fn)
                self.assertEqual(CALLS, [])

    @runner_only
    def test_G10_thread_vars_must_be_one(self):
        with self.assertRaises(R.RunnerStop):
            self.run_all(self.tmp / "run", env=dict(GOOD_ENV, OMP_NUM_THREADS="8"))
        self.assertEqual(CALLS, [])

    @runner_only
    def test_G11_pool_matches_serial(self):
        a = self.run_all(self.tmp / "serial", workers=0)
        b = self.run_all(self.tmp / "pool", workers=2)
        self.assertEqual(a["bundle"], b["bundle"])
        strip = lambda arms: {k: {kk: vv for kk, vv in v.items()} for k, v in arms.items()}  # noqa: E731
        self.assertEqual(strip(a["arms"]), strip(b["arms"]))

    @runner_only
    def test_G12_judge_only(self):
        out = self.tmp / "run"
        first = self.run_all(out)
        j = R.judge_only(out)
        self.assertEqual(j["bundle"], first["bundle"])
        self.assertTrue((out / "k02ul_judge_only.json").is_file())
        shutil.rmtree(out / R.ARMS[5][0])
        with self.assertRaises(R.RunnerStop):
            R.judge_only(out)

    @runner_only
    def test_G13_dry_run_no_writes_no_packing(self):
        out = self.tmp / "dry"
        buf = io.StringIO()
        with no_real_run(), \
                mock.patch.object(R.a2c, "expected_arm_physics_params", side_effect=AssertionError("packing")), \
                contextlib.redirect_stdout(buf):
            rc = R.main(["--dry-run", "--out", str(out)])
        self.assertEqual(rc, 0)
        self.assertFalse(out.exists())
        text = buf.getvalue()
        for name, *_ in R.ARMS:
            self.assertIn(name, text)
        self.assertIn("limit_s=43200", text)
        self.assertIn("do_unload=True", text)
        self.assertIn("scripts/run_stepA2d_k02ul.py --out", text)

    @runner_only
    def test_G14_out_inside_repo_refused(self):
        target = REPO / "_k02ul_should_not_exist"
        self.assertFalse(target.exists())
        for argv in (["--out", str(target)], ["--judge-only", "--out", str(target)],
                     ["--dry-run", "--out", str(target)]):
            with self.subTest(argv=argv[:-1]):
                with no_real_run(), contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()):
                    rc = R.main(argv)
                self.assertNotEqual(rc, 0)
                self.assertFalse(target.exists())

    @runner_only
    def test_G15_old_record_pins(self):
        refs = R.OLD_RECORD_REFS
        self.assertEqual(sorted(refs), sorted(a[0] for a in R.ARMS))
        for name, *_ in R.ARMS:
            rec = R.old_record_for({"old_record_ref": refs[name]})
            self.assertIn(rec["source"], ("A-2", "A-2B", "A-2C"))
        bad = copy.deepcopy(refs[R.ARMS[0][0]])
        bad["sha256"] = "0" * 64
        with self.assertRaises(R.RunnerStop):
            R.old_record_for({"old_record_ref": bad})

    @runner_only
    def test_G17_foreign_work_folder_refused(self):
        for tag in ("stray_file", "old_arm_name", "other_registration_summary"):
            with self.subTest(tag=tag):
                out = self.tmp / tag
                out.mkdir()
                if tag == "stray_file":
                    (out / "notes.txt").write_text("x")
                elif tag == "old_arm_name":                 # 옛 A-2 팔 이름 폴더 (같은 이름 캐시 재사용 함정)
                    (out / "K02_A05_g12_s101_UL").mkdir()
                else:
                    (out / "k02ul_summary.json").write_text(json.dumps({"registration": "other"}))
                with self.assertRaises(R.RunnerStop):
                    self.run_all(out)
                self.assertEqual(CALLS, [])

    @runner_only
    def test_G16_summary_predictions_and_flags(self):
        summ = self.run_all(self.tmp / "run")
        pc = summ["predictions_check"]
        for key in ("P-UL-1", "P-UL-2", "P-UL-3", "P-UL-4", "P-UL-5"):
            self.assertIn(key, pc)
        self.assertIs(pc["P-UL-4"]["holds"], True)
        flags = summ["flags"]
        self.assertEqual(flags["f_censored_count"], 0)
        self.assertIs(flags["lock2_condition"], True)        # s101 이 경계로 미정 (12-07 해석: 잠금 2 에 센다)


# ---------------------------------------------------------------------------
# H. 실제 사양 (계산 0 · 팩 생성기만) — 러너 전용 · 약 15 s
# ---------------------------------------------------------------------------

class H_RealSpecs(unittest.TestCase):
    @runner_only
    def test_H1_real_specs_match_old_records(self):
        specs = R.build_real_specs()
        self.assertEqual([s["arm_id"] for s in specs], [a[0] for a in R.ARMS])
        expect_n_ul = {(12, 101): 13380, (12, 202): 13233, (12, 303): 13160,
                       (16, 101): 17791, (16, 202): 17644, (16, 303): 17571}
        for spec in specs:
            with self.subTest(arm=spec["arm_id"]):
                old = R.old_record_for(spec)
                self.assertEqual(spec["grid"], old["grid"])
                self.assertEqual(spec["dt"], old["dt"])
                self.assertEqual(spec["v_wall"], old["v_wall"])
                self.assertEqual(spec["pack_sha256"], old["pack_sha256"])
                self.assertEqual(spec["n_unload_expected"], expect_n_ul[(spec["cells_min_d"], spec["seed"])])
                self.assertIs(spec["do_unload"], True)
        again = R.build_real_specs()
        self.assertEqual([s["spec_sha256"] for s in specs], [s["spec_sha256"] for s in again])


if __name__ == "__main__":
    print(f"[k02ul tests] impl={IMPL}", flush=True)
    unittest.main(verbosity=2)
