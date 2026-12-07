#!/usr/bin/env python3
"""수영 2D K02 탈압 12 팔 러너 (A-2D · DEVELOPMENT_DATA_ONLY · A/F 상대 비교 전용 · 탈압 값 아님).

정본 = 결정안 r1 `docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md` §3 (팔 상태 · 시드 판정 · 밴드식 ·
묶음 꼴 · 처분) · §4 (실행 꼴) · §5 (표지).  agy 좁은 재확인 SUY2D-R1-1206 = GO (좁은 재확인 범위) · 러너 몫 =
SY2R1-P201 (trace 전수 유한성) · SY2R1-P301 (한쪽 경계 표지).

하는 일
  * 팔 12 = K02 (κ 0.2) µ 0.5 A · F × s101 · s202 · s303 × g12 · g16 · do_unload true · limit_s 43,200 s.
    긴 팔 (g16) 먼저 — 일꾼이 12 보다 적을 때 벽시계가 짧다.
  * 핀 드라이버 `run_3b_arm(..., limit_s=…)` 를 직접 부른다 (CLI RUN_3B 는 limit_s 를 못 넘겨 7200 s 에서 끊긴다 · §4).
  * 100 걸음 교차 대조 (REF_S100) 를 먼저 — A-2C 러너 함수 그대로 · 실패면 팔을 띄우지 않는다.
  * 팔마다 trace.csv 를 엄격하게 다시 읽는다 (ASCII · CRLF · 머리 18 열 · 칸 수 · step 연속 · phase 순서 ·
    숫자 꼴 · 모든 행 · 모든 수치 열 유한) → 팔 상태 TECH · CENSORED_STROKE · NEAR_CAP_MARGINAL · SEPARATED
    (§3 · 위에서부터 먼저 걸리는 것).  드라이버의 U4 (nan < x = False) · smax (max(x, nan) = x) 가 NaN 을 삼키므로
    판정은 result.json 이 아니라 다시 읽은 trace 로 하고 둘이 비트로 같아야 한다 (다르면 TECH).
  * 시드 판정 · 묶음 꼴 = 확인 스크립트 `check_k02_r1_rules.py` (agy 리뷰 · sha256 핀) 의 classify_r1 · bundle_r1
    그대로 + TECH 우선 (§3: TECH 팔 하나라도 → 묶음 K02UL_TECH · 판정 없음) + 한쪽 경계 표지 (SY2R1-P301).
  * 팔마다 영수증 `arm_receipt.json` (코드 sha256 · 입력 지문 (spec_sha256) · 상태 · 사유) · 끝에 `k02ul_summary.json`.
  * 최소 재개: 끝난 팔 폴더는 영수증 · 원자료를 다시 판독해 영수증과 같을 때만 건너뛴다 (TECH 팔도 다시 돌리지
    않는다 — 다시 돌릴지 = 1저자).  끊긴 팔의 staging 폴더는 지우지 않고 `_incomplete/` 로 옮긴 뒤 그 팔만 다시.
바이트 무변경 = 핀 원천 7 · 드라이버 둘 · A-2C 러너 · 확인 스크립트 (sha256 대조 뒤에만 import).
쓰는 곳 = --out 작업 폴더 (리포 밖) 만.  주소 · 계정 · 절대 경로를 영수증에 적지 않는다.
"""
from __future__ import annotations

import os

THREAD_ENV_KEYS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
for _key in THREAD_ENV_KEYS:          # numpy 를 부르기 전에 (A-2C R2-08 과 같음)
    os.environ.setdefault(_key, "1")

import argparse  # noqa: E402
import concurrent.futures  # noqa: E402
import datetime  # noqa: E402
import hashlib  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import platform  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CHECK_REL = "docs/reviews/suyoung_2d_k10g24_k02_r1_evidence_20261206/check_k02_r1_rules.py"
PINS = {
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py":
        "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "scripts/suyoung_planA_step2_driver.py":
        "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8",
    "scripts/run_stepA2c_g20_and_k02g16.py":
        "8ab44dbdf357ae0569e2ba73226fa7aabed2bdf4bc2138facd084dea7cb141e3",
    CHECK_REL:
        "85a31406fe9a6e05b7cee593ca62c361318c2dd53831d67d7aca9d85881ae85f",
}


class RunnerStop(RuntimeError):
    """모르는 상태 · 결손 · 손댄 기록 = 멈춤 (사유를 단다)."""


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def verify_pins(root: Path = ROOT) -> dict[str, str]:
    out: dict[str, str] = {}
    for rel, expected in PINS.items():
        path = Path(root) / rel
        if not path.is_file():
            raise RunnerStop(f"핀 파일 없음: {rel}")
        actual = _sha(path.read_bytes())
        if actual != expected:
            raise RunnerStop(f"핀 sha256 불일치: {rel} actual={actual} expected={expected}")
        out[rel] = actual
    return out


PINNED_FILES = verify_pins()          # 핀 코드를 import 하기 전에 바이트를 대조한다
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_planA_step2_driver as s2  # noqa: E402
import run_stepA2c_g20_and_k02g16 as a2c  # noqa: E402


