"""REIL C4-A — H Phase A 실자료 실행 진입점 (`plan-a` · `seal-sources-a` · `run-a`) · runner 어댑터 runner_a (사후 검사 P1–P6 · 지속 전역 중지) ·
비용 / unit 규칙 `StopRule_A` · STORE_A 한 번 게시 · 행 무결성 · 수 · 경고 집계 · 실행 유효성 / 인계 판정 — **b0 골격** (요청서 v4 §7 b0 ②).

    <venv>/bin/python -I -B bms-balancing/scripts/reil_c4a_run.py plan-a --p0-result <P0_RESULT.json> --arrays <Phase A 배열>
                                                                    --arrays-manifest-sha256 <sha> --out <새 폴더>
    <venv>/bin/python -I -B bms-balancing/scripts/reil_c4a_run.py seal-sources-a --out <새 폴더>
    <venv>/bin/python -I -B bms-balancing/scripts/reil_c4a_run.py run-a --venv V --seal S --seal-manifest-sha256 H --arrays A --xlsx X --util U
                                                                    --sources <SOURCES_A.json> --sources-sha256 <목록 sha256>
                                                                    --execution-request <실행 요청서> --execution-request-sha256 <sha256>
                                                                    --approval-section §N --work W --evidence E --out E/run

근거: 구현 요청서 v4 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` (§3 I1 · I2 · I4 · §4 · §5-1 · §8) · 환경 결속 정정 기록
`docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (C6 봉인 = `reil_c6_rebuild_20261124` · MANIFEST `44e7900e…`). 구현 · 무자료 시험 승인 = 원장 §135.
**이 요청서는 실행 승인이 아니다** — `run-a` 는 별도 실행 요청서 (`--execution-request`) 와 그것을 승인한 원장 § 의 `c4a-approval` 블록 · 요청서 안의
`c4a-binding` 블록을 시작 전에 대조하고, 하나라도 없거나 다르면 시작 전 거부한다 (§4-2 · fail-closed).

b0 골격: 모든 함수 · 메서드의 몸통은 `NotImplementedError("<파일>:<qualname>")` 하나다. 이름 · 서명 · docstring 의 계약 (반환 키 · 사유 문구 · 기록
이름) 이 대상 시험 `tests/test_reil_c4a.py` (C4A-T01–T15 · T17 · T18) 의 입력이고, 몸통은 구현 단계 c 에서 채운다. 상수는 요청서 v4 가 정한 값만
둔다 (제안 값 — U2 미선택 · 실행 요청에서 확정 · 결속 블록과 대조).

바꾸지 않는 것: `reil_c4_hb.py` · `reil_c4_monitor.py` (과학적 실행 순서와 감시 동작을 그대로 쓴다) · E 계열 · util · C6 봉인 · 배열 · 기존 증거.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve()
BMS = HERE.parents[1]
REPO = HERE.parents[2]
if str(BMS) not in sys.path:      # `-I` 실행은 스크립트 폴더를 sys.path 에 넣지 않는다 — 시험과 같은 `scripts.` 모듈 객체를 쓴다
    sys.path.insert(0, str(BMS))
from scripts import reil_c4_h as h  # noqa: E402
from scripts import reil_c4_hb as hb  # noqa: E402,F401 — c: stage_a · plan_counts · phase_a_complete · new_store
from scripts import reil_c4_monitor as mon  # noqa: E402,F401 — c: supervise · disk_sample · final_record · output_bytes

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
#: grace 20 s (제안). 감시가 요구하는 나머지 키 (rss_gap · disk_gap) 의 값은 요청서 v4 에 없다 — c 에서 정해 실행 요청의 결속 블록으로 묶는다.
#: wave 마다 runner_a 가 `measure` (= D_meas − now) 를 더한다. launcher_a 의 같은 이름 상수와 같아야 한다.
LIMITS_A = {"grace": 20.0, "rss": 4 * 2 ** 30, "disk_new": 2 ** 30, "disk_free": 5 * 2 ** 30}

#: §4-1 SOURCES_A — run-a 가 import 하는 소스 (bms-balancing 기준 · 잠정 — 구현 c 에서 import 그래프로 확정 · `reil_c4e_run.py` 는 import 하면 더한다)
SOURCES_A_RELPATHS = ("scripts/reil_c4a_run.py", "scripts/reil_c4_h.py", "scripts/reil_c4_hb.py", "scripts/reil_c4_monitor.py",
                      "scripts/reil_c5_pilot.py", "scripts/reil_p0.py", "scripts/reil_c4_e3a.py")
SOURCES_A_SCHEMA = "reil-c4a-sources-v1"

#: §4-3 입력 (환경 결속 정정 1 — C6 봉인 새 세대) — 기대값은 c 에서 커밋된 기록에서 읽어 고정한다
P0_RESULT = BMS / "evidence" / "reil_p0_20261006" / "P0_RESULT.json"
P0_RESULT_SHA256 = "3875e65092b38c9b08c907926bd8d1f4ee25674c97c28b5ada935e9027d12a90"      # reil_c4e_run.py 63–64 의 고정 sha
SEAL = BMS / "reil_c6_rebuild_20261124"
SEAL_MANIFEST_SHA256 = "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
ARRAYS = BMS / "reil_c4_arrays_20261013"
ARRAYS_MANIFEST_SHA256 = "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"
E3A_RUN = BMS / "evidence" / "reil_c4e1_20261106" / "run"                                     # E3a 완료 근거 (§122 의 수용 범위)

#: §4-2 — 실행 승인 기록 (원장 §N 의 `c4a-approval` 블록) · 실행 요청서의 결속 블록 (`c4a-binding`)
LEDGER = BMS / "docs" / "REIL_PREREQUISITES_STATUS_20261004.md"
IMPL_REQUEST = "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md"         # implementation_basis — 실행 승인으로 받지 않는다
APPROVAL_KIND = "C4A_EXECUTION"
APPROVAL_DECISION = "APPROVED"
APPROVAL_SCOPE = "C4-A phase_a 실자료 실행 1 회"                    # run-a 의 고정 문자열 = 승인 블록 scope = 결속 블록 approval_scope
APPROVAL_KEYS = ("kind", "decision", "scope", "execution_request", "user_text")
BINDING_KEYS = ("approval_scope", "sources_a", "sources_a_frame", "inputs", "limits_a", "times_s", "n_workers", "tick_s", "disk_every_s",
                "paths")

#: §3 I2 — STORE_A 의 store 키 (+ 행 무결성 결과 `row_integrity`)
STORE_A_KEYS = ("planned_units", "phase_a", "not_run", "summaries", "rho_denominators", "events", "next_task_id", "seq")
#: §3 I1 — supervise 반환 열한 키 (states 는 STORE_A 에)
SUPERVISOR_KEYS = ("samples", "structural", "owned_alive_after", "drain_ok", "exitcodes", "workers", "worker_end", "worker_deadline", "t_stop",
                   "deadline_rel", "global_stop")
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


# ---------------------------------------------------------------- plan-a (자료 없이 수 · 계획만 — §3 I1 · T01 · T02)
def plan_a(out, *, p0_result, arrays_dir, arrays_manifest_sha256, n_workers=N_WORKERS) -> dict:
    """`plan-a` — 실제 P0 기록 · 봉인 Phase A 배열 (읽기만) → 새 폴더 `out` 에 `PLAN_A.json` 하나. util import · 자료 · optimizer · 네트워크 0.
    `out` 이 이미 있으면 · 배열 로컬 MANIFEST 바이트 sha ≠ `arrays_manifest_sha256` 이면 · npy 가 MANIFEST 와 다르면 C4AStop (아무것도 쓰지 않음).

    PLAN_A.json · 반환 공통 키: `registered_runs` (77 unit × 128 = 9,856) · `endpoint_gated_units` (끝점 게이트로 미실행인 J_Vs unit 이름 목록 —
    `gates_a` 의 accepted 가 아닌 행) · `planned_runs` (= 등록 − 게이트 unit × 128 · J_D 마스크 · ρ 선행은 자료 / 실행 뒤에야 정해지므로 빼지 않는다) ·
    `util_imported` False. PLAN_A.json 에는 그 밖에 `gates` (행 → `h.endpoint_gate` 기록) · `arrays_manifest_sha256` · `p0_result_sha256` · 9,856 ·
    7,040 이 "반환해야 정상" 인 수가 아니라는 문구. 반환에는 그 밖에 `ok` True · `out` · `plan_a_sha256` (쓴 바이트의 sha)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:plan_a")


