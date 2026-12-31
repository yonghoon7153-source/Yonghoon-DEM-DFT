"""REIL C4-A — H Phase A 실자료 실행 진입점 (`plan-a` · `seal-sources-a` · `run-a`) · runner 어댑터 runner_a (사후 검사 P1–P6 · 지속 전역 중지) ·
비용 / unit 규칙 `StopRule_A` · STORE_A 한 번 게시 · 행 무결성 · 수 · 경고 집계 · 실행 유효성 / 인계 판정 — **구현 c** (요청서 v4 §7 c — b0 ② 골격의 몸통).

    <venv>/bin/python -I -B bms-balancing/scripts/reil_c4a_run.py plan-a --p0-result <P0_RESULT.json> --arrays <Phase A 배열>
                                                                    --arrays-manifest-sha256 <sha> --out <새 폴더>
    <venv>/bin/python -I -B bms-balancing/scripts/reil_c4a_run.py seal-sources-a --out <새 폴더>
    <venv>/bin/python -I -B bms-balancing/scripts/reil_c4a_run.py run-a --venv V --seal S --seal-manifest-sha256 H --arrays A --xlsx X --util U
                                                                    --sources <SOURCES_A.json> --sources-sha256 <목록 sha256>
                                                                    --execution-request <실행 요청서> --execution-request-sha256 <sha256>
                                                                    --approval-section §N --work W --evidence E --out E/run

근거: 구현 요청서 v4 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (§3 I1 · I2 · I4 · §4 · §5-1 · §8) · 환경 결속 정정 기록
`docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md`. 구현 · 무자료 시험 승인 = 원장 §135. 옵션 세대 v2 (첫 반경 0.1 · 원장 §182 · §239):
`docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md` — C6 봉인은 후보 `reil_c6_opts2_20261223` (MANIFEST `dc4a6d04…`) 이고, 행마다 실제 시작점의 예측과
첫 호출의 관측을 적어 대조한다. v1 (반경 1.0) 의 실행은 그때의 커밋에서만 재현한다 — 세대를 고르는 인자는 없다.
**이 요청서는 실행 승인이 아니다** — `run-a` 는 별도 실행 요청서 (`--execution-request`) 와 그것을 승인한 원장 § 의 `c4a-approval` 블록 · 요청서 안의
`c4a-binding` 블록을 시작 전에 대조하고, 하나라도 없거나 다르면 시작 전 거부한다 (§4-2 · fail-closed).

구현 c: b0 골격 (몸통마다 `<파일>:<qualname>` 문구의 미구현 예외 하나) 의 몸통을 채웠다. 이름 · 서명 · docstring 의 계약 (반환 키 · 사유 문구 · 기록
이름) 은 b0 그대로이고 대상 시험 `tests/test_reil_c4a.py` (C4A-T01–T15 · T17 · T18) 의 입력이다. 상수는 요청서 v4 가 정한 값과 c 에서 정한 값 (LIMITS_A
의 rss_gap 5.0 · disk_gap 15.0 = E 선례 `reil_c4e_run.py` 78–79 · 입력 기대값 = 커밋된 기록) 이다 (제안 값 — U2 미선택 · 실행 요청에서 확정 · 결속
블록과 대조). 기록 이름 (c 에서 고정 · `<out>/`): `STORE_A.json` · `SUPERVISOR_A.jsonl` (runner_a 호출이 있을 때) · `RECORD_FILES_A` (이 순서 ·
END_RECORD 가 단계 안의 마지막 쓰기).

바꾸지 않는 것: `reil_c4_hb.py` · `reil_c4_monitor.py` (과학적 실행 순서와 감시 동작을 그대로 쓴다) · E 계열 · util · C6 봉인 · 배열 · 기존 증거.
"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import math
import os
import re
import stat
import struct
import sys
import time
from collections import Counter
from pathlib import Path, PurePath, PurePosixPath

HERE = Path(__file__).resolve()
BMS = HERE.parents[1]
REPO = HERE.parents[2]
if str(BMS) not in sys.path:      # `-I` 실행은 스크립트 폴더를 sys.path 에 넣지 않는다 — 시험과 같은 `scripts.` 모듈 객체를 쓴다
    sys.path.insert(0, str(BMS))
from scripts import reil_c4_h as h  # noqa: E402
from scripts import reil_c4_hb as hb  # noqa: E402 — stage_a · plan_counts · phase_a_complete · new_store
from scripts import reil_c4_monitor as mon  # noqa: E402 — supervise · disk_sample · final_record · output_bytes · owned

HStop = h.HStop

# ---------------------------------------------------------------- 상수 (요청서 v4 가 정한 값 — 제안 · U2 미선택 · 실행 요청의 결속 블록과 대조)
N_WORKERS = 4                     # §3 I1 StopRule_A(… n_workers=4 …)
TICK_S = 1.0                      # 감시 tick (E 와 같음 · 결속 블록 tick_s)
DISK_EVERY_S = 5.0                # 감시 기본 disk_every (monitor 238 · 결속 블록 disk_every_s)
UNIT_LIMIT_S = 900                # §3 I4 · §8 — unit 의 첫 시작 → 마지막 완료
MIN_REMAINING_S = 60.0            # §3 I1 — 잔여 ≤ 60 s 면 wave 를 시작하지 않는다
COST_MIN_SAMPLES = 8              # §3 I4 — 적격 8 (wave 안 누적 · tick 마다 다시)
PREP_S = 900.0                    # §8 — D_prep = t_a0 + 900
MEASURE_A = 25_800.0              # §8 — D_meas = t_run0 + MEASURE_A
CLEAN_S = 600.0                   # §8 — D_clean = D_meas + 600
RECORD_S = 900.0                  # §8 — D_rec = D_clean + 900
CHILD_WAIT_S = 28_500.0           # §8 — launcher_a 의 자식 대기 기한 (산술 · 미채택 · U2 와 함께)
#: 결속 블록 `times_s` (§4-2 3 · §8 의 몫 · unit 900 · 잔여 60 · 자식 기한) — launcher_a 의 같은 이름 상수와 같아야 한다
TIMES_S = {"prep": PREP_S, "measure": MEASURE_A, "clean": CLEAN_S, "record": RECORD_S, "unit": float(UNIT_LIMIT_S),
           "remaining_min": MIN_REMAINING_S, "child_wait": CHILD_WAIT_S}
#: LIMITS_A (§3 I4 자원 · §8 grace) — 표본 RSS 합 ≤ 4 GiB · 새 산출 ≤ 1 GiB (표본 중지 임계값 — 쓰기 상한 아님) · 디스크 여유 ≥ 5 GiB ·
#: grace 20 s (제안). 감시가 요구하는 나머지 키 (rss_gap · disk_gap) 는 요청서 v4 에 없어 c 에서 E 선례 (`reil_c4e_run.py` 78–79 · 5 · 15 s) 로 정했다 —
#: 실행 요청의 결속 블록으로 묶는다. wave 마다 runner_a 가 `measure` (= D_meas − now) 를 더한다. launcher_a 의 같은 이름 상수와 같아야 한다.
LIMITS_A = {"grace": 20.0, "rss": 4 * 2 ** 30, "rss_gap": 5.0, "disk_new": 2 ** 30, "disk_free": 5 * 2 ** 30, "disk_gap": 15.0}

#: §4-1 SOURCES_A — run-a 가 import 하는 소스 (bms-balancing 기준 · c 에서 import 그래프로 확인: run-a → h · hb · monitor → e3a · c5 → 경로 적재
#: reil_p0 · reil_c6_profile (launcher_a 의 목록 밖 실행 파일). `reil_c4e_run.py` 는 import 하지 않는다)
SOURCES_A_RELPATHS = ("scripts/reil_c4a_run.py", "scripts/reil_c4_h.py", "scripts/reil_c4_hb.py", "scripts/reil_c4_monitor.py",
                      "scripts/reil_c5_pilot.py", "scripts/reil_p0.py", "scripts/reil_c4_e3a.py")
SOURCES_A_SCHEMA = "reil-c4a-sources-v1"
SOURCES_A_NAME, FRAME_NAME = "SOURCES_A.json", "SOURCES_A_FRAME.json"   # seal-sources-a 의 두 목록 (FRAME 의 경로 · 형식은 launcher_a 상수)

#: §4-3 입력 (환경 결속 정정 1 — C6 봉인 새 세대) — 기대값은 커밋된 기록에서 읽어 고정했다 (c)
P0_RESULT = BMS / "evidence" / "reil_p0_20261006" / "P0_RESULT.json"
P0_RESULT_SHA256 = "3875e65092b38c9b08c907926bd8d1f4ee25674c97c28b5ada935e9027d12a90"      # reil_c4e_run.py 63–64 의 고정 sha
SEAL = BMS / "reil_c6_opts2_20261223"                                                         # 옵션 v2 의 후보 봉인 (요청서 v6 §4-2 · 사전 등록한 바이트)
SEAL_MANIFEST_SHA256 = "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473"
ARRAYS = BMS / "reil_c4_arrays_20261013"
ARRAYS_MANIFEST_SHA256 = "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"
E3A_RUN = BMS / "evidence" / "reil_c4e1_20261106" / "run"                                     # E3a 완료 근거 (§122 의 수용 범위)
#: c — util 크기 (v4 318 · E 선례 UTIL_BYTES) · E3a 완료 근거의 정확한 파일 집합과 sha (커밋된 `evidence/reil_c4e1_20261106/05_run.stdout.log` 의
#: final_record files) · 입력 이름 규칙 (결속 블록 `inputs` 의 이름 — launcher_a `measure_inputs` 와 같아야 한다)
UTIL_BYTES = 33_754
E3A_RUN_FILES = {"AGGREGATE.json": "f18f4bd3a571c82dc874f7f2457721b27e55666ebc01bcdffbdacef24da88142",
                 "END_RECORD.json": "2cc15f15a85633b63c34ab8765fc04328e9a830b9014e80eb0c499dd53ed9c42",
                 "HEADER.json": "da282ecc6c5f015094024b8faafd7613cf5b8ea97f97e91c812db758575306ec",
                 "IDENTITY.json": "ebc34350575a35f31032a7d3651d487a0ed6f108e8be17847cfd34487b7a205e",
                 "OPERATION.json": "8f5194a72b6204ce1b5f4b1ad421800bf8b9646d945dc418ddd1452736c8116c",
                 "RESOURCES.json": "f6c4e10cb67cb202f9c459530a834646f444d95389f79b56abf8d0a4ee37db37",
                 "ROWS.json": "2a8e53c981993841ae19aeb8feab4938c52aa53600b891a40b1f61c8a6452aa6",
                 "RULE.json": "ae802272ee99d6fac7ee2fa63b27c0376c9851b076e226bed99e394114aef02c"}
INPUT_NAMES = ("LFP_Data.xlsx", "util_LFP.py", "P0_RESULT.json", "C6_MANIFEST.json", "ARRAYS_MANIFEST.json")   # + E3A_<파일 이름>
E3A_PREFIX = "E3A_"

#: §4-2 — 실행 승인 기록 (원장 §N 의 `c4a-approval` 블록) · 실행 요청서의 결속 블록 (`c4a-binding`)
LEDGER = BMS / "docs" / "REIL_PREREQUISITES_STATUS_20261004.md"
IMPL_REQUEST = "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md"         # implementation_basis — 실행 승인으로 받지 않는다
IMPL_REQUEST_OPTS = "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md"      # 옵션 v2 의 구현 기준 — 이것도 실행 승인으로 받지 않는다
APPROVAL_KIND = "C4A_EXECUTION"
APPROVAL_DECISION = "APPROVED"
APPROVAL_SCOPE = "C4-A phase_a 실자료 실행 1 회"                    # run-a 의 고정 문자열 = 승인 블록 scope = 결속 블록 approval_scope
APPROVAL_KEYS = ("kind", "decision", "scope", "execution_request", "user_text")
BINDING_KEYS = ("approval_scope", "sources_a", "sources_a_frame", "inputs", "limits_a", "times_s", "n_workers", "tick_s", "disk_every_s",
                "paths")

#: §3 I2 — STORE_A 의 store 키 (+ 게시할 때 더하는 행 무결성 결과 `row_integrity` · 시작할 때의 옵션 확인 `options`)
STORE_A_KEYS = ("planned_units", "phase_a", "not_run", "summaries", "rho_denominators", "events", "next_task_id", "seq")
STORE_A_NAME, STORE_A_SCHEMA = "STORE_A.json", "reil-c4a-store-a-v2"
#: §3 I1 — supervise 반환 열한 키 (states 는 STORE_A 에)
SUPERVISOR_KEYS = ("samples", "structural", "owned_alive_after", "drain_ok", "exitcodes", "workers", "worker_end", "worker_deadline", "t_stop",
                   "deadline_rel", "global_stop")
SUPERVISOR_NAME = "SUPERVISOR_A.jsonl"
#: §3 I1 기록 (c 에서 고정) — final_record 의 쓰기 순서 · END_RECORD 가 단계 안의 마지막 쓰기 (STORE_A 는 그 앞에 따로 게시)
RECORD_FILES_A = ("HEADER.json", "IDENTITY.json", "ROWS_A.json", "COUNTS.json", "ROW_INTEGRITY_A.json", "WARNINGS.json", "RULE_A.json",
                  "RESOURCES.json", "OPERATION.json", "END_RECORD.json")
PLAN_A_NAME, PLAN_A_SCHEMA = "PLAN_A.json", "reil-c4a-plan-a-v1"
END_SCHEMA = "reil-c4a-end-record-v2"
#: §3 I1 · I4 — 사유 문구의 머리
REMAINING_REASON = "단계 경계 — 남은 측정 시간"
PERSISTENT_PREFIX = "지속 전역 중지 — "
POST_PREFIX = "runner_a 사후 검사 — "
COST_FORMAT_PREFIX = "비용 표본 형식 오류 — task "
COST_REASON_PREFIX = "비용 중단 — "
#: §3 I1 P5 — unit 시간 판정
UNIT_VERDICTS = ("WITHIN_900", "EXCEEDED_900", "UNDETERMINED", "INCOMPLETE")
#: §3 I3 — run-a 의 집계 WARNINGS.json
WARN_AGG_MAX_KEYS = 50
WARN_DISTINCT_LABEL = "잘린 키 (≤ 240 B) 기준 고유 수"
WARN_REEVAL_NOTE = "미집계 (stderr)"


class C4AStop(Exception):
    """C4-A 시작 전 거부 · 설정 오류 (fail-closed) — 승인 기록 · 결속 블록 · 소스 목록 · 입력 · 배열 · 게이트 키 · 기존 출력 폴더."""


# ---------------------------------------------------------------- 작은 도우미 (c)
_TERMINATIONS = ("converged", "budget", "solver_error")
_START_KINDS = ("start_mismatch", "start_unobserved", "options_mismatch")      # 행 무결성이 더 보는 셋 (옵션 v2 요청서 v6 §4-5)
_COST_FORMAT_HEAD = "비용 표본 형식 오류 — "            # cost_sample_judgment 의 reason 머리 (규칙 사유에서는 task 번호 뒤로 옮긴다)
_RULE_ERROR_PREFIX = "StopRule_A 내부 예외 — "          # 규칙 안 예외 (꼴 밖 snapshot · 계산 예외) 의 사유 머리 — 던지지 않고 멈춘다
_DISK_SAMPLE_HEAD = "디스크 표본:"                      # 감시의 wave 안 디스크 표본 초과 사유 머리 (reil_c4_monitor.py 329) — 용량 확인 ①
_CHECK_ORDER = {"P1": 1, "P2": 2, "P3": 3, "P4": 4, "P5": 5, "P6": 6}
_CHECK_NAMES = {"P1": "정리", "P2": "필수 증거", "P3": "반환 행 신원", "P4": "최종 반환 재검증", "P5": "unit 900 s", "P6": "용량"}
_SECTION = re.compile(r"^§[0-9]{2,3}$")
_TICK_FIELDS = ("now_rel", "n_done", "n_eligible", "n_excluded_solver_error", "n_format_error", "c_upper_median", "n_remaining",
                "projected", "reason_kind")
_RULE_TEXT = {"samples": "N5 판정 함수 하나 (h.cost_sample_judgment) — format_error 하나라도 있으면 사유 (첫 task 는 id 순) · solver_error 는 표본 밖",
              "cost": "적격 ≥ COST_MIN_SAMPLES 일 때만 · c = 적격 c 의 위쪽 중앙 (오름차순 0-기반 ⌊n/2⌋) · "
                      "now_rel + (n_remaining × maxfev × c) / n_workers > deadline_rel (엄격한 >) 이면 사유",
              "unit": "첫 시작 = snapshot started 최소 · 모든 task done 이 처음 관측된 tick 의 now_rel ≤ 첫 시작 + unit_limit_s 일 때만 닫힘 · "
                      "닫히지 않았고 now_rel − 첫 시작 > unit_limit_s 이면 사유 (진행 중 · 완료 하한 · 미확인)",
              "priority": "같은 tick 의 사유가 여럿이면 형식 오류 → 비용 → unit 순의 처음 것",
              "errors": "규칙 안 예외 (꼴 밖 snapshot · 유한 아닌 now_rel · 계산 예외) 는 던지지 않고 'StopRule_A 내부 예외 — …' 사유로 멈춘다"}
_STDERR_NOTE = "run-a 끝 기록 시점 (최종 아님) — 최종 크기는 launcher_a meta (확인 ④)"
_ROW_KEYS_P0 = ("n_points", "V_first", "V_last", "Q_first", "Q_exp_max")
_REF_KEYS_P0 = ("sheet", "step_idx", "cell_idx", "n_points", "V_first", "V_last", "Q_first", "Q_last")
#: 부분 기록의 신원 아홉 (옵션 v2 요청서 v6 §4-5 의 `partial_identity`) · 감시가 적는 평가 수의 하한
_PARTIAL_IDENTITY = ("task_id", "run_id", "unit", "objective", "region", "row", "seed", "x0", "worker")
_EVAL_BOUND = re.compile(r"≥ ([0-9]+) · 미확인")


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _finite(v) -> bool:
    """bool 아닌 int · float 이고 유한 — float 로 못 바꾸는 큰 int · 이상한 형 (OverflowError · TypeError 등) 은 예외 없이 False."""
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return False
    try:
        return math.isfinite(v)
    except Exception:  # noqa: BLE001 — 판정은 예외를 던지지 않는다 (StopRule_A · P4 경로)
        return False


def _is_sha256(v) -> bool:
    return isinstance(v, str) and len(v) == 64 and all(c in "0123456789abcdef" for c in v)


def _hashable(v) -> bool:
    try:
        hash(v)
    except TypeError:
        return False
    return True


def _tid_key(t):
    """task 번호 정렬 — 정수는 수 순서 · 그 밖은 뒤에 문자열 순서 (E `_tid_key` 와 같음)."""
    return (0, t, "") if _is_int(t) else (1, 0, str(t))


def _n3(v) -> str:
    try:
        return f"{v:.3f}" if _finite(v) else repr(v)
    except Exception:  # noqa: BLE001 — 사유 문자열은 예외를 던지지 않는다 (아주 큰 int 의 repr 등)
        return f"<{type(v).__name__}>"


def _utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def _stop(message, record=None):
    err = C4AStop(message)
    err.record = record
    return err


def _key(k) -> str:
    """JSON 객체 키 — json.dumps 의 바꿈과 같게 (None · bool · 수는 JSON 표기 · 그 밖은 str)."""
    if isinstance(k, str):
        return k
    if k is None or isinstance(k, (bool, int, float)):
        return json.dumps(k)
    return str(k)


def _plain(o):
    """JSON 사본의 꼴 — 키는 str (sort_keys 가 섞인 키 형에서 멈추지 않게) · tuple → list · numpy 값 → Python 값 · 경로 → str ·
    NaN · inf 는 float 그대로 (json 의 NaN 표기 — 다시 읽으면 float)."""
    if isinstance(o, dict):
        return {_key(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if o is None or isinstance(o, (str, bool, int, float)):
        return o
    if isinstance(o, PurePath):
        return str(o)
    if hasattr(o, "tolist"):
        return _plain(o.tolist())
    if hasattr(o, "item"):
        return _plain(o.item())
    return repr(o)


def _dumpb(obj) -> bytes:
    """기록 파일 바이트 — `mon._dump` 와 같은 꼴 (ensure_ascii False · sort_keys · indent 1 · 끝 줄바꿈)."""
    return (json.dumps(_plain(obj), ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


def _canon(o) -> str:
    """결속 값 대조의 정본 — 형까지 같아야 같다 (4 ≠ 4.0 · True ≠ 1)."""
    return json.dumps(_plain(o), ensure_ascii=False, sort_keys=True)


def _read_bytes(p, what=None) -> bytes:
    try:
        return Path(p).read_bytes()
    except (OSError, ValueError, TypeError) as e:                 # ValueError — 경로의 NUL 등 (읽기 실패는 모두 거부)
        raise C4AStop(f"{what or p} 를 읽지 못한다: {type(e).__name__}: {e}") from None


def _json_obj(b: bytes, what: str) -> dict:
    try:
        doc = json.loads(b)
    except (ValueError, RecursionError) as e:                     # RecursionError — 아주 깊은 중첩
        raise C4AStop(f"{what} 가 JSON 이 아니다: {type(e).__name__}: {e}") from None
    if not isinstance(doc, dict):
        raise C4AStop(f"{what} 가 JSON 객체가 아니다 ({type(doc).__name__})")
    return doc


def _unique_pairs(pairs) -> dict:
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"중복 키 {k!r}")
        d[k] = v
    return d


def _same(a, b) -> bool:
    """정확 일치 — float 는 비트까지 · 그 밖은 형과 값 (E `_same` 와 같음)."""
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, float) and isinstance(b, float) and struct.pack("<d", a) == struct.pack("<d", b)
    return type(a) is type(b) and a == b


def _npy_names() -> list:
    """Phase A 배열 npy 넷 — `h.load_phase_a_arrays` 와 같은 이름 규칙."""
    return sorted({f"sobol_{h.REGION_ARRAY[r]}_seed{s}.npy" for r in h.REGIONS for s in h.PHASE_A_SEEDS})


def _names(d) -> set:
    try:
        return {p.name for p in Path(d).iterdir()}
    except OSError:
        return set()


def _worst(states) -> str:
    if "RECORD_INCOMPLETE" in states:
        return "RECORD_INCOMPLETE"
    if "OUTPUT_LIMIT_EXCEEDED" in states:
        return "OUTPUT_LIMIT_EXCEEDED"
    return "COMPLETE"


def _stderr_bytes() -> dict:
    """확인 ③ 시점의 stderr (fd 2) 크기 — 일반 파일일 때만 바이트 (launcher_a 가 증거 폴더 파일로 받는다)."""
    try:
        st = os.fstat(2)
    except OSError as e:
        return {"bytes": None, "regular_file": None, "error": f"{type(e).__name__}: {e}", "note": _STDERR_NOTE}
    reg = stat.S_ISREG(st.st_mode)
    return {"bytes": st.st_size if reg else None, "regular_file": reg, "note": _STDERR_NOTE}


def _judgment(row) -> dict:
    """N5 판정 함수 하나 (`h.cost_sample_judgment` — 부를 때 모듈 속성으로) · 예외 · 꼴 밖 반환은 형식 오류로 (규칙은 예외를 던지지 않는다)."""
    try:
        j = h.cost_sample_judgment(row)
    except Exception as e:  # noqa: BLE001 — 판정 함수의 예외도 문자열 사유로 (apply_rule 의 구조 오류와 섞지 않는다)
        return {"class": "format_error", "c": None, "reason": f"판정 함수 예외 {type(e).__name__}: {e}"[:300], "format_ok": False}
    if not isinstance(j, dict) or j.get("class") not in ("eligible", "format_error", "excluded_solver_error"):
        return {"class": "format_error", "c": None, "reason": f"판정 함수 반환 꼴 밖 {j!r}"[:300], "format_ok": False}
    if j.get("class") == "eligible" and not _finite(j.get("c")):
        return {"class": "format_error", "c": None, "reason": f"적격인데 c 가 유한한 수가 아니다 ({j.get('c')!r})", "format_ok": False}
    return j


def _same_raw(a, b) -> bool:
    try:
        return len(a) == len(b) and all(type(x) is type(y) and bool(x == y or (x != x and y != y)) for x, y in zip(a, b))
    except Exception:  # noqa: BLE001
        return False


def _all_of(v, kind, n=None) -> bool:
    """그 형만 든 목록 (bool 은 int 가 아니다) — n 이 오면 길이까지."""
    return isinstance(v, list) and all(type(x) is kind for x in v) and (n is None or len(v) == n)


def _wall_ok(d) -> bool:
    w = d.get("wall") if isinstance(d, dict) else None
    return _finite(w) and w >= 0


# ---------------------------------------------------------------- plan-a (자료 없이 수 · 계획만 — §3 I1 · T01 · T02)
def plan_a(out, *, p0_result, arrays_dir, arrays_manifest_sha256, n_workers=N_WORKERS) -> dict:
    """`plan-a` — 실제 P0 기록 · 봉인 Phase A 배열 (읽기만) → 새 폴더 `out` 에 `PLAN_A.json` 하나. util import · 자료 · optimizer · 네트워크 0.
    `out` 이 이미 있으면 · 배열 로컬 MANIFEST 바이트 sha ≠ `arrays_manifest_sha256` 이면 · npy 가 MANIFEST 와 다르면 C4AStop (아무것도 쓰지 않음).

    PLAN_A.json · 반환 공통 키: `registered_runs` (77 unit × 128 = 9,856) · `endpoint_gated_units` (끝점 게이트로 미실행인 J_Vs unit 이름 목록 —
    `gates_a` 의 accepted 가 아닌 행) · `planned_runs` (= 등록 − 게이트 unit × 128 · J_D 마스크 · ρ 선행은 자료 / 실행 뒤에야 정해지므로 빼지 않는다) ·
    `util_imported` False. PLAN_A.json 에는 그 밖에 `gates` (행 → `h.endpoint_gate` 기록) · `arrays_manifest_sha256` · `p0_result_sha256` · 9,856 ·
    7,040 이 "반환해야 정상" 인 수가 아니라는 문구. 반환에는 그 밖에 `ok` True · `out` · `plan_a_sha256` (쓴 바이트의 sha)."""
    out, arrays_dir = Path(out), Path(arrays_dir)
    if out.exists() or out.is_symlink():
        raise C4AStop(f"{out} 가 이미 있다 — 덮어쓰지 않는다")
    pb = _read_bytes(p0_result, "P0 기록")
    if _sha(pb) != P0_RESULT_SHA256:                       # 실제 P0 기록만 (reil_c4e_run.py 63–64 의 고정 sha)
        raise C4AStop(f"P0 기록 sha256 {_sha(pb)} ≠ 고정 {P0_RESULT_SHA256}")
    p0_doc = _json_obj(pb, "P0 기록")
    mb = _read_bytes(arrays_dir / "MANIFEST.json", "배열 로컬 MANIFEST")
    if _sha(mb) != arrays_manifest_sha256:
        raise C4AStop(f"배열 로컬 MANIFEST sha256 {_sha(mb)} ≠ 명시 {arrays_manifest_sha256}")
    try:
        arr = h.load_phase_a_arrays(arrays_dir)             # npy ↔ 로컬 MANIFEST 바이트 대조 · 모양 (기존 적재)
    except (HStop, h.e3a.E3aStop) as e:
        raise C4AStop(f"Phase A 배열 적재 거부: {e}") from None
    gates = gates_a(p0_doc)
    check_gates_a(gates)
    us = h.units()
    n = 2 * h.PHASE_A_N
    gated = [u["unit"] for u in us if u["objective"] == "J_Vs" and not gates[u["row"]]["accepted"]]
    registered = n * len(us)
    planned = registered - n * len(gated)
    wave1 = [u for u in us if u["objective"] != "rho"]
    rho = [u for u in us if u["objective"] == "rho"]
    t1 = h.phase_a_tasks(wave1, arr, n_workers)
    t2 = h.phase_a_tasks(rho, arr, n_workers, start_id=len(t1))
    if len(t1) + len(t2) != registered:
        raise C4AStop(f"계획 task 수 {len(t1) + len(t2)} ≠ 등록 {registered}")
    per_unit = []
    for u in us:
        ts = [t for t in (t1 if u["objective"] != "rho" else t2) if t["unit"] == u["unit"]]
        per_unit.append({"unit": u["unit"], "wave": 1 if u["objective"] != "rho" else 2, "task_ids": [ts[0]["task_id"], ts[-1]["task_id"]],
                         "endpoint_gated": u["unit"] in gated})
    doc = {"schema": PLAN_A_SCHEMA,
           "scope": "plan-a — 자료 없이 수 · 계획만 (요청서 v4 §3 I1) · 실제 P0 기록과 봉인 Phase A 배열을 읽기만 · util import · 자료 · optimizer · 네트워크 0",
           "registered_runs": registered, "endpoint_gated_units": gated, "planned_runs": planned, "util_imported": False,
           "execution": {"optimizer_calls": 0, "objective_calls": 0, "util_imported": False, "data_opened": False},
           "gates": {str(r): g for r, g in gates.items()}, "arrays_manifest_sha256": _sha(mb), "p0_result_sha256": _sha(pb),
           "n_workers": n_workers, "units": per_unit,
           "note": "9,856 (등록) · 7,040 (끝점 게이트만 뺀 계획) 은 '반환해야 정상' 인 수가 아니다 — J_D 빈 마스크 · ρ 선행 · UNFIT · 중지는 "
                   "run-a 의 기록 (COUNTS · ROW_INTEGRITY_A) 에서 따로 센다 (요청서 v4 §5-1)"}
    data = _dumpb(doc)
    out.mkdir(parents=True)
    with open(out / PLAN_A_NAME, "xb") as f:
        f.write(data)
    if (out / PLAN_A_NAME).read_bytes() != data:
        raise C4AStop(f"{PLAN_A_NAME} 를 다시 읽은 바이트가 쓴 것과 다르다")
    return {"ok": True, "out": str(out), "plan_a_sha256": _sha(data), "registered_runs": registered, "endpoint_gated_units": list(gated),
            "planned_runs": planned, "util_imported": False}


def gates_a(p0_doc) -> dict:
    """P0 기록 (JSON 객체) 의 분석 추출 행 #0–#10 → {int 행: `h.endpoint_gate(V_first, V_last)` 의 반환 그대로}. 키는 bool 아닌 int (str 키 금지 —
    `hb._not_run_a` · `h._check_task` 가 `ctx["gates"]` 를 int 행으로 찾는다). 행이 빠지거나 OK 가 아니면 C4AStop."""
    if not isinstance(p0_doc, dict) or not isinstance(p0_doc.get("extraction"), list):
        raise C4AStop("P0 기록에 extraction 목록이 없다")
    ext = {}
    for e in p0_doc["extraction"]:
        if not isinstance(e, dict) or e.get("kind") != "analysis":
            continue
        r = e.get("row")
        if not _is_int(r):
            raise C4AStop(f"P0 분석 추출의 행 번호 {r!r} 가 bool 아닌 int 가 아니다")
        if r in ext:
            raise C4AStop(f"P0 분석 추출 행 #{r} 이 둘 이상이다")
        ext[r] = e
    if sorted(ext) != list(h.ROWS) or any(ext[r].get("status") != "OK" for r in h.ROWS):
        raise C4AStop(f"P0 분석 추출 기록이 #0–#10 전부 OK 가 아니다 (행 {sorted(ext)})")
    try:
        return {r: h.endpoint_gate(ext[r]["V_first"], ext[r]["V_last"]) for r in h.ROWS}
    except (KeyError, TypeError, ValueError, OverflowError) as e:
        raise C4AStop(f"P0 분석 추출의 V_first · V_last 로 끝점 게이트를 만들지 못한다: {type(e).__name__}: {e}") from None


def check_gates_a(gates) -> None:
    """`ctx["gates"]` 의 키 대조 — 키 집합이 정확히 int 0–10 (bool · str · 그 밖 형 거부 · 누락 거부) 이 아니면 C4AStop. str 키를 그대로 `stage_a` 에
    주면 모든 J_Vs 가 조용히 미실행이 된다 (그래서 거부한다)."""
    if not isinstance(gates, dict):
        raise C4AStop(f"게이트가 dict 가 아니다 ({type(gates).__name__})")
    bad = [k for k in gates if not _is_int(k)]
    if bad:
        raise C4AStop(f"게이트 키가 bool 아닌 int 가 아니다: {bad!r} — stage_a 는 int 행으로 찾는다 (str 키면 J_Vs 가 조용히 미실행)")
    if sorted(gates) != list(h.ROWS):
        raise C4AStop(f"게이트 키 집합 {sorted(gates)} ≠ 행 0–10")
    odd = [k for k, v in gates.items() if not (isinstance(v, dict) and isinstance(v.get("accepted"), bool))]
    if odd:
        raise C4AStop(f"게이트 값에 bool accepted 가 없다: 행 {odd}")


# ---------------------------------------------------------------- 소스 · 입력 · 승인 결속 (§4 · T03 · T04 · T05 · T14)
def load_sources_a(path, sha256, *, relpaths=SOURCES_A_RELPATHS, base=BMS) -> dict:
    """SOURCES_A 대조 (§4-1 · E `load_sources` 504–532 와 같은 순서) — ① 목록 바이트 sha256 = 인자 (소문자 16 진 64) ② JSON · `schema` =
    `SOURCES_A_SCHEMA` · `files` ③ 경로 집합 = 정확히 `relpaths` (누락 · 목록 밖 모두 거부) ④ 항목마다 sha256 · bytes 형식 ⑤ `base/<경로>` 의 실제
    바이트 (일반 파일) 의 sha256 · 크기 = 항목. 하나라도 어긋나면 C4AStop. 반환 {경로: {"sha256", "bytes"}} (목록의 항목).
    소스와 목록을 함께 바꾸면 ②–⑤ 는 통과하지만 ① 에서 거부된다 (T05)."""
    relpaths = tuple(relpaths)
    if not _is_sha256(sha256):
        raise C4AStop(f"소스 목록 sha256 인자가 소문자 16 진 64 자가 아니다: {sha256!r}")
    b = _read_bytes(path, "소스 목록")
    if _sha(b) != sha256:                                   # ① 목록 바이트 sha 를 먼저
        raise C4AStop(f"소스 목록 sha256 {_sha(b)} ≠ 인자 {sha256}")
    try:
        doc = json.loads(b)
    except (ValueError, RecursionError) as e:
        raise C4AStop(f"소스 목록이 JSON 이 아니다: {type(e).__name__}: {e}") from None
    files = doc.get("files") if isinstance(doc, dict) else None
    if not isinstance(files, dict) or doc.get("schema") != SOURCES_A_SCHEMA:
        raise C4AStop(f"소스 목록 형식이 다르다 (schema {SOURCES_A_SCHEMA} · files)")
    missing = [p for p in relpaths if p not in files]
    extra = sorted(set(files) - set(relpaths))
    if missing or extra:
        raise C4AStop(f"소스 목록 경로 집합이 다르다 — 누락 {missing} · 목록 밖 {extra}")
    out = {}
    for p in relpaths:
        e = files[p]
        sha, n = (e.get("sha256"), e.get("bytes")) if isinstance(e, dict) else (None, None)
        if not _is_sha256(sha) or not _is_int(n) or n < 0:
            raise C4AStop(f"소스 목록 항목 {p} 이 sha256 (소문자 16 진 64) · bytes (정수 ≥ 0) 가 아니다: {e!r}")
        out[p] = {"sha256": sha, "bytes": n}
    try:
        base_r = Path(base).resolve()
    except (OSError, RuntimeError, ValueError) as e:              # 경로 풀기 실패도 거부 (RuntimeError — 3.11 의 symlink 고리)
        raise C4AStop(f"소스 기준 폴더 {base} 를 풀지 못한다: {type(e).__name__}: {e}") from None
    bad = []
    for p in relpaths:
        f = Path(base) / p
        try:
            where_ok = f.is_file() and f.resolve() == base_r / p
        except (OSError, RuntimeError, ValueError):
            where_ok = False
        if not where_ok:
            bad.append(f"{p}: 일반 파일이 아니다 (또는 경로가 다른 곳으로 풀린다)")
            continue
        try:
            fb = f.read_bytes()
        except OSError as e:
            bad.append(f"{p}: 읽지 못한다 {type(e).__name__}")
            continue
        if _sha(fb) != out[p]["sha256"] or len(fb) != out[p]["bytes"]:
            bad.append(f"{p}: 실제 {_sha(fb)} · {len(fb)} B ≠ 목록 {out[p]['sha256']} · {out[p]['bytes']} B")
    if bad:
        raise C4AStop("소스 바이트가 목록과 다르다 — " + "; ".join(bad))
    return out


def seal_sources_a(out) -> dict:
    """`seal-sources-a` (구현 결과 봉인 — 단계 d) — 새 폴더에 `SOURCES_A.json` (run-a 가 import 하는 소스) 과 `SOURCES_A_FRAME.json` (launcher_a ·
    외곽 · 판정기 · 끝 기록 작성기 v3 · wrapper) 을 쓴다. 신뢰는 이 파일이 아니라 결과 검토를 거쳐 실행 요청서의 결속 블록에 적히는 목록 sha 에서 온다."""
    out = Path(out)
    if out.exists() or out.is_symlink():
        raise C4AStop(f"{out} 가 이미 있다 — 덮어쓰지 않는다")
    from scripts import reil_c4a_launch as L      # FRAME 의 경로 · 형식의 정본 (stdlib 만 · 이 명령에서만 — run-a 경로는 import 하지 않는다)
    if (tuple(L.SOURCES_A_RELPATHS), L.SOURCES_A_SCHEMA) != (SOURCES_A_RELPATHS, SOURCES_A_SCHEMA):
        raise C4AStop("launcher_a 의 SOURCES_A 상수가 run-a 와 다르다 — 봉인하지 않는다")
    trust = ("이 파일 자체는 신뢰의 근거가 아니다 — 목록 바이트의 sha256 을 결과 검토를 거쳐 실행 요청서의 c4a-binding 블록에 적고, run-a · "
             "launcher_a 는 그 값을 명시 인자로만 받는다 (요청서 v4 §4-1 · §4-2)")
    lists = ((SOURCES_A_NAME, SOURCES_A_SCHEMA, SOURCES_A_RELPATHS, "run-a 가 import 하는 소스 (요청서 v4 §4-1)"),
             (FRAME_NAME, L.FRAME_SCHEMA, tuple(L.FRAME_RELPATHS), "launcher_a · 외곽 · 판정기 · 끝 기록 작성기 v3 · wrapper (요청서 v4 §4-1)"))
    base_r = BMS.resolve()
    docs, summary = {}, {}
    for name, schema, rels, scope in lists:
        files = {}
        for rel in rels:
            p = BMS / rel
            if not p.is_file() or p.resolve() != base_r / rel:
                raise C4AStop(f"{rel}: 일반 파일이 아니다 (또는 경로가 다른 곳으로 풀린다)")
            b = _read_bytes(p)
            files[rel] = {"sha256": _sha(b), "bytes": len(b)}
        data = _dumpb({"schema": schema, "base": "bms-balancing/", "files": files, "scope": scope, "trust": trust})
        docs[name] = data
        summary[name] = {"sha256": _sha(data), "bytes": len(data), "files": files}
    out.mkdir(parents=True)
    for name, data in docs.items():
        with open(out / name, "xb") as f:
            f.write(data)
        if (out / name).read_bytes() != data:
            raise C4AStop(f"{name} 를 다시 읽은 바이트가 쓴 것과 다르다")
    return {"ok": True, "out": str(out), "sources_a_sha256": summary[SOURCES_A_NAME]["sha256"],
            "frame_sha256": summary[FRAME_NAME]["sha256"], "lists": summary}


def check_arrays_a(arrays_dir, *, arrays_manifest_sha256, seal, seal_manifest_sha256) -> dict:
    """Phase A 배열 결속 (§4-3 · T04) — ① C6 봉인 `seal/MANIFEST.json` 바이트 sha = `seal_manifest_sha256` ② npy 넷의 바이트를 그 C6 MANIFEST 의
    항목에 **직접** 대조 ③ 배열 로컬 `MANIFEST.json` 바이트 sha = `arrays_manifest_sha256` (명시값) ④ 로컬 MANIFEST 의 이름 집합 = 정확히 npy 넷 +
    `ARRAYS.json` · 항목 = 실제 바이트. 하나라도 어긋나면 C4AStop — npy 와 로컬 MANIFEST 를 함께 바꿔도 ② (와 ③) 에서 잡힌다.
    (ARRAYS.json 의 `c6_manifest_sha256` 은 배열을 봉인한 때의 C6 세대 값일 수 있다 — 기록만 하고 ② 를 대신하지 않는다.)
    반환 {"arrays_dir", "manifest_sha256", "c6_manifest_sha256", "c6_direct_match": {npy: True}}."""
    d, seal = Path(arrays_dir), Path(seal)
    c6_b = _read_bytes(seal / "MANIFEST.json", "C6 봉인 MANIFEST")
    if _sha(c6_b) != seal_manifest_sha256:                                  # ①
        raise C4AStop(f"C6 봉인 MANIFEST sha256 {_sha(c6_b)} ≠ 명시 {seal_manifest_sha256}")
    c6 = _json_obj(c6_b, "C6 봉인 MANIFEST")
    names = _npy_names()
    direct = {}
    for n in names:                                                         # ② C6 MANIFEST 항목에 직접
        got = _sha(_read_bytes(d / n, f"배열 {n}"))
        if not isinstance(c6.get(n), str) or got != c6[n]:
            raise C4AStop(f"배열 {n} 의 바이트 ({got}) 가 C6 봉인 MANIFEST 항목 ({c6.get(n)}) 과 다르다")
        direct[n] = True
    mb = _read_bytes(d / "MANIFEST.json", "배열 로컬 MANIFEST")
    if _sha(mb) != arrays_manifest_sha256:                                  # ③
        raise C4AStop(f"배열 로컬 MANIFEST sha256 {_sha(mb)} ≠ 명시 {arrays_manifest_sha256}")
    man = _json_obj(mb, "배열 로컬 MANIFEST")
    want = sorted(names + ["ARRAYS.json"])
    if sorted(man) != want:                                                 # ④ 이름 집합 · 항목
        raise C4AStop(f"배열 로컬 MANIFEST 의 이름 집합이 다르다: {sorted(man)}")
    bad = [n for n in want if _sha(_read_bytes(d / n, f"배열 폴더 {n}")) != man[n]]
    if bad:
        raise C4AStop(f"배열 로컬 MANIFEST: {bad} 의 바이트가 항목과 다르다")
    meta = _json_obj(_read_bytes(d / "ARRAYS.json", "ARRAYS.json"), "ARRAYS.json")
    arrs = meta.get("arrays") if isinstance(meta.get("arrays"), dict) else {}
    if any((arrs.get(n) if isinstance(arrs.get(n), dict) else {}).get("npy_sha256") != man[n] for n in names):
        raise C4AStop("ARRAYS.json 의 npy_sha256 이 로컬 MANIFEST 와 다르다")
    return {"arrays_dir": str(d), "manifest_sha256": _sha(mb), "c6_manifest_sha256": _sha(c6_b), "c6_direct_match": direct,
            "arrays_json_c6_manifest_sha256": meta.get("c6_manifest_sha256"),
            "arrays_json_c6_note": "ARRAYS.json 의 c6_manifest_sha256 은 배열을 봉인한 때의 C6 세대 값 — 기록만 (② 의 직접 대조가 결속)"}


def _binding_table(files, expected) -> tuple:
    """{이름: 경로} 의 시작 바이트 ↔ 기대값 → (표, 문제 목록) — 예외 없음 (끝 식별 재해시도 이것)."""
    table, probs = {}, []
    for name in sorted(files, key=str):
        p = Path(files[name])
        exp = expected.get(name) if isinstance(expected, dict) else None
        try:
            b = p.read_bytes()
            sha, n, err = _sha(b), len(b), None
        except (OSError, ValueError) as e:                       # 예외 없음 — 읽기 실패는 행의 error
            sha, n, err = None, None, f"{type(e).__name__}: {e}"[:300]
        ok = (err is None and isinstance(exp, dict) and _is_sha256(exp.get("sha256")) and sha == exp["sha256"]
              and ("bytes" not in exp or (_is_int(exp["bytes"]) and n == exp["bytes"])))
        row = {"path": str(p), "sha256": sha, "bytes": n, "expected": dict(exp) if isinstance(exp, dict) else exp, "ok": bool(ok)}
        if err is not None:
            row["error"] = err
        table[name] = row
        if not ok:
            probs.append(f"{name}: {sha} · {n} B ≠ 기대 {exp}" + (f" ({err})" if err else ""))
    return table, probs


def input_binding_a(files, expected) -> dict:
    """입력 결속 (§4-3 · T03) — {이름: 경로} 의 시작 바이트를 {이름: {"sha256", "bytes"(있으면)}} 와 대조 → 표 {이름: {"path", "sha256",
    "bytes", "expected", "ok"}}. 이름 집합은 호출자 (run-a — 자료 · util · P0 · C6 MANIFEST · 배열 MANIFEST · E3a 기록) 가 정한다. 두 키 집합이
    다르면 (기대값 없는 입력 = 신뢰 기대값 없이 통과시키지 않는다) · 파일을 읽지 못하면 · sha256 이나 bytes 가 다르면 C4AStop (시작 전 거부)."""
    if not isinstance(files, dict) or not isinstance(expected, dict):
        raise C4AStop("입력 결속의 files · expected 는 dict 다")
    no_exp = sorted(set(files) - set(expected), key=str)
    no_file = sorted(set(expected) - set(files), key=str)
    if no_exp or no_file:
        raise C4AStop(f"입력 이름 집합이 다르다 — 기대값 없음 {no_exp} · 파일 없음 {no_file} (신뢰 기대값 없이 통과시키지 않는다)")
    table, probs = _binding_table(files, expected)
    if probs:
        raise _stop("입력 결속 불일치 (시작 전 거부) — " + "; ".join(probs), table)
    return table


def _section_bytes(data: bytes, section: str):
    """원장 바이트의 §N 원문 — 제목 줄 (`## §N ` 로 시작 · 정확히 하나) 부터 다음 `## §` 줄 전까지 (없으면 끝까지). 제목 줄이 0 · 둘 이상이면 None."""
    head = ("## " + section + " ").encode("utf-8")
    nxt = "## §".encode("utf-8")
    lines = data.split(b"\n")
    offs, starts, pos = [], [], 0
    for i, ln in enumerate(lines):
        offs.append(pos)
        pos += len(ln) + 1
        if ln.startswith(head):
            starts.append(i)
    if len(starts) != 1:
        return None
    i = starts[0]
    end = len(data)
    for j in range(i + 1, len(lines)):
        if lines[j].startswith(nxt):
            end = offs[j]
            break
    return data[offs[i]:end]


def _fenced(text: str, tag: str) -> tuple:
    """```<tag> … ``` 블록 → (본문 목록 (닫히지 않으면 None), 줄 머리가 ```<tag> 인 줄 수)."""
    lines = text.split("\n")
    opens = sum(1 for ln in lines if ln.strip().startswith("```" + tag))
    out, i = [], 0
    while i < len(lines):
        if lines[i].strip() == "```" + tag:
            j = i + 1
            while j < len(lines) and lines[j].strip() != "```":
                j += 1
            out.append("\n".join(lines[i + 1:j]) if j < len(lines) else None)
            i = j + 1
        else:
            i += 1
    return out, opens


def _one_block(text: str, tag: str, where: str) -> dict:
    blocks, opens = _fenced(text, tag)
    if len(blocks) != 1 or opens != 1 or blocks[0] is None:
        raise C4AStop(f"{where}: ```{tag} 블록이 정확히 하나가 아니다 (블록 {len(blocks)} · 여는 줄 {opens})")
    try:
        doc = json.loads(blocks[0], object_pairs_hook=_unique_pairs)
    except (ValueError, RecursionError) as e:
        raise C4AStop(f"{where}: ```{tag} 블록이 JSON 이 아니다 — {type(e).__name__}: {e}") from None
    if not isinstance(doc, dict):
        raise C4AStop(f"{where}: ```{tag} 블록이 JSON 객체가 아니다")
    return doc


def check_approval_a(*, ledger, section, request, request_sha256, consumed, bms=BMS) -> dict:
    """실행 승인 결속 (§4-2 · run-a 쪽 — launcher_a 도 같은 규칙을 따로 대조한다). 모두 확인하고 하나라도 없거나 다르면 C4AStop:
    1. 요청서 바이트 sha = `request_sha256`.
    2. 원장 `ledger` 에서 §N 원문 = 제목 줄 (`## §N ` 로 시작하는 줄 — 정확히 하나) 부터 다음 `## §` 줄 전까지 (없으면 파일 끝까지) 의 바이트.
       그 안의 ```` ```c4a-approval ```` 블록이 정확히 하나 · JSON 키 집합 = `APPROVAL_KEYS` · `kind` = `APPROVAL_KIND` · `decision` =
       `APPROVAL_DECISION` · `scope` = `APPROVAL_SCOPE` · `execution_request` = {"path", "sha256"} (path 는 `bms` 기준 상대 경로 — `bms/path` 가
       `request` 와 같은 파일) · sha256 = `request_sha256` · `user_text` 는 비어 있지 않은 문자열 (있음만).
    3. 요청서 안의 ```` ```c4a-binding ```` 블록이 정확히 하나 · 키 집합 = `BINDING_KEYS` · `approval_scope` = `APPROVAL_SCOPE` · 나머지 키마다 값 =
       `consumed` 의 같은 키 (호출자가 실제 소비값으로 만든다 — 목록 path · sha · 입력 sha · bytes · LIMITS_A · times_s · n_workers · tick_s ·
       disk_every_s · paths).
    `kind` = C4A_IMPLEMENTATION (구현 전용 승인) 은 실행 승인으로 받지 않는다. 반환 {"ledger_sha256", "section_sha256" (§N 원문 바이트의 sha —
    HEADER · IDENTITY 에 남기고 판정기가 끝에 다시 잘라 대조), "request_sha256", "approval", "binding"}."""
    if not isinstance(section, str) or not _SECTION.match(section):
        raise C4AStop(f"승인 절 인자 {section!r} 가 §NN · §NNN 꼴이 아니다")
    if not _is_sha256(request_sha256):
        raise C4AStop(f"실행 요청서 sha256 인자가 소문자 16 진 64 자가 아니다: {request_sha256!r}")
    if not isinstance(consumed, dict):
        raise C4AStop("소비값 (consumed) 이 dict 가 아니다")
    rb = _read_bytes(request, "실행 요청서")
    rsha = _sha(rb)
    if rsha != request_sha256:                                              # 1
        raise C4AStop(f"실행 요청서 바이트 sha256 {rsha} ≠ 인자 {request_sha256} (요청서 sha · 본문 불일치)")
    lb = _read_bytes(ledger, "원장")
    sec = _section_bytes(lb, section)                                       # 2
    if sec is None:
        raise C4AStop(f"원장에 '## {section} ' 제목 줄이 정확히 하나가 아니다 — 실행 승인 없음")
    try:
        stext = sec.decode("utf-8")
    except UnicodeDecodeError as e:
        raise C4AStop(f"원장 {section} 원문이 UTF-8 이 아니다: {e}") from None
    approval = _one_block(stext, "c4a-approval", f"원장 {section}")
    if set(approval) != set(APPROVAL_KEYS):
        raise C4AStop(f"승인 블록 키 집합 {sorted(approval)} ≠ {sorted(APPROVAL_KEYS)}")
    if approval["kind"] != APPROVAL_KIND:
        raise C4AStop(f"승인 블록 kind {approval['kind']!r} ≠ {APPROVAL_KIND} — 구현 전용 승인 (C4A_IMPLEMENTATION) 등은 실행 승인이 아니다")
    if approval["decision"] != APPROVAL_DECISION:
        raise C4AStop(f"승인 블록 decision {approval['decision']!r} ≠ {APPROVAL_DECISION} (거절 · 보류)")
    if approval["scope"] != APPROVAL_SCOPE:
        raise C4AStop(f"승인 블록 scope {approval['scope']!r} ≠ run-a 의 고정 범위 {APPROVAL_SCOPE!r}")
    er = approval["execution_request"]
    if not isinstance(er, dict) or set(er) != {"path", "sha256"}:
        raise C4AStop(f"승인 블록 execution_request 가 {{path, sha256}} 이 아니다: {er!r}")
    rel = er["path"]
    if not isinstance(rel, str) or not rel or PurePosixPath(rel).is_absolute() or ".." in PurePosixPath(rel).parts:
        raise C4AStop(f"승인 블록 execution_request.path {rel!r} 가 bms 기준 상대 경로가 아니다")
    try:
        same_request = (Path(bms) / rel).resolve() == Path(request).resolve()
    except (OSError, RuntimeError, ValueError) as e:              # 경로 풀기 실패도 시작 전 거부
        raise C4AStop(f"승인 블록 · 인자의 요청서 경로를 풀지 못한다: {type(e).__name__}: {e}") from None
    if not same_request:
        raise C4AStop(f"승인 블록이 다른 요청서를 가리킨다: {rel} ≠ {request}")
    if er["sha256"] != request_sha256:
        raise C4AStop(f"승인 블록의 요청서 sha256 {er['sha256']} ≠ 인자 {request_sha256}")
    if not (isinstance(approval["user_text"], str) and approval["user_text"].strip()):
        raise C4AStop("승인 블록 user_text 가 비어 있다 (사용자 원문 인용)")
    try:
        rtext = rb.decode("utf-8")
    except UnicodeDecodeError as e:
        raise C4AStop(f"실행 요청서가 UTF-8 이 아니다: {e}") from None
    binding = _one_block(rtext, "c4a-binding", "실행 요청서")                # 3
    if set(binding) != set(BINDING_KEYS):
        raise C4AStop(f"결속 블록 키 집합 {sorted(binding)} ≠ {sorted(BINDING_KEYS)}")
    if binding["approval_scope"] != APPROVAL_SCOPE:
        raise C4AStop(f"결속 블록 approval_scope {binding['approval_scope']!r} ≠ {APPROVAL_SCOPE!r}")
    diff = []
    for k in BINDING_KEYS:
        if k == "approval_scope":
            continue
        if k not in consumed:
            diff.append(f"{k} (소비값 없음)")
        elif _canon(binding[k]) != _canon(consumed[k]):
            diff.append(k)
    if diff:
        raise C4AStop(f"결속 블록 값이 실제 소비값과 다르다: {diff}")
    return {"ledger_sha256": _sha(lb), "section_sha256": _sha(sec), "request_sha256": rsha, "approval": approval, "binding": binding}


# ---------------------------------------------------------------- 마감 (§8 · T18)
def deadlines_a(*, t_a0, t_run0) -> dict:
    """절대 마감을 자기 원점에서 한 번 만든다 (monotonic) — {"D_prep": t_a0 + PREP_S, "D_meas": t_run0 + MEASURE_A, "D_clean": D_meas + CLEAN_S,
    "D_rec": D_clean + RECORD_S}. 기록 창 = t_rec0 → D_rec (정리를 포함하지 않는다 · t_rec0 < D_clean 이면 900 s 보다 길다)."""
    d_meas = t_run0 + MEASURE_A
    d_clean = d_meas + CLEAN_S
    return {"D_prep": t_a0 + PREP_S, "D_meas": d_meas, "D_clean": d_clean, "D_rec": d_clean + RECORD_S}


# ---------------------------------------------------------------- 비용 · unit 규칙 (§3 I4 · T12)
class StopRule_A:
    """감시가 tick 마다 부르는 규칙 (`mon.supervise(…, stop_rule=…)` · 입력 = `mon.rule_snapshot` — now_rel · started (작업자 start 사건 − t0) ·
    done (wall · n_eval · termination) · progress · planned). 문자열 = 전역 중지 사유 · None = 계속. 예외를 던지지 않는다 (형식 오류도 문자열 사유).
    상태 (행) 는 바꾸지 않는다. 생성자 인자는 같은 이름의 속성으로 남긴다 (`wave_id` · `task_unit` · `maxfev` · `n_workers` · `unit_limit_s` ·
    `deadline_rel`).

    tick 마다 (같은 snapshot 에서):
    - 표본 (N5): done 행마다 `h.cost_sample_judgment` — format_error 가 하나라도 있으면 사유 "비용 표본 형식 오류 — task <id> …"
      (`COST_FORMAT_PREFIX` 로 시작 · 첫 task 는 id 순). excluded_solver_error 는 표본에서 뺀다 (0 평가 포함 — 0 으로 나누지 않는다).
    - 비용: 적격 수 ≥ `COST_MIN_SAMPLES` 일 때만 — c = 적격 c 의 위쪽 중앙 (오름차순 0-기반 index ⌊n/2⌋) · n_remaining = planned − done (착수 뒤
      미완은 남은 것) · `now_rel + (n_remaining × maxfev × c) / n_workers > deadline_rel` (엄격한 >) 이면 사유 (`COST_REASON_PREFIX` 로 시작).
    - unit (900 s · v3 정정 N4 late_completion): 첫 시작 = 그 unit 의 snapshot `started` 최소 (시작이 없으면 보지 않는다). unit 은 그 unit 의 모든
      task 가 done 인 것이 처음 관측된 tick 의 now_rel ≤ 첫 시작 + unit_limit_s 일 때만 닫힌다 · 닫힌 unit 은 다시 보지 않는다. 닫히지 않았고
      now_rel − 첫 시작 > unit_limit_s 이면 사유 — "unit <이름> 900 s 초과 (진행 중)" (done 이 아닌 task 가 있음) · "unit <이름> 900 s 초과 (완료
      하한)" (모두 done · max(started + wall) − 첫 시작 > 900) · "unit <이름> 900 s 미확인 (완료 관측 지연)" (모두 done · 하한 ≤ 900 · 형식이 틀린
      wall 은 하한에서 빼고 이쪽). 미확인도 정상 완료로 추정하지 않는다 — 멈춘다.
    `record()` = RULE_A.json 의 wave 몫 (판정 입력 · 사유).
    (c 수정 묶음 R-D: 규칙 안 예외 — 꼴 밖 snapshot · 유한 아닌 now_rel · 계산 예외 — 는 던지지 않고 `_RULE_ERROR_PREFIX` 사유로 멈춘다.)"""

    def __init__(self, wave_id, task_unit, maxfev, n_workers=4, unit_limit_s=900, *, deadline_rel):
        """wave_id — runner_a 의 wave 순번 · task_unit — {task_id: unit 이름} (그 wave 의 계획) · maxfev — COBYQA 옵션의 maxfev ·
        deadline_rel — runner_a 가 준 잔여 (= 공통 절대 마감 D_meas − 그 wave 의 t0)."""
        self.wave_id = wave_id
        self.task_unit = dict(task_unit)
        self.maxfev = maxfev
        self.n_workers = n_workers
        self.unit_limit_s = unit_limit_s
        self.deadline_rel = deadline_rel
        self._unit_tasks = {}                    # unit → [task_id …] (계획 순)
        for tid, u in self.task_unit.items():
            self._unit_tasks.setdefault(u, []).append(tid)
        self._judged = {}                        # task_id → (원값 셋, 판정) — 같은 done 항목은 다시 판정하지 않는다
        self._closed = {}                        # unit → 닫힌 tick 의 now_rel (닫힌 순)
        self._unit_reasons = {}                  # unit → 처음 사유
        self._unit_kinds = {}                    # unit → {"in_progress", "lower_bound", "unobserved"} (P5 의 대조용)
        self._stop = None
        self._n_calls = 0
        self._ticks = []
        self._errors = []                        # 규칙 안 예외 → 사유 (던지지 않는다)

    def _judge(self, tid, d):
        raw = (d.get("wall"), d.get("n_eval"), d.get("termination")) if isinstance(d, dict) else None
        hit = self._judged.get(tid) if _hashable(tid) else None
        if hit is not None and raw is not None and _same_raw(hit[0], raw):
            return hit[1]
        j = _judgment(d if isinstance(d, dict) else {})
        if raw is not None and _hashable(tid):
            self._judged[tid] = (raw, j)
        return j

    def _unit_tick(self, now, started, done):
        lim = self.unit_limit_s
        first_reason = None
        for u, tids in self._unit_tasks.items():
            if u in self._closed:                                     # 닫힌 unit 은 다시 보지 않는다
                continue
            starts = [started[t] for t in tids if t in started and _finite(started[t])]
            if not starts:                                            # 시작이 없으면 보지 않는다
                continue
            first = min(starts)
            all_done = all(t in done for t in tids)
            if all_done and now <= first + lim:                       # 마지막 완료가 첫 시작 + 900 안에 관측됨 → 닫힘
                self._closed[u] = now
                continue
            if not now - first > lim:
                continue
            if not all_done:
                kind = "in_progress"
                text = (f"unit {u} {lim:g} s 초과 (진행 중) — 첫 시작 {_n3(first)} · now_rel {_n3(now)} · 미완 "
                        f"{sum(1 for t in tids if t not in done)} (wave {self.wave_id})")
            else:
                bounds = [started[t] + done[t]["wall"] for t in tids if t in started and _finite(started[t]) and _wall_ok(done[t])]
                lb = max(bounds) if bounds else None
                if lb is not None and lb - first > lim:
                    kind = "lower_bound"
                    text = (f"unit {u} {lim:g} s 초과 (완료 하한) — max(started + wall) {_n3(lb)} − 첫 시작 {_n3(first)} = {_n3(lb - first)} s "
                            f"(wave {self.wave_id})")
                else:
                    kind = "unobserved"
                    text = (f"unit {u} {lim:g} s 미확인 (완료 관측 지연) — 하한 {_n3(lb)} · now_rel {_n3(now)} − 첫 시작 {_n3(first)} = "
                            f"{_n3(now - first)} s · 하한에서 뺀 wall {len(tids) - len(bounds)} (wave {self.wave_id})")
            text = text[:400]
            self._unit_kinds.setdefault(u, set()).add(kind)
            self._unit_reasons.setdefault(u, text)
            if first_reason is None:
                first_reason = text
        return first_reason

    def __call__(self, snap):
        self._n_calls += 1
        try:
            return self._tick(snap)
        except Exception as e:  # noqa: BLE001 — 규칙은 예외를 던지지 않는다 · 내부 예외도 문자열 사유 (fail-closed 중지 · 구조 오류와 섞지 않음)
            try:
                reason = f"{_RULE_ERROR_PREFIX}{type(e).__name__}: {e} (wave {self.wave_id})"[:400]
            except Exception:  # noqa: BLE001
                reason = f"{_RULE_ERROR_PREFIX}{type(e).__name__}"
            self._errors.append(reason)
            self._ticks.append([None] * (len(_TICK_FIELDS) - 1) + ["error"])
            if self._stop is None:
                self._stop = reason
            return reason

    def _tick(self, snap):
        """한 tick 의 판정 (예외는 `__call__` 이 사유로 바꾼다)."""
        now = snap["now_rel"]
        if not _finite(now):                                          # 시각이 수가 아니면 시간 규칙이 조용히 꺼진다 — 멈춘다
            raise ValueError(f"snapshot now_rel {_n3(now)} 가 유한한 수가 아니다")
        started = snap.get("started") or {}
        done = snap.get("done") or {}
        planned = snap.get("planned") or []
        eligible, fmt, n_excl = [], [], 0
        for tid, d in done.items():                                   # 표본 (N5 — 판정 함수 하나)
            j = self._judge(tid, d)
            if j["class"] == "eligible":
                eligible.append(j["c"])
            elif j["class"] == "excluded_solver_error":
                n_excl += 1
            else:
                fmt.append((tid, j))
        reasons = []
        if fmt:
            tid, j = min(fmt, key=lambda p: _tid_key(p[0]))
            detail = j.get("reason") if isinstance(j.get("reason"), str) and j.get("reason") else f"판정 {j.get('class')!r}"
            if detail.startswith(_COST_FORMAT_HEAD):
                detail = detail[len(_COST_FORMAT_HEAD):]
            reasons.append(("format", f"{COST_FORMAT_PREFIX}{tid}: {detail} · 형식 오류 {len(fmt)} 행 (wave {self.wave_id})"[:400]))
        n_rem = sum(1 for t in planned if t not in done)              # 착수 뒤 미완도 남은 것
        c_med = proj = None
        if len(eligible) >= COST_MIN_SAMPLES:                         # 비용 — 적격 8 이상일 때만
            cs = sorted(eligible)
            c_med = cs[len(cs) // 2]                                  # 위쪽 중앙
            proj = now + (n_rem * self.maxfev * c_med) / self.n_workers
            if proj > self.deadline_rel:                              # 엄격한 >
                reasons.append(("cost", (f"{COST_REASON_PREFIX}고정 비용 투영 now_rel {_n3(now)} + ({n_rem} × maxfev {self.maxfev} × c "
                                         f"{c_med:.6g} s/평가) / 작업자 {self.n_workers} = {_n3(proj)} s > 잔여 {_n3(self.deadline_rel)} s "
                                         f"(적격 표본 {len(eligible)} · wave {self.wave_id})")[:400]))
        unit_reason = self._unit_tick(now, started, done)
        if unit_reason is not None:
            reasons.append(("unit", unit_reason))
        reason = reasons[0][1] if reasons else None
        self._ticks.append([now, len(done), len(eligible), n_excl, len(fmt), c_med, n_rem, proj, reasons[0][0] if reasons else None])
        if reason is not None and self._stop is None:
            self._stop = reason
        return reason

    def record(self) -> dict:
        """{"params" (생성자 인자 · 규칙 문구), "n_calls", "stop" (처음 돌려준 사유 또는 None), "closed_units" (닫힌 unit 이름 목록),
        "unit_reasons" ({unit: 사유}), "ticks" (tick 마다 판정 입력 요약), "errors" (규칙 안 예외의 사유 목록)}."""
        return {"params": {"wave_id": self.wave_id, "n_tasks": len(self.task_unit), "units": list(self._unit_tasks), "maxfev": self.maxfev,
                           "n_workers": self.n_workers, "unit_limit_s": self.unit_limit_s, "deadline_rel": self.deadline_rel,
                           "min_samples": COST_MIN_SAMPLES, "rules": dict(_RULE_TEXT), "tick_fields": list(_TICK_FIELDS)},
                "n_calls": self._n_calls, "stop": self._stop, "closed_units": list(self._closed), "closed_at": dict(self._closed),
                "unit_reasons": dict(self._unit_reasons), "ticks": [list(t) for t in self._ticks], "errors": list(self._errors)}


# ---------------------------------------------------------------- runner 어댑터 runner_a (§3 I1 · N4 · T09 · T10 · T14 · T17 · T18)
def _wave_identity(tasks, now, remaining) -> dict:
    ids = [t.get("task_id") for t in tasks]
    return {"first_unit": tasks[0].get("unit") if tasks else None, "task_ids": [ids[0], ids[-1]] if ids else [None, None],
            "n_tasks": len(tasks), "task_unit": {t.get("task_id"): t.get("unit") for t in tasks},
            "task_run_x0": {t.get("task_id"): [t.get("run_id"), t.get("x0")] for t in tasks},
            "worker_assignment": {t.get("task_id"): t.get("worker") for t in tasks}, "t0": now, "t0_utc": _utc(), "remaining": remaining}


def _p4_items(s, t0) -> tuple:
    """P4 — COMPLETED 행 하나의 재검증 → (실패 [(항목, 값)], 시각 근거 있음). 판정 함수는 StopRule_A 와 같은 것."""
    items = []
    term = s.get("termination")
    if not (isinstance(term, str) and term in _TERMINATIONS):
        items.append(("termination", {"termination": term}))
    else:
        j = _judgment(s)
        if j.get("format_ok") is not True:
            items.append(("format", {"judgment": j}))
    ts, te, w, rel = s.get("t_start"), s.get("t_end"), s.get("wall"), s.get("t_start_rel")
    ok_s, ok_e = _finite(ts), _finite(te)
    tok = ok_s and ok_e
    if not ok_s:
        items.append(("t_start", {"t_start": ts}))
    if not ok_e:
        items.append(("t_end", {"t_end": te}))
    if tok:
        if not ts <= te:
            items.append(("t_start_le_t_end", {"t_start": ts, "t_end": te}))
            tok = False
        if not (_finite(w) and w == te - ts):
            items.append(("wall", {"wall": w, "t_end_minus_t_start": te - ts}))
            tok = False
    if not _finite(rel):
        items.append(("t_start_rel", {"t_start_rel": rel}))
        tok = False
    elif ok_s and not rel <= ts - t0:
        items.append(("t_start_rel", {"t_start_rel": rel, "t_start_minus_t0": ts - t0}))
        tok = False
    return items, tok


def _resources(samples, p6) -> dict:
    s = samples if isinstance(samples, dict) else {}
    rss = [x.get("value") for x in (s.get("rss") or []) if isinstance(x, dict)]
    disk = [x.get("value") for x in (s.get("disk") or []) if isinstance(x, dict)]
    rv = [v for v in rss if _finite(v)]
    pairs = [d for d in disk if isinstance(d, (list, tuple)) and len(d) == 2]
    nv = [d[0] for d in pairs if _finite(d[0])]
    fv = [d[1] for d in pairs if _finite(d[1])]
    return {"rss_samples": len(rss), "rss_max": max(rv) if rv else None, "disk_samples": len(disk), "disk_new_max": max(nv) if nv else None,
            "disk_free_min": min(fv) if fv else None, "p6": p6}


def _check1_disk(stop, samples, limits) -> dict:
    """용량 확인 ① (wave 안 표본 · 감시 — §3 I3 표 · §5-1) 의 초과 근거 — supervise 의 global_stop 이 감시의 디스크 표본 초과 사유
    (`_DISK_SAMPLE_HEAD` 로 시작) 인가 · 감시가 남긴 디스크 표본 중 상한을 넘은 것 (새 산출 > disk_new 또는 여유 < disk_free — 공백 사유에
    가려진 초과 표본 포함) 의 수와 처음 것."""
    by_reason = isinstance(stop, str) and stop.startswith(_DISK_SAMPLE_HEAD)
    s = samples if isinstance(samples, dict) else {}
    disk = s.get("disk") if isinstance(s.get("disk"), list) else []
    n, first = 0, None
    for x in disk:
        d = x.get("value") if isinstance(x, dict) else None
        if not (isinstance(d, (list, tuple)) and len(d) == 2 and _finite(d[0]) and _finite(d[1])):
            continue
        if d[0] > limits["disk_new"] or d[1] < limits["disk_free"]:
            n += 1
            if first is None:
                first = {"t_after": x.get("t_after"), "new": d[0], "free": d[1]}
    return {"by_reason": by_reason, "samples_over": n, "first_over": first}


def _partial_fails(structural, rows, plan) -> list:
    """감시가 돌려준 `structural[]` ↔ 행의 `structural_partial` (옵션 v2 요청서 v6 §4-5) → [(P3 의 항목 이름, task_id, 값)]. 예외를 내지 않는다.
    번호가 null 인 항목은 작업에 매이지 않은 사건 둘뿐이다 — 작업자 자체의 예외 (monitor 189) 와 비용 규칙의 예외 (monitor 232). 둘 다 `partial` 이 없다."""
    if not isinstance(structural, list):
        return [("partial_entry", None, {"why": f"structural 이 목록이 아니다 ({type(structural).__name__})"})]
    out, seen = [], Counter()
    for i, e in enumerate(structural):
        if not isinstance(e, dict):
            out.append(("partial_entry", None, {"index": i, "why": f"항목이 dict 가 아니다 ({type(e).__name__})"}))
            continue
        tid = e.get("task_id", "(칸 없음)")
        if tid is None:
            known = (e.get("origin"), e.get("stage")) == ("ours", "stop_rule") or (e.get("origin") == "worker" and "stage" not in e)
            if not known or "partial" in e:
                out.append(("partial_entry", None, {"index": i, "why": f"번호 없는 사건의 꼴이 아니다 — origin {_brief(e.get('origin'))} · stage "
                                                                       f"{_brief(e.get('stage'))} · partial {'있음' if 'partial' in e else '없음'}"}))
            continue
        if not _is_int(tid) or tid not in plan:
            out.append(("partial_entry", None, {"index": i, "why": f"작업 번호 {_brief(tid)} 가 이 wave 의 계획에 없다"}))
            continue
        part = e.get("partial")
        if not isinstance(part, dict):
            out.append(("partial_entry", tid, {"index": i, "why": f"부분 기록이 dict 가 아니다 ({type(part).__name__})"}))
            continue
        seen[tid] += 1
        row = rows.get(tid) or {}
        if row.get("state") != "STARTED_INTERRUPTED" or "structural_partial" not in row or _canon(row["structural_partial"]) != _canon(part):
            out.append(("partial_pair", tid, {"index": i, "why": f"행 (상태 {_brief(row.get('state'))}) 의 부분 기록이 없거나 다르다"}))
            continue
        differ = [k for k in _PARTIAL_IDENTITY if k not in part or _canon(part[k]) != _canon(plan[tid].get(k))]
        if differ:
            out.append(("partial_identity", tid, {"index": i, "keys": differ}))
        low, n = _EVAL_BOUND.fullmatch(str(row.get("n_eval_observed"))), part.get("n_eval", 0)
        if low is None or not _is_int(n) or n < int(low[1]):
            out.append(("partial_eval_bound", tid, {"index": i, "n_eval": _brief(n), "observed": _brief(row.get("n_eval_observed"))}))
    out += [("partial_pair", tid, {"entries": seen[tid], "why": "부분 기록이 있는 행에 항목이 정확히 하나가 아니다"})
            for tid, row in rows.items() if "structural_partial" in row and seen[tid] != 1]
    return out


def _brief(v) -> str:
    """사유에 넣는 짧은 repr — 예외를 내지 않는다."""
    try:
        return repr(v)[:80]
    except Exception:  # noqa: BLE001
        return f"<{type(v).__name__}>"


def _first_fail(fails):
    i = min(range(len(fails)), key=lambda k: (_CHECK_ORDER.get(fails[k]["check"], 9), k))
    return fails[i]


def _describe(f) -> str:
    try:
        v = dict(f.get("value") or {})
        item = v.pop("item", None)
        where = [x for x in ((f"unit {f['unit']}" if f.get("unit") is not None else None),
                             (f"task {f['task_id']}" if f.get("task_id") is not None else None)) if x]
        return (f"{f['check']} {_CHECK_NAMES.get(f['check'], '')} — {item}" + (f" ({' · '.join(where)})" if where else "")
                + f" {json.dumps(_plain(v), ensure_ascii=False, sort_keys=True)}")
    except Exception:  # noqa: BLE001 — 사유 문자열은 예외를 던지지 않는다 (직렬화 못 하는 값 등 — 항목 원문은 post_checks 에)
        return f"{f.get('check')} {_CHECK_NAMES.get(f.get('check'), '')} — (값 기술 실패)"


class RunnerA:
    """runner 어댑터 — 인스턴스 하나가 요청서의 `runner_a` 다. `stage_a` 의 runner 계약 `runner_a(tasks, ctx, task_fn) → {"states",
    "global_stop"}` 을 지킨다 (states = 원 상태 그대로 · 행을 고치지 않는다 · 남은 작업자를 PID 로 죽이지 않는다).

    호출마다 (supervise 를 부르는 경우): now = clock() · remaining = d_meas − now · limits = LIMITS_A ⊕ {"measure": remaining} · t0 = now ·
    stop_rule = StopRule_A(wave 순번, task→unit, maxfev, n_workers=…, unit_limit_s=…, deadline_rel=remaining) 로
    `supervise(tasks, ctx, task_fn, n_workers=…, limits=…, t0=…, clock=…, out_roots=…, free_path=…, tick=…, disk_every=…, stop_rule=…)`
    (기본 `mon.supervise`) → 모든 wave 의 t0 + measure = d_meas (같은 절대 마감 · 새 예산 없음).
    부르지 않는 경우 (모든 task 를 그대로 NOT_STARTED 행 {"task_id", "worker", "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason"} 로):
    - 지속 전역 중지가 걸려 있으면 — interrupt_reason = `PERSISTENT_PREFIX` + 그 사유 · global_stop = 그 사유 (같은 문자열).
    - remaining ≤ min_remaining_s 이면 — interrupt_reason · global_stop = `REMAINING_REASON` 으로 시작하는 문자열 · 그 사유를 지속 중지로 건다.

    사후 검사 (supervise 반환 뒤 · HB 에 돌려주기 전 · 이 순서 · 앞이 실패해도 뒤를 건너뛰지 않는다): P1 정리 (owned_alive_after 가 bool 아닌
    int 0 · drain_ok is True) · P2 필수 증거 (반환 키 = `SUPERVISOR_KEYS` + states 전부 · 그 wave 의 SUPERVISOR_A 한 줄 쓰기 → 다시 읽어 바이트
    같음) · P3 반환 행 신원 (계획 task 마다 정확히 한 상태) · P4 최종 반환 재검증 (모든 COMPLETED — termination ∈ {converged, budget,
    solver_error} · `h.cost_sample_judgment` 의 format_ok · t_start · t_end 유한 · t_start ≤ t_end · wall == t_end − t_start · t_start_rel ≤
    t_start − t0) · P5 unit 900 s (첫 시작 = 그 unit 의 t_start_rel 최소 · 마지막 완료 = COMPLETED 의 t_end − t0 최대 · 차 > 900 → EXCEEDED_900 ·
    ≤ 900 → WITHIN_900 · 모든 task 가 COMPLETED 가 아니면 INCOMPLETE · COMPLETED 중 시각 근거 (P4 의 시각 항목) 가 없는 행이 있거나 루프 안
    규칙이 닫은 unit 을 t_end 가 초과로 보면 (또는 그 반대) UNDETERMINED — 루프 안 관측이 없는 것만으로는 어긋남이 아니다) · P6 용량
    (`disk_sample(out_roots, free_path)` 재측정 — 새 산출 > limits["disk_new"] 또는 여유 < limits["disk_free"]).
    (c 수정 묶음 R-B: P6 은 확인 ① 도 본다 — supervise 의 global_stop 이 감시의 디스크 표본 초과 사유 (`디스크 표본:` 으로 시작) 이거나 반환
    samples 의 디스크 표본에 상한 초과가 있으면 P6 항목 {"item": "check_1_in_wave_sample", "check_point": "①", "reason", …} · 최초 사유는 그대로.)
    실패 (EXCEEDED_900 포함) 는 모두 `post_checks` 항목 {"wave", "check": "P1"…"P6", "task_id", "unit", "value"} 으로 남긴다 (지우거나 합치지
    않는다). 최초 사유 = supervise 의 global_stop (문자열 그대로) · 없으면 순서상 첫 실패의 `POST_PREFIX + "<P#> …"` (400 자). 최초 사유가
    생기면 지속 전역 중지로 걸고 그 문자열을 global_stop 으로 돌려준다 (HB 1109 · 1168 이 그것만 보고 후속 ρ 를 막는다).
    supervise 가 예외로 끝나면 원문을 적고 지속 중지를 건 뒤 예외를 그대로 올린다.

    SUPERVISOR_A.jsonl (supervisor_path) — runner_a 호출마다 정확히 한 줄 (JSON 객체): "wave" · "supervise_called" (bool) · "reason" (부르지 않은
    이유 또는 None) · wave 신원 ("first_unit" · "task_ids" [처음, 끝] · "task_unit" · "task_run_x0" · "workers" 배정 · "t0" · "t0_utc" ·
    "remaining") · supervise 를 부른 경우 `SUPERVISOR_KEYS` 의 반환값 그대로 (states 제외) · "post_checks" (그 wave 의 실패 목록) · "units" (P5) ·
    "global_stop_returned".
    (c — 이름 충돌: 작업자 배정은 "worker_assignment" ({task_id: worker}) 로 적는다 — "workers" 는 SUPERVISOR_KEYS 의 반환값 (작업자 start 사건) 이다.)"""

    def __init__(self, *, d_meas, supervisor_path, out_roots, free_path, maxfev, limits=None, n_workers=N_WORKERS,
                 unit_limit_s=UNIT_LIMIT_S, min_remaining_s=MIN_REMAINING_S, tick=TICK_S, disk_every=DISK_EVERY_S,
                 clock=time.monotonic, supervise=None, disk_sample=None):
        """d_meas — run-a 원점에서 한 번 만든 절대 측정 마감 (monotonic) · limits None = LIMITS_A · supervise None = mon.supervise ·
        disk_sample None = mon.disk_sample. out_roots = (run-a 출력 폴더, 증거 폴더) · free_path = 출력 폴더."""
        self.d_meas = d_meas
        self.supervisor_path = Path(supervisor_path)
        self.out_roots = tuple(out_roots)
        self.free_path = free_path
        self.maxfev = maxfev
        self.limits = dict(LIMITS_A if limits is None else limits)
        self.n_workers = n_workers
        self.unit_limit_s = unit_limit_s
        self.min_remaining_s = min_remaining_s
        self.tick = tick
        self.disk_every = disk_every
        self.clock = clock
        self.supervise = supervise                 # None 이면 부를 때 mon.supervise (import 때 묶지 않는다)
        self.disk_sample = disk_sample             # None 이면 부를 때 mon.disk_sample
        self._calls = 0
        self._supervise_calls = 0
        self._persistent = None
        self._planned = []
        self._post_checks = []
        self._units = {}
        self._waves = []
        self._rules = []
        self._wave_rules = []                      # wave 마다 {wave, StopRule_A.record(), P4 실패, P5 판정} — RULE_A.json 의 "waves"
        self._errors = []
        self._line_errors = []

    def __call__(self, tasks, ctx, task_fn) -> dict:
        self._calls += 1
        wave = self._calls
        tasks = list(tasks)
        self._planned.extend(copy.deepcopy(tasks))
        now = self.clock()
        remaining = self.d_meas - now
        ident = _wave_identity(tasks, now, remaining)
        order = list(dict.fromkeys(t.get("unit") for t in tasks))
        if self._persistent is not None or remaining <= self.min_remaining_s:
            return self._not_started(wave, tasks, ident, order, remaining)
        return self._supervised(wave, tasks, ctx, task_fn, ident, order, now, remaining)

    def _write_line(self, obj) -> tuple:
        """SUPERVISOR_A 한 줄 붙이기 → 다시 읽어 바이트 같음 — (ok, 오류 문자열)."""
        try:
            data = (json.dumps(_plain(obj), ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
        except (TypeError, ValueError) as e:
            return False, f"직렬화 실패 {type(e).__name__}: {e}"[:300]
        p = self.supervisor_path
        try:
            size0 = p.stat().st_size if p.exists() else 0
            with open(p, "ab") as f:
                f.write(data)
            with open(p, "rb") as f:
                f.seek(size0)
                back = f.read()
        except OSError as e:
            return False, f"{type(e).__name__}: {e}"[:300]
        if back != data:
            return False, f"다시 읽은 바이트가 쓴 것과 다르다 ({len(back)} B · 쓴 {len(data)} B)"
        return True, None

    def _count_lines(self):
        try:
            data = self.supervisor_path.read_bytes()
        except FileNotFoundError:
            return 0
        except OSError:
            return None
        n = 0
        for ln in data.split(b"\n"):
            if not ln.strip():
                continue
            try:
                doc = json.loads(ln)
            except ValueError:
                continue
            if isinstance(doc, dict):
                n += 1
        return n

    def _not_started(self, wave, tasks, ident, order, remaining) -> dict:
        if self._persistent is not None:                              # 지속 전역 중지 — supervise 0
            stop = self._persistent
            why = PERSISTENT_PREFIX + stop
        else:                                                         # 잔여 ≤ 60 s — 시작하지 않고 지속 중지로 건다
            why = (f"{REMAINING_REASON} {_n3(remaining)} s ≤ {self.min_remaining_s:g} s — wave {wave} 를 시작하지 않는다 "
                   f"(D_meas {_n3(self.d_meas)})")[:400]
            stop = why
            self._persistent = why
        states = [{"task_id": t.get("task_id"), "worker": t.get("worker"), "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason": why}
                  for t in tasks]
        units = {u: {"p4_ok": True, "p5": "INCOMPLETE"} for u in order}
        self._units.update(units)
        ok, err = self._write_line({"wave": wave, "supervise_called": False, "reason": why, **ident, "post_checks": [], "units": units,
                                    "global_stop_returned": stop})
        if not ok:
            self._line_errors.append({"wave": wave, "error": err})
        self._waves.append({"wave": wave, "supervise_called": False, "reason": why, "first_unit": ident["first_unit"],
                            "task_ids": ident["task_ids"], "n_tasks": ident["n_tasks"], "t0": ident["t0"], "t0_utc": ident["t0_utc"],
                            "remaining": remaining, "global_stop_returned": stop, "n_post_checks": 0, "line_ok": ok, "line_error": err})
        self._wave_rules.append({"wave": wave, "supervise_called": False, "reason": why, "stop_rule": None, "p4_failures": [],
                                 "p5_units": {u: {"verdict": "INCOMPLETE", "basis": {}} for u in order}})
        return {"states": states, "global_stop": stop}

    def _p5(self, u, tids, count, rows, time_ok, t0, rule) -> tuple:
        """P5 — 행의 t_end 로 unit 900 s 판정 → (UNIT_VERDICTS 의 하나, 근거)."""
        if any(count[t] != 1 or (rows.get(t) or {}).get("state") != "COMPLETED" for t in tids):
            return "INCOMPLETE", {}
        if not all(time_ok.get(t) is True for t in tids):
            return "UNDETERMINED", {"why": "COMPLETED 행의 시각 근거 (P4 시각 항목) 없음",
                                    "tasks": [t for t in tids if time_ok.get(t) is not True][:20]}
        first = min(rows[t]["t_start_rel"] for t in tids)
        last = max(rows[t]["t_end"] - t0 for t in tids)
        span = last - first
        verdict = "EXCEEDED_900" if span > self.unit_limit_s else "WITHIN_900"
        info = {"first_start_rel": first, "last_end_rel": last, "span_s": span, "limit_s": self.unit_limit_s}
        if u in rule._closed and verdict == "EXCEEDED_900":
            return "UNDETERMINED", dict(info, why="루프 안 규칙이 닫은 unit 을 t_end 가 초과로 본다 (어긋남)")
        if "lower_bound" in rule._unit_kinds.get(u, ()) and verdict == "WITHIN_900":
            return "UNDETERMINED", dict(info, why="루프 안 규칙의 완료 하한 초과를 t_end 가 900 s 안으로 본다 (어긋남)")
        return verdict, info

    def _supervised(self, wave, tasks, ctx, task_fn, ident, order, now, remaining) -> dict:
        limits = dict(self.limits, measure=remaining)
        task_unit = ident["task_unit"]
        rule = StopRule_A(wave, task_unit, self.maxfev, n_workers=self.n_workers, unit_limit_s=self.unit_limit_s, deadline_rel=remaining)
        fn = self.supervise if self.supervise is not None else mon.supervise
        self._supervise_calls += 1
        try:
            res = fn(tasks, ctx, task_fn, n_workers=self.n_workers, limits=limits, t0=now, clock=self.clock, out_roots=self.out_roots,
                     free_path=self.free_path, tick=self.tick, disk_every=self.disk_every, stop_rule=rule)
        except BaseException as e:                                    # 원문을 적고 지속 중지를 건 뒤 그대로 올린다
            text = f"{type(e).__name__}: {e}"[:400]
            self._errors.append({"wave": wave, "error": text})
            if self._persistent is None:
                self._persistent = f"runner_a — supervise 예외 (wave {wave}) — {text}"[:400]
            rule_rec = rule.record()
            self._rules.append(rule_rec)
            self._wave_rules.append({"wave": wave, "supervise_called": True, "error": text, "stop_rule": rule_rec, "p4_failures": [],
                                     "p5_units": {}})
            ok, err = self._write_line({"wave": wave, "supervise_called": True, "reason": None, **ident, "limits": limits, "error": text,
                                        "post_checks": [], "units": {}, "global_stop_returned": None})
            if not ok:
                self._line_errors.append({"wave": wave, "error": err})
            self._waves.append({"wave": wave, "supervise_called": True, "reason": None, "first_unit": ident["first_unit"],
                                "task_ids": ident["task_ids"], "n_tasks": ident["n_tasks"], "t0": now, "t0_utc": ident["t0_utc"],
                                "remaining": remaining, "error": text, "line_ok": ok, "line_error": err})
            raise
        t_ret = self.clock()
        res_d = res if isinstance(res, dict) else {}
        fails = []

        def fail(check, item, task_id=None, unit=None, **value):
            fails.append({"wave": wave, "check": check, "task_id": task_id, "unit": unit, "value": {"item": item, **value}})

        # P1 정리
        alive = res_d.get("owned_alive_after")
        if not (_is_int(alive) and alive == 0):
            fail("P1", "owned_alive_after", owned_alive_after=alive)
        if res_d.get("drain_ok") is not True:
            fail("P1", "drain_ok", drain_ok=res_d.get("drain_ok"))
        # P2 필수 증거 — 반환 키 (줄 쓰기 · 재읽기는 맨 끝)
        if not isinstance(res, dict):
            fail("P2", "return_type", type=type(res).__name__)
        for k in ("states",) + SUPERVISOR_KEYS:
            if k not in res_d:
                fail("P2", "missing_key", key=k)
        gs = res_d.get("global_stop")
        if gs is not None and not isinstance(gs, str):
            fail("P2", "global_stop_type", type=type(gs).__name__)
        sup_stop = gs if isinstance(gs, str) and gs else None
        # P3 반환 행 신원 — 계획 task 마다 정확히 한 상태
        raw_states = res_d.get("states")
        states = raw_states if isinstance(raw_states, list) else []
        if "states" in res_d and not isinstance(raw_states, list):
            fail("P3", "states_type", type=type(raw_states).__name__)
        planned = [t.get("task_id") for t in tasks]
        pset = set(planned)
        count, rows = Counter(), {}
        for s in states:
            tid = s.get("task_id") if isinstance(s, dict) else None
            if not isinstance(s, dict) or not _hashable(tid):
                fail("P3", "row_form", row_type=type(s).__name__)
                continue
            count[tid] += 1
            rows.setdefault(tid, s)
            if tid not in pset and count[tid] == 1:
                fail("P3", "unplanned", task_id=tid)
        for tid in planned:
            if count[tid] == 0:
                fail("P3", "missing", task_id=tid, unit=task_unit.get(tid))
            elif count[tid] > 1:
                fail("P3", "duplicate", task_id=tid, unit=task_unit.get(tid), count=count[tid])
        if "structural" in res_d:                                     # 구조 사건 ↔ 행의 부분 기록 (빠진 키는 P2 가 적는다)
            for item, tid, val in _partial_fails(res_d["structural"], rows, {t.get("task_id"): t for t in tasks}):
                fail("P3", item, task_id=tid, unit=task_unit.get(tid), **val)
        # P4 최종 반환 재검증 — 모든 COMPLETED (받은 때와 무관)
        time_ok = {}
        for s in states:
            if not isinstance(s, dict) or s.get("state") != "COMPLETED":
                continue
            tid = s.get("task_id")
            u = task_unit.get(tid) if _hashable(tid) else None
            items, tok = _p4_items(s, now)
            for item, val in items:
                fail("P4", item, task_id=tid, unit=u, **val)
            if _hashable(tid):
                time_ok[tid] = time_ok.get(tid, True) and tok
        # P5 unit 900 s — 행의 t_end 로
        unit_tids = {}
        for t in tasks:
            unit_tids.setdefault(t.get("unit"), []).append(t.get("task_id"))
        verdicts, p5_basis = {}, {}
        for u in order:
            verdict, info = self._p5(u, unit_tids[u], count, rows, time_ok, now, rule)
            if verdict in ("EXCEEDED_900", "UNDETERMINED"):
                fail("P5", verdict, unit=u, **info)
            p4_ok = not any(f["check"] == "P4" and f["unit"] == u for f in fails)
            verdicts[u] = {"p4_ok": p4_ok, "p5": verdict}
            p5_basis[u] = {"verdict": verdict, "basis": info}
        # P6 용량 — 확인 ① wave 안 표본 (감시의 디스크 표본 초과 사유 · 표본 원근거 — 최초 사유는 supervise 의 것 그대로) · 확인 ② 반환 뒤 재측정
        c1 = _check1_disk(sup_stop, res_d.get("samples"), limits)
        if c1["by_reason"] or c1["samples_over"]:
            fail("P6", "check_1_in_wave_sample", check_point="①", reason=sup_stop, **c1)
        ds = self.disk_sample if self.disk_sample is not None else mon.disk_sample
        p6 = None
        try:
            new, free = ds(self.out_roots, self.free_path)
        except Exception as e:  # noqa: BLE001 — 재측정 실패도 용량 확인 실패
            fail("P6", "sample_error", error=f"{type(e).__name__}: {e}"[:300])
        else:
            p6 = {"new": new, "free": free}
            if not (_finite(new) and _finite(free)):
                fail("P6", "sample_form", new=new, free=free)
            else:
                if new > limits["disk_new"]:
                    fail("P6", "disk_new", new=new, limit=limits["disk_new"])
                if free < limits["disk_free"]:
                    fail("P6", "disk_free", free=free, limit=limits["disk_free"])
        # 최초 사유 — supervise 의 global_stop 그대로 · 없으면 순서상 첫 실패
        first = sup_stop
        if first is None and fails:
            first = (POST_PREFIX + _describe(_first_fail(fails)) + f" · wave {wave} 실패 {len(fails)} 건")[:400]
        line = {"wave": wave, "supervise_called": True, "reason": None, **ident, "limits": limits,
                **{k: res_d[k] for k in SUPERVISOR_KEYS if k in res_d}, "post_checks": fails, "units": verdicts,
                "global_stop_returned": first, "t_return": t_ret}
        ok, err = self._write_line(line)                              # P2 — 그 wave 의 한 줄 (P1–P6 판정을 담아 마지막에)
        if not ok:
            fail("P2", "supervisor_line", error=err)
            self._line_errors.append({"wave": wave, "error": err})   # END_RECORD · OPERATION 의 줄 쓰기 실패 목록에도
            if sup_stop is None:
                first = (POST_PREFIX + _describe(_first_fail(fails)) + f" · wave {wave} 실패 {len(fails)} 건")[:400]
        if first is not None and self._persistent is None:            # 지속 전역 중지
            self._persistent = first
        self._post_checks.extend(fails)
        self._units.update(verdicts)
        rule_rec = rule.record()
        self._rules.append(rule_rec)
        self._wave_rules.append({"wave": wave, "supervise_called": True, "stop_rule": rule_rec,
                                 "p4_failures": [f for f in fails if f["check"] == "P4"], "p5_units": p5_basis})
        self._waves.append({"wave": wave, "supervise_called": True, "reason": None, "first_unit": ident["first_unit"],
                            "task_ids": ident["task_ids"], "n_tasks": ident["n_tasks"], "t0": now, "t0_utc": ident["t0_utc"],
                            "remaining": remaining, "t_return": t_ret, "global_stop_supervise": sup_stop, "global_stop_returned": first,
                            "n_post_checks": len(fails), "line_ok": ok, "line_error": err,
                            "resources": _resources(res_d.get("samples"), p6)})
        return {"states": raw_states if isinstance(raw_states, list) else [], "global_stop": first}

    def planned_tasks(self) -> list:
        """지금까지 받은 계획 task 전부 (호출 순 · 사본) — `row_integrity_a` 의 기준."""
        return copy.deepcopy(self._planned)

    def record(self) -> dict:
        """{"calls" (runner_a 호출 수), "supervise_calls", "supervisor_lines" (SUPERVISOR_A.jsonl 의 줄 수 — 다시 읽어 센다), "persistent_stop"
        (str 또는 None), "post_checks" (모든 wave), "units" ({unit: {"p4_ok": bool, "p5": UNIT_VERDICTS 의 하나}}), "waves", "rules" (wave 마다
        StopRule_A.record()), "ok", "problems"}. ok = P1 · P2 · P3 · P4 · P6 실패 0 · P5 UNDETERMINED 0 · supervisor_lines == calls · supervise 예외
        0 · StopRule_A 내부 예외 0 (c 재검토 D2) (EXCEEDED_900 은 실험상 중지 — ok 를 바꾸지 않는다). problems = ok 가 false 인 이유 (문자열).
        (c 더함: "supervise_errors" · "line_errors" (모든 경로의 줄 쓰기 실패) · "wave_rules" (runner_a 호출마다 {"wave", "supervise_called",
        "stop_rule" (StopRule_A.record() 또는 None), "p4_failures" (그 wave 의 P4 항목), "p5_units" ({unit: {"verdict", "basis"}})} — RULE_A.json).)"""
        lines = self._count_lines()
        fails = self._post_checks
        bad = Counter(f["check"] for f in fails if f["check"] in ("P1", "P2", "P3", "P4", "P6"))
        undet = [f for f in fails if f["check"] == "P5" and (f.get("value") or {}).get("item") == "UNDETERMINED"]
        problems = [f"{c} 실패 {bad[c]} 건" for c in ("P1", "P2", "P3", "P4", "P6") if bad[c]]
        if undet:
            problems.append(f"P5 UNDETERMINED {len(undet)} unit — {[f.get('unit') for f in undet][:5]}")
        if lines != self._calls:
            problems.append(f"SUPERVISOR_A 줄 수 {lines} ≠ runner_a 호출 수 {self._calls}")
        if self._line_errors:
            problems.append(f"SUPERVISOR_A 줄 쓰기 실패 {len(self._line_errors)} 회 — {self._line_errors[0]['error']}")
        if self._errors:
            problems.append(f"supervise 예외 {len(self._errors)} 회 — {self._errors[0]['error']}")
        # c 재검토 D2 (fail-closed): StopRule_A 안의 예외는 사유로 바뀌어 중지되지만 (예외를 던지지 않는다) 그 wave 의 규칙 판정을 믿을 수 없다 →
        # 실행 유효성 false (runner_a 이유). 규칙 기록 (wave 마다 StopRule_A.record()) 의 "errors" 를 센다.
        rule_errs = [e for r in self._rules if isinstance(r, dict) for e in (r.get("errors") or [])]
        if rule_errs:
            problems.append(f"StopRule_A 내부 예외 {len(rule_errs)} 회 — {rule_errs[0]}"[:400])
        return {"calls": self._calls, "supervise_calls": self._supervise_calls, "supervisor_lines": lines, "persistent_stop": self._persistent,
                "post_checks": copy.deepcopy(fails), "units": {u: dict(v) for u, v in self._units.items()},
                "waves": copy.deepcopy(self._waves), "rules": copy.deepcopy(self._rules), "ok": not problems, "problems": problems,
                "supervise_errors": copy.deepcopy(self._errors), "line_errors": copy.deepcopy(self._line_errors),
                "wave_rules": copy.deepcopy(self._wave_rules)}


# ---------------------------------------------------------------- 행 무결성 · 수 · 경고 집계 (§5-1 · §3 I3 · T06 · T07 · T08 · T11)
def _completed_errors(r, task) -> list:
    """COMPLETED 행의 필수 필드 (§5-1 · N4) · 계획값 대조 (task 가 있을 때) → [(kind, detail)]."""
    errs = []
    for k in ("run_id", "unit", "x0", "witness") + tuple(h.WARN_FIELDS):
        if k not in r:
            errs.append(("field", f"COMPLETED 필수 필드 {k} 없음"))
    term = r.get("termination")
    n = r.get("n_eval")
    if not (isinstance(term, str) and term in _TERMINATIONS):
        errs.append(("field", f"termination {term!r} ∉ {{converged, budget, solver_error}}"))
    elif term == "solver_error":
        if not (_is_int(n) and n >= 0):
            errs.append(("field", f"solver_error 의 n_eval {n!r} — bool 아닌 int ≥ 0 이 아니다"))
    elif not (_is_int(n) and n > 0):
        errs.append(("field", f"{term} 의 n_eval {n!r} — bool 아닌 양의 int 가 아니다"))
    w = r.get("wall")
    if not (_finite(w) and w >= 0):
        errs.append(("field", f"wall {w!r} — 유한 비음수가 아니다"))
    ts, te = r.get("t_start"), r.get("t_end")
    if not (_finite(ts) and _finite(te)):
        errs.append(("field", f"t_start {ts!r} · t_end {te!r} — 유한이 아니다"))
    elif ts > te:
        errs.append(("field", f"t_start {ts!r} > t_end {te!r}"))
    elif not (_finite(w) and w == te - ts):
        errs.append(("field", f"wall {w!r} ≠ t_end − t_start {te - ts!r}"))
    if task is not None:
        if "run_id" in r and not (_is_int(r["run_id"]) and r["run_id"] == task.get("run_id")):
            errs.append(("run_id_mismatch", f"run_id {r['run_id']!r} ≠ 계획 {task.get('run_id')!r}"))
        if "x0" in r:
            try:
                xs = [float(v) for v in r["x0"]]
                want = [float(v) for v in task.get("x0")]
            except (TypeError, ValueError, OverflowError) as e:   # OverflowError — float 로 못 바꾸는 큰 int
                errs.append(("field", f"x0 형식 {type(e).__name__}: {e}"))
            else:
                if xs != want:
                    errs.append(("x0_mismatch", "x0 가 계획 (봉인 배열) 과 다르다"))
        errs += _start_errors(r, task)
    return errs


def _start_errors(r, task) -> list:
    """실제 시작점 · 받은 옵션 (옵션 v2 요청서 v6 §4-5) — 완료 행과 돌려받은 부분 기록 → [(kind, detail)].
    "start_mismatch" — 예측 다섯 칸이 없음 · 형이 다름 · 계획의 `x0` 와 그 영역의 상자로 다시 계산한 값과 다름 · 첫 인자가 예측과 다름 (정확 일치) ·
    "start_unobserved" — 평가가 있었는데 첫 인자가 없거나 온전한 점이 아니거나 까닭이 적혀 있음 / 평가가 없었는데 첫 인자가 있거나 까닭이 없음 ·
    "options_mismatch" — 받은 옵션이 이 세대의 것이 아님. 값은 `==` 로 견주고 (0.0 = −0.0), 형은 따로 본다 (True 를 1.0 으로 받지 않는다)."""
    if not isinstance(r, dict):
        return [("start_mismatch", f"부분 기록이 dict 가 아니다 ({type(r).__name__})")]
    errs = []
    if r.get("options_received") != {k: repr(v) for k, v in h.OPTIONS.items()}:
        errs.append(("options_mismatch", f"받은 옵션이 {h.OPTIONS_GEN} 의 값과 다르다: {_brief(r.get('options_received'))}"))
    try:
        lo, hi = h.region_bounds(task["region"])
        want = h.predict_start(task["x0"], lo, hi, radius=h.OPTIONS["initial_tr_radius"], scale=h.OPTIONS["scale"])
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        return errs + [("start_mismatch", f"계획의 시작점으로 예측하지 못한다 — {type(e).__name__}: {e}")]
    n = len(want["x_base"])
    typed = (_all_of(r.get("x_base"), float, n) and _all_of(r.get("start_moved"), bool, n) and type(r.get("start_moved_any")) is bool
             and _all_of(r.get("start_fixed"), int) and _all_of(r.get("start_projected"), int))
    if not typed or any(r[k] != v for k, v in want.items()):
        errs.append(("start_mismatch", "예측 다섯 칸이 없거나 형이 다르거나 다시 계산한 값과 다르다"))
    first, note, calls = r.get("x_first"), r.get("x_first_note"), r.get("n_eval", 0)
    if _is_int(calls) and calls == 0:
        if first is not None or not (isinstance(note, str) and note):
            errs.append(("start_unobserved", "평가가 없었는데 첫 인자가 있거나 까닭이 없다"))
    elif not (_all_of(first, float, n) and all(math.isfinite(v) for v in first)) or note is not None or "x_first_note" not in r:
        errs.append(("start_unobserved", "평가가 있었는데 첫 인자가 없거나 온전한 점이 아니거나 까닭이 적혀 있다"))
    elif first != want["x_base"]:
        errs.append(("start_mismatch", "첫 인자가 예측과 다르다"))
    return errs


def row_integrity_a(store, planned_tasks) -> dict:
    """ROW_INTEGRITY_A (§5-1 · N7 · C2) — run unit (store["phase_a"] 에 있고 not_run 이 아닌 unit) 마다 계획 task 집합 (planned_tasks 의 task_id →
    run_id · unit · x0 · worker) 을 기준으로. store 와 행은 고치지 않는다 (STORE_A 는 원문).
    구조적 행 오류 {"kind", "task_id", "detail"} — kind ∈ "missing" (계획 task 의 행 없음) · "duplicate" (같은 task_id 가 둘 이상 — 넘는 것마다) ·
    "unplanned" (그 unit 의 계획 밖 task_id) · "unit_mismatch" (원행에 `unit` 이 있는데 계획 unit 과 다름 — 상태와 무관하게 먼저 비교 ·
    계획값으로 덮어쓰지 않는다) · "run_id_mismatch" · "x0_mismatch" (COMPLETED — 계획값 · 봉인 배열과 같은 비교) · "field" (상태별 필수 필드 —
    COMPLETED: run_id · unit · x0 · termination ∈ {converged, budget, solver_error} · n_eval (converged / budget = bool 아닌 양의 int · solver_error
    = bool 아닌 int ≥ 0) · wall (유한 비음수) · t_start · t_end (유한 · t_start ≤ t_end · wall == t_end − t_start) · witness · `h.WARN_FIELDS` 여섯 /
    STARTED_INTERRUPTED: task_id · interrupt_reason / NOT_STARTED: task_id · interrupt_reason / 그 밖 상태).
    `unit` 이 없는 미완 행은 계획 unit 으로 분류만 한다 (오류 아님). 필드가 바른 NOT_STARTED · STARTED_INTERRUPTED = 정당한 미완.
    반환 {"ok": 모든 run unit 의 integrity_ok, "units": {unit: {"integrity_ok", "n_rows", "n_planned", "structural": [오류 …],
    "legit_incomplete": [task_id …], "start": {수 여섯}}}} — `phase_a_complete` 의 false 나 그 사유 문자열만으로 구조 오류를 판정하지 않는다.
    옵션 v2 (요청서 v6 §4-5): 완료 행과 돌려받은 부분 기록의 시작점 · 옵션 오류 셋 (`_start_errors`) 을 더 보고, 거기 걸리지 않은 것을 "start" 에 센다 —
    checked (예측과 맞는 완료 행) · observed (그 가운데 첫 인자까지 본 것) · unobserved (평가 수 0 인 것) · partials (돌려받은 부분 기록) ·
    partials_unobserved (그 가운데 평가 수 0 인 것) · not_returned (시작했지만 부분 기록이 돌아오지 않은 행 — 볼 값이 없다 · AD5)."""
    plan, by_unit = {}, {}
    for t in planned_tasks or []:
        tid = t.get("task_id") if isinstance(t, dict) else None
        if not _hashable(tid) or tid in plan:
            continue
        plan[tid] = t
        by_unit.setdefault(t.get("unit"), []).append(tid)
    phase_a, not_run = store.get("phase_a") or {}, store.get("not_run") or {}
    units = {}
    for u in [u for u in phase_a if u not in not_run]:
        rows = phase_a[u] if isinstance(phase_a[u], list) else []
        pids = by_unit.get(u, [])
        pset = set(pids)
        errs, legit, count = [], [], Counter()
        start = dict.fromkeys(("checked", "observed", "unobserved", "partials", "partials_unobserved", "not_returned"), 0)
        if not isinstance(phase_a[u], list):
            errs.append({"kind": "field", "task_id": None, "detail": f"행 목록이 list 가 아니다 ({type(phase_a[u]).__name__})"})
        for r in rows:
            if not isinstance(r, dict):
                errs.append({"kind": "field", "task_id": None, "detail": f"행이 dict 가 아니다 ({type(r).__name__})"})
                continue
            tid = r.get("task_id")
            if not _hashable(tid):
                errs.append({"kind": "field", "task_id": None, "detail": f"task_id {tid!r} 형"})
                continue
            count[tid] += 1
            row_errs = []
            planned_here = tid in pset
            if not planned_here:
                row_errs.append(("unplanned", f"task {tid!r} 는 unit {u} 의 계획 밖"))
            elif count[tid] > 1:
                row_errs.append(("duplicate", f"task {tid!r} 의 {count[tid]} 번째 행"))
            if planned_here and "unit" in r and r["unit"] != u:          # 상태와 무관하게 먼저 · 원행은 그대로
                row_errs.append(("unit_mismatch", f"원행 unit {r['unit']!r} ≠ 계획 {u!r}"))
            state = r.get("state")
            if state == "COMPLETED":
                row_errs += _completed_errors(r, plan.get(tid) if planned_here else None)
            elif state in ("STARTED_INTERRUPTED", "NOT_STARTED"):
                if not (isinstance(r.get("interrupt_reason"), str) and r["interrupt_reason"]):
                    row_errs.append(("field", f"{state} 의 interrupt_reason {r.get('interrupt_reason')!r}"))
                if planned_here and "structural_partial" in r:
                    row_errs += _start_errors(r["structural_partial"], plan[tid])
            else:
                row_errs.append(("field", f"상태 {state!r} ∉ {{COMPLETED, STARTED_INTERRUPTED, NOT_STARTED}}"))
            errs += [{"kind": k, "task_id": tid, "detail": d} for k, d in row_errs]
            seen = r if state == "COMPLETED" else r.get("structural_partial")
            if planned_here and state == "STARTED_INTERRUPTED" and "structural_partial" not in r:
                start["not_returned"] += 1
            elif planned_here and isinstance(seen, dict) and not any(k in _START_KINDS for k, _ in row_errs):
                called = seen.get("x_first") is not None
                for k in (("checked", "observed" if called else "unobserved") if state == "COMPLETED"
                          else ("partials",) if called else ("partials", "partials_unobserved")):
                    start[k] += 1
            if not row_errs and state in ("STARTED_INTERRUPTED", "NOT_STARTED"):
                legit.append(tid)
        for tid in pids:
            if count[tid] == 0:
                errs.append({"kind": "missing", "task_id": tid, "detail": f"계획 task {tid!r} 의 행 없음"})
        units[u] = {"integrity_ok": not errs, "n_rows": len(rows), "n_planned": len(pids), "structural": errs, "legit_incomplete": legit,
                    "start": start}
    return {"ok": all(v["integrity_ok"] for v in units.values()), "units": units}


def counts_a(store) -> dict:
    """COUNTS (§5-1 수 · 범위안 v2 §3-2) — {"plan_counts": `hb.plan_counts(store)` 그대로, "not_run": {unit: {"category", "reason"}} (정당한 미실행 —
    ENDPOINT_GATE · JD_EMPTY_MASK · RHO_PRECONDITION · 이유와 함께 · 오류가 아니다), "identities": {"units": planned_units = run_units + Σ not_run +
    |unaccounted_units| 그리고 run_units = Σ unit_classes, "runs": planned_runs = Σ run_states + row_count_mismatch + not_run_runs +
    unaccounted_runs}}. 9,856 · 7,040 을 반환해야 할 수로 쓰지 않는다."""
    pc = hb.plan_counts(store)
    pa = pc["phase_a"]
    nr = store.get("not_run") or {}
    not_run = {u: {"category": nr[u].get("category"), "reason": nr[u].get("reason")} for u in store.get("planned_units") or [] if u in nr}
    units_ok = (pa["planned_units"] == pa["run_units"] + sum(pa["not_run"].values()) + len(pa["unaccounted_units"])
                and pa["run_units"] == sum(pa["unit_classes"].values()))
    runs_ok = pa["planned_runs"] == sum(pa["run_states"].values()) + pa["row_count_mismatch"] + pa["not_run_runs"] + pa["unaccounted_runs"]
    return {"plan_counts": pc, "not_run": not_run, "identities": {"units": bool(units_ok), "runs": bool(runs_ok)}}


def warnings_summary_a(rows) -> dict:
    """run-a 의 집계 WARNINGS.json (§3 I3) — 범위 = 행마다 저장된 키 (≤ 20) 에서 관측한 키 (재평가 경고 · 잘려 합쳐진 원문은 모른다).
    행 순서 · 행 안의 저장 순서대로 처음 본 고유 키를 `WARN_AGG_MAX_KEYS` 개까지 보관 · 그 뒤의 새 키는 `keys_overflow` 로만 센다.
    반환 {"scope" ("행마다 저장된 키 …" 문구), "keys" ({키: 그 키가 나온 행 수} · ≤ 50), "keys_overflow" (보관하지 못한 키 수),
    "distinct_truncated_keys" ({"label": `WARN_DISTINCT_LABEL`, "value": 보관 키 수 + keys_overflow}), "rows_inexact" (warnings_distinct_exact
    false 인 행 수), "n_truncated_sum", "n_total_sum", "reeval_warnings": `WARN_REEVAL_NOTE`} — 원문 고유 수 · 전체 경고의 유형별 수로 쓰지 않는다."""
    kept, overflow = {}, set()
    inexact = trunc = total = 0
    for r in rows or []:
        if not isinstance(r, dict):
            continue
        ws = r.get("warnings")
        if isinstance(ws, (list, tuple)):
            for k in dict.fromkeys(w for w in ws if isinstance(w, str)):     # 행 안 저장 순서 · 행마다 한 번
                if k in kept:
                    kept[k] += 1
                elif k in overflow:
                    continue
                elif len(kept) < WARN_AGG_MAX_KEYS:
                    kept[k] = 1
                else:
                    overflow.add(k)                                          # 보관하지 못한 키 — 고유 수만 센다
        if r.get("warnings_distinct_exact") is False:
            inexact += 1
        if _is_int(r.get("warnings_n_truncated")):
            trunc += r["warnings_n_truncated"]
        if _is_int(r.get("warnings_n_total")):
            total += r["warnings_n_total"]
    return {"scope": "행마다 저장된 키 (≤ 20) 에서 관측한 키 — 재평가 경고 · 잘려 합쳐진 원문은 모른다 · 원문 고유 수나 전체 경고의 유형별 수가 아니다",
            "max_keys": WARN_AGG_MAX_KEYS, "keys": kept, "keys_overflow": len(overflow),
            "distinct_truncated_keys": {"label": WARN_DISTINCT_LABEL, "value": len(kept) + len(overflow)},
            "rows_inexact": inexact, "n_truncated_sum": trunc, "n_total_sum": total, "reeval_warnings": WARN_REEVAL_NOTE}


# ---------------------------------------------------------------- STORE_A — 한 번의 공통 최종 게시 (§3 I2 · C1 · T13)
def publish_store_a(out_dir, store, *, integrity, options) -> dict:
    """`out_dir/STORE_A.json` = {"schema", store 의 `STORE_A_KEYS`, "row_integrity": integrity, "options": 시작할 때의 옵션 확인 (`options_meta_a`)}
    의 JSON 사본. 임시 파일에 쓰고 sha 를 잰 뒤 배타
    이름 바꾸기 (대상이 있으면 실패 — 덮어쓰지 않는다). 시도는 한 번 — 재시도 없음 · 예외를 올리지 않는다.
    반환 성공 {"ok": True, "path", "sha256" (게시한 바이트), "bytes", "error": None} · 실패 {"ok": False, "path", "sha256": None, "error": 문자열}.
    run-a 는 `finally` 에서 이 모듈 함수를 정확히 한 번 부르고 반환을 END_RECORD.store_publish 에 넣는다 (실패 = 실행 유효성 false)."""
    out_dir = Path(out_dir)
    target = out_dir / STORE_A_NAME
    tmp = out_dir / f"{STORE_A_NAME}.{os.getpid()}.tmp"
    created = False
    try:
        data = _dumpb({"schema": STORE_A_SCHEMA, **{k: store[k] for k in STORE_A_KEYS}, "row_integrity": integrity, "options": options})
        sha = _sha(data)
        with open(tmp, "xb") as f:
            created = True
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if tmp.read_bytes() != data:
            raise OSError("임시 파일을 다시 읽은 바이트가 쓴 것과 다르다")
        os.link(tmp, target)                    # 배타 이름 바꾸기 — 대상이 있으면 FileExistsError (덮어쓰지 않는다)
    except Exception as e:  # noqa: BLE001 — 예외를 올리지 않는다 (시도 한 번 · 재시도 없음)
        return {"ok": False, "path": str(target), "sha256": None, "error": f"{type(e).__name__}: {e}"[:400]}
    finally:
        if created:
            try:
                tmp.unlink()
            except OSError:
                pass
    return {"ok": True, "path": str(target), "sha256": sha, "bytes": len(data), "error": None}


def load_store_a(path, sha256) -> dict:
    """STORE_A 읽기 — 바이트 sha256 = 인자일 때만 JSON 객체를 돌려준다 (다르면 · JSON 객체가 아니면 · 스키마가 지금 것이 아니면 C4AStop — 옵션이
    적히지 않은 v1 은 읽지 않는다)."""
    b = _read_bytes(path, "STORE_A")
    if _sha(b) != sha256:
        raise C4AStop(f"STORE_A sha256 {_sha(b)} ≠ 인자 {sha256}")
    doc = _json_obj(b, "STORE_A")
    if doc.get("schema") != STORE_A_SCHEMA:
        raise C4AStop(f"STORE_A 스키마 {doc.get('schema')!r} ≠ {STORE_A_SCHEMA}")
    return doc


# ---------------------------------------------------------------- 판정 — 실행 유효성 · 인계 (§5-1 · T06 · T10 · T13 · T14 · T17 · T18)
def validity_a(*, pre, integrity, counts, store_publish, records, runner, timing) -> dict:
    """실행 유효성 (실험 결과와 따로) — 모두 참일 때만 {"valid": True, "reasons": []}. 하나라도 아니면 valid False 와 이유 (아래 머리로 시작):
    "사전 대조" (pre["ok"] — 승인 기록 · 결속 블록 · 소스 · 입력) · "ROW_INTEGRITY_A" (integrity["ok"]) · "COUNTS" (counts 의 unaccounted_units == []
    · unaccounted_runs == 0 · row_count_mismatch == 0 — counts = plan_counts 의 phase_a) · "STORE_A" (store_publish["ok"]) · "기록" (records 의
    file_set_ok · record_state == "COMPLETE") · "runner_a" (runner["ok"] — RunnerA.record()) · "D_clean" (timing 의 t_rec0 ≤ D_clean)."""
    pre, integrity, counts = pre or {}, integrity or {}, counts or {}
    store_publish, records, runner, timing = store_publish or {}, records or {}, runner or {}, timing or {}
    reasons = []
    if pre.get("ok") is not True:
        reasons.append(("사전 대조 — " + ("; ".join(str(p) for p in (pre.get("problems") or [])) or "ok 가 아니다"))[:600])
    if integrity.get("ok") is not True:
        bad = [u for u, v in (integrity.get("units") or {}).items() if not (v or {}).get("integrity_ok")]
        reasons.append(f"ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit {bad[:10]} (전체 {len(bad)})"[:600])
    ua, ur, rm = counts.get("unaccounted_units"), counts.get("unaccounted_runs"), counts.get("row_count_mismatch")
    if not (ua == [] and _is_int(ur) and ur == 0 and _is_int(rm) and rm == 0):
        reasons.append(f"COUNTS — unaccounted_units {ua} · unaccounted_runs {ur} · row_count_mismatch {rm}"[:600])
    if store_publish.get("ok") is not True:
        reasons.append(f"STORE_A — 게시 실패 (재시도 없음): {store_publish.get('error')}"[:600])
    if not (records.get("file_set_ok") is True and records.get("record_state") == "COMPLETE"):
        reasons.append(f"기록 — file_set_ok {records.get('file_set_ok')} · record_state {records.get('record_state')}"[:600])
    if runner.get("ok") is not True:
        reasons.append(("runner_a — " + ("; ".join(str(p) for p in (runner.get("problems") or [])) or "ok 가 아니다"))[:600])
    t_rec0, d_clean = timing.get("t_rec0"), timing.get("D_clean")
    if not (_finite(t_rec0) and _finite(d_clean) and t_rec0 <= d_clean):
        reasons.append(f"D_clean — 마지막 wave 의 반환 t_rec0 {_n3(t_rec0)} > D_clean {_n3(d_clean)}")
    return {"valid": not reasons, "reasons": reasons}


def handoff_a(*, valid, integrity, store, arrays, runner) -> dict:
    """C4-B 인계 (§5-1) — 실행 유효성 true 일 때만 · 그 안에서 run unit 마다 integrity_ok · `hb.phase_a_complete` true · P4 통과 (runner["units"][u]
    ["p4_ok"]) · P5 WITHIN_900. 반환 {"units": [인계 unit (정렬)], "excluded": {unit: [이유 …]}} — 빠진 unit 은 이유가 남는다 (EXCEEDED_900 ·
    P4 · 무결성 · 미완). valid False 면 units [] (모든 run unit 의 이유에 '실행 유효성 false')."""
    phase_a, not_run = store.get("phase_a") or {}, store.get("not_run") or {}
    run_units = [u for u in phase_a if u not in not_run]
    if valid is not True:
        return {"units": [], "excluded": {u: ["실행 유효성 false — 인계 0"] for u in run_units}}
    iu = (integrity or {}).get("units") or {}
    ru = (runner or {}).get("units") or {}
    units, excluded = [], {}
    for u in run_units:
        why = []
        if (iu.get(u) or {}).get("integrity_ok") is not True:
            why.append("무결성 — ROW_INTEGRITY_A 구조적 행 오류")
        try:
            chk = hb.phase_a_complete(phase_a[u], u, arrays)
        except Exception as e:  # noqa: BLE001 — 대조 실패도 미완으로
            chk = {"complete": False, "reasons": [f"완료 대조 예외 {type(e).__name__}: {e}"[:200]]}
        if chk.get("complete") is not True:
            why.append("미완 — phase_a_complete false: " + "; ".join(str(x) for x in (chk.get("reasons") or [])[:3]))
        r = ru.get(u)
        if not isinstance(r, dict):
            why.append("runner_a 판정 없음 (P4 · P5 기록이 없다)")
        else:
            if r.get("p4_ok") is not True:
                why.append("P4 — 최종 반환 재검증 실패")
            if r.get("p5") != "WITHIN_900":
                why.append(f"P5 {r.get('p5')}")
        if why:
            excluded[u] = why
        else:
            units.append(u)
    return {"units": sorted(units), "excluded": excluded}


# ---------------------------------------------------------------- run-a (§3 I1 · §8)
def _input_files(*, xlsx, util, seal, arrays, e3a_run=E3A_RUN) -> dict:
    """§4-3 입력의 이름 → 경로 (이름 규칙 = INPUT_NAMES + `E3A_<E3a 완료 근거 폴더의 파일 이름>` — 결속 블록 `inputs` 와 같은 이름)."""
    files = {"LFP_Data.xlsx": Path(xlsx), "util_LFP.py": Path(util), "P0_RESULT.json": P0_RESULT,
             "C6_MANIFEST.json": Path(seal) / "MANIFEST.json", "ARRAYS_MANIFEST.json": Path(arrays) / "MANIFEST.json"}
    try:
        names = sorted(p.name for p in Path(e3a_run).iterdir())
    except OSError as e:
        raise C4AStop(f"E3a 완료 근거 폴더 {e3a_run} 를 읽지 못한다: {type(e).__name__}: {e}") from None
    for n in names:
        files[E3A_PREFIX + n] = Path(e3a_run) / n
    return files


def _expected_inputs() -> dict:
    """§4-3 입력의 신뢰 기대값 (커밋된 기록 · 고정 상수 — 실행 요청의 결속 블록과는 따로 대조)."""
    p0 = h.p0
    exp = {"LFP_Data.xlsx": {"sha256": p0.SHA_XLSX, "bytes": p0.SIZE_XLSX}, "util_LFP.py": {"sha256": p0.SHA_UTIL, "bytes": UTIL_BYTES},
           "P0_RESULT.json": {"sha256": P0_RESULT_SHA256}, "C6_MANIFEST.json": {"sha256": SEAL_MANIFEST_SHA256},
           "ARRAYS_MANIFEST.json": {"sha256": ARRAYS_MANIFEST_SHA256}}
    exp.update({E3A_PREFIX + n: {"sha256": s} for n, s in E3A_RUN_FILES.items()})
    return exp


def _bound_frame_path(request_bytes: bytes):
    """요청서의 결속 블록이 적은 FRAME 목록 경로 (느슨히 읽기 — 블록 자체의 대조는 `check_approval_a`). 없으면 None."""
    try:
        blocks, _ = _fenced(request_bytes.decode("utf-8"), "c4a-binding")
        if len(blocks) == 1 and blocks[0] is not None:
            b = json.loads(blocks[0])
            p = b.get("sources_a_frame", {}).get("path") if isinstance(b, dict) and isinstance(b.get("sources_a_frame"), dict) else None
            return p if isinstance(p, str) and p else None
    except (ValueError, RecursionError):                          # UnicodeDecodeError 포함 — 없음으로 (결속 대조가 거부)
        pass
    return None


def _sha_or_none(p):
    try:
        return _sha(Path(p).read_bytes())
    except (OSError, TypeError, ValueError):                      # ValueError — 경로의 NUL 등 (없음 → 결속 대조가 거부)
        return None


def _load_inputs_a(util, xlsx) -> dict:
    """E `load_inputs` (reil_c4e_run.py 415–442) 와 같은 그들 함수 · 같은 인자 — Model 11 · halfcell · 대조용 기록 (그 모듈은 SOURCES_A 밖이라
    import 하지 않고 같은 호출을 둔다)."""
    import numpy as np
    p0 = h.p0
    area = 0.25 * np.pi * 1.2 ** 2
    lfp_mass_12, gr_mass_12 = 13.5 * area, 5.77 * area
    refs, ref_rec = {}, []
    for sheet in p0.SHEETS_REF:
        arr = util.visualize_LFP_data(data_file=str(xlsx), sheet_name=sheet, step_idx=p0.REF_STEP)[p0.REF_CELL]
        refs[sheet] = arr
        ref_rec.append({"sheet": sheet, "kind": "reference", "step_idx": p0.REF_STEP, "cell_idx": p0.REF_CELL,
                        "n_points": int(arr.shape[1]), "V_first": float(arr[1][0]), "V_last": float(arr[1][-1]),
                        "Q_first": float(arr[0][0]), "Q_last": float(arr[0][-1])})
    pe, ne = refs[p0.SHEETS_REF[0]], refs[p0.SHEETS_REF[1]]
    q_pe = pe[0][np.argmin(pe[0]):np.argmax(pe[0])] / lfp_mass_12 * 20.16
    v_pe = pe[1][np.argmin(pe[0]):np.argmax(pe[0])]
    q_ne = ne[0][np.argmin(ne[0]):np.argmax(ne[0])] / gr_mass_12 * 11.4
    v_ne = ne[1][np.argmin(ne[0]):np.argmax(ne[0])]
    models, rows = {}, []
    for i in h.ROWS:
        d = util.visualize_LFP_data(data_file=str(xlsx), sheet_name=p0.SHEETS_ANALYSIS[i], step_idx=p0.STEP_IDX[i], visualize=False)
        m = util.extract_battery_data(data=d, idx=p0.CELL_IDX[i])
        models[i] = m
        rows.append({"row": i, "sheet": p0.SHEETS_ANALYSIS[i], "cell_idx": p0.CELL_IDX[i], "step_idx": p0.STEP_IDX[i],
                     "n_points": int(len(m["Q_exp"])), "V_first": float(m["V_exp"][0]), "V_last": float(m["V_exp"][-1]),
                     "Q_first": float(m["Q_exp"][0]), "Q_exp_max": float(m["Q_exp_max"])})
    return {"models": models, "halfcell": [q_pe, v_pe, q_ne, v_ne], "rows": rows, "references": ref_rec,
            "PE": {"max_q": float(np.max(q_pe.flatten())), "n_q_PE_hc": int(q_pe.size)},
            "NE": {"q_NE_hc_max_record_only": float(np.max(q_ne))}}


def _binding_problems_a(loaded, res) -> list:
    """E `binding_problems` (reil_c4e_run.py 445–472) 와 같은 P0 정확 대조 (float 비트 동일 · 조정 · 재추출 없음)."""
    p0 = h.p0
    probs, ext = [], res.get("extraction") or []
    ana = {e.get("row"): e for e in ext if isinstance(e, dict) and e.get("kind") == "analysis"}
    refs = {e.get("sheet"): e for e in ext if isinstance(e, dict) and e.get("kind") == "reference"}
    if set(ana) != set(h.ROWS) or any(e.get("status") != "OK" for e in ana.values()):
        probs.append(f"P0 분석 기록이 #0–#10 전부 OK 가 아니다: {sorted(ana, key=str)}")
    for r in loaded["rows"]:
        want = ana.get(r["row"]) or {}
        for k in _ROW_KEYS_P0:
            if k not in want or not _same(want[k], r[k]):
                probs.append(f"분석 행 #{r['row']} {k}: 적재 {r[k]!r} ≠ P0 {want.get(k)!r}")
    if set(refs) != set(p0.SHEETS_REF) or any(e.get("status") != "OK" for e in refs.values()):
        probs.append(f"P0 reference 기록이 둘 다 OK 가 아니다: {sorted(refs, key=str)}")
    for r in loaded["references"]:
        want = refs.get(r["sheet"]) or {}
        for k in _REF_KEYS_P0:
            if k not in want or not _same(want[k], r[k]):
                probs.append(f"reference {r['sheet']} {k}: 적재 {r[k]!r} ≠ P0 {want.get(k)!r}")
    mq = res.get("max_q") or {}
    if not _same(mq.get("float"), loaded["PE"]["max_q"]):
        probs.append(f"PE max_q: 적재 {loaded['PE']['max_q']!r} ≠ P0 {mq.get('float')!r}")
    if not _same(mq.get("n_q_PE_hc"), loaded["PE"]["n_q_PE_hc"]):
        probs.append(f"PE n_q_PE_hc: 적재 {loaded['PE']['n_q_PE_hc']!r} ≠ P0 {mq.get('n_q_PE_hc')!r}")
    if not _same(res.get("q_NE_hc_max_record_only"), loaded["NE"]["q_NE_hc_max_record_only"]):
        probs.append(f"NE q_NE_hc_max_record_only: 적재 {loaded['NE']['q_NE_hc_max_record_only']!r} ≠ P0 "
                     f"{res.get('q_NE_hc_max_record_only')!r}")
    return probs


def options_meta_a(seal, options, gen) -> dict:
    """옵션의 확인 (옵션 v2 요청서 v6 §4-5) — 실제로 넘길 옵션 = 그 세대의 표 (이름 여덟 · repr 값) = 봉인의 표. 봉인의 `accepted` · `all_documented` 가
    True 이고, 구현 파일의 이름 집합이 그 세대의 것이고, 읽은 `COBYQA_OPTIONS.json` 이 그 봉인 MANIFEST 의 항목과 같아야 한다. 하나라도 아니면 C4AStop.
    반환 {"generation", "sealed_sha256", "seal_manifest_sha256", "passed"} — HEADER · STORE_A (시작 값) · END_RECORD (끝에서 다시 만든 값) 에 적는다."""
    table = h.prof.GENERATIONS.get(gen) if isinstance(gen, str) else None
    if table is None:
        raise C4AStop(f"모르는 옵션 세대 {gen!r}")
    passed = {k: repr(v) for k, v in sorted(options.items())}
    if passed != {k: repr(v) for k, v in table["options"].items()}:
        raise C4AStop(f"옵션이 세대 {gen} 의 표와 다르다: {passed}")
    man_b, cob_b = (_read_bytes(Path(seal) / n, f"C6 {n}") for n in ("MANIFEST.json", "COBYQA_OPTIONS.json"))
    man, cob, sha = _json_obj(man_b, "C6 MANIFEST.json"), _json_obj(cob_b, "C6 COBYQA_OPTIONS.json"), _sha(cob_b)
    if man.get("COBYQA_OPTIONS.json") != sha:
        raise C4AStop(f"COBYQA_OPTIONS.json 의 sha256 {sha} ≠ 봉인 MANIFEST 의 항목 {man.get('COBYQA_OPTIONS.json')}")
    if cob.get("accepted") is not True or cob.get("all_documented") is not True:
        raise C4AStop(f"C6 옵션 봉인이 받아들여진 것이 아니다 — accepted {cob.get('accepted')!r} · all_documented {cob.get('all_documented')!r}")
    bad = h.c5.check_options(cob.get("options") if isinstance(cob.get("options"), dict) else {}, options)
    if bad:
        raise C4AStop(f"옵션이 C6 봉인과 다르다: {bad}")
    impl = cob.get("implementation_files_sha256")
    names = sorted(PurePosixPath(k).name for k in impl) if isinstance(impl, dict) else None
    if names != sorted(table["impl"]):
        raise C4AStop(f"봉인의 구현 파일 이름 {names} ≠ 세대 {gen} 의 {sorted(table['impl'])}")
    return {"generation": gen, "sealed_sha256": sha, "seal_manifest_sha256": _sha(man_b), "passed": passed}


def prepare_a(*, venv, seal, seal_manifest_sha256, arrays, xlsx, util_path, sources, sources_sha256, execution_request,
              execution_request_sha256, approval_section, work, evidence, out, t_a0, clock=time.monotonic) -> dict:
    """run-a 준비 (§3 I1 — 이 순서 · 앞에서 어긋나면 C4AStop · 뒤 단계 0): 실행 승인 결속 (`check_approval_a`) → 소스 목록 (`load_sources_a`) →
    환경 identity → 입력 결속 (`input_binding_a` · `check_arrays_a`) → 출력 폴더 새로 → util 적재 → 행별 Model · halfcell → 옵션 (C6
    COBYQA_OPTIONS.json 바이트) → 게이트 (`gates_a` · `check_gates_a`) → 배열. 반환 prep (`execute_a` 의 입력 — 키는 execute_a 참조)."""
    c5, e3a, p0 = h.c5, h.e3a, h.p0
    seal, arrays, xlsx, util_path = Path(seal), Path(arrays), Path(xlsx), Path(util_path)
    sources, request, work, evidence, out = Path(sources), Path(execution_request), Path(work), Path(evidence), Path(out)
    # 0. 고정 인자 · 경로 경계 (쓰기 0)
    if seal_manifest_sha256 != SEAL_MANIFEST_SHA256:
        raise C4AStop(f"C6 봉인 MANIFEST sha256 인자 {seal_manifest_sha256} ≠ 결속 정정의 고정값 {SEAL_MANIFEST_SHA256}")
    if xlsx.name != "LFP_Data.xlsx" or util_path.name != "util_LFP.py" or xlsx.parent != util_path.parent:
        raise C4AStop(f"자료 인자는 한 자료 폴더의 LFP_Data.xlsx · util_LFP.py 다: {xlsx} · {util_path}")
    for name, p in (("xlsx", xlsx), ("util", util_path)):
        try:
            inside = mon.owned(p.resolve(), [REPO.resolve()])
        except (OSError, RuntimeError, ValueError) as e:          # 경로 풀기 실패도 시작 전 거부 (fail-closed)
            raise C4AStop(f"{name} 경로 {p} 를 풀지 못한다: {type(e).__name__}: {e}") from None
        if inside:
            raise C4AStop(f"{name} 경로가 저장소 안이다: {p} — 원자료는 저장소 밖에서만 읽는다")
    if out != evidence / "run":
        raise C4AStop(f"출력 폴더 {out} ≠ 증거 폴더/run ({evidence / 'run'}) — 확인 ④ 의 같은 루트")
    # 1. 소비값 측정 (승인 결속의 입력 — 대조는 다음 단계들)
    files = _input_files(xlsx=xlsx, util=util_path, seal=seal, arrays=arrays)
    measured, _ = _binding_table(files, {})
    req_b = _read_bytes(request, "실행 요청서")
    frame_path = _bound_frame_path(req_b)
    consumed = {"approval_scope": APPROVAL_SCOPE, "sources_a": {"path": str(sources), "sha256": _sha_or_none(sources)},
                "sources_a_frame": {"path": frame_path, "sha256": _sha_or_none(frame_path) if frame_path else None},
                "inputs": {n: {"sha256": r["sha256"], "bytes": r["bytes"]} for n, r in measured.items()},
                "limits_a": dict(LIMITS_A), "times_s": dict(TIMES_S), "n_workers": N_WORKERS, "tick_s": TICK_S, "disk_every_s": DISK_EVERY_S,
                "paths": {"work": str(work), "data": str(xlsx.parent), "evidence": str(evidence)}}
    # 2. 실행 승인 결속
    approval = check_approval_a(ledger=LEDGER, section=approval_section, request=request, request_sha256=execution_request_sha256,
                                consumed=consumed)
    # 3. 소스 목록
    src = load_sources_a(sources, sources_sha256)
    # 4. 환경 identity
    try:
        ident = e3a.identity(venv=venv, seal=seal, manifest_sha256=seal_manifest_sha256, gen=h.OPTIONS_GEN)
    except Exception as e:  # noqa: BLE001 — 식별 중 읽기 · 경로 예외도 시작 전 거부
        raise C4AStop(f"환경 identity 예외: {type(e).__name__}: {e}"[:600]) from None
    if not isinstance(ident, dict) or not ident.get("ok"):
        raise _stop(f"환경 identity 실패: {ident.get('problems') if isinstance(ident, dict) else repr(ident)[:300]}", ident)
    # 5. 입력 결속 (+ 소스 — 끝 식별 재해시의 같은 표) · 배열 결속
    files_all = {**files, **{rel: BMS / rel for rel in SOURCES_A_RELPATHS}}
    expected_all = {**_expected_inputs(), **src}
    id_start = input_binding_a(files_all, expected_all)
    arr = check_arrays_a(arrays, arrays_manifest_sha256=ARRAYS_MANIFEST_SHA256, seal=seal, seal_manifest_sha256=seal_manifest_sha256)
    # 6. 출력 폴더 새로
    try:
        if out.exists() or out.is_symlink():
            raise C4AStop(f"출력 폴더가 이미 있다: {out} — 새로 만든다 (덮어쓰기 · 재사용 없음)")
        if not evidence.is_dir():
            raise C4AStop(f"증거 폴더가 없다: {evidence}")
        out.mkdir()
    except OSError as e:                                          # 확인 · 만들기의 OS 예외도 시작 전 거부
        raise C4AStop(f"출력 폴더 {out} 를 새로 만들지 못한다: {type(e).__name__}: {e}") from None
    # 7. util 적재 (sha · AST 최상위 검사 뒤)
    try:
        util, uf = c5.load_util(util_path, p0.SHA_UTIL)
    except c5.GlobalStop as e:
        raise C4AStop(f"util 적재 거부: {e}") from None
    except Exception as e:  # noqa: BLE001 — 경로 · 읽기 · 적재 예외도 시작 전 거부 (fail-closed)
        raise C4AStop(f"util 적재 실패: {type(e).__name__}: {e}"[:600]) from None
    # 8. 행별 Model · halfcell — P0 기록과 정확 대조
    p0_doc = _json_obj(_read_bytes(P0_RESULT, "P0 기록"), "P0 기록")
    try:
        loaded = _load_inputs_a(util, xlsx)
        probs = _binding_problems_a(loaded, p0_doc)
    except Exception as e:  # noqa: BLE001 — 자료 읽기 · 대조 예외도 시작 전 거부 (optimizer 0)
        raise C4AStop(f"자료 적재 · P0 대조 실패: {type(e).__name__}: {e}"[:600]) from None
    if probs:
        raise C4AStop("P0 적재 대조 불일치 — optimizer 를 부르지 않는다: " + "; ".join(probs[:20]))
    # 9. 옵션 (세대의 표 ↔ C6 COBYQA_OPTIONS.json 의 표 ↔ 실제 전달)
    options = dict(h.OPTIONS)
    meta = options_meta_a(seal, options, h.OPTIONS_GEN)
    maxfev = options.get("maxfev")
    if not _is_int(maxfev) or maxfev < 1:
        raise C4AStop(f"옵션 maxfev {maxfev!r} 가 양의 int 가 아니다")
    # 10. 게이트 (int 키)
    gates = gates_a(p0_doc)
    check_gates_a(gates)
    # 11. 배열 (고정 MANIFEST)
    try:
        phase_a = h.load_phase_a_arrays(arrays)
    except (HStop, e3a.E3aStop) as e:
        raise C4AStop(f"Phase A 배열 적재 거부: {e}") from None
    except Exception as e:  # noqa: BLE001 — MANIFEST JSON · npy 읽기 예외도 시작 전 거부
        raise C4AStop(f"Phase A 배열 적재 실패: {type(e).__name__}: {e}"[:600]) from None
    ctx = {"util": util, "util_file": uf, "models": loaded["models"], "halfcell": loaded["halfcell"], "options": options, "gates": gates,
           "denominators": {}}
    header = {"kind": "REIL C4-A run-a HEADER (사전 기록)", "argv": list(sys.argv), "cwd": os.getcwd(), "start_utc": _utc(), "t_a0": t_a0,
              "implementation_basis": {"path": IMPL_REQUEST, "note": "구현 기준 — 실행 승인으로 받지 않는다 (§4-2)",
                                       "opts_path": IMPL_REQUEST_OPTS},
              "execution_request": {"path": str(request), "sha256": execution_request_sha256}, "approval_section": approval_section,
              "ledger": str(LEDGER), "approval": approval, "consumed_binding": consumed,
              "sources": {"path": str(sources), "sha256": sources_sha256, "files": src}, "identity": ident, "inputs_start": id_start,
              "arrays": arr, "consumed": {"models": {str(r): c5.model_digest(loaded["models"][r]) for r in sorted(loaded["models"])},
                                          "halfcell": c5.model_digest(loaded["halfcell"])},
              "p0_binding": {"equal": True, "rows": loaded["rows"], "references": loaded["references"], "PE": loaded["PE"], "NE": loaded["NE"]},
              "options": dict(meta, maxfev=maxfev),
              "gates": {str(r): g for r, g in gates.items()}, "util_file": uf, "xlsx": str(xlsx), "work": str(work),
              "evidence": str(evidence), "out": str(out), "blas_env": {k: os.environ.get(k) for k in c5.BLAS_VARS},
              "h_arrays": "소비 안 함 (C4-B 입력)", "prepare_elapsed_s": clock() - t_a0}
    pre = {"ok": True, "problems": [], "checks": ["실행 승인 결속 (원장 §N · 결속 블록)", "소스 목록 SOURCES_A", "환경 identity", "입력 결속 (§4-3)",
                                                 "배열 결속 (C6 직접 대조)", "util sha · 정적 검사", "P0 적재 정확 대조", "옵션 (C6 봉인)",
                                                 "게이트 (int 키)", "Phase A 배열 적재"]}
    return {"out": out, "evidence": evidence, "ctx": ctx, "arrays": phase_a, "units": [u["unit"] for u in h.units()], "maxfev": maxfev,
            "header": header, "pre": pre, "id_start": id_start, "rehash": lambda: _binding_table(files_all, expected_all)[0],
            "options_meta": meta, "options_now": lambda: options_meta_a(seal, ctx["options"], h.OPTIONS_GEN)}      # 끝에서 봉인과 실제 옵션으로 다시 만든다


def _identity_changed(start, end) -> list:
    names = set(start) | set(end)
    row = lambda d, n: d.get(n) if isinstance(d.get(n), dict) else {}  # noqa: E731
    return sorted((n for n in names if row(start, n).get("sha256") != row(end, n).get("sha256") or row(start, n).get("sha256") is None),
                  key=str)


def _finish_a(prep, *, store, runner, stage, dl, t_a0, t_run0, t_rec0, prep_exceeded, clock) -> dict:
    """run-a 의 `finally` — STORE_A 게시 (이 모듈 전역 `publish_store_a` · 쓰기 전 D_rec 확인) → 기록 (`RECORD_FILES_A` 순 · `mon.final_record` 규칙 ·
    쓰기마다 D_rec 확인) → END_RECORD (끝 기록 직전의 판정 · 단계 안 마지막 쓰기) → 같은 루트 재측정 (확인 ③) → 최종 판정."""
    out, evidence = Path(prep["out"]), Path(prep["evidence"])
    roots = (out, evidence)
    d_rec = dl["D_rec"]
    deadlines = {"t_a0": t_a0, "t_run0": t_run0, **dl, "t_rec0": t_rec0}
    timing = {"t_rec0": t_rec0, "D_clean": dl["D_clean"]}
    rec = runner.record()
    if stage.get("error") is not None:                               # 실행 중 예외 (supervise 밖 포함) — 유효성 false
        rec = dict(rec, ok=False, problems=list(rec["problems"]) + [f"실행 예외 — {stage['error']}"])
    integrity = row_integrity_a(store, runner.planned_tasks())
    counts = counts_a(store)
    pa = counts["plan_counts"]["phase_a"]
    missing = [u for u in dict.fromkeys(prep.get("units") or []) if u not in store["planned_units"]]   # 계획 unit 인데 store 에 없음 = 미분류
    counts_v = dict(pa, unaccounted_units=list(pa["unaccounted_units"]) + missing,
                    unaccounted_runs=pa["unaccounted_runs"] + 2 * h.PHASE_A_N * len(missing))
    rows = [r for u in store["phase_a"] for r in (store["phase_a"][u] or [])]
    id_start = prep.get("id_start") or {}
    id_end, rehash_error = {}, None
    try:
        id_end = prep["rehash"]() or {}
    except Exception as e:  # noqa: BLE001 — 끝 식별 실패도 기록한다 (유효성 false)
        rehash_error = f"{type(e).__name__}: {e}"[:300]
    changed = _identity_changed(id_start, id_end)
    pre_in = prep.get("pre") or {}
    pre_problems = list(pre_in.get("problems") or [])
    if changed:
        pre_problems.append(f"끝 식별 변화 {changed}")
    if rehash_error is not None:
        pre_problems.append(f"끝 식별 재해시 실패 — {rehash_error}")
    # 옵션 — 끝에서 봉인 파일과 실제 옵션으로 다시 만들어 시작 값과 견준다 (예외는 까닭으로 적는다 — 기록을 막지 않는다)
    opt_start, opt_end, opt_error = prep.get("options_meta"), None, None
    try:
        opt_end = prep["options_now"]()
    except Exception as e:  # noqa: BLE001 — 끝에서 읽지 못한 것도 기록한다 (유효성 false)
        opt_error = f"{type(e).__name__}: {e}"[:300]
    opt_ok = opt_start is not None and opt_error is None and _canon(opt_end) == _canon(opt_start)
    if not opt_ok:
        pre_problems.append(f"끝의 옵션 — {opt_error or ('시작 값이 없다' if opt_start is None else '시작 값과 다르다')}")
    pre_v = {"ok": pre_in.get("ok") is True and not changed and rehash_error is None and opt_ok, "problems": pre_problems}

    # STORE_A 게시 — 쓰기 전 D_rec 확인 · 이 모듈 전역 함수를 한 번 (재시도 0)
    files, problems, states = {}, [], []
    if clock() <= d_rec:
        pub = publish_store_a(out, store, integrity=integrity, options=opt_start)
    else:
        pub = {"ok": False, "path": str(out / STORE_A_NAME), "sha256": None,
               "error": f"D_rec {_n3(d_rec)} 초과 — 게시를 시작하지 않았다 (쓰기 전 확인)"}
        states.append("RECORD_INCOMPLETE")
        problems.append(pub["error"])
    if isinstance(pub, dict) and pub.get("ok") is True and _is_sha256(pub.get("sha256")):
        files[STORE_A_NAME] = pub["sha256"]
    pub_rec = pub if isinstance(pub, dict) else {"ok": False, "sha256": None, "error": f"게시 반환 꼴 {pub!r}"[:300]}

    stage_rec = {"called": stage.get("called"), "stop": stage.get("stop"), "error": stage.get("error"), "result": stage.get("result")}
    hdr = prep.get("header") if isinstance(prep.get("header"), dict) else {}
    apv = hdr.get("approval") if isinstance(hdr.get("approval"), dict) else {}   # check_approval_a 의 반환 — HEADER.approval 과 같은 값
    content = {
        "HEADER.json": {**(prep.get("header") or {}), "deadlines": deadlines, "limits_a": LIMITS_A, "times_s": TIMES_S, "n_workers": N_WORKERS,
                        "tick_s": TICK_S, "disk_every_s": DISK_EVERY_S, "units": list(prep.get("units") or []), "maxfev": prep.get("maxfev"),
                        "record_files": [STORE_A_NAME, SUPERVISOR_NAME, *RECORD_FILES_A]},
        "IDENTITY.json": {"start": id_start, "end": id_end, "changed": changed, "rehash_error": rehash_error,
                          "ledger_sha256": apv.get("ledger_sha256"), "section_sha256": apv.get("section_sha256"),   # §4-2 4 — HEADER 와 같은 값
                          "request_sha256": apv.get("request_sha256"), "approval_section": hdr.get("approval_section")},
        "ROWS_A.json": {"rows": rows, "n_rows": len(rows), "order": "STORE_A.phase_a 의 unit 순 · 행 순 (원행 그대로 — 고치지 않는다)"},
        "COUNTS.json": counts,
        "ROW_INTEGRITY_A.json": integrity,
        "WARNINGS.json": warnings_summary_a(rows),
        "RULE_A.json": {"rules": rec["rules"], "post_checks": rec["post_checks"], "units": rec["units"], "waves": rec["wave_rules"],
                        "note": "StopRule_A 의 wave 몫 (판정 입력 · 사유) · runner_a 사후 검사 P1–P6 (P4 · P5 판정 포함) · waves = runner_a 호출마다 "
                                "{wave, StopRule_A.record(), 그 wave 의 P4 실패, P5 unit 판정 (근거 포함)} (§3 I4)"},
        "RESOURCES.json": {"waves": [{"wave": w.get("wave"), "resources": w.get("resources")} for w in rec["waves"]], "limits_a": LIMITS_A,
                           "note": "표본 원문은 SUPERVISOR_A.jsonl 의 samples · 끝 재측정 (확인 ③) 은 run-a 반환의 record.output_bytes_after"},
        "OPERATION.json": {"stage_a": stage_rec, "prep_exceeded": bool(prep_exceeded), "deadlines": deadlines, "waves": rec["waves"],
                           "runner": {k: rec[k] for k in ("calls", "supervise_calls", "supervisor_lines", "persistent_stop", "ok", "problems")},
                           "supervise_errors": rec.get("supervise_errors"), "line_errors": rec.get("line_errors")},
    }
    fr1 = fr2 = None
    if not states:                                                   # 게시 전 확인을 통과했다 — 기록 (쓰기마다 D_rec 확인)
        fr1 = mon.final_record(out, {n: _plain(content[n]) for n in RECORD_FILES_A[:-1]}, roots=roots, limit_bytes=LIMITS_A["disk_new"],
                               clock=clock, t0=0.0, limit_s=d_rec)
        files.update(fr1["files"])
        problems += fr1["problems"]
        states.append(fr1["record_state"])
    can_end = fr1 is not None and len(fr1["files"]) == len(RECORD_FILES_A) - 1 and "time" not in fr1["limit_violations"]
    state_before = _worst(states) if can_end else "RECORD_INCOMPLETE"
    expected = {STORE_A_NAME, *RECORD_FILES_A} | ({SUPERVISOR_NAME} if rec["calls"] else set())
    names_before = _names(out)
    before = {"file_set_ok": names_before == expected - {"END_RECORD.json"}, "record_state": state_before}
    v_pre = validity_a(pre=pre_v, integrity=integrity, counts=counts_v, store_publish=pub_rec, records=before, runner=rec, timing=timing)
    ho_pre = handoff_a(valid=v_pre["valid"], integrity=integrity, store=store, arrays=prep.get("arrays"), runner=rec)
    experiment = {"stage_a": stage_rec, "persistent_stop": rec["persistent_stop"], "post_checks": len(rec["post_checks"]),
                  "unit_verdicts": {u: v.get("p5") for u, v in rec["units"].items()}, "not_run": counts["not_run"],
                  "unit_classes": pa["unit_classes"], "run_states": pa["run_states"], "executed_runs": pa["executed_runs"],
                  "global_stops": pa["global_stops"], "unfit_units": pa["unfit_units"],
                  "note": "실험 결과 — 실행 유효성과 따로 (§5-1) · EXCEEDED_900 은 실험상 중지"}
    end = {"schema": END_SCHEMA, "kind": "REIL C4-A run-a END_RECORD (단계 안의 마지막 쓰기)", "validity": v_pre,
           "validity_scope": "끝 기록 직전 판정 — END_RECORD 자신의 쓰기 · 그 뒤 같은 루트 재측정 (확인 ③) 은 run-a 반환 (stdout) 의 최종 판정에 · "
                             "확인 ④ · ⑤ 는 launcher_a · 판정기",
           "experiment": experiment, "store_publish": pub_rec, "deadlines": deadlines, "prep_exceeded": bool(prep_exceeded),
           "waves": rec["calls"], "handoff": ho_pre, "stderr_bytes_at_end": _stderr_bytes(),
           "records_before_end": {"files": dict(files), "record_state": state_before, "file_set_ok": before["file_set_ok"],
                                  "names": sorted(names_before), "expected": sorted(expected)},
           "counts_for_validity": {"unaccounted_units": counts_v["unaccounted_units"], "unaccounted_runs": counts_v["unaccounted_runs"],
                                   "row_count_mismatch": counts_v["row_count_mismatch"], "plan_units_missing_from_store": missing},
           "runner": {k: rec[k] for k in ("calls", "supervise_calls", "supervisor_lines", "persistent_stop", "ok", "problems", "line_errors",
                                          "supervise_errors")},
           "row_integrity_ok": integrity["ok"], "pre": pre_v, "options": opt_end, "options_error": opt_error}
    end_written = False
    if can_end:
        fr2 = mon.final_record(out, {"END_RECORD.json": _plain(end)}, roots=roots, limit_bytes=LIMITS_A["disk_new"], clock=clock, t0=0.0,
                               limit_s=d_rec)
        files.update(fr2["files"])
        problems += fr2["problems"]
        states.append(fr2["record_state"])
        end_written = "END_RECORD.json" in fr2["files"]
    final_state = _worst(states) if end_written else "RECORD_INCOMPLETE"
    names_end = _names(out)
    final_records = {"file_set_ok": names_end == expected, "record_state": final_state}
    validity = validity_a(pre=pre_v, integrity=integrity, counts=counts_v, store_publish=pub_rec, records=final_records, runner=rec, timing=timing)
    ho = handoff_a(valid=validity["valid"], integrity=integrity, store=store, arrays=prep.get("arrays"), runner=rec)
    last = fr2 or fr1
    return {"validity": validity,
            "record": {"state": final_state, "files": files, "problems": problems, "file_set_ok": final_records["file_set_ok"],
                       "names": sorted(names_end), "output_bytes_after": last["output_bytes_after"] if last else None,
                       "final_snapshot": last["final_snapshot_s"] if last else None,
                       "limit_violations": sorted({v for f in (fr1, fr2) if f for v in f["limit_violations"]})},
            "store_publish": pub_rec, "end_record": end, "handoff": ho}


def execute_a(prep, *, t_a0, clock=time.monotonic, supervise=None, disk_sample=None) -> dict:
    """run-a 실행 — 준비가 끝난 prep 로 wave 들 → 기록. prep 키: "out" (run-a 출력 폴더 — 있음 · 비어 있음) · "evidence" (증거 폴더) · "ctx"
    (stage_a ctx — gates 는 int 키) · "arrays" (`h.load_phase_a_arrays` 의 반환) · "units" (계획 unit 이름 목록 — 실행에서는 77) · "maxfev" ·
    "header" (HEADER 의 사전 기록) · "pre" ({"ok", "problems"} — 사전 대조) · "id_start" (시작 식별 표) · "rehash" (끝 식별 표를 돌려주는 함수) ·
    "options_meta" (시작할 때의 `options_meta_a`) · "options_now" (끝에서 그것을 다시 만드는 함수).

    순서: t_run0 = 첫 clock() → `deadlines_a(t_a0=…, t_run0=…)` → t_run0 > D_prep 이면 wave 0 (runner_a 호출 0 · t_rec0 = t_run0) · 아니면
    RunnerA(d_meas=D_meas, supervisor_path=out/"SUPERVISOR_A.jsonl", out_roots=(out, evidence), free_path=out, maxfev=prep["maxfev"], clock=clock,
    supervise=supervise, disk_sample=disk_sample) 로 `hb.stage_a(prep["units"], ctx, runner_a, store, arrays, n_workers=N_WORKERS)` (HStop =
    전역 중지 — 기록하고 끝낸다 · 재시도 0) → t_rec0 = HB 가 돌아온 clock() → `finally`: STORE_A 게시 (이 모듈의 `publish_store_a` 를 정확히 한 번)
    · 기록 (HEADER · IDENTITY · ROWS_A · COUNTS (`counts_a`) · ROW_INTEGRITY_A · WARNINGS · RULE_A · RESOURCES · OPERATION · END_RECORD — 정확한 이름
    집합은 c 에서 고정 · END_RECORD 가 단계 안의 마지막 쓰기). 쓰기 (STORE_A 게시 포함) 마다 시작 전에 clock() ≤ D_rec 를 확인 — 넘으면 그 뒤
    파일을 쓰지 않고 RECORD_INCOMPLETE (이미 쓴 파일 · sha 보존). 마지막 쓰기 뒤 같은 루트 재측정 (확인 ③ — `mon.final_record` 규칙).
    END_RECORD.json 키: "validity" (`validity_a` — t_rec0 · D_clean 포함) · "experiment" · "store_publish" · "deadlines" ({"t_a0", "t_run0",
    "D_prep", "D_meas", "D_clean", "D_rec", "t_rec0"}) · "prep_exceeded" (bool) · "waves" (runner_a 호출 수) · "handoff" (`handoff_a`) ·
    "stderr_bytes_at_end" (확인 ③ 시점 — 최종 아님).
    반환 {"validity", "record": {"state" (COMPLETE · RECORD_INCOMPLETE · OUTPUT_LIMIT_EXCEEDED), "files": {이름: sha256 — 실제로 쓴 기록}},
    "store_publish", "end_record" (쓴 END_RECORD 또는 쓰지 못했으면 그 내용), "handoff"}."""
    t_run0 = clock()
    dl = deadlines_a(t_a0=t_a0, t_run0=t_run0)
    out, evidence = Path(prep["out"]), Path(prep["evidence"])
    store = hb.new_store()
    runner = RunnerA(d_meas=dl["D_meas"], supervisor_path=out / SUPERVISOR_NAME, out_roots=(out, evidence), free_path=out,
                     maxfev=prep["maxfev"], clock=clock, supervise=supervise, disk_sample=disk_sample)
    prep_exceeded = t_run0 > dl["D_prep"]
    stage = {"called": False, "result": None, "stop": None, "error": None}
    t_rec0 = None
    result = {}
    try:
        if not prep_exceeded:                                         # 준비가 D_prep 를 넘으면 wave 0 · 기록만
            stage["called"] = True
            try:
                stage["result"] = hb.stage_a(list(prep["units"]), prep["ctx"], runner, store, prep["arrays"], n_workers=N_WORKERS)
            except HStop as e:                                        # 전역 중지 — 기록하고 끝낸다 (재시도 0)
                stage["stop"] = str(e)[:2000]
        t_rec0 = t_run0 if prep_exceeded else clock()
    except BaseException as e:
        stage["error"] = f"{type(e).__name__}: {e}"[:400]
        raise
    finally:
        if t_rec0 is None:
            t_rec0 = clock()
        result.update(_finish_a(prep, store=store, runner=runner, stage=stage, dl=dl, t_a0=t_a0, t_run0=t_run0, t_rec0=t_rec0,
                                prep_exceeded=prep_exceeded, clock=clock))
    return result


def run_a(*, venv, seal, seal_manifest_sha256, arrays, xlsx, util_path, sources, sources_sha256, execution_request, execution_request_sha256,
          approval_section, work, evidence, out, clock=time.monotonic) -> dict:
    """`run-a` 1 회 — t_a0 = 첫 clock() → `prepare_a` → `execute_a`. 실자료 · 실행 승인 (§4-2) 에서만.
    준비의 예외는 모두 시작 전 거부 (C4AStop · rc 3) — C4AStop · HStop 밖의 예외도 형 · 위치 · 원문을 적은 C4AStop 으로 (wave 0)."""
    t_a0 = clock()
    try:
        prep = prepare_a(venv=venv, seal=seal, seal_manifest_sha256=seal_manifest_sha256, arrays=arrays, xlsx=xlsx, util_path=util_path,
                         sources=sources, sources_sha256=sources_sha256, execution_request=execution_request,
                         execution_request_sha256=execution_request_sha256, approval_section=approval_section, work=work, evidence=evidence,
                         out=out, t_a0=t_a0, clock=clock)
    except (C4AStop, HStop):
        raise
    except Exception as e:  # noqa: BLE001 — 경로 풀기 · 파일 · JSON 읽기 등 준비 예외 → 시작 전 거부 (fail-closed)
        raise C4AStop(f"준비 예외 (시작 전 거부) — {type(e).__name__} ({_where(e)}): {e}"[:600]) from None
    return execute_a(prep, t_a0=t_a0, clock=clock)


def _where(e) -> str:
    """예외가 난 마지막 프레임 `<파일 이름>:<줄>` (traceback 모듈 없이)."""
    tb = e.__traceback__
    while tb is not None and tb.tb_next is not None:
        tb = tb.tb_next
    return f"{Path(tb.tb_frame.f_code.co_filename).name}:{tb.tb_lineno}" if tb is not None else "?"


# ---------------------------------------------------------------- CLI
def build_parser():
    """세 명령 (`plan-a` · `seal-sources-a` · `run-a`) — 인자는 모듈 docstring 의 명령 줄 그대로 · 기본값 없음 (봉인 · 목록 · 승인 인자)."""
    ap = argparse.ArgumentParser(prog="reil_c4a_run", description="REIL C4-A — plan-a · seal-sources-a · run-a (기본 경로 없음)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan-a")
    for a in ("--p0-result", "--arrays", "--arrays-manifest-sha256", "--out"):
        p.add_argument(a, required=True)
    s = sub.add_parser("seal-sources-a")
    s.add_argument("--out", required=True)
    r = sub.add_parser("run-a")
    for a in ("--venv", "--seal", "--seal-manifest-sha256", "--arrays", "--xlsx", "--util", "--sources", "--sources-sha256",
              "--execution-request", "--execution-request-sha256", "--approval-section", "--work", "--evidence", "--out"):
        r.add_argument(a, required=True)
    return ap


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        if a.cmd == "plan-a":
            summary = plan_a(Path(a.out), p0_result=Path(a.p0_result), arrays_dir=Path(a.arrays), arrays_manifest_sha256=a.arrays_manifest_sha256)
        elif a.cmd == "seal-sources-a":
            summary = seal_sources_a(Path(a.out))
        else:
            for k in h.c5.BLAS_VARS:                                  # E 선례 (reil_c4e_run.py 828–829) — numpy 적재 전
                os.environ[k] = "1"
            res = run_a(venv=a.venv, seal=Path(a.seal), seal_manifest_sha256=a.seal_manifest_sha256, arrays=Path(a.arrays), xlsx=Path(a.xlsx),
                        util_path=Path(a.util), sources=Path(a.sources), sources_sha256=a.sources_sha256,
                        execution_request=Path(a.execution_request), execution_request_sha256=a.execution_request_sha256,
                        approval_section=a.approval_section, work=Path(a.work), evidence=Path(a.evidence), out=Path(a.out))
            summary = {"ok": res["validity"]["valid"], "validity": res["validity"], "record": res["record"],
                       "store_publish": res["store_publish"], "handoff": res["handoff"]}
    except (C4AStop, HStop) as e:
        print(json.dumps(_plain({"ok": False, "stop": str(e), "kind": type(e).__name__}), ensure_ascii=False, sort_keys=True))
        return 3
    print(json.dumps(_plain(summary), ensure_ascii=False, sort_keys=True))
    return 0 if summary.get("ok") else 2


if __name__ == "__main__":
    sys.exit(main())