def _load_check_module():
    spec = importlib.util.spec_from_file_location("k02ul_r1_rules_pinned", ROOT / CHECK_REL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CHECK = _load_check_module()
RUNNER_SHA = _sha(Path(__file__).read_bytes())

# ---------------------------------------------------------------------------
# 등록 상수 (결정안 r1 §3 · §4 · §5)
# ---------------------------------------------------------------------------

LABEL = "DEVELOPMENT_DATA_ONLY"
REGISTRATION = "suyoung_stepA2d_k02ul_r1_20261207"
STUDY_SCOPE = "DEVELOPMENT_UNLOAD_AF_RELATIVE_ONLY"
DECISION_DOC = "docs/reviews/suyoung_2d_k10g24_k02unload_decision_20261206.md"
SCOPE_NOTE = ("A/F 상대 비교 전용 · 탈압 값 아님 (U3 전 · 메모 3.2 105 행) · 2D 숫자 · 부호를 3D 로 옮기지 않는다 "
              "(101 행) · 슬림 · 개발 · N 64 · 3a 없음")
ONE_SIDED_NOTE = "한쪽 경계 = 판정 밖 기술 보고 (결정안 r1 §3 시드 판정) · 판정에 쓰지 않는다"
HEADER = {"label": LABEL, "physics_result": False, "slim_3b_n64": True, "full_memo32_stage3_complete": False,
          "stage3_go": False, "three_dimensional_go": False}

KAPPA, MU, N_DISKS = 0.20, 0.5, 64
LIMIT_S = 43200.0                     # 12 h · A-2C K02 와 같음 (§3 실행 꼴)
WORKERS_DEFAULT = 12
STROKE_FRAC = 0.15                    # 핀 드라이버 n_unload = ceil(0.15 W / (v_wall dt)) (1296 행)
SEP_P_OVER_E = 1e-3                   # 분리 = 접미 최댓값 <= 1e-3 (1429 행)
U4_P_OVER_E = -1e-4                   # U4 = p_top/E < -1e-4 걸음 0 (1389 행)
NEAR_CAP_U = 0.95                     # 경계 (SUY2D-P204 · 1저자 12-07 Q1)
P_TARGET, AUX_P = 0.40, 0.38
P_WAVE_CFL = 0.30                     # dt = 0.30 / (grid c_P) → c_P dt = 0.30 / grid
SEEDS = (101, 202, 303)
ARMS = [(f"K02UL_{c}05_g{g}_s{s}", c, g, s) for g in (16, 12) for s in SEEDS for c in ("A", "F")]
ARM_STATES = ("TECH", "CENSORED_STROKE", "NEAR_CAP_MARGINAL", "SEPARATED")
SEED_KEYS = ("A12", "A16", "F12", "F16")
VERDICTS = ("A>F 갈림", "F>A 갈림", "밴드 안", "미정")
ENV_KEYS = ("python", "numpy") + THREAD_ENV_KEYS
TRACE_COLUMNS = tuple(s2.S3B_COLUMNS)
NUMERIC_COLUMNS = tuple(c for c in TRACE_COLUMNS if c not in ("step", "phase"))
SUMMARY_NAME = "k02ul_summary.json"
JUDGE_NAME = "k02ul_judge_only.json"
RECEIPT_NAME = "arm_receipt.json"
LOCK_NAME = ".k02ul.lock"
XC_DIR = "_crosscheck_K02_F00_100"

STRICT_LABEL = "엄밀 한쪽 경계 (상대 g16 팔 u ≤ 0.95 · r1 규약에서 분리값을 값으로 씀) · 판정 밖 기술 보고"
OBSERVED_LABEL = ("0.15 W 관측 기준 (양 팔 경계 / 절단) · 연장 행정 참값의 엄밀 경계 아님 (SY2R1-P301) · "
                  "판정 밖 기술 보고")

if (STROKE_FRAC, SEP_P_OVER_E, NEAR_CAP_U) != (CHECK.STROKE_FRAC, CHECK.SEP_P_OVER_E, CHECK.NEAR_CAP_U) \
        or TRACE_COLUMNS != tuple(a2c.REQUIRED_TRACE_COLUMNS) or a2c.P_CAP_OVER_E != 0.50:
    raise RunnerStop("등록 상수가 확인 스크립트 · A-2C 러너와 다르다")

_A2 = "docs/reviews/suyoung_planA_step2_3b_rigid_se_20261202/results/3b_k02_summary.json"
_A2_SHA = "d3d0616f40f4c0d83671c39292c4311a6ddff628f1977c1bd55d86ff29ab4b96"
_A2B = "docs/reviews/suyoung_planA_step2b_g16_multiseed_20261203/results/arm_receipts"
_A2C = "docs/reviews/agy_supp_20261206/02_suyoung_2d_decision_package/arm_receipts"


def _ref(source, path, sha, key=None, meta_path=None, meta_sha=None):
    return {"source": source, "path": path, "sha256": sha, "key": key, "meta_path": meta_path, "meta_sha256": meta_sha}


def _ref_label(ref: dict) -> str:
    """옛 기록 팔 이름 — 요약 키 · A-2C 폴더 이름 · A-2B 파일 이름 (…_result.json 앞)."""
    if ref.get("key"):
        return str(ref["key"])
    path = Path(ref["path"])
    return path.parent.name if path.name == "result.json" else path.name.removesuffix("_result.json")


OLD_RECORD_REFS = {   # 옛 가압 기록 (가압 신원 · P-UL-2 · P-UL-5) — 파일 sha256 핀
    "K02UL_A05_g12_s101": _ref("A-2", _A2, _A2_SHA, "K02_A05_g12_s101_UL"),
    "K02UL_F05_g12_s101": _ref("A-2", _A2, _A2_SHA, "K02_F05_g12_s101_UL"),
    "K02UL_A05_g16_s101": _ref("A-2", _A2, _A2_SHA, "K02_A05_g16_s101"),
    "K02UL_F05_g16_s101": _ref("A-2", _A2, _A2_SHA, "K02_F05_g16_s101"),
    "K02UL_A05_g12_s202": _ref("A-2", _A2, _A2_SHA, "K02_A05_g12_s202"),
    "K02UL_F05_g12_s202": _ref("A-2", _A2, _A2_SHA, "K02_F05_g12_s202"),
    "K02UL_A05_g12_s303": _ref("A-2B", f"{_A2B}/K02_A05_g12_s303_result.json",
                               "05caaf907cfc03ea41bb2de95d654a727da7209a8f128d3809487e9b3b938734"),
    "K02UL_F05_g12_s303": _ref("A-2B", f"{_A2B}/K02_F05_g12_s303_result.json",
                               "b6eb31c0dfe66236ccf931c3cec0980cade1060ad5049445bb78f5ba98d3e651"),
    "K02UL_A05_g16_s202": _ref("A-2C", f"{_A2C}/K02_A05_g16_s202/result.json",
                               "326dfde9203e00d59b664f55f9fd99486e3e7b1729051829bcae92697662b33f", None,
                               f"{_A2C}/K02_A05_g16_s202/arm_meta.json",
                               "98df37f20c18e133594cd575aff8c18994b1f059abe6cb385024b7248e9f41fb"),
    "K02UL_F05_g16_s202": _ref("A-2C", f"{_A2C}/K02_F05_g16_s202/result.json",
                               "664ae7323fb5c1eac8e85c73349d764754f7cf2d93ea2e85dc186960231a31e3", None,
                               f"{_A2C}/K02_F05_g16_s202/arm_meta.json",
                               "4fe1ef2accf4159ea418d726983bcf88c228775367132777a7fd9c3fe1892f24"),
    "K02UL_A05_g16_s303": _ref("A-2C", f"{_A2C}/K02_A05_g16_s303/result.json",
                               "960cd786a09efe39b4af0fca233d1c2d74aba5098cf99f4af7eec078c9e4256f", None,
                               f"{_A2C}/K02_A05_g16_s303/arm_meta.json",
                               "bd05dc80e69e109947b11f28c5f9edfedc524ae2e238d2a944f91564186bd800"),
    "K02UL_F05_g16_s303": _ref("A-2C", f"{_A2C}/K02_F05_g16_s303/result.json",
                               "d821caac17dffdadc517f694f75a2b417268a17738342f963a90d1c9f7cda531", None,
                               f"{_A2C}/K02_F05_g16_s303/arm_meta.json",
                               "995c431f752b95fe1ba1a1dc45706177a154c745e2960e40d8fb3e0a416b671a"),
}

# 핀 드라이버 run_3b_arm 이 쓰는 result.json 키 (1434–1479 행) — 정확히 이 44 개
RESULT_KEYS = frozenset((
    "label", "physics_result", "registration", "slim_3b_n64", "full_memo32_stage3_complete", "kappa_target",
    "kappa_actual", "contact", "mu", "cells_min_d", "n_disks", "n_se_disks", "n_am_disks", "n_se_points", "seed",
    "pack_sha256", "phi0", "schedule_kind", "status", "steps_done", "elapsed_s", "dt", "grid", "v_wall",
    "p_target_over_E", "hit_cap", "phi_m_at_target", "phi_d_at_target", "am_load_share_at_target", "o10_at_086",
    "o10_at_target", "mean_abs_theta_AM_at_target", "load_p_over_E_at_phi", "do_unload", "h_u", "h_sep",
    "e_springback", "u4_neg_top_steps", "u4_pass", "monitors", "sources", "trace_sha256", "stage3_go",
    "three_dimensional_go"))
_T_STR, _T_BOOL, _T_INT, _T_FLOAT, _T_OPTF, _T_LIST, _T_DICT = "str", "bool", "int", "float", "float|None", "list", "dict"
RESULT_TYPES = {   # 판정 · 대조에 쓰는 키만 형을 엄격하게 본다 (나머지는 존재 · 유한만)
    "label": _T_STR, "registration": _T_STR, "schedule_kind": _T_STR, "contact": _T_STR, "status": _T_STR,
    "trace_sha256": _T_STR,
    "physics_result": _T_BOOL, "slim_3b_n64": _T_BOOL, "full_memo32_stage3_complete": _T_BOOL, "stage3_go": _T_BOOL,
    "three_dimensional_go": _T_BOOL, "hit_cap": _T_BOOL, "do_unload": _T_BOOL, "u4_pass": _T_BOOL,
    "cells_min_d": _T_INT, "n_disks": _T_INT, "n_se_disks": _T_INT, "n_am_disks": _T_INT, "seed": _T_INT,
    "steps_done": _T_INT, "grid": _T_INT, "u4_neg_top_steps": _T_INT,
    "kappa_target": _T_FLOAT, "kappa_actual": _T_FLOAT, "mu": _T_FLOAT, "phi0": _T_FLOAT, "dt": _T_FLOAT,
    "v_wall": _T_FLOAT, "p_target_over_E": _T_FLOAT,
    "phi_m_at_target": _T_OPTF, "phi_d_at_target": _T_OPTF, "h_u": _T_OPTF, "h_sep": _T_OPTF, "e_springback": _T_OPTF,
    "pack_sha256": _T_LIST, "sources": _T_DICT,
}
RESULT_HEADER = {"label": LABEL, "physics_result": False, "registration": "planA_step2_3b", "slim_3b_n64": True,
                 "full_memo32_stage3_complete": False, "stage3_go": False, "three_dimensional_go": False,
                 "schedule_kind": "RUN"}
RECEIPT_KEYS = frozenset(("label", "trace_sha256", "result_sha256", "rows"))


# ---------------------------------------------------------------------------
# 엄격한 읽기 (JSON · trace)
# ---------------------------------------------------------------------------

def _reject_constant(name):
    raise ValueError(f"JSON 상수 {name}")


def _no_dup_pairs(pairs):
    obj = {}
    for key, val in pairs:
        if key in obj:
            raise ValueError(f"중복 키 {key!r}")
        obj[key] = val
    return obj


def _walk_finite(obj, path="$"):
    if isinstance(obj, float) and not math.isfinite(obj):
        raise ValueError(f"비유한 수 {path}")
    if isinstance(obj, dict):
        for key, val in obj.items():
            _walk_finite(val, f"{path}.{key}")
    elif isinstance(obj, list):
        for i, val in enumerate(obj):
            _walk_finite(val, f"{path}[{i}]")


def strict_json_loads(raw: bytes, *, ascii_only: bool) -> Any:
    """NaN · Infinity 상수 · 넘침 (1e999) · 중복 키 · (ascii_only 면) 비 ASCII 를 거부한다."""
    text = bytes(raw).decode("ascii" if ascii_only else "utf-8")      # UnicodeDecodeError ⊂ ValueError
    obj = json.loads(text, parse_constant=_reject_constant, object_pairs_hook=_no_dup_pairs)
    _walk_finite(obj)
    return obj


class TraceDefect(ValueError):
    def __init__(self, code: str, detail: str):
        super().__init__(f"{code}:{detail}")
        self.code, self.detail = code, detail


_STEP_RE = re.compile(r"0|[1-9][0-9]*")
_NUM_RE = re.compile(r"-?[0-9]+(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?")


def parse_trace_strict(raw: bytes) -> dict:
    """핀 드라이버 trace.csv (csv.writer · CRLF · 18 열) 를 엄격하게 읽는다 — 결함이 하나라도 있으면 TraceDefect.

    판정에 쓰는 열을 포함해 모든 행 · 모든 수치 열이 ASCII 숫자 꼴이고 유한해야 한다 (SY2R1-P201: 빈칸 · 숫자 아님 ·
    NaN · inf · 넘침 · 공백 · 밑줄 · 유니코드 숫자 거부)."""
    if not isinstance(raw, (bytes, bytearray)):
        raise TraceDefect("not_bytes", type(raw).__name__)
    raw = bytes(raw)
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError as exc:
        raise TraceDefect("non_ascii", f"byte {exc.start}") from None
    if not text:
        raise TraceDefect("empty", "0 byte")
    if not text.endswith("\r\n"):
        raise TraceDefect("line_ending", "끝이 CRLF 가 아님")
    lines = text[:-2].split("\r\n")
    for i, line in enumerate(lines):
        if "\r" in line or "\n" in line:
            raise TraceDefect("line_ending", f"줄 {i} 안에 CR 또는 LF")
    header = lines[0].split(",")
    if tuple(header) != TRACE_COLUMNS:
        dup = sorted({c for c in header if header.count(c) > 1})
        raise TraceDefect("header", f"열 {len(header)} 개 · 중복 {dup} · 기대 {len(TRACE_COLUMNS)} 개 (핀 S3B_COLUMNS)")
    rows = lines[1:]
    if not rows:
        raise TraceDefect("empty", "머리 줄만")
    n_cols = len(TRACE_COLUMNS)
    cols: dict[str, list[float]] = {c: [] for c in NUMERIC_COLUMNS}
    phases: list[str] = []
    ends: list[int] = []
    n_load = n_unload = 0
    seen_unload = False
    pos = len(lines[0]) + 2
    for i, line in enumerate(rows):
        cells = line.split(",")
        if len(cells) != n_cols:
            raise TraceDefect("row_width", f"행 {i}: 칸 {len(cells)} ≠ {n_cols}")
        if not _STEP_RE.fullmatch(cells[0]) or int(cells[0]) != i:
            raise TraceDefect("step", f"행 {i}: step {cells[0]!r}")
        phase = cells[2]
        if i == 0:
            if phase != "INITIAL":
                raise TraceDefect("phase", f"행 0 = {phase!r} (INITIAL 이어야)")
        elif phase == "LOAD":
            if seen_unload:
                raise TraceDefect("phase", f"행 {i}: UNLOAD 뒤 LOAD")
            n_load += 1
        elif phase == "UNLOAD":
            seen_unload = True
            n_unload += 1
        else:
            raise TraceDefect("phase", f"행 {i}: {phase!r}")
        bad = []
        for j, col in enumerate(TRACE_COLUMNS):
            if col in ("step", "phase"):
                continue
            tok = cells[j]
            code = None
            if not _NUM_RE.fullmatch(tok):
                try:
                    val = float(tok)
                except ValueError:
                    code = "non_numeric"
                else:
                    code = "nonfinite" if not math.isfinite(val) else "non_canonical_number"
            else:
                val = float(tok)
                if not math.isfinite(val):
                    code = "nonfinite"
            if code is not None:
                bad.append((code, col, tok))
                continue
            cols[col].append(val)
        if bad:          # 첫 결함 행의 결함 칸을 모두 적는다 (첫 꼴이 사유 코드)
            listed = " · ".join(f"{col}={tok!r}({code})" for code, col, tok in bad[:6])
            raise TraceDefect(bad[0][0], f"행 {i} · {phase} · {len(bad)} 칸: {listed}")
        phases.append(phase)
        pos += len(line) + 2
        ends.append(pos)
    return {"n_rows": len(rows), "n_load": n_load, "n_unload": n_unload, "phases": phases, "cols": cols,
            "row_end_offsets": ends}


# ---------------------------------------------------------------------------
# 팔 상태 (결정안 r1 §3)
# ---------------------------------------------------------------------------

def arm_state_from(e: float | None, e_max: float) -> str:
    """TECH 가 아닌 팔: h_sep 없음 = 미분리 (절단) · u = e / e_max > 0.95 = 경계 · 그 밖 = 분리.
    식은 확인 스크립트 classify_r1 과 같다 (arm['e'] / arm['e_max'] > NEAR_CAP_U)."""
    if e is None:
        return "CENSORED_STROKE"
    return "NEAR_CAP_MARGINAL" if e / e_max > NEAR_CAP_U else "SEPARATED"


def _type_ok(val: Any, kind: str) -> bool:
    if kind == _T_STR:
        return type(val) is str
    if kind == _T_BOOL:
        return type(val) is bool
    if kind == _T_INT:
        return type(val) is int
    if kind == _T_FLOAT:
        return type(val) is float
    if kind == _T_OPTF:
        return val is None or type(val) is float
    if kind == _T_LIST:
        return type(val) is list
    if kind == _T_DICT:
        return type(val) is dict
    raise RunnerStop(f"모르는 형 {kind}")


def _check_result(res: dict, spec: dict) -> list[str]:
    missing, extra = RESULT_KEYS - set(res), set(res) - RESULT_KEYS
    if missing or extra:
        return [f"result_keys:missing={sorted(missing)} extra={sorted(extra)}"]
    bad = [f"result_type:{k}" for k, kind in RESULT_TYPES.items() if not _type_ok(res[k], kind)]
    if bad:
        return bad
    out = [f"result_header:{k}" for k, exp in RESULT_HEADER.items() if not a2c._strict_json_equal(res[k], exp)]
    expect = {"contact": spec["contact"], "mu": spec["mu"], "cells_min_d": spec["cells_min_d"], "seed": spec["seed"],
              "n_disks": spec["n_disks"], "grid": spec["grid"], "pack_sha256": spec["pack_sha256"], "dt": spec["dt"],
              "v_wall": spec["v_wall"], "kappa_target": spec["kappa_target"], "kappa_actual": spec["kappa_actual"],
              "phi0": spec["phi0"], "n_se_disks": spec["n_se_disks"], "n_am_disks": spec["n_am_disks"],
              "p_target_over_E": spec["p_target_over_E"], "do_unload": True, "sources": spec["pinned_sources"]}
    out += [f"result_param:{k}" for k, exp in expect.items() if not a2c._strict_json_equal(res[k], exp)]
    return out


def _check_receipt(rcpt: Any, files: dict, res: dict | None, parsed: dict | None) -> list[str]:
    if type(rcpt) is not dict or set(rcpt) != RECEIPT_KEYS:
        return ["receipt_keys"]
    out = []
    if rcpt["label"] != LABEL:
        out.append("receipt:label")
    if files["trace.csv"] is not None and rcpt["trace_sha256"] != files["trace.csv"]:
        out.append("hash:receipt.trace_sha256")
    if files["result.json"] is not None and rcpt["result_sha256"] != files["result.json"]:
        out.append("hash:receipt.result_sha256")
    if type(rcpt["rows"]) is not int:
        out.append("receipt:rows_type")
    else:
        if res is not None and rcpt["rows"] != res["steps_done"] + 1:
            out.append("receipt:rows!=steps_done+1")
        if parsed is not None and rcpt["rows"] != parsed["n_rows"]:
            out.append("receipt:rows!=trace_rows")
    return out


def _env_basis(env: dict | None, asserted: bool, old: dict, params_match: bool) -> str:
    if old.get("env") is None:
        return "OLD_ENV_UNKNOWN"
    if not asserted:
        return "NOT_ASSERTED"
    if env is None or any(env.get(k) != old["env"].get(k) for k in ENV_KEYS):
        return "ENV_DIFFERS"
    if not params_match:
        return "OLD_PARAMS_DIFFER"
    return "SAME_ENV"


def _load_identity(spec: dict, parsed: dict, res: dict, trace_bytes: bytes, old: dict,
                   env: dict | None, asserted: bool) -> dict:
    """가압 신원 — 옛 기록과 가압 구간을 대조한다.  같은 환경 (SAME_ENV) 일 때만 차 ≠ 0 이 TECH (§3) · 그 밖은 보고만."""
    k_u = parsed["n_load"]
    prefix_sha = _sha(trace_bytes[:parsed["row_end_offsets"][k_u]])
    full_sha = _sha(trace_bytes)
    keys = ("grid", "dt", "v_wall", "pack_sha256", "contact", "mu", "cells_min_d", "seed", "kappa_target")
    params_match = all(a2c._strict_json_equal(old.get(k), spec[k]) for k in keys)
    if old["do_unload"]:
        sha_kind, sha_equal = "full_trace", full_sha == old["trace_sha256"]
        k_u_old = old["steps_done"] - spec["n_unload_expected"]
    else:
        sha_kind, sha_equal = "load_prefix", prefix_sha == old["trace_sha256"]
        k_u_old = old["steps_done"]
    d_steps = k_u - k_u_old
    h_u_equal = res["h_u"] is not None and old["h_u"] is not None and res["h_u"] == old["h_u"]

    def _d(new, prev):
        return None if (new is None or prev is None) else new - prev
    return {
        "source": old["source"], "key": old["key"], "old_do_unload": old["do_unload"], "sha_kind": sha_kind,
        "sha_equal": sha_equal, "d_steps": d_steps, "h_u_equal": h_u_equal, "d_h_u": _d(res["h_u"], old["h_u"]),
        "d_phi_m_at_target": _d(res["phi_m_at_target"], old["phi_m_at_target"]),
        "old_e": old["e_springback"], "d_e": _d(res["e_springback"], old["e_springback"]),
        "identical": bool(sha_equal and d_steps == 0 and h_u_equal), "old_params_match": params_match,
        "env_basis": _env_basis(env, asserted, old, params_match),
    }


def _empty_core(spec: dict, files: dict) -> dict:
    return {
        "arm_id": spec.get("arm_id"), "spec_sha256": spec.get("spec_sha256"), "state": None, "tech_reasons": [],
        "files": files, "status": None, "hit_cap": None, "steps_done": None, "phi_m_at_target": None,
        "outcome_disposition": None, "trace_defect": None, "W": None, "n_unload_expected": spec.get("n_unload_expected"),
        "n_unload_from_trace_W": None, "n_unload_rows": None, "k_u": None, "h_u": None, "h_u_bit_match": None,
        "h_sep_trace": None, "h_sep_result": None, "h_sep_bit_match": None, "e_trace": None, "e_bit_match": None,
        "e": None, "e_max": None, "e_lower_bound": None, "u": None, "u_direct": None, "u_rule_formulas_agree": None,
        "m_sep": None, "remaining_confirm_steps": None, "p_wave_round_trip_steps": None,
        "u4_neg_steps_trace": None, "u4_neg_steps_result": None, "stop_replay": None, "load_identity": None,
    }


def analyze_arm(spec: dict, *, trace_bytes: bytes | None = None, result_bytes: bytes | None = None,
                receipt_bytes: bytes | None = None, driver_exception: str | None = None,
                env: dict | None = None, same_machine_asserted: bool = False, old_record: dict | None = None) -> dict:
    """한 팔의 원자료 (trace · result · receipt) 로 팔 상태를 정한다 — 순수 함수 (같은 입력 = 같은 출력)."""
    reasons: list[str] = []
    files = {n: (None if b is None else _sha(bytes(b)))
             for n, b in (("trace.csv", trace_bytes), ("result.json", result_bytes), ("receipt.json", receipt_bytes))}
    core = _empty_core(spec, files)
    if driver_exception is not None:
        reasons.append(f"driver_exception:{driver_exception}")
    for name in ("trace.csv", "result.json", "receipt.json"):
        if files[name] is None:
            reasons.append(f"missing:{name}")

    res = rcpt = parsed = None
    if result_bytes is not None:
        try:
            res = strict_json_loads(result_bytes, ascii_only=True)
        except ValueError as exc:
            reasons.append(f"result_json:{exc}")
        if res is not None and type(res) is not dict:
            reasons.append("result_json:dict 아님")
            res = None
    if receipt_bytes is not None:
        try:
            rcpt = strict_json_loads(receipt_bytes, ascii_only=True)
        except ValueError as exc:
            reasons.append(f"receipt_json:{exc}")
    if trace_bytes is not None:
        try:
            parsed = parse_trace_strict(trace_bytes)
        except TraceDefect as exc:
            reasons.append(f"trace:{exc.code}:{exc.detail}")
            core["trace_defect"] = f"{exc.code}:{exc.detail}"

    res_ok = False
    if res is not None:
        r_bad = _check_result(res, spec)
        reasons += r_bad
        res_ok = not r_bad
    if res_ok:
        core.update(status=res["status"], hit_cap=res["hit_cap"], steps_done=res["steps_done"],
                    phi_m_at_target=res["phi_m_at_target"], h_sep_result=res["h_sep"],
                    u4_neg_steps_result=res["u4_neg_top_steps"],
                    outcome_disposition=a2c._classify_arm_outcome(res)[1])
        if res["status"] != "COMPLETE":
            reasons.append(f"status:{res['status']}")
        if res["hit_cap"]:
            reasons.append("hit_cap")
        if res["phi_m_at_target"] is None:
            reasons.append("target_unreached:phi_m_at_target=None")
        if res["h_u"] is None:
            reasons.append("h_u_missing")
        if files["trace.csv"] is not None and res["trace_sha256"] != files["trace.csv"]:
            reasons.append("hash:result.trace_sha256")
        if res["u4_pass"] is not (res["u4_neg_top_steps"] == 0):
            reasons.append("u4_pass_mismatch")
    if rcpt is not None:
        reasons += _check_receipt(rcpt, files, res if res_ok else None, parsed)

    h_u = h_sep = e_t = None
    sep_pos = None
    if parsed is not None:
        cols = parsed["cols"]
        n_load, n_ul = parsed["n_load"], parsed["n_unload"]
        W = cols["height"][0]
        core.update(W=W, n_unload_rows=n_ul, k_u=n_load)
        if W != spec["width"]:
            reasons.append(f"W_mismatch:INITIAL 높이 {W!r} ≠ {spec['width']!r}")
        if n_ul != spec["n_unload_expected"]:
            reasons.append(f"unload_rows:{n_ul}!=n_unload={spec['n_unload_expected']}")
        if n_load < 1:
            reasons.append("trace:no_load_rows")
        else:
            h_u = cols["height"][n_load]
            core["h_u"] = h_u
        ul_idx = list(range(n_load + 1, parsed["n_rows"]))
        tops = [cols["p_top_over_E"][i] for i in ul_idx]          # 모두 유한 (엄격 읽기 통과)
        u4 = sum(1 for t in tops if t < U4_P_OVER_E)
        core["u4_neg_steps_trace"] = u4
        if u4:
            reasons.append(f"U4_FAIL:{u4}")
        cur = -math.inf
        suffix_max = [0.0] * len(tops)
        for i in range(len(tops) - 1, -1, -1):
            if tops[i] > cur:
                cur = tops[i]
            suffix_max[i] = cur
        for i, val in enumerate(suffix_max):
            if val <= SEP_P_OVER_E:
                sep_pos = i
                break
        if sep_pos is not None:
            h_sep = cols["height"][ul_idx[sep_pos]]
            core["m_sep"] = sep_pos + 1
        core["h_sep_trace"] = h_sep
        if res_ok:
            n_ul_w = math.ceil(STROKE_FRAC * W / (res["v_wall"] * res["dt"]))
            core["n_unload_from_trace_W"] = n_ul_w
            if n_ul_w != spec["n_unload_expected"]:
                reasons.append(f"n_unload_formula:{n_ul_w}!={spec['n_unload_expected']}")
            if res["steps_done"] != n_load + n_ul:
                reasons.append("steps_mismatch:steps_done≠LOAD+UNLOAD 행")
            if h_u is not None and res["h_u"] is not None:
                core["h_u_bit_match"] = res["h_u"] == h_u
                if res["h_u"] != h_u:
                    reasons.append("h_u_trace_mismatch")
                if h_sep is not None:
                    e_t = h_sep / res["h_u"] - 1.0
                core["e_trace"] = e_t
            sep_ok = (res["h_sep"] is None and h_sep is None) or \
                     (res["h_sep"] is not None and h_sep is not None and res["h_sep"] == h_sep)
            core["h_sep_bit_match"] = sep_ok
            if not sep_ok:
                reasons.append("h_sep_trace_mismatch")
            e_ok = (res["e_springback"] is None and e_t is None) or \
                   (res["e_springback"] is not None and e_t is not None and res["e_springback"] == e_t)
            core["e_bit_match"] = e_ok
            if not e_ok:
                reasons.append("e_trace_mismatch")
            if res["u4_neg_top_steps"] != u4:
                reasons.append(f"u4_trace_mismatch:{u4}!={res['u4_neg_top_steps']}")
            if n_load >= 1 and res["phi_m_at_target"] is not None:
                if res["phi_m_at_target"] != cols["phi_m"][n_load]:
                    reasons.append("phi_m_target_trace_mismatch")
                if res["phi_d_at_target"] is None or res["phi_d_at_target"] != cols["phi_d"][n_load]:
                    reasons.append("phi_d_target_trace_mismatch")
            try:
                rd = a2c.compute_trace_readouts(
                    trace_bytes, p_target_over_E=spec["p_target_over_E"], aux_p_over_E=spec["aux_p_over_E"],
                    p_cap_over_E=spec["p_cap_over_E"], window_time=spec["fixed_window_time"], expected_dt=spec["dt"])
                rp = rd["driver_stop_replay"]
                core["stop_replay"] = {"stop_kind": rp["stop_kind"], "stop_load_step": rp["stop_load_step"],
                                       "phi_m_at_stop": rp["phi_m_at_stop"]}
                if not a2c._verify_result_vs_trace_stop(
                        res, rd, do_unload=True, natural_max_load_steps=spec["natural_max_load_steps"],
                        natural_unload_steps=spec["natural_unload_steps"], max_steps_override=None):
                    reasons.append("stop_replay:result_vs_trace")
            except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError, OverflowError) as exc:
                reasons.append(f"stop_replay:{type(exc).__name__}:{exc}")
            rec = dict(status=res["status"], hit_cap=res["hit_cap"], phi_m_at_target=res["phi_m_at_target"],
                       h_u=res["h_u"], h_sep=res["h_sep"], e_springback=res["e_springback"], n_unload_rows=n_ul,
                       u4_neg_top_steps=res["u4_neg_top_steps"])
            reasons += [f"r1_tech:{r}" for r in CHECK.tech_r1(rec, spec["n_unload_expected"])]
            if old_record is not None and n_load >= 1:
                li = _load_identity(spec, parsed, res, bytes(trace_bytes), old_record, env, same_machine_asserted)
                core["load_identity"] = li
                if li["env_basis"] == "SAME_ENV" and not li["identical"]:
                    reasons.append("load_identity_mismatch_same_env")

    if not reasons:
        e = res["e_springback"]
        if h_u is None or h_u <= 0.0:
            reasons.append("h_u_nonpositive")
        elif e is not None and e <= 0.0:
            reasons.append("e_nonpositive")
    if reasons:
        core.update(state="TECH", tech_reasons=reasons)
        return core

    W = core["W"]
    e = res["e_springback"]
    e_max = STROKE_FRAC * W / h_u
    state = arm_state_from(e, e_max)
    core.update(state=state, e=e, e_max=e_max, p_wave_round_trip_steps=2.0 * h_u * spec["grid"] / P_WAVE_CFL)
    if e is None:
        core["e_lower_bound"] = e_max
    else:
        u = e / e_max
        u_direct = (h_sep - h_u) / (STROKE_FRAC * W)
        core.update(u=u, u_direct=u_direct, u_rule_formulas_agree=(u > NEAR_CAP_U) == (u_direct > NEAR_CAP_U),
                    remaining_confirm_steps=spec["n_unload_expected"] - core["m_sep"])
    return core