def gates_a(p0_doc) -> dict:
    """P0 기록 (JSON 객체) 의 분석 추출 행 #0–#10 → {int 행: `h.endpoint_gate(V_first, V_last)` 의 반환 그대로}. 키는 bool 아닌 int (str 키 금지 —
    `hb._not_run_a` · `h._check_task` 가 `ctx["gates"]` 를 int 행으로 찾는다). 행이 빠지거나 OK 가 아니면 C4AStop."""
    raise NotImplementedError("scripts/reil_c4a_run.py:gates_a")


def check_gates_a(gates) -> None:
    """`ctx["gates"]` 의 키 대조 — 키 집합이 정확히 int 0–10 (bool · str · 그 밖 형 거부 · 누락 거부) 이 아니면 C4AStop. str 키를 그대로 `stage_a` 에
    주면 모든 J_Vs 가 조용히 미실행이 된다 (그래서 거부한다)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:check_gates_a")


# ---------------------------------------------------------------- 소스 · 입력 · 승인 결속 (§4 · T03 · T04 · T05 · T14)
def load_sources_a(path, sha256, *, relpaths=SOURCES_A_RELPATHS, base=BMS) -> dict:
    """SOURCES_A 대조 (§4-1 · E `load_sources` 504–532 와 같은 순서) — ① 목록 바이트 sha256 = 인자 (소문자 16 진 64) ② JSON · `schema` =
    `SOURCES_A_SCHEMA` · `files` ③ 경로 집합 = 정확히 `relpaths` (누락 · 목록 밖 모두 거부) ④ 항목마다 sha256 · bytes 형식 ⑤ `base/<경로>` 의 실제
    바이트 (일반 파일) 의 sha256 · 크기 = 항목. 하나라도 어긋나면 C4AStop. 반환 {경로: {"sha256", "bytes"}} (목록의 항목).
    소스와 목록을 함께 바꾸면 ②–⑤ 는 통과하지만 ① 에서 거부된다 (T05)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:load_sources_a")