# ---------------------------------------------------------------------------
# 시드 판정 · 묶음 꼴 (확인 스크립트 classify_r1 · bundle_r1 + TECH 우선 + SY2R1-P301)
# ---------------------------------------------------------------------------

verdict_from = CHECK.verdict_from
band_r1 = CHECK.band_r1


def _one_sided_kind(arms: dict) -> tuple[str, str | None]:
    a16, f16 = arms["A16"]["state"], arms["F16"]["state"]
    cens = "CENSORED_STROKE"
    if a16 == cens and f16 == cens:
        return "NONE_BOTH_G16_CENSORED", None
    if a16 != cens and f16 != cens:
        return "NONE_NO_G16_CENSORED", None
    opposite = f16 if a16 == cens else a16
    if opposite == "SEPARATED":
        return "STRICT_ONE_SIDED", STRICT_LABEL
    return "OBSERVED_0P15W_BASIS", OBSERVED_LABEL


def judge_seed(seed: int, arms: dict) -> dict:
    """시드 판정 (§3): TECH 하나라도 → TECH (판정 없음) · 미분리 또는 경계 하나라도 → 미정 (+ 한쪽 경계 = 판정 밖
    기술 보고 · SY2R1-P301 표지) · 넷 다 분리 → r1 밴드 점 판정 (확인 스크립트 classify_r1 그대로)."""
    if set(arms) != set(SEED_KEYS):
        raise RunnerStop(f"s{seed}: 시드 판정 입력 팔 {sorted(arms)} ≠ {list(SEED_KEYS)}")
    for key in SEED_KEYS:
        arm = arms[key]
        if arm.get("state") not in ARM_STATES:
            raise RunnerStop(f"s{seed} {key}: 모르는 팔 상태 {arm.get('state')!r}")
        if arm["state"] == "TECH":
            continue
        e, e_max = arm.get("e"), arm.get("e_max")
        if not (type(e_max) is float and math.isfinite(e_max) and e_max > 0.0):
            raise RunnerStop(f"s{seed} {key}: e_max {e_max!r}")
        if (e is None) != (arm["state"] == "CENSORED_STROKE"):
            raise RunnerStop(f"s{seed} {key}: 상태 {arm['state']} ↔ e {e!r}")
        if e is not None and not (type(e) is float and math.isfinite(e) and e > 0.0):
            raise RunnerStop(f"s{seed} {key}: e {e!r}")
        if arm_state_from(e, e_max) != arm["state"]:
            raise RunnerStop(f"s{seed} {key}: 상태 {arm['state']} ≠ 규칙 {arm_state_from(e, e_max)}")
    ids = {k: arms[k].get("arm_id") for k in SEED_KEYS}
    out = {"seed": int(seed), "arm_ids": ids, "status": None, "verdict": None, "reasons": [], "reason_arms": [],
           "tech_arms": [], "one_sided": None, "one_sided_kind": None, "one_sided_label": None,
           "d_a": None, "d_f": None, "band": None, "l_val": None}
    tech = [k for k in SEED_KEYS if arms[k]["state"] == "TECH"]
    if tech:
        out.update(status="TECH", tech_arms=[ids[k] for k in tech])
        return out
    cr_arms = {(k[0], int(k[1:])): {"e": arms[k]["e"], "e_max": arms[k]["e_max"]} for k in SEED_KEYS}
    verdict, info = CHECK.classify_r1(cr_arms, near_cap_rule=True)
    undet = [k for k in SEED_KEYS if arms[k]["state"] in ("CENSORED_STROKE", "NEAR_CAP_MARGINAL")]
    expect = [f"{arms[k]['state']}({k})" for k in undet]
    if list(info.get("reasons", [])) != expect or (verdict == "미정") != bool(undet) or verdict not in VERDICTS:
        raise RunnerStop(f"s{seed}: classify_r1 ({verdict} · {info.get('reasons')}) ≠ 팔 상태 {expect}")
    out.update(status="JUDGED", verdict=verdict)
    if verdict == "미정":
        kind, label = _one_sided_kind(arms)
        side = info.get("one_sided")
        if (side is not None) != (kind in ("STRICT_ONE_SIDED", "OBSERVED_0P15W_BASIS")):
            raise RunnerStop(f"s{seed}: 한쪽 경계 {side!r} ↔ 꼴 {kind}")
        out.update(reasons=expect, reason_arms=[ids[k] for k in undet], one_sided=side, one_sided_kind=kind,
                   one_sided_label=label)
    else:
        out.update(d_a=info["d_a"], d_f=info["d_f"], band=info["band"], l_val=info["l_val"])
    return out