def seal_sources_a(out) -> dict:
    """`seal-sources-a` (구현 결과 봉인 — 단계 d) — 새 폴더에 `SOURCES_A.json` (run-a 가 import 하는 소스) 과 `SOURCES_A_FRAME.json` (launcher_a ·
    외곽 · 판정기 · 끝 기록 작성기 v3 · wrapper) 을 쓴다. 신뢰는 이 파일이 아니라 결과 검토를 거쳐 실행 요청서의 결속 블록에 적히는 목록 sha 에서 온다."""
    raise NotImplementedError("scripts/reil_c4a_run.py:seal_sources_a")


def check_arrays_a(arrays_dir, *, arrays_manifest_sha256, seal, seal_manifest_sha256) -> dict:
    """Phase A 배열 결속 (§4-3 · T04) — ① C6 봉인 `seal/MANIFEST.json` 바이트 sha = `seal_manifest_sha256` ② npy 넷의 바이트를 그 C6 MANIFEST 의
    항목에 **직접** 대조 ③ 배열 로컬 `MANIFEST.json` 바이트 sha = `arrays_manifest_sha256` (명시값) ④ 로컬 MANIFEST 의 이름 집합 = 정확히 npy 넷 +
    `ARRAYS.json` · 항목 = 실제 바이트. 하나라도 어긋나면 C4AStop — npy 와 로컬 MANIFEST 를 함께 바꿔도 ② (와 ③) 에서 잡힌다.
    (ARRAYS.json 의 `c6_manifest_sha256` 은 배열을 봉인한 때의 C6 세대 값일 수 있다 — 기록만 하고 ② 를 대신하지 않는다.)
    반환 {"arrays_dir", "manifest_sha256", "c6_manifest_sha256", "c6_direct_match": {npy: True}}."""
    raise NotImplementedError("scripts/reil_c4a_run.py:check_arrays_a")


def input_binding_a(files, expected) -> dict:
    """입력 결속 (§4-3 · T03) — {이름: 경로} 의 시작 바이트를 {이름: {"sha256", "bytes"(있으면)}} 와 대조 → 표 {이름: {"path", "sha256",
    "bytes", "expected", "ok"}}. 이름 집합은 호출자 (run-a — 자료 · util · P0 · C6 MANIFEST · 배열 MANIFEST · E3a 기록) 가 정한다. 두 키 집합이
    다르면 (기대값 없는 입력 = 신뢰 기대값 없이 통과시키지 않는다) · 파일을 읽지 못하면 · sha256 이나 bytes 가 다르면 C4AStop (시작 전 거부)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:input_binding_a")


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
    raise NotImplementedError("scripts/reil_c4a_run.py:check_approval_a")


# ---------------------------------------------------------------- 마감 (§8 · T18)
def deadlines_a(*, t_a0, t_run0) -> dict:
    """절대 마감을 자기 원점에서 한 번 만든다 (monotonic) — {"D_prep": t_a0 + PREP_S, "D_meas": t_run0 + MEASURE_A, "D_clean": D_meas + CLEAN_S,
    "D_rec": D_clean + RECORD_S}. 기록 창 = t_rec0 → D_rec (정리를 포함하지 않는다 · t_rec0 < D_clean 이면 900 s 보다 길다)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:deadlines_a")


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
    `record()` = RULE_A.json 의 wave 몫 (판정 입력 · 사유)."""

    def __init__(self, wave_id, task_unit, maxfev, n_workers=4, unit_limit_s=900, *, deadline_rel):
        """wave_id — runner_a 의 wave 순번 · task_unit — {task_id: unit 이름} (그 wave 의 계획) · maxfev — COBYQA 옵션의 maxfev ·
        deadline_rel — runner_a 가 준 잔여 (= 공통 절대 마감 D_meas − 그 wave 의 t0)."""
        raise NotImplementedError("scripts/reil_c4a_run.py:StopRule_A.__init__")

    def __call__(self, snap):
        raise NotImplementedError("scripts/reil_c4a_run.py:StopRule_A.__call__")

    def record(self) -> dict:
        """{"params" (생성자 인자 · 규칙 문구), "n_calls", "stop" (처음 돌려준 사유 또는 None), "closed_units" (닫힌 unit 이름 목록),
        "unit_reasons" ({unit: 사유}), "ticks" (tick 마다 판정 입력 요약)}."""
        raise NotImplementedError("scripts/reil_c4a_run.py:StopRule_A.record")


# ---------------------------------------------------------------- runner 어댑터 runner_a (§3 I1 · N4 · T09 · T10 · T14 · T17 · T18)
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
    실패 (EXCEEDED_900 포함) 는 모두 `post_checks` 항목 {"wave", "check": "P1"…"P6", "task_id", "unit", "value"} 으로 남긴다 (지우거나 합치지
    않는다). 최초 사유 = supervise 의 global_stop (문자열 그대로) · 없으면 순서상 첫 실패의 `POST_PREFIX + "<P#> …"` (400 자). 최초 사유가
    생기면 지속 전역 중지로 걸고 그 문자열을 global_stop 으로 돌려준다 (HB 1109 · 1168 이 그것만 보고 후속 ρ 를 막는다).
    supervise 가 예외로 끝나면 원문을 적고 지속 중지를 건 뒤 예외를 그대로 올린다.

    SUPERVISOR_A.jsonl (supervisor_path) — runner_a 호출마다 정확히 한 줄 (JSON 객체): "wave" · "supervise_called" (bool) · "reason" (부르지 않은
    이유 또는 None) · wave 신원 ("first_unit" · "task_ids" [처음, 끝] · "task_unit" · "task_run_x0" · "workers" 배정 · "t0" · "t0_utc" ·
    "remaining") · supervise 를 부른 경우 `SUPERVISOR_KEYS` 의 반환값 그대로 (states 제외) · "post_checks" (그 wave 의 실패 목록) · "units" (P5) ·
    "global_stop_returned"."""

    def __init__(self, *, d_meas, supervisor_path, out_roots, free_path, maxfev, limits=None, n_workers=N_WORKERS,
                 unit_limit_s=UNIT_LIMIT_S, min_remaining_s=MIN_REMAINING_S, tick=TICK_S, disk_every=DISK_EVERY_S,
                 clock=time.monotonic, supervise=None, disk_sample=None):
        """d_meas — run-a 원점에서 한 번 만든 절대 측정 마감 (monotonic) · limits None = LIMITS_A · supervise None = mon.supervise ·
        disk_sample None = mon.disk_sample. out_roots = (run-a 출력 폴더, 증거 폴더) · free_path = 출력 폴더."""
        raise NotImplementedError("scripts/reil_c4a_run.py:RunnerA.__init__")

    def __call__(self, tasks, ctx, task_fn) -> dict:
        raise NotImplementedError("scripts/reil_c4a_run.py:RunnerA.__call__")

    def planned_tasks(self) -> list:
        """지금까지 받은 계획 task 전부 (호출 순 · 사본) — `row_integrity_a` 의 기준."""
        raise NotImplementedError("scripts/reil_c4a_run.py:RunnerA.planned_tasks")

    def record(self) -> dict:
        """{"calls" (runner_a 호출 수), "supervise_calls", "supervisor_lines" (SUPERVISOR_A.jsonl 의 줄 수 — 다시 읽어 센다), "persistent_stop"
        (str 또는 None), "post_checks" (모든 wave), "units" ({unit: {"p4_ok": bool, "p5": UNIT_VERDICTS 의 하나}}), "waves", "rules" (wave 마다
        StopRule_A.record()), "ok", "problems"}. ok = P1 · P2 · P3 · P4 · P6 실패 0 · P5 UNDETERMINED 0 · supervisor_lines == calls · supervise 예외
        0 (EXCEEDED_900 은 실험상 중지 — ok 를 바꾸지 않는다). problems = ok 가 false 인 이유 (문자열)."""
        raise NotImplementedError("scripts/reil_c4a_run.py:RunnerA.record")