def judge_bundle(seed_judgments: dict) -> dict:
    """묶음 꼴 (§3 · 이름 = r0 그대로): TECH 시드가 하나라도 → K02UL_TECH (판정 없음) · 그 밖 = bundle_r1 +
    미정 사유 꼬리 (사유 · 팔)."""
    seeds = sorted(int(s) for s in seed_judgments)
    if seeds != list(SEEDS):
        raise RunnerStop(f"묶음 입력 시드 {seeds} ≠ {list(SEEDS)}")
    sj = {int(s): v for s, v in seed_judgments.items()}
    tech_arms = [a for s in SEEDS if sj[s].get("status") == "TECH" for a in sj[s].get("tech_arms", [])]
    if any(sj[s].get("status") == "TECH" for s in SEEDS):
        text = (f"K02UL_TECH (판정 없음 · TECH 팔 {len(tech_arms)}: {', '.join(tech_arms)} · 다시 돌릴지 = 1저자)")
        return {"form": "K02UL_TECH", "text": text, "counts": None, "tech_arms": tech_arms, "undet_reasons": []}
    for s in SEEDS:
        if sj[s].get("status") != "JUDGED" or sj[s].get("verdict") not in VERDICTS:
            raise RunnerStop(f"s{s}: 판정 상태 {sj[s].get('status')} · {sj[s].get('verdict')!r}")
    base = CHECK.bundle_r1({str(s): sj[s]["verdict"] for s in SEEDS})
    form = base.split(" ", 1)[0]
    undet = []
    for s in SEEDS:
        if sj[s]["verdict"] == "미정":
            pairs = " · ".join(f"{r} {a}" for r, a in zip(sj[s].get("reasons", []), sj[s].get("reason_arms", [])))
            undet.append(f"s{s} = {pairs}")
    text = base + (f" · 미정 사유: {'; '.join(undet)}" if undet else "")
    counts = {v: sum(1 for s in SEEDS if sj[s]["verdict"] == v) for v in VERDICTS}
    return {"form": form, "text": text, "counts": counts, "tech_arms": [], "undet_reasons": undet}


# ---------------------------------------------------------------------------
# 사양 (입력 지문) · 옛 기록
# ---------------------------------------------------------------------------

def spec_sha256(spec_wo_sha: dict) -> str:
    body = {k: v for k, v in spec_wo_sha.items() if k != "spec_sha256"}
    canon = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return _sha(canon.encode("ascii"))


def build_arm_spec(arm_id: str, contact: str, cells: int, seed: int, *, phys: dict, pins: dict,
                   old_record_ref: dict | None = None, limit_s: float = LIMIT_S) -> dict:
    """팔 사양 = 입력 지문 (팩 해시 · 실제 격자 · dt · limit_s · do_unload · 원천 · 드라이버 · 러너 · 옛 기록)."""
    if arm_id != f"K02UL_{contact}05_g{cells}_s{seed}" or contact not in ("A", "F") or cells not in (12, 16) \
            or seed not in SEEDS:
        raise RunnerStop(f"등록 밖 팔: {arm_id} ({contact}, {cells}, {seed})")
    spec = {
        "registration": REGISTRATION, "study_scope": STUDY_SCOPE, "decision_doc": DECISION_DOC, "arm_id": arm_id,
        "contact": contact, "mu": MU, "cells_min_d": int(cells), "seed": int(seed), "n_disks": N_DISKS,
        "kappa_target": KAPPA, "do_unload": True, "max_steps_override": None, "schedule_kind": "RUN",
        "limit_s": float(limit_s), "p_target_over_E": P_TARGET, "aux_p_over_E": AUX_P,
        "p_cap_over_E": float(phys["p_cap_over_E"]), "fixed_window_time": float(a2c.FIXED_WINDOW_TIME),
        "stroke_frac": STROKE_FRAC, "sep_p_over_E": SEP_P_OVER_E, "u4_p_over_E": U4_P_OVER_E,
        "near_cap_u": NEAR_CAP_U, "p_wave_cfl": P_WAVE_CFL,
        "pack_sha256": [str(x) for x in phys["pack_sha256"]], "kappa_actual": float(phys["kappa_actual"]),
        "phi0": float(phys["phi0"]), "n_se_disks": int(phys["n_se_disks"]), "n_am_disks": int(phys["n_am_disks"]),
        "width": float(phys["width"]), "grid": int(phys["grid"]), "dt": float(phys["dt"]),
        "v_wall": float(phys["v_wall"]), "natural_max_load_steps": int(phys["natural_max_load_steps"]),
        "natural_unload_steps": int(phys["natural_unload_steps"]),
        "n_unload_expected": int(phys["natural_unload_steps"]),
        "pinned_sources": dict(pins["pinned_sources"]), "pinned_files": dict(pins["pinned_files"]),
        "runner_sha256": str(pins["runner_sha256"]),
        "old_record_ref": None if old_record_ref is None else dict(old_record_ref),
    }
    if spec["p_cap_over_E"] != a2c.P_CAP_OVER_E or \
            spec["n_unload_expected"] != math.ceil(STROKE_FRAC * spec["width"] / (spec["v_wall"] * spec["dt"])):
        raise RunnerStop(f"{arm_id}: 사양 안 상한 · n_unload 식 불일치")
    spec["spec_sha256"] = spec_sha256(spec)
    return spec


def old_record_for(spec: dict, root: Path = ROOT) -> dict | None:
    """사양의 old_record_ref 로 옛 가압 기록을 읽는다 (파일 sha256 대조 · 다르면 멈춤)."""
    ref = spec.get("old_record_ref")
    if ref is None:
        return None

    def _read(rel, sha):
        path = Path(root) / rel
        if not path.is_file():
            raise RunnerStop(f"옛 기록 파일 없음: {rel}")
        raw = path.read_bytes()
        if _sha(raw) != sha:
            raise RunnerStop(f"옛 기록 sha256 불일치: {rel}")
        try:
            return strict_json_loads(raw, ascii_only=False)
        except ValueError as exc:
            raise RunnerStop(f"옛 기록 JSON: {rel}: {exc}") from None
    try:
        obj = _read(ref["path"], ref["sha256"])
        rec = obj["arms"][ref["key"]] if ref["key"] is not None else obj
        env = None
        if ref.get("meta_path") is not None:
            meta = _read(ref["meta_path"], ref["meta_sha256"])
            env = {k: meta["env"].get(k) for k in ENV_KEYS}
        out = {"source": ref["source"], "key": _ref_label(ref), "env": env}
        for k in ("do_unload", "steps_done", "phi_m_at_target", "h_u", "h_sep", "e_springback", "trace_sha256",
                  "grid", "dt", "v_wall", "pack_sha256", "contact", "mu", "cells_min_d", "seed", "kappa_target"):
            out[k] = rec[k]
    except (KeyError, TypeError) as exc:
        raise RunnerStop(f"옛 기록 꼴: {ref.get('path')}: {exc!r}") from None
    return out


def env_snapshot() -> dict:
    env = {"python": platform.python_version(), "numpy": str(a2c.np.__version__)}
    for key in THREAD_ENV_KEYS:
        env[key] = os.environ.get(key)
    return env


def real_pins(engine) -> dict:
    return {"pinned_sources": engine.source_record(), "pinned_files": verify_pins(ROOT), "runner_sha256": RUNNER_SHA}


def build_real_specs(root: Path = ROOT) -> list[dict]:
    """실제 12 팔 사양 — 팩 생성기 · 재료 상수만 부른다 (MPM 0 걸음).  옛 기록과 격자 · dt · 팩이 다르면 멈춤."""
    eng = s2.load_engine(root)
    eng.verify()
    pins = real_pins(eng)
    specs = []
    for arm_id, contact, cells, seed in ARMS:
        phys = a2c.expected_arm_physics_params(KAPPA, cells, seed, n_disks=N_DISKS, root=root)
        spec = build_arm_spec(arm_id, contact, cells, seed, phys=phys, pins=pins,
                              old_record_ref=OLD_RECORD_REFS[arm_id])
        old = old_record_for(spec, root)
        for key in ("grid", "dt", "v_wall", "pack_sha256", "contact", "mu", "cells_min_d", "seed", "kappa_target"):
            if not a2c._strict_json_equal(old[key], spec[key]):
                raise RunnerStop(f"{arm_id}: 옛 기록 {old['source']} 와 {key} 가 다르다 (팩 · 환경 확인 전 실행 금지)")
        specs.append(spec)
    return specs