# ---------------------------------------------------------------- 행 무결성 · 수 · 경고 집계 (§5-1 · §3 I3 · T06 · T07 · T08 · T11)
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
    "legit_incomplete": [task_id …]}}} — `phase_a_complete` 의 false 나 그 사유 문자열만으로 구조 오류를 판정하지 않는다."""
    raise NotImplementedError("scripts/reil_c4a_run.py:row_integrity_a")


def counts_a(store) -> dict:
    """COUNTS (§5-1 수 · 범위안 v2 §3-2) — {"plan_counts": `hb.plan_counts(store)` 그대로, "not_run": {unit: {"category", "reason"}} (정당한 미실행 —
    ENDPOINT_GATE · JD_EMPTY_MASK · RHO_PRECONDITION · 이유와 함께 · 오류가 아니다), "identities": {"units": planned_units = run_units + Σ not_run +
    |unaccounted_units| 그리고 run_units = Σ unit_classes, "runs": planned_runs = Σ run_states + row_count_mismatch + not_run_runs +
    unaccounted_runs}}. 9,856 · 7,040 을 반환해야 할 수로 쓰지 않는다."""
    raise NotImplementedError("scripts/reil_c4a_run.py:counts_a")


def warnings_summary_a(rows) -> dict:
    """run-a 의 집계 WARNINGS.json (§3 I3) — 범위 = 행마다 저장된 키 (≤ 20) 에서 관측한 키 (재평가 경고 · 잘려 합쳐진 원문은 모른다).
    행 순서 · 행 안의 저장 순서대로 처음 본 고유 키를 `WARN_AGG_MAX_KEYS` 개까지 보관 · 그 뒤의 새 키는 `keys_overflow` 로만 센다.
    반환 {"scope" ("행마다 저장된 키 …" 문구), "keys" ({키: 그 키가 나온 행 수} · ≤ 50), "keys_overflow" (보관하지 못한 키 수),
    "distinct_truncated_keys" ({"label": `WARN_DISTINCT_LABEL`, "value": 보관 키 수 + keys_overflow}), "rows_inexact" (warnings_distinct_exact
    false 인 행 수), "n_truncated_sum", "n_total_sum", "reeval_warnings": `WARN_REEVAL_NOTE`} — 원문 고유 수 · 전체 경고의 유형별 수로 쓰지 않는다."""
    raise NotImplementedError("scripts/reil_c4a_run.py:warnings_summary_a")


# ---------------------------------------------------------------- STORE_A — 한 번의 공통 최종 게시 (§3 I2 · C1 · T13)
def publish_store_a(out_dir, store, *, integrity) -> dict:
    """`out_dir/STORE_A.json` = {"schema", store 의 `STORE_A_KEYS`, "row_integrity": integrity} 의 JSON 사본. 임시 파일에 쓰고 sha 를 잰 뒤 배타
    이름 바꾸기 (대상이 있으면 실패 — 덮어쓰지 않는다). 시도는 한 번 — 재시도 없음 · 예외를 올리지 않는다.
    반환 성공 {"ok": True, "path", "sha256" (게시한 바이트), "bytes", "error": None} · 실패 {"ok": False, "path", "sha256": None, "error": 문자열}.
    run-a 는 `finally` 에서 이 모듈 함수를 정확히 한 번 부르고 반환을 END_RECORD.store_publish 에 넣는다 (실패 = 실행 유효성 false)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:publish_store_a")