def driver_call_kwargs(spec: dict, out: Path) -> dict:
    """결정안 §4: run_3b_arm 직접 · limit_s 넘김 · do_unload true · 상한 덮어쓰기 없음."""
    return dict(kappa_target=spec["kappa_target"], contact=spec["contact"], mu=spec["mu"],
                cells_min_d=spec["cells_min_d"], n_disks=spec["n_disks"], seed=spec["seed"], out=out,
                do_unload=True, max_steps_override=None, kind="RUN", limit_s=spec["limit_s"])


# ---------------------------------------------------------------------------
# 영수증 · 쓰기 · 재개 검증
# ---------------------------------------------------------------------------

def write_json_strict(path: Path, obj: Any) -> None:
    path = Path(path)
    data = (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    tmp = path.parent / f".{path.name}.tmp.{os.getpid()}.{time.time_ns()}"
    try:
        with tmp.open("xb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def _norm(obj: Any) -> Any:
    return json.loads(json.dumps(obj, sort_keys=True, allow_nan=False))


def _now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _mask(text: str, *extra: Path) -> str:
    for path, tag in [(p, "<작업 폴더>") for p in extra] + [(ROOT, "<리포>"), (Path.home(), "<홈>"),
                                                            (Path(tempfile.gettempdir()), "<임시>")]:
        s = str(path)
        if len(s) > 1:
            text = text.replace(s, tag)
    return text


def make_arm_receipt(spec: dict, core: dict, inputs: dict, run_meta: dict) -> dict:
    return {**HEADER, "registration": REGISTRATION, "study_scope": STUDY_SCOPE, "scope_note": SCOPE_NOTE,
            "af_relative_only_not_unload_value": True, "arm_id": spec["arm_id"], "spec": spec,
            "spec_sha256": spec["spec_sha256"], "runner_sha256": RUNNER_SHA, "inputs": inputs, "core": core,
            "run_meta": run_meta}


def _read_or_none(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() else None


def verify_published_arm(arm_dir: Path, *, expected_spec: dict | None = None) -> dict:
    """끝난 팔 폴더 검증 — 영수증 · 사양 지문 · 원자료를 다시 판독해 영수증 core 와 같아야 한다 (다르면 멈춤)."""
    arm = arm_dir.name
    path = arm_dir / RECEIPT_NAME
    if not path.is_file():
        raise RunnerStop(f"{arm}: {RECEIPT_NAME} 없음 (모르는 팔 폴더 · 손대지 않고 멈춤)")
    try:
        rc = strict_json_loads(path.read_bytes(), ascii_only=False)
    except ValueError as exc:
        raise RunnerStop(f"{arm}: 영수증 JSON: {exc}") from None
    try:
        spec, inputs, stored = rc["spec"], rc["inputs"], rc["core"]
        ok = (type(rc) is dict and all(rc.get(k) is v for k, v in HEADER.items() if type(v) is bool)
              and rc.get("label") == LABEL and rc.get("registration") == REGISTRATION and rc.get("arm_id") == arm
              and type(spec) is dict and spec.get("arm_id") == arm and spec.get("registration") == REGISTRATION
              and rc.get("spec_sha256") == spec.get("spec_sha256") == spec_sha256(spec)
              and type(inputs) is dict and set(inputs) == {"driver_exception", "env", "same_machine_asserted"})
    except (KeyError, TypeError):
        ok = False
    if not ok:
        raise RunnerStop(f"{arm}: 영수증 머리 · 사양 지문 불일치 (verify)")
    if expected_spec is not None:
        if not a2c._strict_json_equal(_norm(spec), _norm(expected_spec)):
            raise RunnerStop(f"{arm}: 사양이 바뀜 (러너 · 원천 · 팩 · limit_s) — 새 작업 폴더를 쓰라 (verify)")
    else:
        entry = next((a for a in ARMS if a[0] == arm), None)
        if entry is None or (spec.get("contact"), spec.get("cells_min_d"), spec.get("seed")) != entry[1:] \
                or spec.get("runner_sha256") != RUNNER_SHA or spec.get("pinned_files") != verify_pins(ROOT):
            raise RunnerStop(f"{arm}: 판정 전용 — 다른 판 러너 · 핀으로 만든 팔 (verify)")
    raw = {n: _read_or_none(arm_dir / n) for n in ("trace.csv", "result.json", "receipt.json")}
    core = analyze_arm(spec, trace_bytes=raw["trace.csv"], result_bytes=raw["result.json"],
                       receipt_bytes=raw["receipt.json"], driver_exception=inputs["driver_exception"],
                       env=inputs["env"], same_machine_asserted=inputs["same_machine_asserted"],
                       old_record=old_record_for(spec))
    if not a2c._strict_json_equal(_norm(core), stored):
        raise RunnerStop(f"{arm}: 다시 읽은 판정이 영수증과 다름 — 손댄 원자료 또는 다른 판 (verify · 덮지 않음)")
    return rc


# ---------------------------------------------------------------------------
# 실행
# ---------------------------------------------------------------------------

def run_one_arm(spec: dict, out_root: Path, *, run_fn=None, engine_loader=None, env: dict,
                same_machine_asserted: bool) -> dict:
    """한 팔: staging 에서 핀 드라이버 → 엄격 판독 → arm_receipt.json → 한 번 rename 으로 게시 (TECH 도 게시)."""
    out_root = Path(out_root)
    arm = spec["arm_id"]
    final = out_root / arm
    if final.exists():
        raise RunnerStop(f"{arm}: 이미 있는 팔 폴더를 덮지 않는다")
    stage = out_root / f".{arm}.staging.{os.getpid()}.{time.time_ns()}"
    started = _now_utc()
    t0 = time.monotonic()
    print(f"[START] {arm} grid={spec['grid']} n_unload={spec['n_unload_expected']} limit_s={spec['limit_s']:.0f}",
          flush=True)
    exc_txt = None
    fn = run_fn if run_fn is not None else s2.run_3b_arm
    try:
        engine = engine_loader() if engine_loader is not None else s2.load_engine(ROOT)
        fn(engine, **driver_call_kwargs(spec, stage))
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException as exc:  # noqa: BLE001 — 드라이버 예외 = TECH 입력 (사유 기록)
        exc_txt = _mask(f"{type(exc).__name__}: {exc}", out_root.resolve(), out_root)[:400]
    stage.mkdir(exist_ok=True)
    raw = {n: _read_or_none(stage / n) for n in ("trace.csv", "result.json", "receipt.json")}
    inputs = {"driver_exception": exc_txt, "env": dict(env), "same_machine_asserted": bool(same_machine_asserted)}
    core = analyze_arm(spec, trace_bytes=raw["trace.csv"], result_bytes=raw["result.json"],
                       receipt_bytes=raw["receipt.json"], old_record=old_record_for(spec), **inputs)
    rusage = a2c._max_rss_mb()
    run_meta = {"started_utc": started, "finished_utc": _now_utc(), "wall_s": round(time.monotonic() - t0, 3),
                "max_rss_mb": rusage}
    receipt = make_arm_receipt(spec, _norm(core), inputs, run_meta)
    write_json_strict(stage / RECEIPT_NAME, receipt)
    os.rename(stage, final)
    u_txt = "-" if core["u"] is None else f"{core['u']:.6f}"
    print(f"[DONE] {arm} state={core['state']} u={u_txt} m_sep={core['m_sep']} wall={run_meta['wall_s']:.1f}s"
          + (f" reasons={core['tech_reasons'][:3]}" if core["state"] == "TECH" else ""), flush=True)
    return receipt


def _pool_worker(args: tuple) -> dict:
    spec, out_root, run_fn, engine_loader, env, asserted = args
    return run_one_arm(spec, Path(out_root), run_fn=run_fn, engine_loader=engine_loader, env=env,
                       same_machine_asserted=asserted)


def _preserve_stale(out_root: Path, prefix: str, label: str) -> list[str]:
    moved = []
    for path in sorted(out_root.glob(f"{prefix}.staging.*")):
        dst_root = out_root / "_incomplete"
        dst_root.mkdir(exist_ok=True)
        dst = dst_root / f"{label}.STALE_STAGING.{os.getpid()}.{time.time_ns()}"
        os.rename(path, dst)
        moved.append(dst.name)
        print(f"[PRESERVE] 끊긴 staging → _incomplete/{dst.name} (지우지 않음)", flush=True)
    return moved


def _check_out_root(out_root: Path) -> None:
    names = {a[0] for a in ARMS}
    allowed = {LOCK_NAME, SUMMARY_NAME, JUDGE_NAME, "_incomplete", XC_DIR} | names
    unknown = []
    for path in out_root.iterdir():
        nm = path.name
        if nm in allowed or nm.startswith(f".{XC_DIR}.staging.") or \
                any(nm.startswith(f".{a}.staging.") for a in names) or \
                (nm.startswith(f".{SUMMARY_NAME}.tmp.") or nm.startswith(f".{JUDGE_NAME}.tmp.")):
            continue
        unknown.append(nm)
    if unknown:
        raise RunnerStop(f"작업 폴더에 모르는 항목 {sorted(unknown)[:5]} — 새 (빈) 작업 폴더를 쓰라")
    summ = out_root / SUMMARY_NAME
    if summ.is_file():
        try:
            prev = strict_json_loads(summ.read_bytes(), ascii_only=False)
        except ValueError as exc:
            raise RunnerStop(f"{SUMMARY_NAME} 를 못 읽음: {exc}") from None
        if type(prev) is not dict or prev.get("registration") != REGISTRATION:
            raise RunnerStop(f"{SUMMARY_NAME} 의 등록 이름이 다르다 — 새 작업 폴더를 쓰라")


def _seed_arm_view(core: dict) -> dict:
    return {"arm_id": core["arm_id"], "state": core["state"], "e": core["e"], "e_max": core["e_max"], "u": core["u"]}


def _flags(cores: dict, sj: dict) -> dict:
    f_cens = [a for a, c in cores.items() if a.startswith("K02UL_F") and c["state"] == "CENSORED_STROKE"]
    u4 = [a for a, c in cores.items() if any(r.startswith("U4_FAIL") for r in c["tech_reasons"])]
    undet = [s for s in SEEDS if sj[str(s)]["verdict"] == "미정"]
    lock2 = len(undet) >= 2 or sj["101"]["verdict"] == "미정"
    return {
        "f_censored_count": len(f_cens), "f_censored_arms": f_cens,
        "f_censored_note": ("F 미분리 ≥ 1 → 3D Phase 1 v2 G2 HOLD (K=8 탈압 분리 못 함) 과 같은 꼴이 2D 에도 있다는 표지"
                            if f_cens else None),
        "u4_fail_arms": u4,
        "u4_note": "U4 FAIL → 판 일방향 구현 조사 ((라) 꼴)" if u4 else None,
        "undet_seeds_by_stroke": undet,
        "lock2_condition": bool(lock2),
        "lock2_note": ("잠금 2 조건 충족 → 행정 연장 = 별도 등록 (안 라) 만 · 이 런 판정 (미정) 은 바꾸지 않는다 "
                       "(결정안 r1 §3 처분 · 1저자 12-07: 경계로 미정인 시드도 센다)" if lock2 else None),
        "tech_seeds_excluded": [s for s in SEEDS if sj[str(s)]["status"] == "TECH"],
    }


def _predictions(cores: dict, sj: dict, bundle: dict) -> dict:
    complete = sum(1 for c in cores.values() if c["status"] == "COMPLETE")
    cap0 = sum(1 for c in cores.values() if c["hit_cap"] is False)
    u4ok = sum(1 for c in cores.values() if c["u4_neg_steps_trace"] == 0 and c["u4_neg_steps_result"] == 0)
    p2_arms = {a: cores[a]["load_identity"] for a in
               ("K02UL_A05_g16_s202", "K02UL_F05_g16_s202", "K02UL_A05_g16_s303", "K02UL_F05_g16_s303")}
    if any(v is None for v in p2_arms.values()):
        p2 = {"scored": False, "holds": None, "note": "옛 기록 없음 또는 TECH (NOT_AVAILABLE)", "arms": p2_arms}
    else:
        same = all(v["env_basis"] == "SAME_ENV" for v in p2_arms.values())
        p2 = {"scored": same, "holds": all(v["identical"] for v in p2_arms.values()) if same else None,
              "note": None if same else "같은 기계 · 같은 판이 아님 (--same-machine-as-a2c · 판 대조) → 차는 보고만",
              "arms": {a: {k: v[k] for k in ("env_basis", "identical", "d_steps", "d_phi_m_at_target", "sha_equal")}
                       for a, v in p2_arms.items()}}
    f_sep = sum(1 for a, c in cores.items() if a.startswith("K02UL_F") and c["state"] in ("SEPARATED", "NEAR_CAP_MARGINAL"))
    pred4 = {"101": "미정", "202": "밴드 안", "303": "밴드 안"}
    p5 = {}
    for a in ("K02UL_A05_g12_s101", "K02UL_F05_g12_s101"):
        li = cores[a]["load_identity"]
        if li is None or li.get("old_e") is None:
            p5[a] = {"d_e": None, "within_0p005": None, "note": "옛 탈압 값 없음 또는 TECH"}
        elif li["d_e"] is None:
            p5[a] = {"d_e": None, "within_0p005": False, "note": f"새 팔 상태 {cores[a]['state']} (e 없음)"}
        else:
            p5[a] = {"d_e": li["d_e"], "within_0p005": abs(li["d_e"]) <= 0.005, "note": None}
    p5_vals = [v["within_0p005"] for v in p5.values()]
    return {
        "note": "예측 대조 = 보고 · 판정 아님 (결정안 r1 §3 P-UL-1–5 · 결과 전 등록)",
        "P-UL-1": {"complete": complete, "hit_cap_false": cap0, "u4_pass": u4ok, "of": len(cores),
                   "holds": complete == cap0 == u4ok == len(cores)},
        "P-UL-2": p2,
        "P-UL-3": {"f_with_h_sep": f_sep, "of": 6, "holds": f_sep == 6},
        "P-UL-4": {"predicted": pred4, "actual": {k: sj[k]["verdict"] for k in pred4},
                   "predicted_form": "K02UL_UNDET", "actual_form": bundle["form"],
                   "holds": bundle["form"] == "K02UL_UNDET"},
        "P-UL-5": {"arms": p5, "holds": None if None in p5_vals else all(p5_vals)},
    }


def build_summary(receipts: dict, *, mode: str, env: dict | None, same_machine_asserted: bool | None,
                  crosscheck: Any, wall_s: float) -> dict:
    cores = {a[0]: receipts[a[0]]["core"] for a in ARMS}
    sj = {}
    for s in SEEDS:
        arms = {f"{c}{g}": _seed_arm_view(cores[f"K02UL_{c}05_g{g}_s{s}"]) for c in ("A", "F") for g in (12, 16)}
        sj[str(s)] = judge_seed(s, arms)
    bundle = judge_bundle({int(k): v for k, v in sj.items()})
    return _norm({
        **HEADER, "registration": REGISTRATION, "study_scope": STUDY_SCOPE, "decision_doc": DECISION_DOC,
        "scope_note": SCOPE_NOTE, "one_sided_note": ONE_SIDED_NOTE, "af_relative_only_not_unload_value": True,
        "status": "JUDGED", "mode": mode, "env": env, "same_machine_asserted": same_machine_asserted,
        "crosscheck": crosscheck, "runner_sha256": RUNNER_SHA, "pinned_files": dict(PINNED_FILES),
        "n_arms": len(ARMS), "arm_order": [a[0] for a in ARMS],
        "arm_states": {a: c["state"] for a, c in cores.items()}, "arms": cores,
        "spec_sha256": {a: receipts[a]["spec_sha256"] for a in cores},
        "seed_judgments": sj, "bundle": bundle, "flags": _flags(cores, sj),
        "predictions_check": _predictions(cores, sj, bundle), "timestamp_utc": _now_utc(),
        "wall_s": round(float(wall_s), 2),
    })


def _check_specs(specs: list[dict]) -> None:
    if [s.get("arm_id") for s in specs] != [a[0] for a in ARMS]:
        raise RunnerStop("사양 목록이 등록된 12 팔 · 순서와 다르다")
    for spec, (arm, contact, cells, seed) in zip(specs, ARMS):
        if (spec.get("contact"), spec.get("cells_min_d"), spec.get("seed")) != (contact, cells, seed) or \
                spec.get("spec_sha256") != spec_sha256(spec) or spec.get("do_unload") is not True:
            raise RunnerStop(f"{arm}: 사양 지문 · 팔 정의 불일치")


def run_all(specs: list[dict], out_root: Path, *, workers: int = WORKERS_DEFAULT, run_fn=None, engine_loader=None,
            crosscheck_fn=None, env: dict | None = None, same_machine_asserted: bool = False) -> dict:
    """12 팔 실행 (또는 재개) → 판정 → k02ul_summary.json.  실패 = RunnerStop (사유)."""
    t0 = time.monotonic()
    out_root = Path(out_root)
    env = dict(env) if env is not None else env_snapshot()
    bad = [k for k in THREAD_ENV_KEYS if env.get(k) != "1"]
    if bad:
        raise RunnerStop(f"스레드 변수 넷 = 1 이어야 한다 (§4): {bad}")
    if type(workers) is not int or not 0 <= workers <= len(ARMS):
        raise RunnerStop(f"--workers {workers!r} (0 = 한 프로세스 차례로 · 1–12)")
    _check_specs(specs)
    out_root.mkdir(parents=True, exist_ok=True)
    with a2c._ExclusiveFileLock(out_root / LOCK_NAME, owner_label="k02ul:run"):
        _check_out_root(out_root)
        try:
            engine = engine_loader() if engine_loader is not None else s2.load_engine(ROOT)
            xc = (crosscheck_fn or a2c.run_crosscheck_100)(engine, out_root)
        except Exception as exc:  # noqa: BLE001
            raise RunnerStop(f"100 걸음 교차 대조 (REF_S100) 실패 — 팔을 띄우지 않는다: {type(exc).__name__}: {exc}") from exc
        if not (type(xc) is dict and xc.get("crosscheck_ok") is True):
            raise RunnerStop(f"100 걸음 교차 대조 결과 꼴: {xc!r}")
        _preserve_stale(out_root, f".{XC_DIR}", XC_DIR)
        receipts: dict[str, dict] = {}
        to_run = []
        for spec in specs:
            arm = spec["arm_id"]
            _preserve_stale(out_root, f".{arm}", arm)
            if (out_root / arm).exists():
                rc = verify_published_arm(out_root / arm, expected_spec=spec)
                if rc["inputs"]["env"] != env or rc["inputs"]["same_machine_asserted"] != bool(same_machine_asserted):
                    raise RunnerStop(f"{arm}: 다른 환경 · 다른 주장으로 만든 팔과 섞지 않는다 (§4 · agy Q9)")
                receipts[arm] = rc
                print(f"[SKIP] {arm}: 영수증 검증 통과 · state={rc['core']['state']}", flush=True)
            else:
                to_run.append(spec)
        errors: dict[str, str] = {}
        if to_run:
            print(f"[RUN] 팔 {len(to_run)} · workers={workers or '0 (한 프로세스)'} · CPU {os.cpu_count()}"
                  + (" (일꾼 > CPU = 느려짐 · 결과는 같음)" if workers and workers > (os.cpu_count() or 0) else ""),
                  flush=True)
        if workers == 0:
            for spec in to_run:
                try:
                    receipts[spec["arm_id"]] = run_one_arm(spec, out_root, run_fn=run_fn, engine_loader=engine_loader,
                                                           env=env, same_machine_asserted=same_machine_asserted)
                except Exception as exc:  # noqa: BLE001
                    errors[spec["arm_id"]] = f"{type(exc).__name__}: {exc}"
        elif to_run:
            with concurrent.futures.ProcessPoolExecutor(max_workers=min(workers, len(to_run))) as ex:
                futs = {ex.submit(_pool_worker, (s, str(out_root), run_fn, engine_loader, env,
                                                 bool(same_machine_asserted))): s["arm_id"] for s in to_run}
                for fut in concurrent.futures.as_completed(futs):
                    try:
                        receipts[futs[fut]] = fut.result()
                    except Exception as exc:  # noqa: BLE001
                        errors[futs[fut]] = f"{type(exc).__name__}: {exc}"
        if errors:
            write_json_strict(out_root / SUMMARY_NAME, _norm({
                **HEADER, "registration": REGISTRATION, "study_scope": STUDY_SCOPE, "status": "RUNNER_ERROR",
                "runner_errors": {a: _mask(t, out_root.resolve(), out_root) for a, t in sorted(errors.items())},
                "done_arms": sorted(receipts), "timestamp_utc": _now_utc()}))
            raise RunnerStop(f"러너 오류 팔 {sorted(errors)} — 판정 없음 (원자료는 staging 또는 _incomplete 에 남김)")
        summary = build_summary(receipts, mode="run", env=env, same_machine_asserted=bool(same_machine_asserted),
                                crosscheck=xc, wall_s=time.monotonic() - t0)
        write_json_strict(out_root / SUMMARY_NAME, summary)
        return summary


def judge_only(out_root: Path) -> dict:
    """계산 0 · 끝난 12 팔을 원자료부터 다시 판독 · 판정 → k02ul_judge_only.json (실행 요약은 건드리지 않는다)."""
    t0 = time.monotonic()
    out_root = Path(out_root)
    if not out_root.is_dir():
        raise RunnerStop("작업 폴더 없음")
    with a2c._ExclusiveFileLock(out_root / LOCK_NAME, owner_label="k02ul:judge_only"):
        receipts, missing = {}, []
        for arm, *_rest in ARMS:
            if (out_root / arm).is_dir():
                receipts[arm] = verify_published_arm(out_root / arm)
            else:
                missing.append(arm)
        if missing:
            raise RunnerStop(f"끝난 팔이 없다: {missing} — 판정 없음")
        envs = {json.dumps(rc["inputs"]["env"], sort_keys=True) for rc in receipts.values()}
        asserts = {rc["inputs"]["same_machine_asserted"] for rc in receipts.values()}
        if len(envs) != 1 or len(asserts) != 1:
            raise RunnerStop("팔들의 실행 환경이 섞였다 — 판정 없음")
        prod = out_root / SUMMARY_NAME
        xc = {"production_summary_sha256": _sha(prod.read_bytes())} if prod.is_file() else None
        summary = build_summary(receipts, mode="judge_only", env=json.loads(envs.pop()),
                                same_machine_asserted=asserts.pop(), crosscheck=xc, wall_s=time.monotonic() - t0)
        write_json_strict(out_root / JUDGE_NAME, summary)
        return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _require_out(out: Path | None, *, must_exist: bool = False) -> Path:
    if out is None:
        raise RunnerStop("--out <작업 폴더> 가 필요하다 (리포 밖 · 새 폴더)")
    resolved = Path(out).expanduser().resolve()
    if resolved == ROOT or ROOT in resolved.parents:
        raise RunnerStop("작업 폴더가 리포 안이다 — 리포 밖 폴더를 쓰라 (원자료 tar 는 리포에 넣지 않는다)")
    if must_exist and not resolved.is_dir():
        raise RunnerStop("작업 폴더가 없다")
    return resolved


def _print_header(tag: str) -> None:
    env = env_snapshot()
    print(f"[{tag}] {REGISTRATION} · {DECISION_DOC}", flush=True)
    print(f"[{tag}] 핀 {len(PINNED_FILES)} 파일 sha256 OK (드라이버 둘 · A-2C 러너 · 확인 스크립트) · "
          f"러너 sha256 {RUNNER_SHA[:16]}…", flush=True)
    print(f"[{tag}] 환경 python {env['python']} · numpy {env['numpy']} · "
          + " · ".join(f"{k}={env[k]}" for k in THREAD_ENV_KEYS), flush=True)


def _cmd_dry_run(args) -> int:
    out_txt = str(_require_out(args.out)) if args.out is not None else "<작업 폴더>"
    _print_header("DRY-RUN")
    print("[DRY-RUN] 팔 목록 · 명령만 (MPM 0 걸음 · 팩 생성 0 · 쓰기 0)", flush=True)
    for i, (arm, contact, cells, seed) in enumerate(ARMS, 1):
        ref = OLD_RECORD_REFS[arm]
        print(f"  {i:2d} {arm}  contact={contact} mu={MU} cells={cells} seed={seed} kappa={KAPPA} do_unload=True "
              f"limit_s={LIMIT_S:.0f} old={ref['source']}:{_ref_label(ref)}", flush=True)
    print("[DRY-RUN] 팔마다 부르는 함수: suyoung_planA_step2_driver.run_3b_arm(engine, kappa_target=0.2, contact=<A|F>, "
          f"mu=0.5, cells_min_d=<12|16>, n_disks=64, seed=<s>, out=<작업 폴더>/.<팔>.staging.<pid>.<ns>, do_unload=True, "
          f"max_steps_override=None, kind='RUN', limit_s={LIMIT_S})", flush=True)
    print("[DRY-RUN] 순서: 100 걸음 교차 대조 (REF_S100) → 12 팔 (g16 먼저) → 엄격 판독 · 영수증 → 시드 판정 · 묶음",
          flush=True)
    print("[DRY-RUN] 사전 점검 (계산 0 · 팩 생성기만): python3 scripts/run_stepA2d_k02ul.py --check-only", flush=True)
    print(f"[DRY-RUN] 실행: python3 scripts/run_stepA2d_k02ul.py --out {out_txt} --workers {args.workers}"
          + (" --same-machine-as-a2c" if args.same_machine_as_a2c else ""), flush=True)
    return 0


def _cmd_check_only(args) -> int:
    _print_header("CHECK-ONLY")
    specs = build_real_specs()
    print("[CHECK-ONLY] 핀 원천 7 OK · 12 팔 사양 (MPM 0 걸음 · 팩 생성기만 · 쓰기 0)", flush=True)
    a2c_envs = set()
    rows = {}
    for spec in specs:
        old = old_record_for(spec)
        k_u_old = old["steps_done"] - (spec["n_unload_expected"] if old["do_unload"] else 0)
        rt = 2.0 * old["h_u"] * spec["grid"] / P_WAVE_CFL
        if old["env"] is not None:
            a2c_envs.add(json.dumps(old["env"], sort_keys=True))
        print(f"  {spec['arm_id']}: grid={spec['grid']} dt={spec['dt']!r} n_unload={spec['n_unload_expected']} "
              f"max_load={spec['natural_max_load_steps']} old={old['source']} old_load_steps={k_u_old} "
              f"P파왕복/행정={100 * rt / spec['n_unload_expected']:.2f}% spec_sha256={spec['spec_sha256'][:16]}…",
              flush=True)
        rows[spec["arm_id"]] = {"grid": spec["grid"], "dt": spec["dt"], "n_unload": spec["n_unload_expected"],
                                "old_source": old["source"], "old_load_steps": k_u_old,
                                "spec_sha256": spec["spec_sha256"]}
    for e in sorted(a2c_envs):
        print(f"[CHECK-ONLY] A-2C 팔 환경 (arm_meta): {e} — 같은 기계 · 같은 판이면 --same-machine-as-a2c", flush=True)
    print(json.dumps({**HEADER, "registration": REGISTRATION, "mpm_steps": 0, "n_arms": len(rows),
                      "env": env_snapshot(), "runner_sha256": RUNNER_SHA, "arms": rows},
                     indent=2, ensure_ascii=False), flush=True)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="수영 2D K02 탈압 12 팔 러너 (결정안 r1 · 개발 자료 · A/F 상대 비교 전용)")
    ap.add_argument("--out", type=Path, default=None, help="작업 폴더 (리포 밖 · 새 폴더 · 재개 = 같은 폴더)")
    grp = ap.add_mutually_exclusive_group()
    grp.add_argument("--dry-run", action="store_true", help="팔 목록 · 명령만 (계산 0 · 쓰기 0)")
    grp.add_argument("--check-only", action="store_true", help="사전 점검: 핀 · 12 팔 사양 · n_unload (MPM 0 걸음)")
    grp.add_argument("--judge-only", action="store_true", help="끝난 12 팔을 원자료부터 다시 판독 · 판정 (계산 0)")
    ap.add_argument("--workers", type=int, default=WORKERS_DEFAULT, help="동시 팔 수 (기본 12 · 0 = 한 프로세스 차례로)")
    ap.add_argument("--same-machine-as-a2c", action="store_true",
                    help="A-2C 팔과 같은 기계라고 운영자가 밝힘 — 판 (python · numpy · 스레드) 도 같을 때만 g16 s202 · "
                         "s303 가압 신원 차 ≠ 0 = TECH (§3) · 그 밖은 보고만")
    args = ap.parse_args(argv)
    try:
        if args.dry_run:
            return _cmd_dry_run(args)
        if args.check_only:
            return _cmd_check_only(args)
        out = _require_out(args.out, must_exist=args.judge_only)
        if args.judge_only:
            summ = judge_only(out)
        else:
            _print_header("RUN")
            summ = run_all(build_real_specs(), out, workers=args.workers,
                           same_machine_asserted=args.same_machine_as_a2c)
        print(f"[K02UL {summ['mode']}] 묶음 = {summ['bundle']['text']}", flush=True)
        for s in SEEDS:
            j = summ["seed_judgments"][str(s)]
            print(f"  s{s}: {j['status']} {j['verdict']} {j['reasons'] or ''}"
                  + (f" · 한쪽 경계 {j['one_sided']} [{j['one_sided_kind']}]" if j["one_sided"] else ""), flush=True)
        print("  팔 상태: " + " · ".join(f"{a}={st}" for a, st in summ["arm_states"].items()), flush=True)
        return 0
    except RunnerStop as exc:
        print(f"[STOP] {exc}", file=sys.stderr, flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