def load_store_a(path, sha256) -> dict:
    """STORE_A 읽기 — 바이트 sha256 = 인자일 때만 JSON 객체를 돌려준다 (다르면 · JSON 객체가 아니면 C4AStop)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:load_store_a")


# ---------------------------------------------------------------- 판정 — 실행 유효성 · 인계 (§5-1 · T06 · T10 · T13 · T14 · T17 · T18)
def validity_a(*, pre, integrity, counts, store_publish, records, runner, timing) -> dict:
    """실행 유효성 (실험 결과와 따로) — 모두 참일 때만 {"valid": True, "reasons": []}. 하나라도 아니면 valid False 와 이유 (아래 머리로 시작):
    "사전 대조" (pre["ok"] — 승인 기록 · 결속 블록 · 소스 · 입력) · "ROW_INTEGRITY_A" (integrity["ok"]) · "COUNTS" (counts 의 unaccounted_units == []
    · unaccounted_runs == 0 · row_count_mismatch == 0 — counts = plan_counts 의 phase_a) · "STORE_A" (store_publish["ok"]) · "기록" (records 의
    file_set_ok · record_state == "COMPLETE") · "runner_a" (runner["ok"] — RunnerA.record()) · "D_clean" (timing 의 t_rec0 ≤ D_clean)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:validity_a")


def handoff_a(*, valid, integrity, store, arrays, runner) -> dict:
    """C4-B 인계 (§5-1) — 실행 유효성 true 일 때만 · 그 안에서 run unit 마다 integrity_ok · `hb.phase_a_complete` true · P4 통과 (runner["units"][u]
    ["p4_ok"]) · P5 WITHIN_900. 반환 {"units": [인계 unit (정렬)], "excluded": {unit: [이유 …]}} — 빠진 unit 은 이유가 남는다 (EXCEEDED_900 ·
    P4 · 무결성 · 미완). valid False 면 units [] (모든 run unit 의 이유에 '실행 유효성 false')."""
    raise NotImplementedError("scripts/reil_c4a_run.py:handoff_a")


# ---------------------------------------------------------------- run-a (§3 I1 · §8)
def prepare_a(*, venv, seal, seal_manifest_sha256, arrays, xlsx, util_path, sources, sources_sha256, execution_request,
              execution_request_sha256, approval_section, work, evidence, out, t_a0, clock=time.monotonic) -> dict:
    """run-a 준비 (§3 I1 — 이 순서 · 앞에서 어긋나면 C4AStop · 뒤 단계 0): 실행 승인 결속 (`check_approval_a`) → 소스 목록 (`load_sources_a`) →
    환경 identity → 입력 결속 (`input_binding_a` · `check_arrays_a`) → 출력 폴더 새로 → util 적재 → 행별 Model · halfcell → 옵션 (C6
    COBYQA_OPTIONS.json 바이트) → 게이트 (`gates_a` · `check_gates_a`) → 배열. 반환 prep (`execute_a` 의 입력 — 키는 execute_a 참조)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:prepare_a")


def execute_a(prep, *, t_a0, clock=time.monotonic, supervise=None, disk_sample=None) -> dict:
    """run-a 실행 — 준비가 끝난 prep 로 wave 들 → 기록. prep 키: "out" (run-a 출력 폴더 — 있음 · 비어 있음) · "evidence" (증거 폴더) · "ctx"
    (stage_a ctx — gates 는 int 키) · "arrays" (`h.load_phase_a_arrays` 의 반환) · "units" (계획 unit 이름 목록 — 실행에서는 77) · "maxfev" ·
    "header" (HEADER 의 사전 기록) · "pre" ({"ok", "problems"} — 사전 대조) · "id_start" (시작 식별 표) · "rehash" (끝 식별 표를 돌려주는 함수).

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
    raise NotImplementedError("scripts/reil_c4a_run.py:execute_a")


def run_a(*, venv, seal, seal_manifest_sha256, arrays, xlsx, util_path, sources, sources_sha256, execution_request, execution_request_sha256,
          approval_section, work, evidence, out, clock=time.monotonic) -> dict:
    """`run-a` 1 회 — t_a0 = 첫 clock() → `prepare_a` → `execute_a`. 실자료 · 실행 승인 (§4-2) 에서만."""
    raise NotImplementedError("scripts/reil_c4a_run.py:run_a")


# ---------------------------------------------------------------- CLI
def build_parser():
    """세 명령 (`plan-a` · `seal-sources-a` · `run-a`) — 인자는 모듈 docstring 의 명령 줄 그대로 · 기본값 없음 (봉인 · 목록 · 승인 인자)."""
    raise NotImplementedError("scripts/reil_c4a_run.py:build_parser")


def main(argv=None) -> int:
    raise NotImplementedError("scripts/reil_c4a_run.py:main")


if __name__ == "__main__":
    sys.exit(main())
