"""2b 구현 요청서 v6 과 그 정정 기록의 계산 근거 2 — 판정기 규칙의 모형. 구현이 아니다 (판정기 v4 와 시험은 아직 없다).

이 파일은 요청서 v6 이 고정한 모형 (옛 폴더의 같은 이름 · sha256 9fd5b319…) 에 정정 기록 (REIL_COBYQA_OPTS_IMPL_REQUEST_v6_CORRECTION_20261230.md) 의 규칙 열하나 (R1 – R11) 와 등록 기록을 넣은 것이다. 무엇을 바꿨는지는 그 정정 기록과 이 폴더의
diff 에 있고, 두 모형이 갈리는 기록은 against_v6.py 가 낸다.
요청서 v6 §4-7 과 정정 기록의 두 항목 (`start_match` · `options_binding`) 을 글자대로 옮긴 작은 판정기로 다섯을 본다.
  A. 정상인 기록을 거부하지 않는가 (드물지만 정상인 중지, 유효하지 않지만 앞뒤가 맞는 기록까지)
  B. 요청서의 거부 경우와 보류 경우가 적힌 번호 · 이름 · 답으로 나오는가 · 두 창이 v2 – v6 에서 든 반례가 그렇게 되는가
  C. 확인을 하나씩 뺀 판정기를 이 경우들이 알아채는가 (칸 표와 사실 표까지 더한 결과는 field_table_v6.py)
  D. 77 unit 전체 크기의 기록 다섯을 거부하지 않는가 — 넷은 가짜 값이고, 하나는 2026-12-08 실행 (행 7,040) 의 값에 2b 가 더하는 칸을 채운 것이다 (한 점으로 모인 행은 떼어 놓음) · 줄인 unit 표가 가리는 '틀린 판정기' 여섯을 이 다섯이 알아채는가 ·
     그 실행의 결과를 그대로 반경 0.1 의 것이라고 적은 기록은 받지 않는가
  E. 짓는 함수가 실제 기록과 같은가 — 2026-12-08 실행의 행과 감시 줄만 넣고 나머지를 지어 열다섯 기록과 견준다

v5 와 다른 것: 답이 둘에서 셋으로 늘었다. 거부 = 유효한 실행은 낼 수 없다고 소스의 줄로 말할 수 있는 것이 어긋남 · 보류 = 그렇게 말할 수 없는 확인 (`HOLD` — 우리가 고른 폭 · 지난 실행의 버릇) 만 어긋남 (자동 인계 0 · 1저자가 본다) ·
받음 = 어긋난 것이 없음. 확인은 하나도 빼지 않았고 폭도 넓히지 않았다 (원장 §231 · §232).
기록의 시각 · 표본 · tick · 행의 상태 · 멈춘 까닭은 손으로 채우지 않는다. 한 wave 에서 일어난 일만 정하면 loop_v6.py (감시 루프의 글을 옮긴 것) 가 만든다.
기록의 꼴은 2026-12-08 실행 기록에서 가져오고, 값은 가짜로 채운다. 표준 라이브러리만 쓰고 커밋된 파일만 읽는다.
venv · numpy · COBYQA · 시험 · 게이트 · 판정기 v3 를 부르지 않는다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_correction_v6_20261230/judge_model_v6.py"""
import ast
import builtins
import datetime
import functools
import gc
import hashlib
import importlib.util
import itertools
import json
import marshal
import math
import multiprocessing
import os
import pickle
import re
import struct
import sys
import types
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sibling(name):
    """같은 폴더의 근거 모듈 (격리 모드에서는 그 폴더가 sys.path 에 없다)."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        sys.modules[name] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[name])
    return sys.modules[name]


LOOP = sibling("loop_v6")
BMS = HERE.parents[1]
NS, ARR, V1 = BMS / "reil_c6_rebuild_20261124", BMS / "reil_c4_arrays_20261013", BMS / "evidence" / "reil_opts2_impl_request_20261223"
RUN = BMS / "evidence" / "reil_c4a_20261208" / "run"

# ================================================================ 1. 판정기에 글자로 적어 두는 것
GEN = "cobyqa-opts-v2"
# 실행기가 읽은 자료의 지문 (반쪽 전지 하나 · 모형 열하나) 과 P0 와 견준 수 — 2026-12-08 의 기록에 있는 그대로
DATA_SEEN = {k: v for k, v in json.loads((RUN / "HEADER.json").read_text(encoding="utf-8")).items() if k in ("consumed", "p0_binding")}
OPT = {"disp": "False", "f_target": "-inf", "feasibility_tol": "1e-12", "final_tr_radius": "1e-06", "initial_tr_radius": "0.1", "maxfev": "2000",
       "maxiter": "4000", "scale": "True"}
IMPL = tuple(f"scipy/_lib/cobyqa/{n}.py" for n in ("framework", "main", "models", "problem", "settings"))
RADIUS, MAXFEV = 0.1, 2000
KINDS = (("J_V", "A0"), ("J_V", "A1"), ("J_V", "A2"), ("J_D", "A0"), ("rho", "A0"), ("J_Vs", "A0"), ("J_Vs", "A1"))
UNITS = tuple(f"{o}|{r}|{row}" for row in range(11) for o, r in KINDS)
BOX_OF = {"A0": "A0_their_box", "A1": "A1_A2_wide_box", "A2": "A1_A2_wide_box"}
PIN = {"units": UNITS, "seal": "dc4a6d04b23ea839d8a11080299811cdc0920ceacd67f72b1155c5128138d473",
       "options": "c678341e71db1818379304dbc0fde9e517643f9e4dddf97ebd48f3188478acff",
       "arrays": "861c33aceb40befd3f707f2aa0b53fe159031f75766e91fff765666254d8b06c"}
SMALL = ("J_V|A0|0", "J_V|A1|0", "J_D|A0|0", "rho|A0|0", "J_Vs|A0|0", "J_V|A0|1", "J_D|A0|1", "rho|A0|1", "J_V|A0|2", "J_D|A0|2", "rho|A0|2")
PIN_SMALL = dict(PIN, units=SMALL)                                   # 시험은 unit 표만 열하나로 줄인다
RECORDED = ("STORE_A.json", "HEADER.json", "IDENTITY.json", "ROWS_A.json", "COUNTS.json", "ROW_INTEGRITY_A.json", "WARNINGS.json", "RULE_A.json", "RESOURCES.json",
            "OPERATION.json")                                           # 끝 기록이 sha256 을 적는 열 파일 (감시 줄의 파일은 이름만 적힌다)
LIMIT_S, REMAIN_S = 900, 60.0                                           # unit 의 한도 · 이만큼도 남지 않으면 wave 를 부르지 않는다
TIMES = {"prep": 900.0, "measure": 25800.0, "clean": 600.0, "record": 900.0, "remaining_min": 60.0, "unit": 900.0, "child_wait": 28500.0}
CELLS = 11                                                             # 실행기는 시작할 때 셀마다 실험 곡선을 한 번 읽으며 같은 경고를 한 덩어리씩 적는다 (앞선 네 실행의 stderr 에서 모두 열한 덩어리)
LIMITS = {"grace": 20.0, "rss": 4294967296, "rss_gap": 5.0, "disk_new": 1073741824, "disk_free": 5368709120, "disk_gap": 15.0}
CHECKS = {"P1": "정리", "P2": "필수 증거", "P3": "반환 행 신원", "P4": "최종 반환 재검증", "P5": "unit 900 s", "P6": "용량"}
CLASSES = ("완료", "착수 뒤 중단", "미착수", "미완 (기타)")
RULE_HEADS = {"비용 표본 형식 오류 — task ": "format", "비용 중단 — ": "cost", "unit ": "unit", "StopRule_A 내부 예외 — ": "error"}      # 비용 규칙이 낸 중지의 머리 → 그 종류
WARN = ("warnings", "warnings_n_total", "warnings_n_distinct", "warnings_distinct_exact", "warnings_n_overflow", "warnings_n_truncated")
UNFINISHED = {"STARTED_INTERRUPTED": ("task_id", "worker", "state", "t_start_rel", "n_eval_observed", "elapsed_s", "interrupt_reason"),
              "NOT_STARTED": ("task_id", "worker", "state", "t_start_rel", "interrupt_reason")}
OPERATED = {"wave", "supervise_called", "reason", "first_unit", "task_ids", "n_tasks", "t0", "t0_utc", "remaining", "global_stop_returned"}      # 감시 줄과 운영 기록에 함께 있는 칸
LINE_KEYS = OPERATED | {"task_unit", "task_run_x0", "worker_assignment", "units", "post_checks"}
CALLED_KEYS = {"deadline_rel", "drain_ok", "exitcodes", "global_stop", "limits", "owned_alive_after", "samples", "structural", "t_return", "t_stop", "worker_deadline",
               "worker_end", "workers"}                                 # 부른 wave 의 줄에만 있는 칸
RETURNED = ("x", "fun", "status", "message", "nfev", "nit", "n_out_PE", "n_out_NE")      # 최적화 오류로 끝난 행에서만 null 인 칸
ASSESSED = ("value", "components", "reeval_error", "residuals", "feasibility_class", "active")      # 그 행에서 함께 null 인 재평가 칸
GIVEN = ("x", "fun", "status", "message", "nfev", "nit", "termination", "error")      # 최적화기가 돌아오자마자 행에 한꺼번에 적는 여덟 칸 (reil_c4_h.py:850–855)
FAILED = {**dict.fromkeys(RETURNED + ASSESSED), "termination": "solver_error", "witness": "invalid:SOLVER_ERROR"}      # 오류를 받은 행에 한꺼번에 적는 열여섯 칸 (reil_c4_h.py:860–863)
FINISHED = {"task_id", "run_id", "unit", "objective", "region", "row", "seed", "x0", "worker", "state", "termination", "witness", "error", "options_received", "n_eval",
            "n_nonfinite", "t_start_rel", "t_start", "t_end", "wall", "cpu", *RETURNED, *ASSESSED, *WARN, "x_base", "start_moved", "start_moved_any", "start_fixed",
            "start_projected", "x_first", "x_first_note"}               # 완료 행의 칸 마흔여덟 (라벨만 실패한 행에는 label_error 가 하나 더 있다)
VARS = ("m_P", "m_N", "d_P", "d_N")                                    # 점의 네 좌표의 이름 (reil_c4_h.py:55)
MAXITER = 4000
USUAL = tuple("RuntimeWarning: " + k for k in ("divide by zero encountered in divide", "invalid value encountered in add", "invalid value encountered in divide"))
# ↑ 평가 한 번이 늘 내는 경고의 글 셋. 2026-12-08 의 7,040 행 (평가 998,046 번) 에서 글은 이 셋뿐이고 수는 평가 한 번에 정확히 열여섯이다 — util 을 열어 본 것이 아니라 그 기록에서 잰 것이다
UNKNOWN_OPTION = "Unknown solver options"                              # 최적화기가 옵션 하나라도 모르면 내는 경고의 글 (reil_c4_h.py:1018) — 실행기는 이 글을 보면 전체를 멈춘다
LEFT_OVER_S, LEFT_OVER_B = 60.0, 64 * 1024 * 1024                      # 우리가 고른 두 폭 — 자식을 띄우고 끝내는 데 드는 시간 (2026-12-08 의 실행에서 0.973 s) · 메모리를 재는 두 방법의 어긋남
WORKERS = int(os.environ.get("REIL_WORKERS", "4"))                     # 나누어 세는 프로세스의 수 — 다른 계산과 기기를 나눠 쓸 때 줄인다 (결과는 같다)
NO_CALL = "fun 이 한 번도 불리지 않았다"                                # `fun` 이 불리지 않은 행에 적는 까닭 — 실행기가 적는 글은 이 하나다 (요청서 §4-4)
FAULT = {"kind", "origin", "stage", "type", "message", "traceback"}      # 오류 하나의 기록 (reil_c4_h.py:655)
SOURCES = tuple(f"scripts/{n}.py" for n in ("reil_c4a_run", "reil_c4_h", "reil_c4_hb", "reil_c4_monitor", "reil_c5_pilot", "reil_p0", "reil_c4_e3a"))      # 실행기가 읽는 소스 일곱의 차례 (reil_c4a_run.py:75)
LEAVES = ("reil_c4_e3a", "reil_c4_h", "reil_c4_hb", "reil_c4_monitor", "reil_c5_pilot")      # 이름으로 적재되는 모듈 다섯 (reil_c4a_launch.py:81)
THREADS = dict.fromkeys(("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"), "1")
BASIS = {"path": "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md", "opts_path": "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v6_20261228.md"}      # 구현 기준 둘 (reil_c4a_run.py:104 · 2b 가 더하는 이름)
LEDGER = "docs/REIL_PREREQUISITES_STATUS_20261004.md"                  # 승인 절을 읽는 원장 (reil_c4a_run.py:103)
INPUTS = {                                                             # 시작 식별이 읽는 입력의 기대값 — 봉인과 배열의 MANIFEST 는 PIN 에 있다 (reil_c4a_run.py:82 · :90–98 · :1598–1605 · reil_p0.py:48–51)
    "LFP_Data.xlsx": {"sha256": "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1", "bytes": 10841377},
    "util_LFP.py": {"sha256": "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76", "bytes": 33754},
    "P0_RESULT.json": {"sha256": "3875e65092b38c9b08c907926bd8d1f4ee25674c97c28b5ada935e9027d12a90"},
    "E3A_AGGREGATE.json": {"sha256": "f18f4bd3a571c82dc874f7f2457721b27e55666ebc01bcdffbdacef24da88142"},
    "E3A_END_RECORD.json": {"sha256": "2cc15f15a85633b63c34ab8765fc04328e9a830b9014e80eb0c499dd53ed9c42"},
    "E3A_HEADER.json": {"sha256": "da282ecc6c5f015094024b8faafd7613cf5b8ea97f97e91c812db758575306ec"},
    "E3A_IDENTITY.json": {"sha256": "ebc34350575a35f31032a7d3651d487a0ed6f108e8be17847cfd34487b7a205e"},
    "E3A_OPERATION.json": {"sha256": "8f5194a72b6204ce1b5f4b1ad421800bf8b9646d945dc418ddd1452736c8116c"},
    "E3A_RESOURCES.json": {"sha256": "f6c4e10cb67cb202f9c459530a834646f444d95389f79b56abf8d0a4ee37db37"},
    "E3A_ROWS.json": {"sha256": "2a8e53c981993841ae19aeb8feab4938c52aa53600b891a40b1f61c8a6452aa6"},
    "E3A_RULE.json": {"sha256": "ae802272ee99d6fac7ee2fa63b27c0376c9851b076e226bed99e394114aef02c"}}
INPUT_AT = {"P0_RESULT.json": "evidence/reil_p0_20261006/P0_RESULT.json",      # 저장소 안에 있는 입력의 자리 (reil_c4a_run.py:81 · :87)
            **{n: "evidence/reil_c4e1_20261106/run/" + n.removeprefix("E3A_") for n in INPUTS if n.startswith("E3A_")}}
EXTRA = {"bms-balancing/scripts/reil_c6_profile.py": {"bytes": 15915, "sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d"},
         "degradation-degeneracy/tools/env_profile.py": {"bytes": 22333, "sha256": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563"}}
# ↑ 소스 목록 밖에서 경로로 실행되는 두 파일 (reil_c4a_launch.py:57–59). 앞의 것은 2b 가 고치는 파일이라, 판정기 v4 에는 launcher 와 함께 고친 뒤의 값을 적는다
APPROVED = {"kind": "C4A_EXECUTION", "decision": "APPROVED", "scope": "C4-A phase_a 실자료 실행 1 회"}      # 실행기가 받는 승인은 이 하나다 (reil_c4a_run.py:105–107)
OTHER_STAGES = {"phase_b": {}, "unresolved": {"초과": 0, "실패": 0, "NOT_FOUND": 0}, "not_run_b_units": {}}      # 이 단계에서는 늘 비어 있는 셈 (reil_c4_hb.py:1389–1409)
RECORD_ORDER = ("STORE_A.json", "SUPERVISOR_A.jsonl", "HEADER.json", "IDENTITY.json", "ROWS_A.json", "COUNTS.json", "ROW_INTEGRITY_A.json", "WARNINGS.json", "RULE_A.json",
                "RESOURCES.json", "OPERATION.json", "END_RECORD.json")      # 실행기가 HEADER 에 적는 파일 이름의 차례 (reil_c4a_run.py:120 · :1865)
FLAGS = ("--venv", "--seal", "--seal-manifest-sha256", "--arrays", "--xlsx", "--util", "--sources", "--sources-sha256", "--execution-request", "--execution-request-sha256",
         "--approval-section", "--work", "--evidence", "--out")          # launcher 가 자식에게 주는 인자 열넷의 차례 (reil_c4a_launch.py:793–800)
ENDED = {0: ("converged", "The lower bound for the trust-region radius has been reached"), 5: ("budget", "The maximum number of function evaluations has been exceeded"),
         6: ("budget", "The maximum number of iterations has been exceeded")}      # 돌려받은 상태 → 끝난 까닭 (cobyqa/settings.py:13–21 · main.py:1451–1468) — 이 문제에서 날 수 있는 셋
NO_SOLUTION = [-2, "A linear algebra error occurred"]                  # 최적화기의 선형 계산이 실패한 끝 — 분류하지 못한 종료이고 실행 전체가 멈춘다
POINTS, ROUNDS = 9, 6                                                  # 최적화기가 늘 먼저 평가하는 점의 수 (cobyqa/models.py:72–84 · :660–677) · 반경이 0.1 에서 1e-06 까지 줄어드는 데 드는 반복의 아래 끝 (framework.py:1081–1112 — 느슨하다: 실제로 드는 수는 이보다 많고, 얼마나 많은지는 줄로 말하지 못한다)
KEPT, GAP = Fraction(OPT["feasibility_tol"]), Fraction(1, 10 ** 4)     # 최적화기가 제약을 지켰다고 보는 폭 · 두 어긋남의 간격 (d_P − d_N 의 하한 — 영역 A0 · A1)
HAIR = Fraction(1, 2 ** 48)                                            # 두 점 가운데 어느 쪽이 덜 어겼는지 실수의 끝자리가 가르는 폭 — 최적화기는 축척한 좌표에서, 우리는 되돌린 좌표에서 잰다. 곱 · 더하기 · 되돌리기의 반올림을 모두 더하고, 축척한 좌표가 [−1, 1] 을 끝자리만큼 벗어난 것까지 봐도 두 점의 차이에서 2.0e-15 를 넘지 않는다
NEAR_S = 10.0                                                          # 우리가 고른 폭 — 900 s 의 바로 아래 이만큼 안에서 끝난 unit 은 1저자가 본다 (2026-12-08 의 가장 긴 unit 은 136.1 s)
SAME_ENDS = 8                                                          # 우리가 고른 수 — 한 unit 에서 시작점이 다른데 돌려준 점이 비트까지 같은 행이 이만큼이면 우연으로 보지 않는다
PRINTED = "trust-region radius"                                        # 최적화기가 `disp` 를 켰을 때 실행마다 찍는 글 (cobyqa/main.py:515–524)


# ================================================================ 2. 계획 · 시작점의 식 · 읽기
def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    """정본 글자 — 형까지 같아야 같다 (1 ≠ true · 1 ≠ 1.0 · NaN = NaN)."""
    return json.dumps(o, ensure_ascii=False, sort_keys=True)


def eq(a, b):
    """정본 글자가 같은가 — marshal 바이트가 같으면 형 · 값 · 차례가 모두 같으므로 글자를 만들지 않는다 (같은 뜻이고 빠르다)."""
    return marshal.dumps(a, 2) == marshal.dumps(b, 2) or canon(a) == canon(b)


def same(d, k, v):
    """그 칸이 있고 정본 글자가 같은가."""
    return isinstance(d, dict) and k in d and eq(d[k], v)


def npy(b):
    n = struct.unpack("<H", b[8:10])[0]
    assert b[:6] == b"\x93NUMPY" and ast.literal_eval(b[10:10 + n].decode("latin1")) == {"descr": "<f8", "fortran_order": False, "shape": (64, 4)}
    v = struct.unpack("<256d", b[10 + n:])
    return [list(v[i * 4:(i + 1) * 4]) for i in range(64)]


def shift_one(z, r):
    h = r / 2
    if z <= -1 + h:
        z = -1
    if -1 + h < z <= -1 + r:
        z = min(-1 + r, 1)
    if z >= 1 - h:
        z = 1
    if 1 - r <= z < 1 - h:
        z = max(1 - r, -1)
    return z


CACHE = {}


def predict(x0, lo, hi):
    """요청서 §4-3 의 식 — 예측 다섯 칸."""
    key = (*x0, *lo, *hi)
    if key not in CACHE:
        n = len(x0)
        tol = 10.0 * 2.0 ** -52 * max(float(n), 1.0) * max([1.0] + [abs(v) for v in lo + hi])
        base, moved, fixed = [], [], []
        for j, (v, a, b) in enumerate(zip(x0, lo, hi)):
            if abs(a - b) < tol:
                base.append(min(max(0.5 * (a + b), a), b))
                moved.append(False)
                fixed.append(j)
                continue
            x, f, s = min(max(v, a), b), 0.5 * (b - a), 0.5 * (b + a)
            z0 = (x - s) / f
            z = float(shift_one(z0, min(RADIUS, 1.0)))
            base.append(min(max((z + 0.0) * f + s, a), b))
            moved.append(z != z0 and not ((x == a and z == -1.0) or (x == b and z == 1.0)))
        CACHE[key] = {"x_base": base, "start_moved": moved, "start_moved_any": any(moved), "start_fixed": fixed,
                      "start_projected": [j for j in range(n) if not lo[j] <= x0[j] <= hi[j]]}
    return CACHE[key]


ONE_BITS = struct.unpack("<q", struct.pack("<d", 1.0))[0]              # 1.0 의 비트를 정수로 읽은 것 — 0 이상인 실수는 이 정수의 차례가 수의 차례다


@functools.lru_cache(maxsize=None)
def ways_to(v, a, b):
    """돌려준 좌표 v 를 내는 축척한 좌표 z 가 [−1, 1] 에 몇이나 있는가. 최적화기는 z 를 그 안에 넣은 뒤 z × 반폭 + 중심을 상자에 넣어 돌려준다 (cobyqa/problem.py:735–737 · :1146–1148 · :1292–1296 · main.py:1446 · :1471) —
    그래서 0 에 가까운 수 가운데는 어느 z 에서도 나오지 않는 것이 있고, 하나에서만 나오는 것도 있다. z 가 커지면 결과가 작아지는 일은 없으므로, 실수의 차례대로 이진 탐색해 v 를 내는 처음과 끝을 찾는다."""
    half, mid = 0.5 * (b - a), 0.5 * (b + a)

    def z_of(n):                                                       # 0 에서 n 째 실수 (음수면 아래로)
        z = struct.unpack("<d", struct.pack("<q", abs(n)))[0]
        return z if n >= 0 else -z

    def first(past):
        low, top = -ONE_BITS, ONE_BITS + 1
        while low < top:
            m = (low + top) // 2
            low, top = (low, m) if past(min(max(z_of(m) * half + mid, a), b)) else (m + 1, top)
        return low
    return first(lambda y: y > v) - first(lambda y: y >= v)


NINE = {}


def first_nine(x0, lo, hi):
    """최적화기가 늘 먼저 평가하는 아홉 점 — 옮긴 시작점, 거기서 네 좌표를 하나씩 반경만큼 올린 것과 내린 것 (끝에 붙은 좌표는 안쪽으로 반경과 그 두 배). 돌려받았다면 적혔을 비트 그대로다
    (cobyqa/models.py:33–91 · problem.py:1130–1148 · :1292–1296). 평가한 점도 비트까지 이것이다 (`filter_v6.py` 가 봉인 시작점 모두에서 견준다). → [(점, 그 점의 바이트, 끝자리가 갈리는 좌표에 놓였는가, 그 두 어긋남이 덜 어긴 좌표에서도 나오는가 (`closer`), 앞의 점보다 모두 덜 어겼는가 (None 은 실수의 끝자리가 가른다), 간격 제약을
    어긴 만큼)] — 그런 좌표에 놓였으면, 뒤에 평가한 상자의 끝 자신도 이 점의 비트로 돌아온다 (`on_the_edge`)."""
    r = min(RADIUS, 1.0)
    key = (r, *x0, *lo, *hi)
    if key not in NINE:
        half, mid = [0.5 * (b - a) for a, b in zip(lo, hi)], [0.5 * (b + a) for a, b in zip(lo, hi)]
        was = [(min(max(v, a), b) - s) / f for v, a, b, f, s in zip(x0, lo, hi, half, mid)]
        base = [float(shift_one(z, r)) for z in was]
        ups = [-r if z == 1.0 else r for z in base]
        downs = [2.0 * r if w <= -1.0 + 0.5 * r else -2.0 * r if z == 1.0 else -r for w, z in zip(was, base)]
        NINE[key] = []
        for j, step in ((0, 0.0), *enumerate(ups), *enumerate(downs)):
            z = [v + (step if k == j else 0.0) for k, v in enumerate(base)]
            p = [min(max(min(max(v, -1.0), 1.0) * f + s, a), b) for v, f, s, a, b in zip(z, half, mid, lo, hi)]
            near = {nearer((over(p), p[2:]), (gap, q[2:])) for q, *_, gap in NINE[key]}
            NINE[key].append((p, marshal.dumps(p, 2), on_the_edge(p, (lo, hi)), closer(z, lo, hi), False if near & {-1, 0} else None if None in near else True, over(p)))
    return NINE[key]


def closer(z, lo, hi):
    """축척한 좌표 z 에서 평가한 점의 d_P 와 d_N 이, 그보다 덜 어긴 축척한 좌표에서도 나오는가 → (d_P 가, d_N 이). 최적화기는 간격 제약을 축척한 그 둘로만 재고 (cobyqa/problem.py:742–749 · :809 · :1150–1190) d_P 가 클수록, d_N 이 작을수록
    덜 어긴다. 되돌리는 셈은 수의 차례를 지키므로 바로 옆의 수만 되돌려 보면 된다. 끝에 놓인 좌표는 [−1, 1] 의 바로 바깥을 평가했을 수도 있다 — 돌려줄 때 그 안에 넣으므로 같은 수가 된다 (:1292–1296)."""
    def back(v, a, b):
        return min(max(min(max(v, -1.0), 1.0) * (0.5 * (b - a)) + 0.5 * (b + a), a), b)
    return tuple(back(math.nextafter(v, way), a, b) == back(v, a, b) for v, way, a, b in zip(z[2:], (math.inf, -math.inf), lo[2:], hi[2:]))


def unmoved(x0, lo, hi):
    """옮기기 앞의 시작점을 축척했다가 되돌린 것. 첫 평가에서 util 이 선형 계산 오류를 내면 목록이 비어, 최적화기가 이 점을 새로 평가해 돌려준다 (cobyqa/main.py:567–576 · problem.py:710 · :751 · :1213–1215)."""
    half, mid = [0.5 * (b - a) for a, b in zip(lo, hi)], [0.5 * (b + a) for a, b in zip(lo, hi)]
    z = [(min(max(v, a), b) - s) / f for v, a, b, f, s in zip(x0, lo, hi, half, mid)]
    return [min(max(min(max(v, -1.0), 1.0) * f + s, a), b) for v, f, s, a, b in zip(z, half, mid, lo, hi)]


def over(p):
    """점 p 가 간격 제약을 어긴 만큼 (지켰으면 0)."""
    return max(GAP - Fraction(p[2]) + Fraction(p[3]), Fraction(0))


def nearer(a, b):
    """점 a 가 b 보다 간격 제약을 덜 어겼는가 — 1 그렇다 · 0 똑같다 · -1 더 어겼다 · None 실수의 끝자리가 가른다 (어느 쪽도 될 수 있다). 점 = (어긴 만큼, 그것을 정하는 두 좌표 — 아홉 뒤에 평가한 점이면 None)."""
    (g, p), (h, q) = a, b
    if g == h == 0 or p and p == q:
        return 0
    return None if abs(g - h) <= HAIR else 1 if g < h else -1


def npy_name(region, seed):
    return f"sobol_{BOX_OF[region]}_seed{seed}.npy"


PLANS = {}


def plan(units, not_run, points):
    """`make_plan` 의 결과를 한 번만 만든다 (모형을 빨리 돌리려는 것이다 — 규칙이 아니다)."""
    key = (tuple(units), tuple(sorted(u for u in units if u in not_run)), id(points))
    if key not in PLANS:
        PLANS[key] = make_plan(units, not_run, points)
    return PLANS[key]


def make_plan(units, not_run, points):
    """판정기가 스스로 만드는 계획 — 첫 wave = ρ 밖 unit 가운데 미실행이 아닌 것 (표의 순서) · 그 뒤 ρ 마다 wave 하나 · 작업 번호는 0 부터 이어서."""
    waves = [[u for u in units if not u.startswith("rho|") and u not in not_run]] + [[u] for u in units if u.startswith("rho|") and u not in not_run]
    out, tid = [], 0
    for us in filter(None, waves):
        tasks = []
        for u in us:
            o, r, row = u.split("|")
            for rid in range(128):
                seed, i = divmod(rid, 64)
                tasks.append({"task_id": tid, "run_id": rid, "unit": u, "objective": o, "region": r, "row": int(row), "seed": seed,
                              "x0": points[npy_name(r, seed)][i], "worker": tid % 4})
                tid += 1
        out.append(tasks)
    return out


ROW_ID = ("run_id", "unit", "objective", "region", "row", "seed", "x0", "worker")


def best(rows):
    """행에서 다시 구한 J0 — 증인이 valid 인 행의 `value` 가운데 최소 (기록의 summaries 를 믿지 않는다)."""
    v = [r["value"] for r in rows if r.get("witness") == "valid"]
    return min(v) if v else None


# ================================================================ 3. 두 항목 (요청서 v6 §4-7) — need(이름, 자리, 맞는가). 처음 어긋난 거부의 번호와 이름이 결과이고, 거부가 없으면 어긋난 보류의 목록이 결과다
# 어긋나면 거부가 아니라 보류인 확인 — 유효한 실행 (승인한 명령 그대로 돌고 · 사람이 손대지 않았고 · 실행기가 유효하다고 적고 launcher 가 인계를 허용한 것) 도 걸릴 수 있다. {(이름, 자리): 어떻게}. 여기 없는 확인은 모두 거부다. 확인을 하다 난 예외도 보류다 (`judge` — 이름 `unreadable`)
HOLD = {
    ("missing_stop", "끝나지 않은 작업"): "작업이 끝났다는 통지를 큐가 잃으면 (`loop_v6.py` 의 '빠진 통지') 감시는 그 행을 끝난 것으로 적지 못한 채 중지 없이 끝난다",
    ("unit_verdict", "900 s 바로 아래"): "끝이 890 – 900 s 인 unit 은 정상으로도 나온다 — 인계가 걸린 경계라 사람이 본다",
    ("row_result", "끝자리 좌표의 두 수"): "돌려준 점이 축척을 되돌린 아래 끝이면 평가한 점은 상자의 끝 자신이었을 수 있어, 다시 계산한 값이 다를 수 있다 (한쪽만 유한하지 않을 수도 있다)",
    ("row_result", "끝자리 좌표의 재평가 오류"): "같은 까닭으로, 최적화 때는 값을 얻은 자리에서 재평가만 실패할 수 있다",
    ("row_result", "값이 없던 행"): "최적화기는 유한하지 않은 값을 모두 같은 수로 받는다 (cobyqa/problem.py:901–905) — 값을 하나도 얻지 못한 행의 길은 목적함수와 상관없이 하나다. 첫 점이 간격 제약을 지켰으면 (제약이 없는 A2 도) 그 길에서는 반경이 줄기만 해서, 평가 2,000 번에 닿기 훨씬 앞에서 분류하지 못한 끝으로 끝나고 실행 전체가 멈춘다. 다만 보간 식이 거의 풀리지 않는다는 표시 (models.py:568–571) 가 이어지지 않는다는 것, 첫 점이 어긴 행도 그렇게 끝난다는 것, 같은 수를 넣은 선형 계산이 작업자가 달라도 비트까지 같다는 것을 소스의 줄로는 말할 수 없다",
    ("row_type", "제곱근의 크기"): "J_V 와 J_D 는 제곱근이다 (reil_c4_h.py:468–471) — 배정도 실수의 제곱근은 2.2e-162 와 1.4e154 사이에 있고 (0 은 따로), 1.5e-154 아래에서는 띄엄띄엄 있다. 그런데 배정도로 바꾸는 것은 제곱근을 구한 뒤라, util 이 더 넓은 형의 수를 돌려주면 그 밖의 값도 나온다",
    ("row_type", "프로세서 시간"): "두 시계의 어긋남과 통지를 보내는 가닥의 몫으로 봐준 1 s 는 우리가 골랐다",
    ("row_type", "경고와 평가 수"): "평가마다 나는 경고의 수가 한 기록 안에서 모두 같다는 것은 2026-12-08 의 기록에서 잰 버릇이다 (그때는 평가마다 16) — util 의 코드로 보인 것이 아니다",
    ("row_type", "오류의 이름"): "행에 적고 이어 간 오류의 이름이 전체를 멈추는 다섯의 하나거나, 처음 아홉 평가 안에서 났다는 선형 계산 오류여도 (최적화기가 제 것으로 받아 돌아온다 — cobyqa/main.py:525–576), 이름만 같은 다른 종류의 예외였을 수 있다 — 실행기는 종류로 가르고 (reil_c4_h.py:672–676) 기록에는 이름만 남는다",
    ("entry_task", "마지막 말 뒤의 메모리 오류"): "큐는 글을 버퍼에 넣고 나서 알린다 (multiprocessing/queues.py:95–96) — 작업자가 마지막 말을 넣은 바로 그 줄에서 메모리가 모자라면 번호 없는 사건을 하나 더 보낸다",
    ("entry_form", "오류의 이름"): "행에 적고 이어 갔을 오류의 이름으로 적힌 구조 사건도, 전체를 멈추는 다섯의 아래에 있는 같은 이름의 예외였을 수 있다",
    ("partial_type", "오류의 이름"): "완료된 행의 '오류의 이름' (`row_type`) 과 같은 까닭이다",
    ("partial_type", "경고와 평가 수"): "완료된 행의 '경고와 평가 수' (`row_type`) 와 같은 까닭이다 — 평가마다 같은 수가 난다는 것은 잰 버릇이다",
    ("partial_type", "메모리 오류로 끊긴 칸"): "메모리는 어느 줄에서나 모자랄 수 있다 — 경고 하나를 세고 저장하기 앞이나 여러 칸을 한꺼번에 채우던 중이면 앞의 것만 남는다",
    ("partial_no_call_error", "세기 앞의 메모리 오류"): "`fun` 에 들어와 평가를 세기 바로 앞에서 메모리가 모자랄 수 있다",
    ("rule_record", "tick 이 없는 부름"): "비용 규칙이 안에서 난 예외의 까닭을 적다가 메모리가 한 번 더 모자라면 부른 수만 오르고 tick 이 남지 않는다 (reil_c4a_run.py:833–845)",
    ("rule_record", "멈춘 wave 의 unit"): "멈춘 wave 에서 어느 작업이 언제 끝났는지는 그 실행이 스스로 적은 시각과 셈에만 있고, 통지가 늦거나 빠지는 데에 코드의 상한이 없다 — 적힌 것이 서로 맞아도 끝난 것과 끝났다고 적은 것을 가를 수 없어 사람이 본다",
    ("twin_rows", "불리지 않음"): "SciPy 는 상자를 시작점에 맞추다가 난 예외를 종류와 상관없이 ValueError 로 바꾼다 (scipy/optimize/_minimize.py:1113–1117) — 거기서 메모리가 모자라면 전체가 멈추지 않고 그 행 하나만 `fun` 앞에서 끝난 것으로 적힌다",
    ("post_items", "세지 않은 용량 표본"): "용량 확인도 표본이 수인지 같은 함수로 본다 (reil_c4a_run.py:954–970) — 거기서 메모리가 모자라면 한도를 넘은 표본을 세지 못하고, 멈춘 까닭이 다른 것이면 사후 검사에 적히지 않는다",
    ("resources_copy", "표본의 요약"): "표본이 수인지 보다가 난 예외를 실행기는 '수가 아니다' 로 읽는다 (reil_c4a_run.py:172–179) — 거기서 메모리가 모자라면 그 표본만 요약에서 빠지고, 유효성은 그것을 보지 않는다",
    ("twin_rows", "넘친 비"): "실행기는 제곱근을 구한 뒤에 배정도로 바꾼다 (reil_c4_h.py:468–471) — util 이 더 넓은 형의 수를 돌려주면 유한한 두 성분의 비도 넘칠 수 있고, util 을 열지 않고는 그 형을 말할 수 없다",
    ("twin_rows", "둘째 평가의 오류가 난 점의 값"): "둘째 평가에서 난 오류는 난 점이 둘 가운데 하나다 — 첫 평가가 선형 계산 오류로 실패하면 최적화기가 그것을 받고 옮기기 앞의 시작점을 새로 평가하므로 (cobyqa/main.py:565–576 · problem.py:1213–1215), 거기서 또 난 것도 둘째 평가의 것이다. 어느 쪽인지는 오류의 이름으로만 가른다",
    ("twin_rows", "다른 시작점의 같은 점"): "다른 시작점이 비트까지 같은 점에 닿는 일을 코드가 막지 않는다 — 여덟은 우리가 골랐다",
    ("handoff_list", "완료 대조의 메모리 오류"): "인계를 정하면서 unit 의 완료를 견주다가 메모리가 모자라면, 다 끝난 unit 도 '미완' 으로 빠지고 실행은 유효로 남는다 (reil_c4a_run.py:1563–1568)",
    ("stop_text", "수 대신 적힌 이름"): "규칙이 까닭에 넣을 수를 글로 바꾸다가 메모리가 모자라면 그 수 대신 형의 이름이 적힌다 (reil_c4a_run.py:199–203)",
    ("stop_text", "다 읽지 못한 큐"): "끝난 작업자를 보고 큐를 비우다가 난 예외를 감시는 보지 않는다 (reil_c4_monitor.py:270–271 · :296) — 그러면 끝을 알린 작업자도 말없이 끝났다고 적힌다",
    ("rule_record", "판정 함수의 메모리 오류"): "비용 표본을 판정하는 함수의 예외는 글로 바뀌어 형식 오류로 세어진다 (reil_c4a_run.py:318–321) — 멀쩡한 행에서도 메모리가 모자라면 그 까닭으로 멈춘다",
    ("handoff_unobserved", ""): "첫 호출을 하나도 관측하지 못한 unit 도 실행기는 인계할 수 있다 (128 행이 모두 첫 평가 앞에서 최적화 오류로 끝난 것)",
    ("nothing_checked", ""): "첫 wave 가 아무것도 돌려받기 앞에 멈춘 실행도 유효하다",
    ("header_copy", "읽은 자료의 지문"): "2026-12-08 의 값과 견준다 — 그 뒤에 환경을 다시 지었고, 지문은 수를 다루는 라이브러리의 끝자리에 달려 있다",
    ("deadline_copy", "준비의 끝의 위쪽"): "HEADER 를 만든 때에서 실행을 시작한 때까지의 1 s 는 우리가 골랐다",
    ("deadline_copy", "마지막 반환 뒤"): "기록을 쓰는 데 드는 시간의 60 s 는 우리가 골랐다",
    ("launcher_copy", "기다린 시간의 위쪽"): "자식을 띄우고 끝내는 데 드는 시간의 60 s 는 우리가 골랐다",
    ("launcher_copy", "기다리는 한도의 아래쪽"): "launcher 가 자식을 띄우기 앞에 쓴 시간에는 상한이 없다 — 300 s 를 넘기면 한도가 실행기의 한도 넷의 합보다 짧아진다",
    ("launcher_copy", "메모리"): "두 방법으로 잰 메모리의 어긋남 64 MiB 는 우리가 골랐다",
    ("launcher_copy", "정리 마감"): "마감 안에 돌아온 실행도 기록을 쓰고 끝나는 동안 그 마감을 지날 수 있다 — 언제 돌아왔는지는 실행기의 기록에만 있어 사람이 본다",
    ("output_size", "줄지 않음"): "바깥 단계 실행기가 그 폴더에 쓰는 작은 파일이 표본 하나에서만 두 번 세어질 수 있다",
    ("output_size", "끝 기록을 쓰기 전"): "봐주는 바이트를 우리가 골랐다",
    ("output_size", "돌아온 행의 수"): "행마다 같은 덩어리 하나를 적는다는 것은 2026-12-08 의 버릇이고, 행과 무관한 글의 바이트는 우리가 골랐다",
    **{("loop_relation", name): text for name, text in LOOP.HELD.items()}}


class Bad(Exception):
    pass


PASSED = {}                                                            # `Need.once` 의 기억
PLAIN = False                                                          # 참이면 기억을 쓰지 않는다 — 두 길의 결과가 같은지를 자체 점검 C 의 끝이 본다


def print_of(*parts):
    """내용의 지문 — marshal 바이트의 sha256 (형 · 값 · 차례가 모두 같아야 같다). bytes 는 이미 만든 바이트다"""
    return hashlib.sha256(b"".join(v if type(v) is bytes else marshal.dumps(v, 2) for v in parts)).digest()


class Need:
    def __init__(self, item, skip, used):
        self.item, self.skip, self.used, self.n, self.prints, self.held = item, skip, used, 1, {}, []

    def once(self, what, content, look):
        """이 내용이 look() 의 확인을 모두 지난 적이 있으면 다시 보지 않는다. 규칙이 아니라 속도를 위한 것이다 — 어긋난 것은 기억하지 않으므로 까닭은 늘 새로 나온다."""
        key = (what, content, self.skip)
        if PLAIN or key not in PASSED:
            outer, self.used, n = self.used, set(), len(self.held)
            try:
                got = look()
            finally:
                inner, self.used = frozenset(self.used), outer
                outer |= inner
            if len(self.held) > n:
                return got
            if len(PASSED) > 200000:
                PASSED.clear()
            PASSED[key] = got, PASSED.setdefault(inner, inner)
            return got
        got, inner = PASSED[key]
        self.used |= inner
        return got

    def at(self, n):
        self.n = n
        return self

    def __call__(self, name, where, ok):
        key = (self.item, self.n, name, where)
        self.used.add(key)
        if ok or key in self.skip:
            return
        if (name, where) not in HOLD:
            raise Bad(name, where)
        self.held.append(key[1:])                                      # 보류 — 적어 두고 끝까지 본다. 뒤에서 거부가 나오면 거부다


def start_match(rec, pin, need):
    m, s, ls, end = rec["mat"], rec["STORE_A"], rec["SUPERVISOR_A"], rec["END_RECORD"]
    rows_a, nr, pa, den, run, units = rec["ROWS_A"]["rows"], s["not_run"], s["phase_a"], s["rho_denominators"], end["runner"], list(pin["units"])
    seen = dict.fromkeys(("checked", "observed", "unobserved", "partials", "partials_unobserved", "not_returned", "not_started"), 0)
    # 1. 재료의 바이트
    need.at(1)
    need("seal_manifest", "", m["seal_sha"] == pin["seal"])
    need("arrays_manifest", "", m["arr_sha"] == pin["arrays"])
    need("box_file", "", m["box_sha"] == m["seal"].get("SOBOL_PHASE_A.json"))
    in_box = {f"sobol_{k}.npy": v["npy_sha256"] for k, v in m["box"]["arrays"].items()}
    for where, d in (("봉인 MANIFEST", m["seal"]), ("배열 MANIFEST", m["arr"]), ("상자 파일", in_box)):
        need("npy_files", where, all(m["npy_sha"][n] == d.get(n) for n in m["npy_sha"]))
    for n in RECORDED:
        need("record_files", n, m["rec_sha"][n] == end["records_before_end"]["files"].get(n))
    need("record_files", "END_RECORD.json", m["rec_sha"]["END_RECORD.json"] == rec["RUN_A"]["record"]["files"].get("END_RECORD.json"))
    # 2. 미실행 규칙 · 중지 · ρ
    need.at(2)
    if end["waves"] == 0 and type(end["waves"]) is int:
        need("waves_zero", "준비가 마감을 넘김", end["prep_exceeded"] is True)
        need("waves_zero", "모두 비었음", not (s["planned_units"] or nr or pa or den or s["next_task_id"] or rows_a or ls or end["handoff"]["units"]))
        need("waves_zero", "부른 수 0", eq([run[k] for k in ("calls", "supervise_calls", "supervisor_lines", "persistent_stop")], [0, 0, 0, None]))
        copies(rec, need, [], units, [], {})
        return dict(seen, note="볼 행 없음")
    need("waves_zero", "wave 가 있으면 준비가 마감 안", end["prep_exceeded"] is False)
    need("planned_units", "", s["planned_units"] == units)
    stops = [ln["global_stop_returned"] for ln in ls]
    need("stop", "마지막 줄에만", all(v is None for v in stops[:-1]))
    need("stop", "끝 기록과 같음", "persistent_stop" in run and run["persistent_stop"] == (stops[-1] if stops else None))
    for ln in ls:
        if ln["supervise_called"] is True:
            g, r = ln.get("global_stop", 0), ln["global_stop_returned"]
            need("stop", "감시의 중지와 같음", g is None or r == g)
            need("stop", "까닭이 있음", (r is None) == (g is None and ln.get("post_checks") == []))
    need("not_run_reason", "표 밖의 이름", set(nr) <= set(units))
    for r in (r for rs in pa.values() for r in rs):
        if r.get("state") == "COMPLETED" and r.get("witness") == "valid":
            c = r.get("components")
            need("valid_value", "", num(r.get("value")) and (r.get("objective") != "rho" or num(c["J_V"]) and num(c["J_D"])))
    ran = [u for u in units if u not in nr]
    for u in units:
        kind, _, row = u.split("|")
        why = nr[u].get("category") if u in nr else None
        if kind == "J_Vs":
            need("not_run_reason", "J_Vs", why == "NOT_RUN:ENDPOINT_GATE")
        elif kind != "rho":
            need("not_run_reason", "J_V · J_D", u not in nr)
        else:
            pair = [pa.get(f"{d}|A0|{row}", []) for d in ("J_V", "J_D")]
            j0 = [best(rs) for rs in pair]
            blocked = (after_stop(u, units, nr, stops) or any([r.get("state") for r in rs] != ["COMPLETED"] * 128 for rs in pair)
                       or any(v is None or not math.isfinite(v) or v <= 0 for v in j0))
            if u in nr:
                need("not_run_reason", "ρ", why == "NOT_RUN:RHO_PRECONDITION")
                need("rho_not_run_without_cause", "", blocked)
                continue
            need("rho_run_without_precondition", "", not blocked)
            need("rho_denominators", "값", same(den, u, j0))
            for r in pa.get(u, []):                                   # 증인이 아닌 행의 값도 같은 식으로 나온다 — 성분 하나라도 유한하지 않으면 NaN 이다 (reil_c4_h.py:474–480)
                if r.get("state") == "COMPLETED" and (r.get("witness") == "valid" or r.get("value") is not None):
                    c = r.get("components")
                    need("rho_value", "", isinstance(c, dict) and (r["value"] == max(c["J_V"] / j0[0], c["J_D"] / j0[1]) if num(c["J_V"]) and num(c["J_D"]) else r["value"] != r["value"]))
    need("rho_denominators", "이름", set(den) == {u for u in ran if u.startswith("rho|")})
    # 3. 계획
    need.at(3)
    p = plan(units, nr, m["npy"])
    need("next_task_id", "", same(s, "next_task_id", sum(map(len, p))))
    # 4. 감시 기록
    need.at(4)
    need("line_count", "", len(ls) == len(p))
    for k, (ln, tasks) in enumerate(zip(ls, p)):
        t = {str(x["task_id"]): x for x in tasks}
        for key, v in (("wave", k + 1), ("n_tasks", len(tasks)), ("first_unit", tasks[0]["unit"]), ("task_ids", [tasks[0]["task_id"], tasks[-1]["task_id"]]),
                       ("task_unit", {i: x["unit"] for i, x in t.items()}), ("task_run_x0", {i: [x["run_id"], x["x0"]] for i, x in t.items()}),
                       ("worker_assignment", {i: x["worker"] for i, x in t.items()})):
            need("line_plan", key, same(ln, key, v))
        us = list(dict.fromkeys(x["unit"] for x in tasks))
        state = {u: [r.get("state") for r in pa.get(u, [])] for u in us}
        flawed = {u: [r["task_id"] for r in pa.get(u, []) if r.get("state") == "COMPLETED" and not row_ok(r, ln["t0"])[0]] for u in us}
        unfinished = {u for u in us if any(v != "COMPLETED" for v in state[u])}
        called = ln["supervise_called"] is True
        if called:
            need("called_line", "칸의 이름", set(ln) == LINE_KEYS | CALLED_KEYS)
            need("called_line", "구조 목록이 있음", isinstance(ln.get("structural"), list))
            need("called_line", "까닭 칸은 null", same(ln, "reason", None))
        else:
            need("uncalled_line", "표지", ln["supervise_called"] is False)
            need("uncalled_line", "까닭 = 중지", isinstance(ln.get("reason"), str) and ln["reason"] != "" and ln["reason"] == ln["global_stop_returned"])
            need("uncalled_line", "칸의 이름", set(ln) == LINE_KEYS)
            need("uncalled_line", "행이 모두 시작 안 함", all(v == "NOT_STARTED" for u in us for v in state[u]))
        need("line_time", "남은 시간", ln["remaining"] == end["deadlines"]["D_meas"] - ln["t0"])
        need("line_time", "부르는 조건", called == (ln["remaining"] > REMAIN_S))
        need("missing_stop", "구조 사건", ln["global_stop_returned"] is not None or all(LOOP.spare_word(e) for e in ln.get("structural") or []))
        need("missing_stop", "끝나지 않은 작업", ln["global_stop_returned"] is not None or not unfinished)
        need("unit_verdict", "이름", isinstance(ln.get("units"), dict) and set(ln["units"]) == set(us))
        for u in us:
            v = ln["units"][u]
            need("unit_verdict", "미완 표시", (v.get("p5") == "INCOMPLETE") == (u in unfinished))
            need("unit_verdict", "행의 시각", u in unfinished or v["p5"] in (p5_told(pa[u], ln["t0"])[0], "UNDETERMINED"))
            need("unit_verdict", "900 s 바로 아래", v["p5"] != "WITHIN_900" or max(r["t_end"] for r in pa[u]) - ln["t0"] - min(r["t_start_rel"] for r in pa[u]) <= LIMIT_S - NEAR_S)
            need("unit_verdict", "P4", v.get("p4_ok") is (flawed[u] == []))
        need("post_checks", "목록", isinstance(ln["post_checks"], list))
        need("post_checks", "P5", [(f["unit"], f["value"]["item"]) for f in ln["post_checks"] if f["check"] == "P5"]
             == [(u, ln["units"][u]["p5"]) for u in us if ln["units"][u]["p5"] not in ("WITHIN_900", "INCOMPLETE")])
        need("post_checks", "P4", {(f["unit"], f["task_id"]) for f in ln["post_checks"] if f["check"] == "P4"} == {(u, tid) for u in us for tid in flawed[u]})
        why = ln["global_stop"] if called else ln["reason"]
        need("row_reason", "", all(eq(r.get("interrupt_reason"), LOOP.LEFT_BEHIND if why is None and r["state"] == "NOT_STARTED" else why) for u in us for r in pa[u] if r["state"] != "COMPLETED"))
    times = [end["deadlines"]["t_run0"]] + [v for ln in ls for v in (ln["t0"], ln.get("t_return", ln["t0"]))] + [end["deadlines"]["t_rec0"]]
    need("line_time", "차례", all(a <= b for a, b in zip(times, times[1:])))
    need("call_counts", "wave 의 수", all(same(d, k, len(ls)) for d, k in ((end, "waves"), (run, "calls"), (run, "supervisor_lines"))))
    need("call_counts", "부른 수", same(run, "supervise_calls", sum(ln["supervise_called"] is True for ln in ls)))
    # 5. 행의 신원과 순서
    need.at(5)
    order, by, wave_of = [], {}, {}
    for k, tasks in enumerate(p):
        for x in tasks:
            if x["unit"] not in by:
                order.append(x["unit"])
            by.setdefault(x["unit"], []).append(x)
            wave_of[x["task_id"]] = k
    need("unit_set", "", set(pa) == set(order))
    raw = []
    for u in order:
        need("task_order", "", eq([r.get("task_id") for r in pa[u]], [x["task_id"] for x in by[u]]))
        for r, x in zip(pa[u], by[u]):
            raw.append(marshal.dumps(r, 2))
            need.prints[id(r)] = print_of(raw[-1], x)
            need.once("row_place", need.prints[id(r)], lambda: row_place(need, r, x))
    need("rows_copy", "", type(rows_a) is list and len(raw) == sum(len(pa[u]) for u in order) and [marshal.dumps(r, 2) for r in rows_a] == raw or eq(rows_a, [r for u in order for r in pa[u]]))
    # 6. 완료 행의 시작점 · 결과 칸
    need.at(6)
    boxes = {r: m["box"]["boxes"][k] for r, k in BOX_OF.items()}
    count, sides = {u: dict.fromkeys(tuple(seen)[:6], 0) for u in order}, {r: marshal.dumps(v, 2) for r, v in boxes.items()}
    for u in order:
        for r, x in zip(pa[u], by[u]):
            if r["state"] == "COMPLETED":
                o = need.once("row_done", need.prints[id(r)] + sides[x["region"]], lambda: row_done(need, r, x, boxes))
                count[u]["checked"] += 1
                count[u]["observed" if o else "unobserved"] += 1
    rate = [warnings_a_call(r, r["error"]) for rs in pa.values() for r in rs if r["state"] == "COMPLETED" and r["n_eval"]]
    need("row_type", "경고와 평가 수", one_rate(rate))
    # 7. 구조 중지의 부분 기록
    need.at(7)
    task = {x["task_id"]: x for u in order for x in by[u]}
    row = {r["task_id"]: r for u in order for r in pa[u]}
    times = {}
    for k, ln in enumerate(ls):
        for e in ln.get("structural") or []:
            tid = e.get("task_id", 0.5)
            if tid is None:                                          # 규칙 · 작업자 자체의 사건 — 번호가 없는 것이 정상 (작업 0 과 다르다)
                need("entry_task", "번호 없는 항목의 꼴", "partial" not in e and ((e.get("origin"), e.get("stage")) == ("ours", "stop_rule")
                                                                        or e.get("origin") == "worker" and "stage" not in e))
                need("entry_task", "규칙의 사건은 맨 앞에 하나", e.get("stage") is None or [v.get("stage") == "stop_rule" for v in ln["structural"]].count(True) == 1 and e is ln["structural"][0])
                need("entry_form", "번호 없는 사건", event_ok(e))
                continue
            need("entry_task", "번호의 형", type(tid) is int)
            need("entry_task", "그 wave 의 작업", wave_of.get(tid) == k)
            need("entry_partial", "", isinstance(e.get("partial"), dict))
            need("pair", "두 사본이 같음", eq(e["partial"], row[tid].get("structural_partial")))
            need("pair", "중지 오류", same(e["partial"], "stop_error", {k: v for k, v in e.items() if k not in ("task_id", "partial", "t")}))
            q, r = e["partial"], row[tid]
            short = q["stop_error"]["type"] == "MemoryError"          # 이때의 두 확인은 보류다 — 메모리는 어느 줄에서나 모자랄 수 있다
            need("partial_type", "수와 경고", short or partial_counts(q))
            need("partial_type", "돌려받은 칸", short or partial_given(q, boxes[task[tid]["region"]]))
            need("partial_type", "메모리 오류로 끊긴 칸", not short or partial_counts(q) and partial_given(q, boxes[task[tid]["region"]]))
            rate += [warnings_a_call(q, q.get("error") or q["stop_error"])] if "warnings" in q and q["n_eval"] else []      # 끊긴 평가는 먼저 적어 둔 오류의 것이다
            need("partial_type", "경고와 평가 수", one_rate(rate))
            need("partial_type", "시작한 때", type(q["t_start"]) is float and r["t_start_rel"] <= q["t_start"] - ln["t0"] and q["t_start"] <= e["t"])
            need("entry_form", "작업의 사건", event_ok(e))
            need("entry_form", "오류의 이름", own_kind(e) is not None or not stays_local(e) or stops_all(e["type"]) is not False)
            need("partial_type", "오류의 이름", q.get("error") is None or stays_in_a_row(q["error"], q["n_eval"]))
            times[tid] = times.get(tid, 0) + 1
        need("entry_task", "마지막 말 뒤의 메모리 오류", ln["supervise_called"] is not True or LOOP.last_words(ln) <= 4 and (ln["global_stop"] is not None or ln["structural"] == []))
    for tid, r in row.items():
        seen["not_started"] += r["state"] == "NOT_STARTED"
        n = count[task[tid]["unit"]]
        if "structural_partial" not in r:
            n["not_returned"] += r["state"] == "STARTED_INTERRUPTED"
            continue
        need("pair", "행마다 항목 하나", times.get(tid) == 1)
        q, x = r["structural_partial"], task[tid]
        for k in ("task_id",) + ROW_ID:
            need("partial_identity", k, same(q, k, x[k]))
        low = r.get("n_eval_observed")
        low = re.fullmatch(r"≥ ([0-9]+) · 미확인", low) if isinstance(low, str) else None
        # 세자마자 알리므로 (reil_c4_h.py:828–831), 알리다가 실패한 그 하나 말고는 두 수가 같다
        need("partial_eval_bound", "", low is not None and type(q.get("n_eval", 0)) is int and 0 <= q.get("n_eval", 0) - int(low[1]) <= 1)
        o = start_fields(need, q, x, boxes, "partial_", True)
        n["partials"] += 1
        n["partials_unobserved"] += not o
    for ln in ls:
        why = str(ln["global_stop_returned"])
        if why.startswith("구조 오류"):
            need("structural_missing", "", bool(ln.get("structural")))
            e = ln["structural"][0]
            need("structural_reason", "", why.startswith(f"구조 오류: {e.get('type')} ({e.get('origin')} · {e.get('stage')}) {e.get('message')}"[:400]))
    for n in count.values():
        for k, v in n.items():
            seen[k] += v + (n["partials"] if k == "checked" else 0)          # 견준 시작점의 전체 수 = 완료 행 + 부분 기록
    need.once("twin_rows", print_of(*(need.prints[id(r)] for r in row.values())), lambda: twin_rows(need, pa, task, boxes))
    # 8. 인계와 셈
    need.at(8)
    verdict = {u: v for ln in ls for u, v in ln["units"].items()}
    ready = sorted(u for u in order if all(r["state"] == "COMPLETED" for r in pa[u]) and verdict[u].get("p4_ok") is True and verdict[u]["p5"] == "WITHIN_900")
    ho, broke = compared(end["handoff"], pa)
    need("handoff_list", "인계", ho["units"] == (ready if end["validity"]["valid"] is True else []))
    need("handoff_list", "뺀 것", set(ho["excluded"]) == set(order) - set(ho["units"]))
    need("handoff_list", "완료 대조의 메모리 오류", not broke and not compared(rec["RUN_A"]["handoff"], pa)[1])
    need("handoff_unobserved", "", all(count[u]["observed"] >= 1 for u in ho["units"]))
    need("nothing_checked", "", seen["checked"] > 0)
    copies(rec, need, units, units, p, count)
    return seen


def row_place(need, r, x):
    """5 — 한 행의 상태 · 꼴 · 신원."""
    need("row_state", "", r.get("state") in ("COMPLETED", "STARTED_INTERRUPTED", "NOT_STARTED"))
    need("row_form", "", r["state"] == "COMPLETED" or set(r) - ({"structural_partial"} if r["state"] == "STARTED_INTERRUPTED" else set()) == set(UNFINISHED[r["state"]])
         and (r["t_start_rel"] is None) == (r["state"] == "NOT_STARTED"))      # 부분 기록은 시작한 행에만 붙는다 (reil_c4_monitor.py:193–212)
    for k in ROW_ID if r["state"] == "COMPLETED" else ("worker",):
        need("row_identity", k, same(r, k, x[k]))


def row_done(need, r, x, boxes):
    """6 — 완료 행 하나의 시작점과 결과 칸. → 첫 호출을 관측했는가"""
    o = start_fields(need, r, x, boxes, "", False)
    e = r["termination"] == "solver_error"
    need("row_result", "", (r.get("error", 0) is None) != e and all((r.get(k, 0) is None) == e for k in RETURNED) and (not e or all(r.get(k, 0) is None for k in ASSESSED)))
    # 다시 계산하는 점은 최적화기가 이미 값을 얻은 그 점이다 (cobyqa/problem.py:806 · main.py:1471 · reil_c4_h.py:781 · :828) — 끝자리가 갈리는 좌표에서만 그 점이 아닐 수 있다. 거기서 재평가만 실패한 행은 보류하되, 그 행에도 맞는 나머지 확인은 끝까지 본다
    lost = not e and r.get("reeval_error") is not None and fault_ok(r["reeval_error"], "reeval") and r["value"] is r["components"] is None and on_the_edge(r["x"], boxes[x["region"]])
    need("row_result", "재평가의 오류", lost or same(r, "reeval_error", None))
    need("row_result", "끝자리 좌표의 재평가 오류", not lost)
    need("row_result", "목적함수의 조각", e or lost or (r["components"] is None) == (x["objective"] != "rho"))
    need("row_result", "끝난 까닭", e or ended_ok(r))
    need("row_result", "돌려준 점", e or best_of_nine(r, boxes[x["region"]]))
    unseen = r.get("n_out_PE") == r.get("n_out_NE") == "미확인"        # 라벨 오류가 있거나 재평가가 실패했으면 두 라벨을 세지 못했다. 재평가가 실패한 행에서는 라벨 함수를 부르지 않으므로 그 오류도 없다 (reil_c4_h.py:780–803)
    need("row_result", "칸의 이름", set(r) - {"label_error"} == FINISHED and ("label_error" not in r or not e and not lost and unseen) and (not lost or unseen))
    need("row_result", "두 번 적힌 수", e or same(r, "nfev", r["n_eval"]) and (lost or told_twice(r, boxes[x["region"]])))
    need("row_result", "끝자리 좌표의 두 수", e or lost or eq(r["fun"], r["value"]))
    need("row_type", "수와 점", numbers_ok(dict(r, value=r["fun"]) if lost else r, e, boxes[x["region"]]))      # 다시 계산한 값이 없으면 최적화기가 적은 값으로 본다
    need("row_type", "제곱근의 크기", e or all(map(rooted, (r["components"] or {}).values() if x["objective"] == "rho" else (r["fun"], r["fun"] if lost else r["value"]))))
    # 계산은 한 가닥으로 하므로 (reil_c4a_launch.py:377–378 · reil_c4a_run.py:2031) 프로세서를 쓴 시간이 걸린 시간보다 길 수 없다 (reil_c4_h.py:814 · :877 · 두 시계의 어긋남과 통지를 보내는 가닥의 몫으로 1 s 를 봐준다)
    need("row_type", "프로세서 시간", not (num(r["t_start"]) and num(r["t_end"]) and r["cpu"] > r["t_end"] - r["t_start"] + LOOP.SOON))
    need("row_type", "오류의 꼴", all(r.get(k) is None or fault_ok(r[k], stage) for k, stage in (("error", "optimize"), ("label_error", "label"))))
    need("row_result", "값이 없던 행", not never_a_value(r))
    need("row_type", "오류의 이름", (r["error"] is None or stays_in_a_row(r["error"], r["n_eval"])) and (r.get("label_error") is None or not stops_all(r["label_error"]["type"])))
    need("row_type", "경고의 수", warned(r))
    need("row_witness", "잔차 · 등급 · 활성 경계", e or eq([r["residuals"], r["feasibility_class"], r["active"]],
                                                  residuals_of(tuple(r["x"]), *map(tuple, boxes[x["region"]]), x["region"] != "A2")))
    need("row_witness", "증인", r.get("witness") == ("invalid:SOLVER_ERROR" if e else "invalid:REEVAL_ERROR" if lost else witness_of(r)))
    return o


def start_fields(need, r, x, boxes, tag, partial):
    """6 — 한 행의 시작점 (7 은 부분 기록에 같은 규칙을 쓴다: 평가 수가 없으면 0 · termination 은 보지 않는다). → 관측했는가"""
    want = predict(x["x0"], *boxes[x["region"]])
    for k, t in (("x_base", float), ("start_moved", bool), ("start_moved_any", None), ("start_fixed", int), ("start_projected", int)):
        v = r.get(k)
        need(tag + "start_type", k, type(v) is bool if t is None else isinstance(v, list) and all(type(q) is t for q in v))
        need(tag + "start_value", k, v == want[k])
    n = r.get("n_eval", 0 if partial else None)
    need(tag + "eval_count", "", type(n) is int and 0 <= n <= MAXFEV)
    if n:
        v = r.get("x_first")
        need(tag + "first_call", "형", isinstance(v, list) and all(type(q) is float for q in v))
        need(tag + "first_call", "값", v == r["x_base"])
        need(tag + "first_call_note", "", same(r, "x_first_note", None))
        return True
    if not partial:
        need(tag + "no_call_termination", "", r.get("termination") == "solver_error")
    need(tag + "no_call_value", "", same(r, "x_first", None))
    need(tag + "no_call_note", "", same(r, "x_first_note", NO_CALL))
    fault = r["stop_error" if partial else "error"]
    early = partial and fault["type"] == "MemoryError"      # `fun` 에 들어와 평가를 세기 바로 앞에서 메모리가 모자랄 수 있다 (reil_c4_h.py:824–825)
    need(tag + "no_call_error", "", not called_by(dict(fault, traceback=[]) if early else fault))
    if partial:
        need(tag + "no_call_error", "세기 앞의 메모리 오류", not early or not called_by(fault))
    # 최적화기를 부르는 동안의 경고는 평가에서 난다 (reil_c4_h.py:836–850) — 평가 없이 날 수 있는 것은 모르는 옵션의 경고뿐이고, 그것은 옵션 항목이 거부한다
    need(tag + "no_call_warnings", "", r.get("warnings_n_total", 0) <= sum(UNKNOWN_OPTION in k for k in r.get("warnings", ())))
    return False


def twin_rows(need, pa, task, boxes):
    """7 — 여러 행이 함께 적은 같은 사실. 최적화기가 처음 평가하는 아홉 점은 시작점 · 상자 · 반경으로만 정해지고 (cobyqa/models.py:33–91 · :660–677) util 은 그 점과 자료 행만 보므로 (reil_c4_h.py:712–723),
    자료 행 · 상자 · run 이 같은 J_V · J_D · ρ 의 행은 처음 아홉 평가를 함께 한다 — 그 사이에서 난 오류도 함께 겪는다 (선형 계산 오류는 최적화기가 제 것으로 받아 돌아온다). `fun` 을 부르기 전에 난 오류는 영역과 run 만 본다. 돌려준 점이 비트까지 같으면
    다시 계산한 값과 라벨도 같고, 그 점의 평가에서 util 이 오류를 냈으면 (`failed_at`) 같은 자료 행의 어느 행도 그 점의 값을 얻지 못한다. 돌려받은 뒤에 멈춘 작업의 부분 기록도 그 점의 값을 말한다 — 최적화기가 적은 값은, 끝자리가 갈리는
    좌표에 놓인 점이면 (`on_the_edge`) 바로 그 점의 것인지 모르므로 보지 않는다 (처음 아홉 뒤에 평가한 점이 없으면 안다 — 아홉은 평가한 비트 그대로 돌아온다). 재평가의 칸까지 적었으면 (reil_c4_h.py:875–877) 다시 계산한 값과 두 성분, 그리고 다시 계산하다 난 오류는
    늘 그 점의 것이다. 어느 행이 처음 아홉 가운데 마친 점에서도 util 은 오류를 내지 않았다."""
    fell, passed, silent, called, told, ends, same_end, back = {}, {}, {}, set(), {}, {}, Counter(), []
    broke, valued = {False: set(), True: set()}, set()                 # 오류가 난 (자료 행, 점) — 둘째 평가의 것은 따로 · util 이 오류 없이 계산한 (자료 행, 점)
    for u, rs in pa.items():
        kind, region, row = u.split("|")
        for r in (r for r in rs if r["state"] != "NOT_STARTED"):
            run, whole, q = task[r["task_id"]]["run_id"], r["state"] == "COMPLETED", r.get("structural_partial", {})
            told_by = r if whole else q
            n = r["n_eval"] if whole else max(q.get("n_eval", 0), int(re.search("[0-9]+", r["n_eval_observed"])[0]))
            e, returned = told_by.get("error"), r["termination"] != "solver_error" if whole else q.get("nfev") is not None      # 부분 기록도 최적화기의 오류를 먼저 적었을 수 있다
            early = returned and told_by["nfev"] < POINTS             # 아홉을 하던 중에 돌아왔다 — n 째 평가에서 util 이 낸 선형 계산 오류를 최적화기가 받은 것이다 (`returned_ok`)
            if e and n == 0:
                silent.setdefault((region, run), []).append(e)
            elif n:
                called.add((region, run))
            if kind != "J_Vs":                                        # 끝점 관문이 막는 목적함수 — 평가가 다르다 (reil_c4_h.py:547)
                at = row, BOX_OF[region], run
                passed[at] = max(passed.get(at, 0), POINTS if returned and not early else n if e and not called_by(e) else n - 0.5)      # 지나온 자리 — n 째를 하던 중이면 그것을 시작한 자리까지다
                if early or e and n and (n < POINTS or n == POINTS and called_by(e)):      # 아홉째를 마친 뒤 최적화기 자신이 낸 오류만은 함께 겪지 않는다 — 그때부터는 목적함수의 값을 본다
                    fell.setdefault(at, []).append([n, "선형 계산 오류"] if early else [n + (not called_by(e)) / 2, e])      # 평가 안에서 난 것은 n, 평가를 n 번 마친 뒤 (다음 것을 시작하기 전) 에 난 것은 n + 1/2
                    if early or called_by(e):
                        k = told_by["nfev"] + 1 if early else n
                        broke[k == 2].update((row, p) for p in failed_at(k, e, told_by.get("x"), task[r["task_id"]]["x0"], boxes[region]))
            if kind != "J_Vs" and told_by.get("n_eval") and not (early and told_by["nfev"] == 1):      # 처음 아홉 가운데 마친 점들이 어땠는지를 말한다 — 끝까지 가지 못한 행도 거기까지의 비유한의 수는 말한다. 하나만 마치고 돌아온 것은 그 값 말고 더 말할 것이 없고, 첫 평가가 실패했으면 그 하나는 옮기기 앞의 시작점의 것이다
                nine, more = finished(told_by, first_nine(task[r["task_id"]]["x0"], *boxes[region]))
                back.append((u, run, told_by, nine, more))
                if len(nine) > 1:                                     # 하나뿐이면 그것은 옮기기 앞의 시작점의 것일 수 있다 (`failed_at`)
                    valued.update((row, p) for _, p, *_ in nine)
            if returned:
                key, seen = marshal.dumps(told_by["x"], 2), []
                if whole and not r["reeval_error"]:
                    seen = [*(r["components"].items() if kind == "rho" else [(kind, r["value"])]), ("라벨", [r["n_out_PE"], r["n_out_NE"], r.get("label_error")])]
                elif not whole:                                       # ρ 의 부분 기록은 그 비를 말하고, 재평가의 칸까지 적었으면 두 성분도 말한다
                    said = (kind, None if q["nfev"] > POINTS and on_the_edge(q["x"], boxes[region]) else q["fun"]), (kind, q.get("value")), *(q.get("components") or {}).items()
                    seen = [(k, v) for k, v in said if v is not None]
                if seen and kind != "J_Vs":
                    valued.add((row, key))
                if told_by.get("reeval_error") and kind != "J_Vs":    # 바로 그 점을 다시 계산하다 util 이 오류를 냈다 — 그 점의 값은 누구도 얻지 못한다
                    broke[False].add((row, key))
                if whole:
                    seen.append((f"{kind} 의 재평가", r["reeval_error"]))
                    if not cornered(r):
                        ends.setdefault((u, key), []).append(tuple(r["x_base"]))
                for k, v in seen:
                    told.setdefault((row, key, k), []).append(v)
    need("twin_rows", "처음 아홉 평가", all(passed[at] < v[0][0] and all(eq(w, v[0]) for w in v[1:]) for at, v in fell.items()))
    dens = functools.lru_cache(maxsize=None)(lambda row: [best(pa[f"{d}|A0|{row}"]) for d in ("J_V", "J_D")])      # 그 자료 행의 ρ 를 나누는 두 수
    narrow = nine_agree(dens, back, told, False)                       # 좁게 놓아도 함께 나올 수 있으면 넓게 놓아도 그렇다 — 놓을 수 있는 갈래가 더 많을 뿐이다
    need("twin_rows", "처음 아홉 점", narrow or nine_agree(dens, back, told, True))
    need("twin_rows", "넘친 비", narrow)
    need("twin_rows", "불리지 않음", not called & set(silent) and all(eq(w, v[0]) for v in silent.values() for w in v[1:]))
    need("twin_rows", "같은 점의 값", all(eq(w, v[0]) for v in told.values() for w in v[1:])
         and all(rated_ok([told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D")], v[0], dens(row)) for (row, key, k), v in told.items() if k == "rho"))
    need("twin_rows", "오류가 난 점의 값", not broke[False] & valued)
    need("twin_rows", "둘째 평가의 오류가 난 점의 값", not broke[True] & valued)
    # 반경이 1.0 이면 여러 시작점이 한 점으로 모여 돌려준 점도 비트까지 같다 (2026-12-08 에는 unit 마다 돌아온 행의 79 – 93 %). 시작점이 서로 다르면 그럴 까닭이 없다
    for (u, _), v in ends.items():
        same_end[u] += len(v) if len(set(v)) > 1 else 0
    need("twin_rows", "다른 시작점의 같은 점", all(n < SAME_ENDS for n in same_end.values()))


ANY_VALUE, ONLY_NAN = (0, 1, 2), (2,)                               # 점 하나에서 목적함수의 값이 될 수 있는 갈래 — 0 유한 · 1 양의 무한대 · 2 NaN


def branch(v):
    return 0 if num(v) else 1 if v == v else 2


def finished(r, nine):
    """그 행이 마친 평가 → (처음 아홉 가운데 마친 점들, 그 뒤에 더 센 평가의 수). 돌려받은 행은 스스로 말하므로 (`nfev`) 뒤의 수는 None 이다. 평가 안에서 난 오류면 그 평가는 마치지 못했고, 최적화기 자신의 오류면 센 것을 모두 마쳤다
    (reil_c4_h.py:823–831). 어디서 끊겼는지를 오류로 적지 못한 부분 기록은 마지막 하나를 마쳤는지 모르므로, 그 하나를 뒤의 수로 친다 — util 안에서 멈췄으면 그것은 마치지 못했다."""
    if r.get("nfev") is not None:
        return nine[:r["nfev"]], None
    e, stop = r.get("error"), r.get("stop_error") or {}
    done = r["n_eval"] - (not e or called_by(e))
    unsure = not e and (stop.get("origin"), stop.get("stage")) != ("util", "optimize")
    return nine[:done], done + unsure - len(nine[:done])


def asked(which, r, nine, known=(), more=None):
    """행 하나가 처음 아홉 점의 값에 요구하는 것. 최적화기는 평가한 점을 하나씩 목록에 걸러 두었다가 그 가운데 가장 나은 것을 돌려주고, 어떤 까닭으로 끝나든 같다 (cobyqa/problem.py:819–873 · :1192–1296 · main.py:1441–1475).
    목록에는 NaN 인 점 하나가 있거나 값이 있는 점들이 있다. NaN 인 점이 있는 동안에는 그보다 덜 어긴 점만 들어와 그것을 밀어내고, 값이 있는 점이 한 번 들어온 뒤로는 NaN 이 들어오지 못한다. 그래서 점마다 세 자리에서 될 수 있는 갈래를 말한다 —
      목록이 NaN 뿐인 채로 남을 때 (이 점도 NaN 이거나, 앞의 점보다 덜 어기지 않았다) · NaN 뿐이던 목록에 처음 값으로 들 때 (`opens`) · 목록에 이미 값이 있을 때. 뒤의 둘에서는 돌려받은 점을 이기지 않아야 한다 (`beats`).
    그리고 아홉을 마쳤을 때 목록이 아직 NaN 뿐이면, 또 값이 있으면, 아홉에서 나온 비유한의 수가 얼마여야 하는지를 (아래, 위) 로 말한다 — None 은 그렇게는 이 결과가 나올 수 없다는 뜻이다.
    돌려받은 점이 아홉 가운데 하나면 거기서 들었거나 뒤에서 그 점을 다시 평가해 들었고, 아니면 뒤의 평가에서 들었다. 뒤에서 든 점의 d_P 가 아홉의 어느 점보다 크지 않고 d_N 이 작지 않으면 그 점보다 덜 어기지
    않았다 — 두 수가 같을 때는, 그 수가 덜 어긴 축척한 좌표에서도 나오면 모른다 (`closer`). 끝자리가 갈리는 좌표에 놓인 점이면 뒤에서 온 것의 값은 아홉에서의 값과 다를 수 있다 (`on_the_edge`).
    known = 그 점마다 이 목적함수의 값을 같은 자료 행의 다른 칸이 말한 것 (모르면 None). 돌려받지 못한 행 (more = 그 점들 뒤에 더 센 평가의 수 — `finished`) 은 비유한의 수만 말한다.
    → [(목적함수의 번호, 점마다의 셋, (NaN 뿐일 때, 값이 있을 때))] — 그 가운데 하나면 된다."""
    size, n = len(nine), r["n_nonfinite"]
    if more is not None:
        return [(which, ((ANY_VALUE, (), ()),) * size, ((n - more, n), None))]
    free, far, fun, c, after = r["region"] == "A2", over_by(r), r["fun"], branch(r["fun"]), r["nfev"] - size
    soon = r["nfev"] < POINTS or r.get("nit") == 0                     # 반복을 시작하기 앞에 돌아왔다 — 반복 수를 적기 앞에 끊긴 부분 기록이면 평가가 아홉보다 적을 때만 안다
    first, gaps = [k == 0 if free else f for k, (*_, f, _) in enumerate(nine)], [0 if free else gap for *_, gap in nine]      # 제약이 없는 영역에서는 모두 지킨 점이다
    out, here, ways = far > KEPT + HAIR, next((k for k, (p, *_) in enumerate(nine) if p == r["x"]), size), []
    x_P, x_N = r["x"][2:]
    no_less = [(x_P < p[2] or x_P == p[2] and not up) and (x_N > p[3] or x_N == p[3] and not down) for p, _, _, (up, down), *_ in nine]      # 뒤에 평가해 돌려받은 점이 그 점보다 덜 어겼을 수 없다

    def to(k, at):
        """k 째 점이, at 째에 평가해 돌려받은 점보다 덜 어겼는가 (`nearer`)."""
        return 0 if at == size and no_less[k] else nearer((gaps[k], nine[k][0][2:]), (far, r["x"][2:] if at < size else None))

    def opens(k, b, at):
        """NaN 뿐이던 목록에 k 째 점이 갈래 b 로 처음 들 수 있는가 — 앞의 점 모두보다 덜 어겼어야 한다. 그 값이 돌려받은 값보다 나쁘지 않으면 돌려받은 점은 이 점보다도 덜 어겼어야 하므로 (`beats`), 앞의 점 가운데 돌려받은 점보다
        더 어기지 않은 것이 있을 수 없다."""
        v = math.inf if b else known[k] if known else None
        return first[k] is not False and not (v is not None and v <= fun and any(to(i, at) in (0, 1) for i in range(k)))

    def beats(k, b, at):
        """목록이 값을 받는 동안 평가한 k 째 점의 갈래가 b 면, at 째에 평가한 점을 돌려받지 못하는가. 돌려받은 것이 NaN 이면 무엇이든 값이 있는 것이 이긴다. 지킨 점은 값이 무엇이든 어긴 점을 이기고, 그 밖에 유한한 값은
        무한대를 이긴다. 나머지는 값과 어긴 만큼이 모두 돌려받은 점보다 나쁘지 않아야 이긴다 (벌점이 얼마였는지는 기록에 없다). 반복을 시작하기 앞에 돌아온 행만은 벌점이 0 이라 (cobyqa/main.py:525–576) 어긴 점끼리는 값이 작으면 이긴다 — 둘이 모두 같으면 먼저 평가한 것이 남는다."""
        if c == 2:
            return b < 2
        if b == 2 or gaps[k] and not out:
            return False
        if out and not gaps[k] or b == 0 and c == 1:
            return True
        v = math.inf if b else known[k] if known else None
        near = to(k, at) if out else 0
        return v is not None and (v < fun and (soon or near in (0, 1)) or v == fun and near in ((0, 1) if k < at else (1,)))

    for at in [here] * (here < size) + [size] * (after > 0):
        late, steps = at == size, []
        if late:                                                      # 뒤의 평가에서 들었다 — 아홉이 NaN 뿐이었어도 지킨 점이 없었고, 이 점이나 그 앞의 다른 점이 그보다 덜 어겼으면 된다
            low = min(gaps)
            bare = low > 0 and (far <= low + HAIR and True not in no_less or c == 0 and after > 1)      # 아홉 가운데 어느 점보다 덜 어겼을 수 없으면 NaN 뿐인 목록에 들지 못한다
        else:                                                         # 아홉에서 든 NaN 이면 앞의 점보다 모두 덜 어겼고, 뒤에는 그보다 덜 어긴 점이 없었다
            bare = first[at] is not False and True not in first[at + 1:]
        for k in range(size):
            may = (c,) if k == at or k == here and not nine[k][2] else ANY_VALUE      # 돌려받은 점 자신이면 — 같은 점이면 언제 평가했든 값이 같다
            steps.append((() if k == at and c < 2 else tuple(b for b in may if b == 2 or first[k] is not True),      # 값이 있는 점을 거기서 돌려받았으면 거기서 목록에 들었다
                          tuple(b for b in may if b < 2 and opens(k, b, at) and not beats(k, b, at)), tuple(b for b in may if not beats(k, b, at))))
        some = n - after + (late and c == 0), n - (late and c > 0)
        full = (some[0], some[0]) if c == 1 and (out or free) else some      # 뒤의 유한한 값은 어긴 무한대도, 제약이 없는 영역의 무한대도 이긴다 — 뒤의 평가는 모두 유한하지 않았다
        ways.append((which, tuple(steps), (some if bare else None, full)))
    return ways


@functools.lru_cache(maxsize=None)
def step(point, c, n, held):
    """점 하나의 갈래를 c 로 놓은 뒤의 [(비유한의 수, 목록에 값이 있는가)] — 그렇게는 될 수 없으면 비었다."""
    blocked, entry, taken = point
    n += c > 0
    if held:
        return ((n, True),) * (c in taken)
    return ((n, False),) * (c in blocked) + ((n, True),) * (c in entry)


@functools.lru_cache(maxsize=None)
def some_way(rows, there):
    """이 행들이 함께 나오게 아홉 점의 값의 갈래를 놓을 수 있는가 — 앞의 점부터 하나씩 놓아 보며, 행마다 그때까지의 비유한의 수와 목록에 값이 있는지만 들고 간다. 아홉을 다 마치지 못한 행은 마친 점까지만 본다.
    rows = `asked` 의 것 · there = 점마다 될 수 있는 갈래의 묶음 (목적함수의 번호로 읽는다)."""
    ways = {((0, False),) * len(rows)}
    for k, some in enumerate(there):
        ways = {way for c in some for was in ways for way in itertools.product(*(step(steps[k], c[o], *at) if k < len(steps) else (at,) for at, (o, steps, _) in zip(was, rows)))}
    return any(all(ends[held] and ends[held][0] <= n <= ends[held][1] for (n, held), (*_, ends) in zip(way, rows)) for way in ways)


def rated_ok(parts, ratio, dens):
    """멈춘 작업이 적은 ρ 의 값이, 다른 행이 바로 그 점에서 말한 두 성분 (모르면 None) 과 맞는가 — 두 성분이 모두 유한하면 두 비 가운데 큰 것이고, 하나라도 유한하지 않으면 NaN 이다 (reil_c4_h.py:474–480)."""
    have = [(v, d) for v, d in zip(parts, dens) if v is not None]
    if ratio != ratio:
        return len(have) < 2 or not all(num(v) for v, _ in have)
    return all(num(v) and v / d <= ratio for v, d in have) and (len(have) < 2 or ratio in [v / d for v, d in have])


def at_most(ratio, den):
    """den 으로 나눈 것이 이 비를 넘지 않는 수의 위쪽 끝 — 나눗셈과 곱셈의 반올림만큼 넉넉하다."""
    return math.nextafter(math.nextafter(ratio, math.inf) * den, math.inf)


def nine_agree(dens, back, told, wide):
    """자료 행 · 상자 · run 이 같은 행은 처음 아홉 점이 같다 — 거기서 나온 J_V 와 J_D 의 값이 무엇이었든, 그 행들이 모두 함께 나올 수 있는가 (`asked` · `some_way`). 그 점의 값은 같은 자료 행의 다른 칸이 말하기도
    한다 (돌려준 점이 바로 그 점인 행). 멈춘 작업이 그 비만 말한 점이면, 그 비가 유한할 때 두 성분도 유한하고 비가 허락하는 것 (`at_most`) 보다 크지 않다. ρ 는 두 성분 가운데 하나라도 유한하지 않으면 NaN 이고 (reil_c4_h.py:474–480), 두 성분이 유한한데 ρ 가 유한하지 않으려면 나눈 값이 넘쳐야 한다. wide 가 거짓이면 분모가 1e-154 보다
    작을 때만 넘칠 수 있다고 본다 — 배정도 실수의 제곱근은 1.4e154 를 넘지 않는다. 그런데 실행기는 제곱근을 구한 **뒤에** 배정도로 바꾸므로 (:468–471), util 이 더 넓은 형의 수를 돌려주면 성분이 그보다 클 수 있다. wide 가 참이면
    분모가 무엇이든 넘칠 수 있다고 본다."""
    groups = {}
    for u, run, r, nine, more in back:
        kind, region, row = u.split("|")
        groups.setdefault((row, BOX_OF[region], run), []).append((("J_V", "J_D", "rho").index(kind), r, nine, more))
    for (row, *_), rows in groups.items():
        rated, known, there = any(o == 2 for o, *_ in rows), [], []
        for _, key, *_ in max((nine for _, _, nine, _ in rows), key=len):
            *two, said = (told.get((row, key, d), (None,))[0] for d in ("J_V", "J_D", "rho"))      # said = 멈춘 작업이 이 점에서 적은 비
            den = dens(row) if rated or said is not None else ()
            ratio = said if said is not None else None if not rated or None in two else max(v / d for v, d in zip(two, den)) if all(map(num, two)) else math.nan
            both = [ANY_VALUE if v is None else (branch(v),) for v in two]
            known.append((*(two if said is None else [at_most(said, d) if v is None else v for v, d in zip(two, den)]), ratio))
            there.append(tuple((a, b, c) for a in both[0] for b in both[1]
                               for c in (ONLY_NAN if a or b else (branch(ratio),) if said is None and ratio is not None else (0, 1) if den and (wide or min(den) < 1e-154) else (0,)) if said is None or c == branch(said)))
        if not any(some_way(way, tuple(there)) for way in itertools.product(*(asked(o, r, nine, [v[o] for v in known], more) for o, r, nine, more in rows))):
            return False
    return True


def cornered(r):
    """돌려준 점이 꼭짓점인가 — 상자의 끝과 간격 제약이 네 좌표를 모두 정하는 점에는 어디서 떠나도 비트까지 같은 자리에 닿는다."""
    return len(r["active"]["bounds"]) + bool(r["active"]["g"]) >= 4


def never_a_value(r):
    """처음 아홉 점을 마치고도 유한한 값을 하나도 얻지 못한 행인가 — 돌려받은 행이면 평가 모두가, 오류로 끝난 행이면 그 앞에서 마친 평가 모두가 (`finished` 와 같은 셈)."""
    done = r["nfev"] if r["error"] is None else r["n_eval"] - called_by(r["error"])
    return r["n_nonfinite"] >= done >= POINTS


def failed_at(n, e, x, x0, box):
    """n 째 평가 (처음 아홉 안) 에서 util 이 오류를 냈으면, 그 오류가 난 점들의 바이트. 처음 아홉 점은 차례가 정해져 있으므로 (`first_nine`) 그 n 째 점이다. 둘째만은 두 길이 있다 — 첫 평가가 선형 계산 오류로 실패하면 최적화기가 그것을 받고, 마친 점이
    없으므로 옮기기 앞의 시작점을 새로 평가한다 (cobyqa/main.py:565–576 · problem.py:1213–1215). 행에 남은 오류가 그 이름이면 그 길로 보아 두 점이고, 돌아온 부분 기록 (e 가 없다) 이면 돌려받은 점 x 가 길을 말한다: 첫 점이면 둘째 점에서, 아니면 첫 점에서 났다."""
    nine = [key for _, key, *_ in first_nine(x0, *box)]
    if n != 2:
        return {nine[n - 1]}
    if e:
        return {nine[0], marshal.dumps(unmoved(x0, *box), 2)} if e["type"] == "LinAlgError" else {nine[1]}
    return {nine[1] if marshal.dumps(x, 2) == nine[0] else nine[0]}


def called_by(e):
    """그 오류가 나려면 `fun` 이 불렸어야 하는가 — util 은 `fun` 과 재평가 · 라벨에서만 불리고, 재평가와 라벨은 최적화기가 돌아온 뒤이며 (평가 없이는 돌아오지 않는다 —
    cobyqa/problem.py:1214), 추적 줄에 `fun` 이 있으면 그 안에서 난 것이다. 거꾸로는 말하지 않는다: 최적화기 자신의 오류는 불린 뒤에도 난다 (reil_c4_h.py:655–676 · :823–846)."""
    return e["origin"] == "util" or e["stage"] in ("reeval", "label") or any(t.startswith("reil_c4_h.py:") and t.endswith(":fun") for t in e["traceback"])


def numbers_ok(r, error, box):
    """행을 만드는 코드가 형과 범위를 정해 적는 칸 (reil_c4_h.py:726 · :807–878) — 값은 최적화기와 시계가 주므로 이 기록만으로는 알 수 없다. 목적함수의 값은 제곱근이거나
    제곱근 둘의 비 가운데 큰 것이라 음수가 없다 (:468–480)."""
    if not (type(r["cpu"]) is float and r["cpu"] >= 0 and type(r["n_nonfinite"]) is int and 0 <= r["n_nonfinite"] <= r["n_eval"]):
        return False
    return error or (returned_ok(r, box) and all(type(v) is float and not v < 0 for v in (r["value"], *(r["components"] or {}).values()))
                     and (r["components"] is None or sorted(r["components"]) == ["J_D", "J_V"]) and all(r[k] == "미확인" or type(r[k]) is int and r[k] >= 0 for k in ("n_out_PE", "n_out_NE")))


def rooted(v):
    """어느 배정도 실수의 제곱근인가 (유한하지 않은 수는 보지 않는다). 제곱이 넘치지도 모자라지도 않으면 그 제곱근은 늘 그 수 자신이고, 모자라거나 넘치는 쪽에서는 제곱의 바로 옆 수까지 본다."""
    return not num(v) or v == 0 or any(num(y) and math.sqrt(y) == v for y in (v * v, math.nextafter(v * v, 0.0), math.nextafter(v * v, math.inf)))


def ended_ok(r):
    """돌아온 까닭 — 상태 번호 · 글 · 종류가 하나로 정해진다. 예산으로 끝났으면 그 예산을 다 썼고, '수렴' 이면 반경이 다 줄 만큼 반복했으며 값이 유한하고 간격 제약을 지켰다 (reil_c5_pilot.py:187 ·
    cobyqa/main.py:1441–1470)."""
    s = r["status"]
    return (type(s) is int and (r["termination"], r["message"]) == ENDED.get(s) and (s != 0 or shrunk(r) and num(r["fun"]) and over_by(r) <= KEPT + HAIR) and (s != 5 or same(r, "nfev", MAXFEV))
            and (s != 6 or same(r, "nit", MAXITER)))


def best_of_nine(r, box):
    """돌려준 점과 값이, 이 행의 처음 아홉 점의 값이 무엇이었든 나올 수 있는 것인가 (`asked` · `some_way`). 아홉을 다 하기 앞에 돌아왔으면 마친 것까지만 본다 — 첫 평가가 실패했으면 옮기기 앞의 시작점을 돌려받는다 (`unmoved`).
    수와 점이 맞지 않는 행은 보지 않는다 — `returned_ok` 가 거부한다."""
    if not returned_ok(r, box) or [r["nfev"], r["n_eval"]] == [1, 2] and r["n_nonfinite"] < 2 and r["x"] == unmoved(r["x0"], *box):
        return True
    return any(some_way((one,), (((0,), (1,), (2,)),) * len(one[1])) for one in asked(0, r, first_nine(r["x0"], *box)[:r["nfev"]]))


def odd_end(q):
    """분류하지 못한 끝 (`unclassified`) — 최적화기의 선형 계산이 실패했거나, 반경은 다 줄었는데 돌려줄 점의 값이 유한하지 않거나 그 점이 간격 제약을 어겼다. 나머지 끝은 모두 분류된다
    (reil_c5_pilot.py:187 · cobyqa/main.py:1441–1470). 어긴 만큼은 최적화기가 축척한 좌표에서 재므로 실수의 끝자리만큼은 (`HAIR`) 봐준다."""
    return eq([q["status"], q["message"]], NO_SOLUTION) or eq([q["status"], q["message"]], [0, ENDED[0][1]]) and shrunk(q) and (not num(q["fun"]) or over_by(q) >= KEPT - HAIR)


def on_the_edge(x, box):
    """돌려준 점이 끝자리가 갈리는 좌표에 있는가 — 축척을 되돌린 아래 끝이 상자의 끝과 마지막 자리에서 다른 좌표가 넷 있다 (A0 의 m_P · d_P, A1 · A2 의 m_P · m_N). 거기에 있으면 평가한 점은
    상자의 끝 자신이었을 수 있다 (cobyqa/problem.py:736–737 · :806 · :1146–1148)."""
    return any(v == 0.5 * (b + a) - 0.5 * (b - a) != a for v, a, b in zip(x, *box))


def told_twice(r, box):
    """최적화기가 적은 값 (`fun`) 과 그 점을 다시 계산한 값 (`value`) — 같은 점의 같은 계산이라 비트까지 같다. 끝자리가 갈리는 좌표에서만 다를 수 있다 (그때는 보류다)."""
    return eq(r["fun"], r["value"]) or on_the_edge(r["x"], box)


def shrunk(r):
    return type(r["nit"]) is int and r["nit"] >= ROUNDS


def over_by(r):
    """돌려준 점이 간격 제약을 어긴 만큼 (제약이 없는 영역이면 0) — 유한하지 않은 점은 `returned_ok` 가 거부한다."""
    return over(r["x"]) if r["region"] != "A2" and all(map(num, r["x"][2:])) else Fraction(0)


def returned_ok(r, box):
    """최적화기가 돌려준 점과 수 — 형 · 범위, 그리고 서로 정해지는 것: 점은 늘 상자로 되돌린 것이고 (cobyqa/problem.py:1130–1148 — 0 이 아닌 수를 더하므로 −0.0 은 나오지 않는다 · :736–737), 평가 수는 하나이며 처음의 아홉에 반복마다 많아야 둘을 더한 것이고
    (models.py:660–677 · main.py:650 · :683 · :840), 좌표마다 그것을 내는 축척한 좌표가 있고 (`ways_to`), 돌려준 값은 평가한 값 가운데 하나라 음수가 없고 유한하지 않으면 그런 평가가 있었다 (reil_c4_h.py:829 · :854).
    처음 아홉을 하던 중에 util 이 선형 계산 오류를 내면 최적화기가 그것을 제 것으로 받아 돌아온다 (main.py:525–576). 그때만 평가 수가 둘이다 — 마친 것 (`nfev`) 이 시작한 것 (`n_eval`) 보다 하나 적다."""
    short = eq([r["status"], r["message"]], NO_SOLUTION) and r["nit"] == 0 and not same(r, "nfev", r["n_eval"])
    return (all(type(v) is float for v in (r["fun"], *r["x"])) and not r["fun"] < 0 and len(r["x"]) == 4 and all(a <= v <= b and (v != 0 or math.copysign(1.0, v) > 0) and ways_to(v, a, b) > 0 for v, a, b in zip(r["x"], *box))
            and type(r["nit"]) is int and 0 <= r["nit"] <= MAXITER and same(r, "nfev", r["n_eval"] - short) and (1 <= r["nfev"] < POINTS if short else POINTS <= r["nfev"] <= POINTS + 2 * r["nit"])
            and (r["n_nonfinite"] < r["nfev"] if num(r["fun"]) else r["n_nonfinite"] > 0))


def own_kind(e):
    """돌려받은 바로 뒤에 우리 코드가 스스로 세우는 두 중지 가운데 무엇인가 — 아니면 None."""
    return e["type"] if (e["stage"], e["origin"]) == ("optimize", "optimizer") and e["type"] in OWN_STOPS else None


def trace_ok(places, own=False):
    """오류가 지나온 자리 — `파일:줄:함수` 가 하나에서 여섯까지다 (reil_c4_h.py:655–676). 우리가 세우는 두 중지 (own) 의 글은 다른 칸에서 정해진다 (`own_stop`)."""
    return type(places) is list and len(places) <= 6 and all(type(t) is str for t in places) and (own or places != [] and all(re.fullmatch(r"[^:/]+:(\d+|None):[^:]+", t) for t in places))


STRUCTURAL = (MemoryError, OSError, KeyboardInterrupt, SystemExit, RecursionError)      # 어디서 나도 전체를 멈추는 다섯과 그 아래 (reil_c5_pilot.py:73 · reil_c4_h.py:672)


OF_NUMPY = {"_ArrayMemoryError": MemoryError, "LinAlgError": ValueError}      # numpy 의 예외 둘이 어느 종류의 아래인가 (numpy/_core/_exceptions.py:109 · numpy/linalg/_linalg.py:114)


def stops_all(name):
    """그 이름의 예외가 늘 전체를 멈추는가 — 파이썬이 처음부터 가진 이름과 numpy 의 둘 (`OF_NUMPY`) 만 안다. 모르는 이름이면 None 이다."""
    kind = OF_NUMPY.get(name) or getattr(builtins, name, None)
    return issubclass(kind, STRUCTURAL) if isinstance(kind, type) and issubclass(kind, BaseException) else None


def stays_in_a_row(e, n):
    """행에 적고 이어 간 최적화의 오류의 이름으로 맞는가. 전체를 멈추는 종류면 그 행은 없다. 처음 아홉 평가를 하던 중에 난 선형 계산 오류는 최적화기가 제 것으로 받아 돌아오고 (cobyqa/main.py:525–576), 그러면 분류하지 못한
    끝이라 전체가 멈춘다. 행에 남는 것은 첫 평가가 실패해 새로 평가한 시작점에서 또 실패한 것 (둘째 평가 — cobyqa/problem.py:1213–1215) 과, 아홉째를 마친 뒤의 것이다."""
    early = n < POINTS or n == POINTS and called_by(e)
    return not stops_all(e["type"]) and not (e["type"] == "LinAlgError" and early and not (n == 2 and called_by(e)))


def stays_local(e):
    """그 단계와 난 곳의 오류는, 위의 다섯이 아니면 행에 적고 이어 간다 (reil_c4_h.py:672–674)."""
    return e["origin"] in {"optimize": ("util", "optimizer"), "reeval": ("util",), "label": ("util",)}.get(e["stage"], ())


OUR_FILES = ("reil_c4_h.py", "reil_c4_e3a.py", "reil_c4_monitor.py", "reil_c5_pilot.py", "reil_c4_hb.py")      # 오류가 난 곳을 가를 때 '우리' 로 보는 파일 다섯 (reil_c4_h.py:88)


def origin_ok(e):
    """오류가 난 곳과 추적 줄 — 안쪽 (끝) 에서부터 처음 나오는 그들 또는 우리 파일의 자리가 난 곳을 정한다: util 의 자리면 util 이고 우리 자리면 util 이 아니다. 그 우리 자리가 맨 안쪽 줄이면
    최적화기를 지나지 않았으므로 ours 다. 추적 줄은 끝의 여섯뿐이라 거기에 둘 다 없으면 말하지 않는다 (reil_c4_h.py:655–676)."""
    files = [t.split(":")[0] for t in reversed(e["traceback"])]
    first = next((f for f in files if f in (*OUR_FILES, "util_LFP.py")), None)
    if first is None or first == "util_LFP.py":
        return first is None or e["origin"] == "util"
    return e["origin"] == "ours" if files[0] == first else e["origin"] != "util"


def event_ok(e):
    """구조 사건 하나의 칸 — 종류는 늘 "structural" 이다. 작업의 사건은 오류 하나의 칸 여섯, 번호 없는 사건은 추적 줄이 없고 작업자의 것은 단계도 없다
    (reil_c4_monitor.py:182–190 · :232–233 · reil_c4_h.py:655–676 · :843–872 · :892)."""
    own = set(e) - {"task_id", "partial", "t"}
    if e["kind"] != "structural" or type(e["t"]) is not float or not all(type(e[k]) is str for k in own - {"traceback"}):
        return False
    if e["task_id"] is None:
        return own == FAULT - {"traceback"} - ({"stage"} if e["origin"] == "worker" else set())
    return (own == FAULT and e["stage"] in ("optimize", "reeval", "label", "ours") and e["origin"] in ("ours", "util", "optimizer")
            and trace_ok(e["traceback"], own_kind(e) is not None) and origin_ok(e))


def fault_ok(v, stage):
    """전체 중지로 가지 않은 오류 하나 — 종류와 단계가 정해져 있고, 라벨의 것은 그들 코드에서 난 것뿐이다 (reil_c4_h.py:672–676). 이름은 따로 본다 (보류 — 이름만 같은 다른 종류일 수 있다)."""
    return (set(v) == FAULT and [v["kind"], v["stage"]] == ["local", stage] and stays_local(v)
            and all(type(t) is str for t in (v["type"], v["message"])) and trace_ok(v["traceback"]) and origin_ok(v))


def warned(r):
    """경고 여섯 칸의 앞뒤 — 저장한 글은 스물까지 하나씩 차례대로이고, 고유 수와 '정확함' 은 나머지에서 정해진다 (reil_c4_h.py:1076–1083)."""
    kept, exact, (total, distinct, over, cut) = r["warnings"], r["warnings_distinct_exact"], (r["warnings_n_" + k] for k in ("total", "distinct", "overflow", "truncated"))
    return (type(kept) is list and all(type(k) is str for k in kept) and kept == sorted(set(kept)) and len(kept) <= 20 and all(type(v) is int and v >= 0 for v in (total, distinct, over, cut))
            and distinct == len(kept) + (over > 0) and exact is (over == 0 and cut == 0) and (over == 0 or len(kept) == 20) and total >= max(len(kept) + over, cut) and (total > 0) == (kept != []))


def warnings_a_call(q, e):
    """행 (또는 부분 기록) 하나에 맞는, 평가 한 번이 내는 경고의 수 → (가장 작은 수, 가장 큰 수). e = 거기서 난 오류 (없으면 None).
    오류로 끊긴 마지막 평가와 값이 유한하지 않은 평가는 몇 번을 냈는지 모르고, 그런 평가나 다른 글이 섞였으면 아래쪽은 말하지 않는다 (0)."""
    other, total = sum(k not in USUAL for k in q["warnings"]), q["warnings_n_total"]
    cut = e is not None and e["stage"] == "optimize" and (called_by(e) or e["origin"] == "ours" and not any(t.endswith(":_run_local") for t in e["traceback"]))
    whole = q["n_eval"] - q["n_nonfinite"] - (cut or same(q, "nfev", q["n_eval"] - 1))      # 마친 평가가 하나 적으면 마지막 것이 끊겼다 (`returned_ok`)
    return 0 if other or q["n_nonfinite"] or q["warnings_n_overflow"] or q["warnings_n_truncated"] else -(-total // q["n_eval"]), (total - other) // whole if whole > 0 else math.inf


def one_rate(rate):
    """평가 한 번이 내는 경고의 수가 실행 안에서 하나로 맞는가."""
    return max((a for a, _ in rate), default=0) <= min((b for _, b in rate), default=0)


def partial_counts(q):
    """부분 기록의 수 — 평가를 세기 전에 끝났으면 여덟 칸이, 경고를 받기 전에 끝났으면 경고 여섯 칸이 모두 없다. 둘 다 최적화기를 부르기 전이라 그때의 단계는 늘
    "ours" 다 (reil_c4_h.py:737–750 · :822 · :837–846)."""
    have = [k in q for k in ("n_eval", "n_nonfinite") + WARN]
    return (have in ([True] * 8, *([[False] * 8, [True] * 2 + [False] * 6] if q["stop_error"]["stage"] == "ours" else [])) and (not have[1] or type(q["n_eval"]) is type(q["n_nonfinite"]) is int and 0 <= q["n_nonfinite"] <= q["n_eval"])
            and (not have[2] or warned(q)))


def partial_given(q, box):
    """최적화기가 돌려준 여덟 칸이 부분 기록에 있는가 — 최적화 중에 끝났으면 없고 재평가 · 라벨에서 끝났으면 있다. 돌려받은 바로 뒤에 멈추는 둘 (모르는 옵션의 경고 ·
    분류하지 못한 종료) 은 단계가 "optimize" 여도 있고, 우리 코드의 오류는 앞에서도 뒤에서도 난다. 오류를 받은 뒤면 그 칸 하나만 있다 (reil_c4_h.py:840–873 · :776–801)."""
    have, e = tuple(k for k in GIVEN if k in q), q["stop_error"]
    own = own_kind(e)
    may = {"reeval": (GIVEN,), "label": (GIVEN,), "ours": ((), ("error",), GIVEN), "optimize": {None: ((),), "OptimizeWarning": (("error",), GIVEN), "UnclassifiedTermination": (GIVEN,)}[own]}
    if have not in may[e["stage"]] or own is not None and [e["message"], e["traceback"]] != own_stop(q, own):
        return False
    if have == ():
        return True
    if q["error"] is not None:                                       # 오류를 받은 뒤 — 그 칸 하나거나, 나머지 열여섯 칸까지 한꺼번에 채운 뒤다
        return type(q["error"]) is dict and fault_ok(q["error"], "optimize") and (have != GIVEN or e["stage"] == "ours" and all(k in q and eq(q[k], v) for k, v in FAILED.items()))
    if have != GIVEN:
        return False
    odd = q["termination"] == "unclassified"
    return returned_ok(q, box) and (own is not None and odd_end(q) if odd else own != "UnclassifiedTermination" and ended_ok(q)) and best_of_nine(q, box)


OWN_STOPS = ("OptimizeWarning", "UnclassifiedTermination")


def own_stop(q, kind):
    """돌려받은 바로 뒤에 우리 코드가 세우는 두 중지의 [글, 추적 줄] — 부분 기록의 다른 칸에서 정해진다. 짓는 쪽과 판정기가 같이 쓴다 (reil_c4_h.py:856–873)."""
    if kind == "OptimizeWarning":
        return ["알 수 없는 옵션 경고 — fail-closed (부속 A §3-1)", q["warnings"][:3]]
    return [f"미분류 termination — status {q['status']} · {q['message']} (C4 v2 §5-4 · §6: 전체 중지)"[:500], []]


def after_stop(u, units, nr, stops):
    """이 ρ 보다 앞에서 전역 중지가 났는가 — 중지는 마지막으로 돈 wave 에만 있다 (첫 wave 면 모든 ρ 가 뒤다)."""
    last = next((v for v in reversed(units) if v.startswith("rho|") and v not in nr), None)
    return bool(stops) and stops[-1] is not None and (last is None or units.index(last) < units.index(u))


def num(v):
    return type(v) in (int, float) and math.isfinite(v)


OKS = [None]                                                           # 판정 한 번 동안만 — (행, wave 의 시작) → `row_ok` (한 번에 네 번 부른다 · 그동안 행은 바뀌지 않는다)


def row_ok(r, t0):
    """완료 행 하나가 (P4 를 통과하는가, 무결성의 필수 칸을 갖췄는가, 시각의 근거가 있는가) — 실행기 :909 · :1327 의 조건."""
    memo = OKS[0]
    if memo is None or PLAIN:
        return row_ok_now(r, t0)
    if (id(r), t0) not in memo:
        memo[id(r), t0] = row_ok_now(r, t0)
    return memo[id(r), t0]


def row_ok_now(r, t0):
    term, n, w, a, b, rel = (r.get(k) for k in ("termination", "n_eval", "wall", "t_start", "t_end", "t_start_rel"))
    span = num(a) and num(b) and a <= b and num(w) and w == b - a
    form, timed = span and term in ("converged", "budget", "solver_error") and type(n) is int and n >= (term != "solver_error"), span and num(rel) and rel <= a - t0
    return form and timed, form and all(k in r for k in ("run_id", "unit", "x0", "witness") + WARN), timed


def p4_told(r, t0):
    """완료 행 하나가 최종 재검증 (P4) 에서 걸리는 [(항목, 값)] — 차례까지 실행기의 것이다 (reil_c4a_run.py:909 · reil_c4_h.py:1086)."""
    term, n, w, a, b, rel = (r.get(k) for k in ("termination", "n_eval", "wall", "t_start", "t_end", "t_start_rel"))
    out, timed = [], num(a) and num(b)
    if term not in ("converged", "budget", "solver_error"):
        out.append(("termination", {"termination": term}))
    elif term == "solver_error" and not (type(n) is int and n >= 0):
        out.append(("format", {"judgment": {"class": "excluded_solver_error", "c": None, "reason": None, "format_ok": False}}))
    elif LOOP.sample_of(r)[0] == "형식 오류":
        out.append(("format", {"judgment": {"class": "format_error", "c": None, "reason": "비용 표본 형식 오류 — " + LOOP.sample_of(r)[1], "format_ok": False}}))
    out += [(k, {k: v}) for k, v in (("t_start", a), ("t_end", b)) if not num(v)]
    if timed and a > b:
        out.append(("t_start_le_t_end", {"t_start": a, "t_end": b}))
    if timed and not (num(w) and w == b - a):
        out.append(("wall", {"wall": w, "t_end_minus_t_start": b - a}))
    if not num(rel):
        out.append(("t_start_rel", {"t_start_rel": rel}))
    elif num(a) and rel > a - t0:
        out.append(("t_start_rel", {"t_start_rel": rel, "t_start_minus_t0": a - t0}))
    return out


def broken_told(r):
    """행 하나의 구조적 오류의 글 (완료 행은 reil_c4a_run.py:1327) — 계획과 다른 신원은 5 가 먼저 거부하므로 여기서는 나오지 않는다. 끝내지 못한 행은 사유가 없을 때만 오류다 (:1415–1417) —
    완료 통지를 큐가 잃고 wave 가 중지 없이 끝나면 그렇게 남는다 (reil_c4_monitor.py:203–205)."""
    if r["state"] != "COMPLETED":
        why = r.get("interrupt_reason")
        return [] if type(why) is str and why else [f"{r['state']} 의 interrupt_reason {why!r}"]
    term, n, w, a, b = (r.get(k) for k in ("termination", "n_eval", "wall", "t_start", "t_end"))
    out = [f"COMPLETED 필수 필드 {k} 없음" for k in ("run_id", "unit", "x0", "witness") + WARN if k not in r]
    if term not in ("converged", "budget", "solver_error"):
        out.append(f"termination {term!r} ∉ {{converged, budget, solver_error}}")
    elif term == "solver_error" and not (type(n) is int and n >= 0):
        out.append(f"solver_error 의 n_eval {n!r} — bool 아닌 int ≥ 0 이 아니다")
    elif term != "solver_error" and not (type(n) is int and n > 0):
        out.append(f"{term} 의 n_eval {n!r} — bool 아닌 양의 int 가 아니다")
    if not (num(w) and w >= 0):
        out.append(f"wall {w!r} — 유한 비음수가 아니다")
    if not (num(a) and num(b)):
        out.append(f"t_start {a!r} · t_end {b!r} — 유한이 아니다")
    elif a > b:
        out.append(f"t_start {a!r} > t_end {b!r}")
    elif not (num(w) and w == b - a):
        out.append(f"wall {w!r} ≠ t_end − t_start {b - a!r}")
    return out


def p5_told(rows, t0, closed=False, text=""):
    """다 끝난 unit 의 900 s 판정과 근거를 행의 시각에서 다시 구한다 (:1132). closed · text = 비용 규칙이 루프 안에서 그 unit 을 닫았는가 · 그 unit 에 대해 적은 까닭"""
    late = [r["task_id"] for r in rows if not row_ok(r, t0)[2]]
    if late:
        return "UNDETERMINED", {"why": "COMPLETED 행의 시각 근거 (P4 시각 항목) 없음", "tasks": late[:20]}
    first, last = min(r["t_start_rel"] for r in rows), max(r["t_end"] - t0 for r in rows)
    basis, over = {"first_start_rel": first, "last_end_rel": last, "span_s": last - first, "limit_s": LIMIT_S}, last - first > LIMIT_S
    if over and closed:
        return "UNDETERMINED", dict(basis, why="루프 안 규칙이 닫은 unit 을 t_end 가 초과로 본다 (어긋남)")
    if not over and "초과 (완료 하한)" in text:
        return "UNDETERMINED", dict(basis, why="루프 안 규칙의 완료 하한 초과를 t_end 가 900 s 안으로 본다 (어긋남)")
    return "EXCEEDED_900" if over else "WITHIN_900", basis


@functools.lru_cache(None)
def residuals_of(x, lo, hi, gap):
    """돌려준 점 x 의 정확 잔차의 글 · 등급 · 닿은 경계 (reil_c4_h.py:599 · :614 · :642) — 상자는 적힌 십진수 그대로의 유리수다. gap = 두 어긋남의 간격 조건이 있는 영역 (A0 · A1)"""
    if not all(math.isfinite(v) for v in x):
        return [None, "nonfinite", None]
    x, lo, hi, near = [Fraction(v) for v in x], [Fraction(repr(v)) for v in lo], [Fraction(repr(v)) for v in hi], Fraction(1, 10 ** 10)
    by = [max(a - v, v - b, Fraction(0)) for v, a, b in zip(x, lo, hi)]
    room = x[2] - x[3] - Fraction(1, 10 ** 4)
    g = max(-room, Fraction(0)) if gap else None
    worst = max(by + [g or Fraction(0)])
    touched = [[name, side] for name, v, a, b in zip(VARS, x, lo, hi) for side, w in (("lo", a), ("hi", b)) if abs(v - w) <= near]
    return [{"box": str(max(by)), "box_by_coord": [str(v) for v in by], "g": None if g is None else str(g)},
            "exact_feasible" if not worst else "numerically_accepted" if worst <= near else "infeasible", {"bounds": touched, "g": abs(room) <= near if gap else None}]


def witness_of(r):
    if not num(r["value"]):
        return "invalid:NONFINITE"
    return "valid" if r["feasibility_class"] in ("exact_feasible", "numerically_accepted") else "invalid:INFEASIBLE_RETURN"


def summary_of(rows):
    """ρ 의 분모를 구할 때 적는 요약 (reil_c4_h.py:903)."""
    good = sorted((r for r in rows if r["witness"] == "valid"), key=lambda r: (r["value"], r["run_id"]))
    top = good[0] if good else {"value": None, "x": None, "run_id": None}
    seeds = {str(k): min((r["value"] for r in good if r["seed"] == k), default=None) for k in (0, 1)}
    return {"n_rows": len(rows), "expected": 128, "complete": len(rows) == 128, "n_valid": len(good), "unfit": not good, "J0": top["value"], "x_hat": top["x"],
            "argmin_run_id": top["run_id"], "per_seed_min": seeds, "ranked_run_ids": [r["run_id"] for r in good],
            "invalid_by_reason": dict(Counter(r["witness"][8:] for r in rows if r["witness"] != "valid")), "termination_counts": dict(Counter(r["termination"] for r in rows))}


def copies(rec, need, units, table, p, count):
    """9–14 — 원본 (행 · 감시 줄 · 시각) 에서 계산되는 것을 다시 계산해, 적힌 곳마다 견준다. units = 저장된 계획 (wave 가 0 이면 비어 있다) · table = unit 표 전체."""
    per_wave = [list(dict.fromkeys(x["unit"] for x in tasks)) for tasks in p]
    line_copies(rec, need.at(9), per_wave)
    stage_copies(rec, need.at(10), units, per_wave)
    count_copies(rec, need.at(11), units, table, per_wave, count)
    validity_copies(rec, need.at(12), units, table, per_wave)
    relations(rec, need.at(13), per_wave)
    same_values(rec, need.at(14))


def line_copies(rec, need, per_wave):
    """9 — 중지의 까닭이 같은 줄의 다른 칸과 맞는가 · 감시 줄의 값이 규칙 (RULE_A) · 운영 (OPERATION) · 자원 (RESOURCES) 기록에 그대로 있는가."""
    h, rule, op, res, ls, pa = rec["HEADER"], rec["RULE_A"], rec["OPERATION"], rec["RESOURCES"], rec["SUPERVISOR_A"], rec["STORE_A"]["phase_a"]
    handed = rec["END_RECORD"]["handoff"]["units"]
    need("line_limits", "HEADER", eq([h["limits_a"], h["times_s"], h["n_workers"]], [LIMITS, TIMES, 4]))
    need("line_limits", "RESOURCES", same(res, "limits_a", LIMITS))
    need("rule_copy", "units", same(rule, "units", {u: v for ln in ls for u, v in ln["units"].items()}))
    need("rule_copy", "post_checks", same(rule, "post_checks", [f for ln in ls for f in ln["post_checks"]]))
    need("rule_copy", "waves 의 수", len(rule["waves"]) == len(op["waves"]) == len(res["waves"]) == len(ls))
    for w, o, q, ln, us in zip(rule["waves"], op["waves"], res["waves"], ls, per_wave):
        k, t0, called, fails, why = ln["wave"], ln["t0"], ln["supervise_called"], ln["post_checks"], ln["global_stop_returned"]
        need("rule_copy", "waves 의 칸", set(w) == {"wave", "supervise_called", "stop_rule", "p4_failures", "p5_units"} | ({"reason"} if not called else set()) and (w["stop_rule"] is not None) == called)
        shut, texts = (w["stop_rule"]["closed_units"], w["stop_rule"]["unit_reasons"]) if called else ([], {})
        p5 = {u: ("INCOMPLETE", {}) if ln["units"][u]["p5"] == "INCOMPLETE" else p5_told(pa[u], t0, u in shut, texts.get(u, "")) for u in us}
        need("operation_copy", "waves 의 칸", set(o) == OPERATED | {"n_post_checks", "line_ok", "line_error"} | ({"t_return", "global_stop_supervise", "resources"} if called else set()))
        for key, v in (("wave", k), ("supervise_called", called), ("p4_failures", [f for f in fails if f["check"] == "P4"])) + (() if called else (("reason", ln["reason"]),)):
            need("rule_copy", "waves." + key, same(w, key, v))
        need("rule_copy", "waves.p5_units", eq(w["p5_units"], {u: {"verdict": v, "basis": basis} for u, (v, basis) in p5.items()}))
        for key in sorted(OPERATED) + ["t_return"] * called:
            need("operation_copy", "waves." + key, same(o, key, ln[key]))
        need("operation_copy", "waves.n_post_checks", same(o, "n_post_checks", len(fails)))
        need("rule_copy", "감시 줄의 P5 = 규칙 기록의 P5", all(ln["units"][u]["p5"] == p5[u][0] for u in us))
        need("operation_copy", "waves.line_ok", same(o, "line_ok", True) and same(o, "line_error", None))
        need("resources_copy", "", eq(q, {"wave": k, "resources": o.get("resources")}) and (o.get("resources") is not None) == called)
        need("stop_text", "수 대신 적힌 이름", LOOP.TYPED not in " ".join([str(why), *texts.values()]))
        if not called:
            need("stop_text", "남은 시간", LOOP.tells(why, f"단계 경계 — 남은 측정 시간 {ln['remaining']:.3f} s ≤ 60 s — wave {k} 를 시작하지 않는다 (D_meas {rec['END_RECORD']['deadlines']['D_meas']:.3f})"))
            continue
        g, lim, p6, one = ln["global_stop"], ln["limits"], o["resources"]["p6"], w["stop_rule"]
        need("operation_copy", "waves.global_stop_supervise", same(o, "global_stop_supervise", g))
        need("line_limits", "감시 줄", eq(lim, dict(LIMITS, measure=ln["remaining"])) and ln["deadline_rel"] == (t0 + lim["measure"]) - t0)
        need("resources_copy", "표본의 요약", eq(o["resources"], resources_of(ln["samples"], p6)))
        need("resources_copy", "표본의 형", all(x["value"] is None or type(x["value"]) is int for x in ln["samples"]["rss"])
             and all(x["value"] is None or [type(v) for v in x["value"]] == [int, int] for x in ln["samples"]["disk"]))
        told = post_told(ln, p6, us, pa, p5)
        # 멈춘 까닭이 디스크 표본이면 세지 못했어도 그 항목을 적는다 (reil_c4a_run.py:1244–1246)
        uncounted = not eq(fails, told) and not str(ln["global_stop"]).startswith("디스크 표본:") and eq(fails, [f for f in told if f["value"]["item"] != "check_1_in_wave_sample"])
        need("post_items", "", uncounted or eq(fails, told))
        need("post_items", "세지 않은 용량 표본", not uncounted)
        need("stop_text", "감시", stop_shown(ln, one["ticks"]))
        need("stop_text", "다 읽지 못한 큐", not any(g == LOOP.dead_text(w, code) for w, code in ln["exitcodes"].items() if w in ln["worker_end"] or w in ln["worker_deadline"]))
        need("stop_text", "멈춘 뒤에 돌아옴", t0 + ln["t_stop"] <= ln["t_return"])
        need("stop_text", "중단 행의 지난 시간", all(abs(ln["t_stop"] - r["t_start_rel"] - r["elapsed_s"]) <= 1e-6 for u in us for r in pa[u] if r["state"] == "STARTED_INTERRUPTED"))
        if g is None and fails:
            need("stop_text", "사후 검사", why == first_fail(fails, k))
        # 비용 규칙 자신의 기록 — 규칙이 낸 중지는 글의 머리로 안다
        kind, par, ticks = next((v for head, v in RULE_HEADS.items() if str(g).startswith(head)), None), one["params"], one["ticks"]
        need("rule_record", "params", eq([par[key] for key in ("n_tasks", "units", "deadline_rel", "unit_limit_s", "n_workers")], [ln["n_tasks"], us, ln["remaining"], LIMIT_S, 4]))
        need("rule_record", "설명 글", len(par) == 10 and eq([par["rules"], par["tick_fields"]], [LOOP.RULE_TEXT, list(LOOP.TICK_FIELDS)]))
        need("rule_record", "stop", same(one, "stop", g if kind else None))
        unwritten = LOOP.unwritten_call(ln, one)
        need("rule_record", "ticks", (unwritten or one["n_calls"] == len(ticks)) and [v[-1] for v in ticks if v[-1] is not None] == ([kind] if kind else []))
        need("rule_record", "unit_reasons", (g in one["unit_reasons"].values()) == (kind == "unit") and (kind is not None or unwritten or one["unit_reasons"] == {}))
        need("rule_record", "tick 이 없는 부름", not unwritten)
        need("rule_record", "errors", one["errors"] == ([g] if kind == "error" else []))
        need("rule_record", "까닭의 글", rule_says(kind, one, t0, pa))
        need("rule_record", "판정 함수의 메모리 오류", not LOOP.misjudged(ln))
        need("rule_record", "closed_units", set(one["closed_units"]) == set(one["closed_at"]) and all(
            p5[u][0] == "UNDETERMINED" or p5[u][0] == "WITHIN_900" and p5[u][1]["last_end_rel"] <= one["closed_at"][u] <= p5[u][1]["first_start_rel"] + LIMIT_S
            for u in one["closed_units"]))
        # 실행기는 그 wave 가 멈췄는지는 보지 않고 다 끝난 unit 을 인계한다 (reil_c4a_run.py:1548–1581). 중지 없이 끝난 wave 에서 인계된 unit 은 모두 닫혀 있다 (13 의 관계 19)
        need("rule_record", "멈춘 wave 의 unit", g is None or not {*us} & {*handed})


def stop_shown(ln, ticks=()):
    """감시가 멈춘 까닭의 글이 같은 줄의 표본 · 시각 · 종료 코드와 맞는가 (reil_c4_monitor.py:57 · :237). 한도를 넘은 표본이 있으면 그것이 마지막 표본이고 까닭은 그 글이다.
    표본을 하나 넘길 때마다, 또 중지 없이 끝나기 바로 앞에 두 감시기의 공백을 다시 본다 (:314 · :333 · :341) — 그때 한도를 넘어 있었으면 공백을 확인한 글로 멈춘다. ticks = 그 wave 의 규칙 기록의 tick."""
    g, lim, valid = ln["global_stop"], ln["limits"], {"메모리": None, "디스크": None}      # 유효 표본이 아직 없음 (None) 은 0.0 초의 표본과 다르다
    top, half = {"메모리": lim["rss_gap"], "디스크": lim["disk_gap"]}, 0.005 + 1e-9      # 글의 공백은 소수 둘째 자리까지다
    order = sorted(((x, name) for name, key in (("메모리", "rss"), ("디스크", "disk")) for x in ln["samples"][key]), key=lambda v: v[0]["t_before"])

    def silent(at):
        """그때 공백이 한도를 넘어 있던 감시기가 있는가."""
        return any(t is not None and at - t > top[name] for name, t in valid.items())
    if any(e.get("stage") == "stop_rule" for e in ln["structural"]) and not (g or "").startswith("구조 오류: "):
        return False                                                  # 비용 규칙의 구조 사건은 바로 그 까닭으로 멈춘다 — 표본이 까닭인 바퀴에서는 규칙을 부르지 않는다 (reil_c4_monitor.py:224 · :314–318)
    for i, (x, name) in enumerate(order):
        v, gap, now, told = x["value"], x["gap_since_valid"], x["t_after"], None
        if x["latency"] != now - x["t_before"] or now > ln["t_stop"] or not (gap == now - valid[name] if valid[name] is not None else x["latency"] <= gap <= now) or (v is None) != (x["error"] is not None):
            return False                                              # 공백은 앞의 유효 표본부터, 그것이 없으면 감시를 시작한 때부터 잰다. 재는 함수는 값을 내거나 예외를 내므로 (:113–144), 값이 없으면 예외의 글이 있다
        if x["error"] is not None:
            told = f"{name} 감시 실패 (표본 예외): {x['error']}"
        elif gap > top[name]:
            told = f"{name} {'첫 표본 지연' if valid[name] is None else '늦은 성공 표본'} — 마지막 유효 표본 뒤 {gap:.2f} s > {float(top[name])} s"
        else:                                                         # 제때의 표본만 공백의 기준을 옮긴다
            valid[name] = now
            if name == "메모리" and v > lim["rss"]:
                told = f"메모리 표본 {v} B > 상한 {lim['rss']} B"
            if name == "디스크" and (v[0] > lim["disk_new"] or v[1] < lim["disk_free"]):
                told = f"디스크 표본: 새 산출 {v[0]} B (상한 {lim['disk_new']}) · 여유 {v[1]} B (하한 {lim['disk_free']})"
        if told:
            return i + 1 == len(order) and g == told
        if i + 1 < len(order) and silent(now):
            return False
    gone, last = {**ln["worker_end"], **ln["worker_deadline"]}, max([x["t_after"] for x, _ in order[-1:]] + [t[0] for t in ticks[-1:] if t[0] is not None], default=0.0)
    late = re.fullmatch(r"(메모리|디스크) 공백 \(확인 · 표본 아님\) — 마지막 유효 표본 뒤 ([0-9.]+) s > ([0-9.]+) s", g or "")
    if late:                                                          # 확인한 때는 적히지 않는다 — 마지막으로 적힌 때와 멈춘 때의 사이다. 메모리를 먼저 본다 (:255)
        told, since, memory = float(late[2]), valid[late[1]], valid["메모리"]
        return since is not None and late[3] == str(float(top[late[1]])) and max(top[late[1]], last - since) - half <= told <= ln["t_stop"] - since + half and (
            late[1] == "메모리" or since + told - memory <= top["메모리"] + half)      # 공백은 늘 표본 뒤에 확인하므로 앞의 유효 표본이 있다 (:314 · :333 · :341)
    edge = next((k for k in LOOP.EDGES if g == LOOP.edge_text(lim["measure"], k)), None)
    if order and silent(order[-1][0]["t_after"]) and edge not in ("메모리 표본 뒤", "디스크 표본 뒤"):      # 표본 바로 뒤에는 마감을 공백보다 먼저 본다 (:311 · :330)
        return False
    if g is None:
        return len(gone) == 4 and not silent(last)
    if edge:
        return ln["t_stop"] >= ln["deadline_rel"] and (edge != "작업자가 봄" or bool(ln["worker_deadline"]) and len(gone) == 4)
    if g.startswith("작업자 "):
        return g in [LOOP.dead_text(w, code) for w, code in ln["exitcodes"].items() if code is not None]      # 그 작업자의 마지막 말이 적혀 있으면 보류다 ('다 읽지 못한 큐')
    return g.startswith(("구조 오류: ",) + tuple(RULE_HEADS))


def post_told(ln, p6, us, pa, p5):
    """그 wave 의 사후 검사 전부를 행 · 같은 줄의 칸 · 뒤의 용량 재측정에서 다시 만든다 — 차례와 값까지 (reil_c4a_run.py:1178–1261).
    필수 증거 (P2) 와 행 신원 (P3) 의 실패가 적힌 실행은 이 항목을 참으로 하지 않는다. 용량 재측정이 예외로 끝났으면 그 예외의 글은 여기서 알 수 없어 적힌 것을 쓴다."""
    out, lim, alive, g = [], ln["limits"], ln["owned_alive_after"], ln["global_stop"]

    def fail(check, item, task_id=None, unit=None, **value):
        out.append({"wave": ln["wave"], "check": check, "task_id": task_id, "unit": unit, "value": {"item": item, **value}})
    if type(alive) is not int or alive != 0:
        fail("P1", "owned_alive_after", owned_alive_after=alive)
    if ln["drain_ok"] is not True:
        fail("P1", "drain_ok", drain_ok=ln["drain_ok"])
    for u in us:
        for r in pa[u]:
            if r["state"] == "COMPLETED" and not row_ok(r, ln["t0"])[0]:
                for item, value in p4_told(r, ln["t0"]):
                    fail("P4", item, r["task_id"], u, **value)
    for u in us:
        if p5[u][0] in ("EXCEEDED_900", "UNDETERMINED"):
            fail("P5", p5[u][0], None, u, **p5[u][1])
    over = [x for x in ln["samples"]["disk"] if x["value"] is not None and (x["value"][0] > lim["disk_new"] or x["value"][1] < lim["disk_free"])]
    told = isinstance(g, str) and g.startswith("디스크 표본:")
    if told or over:
        fail("P6", "check_1_in_wave_sample", check_point="①", reason=g, by_reason=told, samples_over=len(over),
             first_over={"t_after": over[0]["t_after"], "new": over[0]["value"][0], "free": over[0]["value"][1]} if over else None)
    if p6 is None:
        text = next((f["value"].get("error") for f in ln["post_checks"] if f["value"]["item"] == "sample_error"), None)
        fail("P6", "sample_error", error=text if type(text) is str else "")
    elif not (num(p6["new"]) and num(p6["free"])):
        fail("P6", "sample_form", new=p6["new"], free=p6["free"])
    else:
        if p6["new"] > lim["disk_new"]:
            fail("P6", "disk_new", new=p6["new"], limit=lim["disk_new"])
        if p6["free"] < lim["disk_free"]:
            fail("P6", "disk_free", free=p6["free"], limit=lim["disk_free"])
    return out


def first_fail(fails, k):
    """감시의 중지가 없을 때 사후 검사가 만드는 까닭의 글 — 번호순 첫 실패 (reil_c4a_run.py:973 · :978)."""
    f = min(fails, key=lambda f: f["check"])
    where = " · ".join([f"{name} {f[key]}" for name, key in (("unit", "unit"), ("task", "task_id")) if f[key] is not None])
    value = json.dumps({key: v for key, v in f["value"].items() if key != "item"}, ensure_ascii=False, sort_keys=True)
    return (f"runner_a 사후 검사 — {f['check']} {CHECKS[f['check']]} — {f['value']['item']}" + (f" ({where})" if where else "") + f" {value} · wave {k} 실패 {len(fails)} 건")[:400]


def rule_says(kind, one, t0, pa):
    """비용 규칙이 멈춘 글 전체를 마지막 tick 과 행에서 다시 짓는다 (reil_c4a_run.py:794 · :847). 통지가 늦게 왔을 수 있으면 될 수 있는 글이 여럿이고, 그 가운데 하나여야 한다."""
    if kind in (None, "error"):
        return True
    tick, par, said, stop = one["ticks"][-1], one["params"], one["unit_reasons"], one["stop"]
    now = tick[0]
    ended = {u: [r for r in pa[u] if r["state"] == "COMPLETED" and not (num(r["t_end"]) and r["t_end"] - t0 > now)] for u in par["units"]}
    if any(not any(LOOP.tells(text, want) for want in unit_texts(u, pa[u], ended[u], now, tick[6], par["wave_id"])) for u, text in said.items()):
        return False
    if kind == "cost":
        return LOOP.tells(stop, LOOP.cost_text(tick, par))
    if kind == "unit":
        return stop == next(said[u] for u in par["units"] if u in said)
    wrong = sorted((r["task_id"], why) for rs in ended.values() for r in rs for word, why in [LOOP.sample_of(r)] if word == "형식 오류")
    return stop in [LOOP.format_text(tid, why, tick[4], par["wave_id"]) for i, (tid, why) in enumerate(wrong) if len(wrong) - i >= tick[4]] \
        or stop in [LOOP.format_text(r["task_id"], LOOP.UNJUDGED, tick[4], par["wave_id"]) for rs in ended.values() for r in rs]


def unit_texts(u, rows, ended, now, left, wave):
    """그 tick 에 unit u 의 900 s 까닭으로 적힐 수 있는 글들 — 가장 이른 시작의 통지가 늦게 왔으면 규칙은 다른 작업자의 첫 시작을 본다."""
    firsts = {}
    for r in rows:
        if r["t_start_rel"] is not None and r["t_start_rel"] <= now:
            firsts.setdefault(r["worker"], r["t_start_rel"])
    out = [LOOP.unit_text("in_progress", u, wave, first, now, n) for first in firsts.values() if now - first > LIMIT_S for n in range(max(1, len(rows) - len(ended)), min(len(rows), left) + 1)]
    if len(ended) == len(rows) and now - min(firsts.values()) > LIMIT_S:
        first, walls = min(firsts.values()), [r["t_start_rel"] + r["wall"] for r in rows if LOOP.wall_ok(r["wall"])]
        low = max(walls, default=None)
        out.append(LOOP.unit_text("lower_bound" if low is not None and low - first > LIMIT_S else "unobserved", u, wave, first, now, 0, low, len(rows) - len(walls)))
    return out


def resources_of(samples, p6):
    rss, disk = ([x["value"] for x in samples[key]] for key in ("rss", "disk"))
    good, pairs = [v for v in rss if v is not None], [v for v in disk if v is not None]
    return {"rss_samples": len(rss), "rss_max": max(good, default=None), "disk_samples": len(disk), "disk_new_max": max((v[0] for v in pairs), default=None),
            "disk_free_min": min((v[1] for v in pairs), default=None), "p6": p6}


UNCOMPARED = "미완 — phase_a_complete false: 완료 대조 예외 MemoryError: "      # 다 끝난 unit 도 이 까닭으로 인계에서 빠질 수 있고, 실행은 유효하다 (reil_c4a_run.py:1563–1568)


def compared(ho, pa):
    """인계 기록 하나를, 완료를 견주다가 난 메모리 오류가 없었을 때의 꼴로 되돌린다 → (되돌린 기록, 그런 까닭이 있었는가). 실행기는 끝 기록을 쓰기 앞과 뒤에 인계를 따로 정하므로 (:1895 · :1925) 한쪽에만
    있을 수도 있다."""
    units, out, broke = ho["units"], ho["excluded"], False
    for u, got in out.items() if type(out) is dict else ():
        if type(got) is list and UNCOMPARED in got and u in pa:
            broke, (left, why) = True, unfinished_of(pa, [u])
            got = [w for x in got for w in ([f"미완 — phase_a_complete false: {'; '.join(why[u])}"] * bool(left[u]) if x == UNCOMPARED else [x])]
            out = {**{k: v for k, v in out.items() if k != u}, **({u: got} if got else {})}
            units = units if got else sorted([*units, u])
    return ({**ho, "units": units, "excluded": out} if broke else ho), broke


def unfinished_of(pa, order):
    """unit → 끝나지 않은 상태의 이름 (없으면 빈 목록) 과 그 까닭의 글."""
    left = {u: sorted({r["state"] for r in pa[u]} - {"COMPLETED"}) for u in order}
    return left, {u: [f"완료가 아닌 상태 {v}", "run 번호 누락 · 중복"] if v else [] for u, v in left.items()}


def stage_copies(rec, need, units, per_wave):
    """10 — 미실행의 까닭 글 · 사건의 목록 · ρ 의 분모를 구한 요약 · 단계의 결과를 행에서 다시 만든다 (reil_c4_hb.py 의 `stage_a` · `rho_wave`)."""
    s, op, end, ls = rec["STORE_A"], rec["OPERATION"], rec["END_RECORD"], rec["SUPERVISOR_A"]
    pa, nr, den, stop = s["phase_a"], s["not_run"], s["rho_denominators"], ls[-1]["global_stop_returned"] if ls else None
    left, why = unfinished_of(pa, [u for us in per_wave for u in us])
    events, sums, rho = [], {}, []

    def event(kind, key, **kw):
        events.append({"seq": len(events) + 1, "kind": kind, "key": key, **kw})

    def finished(us, key):
        if stop is not None and us is per_wave[-1]:
            event("global_stop", key, reason=stop)
        for u in us:
            event("phase_a_incomplete" if left[u] else "phase_a_complete", u, reasons=why[u])
    for u in units:
        if u in nr and not u.startswith("rho|"):
            need("not_run_text", "J_Vs", same(nr[u], "reason", "P0 끝점 수용 아님 → 그 셀 H4 UNFIT (부속 A §4-3) — 적용 가능성 실패이지 반증이 아니다"))
            event("not_run", u, category=nr[u]["category"])
    if per_wave:
        finished(per_wave[0], "phase_a wave 1")
    for u in (u for u in units if u.startswith("rho|")):
        deps, after = [f"{d}|A0|{u.split('|')[2]}" for d in ("J_V", "J_D")], after_stop(u, units, nr, [stop])
        if not after and not any(left[d] for d in deps):
            sums.update({d: summary_of(pa[d]) for d in deps})
        if u in nr:
            held = [f"앞 파 전역 중지 ({stop}) — ρ 를 시작하지 않는다"] * after + [f"{d}: {'; '.join(why[d])}" for d in deps if left[d]]
            need("not_run_text", "ρ", same(nr[u], "reason", f"선행 미완 — {' · '.join(held)} (중단 · 선행 미완을 완료로 취급하지 않는다)" if held else
                                           f"분모 Ĵ⁽⁰⁾ 가 유한한 양수가 아님 (J_V {best(pa[deps[0]])} · J_D {best(pa[deps[1]])}) → 결합 UNFIT (A §1-2)"))
            event("not_run", u, category=nr[u]["category"])
            rho.append({"status": "NOT_RUN", **nr[u]})
        else:
            event("rho_start", u, denominators=den[u])
            finished(next(us for us in per_wave if us == [u]), u)
            rho.append({"status": "DONE", "denominators": den[u], "complete": not left[u]})
    need("store_copy", "events", same(s, "events", events))
    need("store_copy", "seq", same(s, "seq", len(events)))
    need("store_copy", "summaries", same(s, "summaries", sums))
    stage = {"called": bool(ls), "error": None, "stop": None if stop is None else f"단계 A 전역 중지 — {stop} (계획 단위는 모두 기록 · 분류했다)"[:2000],
             "result": None if stop is not None or not ls else {"planned": units, "wave1": per_wave[0], "rho": rho}}
    need("stage_copy", "END_RECORD", same(end["experiment"], "stage_a", stage))
    need("stage_copy", "OPERATION", same(op, "stage_a", stage))


def count_copies(rec, need, units, table, per_wave, count):
    """11 — 행 무결성 · 셈 · 경고 집계 · 끝 기록의 실험 요약을 행에서 다시 센다."""
    s, end, cnt, ri, ls, rows = rec["STORE_A"], rec["END_RECORD"], rec["COUNTS"], rec["ROW_INTEGRITY_A"], rec["SUPERVISOR_A"], rec["ROWS_A"]
    pa, nr, ex, order = s["phase_a"], s["not_run"], end["experiment"], [u for us in per_wave for u in us]
    state, (left, _), t0 = {u: [r["state"] for r in pa[u]] for u in order}, unfinished_of(pa, order), {u: ln["t0"] for ln in ls for u in ln["units"]}
    bad = {u: {r["task_id"] for r in pa[u] if (not row_ok(r, t0[u])[1] if r["state"] == "COMPLETED" else broken_told(r))} for u in order}
    need("integrity_copy", "STORE_A", same(s, "row_integrity", ri))
    need("integrity_copy", "units", eq({u: {k: v for k, v in d.items() if k != "structural"} for u, d in ri["units"].items()}, {
        u: {"integrity_ok": not bad[u], "n_rows": 128, "n_planned": 128, "start": count[u],
            "legit_incomplete": [r["task_id"] for r in pa[u] if r["state"] != "COMPLETED" and r["task_id"] not in bad[u]]} for u in order}))
    need("integrity_copy", "structural", all(eq(d["structural"], [{"kind": "field", "task_id": r["task_id"], "detail": text} for r in pa[u] if r["task_id"] in bad[u] for text in broken_told(r)])
                                             for u, d in ri["units"].items()))
    need("integrity_copy", "ok", same(ri, "ok", not any(bad.values())))
    need("integrity_copy", "END_RECORD", same(end, "row_integrity_ok", ri["ok"]))
    n, classes, stop = Counter(v for u in order for v in state[u]), dict.fromkeys(CLASSES, 0), ls[-1]["global_stop_returned"] if ls else None
    for u in order:
        classes[CLASSES[0] if not left[u] else CLASSES[2] if set(state[u]) == {"NOT_STARTED"} else CLASSES[1]] += 1
    both = {"unit_classes": classes, "run_states": dict(n), "executed_runs": n["COMPLETED"], "global_stops": [stop] if stop is not None else [],
            "unfit_units": sum(not left[u] and best(pa[u]) is None for u in order)}
    for k, v in dict(both, planned_units=len(units), run_units=len(order), not_run=dict(Counter(d["category"] for d in nr.values())), unaccounted_units=[],
                     planned_runs=128 * len(units), row_count_mismatch=0, not_run_runs=128 * len(nr), unaccounted_runs=0).items():
        need("counts_copy", k, same(cnt["plan_counts"]["phase_a"], k, v))
    need("counts_copy", "다른 단계의 칸", eq({k: v for k, v in cnt["plan_counts"].items() if k != "phase_a"}, OTHER_STAGES))
    need("counts_copy", "not_run 의 까닭", same(cnt, "not_run", nr))
    need("counts_copy", "identities", same(cnt, "identities", {"units": True, "runs": True}))
    missing = [u for u in table if u not in units]
    need("counts_copy", "END_RECORD", same(end, "counts_for_validity", {
        "unaccounted_units": missing, "unaccounted_runs": 128 * len(missing), "row_count_mismatch": 0, "plan_units_missing_from_store": missing}))
    for k, v in dict(both, persistent_stop=stop, post_checks=sum(len(ln["post_checks"]) for ln in ls), unit_verdicts={u: v["p5"] for ln in ls for u, v in ln["units"].items()},
                     not_run=nr).items():
        need("experiment_copy", k, same(ex, k, v))
    need("warnings_copy", "", eq({k: v for k, v in rec["WARNINGS"].items() if k not in ("scope", "reeval_warnings")}, {"max_keys": 50, **warnings_of(rows["rows"])}))
    need("rows_copy", "ROWS_A.n_rows", same(rows, "n_rows", len(rows["rows"])))


def validity_copies(rec, need, units, table, per_wave):
    """12 — 입력의 sha256 · 마감 시각 · 유효성의 조각 · 뺀 까닭 · 실행기 밖의 두 사본 (run-a 의 출력 요약 · launcher 의 기록)."""
    s, h, end, rule, ls, pre = rec["STORE_A"], rec["HEADER"], rec["END_RECORD"], rec["RULE_A"], rec["SUPERVISOR_A"], rec["END_RECORD"]["pre"]
    ident, op, a, meta, run, dl, val, ri = rec["IDENTITY"], rec["OPERATION"], rec["RUN_A"], rec["META"], end["runner"], end["deadlines"], end["validity"], rec["ROW_INTEGRITY_A"]
    need("header_copy", "units", same(h, "units", table))
    # 자료를 읽어 만든 것 — 앞의 것은 실행기도 P0 의 결과와 같은지 정확히 견주므로 (reil_c4a_run.py:1660–1688 · :1760) 다를 수 없고, 뒤의 모형 열하나와 반쪽 전지의 지문은 앞선 실행의 것이다 (2026-11-06 과 2026-12-08 이 서로 같다)
    need("header_copy", "P0 와 견준 수", same(h, "p0_binding", DATA_SEEN["p0_binding"]))
    need("header_copy", "읽은 자료의 지문", same(h, "consumed", DATA_SEEN["consumed"]))
    need("header_copy", "gates", eq(h["gates"], {str(r["row"]): gate_of(r["V_first"], r["V_last"]) for r in h["p0_binding"]["rows"]}))
    # 승인 결속의 사본 — launcher 의 사전 대조와 HEADER 에 같은 내용이 넷 있다
    bind, told = h["approval"]["binding"], h["approval"]["approval"]
    need("approval_copy", "승인의 뜻", eq({k: told.get(k) for k in APPROVED}, APPROVED) and same(bind, "approval_scope", APPROVED["scope"]) and type(told.get("user_text")) is str and told["user_text"].strip() != "")
    # 원장은 launcher 와 실행기가 따로 읽는다 — 그 사이에 뒤에 글이 붙으면 승인 절은 같고 파일의 sha256 만 다르다 (reil_c4a_launch.py:886 · reil_c4a_run.py:731)
    mine, theirs = {**h["approval"]}, {**rec["PRECHECK"]["approval"]}
    need("approval_copy", "원장의 sha256", all(re.fullmatch("[0-9a-f]{64}", d.pop("ledger_sha256")) for d in (mine, theirs)))
    need("approval_copy", "HEADER.approval", eq(mine, theirs))
    need("approval_copy", "HEADER.consumed_binding", eq(h["consumed_binding"], bind))
    need("approval_copy", "PRECHECK.consumed", eq(rec["PRECHECK"]["consumed"], {k: v for k, v in bind.items() if k != "approval_scope"}))
    need("approval_copy", "PRECHECK.inputs", eq(rec["PRECHECK"]["inputs"], bind["inputs"]))
    need("approval_copy", "한도", eq([bind[k] for k in ("limits_a", "times_s", "n_workers", "tick_s", "disk_every_s")], [LIMITS, TIMES, 4, 1.0, 5.0]) and eq([h["tick_s"], h["disk_every_s"]], [1.0, 5.0]))
    need("approval_copy", "입력의 sha256 · 크기", all(eq({key: (ident["start"].get(k) or {}).get(key) for key in v}, v) for k, v in bind["inputs"].items()))
    need("approval_copy", "IDENTITY 의 세 해시", all(same(ident, k, h["approval"][k]) for k in ("ledger_sha256", "request_sha256", "section_sha256")))
    for where, v in input_places(rec, "ARRAYS_MANIFEST.json").items():
        need("arrays_copy", where, v == PIN["arrays"])
    need("arrays_copy", "npy 넷", eq(h["arrays"]["c6_direct_match"], dict.fromkeys(rec["mat"]["npy_sha"], True)))
    # 시각
    need("deadline_copy", "식", dl["D_prep"] == dl["t_a0"] + TIMES["prep"] and dl["D_meas"] == dl["t_run0"] + TIMES["measure"]
         and dl["D_clean"] == dl["D_meas"] + TIMES["clean"] and dl["D_rec"] == dl["D_clean"] + TIMES["record"])
    need("deadline_copy", "wave 0 의 t_rec0", bool(ls) or dl["t_rec0"] == dl["t_run0"])
    need("deadline_copy", "차례", dl["t_a0"] <= dl["t_run0"] <= dl["t_rec0"] <= a["record"]["final_snapshot"] and h["prepare_elapsed_s"] >= 0)
    ready = dl["t_run0"] - dl["t_a0"] - h["prepare_elapsed_s"]          # HEADER 를 만들고 바로 실행을 시작한다 (reil_c4a_run.py:1798 · :1952)
    need("deadline_copy", "준비의 끝", ready >= 0)
    need("deadline_copy", "준비의 끝의 위쪽", ready <= LOOP.SOON)
    for f in ("HEADER", "OPERATION"):
        need("deadline_copy", f, same(rec[f], "deadlines", dl))
    need("deadline_copy", "HEADER 의 시작 시각", same(h, "t_a0", dl["t_a0"]))
    need("prep_time", "END_RECORD", end["prep_exceeded"] is (dl["t_run0"] > dl["D_prep"]))
    need("prep_time", "OPERATION", same(op, "prep_exceeded", end["prep_exceeded"]))
    # 유효성의 조각
    for k in ("calls", "supervise_calls", "supervisor_lines", "persistent_stop", "ok", "problems"):
        need("runner_copy", k, same(op["runner"], k, run[k]))
    for k in ("supervise_errors", "line_errors"):
        need("runner_copy", k, same(op, k, []) and same(run, k, []))
    start, stop, names = ident["start"], ident["end"], sorted({"END_RECORD.json", *RECORDED} | ({"SUPERVISOR_A.jsonl"} if ls else set()))
    changed = sorted(k for k in set(start) | set(stop) if (start.get(k) or {}).get("sha256") != (stop.get(k) or {}).get("sha256") or not (start.get(k) or {}).get("sha256"))
    need("identity_copy", "HEADER", same(h, "inputs_start", start))
    need("identity_copy", "changed", same(ident, "changed", changed))
    need("identity_copy", "기대값과의 비교", all(v["ok"] is all(same(v, key, w) for key, w in v["expected"].items()) for d in (start, stop) for v in d.values()))
    need("identity_copy", "시작의 입력", all(v["ok"] is True for v in start.values()))
    need("identity_copy", "입력의 기대값", {n for n in start if not n.startswith("scripts/")} == {*INPUTS, "C6_MANIFEST.json", "ARRAYS_MANIFEST.json"} and all(eq(start[n]["expected"], v) for n, v in INPUTS.items()))
    need("identity_copy", "끝의 나머지 칸", all(eq(stop[k], start[k]) for k in stop if k not in changed))
    need("identity_copy", "끝의 이름과 기대값", set(stop) == (set(start) if ident["rehash_error"] is None else set()) and all(same(stop[k], key, start[k][key]) for k in stop for key in ("path", "expected")))
    was, after = ({k: {key: w for key, w in v.items() if key != "path"} for k, v in d.items()} for d in (rec["PRECHECK"]["data"], meta["postcheck"]["data"]))
    need("identity_copy", "launcher 가 읽은 자료 파일", set(was) == {"LFP_Data.xlsx", "util_LFP.py"} and all(eq(v, {key: w for key, w in start[k].items() if key != "path"}) for k, v in was.items())
         and (meta["postcheck"]["ok"] is not True or eq(after, was)))
    told = [f"끝 식별 변화 {changed}"] * bool(changed) + [f"끝 식별 재해시 실패 — {ident['rehash_error']}"] * (ident["rehash_error"] is not None)
    more = pre["problems"][len(told):]                                  # 남는 까닭은 끝에서 다시 만든 옵션이 다를 때만 있다 (그 비교 자체는 옵션 항목이 한다)
    need("valid_pieces", "사전 대조", pre["problems"][:len(told)] == told and (more == [] or not eq(end.get("options"), s.get("options"))) and pre["ok"] is (pre["problems"] == []))
    post, errors = [f for ln in ls for f in ln["post_checks"]], [e for r in rule["rules"] for e in r["errors"]]
    bad, unsure = Counter(f["check"] for f in post if f["check"] != "P5"), [f["unit"] for f in post if f["check"] == "P5" and f["value"]["item"] == "UNDETERMINED"]
    told = [f"{c} 실패 {bad[c]} 건" for c in CHECKS if bad[c]] + [f"P5 UNDETERMINED {len(unsure)} unit — {unsure[:5]}"] * bool(unsure)
    told += [f"StopRule_A 내부 예외 {len(errors)} 회 — {errors[0]}"[:400]] if errors else []
    need("valid_pieces", "runner_a", run["problems"] == told and run["ok"] is (told == []))
    before, pub, rows = end["records_before_end"], end["store_publish"], a["record"]
    need("valid_pieces", "파일 이름", before["expected"] == names and before["file_set_ok"] is (before["names"] == [k for k in names if k != "END_RECORD.json"]))
    need("valid_pieces", "STORE_A 게시", eq([pub["ok"], pub["error"], pub["sha256"], pub["bytes"]], [True, None, before["files"].get("STORE_A.json"), rec["mat"]["sizes"]["STORE_A.json"]]))      # 그 파일을 읽었으므로 게시는 성공이어야 한다
    missing, broken = [u for u in table if u not in units], [u for us in per_wave for u in us if ri["units"][u]["integrity_ok"] is not True]
    told_at = lambda state: [text[:600] for ok, text in (             # noqa: E731 — 끝 기록을 쓰기 전의 상태와 다 쓴 뒤의 상태에 같은 글을 쓴다 (reil_c4a_run.py:1890 · :1924)
        (pre["ok"], f"사전 대조 — {'; '.join(pre['problems'])}"), (end["row_integrity_ok"], f"ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit {broken[:10]} (전체 {len(broken)})"),
        (missing == [], f"COUNTS — unaccounted_units {missing} · unaccounted_runs {128 * len(missing)} · row_count_mismatch 0"), (pub["ok"], f"STORE_A — 게시 실패 (재시도 없음): {pub['error']}"),
        (before["file_set_ok"] is True and state == "COMPLETE", f"기록 — file_set_ok {before['file_set_ok']} · record_state {state}"),
        (run["ok"], f"runner_a — {'; '.join(run['problems'])}"),
        (dl["t_rec0"] <= dl["D_clean"], f"D_clean — 마지막 wave 의 반환 t_rec0 {dl['t_rec0']:.3f} > D_clean {dl['D_clean']:.3f}")) if ok is not True]
    fails = told_at(before["record_state"])
    need("valid_pieces", "유효성", eq(val, {"valid": fails == [], "reasons": fails}))
    # 마지막 wave 가 늦게 돌아왔는데 (무효 · 인계 0) 제때 돌아왔다고 적으면, 그 뒤로 기록을 쓰는 데 든 시간이 길어진다. 기록을 시작한 때 (t_rec0) 가 아니라 감시 줄에 적힌 때에서 잰다 (2026-12-08 에는 2.85 s)
    came_back = ls[-1].get("t_return", ls[-1]["t0"]) if ls else dl["t_run0"]
    need("deadline_copy", "마지막 반환 뒤", a["handoff"]["units"] == [] or a["record"]["final_snapshot"] - came_back <= LEFT_OVER_S)
    # 인계에서 뺀 까닭
    left, why = unfinished_of(s["phase_a"], [u for u in units if u not in s["not_run"]])
    for u, got in compared(end["handoff"], s["phase_a"])[0]["excluded"].items():
        v = next(ln["units"][u] for ln in ls if u in ln["units"])
        need("handoff_reason", "", got == (["실행 유효성 false — 인계 0"] if fails else [f"미완 — phase_a_complete false: {'; '.join(why[u])}"] * bool(left[u])
                                           + [f"P5 {v['p5']}"] * (v["p5"] != "WITHIN_900")))
    # 실행기 밖의 두 사본 — 끝 기록까지 다 쓴 뒤에야 시각이나 용량이 한도를 넘으면, 끝 기록에는 '유효' 가 남고 뒤의 두 기록에는 '무효 · 인계 0' 이 적힌다
    late, over, first = rows["final_snapshot"] > dl["D_rec"], rows["output_bytes_after"] > LIMITS["disk_new"], before["record_state"] == "OUTPUT_LIMIT_EXCEEDED"
    state = "RECORD_INCOMPLETE" if late else "OUTPUT_LIMIT_EXCEEDED" if first or over else "COMPLETE"
    last = told_at(state)
    val, ho = {"valid": last == [], "reasons": last}, end["handoff"]
    if val["valid"] is not end["validity"]["valid"]:
        ho = {"units": [], "excluded": {u: ["실행 유효성 false — 인계 0"] for u in s["phase_a"]}}
    for k, v in (("validity", val), ("store_publish", end["store_publish"])):
        need("run_a_copy", k, same(a, k, v))
    need("run_a_copy", "handoff", eq(*(compared(v, s["phase_a"])[0] for v in (a["handoff"], ho))))
    need("run_a_copy", "ok", a["ok"] is val["valid"])
    need("run_a_copy", "record", eq([rows[k] for k in ("names", "file_set_ok")], [sorted([*before["names"], "END_RECORD.json"]), before["file_set_ok"]])
         and eq({k: v for k, v in rows["files"].items() if k != "END_RECORD.json"}, before["files"]))
    # 그 상태의 글 (reil_c4_monitor.py:397–410) — 끝 기록을 쓰기 전에 넘긴 용량의 수는 그 글에만 있다
    text = [f"최종 쓰기 뒤 산출 {n} B > 상한 {LIMITS['disk_new']} B — 성공으로 종결하지 않는다" for n in re.findall("산출 ([0-9]+) B", "".join(rows["problems"][:first])) if int(n) > LIMITS["disk_new"]]
    text += [f"최종 snapshot {rows['final_snapshot']:.3f} s > 기록 한도 {dl['D_rec']} s — 파일 · 해시는 보존하고 미완으로 둔다"] * late
    text += [f"최종 쓰기 뒤 산출 {rows['output_bytes_after']} B > 상한 {LIMITS['disk_new']} B — 성공으로 종결하지 않는다"] * over
    need("run_a_copy", "record 의 상태", (first or before["record_state"] == "COMPLETE") and type(rows["output_bytes_after"]) is int and len(text) == first + late + over and eq(
        [rows[k] for k in ("problems", "limit_violations", "state")],
        [text, ["size"] * (first or over) + ["time"] * late, state]))
    child, terms = meta["child"], meta["stage"]["terms"]
    need("launcher_copy", "child_result", same(meta, "child_result", {"ok": a["ok"], "stop": None, "kind": None, "valid": val["valid"], "reasons": val["reasons"], "record_state": rows["state"]}))
    # 대기 한도를 넘긴 자식은 launcher 가 신호로 끝낸다 — 그 신호가 닿기 앞에 스스로 끝났을 수도 있고, 10 s 안에 끝나지 않으면 종료 코드가 없다 (reil_c4a_launch.py:717–731 · :764–774)
    late, gone = child["timed_out"] is True, child["exited_after_kill"] is True
    need("launcher_copy", "rc", child["rc"] is None if late and not gone else eq(child["rc"], 0 if val["valid"] else 2) or late and eq(child["rc"], -9))
    need("launcher_copy", "stage 의 여섯", eq(terms, {"precheck_ok": rec["PRECHECK"]["ok"] is True, "child_ok": val["valid"], "rc_0": child["rc"] == 0, "timeout_false": child["timed_out"] is False,
                                                   "postcheck_ok": meta["postcheck"]["ok"] is True and meta["errors"] == [], "check4_ok": meta["check4"]["ok"] is True}))
    pc, post, c4 = rec["PRECHECK"], meta["postcheck"], meta["check4"]
    need("launcher_copy", "사전 대조", pc["ok"] is True and pc["problems"] == pc["approval_problems"] == [] and same(meta, "precheck_ok", True) and same(meta, "precheck_problems", []))
    need("launcher_copy", "자식의 끝", same(child, "started", True) and same(meta, "launched", True)
         and (post["ok"] is not True or child["group"]["status"] == "empty" and child["deadline_hit"] is False and child["errors"] == []))
    group = child["group"]                                             # 제때 끝난 자식의 그룹이 처음부터 비어 있었으면 정리한 것이 없다 (reil_c4a_launch.py:678 · :712)
    need("launcher_copy", "자식의 정리", group["status"] != "empty" or eq([group["alive"], group["errors"]], [[], []]) and type(group["observations"]) is int and group["observations"] > 0
         and eq([child["group_first"], child["emergency"]], [None, False]) and (len(child["kill"]) == 1 and type(child["exited_after_kill"]) is bool if child["timed_out"] is True
                                                                                                    else eq([child["kill"], child["exited_after_kill"]], [[], None])))
    need("launcher_copy", "기다리는 한도", eq([meta[k] for k in ("child_wait_s", "kill_wait_s", "group_grace_s", "cleanup_deadline_s")] + [child["cleanup_deadline_s"]], [TIMES["child_wait"], 10.0, 5.0, 20.0, 20.0]))
    # launcher 가 기다린 시간은 자식이 산 시간에, 띄우고 끝내는 데 드는 것을 더한 것이다 — 자식은 끝 기록을 다 쓴 뒤에 끝난다. 시간 초과면 한도를 다 기다렸고, 그 한도는
    # launcher 가 사전 대조에 쓴 만큼 줄어 있다 — 그것이 300 s 를 넘지 않으면 실행기 자신의 한도 넷의 합보다 짧지 않다 (reil_c4a_launch.py:764–775 · :1104). 0.001 은 launcher 가 두 수를 셋째 자리에서 반올림해 적는 몫이다
    life, wait, top = rows["final_snapshot"] - dl["t_a0"], child["wait_s"], child["timeout_s"]
    stuck = any(ln["supervise_called"] and ln["owned_alive_after"] for ln in ls)      # 끝내지 못한 작업자는 실행기가 끝나는 것도 늦추고, launcher 가 잰 메모리에도 들지 않는다
    need("launcher_copy", "기다린 시간", type(wait) is type(top) is float and top <= TIMES["child_wait"] and wait >= (top if child["timed_out"] is True else life) - 0.001)
    need("launcher_copy", "기다린 시간의 위쪽", child["timed_out"] is True or stuck or wait <= life + LEFT_OVER_S)
    need("launcher_copy", "기다리는 한도의 아래쪽", sum(TIMES[k] for k in ("prep", "measure", "clean", "record")) <= top)
    # 메모리 표본은 실행기와 작업자 넷의 합이고, launcher 는 그 가운데 가장 컸던 하나를 끝에 잰다 (reil_c4_monitor.py:133 · :303 · reil_c4a_launch.py:1143)
    most = max((x["value"] for ln in ls if ln["supervise_called"] for x in ln["samples"]["rss"] if x["value"] is not None), default=0)
    need("launcher_copy", "메모리의 형", type(meta["child_maxrss_kib"]) is int)
    need("launcher_copy", "메모리", stuck or most <= 5 * 1024 * meta["child_maxrss_kib"] + LEFT_OVER_B)
    need("launcher_copy", "사후 대조", post["ok"] is (post["problems"] == []) and eq(meta["first_error"], (meta["errors"] or [None])[0]))
    need("launcher_copy", "용량 확인", same(c4, "limit", LIMITS["disk_new"]) and type(c4["bytes"]) is int and c4["ok"] is (c4["bytes"] <= c4["limit"] and c4["errors"] == []))
    need("launcher_copy", "인계 허용", meta["stage"]["complete"] is all(v is True for v in terms.values()) and meta["handoff_allowed"] is meta["stage"]["complete"])
    # launcher 는 자식을 띄우기 앞에서부터 잰다 — 실행기가 정말 끝난 때는 t_a0 + wait_s 보다 늦을 수 없다. 그것이 정리 마감 안이면 돌아온 때도 마감 안이다 (reil_c4a_launch.py:754–771)
    need("launcher_copy", "정리 마감", not (meta["handoff_allowed"] and a["handoff"]["units"]) or dl["t_a0"] + wait <= dl["D_clean"])


def relations(rec, need, per_wave):
    """13 — 감시 루프와 비용 규칙의 코드 때문에 성립하는 관계 (loop_v6.py 의 `RELATIONS` — 기록을 짓는 쪽도 이 목록으로 스스로를 본다). 스물둘은 어떤 실행에서도 성립하고
    (어긋나면 거부), 여덟은 그렇지 않다 (`HELD` — 어긋나면 보류). 부르지 않은 wave 에는 볼 것이 없다."""
    pa, m, dl, run = rec["STORE_A"]["phase_a"], rec["mat"], rec["END_RECORD"]["deadlines"], rec["RUN_A"]["record"]

    def look(ln, one, rows):
        view = LOOP.View(ln, one, rows)
        for name, _, _, holds in LOOP.RELATIONS:
            need("loop_relation", name, holds(view))
        return LOOP.grown(view)
    # 산출의 크기 — 돌아온 행마다 그 점을 경고를 모으는 기록기 밖에서 다시 평가하며 같은 경고를 stderr 파일에 한 덩어리 적는다. 덩어리의 크기는 적혀 있지 않지만 실행 안에서는 하나다.
    # 실행기와 launcher 가 잰 크기는 모두 앞에서 잰 것에, 그사이에 쓴 파일 (감시 줄 · run/ 의 파일 · launcher 의 두 글) 과 이 덩어리와 몇 마디를 더한 것이다.
    # at = 앞에서 마지막으로 잰 것 · back = 그 뒤로 적혔을 수 있는 덩어리의 (가장 적은 수, 가장 많은 수) · left = 끝내지 못한 작업자 — 하던 것을 하나씩 더 적을 수 있다 · wrote = 그때까지 쓴 파일
    told, least, most, spare, at, back, left, wrote, words = [], CELLS, CELLS, LOOP.OTHER_WORDS, None, (0, 0), 0, 0, LOOP.OTHER_WORDS
    then, long_lines = [ln["t0"] for ln in rec["SUPERVISOR_A"][1:]] + [dl["t_rec0"]], [n for n, _ in zip(m["line_bytes"], rec["SUPERVISOR_A"], strict=True)]      # 감시 줄의 길이는 판정기가 파일에서 잰다
    for us, ln, w, o, long, later in zip(per_wave, rec["SUPERVISOR_A"], rec["RULE_A"]["waves"], rec["OPERATION"]["waves"], long_lines, then):
        if ln["supervise_called"] is True:
            rows = [r for u in us for r in pa[u]]
            inside, whole = need.once("loop_relation", print_of([ln, w["stop_rule"]], *(need.prints[id(r)] for r in rows)), lambda: look(ln, w["stop_rule"], rows))
            mine, p6, words = [(n - wrote, a, b, ln["t0"] + x, ln["t0"] + y) for n, a, b, x, y in inside], o["resources"]["p6"], LOOP.other_words(ln)
            chain = [at] * (at is not None) + mine
            told += [LOOP.between(a, b, words) for a, b in zip(chain, chain[1:])] + [LOOP.between(mine[0], b, words) for b in mine[2:]]
            at, back, left = chain[-1] if chain else None, whole, ln["owned_alive_after"]
            if p6 is not None:                                        # 감시가 돌아온 뒤에 다시 잰 것 — 이 뒤로는 끝내지 못한 작업자만 적는다
                new = (p6["new"] - wrote, *whole, ln["t_return"], later)
                told += [LOOP.between(a, new, words) for a in {*mine[:1], *chain[-1:]}]
                at, back, words = (new[0], 0, 0, *new[3:]), (0, left), LOOP.OTHER_WORDS
            least, most, spare = least + whole[0], most + whole[1], max(spare, LOOP.other_words(ln))
        wrote += long
    err, size, last, over = rec["END_RECORD"]["stderr_bytes_at_end"], run["output_bytes_after"], m["sizes"]["END_RECORD.json"], rec["END_RECORD"]["records_before_end"]["record_state"] != "COMPLETE"
    need("output_size", "stderr 의 형", err["regular_file"] is True and type(err["bytes"]) is int)
    wrote, snap = wrote + sum(m["sizes"][n] for n in RECORDED), run["final_snapshot"]
    # 끝에서 잰 셋 — 끝 기록을 쓰기 전 (상한을 넘었을 때만 그 글에 적힌다) · 쓴 뒤 · launcher 가 자식이 끝난 뒤에
    ends = [(int(re.search("산출 ([0-9]+) B", run["problems"][0])[1]) - wrote, dl["t_rec0"], snap)] if over else []
    ends.append((size - wrote - last, dl["t_rec0"], snap))
    ends.append((rec["META"]["check4"]["bytes"] - wrote - last - m["after_bytes"], snap, max(snap, dl["t_a0"] + rec["META"]["child"]["wait_s"]) + LEFT_OVER_S))      # 끝내지 못한 작업자가 있으면 자식은 한참 뒤에 끝난다
    told += [LOOP.between(at, (ends[0][0], *back, *ends[0][1:]), words)] if at is not None else []
    told += [LOOP.between((n, 0, 0, *when), (more, 0, left, *next_)) for (n, *when), (more, *next_) in zip(ends, ends[1:])]
    told.append((m["stderr_bytes"] - err["bytes"], 0, left, LOOP.OTHER_WORDS))      # 판정기가 잰 그 파일의 크기 — 실행기는 끝 기록을 쓰기 전에 쟀다 (reil_c4a_run.py:306 · :1905)
    need("output_size", "stderr 보다 작지 않음", ends[-2][0] >= err["bytes"])
    need("output_size", "줄지 않음", all(v[0] >= 0 for v in told))
    need("output_size", "끝 기록을 쓰기 전", over or left or size - last - LOOP.OTHER_WORDS - LOOP.watched(snap - dl["t_rec0"]) <= LIMITS["disk_new"])
    warned = any(r["state"] == "COMPLETED" and r["termination"] != "solver_error" and r["warnings_n_total"] > 0 for rs in pa.values() for r in rs)
    need("output_size", "돌아온 행의 수", LOOP.block_range([*told, (err["bytes"], least, most, spare)], int(warned)) is not None)


def same_values(rec, need):
    """14 — 한 사실을 여러 파일에 적은 것 가운데 앞의 번호들이 견주지 않은 것: 파일의 해시 · 크기 · 자리, 명령줄 인자, 승인 절, 파일 이름의 목록 (reil_c4a_launch.py:243 · :784 · :918 · :984 · :1037)."""
    h, ident, pc, meta, a = (rec[k] for k in ("HEADER", "IDENTITY", "PRECHECK", "META", "RUN_A"))
    bind, post, argv, probe, seen = h["approval"]["binding"], meta["postcheck"], h["argv"], pc["probe"], h["identity"]["record"]
    arg, cwd, known, start = dict(zip(argv[2::2], argv[3::2])), h["cwd"], {}, ident["start"]
    # 이름이 같은 파일은 어느 표에서나 해시 · 크기 · 자리가 같다. 사후 대조가 잡아낸 파일만 그때 읽은 값이 다르다 (기대값과 자리는 같다)
    before = {"modules": pc["modules"], "data": pc["data"], "extra_executed": pc["extra_executed"], "frame": pc["frame"]["rows"]}
    for where, table in (("IDENTITY.start", start), ("HEADER.sources", h["sources"]["files"]), ("PRECHECK.sources", pc["sources"]["entries"]),
                         *(("PRECHECK." + k, v) for k, v in before.items()), *(("META.postcheck." + k, post[k]) for k in before)):
        for n, row in table.items():
            ok = row.get("ok", True)
            need("file_copy", where, named(row, where) and all(eq(known.setdefault((n, k), v), v) for d in (row.get("expected", {}), row if ok is True else {"path": row["path"]}) for k, v in d.items()
                                         if k in ("sha256", "bytes", "path")) and ok is all(same(row, k, v) for k, v in row.get("expected", {}).items()))
    need("file_copy", "소스 목록 밖 파일의 기대값", eq({n: row["expected"] for n, row in sorted(pc["extra_executed"].items())}, EXTRA))
    need("file_copy", "이름", all(set(t) == {n for n in start if n.startswith("scripts/")} for t in (h["sources"]["files"], pc["sources"]["entries"], pc["modules"]))
         and all(set(post[k]) == set(v) or k == "frame" and post["ok"] is not True and post[k] == {} for k, v in before.items()))
    need("file_copy", "찾은 도구", all(v["finder"] in probe["meta_path"] for v in probe["specs"].values()))      # 탐침은 그 목록을 차례로 돌며 찾고, 찾은 것의 이름을 적는다 (reil_c4a_launch.py:94–113)
    link = identity_link(ident, pc["modules"])
    need("file_copy", "launcher 가 다시 견준 IDENTITY", post["identity_link"] == link and [p for p in post["problems"] if p.startswith("IDENTITY.json ")] == link)
    need("file_copy", "두 대조의 판정", all(row["ok"] is True for t in before.values() for row in t.values())
         and (post["ok"] is not True or post["identity_link"] == [] and all(row["ok"] is True for k in before for row in post[k].values())))
    for base, at in ((cwd, {**{n: v["path"] for t in (pc["modules"], pc["frame"]["rows"]) for n, v in t.items()}, **{at: start[n]["path"] for n, at in INPUT_AT.items()}}),
                     (cwd.removesuffix("/bms-balancing"), {n: v["path"] for n, v in pc["extra_executed"].items()})):
        need("file_copy", "자리", all(v == f"{base}/{n}" for n, v in at.items()))
    need("file_copy", "META.launcher", eq(meta["launcher"], {k: before["frame"]["scripts/reil_c4a_launch.py"][k] for k in ("path", "sha256")}))
    need("file_copy", "SOURCES_A_FRAME", eq([pc["frame"]["path"], pc["frame"]["sha256_arg"]], [bind["sources_a_frame"][k] for k in ("path", "sha256")]))
    sealed = rec["mat"]["seal"]
    need("file_copy", "봉인의 환경 표", seen["profile_sha256_now"] == sealed.get("PROFILE.json") and seen["lock_sha256_now"] == sealed.get("REIL_C6.lock.txt"))
    need("file_copy", "봉인의 lock", seen["lock_sha256_now"] == pc["seal_lock"]["lock_sha256"] == pc["seal_lock"]["manifest_lock_entry"]
         and f"sha256 {pc['extra_executed']['degradation-degeneracy/tools/env_profile.py']['sha256']}" in pc["seal_lock"]["lock_first_line"])
    specs, load = {**probe["specs"]}, "_frozen_importlib_external."
    top = specs.pop("scripts")
    need("file_copy", "모듈을 찾은 자리", eq(specs, {f"scripts.{n}": {"finder": load + "PathFinder", "found": True, "origin": pc["modules"][f"scripts/{n}.py"]["path"], "loader": load + "SourceFileLoader",
                                                              "locations": None} for n in LEAVES})
         and set(top) == {"finder", "found", "origin", "loader", "locations"} and top["finder"] == load + "PathFinder" and top["found"] is True and top["locations"][0] == cwd + "/scripts"
         and top["origin"] in (None, "namespace") and top["loader"] in (None, load + "NamespaceLoader", load + "_NamespaceLoader"))
    # 명령줄 인자 = 그 값을 적은 곳마다
    paths, req, ap = bind["paths"], h["execution_request"], h["approval"]
    for flag, copies_of in {
            "--venv": (seen["venv"], seen["prefix"], probe["prefix"]), "--seal": (h["identity"]["seal_path"], start["C6_MANIFEST.json"]["path"].removesuffix("/MANIFEST.json")),
            "--arrays": (h["arrays"]["arrays_dir"], start["ARRAYS_MANIFEST.json"]["path"].removesuffix("/MANIFEST.json")),
            "--xlsx": (h["xlsx"], start["LFP_Data.xlsx"]["path"], paths["data"] + "/LFP_Data.xlsx"), "--util": (h["util_file"], start["util_LFP.py"]["path"], paths["data"] + "/util_LFP.py"),
            "--sources": (h["sources"]["path"], pc["sources"]["path"], bind["sources_a"]["path"]), "--sources-sha256": (h["sources"]["sha256"], pc["sources"]["sha256_arg"], bind["sources_a"]["sha256"]),
            "--execution-request": (req["path"], meta["request"]),
            "--execution-request-sha256": (req["sha256"], ap["approval"]["execution_request"]["sha256"], ap["request_sha256"]),
            "--approval-section": (h["approval_section"], ident["approval_section"], meta["approval_section"]), "--work": (h["work"], paths["work"]),
            "--evidence": (h["evidence"], paths["evidence"], ", ".join(meta["check4"]["roots"])), "--out": (h["out"], h["evidence"] + "/run", a["store_publish"]["path"].removesuffix("/STORE_A.json"))}.items():
        need("argv_copy", flag, all(v == arg[flag] for v in copies_of))
    # 승인 절에는 bms-balancing 에서 센 자리가 적힌다 — 뿌리에서 센 글이나 '..' 을 지나는 글은 받지 않는다 (reil_c4a_launch.py:581 · reil_c4a_run.py:700). 실행기는 두 글이 아니라 두 글이 가리키는 파일을
    # 견준다 — 같은 자리를 달리 적은 글은 여기서도 같다 (reil_c4a_launch.py:585)
    rel = ap["approval"]["execution_request"]["path"]
    need("argv_copy", "승인한 요청서의 자리", type(rel) is str and rel[:1] not in ("", "/") and ".." not in rel.split("/") and os.path.normpath(cwd + "/" + rel) == os.path.normpath(arg["--execution-request"]))
    prefix = f"{arg['--work']}/pycache/{meta['name']}"
    need("argv_copy", "해석기", eq(meta["argv"][:5], [arg["--venv"] + "/bin/python", "-I", "-B", "-X", "pycache_prefix=" + prefix]) and probe["executable"] == meta["argv"][0]
         and probe["pycache_prefix"] == meta["pycache_prefix"] == prefix and probe["version"] == seen["version"])
    need("argv_copy", "해석기의 표지", all(same(probe, k, v) for k, v in {"isolated": 1, "ignore_environment": 1, "no_user_site": 1, "safe_path": True, "dont_write_bytecode": 1}.items()))
    need("argv_copy", "환경 변수", eq(h["blas_env"], THREADS) and eq(meta["env_set"], {
        **THREADS, "MPLBACKEND": "Agg", "MPLCONFIGDIR": arg["--work"] + "/mpl", "TMPDIR": arg["--work"] + "/tmp", "GIT_TERMINAL_PROMPT": "0"}))
    need("argv_copy", "단계의 이름", [meta["step"], pc["step"], meta["name"]] == ["phase_a", "phase_a", "07_phase_a"])
    git, told, passed = {"head": ["rev-parse", "HEAD"], "porcelain": ["status", "--porcelain=v1", "--untracked-files=all"]}, meta["records"], post["ok"] is True
    need("argv_copy", "저장소의 기록", set(told) == {f"{k}_{when}" for k in git for when in ("start", "end")}
         and all(eq(v["argv"], ["git", "-C", cwd.removesuffix("/bms-balancing"), *git[k.split("_")[0]]]) and (same(v, "rc", 0) or k.endswith("end") and not passed) for k, v in told.items())
         and re.fullmatch("[0-9a-f]{40}", told["head_start"]["out"]) is not None and (not passed or told["head_end"]["out"] == told["head_start"]["out"]))
    need("argv_copy", "원장과 구현 기준", h["ledger"] == f"{cwd}/{LEDGER}" and eq({k: v for k, v in h["implementation_basis"].items() if k != "note"}, BASIS))
    need("argv_copy", "실행 파일과 폴더", argv[0] == cwd + "/scripts/reil_c4a_run.py" == pc["modules"]["scripts/reil_c4a_run.py"]["path"] and meta["cwd"] == cwd)
    # 파일 이름의 목록
    need("list_copy", "HEADER.record_files", eq(h["record_files"], list(RECORD_ORDER)))
    need("list_copy", "META.postcheck.run_files", a["record"]["file_set_ok"] is not True or eq(post["run_files"], a["record"]["names"]))


def identity_link(ident, modules):
    """launcher 가 IDENTITY 의 시작 · 끝 표를 사전 대조한 모듈과 다시 견준 글 — 두 기록에서 그대로 다시 만들 수 있다. 짓는 쪽과 판정기가 같이 쓴다 (reil_c4a_launch.py:417–449)."""
    out = []
    for side in ("start", "end"):
        for n in SOURCES:
            want, got = modules[n], ident[side].get(n)
            if got is None:
                out.append(f"IDENTITY.json {side} · {n}: 행이 없다")
            elif got["path"] != want["path"]:
                out.append(f"IDENTITY.json {side} · {n}: 적재 경로 {got['path']} ≠ 대조 경로 {want['path']}")
            elif not eq({k: got.get(k) for k in ("sha256", "bytes")}, want["expected"]):
                out.append(f"IDENTITY.json {side} · {n}: sha256 · bytes 가 목록과 다르다")
    return out


def named(row, where):
    """파일 하나의 줄에 있는 칸 — 소스 목록의 줄은 둘, 실제 바이트와 견준 줄은 다섯 (읽지 못했으면 까닭만 남아 넷) (reil_c4a_launch.py:237 · :243)."""
    if where.endswith(".sources"):
        return set(row) == {"sha256", "bytes"}
    return where == "IDENTITY.start" or set(row["expected"]) == {"sha256", "bytes"} and set(row) in ({"path", "expected", "ok", "sha256", "bytes"}, {"path", "expected", "ok", "why"})


def gate_of(first, last):
    """끝점 관문 (reil_c4_h.py:507) — 두 끝 전압이 상 · 하한 전압에서 0.01 V 안인가."""
    a, b, nu = Fraction(first), Fraction(last), Fraction(1, 100)
    c, d = (Fraction(2), Fraction(18, 5)) if abs(a - 2) <= abs(a - Fraction(18, 5)) else (Fraction(18, 5), Fraction(2))
    return {"accepted": abs(a - c) <= nu and abs(b - d) <= nu, "c_a": float(c), "c_b": float(d), "V_first": first, "V_last": last,
            "dev_first": float(abs(a - c)), "dev_last": float(abs(b - d)), "nu": 0.01}


def warnings_of(rows):
    """행의 경고 키를 다시 센다 (:1445) — 처음 본 키 50 개까지."""
    kept, over = {}, set()
    for r in rows:
        for k in dict.fromkeys(r.get("warnings") or ()):
            if k in kept or len(kept) < 50:
                kept[k] = kept.get(k, 0) + 1
            else:
                over.add(k)
    return {"keys": kept, "keys_overflow": len(over), "distinct_truncated_keys": {"label": "잘린 키 (≤ 240 B) 기준 고유 수", "value": len(kept) + len(over)},
            "rows_inexact": sum(r.get("warnings_distinct_exact") is False for r in rows), "n_truncated_sum": sum(r.get("warnings_n_truncated") or 0 for r in rows),
            "n_total_sum": sum(r.get("warnings_n_total") or 0 for r in rows)}


def input_places(rec, name):
    """입력 하나 (봉인 · 배열의 MANIFEST) 의 sha256 이 적힌 곳 — HEADER · IDENTITY · launcher 의 두 기록. 배열의 것을 끝에서 다시 읽은 값은 그 파일이 그대로일 때만 같은 값이다 — 달라졌거나
    읽지 못한 실행은 무효이고 (인계 0), 그 기록이 앞뒤가 맞는지는 `identity_copy` 가 본다. 봉인은 끝에서 달라졌으면 옵션을 말할 수 없으므로 그 기록도 받지 않는다."""
    h, ident, pc, seal = rec["HEADER"], rec["IDENTITY"], rec["PRECHECK"], name == "C6_MANIFEST.json"
    out = {"HEADER.approval": h["approval"]["binding"]["inputs"][name]["sha256"], "HEADER.consumed_binding": h["consumed_binding"]["inputs"][name]["sha256"],
           "HEADER.arrays": h["arrays"]["c6_manifest_sha256" if seal else "manifest_sha256"], "PRECHECK.approval": pc["approval"]["binding"]["inputs"][name]["sha256"],
           "PRECHECK.consumed": pc["consumed"]["inputs"][name]["sha256"], "PRECHECK.inputs": pc["inputs"][name]["sha256"]}
    same_at_the_end = name in ident["end"] and (seal or name not in ident["changed"])
    for where, d in (("HEADER.inputs_start", h["inputs_start"]), ("IDENTITY.start", ident["start"]), *[("IDENTITY.end", ident["end"])] * same_at_the_end):
        out[where], out[where + " 의 기대값"] = d[name]["sha256"], d[name]["expected"]["sha256"]
    if seal:
        out.update({"PRECHECK.seal_lock": pc["seal_lock"]["manifest_sha256"], "HEADER.identity.record": h["identity"]["record"]["seal_manifest_sha256"]})
        out.update({f"{f}.argv": argv[argv.index("--seal-manifest-sha256") + 1] for f, argv in (("HEADER", h["argv"]), ("META", rec["META"]["argv"]))})
    return out


def options_binding(rec, pin, need):
    m, s, h, end, rule = rec["mat"], rec["STORE_A"], rec["HEADER"], rec["END_RECORD"], rec["RULE_A"]
    # 1. 바이트
    need.at(1)
    need("seal_manifest", "", m["seal_sha"] == pin["seal"])
    need("options_file", "적어 둔 값", m["opt_sha"] == pin["options"])
    need("options_file", "MANIFEST 의 항목", m["opt_sha"] == m["seal"].get("COBYQA_OPTIONS.json"))
    for n in ("HEADER.json", "STORE_A.json", "RULE_A.json", "IDENTITY.json"):
        need("record_files", n, m["rec_sha"][n] == end["records_before_end"]["files"].get(n))
    # 2. 봉인의 표
    need.at(2)
    t = m["opt"]
    need("planned", "", eq({k: v.get("planned") for k, v in t["options"].items()}, OPT))
    need("documented", "", all(v.get("documented") is True for v in t["options"].values()))
    need("all_documented", "", t.get("all_documented") is True)
    need("accepted", "", t.get("accepted") is True)
    need("implementation", "", sorted(t["implementation_files_sha256"]) == sorted(IMPL))
    # 3. 세 파일의 옵션 · 비용 규칙의 maxfev
    need.at(3)
    meta = {"generation": GEN, "sealed_sha256": pin["options"], "seal_manifest_sha256": pin["seal"], "passed": OPT}
    need("meta", "HEADER", isinstance(h.get("options"), dict) and eq({k: v for k, v in h["options"].items() if k != "maxfev"}, meta))
    need("meta", "STORE_A", same(s, "options", meta))
    need("meta", "END_RECORD", same(end, "options", meta))
    need("options_error", "", same(end, "options_error", None))
    need("maxfev", "HEADER.options", same(h["options"], "maxfev", MAXFEV))
    need("maxfev", "HEADER", same(h, "maxfev", MAXFEV))
    called = [w for w in rule["waves"] if w.get("supervise_called") is True]
    need("maxfev", "규칙 기록의 수", len(rule["rules"]) == len(called) == end["runner"]["supervise_calls"] and len(rule["waves"]) == end["waves"] == len(rec["SUPERVISOR_A"]))
    need("maxfev", "RULE_A.rules", all(same(r["params"], "maxfev", MAXFEV) for r in rule["rules"]))
    need("maxfev", "RULE_A.waves", all(same((w.get("stop_rule") or {}).get("params"), "maxfev", MAXFEV) for w in called))
    need("maxfev", "부르지 않은 wave", all(same(w, "stop_rule", None) for w in rule["waves"] if w.get("supervise_called") is not True))
    need("rule_wave", "차례", eq([w.get("wave") for w in rule["waves"]], list(range(1, len(rule["waves"]) + 1))) and all(w.get("supervise_called") is True for w in rule["waves"][:-1]))
    need("rule_wave", "한 wave 에 규칙 하나", eq(rule["rules"], [w["stop_rule"] for w in called]) and all(same(w["stop_rule"]["params"], "wave_id", w["wave"]) for w in called))
    # 4. 앞단 식별 · 봉인 sha256 의 사본
    need.at(4)
    i = h["identity"]
    need("identity", "세대", same(i, "options_generation", GEN))
    need("identity", "읽은 MANIFEST", same(i, "manifest_sha256_actual", pin["seal"]))
    need("identity", "맞아야 할 MANIFEST", same(i, "manifest_sha256_expected", pin["seal"]))
    need("identity", "문제 없음", same(i, "ok", True) and same(i, "problems", []))
    need("identity", "전체 대조", same(i, "full_c6_check", "NOT_RUN"))      # 옛 봉인의 `check` 인정을 새 옵션으로 옮기지 않는다 (요청서 §4-6)
    for where, v in input_places(rec, "C6_MANIFEST.json").items():
        need("seal_copy", where, v == pin["seal"])
    argv = h["argv"]
    need("argv_form", "인자 열넷이 정해진 차례대로 한 번씩", argv[1] == "run-a" and tuple(argv[2::2]) == FLAGS and len(argv) == 2 + 2 * len(FLAGS))
    need("argv_form", "launcher 가 띄운 명령 = 자식이 적은 명령", eq(rec["META"]["argv"][5:], argv))
    # 5. 스키마
    need.at(5)
    need("schema", "STORE_A", same(s, "schema", "reil-c4a-store-a-v2"))
    need("schema", "END_RECORD", same(end, "schema", "reil-c4a-end-record-v2"))
    # 6. 행
    need.at(6)
    for r in (r for rs in s["phase_a"].values() for r in rs):
        if r.get("state") == "COMPLETED":
            need("row_options", "", same(r, "options_received", OPT))
            need("unknown_option", "완료 행", not any(UNKNOWN_OPTION in k for k in r["warnings"]))
        if "structural_partial" in r:
            q = r["structural_partial"]
            need("partial_options", "", same(q, "options_received", OPT))
            need("unknown_option", "부분 기록", q["stop_error"]["type"] != "OptimizeWarning" and not any(UNKNOWN_OPTION in k for k in q.get("warnings", ())))
    words = [end["runner"]["persistent_stop"], *(e[k] for ln in rec["SUPERVISOR_A"] for e in ln.get("structural", ()) for k in ("type", "message"))]
    need("unknown_option", "멈춘 까닭과 사건", not any(k in str(v) for v in words for k in ("OptimizeWarning", UNKNOWN_OPTION)))
    need("printed_option", "", PRINTED not in m["printed"])           # `disp` 가 켜졌으면 실행마다 반경 둘을 찍는다 — run-a 의 출력 가운데 마지막 줄 앞의 글
    return {}


RUN_FILES = ("STORE_A", "ROWS_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "COUNTS", "ROW_INTEGRITY_A", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD")
PARTS = RUN_FILES + ("RUN_A", "META", "PRECHECK")                       # run/ 의 열둘 · run-a 출력의 마지막 줄 · launcher 의 끝 기록 · launcher 의 사전 대조
READS = {"start_match": (start_match, ("mat",) + PARTS),
         "options_binding": (options_binding, ("mat", "STORE_A", "SUPERVISOR_A", "HEADER", "IDENTITY", "END_RECORD", "RULE_A", "META", "PRECHECK"))}


def judge(rec, pin=PIN_SMALL, skip=frozenset(), used=None, items=tuple(READS)):
    """→ {항목: (참 / 거짓, 번호, 이름, 자리, 세는 수, 답, 보류한 확인)}. 답은 받음 · 보류 · 거부이고 받음만 참이다. 번호 · 이름 · 자리는 거부면 처음 어긋난 것, 보류면 보류한 것 가운데 처음 것이다.
    항목마다 읽는 파일만 넘긴다. 파일이 없거나 JSON 객체 (감시 줄은 줄마다 객체) 로 읽히지 않으면 번호 1 의 `unreadable` 로 거부한다 — 실행기와 launcher 는 늘 객체로 쓴다. 실행기는 쓴
    것을 다시 읽어 같지 않으면 스스로 무효로 적고 (reil_c4_monitor.py:385–394 · reil_c4a_run.py:1538), launcher 는 쓰지 못하면 인계를 허용하지 않는다 (reil_c4a_launch.py:1146–1149). 확인을 하다 난 예외는 그 번호의 `unreadable` 이고 보류다 — 유효한 실행의 기록에서는 날 수 없다고 줄로 보이지 못했다. 그 뒤의 확인은
    하지 못했으므로 까닭에 그렇게 적는다."""
    out, used = {}, set() if used is None else used
    for item in items:
        need, (f, files), OKS[0] = Need(item, skip, used), READS[item], {}
        try:
            for k in files:
                v = rec.get(k)
                if not (type(v) is list and all(type(ln) is dict for ln in v) if k == "SUPERVISOR_A" else type(v) is dict):
                    raise Bad("unreadable", k)
            seen, held = f({k: rec[k] for k in files}, pin, need), tuple(dict.fromkeys(need.held))
            out[item] = (False, *held[0], seen, "보류", held) if held else (True, None, None, None, seen, "받음", ())
        except Bad as e:
            out[item] = (False, need.n, *e.args, None, "거부", tuple(dict.fromkeys(need.held)))
        except Exception as e:  # noqa: BLE001 — 어떤 꼴의 기록에서도 판정기는 예외로 끝나지 않는다
            held = (*dict.fromkeys(need.held), (need.n, "unreadable", type(e).__name__))
            out[item] = (False, *held[0], None, "보류", held)
        finally:
            OKS[0] = None
    return out


# ================================================================ 4. 합성 기록 — 꼴은 2026-12-08 기록 · 값은 가짜. 열다섯 기록의 앞뒤가 맞는다
def load(name):
    return json.loads((RUN / name).read_bytes())


OUTSIDE = {"RUN_A": json.loads((RUN.parent / "07_phase_a.stdout.log").read_text(encoding="utf-8").splitlines()[-1]), "META": load("../07_phase_a.meta.json"),
           "PRECHECK": load("../07_phase_a.precheck.json")}
REAL = {**{n: load(n + ".json") for n in RUN_FILES if n not in ("ROWS_A", "SUPERVISOR_A")}, **OUTSIDE}
REAL_LINES = [json.loads(x) for x in (RUN / "SUPERVISOR_A.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


def materials():
    """판정기가 읽는 재료 — 후보 봉인은 v1 때 사전 등록한 바이트 둘과 옛 봉인의 상자 파일 (나머지 아홉은 옛 봉인과 같은 바이트로 등록했다)."""
    seal, opt, box, arr = ((d / n).read_bytes() for d, n in ((V1, "expected_v2_MANIFEST.json"), (V1, "expected_v2_COBYQA_OPTIONS.json"),
                                                             (NS, "SOBOL_PHASE_A.json"), (ARR, "MANIFEST.json")))
    names = sorted({npy_name(r, k) for r in BOX_OF for k in (0, 1)})
    raw = {n: (ARR / n).read_bytes() for n in names}
    return {"seal_sha": sha(seal), "seal": json.loads(seal), "opt_sha": sha(opt), "opt": json.loads(opt), "box_sha": sha(box), "box": json.loads(box),
            "arr_sha": sha(arr), "arr": json.loads(arr), "npy_sha": {n: sha(b) for n, b in raw.items()}, "npy": {n: npy(b) for n, b in raw.items()}}


MAT = materials()
OTHER = tuple(f"{o}|{'A2' if r == 'A1' else r}|{ {'0': 3, '1': 9, '2': 10}[row]}" for o, r, row in (u.split("|") for u in SMALL))      # 줄인 표의 unit 을 A2 와 행 3 · 9 · 10 으로 바꾼 표 — 작업의 번호는 그대로다
JOINED = tuple(u for rho in (False, True) for table in ((OTHER, SMALL), (SMALL, OTHER))[rho] for u in table if u.startswith("rho|") is rho)      # 두 표를 이은 것 — wave 가 일곱이고, `OTHER` 의 ρ unit 셋이 5 – 7 째 wave 다
PIN_JOINED = dict(PIN, units=JOINED)
TABLE = [SMALL]                                                        # 지금 짓는 기록의 unit 표 — 정상 기록과 거부 · 보류 경우는 `JOINED` 로도 지어, 줄인 표 밖의 unit 과 뒤쪽 wave 에서도 같은 답이 나오는지 본다
IN_THE_TABLE = re.compile("(" + "|".join(map(re.escape, SMALL)) + ")(?![0-9])")


def AT(text):
    """글 안의 줄인 표의 unit 을, 지금 짓는 표에서 같은 자리에 있는 unit 으로."""
    return text if TABLE[0] is SMALL or type(text) is not str else IN_THE_TABLE.sub(lambda m: OTHER[SMALL.index(m[0])], text)


def WAVE(k):
    """줄인 표의 k 째 wave (0 부터) 가 지금 짓는 표에서는 몇 째인가 — 첫 wave 와 끝에서 센 것 (음수) 은 그대로다."""
    return k + 3 if TABLE[0] is JOINED and k > 0 else k


def ID(tid):
    """줄인 표의 작업 번호가 지금 짓는 표에서는 몇인가 — 첫 wave 의 앞 일곱 unit 은 그대로고, ρ 의 작업은 그 앞에 unit 열이 더 있다."""
    return tid + 128 * 10 if TABLE[0] is JOINED and tid >= 128 * 7 else tid


def LINE(rec, k):
    """줄인 표의 k 째 wave 에 해당하는 감시 줄."""
    return rec["SUPERVISOR_A"][WAVE(k)]


def IN_WORDS(text):
    """글에 적힌 unit 과 wave 의 번호 (1 부터) 도."""
    return re.sub(r"\bwave (\d+)", lambda m: f"wave {WAVE(int(m[1]) - 1) + 1}", AT(text))


def on_table(table, make, *given):
    """그 unit 표로 짓는다."""
    was, TABLE[0] = TABLE[0], table
    try:
        return make(*given)
    finally:
        TABLE[0] = was


def beside(r, unit):
    """그 행이 이 unit 과 같은 영역 · 같은 자료 행의 것인가."""
    return r["unit"].split("|")[1:] == AT(unit).split("|")[1:]


META = {"generation": GEN, "sealed_sha256": PIN["options"], "seal_manifest_sha256": PIN["seal"], "passed": OPT}
PRE, GATE = "NOT_RUN:RHO_PRECONDITION", "NOT_RUN:ENDPOINT_GATE"
HASHES = {n: "sha256 — " + n for n in RECORDED + ("END_RECORD.json",)}   # 파일의 해시는 모두 맞춰 두었다고 본다 (맞지 않는 경우는 1 의 거부 경우로 따로 본다)


SIZES = {n: (RUN / n).stat().st_size for n in RECORD_ORDER}            # 파일의 크기 — 지은 기록에도 2026-12-08 의 것을 그대로 쓴다. 해시처럼 모두 맞춰 두었다고 본다
LINE_BYTES = [len(x) for x in (RUN / "SUPERVISOR_A.jsonl").read_bytes().splitlines(keepends=True)]
AFTER_BYTES = len((RUN.parent / "07_phase_a.stdout.log").read_bytes().splitlines(keepends=True)[-1]) + (RUN.parent / "07_phase_a.porcelain_end.txt").stat().st_size
SAID_BEFORE = "".join((RUN.parent / "07_phase_a.stdout.log").read_text(encoding="utf-8").splitlines(keepends=True)[:-1])      # 요약 줄 앞에 찍힌 글 (2026-12-08 에는 두 줄)
# ↑ 실행기가 산출을 마지막으로 잰 뒤 launcher 가 다시 재기까지 같은 폴더에 늘어나는 것 — 실행기 출력의 마지막 줄과 launcher 의 git 상태 (reil_c4a_launch.py:1113 · :1126)


def clone(o):
    return pickle.loads(pickle.dumps(o, -1))


def _shape(pick):
    return next(r for rs in REAL["STORE_A"]["phase_a"].values() for r in rs if pick(r))


SHAPE = {"one": _shape(lambda r: r["objective"] == "J_V" and r["witness"] == "valid"), "rho": _shape(lambda r: r["objective"] == "rho"),
         "error": _shape(lambda r: r["termination"] == "solver_error")}
FIXED = {k: v for k, v in REAL["RULE_A"]["rules"][1]["params"].items() if k in ("rules", "tick_fields")}      # 규칙 기록에 늘 같은 글로 적히는 두 칸
P6 = REAL["OPERATION"]["waves"][1]["resources"]["p6"]


def box_of(region):
    return MAT["box"]["boxes"][BOX_OF[region]]


def done(x, pa):
    """완료 행 하나 (시각은 빼고) — 가짜 값은 run_id 만으로 정한다 (unit 을 맞바꿔도 분모가 같다) · J_V 의 최소 1.0 · J_D 의 최소 2.0 · ρ 는 두 비 가운데 큰 쪽이 행마다 다르다. 점은 시작점과 목적함수가
    다르면 다르다."""
    r = clone(SHAPE["rho" if x["objective"] == "rho" else "one"])
    r.update({k: clone(x[k]) for k in ("task_id",) + ROW_ID}, options_received=dict(OPT), **clone(predict(x["x0"], *box_of(x["region"]))))
    r.update(x_first=list(r["x_base"]), x_first_note=None)
    i = x["run_id"]
    at_point(r, [r["x"][0] + 1e-6 * (i + 128 * ("J_V", "J_D", "rho", "J_Vs").index(x["objective"])), *r["x"][1:]])
    v = (2.0 if x["objective"] == "J_D" else 1.0) + i / 1000
    if x["objective"] == "rho":
        j0 = [best(pa[f"{d}|A0|{x['row']}"]) for d in ("J_V", "J_D")]
        r["components"] = {"J_V": 1.0 + i % 7 / 100, "J_D": 2.0 + i % 5 / 50}
        v = max(r["components"]["J_V"] / j0[0], r["components"]["J_D"] / j0[1]) if all(j0) else 1.0
    r.update(value=v, fun=v)
    return r


def at_point(r, x):
    """돌려준 점을 바꾸고, 점에서 정해지는 세 칸을 다시 적는다."""
    r["x"] = list(x)
    r["residuals"], r["feasibility_class"], r["active"] = clone(residuals_of(tuple(x), *map(tuple, box_of(r["region"])), r["region"] != "A2"))


STARTED = ("x_base", "start_moved", "start_moved_any", "start_fixed", "start_projected", "x_first", "x_first_note")


def heard(n):
    """평가 n 번의 경고 여섯 칸 — 실제 기록의 7,040 행은 모두 평가 한 번에 열여섯이다. 평가가 없으면 경고도 없다."""
    return dict(zip(WARN, (list(USUAL) if n else [], 16 * n, len(USUAL) if n else 0, True, 0, 0)))


def solver_error(r, n_eval):
    """최적화 오류로 끝난 완료 행. 평가 수 0 이면 첫 인자를 보지 못했고, 그런 오류는 util 이 아니라 최적화기 자신이 `fun` 을 부르기 전에 낸 것뿐이다."""
    keep = {k: r[k] for k in ("task_id",) + ROW_ID + STARTED + ("options_received", "t_start_rel", "t_start", "t_end", "wall", "cpu")}
    r.clear()
    r.update(clone(SHAPE["error"]), **keep)
    r.update(heard(n_eval), n_eval=n_eval)
    if n_eval == 0:
        r.update(x_first=None, x_first_note=NO_CALL, error=dict(r["error"], origin="optimizer", message="합성", traceback=["reil_c4_h.py:840:_run_local", "_minimize.py:772:minimize"]))


LONG = 1200                                                           # 평가 수를 다 쓴 행의 반복 수 — 처음의 아홉에 반복마다 많아야 둘이라 996 보다 적을 수 없다


def out_of_budget(r):
    """평가 수를 다 쓰고 끝난 완료 행 (상태 5)."""
    r.update(heard(MAXFEV), status=5, message=ENDED[5][1], termination="budget", n_eval=MAXFEV, nfev=MAXFEV, nit=LONG)


def at_the_same_point(r, x):
    """목적이 다른 행들이 함께 돌려받은 점 — 라벨은 점과 자료 행에서 나오므로 그 행들에서 같다."""
    at_point(r, x)
    r.update({k: SHAPE["one"][k] for k in ("n_out_PE", "n_out_NE")})


def began_inside(r):
    """옮긴 시작점이 간격 제약을 지켰는가 (제약이 없는 영역이면 늘 그렇다)."""
    return r["region"] == "A2" or not over(r["x_base"])


def never_inside(r):
    """처음 아홉 점이 모두 간격 제약을 어겼는가 — 그런 행만 어긴 점을 돌려받을 수 있다 (비유한 값이 없었으면)."""
    return r["region"] != "A2" and all(gap for *_, gap in first_nine(r["x0"], *box_of(r["region"])))


def lost_at(r):
    """처음 아홉이 모두 NaN 이었고 값이 있는 점이 목록에 들지 못했으면 돌려받는 점 — 아홉 가운데 간격 제약을 지킨 첫째 점 그대로다 (시작점이 지켰으면 시작점). 아홉이 모두 어겼으면 그 뒤의 점이고, 값이 있는 다른 행의 점과는 같을 수 없어 조금 옮긴다."""
    return next((list(p) for p, *_, gap in first_nine(r["x0"], *box_of(r["region"])) if r["region"] == "A2" or not gap), [r["x"][0] + 1e-3, *r["x"][1:]])


def lost_all(q):
    """평가가 모두 유한하지 않았으면 돌려받는 점과 값. ρ 의 것이면 같은 시작점의 J_V 나 J_D 의 행도 그래야 한다."""
    return {"x": lost_at(q), "fun": float("nan"), "n_nonfinite": q["n_eval"]}


def landed(v, a, b):
    """최적화기가 이 자리에서 돌려줄 수 있는 수 — v 가 그런 수면 그대로, 아니면 축척했다가 되돌린 것."""
    half, mid = 0.5 * (b - a), 0.5 * (b + a)
    return v if ways_to(v, a, b) else min(max(min(max((v - mid) / half, -1.0), 1.0) * half + mid, a), b)


def over_the_gap(r):
    """평가 수를 다 쓰고도 두 어긋남의 간격 제약 (d_P − d_N ≥ 1e-4 — 영역 A0 · A1) 을 지키는 점을 찾지 못한 행. 상자는 최적화기가 늘 지키고, 제약을 어긴 채로는 '수렴' 이 되지 않는다
    (cobyqa/problem.py:182–203 · main.py:1446–1450) — 그래서 돌려준 점이 증인이 되지 못하는 꼴은 이것뿐이다."""
    out_of_budget(r)
    lo, hi = box_of(r["region"])
    at_point(r, [*r["x"][:2], landed(lo[2], lo[2], hi[2]), landed(lo[2] + 0.25, lo[3], hi[3])])
    r["witness"] = "invalid:INFEASIBLE_RETURN"


# 구조 오류 하나 — 지나온 자리 (traceback) 는 단계와 평가 수에서 정해지므로 `came_by` 가 적는다
STOP_ERROR = {"kind": "structural", "origin": "ours", "stage": "optimize", "type": "KeyError", "message": "합성", "traceback": []}
SHORT_OF_MEMORY = dict(STOP_ERROR, type="MemoryError")                 # 이것만은 어느 줄에서나 날 수 있다 — 부분 기록의 칸이 앞의 것만 남을 수 있어 그 두 확인이 보류가 된다
WORKER_EVENT = {"task_id": None, "kind": "structural", "origin": "worker", "type": "MemoryError", "message": ""}      # 작업 안의 예외는 모두 그 작업의 구조 오류가 되므로 (reil_c4_h.py:886–893), 작업자의 바깥 자리 (reil_c4_monitor.py:188–190) 까지 오는 것은 어느 줄에서나 날 수 있는 메모리 부족이다


def came_by(stage, n_eval):
    """구조 오류가 지나온 자리 — 최적화 단계는 평가를 하던 때면 `fun` 을, 아직 부르지 않았으면 그 앞까지만 지난다 (reil_c4_h.py:655–676 의 꼴 · 끝의 여섯만 남는다)."""
    return {"optimize": ["problem.py:77:__call__", "reil_c4_h.py:828:fun"] if n_eval else ["reil_c4_h.py:840:_run_local"], "reeval": ["reil_c4_h.py:781:_assess"],
            "label": ["reil_c4_h.py:797:_assess"], "ours": ["reil_c4_h.py:888:run_local", "reil_c4_h.py:873:_run_local" if n_eval else "reil_c4_h.py:821:_run_local"]}[stage]


def partial(x, pa, n_eval, t_start, error):
    """구조 오류로 끝난 작업의 부분 기록 — 작업자가 행을 만들다가 그때까지 적은 칸 (reil_c4_h.py:737–750 · :807–878). 중지 오류의 단계가 어디까지 갔는지를 정한다:
    ours 에 평가 수 0 = 세기 전 (수와 경고가 없다) · optimize = 최적화 중 · reeval · label 과 평가한 뒤의 ours, 그리고 우리가 세우는 두 중지 = 돌려받은 뒤 (여덟 칸이 있다)."""
    r = done(x, pa)
    q = {k: r[k] for k in ("task_id",) + ROW_ID + STARTED + ("options_received",)}
    q.update(t_start=t_start, stop_error=clone(error))
    if n_eval or error["stage"] == "optimize":
        q.update(heard(n_eval), n_eval=n_eval, n_nonfinite=0)
    if error["type"] == "OptimizeWarning":                            # 최적화기가 평가를 시작하기 전에 한 번 내는 경고 — 실행기는 이것을 보고 멈춘다
        q.update(warnings=sorted([*q["warnings"], f"OptimizeWarning: {UNKNOWN_OPTION}: 합성"]), warnings_n_total=q["warnings_n_total"] + 1, warnings_n_distinct=q["warnings_n_distinct"] + 1)
    if n_eval and (error["stage"] != "optimize" or error["type"] in OWN_STOPS):
        q.update({k: clone(r[k]) for k in GIVEN}, nfev=n_eval)
        if error["type"] == "UnclassifiedTermination":               # 반경이 다 줄었는데, 돌려준 점이 간격 제약을 어겼거나 (처음 아홉 점이 모두 어긴 시작점에서만 그럴 수 있다) 그 값이 유한하지 않은 꼴
            q.update({"x": [*q["x"][:2], q["x"][2], q["x"][2] + 0.25]} if never_inside(q) else lost_all(q), termination="unclassified")
    if error["type"] in OWN_STOPS:
        q["stop_error"].update(zip(("message", "traceback"), own_stop(q, error["type"])))
    if n_eval == 0:
        q.update(x_first=None, x_first_note=NO_CALL)
    return q


# ---------------------------------------------------------------- 한 wave 에서 일어난 일 — 까닭의 글 · 표본 · tick · 시각은 적지 않는다. loop_v6.py 가 만든다
# 함수마다 그 wave 의 사정 (`Scene`) 을 받아 원인만 돌려준다. at = 네 작업자가 다음 작업을 하고 있는 때 (절대 시각) · busy = {작업자: 그 작업}
def late_first(key, froze, took=0.00031):
    """첫 표본이 늦어 멈췄는데 그 wave 의 행은 모두 끝난 실행 — 첫 작업자가 제 몫을 다 하고 사라진 뒤에야 나머지 셋이 뜨고 (작업자를 띄우는 일이 그만큼 걸렸다), 감시는 첫 통지 하나를 읽은 채 froze 초 멎었다.
    사라진 작업자를 본 감시는 그 자리에서 큐를 비워 (reil_c4_monitor.py:293–297) 128 행을 다 읽고, 그다음에 재는 첫 표본이 한도를 넘는다. 첫 작업자의 글 아흔여덟은 관 하나에 다 든다 (ρ 서른두 행 = 열여섯 쪽)."""
    def f(s):
        plain = {"rss": 880000000, "disk": LOOP.AS_IT_IS}[key]
        return {"born": dict.fromkeys((1, 2, 3), s.at - s.t0), "asleep": (0.0, froze), "pipe": 97, key: lambda k, now: (plain, took, None) if k == 0 else None}
    return f


def nothing_else(s):
    """네 작업이 끝나지 않는 것뿐 — 남은 시간이 짧으면 (`rest`) 측정 마감에, 아니면 900 s 에 멈춘다."""
    return {}


def after(at, value):
    """그 시각부터 표본 (또는 규칙) 이 이 값을 돌려준다."""
    return lambda k, now: value if now >= at else None


def memory(s):
    return {"rss": after(s.at - s.t0, (LIMITS["rss"] + 4096, 0.00031, None))}


def stops_among_the_rows(s):
    """다른 작업자들이 아직 작업을 이어 가고 있을 때 메모리로 멈춘다."""
    return {"rss": after(s.at - s.t0 - 2.0, (LIMITS["rss"] + 4096, 0.00031, None))}


def broken_queue(s):
    """멈추면서 강제로 끝낸 작업자가 쓰다 만 글이 큐에 남아, 감시가 큐를 끝까지 비우지 못했다 (reil_c4_monitor.py:264–272)."""
    return dict(memory(s), garbled=True)


def late_sample(s):
    return {"rss": after(s.at - s.t0, (880000000, 5.3172, None))}


def failed_sample(s):
    return {"rss": after(s.at - s.t0, (None, 0.00031, "PermissionError: 합성"))}


def failed_disk_sample(s):
    return {"disk": after(s.at - s.t0, (None, 0.00071, "OSError: 합성"))}


def deadline_during(key, before):
    """측정 마감의 before 초 앞부터 시작한 표본 하나를 재는 사이에 마감이 지난다 — 표본 바로 뒤에 다시 보아 멈춘다 (reil_c4_monitor.py:312 · :331)."""
    def f(s):
        plain = {"rss": 880000000, "disk": LOOP.AS_IT_IS}[key]
        return {key: lambda k, now: (plain, s.left - now + 0.0001, None) if now >= s.left - before else None}
    return f


def slow_disk(s):
    """디스크 표본 하나가 5 s 를 넘게 걸림 — 그 표본은 제때의 것이지만 (한도 15 s) 그동안 메모리 표본이 비었다."""
    return {"disk": after(s.at - s.t0, (LOOP.AS_IT_IS, 5.3172, None))}


def slower_disk(s):
    """디스크 표본 하나가 16 s 걸림 — 한도 15 s 를 넘어 디스크의 공백으로 멈춘다. 용량으로 멈춘 것이 아니어서 실행은 유효하다."""
    return {"disk": after(s.at - s.t0, (LOOP.AS_IT_IS, 16.0, None))}


def disk(s):
    """디스크의 여유가 하한보다 적다 — 산출이 상한을 넘어 멈추는 것은 `filled` 가 짓는다."""
    return {"disk": after(s.at - s.t0, ((LOOP.AS_IT_IS, LIMITS["disk_free"] - 4096), 0.00071, None))}


def worker_died(s):
    return {"died": {1: (s.at, -9)}}


def worker_crashed(s):
    """작업자 하나가 `worker_loop` 가 잡지 못한 예외로 죽는다 — 파이썬이 stderr 에 긴 글을 적고 종료 코드 1 로 끝나며, 그사이에 디스크 표본이 한 번 든다."""
    x = next(x for x in s.run({})[0]["samples"]["disk"] if x["t_before"] > s.at - s.t0)
    return {"died": {1: (s.t0 + x["t_after"] + 0.004, 1)}, "others": ((s.t0 + x["t_before"] - 0.002, 9216, True),)}


def worker_broke(s):
    """작업자 자신의 예외 — 그 작업에는 번호 있는 항목도 부분 기록도 남지 않는다."""
    return {"broke": {1: (s.busy[1], WORKER_EVENT)}, "until": {s.busy[1]: s.at}}


def piled_up(s):
    """행이 통지를 읽는 것보다 빨리 끝난다 — 감시는 한 바퀴에 하나씩 읽고 한 바퀴에 0.03 s 가 든다. 관 (64 KiB) 에 들지 못한 통지는 보낸 작업자 쪽에 남는다."""
    return {"rss": lambda k, now: (880000000, 0.03, None), "pipe": 24}


def piled_up_then_memory(s):
    """통지가 쌓인 채 메모리로 멈춘다 — 작업자가 보내지 못한 통지는 사라져, 기록에는 작업자마다 한참 전의 일까지만 남는다."""
    return dict(piled_up(s), rss=lambda k, now: (880000000 if now < 11.7 else LIMITS["rss"] + 4096, 0.03, None))


def died_early(s):
    """작업자 하나가 죽었는데 나머지는 0.05 s 보다 자주 통지를 보낸다 — 감시는 큐가 빌 때까지 읽고 나서야 멈춘다 (reil_c4_monitor.py:264–272 · :292–300)."""
    return {"died": {1: (s.t0 + 4.0, -9)}}


def rule_raised(s):
    """비용 규칙의 예외가 감시까지 올라옴 — 규칙은 안에서 난 예외를 스스로 잡으므로 (reil_c4a_run.py:834–845), 그 앞의 부른 수를 올리는 줄 (:833) 에서 메모리가 모자란 때다. 부른 수도 tick 도 늘지 않는다."""
    return {"rule": after(s.at - s.t0, ("raise", "MemoryError", ""))}


def rule_error(s):
    return {"rule": after(s.at - s.t0, ("error", "ValueError", "합성"))}


def slow_evaluations(s):
    """평가 하나가 0.5 s 넘게 걸림 — 적격 표본 여덟이 모이면 투영이 남은 시간을 넘는다."""
    return {"wall": lambda x: 75.0 + 5.0 * LOOP.wobble(x["task_id"])}


def slower_after_a_unit(s):
    """첫 unit 뒤로는 평가 하나가 0.1 s 쯤 걸림 — 느린 표본이 절반이 된 tick 에서 투영이 남은 시간을 넘는다. 그때 둘째 unit 까지 끝나 있다."""
    late = s.tasks[128]["task_id"]
    return {"wall": lambda x: pace(x) if x["task_id"] < late else 20.0 + 2.0 * LOOP.wobble(x["task_id"])}


def never_ready(s):
    return {"setup": s.left + 0.4137}


def all_see_the_deadline(s):
    """네 작업이 마감 바로 뒤에 함께 끝난다 — 감시가 멈추는 사이에 작업자들도 마감을 본다."""
    return {"until": {tid: s.t0 + s.left + 0.00006 + 0.00001 * w for w, tid in s.busy.items()}}


def first_notice_late(s):
    """첫 작업에서 멎은 작업자의 시작 통지가 규칙이 멈춘 바로 뒤에야 온다 (통지를 보내는 실도 함께 멎었을 때다) — 규칙은 다른 작업자의 첫 시작을 보고 글을 적었다."""
    tid = s.tasks[0]["task_id"]
    stop, begin = s.run({"late": {tid: 1e6}})[1], s.t0 + s.begins[tid]
    return {"late": {tid: stop + 0.00004 - begin}}


def one_finishes_after(cause, w=2, wait=0.0009):
    """다른 까닭으로 멈춘 바로 뒤, 끝내라는 신호가 닿기 전에 작업자 w 의 작업이 끝나 완료 행이 온다. 그 작업은 1.1 ms 앞에 `returned` 를 알려 감시를 깨우므로 (감시는 그 통지를 버리고 표본을 잰다)
    멈추는 것도 그만큼 앞선다 — 신호는 멈추고 wait 초 뒤에 닿는다. 신호가 곧 닿으면 (wait = 0.0002) 그 작업은 끝나지 못한다."""
    return lambda s: dict(cause(s), until={s.busy[w]: s.run(cause(s))[1] + 0.00003}, grace=wait)


def last_task_ends(s, over, late=0.0):
    """마지막 unit 의 마지막 작업이 그 unit 의 첫 시작에서 900 s 뒤 (over 초를 더함) 에, 두 tick 사이에 끝난다. late = 끝난 것을 알리는 통지가 늦은 정도."""
    first, tid = s.t0 + s.first[s.tasks[-1]["unit"]], s.tasks[-1]["task_id"]
    return {"until": {tid: first + 900.0 + over}, **({"late": {tid: first + 900.0 + over + late - s.t0 - s.begins[tid]}} if late else {})}


def half_a_tick(s):
    """마지막 작업만 끝나지 않을 때, 그 unit 의 첫 시작에서 900 s 뒤부터 다음 tick 까지의 절반."""
    edge = s.first[s.tasks[-1]["unit"]] + 900.0
    return (min(t[0] for t in s.run({"until": {s.tasks[-1]["task_id"]: LOOP.INF}})[4].ticks if t[0] > edge) - edge) / 2


def just_over(s):
    """마지막 작업이 900 s 를 0.4 ms 넘겨 끝난다 — 최적화가 돌아왔다는 통지는 900 s 안에, 완료 행은 밖에 오므로 규칙은 '진행 중' 이 아니라 완료 하한을 적는다."""
    return last_task_ends(s, 0.0004)


def one_long_task(x):
    """`J_V|A1|0` 의 마지막 작업 하나가 868 s 걸린다 — 그 unit 은 시작에서 895 s 쯤에 끝나고 다음 tick 에 닫힌다. 그 뒤의 unit 들은 끝나기 전에 wave 가 멈춘다."""
    return 868.0 if (x["unit"], x["run_id"]) == (AT("J_V|A1|0"), 127) else pace(x)


def seen_too_late(s):
    """마지막 작업이 900 s 안에 끝났지만 그 통지를 900 s 뒤에 받는다 — 규칙은 아직 끝나지 않은 것으로 보고 '진행 중' 을 적는다."""
    return last_task_ends(s, -0.0113, 0.0113 + half_a_tick(s))


def whole_too_late(s, value=880000000):
    """마지막 작업이 900 s 의 0.2 s 앞에 끝나고 그 통지를 읽은 바퀴의 메모리 표본이 0.5 s 걸린다 — 규칙은 다 끝난 unit 을 900 s 뒤에 처음 보고 '미확인' 을 적는다 (reil_c4a_run.py:822–825)."""
    edge = s.first[s.tasks[-1]["unit"]] + 900.0
    return dict(last_task_ends(s, -0.2), rss=lambda k, now: (value, 0.5, None) if now >= edge - 0.19999 else None)


def rows_lost_in_all_but_the_last_unit(s):
    """마지막 unit 말고는 모두 완료 통지를 하나씩 잃었고, 맨 뒤에 끝난 작업자의 마지막 말도 잃었다 — 감시는 그 작업자를 죽은 것으로 보고 멈춘다."""
    sent = LOOP.crew(s.tasks, s.t0, s.t0 + s.left, s.k + 1, s.row_of, s.base)
    last = max(sent, key=lambda w: sent[w][1])
    return lost(("worker_end", str(last)), *(("done", 128 * i + 40) for i in range(len(s.tasks) // 128 - 1)))(s)


def ends_with_the_deadline(s):
    """마지막 작업이 900 s 와 측정 마감을 함께 넘겨 끝난다 — 행은 모두 완료인데 멈춘 까닭은 마감이다."""
    return last_task_ends(s, s.left - s.first[s.tasks[-1]["unit"]] - 900.0 + 0.00021)


def leftover_process(s):
    return {"lingers": (2,)}


def pace(x, c=0.0039):
    """작업 하나의 시간 — 평가 하나에 c 초 (2026-12-08 실행의 A0 에서 약 0.004 s) 에 작업마다의 어긋남을 준 것."""
    return SHAPE["rho" if x["objective"] == "rho" else "one"]["n_eval"] * c * (0.9 + 0.2 * LOOP.wobble(x["task_id"], 7))


class Scene:
    """한 wave 를 돌리는 데 드는 것 — run(원인) → (감시 줄의 칸, 멈춘 시각, 시작 통지, 완료 행, 규칙)."""

    def __init__(self, k, tasks, t0, left, row_of, wall, busy, size=LOOP.FIRST_SIZE):
        self.k, self.tasks, self.t0, self.left, self.row_of, self.busy = k, tasks, t0, left, row_of, busy
        hung = set(busy.values())
        self.base = {"wall": lambda x: LOOP.INF if x["task_id"] in hung else wall(x), "size": size}
        sent = LOOP.crew(tasks, t0, t0 + left, k + 1, row_of, self.base)
        self.at = max(ms[-1][0] for ms, *_ in sent.values()) + 0.2 + 0.1 * LOOP.wobble(k, len(tasks))
        self.begins = {m[2]: m[3]["t"] - t0 for ms, *_ in sent.values() for m in ms if m[1] == "start"}
        self.first = {}
        for x in tasks:
            if x["task_id"] in self.begins:
                self.first[x["unit"]] = min(self.first.get(x["unit"], LOOP.INF), self.begins[x["task_id"]])

    def run(self, cause):
        rule = LOOP.Rule(self.k + 1, {x["task_id"]: x["unit"] for x in self.tasks}, MAXFEV, self.left)
        cause = {**self.base, **cause}
        sent = LOOP.crew(self.tasks, self.t0, self.t0 + self.left, self.k + 1, self.row_of, cause)
        return *LOOP.supervise(self.tasks, self.t0, dict(LIMITS, measure=self.left), sent, rule, cause, self.k + 1), rule


def deadlines(late=False):
    a = REAL["HEADER"]["t_a0"]
    run = a + (903.7193 if late else REAL["HEADER"]["deadlines"]["t_run0"] - a)      # 준비가 마감 (t_a0 + 900) 을 넘겼는가
    measure = run + TIMES["measure"]
    dl = {"t_a0": a, "t_run0": run, "D_prep": a + TIMES["prep"], "D_meas": measure, "D_clean": measure + TIMES["clean"], "D_rec": measure + TIMES["clean"] + TIMES["record"]}
    return dict(dl, t_rec0=run) if late else dl


def clock(t, dl):
    """그 시각의 UTC 글 — 2026-12-08 실행에서 자식을 띄운 때와 두 시계의 어긋남 (0.5685 s) 을 그대로 쓴다 (reil_c4a_run.py:206)."""
    at = datetime.datetime.fromisoformat(REAL["META"]["child"]["start_utc"]) + datetime.timedelta(seconds=t - dl["t_a0"] + 0.5685)
    return at.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


HEARD = []                                                             # `folder` 가 마지막으로 지은 기록의 부른 wave 마다 — 감시 고리가 비용 규칙을 부른 때와 그때까지 들어온 사건 (`Rule.heard`)
CALM = {}                                                              # 아무 일도 없던 wave 의 결과 — 같은 계획 · 같은 시각이면 다시 돌리지 않는다


def folder(hide=None, stop_wave=None, stop=nothing_else, partials=(), done_first=5, afterwards=False, uncalled=False, tweak=None, units=None, rest=None, happens=None,
           wall=pace, changed=(), dl=None, error=STOP_ERROR, errors=None, p6=None, told=None, odd=None, first=LOOP.FIRST_SIZE, words=None):
    """실행 기록 하나 — 행과 감시 줄은 감시 루프를 옮긴 글이 만들고, 나머지는 `books` 가 거기서 짓는다.
    hide = {unit: 미실행의 까닭} (J_Vs 는 늘 미실행) · stop_wave = 작업자 넷이 각자의 다음 작업을 끝내지 못한 wave 의 번호 (그래서 전역 중지가 난다 — 뒤의 ρ 는 hide 로 준다) ·
    stop = 그 wave 에서 더 일어난 일 · done_first = 그 전에 끝난 작업의 수 (또는 작업자마다의 수 넷) · partials = {작업 번호: 부분 기록의 평가 수} — 그 작업은 구조 오류로 끝난다 (`error` · 작업마다
    다르면 `errors`) · afterwards = 그 오류가 다른 까닭으로 멈춘 바로 뒤에 온다 · uncalled = 마지막 wave 를 남은 시간이 모자라 부르지 않음 · rest = 마지막 wave 의 남은 시간 ·
    happens = {wave: 그 wave 에서 일어난 일} (작업은 모두 끝난다) · tweak(행) = 작업자가 돌려준 완료 행을 고침 · wall = 작업마다 걸리는 시간 · changed = 끝에서 달라진 입력 ·
    dl = 마감 시각 (`t_first` = 첫 wave 를 시작한 시각 · `t_rec0` = 마지막 wave 가 돌아온 시각을 따로 정할 때) ·
    p6 = {wave: 뒤에 다시 잰 것 (산출의 크기와 여유) 을 바꾸는 함수, 재지 못했으면 None} · told = {wave: 필수 증거 (P2) · 행 신원 (P3) 의 실패 항목들} · odd = `books` 의 것 ·
    first = 첫 wave 를 시작할 때의 산출 크기 · words = {wave: (그 wave 의 마지막 표본 뒤 다시 잴 때까지, 다시 잰 뒤에, 그 둘 가운데 stderr 로 간 것 — 적지 않으면 0) 행과 무관하게 적힌 바이트}."""
    units, hide = units or TABLE[0], {AT(u): v for u, v in (hide or {}).items()}
    if units is JOINED:                                                # 줄인 표의 wave · 작업 번호로 적은 장면을 이은 표의 같은 자리에 — ρ 를 모두 가린 장면은 여기서도 모두 가린다
        hide = {**({u: PRE for u in units if u.startswith("rho|")} if {AT(u) for u in ALL_RHO} <= set(hide) else {}), **hide}
        stop_wave, happens = stop_wave and WAVE(stop_wave), {WAVE(k): v for k, v in (happens or {}).items()}
        p6, told, words = ({WAVE(n - 1) + 1: v for n, v in (d or {}).items()} for d in (p6, told, words))
        partials, errors = {ID(k): n for k, n in dict(partials).items()}, {ID(k): e for k, e in (errors or {}).items()}
    hide, dl = {**{u: GATE for u in units if u.startswith("J_Vs|")}, **hide}, dict(dl or deadlines())
    p, partials, pa, lines, rules, p6s = plan(units, hide, MAT["npy"]), dict(partials), {}, [], [], []
    t0 = dl.pop("t_first", dl["t_run0"] + 0.1142)
    size, shown, said = first, CELLS, 0                                # 지금까지의 산출 크기 · stderr 의 경고 덩어리의 수 · stderr 의 다른 글
    HEARD.clear()
    for k, tasks in enumerate(p):
        n, last = k + 1, k == len(p) - 1
        halted, skipped = stop_wave == k, uncalled and last
        t0 = dl["D_meas"] - (rest or 12.0061) if last and (rest or uncalled) else t0
        left, us = dl["D_meas"] - t0, list(dict.fromkeys(x["unit"] for x in tasks))
        ident = {"wave": n, "n_tasks": len(tasks), "first_unit": us[0], "task_ids": [tasks[0]["task_id"], tasks[-1]["task_id"]], "t0": t0, "t0_utc": clock(t0, dl),
                 "remaining": left, "task_unit": {str(x["task_id"]): x["unit"] for x in tasks}, "task_run_x0": {str(x["task_id"]): [x["run_id"], list(x["x0"])] for x in tasks},
                 "worker_assignment": {str(x["task_id"]): x["worker"] for x in tasks}}
        if skipped:
            why = f"단계 경계 — 남은 측정 시간 {left:.3f} s ≤ 60 s — wave {n} 를 시작하지 않는다 (D_meas {dl['D_meas']:.3f})"
            pa.update({u: [{"task_id": x["task_id"], "worker": x["worker"], "state": "NOT_STARTED", "t_start_rel": None, "interrupt_reason": why} for x in tasks if x["unit"] == u] for u in us})
            verdicts, _, post = after_wave(n, us, pa, t0)
            lines.append({**ident, "supervise_called": False, "reason": why, "units": verdicts, "post_checks": post, "global_stop_returned": why})
            size += LOOP.LINE_SIZE
            continue
        key = (id(tasks), t0, left, wall, size, LOOP.BLOCK)
        if not halted and k not in (happens or {}) and tweak is None and key in CALM:
            line, rows, one, heard, (grown, other, crash) = pickle.loads(CALM[key])
        else:
            line, rows, one, heard, (grown, other, crash) = played(k, tasks, t0, left, pa, tweak, wall, halted and (stop, partials, done_first, afterwards, error, errors or {}), (happens or {}).get(k), size)
            if not halted and k not in (happens or {}) and tweak is None:
                CALM[key] = pickle.dumps((line, rows, one, heard, (grown, other, crash)), -1)
        HEARD.append(heard)
        for r, x in zip(rows, tasks):
            pa.setdefault(x["unit"], []).append(r)
        spoken = (words or {}).get(n, (0, 0))
        shown, said, size = shown + (grown - size - other) // LOOP.BLOCK, said + crash + sum(spoken[2:]), grown + sum(spoken[:2]) + LOOP.LINE_SIZE
        again = (p6 or {}).get(n, dict)
        again = again and again(P6, new=grown + spoken[0])
        ln = {**ident, "supervise_called": True, "reason": None, "limits": dict(LIMITS, measure=left), **line}
        verdicts, _, post = after_wave(n, us, pa, t0, ln, again, (told or {}).get(n, ()), one)
        returned = ln["global_stop"] if ln["global_stop"] is not None or not post else post_text(post, n)
        assert last or returned is None, (n, returned)
        lines.append({**ln, "units": verdicts, "post_checks": post, "global_stop_returned": returned})
        rules.append(one)
        p6s.append(again)
        t0 = ln["t_return"] + 0.0385 + 0.004 * LOOP.wobble(n)
    dl.setdefault("t_rec0", lines[-1].get("t_return", lines[-1]["t0"]) + 0.0007)
    rec = on_disk(books(units, hide, pa, lines, rules, p6s, BLANK, dl, HASHES, changed, odd=odd, shown=shown, size=size, said=said), sum((odd or {}).get("words", (0, 0, 0))[1:]))
    wrong = [w for w in audit(rec) if w[1] not in LOOP.HELD]
    assert not wrong, wrong
    return rec


def played(k, tasks, t0, left, pa, tweak, wall, halted, happens, size):
    """wave 하나를 돌린다 → (감시 줄의 칸, 행, 규칙 기록, 규칙을 부른 것, 산출의 크기). size = 그 wave 를 시작할 때의 크기."""
    made, over, busy, seen, cause, count = {}, {}, {}, {}, {}, {}

    def row_of(x, t_start, t_end):
        tid = x["task_id"]
        if tid not in made:
            made[tid] = done(x, pa)
        over[tid] = t_end
        r = dict(made[tid], t_start=t_start, t_end=t_end, wall=t_end - t_start, cpu=0.98 * (t_end - t_start))
        if tweak:
            tweak(r)
        count[tid] = r["n_eval"]
        return r
    if halted:
        stop, partials, done_first, afterwards, error, errors = halted
        counts = done_first if isinstance(done_first, tuple) else [sum(x["worker"] == w for x in tasks[:done_first]) for w in range(4)]
        for w, n in enumerate(counts):
            busy.update({w: x["task_id"] for x in [x for x in tasks if x["worker"] == w][n:n + 1]})
        assert set(partials) <= set(busy.values()), (partials, busy)
    s = Scene(k, tasks, t0, left, row_of, wall, busy, size)
    if halted:
        cause, seen, by = dict(stop(s)), {tid: 1 for tid in busy.values()} | partials, {x["task_id"]: x for x in tasks}
        at = s.run(cause)[1] + 0.00003 if afterwards else s.at
        if partials:
            cause["until"] = {**cause.get("until", {}), **{tid: at + 0.00002 * i for i, tid in enumerate(partials)}}
            cause["fails"] = {tid: functools.partial(failing, by[tid], pa, n, errors.get(tid, error)) for tid, n in partials.items()}
    elif happens:
        cause = happens(s)
    line, t_stop, started, back, rule = s.run(cause)
    assert (line["global_stop"] is None) == (not halted) or happens or tweak, line["global_stop"]
    # 끝났는데 완료 통지를 읽지 못한 작업의 평가 수는 진행 표지에 그대로 남아 있다
    return line, LOOP.states(tasks, line, t_stop, t0, started, back, lambda tid: seen.get(tid, count[tid] if over.get(tid, LOOP.INF) <= t_stop else min(1, count.get(tid, 1)))), rule.record(FIXED), rule.heard(), rule.size


def failing(x, pa, n_eval, error, t_start, t):
    """구조 오류로 끝난 작업이 큐에 넣는 것 (scripts/reil_c4_monitor.py:182–185)."""
    q = partial(x, pa, n_eval, t_start, dict(error, traceback=error["traceback"] or came_by(error["stage"], n_eval)))
    return dict(clone(q["stop_error"]), partial=q, t=t)


def audit(rec):
    """지은 기록이 어긴 관계 — 판정기의 항목 13 과 같은 목록으로 짓는 쪽이 스스로를 본다. → [(wave, 관계의 이름)]"""
    rows, out, called = iter(rec["ROWS_A"]["rows"]), [], iter(rec["RULE_A"]["rules"])
    for ln in rec["SUPERVISOR_A"]:
        mine = [next(rows) for _ in range(ln["n_tasks"])]
        if ln["supervise_called"]:
            out += [(ln["wave"], name) for name in LOOP.broken_relations(ln, next(called), mine)]
    return out


def on_disk(made, later=0):
    """파일로 쓰고 읽은 것처럼 칸마다 따로 있는 기록 — 같은 객체를 두 파일이 나누어 가지면 한 곳만 바꾼 기록을 만들 수 없다. later = 실행기가 stderr 의 크기를 적은 뒤 그 파일에 더 적힌 바이트."""
    return {"mat": dict(MAT, rec_sha=dict(HASHES), sizes=dict(SIZES), line_bytes=[LOOP.LINE_SIZE] * len(made["SUPERVISOR_A"]), after_bytes=AFTER_BYTES, printed=SAID_BEFORE,
                        stderr_bytes=made["END_RECORD"]["stderr_bytes_at_end"]["bytes"] + later),
            **{k: marshal.loads(marshal.dumps(v, 2)) for k, v in made.items()}}


def defects(r):
    """완료 행의 결함 → ([(P4 의 항목, 그 값)], [무결성 기록의 글]) — 실행기가 보는 여러 결함 가운데 평가 수와 걸린 시간의 것만 옮겼다 (reil_c4a_run.py:909 · :1327 · reil_c4_h.py:1086)."""
    if r["state"] != "COMPLETED":
        return [], broken_told(r)
    p4, broken, wall, span, term, n = [], [], r["wall"], r["t_end"] - r["t_start"], r["termination"], r["n_eval"]
    form, counted = LOOP.wall_ok(wall), type(n) is int and n > 0
    bad = [f"wall {wall!r} (유한한 비음수 int · float 아님)"] * (not form) + [f"n_eval {n!r} (bool 아닌 양의 int 아님)"] * (not counted)
    if bad and term != "solver_error":
        p4.append(("format", {"judgment": {"class": "format_error", "c": None, "format_ok": False, "reason": f"비용 표본 형식 오류 — termination {term} · {' · '.join(bad)}"}}))
    if not counted and term != "solver_error":
        broken.append(f"{term} 의 n_eval {n!r} — bool 아닌 양의 int 가 아니다")
    if not form:
        broken.append(f"wall {wall!r} — 유한 비음수가 아니다")
    if wall != span:
        p4.append(("wall", {"wall": wall, "t_end_minus_t_start": span}))
        broken.append(f"wall {wall!r} ≠ t_end − t_start {span!r}")
    return p4, broken


def after_wave(k, us, pa, t0, ln=None, p6=None, told=(), one=None):
    """감시가 돌아온 뒤의 사후 검사 (reil_c4a_run.py:909 · :1132 · :1178–). one = 그 wave 의 비용 규칙의 기록 (900 s 판정이 그것과 어긋나면 '판정 불가')."""
    fails, broken, no_time = [], set(), {}

    def fail(check, item, task_id=None, unit=None, **value):
        fails.append({"wave": k, "check": check, "task_id": task_id, "unit": unit, "value": {"item": item, **value}})
    if ln and ln["owned_alive_after"] != 0:
        fail("P1", "owned_alive_after", owned_alive_after=ln["owned_alive_after"])
    if ln and ln["drain_ok"] is not True:
        fail("P1", "drain_ok", drain_ok=ln["drain_ok"])
    for check, item, task_id, unit, value in told:
        fail(check, item, task_id, unit, **value)
    for u in us:
        for r in pa[u]:
            for item, value in defects(r)[0]:
                broken.add(u)
                fail("P4", item, r["task_id"], u, **value)
                if item == "wall":
                    no_time.setdefault(u, []).append(r["task_id"])
    verdicts, basis = {}, {}
    for u in us:
        v, info = "INCOMPLETE", {}
        whole = all(r["state"] == "COMPLETED" for r in pa[u])
        if whole and u in no_time:
            v, info = "UNDETERMINED", {"why": "COMPLETED 행의 시각 근거 (P4 시각 항목) 없음", "tasks": no_time[u][:20]}
        elif whole:
            first = min(r["t_start_rel"] for r in pa[u])
            end = max(r["t_end"] - t0 for r in pa[u])
            v, info = "EXCEEDED_900" if end - first > 900 else "WITHIN_900", {"first_start_rel": first, "last_end_rel": end, "span_s": end - first, "limit_s": 900}
            if one and v == "EXCEEDED_900" and u in one["closed_units"]:
                v, info["why"] = "UNDETERMINED", "루프 안 규칙이 닫은 unit 을 t_end 가 초과로 본다 (어긋남)"
            elif one and v == "WITHIN_900" and "초과 (완료 하한)" in one["unit_reasons"].get(u, ""):
                v, info["why"] = "UNDETERMINED", "루프 안 규칙의 완료 하한 초과를 t_end 가 900 s 안으로 본다 (어긋남)"
        if v in ("EXCEEDED_900", "UNDETERMINED"):
            fail("P5", v, None, u, **info)
        verdicts[u], basis[u] = {"p4_ok": u not in broken, "p5": v}, {"verdict": v, "basis": info}
    if ln:
        over = [x for x in ln["samples"]["disk"] if x["value"] is not None and (x["value"][0] > ln["limits"]["disk_new"] or x["value"][1] < ln["limits"]["disk_free"])]
        told = isinstance(ln["global_stop"], str) and ln["global_stop"].startswith("디스크 표본:")
        if told or over:
            fail("P6", "check_1_in_wave_sample", check_point="①", reason=ln["global_stop"], by_reason=told, samples_over=len(over),
                 first_over={"t_after": over[0]["t_after"], "new": over[0]["value"][0], "free": over[0]["value"][1]} if over else None)
        if p6 is None:
            fail("P6", "sample_error", error="OSError: 합성")
        elif p6["new"] > ln["limits"]["disk_new"]:
            fail("P6", "disk_new", new=p6["new"], limit=ln["limits"]["disk_new"])
        if p6 and p6["free"] < ln["limits"]["disk_free"]:
            fail("P6", "disk_free", free=p6["free"], limit=ln["limits"]["disk_free"])
    return verdicts, basis, fails


def post_text(fails, k):
    """감시의 중지가 없을 때의 까닭 — 순서상 첫 실패 (:973–:990)."""
    f = sorted(fails, key=lambda f: "P1 P2 P3 P4 P5 P6".split().index(f["check"]))[0]
    v, name = dict(f["value"]), {"P1": "정리", "P2": "필수 증거", "P3": "반환 행 신원", "P4": "최종 반환 재검증", "P5": "unit 900 s", "P6": "용량"}[f["check"]]
    item = v.pop("item")
    where = [f"unit {f['unit']}"] * (f["unit"] is not None) + [f"task {f['task_id']}"] * (f["task_id"] is not None)
    text = f"{f['check']} {name} — {item}" + (f" ({' · '.join(where)})" if where else "") + " " + json.dumps(v, ensure_ascii=False, sort_keys=True)
    return ("runner_a 사후 검사 — " + text + f" · wave {k} 실패 {len(fails)} 건")[:400]


def books(units, hide, pa, lines, rules, p6s, base, dl, shas, changed=(), new=True, odd=None, shown=None, size=LOOP.FIRST_SIZE, said=0):
    """기록기가 행과 감시 줄에서 계산해 적는 것 — `stage_a` · `rho_wave` · `plan_counts` (reil_c4_hb.py) · `RunnerA` · `_finish_a` (reil_c4a_run.py) · `_child_result` ·
    `stage_verdict` (reil_c4a_launch.py) 의 글을 옮긴 것. hide = {unit: 미실행의 까닭} · p6s = wave 뒤에 다시 잰 용량 · base = 계산과 관계없는 칸을 가져올 기록 ·
    shas = 파일의 sha256 · changed = 끝에서 달라진 입력 · new = 2b 가 더하는 칸 ·
    shown = 그때까지 stderr 에 적힌 경고 덩어리의 수 (없으면 base 의 크기를 그대로 둔다) · size = 마지막 감시 줄을 쓴 뒤의 산출 크기 — 끝에서 잰 것은 거기에 그 뒤에 쓴 파일을 더한 것이다 ·
    odd = 실행이 끝날 때 어긋난 것 {이름: 글이나 수} — stage 단계의 예외 · supervise 감시 호출의 예외 · line 감시 줄 쓰기의 오류 · reread 입력을 다시 읽지 못함 ·
    options 옵션을 다시 읽지 못함 · same_options 봉인이 달라졌는데 옵션은 그대로라고 적음 · unsaid 끝 기록을 쓰기 전에 상한을 넘은 것을 적지 않음 ·
    words 끝에서 세 번 재는 것 앞마다 행과 무관하게 적힌 바이트 · publish 게시의 오류 · stray run/ 의 모르는 파일 (빈 것) · last_time 끝 기록을 다 쓴 시각."""
    s, h, ident, cnt, warn, rule, res, op, end, run_a, meta, precheck = (clone(base[n]) for n in (
        "STORE_A", "HEADER", "IDENTITY", "COUNTS", "WARNINGS", "RULE_A", "RESOURCES", "OPERATION", "END_RECORD", "RUN_A", "META", "PRECHECK"))
    stop, events, sums, den, nr, rho, wave1, todo, odd = None, [], {}, {}, {}, [], [], iter(lines), odd or {}
    planned = list(units) if lines else []
    if shown is not None:
        end["stderr_bytes_at_end"]["bytes"] = shown * LOOP.BLOCK + said

    def event(kind, key, **kw):
        events.append({"seq": len(events) + 1, "kind": kind, "key": key, **kw})

    def lacking(u):
        bad = sorted({r["state"] for r in pa[u] if r["state"] != "COMPLETED"})
        return [f"완료가 아닌 상태 {bad}", "run 번호 누락 · 중복"] if bad else []

    def not_run(u, category, reason):
        nr[u] = {"category": category, "reason": reason}
        event("not_run", u, category=category)
        return {"status": "NOT_RUN", "category": category, "reason": reason}

    def close(us, key):
        halt = next(todo)["global_stop_returned"]
        if halt:
            event("global_stop", key, reason=halt)
        for u in us:
            event("phase_a_incomplete" if lacking(u) else "phase_a_complete", u, reasons=lacking(u))
        return halt

    for u in planned:
        if u.startswith("rho|"):
            continue
        if u in hide:
            not_run(u, hide[u], "P0 끝점 수용 아님 → 그 셀 H4 UNFIT (부속 A §4-3) — 적용 가능성 실패이지 반증이 아니다" if hide[u] == GATE else "합성")
        else:
            wave1.append(u)
    if lines:
        stop = close(wave1, "phase_a wave 1")
    for u in planned:
        if not u.startswith("rho|"):
            continue
        if hide.get(u, PRE) != PRE:
            rho.append(not_run(u, hide[u], "합성"))
            continue
        deps = [f"{d}|A0|{u.split('|')[2]}" for d in ("J_V", "J_D")]
        held = [f"앞 파 전역 중지 ({stop}) — ρ 를 시작하지 않는다"] if stop else []
        for d in deps:
            if d in nr:
                held.append(f"{d} 미실행 ({nr[d]['category']})")
            elif lacking(d):
                held.append(f"{d}: {'; '.join(lacking(d)[:3])}")
        if not held:
            sums.update({d: phase_a_summary(pa[d]) for d in deps})
        if u in hide:
            rho.append(not_run(u, PRE, "선행 미완 — " + " · ".join(held) + " (중단 · 선행 미완을 완료로 취급하지 않는다)" if held else
                               f"분모 Ĵ⁽⁰⁾ 가 유한한 양수가 아님 (J_V {sums[deps[0]]['J0']} · J_D {sums[deps[1]]['J0']}) → 결합 UNFIT (A §1-2)"))
            continue
        den[u] = [sums[d]["J0"] for d in deps]
        event("rho_start", u, denominators=list(den[u]))
        stop = close([u], u)
        rho.append({"status": "DONE", "denominators": list(den[u]), "complete": not lacking(u)})
    rows = [r for rs in pa.values() for r in rs]                       # 실행 순서 (STORE_A 의 이름순과 다르다)
    states = Counter(r["state"] for r in rows)
    # 행 무결성
    ri = {"ok": True, "units": {}}
    for u, rs in pa.items():
        errs = [{"kind": "field", "task_id": r["task_id"], "detail": text} for r in rs for text in defects(r)[1]]
        ri["units"][u] = {"integrity_ok": not errs, "n_rows": len(rs), "n_planned": 128, "structural": errs, "legit_incomplete": [r["task_id"] for r in rs if r["state"] != "COMPLETED" and not defects(r)[1]]}
        ri["ok"] = ri["ok"] and not errs
        if new:
            whole, back = [r for r in rs if r["state"] == "COMPLETED"], [r["structural_partial"] for r in rs if "structural_partial" in r]
            looked = sum(r["x_first"] is not None for r in whole)
            ri["units"][u]["start"] = {"checked": len(whole), "observed": looked, "unobserved": len(whole) - looked, "partials": len(back),
                                       "partials_unobserved": sum(q["x_first"] is None for q in back),
                                       "not_returned": sum(r["state"] == "STARTED_INTERRUPTED" for r in rs) - len(back)}
    s.update(planned_units=planned, not_run=nr, phase_a={u: pa[u] for u in sorted(pa)}, next_task_id=len(rows), rho_denominators=den, events=events, seq=len(events),
             summaries=sums, row_integrity=clone(ri))
    # 셈
    classes = dict.fromkeys(CLASSES, 0)
    for u, rs in pa.items():
        classes["완료" if not lacking(u) else "미착수" if all(r["state"] == "NOT_STARTED" for r in rs) else "착수 뒤 중단"] += 1
    skipped, stops = Counter(d["category"] for d in nr.values()), [e["reason"] for e in events if e["kind"] == "global_stop"]
    unfit = sum(not lacking(u) and not any(r["witness"] == "valid" for r in rs) for u, rs in pa.items())
    cnt["plan_counts"]["phase_a"].update(
        planned_units=len(planned), run_units=len(pa), unit_classes=classes, not_run=dict(skipped), unaccounted_units=[], unfit_units=unfit, planned_runs=128 * len(planned),
        executed_runs=states["COMPLETED"], run_states=dict(states), row_count_mismatch=0, not_run_runs=128 * len(nr), unaccounted_runs=0, global_stops=stops)
    cnt.update(not_run=clone(nr), identities={"units": True, "runs": True})
    keys = [k for r in rows for k in dict.fromkeys(r.get("warnings", ()))]
    warn.update(keys=dict(Counter(keys)), keys_overflow=0, rows_inexact=sum(r.get("warnings_distinct_exact") is False for r in rows), n_truncated_sum=sum(r.get("warnings_n_truncated", 0) for r in rows),
                n_total_sum=sum(r.get("warnings_n_total", 0) for r in rows))
    warn["distinct_truncated_keys"]["value"] = len(set(keys))
    # 규칙 · 운영 · 자원 기록
    post = [f for ln in lines for f in ln["post_checks"]]
    verdicts = {u: v for ln in lines for u, v in ln["units"].items()}
    persistent = lines[-1]["global_stop_returned"] if lines else None
    waves, op_waves, given, measured = [], [], iter(rules), iter(p6s)
    for ln in lines:
        called = ln["supervise_called"]
        us = list(dict.fromkeys(ln["task_unit"][k] for k in sorted(ln["task_unit"], key=int)))
        one = clone(next(given)) if called else None
        w = {"wave": ln["wave"], "supervise_called": called, "stop_rule": one, "p4_failures": [f for f in ln["post_checks"] if f["check"] == "P4"],
             "p5_units": after_wave(ln["wave"], us, pa, ln["t0"], one=one)[1]}
        waves.append(w if called else dict(w, reason=ln["reason"]))
        o = {k: ln[k] for k in ("wave", "supervise_called", "reason", "first_unit", "task_ids", "n_tasks", "t0", "t0_utc", "remaining", "global_stop_returned")}
        o.update(n_post_checks=len(ln["post_checks"]), line_ok=True, line_error=None)
        if called:
            rss, pairs = ([x["value"] for x in ln["samples"][key] if x["value"] is not None] for key in ("rss", "disk"))
            o.update(t_return=ln["t_return"], global_stop_supervise=ln["global_stop"], resources={
                "rss_samples": len(ln["samples"]["rss"]), "rss_max": max(rss) if rss else None, "disk_samples": len(ln["samples"]["disk"]), "disk_new_max": max(v[0] for v in pairs) if pairs else None,
                "disk_free_min": min(v[1] for v in pairs) if pairs else None, "p6": next(measured)})
        op_waves.append(o)
    rule.update(rules=rules, waves=waves, units=clone(verdicts), post_checks=clone(post))
    res["waves"] = [{"wave": w["wave"], "resources": w.get("resources")} for w in op_waves]
    count, unsure = Counter(f["check"] for f in post), [f["unit"] for f in post if f["value"]["item"] == "UNDETERMINED"]
    problems = [f"{c} 실패 {count[c]} 건" for c in ("P1", "P2", "P3", "P4", "P6") if count[c]] + [f"P5 UNDETERMINED {len(unsure)} unit — {unsure[:5]}"] * bool(unsure)
    broken_line, broken_call = ([{"wave": len(lines), "error": odd[k]}] if k in odd else [] for k in ("line", "supervise"))
    problems += [f"SUPERVISOR_A 줄 쓰기 실패 1 회 — {e['error']}" for e in broken_line] + [f"supervise 예외 1 회 — {e['error']}" for e in broken_call]
    if broken_line:
        op_waves[-1].update(line_ok=False, line_error=odd["line"])
    broke = [e for r in rules for e in r["errors"]]
    problems += [f"StopRule_A 내부 예외 {len(broke)} 회 — {broke[0]}"[:400]] if broke else []
    problems += [f"실행 예외 — {odd['stage']}"] if "stage" in odd else []
    run = {"calls": len(lines), "supervise_calls": len(rules), "supervisor_lines": len(lines), "persistent_stop": persistent, "ok": not problems, "problems": problems}
    stage = {"called": bool(lines), "stop": f"단계 A 전역 중지 — {stop} (계획 단위는 모두 기록 · 분류했다)"[:2000] if stop else None, "error": None,
             "result": {"planned": planned, "wave1": wave1, "rho": rho} if lines and not stop else None}
    if "stage" in odd:
        stage.update(error=odd["stage"], result=None)
    late = dl["t_run0"] > dl["D_prep"]
    op.update(stage_a=stage, prep_exceeded=late, deadlines=dl, waves=op_waves, runner=run, supervise_errors=broken_call, line_errors=broken_line)
    # 시작 · 끝 식별과 끝 기록
    for name in changed:                                               # 실행기가 끝에서 읽은 그때만 달랐다 (launcher 가 뒤에 다시 읽은 바이트는 처음과 같다)
        ident["end"][name].update(sha256=sha(b"changed at the end"), ok=False)
    if "reread" in odd:
        changed = tuple(ident["end"])
        ident.update(end={}, rehash_error=odd["reread"])
    ident["changed"] = sorted(changed)
    link = identity_link(ident, precheck["modules"])                   # launcher 는 실행기가 적은 이 표도 다시 견준다 — 소스가 달라졌으면 그 확인도 떨어진다
    if link:
        meta["postcheck"].update(identity_link=link, problems=list(link), ok=False)
        meta["stage"]["terms"]["postcheck_ok"] = False
    if "C6_MANIFEST.json" in changed and "same_options" not in odd and "reread" not in odd:      # 옵션도 그 봉인에서 다시 만든다 — 시작 값과 달라진다 (요청서 §4-5)
        end["options"] = dict(end["options"], seal_manifest_sha256=ident["end"]["C6_MANIFEST.json"]["sha256"])
        odd = dict(odd, options="시작 값과 다르다")
    elif "options" in odd:
        end.update(options=None, options_error=odd["options"])
    h.update(t_a0=dl["t_a0"], deadlines=dl, units=list(units), inputs_start=clone(ident["start"]))
    if h["prepare_elapsed_s"] is None:                                 # 준비가 끝나 HEADER 를 만든 때 — 실행을 시작하기 바로 앞이다
        h["prepare_elapsed_s"] = dl["t_run0"] - dl["t_a0"] - 0.0002
    told = [f"끝 식별 변화 {sorted(changed)}"] * bool(changed) + [f"끝 식별 재해시 실패 — {odd[k]}" for k in ("reread",) if k in odd] + [f"끝의 옵션 — {odd[k]}" for k in ("options",) if k in odd]
    pre = {"ok": not told, "problems": told}
    lost = [u for u in units if u not in planned]
    expected = sorted({"END_RECORD.json", *RECORDED} | ({"SUPERVISOR_A.jsonl"} if lines else set()))
    broken = [u for u, d in ri["units"].items() if not d["integrity_ok"]]
    pub = {k: v for k, v in end["store_publish"].items() if k != "bytes"} if "publish" in odd else end["store_publish"]
    pub.update(sha256=None if "publish" in odd else shas["STORE_A.json"], ok="publish" not in odd, error=odd.get("publish"))
    kept = [n for n in RECORDED if "publish" not in odd or n != "STORE_A.json"]
    there = sorted([n for n in expected if n != "END_RECORD.json" and (n in kept or n == "SUPERVISOR_A.jsonl")] + [odd[k] for k in ("stray",) if k in odd])
    set_ok, over = there == [n for n in expected if n != "END_RECORD.json"], "OUTPUT_LIMIT_EXCEEDED"
    # 끝 기록을 쓰기 전과 다 쓴 뒤, 그리고 launcher 가 자식이 끝난 뒤에 용량을 한 번씩 잰다 (reil_c4_monitor.py:397–410 · reil_c4a_run.py:1883 · :1916 · reil_c4a_launch.py:1126) — 뒤의 둘은
    # 끝 기록에 적히지 못한다
    spoken = odd.get("words", (0, 0, 0))
    n0 = size + sum(SIZES[n] for n in kept) + spoken[0]
    n = n0 + SIZES["END_RECORD.json"] + spoken[1]
    first_over, over_end, seen_after = n0 > LIMITS["disk_new"] and "unsaid" not in odd, n > LIMITS["disk_new"], n + AFTER_BYTES + spoken[2]
    before = {"files": {n: shas[n] for n in kept}, "names": there, "expected": expected, "file_set_ok": set_ok, "record_state": over if first_over else "COMPLETE"}

    def invalid(state):
        """무효의 까닭 (`validity_a` :1518) — 끝 기록을 쓰기 전과 다 쓴 뒤에 한 번씩, 그때의 기록 상태로."""
        why = [f"사전 대조 — {'; '.join(pre['problems'])}"[:600]] if told else []
        why += [f"ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit {broken[:10]} (전체 {len(broken)})"[:600]] if broken else []
        why += [f"COUNTS — unaccounted_units {lost} · unaccounted_runs {128 * len(lost)} · row_count_mismatch 0"[:600]] if lost else []
        why += [f"STORE_A — 게시 실패 (재시도 없음): {odd['publish']}"] if "publish" in odd else []
        why += [f"기록 — file_set_ok {set_ok} · record_state {state}"] if not set_ok or state != "COMPLETE" else []
        why += [f"runner_a — {'; '.join(problems)}"[:600]] if problems else []
        return why + ([f"D_clean — 마지막 wave 의 반환 t_rec0 {dl['t_rec0']:.3f} > D_clean {dl['D_clean']:.3f}"] if dl["t_rec0"] > dl["D_clean"] else [])
    reasons, ready, out = invalid(before["record_state"]), [], {}
    for u in pa:
        d, v = ri["units"][u], verdicts[u]
        why = (["무결성 — ROW_INTEGRITY_A 구조적 행 오류"] * (not d["integrity_ok"]) + [f"미완 — phase_a_complete false: {'; '.join(lacking(u)[:3])}"] * bool(lacking(u))
               + ["P4 — 최종 반환 재검증 실패"] * (not v["p4_ok"]) + [f"P5 {v['p5']}"] * (v["p5"] != "WITHIN_900"))
        if reasons or why:
            out[u] = ["실행 유효성 false — 인계 0"] if reasons else why
        else:
            ready.append(u)
    end["experiment"].update(stage_a=clone(stage), persistent_stop=persistent, post_checks=len(post), unit_verdicts={u: v["p5"] for u, v in verdicts.items()}, not_run=clone(nr),
                             unit_classes=dict(classes), run_states=dict(states), executed_runs=states["COMPLETED"], global_stops=list(stops), unfit_units=unfit)
    end.update(store_publish=pub, records_before_end=before)
    end.update(validity={"valid": not reasons, "reasons": reasons}, deadlines=dl, prep_exceeded=late, waves=len(lines), handoff={"units": sorted(ready), "excluded": out},
               counts_for_validity={"unaccounted_units": lost, "unaccounted_runs": 128 * len(lost), "row_count_mismatch": 0, "plan_units_missing_from_store": lost},
               runner=dict(run, line_errors=clone(broken_line), supervise_errors=clone(broken_call)), row_integrity_ok=ri["ok"], pre=pre)
    # 실행기 밖 — run-a 의 출력 요약과 launcher 의 끝 기록
    too_big = lambda n: f"최종 쓰기 뒤 산출 {n} B > 상한 {LIMITS['disk_new']} B — 성공으로 종결하지 않는다"  # noqa: E731
    snap = odd.get("last_time", run_a["record"]["final_snapshot"] if run_a["record"]["final_snapshot"] is not None else dl["t_rec0"] + 0.8137)
    late_end = snap > dl["D_rec"]
    if meta["child"]["wait_s"] is None:                                # 지은 기록 — 자식이 산 시간과 UTC 의 글도 그 실행의 길이를 따른다
        meta["child"]["wait_s"], h["start_utc"] = round(snap - dl["t_a0"] + 1.0187, 3), clock(dl["t_run0"] - 0.004, dl)
        meta["postcheck"]["utc"], meta["end_utc"] = clock(snap + 0.5182, dl), clock(snap + 0.5192, dl)
    most = max((x["value"] for ln in lines if ln["supervise_called"] for x in ln["samples"]["rss"] if x["value"] is not None), default=0)
    meta["child_maxrss_kib"] = max(meta["child_maxrss_kib"], most // 4096)      # 큰 메모리 표본이 있던 실행에서는 다섯 프로세스 가운데 하나가 그 넷 가운데 하나만큼은 썼다
    state = "RECORD_INCOMPLETE" if late_end else over if over_end else "COMPLETE"
    run_a["record"].update(files={n: shas[n] for n in (*kept, "END_RECORD.json")}, names=sorted([*there, "END_RECORD.json"]), file_set_ok=set_ok, state=state, final_snapshot=snap, output_bytes_after=n,
                           limit_violations=["size"] * over_end + ["time"] * late_end, problems=[too_big(n0)] * first_over
                           + [f"최종 snapshot {snap:.3f} s > 기록 한도 {dl['D_rec']} s — 파일 · 해시는 보존하고 미완으로 둔다"] * late_end + [too_big(n)] * over_end)
    if invalid(state) and not reasons:                                # 끝 기록까지 쓴 뒤에야 무효가 되었다 — 인계도 그때 비운다
        out, ready = {u: ["실행 유효성 false — 인계 0"] for u in pa}, []
    reasons = invalid(state)
    run_a.update(ok=not reasons, validity={"valid": not reasons, "reasons": reasons}, handoff={"units": sorted(ready), "excluded": out}, store_publish=clone(end["store_publish"]))
    meta["child_result"] = {"ok": not reasons, "stop": None, "kind": None, "valid": not reasons, "reasons": list(reasons), "record_state": run_a["record"]["state"]}
    meta["child"]["rc"] = 2 if reasons else 0
    meta["postcheck"]["run_files"] = list(run_a["record"]["names"])
    meta["stage"]["terms"].update(child_ok=not reasons, rc_0=not reasons)
    meta["check4"].update(bytes=seen_after, ok=seen_after <= LIMITS["disk_new"])
    meta["stage"]["terms"]["check4_ok"] = meta["check4"]["ok"]
    meta["stage"]["complete"] = meta["handoff_allowed"] = all(meta["stage"]["terms"].values())
    return {"STORE_A": s, "ROWS_A": {"rows": clone(rows), "n_rows": len(rows), "order": "STORE_A.phase_a 의 unit 순 · 행 순 (원행 그대로 — 고치지 않는다)"}, "SUPERVISOR_A": lines, "HEADER": h,
            "IDENTITY": ident, "COUNTS": cnt, "ROW_INTEGRITY_A": ri, "WARNINGS": warn, "RULE_A": rule, "RESOURCES": res, "OPERATION": op, "END_RECORD": end,
            "RUN_A": run_a, "META": meta, "PRECHECK": precheck}


def phase_a_summary(rows):
    """reil_c4_h.py:903 의 글."""
    valid = sorted((r for r in rows if r["witness"] == "valid"), key=lambda r: (r["value"], r["run_id"]))
    per_seed = {}
    for k in (0, 1):
        vs = [r["value"] for r in valid if r["seed"] == k]
        per_seed[str(k)] = min(vs) if vs else None
    top = valid[0] if valid else None
    return {"n_rows": len(rows), "expected": 128, "complete": len(rows) == 128, "n_valid": len(valid), "unfit": not valid, "J0": top["value"] if top else None,
            "x_hat": top["x"] if top else None, "argmin_run_id": top["run_id"] if top else None, "per_seed_min": per_seed,
            "invalid_by_reason": dict(Counter(r["witness"].split(":", 1)[1] for r in rows if r["witness"].startswith("invalid:"))),
            "termination_counts": dict(Counter(r["termination"] for r in rows)), "ranked_run_ids": [r["run_id"] for r in valid]}


def resealed(doc):
    """옛 봉인의 sha256 과 폴더 이름을 후보 봉인의 것으로 — 새 봉인으로 도는 실행의 HEADER · IDENTITY · launcher 기록은 이 자리들이 바뀐다."""
    text = json.dumps(doc, ensure_ascii=False)
    old = "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
    assert old in text
    return json.loads(text.replace(old, PIN["seal"]).replace("reil_c6_rebuild_20261124", "reil_c6_opts2_20261223"))


BLANK = {k: v for k, v in REAL.items() if k not in ("STORE_A", "RULE_A", "OPERATION")}
BLANK.update({n: resealed(REAL[n]) for n in ("HEADER", "IDENTITY", "META", "PRECHECK")})
BLANK.update(STORE_A={"schema": "reil-c4a-store-a-v2", "options": META}, RULE_A={"note": REAL["RULE_A"]["note"]}, OPERATION={},
             END_RECORD=dict(REAL["END_RECORD"], schema="reil-c4a-end-record-v2", options=META, options_error=None))
BLANK["META"]["child"]["wait_s"] = None
BLANK["HEADER"].update(maxfev=MAXFEV, options=dict(META, maxfev=MAXFEV), prepare_elapsed_s=None)
BLANK["RUN_A"] = dict(REAL["RUN_A"], record=dict(REAL["RUN_A"]["record"], final_snapshot=None))
BLANK["HEADER"]["identity"].update(options_generation=GEN, full_c6_check="NOT_RUN")
BLANK["HEADER"]["implementation_basis"]["opts_path"] = BASIS["opts_path"]


def waves_zero():
    """준비가 마감을 넘겨 한 wave 도 부르지 않은 실행 (유효하지 않다 — 계획한 unit 이 저장된 기록에 없다)."""
    HEARD.clear()
    return on_disk(books(TABLE[0], {}, {}, [], [], [], BLANK, deadlines(late=True), HASHES, shown=CELLS))


# ================================================================ 5. 정상 기록 — 앞의 일곱은 요청서 §6-1 의 폴더 시험에도 쓴다
AFTER1 = {"rho|A0|2": PRE}
ALL_RHO = {f"rho|A0|{i}": PRE for i in range(3)}
PT = 1029                                                             # `stopped` 에서 부분 기록을 돌려받은 작업 — 둘째 ρ wave 의 run 5 (예측의 넷째 좌표가 정확히 1.0)
SHORT = 62.7341                                                       # 마지막 wave 를 부를 때 남은 시간 — 60 s 를 갓 넘긴 것


def halt(stop=nothing_else, partials=(), **kw):
    """둘째 ρ wave 에서 다섯 작업을 끝내고 네 작업자가 다음 작업 (1029–1032) 을 하던 때 멈춘 실행."""
    return folder(AFTER1, 2, stop, partials, **kw)


def sizes_of(rec):
    """그 기록이 잰 산출의 크기 — (wave, 표본의 차례) · (wave, "p6") · 끝 기록을 쓰기 전 "before" (글에는 상한을 넘었을 때만 적힌다) · 쓴 뒤 "after" · launcher "check4"."""
    called = [(ln, o["resources"]["p6"]) for ln, o in zip(rec["SUPERVISOR_A"], rec["OPERATION"]["waves"]) if ln["supervise_called"]]
    out = {(ln["wave"], i): x["value"][0] for ln, _ in called for i, x in enumerate(ln["samples"]["disk"]) if x["value"] is not None}
    n = rec["RUN_A"]["record"]["output_bytes_after"]
    return {**out, **{(ln["wave"], "p6"): p6["new"] for ln, p6 in called if p6}, "before": n - SIZES["END_RECORD.json"], "after": n, "check4": rec["META"]["check4"]["bytes"]}


def filled(where, over, make=folder, **kw):
    """증거 폴더가 처음부터 거의 차 있어, `where` 를 잴 때 상한을 over 바이트 넘는 실행. 얼마나 느는지는 끝난 행의 수로 정해지므로, 한 번 지어 보고 처음의 크기를 정한다."""
    size = sizes_of(make(**kw))[(WAVE(where[0] - 1) + 1, where[1]) if type(where) is tuple else where]
    return make(**kw, first=LOOP.FIRST_SIZE + LIMITS["disk_new"] + over - size)


def rows_of(rec):
    return [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs], rec["ROWS_A"]["rows"]


def on_row(rec, tid, fn, files=2):
    for rs in rows_of(rec)[:files]:
        fn(next(r for r in rs if r["task_id"] == ID(tid)))


def entry(rec, tid):
    return next(e for ln in rec["SUPERVISOR_A"] for e in ln.get("structural") or [] if e["task_id"] == ID(tid))


def on_part(rec, tid, fn, places=3):
    """부분 기록의 세 사본 — STORE_A 의 행 · ROWS_A 의 행 · 감시 줄의 항목."""
    for rs in rows_of(rec)[:places]:
        fn(next(r for r in rs if r["task_id"] == ID(tid))["structural_partial"])
    if places == 3:
        fn(entry(rec, tid)["partial"])


def partial_of_a_task_that_never_began(rec):
    """시작하지 않은 작업의 행 두 사본과 감시 줄에 돌려받은 부분 기록이 있다고 적는다."""
    one, tid = entry(rec, PT), ID(1151)
    for rs in rows_of(rec):
        next(r for r in rs if r["task_id"] == tid)["structural_partial"] = clone(one["partial"])
    rec["SUPERVISOR_A"][-1]["structural"].append(dict(clone(one), task_id=tid))


def no_witness(row):
    """J_D 의 행이 모두 util 의 오류로 끝난다 — 처음 아홉 평가를 함께하는 J_V 의 행은 돌아왔으므로 그 뒤의 평가에서 난 오류다."""
    return lambda r: solver_error(r, 12) if r["unit"] == AT(f"J_D|A0|{row}") else None


def zero_value(r):
    if r["unit"] == AT("J_D|A0|0") and r["run_id"] == 0:
        r.update(value=0.0, fun=0.0)


def never_called(region, ids):
    """최적화기가 `fun` 을 부르기 전에 낸 오류 — 거기까지는 상자 · 제약 · 시작점만 보므로, 그 영역과 run 의 행이 모두 같은 오류로 끝난다."""
    return lambda r: solver_error(r, 0) if r["region"] == AT(f"J_V|{region}|0").split("|")[1] and r["run_id"] in ids else None


def failed_early_together(r):
    """처음 아홉 평가 안에서 난 util 의 오류 — 자료 행 · 상자 · run 이 같은 J_V · J_D · ρ 의 행 셋이 같은 평가에서 같은 오류로 끝난다 (2026-12-08 에는 그런 묶음이 946)."""
    if beside(r, "J_V|A0|1") and r["run_id"] == 7:
        solver_error(r, 4)


def failed_early_by_the_optimizer(r):
    """그 셋이 넷째 평가를 마친 뒤, 다섯째를 시작하기 전에 최적화기 자신의 오류로 끝났다."""
    failed_early_together(r)
    if beside(r, "J_V|A0|1") and r["run_id"] == 7:
        its_own_error(r)


def during(n, make, tid=1031):
    """멈출 때 그 작업은 n 째 평가를 하던 중이었다."""
    return lambda: changed_after(make(), lambda rec: on_row(rec, tid, lambda r: r.update(n_eval_observed=f"≥ {n} · 미확인")))


def failed_early_before_its_warnings(r):
    """그 셋이 끊긴 평가의 경고를 내기 전에 끝났다 — 같은 평가라 경고의 수도 같다."""
    failed_early_together(r)
    if beside(r, "J_V|A0|1") and r["run_id"] == 7:
        r.update(heard(3))


def its_own_error(r):
    """그 행의 오류를 최적화기 자신이 낸 것으로 — 첫 모형을 세우던 자리다 (cobyqa/models.py:705–710). `fun` 도 util 도 지나지 않았다."""
    r["error"].update(origin="optimizer", message="합성", traceback=["_minimize.py:772:minimize", "_cobyqa_py.py:72:_minimize_cobyqa", "main.py:526:minimize", "framework.py:58:__init__", "models.py:706:__init__", "models.py:292:__init__"])


IN_THE_OPTIMIZER = ["reil_c4_h.py:840:_run_local", "_minimize.py:772:minimize", "_cobyqa_py.py:72:_minimize_cobyqa", "main.py:605:minimize"]      # 반복을 하던 최적화기 자신의 오류가 지나온 자리


def failed_later_in_their_own_ways(r):
    """자료 행 · 상자 · run 이 같은 셋이 아홉째 평가부터는 저마다 다르게 끝난다 — 거기서부터 최적화기는 목적함수의 값을 보므로 가는 길이 갈린다. ρ 는 아홉째를 마친 바로 뒤에 최적화기 자신의 오류로 끝난다."""
    if beside(r, "J_V|A0|1") and r["run_id"] == 7:
        solver_error(r, {"J_V": 50, "J_D": 60, "rho": POINTS}[r["objective"]])
        if r["objective"] == "rho":
            while_iterating(r)


def while_iterating(r):
    """그 행의 오류를 반복을 하던 최적화기 자신이 낸 것으로."""
    r["error"].update(origin="optimizer", message="합성", traceback=list(IN_THE_OPTIMIZER))


def all_three(fn):
    """자료 행 · 상자 · run 이 같은 J_V · J_D · ρ 의 행 셋이 함께 겪은 일."""
    def f(r):
        if beside(r, "J_V|A0|1") and r["run_id"] == 7:
            fn(r)
    return f


def in_linear_algebra(r, n, own=None):
    """n 째 평가에서 util 이 (own 이 있으면 평가를 n 번 마친 뒤 최적화기 자신이) 낸 선형 계산 오류로 끝난 행."""
    solver_error(r, n)
    if own:
        own(r)
    r["error"].update(type="LinAlgError")


def failures_in_linear_algebra(r):
    """선형 계산 오류가 행에 남는 꼴 셋 — 첫 평가가 실패해 새로 평가한 시작점에서 또 실패한 것 (자료 행 · 상자 · run 이 같은 셋이 함께 겪는다) · 열째 평가에서 난 것 · 아홉째를 마친 뒤 반복을 하던 최적화기 자신의 것."""
    all_three(lambda r: in_linear_algebra(r, 2))(r)
    if beside(r, "J_V|A0|1") and (r["objective"], r["run_id"]) in (("J_V", 8), ("J_D", 9)):
        in_linear_algebra(r, *((POINTS + 1,) if r["run_id"] == 8 else (POINTS, while_iterating)))


def lost_before_they_failed(r):
    """오류로 끝난 행이 그 앞에서 유한하지 않은 값을 만났다. run 7 의 셋은 넷째 평가에서 함께 끝났고, 앞의 세 점 가운데 하나는 J_V 가, 다른 하나는 J_D 가, ρ 는 그 둘이 모두 유한하지 않았다. run 8 과 9 는 아홉 점에서 모두 J_V 가
    유한하지 않았다 — 값이 없던 J_V 와 ρ 의 행은 같은 길을 걸으므로 함께 끝난다: run 8 에서는 아홉째를 마친 바로 뒤 최적화기 자신의 오류로, run 9 에서는 열째 평가 안에서. J_D 의 행은 돌아왔다."""
    all_three(lambda r: (solver_error(r, 4), r.update(n_nonfinite=1 + (r["objective"] == "rho"))))(r)
    if beside(r, "J_V|A0|1") and r["run_id"] in (8, 9) and r["objective"] != "J_D":
        solver_error(r, r["run_id"] + 1)
        r.update(n_nonfinite=POINTS)
        if r["run_id"] == 8:
            while_iterating(r)


def optimizer_failed_after_the_ninth(r):
    """아홉 평가를 마친 뒤 최적화기 자신이 낸 오류 — 거기서부터는 목적함수의 값을 보므로, 같은 아홉 점을 평가한 다른 목적함수의 행은 겪지 않는다."""
    if r["task_id"] == ID(391):
        solver_error(r, POINTS)
        its_own_error(r)


def ended_by_its_error(q):
    """작업 하나의 오류를 적은 바로 뒤 우리 코드가 멈춘 부분 기록 — 돌려받은 것이 없어 그 칸들은 있지만 모두 None 이다 (reil_c4_h.py:860–863)."""
    q.update({k: clone(SHAPE["error"][k]) for k in (*GIVEN, *RETURNED[-2:], *ASSESSED, "witness")})


IN_THE_SOLVER = dict(SHORT_OF_MEMORY, origin="optimizer", traceback=IN_THE_OPTIMIZER)      # 최적화기 안에서 난 전체 중지 (메모리가 모자람)
WHILE_COPYING = dict(STOP_ERROR, stage="reeval", traceback=["reil_c4_h.py:781:_assess", "copy.py:146:deepcopy", "copy.py:231:_deepcopy_dict"])      # 우리 코드가 부른 표준 라이브러리 안에서 난 것 — 난 곳은 ours 인데 맨 안쪽 줄은 우리 파일이 아니다
IN_UTIL = dict(SHORT_OF_MEMORY, origin="util", traceback=clone(SHAPE["error"]["error"]["traceback"]))      # util 안에서 난 전체 중지
CORNER = [1.1, 0.5, 0.5, 0.4999]                                       # 영역 A0 의 꼭짓점 하나 — 상자의 끝 셋과 간격 제약이 정한다 (2026-12-08 에 J_D|A0|4 의 세 행이 여기서 끝났다)


def at_the_corner(ids, x=CORNER, unit="J_D|A0|1"):
    """시작점이 다른 행들이 꼭짓점 하나에서 끝난다 — 네 좌표를 제약이 모두 정하므로 돌려준 점이 비트까지 같다."""
    def f(r):
        if r["unit"] == AT(unit) and r["run_id"] in ids:
            at_point(r, x)
            r.update(value=3.0, fun=3.0)
    return f


def one_place_other_counts(r):
    """시작점이 다른 여덟 행이 한 점에서 끝났고 반복 수만 저마다 다르다."""
    one_place(range(20, 28))(r)
    if r["unit"] == AT("J_V|A0|1") and 20 <= r["run_id"] < 28:
        r["nit"] += r["run_id"] - 20


def cut_before_its_warnings(r):
    """util 의 오류로 끊긴 마지막 평가는 경고를 내기 전에 끝났을 수 있다 — 그 행의 경고는 그 평가를 뺀 수의 몫이다."""
    if r["task_id"] == ID(391):
        solver_error(r, 12)
        r["warnings_n_total"] -= 16


def one_place(ids, unit="J_V|A0|1"):
    """시작점이 다른 행 몇이 비트까지 같은 결과로 끝난다."""
    def f(r):
        if r["unit"] == AT(unit) and r["run_id"] in ids:
            at_point(r, [SHAPE["one"]["x"][0] + 1e-6 * min(ids), *r["x"][1:]])
            r.update(fun=1.0 + min(ids) / 1000, value=1.0 + min(ids) / 1000)
    return f


def held_back(s, begin=11.0, held=4.6, stop=15.3):
    """작업자 하나의 통지를 보내는 실이 5 s 가 못 되게 멎은 사이에 메모리로 멈춘다 — 그 작업자의 일은 기록에 남지 않지만, 다른 통지를 다 읽은 때에서 5 s 앞부터의 것뿐이다."""
    tid = next(x["task_id"] for x in s.tasks if x["worker"] == 2 and s.begins[x["task_id"]] >= begin)
    return {"late": {tid: held}, "rss": after(stop, (LIMITS["rss"] + 4096, 0.00031, None))}


def rule_failed_twice(s):
    """비용 규칙 안에서 메모리가 모자랐는데, 그 까닭을 적던 자리에서 또 모자람 (reil_c4a_run.py:836–841) — 부른 수만 오르고, tick 도 까닭의 글도 없이 예외가 감시까지 올라간다."""
    return {"rule": after(s.at - s.t0, ("twice", "MemoryError", ""))}


def told_a_slow_unit_then_failed_twice(s):
    """그 부름이 900 s 를 넘긴 unit 의 까닭을 적은 뒤의 일이다 (:812–827) — unit 의 까닭은 남고 그 tick 은 없다."""
    k = len(s.run({})[4].ticks) - 1
    return {"rule": lambda i, now: ("twice late", "MemoryError", "") if i == k else None}


def closed_then_failed_twice(s):
    """그 부름이 첫 unit 을 닫은 뒤의 일이다 — 닫힌 때는 남고 그때의 tick 은 없다."""
    return {"rule": lambda i, now: ("twice late", "MemoryError", "") if i == first_closing(s) else None}


def first_closing(s):
    """아무 일도 없었으면 규칙이 첫 unit 을 닫았을 부름의 번호."""
    if "closing" not in vars(s):
        rule = s.run({})[4]
        s.closing = [t[0] for t in rule.ticks].index(min(rule.closed.values()))
    return s.closing


def by_the_end(s):
    """작업자를 끝을 알린 차례로 → [(작업자, 그때)]."""
    return sorted(((int(w), x["t"]) for w, x in s.run({})[0]["worker_end"].items()), key=lambda v: v[1])


def one_more_word(s):
    """맨 나중에 끝을 알린 작업자가, 그 말을 큐의 버퍼에 넣은 바로 그 줄에서 메모리가 모자라 번호 없는 사건을 하나 더 보낸다 (reil_c4_monitor.py:187–190). 감시는 넷의 끝을 다 읽고 큐를 비우다가 그것을 읽고,
    까닭으로 보지 않는다 (:336–342) — wave 는 중지 없이 끝난다."""
    return {"again": {by_the_end(s)[-1][0]: WORKER_EVENT}}


def one_more_word_before_the_last_end(s):
    """셋째로 끝을 알린 작업자가 하나 더 말했고, 감시가 그것을 읽기 앞에 넷째도 끝을 알렸다 — 멈춘 wave 인데 끝이 넷이고 사건이 하나다."""
    *_, (third, at), (last, _) = by_the_end(s)
    return {"again": {third: WORKER_EVENT}, "until": {[x["task_id"] for x in s.tasks if x["worker"] == last][-1]: at + 0.00002}}


def misjudged(at):
    """작업 at 의 완료를 처음 판정하던 부름에서 메모리가 모자람 — 예외가 글로 바뀌어 그 행이 형식 오류로 세어지고, 규칙은 그 까닭으로 멈춘다 (reil_c4a_run.py:318–321 · :858–870). 행은 멀쩡하다."""
    return lambda s: {"rule": after(s.run({})[3][ID(at)]["t_end"] - s.t0, ("misjudged", None, None))}


def judged_again(*tids):
    """이미 센 완료 — 새 완료가 들어오지 않은 부름에서, 앞의 판정을 다시 쓰려고 원값을 견주다 난 예외가 삼켜져 (reil_c4a_run.py:329–333) 다시 판정하고, 그 판정에서도 메모리가 모자라 형식 오류로 센다 (:784–792)."""
    def f(s):
        rule, again = s.run({})[4], [ID(t) for t in tids]
        last = max(map(rule.order.index, again))
        i = next(i for i in range(1, len(rule.calls)) if rule.calls[i][2] == rule.calls[i - 1][2] > last)
        return {"rule": lambda k, now: ("misjudged", again, None) if k == i else None}
    return f


def bounds_refused(r):
    """`fun` 을 부르기 앞에 SciPy 가 상자를 시작점에 맞추다가 메모리가 모자람 — SciPy 는 거기서 난 예외를 종류와 상관없이 ValueError 로 바꾸므로 (scipy/optimize/_minimize.py:1113–1117) 전체를 멈추지 않고
    그 행만 최적화 오류로 적힌다 (reil_c4_h.py:672–676 · :842–853)."""
    solver_error(r, 0)
    r["error"].update(type="ValueError", message="The number of bounds is not compatible with the length of `x0`.",
                      traceback=["reil_c4_h.py:840:_run_local", "_minimize.py:705:minimize", "_minimize.py:1117:_validate_bounds"])


def largest_sample_unread(rec):
    """첫 wave 의 디스크 표본을 요약하면서 가장 큰 값을 실수로 바꾸다가 메모리가 모자람 — '수가 아니다' 로 읽혀 요약에서만 빠진다 (reil_c4a_run.py:172–179 · :942–951). 요약은 한 번 만들어 두 파일에 적는다."""
    *_, second, largest = sorted(x["value"][0] for x in LINE(rec, 0)["samples"]["disk"] if x["value"] is not None)
    assert second < largest
    for name in ("OPERATION", "RESOURCES"):
        rec[name]["waves"][WAVE(0)]["resources"].update(disk_new_max=second)


def last_word_unread(s):
    """감시가 메모리를 재는 사이에 맨 먼저 일을 마친 작업자가 끝을 알리고 나갔다. 감시는 그 작업자가 끝난 것을 보고 큐를 비우는데, 거기서 메모리가 모자라 한 글도 읽지 못했다 — 말없이 끝났다고 적고 멈추며, 그 끝은
    마지막에 큐를 비울 때 읽는다 (reil_c4_monitor.py:270–271 · :293–300 · :360)."""
    at = by_the_end(s)[0][1] - s.t0
    for back in (0.06, 0.03, 0.12, 0.25):                              # 표본을 재는 차례에 맞는 앞섬 하나를 고른다
        cause = {"rss": lambda k, now: (880000000, back + 0.03, None) if at - back <= now <= at - back / 2 else None, "deaf": (0, 0)}
        ln = s.run(cause)[0]
        if any(ln["global_stop"] == LOOP.dead_text(w, code) for w, code in ln["exitcodes"].items() if w in ln["worker_end"]):
            return cause
    raise AssertionError("그런 때가 없다")


def uncompared(unit, where=("END_RECORD", "RUN_A")):
    """인계를 정하면서 이 unit 의 완료를 견주다가 메모리가 모자람 (reil_c4a_run.py:1563–1568). 실행기는 인계를 끝 기록을 쓰기 앞 (:1895) 과 뒤 (:1925) 에 따로 정하므로 한쪽만일 수도 있다."""
    def f(rec):
        for ho in (rec[name]["handoff"] for name in where):
            if AT(unit) in ho["units"]:
                ho["units"].remove(AT(unit))
                ho["excluded"][AT(unit)] = [UNCOMPARED]
            else:
                ho["excluded"][AT(unit)] = [UNCOMPARED if v.startswith("미완 — ") else v for v in ho["excluded"][AT(unit)]]
    return f


def typed(rec):
    """멈춘 (또는 시작하지 않은) 까닭에 넣을 첫 수를 글로 바꾸다가 메모리가 모자람 — 그 수 대신 형의 이름이 적힌다, 적힌 곳마다 (reil_c4a_run.py:199–203)."""
    ln = rec["SUPERVISOR_A"][-1]
    said = ln["global_stop"] if ln["supervise_called"] else ln["reason"]
    reword(said, re.sub("[0-9]+[.][0-9]{3}(?![0-9])", LOOP.TYPED, said, count=1))(rec)


def named_like(name, key="error"):
    """그 행의 오류 (또는 라벨의 오류) 가, 전체를 멈추는 예외와 이름만 같은 다른 종류였다."""
    def f(r):
        solver_error(r, 12) if key == "error" else label_failed(r)
        r[key].update(type=name)
    return f


def closed_then_broke(s):
    """규칙이 첫 unit 을 닫은 바로 그 바퀴에서 메모리가 모자람 — 닫힌 때는 남고 그 tick 에는 예외만 적힌다 (reil_c4a_run.py:805–806 · :881 · :885 · :836–845)."""
    return {"rule": lambda i, now: ("late", "MemoryError", "") if i == first_closing(s) else None}


def in_the_first(scene, **kw):
    """첫 wave 에서 그 일이 일어나고 끝까지 돈 실행."""
    return folder(happens={0: scene}, **kw)


def two_units_whole(stop):
    """첫 wave 에서 앞의 두 unit 이 끝난 뒤, 네 작업자가 다음 작업을 하던 때 멈춘 실행."""
    return folder(ALL_RHO, 0, stop, done_first=300)


def one_unit_left(stop):
    """첫 wave 의 마지막 네 작업만 남은 채 측정 마감에 멈춘 실행 — 남은 것이 넷이라 비용의 투영은 마감의 0.4 s 앞까지 한도 안이다."""
    return folder(ALL_RHO, 0, stop, done_first=(FIRST_WAVE() - 1,) * 4, rest=300.3341, wall=quick)


def FIRST_WAVE():
    """첫 wave 에서 작업자 하나가 하는 작업의 수."""
    return 32 * sum(not u.startswith(("rho|", "J_Vs|")) for u in TABLE[0])


def task_at(s, left):
    """작업자 0 이 하는 작업 가운데 끝에서 left 째."""
    return [x["task_id"] for x in s.tasks if x["worker"] == 0][-left]


def rested_then_held_back(s, gap=0.9, late=4.9, stop=5.7):
    """작업자 하나가 앞의 작업을 끝내고 gap 초 쉰 뒤에 보낸 시작 통지가 late 초 갇혀 있는 사이에 메모리로 멈춘다 — 쉰 것도 갇힌 것도 따로 둔 두 한도 (1 s · 5 s) 안이다."""
    tid = next(x["task_id"] for x in s.tasks if x["worker"] == 2 and s.begins[x["task_id"]] >= 9.0)
    return {"gap": {tid: gap}, "late": {tid: late}, "rss": after(s.begins[tid] + stop, (LIMITS["rss"] + 4096, 0.00031, None))}


def fell_at_the_exit(s):
    """마지막 말을 하고 0.01 s 뒤, 끝나는 길에 넘어진 작업자."""
    return {"died": {2: (s.run({})[0]["worker_end"]["2"]["t"] + 0.01, -11)}}


def written_too(n):
    """그 wave 의 한가운데에서 행과 무관하게 n 바이트가 더 (음수면 덜) 적힌다."""
    return lambda s: {"others": ((s.t0 + (s.at - s.t0) * 0.5, n, True),)}


def counted_twice(s):
    """마지막 작업이 20 s 를 도는 조용한 사이의 디스크 표본 하나에서, 바깥 단계 실행기의 감시 파일이 임시 이름과 제 이름으로 두 번 세어진다 (evidence/reil_c4a_20261208/00_outer.py 의 publish)."""
    tid = s.tasks[-1]["task_id"]
    begin = s.t0 + s.begins[tid]
    return {"until": {tid: begin + 20.0}, "others": ((begin + 6.0, LOOP.WATCH_BYTES, False), (begin + 11.5, -LOOP.WATCH_BYTES, False))}


def one_row(change, unit="J_V|A0|0", run=5):
    return lambda r: change(r) and None if (r["unit"], r["run_id"]) == (AT(unit), run) else None


def other_text(r):
    r.update(warnings=sorted([*r["warnings"], "RuntimeWarning: overflow encountered in exp"]), warnings_n_distinct=4)


def label_failed(r):
    """행은 다 돌았는데 두 라벨을 세다가 util 이 오류를 냈다 — 라벨은 '미확인' 이고 나머지 결과는 그대로다 (reil_c4_h.py:795–800)."""
    e = SHAPE["error"]["error"]
    r.update(n_out_PE="미확인", n_out_NE="미확인", label_error=dict(clone(e), stage="label", traceback=[*came_by("label", 1), *e["traceback"][1:]]))


def without_labels(r):
    """라벨이 '미확인' 인 행 둘 — 하나는 라벨 함수가 오류를 냈고, 하나는 세어 볼 구간이 비어 오류 없이 그렇게 적었다 (reil_c5_pilot.py:264)."""
    if (r["unit"], r["run_id"]) == (AT("rho|A0|0"), 3):
        label_failed(r)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|1"), 7):
        r.update(n_out_PE="미확인", n_out_NE="미확인")


def failed_again_on_an_edge(r):
    """돌려준 점이 끝자리가 갈리는 좌표에 있고, 최적화 때는 값을 얻은 그 자리의 재평가만 실패했다."""
    at_point(r, [0.6000000000000001, *r["x"][1:]])
    not_reevaluated(r)


def lost(*notices):
    """큐가 그 글들을 잃었다 — 작업자의 보내는 가닥은 글 하나를 싸다가 오류가 나면 그 글만 버리고 이어 간다. 작업자도 감시도 모르고, stderr 에 추적 글만 남는다."""
    return lambda s: {"lose": {(kind, key if type(key) is str else s.tasks[key]["task_id"]) for kind, key in notices}}


def lost_while_piled_up(s):
    """감시가 쉬지 않고 하나씩 읽는 사이에, 작업자의 시작과 앞의 작업 넷이 돌아왔다는 통지를 큐가 잃었다."""
    return dict(piled_up(s), lose={*(("worker_start", str(w)) for w in range(4)), *(("returned", x["task_id"]) for x in s.tasks[:8])})


def silent(s):
    """작업자 하나가 통지를 보내는 가닥을 띄우지 못해, 한 마디도 보내지 못하고 종료 코드 0 으로 끝났다 (multiprocessing/queues.py 의 `_start_thread` — 첫 글에서 난 예외를 알리려던 둘째 글도 가닥이 없어 나가지 않는다)."""
    return {"died": {1: (s.t0 + 0.009, 0)}}


def died_before_the_next_task(s):
    """작업자 하나가 두 작업 사이에 죽었고, 그 작업자의 시작 통지는 큐가 잃었다."""
    return {"died": {1: (s.t0 + s.begins[s.busy[1]] - 0.00005, -9)}, "lose": {("worker_start", "1")}}


def and_lost(cause, *notices):
    """그 일에 더해 큐가 그 글들을 잃었다."""
    return lambda s: {**cause(s), **lost(*notices)(s)}


def deadline_with_a_lost_row(s):
    """네 작업자가 마감을 보았는데, 그 가운데 하나의 마지막 완료 통지를 큐가 잃었다."""
    return dict(all_see_the_deadline(s), lose={("done", s.busy[1])})


def born_at(s, at, w=2):
    """작업자 w 가 그 시각 (wave 의 시작부터) 에 시작을 알리게 하는 늦음."""
    return {w: at - (LOOP.crew(s.tasks, s.t0, s.t0 + s.left, s.k + 1, s.row_of, s.base)[w][3][0][3]["t"] - s.t0)}


def born_after_the_stop(s):
    """작업자 하나가 늦게 떠서, 멈춘 바로 뒤에 시작을 알리고 곧 끝을 알렸다 — 작업은 하나도 하지 않았다. 시작 통지는 큐가 잃었다."""
    stop = s.run(dict(memory(s), born={2: 99.0}))[1]
    return dict(memory(s), born=born_at(s, stop - s.t0 + 0.0001), grace=0.0009, lose={("worker_start", "2")})


def deadline_with_a_lost_task(s):
    """네 작업자가 마감을 보았는데, 그 가운데 하나의 짧은 마지막 작업은 시작과 완료의 통지를 모두 큐가 잃었다."""
    c, mine = all_see_the_deadline(s), [x["task_id"] for x in s.tasks if x["worker"] == 1]
    before, last = s.busy[1], mine[mine.index(s.busy[1]) + 1]
    return dict(c, until={**c["until"], before: c["until"][before] - 0.4, last: c["until"][before]}, lose={("start", last), ("returned", last), ("done", last)})


def last_row_lost_after_the_stop(s):
    """멈춘 바로 뒤에 작업 하나가 끝났고 그 작업자는 끝을 알렸는데, 완료 통지는 큐가 잃었다."""
    return dict(one_finishes_after(memory)(s), lose={("done", s.busy[2])})


def broke_at_the_end(s):
    """네 작업자가 마감을 보았고, 그 가운데 하나는 끝을 알리려다가 예외가 나 번호 없는 사건을 보냈다 (reil_c4_monitor.py:169–171 · :187–190)."""
    return dict(all_see_the_deadline(s), broke={0: (None, dict(WORKER_EVENT, type="MemoryError", message=""))})


def short_before_the_first_warning(rec):
    """첫 평가의 첫 경고를 세고 저장하기 앞에서 메모리가 모자랐다 (reil_c4_h.py:1053–1072)."""
    on_part(rec, PT, lambda q: q.update(warnings=[], warnings_n_total=1, warnings_n_distinct=0))


def short_while_filling(q):
    """오류를 받은 행에 열여섯 칸을 채우던 중, 표가 커지는 마지막 칸에서 메모리가 모자랐다 (reil_c4_h.py:860–863)."""
    ended_by_its_error(q)
    del q["n_out_NE"]


EARLY = 389                                                            # 첫 wave 의 작업 — J_V 의 run 5. 같은 아홉 점을 평가하는 J_D 의 행은 아직 시작하지 않았다


def failed_in_linear_algebra(rec, n=5, tid=EARLY, **more):
    """n 째 평가 (처음 아홉 안) 에서 util 이 선형 계산 오류를 냈다 — 최적화기가 제 오류로 받아 '선형 계산 오류' 로 돌아오고, 실행은 분류하지 못한 끝으로 멈춘다 (cobyqa/main.py:525–576 · reil_c4_h.py:868–872).
    끊긴 평가는 경고 열여섯 가운데 다섯만 냈다 — 그래서 총수가 평가 수로 나누어떨어지지 않는다. 같은 점을 평가하는 다른 행도 같은 오류를 만나므로, 그런 행이 거기를 지나기 앞에서만 날 수 있다."""
    on_part(rec, tid, lambda q: q.update(heard(n), warnings_n_total=heard(n - 1)["warnings_n_total"] + 5, status=NO_SOLUTION[0], message=NO_SOLUTION[1], n_eval=n, nfev=n - 1, nit=0, x=list(q["x_base"]), **more))
    reword(f"status 0 · {ENDED[0][1]}", f"status {NO_SOLUTION[0]} · {NO_SOLUTION[1]}")(rec)


FIRST = 3                                                              # 첫 wave 의 작업 — J_V 의 run 3. 시작점을 축척했다가 되돌린 것이 적힌 시작점과 마지막 자리에서 다르다
FOURTH = 1048                                                          # 둘째 ρ wave 의 run 24 — 처음 아홉 점 가운데 간격 제약을 지킨 것이 넷째부터다


def failed_in_the_first_evaluation(rec, tid=FIRST):
    """그 오류가 첫 평가에서 났다 — 평가한 점이 하나도 없어, 최적화기는 옮기기 앞의 시작점을 새로 평가해 돌려준다. 거기서도 값이 없었다."""
    failed_in_linear_algebra(rec, 2, tid, n_nonfinite=1, fun=float("nan"))
    on_part(rec, tid, lambda q: q.update(x=unmoved(q["x0"], *box_of(q["region"]))))


def not_finite_on_an_edge(r):
    """돌려준 점이 끝자리가 갈리는 좌표에 있는 행 둘 — 하나는 다시 계산한 값만, 하나는 최적화기가 적은 값만 유한하지 않다."""
    if (r["unit"], r["run_id"]) == (AT("rho|A0|1"), 5):                # 같은 아홉 점에서 J_V 가 유한하지 않았다
        r["n_nonfinite"] = POINTS
    if r["unit"] == AT("J_V|A0|1") and r["run_id"] in (3, 5):
        if r["run_id"] == 5:
            out_of_budget(r)
        at_point(r, [0.6000000000000001, r["x"][1] + 1e-6 * r["run_id"], *r["x"][2:]])
        r.update({"value": float("nan"), "witness": "invalid:NONFINITE"} if r["run_id"] == 3 else {"fun": float("nan"), "n_nonfinite": MAXFEV // 2})


def pairs(r, start=20):
    """시작점이 다른 행이 둘씩 네 점에 모여 비트까지 같은 결과로 끝난다."""
    k = (r["run_id"] - start) // 2
    if r["unit"] == AT("J_V|A0|1") and 0 <= k < SAME_ENDS // 2:
        at_point(r, [SHAPE["one"]["x"][0] + 1e-6 * (start + k), *r["x"][1:]])
        r.update(fun=1.0 + (start + k) / 1000, value=1.0 + (start + k) / 1000)


def waited_longer(rec, by):
    """launcher 가 자식의 끝을 by 초 늦게 알았다."""
    child = rec["META"]["child"]
    child["wait_s"] = round(child["wait_s"] + by, 3)


def slow_precheck(rec, took=320.0):
    """launcher 의 사전 대조가 320 s 걸렸다 — launcher 는 멈추지 않고 자식을 기다리는 한도만 그만큼 줄인다 (reil_c4a_launch.py:1104)."""
    rec["META"]["child"]["timeout_s"] = TIMES["child_wait"] - took


def counted_in_two_ways(rec, by=10 << 20):
    """감시가 다섯 프로세스에서 더한 메모리가, 끝난 뒤 커널이 적은 가장 큰 프로세스의 다섯 배보다 봐주는 만큼에 10 MiB 를 더해 크다."""
    most = max(x["value"] for ln in rec["SUPERVISOR_A"] for x in ln["samples"]["rss"])
    rec["META"]["child_maxrss_kib"] = (most - LEFT_OVER_B - by) // 5120


def no_value(q, lost="J_D", n=MAXFEV // 2):
    """처음 아홉 점이 모두 NaN 이었고 돌려받은 값도 NaN 인 행 — 평가 수를 다 쓰고 끝난다 (값이 유한하지 않으면 '수렴' 이 아니다 — cobyqa/main.py:1447). 돌려받는 점은 `lost_at` 이다. lost = 유한하지 않은 성분 · n = 유한하지 않던 평가의 수:
    나머지에서는 값이 있었지만 그 점들이 모두 돌려받은 점보다 덜 어기지 않아 목록에 들지 못했다 (problem.py:819–873). 한 번도 없었으면 그 행은 보류다 (`never_a_value`)."""
    out_of_budget(q)
    (at_point if never_inside(q) else at_the_same_point)(q, lost_at(q))
    q.update(fun=float("nan"), value=float("nan"), n_nonfinite=n, witness="invalid:NONFINITE")
    if q["components"] is not None:                                   # ρ 의 값은 두 성분 가운데 하나라도 유한하지 않으면 NaN 이다 (reil_c4_h.py:474–480)
        q["components"][lost] = float("nan")


def never(lost="J_D", **change):
    """유한한 값을 하나도 얻지 못한 채 평가 수를 다 쓴 행 — change = 더 고칠 칸."""
    return lambda r: (no_value(r, lost, MAXFEV), r.update(change))


def far_too_large(r):
    """다른 행이 가지 않은 점에서, 어느 배정도 실수의 제곱근보다도 큰 값을 돌려받았다."""
    at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])
    r.update(value=1e200, fun=1e200)


def never_seen_in(unit, beside, run):
    """전체 크기의 기록을 처음부터 다시 짓는다 — 이 run 에서 unit 의 행은 유한한 값을 하나도 얻지 못했고, 같은 아홉을 평가한 beside 의 행은 그 아홉에서만 얻지 못했다. 평가 수가 바뀌므로 비용 규칙의 셈까지 그 행들에서 나오게 한다."""
    change = {unit: never(), beside: no_value}
    return lambda rec: rec.update(folder(units=UNITS, tweak=lambda r: change[r["unit"]](r) and None if r["run_id"] == run and r["unit"] in change else None))


def never_before_the_stop(r):
    """멈춘 wave 에서 먼저 끝난 ρ 의 한 행이 유한한 값을 하나도 얻지 못했다 — 같은 시작점의 J_D 도 처음 아홉 점에서는 얻지 못했다."""
    change = {AT("J_D|A0|1"): no_value, AT("rho|A0|1"): never()}.get(r["unit"])
    if change and r["run_id"] == 4:
        change(r)


def never_saw_a_value(r):
    """run 4 의 시작점에서 자료 행 0 의 J_V 와 ρ, 자료 행 1 의 J_D 와 ρ 가 유한한 값을 하나도 얻지 못했다 — 넷은 같은 길을 걸어 같은 점에서 같은 수로 끝났다. 그런 길은 보간 식이 거의 풀리지 않는다는 표시가 이어질 때만 이만큼 길어지고, 아니면 이 행은 분류하지
    못한 끝으로 끝나 실행 전체가 멈춘다."""
    for d, row in (("J_V", 0), ("J_D", 1)):
        if r["run_id"] == 4 and r["objective"] in (d, "rho") and beside(r, f"{d}|A0|{row}"):
            never(d)(r)


def a_hair_over_the_tolerance(r):
    """돌려준 점이 간격 제약을 1e-12 보다 1.0e-16 만큼 더 어긴 행 — 최적화기가 축척한 좌표에서 잰 것은 1e-12 를 넘지 않아 '수렴' 으로 끝났다 (`HAIR`)."""
    if (r["unit"], r["run_id"]) == ("J_V|A1|0", 1):
        at_point(r, [*r["x"][:2], 1.4999987717290424, 1.4998987717300425])
        r["witness"] = witness_of(r)


def point_of(r, at):
    """그 행의 점 — at 이 정수면 제 처음 아홉 점의 번호 (0 부터), 소수면 그 뒤에 평가한, 간격 제약을 그만큼 어긴 점, None 이면 적힌 점 그대로 (지켰다)."""
    lo, hi = box_of(r["region"])
    return r["x"] if at is None else first_nine(r["x0"], lo, hi)[at][0] if type(at) is int else [*r["x"][:2], landed(0.25, lo[2], hi[2]), landed(0.25 - 1e-4 + at, lo[3], hi[3])]


def came_back(at, value, lost, J_D=2.5):
    """평가 수를 다 쓰고 이 점 (`point_of`) 과 이 값으로 돌아온 행 — 유한하지 않은 평가는 lost 번. ρ 면 value 가 J_V 의 성분이고, 값은 두 성분의 비 가운데 큰 것이다 (분모는 1.0 · 2.0)."""
    def f(r):
        out_of_budget(r)
        (at_the_same_point if type(at) is int else at_point)(r, point_of(r, at))
        got = max(value, J_D / 2.0) if r["objective"] == "rho" and num(value) else value
        r.update(fun=got, value=got, n_nonfinite=lost)
        if r["objective"] == "rho":
            r["components"] = {"J_V": value, "J_D": J_D}
        r["witness"] = witness_of(r)
    return f


def ended_at(at, value, lost):
    """분류하지 못한 끝으로 멈춘 부분 기록 — 이 점과 이 값을 돌려받았고, 유한하지 않은 평가는 lost 번."""
    return lambda q: q.update(x=point_of(q, at), fun=value, n_nonfinite=lost)


def not_reevaluated(r):
    """돌려받은 점을 다시 계산하다가 util 이 오류를 냈다고 적은 행 — 최적화기가 값을 얻은 그 점이라 그럴 수 없다 (거부 경우에만 쓴다)."""
    e = SHAPE["error"]["error"]
    r.update(value=None, components=None, reeval_error=dict(e, stage="reeval", traceback=[*came_by("reeval", 1), *e["traceback"][1:]]), witness="invalid:REEVAL_ERROR", n_out_PE="미확인", n_out_NE="미확인")


def no_point(r):
    """유한하지 않은 점을 돌려받았다고 적은 행 — 최적화기는 상자 안의 점만 돌려준다 (거부 경우에만 쓴다)."""
    no_value(r)
    r.update(x=[float("nan"), *r["x"][1:]], residuals=None, feasibility_class="nonfinite", active=None, n_out_PE="미확인", n_out_NE="미확인")


def other_witnesses(r):
    """돌아온 점이 증인이 되지 못한 완료 행 셋 — 비유한 값 · 간격 제약을 어긴 점 (아홉 점이 모두 어긴 시작점 · 지킨 점 둘의 값이 유한하지 않던 시작점). 다른 까닭은 없다 (`witness_of`). 같은 두 점을 평가한 ρ 의 행에서도 그 값은
    유한하지 않았고, 그 행은 뒤에 성한 점을 찾았다."""
    if (r["unit"], r["run_id"]) == (AT("J_V|A1|0"), 2):
        no_value(r)
    if r["unit"] == AT("J_V|A0|1") and r["run_id"] in (2, 24):         # 간격 제약은 A2 에 없다
        over_the_gap(r)
    if r["run_id"] == 24 and r["unit"] in (AT("J_V|A0|1"), AT("rho|A0|1")):
        r["n_nonfinite"] = 2


def lost_from_the_start(r):
    """첫 평가부터 한 성분이 NaN 이던 시작점 둘. run 4 의 시작점은 간격 제약을 지켜 J_V 와 ρ 가 그 점을 그대로 돌려받았고, run 5 의 것은 어겨서 ρ 는 J_D 가 NaN 인 아홉 점 뒤에 성한 점을 찾았다."""
    if r["row"] == int(AT("J_V|A0|0").split("|")[2]) and r["region"] == "A0":
        if r["run_id"] == 4 and r["objective"] != "J_D":
            no_value(r, "J_V")
        elif r["run_id"] == 5 and r["objective"] == "J_D":
            no_value(r)
        elif r["run_id"] == 5 and r["objective"] == "rho":
            r["n_nonfinite"] = POINTS


# 드물지만 나올 수 있는 결과 — 영역 · run · {목적: `came_back` 의 셋}
RARE_RETURNS = (
    ("A0", 2, {"J_V": (1, 3.25, MAXFEV - 1), "rho": (1, 3.25, 8, 7.5)}),       # J_V 는 둘째 점에서만 유한했다 (첫 점은 무한대). ρ 는 뒤에서 덜 어긴 성한 점을 하나 지난 다음, 그 둘째 점을 다시 평가했다 — 거기서 J_D 의 비가 더 커서 두 행이 본 값은 다르다
    ("A0", 4, {"J_V": (0, 1.004, 0), "rho": (None, 1.3, 0, 2.1)}),             # 제 시작점에서 J_V 의 값만 알려져 있다 — 거기서 J_D 의 비가 더 컸으면 ρ 는 더 나은 뒤의 점을 돌려받는다
    ("A0", 7, {"J_V": (1, 3.5, 0), "rho": (0, 3.0, 0)}),                       # 똑같이 어긴 첫 점의 값이 더 작은데 J_V 는 둘째 점을 돌려받았다 — 뒤에 다시 평가한 것이 실수의 끝자리만큼 덜 어겼다
    ("A0", 24, {"J_V": (0, 3.25, MAXFEV - 1), "rho": (0, 3.25, MAXFEV - 1),    # 어긴 시작점에서만 유한했다 — 지킨 두 점은 NaN 이었다
                "J_D": (3, math.inf, 2)}),                                     # 지킨 점의 무한대가 어긴 점의 유한한 값을 모두 이겼다
    ("A0", 26, {"J_V": (8, math.nan, 3), "rho": (None, 3.0, 3)}),              # 어긴 만큼이 준 세 점이 모두 NaN 이었다
    ("A0", 48, {"J_V": (8, 3.5, 0), "rho": (4, 3.0, 0)}),                      # 다섯째 점의 값이 더 작지만 분명히 더 어겼다 — J_V 는 덜 어긴 아홉째를 돌려받았다 (벌점이 가른다)
    ("A1", 0, {"J_V": (0, math.inf, POINTS)}),                                 # 지킨 점은 아홉뿐이고 모두 무한대였다
    ("A1", 2, {"J_V": (3, math.nan, 2)}),                                      # 아홉째 점은 넷째와 실수의 끝자리만큼만 다르다 — 덜 어기지 않았으므로 NaN 은 넷째 것이 남는다
)


def returned_rarely(r):
    """자료 행 0 의 여덟 시작점이 `RARE_RETURNS` 대로 돌아왔다."""
    for region, run, change in RARE_RETURNS:
        if r["run_id"] == run and r["objective"] in change and in_row_0(r, region):
            came_back(*change[r["objective"]])(r)


def moved_to(d_N, value):
    """돌려준 점의 d_N 과 값을 이것으로."""
    def f(r):
        at_point(r, [*r["x"][:3], d_N])
        r.update(fun=value, value=value)
    return f


def next_to(v, a, b, way):
    """v 에서 way 쪽으로 처음 만나는, 최적화기가 돌려줄 수 있는 수."""
    v = math.nextafter(v, way)
    while not ways_to(v, a, b):
        v = math.nextafter(v, way)
    return v


def beside_the_ninth(d_P=0, d_N=0, value=math.nan, lost=0, k=POINTS - 1):
    """아홉이 모두 간격 제약을 어긴 행이 뒤에 평가한 점과 이 값을 돌려받았다 (NaN 이면 모든 평가가 NaN 이었다 · 아니면 유한하지 않은 평가는 lost 번). 그 점은 가장 덜 어긴 아홉째 점에서 (k 를 주면 그 점에서) 첫 좌표를 1e-3, 두 어긋남을 이만큼 옮긴 것이다
    — 무한대면 돌려줄 수 있는 수로 한 칸."""
    def f(r):
        (no_value if math.isnan(value) else came_back(None, value, lost))(r)
        (x, y, *gap), (lo, hi) = first_nine(r["x0"], *box_of(r["region"]))[k][0], box_of(r["region"])
        at_point(r, [x + 1e-3, y, *(next_to(v, a, b, by) if math.isinf(by) else landed(v + by, a, b) for v, a, b, by in zip(gap, lo[2:], hi[2:], (d_P, d_N)))])
        r["witness"] = witness_of(r)
    return f


def lost_with_the_ratio(run, **moved):
    """그 run 의 J_V 가 `beside_the_ninth` 의 점에서 NaN 이었고, 같은 아홉을 평가한 ρ 도 거기서 모두 NaN 이었다."""
    return {(run, "J_V"): beside_the_ninth(**moved), (run, "rho"): lambda r: r.update(n_nonfinite=POINTS)}


CLOSER_AGAIN = {(17, "J_V"): came_back(1, 3.5, 0), (17, "rho"): came_back(0, 3.0, 0), **lost_with_the_ratio(13), **lost_with_the_ratio(16), **lost_with_the_ratio(6, d_P=2e-13, d_N=1e-13)}


def closer_again(r):
    """아홉이 모두 간격 제약을 어긴 시작점 넷 — 뒤에 평가한 점이 아홉의 어느 점보다 실수의 끝자리만큼만 덜 어겼다. run 17 의 J_V 는 값이 더 작은 첫 점 대신 두 어긋남이 같은 둘째 점을 돌려받았고, run 13 과 16 의 J_V 는 아홉이 모두 NaN 이던 뒤에
    아홉째와 두 어긋남이 같은 점의 NaN 을 돌려받았다 — 그 수가 조금 덜 어긴 축척한 좌표에서도 나온다 (run 17 과 13 은 d_N 이, run 16 은 d_P 가). run 6 의 것은 1e-13 만큼 덜 어겼다. 이웃한 거부: `ratio_at_the_start_that_broke_the_gap_as_much` ·
    `value_lost_where_the_ninth_broke_the_gap_as_much` · `value_lost_where_the_ninth_was_already_the_closest` · `value_lost_a_little_beyond_the_ninth`."""
    change = CLOSER_AGAIN.get((r["run_id"], r["objective"]))
    if change and in_row_0(r, "A0"):
        change(r)


def sample_left_uncounted(rec, by=1):
    """늦어서 멈춘 첫 디스크 표본의 빈 자리가 한도보다 by 바이트 작았는데, 사후 검사에는 적히지 않았다 — 그 표본이 수인지 보다가 메모리가 모자라 세지 못했다 (reil_c4a_run.py:172–179 · :954–970)."""
    ln = rec["SUPERVISOR_A"][-1]
    free = ln["limits"]["disk_free"] - by
    ln["samples"]["disk"][0]["value"][1] = free
    for name in ("OPERATION", "RESOURCES"):
        rec[name]["waves"][-1]["resources"].update(disk_free_min=free)


def own_start(r):
    """제 시작점을 그대로 돌려받은 행 — run 4 의 J_V · J_D · ρ 가 모두 그랬으면 거기서 J_V 는 1.004 · J_D 는 2.004 다."""
    at_the_same_point(r, r["x_base"])
    if r["objective"] == "rho":
        r.update(components={"J_V": 1.004, "J_D": 2.004}, value=1.004, fun=1.004)


def nine_of(run, region="A0"):
    """그 run 의 처음 아홉 점과, 끝에 (번호 9) 옮기기 앞의 시작점 — 시작점이 다른 행이 그 점을 돌려받게 할 때 쓴다."""
    x0, box = MAT["npy"][npy_name(region, run // 64)][run % 64], box_of(region)
    return [*(p for p, *_ in first_nine(x0, *box)), unmoved(x0, *box)]


def failed_and_found(*stories):
    """한 시작점의 행들이 오류로 끝났고, 시작점이 다른 행 하나가 그 점이나 그 곁을 값과 함께 돌려받았다. 하나 = (영역, run, 그 시작점의 완료 행을 고치는 함수 — 부분 기록이 만난 오류거나 앞에서 이미 적었으면 None, 돌려받은 행의 (unit, run), 점, 값) — ρ 면 값은 J_V 의 성분이고, 그 비가 ρ 의 값이다
    (분모는 1.0 · 2.0)."""
    def f(r):
        for region, run, failed, (unit, other), x, v in stories:
            if failed and r["run_id"] == run and in_row_0(r, region):
                failed(r)
            if r["run_id"] == other and r["unit"] == (unit if region == "A1" else AT(unit)):
                at_the_same_point(r, x)
                r.update(value=v, fun=v)
                if r["objective"] == "rho":
                    r["components"] = {"J_V": v, "J_D": 2.0}
    return f


def in_util(n):
    """n 째 평가 안에서 util 의 오류로 끝난 행."""
    return lambda r: solver_error(r, n)


def it_returned(x, ratio, lost=0, again=()):
    """멈춘 작업이 이 점과 이 값을 돌려받은 부분 기록. again = 거기서 다시 계산한 값과, ρ 면 두 성분 — 재평가와 라벨의 칸까지 적은 뒤에 멈췄을 때만 있다."""
    def f(q):
        q.update(x=list(x), fun=ratio, n_nonfinite=lost)
        if again:
            at_the_same_point(q, x)
            q.update(value=again[0], components=dict(zip(("J_V", "J_D"), again[1:])) or None, reeval_error=None)
            q.update(witness=witness_of(q))
    return f


IN_THE_LABELS = dict(SHORT_OF_MEMORY, stage="label")                   # 돌려받아 여덟 칸을 적은 뒤, 라벨을 세다 메모리가 모자라 멈췄다 — 그 점에서 다른 행이 라벨을 세었어도 어긋나지 않는다
AFTER_THE_LABELS = dict(SHORT_OF_MEMORY, stage="ours", traceback=["reil_c4_h.py:888:run_local", "reil_c4_h.py:877:_run_local"])      # 재평가와 라벨의 칸까지 적은 뒤, 시계를 읽다 메모리가 모자라 멈췄다 — 완료 행에서 칸 넷만 빠졌다 (reil_c4_h.py:875–877)


def stopped_ratio(at, ratio, tweak=None, tid=PT, error=IN_THE_LABELS, lost=0, again=()):
    """둘째 ρ wave 의 작업 하나가 돌려받은 뒤에 멈췄다 — 그 부분 기록은 이 점과 이 비를 적었다 (again 을 주면 다시 계산한 값과 두 성분도). at = 점, 또는 (그 점을 돌려받은 완료 행의 unit, run)."""
    rec = halt(partials={tid: SHAPE["rho"]["n_eval"]}, done_first=5 if tid == PT else 9, error=AFTER_THE_LABELS if again else error, tweak=tweak)
    x = at if type(at) is list else next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(at[0])] if r["run_id"] == at[1])
    on_part(rec, tid, it_returned(x, ratio, lost, again))
    return rec


def failed_after_nine_without_a_value(r):
    """아홉 점에서 모두 유한하지 않은 값을 얻고, 열째 평가에서 util 의 오류로 끝난 행."""
    solver_error(r, POINTS + 1)
    r.update(n_nonfinite=POINTS)


def beside_the_stopped_wave(run, change, *kinds):
    """멈춘 wave 와 자료 행이 같은 (A0) 이 run 의 완료 행 — kinds 를 주면 그 목적함수의 것만."""
    return lambda r: change(r) and None if beside(r, "J_V|A0|1") and r["run_id"] == run and (not kinds or r["objective"] in kinds) else None


def with_the_points_of_the_partials(r):
    """돌려받은 뒤에 멈춘 작업 넷이 앞으로 돌려받을 점의 행들 — ρ 의 run 2 는 J_D 의 몫이 더 큰 점을, J_V 의 run 6 은 끝자리가 갈리는 좌표에 놓인 점을 돌려받았고, 다른 자료 행의 run 4 는 첫 평가에서 util 의 오류로 끝났다."""
    if (r["unit"], r["run_id"]) == (AT("rho|A0|1"), 2):
        r.update(components={"J_V": 1.02, "J_D": 2.5}, value=1.25, fun=1.25)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|1"), 6):
        at_the_same_point(r, [0.6000000000000001, *r["x"][1:]])
    if r["run_id"] == 4 and in_row_0(r, "A0"):
        solver_error(r, 1)


def came_back_to_other_rows():
    """둘째 ρ wave 의 네 작업이 돌려받은 뒤에 멈췄고, 저마다 다른 행이 말하는 점을 돌려받았다 — 두 성분을 아는 점의 큰 쪽 (J_D 의 몫) · J_D 의 몫보다 큰 비 (거기서 J_V 의 몫이 더 컸다) · 끝자리가 갈리는 좌표에 놓여 최적화기가 평가한 것은 이웃한 점이라
    J_V 의 몫보다 끝자리 하나만큼 작은 비 · 다른 자료 행에서만 오류가 난 점."""
    rec = halt(partials=dict.fromkeys(range(PT, PT + 4), SHAPE["rho"]["n_eval"]), error=IN_THE_LABELS, tweak=with_the_points_of_the_partials)
    was = lambda unit, run: next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(unit)] if r["run_id"] == run)
    for k, (x, ratio) in enumerate(((was("rho|A0|1", 2), 1.25), (was("J_D|A0|1", 3), 1.05), (was("J_V|A0|1", 6), math.nextafter(1.006, 0.0)), (nine_of(4)[0], 1.05))):
        on_part(rec, PT + k, it_returned(x, ratio))
    return rec


def stopped_where_others_had_a_value():
    """둘째 ρ wave 의 run 9 는 첫 평가의 util 안에서 메모리가 모자라 멈췄는데, J_V 의 run 9 는 바로 그 시작점을 값과 함께 돌려받았다 — 멈춘 까닭은 그 점의 것이 아니다. run 10 은 J_D 의 값이 있는 점에서 NaN 을 돌려받고 멈췄다 — 거기서 J_V 는 아무도 모른다.
    run 11 은 돌려받은 뒤 라벨을 세다 멈췄는데, 두 성분을 아는 점에서 큰 쪽 (J_V 의 몫) 을 적었다."""
    n = SHAPE["rho"]["n_eval"]
    lost, own = beside_the_stopped_wave(10, not_finite(POINTS), "J_V"), beside_the_stopped_wave(9, own_start, "J_V")
    rec = halt(partials={PT + 4: 1, PT + 5: n, PT + 6: n}, done_first=9, error=UNCLASSIFIED, errors={PT + 4: IN_UTIL, PT + 6: IN_THE_LABELS}, tweak=lambda r: lost(r) or own(r))
    was = lambda unit, run: next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(unit)] if r["run_id"] == run)
    on_part(rec, PT + 5, it_returned(was("J_D|A0|1", 0), math.nan, n))
    on_part(rec, PT + 6, it_returned(was("rho|A0|1", 6), 1.06))
    return rec


def stopped_after_the_recalculation():
    """둘째 ρ wave 의 세 작업이 재평가와 라벨의 칸까지 적은 뒤에 멈췄다. 다시 계산한 값과 두 성분은 같은 점을 돌려받은 다른 행과 맞다 — 그런데 둘째 것은 끝자리가 갈리는 좌표에 놓여, 최적화기가 적은 비는 이웃한 점의 것이라 다시 계산한 값과 끝자리 하나가 다르다.
    셋째 것도 그런 좌표에 놓였는데, 다시 계산하다 util 이 오류를 냈다 — 바로 그 점의 값은 아무도 얻지 못했다."""
    rec = halt(partials=dict.fromkeys(range(PT, PT + 3), SHAPE["rho"]["n_eval"]), error=AFTER_THE_LABELS, tweak=with_the_points_of_the_partials)
    was = lambda unit, run: next(r["x"] for r in rec["STORE_A"]["phase_a"][AT(unit)] if r["run_id"] == run)
    on_part(rec, PT, it_returned(was("rho|A0|1", 2), 1.25, again=(1.25, 1.02, 2.5)))
    on_part(rec, PT, lambda q: q.update({k: SHAPE["rho"][k] for k in ("n_out_PE", "n_out_NE")}))      # 라벨은 점과 자료 행에서 나온다 — 그 점을 돌려받은 완료 행이 ρ 의 것이다
    on_part(rec, PT + 1, it_returned(was("J_V|A0|1", 6), math.nextafter(1.006, 0.0), again=(1.006, 1.006, 2.0)))
    on_part(rec, PT + 2, failed_when_recalculated([was("J_V|A0|1", 6)[0], was("rho|A0|1", 2)[1], *was("J_V|A0|1", 6)[2:]], 1.007))
    return rec


def ratio_that_multiplies_back_to_less():
    """둘째 ρ wave 의 run 9 가 넷째 점의 비 1.2 / 0.57 을 돌려받은 뒤 라벨을 세다 멈췄다. 0.57 은 그 자료 행의 가장 작은 J_V 이고, 넷째 점의 J_V 는 1.2 였다 — 그 비에 0.57 을 다시 곱하면 1.2 보다 끝자리 하나가 작다.
    J_V 의 run 9 는 값이 똑같이 1.2 인 둘째 점을 돌려받았다 (값이 같으면 먼저 평가한 점이 남는다)."""
    def f(r):
        if (r["objective"], r["run_id"], r["row"]) == ("J_V", 0, int(AT("J_V|A0|1").split("|")[2])):      # 영역이 달라도 같은 점의 같은 값이다
            r.update(value=0.57, fun=0.57)
        if (r["unit"], r["run_id"]) == (AT("J_V|A0|1"), 9):
            at_point(r, nine_of(9)[1])
            r.update(value=1.2, fun=1.2)
    return stopped_ratio(nine_of(9)[3], 1.2 / 0.57, f, tid=PT + 4)


def failed_when_recalculated(x, value):
    """멈춘 작업이 이 점과 이 값을 돌려받았는데, 그 점을 다시 계산하다 util 이 오류를 낸 부분 기록."""
    return lambda q: (it_returned(x, value, again=(value,))(q), not_reevaluated(q))


def failed_beside_the_other_objective(r):
    """끝자리가 갈리는 한 좌표의 같은 점 — run 3 의 J_V 는 다시 계산하다 오류를 만났는데, run 9 의 J_D 는 거기서 값을 얻었다."""
    if (r["unit"], r["run_id"]) in ((AT("J_V|A0|1"), 3), (AT("J_D|A0|1"), 9)):
        at_the_same_point(r, [0.6000000000000001, *SHAPE["one"]["x"][1:]])
        if r["objective"] == "J_V":
            not_reevaluated(r)


def others_tell(run, *others):
    """others = (먼저 끝난 run, 몇째 점, 값) — 시작점이 다른 J_V 의 그 행들이 이 run 의 바로 그 점을 돌려받아 거기서의 값을 말한다."""
    def f(r):
        for other, k, value in others:
            if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), other):
                if over(nine_of(run)[k - 1]):                         # 간격을 어긴 점은 예산을 다 쓴 행만 돌려받는다
                    out_of_budget(r)
                at_the_same_point(r, nine_of(run)[k - 1])
                r.update(value=value, fun=value, witness=witness_of(r))
    return f


def returned_early(run, n, back, fun, *others):
    """J_V 의 이 run 은 n 째 평가 (처음 아홉 안) 에서 util 이 선형 계산 오류를 내, 마친 점 가운데 back 째를 fun 과 함께 돌려받았다. n 이 열이면 아홉을 다 마치고 첫 모형을 짓다가 난 오류다 — 열째는 시작하지 않았다."""
    def back_with(q):
        q.update(x=list(nine_of(run)[back - 1]))
        if n > POINTS:
            q.update(heard(POINTS), n_eval=POINTS)
    return lambda: changed_after(folder(ALL_RHO, 0, partials={run: min(n, POINTS)}, done_first=run, error=UNCLASSIFIED, tweak=others_tell(run, *others)),
                                 lambda rec: (failed_in_linear_algebra(rec, n=n, tid=run, fun=fun, n_nonfinite=0), on_part(rec, run, back_with)))


def cut_before_the_turns(run, n, back, fun, *others):
    """J_V 의 이 run 이 back 째 점을 fun 과 함께 돌려받고 그 여덟 칸을 적던 중, 평가 수까지만 적고 메모리가 모자라 멈췄다 — 반복 수부터는 없다. n 이 아홉보다 적으면 n 째 평가에서 난 선형 계산 오류로 돌아온 것이고, 아니면 예산을 다 쓴 것이다."""
    def cut(q):
        it_returned(nine_of(run)[back - 1], fun)(q)
        q.update(zip(("status", "message"), NO_SOLUTION if n < POINTS else (5, ENDED[5][1])), nfev=n - (n < POINTS))
        if n < POINTS:
            q.update(heard(n), warnings_n_total=heard(n - 1)["warnings_n_total"] + 5)
        for k in ("nit", "termination", "error"):
            del q[k]
    return lambda: changed_after(folder(ALL_RHO, 0, partials={run: n}, done_first=run, error=dict(SHORT_OF_MEMORY, stage="ours", traceback=["reil_c4_h.py:888:run_local", "reil_c4_h.py:854:_run_local"]), tweak=others_tell(run, *others)), lambda rec: on_part(rec, run, cut))


def failed_at_a_point_it_had_passed(r):
    """J_V 의 run 12 가 끝자리가 갈리는 좌표에 놓인 제 여섯째 점을 돌려받았는데, 그 점을 다시 계산하다 util 이 오류를 냈다 — 여섯째 평가에서는 나지 않았다."""
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), 12):
        at_the_same_point(r, nine_of(12)[5])
        not_reevaluated(r)


def three_others_tell(region, run, at, value, n=MAXFEV):
    """이 시작점은 평가 n 번 만에, at 째 점과 간격 제약을 똑같이 어긴 점의 3.5 를 돌려받았다 — 유한하지 않은 평가는 일곱이다. 시작점이 다른 세 행은 그 첫째 · 넷째 · 아홉째 점을 돌려받아 거기서의 값을 말한다 (NaN · NaN · value). A0 의 run 83 에서는 아홉째가 앞의 점 모두보다
    분명히 덜 어겨 목록에 먼저 든다. A1 의 run 59 에서는 아홉째가 넷째와 실수의 끝자리에서만 갈린다 — 목록에 들었으면 넷째보다, 따라서 넷째만큼 어긴 돌려받은 점보다도 덜 어긴 것이고, 들지 못했으면 아홉을 마친 목록이 NaN 뿐이라 열째인 이 점도 들지 못한다."""
    nine = nine_of(run, region)

    def f(r):
        if r["unit"] == f"rho|{region}|0" and r["run_id"] in (run, 41, 95):      # 같은 아홉 점에서 J_V 가 유한하지 않으면 비도 그렇다
            r["n_nonfinite"] = POINTS
        if r["unit"] != f"J_V|{region}|0":
            return
        if r["run_id"] == run:
            beside_the_ninth(value=3.5, lost=7, k=at - 1)(r)
            if n < MAXFEV:
                r.update(heard(n), status=6, message=ENDED[6][1], n_eval=n, nfev=n, nit=MAXITER)
        for other, k in ((41, 0), (95, 3)):
            if r["run_id"] == other:
                no_value(r)
                at_point(r, nine[k])
        if r["run_id"] == 126:
            out_of_budget(r)
            at_point(r, nine[8])
            r.update(fun=value, value=value, witness=witness_of(r))
    return lambda: folder(tweak=f)


def lost_where_it_failed(r):
    """run 9 의 행들이 넷째 평가에서 util 의 오류로 끝났는데, run 5 의 J_V 행은 바로 그 점을 NaN 과 함께 돌려받았다 (같은 아홉을 평가한 ρ 의 행에서도 그 아홉은 NaN 이었다)."""
    if r["run_id"] == 9 and in_row_0(r, "A0"):
        solver_error(r, 4)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), 5):
        no_value(r)
        at_the_same_point(r, nine_of(9)[3])
    if (r["unit"], r["run_id"]) == (AT("rho|A0|0"), 5):
        r["n_nonfinite"] = POINTS


def failed_at_the_same_point(r):
    """run 12 의 행들이 여섯째 평가에서 util 의 오류로 끝났고, run 9 의 J_V 행이 바로 그 점을 돌려받아 재평가도 같은 오류로 끝났다. 그 점의 첫 좌표는 끝자리가 갈리는 자리라 (`on_the_edge`), 최적화기가 값을 얻은 것은 끝자리가 다른 이웃한 점이다."""
    if r["run_id"] == 12 and in_row_0(r, "A0"):
        solver_error(r, 6)
    if (r["unit"], r["run_id"]) == (AT("J_V|A0|0"), 9):
        at_point(r, nine_of(12)[5])
        not_reevaluated(r)


# 오류가 난 점의 곁 — 하나하나 나올 수 있다. 하나 = `failed_and_found` 의 것
BESIDE_THE_FAILURES = (
    ("A0", 4, in_util(1), ("J_V|A0|1", 9), nine_of(4)[0], 3.5),                # 자료 행이 다르면 util 은 같은 점에서 값을 낼 수도 있다
    ("A0", 11, in_util(5), ("J_V|A0|0", 9), [math.nextafter(nine_of(11)[4][0], 2.0), *nine_of(11)[4][1:]], 3.5),      # 첫 좌표가 끝자리 하나만큼 다른 점
    ("A0", 14, lambda r: r["objective"] == "J_V" and in_linear_algebra(r, POINTS, while_iterating), ("J_D|A0|0", 9), nine_of(14)[8], 3.5),      # 아홉째를 마친 뒤 최적화기 자신이 오류를 냈다 — 아홉째 점에는 값이 있었다
    ("A0", 21, lambda r: (solver_error(r, 4), its_own_error(r)), ("J_V|A0|0", 12), nine_of(21)[3], 3.5),      # 넷째를 마친 뒤 최적화기 자신이 오류를 냈다
    ("A0", 23, in_util(2), ("rho|A0|0", 12), nine_of(23)[0], 3.5),             # 둘째 점에서 오류가 났다 — 첫 점에는 값이 있었다
    ("A0", 18, lambda r: in_linear_algebra(r, 2), ("J_V|A0|0", 16), nine_of(18)[1], 3.5),      # 첫 점과 옮기기 앞의 시작점에서 선형 계산 오류가 났다 — 둘째 점은 평가하지 않았다
    ("A0", 11, None, ("J_V|A0|0", 17), nine_of(11)[2], 3.5),                   # run 11 은 다섯째에서 오류가 났다 — 셋째 점은 마쳤고
    ("A0", 11, None, ("J_V|A0|0", 19), nine_of(11)[6], 3.5),                   # 일곱째 점은 평가하지 않았다
    ("A0", 37, lambda r: r["objective"] == "J_V" and solver_error(r, 12), ("J_V|A0|0", 22), nine_of(37)[8], 3.5),      # 열두째 평가에서 오류가 났다 — 아홉째 점에는 값이 있었다
)


def told_of(run, region="A0", **change):
    """행 0 의 이 영역 · 이 run 에서 목적마다 그 행을 이렇게 고쳐 지은 기록 — 거기서 계산되는 사본은 모두 맞다."""
    return lambda: folder(tweak=lambda r: change[r["objective"]](r) and None if r["run_id"] == run and r["objective"] in change and in_row_0(r, region) else None)


def in_row_0(r, region):
    """행 0 의 이 영역의 행인가 — A0 이면 이은 표에서 같은 자리의 unit 이고, A1 이면 거기서도 A1 자신이다 (같은 자리의 것은 간격 제약이 없는 A2 다)."""
    name = f"{r['objective']}|{region}|0"
    return r["unit"] == (AT(name) if region == "A0" else name)


TINY = math.sqrt(1e-320)                                               # 1e-160 쯤 — 배정도 실수의 제곱근인 수 (1e-160 자신은 어느 실수의 제곱근도 아니다)


def nearly_zero(r, least=TINY):
    """J_V 의 (자료 행 1 에서는 J_D 의) 가장 작은 값이 1e-160 쯤이라, 그 성분이 1e150 인 점에서 ρ 의 나눈 값이 넘친다 — 두 성분은 늘 유한했는데 run 2 의 ρ 는 평가 2,000 번 가운데 한 번만 유한했다."""
    for d, row in (("J_V", 0), ("J_D", 1)):
        if (r["objective"], r["run_id"], r["row"]) == (d, 0, int(AT(f"{d}|A0|{row}").split("|")[2])):      # 영역이 달라도 같은 점의 같은 값이다
            r.update(value=least, fun=least)
        if (r["unit"], r["run_id"]) == (AT(f"rho|A0|{row}"), 2):
            out_of_budget(r)
            r["n_nonfinite"] = MAXFEV - 1


def never_overflowed(r):
    """J_V 의 가장 작은 값이 1e-160 이고 run 4 의 시작점에서 J_V 가 1e150 이었는데, 같은 점을 평가한 ρ 는 늘 유한했다고."""
    nearly_zero(r)
    if r["run_id"] == 4 and r["unit"] in (AT("J_V|A0|0"), AT("J_D|A0|0")):
        own_start(r)
        r.update({"value": 1e150, "fun": 1e150} if r["objective"] == "J_V" else {})


def within_the_tolerance(r):
    """돌려준 점이 적힌 십진수의 경계를 실수의 끝자리만큼 넘은 행 둘 — 1.1 도 1e-4 의 간격도 실수로 정확히 쓸 수 없다. 등급은 `numerically_accepted` 이고 증인이다 (2026-12-08 의 돌아온 5,141 행 가운데 333 이 이렇다).
    셋째 행은 아래 끝 0.6 의 바로 위 숫자를 돌려받았는데 평가한 점은 0.6 자신이어서, 두 번 적힌 값의 마지막 자리가 다르다 (`told_twice`)."""
    if r["unit"] == AT("J_V|A0|1") and r["run_id"] in (1, 2, 3):
        at_point(r, {1: [1.1, *r["x"][1:]], 2: [*r["x"][:2], 0.2501, 0.25], 3: [0.6000000000000001, *r["x"][1:]]}[r["run_id"]])
        r["fun"] = math.nextafter(r["value"], 9.0) if r["run_id"] == 3 else r["fun"]


def returned_an_error(q):
    """옵션 경고를 받은 뒤 최적화기가 오류로 끝난 부분 기록 — 여덟 칸 가운데 `error` 하나만 있다 (reil_c4_h.py:842–859)."""
    for k in GIVEN:
        del q[k]
    q["error"] = clone(SHAPE["error"]["error"])


def bad_wall(r):
    if r["task_id"] == ID(1040):
        r["wall"] = 0.5


def two_bad_walls(r):
    """두 unit 의 한 행씩에 걸린 시간이 시각의 차와 다르다 — 깨진 unit 은 글자의 차례가 아니라 계획의 차례로 적힌다 (reil_c4a_run.py:1529–1532)."""
    if r["task_id"] in (130, 520):
        r["wall"] = 0.5


def no_wall(r):
    """걸린 시간이 수가 아닌 행 — 비용 규칙이 형식 오류로 멈추고 돌려받은 행의 검사 (P4) 도 떨어진다."""
    if r["task_id"] == ID(1040):
        r["wall"] = float("nan")


def request_by_another_path(rec):
    """요청서의 자리를 명령줄에는 다른 폴더를 거쳐, 승인 절에는 빗금 둘로 적은 기록 — 가리키는 파일은 같다."""
    path, cwd = rec["META"]["request"], rec["HEADER"]["cwd"]
    reword(path, path.replace(cwd + "/", cwd + "/scripts/../"))(rec)
    for where in ("HEADER", "PRECHECK"):
        one = rec[where]["approval"]["approval"]["execution_request"]
        one["path"] = one["path"].replace("/", "//", 1)


def launcher_says_no(rec):
    """run-a 가 끝난 뒤 launcher 의 사후 대조가 떨어진 끝 기록 (reil_c4a_launch.py:976 · :1028 · :1133)."""
    m = rec["META"]
    m["postcheck"].update(ok=False, problems=[f"pycache 폴더에 남은 것 ['{m['pycache_prefix']}/tmp']"])
    m["stage"]["terms"]["postcheck_ok"] = m["stage"]["complete"] = m["handoff_allowed"] = False


def launcher_error(rec):
    """자식이 끝난 뒤 launcher 자신이 낸 오류 — 사후 대조와 따로 적히고 단계 판정을 거짓으로 만든다 (reil_c4a_launch.py:1127 · :1135)."""
    m = rec["META"]
    m["errors"] = [{"phase": "end", "type": "OSError", "message": "합성"}]
    m["first_error"] = clone(m["errors"][0])
    m["stage"]["terms"]["postcheck_ok"] = m["stage"]["complete"] = m["handoff_allowed"] = False


def child_timed_out(rec, rc=-9):
    """기록을 다 쓰고도 끝나지 않은 자식을 대기 마감에 끝냈다 — rc 0 이면 그 신호가 닿기 바로 앞에 스스로 끝난 것이다 (reil_c4a_launch.py:717–731 · :764–774)."""
    m, dl = rec["META"], rec["HEADER"]["deadlines"]
    end = dl["t_a0"] + m["child"]["timeout_s"]
    m["child"].update(rc=rc, timed_out=True, exited_after_kill=True, wait_s=round(m["child"]["timeout_s"] + 0.001, 3), kill=[{"utc": clock(end, dl), "result": "sent"}])
    m["postcheck"]["utc"], m["end_utc"] = clock(end + 0.2182, dl), clock(end + 0.2192, dl)
    m["stage"]["terms"].update(rc_0=rc == 0, timeout_false=False)
    m["stage"]["complete"] = m["handoff_allowed"] = False


def killed_at_the_limit(rec, gone=True):
    """끝내지 못한 작업자가 있으면 실행기는 기록과 요약을 다 쓰고도 끝나지 못한다 (파이썬은 끝날 때 남은 자식을 기다린다) — launcher 가 대기 한도에서 끊고, 그 작업자는 그러고도 남는다. 그사이 바깥 단계
    실행기는 같은 폴더에 파일을 네 번 썼다. gone = 실행기 자신은 10 s 안에 끝났는가 (아니면 종료 코드가 없다) (reil_c4_monitor.py:274 · reil_c4a_launch.py:712–775 · :1008–1017)."""
    child_timed_out(rec)
    m, left = rec["META"], {"status": "alive", "alive": [[4242, "D"]], "zombies": [], "errors": [], "observations": 50}
    m["child"].update(kill=m["child"]["kill"] * 2, group_first=left, group=clone(left), exited_after_kill=gone, rc=-9 if gone else None)
    m["postcheck"].update(ok=False, problems=["자식 프로세스 그룹 상태 'alive' — 비어 있음이 확인되지 않았다"] + ["자식 대기 기한 뒤 자식이 제한 시간 안에 끝나지 않았다 (미종료)"] * (not gone))
    m["stage"]["terms"]["postcheck_ok"] = False
    m["check4"]["bytes"] += 4 * LOOP.WATCH_BYTES


def read_back(rec):
    """판정기처럼 파일마다 따로 읽은 기록 (NaN 의 같음은 객체가 아니라 글로 본다)."""
    return {k: v if k == "mat" else json.loads(json.dumps(v)) for k, v in rec.items()}


def changed_after(rec, fn):
    fn(rec)
    return rec


def last_fails(r):
    """마지막 작업이 최적화 오류로 끝남 — 돌아왔다는 통지 없이 완료 행만 온다."""
    if r["task_id"] == ID(1279):
        solver_error(r, 12)


def bad_count(r):
    """작업자가 돌려준 행의 평가 수가 정수가 아님 — 비용 규칙이 형식 오류로 멈춘다."""
    if r["task_id"] == ID(1030):
        r["n_eval"] = float(r["n_eval"])


def another_environment():
    """경고의 글에 적히는 파일의 경로가 132 자 더 길고, 평가 한 번이 경고를 열다섯 내는 환경 — 덩어리의 크기와 평가마다의 경고 수는 적어 두지 않고 기록에서 찾는다."""
    def fewer(r):
        r["warnings_n_total"] = r["warnings_n_total"] // 16 * 15
    kept, LOOP.BLOCK = LOOP.BLOCK, LOOP.BLOCK + LONGER_PATH
    try:
        return folder(tweak=fewer, first=LOOP.FIRST_SIZE + CELLS * LONGER_PATH)
    finally:
        LOOP.BLOCK = kept


LONGER_PATH = 7 * 132                                                  # 한 덩어리는 경고 일곱 줄이고 줄마다 경로가 하나 든다 (2026-12-08 의 기록 — 167 자)
OPTION_WARNING, UNCLASSIFIED = (dict(STOP_ERROR, origin="optimizer", type=k) for k in OWN_STOPS)
RULE_EVENT = {"task_id": None, "kind": "structural", "origin": "ours", "stage": "stop_rule", "type": "MemoryError", "message": "", "t": 1.0}
quick = functools.partial(pace, c=0.0002)                             # 남은 시간이 짧아도 비용 규칙이 멈추지 않을 만큼 짧은 작업
hasty = functools.partial(pace, c=0.00025)                            # 통지를 읽는 것보다 빨리 끝나는 작업 — 넷이 1 s 에 수백 통을 보낸다


AT_A_STOP = {                                                          # 멈춘 까닭마다, 끝난 unit 이 인계 목록에 든 실행 → (짓는 함수, 일어난 일, 그 글에만 든 말, 인계한 unit 의 자리)
    "late_memory_sample_after_two_units": (two_units_whole, late_sample, "메모리 늦은 성공 표본 — ", slice(0, 2)),
    "failed_memory_sample_after_two_units": (two_units_whole, failed_sample, "메모리 감시 실패 (표본 예외): ", slice(0, 2)),
    "memory_gap_after_two_units": (two_units_whole, slow_disk, "메모리 공백 (확인 · 표본 아님) — ", slice(0, 2)),
    "failed_disk_sample_after_two_units": (two_units_whole, failed_disk_sample, "디스크 감시 실패 (표본 예외): ", slice(0, 2)),
    "stop_rule_event_after_two_units": (two_units_whole, rule_raised, "구조 오류: MemoryError (ours · stop_rule) ", slice(0, 2)),
    "worker_event_after_two_units": (two_units_whole, worker_broke, "구조 오류: MemoryError (worker · None) ", slice(0, 2)),
    "deadline_with_one_unit_left": (one_unit_left, nothing_else, " s · 신규 시작 중지 · 진행 중 작업 중단", slice(0, -1)),
    "deadline_during_a_memory_sample_with_one_unit_left": (one_unit_left, deadline_during("rss", 1.0), " s (표본 수집 뒤 재검사) · 신규 시작 중지", slice(0, -1)),
    "deadline_during_a_disk_sample_with_one_unit_left": (one_unit_left, deadline_during("disk", 5.2), " s (디스크 표본 뒤 재검사) · 신규 시작 중지", slice(0, -1)),
}
NORMAL = {
    "complete": folder,
    "stopped": lambda: halt(partials={PT: 3}),
    "no_call_row": lambda: folder(tweak=never_called("A0", {7})),
    "stopped_no_call_partial": lambda: halt(partials={PT: 0}),
    "rho_precondition": lambda: folder({"rho|A0|1": PRE}, tweak=no_witness(1)),
    "last_wave_not_started": lambda: folder(uncalled=True),
    "first_wave_stop_no_call": lambda: folder(ALL_RHO, 0, partials={1: 0}, done_first=0),
    "waves_zero": waves_zero,
    "zero_denominator_rho_not_run": lambda: folder({"rho|A0|0": PRE}, tweak=zero_value),
    "first_wave_stop_midway": lambda: folder(ALL_RHO, 0, partials={300: 2}, done_first=300),
    "stopped_after_all_rows_finished": lambda: folder(ALL_RHO, happens={0: just_over}),
    "measurement_deadline": lambda: halt(rest=SHORT),
    "late_structural_after_the_deadline": lambda: halt(partials={PT: 3}, afterwards=True, rest=SHORT),
    "partial_with_nan": lambda: read_back(changed_after(halt(partials={PT: MAXFEV}, error=dict(STOP_ERROR, stage="label"), tweak=lambda r: no_value(r) if (r["unit"], r["run_id"]) == (AT("J_D|A0|1"), PT % 128) else None), lambda r: on_part(r, PT, lambda q: q.update(
        {**heard(MAXFEV), "status": 5, "message": ENDED[5][1], "termination": "budget", "nit": LONG, "fun": float("nan"), "n_nonfinite": MAXFEV})))),
    "first_notice_failed": lambda: changed_after(halt(partials={PT: 1}), lambda r: on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 0 · 미확인"))),
    "stop_rule_event": lambda: halt(rule_raised),
    "two_partials": lambda: halt(partials={1029: 3, 1030: 2}),
    # v4 에서 더한 것 — 감시 · 규칙이 멈추는 나머지 까닭과 부분 기록의 다른 꼴
    "partial_without_a_count": lambda: halt(partials={PT: 0}, error=dict(STOP_ERROR, stage="ours")),
    "stopped_in_reevaluation": lambda: halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=WHILE_COPYING),
    "stopped_by_an_unclassified_end": lambda: halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=UNCLASSIFIED),
    "two_different_errors": lambda: halt(partials={1029: 3, 1030: 2}, errors={1030: SHORT_OF_MEMORY}),
    "rule_event_before_a_partial": lambda: halt(rule_raised, {PT: 3}, afterwards=True),
    "worker_event": lambda: halt(worker_broke),
    "wave_that_never_began": lambda: folder(AFTER1, rest=61.0082, happens={2: never_ready}),
    "cost_stop": lambda: folder(AFTER1, happens={2: slow_evaluations}),
    "unit_over_900_s": halt,
    "memory_stop": lambda: halt(memory),
    "late_memory_sample": lambda: halt(late_sample),
    "dead_worker": lambda: halt(worker_died),
    "dead_worker_with_a_long_text": lambda: halt(worker_crashed, done_first=(32, 31, 32, 32)),
    "slow_unit_in_a_stopped_wave": lambda: folder(rest=900.0231, wall=quick, happens={3: ends_with_the_deadline}, tweak=last_fails),
    "rows_without_a_witness": lambda: read_back(folder(tweak=other_witnesses)),
    "starts_without_a_value": lambda: read_back(folder(tweak=lost_from_the_start)),
    "own_start_returned_by_all_three": told_of(4, J_V=own_start, J_D=own_start, rho=own_start),
    "ratio_over_a_denominator_near_zero": lambda: folder(tweak=nearly_zero),
    # v5 에서 더한 것 — 통지가 늦게 온 것 · 멈추는 사이에 끝난 것 · 나머지 까닭
    "unit_that_took_895_s": lambda: folder(ALL_RHO, 0, wall=one_long_task, partials={259: 3}, done_first=(64, 64, 64, 64)),
    "last_task_seen_too_late": lambda: folder(ALL_RHO, happens={0: seen_too_late}),
    "first_notice_came_after_the_stop": lambda: halt(first_notice_late, done_first=(0, 1, 1, 1)),
    "task_finished_just_after_the_stop": lambda: halt(one_finishes_after(memory)),
    "workers_saw_the_deadline_too": lambda: halt(all_see_the_deadline, rest=SHORT),
    "failed_memory_sample": lambda: halt(failed_sample),
    "memory_gap_during_a_disk_sample": lambda: halt(slow_disk),
    "cost_stop_when_a_unit_was_slow_too": lambda: folder(rest=900.0231, wall=quick, happens={3: ends_with_the_deadline}),
    "rows_accepted_within_the_tolerance": lambda: folder(tweak=within_the_tolerance),
    # 여러 행이 함께 겪거나 우연히 같은 것 · 끊긴 평가
    "rows_that_failed_early_together": lambda: folder(tweak=failed_early_together),
    "row_cut_before_its_warnings": lambda: folder(tweak=cut_before_its_warnings),
    "same_result_from_other_starts": lambda: folder(tweak=one_place(range(20, 20 + SAME_ENDS - 1))),
    "many_rows_at_one_corner": lambda: folder(tweak=at_the_corner(range(20, 60))),
    "optimizer_failed_after_the_ninth_evaluation": lambda: folder(tweak=optimizer_failed_after_the_ninth),
    "rows_that_failed_later_in_their_own_ways": lambda: folder(tweak=failed_later_in_their_own_ways),
    "stopped_after_an_early_failure_was_recorded": lambda: changed_after(halt(partials={1031: 4}, error=dict(STOP_ERROR, stage="ours"), tweak=failed_early_before_its_warnings), lambda r: on_part(r, 1031, lambda q: (ended_by_its_error(q), q.update(heard(3))))),
    "stopped_in_util": lambda: halt(partials={PT: 3}, error=IN_UTIL),
    "stopped_in_the_optimizer": lambda: halt(partials={PT: 12}, error=IN_THE_SOLVER),
    "row_stopped_in_the_evaluation_that_failed_in_the_others": during(4, lambda: halt(tweak=failed_early_together)),
    # 통지가 쌓이는 실행 — 감시는 한 바퀴에 하나씩 읽는다
    "notices_piled_up": lambda: folder(happens={0: piled_up}, wall=hasty),
    "error_read_long_after": lambda: folder(ALL_RHO, 0, piled_up, {700: 3}, 700, wall=hasty),
    "notices_lost_at_the_stop": lambda: folder(ALL_RHO, happens={0: piled_up_then_memory}, wall=hasty),
    "notices_held_back_at_the_stop": lambda: folder(ALL_RHO, happens={0: held_back}, wall=functools.partial(pace, c=0.0006)),
    "dead_worker_while_the_others_went_on": lambda: folder(ALL_RHO, happens={0: died_early}, wall=hasty),
    # 같은 것을 달리 적었거나, launcher 와 실행기가 따로 읽은 사이에 달라진 것
    "request_path_written_another_way": lambda: changed_after(folder(), request_by_another_path),
    "ledger_grew_after_the_precheck": lambda: changed_after(folder(), put("PRECHECK", "approval", "ledger_sha256", value=sha(b"before the last section"))),
    "warnings_of_another_environment": another_environment,
    # 유효하지 않지만 (인계 0) 앞뒤가 맞는 기록 — 무효는 판정기의 다른 항목이 말한다
    "invalid_disk_stop": lambda: halt(disk),
    "invalid_output_over_the_limit_in_a_wave": lambda: filled((3, 1), 924, halt),
    "invalid_rule_error": lambda: halt(rule_error),
    "invalid_bad_wall_time": lambda: folder(AFTER1, tweak=bad_wall),
    "invalid_two_bad_wall_times": lambda: folder(ALL_RHO, tweak=two_bad_walls),
    "invalid_format_error": lambda: read_back(folder(AFTER1, tweak=no_wall)),
    "invalid_process_left_behind": lambda: folder(AFTER1, happens={2: leftover_process}),
    "invalid_queue_left_unread": lambda: halt(broken_queue),
    "invalid_child_killed_at_the_limit": lambda: changed_after(folder(AFTER1, happens={2: leftover_process}), killed_at_the_limit),
    "invalid_output_over_the_limit_after_a_wave": lambda: filled((3, "p6"), 1, hide=AFTER1),
    "invalid_disk_check_failed_after_a_wave": lambda: folder(AFTER1, p6={3: None}),
    "invalid_input_changed_at_the_end": lambda: folder(changed=("scripts/reil_p0.py",)),
    "invalid_arrays_changed_at_the_end": lambda: folder(changed=("ARRAYS_MANIFEST.json",)),
    "invalid_inputs_not_read_again_at_the_end": lambda: folder(odd={"reread": "OSError: 합성"}),
    "invalid_returned_too_late": lambda: folder(dl=dict(deadlines(), t_rec0=deadlines()["D_clean"] + 3.7204)),
    "invalid_too_large_after_the_end_record": lambda: filled("after", 8192),
    "invalid_too_late_after_the_end_record": lambda: folder(odd={"last_time": deadlines()["D_rec"] + 2.3051}),
    "invalid_too_large_and_too_late_after_the_end_record": lambda: filled("after", 8192, odd={"last_time": deadlines()["D_rec"] + 2.3051}),
    # 실행은 유효한데 launcher 의 뒤쪽 확인이 떨어진 기록 — 인계를 막는 것은 launcher 의 기록을 보는 다른 항목이다
    "launcher_size_check_failed": lambda: filled("check4", 1024),
    "launcher_postcheck_failed": lambda: changed_after(folder(), launcher_says_no),
    # v6 에서 더한 것 — 두 창이 v5 에서 든 실행 가운데 식을 고쳐 받게 된 것과, 라벨이 없는 행
    "returned_just_before_the_cleaning_deadline": lambda: returned_after_an_uncalled_wave(0.1),
    "notice_held_back_after_a_rest": lambda: in_the_first(rested_then_held_back, hide=ALL_RHO, wall=functools.partial(pace, c=0.0006)),
    "first_notice_of_a_late_worker_held_back": lambda: halt(lambda s: {"born": {2: 4.0}, "late": {"2": 4.8}, "rss": after(7.6, (LIMITS["rss"] + 4096, 0.00031, None))}, done_first=(9, 9, 0, 9)),
    "rows_without_labels": lambda: folder(tweak=without_labels),
    "worker_held_by_one_task_until_a_stop": lambda: folder(ALL_RHO, 0, stops_among_the_rows, done_first=(150, 150, 150, 63)),
    "unit_of_895_s_in_a_wave_that_ended": lambda: folder(happens={0: lambda s: last_task_ends(s, -5.0)}),
    "first_unit_lost_a_row_before_a_stop": lambda: folder(ALL_RHO, 0, and_lost(slower_disk, ("done", 40)), done_first=(75, 75, 75, 75)),
    **{name: functools.partial(make, stop) for name, (make, stop, *_) in AT_A_STOP.items()},
    "cost_stop_after_two_units": lambda: folder(ALL_RHO, happens={0: slower_after_a_unit}),
    "unit_first_seen_whole_after_900_s": lambda: folder(ALL_RHO, happens={0: whole_too_late}),
    "only_the_last_unit_left_whole": lambda: folder(ALL_RHO, happens={0: rows_lost_in_all_but_the_last_unit}),
    "late_first_memory_sample_after_a_whole_wave": lambda: folder(happens={3: late_first("rss", 5.4)}, wall=quick),
    "late_first_disk_sample_after_a_whole_wave": lambda: folder(happens={3: late_first("disk", 2.4, 15.3172)}, wall=quick),
    # 유효한데 보류가 되는 실행 — 보류의 확인마다 하나 이상 (`WAITS`). invalid_ 둘은 실행기 스스로 무효로 적는다
    "finished_notice_sent_late": lambda: in_the_first(lambda s: {"late": {task_at(s, 8): 12.0}}),
    "worker_born_late": lambda: in_the_first(lambda s: {"born": {2: 6.0}}),
    "error_notice_held_back": lambda: halt(lambda s: {"late": {ID(PT): 8.0}}, partials={PT: 3}),
    "watch_froze_into_the_deadline": lambda: halt(lambda s: {"asleep": (SHORT - 3.0, 8.0)}, rest=SHORT),
    "worker_fell_at_the_exit": lambda: in_the_first(fell_at_the_exit),
    "workers_left_slowly": lambda: folder(happens={1: lambda s: {"leaving": 20.05}}),
    "workers_left_slowly_after_a_stop": lambda: halt(lambda s: dict(memory(s), leaving=26.0)),
    "invalid_queue_broken_after_everyone_left": lambda: folder(happens={3: lambda s: {"choked": True}}),
    "row_without_its_line": lambda: folder(tweak=one_row(label_failed, "rho|A0|0", 3), happens={1: written_too(-LOOP.BLOCK)}),
    "words_that_are_not_of_a_row": lambda: folder(happens={1: written_too(1025)}),
    "watch_file_counted_twice": lambda: folder(happens={1: counted_twice}),
    "invalid_words_before_the_end_record": lambda: filled("before", 4500, odd={"words": (0, 5000, 0)}),
    "evaluation_with_fifteen_warnings": lambda: folder(tweak=one_row(lambda r: r.update(warnings_n_total=r["warnings_n_total"] - 1))),
    "another_text_among_the_warnings": lambda: folder(tweak=one_row(other_text)),
    "partial_with_a_warning_less": lambda: changed_after(halt(partials={PT: 3}), lambda r: on_part(r, PT, lambda q: q.update(warnings_n_total=31))),
    "more_processor_time_than_time": lambda: folder(tweak=one_row(lambda r: r.update(cpu=r["wall"] + 1.5))),
    "pairs_of_starts_at_four_points": lambda: folder(tweak=pairs),
    "launcher_waited_70_s_longer": lambda: changed_after(folder(), lambda r: waited_longer(r, 70.0)),
    "precheck_of_320_s": lambda: changed_after(folder(), slow_precheck),
    "memory_counted_in_two_ways": lambda: changed_after(folder(), counted_in_two_ways),
    "memory_error_before_the_first_count": lambda: halt(partials={PT: 0}, error=dict(SHORT_OF_MEMORY, traceback=came_by("optimize", 1))),
    "records_written_70_s_later": lambda: folder(odd={"last_time": folder()["END_RECORD"]["deadlines"]["t_rec0"] + 70.0}),
    "run_started_2_s_after_its_header": lambda: changed_after(folder(), lambda r: later(r["HEADER"], "prepare_elapsed_s", -2.0)),
    "reevaluation_failed_on_an_edge": lambda: folder(tweak=one_row(failed_again_on_an_edge, "J_V|A0|1", 3)),
    "reevaluation_of_a_ratio_failed_on_an_edge": lambda: folder(tweak=one_row(failed_again_on_an_edge, "rho|A0|1", 9)),
    "data_of_another_library": lambda: changed_after(folder(), put("HEADER", "consumed", "halfcell", value=sha(b"another last digit"))),
    "start_of_a_worker_lost_in_the_queue": lambda: in_the_first(lost(("worker_start", "2"))),
    "invalid_finished_notice_lost_in_the_queue": lambda: folder(happens={3: lost(("done", 40))}),
    "both_notices_of_a_task_lost_in_the_queue": lambda: in_the_first(lost(("start", 41), ("done", 41)), hide={"rho|A0|0": PRE}),
    "last_word_of_a_worker_lost_in_the_queue": lambda: folder(happens={3: lost(("worker_end", "2"))}),
    "return_notice_lost_in_the_queue": lambda: folder(happens={3: lost(("returned", 40))}),
    "notices_lost_while_they_piled_up": lambda: in_the_first(lost_while_piled_up, wall=hasty),
    "worker_that_could_not_say_a_word": lambda: folder(AFTER1, happens={2: silent}),
    "both_notices_of_a_task_lost_before_a_stop": lambda: halt(and_lost(memory, ("start", 10), ("done", 10)), done_first=(9, 9, 9, 9)),
    "start_of_a_worker_lost_before_it_died": lambda: halt(died_before_the_next_task),
    "last_row_lost_before_the_deadline_was_seen": lambda: halt(deadline_with_a_lost_row, rest=SHORT),
    "start_of_a_late_worker_lost_at_the_stop": lambda: halt(born_after_the_stop, done_first=(1, 1, 0, 1)),
    "last_task_lost_before_the_deadline_was_seen": lambda: halt(deadline_with_a_lost_task, rest=SHORT),
    "last_row_lost_just_after_the_stop": lambda: halt(last_row_lost_after_the_stop),
    "worker_broke_after_it_saw_the_deadline": lambda: halt(broke_at_the_end, rest=SHORT),
    "memory_error_before_the_first_warning_was_kept": lambda: changed_after(halt(partials={PT: 1}, error=dict(SHORT_OF_MEMORY, traceback=["reil_c4_h.py:828:fun", "reil_c4_h.py:1056:show"])), short_before_the_first_warning),
    "memory_error_while_the_cells_were_filled": lambda: changed_after(halt(partials={PT: 12}, error=dict(SHORT_OF_MEMORY, stage="ours")), lambda r: on_part(r, PT, short_while_filling)),
    "linear_algebra_failed_in_an_early_evaluation": lambda: changed_after(folder(ALL_RHO, 0, partials={EARLY: 5}, done_first=EARLY, error=UNCLASSIFIED), failed_in_linear_algebra),
    "linear_algebra_failed_in_the_first_evaluation": lambda: changed_after(folder(ALL_RHO, 0, partials={FIRST: 2}, done_first=FIRST, error=UNCLASSIFIED), failed_in_the_first_evaluation),
    "rows_that_came_back_in_rare_ways": lambda: read_back(folder(tweak=returned_rarely)),
    "failures_in_linear_algebra_left_in_the_rows": lambda: folder(tweak=failures_in_linear_algebra),
    "values_lost_before_the_failures": lambda: folder(tweak=lost_before_they_failed),
    "stopped_just_after_a_value_was_lost": lambda: changed_after(halt(partials={PT: POINTS + 1}, error=IN_THE_SOLVER), lambda rec: on_part(rec, PT, not_finite(1))),
    "one_value_not_finite_on_an_edge": lambda: read_back(folder(tweak=not_finite_on_an_edge)),
    "rule_failed_twice": lambda: halt(rule_failed_twice),
    "rule_failed_twice_after_closing_a_unit": lambda: in_the_first(closed_then_failed_twice, hide=ALL_RHO),
    "rule_failed_twice_after_telling_a_slow_unit": lambda: halt(told_a_slow_unit_then_failed_twice),
    "one_more_word_after_the_last_end": lambda: in_the_first(one_more_word),
    "one_more_word_before_the_last_end": lambda: folder(happens={3: one_more_word_before_the_last_end}),
    "error_and_one_more_word": lambda: halt(lambda s: {"again": {1: WORKER_EVENT}}, {PT: 3}),
    "four_errors_and_four_more_words": lambda: halt(lambda s: {"again": dict.fromkeys(range(4), WORKER_EVENT)}, {PT + k: 3 for k in range(4)}),
    "failure_named_like_a_stop": lambda: folder(tweak=one_row(named_like("MemoryError"), "J_D|A0|1", 9)),
    "label_failure_named_like_a_stop": lambda: folder(tweak=one_row(named_like("OSError", "label_error"), "rho|A0|1", 9)),
    "stop_named_like_an_ordinary_failure": lambda: halt(partials={PT: 12}, error=dict(IN_THE_SOLVER, type="ValueError")),
    "row_misjudged_for_lack_of_memory": lambda: halt(misjudged(1028)),
    "row_misjudged_in_the_first_wave": lambda: in_the_first(misjudged(300), hide=ALL_RHO),
    "row_judged_again_for_lack_of_memory": lambda: halt(judged_again(1026)),
    "failed_row_judged_again_for_lack_of_memory": lambda: halt(judged_again(1026), tweak=one_row(lambda r: solver_error(r, 12), "rho|A0|1", 2)),
    "two_rows_judged_again_in_the_first_wave": lambda: in_the_first(judged_again(300, 297), hide=ALL_RHO),
    "bounds_of_a_row_refused_for_lack_of_memory": lambda: folder(tweak=one_row(bounds_refused, "J_D|A0|1", 9)),
    "sample_missing_from_the_summary": lambda: changed_after(folder(), largest_sample_unread),
    "last_word_left_unread": lambda: folder(happens={3: last_word_unread}),
    "completion_not_compared_before_the_end_record": lambda: changed_after(folder(), uncompared("J_V|A1|0", ("END_RECORD",))),
    "completion_not_compared_after_the_end_record": lambda: changed_after(folder(), uncompared("J_V|A1|0", ("RUN_A",))),
    "completion_of_an_unfinished_unit_not_compared": lambda: changed_after(halt(), uncompared("rho|A0|1")),
    "number_told_by_its_type_in_a_slow_unit": lambda: changed_after(halt(), typed),
    "number_told_by_its_type_in_a_cost_stop": lambda: changed_after(folder(AFTER1, happens={2: slow_evaluations}), typed),
    "number_told_by_its_type_in_a_wave_not_started": lambda: changed_after(folder(uncalled=True), typed),
    "stopped_after_a_failure_named_like_a_stop": lambda: changed_after(halt(partials={PT: 12}, error=dict(STOP_ERROR, stage="ours")), lambda r: on_part(r, PT, lambda q: (ended_by_its_error(q), q["error"].update(type="MemoryError")))),
    # 정정 기록에서 더한 것 — 거부하는 새 경우와 이웃한, 나올 수 있는 기록
    "returned_beside_a_number_that_nothing_gives": lambda: folder(tweak=one_row(moved_to(0.12500000000000006, 0.99), run=0)),
    "start_returned_by_two_objectives": told_of(3, J_V=came_back(0, 3.0, 0), rho=came_back(0, 3.0, 0)),
    "evaluated_again_a_little_closer": lambda: folder(tweak=closer_again),
    "stopped_in_the_last_evaluation": lambda: halt(partials={PT: MAXFEV}),
    "disk_sample_over_the_limit_left_uncounted": lambda: changed_after(NORMAL["late_first_disk_sample_after_a_whole_wave"](), sample_left_uncounted),
    "rows_that_never_saw_a_value": lambda: read_back(folder(tweak=never_saw_a_value)),
    "values_beside_the_points_that_failed": lambda: folder(tweak=failed_and_found(*BESIDE_THE_FAILURES)),
    "reevaluation_failed_at_a_point_that_had_failed": lambda: folder(tweak=failed_at_the_same_point),
    "value_at_a_second_point_that_was_never_evaluated": lambda: folder(tweak=failed_and_found(("A0", 18, in_util(2), ("J_V|A0|0", 16), nine_of(18)[1], 3.5))),
    "converged_a_hair_over_the_tolerance": lambda: folder(tweak=a_hair_over_the_tolerance),
    "stopped_a_hair_inside_the_tolerance": lambda: changed_after(halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=UNCLASSIFIED), lambda rec: on_part(rec, PT, lambda q: q.update(x=[*q["x"][:2], 0.2501464974025106, 0.2500464974035106]))),
    "partials_that_came_back_to_the_points_of_other_rows": came_back_to_other_rows,
    "stopped_where_other_rows_had_a_value": stopped_where_others_had_a_value,
    "linear_algebra_failed_in_the_second_evaluation": lambda: changed_after(folder(ALL_RHO, 0, partials={7: 2}, done_first=7, error=UNCLASSIFIED), functools.partial(failed_in_linear_algebra, n=2, tid=7)),
    "better_value_than_the_ninth_that_was_closer": three_others_tell("A0", 83, 1, 5.0),
    "stopped_after_the_value_was_recalculated": stopped_after_the_recalculation,
    "linear_algebra_failed_before_the_better_value": returned_early(11, 5, 1, 1.011, (9, 3, 3.5), (10, 7, 0.5)),
    "linear_algebra_failed_where_a_closer_point_was_worse": returned_early(16, 6, 5, 1.5, (15, 1, 3.5)),
    "ratio_of_a_partial_that_multiplies_back_to_less_than_its_part": ratio_that_multiplies_back_to_less,
}
HELD_IN = dict(missing_stop=4, unit_verdict=4, row_result=6, row_type=6, entry_task=7, entry_form=7, partial_type=7, partial_no_call_error=7, twin_rows=7, handoff_list=8, handoff_unobserved=8, nothing_checked=8, stop_text=9, rule_record=9, resources_copy=9, post_items=9, header_copy=12, deadline_copy=12,
               launcher_copy=12, loop_relation=13, output_size=13)      # 보류의 확인이 든 번호


def W(*places):
    """보류의 기대 — 걸리는 확인 전부, 본 차례대로 ((번호, 이름, 자리), …). 자리의 글로 고르고, 글이 없으면 이름으로, 두 이름이 같은 글을 쓰면 '이름 자리' 로 고른다."""
    out = []
    for at in places:
        some = [(HELD_IN[name], name, where) for name, where in HOLD if at in (where, name, f"{name} {where}")]
        assert len(some) == 1, at
        out += some
    return tuple(out)


LATE_NOTE, REST, LOST, SPOKEN, IN_A_STOP, ONE_MORE = "완료 통지가 늦은 정도", "쉬지 않는 작업자", "빠진 통지", "돌아온 행의 수", "멈춘 wave 의 unit", "마지막 말 뒤의 메모리 오류"
WAITS = {                                                              # 정상 기록 가운데 받음이 아니라 보류가 되는 것 → 걸리는 확인 전부
    "first_wave_stop_midway": W(IN_A_STOP),
    "stopped_after_all_rows_finished": W(IN_A_STOP),
    "error_read_long_after": W(IN_A_STOP),
    "notices_held_back_at_the_stop": W(IN_A_STOP),
    "dead_worker_while_the_others_went_on": W(IN_A_STOP),
    "notice_held_back_after_a_rest": W(IN_A_STOP),
    "worker_held_by_one_task_until_a_stop": W(IN_A_STOP),
    "unit_of_895_s_in_a_wave_that_ended": W("900 s 바로 아래"),
    "first_unit_lost_a_row_before_a_stop": W(IN_A_STOP, LOST),
    "linear_algebra_failed_in_an_early_evaluation": W(IN_A_STOP),
    **{name: W(IN_A_STOP) for name in AT_A_STOP},
    "unit_first_seen_whole_after_900_s": W("900 s 바로 아래", IN_A_STOP),
    "only_the_last_unit_left_whole": W(IN_A_STOP, LOST),
    **dict.fromkeys(("late_first_memory_sample_after_a_whole_wave", "late_first_disk_sample_after_a_whole_wave"), W(IN_A_STOP)),
    "cost_stop_after_two_units": W(IN_A_STOP),
    "unit_that_took_895_s": W("900 s 바로 아래", IN_A_STOP),
    "last_task_seen_too_late": W("900 s 바로 아래", IN_A_STOP),
    "notices_lost_at_the_stop": W(IN_A_STOP),
    "returned_just_before_the_cleaning_deadline": W("정리 마감"),
    "rows_accepted_within_the_tolerance": W("끝자리 좌표의 두 수"),
    "finished_notice_sent_late": W(LATE_NOTE),
    "worker_born_late": W(REST),
    "error_notice_held_back": W("멈출 일이 난 뒤"),
    "watch_froze_into_the_deadline": W("마지막 표본 뒤"),
    "worker_fell_at_the_exit": W("스스로 끝난 작업자의 코드"),
    "workers_left_slowly": W("돌아온 때의 위쪽 끝"),
    "workers_left_slowly_after_a_stop": W("돌아온 때의 위쪽 끝"),
    "invalid_queue_broken_after_everyone_left": W("깨진 큐"),
    "row_without_its_line": W(SPOKEN),
    "words_that_are_not_of_a_row": W(SPOKEN),
    "watch_file_counted_twice": W("줄지 않음", SPOKEN),
    "invalid_words_before_the_end_record": W("끝 기록을 쓰기 전", SPOKEN),
    "evaluation_with_fifteen_warnings": W("row_type 경고와 평가 수"),
    "another_text_among_the_warnings": W("row_type 경고와 평가 수"),
    "partial_with_a_warning_less": W("partial_type 경고와 평가 수"),
    "more_processor_time_than_time": W("프로세서 시간"),
    "pairs_of_starts_at_four_points": W("다른 시작점의 같은 점"),
    "launcher_waited_70_s_longer": W("기다린 시간의 위쪽"),
    "precheck_of_320_s": W("기다리는 한도의 아래쪽"),
    "memory_counted_in_two_ways": W("메모리"),
    "memory_error_before_the_first_count": W("세기 앞의 메모리 오류"),
    "records_written_70_s_later": W("마지막 반환 뒤"),
    "run_started_2_s_after_its_header": W("준비의 끝의 위쪽"),
    "reevaluation_failed_on_an_edge": W("끝자리 좌표의 재평가 오류"),
    "reevaluation_of_a_ratio_failed_on_an_edge": W("끝자리 좌표의 재평가 오류"),
    "data_of_another_library": W("읽은 자료의 지문"),
    "start_of_a_worker_lost_in_the_queue": W(LOST),
    "invalid_finished_notice_lost_in_the_queue": W("끝나지 않은 작업", LOST),
    "both_notices_of_a_task_lost_in_the_queue": W("끝나지 않은 작업", LOST),
    "last_word_of_a_worker_lost_in_the_queue": W(IN_A_STOP, LOST),
    "notices_lost_while_they_piled_up": W(LOST, SPOKEN),
    "worker_that_could_not_say_a_word": W(LOST),
    "both_notices_of_a_task_lost_before_a_stop": W(LOST),
    "start_of_a_worker_lost_before_it_died": W(LOST),
    "last_row_lost_before_the_deadline_was_seen": W(LOST),
    "start_of_a_late_worker_lost_at_the_stop": W(LOST),
    "last_task_lost_before_the_deadline_was_seen": W(LOST),
    "last_row_lost_just_after_the_stop": W(LOST),
    "memory_error_before_the_first_warning_was_kept": W("메모리 오류로 끊긴 칸"),
    "memory_error_while_the_cells_were_filled": W("메모리 오류로 끊긴 칸"),
    "one_value_not_finite_on_an_edge": W("끝자리 좌표의 두 수"),
    "rule_failed_twice": W("tick 이 없는 부름"),
    "rule_failed_twice_after_closing_a_unit": W("tick 이 없는 부름", IN_A_STOP),
    "rule_failed_twice_after_telling_a_slow_unit": W("tick 이 없는 부름"),
    "one_more_word_after_the_last_end": W(ONE_MORE),
    "one_more_word_before_the_last_end": W(ONE_MORE, IN_A_STOP),
    "four_errors_and_four_more_words": W(ONE_MORE),
    "failure_named_like_a_stop": W("row_type 오류의 이름"),
    "label_failure_named_like_a_stop": W("row_type 오류의 이름"),
    "stop_named_like_an_ordinary_failure": W("entry_form 오류의 이름"),
    "row_misjudged_for_lack_of_memory": W("판정 함수의 메모리 오류"),
    "row_misjudged_in_the_first_wave": W("판정 함수의 메모리 오류", IN_A_STOP),
    "row_judged_again_for_lack_of_memory": W("판정 함수의 메모리 오류"),
    "failed_row_judged_again_for_lack_of_memory": W("판정 함수의 메모리 오류"),
    "two_rows_judged_again_in_the_first_wave": W("판정 함수의 메모리 오류", IN_A_STOP),
    "bounds_of_a_row_refused_for_lack_of_memory": W("불리지 않음"),
    "sample_missing_from_the_summary": W("표본의 요약"),
    "last_word_left_unread": W("다 읽지 못한 큐"),
    **{f"completion_{name}": W("완료 대조의 메모리 오류") for name in ("not_compared_before_the_end_record", "not_compared_after_the_end_record", "of_an_unfinished_unit_not_compared")},
    **{f"number_told_by_its_type_in_a_{name}": W("수 대신 적힌 이름") for name in ("slow_unit", "cost_stop", "wave_not_started")},
    "stopped_after_a_failure_named_like_a_stop": W("partial_type 오류의 이름"),
    "disk_sample_over_the_limit_left_uncounted": W("세지 않은 용량 표본", IN_A_STOP),
    "values_lost_before_the_failures": W("값이 없던 행"),
    "rows_that_never_saw_a_value": W("값이 없던 행"),
    "reevaluation_failed_at_a_point_that_had_failed": W("끝자리 좌표의 재평가 오류"),
    "value_at_a_second_point_that_was_never_evaluated": W("둘째 평가의 오류가 난 점의 값"),
}
FOLDER_ACCEPT = tuple(NORMAL)[:7]
FIRST9 = 128 * 44 + 128 * 9                                           # 77 unit 에서 행 9 의 ρ wave 가 시작하는 작업 번호



def with_the_outer_files(s):
    """바깥 단계 실행기가 6,600 s 마다 같은 폴더에 파일 둘을 쓴다 — 첫 wave 가 길면 그 안에 두 번 든다 (evidence/reil_c4a_20261208/00_outer.py:423 · :488)."""
    return {"others": tuple((REAL["HEADER"]["t_a0"] + LOOP.WATCH_EVERY * k, LOOP.WATCH_BYTES, False) for k in (1, 2))}


def every_row_out_of_budget(r):
    """첫 wave 의 행마다 평가 수를 다 쓴다 — 오래 걸려도 비용 규칙이 멈추지 않는다."""
    return None if r["unit"].startswith("rho|") else out_of_budget(r)


FULL = {"full_complete": lambda: folder(units=UNITS),
        "full_stopped_at_row_9": lambda: folder({"rho|A0|10": PRE}, 10, partials={FIRST9 + 5: 3}, units=UNITS),
        "full_without_the_rho_of_row_10": lambda: folder({"rho|A0|10": PRE}, tweak=lambda r: (no_witness(10)(r), never_called("A1", {7})(r)) and None, units=UNITS),
        "full_with_a_long_first_wave": lambda: folder(units=UNITS, tweak=every_row_out_of_budget, happens={0: with_the_outer_files}, wall=lambda x: pace(x) if x["objective"] == "rho" else 9.5),
        "full_20261208": lambda: rebuilt(True)}                         # 2026-12-08 실행의 행과 감시 줄에 2b 가 더하는 칸을 계산해 채우고 새 봉인의 값으로 지은 것 (한 점으로 모인 행만 `apart` 로 떼어 놓는다)


def seen_in(rec):
    """기록 하나에서 눈에 보이는 것 — 정상 기록이 받아들여진 것만으로는, 그 기록에 제 이름이 말하는 일이 정말 들어 있는지 알 수 없다."""
    v, lines, end = types.SimpleNamespace(rec=rec), rec["SUPERVISOR_A"], rec["RUN_A"]["record"]
    v.lines, v.rows, v.ln = lines, rows_of(rec)[0], lines[-1] if lines else {}
    v.n, v.text, v.why = Counter(r["state"] for r in v.rows), v.ln.get("global_stop_returned") or "", " · ".join(rec["RUN_A"]["validity"]["reasons"])
    v.whole, v.a1 = set(v.n) == {"COMPLETED"}, rec["STORE_A"]["phase_a"].get("J_V|A1|0")
    v.quiet = v.whole and not v.text and not v.why
    v.told = [(e["task_id"], e.get("stage"), e.get("type"), (e.get("partial") or {}).get("n_eval")) for ln in lines for e in ln.get("structural") or []]
    v.parts = [r["structural_partial"] for r in v.rows if "structural_partial" in r]
    v.post = [(f["check"], f["value"]["item"]) for ln in lines for f in ln["post_checks"]]
    v.held = {u: x["reason"] for u, x in rec["STORE_A"]["not_run"].items()}
    v.codes = sorted(set((v.ln.get("exitcodes") or {}).values()), key=str)
    v.after = [r["task_id"] for r in v.rows if r["state"] == "COMPLETED" and v.ln.get("t_stop") and r["t_end"] - v.ln["t0"] > v.ln["t_stop"]]      # 멈춘 뒤에 끝난 행 (마지막 wave)
    v.rss, v.disk = ((v.ln.get("samples") or {}).get(k) or [] for k in ("rss", "disk"))
    v.sizes = (end["output_bytes_after"], rec["META"]["check4"]["bytes"], end["limit_violations"])
    v.end, v.child, v.dl = rec["END_RECORD"], rec["META"]["child"], rec["END_RECORD"]["deadlines"]
    v.ticks = [t for one in rec["RULE_A"]["rules"][-1:] for t in one["ticks"]]
    v.handed = lambda which: len(lines) == 1 and {*rec["RUN_A"]["handoff"]["units"]} == {*[*v.ln["units"]][which]}      # 인계 목록이 하나뿐인 wave 의 이 unit 들인가
    v.no_tick = lambda: (lambda one: one["n_calls"] == len(one["ticks"]) + 1 and ([u for u, at in one["closed_at"].items() if at not in [t[0] for t in one["ticks"]]], [*one["unit_reasons"]]))(rec["RULE_A"]["rules"][-1])      # tick 을 남기지 못한 부름에서 (닫은 unit, 까닭을 적은 unit)
    v.stderr_short_of = lambda n: v.end["stderr_bytes_at_end"]["bytes"] // LOOP.BLOCK == CELLS + len(v.rows) - n      # 다시 평가한 행 하나에 한 덩어리 — 그보다 n 덩어리 적다
    return v


ONE_ERROR, NO_MEMORY, HERE, FULL_AT = "KeyError", "MemoryError", "단계 경계 — 측정 마감", FIRST9 + 5
SHOWS = {                                                              # 정상 기록의 이름 → 그 일이 기록에 있는가
    "complete": lambda v: v.quiet and len(v.rows) == 1280,
    "stopped": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 3)],
    "no_call_row": lambda v: v.quiet and [r["n_eval"] for r in v.rows].count(0) == 9,
    "stopped_no_call_partial": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 0)],
    "rho_precondition": lambda v: v.quiet and "J_D None" in v.held["rho|A0|1"],
    "last_wave_not_started": lambda v: v.ln["supervise_called"] is False and v.n["NOT_STARTED"] == 128,
    "first_wave_stop_no_call": lambda v: len(v.lines) == 1 and v.told == [(1, "optimize", ONE_ERROR, 0)] and not v.n["COMPLETED"],
    "waves_zero": lambda v: not v.lines and not v.rows,
    "zero_denominator_rho_not_run": lambda v: v.quiet and "J_D 0.0" in v.held["rho|A0|0"],
    "first_wave_stop_midway": lambda v: len(v.lines) == 1 and v.told == [(300, "optimize", ONE_ERROR, 2)] and v.n["COMPLETED"] == 300,
    "stopped_after_all_rows_finished": lambda v: v.whole and "초과 (완료 하한)" in v.text,
    "measurement_deadline": lambda v: v.text.startswith(HERE) and not v.told,
    "late_structural_after_the_deadline": lambda v: v.text.startswith(HERE) and v.told == [(PT, "optimize", ONE_ERROR, 3)],
    "partial_with_nan": lambda v: [q["structural_partial"]["fun"] for q in v.rows if "structural_partial" in q][0] != [q["structural_partial"]["fun"] for q in v.rows if "structural_partial" in q][0],
    "first_notice_failed": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 1)] and [q["n_eval_observed"] for q in v.rows if "structural_partial" in q] == ["≥ 0 · 미확인"],
    "stop_rule_event": lambda v: v.told == [(None, "stop_rule", "MemoryError", None)],
    "two_partials": lambda v: v.told == [(1029, "optimize", ONE_ERROR, 3), (1030, "optimize", ONE_ERROR, 2)],
    "partial_without_a_count": lambda v: v.told == [(PT, "ours", ONE_ERROR, None)],
    "stopped_in_reevaluation": lambda v: v.told == [(PT, "reeval", ONE_ERROR, SHAPE["rho"]["n_eval"])],
    "stopped_by_an_unclassified_end": lambda v: v.told == [(PT, "optimize", "UnclassifiedTermination", SHAPE["rho"]["n_eval"])],
    "two_different_errors": lambda v: len(v.told) == 2 and v.told[0][2] != v.told[1][2],
    "rule_event_before_a_partial": lambda v: [t[0] for t in v.told] == [None, PT],
    "worker_event": lambda v: v.told == [(None, None, "MemoryError", None)],
    "wave_that_never_began": lambda v: v.ln["supervise_called"] and "전에 시작하지 못했다" in v.text and v.n["NOT_STARTED"] == 128,
    "cost_stop": lambda v: v.text.startswith("비용 중단"),
    "unit_over_900_s": lambda v: "초과 (진행 중)" in v.text and v.n["NOT_STARTED"] > 0,
    "memory_stop": lambda v: v.text.startswith("메모리 표본") and v.rss[-1]["value"] > LIMITS["rss"] and not v.after,
    "late_memory_sample": lambda v: v.text.startswith("메모리 늦은 성공 표본") and v.rss[-1]["latency"] > LIMITS["rss_gap"],
    "dead_worker": lambda v: v.text.startswith("작업자 1 비정상 종료") and -9 in v.codes,
    "dead_worker_with_a_long_text": lambda v: v.text.startswith("작업자 1 비정상 종료") and 1 in v.codes and (v.disk[-1]["value"][0] - v.disk[-2]["value"][0]) % LOOP.BLOCK == 9216 % LOOP.BLOCK,
    "slow_unit_in_a_stopped_wave": lambda v: v.whole and v.text.startswith(HERE) and ("P5", "EXCEEDED_900") in v.post,
    "rows_without_a_witness": lambda v: not v.text and Counter((r["witness"], r["n_nonfinite"], began_inside(r), never_inside(r)) for r in v.rows if r["witness"] != "valid")
        == {("invalid:NONFINITE", MAXFEV // 2, False, True): 1, ("invalid:INFEASIBLE_RETURN", 0, False, True): 1, ("invalid:INFEASIBLE_RETURN", 2, False, False): 1},
    "starts_without_a_value": lambda v: not v.text and {(r["objective"], r["run_id"], r["x"] == r["x_base"], began_inside(r)) for r in v.rows if r["witness"] != "valid"}
        == {("J_V", 4, True, True), ("rho", 4, True, True), ("J_D", 5, False, False)} and sorted(r["n_nonfinite"] for r in v.rows if r["n_nonfinite"]) == [POINTS, *[MAXFEV // 2] * 3],
    "own_start_returned_by_all_three": lambda v: not v.text and sorted((r["objective"], began_inside(r)) for r in v.rows if r["x"] == r["x_base"]) == [("J_D", True), ("J_V", True), ("rho", True)],
    "ratio_over_a_denominator_near_zero": lambda v: not v.text and {r["unit"] for r in v.rows if r["value"] == TINY} == {"J_V|A0|0", "J_V|A1|0", "J_D|A0|1"} and
        [(r["unit"], r["n_nonfinite"]) for r in v.rows if r["n_nonfinite"]] == [("rho|A0|0", MAXFEV - 1), ("rho|A0|1", MAXFEV - 1)],
    "unit_that_took_895_s": lambda v: v.told == [(259, "optimize", ONE_ERROR, 3)] and 890.0 < max(r["t_end"] for r in v.a1) - v.lines[0]["t0"] - min(r["t_start_rel"] for r in v.a1) < 900.0,
    "last_task_seen_too_late": lambda v: v.whole and "초과 (진행 중)" in v.text and "미완 1 " in v.text and not v.post,
    "first_notice_came_after_the_stop": lambda v: "초과 (진행 중)" in v.text and f"첫 시작 {min(r['t_start_rel'] for r in v.rows if r['task_id'] >= PT - 5 and r.get('t_start_rel') is not None):.3f}" not in v.text,
    "task_finished_just_after_the_stop": lambda v: v.text.startswith("메모리 표본") and len(v.after) == 1,
    "workers_saw_the_deadline_too": lambda v: v.text.startswith(HERE) and len(v.ln["worker_deadline"]) > 0,
    "failed_memory_sample": lambda v: v.text.startswith("메모리 감시 실패") and v.rss[-1]["error"] is not None,
    "memory_gap_during_a_disk_sample": lambda v: v.text.startswith("메모리 공백 (확인") and v.disk[-1]["latency"] > LIMITS["rss_gap"],
    "cost_stop_when_a_unit_was_slow_too": lambda v: v.text.startswith("비용 중단") and "rho|A0|2" in v.rec["RULE_A"]["rules"][-1]["unit_reasons"],
    "rows_accepted_within_the_tolerance": lambda v: [r["feasibility_class"] for r in v.rows].count("numerically_accepted") == 2 and sum(r["fun"] != r["value"] for r in v.rows) == 1,
    "rows_that_failed_early_together": lambda v: v.quiet and [(r["unit"], r["run_id"]) for r in v.rows if r["n_eval"] == 4] == [("J_D|A0|1", 7), ("J_V|A0|1", 7), ("rho|A0|1", 7)],
    "row_cut_before_its_warnings": lambda v: v.quiet and [r["n_eval"] - r["warnings_n_total"] // 16 for r in v.rows].count(1) == 1,
    "same_result_from_other_starts": lambda v: v.quiet and max(Counter(str([r["unit"], r["x"]]) for r in v.rows).values()) == 7,
    "many_rows_at_one_corner": lambda v: v.quiet and sum(r["x"] == CORNER for r in v.rows) == 40,
    "optimizer_failed_after_the_ninth_evaluation": lambda v: v.quiet and [r["unit"] for r in v.rows if r["error"] and (r["n_eval"], r["error"]["origin"]) == (9, "optimizer")] == ["J_V|A0|1"],
    "failures_in_linear_algebra_left_in_the_rows": lambda v: v.quiet and sorted((r["objective"], r["run_id"], r["n_eval"], r["error"]["origin"]) for r in v.rows if r["error"] and r["error"]["type"] == "LinAlgError")
        == [("J_D", 7, 2, "util"), ("J_D", 9, 9, "optimizer"), ("J_V", 7, 2, "util"), ("J_V", 8, 10, "util"), ("rho", 7, 2, "util")],
    "values_lost_before_the_failures": lambda v: v.quiet and sorted((r["objective"], r["run_id"], r["n_eval"], r["n_nonfinite"]) for r in v.rows if r["error"]) == [("J_D", 7, 4, 1), ("J_V", 7, 4, 1), ("J_V", 8, 9, 9), ("J_V", 9, 10, 9), ("rho", 7, 4, 2), ("rho", 8, 9, 9), ("rho", 9, 10, 9)],
    "stopped_just_after_a_value_was_lost": lambda v: v.told == [(PT, "optimize", "MemoryError", 10)] and [r["structural_partial"]["n_nonfinite"] for r in v.rows if "structural_partial" in r] == [1],
    "rows_that_failed_later_in_their_own_ways": lambda v: v.quiet and sorted((r["unit"], r["run_id"], r["n_eval"], r["error"]["origin"]) for r in v.rows if r["error"]) == [("J_D|A0|1", 7, 60, "util"), ("J_V|A0|1", 7, 50, "util"), ("rho|A0|1", 7, 9, "optimizer")],
    "stopped_after_an_early_failure_was_recorded": lambda v: v.told == [(1031, "ours", ONE_ERROR, 4)] and [r["structural_partial"]["termination"] for r in v.rows if "structural_partial" in r] == ["solver_error"]
        and [(r["unit"], r["warnings_n_total"]) for r in v.rows if r["state"] == "COMPLETED" and r["n_eval"] == 4] == [("J_D|A0|1", 48), ("J_V|A0|1", 48)],
    "stopped_in_util": lambda v: v.told == [(PT, "optimize", NO_MEMORY, 3)] and "(util · optimize)" in v.text,
    "stopped_in_the_optimizer": lambda v: v.told == [(PT, "optimize", NO_MEMORY, 12)] and "(optimizer · optimize)" in v.text,
    "row_stopped_in_the_evaluation_that_failed_in_the_others": lambda v: {r["task_id"]: (r["state"], r.get("n_eval"), r.get("n_eval_observed")) for r in v.rows if r["task_id"] in (391, 519, 1031)}
        == {391: ("COMPLETED", 4, None), 519: ("COMPLETED", 4, None), 1031: ("STARTED_INTERRUPTED", None, "≥ 4 · 미확인")},
    "notices_piled_up": lambda v: v.quiet and max(ln["samples"]["rss"][-1]["t_after"] - max(r["t_end"] - ln["t0"] for u in ln["units"] for r in v.rec["STORE_A"]["phase_a"][u]) for ln in v.lines) > 5.0,
    "error_read_long_after": lambda v: v.told == [(700, "optimize", ONE_ERROR, 3)] and v.ln["t_stop"] - (v.ln["structural"][0]["t"] - v.ln["t0"]) > 5.0,
    "notices_lost_at_the_stop": lambda v: v.text.startswith("메모리 표본") and v.ln["t_stop"] - max(r["t_end"] - v.ln["t0"] for r in v.rows if r["state"] == "COMPLETED") > 5.0,
    "notices_held_back_at_the_stop": lambda v: v.text.startswith("메모리 표본") and 4.0 < v.ln["t_stop"] - max(r["t_end"] - v.ln["t0"] for r in v.rows if r["state"] == "COMPLETED" and r["worker"] == 2) < 5.0,
    "dead_worker_while_the_others_went_on": lambda v: v.text.startswith("작업자 1 비정상 종료") and v.ln["t_stop"] - v.rec["RULE_A"]["rules"][0]["ticks"][-1][0] > LOOP.AFTER_LAST,
    "request_path_written_another_way": lambda v: v.quiet and "/../" in v.rec["META"]["request"],
    "ledger_grew_after_the_precheck": lambda v: v.quiet and v.rec["PRECHECK"]["approval"]["ledger_sha256"] != v.rec["HEADER"]["approval"]["ledger_sha256"],
    "warnings_of_another_environment": lambda v: v.quiet and {r["warnings_n_total"] / r["n_eval"] for r in v.rows} == {15.0} and v.rec["mat"]["stderr_bytes"] == (LOOP.BLOCK + LONGER_PATH) * (CELLS + 1280),
    "invalid_disk_stop": lambda v: v.text.startswith("디스크 표본:") and v.disk[-1]["value"][1] < LIMITS["disk_free"],
    "invalid_output_over_the_limit_in_a_wave": lambda v: v.text.startswith("디스크 표본:") and v.disk[-1]["value"][0] > LIMITS["disk_new"],
    "invalid_rule_error": lambda v: v.text.startswith("StopRule_A 내부 예외") and "내부 예외 1 회" in v.why,
    "invalid_bad_wall_time": lambda v: v.whole and v.post == [("P4", "wall"), ("P5", "UNDETERMINED")],
    "invalid_two_bad_wall_times": lambda v: v.whole and v.post == [("P4", "wall")] * 2 + [("P5", "UNDETERMINED")] * 2,
    "invalid_format_error": lambda v: v.text.startswith("비용 표본 형식 오류") and ("P4", "format") in v.post,
    "invalid_process_left_behind": lambda v: v.whole and v.ln["owned_alive_after"] == 1 and v.post == [("P1", "owned_alive_after")],
    "invalid_queue_left_unread": lambda v: v.ln["drain_ok"] is False and v.post == [("P1", "drain_ok")],
    "invalid_child_killed_at_the_limit": lambda v: v.ln["owned_alive_after"] == 1 and v.rec["META"]["child"]["rc"] == -9 and v.rec["META"]["child"]["group"]["status"] == "alive",
    "invalid_output_over_the_limit_after_a_wave": lambda v: v.whole and v.post == [("P6", "disk_new")],
    "invalid_disk_check_failed_after_a_wave": lambda v: v.whole and v.post == [("P6", "sample_error")],
    "invalid_input_changed_at_the_end": lambda v: v.whole and v.why == "사전 대조 — 끝 식별 변화 ['scripts/reil_p0.py']",
    "invalid_arrays_changed_at_the_end": lambda v: v.whole and v.why == "사전 대조 — 끝 식별 변화 ['ARRAYS_MANIFEST.json']",
    "invalid_inputs_not_read_again_at_the_end": lambda v: v.whole and all(n in v.why for n in ("ARRAYS_MANIFEST.json", "LFP_Data.xlsx", "scripts/reil_p0.py")),
    "invalid_returned_too_late": lambda v: v.whole and v.why.startswith("D_clean — "),
    "invalid_too_large_after_the_end_record": lambda v: v.whole and v.sizes[2] == ["size"] and v.sizes[0] > LIMITS["disk_new"],
    "invalid_too_late_after_the_end_record": lambda v: v.whole and v.sizes[2] == ["time"],
    "invalid_too_large_and_too_late_after_the_end_record": lambda v: v.whole and v.sizes[2] == ["size", "time"],
    "launcher_size_check_failed": lambda v: v.quiet and v.sizes[0] <= LIMITS["disk_new"] < v.sizes[1],
    "launcher_postcheck_failed": lambda v: v.quiet and v.rec["META"]["postcheck"]["ok"] is False,
    "returned_just_before_the_cleaning_deadline": lambda v: 0 < v.dl["D_clean"] - v.dl["t_rec0"] < 0.2 and v.rec["RUN_A"]["handoff"]["units"] and v.dl["t_a0"] + v.child["wait_s"] > v.dl["D_clean"],
    "notice_held_back_after_a_rest": lambda v: v.text.startswith("메모리 표본 ") and len(v.lines) == 1 and v.n["STARTED_INTERRUPTED"] > 0,
    "first_notice_of_a_late_worker_held_back": lambda v: v.text.startswith("메모리 표본 ") and set(v.ln["workers"]) == {"0", "1", "3"} and v.ln["t_stop"] > 7.6,
    "rows_without_labels": lambda v: v.quiet and Counter(("label_error" in r) for r in v.rows if r["n_out_PE"] == "미확인") == {True: 1, False: 1},
    "worker_held_by_one_task_until_a_stop": lambda v: v.text.startswith("메모리 표본 ") and len(v.rec["RUN_A"]["handoff"]["units"]) == 1 and v.ln["t_stop"] - min(r["t_start_rel"] for r in v.rows if r["state"] == "STARTED_INTERRUPTED") > 60,
    "unit_of_895_s_in_a_wave_that_ended": lambda v: v.quiet and len(v.lines) == 4 and [round(max(r["t_end"] for r in rs) - v.lines[0]["t0"] - min(r["t_start_rel"] for r in rs)) for rs in [v.rec["STORE_A"]["phase_a"][[*v.lines[0]["units"]][-1]]]] == [895],
    "first_unit_lost_a_row_before_a_stop": lambda v: v.text.startswith("디스크 늦은 성공 표본 — ") and v.handed(slice(1, 2)),
    **{name: functools.partial(lambda text, which, v: text in v.text and v.handed(which), text, which) for name, (_, _, text, which) in AT_A_STOP.items()},
    "unit_first_seen_whole_after_900_s": lambda v: v.whole and "미확인 (완료 관측 지연)" in v.text and not v.post and v.handed(slice(None)),
    "only_the_last_unit_left_whole": lambda v: "비정상 종료 (exitcode 0)" in v.text and v.n["STARTED_INTERRUPTED"] == len(v.ln["units"]) - 1 and v.handed(slice(-1, None)),
    "late_first_memory_sample_after_a_whole_wave": lambda v: v.whole and v.text.startswith("메모리 첫 표본 지연 — ") and len(v.rss) == 1 and not v.disk and set(v.ln["units"]) <= set(v.rec["RUN_A"]["handoff"]["units"]),
    "late_first_disk_sample_after_a_whole_wave": lambda v: v.whole and v.text.startswith("디스크 첫 표본 지연 — ") and len(v.rss) == len(v.disk) == 1 and set(v.ln["units"]) <= set(v.rec["RUN_A"]["handoff"]["units"]),
    "cost_stop_after_two_units": lambda v: v.text.startswith("비용 중단") and v.handed(slice(0, 2)),
    "finished_notice_sent_late": lambda v: v.quiet and v.lines[0]["t_stop"] - max(r["t_end"] - v.lines[0]["t0"] for r in v.rows if r["task_id"] <= v.lines[0]["task_ids"][1]) > 5,
    "worker_born_late": lambda v: v.quiet and min(r["t_start"] for r in v.rows if r["worker"] == 2) - v.lines[0]["t0"] > 6,
    "error_notice_held_back": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 3)] and v.ln["t_stop"] - (v.ln["structural"][0]["t"] - v.ln["t0"]) > 7,
    "watch_froze_into_the_deadline": lambda v: v.text.startswith("단계 경계 — ") and v.ln["t_stop"] - (max(x["t_after"] for x in (*v.rss, *v.disk)) - v.ln["t0"]) > 7,
    "worker_fell_at_the_exit": lambda v: v.quiet and sorted(v.lines[0]["exitcodes"].values()) == [-11, 0, 0, 0],
    "workers_left_slowly": lambda v: v.quiet and v.lines[1]["t_return"] - v.lines[1]["t0"] - v.lines[1]["t_stop"] > 20,
    "workers_left_slowly_after_a_stop": lambda v: v.text.startswith("메모리 표본 ") and v.ln["t_return"] - v.ln["t0"] - v.ln["t_stop"] > 26,
    "invalid_queue_broken_after_everyone_left": lambda v: v.whole and v.ln["drain_ok"] is False and v.codes == [0],
    "row_without_its_line": lambda v: v.quiet and v.stderr_short_of(1) and sum("label_error" in r for r in v.rows) == 1,
    "words_that_are_not_of_a_row": lambda v: v.quiet and v.stderr_short_of(0) and v.end["stderr_bytes_at_end"]["bytes"] % LOOP.BLOCK == 1025,
    "watch_file_counted_twice": lambda v: v.quiet and any(b["value"][0] < a["value"][0] for ln in v.lines for a, b in zip(ln["samples"]["disk"], ln["samples"]["disk"][1:])),
    "invalid_words_before_the_end_record": lambda v: v.whole and v.sizes[2] == ["size"] and v.end["records_before_end"]["record_state"] == "COMPLETE",
    "evaluation_with_fifteen_warnings": lambda v: v.quiet and [r["warnings_n_total"] - 16 * r["n_eval"] for r in v.rows if r["warnings_n_total"] != 16 * r["n_eval"]] == [-1],
    "another_text_among_the_warnings": lambda v: v.quiet and sorted(Counter(len(r["warnings"]) for r in v.rows)) == [3, 4],
    "partial_with_a_warning_less": lambda v: v.ln["structural"][0]["partial"]["warnings_n_total"] == 31,
    "more_processor_time_than_time": lambda v: v.quiet and sum(r["cpu"] > r["wall"] + 1 for r in v.rows) == 1,
    "pairs_of_starts_at_four_points": lambda v: v.quiet and sorted(n for n in Counter(repr(r["x"]) for r in v.rows if r["unit"] == "J_V|A0|1").values() if n > 1) == [2] * (SAME_ENDS // 2),
    "launcher_waited_70_s_longer": lambda v: v.quiet and v.child["wait_s"] - (v.rec["RUN_A"]["record"]["final_snapshot"] - v.dl["t_a0"]) > 70,
    "precheck_of_320_s": lambda v: v.quiet and TIMES["child_wait"] - v.child["timeout_s"] == 320,
    "memory_counted_in_two_ways": lambda v: v.quiet and max(x["value"] for ln in v.lines for x in ln["samples"]["rss"]) > 5120 * v.rec["META"]["child_maxrss_kib"] + LEFT_OVER_B,
    "memory_error_before_the_first_count": lambda v: v.told == [(PT, "optimize", NO_MEMORY, 0)] and any(x.endswith(":fun") for x in v.ln["structural"][0]["traceback"]),
    "records_written_70_s_later": lambda v: v.quiet and v.rec["RUN_A"]["record"]["final_snapshot"] - v.dl["t_rec0"] == 70,
    "run_started_2_s_after_its_header": lambda v: v.quiet and v.dl["t_run0"] - v.dl["t_a0"] - v.rec["HEADER"]["prepare_elapsed_s"] > 2,
    "reevaluation_failed_on_an_edge": lambda v: v.quiet and [on_the_edge(r["x"], box_of(r["region"])) for r in v.rows if r.get("reeval_error")] == [True],
    "reevaluation_of_a_ratio_failed_on_an_edge": lambda v: v.quiet and [(r["unit"], r["components"]) for r in v.rows if r.get("reeval_error")] == [("rho|A0|1", None)],
    "data_of_another_library": lambda v: v.quiet and v.rec["HEADER"]["consumed"]["halfcell"] != REAL["HEADER"]["consumed"]["halfcell"],
    "start_of_a_worker_lost_in_the_queue": lambda v: v.quiet and sorted(v.lines[0]["workers"]) == ["0", "1", "3"],
    "invalid_finished_notice_lost_in_the_queue": lambda v: not v.text and v.why == "ROW_INTEGRITY_A — 구조적 행 오류가 있는 run unit ['rho|A0|2'] (전체 1)" and v.n == {"COMPLETED": 1279, "STARTED_INTERRUPTED": 1} and set(v.codes) == {0},
    "both_notices_of_a_task_lost_in_the_queue": lambda v: not v.text and not v.why and v.n["NOT_STARTED"] == 1 and len(v.lines) == 3,
    "last_word_of_a_worker_lost_in_the_queue": lambda v: v.whole and v.text.startswith("작업자 2 비정상 종료 (exitcode 0)") and not v.why,
    "return_notice_lost_in_the_queue": lambda v: v.quiet and [len(ln["samples"]["rss"]) for ln in v.lines[1:]] == [392, 392, 391],      # 통지는 행 128 마다 셋에 작업자 넷의 시작과 끝 — 한 바퀴에 하나씩 읽었다
    "notices_lost_while_they_piled_up": lambda v: v.quiet and v.lines[0]["workers"] == {} and v.rec["RULE_A"]["rules"][0]["ticks"][30][1] * 3 > 30,
    "worker_that_could_not_say_a_word": lambda v: v.text.startswith("작업자 1 비정상 종료 (exitcode 0)") and "1" not in {**v.ln["workers"], **v.ln["worker_end"]} and v.ln["exitcodes"]["1"] == 0,
    "both_notices_of_a_task_lost_before_a_stop": lambda v: v.text.startswith("메모리 표본") and [r["state"] for r in v.rows if r["worker"] == 2 and r["task_id"] in map(int, v.ln["task_unit"])][:4] == ["COMPLETED", "COMPLETED", "NOT_STARTED", "COMPLETED"],
    "start_of_a_worker_lost_before_it_died": lambda v: v.text.startswith("작업자 1 비정상 종료 (exitcode -9)") and "1" not in v.ln["workers"] and v.n["STARTED_INTERRUPTED"] == 3,
    "last_row_lost_before_the_deadline_was_seen": lambda v: "1" in v.ln["worker_deadline"] and [r["worker"] for r in v.rows if r["state"] == "STARTED_INTERRUPTED"] == [1],
    "start_of_a_late_worker_lost_at_the_stop": lambda v: sorted(v.ln["worker_end"]) == ["2"] and "2" not in v.ln["workers"] and v.ln["worker_end"]["2"]["t"] - v.ln["t0"] > v.ln["t_stop"],
    "last_task_lost_before_the_deadline_was_seen": lambda v: "STARTED_INTERRUPTED" not in v.n and min(r["task_id"] for r in v.rows if r["worker"] == 1 and r["state"] == "NOT_STARTED") < v.ln["worker_deadline"]["1"]["next_task"],
    "last_row_lost_just_after_the_stop": lambda v: "2" in v.ln["worker_end"] and v.ln["worker_end"]["2"]["t"] - v.ln["t0"] > v.ln["t_stop"] and 2 in [r["worker"] for r in v.rows if r["state"] == "STARTED_INTERRUPTED"],
    "worker_broke_after_it_saw_the_deadline": lambda v: v.told == [(None, None, "MemoryError", None)] and "0" in v.ln["worker_deadline"] and "0" not in v.ln["worker_end"],
    "memory_error_before_the_first_warning_was_kept": lambda v: (v.ln["structural"][0]["partial"]["warnings_n_total"], v.ln["structural"][0]["partial"]["warnings"]) == (1, []),
    "memory_error_while_the_cells_were_filled": lambda v: set(FAILED) - set(v.ln["structural"][0]["partial"]) == {"n_out_NE"},
    "linear_algebra_failed_in_an_early_evaluation": lambda v: "status -2" in v.text and [v.ln["structural"][0]["partial"][k] for k in ("n_eval", "nfev", "nit")] == [5, 4, 0] and len(v.lines) == 1,
    "linear_algebra_failed_in_the_first_evaluation": lambda v: "status -2" in v.text and [[q[k] for k in ("n_eval", "nfev", "nit", "n_nonfinite", "start_moved_any")] + [q["x"] == q["x_base"], q["fun"] == q["fun"]]
                                                                                          for q in [v.ln["structural"][0]["partial"]]] == [[2, 1, 0, 1, True, False, False]],
    "rows_that_came_back_in_rare_ways": lambda v: not v.text and sorted((r["unit"], r["run_id"], r["n_nonfinite"]) for r in v.rows if r.get("status") == 5)
        == sorted((f"{d}|{region}|0", run, lost) for region, run, change in RARE_RETURNS for d, (_, _, lost, *_) in change.items()),
    "one_value_not_finite_on_an_edge": lambda v: not v.text and sorted((num(r["fun"]), num(r["value"])) for r in v.rows if num(r["fun"]) != num(r["value"])) == [(False, True), (True, False)],
    "rule_failed_twice": lambda v: v.told == [(None, "stop_rule", NO_MEMORY, None)] and v.no_tick() == ([], []),
    "rule_failed_twice_after_closing_a_unit": lambda v: v.told == [(None, "stop_rule", NO_MEMORY, None)] and v.no_tick() == ([*v.ln["units"]][:1], []),
    "rule_failed_twice_after_telling_a_slow_unit": lambda v: v.told == [(None, "stop_rule", NO_MEMORY, None)] and v.no_tick() == ([], ["rho|A0|1"]),
    "one_more_word_after_the_last_end": lambda v: v.quiet and v.told == [(None, None, NO_MEMORY, None)] and len(v.lines[0]["structural"]) == 1 and len(v.lines) == 4,
    "one_more_word_before_the_last_end": lambda v: v.whole and v.told == [(None, None, NO_MEMORY, None)] and v.text.startswith("구조 오류: MemoryError (worker ") and len(v.ln["worker_end"]) == 4,
    "error_and_one_more_word": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 3), (None, None, NO_MEMORY, None)],
    "four_errors_and_four_more_words": lambda v: Counter(t[0] for t in v.told) == {None: 4, **dict.fromkeys(range(PT, PT + 4), 1)},
    "failure_named_like_a_stop": lambda v: v.quiet and [(r["unit"], r["error"]["type"], r["error"]["kind"]) for r in v.rows if r["error"]] == [("J_D|A0|1", NO_MEMORY, "local")],
    "label_failure_named_like_a_stop": lambda v: v.quiet and [(r["unit"], r["label_error"]["type"], r["label_error"]["kind"]) for r in v.rows if "label_error" in r] == [("rho|A0|1", "OSError", "local")],
    "stop_named_like_an_ordinary_failure": lambda v: v.told == [(PT, "optimize", "ValueError", 12)] and "(optimizer · optimize)" in v.text,
    "row_misjudged_for_lack_of_memory": lambda v: LOOP.misjudged(v.ln) and f"task {ID(1028)}: " in v.text and LOOP.sample_of(next(r for r in v.rows if r["task_id"] == ID(1028)))[0] == "적격" and not v.why,
    "row_misjudged_in_the_first_wave": lambda v: LOOP.misjudged(v.ln) and f"task {ID(300)}: " in v.text and len(v.lines) == 1 and v.rec["RUN_A"]["handoff"]["units"] != [],
    "row_judged_again_for_lack_of_memory": lambda v: LOOP.misjudged(v.ln) and f"task {ID(1026)}: " in v.text and [b - a for a, b in zip(v.ticks[-2][1:5], v.ticks[-1][1:5])] == [0, -1, 0, 1] and not v.why,
    "failed_row_judged_again_for_lack_of_memory": lambda v: LOOP.misjudged(v.ln) and f"task {ID(1026)}: " in v.text and [b - a for a, b in zip(v.ticks[-2][1:5], v.ticks[-1][1:5])] == [0, 0, -1, 1],
    "two_rows_judged_again_in_the_first_wave": lambda v: LOOP.misjudged(v.ln) and f"task {ID(297)}: " in v.text and "형식 오류 2 행" in v.text and len(v.lines) == 1
        and [b - a for a, b in zip(v.ticks[-2][1:5], v.ticks[-1][1:5])] == [0, -2, 0, 2],
    "bounds_of_a_row_refused_for_lack_of_memory": lambda v: v.quiet and [(r["unit"], r["error"]["type"], r["error"]["traceback"][-1]) for r in v.rows if r["error"]] == [("J_D|A0|1", "ValueError", "_minimize.py:1117:_validate_bounds")]
        and [r["n_eval"] for r in v.rows if r["error"]] == [0],
    "sample_missing_from_the_summary": lambda v: v.quiet and max(x["value"][0] for x in v.lines[0]["samples"]["disk"] if x["value"]) > v.rec["OPERATION"]["waves"][0]["resources"]["disk_new_max"],
    "last_word_left_unread": lambda v: (lambda w: v.ln["exitcodes"][w] == 0 and w in v.ln["worker_end"])(re.match(r"작업자 (\d) 비정상 종료 ", v.text)[1]) and not v.why,
    "completion_not_compared_before_the_end_record": lambda v: v.quiet and [len(d["handoff"]["units"]) for d in (v.end, v.rec["RUN_A"])] == [9, 10],
    "completion_not_compared_after_the_end_record": lambda v: v.quiet and [len(d["handoff"]["units"]) for d in (v.end, v.rec["RUN_A"])] == [10, 9],
    "completion_of_an_unfinished_unit_not_compared": lambda v: any(r["state"] != "COMPLETED" for r in v.rec["STORE_A"]["phase_a"]["rho|A0|1"]) and all(d["handoff"]["excluded"]["rho|A0|1"][0] == UNCOMPARED for d in (v.end, v.rec["RUN_A"])),
    "number_told_by_its_type_in_a_slow_unit": lambda v: f"초과 (진행 중) — 첫 시작 {LOOP.TYPED} · " in v.text,
    "number_told_by_its_type_in_a_cost_stop": lambda v: f"투영 now_rel {LOOP.TYPED} + " in v.text,
    "number_told_by_its_type_in_a_wave_not_started": lambda v: v.ln["supervise_called"] is False and f"남은 측정 시간 {LOOP.TYPED} s" in v.ln["reason"],
    "stopped_after_a_failure_named_like_a_stop": lambda v: v.told == [(PT, "ours", ONE_ERROR, 12)] and v.ln["structural"][0]["partial"]["error"]["type"] == NO_MEMORY,
    "returned_beside_a_number_that_nothing_gives": lambda v: v.quiet and [(ways_to(r["x"][3], 0.0, 1.0) > 0, ways_to(math.nextafter(r["x"][3], 0.0), 0.0, 1.0)) for r in v.rows if r["task_id"] == 0] == [(True, 0)]
        and v.rec["STORE_A"]["rho_denominators"]["rho|A0|0"][0] == 0.99,
    "start_returned_by_two_objectives": lambda v: v.quiet and [(r["objective"], r["x"] == r["x_base"], never_inside(r)) for r in v.rows if r.get("status") == 5] == [(d, True, True) for d in ("J_V", "rho")],
    "evaluated_again_a_little_closer": lambda v: v.quiet and sorted((r["run_id"], r["objective"]) for r in v.rows if r.get("status") == 5 and never_inside(r)) == [(6, "J_V"), (13, "J_V"), (16, "J_V"), (17, "J_V"), (17, "rho")]
        and [-1e-12 < float(over_by(r) - nine[k][-1]) <= 0 and (r["x"][2:] == nine[k][0][2:]) for r in v.rows if (r["unit"], r["run_id"]) in {(AT("J_V|A0|0"), run) for run in (6, 13, 16, 17)}
             for k, nine in [(0 if r["run_id"] == 17 else POINTS - 1, first_nine(r["x0"], *box_of("A0")))]] == [False, True, True, True],
    "stopped_in_the_last_evaluation": lambda v: v.told == [(PT, "optimize", ONE_ERROR, MAXFEV)],
    "rows_that_never_saw_a_value": lambda v: not v.text and sorted((r["objective"], r["run_id"]) for r in v.rows if r["n_nonfinite"] == r["n_eval"] > 0) == [("J_D", 4), ("J_V", 4), ("rho", 4), ("rho", 4)]
        and len({(r["status"], r["nfev"], r["nit"], *r["x"]) for r in v.rows if r["n_nonfinite"] == r["n_eval"] > 0}) == 1,
    "value_at_a_second_point_that_was_never_evaluated": lambda v: not v.text and [(r["objective"], r["n_eval"], r["error"]["type"] != "LinAlgError", r["start_moved_any"]) for r in v.rows if r["error"]] == [(d, 2, True, True) for d in ("J_D", "J_V", "rho")]
        and [(r["unit"], r["run_id"]) for r in v.rows if r["x"] == nine_of(18)[1]] == [(AT("J_V|A0|0"), 16)] and nine_of(18)[0] != nine_of(18)[POINTS],
    "reevaluation_failed_at_a_point_that_had_failed": lambda v: not v.text and [(r["objective"], r["n_eval"]) for r in v.rows if r["error"]] == [("J_D", 6), ("J_V", 6), ("rho", 6)]
        and [(r["unit"], r["run_id"], r["reeval_error"]["type"]) for r in v.rows if r["x"] == nine_of(12)[5]] == [(AT("J_V|A0|0"), 9, SHAPE["error"]["error"]["type"])] and on_the_edge(nine_of(12)[5], box_of("A0")),
    "values_beside_the_points_that_failed": lambda v: v.quiet and [(r["unit"], r["run_id"]) for r in v.rows for *_, who, x, _ in BESIDE_THE_FAILURES if r["x"] == x] == [(AT(unit), run) for unit, run in (
        ("J_D|A0|0", 9), ("J_V|A0|0", 9), ("J_V|A0|0", 12), ("J_V|A0|0", 16), ("J_V|A0|0", 17), ("J_V|A0|0", 19), ("J_V|A0|0", 22), ("J_V|A0|1", 9), ("rho|A0|0", 12))]
        and Counter((r["run_id"], r["n_eval"], r["error"]["origin"]) for r in v.rows if r["error"]) == {(4, 1, "util"): 3, (11, 5, "util"): 3, (14, 9, "optimizer"): 1, (18, 2, "util"): 3, (21, 4, "optimizer"): 3, (23, 2, "util"): 3, (37, 12, "util"): 1},
    "converged_a_hair_over_the_tolerance": lambda v: v.quiet and [KEPT < over_by(r) <= KEPT + Fraction(1, 10 ** 16) and r["termination"] == "converged" for r in v.rows if (r["unit"], r["run_id"]) == ("J_V|A1|0", 1)] == [True],
    "stopped_a_hair_inside_the_tolerance": lambda v: [(q["termination"], num(q["fun"]), KEPT - Fraction(1, 10 ** 16) <= over_by(q) <= KEPT) for q in (r["structural_partial"] for r in v.rows if "structural_partial" in r)] == [("unclassified", True, True)],
    "partials_that_came_back_to_the_points_of_other_rows": lambda v: v.told == [(PT + k, "label", NO_MEMORY, SHAPE["rho"]["n_eval"]) for k in range(4)] and [[(r["objective"], r["run_id"]) for r in v.rows if r["state"] == "COMPLETED" and q["x"] == r["x"] and beside(r, "J_V|A0|1")] for q in v.parts] == [
        [("rho", 2)], [("J_D", 3)], [("J_V", 6)], []] and [on_the_edge(q["x"], box_of("A0")) for q in v.parts] == [False, False, True, False] and v.parts[3]["x"] == nine_of(4)[0] and {(r["objective"], r["n_eval"]) for r in v.rows if r["state"] == "COMPLETED" and r["error"] and r["run_id"] == 4} == {("J_V", 1), ("J_D", 1), ("rho", 1)},
    "stopped_where_other_rows_had_a_value": lambda v: v.told == [(PT + 4, "optimize", NO_MEMORY, 1), (PT + 5, "optimize", "UnclassifiedTermination", SHAPE["rho"]["n_eval"]), (PT + 6, "label", NO_MEMORY, SHAPE["rho"]["n_eval"])] and v.parts[1]["fun"] != v.parts[1]["fun"]
        and sorted((r["objective"], r["run_id"]) for r in v.rows if r["state"] == "COMPLETED" and beside(r, "J_V|A0|1") and r["x"] in (nine_of(9)[0], v.parts[1]["x"], v.parts[2]["x"])) == [("J_D", 0), ("J_V", 9), ("rho", 6)],
    "linear_algebra_failed_in_the_second_evaluation": lambda v: "status -2" in v.text and [[q[k] for k in ("n_eval", "nfev", "nit", "n_nonfinite")] + [q["x"] == first_nine(q["x0"], *box_of(q["region"]))[0][0] == unmoved(q["x0"], *box_of(q["region"])) == q["x0"], q["fun"] == q["fun"]] for q in v.parts] == [[2, 1, 0, 0, True, True]],
    "better_value_than_the_ninth_that_was_closer": lambda v: v.whole and [(r["value"], r["nfev"], r["n_nonfinite"], r["x"][2:] == nine_of(83)[0][2:]) for r in v.rows if (r["unit"], r["run_id"]) == ("J_V|A0|0", 83)] == [(3.5, MAXFEV, 7, True)]
        and [(k, repr(r["value"])) for k in (0, 3, 8) for r in v.rows if r["unit"] == "J_V|A0|0" and r["x"] == nine_of(83)[k]] == [(0, "nan"), (3, "nan"), (8, "5.0")],
    "stopped_after_the_value_was_recalculated": lambda v: v.told == [(PT + k, "ours", NO_MEMORY, SHAPE["rho"]["n_eval"]) for k in range(3)]
        and [(q["fun"] == q["value"], on_the_edge(q["x"], box_of("A0")), q["witness"]) for q in v.parts] == [(True, False, "valid"), (False, True, "valid"), (False, True, "invalid:REEVAL_ERROR")]
        and [[(r["objective"], r["run_id"]) for r in v.rows if r["state"] == "COMPLETED" and q["x"] == r["x"] and beside(r, "J_V|A0|1") and (r["components"] or {"J_V": r["value"]})["J_V"] == q["components"]["J_V"]] for q in v.parts] == [[("rho", 2)], [("J_V", 6)], []],
    "linear_algebra_failed_before_the_better_value": lambda v: "status -2" in v.text and [[q["x"] == nine_of(11)[0]] + [q[k] for k in ("n_eval", "nfev", "n_nonfinite", "fun")] for q in v.parts] == [[True, 5, 4, 0, 1.011]]
        and [(k, r["run_id"], r["value"]) for k in range(9) for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|0") and r["x"] == nine_of(11)[k]] == [(2, 9, 3.5), (6, 10, 0.5)],
    "linear_algebra_failed_where_a_closer_point_was_worse": lambda v: "status -2" in v.text and [[q["x"] == nine_of(16)[4], over(nine_of(16)[4]) > over(nine_of(16)[0]) > 0] + [q[k] for k in ("nfev", "nit", "fun")] for q in v.parts] == [[True, True, 5, 0, 1.5]]
        and [(k, r["run_id"], r["value"]) for k in range(9) for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|0") and r["x"] == nine_of(16)[k]] == [(0, 15, 3.5)],
    "ratio_of_a_partial_that_multiplies_back_to_less_than_its_part": lambda v: v.told == [(PT + 4, "label", NO_MEMORY, SHAPE["rho"]["n_eval"])] and [(q["x"] == nine_of(9)[3], q["fun"] == 1.2 / 0.57 and q["fun"] * 0.57 < 1.2) for q in v.parts] == [(True, True)]
        and [r["value"] for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|1") and r["x"] == nine_of(9)[1]] == [1.2] and min(r["value"] for r in v.rows if r["state"] == "COMPLETED" and r["unit"] == AT("J_V|A0|1")) == 0.57,
    "disk_sample_over_the_limit_left_uncounted": lambda v: v.whole and not v.why and v.text.startswith("디스크 첫 표본 지연 — ") and [x["value"][1] < LIMITS["disk_free"] for x in v.disk] == [True] and not v.post,
    "full_complete": lambda v: v.quiet and len(v.rows) == 7040,
    "full_stopped_at_row_9": lambda v: v.told == [(FULL_AT, "optimize", ONE_ERROR, 3)] and len(v.lines) == 11,
    "full_without_the_rho_of_row_10": lambda v: v.quiet and "J_D None" in v.held["rho|A0|10"] and {(r["region"], r["n_eval"] == 0) for r in v.rows if r["run_id"] == 7} == {("A0", False), ("A1", True), ("A2", False)},      # 영역 A1 의 run 7 만 `fun` 앞에서 끝났다
    "full_with_a_long_first_wave": lambda v: v.quiet and v.lines[0]["t_stop"] > 2 * LOOP.WATCH_EVERY,
    "full_20261208": lambda v: v.quiet and [r["termination"] for r in v.rows].count("solver_error") == 1899,
}


# ================================================================ 6. 거부 경우 — (이름, {항목: (번호, 이름)}, 바탕, 바꾸는 함수). 행은 두 파일 · 부분 기록은 세 곳을 함께 바꾼다
FAKE = "구조 오류: KeyError (ours · optimize) 합성"
LATE = f"단계 경계 — 남은 측정 시간 12.006 s ≤ 60 s — wave 4 를 시작하지 않는다 (D_meas {deadlines()['D_meas']:.3f})"


def S(n, name, *where):
    """거부의 기대 — 번호와 이름, 이름 하나가 여러 자리를 보는 확인이면 자리까지."""
    return {"start_match": (n, name, *where)}


def O(n, name, *where):
    return {"options_binding": (n, name, *where)}


def H(*places):
    """이제 거부가 아니라 보류인 경우 — 걸리는 확인 전부 (`W`)."""
    return {"start_match": W(*places)}


def cell(rec, *path):
    """그 칸이 든 그릇과 열쇠 — wave 마다 하나인 목록의 번호와 unit 의 이름은 지금 짓는 표의 것으로."""
    d, per_wave = rec, ("SUPERVISOR_A",) if path[0] == "SUPERVISOR_A" else (path[0], "waves")
    keys = [WAVE(k) if type(k) is int and path[:i] == per_wave else AT(k) for i, k in enumerate(path)]
    for k in keys[:-1]:
        d = d[k]
    return d, keys[-1]


def put(*path, value):
    def f(rec):
        d, k = cell(rec, *path)
        d[k] = value
    return f


def both(*fns):
    """여러 변경을 차례로."""
    def f(rec):
        for fn in fns:
            fn(rec)
    return f


def made(make, *fns):
    """바탕의 이름 없이 바로 지은 기록을 고친다."""
    return lambda: changed_after(make(), both(*fns))


def nudge(key):
    return lambda r: r.__setitem__(key, [r[key][0] + 0.001] + r[key][1:])


def both_points(r):
    nudge("x_base")(r)
    r["x_first"] = list(r["x_base"])


def in_unit(rec, unit, fn):
    """한 unit 의 행 목록을 두 파일에서 함께 바꾼다."""
    rs = rec["STORE_A"]["phase_a"][AT(unit)]
    ids = {r["task_id"] for r in rs}
    at = next(i for i, r in enumerate(rec["ROWS_A"]["rows"]) if r["task_id"] in ids)
    fn(rs)
    rec["ROWS_A"]["rows"][at:at + 128] = clone(rs)


def swap_pair(rs):
    for k in ("run_id", "x0"):
        rs[2][k], rs[3][k] = rs[3][k], rs[2][k]


def swap_units(rec):
    pa, rows = rec["STORE_A"]["phase_a"], rec["ROWS_A"]["rows"]
    a, b = AT("J_V|A0|0"), AT("J_V|A1|0")
    pa[a], pa[b] = pa[b], pa[a]
    rows[0:128], rows[128:256] = rows[128:256], rows[0:128]


def unseen(**kw):
    def f(r):
        solver_error(r, 0)
        r.update(kw)
    return f


def everywhere(rec):
    w = dict(OPT, final_tr_radius="1e-05")
    for f in ("HEADER", "STORE_A", "END_RECORD"):
        rec[f]["options"]["passed"] = dict(w)
    for rs in rows_of(rec):
        for r in rs:
            r["options_received"] = dict(w)


def reword(old, new, files=PARTS):
    """기록 전체에서 글 하나를 바꾼다 — 사본은 모두 같고 근거가 되는 칸은 그대로다."""
    def f(rec):
        for n in files:
            text = json.dumps(rec[n], ensure_ascii=False)
            if old in text:
                rec[n] = json.loads(text.replace(old, new))
    return f


def table(rec, fn):
    """봉인의 표를 바꾸고 두 sha256 과 기록에 적힌 값을 모두 맞춘다 — 바이트가 아니라 칸의 확인이 걸리게."""
    rec["mat"]["opt"] = clone(rec["mat"]["opt"])
    fn(rec["mat"]["opt"])
    rec["pin"] = dict(PIN, units=TABLE[0], seal="새 MANIFEST", options="새 표")
    rec["mat"].update(seal_sha="새 MANIFEST", opt_sha="새 표", seal=dict(rec["mat"]["seal"], **{"COBYQA_OPTIONS.json": "새 표"}))
    reword(PIN["seal"], "새 MANIFEST")(rec)
    for f in ("HEADER", "STORE_A", "END_RECORD"):
        rec[f]["options"]["sealed_sha256"] = "새 표"


def add_rho(rec, uid, den):
    rec["STORE_A"]["rho_denominators"][AT(uid)] = den


def ran_on_zero(rec, tid=256, unit="rho|A0|0"):
    """분모가 0 인데 ρ 가 돈 기록 — 적힌 분모도 0 으로 맞춘다."""
    on_row(rec, tid, lambda q: q.update(value=0.0, fun=0.0))
    add_rho(rec, unit, [1.0, 0.0])


FOLDER_REFUSE = [                                                      # 요청서 §6-1 — 폴더의 사본으로도 보는 거부 40 (v2 의 이름 그대로 · 판정 전체 거짓 · 인계 0 까지)
    ("box_file", S(1, "box_file"), "complete", put("mat", "box_sha", value="다름")),
    ("npy_file", S(1, "npy_files", "봉인 MANIFEST"), "complete", lambda r: r["mat"].update(npy_sha=dict(r["mat"]["npy_sha"], **{"sobol_A0_their_box_seed0.npy": "다름"}))),
    ("arrays_manifest", S(1, "arrays_manifest"), "complete", put("mat", "arr_sha", value="다름")),
    ("unit_hidden_wrong_reason", S(2, "not_run_reason", "J_V · J_D"), None, lambda: folder({"J_V|A1|0": GATE})),
    ("unit_hidden_data_gate", S(2, "not_run_reason", "J_V · J_D"), None, lambda: folder({"J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": "NOT_RUN:JD_EMPTY_MASK"})),
    ("rho_hidden", S(2, "rho_not_run_without_cause"), None, lambda: folder({"rho|A0|1": PRE})),
    ("rho_hidden_before_the_stop", S(2, "rho_not_run_without_cause"), None,
     lambda: folder({"rho|A0|0": PRE, "rho|A0|2": PRE}, 1, partials={897: 3}, done_first=1)),
    ("supervisor_x0", S(4, "line_plan", "task_run_x0"), "complete", lambda r: nudge(1)(r["SUPERVISOR_A"][0]["task_run_x0"]["3"])),
    ("pair_swap", S(5, "row_identity", "run_id"), "complete", lambda r: in_unit(r, "J_V|A1|0", swap_pair)),
    ("unit_swap", S(5, "task_order"), "complete", swap_units),
    ("row_order_in_unit", S(5, "task_order"), "complete", lambda r: in_unit(r, "rho|A0|2", lambda rs: rs.insert(5, rs.pop(6)))),
    ("duplicate_row", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.__setitem__(9, clone(rs[8])))),
    ("missing_row", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.pop() and None)),
    ("rows_a_only", S(5, "rows_copy"), "complete", lambda r: r["ROWS_A"]["rows"][77].__setitem__("wall", 0.5)),
    ("x_base_and_x_first_changed", S(6, "start_value", "x_base"), "complete", lambda r: on_row(r, 140, both_points)),
    ("x_first_only", S(6, "first_call", "값"), "complete", lambda r: on_row(r, 140, nudge("x_first"))),
    ("moved_flag_only", S(6, "start_value", "start_moved"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("start_moved", [not q["start_moved"][0]] + q["start_moved"][1:]))),
    ("no_call_with_value", S(6, "no_call_value"), "complete", lambda r: on_row(r, 140, lambda q: unseen(x_first=list(q["x_base"]))(q))),
    ("no_call_without_note", S(6, "no_call_note"), "complete", lambda r: on_row(r, 140, unseen(x_first_note=None))),
    ("evaluated_without_value", S(6, "first_call", "형"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("x_first", None))),
    ("partial_x_base_and_x_first_changed", S(7, "partial_start_value", "x_base"), "stopped", lambda r: on_part(r, PT, both_points)),
    ("partial_missing_in_row", S(7, "pair", "두 사본이 같음"), "stopped", lambda r: on_row(r, PT, lambda q: q.pop("structural_partial") and None)),
    ("partial_missing_in_line", S(7, "pair", "행마다 항목 하나"), "stopped", lambda r: r["SUPERVISOR_A"][-1]["structural"].clear()),
    ("partial_no_call_with_value", S(7, "partial_no_call_value"), "stopped_no_call_partial", lambda r: on_part(r, PT, lambda q: q.__setitem__("x_first", list(q["x_base"])))),
    ("unit_never_observed", H("handoff_unobserved"), None, lambda: folder(tweak=never_called("A1", range(128)))),
    ("seal_manifest", {**S(1, "seal_manifest"), **O(1, "seal_manifest")}, "complete", put("mat", "seal_sha", value="다름")),
    ("options_file", O(1, "options_file", "적어 둔 값"), "complete", put("mat", "opt_sha", value="다름")),
    ("planned_value", O(2, "planned"), "complete", lambda r: table(r, lambda t: t["options"]["final_tr_radius"].__setitem__("planned", "1e-05"))),
    ("documented_false", O(2, "documented"), "complete", lambda r: table(r, lambda t: t["options"]["scale"].__setitem__("documented", False))),
    ("accepted_false", O(2, "accepted"), "complete", lambda r: table(r, lambda t: t.__setitem__("accepted", False))),
    ("implementation_names", O(2, "implementation"), "complete", lambda r: table(r, lambda t: t["implementation_files_sha256"].pop(IMPL[2]) and None)),
    ("header_options", O(3, "meta", "HEADER"), "complete", put("HEADER", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("store_options", O(3, "meta", "STORE_A"), "complete", put("STORE_A", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("end_options", O(3, "meta", "END_RECORD"), "complete", put("END_RECORD", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("one_value_everywhere", O(3, "meta", "HEADER"), "complete", everywhere),
    ("header_generation", O(4, "identity", "세대"), "complete", put("HEADER", "identity", "options_generation", value="cobyqa-opts-v1")),
    ("store_schema_v1", O(5, "schema", "STORE_A"), "complete", put("STORE_A", "schema", value="reil-c4a-store-a-v1")),
    ("end_schema_v1", O(5, "schema", "END_RECORD"), "complete", put("END_RECORD", "schema", value="reil-c4a-end-record-v1")),
    ("one_row", O(6, "row_options"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("options_received", dict(OPT, initial_tr_radius="1.0")))),
    ("one_partial", O(6, "partial_options"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("options_received", dict(OPT, initial_tr_radius="1.0")))),
]


def entry_twice(rec):
    s = rec["SUPERVISOR_A"][-1]["structural"]
    s.append(clone(s[0]))


def hide_partial(rec, tid=PT):
    on_row(rec, tid, lambda q: q.pop("structural_partial") and None)


def unnumbered(rec):
    """번호를 지운 항목에 부분 기록을 남기고 행의 것은 지움 — 돌려받은 부분 기록이 '돌려받지 못함' 으로 숨는다."""
    entry(rec, PT)["task_id"] = None
    hide_partial(rec)


def erased(rec):
    rec["SUPERVISOR_A"][-1]["structural"].clear()
    hide_partial(rec)


def true_id(rec):
    rec["SUPERVISOR_A"][0]["structural"][0]["task_id"] = True


def quietly_unfinished(rec):
    """중지가 없는 wave 의 행 하나를 시작 안 함으로 — p5 와 인계까지 맞춘다."""
    on_row(rec, 140, lambda q: (q.clear(), q.update(task_id=140, worker=0, state="NOT_STARTED", t_start_rel=None, interrupt_reason="합성"))[0:0])
    rec["SUPERVISOR_A"][0]["units"][AT("J_V|A1|0")]["p5"] = "INCOMPLETE"
    rec["END_RECORD"]["handoff"]["units"].remove(AT("J_V|A1|0"))
    rec["END_RECORD"]["handoff"]["excluded"][AT("J_V|A1|0")] = ["합성"]


def dropped_and_noted(rec):
    rec["END_RECORD"]["handoff"]["units"].remove(AT("J_V|A1|0"))
    rec["END_RECORD"]["handoff"]["excluded"][AT("J_V|A1|0")] = ["합성"]


def fake_stop(rec):
    """마지막 감시 줄에만 중지를 적고 뒤의 ρ 를 숨김."""
    rec["SUPERVISOR_A"][-1]["global_stop_returned"] = FAKE


def other_wave(rec):
    ls = rec["SUPERVISOR_A"]
    ls[0]["structural"].append(ls[-1]["structural"].pop())


def fewer_lines(rec):
    for d in (rec["SUPERVISOR_A"], rec["RULE_A"]["rules"], rec["RULE_A"]["waves"]):
        d.pop()
    rec["END_RECORD"]["waves"] = n = len(rec["SUPERVISOR_A"])
    rec["END_RECORD"]["runner"].update(calls=n, supervise_calls=n, supervisor_lines=n)


def flag_and_count(rec):
    rec["SUPERVISOR_A"][0]["supervise_called"] = False
    rec["RULE_A"]["waves"][0].update(supervise_called=False, stop_rule=None)
    rec["RULE_A"]["rules"].pop(0)
    rec["END_RECORD"]["runner"]["supervise_calls"] -= 1


def look_started(rec):
    """부르지 않은 wave 의 표지만 참으로 (부른 횟수도 맞춤)."""
    rec["SUPERVISOR_A"][-1].update(supervise_called=True, reason=None, global_stop=IN_WORDS(LATE))
    rec["RULE_A"]["rules"].append(clone(rec["RULE_A"]["rules"][-1]))
    rec["RULE_A"]["waves"][-1].update(supervise_called=True, stop_rule=clone(rec["RULE_A"]["rules"][-1]))
    rec["END_RECORD"]["runner"]["supervise_calls"] += 1


def uncalled(rec):
    """마지막 wave 를 '부르지 않음' 으로 앞뒤가 맞게 적는다 — 행은 완료한 그대로 둔다."""
    ln = rec["SUPERVISOR_A"][-1]
    ln.update(supervise_called=False, reason=IN_WORDS(LATE), global_stop_returned=IN_WORDS(LATE))
    del ln["structural"], ln["global_stop"]
    rec["RULE_A"]["rules"].pop()
    rec["RULE_A"]["waves"][-1].update(supervise_called=False, stop_rule=None)
    rec["END_RECORD"]["runner"].update(supervise_calls=len(rec["RULE_A"]["rules"]), persistent_stop=IN_WORDS(LATE))


def stop_without_a_cause(rec):
    """돌려준 중지와 끝 기록의 지속 중지는 서로 같지만 감시의 중지도 사후 검사도 없다."""
    fake_stop(rec)
    rec["END_RECORD"]["runner"]["persistent_stop"] = FAKE


def early_stop(rec):
    rec["SUPERVISOR_A"][0].update(global_stop=FAKE, global_stop_returned=FAKE)


def extra_unit(rec):
    rec["STORE_A"]["phase_a"][AT("J_Vs|A0|0")] = clone(rec["STORE_A"]["phase_a"][AT("J_V|A0|0")])


def entry_of(tid, on_the_row=False):
    """마지막 감시 줄에 그 작업의 항목을 하나 더 (행에도 같은 부분 기록을 둘 수 있다)."""
    def f(rec):
        e = clone(entry(rec, PT))
        e.update(task_id=tid)
        rec["SUPERVISOR_A"][-1]["structural"].append(e)
        if on_the_row:
            on_row(rec, tid, lambda q: q.__setitem__("structural_partial", clone(e["partial"])))
    return f


def one_sided_type(rec):
    entry(rec, PT)["partial"]["worker"] = True


def true_at_one(key):
    """예측이 정확히 1.0 인 좌표에 true — 값으로는 같다."""
    def f(rec):
        r = next(r for r in rows_of(rec)[0] if r["unit"] == AT("J_V|A0|2") and 1.0 in r["x_base"])
        j = r["x_base"].index(1.0)
        on_row(rec, r["task_id"], lambda q: q[key].__setitem__(j, True))
    return f


def rules_at(k, fn):
    """RULE_A 의 두 사본 (규칙 목록 · wave 목록) 에서 k 째 규칙을 함께 바꾼다."""
    return lambda rec: [fn(d) for d in rules_of(rec, k)][0:0]


def uncounted(q):
    """부분 기록의 수와 경고 여덟 칸을 지운다."""
    for k in ("n_eval", "n_nonfinite") + WARN:
        del q[k]


ONLY_2 = {"rho|A0|2": PRE}
DIRECT_REFUSE = [                                                      # 요청서 §6-1 — 확인 함수를 바로 불러서만 보는 거부 49 (v3 의 이름 그대로 · 맨 앞은 폴더에서 옮긴 것)
    # 이런 행은 실행기의 재검증 (P4) 에도 걸려 실행이 무효가 된다 — 폴더에서는 다른 항목까지 거짓이라 여기서 본다
    ("no_call_but_converged", S(6, "no_call_termination"), None,
     lambda: folder(AFTER1, tweak=lambda q: q.update(n_eval=0, x_first=None, x_first_note=NO_CALL) if q["task_id"] == ID(1040) else None)),
    ("data_unit_hidden_alone", S(2, "not_run_reason", "J_V · J_D"), None, lambda: folder({"J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": PRE})),
    ("rho_run_on_a_zero_denominator", S(2, "rho_run_without_precondition"), "complete", ran_on_zero),
    ("denominator_changed", S(2, "rho_denominators", "값"), "complete", lambda r: add_rho(r, "rho|A0|1", [1.5, 2.0])),
    ("call_flag_only", S(4, "uncalled_line", "까닭 = 중지"), "complete", put("SUPERVISOR_A", 0, "supervise_called", value=False)),
    ("partial_task_id_changed", S(7, "partial_identity", "task_id"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("task_id", 896))),
    ("partial_count_erased", S(7, "partial_eval_bound"), "partial_without_a_count", lambda r: on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 3 · 미확인"))),
    ("rule_maxfev", {**S(13, "loop_relation", "비용의 투영"), **O(3, "maxfev", "RULE_A.rules")}, "complete", rules_at(1, lambda d: d["params"].__setitem__("maxfev", 1024))),
    ("record_file_changed_later", {**S(1, "record_files", "STORE_A.json"), **O(1, "record_files", "STORE_A.json")}, "complete", lambda r: r["mat"]["rec_sha"].__setitem__("STORE_A.json", "다름")),
    ("waves_zero_without_the_deadline", S(2, "waves_zero", "준비가 마감을 넘김"), "waves_zero", put("END_RECORD", "prep_exceeded", value=False)),
    ("waves_zero_with_leftovers", S(2, "waves_zero", "모두 비었음"), "waves_zero", put("STORE_A", "not_run", "J_Vs|A0|0", value={"category": GATE, "reason": "합성"})),
    ("deadline_flag_with_waves", S(2, "waves_zero", "wave 가 있으면 준비가 마감 안"), "complete", put("END_RECORD", "prep_exceeded", value=True)),
    ("stop_only_in_the_last_line", S(2, "stop", "끝 기록과 같음"), None, made(lambda: folder(ONLY_2), fake_stop)),
    ("stop_in_an_earlier_line", S(2, "stop", "마지막 줄에만"), "complete", early_stop),
    ("stop_without_a_cause", S(2, "stop", "까닭이 있음"), None, made(lambda: folder(ONLY_2), stop_without_a_cause)),
    ("stop_seen_by_the_monitor_only", S(2, "stop", "감시의 중지와 같음"), "complete", put("SUPERVISOR_A", 1, "global_stop", value=FAKE)),
    ("unknown_name_among_the_not_run", S(2, "not_run_reason", "표 밖의 이름"), "complete", put("STORE_A", "not_run", "J_X|A0|0", value={"category": GATE, "reason": "합성"})),
    ("rho_hidden_as_a_gate", S(2, "not_run_reason", "ρ"), "stopped", put("STORE_A", "not_run", "rho|A0|2", "category", value=GATE)),
    ("denominator_for_a_rho_that_did_not_run", S(2, "rho_denominators", "이름"), "stopped", lambda r: add_rho(r, "rho|A0|2", [1.0, 2.0])),
    ("rho_value_does_not_follow_the_denominators", S(2, "rho_value"), "complete", lambda r: on_row(r, 965, lambda q: q.__setitem__("value", q["value"] + 0.001))),
    ("next_task_id_is_short", S(3, "next_task_id"), "complete", put("STORE_A", "next_task_id", value=1279)),
    ("one_line_missing", S(4, "line_count"), "complete", fewer_lines),
    ("call_flag_and_count", {**S(4, "uncalled_line", "까닭 = 중지"), **O(3, "rule_wave", "차례")}, "complete", flag_and_count),
    ("uncalled_wave_marked_as_called", {**S(4, "called_line", "칸의 이름"), **O(3, "rule_wave", "한 wave 에 규칙 하나")}, "last_wave_not_started", look_started),
    ("uncalled_line_with_a_structural_list", S(4, "uncalled_line", "칸의 이름"), "last_wave_not_started", put("SUPERVISOR_A", -1, "structural", value=[])),
    ("finished_rows_in_an_uncalled_wave", S(4, "uncalled_line", "칸의 이름"), "complete", uncalled),
    ("unfinished_rows_without_a_stop", S(4, "row_reason"), "complete", quietly_unfinished),
    ("finished_unit_marked_incomplete", S(4, "unit_verdict", "미완 표시"), "complete", put("SUPERVISOR_A", 0, "units", "J_V|A1|0", "p5", value="INCOMPLETE")),
    ("call_count_only", {**S(4, "call_counts", "부른 수"), **O(3, "maxfev", "규칙 기록의 수")}, "complete", put("END_RECORD", "runner", "supervise_calls", value=3)),
    ("rows_of_a_unit_that_did_not_run", S(5, "unit_set"), "complete", extra_unit),
    ("true_in_x_base", S(6, "start_type", "x_base"), "complete", true_at_one("x_base")),
    ("true_in_x_first", S(6, "first_call", "형"), "complete", true_at_one("x_first")),
    ("partial_x0_changed", S(7, "partial_identity", "x0"), "stopped", lambda r: on_part(r, PT, nudge("x0"))),
    ("partial_copies_differ_in_type", S(7, "pair", "두 사본이 같음"), "stopped", one_sided_type),
    ("entry_twice", S(7, "pair", "행마다 항목 하나"), "stopped", entry_twice),
    ("entry_number_is_true", S(7, "entry_task", "번호의 형"), None, made(lambda: folder(ALL_RHO, 0, partials={1: 3}, done_first=0), true_id)),
    ("entry_for_a_task_of_an_earlier_wave", S(7, "entry_task", "그 wave 의 작업"), "stopped", entry_of(5)),
    ("partial_on_a_finished_row", S(6, "row_result", "칸의 이름"), "stopped", entry_of(1024, True)),
    ("entry_moved_to_an_earlier_line", S(4, "missing_stop", "구조 사건"), "stopped", other_wave),
    ("entry_without_partial", S(7, "entry_partial"), "stopped", lambda r: entry(r, PT).pop("partial") and None),
    ("returned_partial_without_a_number", S(7, "entry_task", "번호 없는 항목의 꼴"), "stopped", unnumbered),
    ("returned_partial_erased_everywhere", S(7, "structural_missing"), "stopped", erased),
    ("finished_unit_dropped_from_the_handoff", S(8, "handoff_list", "인계"), "complete", dropped_and_noted),
    ("unfinished_unit_in_the_handoff", S(8, "handoff_list", "인계"), "stopped", lambda r: r["END_RECORD"]["handoff"]["units"].append(AT("rho|A0|1"))),
    ("nothing_checked", H("nothing_checked"), None, lambda: folder(ALL_RHO, 0, memory, done_first=0)),
    ("first_wave_not_started", H("nothing_checked"), None, lambda: folder(ALL_RHO, uncalled=True)),
    ("all_documented_false", O(2, "all_documented"), "complete", lambda r: table(r, lambda t: t.__setitem__("all_documented", False))),
    ("options_error_without_a_field", O(3, "options_error"), "complete", lambda r: r["END_RECORD"].pop("options_error")),
    ("identity_with_problems", O(4, "identity", "문제 없음"), "complete", put("HEADER", "identity", "problems", value=["합성"])),
]


# ---------------------------------------------------------------- v4 에서 더한 거부 — 두 창이 v3 에서 든 반례와 우리가 찾은 것 · 여러 곳을 함께 바꾼 것
def lone_event(rec):
    """돌려받은 부분 기록을 세 곳에서 지우고, 그 사건은 번호 없는 (ours · optimize) 사건으로 남긴다."""
    e = entry(rec, PT)
    e["task_id"] = None
    del e["partial"]
    hide_partial(rec)


def as_a_worker(rec):
    lone_event(rec)
    e = rec["SUPERVISOR_A"][-1]["structural"][0]
    e["origin"] = "worker"
    del e["stage"], e["traceback"]


def first_erased(rec):
    rec["SUPERVISOR_A"][-1]["structural"].pop(0)
    hide_partial(rec, 1029)


def retold_as_a_deadline(rec):
    """사건과 부분 기록을 지우고, 감시 줄과 끝 기록의 까닭만 '측정 마감' 으로 — 행에 적힌 까닭은 그대로다."""
    erased(rec)
    ln = rec["SUPERVISOR_A"][-1]
    ln["global_stop"] = ln["global_stop_returned"] = rec["END_RECORD"]["runner"]["persistent_stop"] = LOOP.edge_text(ln["limits"]["measure"], "한 바퀴의 처음")


def within(rec):
    """마지막 wave 에서 900 s 를 넘긴 unit 을 '안' 으로 적고 인계에도 넣는다."""
    v, ho = rec["SUPERVISOR_A"][-1]["units"], rec["END_RECORD"]["handoff"]
    u = next(u for u in v if v[u]["p5"] == "EXCEEDED_900")
    v[u]["p5"] = "WITHIN_900"
    ho["units"] = sorted(ho["units"] + [u])
    del ho["excluded"][u]


def rules_swapped(rec):
    a, b = rec["RULE_A"]["waves"][-2:]
    for k in ("supervise_called", "stop_rule"):
        a[k], b[k] = b[k], a[k]


def rule_copied(rec):
    rec["RULE_A"]["rules"][WAVE(1)] = clone(rec["RULE_A"]["rules"][0])


def nan_component(rec):
    on_row(rec, 896, lambda q: q["components"].__setitem__("J_D", float("nan")))


def nan_value(rec):
    on_row(rec, 5, lambda q: q.__setitem__("value", float("nan")))


def no_sample_over(rec):
    """메모리 한도를 넘긴 표본만 낮춘다 — 요약 둘 (운영 · 자원 기록) 까지 맞춘다."""
    seen = rec["SUPERVISOR_A"][-1]["samples"]["rss"]
    seen[-1]["value"] = 4096
    for f in ("OPERATION", "RESOURCES"):
        rec[f]["waves"][-1]["resources"]["rss_max"] = max(x["value"] for x in seen)


def retold_everywhere(rec):
    """멈춘 까닭을 '측정 마감' 으로, 적힌 곳마다 모두 바꾼다 — 멈춘 시각은 그대로다."""
    ln = rec["SUPERVISOR_A"][-1]
    reword(ln["global_stop"], LOOP.edge_text(ln["limits"]["measure"], "한 바퀴의 처음"))(rec)


def left_out_because(unit):
    """인계에서 뺀 unit 하나의 까닭을 두 기록에서 함께 다른 글로."""
    def f(rec):
        for d in (rec["END_RECORD"], rec["RUN_A"]):
            d["handoff"]["excluded"][AT(unit)][0] += " · 합성"
    return f


def gate_reason_of_one(rec):
    """관문에서 멈춘 unit 하나의 까닭을 적힌 세 곳에서 함께 다른 글로."""
    for d in (rec["STORE_A"], rec["COUNTS"], rec["END_RECORD"]["experiment"]):
        d["not_run"][AT("J_Vs|A0|0")]["reason"] += " · 합성"


def returned_at(seconds, k=0):
    """한 wave 가 돌아온 시각을 두 기록에서 함께 — 시작한 시각에서 몇 초 뒤로."""
    def f(rec):
        for d in (LINE(rec, k), rec["OPERATION"]["waves"][WAVE(k)]):
            d["t_return"] = d["t0"] + seconds
    return f


def in_both(a, b, *path, value):
    """같은 사실의 두 사본을 함께."""
    return both(put(*a, *path, value=value), put(*b, *path, value=value))


def made_valid(rec):
    """늦게 돌아온 (무효인) 실행을 유효로 — 끝 기록의 유효성과 인계, run-a 의 출력 요약, launcher 의 기록을 모두 맞춘다."""
    end, ready = rec["END_RECORD"], sorted(rec["STORE_A"]["phase_a"])
    end.update(validity={"valid": True, "reasons": []}, handoff={"units": ready, "excluded": {}})
    rec["RUN_A"].update(ok=True, validity=clone(end["validity"]), handoff=clone(end["handoff"]))
    rec["META"]["child_result"].update(ok=True, valid=True, reasons=[])
    rec["META"]["child"]["rc"] = 0
    rec["META"]["stage"]["terms"].update(child_ok=True, rc_0=True)
    rec["META"]["stage"]["complete"] = rec["META"]["handoff_allowed"] = True


def event_gone(rec):
    s = rec["STORE_A"]
    s["events"].pop(3)
    for i, e in enumerate(s["events"]):
        e["seq"] = i + 1
    s["seq"] = len(s["events"])


def later_clean(rec):
    for f in ("HEADER", "OPERATION", "END_RECORD"):
        rec[f]["deadlines"]["D_clean"] += 1.0


def later_record(rec):
    for f in ("HEADER", "OPERATION", "END_RECORD"):
        rec[f]["deadlines"]["t_rec0"] += 1.0


def wrong_from_the_start(rec):
    """시작할 때 이미 기대값과 다른 입력을 그대로 적은 기록 — 실행기라면 시작하지 않는다."""
    for d in (rec["IDENTITY"]["start"], rec["IDENTITY"]["end"], rec["HEADER"]["inputs_start"]):
        d["scripts/reil_p0.py"].update(sha256="0" * 64, ok=False)


def zero_waves_in_time(rec):
    """준비가 마감 안에 끝났는데 '넘겼다' 고 적고 한 wave 도 부르지 않은 기록 — 시각은 세 곳 모두 그대로 적는다."""
    for f in ("HEADER", "OPERATION", "END_RECORD"):
        rec[f]["deadlines"] = dict(deadlines(), t_rec0=deadlines()["t_run0"])
    rec["HEADER"]["prepare_elapsed_s"] = 14.8513


def result_of_an_error(r):
    r["x"] = [0.5, 0.5, 0.5, 0.5]


JVS = "P0 끝점 수용 아님"
MORE_REFUSE = [
    ("returned_partial_made_an_unnumbered_event", S(7, "entry_task", "번호 없는 항목의 꼴"), "stopped", lone_event),
    ("returned_partial_made_a_worker_event", S(7, "structural_reason"), "stopped", as_a_worker),
    ("first_of_two_events_erased", S(7, "structural_reason"), "two_different_errors", first_erased),
    ("reason_replaced_except_in_the_rows", S(4, "row_reason"), "stopped", retold_as_a_deadline),
    ("over_900_s_called_within", S(4, "unit_verdict", "행의 시각"), "stopped_after_all_rows_finished", within),
    ("over_900_s_called_within_and_the_check_erased", S(4, "unit_verdict", "행의 시각"), "slow_unit_in_a_stopped_wave", both(within, put("SUPERVISOR_A", -1, "post_checks", value=[]))),
    ("over_900_s_without_its_post_check", S(4, "post_checks", "P5"), "slow_unit_in_a_stopped_wave", put("SUPERVISOR_A", -1, "post_checks", value=[])),
    ("rules_of_two_waves_swapped", {**S(9, "rule_copy", "waves 의 칸"), **O(3, "rule_wave", "차례")}, "last_wave_not_started", rules_swapped),
    ("rule_of_one_wave_written_twice", O(3, "rule_wave", "한 wave 에 규칙 하나"), "complete", rule_copied),
    ("nan_component_in_a_valid_rho_row", S(2, "valid_value"), "complete", nan_component),
    ("nan_value_in_a_denominator_unit", S(2, "valid_value"), "complete", nan_value),
    ("partial_count_is_text", S(7, "partial_type", "수와 경고"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("n_eval", "3"))),
    ("called_with_59_s_left", S(4, "line_time", "부르는 조건"), None, lambda: folder(rest=59.0, wall=quick)),
    ("bad_wall_time_in_a_row", S(4, "unit_verdict", "행의 시각"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("wall", 0.5))),
    ("bad_wall_time_without_its_post_check", S(4, "post_checks", "P4"), "invalid_bad_wall_time", lambda r: r["SUPERVISOR_A"][-1]["post_checks"].pop(0) and None),
    ("unknown_row_state", S(5, "row_state"), "stopped", lambda r: on_row(r, 1030, lambda q: q.__setitem__("state", "INTERRUPTED"))),
    ("started_row_without_a_start_time", S(5, "row_form"), "stopped", lambda r: on_row(r, 1030, lambda q: q.__setitem__("t_start_rel", None))),
    ("solver_error_with_a_result", S(6, "row_result", ""), "no_call_row", lambda r: on_row(r, 391, result_of_an_error)),
    ("witness_against_the_residuals", S(6, "row_witness", "증인"), "complete", lambda r: on_row(r, 140, lambda q: q.update(witness="invalid:INFEASIBLE_RETURN"))),
    ("class_against_the_residuals", S(6, "row_witness", "잔차 · 등급 · 활성 경계"), "complete",
     lambda r: on_row(r, 140, lambda q: q.__setitem__("residuals", {"box": "1/1000", "box_by_coord": ["1/1000", "0", "0", "0"], "g": "0"}))),
    ("reason_replaced_everywhere", S(9, "stop_text", "감시"), "dead_worker", retold_everywhere),
    ("sample_over_the_limit_erased", S(9, "stop_text", "감시"), "memory_stop", no_sample_over),
    ("remaining_time_reworded_everywhere", S(9, "stop_text", "남은 시간"), "last_wave_not_started", reword("남은 측정 시간 12.006 s", "남은 측정 시간 13.006 s")),
    ("post_check_count_reworded_everywhere", S(9, "stop_text", "사후 검사"), "invalid_process_left_behind", lambda r: reword(IN_WORDS("wave 3 실패 1 건"), IN_WORDS("wave 3 실패 2 건"))(r)),
    ("process_left_behind_erased", S(9, "post_items"), "invalid_process_left_behind", put("SUPERVISOR_A", -1, "owned_alive_after", value=0)),
    ("sample_summary_changed_in_both", H("표본의 요약"), "complete",
     in_both(("OPERATION", "waves", 1), ("RESOURCES", "waves", 1), "resources", "rss_max", value=1)),
    ("cost_projection_changed_in_both", S(9, "rule_record", "까닭의 글"), "cost_stop", rules_at(2, lambda d: d["ticks"][-1].__setitem__(7, 60005.0))),
    ("unit_closed_before_its_last_row", S(9, "rule_record", "closed_units"), "complete", rules_at(0, lambda d: d["closed_at"].__setitem__(AT("J_V|A1|0"), 0.125))),
    ("gate_reason_reworded_everywhere", S(10, "not_run_text", "J_Vs"), "complete", reword(JVS, "합성")),
    ("rho_reason_reworded_everywhere", S(10, "not_run_text", "ρ"), "rho_precondition", reword("J_D None)", "J_D 2.0)")),
    ("event_erased_and_renumbered", S(10, "store_copy", "events"), "complete", event_gone),
    ("start_count_changed_in_both", S(11, "integrity_copy", "units"), "complete",
     in_both(("STORE_A", "row_integrity"), ("ROW_INTEGRITY_A",), "units", "J_V|A1|0", "start", "observed", value=127)),
    ("run_count_changed_in_both", S(11, "counts_copy", "executed_runs"), "complete",
     in_both(("COUNTS", "plan_counts", "phase_a"), ("END_RECORD", "experiment"), "executed_runs", value=1279)),
    ("late_return_called_valid", S(12, "valid_pieces", "유효성"), "invalid_returned_too_late", made_valid),
    ("changed_input_not_listed", S(12, "identity_copy", "changed"), "invalid_input_changed_at_the_end", put("IDENTITY", "changed", value=[])),
    ("arrays_changed_at_the_end_not_told", S(12, "arrays_copy", "IDENTITY.end"), "invalid_arrays_changed_at_the_end", put("IDENTITY", "changed", value=[])),
    ("seal_changed_at_the_end", O(3, "meta", "END_RECORD"), None, lambda: folder(changed=("C6_MANIFEST.json",))),
    ("seal_changed_at_the_end_not_told", {**S(12, "identity_copy", "changed"), **O(3, "meta", "END_RECORD")}, None,
     lambda: changed_after(folder(changed=("C6_MANIFEST.json",)), put("IDENTITY", "changed", value=[]))),
    ("seal_changed_at_the_end_but_the_options_as_before", O(4, "seal_copy", "IDENTITY.end"), None, lambda: folder(changed=("C6_MANIFEST.json",), odd={"same_options": True})),
    ("options_not_read_again_at_the_end", O(3, "meta", "END_RECORD"), None, lambda: folder(odd={"options": "ValueError: 합성"})),
    ("deadline_moved_in_all_three", S(12, "deadline_copy", "식"), "complete", later_clean),
    ("recording_began_late_without_a_wave", S(12, "deadline_copy", "wave 0 의 t_rec0"), "waves_zero", later_record),
    ("no_wave_although_the_preparation_was_in_time", S(12, "prep_time", "END_RECORD"), "waves_zero", zero_waves_in_time),
    ("returned_point_moved_out_of_the_box", S(6, "row_type", "수와 점"), "complete", lambda r: on_row(r, 140, lambda q: q["x"].__setitem__(0, 9.0))),
    ("uncalled_line_with_samples", S(4, "uncalled_line", "칸의 이름"), "last_wave_not_started", put("SUPERVISOR_A", -1, "samples", value={"rss": [], "disk": []})),
    ("called_line_without_its_exit_codes", S(4, "called_line", "칸의 이름"), "complete", lambda r: r["SUPERVISOR_A"][0].pop("exitcodes") and None),
    ("wave_returned_before_it_began", S(4, "line_time", "차례"), "complete", returned_at(-0.5)),
    ("wave_returned_before_the_watch_stopped", S(9, "stop_text", "멈춘 뒤에 돌아옴"), "complete", returned_at(1.5)),
    ("time_limit_changed_in_one_approval_copy", S(12, "approval_copy", "HEADER.approval"), "complete", put("HEADER", "approval", "binding", "times_s", "measure", value=51600.0)),
    ("gate_voltage_changed", S(12, "header_copy", "P0 와 견준 수"), "complete", put("HEADER", "p0_binding", "rows", 0, "V_first", value=2.0)),
    ("input_already_different_at_the_start", S(12, "identity_copy", "시작의 입력"), "complete", wrong_from_the_start),
    ("failed_input_check_called_equal", S(12, "identity_copy", "기대값과의 비교"), "invalid_input_changed_at_the_end", put("IDENTITY", "end", "scripts/reil_p0.py", "ok", value=True)),
    ("output_over_the_limit_called_complete", S(12, "run_a_copy", "validity"), "complete", put("RUN_A", "record", "output_bytes_after", value=2 * LIMITS["disk_new"])),
    ("size_check_failed_but_the_stage_is_complete", S(12, "launcher_copy", "stage 의 여섯"), "complete", put("META", "check4", "ok", value=False)),
    ("precheck_failed_but_the_run_was_handed_over", S(12, "launcher_copy", "stage 의 여섯"), "complete", put("PRECHECK", "ok", value=False)),
    ("started_row_in_a_wave_that_was_not_called", S(4, "uncalled_line", "행이 모두 시작 안 함"), "last_wave_not_started",
     lambda r: on_row(r, 1200, lambda q: q.update(state="STARTED_INTERRUPTED", t_start_rel=0.5))),
    ("evaluation_count_is_not_an_integer", S(6, "eval_count"), None, lambda: folder(AFTER1, tweak=bad_count)),
    ("span_of_the_long_unit_changed_in_both", S(9, "post_items"), "stopped_after_all_rows_finished",
     in_both(("SUPERVISOR_A", 0), ("RULE_A",), "post_checks", 0, "value", "span_s", value=950.0)),
    ("integrity_called_bad_in_all_three", S(11, "integrity_copy", "ok"), "complete",
     both(in_both(("STORE_A", "row_integrity"), ("ROW_INTEGRITY_A",), "ok", value=False), put("END_RECORD", "row_integrity_ok", value=False))),
    ("missing_columns_listed_for_a_good_row", S(11, "integrity_copy", "structural"), "complete",
     in_both(("STORE_A", "row_integrity"), ("ROW_INTEGRITY_A",), "units", "J_V|A1|0", "structural", value=[{"task_id": 130, "problem": "합성"}])),
]


# ---------------------------------------------------------------- v5 에서 더한 거부 — 두 창이 v4 에서 든 반례 · 관계마다 하나 · 여러 곳에 적힌 값
def later(d, k, dt):
    d[k] += dt


def rules_of(rec, k):
    """그 wave 의 규칙 기록 두 사본."""
    w = rec["RULE_A"]["waves"][WAVE(k)]
    return next(r for r in rec["RULE_A"]["rules"] if r["params"]["wave_id"] == w["wave"]), w["stop_rule"]


def event_appended(rec):
    rec["SUPERVISOR_A"][-1]["structural"].append(dict(RULE_EVENT, t=rec["SUPERVISOR_A"][-1]["structural"][0]["t"]))


def partial_replaced(rec, tid=1030):
    """둘째 부분 기록 (작업 1030) 의 자리에 규칙 사건을 넣고, 그 행을 '돌려받지 못함' 으로 적는다."""
    s = rec["SUPERVISOR_A"][-1]["structural"]
    i = next(i for i, e in enumerate(s) if e["task_id"] == ID(tid))
    s[i] = dict(RULE_EVENT, t=s[i]["t"])
    hide_partial(rec, tid)
    for ri in (rec["STORE_A"]["row_integrity"], rec["ROW_INTEGRITY_A"]):
        n = ri["units"][AT("rho|A0|1")]["start"]
        n.update(partials=n["partials"] - 1, not_returned=n["not_returned"] + 1)


SPLIT = "루프 안 규칙의 완료 하한 초과를 t_end 가 900 s 안으로 본다 (어긋남)"


def p5_split(rec):
    """900 s 안에 끝난 unit 의 까닭을 '완료 하한 초과' 로 바꾸고, 규칙 기록의 판정에만 '판정 불가' 를 적는다 (감시 줄은 900 s 안)."""
    ln = rec["SUPERVISOR_A"][-1]
    old, u = ln["global_stop"], [*ln["units"]][-1]
    first = float(re.search("첫 시작 ([0-9.]+)", old)[1])
    reword(old, LOOP.unit_text("lower_bound", u, ln["wave"], first, None, low=first + 900.25))(rec)
    p = rec["RULE_A"]["waves"][-1]["p5_units"][u]
    p["verdict"], p["basis"]["why"] = "UNDETERMINED", SPLIT


def undetermined_except_in_the_basis(rec):
    """감시 줄 · 사후 검사 · 사본에는 '판정 불가', 규칙 기록의 판정에는 900 s 안."""
    ln, u = rec["SUPERVISOR_A"][-1], AT("J_D|A0|2")
    f = {"wave": 1, "check": "P5", "task_id": None, "unit": u, "value": {"item": "UNDETERMINED", **rec["RULE_A"]["waves"][-1]["p5_units"][u]["basis"]}}
    ln["units"][u]["p5"] = rec["RULE_A"]["units"][u]["p5"] = rec["END_RECORD"]["experiment"]["unit_verdicts"][u] = "UNDETERMINED"
    ln["post_checks"], rec["RULE_A"]["post_checks"] = [f], [clone(f)]
    rec["OPERATION"]["waves"][-1]["n_post_checks"] = rec["END_RECORD"]["experiment"]["post_checks"] = 1
    ho = rec["END_RECORD"]["handoff"]
    ho["units"].remove(u)
    ho["excluded"][u] = ["P5 UNDETERMINED"]


def tick_at(k, i, fn):
    """규칙 기록의 두 사본에서 k 째 wave 의 i 째 tick 을 함께 고친다."""
    def f(rec):
        for one in rules_of(rec, k):
            fn(one["ticks"][i], one)
    return f


def sums(rec, k):
    """표본을 더하거나 뺀 뒤 요약 두 곳을 맞춘다."""
    v = resources_of(LINE(rec, k)["samples"], rec["OPERATION"]["waves"][WAVE(k)]["resources"]["p6"])
    for f in ("OPERATION", "RESOURCES"):
        rec[f]["waves"][WAVE(k)]["resources"] = clone(v)


def sample_begins_too_early(rec, k=1):
    """메모리 표본 하나가 바로 앞 바퀴의 규칙보다 먼저 시작했다고 적는다."""
    a, b = LINE(rec, k)["samples"]["rss"][4:6]
    b["t_before"] = a["t_after"]
    b["latency"] = b["t_after"] - b["t_before"]


def disk_sample_lost(rec):
    LINE(rec, 1)["samples"]["disk"].pop()
    sums(rec, 1)


def tick_lost(rec):
    for one in rules_of(rec, 1):
        one["ticks"].pop(0)
        one["n_calls"] -= 1


def sample_after_the_deadline(rec):
    """마감에서 멈춘 wave 의 마지막 바퀴가 마감을 넘기고도 규칙까지 갔다고 적는다."""
    ln = rec["SUPERVISOR_A"][-1]
    x, top = ln["samples"]["rss"][-1], ln["deadline_rel"]
    since = x["t_after"] - x["gap_since_valid"]
    x["t_after"] = top + 0.00001
    x.update(latency=x["t_after"] - x["t_before"], gap_since_valid=x["t_after"] - since)
    for one in rules_of(rec, -1):
        one["ticks"][-1][0] = top + 0.00002


def one_more_round(rec, dt=0.0005):
    """비용 규칙이 멈춰야 할 tick 뒤에 한 바퀴를 더 돌고 멈췄다고, 글과 시각까지 맞춰 적는다."""
    ln = rec["SUPERVISOR_A"][-1]
    old, x = ln["global_stop"], ln["samples"]["rss"][-1]
    ln["samples"]["rss"].append(dict(x, t_before=x["t_before"] + dt, t_after=x["t_after"] + dt, latency=(x["t_after"] + dt) - (x["t_before"] + dt), gap_since_valid=(x["t_after"] + dt) - x["t_after"]))
    sums(rec, -1)
    ones = rules_of(rec, -1)
    for one in ones:
        t, par = list(one["ticks"][-1]), one["params"]
        one["ticks"][-1][8] = None
        t[0] += dt
        t[7] = t[0] + (t[6] * par["maxfev"] * t[5]) / par["n_workers"]
        one["ticks"].append(t)
        one["n_calls"] += 1
    later_stop(rec, dt)
    reword(old, LOOP.cost_text(ones[0]["ticks"][-1], ones[0]["params"]))(rec)


def later_stop(rec, dt):
    """마지막 wave 가 dt 만큼 늦게 멈췄다 — 중단 행의 지난 시간도 맞춘다."""
    rec["SUPERVISOR_A"][-1]["t_stop"] += dt
    for rs in rows_of(rec):
        for r in rs:
            if r["state"] == "STARTED_INTERRUPTED":
                r["elapsed_s"] += dt


def round_after_the_sample_over_the_limit(rec, dt=0.0005):
    """상한을 넘은 메모리 표본 뒤에 상한 안의 표본을 하나 더 재고 멈췄다고, 까닭의 글은 그대로 두고 적는다."""
    ln = rec["SUPERVISOR_A"][-1]
    x = ln["samples"]["rss"][-1]
    ln["samples"]["rss"].append(dict(x, value=880000000, t_before=x["t_before"] + dt, t_after=x["t_after"] + dt, latency=(x["t_after"] + dt) - (x["t_before"] + dt), gap_since_valid=(x["t_after"] + dt) - x["t_after"]))
    sums(rec, -1)
    for one in rules_of(rec, -1):
        t = [x["t_after"], *one["ticks"][-1][1:]]
        if t[7] is not None:
            t[7] = t[0] + (t[6] * one["params"]["maxfev"] * t[5]) / one["params"]["n_workers"]
        one["ticks"].append(t)
        one["n_calls"] += 1
    later_stop(rec, dt)


def slow_disk_near_the_deadline(s):
    """마감에 멈출 실행에서, 끝에서 둘째 디스크 표본을 재는 데 5 s 를 넘게 걸림."""
    s.at = s.t0 + s.run({})[0]["samples"]["disk"][-2]["t_before"] - 0.00001
    return slow_disk(s)


def gap_told_as_the_deadline(rec):
    """메모리 공백에서 멈췄어야 하는 실행을 마감까지 갔다고 적는다 — 표본과 tick 은 그 실행의 것이고, 멈춘 때와 까닭은 마감에 멈춘 실행의 것이다."""
    src = halt(slow_disk_near_the_deadline, rest=SHORT)
    rec["SUPERVISOR_A"][-1]["samples"] = src["SUPERVISOR_A"][-1]["samples"]
    for a, b in zip(rules_of(src, -1), rules_of(rec, -1)):
        b["ticks"], b["n_calls"] = a["ticks"], a["n_calls"]
    sums(rec, -1)


def disk_sample_of_the_gap_lost(rec):
    rec["SUPERVISOR_A"][-1]["samples"]["disk"].pop()
    sums(rec, -1)


def tick_before_the_gap_lost(rec):
    for one in rules_of(rec, -1):
        one["ticks"].pop()
        one["n_calls"] -= 1


def fewer(t, one):
    """앞 tick 보다 완료가 하나 적은 tick — 셈과 투영은 맞춘다."""
    t[1:3], t[6] = [t[1] - 1, t[2] - 1], t[6] + 1
    if t[7] is not None:
        t[7] = t[0] + (t[6] * one["params"]["maxfev"] * t[5]) / one["params"]["n_workers"]


def shrinking_tick(rec, k=1, least=40):
    ticks = rules_of(rec, k)[0]["ticks"]
    fewer_at = next(i for i in range(1, len(ticks) - 1) if ticks[i][1] >= least and ticks[i][1] == ticks[i - 1][1])
    tick_at(k, fewer_at, fewer)(rec)


def tick_ahead_of_the_rows(rec, k=1):
    """첫 완료가 오기 바로 앞의 tick 에 완료 하나를 미리 센다."""
    ticks = rules_of(rec, k)[0]["ticks"]
    i = next(i for i, t in enumerate(ticks) if t[1]) - 1
    tick_at(k, i, lambda t, one: t.__setitem__(slice(1, 7), [1, 1, 0, 0, None, t[6] - 1]))(rec)


def closed_too_late(rec):
    """첫 unit 이 닫힌 때를 바로 다음 tick 으로 미룬다."""
    ticks, at = [t[0] for t in rules_of(rec, 0)[0]["ticks"]], rules_of(rec, 0)[0]["closed_at"][AT("J_V|A0|0")]
    for one in rules_of(rec, 0):
        one["closed_at"][AT("J_V|A0|0")] = ticks[ticks.index(at) + 1]


def worker_four(rec):
    e = rec["SUPERVISOR_A"][0]["worker_end"]
    e["4"] = e.pop("0")


def overlapping_tasks(rec):
    """작업자 0 의 셋째 작업이 둘째 작업이 끝나기 전에 시작했다고 적는다."""
    on_row(rec, 904, lambda r: r.__setitem__("t_start_rel", r["t_start_rel"] - 0.05))


def deadline_on_a_finished_task(rec):
    ln = rec["SUPERVISOR_A"][0]
    ln["worker_deadline"] = {"0": {"t": ln["t0"] + ln["deadline_rel"], "next_task": 0}}


def somebody_elses_task(rec):
    d = rec["SUPERVISOR_A"][-1]["worker_deadline"]
    d["0"]["next_task"] = d["1"]["next_task"]


def five_events(rec):
    s = rec["SUPERVISOR_A"][-1]["structural"]
    s += [clone(s[0]) for _ in range(4)]


def deadline_as_seen_by_the_workers(rec):
    """마감에 멈춘 까닭의 글을 '작업자가 마감을 보았다' 로, 적힌 곳마다."""
    ln = rec["SUPERVISOR_A"][-1]
    reword(ln["global_stop"], LOOP.edge_text(ln["limits"]["measure"], "작업자가 봄"))(rec)


def argument(flag, value, files=("HEADER", "META")):
    """명령줄의 인자 하나를 — 자식이 적은 것과 launcher 가 적은 것에서."""
    def f(rec):
        for n in files:
            argv = rec[n]["argv"]
            argv[argv.index(flag) + 1] = value
    return f


def valid_after_all(rec):
    """끝 기록을 쓴 뒤에 한도를 넘은 실행을, 끝 기록에 적힌 대로 유효라고 적는다."""
    end = rec["END_RECORD"]
    rec["RUN_A"].update(ok=True, validity=clone(end["validity"]), handoff=clone(end["handoff"]))
    rec["META"]["child_result"].update(ok=True, valid=True, reasons=[])
    rec["META"]["child"]["rc"] = 0
    rec["META"]["stage"]["terms"].update(child_ok=True, rc_0=True)


def four_threads(rec):
    rec["HEADER"]["blas_env"]["OMP_NUM_THREADS"] = rec["META"]["env_set"]["OMP_NUM_THREADS"] = "4"


ZERO, OLD_SEAL = "0" * 64, "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
def first_over_moved(rec):
    """용량 확인이 적은 '처음 넘은 표본의 시각' 을 감시 줄과 규칙 기록에서 함께 — 표본은 그대로."""
    for fails in (rec["SUPERVISOR_A"][-1]["post_checks"], rec["RULE_A"]["post_checks"]):
        later(fails[0]["value"]["first_over"], "t_after", 0.001)


def told_as(kind):
    """작업의 구조 오류의 종류를 적힌 곳 모두 (사건 · 부분 기록의 세 사본) 에서 함께."""
    def f(rec):
        for e in rec["SUPERVISOR_A"][-1]["structural"]:
            e["kind"] = kind
        on_part(rec, PT, lambda q: q["stop_error"].__setitem__("kind", kind))
    return f


def in_every_wave(*path, value):
    """규칙의 인자 하나를 모든 wave · 모든 사본에서 함께."""
    def f(rec):
        for k in range(4):
            for one in rules_of(rec, k):
                put_in(one["params"], path, value)
    return f


def put_in(d, path, value):
    for k in path[:-1]:
        d = d[k]
    d[path[-1]] = value


def moved_file(name, base="cwd"):
    """파일 하나의 자리를 적힌 곳 모두에서 함께 다른 폴더로 — 이름은 그대로."""
    def f(rec):
        cwd = rec["HEADER"]["cwd"]
        root = cwd if base == "cwd" else cwd.removesuffix("/bms-balancing")
        reword(f"{root}/{name}", f"/home/user/other/{name}")(rec)
    return f


def another_size(rec):
    """자료 파일의 크기를 적힌 곳 모두에서 함께."""
    def walk(d):
        for k, v in d.items() if isinstance(d, dict) else enumerate(d) if isinstance(d, list) else ():
            if type(v) is int and v == INPUTS["LFP_Data.xlsx"]["bytes"]:
                d[k] = v + 1
            else:
                walk(v)
    for n in PARTS:
        walk(rec[n])


def start_count(rec, unit, **more):
    """시작점의 셈 (두 사본) 을 그만큼 옮긴다."""
    for d in (rec["STORE_A"]["row_integrity"], rec["ROW_INTEGRITY_A"]):
        for k, v in more.items():
            d["units"][AT(unit)]["start"][k] += v


def row_told_as_uncalled(rec):
    """평가하다가 util 에서 실패한 행을 '한 번도 불리지 않음' 으로 — 셈까지 맞췄지만, 오류의 출처와 추적 줄에는 불린 것이 남아 있다."""
    on_row(rec, next(r["task_id"] for r in rec["ROWS_A"]["rows"] if r["unit"] == AT("J_D|A0|1")), lambda r: r.update(n_eval=0, x_first=None, x_first_note=NO_CALL))
    start_count(rec, "J_D|A0|1", observed=-1, unobserved=1)


def partial_told_as_uncalled(rec):
    """첫 평가에서 끝난 부분 기록을 '불리지 않음' 으로 — 추적 줄의 `fun` 만 그대로다."""
    on_part(rec, PT, lambda q: q.update(n_eval=0, x_first=None, x_first_note=NO_CALL))
    start_count(rec, "rho|A0|1", partials_unobserved=1)


def counts_forgotten(rec):
    """최적화 중에 끝난 부분 기록에서 수와 경고를 모두 지우고 '불리지 않음' 으로 — 추적 줄까지 맞췄지만, 세기 전에 끝난 것이면 단계가 "ours" 다."""
    on_part(rec, PT, lambda q: (uncounted(q), q.update(x_first=None, x_first_note=NO_CALL), q["stop_error"].update(traceback=came_by("optimize", 0))))
    entry(rec, PT)["traceback"] = came_by("optimize", 0)
    start_count(rec, "rho|A0|1", partials_unobserved=1)


def converged_against_the_gap(r):
    """간격 제약을 어긴 점을 '수렴' 으로 돌려받은 행 — 잔차 · 등급 · 증인은 그 점의 것이다."""
    was = {k: r[k] for k in ("status", "message", "termination", "n_eval", "nfev") + WARN}
    over_the_gap(r)
    r.update(was)


def launcher_sees_nothing(rec):
    """끝에서 소스가 달라졌다는 실행기의 기록은 그대로 두고 launcher 의 뒤쪽 대조만 '문제 없음' 으로."""
    rec["META"]["postcheck"].update(identity_link=[], problems=[], ok=True)
    rec["META"]["stage"]["terms"]["postcheck_ok"] = True


NESTED = (("HEADER", "approval", "approval"), ("PRECHECK", "approval", "approval"))      # 승인 블록의 두 사본

def smallest_cost_as_the_median(rec, k=1):
    """규칙 기록 두 사본의 가운데 tick 에서 중앙값을 그 wave 의 가장 작은 비용으로 바꾸고, 투영도 그 값으로 다시 계산해 적는다."""
    rows = [q for u in LINE(rec, k)["units"] for q in rec["STORE_A"]["phase_a"][u]]
    low = min(c for word, c in map(LOOP.sample_of, rows) if word == "적격")
    for one in rules_of(rec, k):
        t, par = one["ticks"][len(one["ticks"]) // 2], one["params"]
        t[5], t[7] = low, t[0] + (t[6] * par["maxfev"] * low) / par["n_workers"]


CLOCKS = (("META", "child", "wait_s"), ("META", "child_maxrss_kib"), ("META", "end_utc"), ("META", "postcheck", "utc"), ("HEADER", "start_utc"), ("END_RECORD", "stderr_bytes_at_end"))


def rebooked(change, kept=CLOCKS):
    """행 (STORE_A) · 감시 줄 · 규칙 기록만 고치고 (change), 거기서 계산되는 것은 실행기가 적는 대로 모두 다시 짓는다 — launcher 가 잰 것 · UTC 의 글 (kept) 과 끝에서 잰 산출의 크기는 바탕의 것이
    남는다. change 가 마감 시각의 표를 돌려주면 그것을 쓴다."""
    def f(rec):
        size = rec["RUN_A"]["record"]["output_bytes_after"] - sum(SIZES[n] for n in ("END_RECORD.json", *RECORDED))
        dl = change(rec) or rec["END_RECORD"]["deadlines"]
        s, given, p6 = rec["STORE_A"], iter(rec["RULE_A"]["rules"]), {w["wave"]: w["resources"]["p6"] for w in rec["OPERATION"]["waves"] if w["supervise_called"]}
        lines, pa = [], {}
        for ln in rec["SUPERVISOR_A"]:
            us = list(dict.fromkeys(ln["task_unit"][k] for k in sorted(ln["task_unit"], key=int)))
            pa.update({u: s["phase_a"][u] for u in us})
            seen = (ln, p6[ln["wave"]], (), next(given)) if ln["supervise_called"] else ()
            verdicts, _, post = after_wave(ln["wave"], us, pa, ln["t0"], *seen)
            back = ln["global_stop_returned"] if not seen else ln["global_stop"] if ln["global_stop"] is not None or not post else post_text(post, ln["wave"])
            lines.append({**ln, "units": verdicts, "post_checks": post, "global_stop_returned": back})
        new = on_disk(books(rec["HEADER"]["units"], {u: d["category"] for u, d in s["not_run"].items()}, pa, lines, rec["RULE_A"]["rules"], list(p6.values()), BLANK, dl, HASHES, size=size))
        for path in kept:
            put(*path, value=functools.reduce(dict.__getitem__, path, rec))(new)
        rec.update(new, mat=dict(new["mat"], stderr_bytes=rec["mat"]["stderr_bytes"]))      # stderr 의 파일은 그대로다
    return f


def ends_soon(rec, only=None, k=-1, last=None):
    """그 wave 에서 끝나지 않은 작업 (only 가 있으면 그것만) 이 0.4 s 만에 끝났다고 적는다 — 결과는 지어내고, 감시의 표본과 규칙의 셈은 그대로 둔다.
    last = (작업자, 그 하던 작업의 시작, 남은 작업의 수) → (하던 작업의 끝, 그 뒤의 작업마다 걸린 시간) — 0.4 s 대신 쓴다."""
    ln, s, now, left = rec["SUPERVISOR_A"][k], rec["STORE_A"], {}, {}
    todo = [(x, s["phase_a"][x["unit"]]) for x in plan(TABLE[0], {u: d["category"] for u, d in s["not_run"].items()}, MAT["npy"])[ln["wave"] - 1]]
    many = Counter(x["worker"] for x, rs in todo if rs[x["run_id"]]["state"] != "COMPLETED")
    for x, rs in todo:
        r, w = rs[x["run_id"]], x["worker"]
        if r["state"] != "COMPLETED" and (only is None or x["task_id"] in only):
            began = r["t_start_rel"] if r["t_start_rel"] is not None else now[w] + 0.0002
            t_start = ln["t0"] + began + 0.00005
            if last and w not in left:
                end, left[w] = last(w, began, many[w])
                t_end = ln["t0"] + end
            else:
                t_end = t_start + left.get(w, 0.4)
            r = rs[x["run_id"]] = dict(done(x, s["phase_a"]), state="COMPLETED", t_start_rel=began, t_start=t_start, t_end=t_end, wall=t_end - t_start, cpu=0.97 * (t_end - t_start))
        if r["state"] == "COMPLETED":
            now[w] = r["t_end"] - ln["t0"]


def last_view(rec):
    """적힌 그대로의 마지막 wave 를 관계들이 보는 꼴로."""
    ln = rec["SUPERVISOR_A"][-1]
    return LOOP.View(ln, rec["RULE_A"]["rules"][-1], sorted((r for u in dict.fromkeys(ln["task_unit"].values()) for r in rec["STORE_A"]["phase_a"][u]), key=lambda r: r["task_id"]))


def counted_in_order(rec):
    """규칙 기록을, tick 의 때와 센 수는 그대로 두고 적힌 시작과 끝의 차례로 다시 부른 것으로 바꾼다."""
    ln, rules = rec["SUPERVISOR_A"][-1], rec["RULE_A"]["rules"]
    by = {r["task_id"]: r for u in dict.fromkeys(ln["task_unit"].values()) for r in rec["STORE_A"]["phase_a"][u]}
    rule = LOOP.Rule(ln["wave"], {tid: ln["task_unit"][str(tid)] for tid in by}, MAXFEV, ln["remaining"])
    begun, done = (sorted((r[key] - zero, r["task_id"]) for r in by.values() if r["state"] in states) for key, zero, states in (("t_start_rel", 0, ("COMPLETED", "STARTED_INTERRUPTED")), ("t_end", ln["t0"], ("COMPLETED",))))
    for t in rules[-1]["ticks"]:
        while begun and begun[0][0] <= t[0]:
            at, tid = begun.pop(0)
            rule.begin(tid, at)
        while rule.n_done < t[1]:
            _, tid = done.pop(0)
            rule.finish(tid, by[tid])
        rule(t[0])
    rules[-1] = rule.record(FIXED)


def held_one(rec):
    """작업자 3 의 행 (번호 차례) 과, 그가 멈출 때까지 붙들고 있던 것이 그 가운데 몇째인가."""
    ln = rec["SUPERVISOR_A"][-1]
    rs = sorted((r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u] if r["worker"] == 3), key=lambda r: r["task_id"])
    return rs, next(i for i, r in enumerate(rs) if r["state"] == "STARTED_INTERRUPTED")


def let_go(ago):
    """작업자 3 이 멈출 때까지 붙들고 있던 작업을 멈추기 ago 초 앞에 끝냈고 그 뒤로는 다음 것을 하던 중이었다고 적는다 — 그 작업 하나를 기다리던 unit 은 바로 뒤의 tick 에 닫혔다고 적고, 표본과 규칙의
    셈은 그대로 둔다."""
    def f(rec):
        ln, one = rec["SUPERVISOR_A"][-1], rec["RULE_A"]["rules"][-1]
        rs, k = held_one(rec)
        u, end = ln["task_unit"][str(rs[k]["task_id"])], ln["t_stop"] - ago
        ends_soon(rec, {rs[k]["task_id"]}, last=lambda w, began, n: (end, None))
        r, tid = rs[k + 1], rs[k + 1]["task_id"]
        r.clear()
        r.update(task_id=tid, worker=3, state="STARTED_INTERRUPTED", t_start_rel=end + 0.0002, n_eval_observed="≥ 1 · 미확인", elapsed_s=ago - 0.0002, interrupt_reason=ln["global_stop"])
        one["closed_units"].append(u)
        one["closed_at"][u] = next(t[0] for t in one["ticks"] if t[0] >= end)
    return f


def all_ended_in_one_round(rec, ago=20.0, within=0.9):
    """작업자 3 이 붙들고 있던 작업과 그 뒤의 것을 모두, 멈추기 ago 초쯤 앞의 within 초 안에 끝내고 끝을 알렸고, 감시가 그 통지를 한 바퀴에 다 읽어 규칙이 그 tick 부터 모두 세었다고 적는다 (말없이 끝난
    작업자를 보면 큐를 비운다 — reil_c4_monitor.py:293–301). 바퀴의 수와 때, 다른 행은 그대로다. 지어낸 행의 수만큼 산출의 크기도 늘린다."""
    def f(rec):
        ln = rec["SUPERVISOR_A"][-1]
        rs, k = held_one(rec)
        v, left = last_view(rec), [r["task_id"] for r in rs[k:]]
        i, at = next((i, x["t_before"] - 0.002) for i, (x, w) in enumerate(zip(v.rss, v.waited)) if x["t_before"] > ln["t_stop"] - ago and w < 0.001)
        ends_soon(rec, {*left}, last=lambda w, began, n: (at - within, within / n - 0.0003))
        ends = [r["t_end"] - ln["t0"] for r in rows_of(rec)[0] if r["task_id"] in left]
        ln["worker_end"]["3"], ln["exitcodes"]["3"] = {"t": ln["t0"] + at + 0.001}, 0
        for t in rec["RULE_A"]["rules"][-1]["ticks"][i:]:
            t[1] += len(left)
        counted_in_order(rec)
        for x in ln["samples"]["disk"]:
            x["value"][0] += LOOP.BLOCK * sum(e <= x["t_before"] for e in ends)
        rec["OPERATION"]["waves"][-1]["resources"]["p6"]["new"] += LOOP.BLOCK * len(left)
        n[0] = len(left)
    n = [0]
    rebooked(f)(rec)
    output_of_a_run_left(rec, n[0])


def squeezed(rec, lead=4.75, each=0.14):
    """멈춘 unit 의 남은 행을 모두, 멈추기 앞의 lead 초에 몰아 끝났다고 적는다 — 감시가 아직 세지 못했다고 말할 수 있는 동안이다."""
    ln = rec["SUPERVISOR_A"][-1]
    first = min(r["t_start_rel"] for r in rec["STORE_A"]["phase_a"][ln["first_unit"]] if r["t_start_rel"] is not None)
    ends_soon(rec, last=lambda w, began, n: (min(first + 900.0, ln["t_stop"]) - lead + 0.01 * w, each))


def spread_out(rec):
    """900 s 를 넘긴 unit 의 남은 행을 그 900 s 에 고루 끝났다고 적고, 규칙이 그것을 세었다고도 적고, 멈춘 까닭은 '작업자 1 이 갑자기 끝났다' 로 바꾼다."""
    ends_soon(rec, last=lambda w, began, n: (began + (898.6 - 0.2 * w - began) / n, (898.6 - 0.2 * w - began) / n - 0.001))
    rec["SUPERVISOR_A"][-1]["exitcodes"]["1"] = -9
    stopped_by(rec, LOOP.dead_text(1, -9))
    counted_at_once(rec, -1)


def best_told_as_failed(rec, k=0):
    """한 unit 에서 가장 작은 값 셋을, 평가하기 전에 오류로 끝난 행이라고 적는다 — 규칙의 셈도 그렇게 다시 한다 (바로 앞에서 지은 기록이라야 한다)."""
    for r in sorted((r for r in rec["STORE_A"]["phase_a"][AT("J_V|A1|0")] if r["witness"] == "valid"), key=lambda r: r["value"])[:3]:
        solver_error(r, 0)
    ln, rules = rec["SUPERVISOR_A"][k], rec["RULE_A"]["rules"]
    rules[k] = LOOP.called_again(HEARD[k], ln, rules[k], [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]])


def last_wave_hidden():
    """온전히 끝난 실행의 마지막 wave 를 통째로 지운다 — 앞 wave 의 작업자 하나가 마지막 작업 바로 뒤에 갑자기 끝났고, 그래서 그 뒤의 ρ 는 돌지 않았다고 적는다. 끝에 잰 것 (kept) 은 그대로 둔다."""
    rec = folder()
    def cut(r):
        gone, ln, dl = r["SUPERVISOR_A"].pop(), r["SUPERVISOR_A"][-1], r["END_RECORD"]["deadlines"]
        u = gone["first_unit"]
        w = max(ln["worker_end"], key=lambda w: ln["worker_end"][w]["t"])
        del ln["worker_end"][w], r["STORE_A"]["phase_a"][u]
        ln["exitcodes"][w], ln["global_stop"] = -9, LOOP.dead_text(int(w), -9)
        r["RULE_A"]["rules"].pop()
        r["OPERATION"]["waves"].pop()
        r["STORE_A"]["not_run"][u] = {"category": PRE, "reason": None}
        return dict(dl, t_rec0=ln["t_return"] + 0.0101)
    rebooked(cut, (*CLOCKS, ("RUN_A", "record", "final_snapshot")))(rec)
    return rec


def smaller_than_before(rec, k=2, by=200000):
    """한 wave 의 산출 크기를 모두 (표본과, 돌아온 뒤에 다시 잰 것) 같은 만큼 줄인다 — wave 안에서 는 만큼은 그대로다."""
    for x in LINE(rec, k)["samples"]["disk"]:
        x["value"][0] -= by
    rec["OPERATION"]["waves"][WAVE(k)]["resources"]["p6"]["new"] -= by


def returned_in_time(rec):
    """마지막 wave 가 정리 마감을 280 s 넘겨 돌아와 무효인 실행을, 감시가 돌아온 바로 뒤에 돌아왔다고 적고 유효로 바꾼다 — 끝에 잰 시각 둘은 그대로다."""
    for f in ("HEADER", "OPERATION", "END_RECORD"):
        rec[f]["deadlines"]["t_rec0"] = rec["SUPERVISOR_A"][-1]["t_return"] + 0.0007
    made_valid(rec)


def uncalled(r, tid=391, note=None):
    """최적화기 자신의 오류로 끝난 행 — 평가 여섯 번 뒤인데 '한 번도 부르지 않았다' 고 적는다. 경고의 수는 평가 여섯 번의 것이 남는다."""
    if r["task_id"] == tid:
        solver_error(r, 6)
        r["error"].update(origin="optimizer", traceback=["reil_c4_h.py:840:_run_local", "_minimize.py:772:minimize"])
        r.update(n_eval=0, x_first=None, x_first_note=NO_CALL)


def uncalled_partial():
    """같은 것을 돌려받은 부분 기록에서."""
    place = ["reil_c4_h.py:840:_run_local", "_minimize.py:772:minimize", "main.py:300:_eval"]
    rec = halt(partials={PT: 6}, error=dict(SHORT_OF_MEMORY, origin="optimizer"))
    on_part(rec, PT, lambda q: (q.update(n_eval=0, x_first=None, x_first_note=NO_CALL), q["stop_error"].__setitem__("traceback", place)))
    rec["SUPERVISOR_A"][-1]["structural"][0]["traceback"] = place
    on_row(rec, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 0 · 미확인"))
    return rec


def told_by_the_worker(rec, i):
    """i 째 구조 사건을 '작업자 자신의 예외' 로 적고 부분 기록을 지운다 — 그 글은 모르는 옵션의 경고를 말한다."""
    ln = rec["SUPERVISOR_A"][-1]
    e = ln["structural"][i]
    ln["structural"][i] = {"task_id": None, "kind": "structural", "origin": "worker", "type": "OptimizeWarning", "message": UNKNOWN_OPTION + ": initial_tr_radius", "t": e["t"]}
    for r in (r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if r["task_id"] == e["task_id"]):
        del r["structural_partial"]
    if i == 0:
        stopped_by(rec, f"구조 오류: OptimizeWarning (worker · None) {UNKNOWN_OPTION}: initial_tr_radius")


def next_unit_was_slow(rec):
    """900 s 동안 멎어 있던 것은 첫 unit 의 작업 383 이 아니라, 같은 작업자의 다음 작업 387 이라고 적는다."""
    ln, rs = rec["SUPERVISOR_A"][0], rec["STORE_A"]["phase_a"][AT("J_V|A0|1")]
    ends_soon(rec, {383}, 0)
    began = rec["STORE_A"]["phase_a"][AT("J_D|A0|0")][127]["t_end"] - ln["t0"] + 0.0002
    rs[3] = {"task_id": 387, "worker": 3, "state": "STARTED_INTERRUPTED", "t_start_rel": began, "n_eval_observed": "≥ 1 · 미확인", "elapsed_s": ln["t_stop"] - began, "interrupt_reason": ln["global_stop"]}


def end_moved_inside(rec, by=600.0, cpu=True):
    """900 s 를 넘긴 unit 의 마지막 끝 시각을 그 한도의 by 초 안쪽으로 옮긴다 — cpu 가 참이면 그 행의 프로세스 시간도 걸린 시간에 맞춘다."""
    rs = rec["STORE_A"]["phase_a"][AT("rho|A0|2")]
    r = max(rs, key=lambda r: r["t_end"])
    r["t_end"] = rec["SUPERVISOR_A"][-1]["t0"] + min(q["t_start_rel"] for q in rs) + 900.0 - by
    r["wall"] = r["t_end"] - r["t_start"]
    r["cpu"] = min(r["cpu"], r["wall"]) if cpu else r["cpu"]


def never_began(rec):
    """멈출 때 하던 작업을 모두 '시작 안 함' 으로."""
    for rs in rec["STORE_A"]["phase_a"].values():
        for r in rs:
            if r["state"] == "STARTED_INTERRUPTED":
                r.update(state="NOT_STARTED", t_start_rel=None)
                del r["n_eval_observed"], r["elapsed_s"]


def stopped_by(rec, text):
    """마지막 wave 가 멈춘 까닭의 글을 감시 줄과 행에서 바꾼다 (사본은 `rebooked` 가 적는다)."""
    ln = rec["SUPERVISOR_A"][-1]
    for r in (r for rs in rec["STORE_A"]["phase_a"].values() for r in rs):
        if r["state"] != "COMPLETED" and r["interrupt_reason"] == ln["global_stop"]:
            r["interrupt_reason"] = text
            if r["state"] == "STARTED_INTERRUPTED":
                r["elapsed_s"] = ln["t_stop"] - r["t_start_rel"]
    ln["global_stop"] = text


def others_never_began(rec):
    """오류로 멈춘 wave 에서 나머지 셋이 하던 작업을 '시작 안 함' 으로 — 감시가 이미 읽은 시작 통지 셋이 기록에서 사라진다."""
    for r in (r for rs in rec["STORE_A"]["phase_a"].values() for r in rs):
        if r["state"] == "STARTED_INTERRUPTED" and "structural_partial" not in r:
            r.update(state="NOT_STARTED", t_start_rel=None)
            del r["n_eval_observed"], r["elapsed_s"]


SLOW_ONE = 255                                                         # 첫 wave 의 한가운데에서 한 unit 의 마지막에 9 s 가 걸리는 작업 — 나머지 셋은 그동안 0.3 s 마다 하나씩 끝낸다


def one_slow_row():
    """그 작업의 바로 뒤 작업은 평가 하나에 드는 시간이 중앙값보다 길다 — 시작을 당겨 적어도 중앙값이 그대로이도록."""
    return folder(wall=lambda x: 9.0 if x["task_id"] == SLOW_ONE else pace(x) * (1.1 if x["task_id"] == SLOW_ONE + 4 else 1.0))


def slow_row_ended_early(rec, by=8.0):
    """그 작업이 by 초 앞서 끝났고 다음 작업도 그만큼 앞서 시작했다고 적는다 — 규칙이 센 때는 그대로다."""
    rows = {r["task_id"]: r for rs in rec["STORE_A"]["phase_a"].values() for r in rs}
    a, b = rows[SLOW_ONE], rows[SLOW_ONE + 4]
    a.update(t_end=a["t_end"] - by, wall=(a["t_end"] - by) - a["t_start"], cpu=0.98)
    b.update(t_start_rel=b["t_start_rel"] - by, t_start=b["t_start"] - by, wall=b["t_end"] - (b["t_start"] - by))


def rested_before(rec, by=7.0):
    """그 작업을, 작업자가 by 초 쉰 뒤에 시작했다고 적는다 — 끝난 때는 그대로다."""
    r = next(r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if r["task_id"] == SLOW_ONE)
    r.update(t_start_rel=r["t_start_rel"] + by, t_start=r["t_start"] + by, wall=r["t_end"] - (r["t_start"] + by), cpu=0.98)


def last_one_not_counted(rec, k=0):
    """중지 없이 끝난 wave 의 마지막 완료를 규칙이 끝까지 세지 못했다고 적는다 — 그 작업의 unit 도 닫히지 않는다 (바로 앞에서 지은 기록이라야 한다)."""
    ln, rules, heard = rec["SUPERVISOR_A"][k], rec["RULE_A"]["rules"], clone(HEARD[k])
    whole = heard["calls"][-1][2]
    heard["calls"] = [(now, began, min(done, whole - 1), broken) for now, began, done, broken in heard["calls"]]
    rules[k] = LOOP.called_again(heard, ln, rules[k], [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]])


def counted_at_once(rec, k=0):
    """밀려 있던 통지를 규칙이 곧바로 셌다고 적는다 — 표본은 그대로이고, tick 마다 그때까지 끝난 행을 모두 센 규칙 기록으로 바꾼다."""
    ln, one = rec["SUPERVISOR_A"][k], rec["RULE_A"]["rules"][k]
    rows = [r for u in dict.fromkeys(ln["task_unit"].values()) for r in rec["STORE_A"]["phase_a"][u]]
    rule = LOOP.Rule(ln["wave"], {r["task_id"]: ln["task_unit"][str(r["task_id"])] for r in rows}, MAXFEV, ln["remaining"])
    todo = sorted([(r["t_start_rel"], 0, r["task_id"], None) for r in rows] + [(r["t_end"] - ln["t0"], 1, r["task_id"], r) for r in rows], key=lambda v: v[:3])
    for t in one["ticks"]:
        while todo and todo[0][0] <= t[0]:
            at, _, tid, r = todo.pop(0)
            rule.finish(tid, r) if r else rule.begin(tid, at)
        rule(t[0])
    rec["RULE_A"]["rules"][k] = rule.record(FIXED)


def slow_unit_as_a_dead_worker(rec):
    """unit 이 900 s 를 넘겨 멈춘 것을 '작업자 1 이 갑자기 끝났다' 로 — 규칙의 까닭도 지운다."""
    rec["SUPERVISOR_A"][-1]["exitcodes"]["1"] = -9
    one = rec["RULE_A"]["rules"][-1]
    one["stop"], one["unit_reasons"], one["ticks"][-1][-1] = None, {}, None
    stopped_by(rec, LOOP.dead_text(1, -9))


def error_as_the_deadline(rec):
    """작업자 하나의 예외로 1 s 만에 멈춘 wave 를 '측정 마감까지 돌았다' 로."""
    ln = rec["SUPERVISOR_A"][-1]
    ln["t_stop"] = ln["deadline_rel"] + 0.5
    ln["t_return"] = ln["t0"] + ln["t_stop"] + 0.11
    stopped_by(rec, LOOP.edge_text(ln["limits"]["measure"], "한 바퀴의 처음"))
    return dict(rec["END_RECORD"]["deadlines"], t_rec0=ln["t_return"] + 0.0007)


def last_word_dropped(rec):
    """돌려받은 부분 기록 하나를 그 사건과 함께 지운다 — 그 작업자가 스스로 끝났다는 종료 코드 0 은 남는다."""
    ln = rec["SUPERVISOR_A"][-1]
    ln["exitcodes"]["2"] = 0
    ln["structural"].pop()
    del rec["STORE_A"]["phase_a"][AT("rho|A0|1")][1030 - 1024]["structural_partial"]


def warned_everywhere(rec):
    """완료 행마다 모르는 옵션의 경고가 하나씩 더 있다."""
    for r in (r for rs in rec["STORE_A"]["phase_a"].values() for r in rs):
        r["warnings"] = sorted([*r["warnings"], f"OptimizeWarning: {UNKNOWN_OPTION}: initial_tr_radius"])
        r["warnings_n_total"] += 1
        r["warnings_n_distinct"] += 1


def warned_in_the_partial(rec):
    """우리 코드의 오류로 멈춘 실행의 부분 기록에 모르는 옵션의 경고가 하나 더 있다 — 그 경고는 첫 평가 앞에 나므로, 멈춘 까닭의 글에는 나오지 않는다."""
    on_part(rec, PT, lambda q: q.update(warnings=sorted([*q["warnings"], f"OptimizeWarning: {UNKNOWN_OPTION}: initial_tr_radius"]), warnings_n_total=q["warnings_n_total"] + 1,
                                        warnings_n_distinct=q["warnings_n_distinct"] + 1))


def stopped_by_a_warning(after_an_error=False):
    """모르는 옵션이라는 경고를 받아 전체를 멈춘 실행 — 앞뒤가 맞지만 옵션이 그대로 쓰인 실행이 아니다. after_an_error = 최적화기가 오류로 끝난 뒤에 멈춘 것."""
    rec = halt(partials={PT: 12 if after_an_error else SHAPE["rho"]["n_eval"]}, error=OPTION_WARNING)
    if after_an_error:
        on_part(rec, PT, returned_an_error)
    return rec


def old_denominator(gone):
    """행 925 (ρ) 는 증인이 아니고, gone 이면 J_D 의 가장 작은 값도 없다 — 분모가 커져 그 행의 값도 달라진다."""
    def f(r):
        if r["task_id"] == ID(925):
            over_the_gap(r)
        if gone and r["task_id"] == ID(256):
            r.update(value=2.5, fun=2.5)
    return f


def value_over_the_true_denominator():
    """분모를 다른 값으로 적은 기록에, 참 분모로 나눈 값이 증인이 아닌 행 하나에만 남아 있다."""
    true = folder(tweak=old_denominator(False))
    rec = folder(tweak=old_denominator(True))
    was = next(r for r in true["STORE_A"]["phase_a"][AT("rho|A0|0")] if r["task_id"] == ID(925))
    on_row(rec, 925, lambda q: q.update(value=was["value"], fun=was["fun"]))
    return rec


ENDINGS = ("t_return", "t_rec0", "final_snapshot", "wait_s", "start_utc", "end_utc", "utc")      # 할 일이 끝난 뒤에 적는 시각


def trace_of_a_warning(rec):
    """모르는 옵션의 경고가 부분 기록의 추적 줄 네 자리에만 남은 기록."""
    left = [f"OptimizeWarning: {UNKNOWN_OPTION}: 합성", *SHAPE["one"]["warnings"][:2]]
    on_part(rec, PT, lambda q: q["stop_error"].__setitem__("traceback", list(left)))
    entry(rec, PT)["traceback"] = list(left)


def trace_in_util(rec):
    """멈춘 오류의 추적 줄은 util 안을 말하는데 난 곳은 우리 코드라고 적은 기록 (네 자리 모두)."""
    on_part(rec, PT, lambda q: q["stop_error"].__setitem__("traceback", list(IN_UTIL["traceback"])))
    entry(rec, PT)["traceback"] = list(IN_UTIL["traceback"])


def told_otherwise(truth, story, kept):
    """truth 의 실행을 story 의 실행이라고 적은 기록 — 이름이 kept 에 든 칸에만 참인 실행에서 본 것이 그대로 남는다."""
    def leave(x, y):
        for k in [k for k in y if k in x] if isinstance(y, dict) else range(min(len(x), len(y))):
            if k in kept:
                y[k] = clone(x[k])
            elif isinstance(y[k], (dict, list)) and type(x[k]) is type(y[k]):
                leave(x[k], y[k])
    a, b = truth(), story()
    for n in PARTS:
        leave(a[n], b[n])
    return b


def the_row(rec, tid):
    return next(r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if r["task_id"] == ID(tid))


def told_as_evaluated(rec):
    """평가하기 전에 오류로 끝난 행을 '여섯 번 평가했고 첫 점은 예측과 같다' 고 적는다 — 경고의 수 0 은 그대로다."""
    r = the_row(rec, 391)
    r.update(n_eval=6, x_first=list(r["x_base"]), x_first_note=None)


def partial_told_as_evaluated(rec):
    """첫 평가 앞에 멈춘 부분 기록을 '한 번 평가했고 첫 점은 예측과 같다' 고 적는다 — 경고의 수 0 은 그대로다."""
    on_part(rec, PT, lambda q: q.update(n_eval=1, x_first=list(q["x_base"]), x_first_note=None))


def told_as_shorter(rec, by=3.0):
    """그 작업의 시작 통지는 그대로 두고, 계산은 by 초 뒤에 시작했다고 적는다 — 걸린 시간이 그만큼 짧아진다."""
    r = the_row(rec, SLOW_ONE)
    r.update(t_start=r["t_start"] + by, wall=r["t_end"] - (r["t_start"] + by), cpu=0.98)


def smaller_at_the_end(rec, by=200000):
    """끝에서 잰 산출의 크기 둘을 마지막 wave 뒤에 잰 것보다 작게."""
    rec["RUN_A"]["record"]["output_bytes_after"] -= by
    rec["META"]["check4"]["bytes"] -= by


def output_of_a_run_left(rec, rows=1280):
    """행이 rows 개 돌아온 실행을 wave 를 부른 적이 없는 실행으로 고쳐 적었는데, 그 행들이 stderr 에 적은 글은 남았다 — 끝에서 잰 크기 셋과 그 파일 자신이 말한다."""
    for par, k in ((rec["mat"], "stderr_bytes"), (rec["END_RECORD"]["stderr_bytes_at_end"], "bytes"), (rec["RUN_A"]["record"], "output_bytes_after"), (rec["META"]["check4"], "bytes")):
        par[k] += rows * LOOP.BLOCK
    return rec


def under_the_limit_after_all(rec):
    """끝 기록을 쓴 뒤 상한을 넘어 무효가 된 실행의 끝 기록 둘 (run-a 의 요약 · launcher) 을, 보통의 실행의 것으로 바꾼다 — 유효하고 인계한 실행이 된다."""
    story = folder()
    rec.update({n: story[n] for n in ("RUN_A", "META")})


def no_median(t, one):
    t[5] = t[7] = None


def at_task(tid, fn):
    """그 작업의 완료 행 하나만 고쳐 지은 기록 — 거기서 계산되는 사본은 모두 맞다."""
    return lambda: folder(tweak=lambda r: fn(r) and None if r["task_id"] == tid else None)


def lost_elsewhere(r):
    """시작점이 간격 제약을 지켰는데, 유한하지 않은 값을 다른 점에서 돌려받았다."""
    x = [r["x"][0] + 1e-3, *r["x"][1:]]
    no_value(r)
    at_point(r, x)


def broken_by_a_hair(r):
    """간격 제약을 5e-11 어긴 점 — 증인의 폭 (1e-10) 안이라 값이 분모가 된다. 최적화기의 폭은 1e-12 다."""
    out_of_budget(r)
    at_point(r, [*r["x"][:2], 0.25 + 1e-4 - 5e-11, 0.25])
    r.update(value=0.5, fun=0.5)


def worst_of(r):
    """상자 안에서 간격 제약을 가장 많이 어긴 점."""
    lo, hi = box_of(r["region"])
    return [*r["x"][:2], landed(lo[2], lo[2], hi[2]), hi[3]]


def found_better(r, k, J_V=0.5, J_D=2.5):
    """ρ 의 행이 제 처음 아홉 점의 k 째를 돌려받았고 거기서 두 성분이 이랬다 — 같은 아홉 점을 평가한 J_V (또는 J_D) 의 행은 그보다 나쁜 값이나 같은 값을 돌려받았다."""
    at_point(r, first_nine(r["x0"], *box_of(r["region"]))[k][0])
    v = max(J_V / 1.0, J_D / 2.0)
    r.update(components={"J_V": J_V, "J_D": J_D}, value=v, fun=v)


def not_finite(n):
    """유한하지 않은 평가가 n 번이었다고."""
    return lambda r: r.update(n_nonfinite=n)


def infinite(r):
    """돌려받은 값이 NaN 이 아니라 양의 무한대였다고 (유한하지 않은 평가는 그 하나)."""
    r.update(fun=math.inf, value=math.inf, n_nonfinite=1)


def out_of_rounds(r):
    """평가 수가 아니라 반복 수를 다 쓰고 끝났다고 (상태 6)."""
    r.update(heard(1990), status=6, message=ENDED[6][1], n_eval=1990, nfev=1990, nit=MAXITER)


def lost_among_the_nine(r):
    """아홉이 모두 간격 제약을 어긴 시작점에서, 어긴 만큼이 준 점만 NaN 이었고 그 끝의 것을 돌려받았다."""
    nine = first_nine(r["x0"], *box_of(r["region"]))
    lower = [k for k, (*_, gap) in enumerate(nine) if all(gap < g for *_, g in nine[:k])]
    no_value(r)
    at_point(r, nine[lower[-1]][0])
    r["n_nonfinite"] = len(lower)


def twins(first, second):
    """시작점이 다른 두 행이 비트까지 같은 결과로 끝났다 — 앞의 행에는 first 를, 뒤의 행에는 second 를."""
    def f(r):
        one_place((20, 21))(r)
        if r["unit"] == AT("J_V|A0|1") and r["run_id"] in (20, 21):
            (second if r["run_id"] == 21 else first)(r)
    return f


# 나올 수 없는 결과 — 이름 · 기대 · 영역 · run · {목적: `came_back` 의 셋}. 하나마다 규칙의 조각 몇을 붙든다: 그 조각을 빼거나 바꾸면 이 기록이 받아진다
FROM_THE_NINE, TOGETHER = S(6, "row_result", "돌려준 점"), S(7, "twin_rows", "처음 아홉 점")
RETURNS_THAT_CANNOT_BE = (
    ("value_lost_at_a_start_worse_than_its_fourth_point", FROM_THE_NINE, "A1", 2, {"J_V": (0, math.nan, 2)}),            # 넷째 점은 덜 어겼다 — 거기 값이 무엇이든 시작점의 NaN 을 밀어낸다
    ("value_lost_at_the_fourth_of_nine_that_kept_the_gap", FROM_THE_NINE, "A1", 0, {"J_V": (3, math.nan, 2)}),           # 첫 점의 NaN 이 남는다
    ("value_lost_after_the_nine_with_one_loss_too_few", FROM_THE_NINE, "A0", 5, {"J_V": (None, math.nan, 4)}),           # 어긴 만큼이 준 네 점과 돌려받은 점 — 다섯이어야 한다
    ("gap_broken_at_the_fifth_point_beside_kept_ones", FROM_THE_NINE, "A1", 25, {"J_V": (4, 3.5, 4)}),                   # 일곱이 지켰는데 유한하지 않은 것은 넷뿐이다
    ("infinite_value_beside_three_finite_ones", FROM_THE_NINE, "A1", 48, {"J_V": (8, math.inf, MAXFEV - 3)}),            # 무한대를 받은 목록은 유한한 값도 받는다
    ("infinite_value_at_the_start_beside_finite_ones", FROM_THE_NINE, "A1", 2, {"J_V": (0, math.inf, 1)}),
    ("infinite_value_at_the_fourth_point_beside_finite_ones", FROM_THE_NINE, "A1", 2, {"J_V": (3, math.inf, 3)}),
    ("infinite_value_on_an_edge_beside_finite_ones", FROM_THE_NINE, "A1", 3, {"J_V": (8, math.inf, 3)}),                      # 끝자리가 갈리는 좌표라 뒤에서 온 것일 수도 있지만, 다시 계산한 값이 아홉에서의 값을 말한다
    ("infinite_value_on_an_edge_at_the_fourth_point", FROM_THE_NINE, "A1", 3, {"J_V": (3, math.inf, 3)}),
    ("ratio_at_a_point_that_the_lost_start_shut_out", TOGETHER, "A0", 2, {"J_V": (1, 3.25, MAXFEV - 1), "rho": (1, 3.25, MAXFEV - 1)}),      # J_V 가 둘째 점에서만 유한했으면 ρ 의 첫 점은 NaN 이라, 다른 성한 점 없이는 둘째가 들지 못한다
    ("ratio_after_the_nine_and_none_at_the_start", H("넘친 비"), "A0", 4, {"J_V": (0, 3.25, MAXFEV - 1), "rho": (None, 3.5, MAXFEV - 1)}),       # 두 성분이 유한했던 시작점에서 ρ 도 유한했다
    ("equal_value_of_the_second_objective_at_the_start", TOGETHER, "A0", 4, {"J_V": (0, 3.25, MAXFEV - 1), "rho": (0, 3.25, 8, 2.004)}),     # J_D 의 행은 같은 값의 뒤 점을 돌려받았다
    ("equal_value_at_a_point_that_broke_the_gap_less", TOGETHER, "A0", 2, {"J_V": (4, 3.5, 0), "rho": (5, 3.5, 0)}),
    ("better_value_at_a_point_that_kept_the_gap", TOGETHER, "A0", 24, {"J_V": (3, 3.5, 0), "rho": (8, 3.0, 0)}),
)


def unclassified_budget():
    """평가 수를 다 쓴 끝을 '분류하지 못한 끝' 이라고 적은 부분 기록 — 상태 5 는 늘 예산으로 분류된다. 멈춘 까닭의 글도 모두 그렇게 적는다."""
    rec = halt(partials={PT: MAXFEV}, error=UNCLASSIFIED)
    on_part(rec, PT, lambda q: q.update(status=5, message=ENDED[5][1], nit=LONG))
    reword(f"status 0 · {ENDED[0][1]}", f"status 5 · {ENDED[5][1]}")(rec)
    return rec


def ended_with(rc):
    """자식의 종료 코드만 바꾸고 launcher 의 판정을 거기에 맞춘다."""
    def f(rec):
        m = rec["META"]
        m["child"]["rc"], m["stage"]["terms"]["rc_0"], m["stage"]["complete"], m["handoff_allowed"] = rc, False, False, False
    return f


def wait_of(name):
    """launcher 가 기다린 시간만 다른 실행의 것을 적는다."""
    return lambda rec: rec["META"]["child"].__setitem__("wait_s", NORMAL[name]()["META"]["child"]["wait_s"])


V5_REFUSE = [
    # 두 창이 v4 에서 든 반례 (review_reil_cobyqa_opts_impl_v4_20261224) 와 그 이웃
    ("rule_event_after_a_partial", S(7, "entry_task", "규칙의 사건은 맨 앞에 하나"), "stopped", event_appended),
    ("second_partial_replaced_by_a_rule_event", S(7, "entry_task", "규칙의 사건은 맨 앞에 하나"), "two_partials", partial_replaced),
    ("undetermined_only_in_the_rule_record", S(9, "rule_copy", "감시 줄의 P5 = 규칙 기록의 P5"), "last_task_seen_too_late", p5_split),
    ("undetermined_everywhere_but_the_rule_record", S(4, "post_checks", "P5"), "last_task_seen_too_late", lambda r: put("SUPERVISOR_A", -1, "units", "J_D|A0|2", "p5", value="UNDETERMINED")(r)),
    ("undetermined_with_its_post_check_but_not_in_the_basis", S(9, "rule_copy", "감시 줄의 P5 = 규칙 기록의 P5"), "last_task_seen_too_late", undetermined_except_in_the_basis),
    ("format_error_in_a_tick_without_a_finished_row", S(13, "loop_relation", "tick 의 셈"), "complete", tick_at(1, 0, lambda t, one: t.__setitem__(4, 1))),
    ("nine_samples_before_the_projection", S(13, "loop_relation", "비용의 투영"), "complete", lambda r: [one["params"].__setitem__("min_samples", 9) for one in rules_of(r, 0)][0:0]),
    ("time_of_the_last_tick_moved", S(9, "rule_record", "까닭의 글"), "unit_over_900_s", tick_at(2, -1, lambda t, one: later(t, 0, 0.125))),
    ("request_sha256_in_the_two_nested_copies", S(14, "argv_copy", "--execution-request-sha256"), "complete",
     lambda r: [r[f]["approval"]["approval"]["execution_request"].__setitem__("sha256", ZERO) for f in ("HEADER", "PRECHECK")][0:0]),
    ("second_seal_argument_in_the_launcher_record", O(4, "argv_form", "launcher 가 띄운 명령 = 자식이 적은 명령"), "complete", lambda r: r["META"]["argv"].extend(["--seal-manifest-sha256", OLD_SEAL])),
    ("second_seal_argument_in_both", O(4, "argv_form", "인자 열넷이 정해진 차례대로 한 번씩"), "complete", lambda r: [r[f]["argv"].extend(["--seal-manifest-sha256", OLD_SEAL]) for f in ("META", "HEADER")][0:0]),
    ("second_seal_argument_with_an_equals_sign", O(4, "argv_form", "launcher 가 띄운 명령 = 자식이 적은 명령"), "complete", lambda r: r["META"]["argv"].append("--seal-manifest-sha256=" + OLD_SEAL)),
    ("request_sha256_argument_in_both", {**S(14, "argv_copy", "--execution-request-sha256")}, "complete", argument("--execution-request-sha256", ZERO)),
    ("request_sha256_argument_in_the_launcher_record", O(4, "argv_form", "launcher 가 띄운 명령 = 자식이 적은 명령"), "complete", argument("--execution-request-sha256", ZERO, ("META",))),
    ("sources_sha256_in_the_header", S(14, "argv_copy", "--sources-sha256"), "complete", put("HEADER", "sources", "sha256", value=ZERO)),
    ("worker_four", S(13, "loop_relation", "작업자의 번호"), "complete", worker_four),
    ("deadline_seen_before_a_finished_task", S(13, "loop_relation", "마감을 본 작업자"), "complete", deadline_on_a_finished_task),
    ("run_called_valid_after_it_grew_too_large", S(12, "run_a_copy", "validity"), "invalid_too_large_after_the_end_record", valid_after_all),
    # 관계마다 하나 — 셈 · 요약 · 글은 맞춰 두어 그 관계만 어긋난다
    ("memory_sample_began_before_the_rule_of_the_round_before", S(13, "loop_relation", "표본의 차례"), "complete", sample_begins_too_early),
    ("disk_sample_lost", S(13, "loop_relation", "디스크 표본의 때"), "complete", disk_sample_lost),
    ("tick_lost", S(13, "loop_relation", "표본의 차례"), "complete", tick_lost),
    ("sample_after_the_deadline", S(13, "loop_relation", "마감과 표본"), "measurement_deadline", sample_after_the_deadline),
    ("one_more_round_after_the_cost_stop", S(13, "loop_relation", "멈춘 종류의 차례"), "cost_stop", one_more_round),
    ("tick_with_fewer_finished_tasks", S(13, "loop_relation", "tick 은 줄지 않음"), "complete", shrinking_tick),
    ("tick_ahead_of_the_rows", S(13, "loop_relation", "tick 과 행"), "complete", tick_ahead_of_the_rows),
    ("unit_closed_one_tick_too_late", S(13, "loop_relation", "unit 이 닫힌 때"), "complete", closed_too_late),
    ("task_before_the_worker_began", S(13, "loop_relation", "작업자의 시작"), "complete", lambda r: later(r["SUPERVISOR_A"][0]["workers"]["1"], "t", 1.0)),
    ("two_tasks_of_one_worker_overlap", S(13, "loop_relation", "한 번에 한 작업"), "complete", overlapping_tasks),
    ("worker_ended_before_its_last_task", S(13, "loop_relation", "끝을 알린 작업자"), "complete", lambda r: later(LINE(r, 1)["worker_end"]["0"], "t", -0.5)),
    ("deadline_seen_before_somebody_elses_task", S(13, "loop_relation", "마감을 본 작업자"), "workers_saw_the_deadline_too", somebody_elses_task),
    ("five_worker_events", S(13, "loop_relation", "마지막 말은 하나"), "worker_event", five_events),
    ("exit_code_missing_without_a_process_left", S(13, "loop_relation", "종료 코드"), "complete", put("SUPERVISOR_A", 1, "exitcodes", "2", value=None)),
    ("more_evaluations_than_maxfev", S(13, "loop_relation", "하던 작업의 평가 수"), "stopped", lambda r: on_row(r, 1030, lambda q: q.__setitem__("n_eval_observed", "≥ 2001 · 미확인"))),
    ("worker_ended_after_the_last_tick", S(13, "loop_relation", "중지 없이 끝난 wave"), "complete", lambda r: LINE(r, 1)["worker_end"]["0"].__setitem__("t", LINE(r, 1)["t_return"])),
    ("worker_began_in_a_wave_that_never_began", S(13, "loop_relation", "시작하지 못한 wave"), "wave_that_never_began",
     lambda r: r["SUPERVISOR_A"][-1]["workers"].__setitem__("0", {"pid": 1012, "t": r["SUPERVISOR_A"][-1]["t0"] + 0.01})),
    ("deadline_told_as_seen_by_the_workers", S(13, "loop_relation", "규칙을 부른 수"), "workers_saw_the_deadline_too", deadline_as_seen_by_the_workers),
    # 멈춘 까닭의 글과 시각
    ("exit_code_differs_from_the_reason", S(9, "stop_text", "감시"), "dead_worker", put("SUPERVISOR_A", -1, "exitcodes", "1", value=-15)),
    ("length_of_the_memory_gap_reworded_everywhere", S(9, "stop_text", "감시"), "memory_gap_during_a_disk_sample", reword("뒤 5.32 s", "뒤 4.32 s")),
    ("memory_gap_shorter_than_the_samples_say", S(9, "stop_text", "감시"), "memory_gap_during_a_disk_sample", reword("뒤 5.32 s", "뒤 5.12 s")),
    ("memory_gap_told_as_the_deadline", S(9, "stop_text", "감시"), "measurement_deadline", gap_told_as_the_deadline),
    ("one_more_round_after_the_sample_over_the_limit", S(9, "stop_text", "감시"), "memory_stop", round_after_the_sample_over_the_limit),
    ("disk_sample_of_the_memory_gap_lost", S(13, "loop_relation", "디스크 표본의 때"), "memory_gap_during_a_disk_sample", disk_sample_of_the_gap_lost),
    ("tick_before_the_memory_gap_lost", S(13, "loop_relation", "규칙을 부른 수"), "memory_gap_during_a_disk_sample", tick_before_the_gap_lost),
    ("recording_finished_before_it_began", S(12, "deadline_copy", "차례"), "complete", lambda r: r["RUN_A"]["record"].__setitem__("final_snapshot", r["END_RECORD"]["deadlines"]["t_rec0"] - 1.0)),
    ("preparation_longer_than_the_time_it_had", S(12, "deadline_copy", "준비의 끝"), "complete", put("HEADER", "prepare_elapsed_s", value=100.0)),
    # 값은 이 기록만으로 알 수 없어도 꼴과 범위는 실행기가 정하는 칸
    ("no_call_note_reworded", S(6, "no_call_note"), "no_call_row", lambda r: on_row(r, 391, lambda q: q.__setitem__("x_first_note", "다른 까닭"))),
    ("more_nonfinite_values_than_evaluations", S(6, "row_type", "수와 점"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("n_nonfinite", q["n_eval"] + 1))),
    ("structural_error_in_a_finished_row", S(6, "row_type", "오류의 꼴"), "no_call_row", lambda r: on_row(r, 391, lambda q: q["error"].__setitem__("kind", "structural"))),
    ("warning_count_without_its_text", S(6, "row_type", "경고의 수"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("warnings_n_distinct", 2))),
    ("partial_with_half_of_its_counts", S(7, "partial_type", "수와 경고"), "stopped", lambda r: on_part(r, PT, lambda q: q.pop("n_nonfinite"))),
    ("partial_began_after_it_was_sent", S(7, "partial_type", "시작한 때"), "stopped", lambda r: on_part(r, PT, lambda q: later(q, "t_start", 1000.0))),
    ("counts_of_another_stage", S(11, "counts_copy", "다른 단계의 칸"), "complete", put("COUNTS", "plan_counts", "not_run_b_units", value={"JD_EMPTY_MASK": 1})),
    ("process_left_in_the_group", S(12, "launcher_copy", "자식의 끝"), "complete", put("META", "child", "group", "status", value="alive")),
    ("empty_group_with_a_living_process", S(12, "launcher_copy", "자식의 정리"), "complete", put("META", "child", "group", "alive", value=[[765, "R"]])),
    ("killed_although_it_ended_in_time", S(12, "launcher_copy", "자식의 정리"), "complete", put("META", "child", "kill", value=[{"utc": "합성", "result": "sent"}])),
    ("another_environment_profile", S(14, "file_copy", "봉인의 환경 표"), "complete", put("HEADER", "identity", "record", "profile_sha256_now", value="0" * 64)),
    ("another_ledger", S(14, "argv_copy", "원장과 구현 기준"), "complete", put("HEADER", "ledger", value="/home/user/other/REIL_PREREQUISITES_STATUS_20261004.md")),
    ("another_implementation_basis", S(14, "argv_copy", "원장과 구현 기준"), "complete", put("HEADER", "implementation_basis", "opts_path", value="docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md")),
    ("raw_data_not_equal_to_p0", S(12, "header_copy", "P0 와 견준 수"), "complete", put("HEADER", "p0_binding", "equal", value=False)),
    ("module_loaded_by_another_loader", S(14, "file_copy", "모듈을 찾은 자리"), "complete", put("PRECHECK", "probe", "specs", "scripts.reil_c4_h", "loader", value="_frozen_importlib_external.SourcelessFileLoader")),
    ("four_threads_in_both", S(14, "argv_copy", "환경 변수"), "complete", four_threads),
    ("commit_moved_during_the_run", S(14, "argv_copy", "저장소의 기록"), "complete", put("META", "records", "head_end", "out", value="0" * 40)),
    # 여러 곳에 적힌 값을 기계로 뽑아 보다가 (copies_v6.py) 모형에서 찾은 빈칸
    ("approval_scope_in_the_two_nested_copies", S(12, "approval_copy", "승인의 뜻"), "complete", in_both(*NESTED, "scope", value="다른 실행 1 회")),
    ("approval_called_rejected_in_both", S(12, "approval_copy", "승인의 뜻"), "complete", in_both(*NESTED, "decision", value="REJECTED")),
    ("expected_hash_of_the_changed_input", S(12, "identity_copy", "끝의 이름과 기대값"), "invalid_input_changed_at_the_end",
     lambda r: r["IDENTITY"]["end"][r["IDENTITY"]["changed"][0]]["expected"].__setitem__("sha256", ZERO)),
    ("first_sample_over_the_limit_moved_in_both", S(9, "post_items"), "invalid_disk_stop", first_over_moved),
    ("judgment_of_the_bad_row_reworded_in_all_three", S(9, "post_items"), "invalid_format_error", reword("비용 표본 형식 오류 — termination converged", "비용 표본 형식 오류 — termination budget")),
    ("detail_of_the_broken_row_changed_in_both", S(11, "integrity_copy", "structural"), "invalid_bad_wall_time", reword("≠ t_end − t_start", "= t_end − t_start", ("STORE_A", "ROW_INTEGRITY_A"))),
    # 적힌 곳을 모두 함께 바꾼 것 — 실행기의 코드가 값을 정해 둔 자리라 함께 바꿔도 맞지 않는다
    ("kind_of_the_stop_error_in_every_copy", S(7, "entry_form", "작업의 사건"), "stopped", told_as("solver_error")),
    ("worker_event_with_a_traceback", S(7, "entry_form", "번호 없는 사건"), "worker_event", put("SUPERVISOR_A", -1, "structural", 0, "traceback", value=["합성"])),
    ("text_of_the_rule_in_every_copy", S(9, "rule_record", "설명 글"), "complete", in_every_wave("rules", "cost", value="다른 규칙")),
    ("name_of_a_tick_field_in_every_copy", S(9, "rule_record", "설명 글"), "complete", in_every_wave("tick_fields", 0, value="now")),
    ("path_of_a_module_in_every_copy", S(14, "file_copy", "자리"), "complete", moved_file("scripts/reil_c4_h.py")),
    ("path_of_an_input_in_every_copy", S(14, "file_copy", "자리"), "complete", moved_file(INPUT_AT["E3A_ROWS.json"])),
    ("path_of_the_environment_profile_in_every_copy", S(14, "file_copy", "자리"), "complete", moved_file("degradation-degeneracy/tools/env_profile.py", "root")),
    ("sha256_of_an_input_in_every_copy", S(12, "identity_copy", "입력의 기대값"), "complete", reword(INPUTS["P0_RESULT.json"]["sha256"], ZERO)),
    ("sha256_of_a_data_file_in_every_copy", S(12, "identity_copy", "입력의 기대값"), "complete", reword(INPUTS["util_LFP.py"]["sha256"], ZERO)),
    ("size_of_a_data_file_in_every_copy", S(12, "identity_copy", "입력의 기대값"), "complete", another_size),
    ("sha256_of_a_file_outside_the_lists_in_every_copy", S(14, "file_copy", "소스 목록 밖 파일의 기대값"), "complete", reword(EXTRA["bms-balancing/scripts/reil_c6_profile.py"]["sha256"], ZERO)),
    # 확인을 하나씩 빼 보다가 (field_table_v6.py --checks) 그것만 걸리는 경우가 없던 셋 — 확인은 이미 있었다
    ("rule_event_with_a_partial", S(7, "entry_task", "번호 없는 항목의 꼴"), "stop_rule_event", lambda r: r["SUPERVISOR_A"][-1]["structural"][0].__setitem__("partial", {})),
    ("recording_began_later_in_a_run_without_waves", S(12, "deadline_copy", "wave 0 의 t_rec0"), "waves_zero", lambda r: [later(r[f]["deadlines"], "t_rec0", 0.001) for f in ("END_RECORD", "HEADER", "OPERATION")][0:0]),
    ("module_row_not_ok_in_the_precheck", S(14, "file_copy", "두 대조의 판정"), "complete", lambda r: r["PRECHECK"]["modules"]["scripts/reil_c4_h.py"].update(ok=False, sha256=ZERO)),
    # 정상 기록을 실행기의 코드와 한 줄씩 견주다가 찾은 빈칸 — 값 · 점 · 첫 호출은 오류와 끝난 까닭에도 적혀 있다
    ("called_row_told_as_not_called", S(6, "no_call_error"), "rho_precondition", row_told_as_uncalled),
    ("called_partial_told_as_not_called", S(7, "partial_no_call_error", ""), "first_notice_failed", partial_told_as_uncalled),
    ("counts_missing_in_a_stop_during_the_optimization", S(7, "partial_type", "수와 경고"), "first_notice_failed", counts_forgotten),
    ("returned_value_in_a_stop_during_the_optimization", S(7, "partial_type", "돌려받은 칸"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("fun", 1.5))),
    ("stop_in_the_reevaluation_without_the_returned_point", S(7, "partial_type", "돌려받은 칸"), "stopped_in_reevaluation", lambda r: on_part(r, PT, lambda q: [q.pop(k) for k in GIVEN][0:0])),
    ("stop_in_the_reevaluation_with_another_count", S(7, "partial_type", "돌려받은 칸"), "stopped_in_reevaluation", lambda r: on_part(r, PT, lambda q: q.__setitem__("nfev", q["nfev"] + 1))),
    ("another_text_of_the_unclassified_end", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end",
     lambda r: on_part(r, PT, lambda q: q.__setitem__("message", ENDED[6][1]))),
    ("only_the_recomputed_value_is_not_finite", S(6, "row_result", "두 번 적힌 수"), "complete", lambda r: on_row(r, 140, lambda q: q.update(value=float("nan"), witness="invalid:NONFINITE"))),
    ("converged_without_a_finite_value", S(6, "row_result", "끝난 까닭"), "complete",
     lambda r: on_row(r, 141, lambda q: q.update(value=float("nan"), fun=float("nan"), n_nonfinite=q["n_eval"], witness="invalid:NONFINITE"))),
    ("converged_against_the_constraint", S(6, "row_result", "끝난 까닭"), "complete", lambda r: on_row(r, 397, converged_against_the_gap)),      # 처음 아홉 점이 모두 어긴 시작점 — '돌려준 점' 은 받는다
    ("value_not_finite_without_such_an_evaluation", S(6, "row_type", "수와 점"), "rows_without_a_witness", lambda r: on_row(r, 130, lambda q: q.__setitem__("n_nonfinite", 0))),
    ("launcher_told_nothing_of_the_changed_source", S(14, "file_copy", "launcher 가 다시 견준 IDENTITY"), "invalid_input_changed_at_the_end", launcher_sees_nothing),
    # 요청서의 글과 모형과 원문을 한 줄씩 다시 견주다가 더한 것
    ("smallest_cost_told_as_the_median", S(13, "loop_relation", "tick 과 행"), "complete", smallest_cost_as_the_median),
    ("slow_unit_not_told_in_a_cost_stop", S(13, "loop_relation", "unit 이 닫힌 때"), "cost_stop_when_a_unit_was_slow_too", lambda r: [one["unit_reasons"].clear() for one in rules_of(r, -1)][0:0]),
    ("point_within_the_tolerance_told_as_exact", S(6, "row_witness", "잔차 · 등급 · 활성 경계"), "rows_accepted_within_the_tolerance",
     lambda r: on_row(r, 385, lambda q: q.update(feasibility_class="exact_feasible", residuals=dict(q["residuals"], box="0", box_by_coord=["0"] * 4)))),
    ("error_before_the_option_warning_told_as_structural", {**S(7, "partial_type", "돌려받은 칸"), **O(6, "unknown_option", "부분 기록")}, None,
     made(lambda: stopped_by_a_warning(True), lambda r: on_part(r, PT, lambda q: q["error"].__setitem__("kind", "structural")))),
    ("broken_units_in_the_order_of_their_letters", S(12, "valid_pieces", "runner_a"), "invalid_two_bad_wall_times", lambda r: reword(AT("['J_V|A1|0', 'J_D|A0|1']"), AT("['J_D|A0|1', 'J_V|A1|0']"))(r)),
    ("partial_of_a_task_that_never_began", S(5, "row_form"), "stopped", partial_of_a_task_that_never_began),
    # 틀린 기록을 우리가 지어 보다가 받아들여진 것 — 일어난 일을 바꾸고 거기서 계산되는 사본은 모두 맞춘 기록이다
    ("rows_of_a_slow_unit_made_up", H(IN_A_STOP, LATE_NOTE, REST, SPOKEN), "unit_over_900_s", rebooked(ends_soon)),
    ("last_row_of_a_slow_unit_made_up", H(IN_A_STOP, LATE_NOTE, REST), None, made(lambda: folder(ALL_RHO, 0, done_first=(FIRST_WAVE(), FIRST_WAVE(), FIRST_WAVE(), FIRST_WAVE() - 1)), rebooked(ends_soon))),
    ("next_unit_told_as_the_slow_one", H(IN_A_STOP, LATE_NOTE), None, made(lambda: folder(ALL_RHO, 0, done_first=(224, 224, 224, 95)), rebooked(next_unit_was_slow))),
    ("late_end_moved_inside_900_s", H(IN_A_STOP, LATE_NOTE, REST), "slow_unit_in_a_stopped_wave", rebooked(end_moved_inside)),
    ("running_tasks_told_as_never_begun", H(REST, LOST), "unit_over_900_s", rebooked(never_began)),
    ("slow_unit_told_as_a_dead_worker", S(13, "loop_relation", "unit 이 닫힌 때"), "unit_over_900_s", rebooked(slow_unit_as_a_dead_worker)),
    ("error_told_as_the_deadline", S(13, "output_size", "stderr 보다 작지 않음"), "worker_event", rebooked(error_as_the_deadline, ())),
    ("error_told_as_the_deadline_without_the_clock_of_the_launcher", S(12, "launcher_copy", "기다린 시간"), "worker_event", rebooked(error_as_the_deadline)),
    ("structural_error_long_before_the_stop", H("멈출 일이 난 뒤"), None,
     made(lambda: halt(partials={PT: 3}, afterwards=True, rest=130.0), lambda r: later(r["SUPERVISOR_A"][-1]["structural"][0], "t", -100.0))),
    ("last_word_of_a_worker_dropped", H(LOST), "two_partials", rebooked(last_word_dropped)),
    # 1 s 를 다 기다린 바퀴가 없는 wave 에서 — 바퀴를 세어야만 드러난다
    ("running_tasks_told_as_never_begun_in_a_busy_wave", H(LOST), "stopped", rebooked(others_never_began)),
    ("slow_row_told_as_ended_early", H(LATE_NOTE), None, made(one_slow_row, rebooked(slow_row_ended_early))),
    ("worker_told_as_resting_before_a_slow_task", H(REST), None, made(one_slow_row, rebooked(rested_before))),
    ("last_finished_task_never_counted", S(13, "loop_relation", "중지 없이 끝난 wave"), None, made(NORMAL["complete"], rebooked(last_one_not_counted))),
    ("error_long_before_the_stop_in_a_busy_wave", H("멈출 일이 난 뒤"), None,
     made(lambda: halt(partials={PT: 3}, done_first=(31, 1, 31, 31)), lambda r: later(r["SUPERVISOR_A"][-1]["structural"][0], "t", -8.0))),
    ("piled_up_notices_told_as_counted_at_once", S(13, "loop_relation", "바퀴와 통지"), "notices_piled_up", rebooked(counted_at_once)),
    ("rows_of_a_slow_unit_spread_over_its_900_s", S(13, "loop_relation", "바퀴와 통지"), "unit_over_900_s", rebooked(spread_out)),
    ("last_wave_hidden_behind_a_dead_worker", S(13, "loop_relation", "바퀴와 통지"), None, last_wave_hidden),
    # 행을 지어내거나 숨기면 산출의 크기와 어긋난다 — 돌아온 행마다 같은 경고 덩어리가 stderr 파일에 적힌다
    ("rows_of_a_slow_unit_squeezed_into_its_last_moments", H("900 s 바로 아래", IN_A_STOP, SPOKEN), "unit_over_900_s", rebooked(squeezed)),
    ("rows_made_up_before_a_memory_stop", H(IN_A_STOP, SPOKEN), "memory_stop", rebooked(lambda r: squeezed(r, 0.5, 0.012))),
    ("best_rows_told_as_failed_before_the_first_evaluation", H(SPOKEN), None, made(NORMAL["notices_piled_up"], rebooked(best_told_as_failed))),
    ("output_of_a_wave_smaller_than_before", H("줄지 않음", SPOKEN), "complete", rebooked(smaller_than_before)),
    ("late_return_told_as_in_time_in_the_table_of_deadlines", H("마지막 반환 뒤", "정리 마감"), "invalid_returned_too_late", returned_in_time),
    ("late_return_told_as_just_in_time", H("마지막 반환 뒤", "정리 마감"), None, lambda: returned_sooner(0.5)),
    ("late_return_after_a_wave_that_was_not_called", H("정리 마감"), None, made(lambda: returned_after_an_uncalled_wave(30.0), wait_of("invalid_returned_too_late"))),
    ("data_of_another_digest", H("읽은 자료의 지문"), "complete", put("HEADER", "consumed", "models", "3", value=ZERO)),
    ("half_cell_of_another_digest", H("읽은 자료의 지문"), "complete", put("HEADER", "consumed", "halfcell", value=ZERO)),
    ("another_number_of_points", S(12, "header_copy", "P0 와 견준 수"), "complete", put("HEADER", "p0_binding", "rows", 3, "n_points", value=1000)),
    ("evaluations_not_told_but_their_warnings", S(6, "no_call_warnings"), None, lambda: folder(tweak=uncalled)),
    ("evaluations_not_told_but_their_warnings_in_a_partial", S(7, "partial_no_call_warnings"), None, uncalled_partial),
    ("option_warning_told_as_an_exception_of_the_worker", O(6, "unknown_option", "멈춘 까닭과 사건"), None, made(stopped_by_a_warning, rebooked(lambda r: told_by_the_worker(r, 0)))),
    ("option_warning_in_a_second_event", O(6, "unknown_option", "멈춘 까닭과 사건"), "two_partials", rebooked(lambda r: told_by_the_worker(r, 1))),
    ("option_warning_only_in_a_partial", O(6, "unknown_option", "부분 기록"), "stopped", rebooked(warned_in_the_partial)),
    ("value_over_another_denominator", S(2, "rho_value"), None, value_over_the_true_denominator),
    ("objective_below_zero", S(6, "row_type", "수와 점"), "complete", rebooked(lambda r: r["STORE_A"]["phase_a"][AT("J_V|A1|0")][12].update(value=-1.0, fun=-1.0))),
    ("denominator_below_zero", S(6, "row_type", "수와 점"), None, lambda: folder({"rho|A0|2": PRE}, tweak=lambda r: r.update(value=-0.5, fun=-0.5) if r["task_id"] == ID(700) else None)),
    ("two_evaluations_not_told", S(7, "partial_eval_bound"), "stopped", lambda r: on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 1 · 미확인"))),
    ("unknown_option_in_every_row", O(6, "unknown_option", "완료 행"), "complete", rebooked(warned_everywhere)),
    ("stopped_by_an_option_warning", O(6, "unknown_option", "부분 기록"), None, stopped_by_a_warning),
    ("stopped_by_an_option_warning_after_an_error", O(6, "unknown_option", "부분 기록"), None, lambda: stopped_by_a_warning(True)),
    ("late_return_told_as_in_time", H("기다린 시간의 위쪽", "정리 마감"), "complete", wait_of("invalid_returned_too_late")),
    ("last_wave_told_as_not_started", S(12, "launcher_copy", "기다린 시간"), "last_wave_not_started", wait_of("complete")),
    ("time_out_of_the_launcher_not_told", H("기다린 시간의 위쪽", "정리 마감"), "complete", lambda r: r["META"]["child"].__setitem__("wait_s", round(r["META"]["child"]["timeout_s"] + 0.001, 3))),
    ("time_out_of_the_launcher_made_up", S(12, "launcher_copy", "기다린 시간"), "complete", lambda r: (child_timed_out(r), wait_of("complete")(r))[0:0]),
    ("waiting_limit_shortened", H("기다리는 한도의 아래쪽"), "complete", put("META", "child", "timeout_s", value=20000.0)),
    ("memory_stop_made_up", H("메모리"), "memory_stop", put("META", "child_maxrss_kib", value=REAL["META"]["child_maxrss_kib"])),
    ("ledger_sha256_of_the_precheck_without_its_form", S(12, "approval_copy", "원장의 sha256"), "complete", put("PRECHECK", "approval", "ledger_sha256", value="0")),
    ("approval_names_another_request_in_both", S(14, "argv_copy", "승인한 요청서의 자리"), "complete", in_both(*NESTED, "execution_request", "path", value="docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md")),
    # 새 검토자가 이 모형에서 받아들여지는 것을 보인 거짓 기록과 그 이웃 — 이야기는 바꾸고, 참인 실행이 남긴 것 (경고의 수 · 기다린 시간 · 프로세스 시간 · 산출의 크기) 은 그대로 둔 것
    ("row_never_evaluated_told_as_evaluated", H("row_type 경고와 평가 수", "불리지 않음"), "no_call_row", rebooked(told_as_evaluated)),
    ("partial_never_evaluated_told_as_evaluated", H("partial_type 경고와 평가 수"), "stopped_no_call_partial", rebooked(partial_told_as_evaluated)),
    ("option_warning_told_as_an_error_of_the_reevaluation", H("partial_type 경고와 평가 수"), None, lambda: told_otherwise(stopped_by_a_warning, NORMAL["stopped_in_reevaluation"], ("warnings_n_total",))),
    ("option_warning_left_in_the_trace_of_another_error", S(7, "entry_form", "작업의 사건"), "stopped_in_reevaluation", trace_of_a_warning),
    ("error_of_a_row_without_its_trace", S(6, "row_type", "오류의 꼴"), "no_call_row", lambda r: on_row(r, 391, lambda q: q["error"].__setitem__("traceback", []))),
    ("spent_budget_told_as_converged", H("row_type 경고와 평가 수"), None,
     lambda: told_otherwise(lambda: folder(tweak=lambda r: out_of_budget(r) if r["task_id"] == ID(640) else None), folder, ("warnings_n_total", "n_total_sum"))),
    ("warnings_counted_without_a_text", S(6, "row_type", "경고의 수"), "complete", rebooked(lambda r: the_row(r, 140).update(warnings=[], warnings_n_distinct=0, warnings_distinct_exact=True))),
    ("late_end_moved_inside_900_s_with_its_cpu_left", H("프로세서 시간", IN_A_STOP, LATE_NOTE, REST), "slow_unit_in_a_stopped_wave", rebooked(lambda r: end_moved_inside(r, cpu=False))),
    ("late_end_moved_a_little_inside_900_s", H("900 s 바로 아래", IN_A_STOP, REST), "slow_unit_in_a_stopped_wave", rebooked(lambda r: end_moved_inside(r, 4.5))),
    ("slow_task_told_as_shorter_than_its_notices", H(REST), None, made(one_slow_row, rebooked(told_as_shorter))),
    ("unread_queue_told_as_read", S(13, "loop_relation", "돌아오기까지 걸린 시간"), None, lambda: told_otherwise(NORMAL["invalid_queue_left_unread"], NORMAL["memory_stop"], ENDINGS)),
    ("queue_left_unread_although_everyone_ended_by_itself", H("깨진 큐"), "invalid_queue_left_unread", put("SUPERVISOR_A", -1, "exitcodes", value=dict.fromkeys("0123", 0))),
    ("worker_failed_in_a_wave_without_a_stop", H("스스로 끝난 작업자의 코드"), "complete", put("SUPERVISOR_A", 1, "exitcodes", "2", value=1)),
    ("process_left_behind_told_as_gone", H("돌아온 때의 위쪽 끝"), None, lambda: told_otherwise(lambda: folder(happens={3: leftover_process}), folder, ENDINGS)),
    ("process_left_behind_made_up", S(13, "loop_relation", "돌아오기까지 걸린 시간"), None, lambda: told_otherwise(folder, lambda: folder(happens={3: leftover_process}), ENDINGS)),
    ("finished_wave_told_as_never_begun", H("줄지 않음", SPOKEN), None,
     lambda: told_otherwise(lambda: folder(rest=61.0082, wall=quick), lambda: folder(rest=61.0082, wall=quick, happens={3: never_ready}), ("p6", "output_bytes_after", "check4", "stderr_bytes_at_end"))),
    ("median_of_a_tick_dropped", S(13, "loop_relation", "비용의 투영"), "complete", tick_at(0, 200, no_median)),
    ("preparation_told_as_shorter", H("준비의 끝의 위쪽"), "complete", lambda r: later(r["HEADER"], "prepare_elapsed_s", -5.0)),
    ("output_at_the_end_smaller_than_after_the_last_wave", S(13, "output_size", "stderr 보다 작지 않음"), "complete", smaller_at_the_end),
    ("output_of_the_launcher_smaller_than_of_the_runner", H("줄지 않음", SPOKEN), "complete", lambda r: later(r["META"]["check4"], "bytes", -4096)),
    ("output_of_the_launcher_larger_than_what_was_written", H(SPOKEN), "complete", lambda r: later(r["META"]["check4"], "bytes", 500000)),
    ("output_over_the_limit_told_as_under", H("줄지 않음", SPOKEN), "invalid_too_large_after_the_end_record", under_the_limit_after_all),
    ("output_over_the_limit_before_the_end_record_not_told", H("끝 기록을 쓰기 전"), None, lambda: filled("after", 20000, odd={"unsaid": True})),
    # 두 번째 검토자들이 받아들여지는 것을 보인 거짓 기록과 그 이웃 — 사본은 모두 맞고, 최적화기와 util 의 코드로는 나올 수 없는 결과다
    ("reevaluation_error_on_a_point_that_has_a_value", S(6, "row_result", "재평가의 오류"), None, at_task(140, not_reevaluated)),
    ("returned_after_too_few_evaluations", S(6, "row_type", "수와 점"), None, at_task(140, lambda r: r.update(heard(8), n_eval=8, nfev=8))),
    ("budget_spent_in_too_few_iterations", S(6, "row_type", "수와 점"), None, at_task(140, lambda r: (out_of_budget(r), r.update(nit=995)))),
    ("converged_before_the_radius_could_shrink", S(6, "row_result", "끝난 까닭"), None, at_task(140, lambda r: r.update(heard(15), n_eval=15, nfev=15, nit=5))),
    ("converged_over_the_tolerance_of_the_constraint", S(6, "row_result", "끝난 까닭"), None, at_task(384, lambda r: at_point(r, [*r["x"][:2], 0.25 + 1e-4 - 5e-11, 0.25]))),
    ("returned_point_just_outside_the_box", S(6, "row_type", "수와 점"), None, at_task(384, lambda r: at_point(r, [1.1 + 5e-11, *r["x"][1:]]))),
    ("returned_point_that_is_not_a_number", S(6, "row_type", "수와 점"), None, at_task(141, no_point)),
    ("value_far_from_the_one_of_the_neighbouring_point", H("끝자리 좌표의 두 수"), None,
     at_task(384, lambda r: (at_point(r, [0.6000000000000001, *r["x"][1:]]), r.update(fun=r["value"] * (1 + 1e-6))))),
    ("unclassified_end_with_a_good_result", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", lambda r: on_part(r, PT, lambda q: q["x"].__setitem__(3, 0.0))),
    ("unclassified_end_with_the_status_of_the_budget", S(7, "partial_type", "돌려받은 칸"), None, unclassified_budget),
    ("early_failure_in_one_objective_only", S(7, "twin_rows", "처음 아홉 평가"), None, at_task(391, lambda r: solver_error(r, 6))),
    ("minimum_made_from_a_row_that_failed_early", S(7, "twin_rows", "처음 아홉 평가"), None, lambda: folder(tweak=lambda r: r.update(value=0.5, fun=0.5) if r["task_id"] == ID(391) else failed_early_together(r))),
    ("early_failures_of_two_kinds", S(7, "twin_rows", "처음 아홉 평가"), None, lambda: folder(tweak=lambda r: (failed_early_together(r), r["task_id"] == ID(391) and r["error"].update(message="다른 글"))[0])),
    ("row_never_called_alone", H("불리지 않음"), None, at_task(391, lambda r: solver_error(r, 0))),
    ("one_point_with_two_values", S(7, "twin_rows", "같은 점의 값"), None, at_task(392, lambda r: at_point(r, [SHAPE["one"]["x"][0] + 1e-6 * 7, *r["x"][1:]]))),
    ("many_starts_with_one_result", H("다른 시작점의 같은 점"), None, lambda: folder(tweak=one_place(range(20, 20 + SAME_ENDS)))),
    # 셋째 차례의 검토자가 받아들여지는 것을 보인 거짓 기록과 그 이웃
    ("many_starts_with_one_point_and_other_counts", H("다른 시작점의 같은 점"), None, lambda: folder(tweak=one_place_other_counts)),
    ("many_starts_with_one_point_on_an_edge", H("다른 시작점의 같은 점"), None, lambda: folder(tweak=at_the_corner(range(20, 20 + SAME_ENDS), [1.0, *CORNER[1:]]))),
    ("failure_in_the_ninth_evaluation_alone", S(7, "twin_rows", "처음 아홉 평가"), None, at_task(391, lambda r: solver_error(r, POINTS))),
    ("early_failure_told_by_a_partial_alone", S(7, "twin_rows", "처음 아홉 평가"), None,
     lambda: changed_after(halt(partials={1031: 4}, error=dict(STOP_ERROR, stage="ours")), lambda r: on_part(r, 1031, ended_by_its_error))),
    ("value_left_in_a_partial_that_failed", S(7, "partial_type", "돌려받은 칸"), "stopped_after_an_early_failure_was_recorded", lambda r: on_part(r, 1031, lambda q: q.update(value=0.5))),
    ("early_failure_told_as_an_error_of_the_optimizer", S(6, "row_type", "오류의 꼴"), None, at_task(391, lambda r: (solver_error(r, 6), r["error"].update(origin="optimizer")))),
    ("error_of_the_optimizer_told_as_from_util", S(6, "row_type", "오류의 꼴"), None, at_task(391, lambda r: (solver_error(r, 12), r["error"].update(traceback=list(IN_THE_OPTIMIZER))))),
    ("early_failure_of_the_optimizer_alone", S(7, "twin_rows", "처음 아홉 평가"), None, at_task(391, lambda r: (solver_error(r, 6), its_own_error(r)))),
    ("stop_in_util_told_as_ours", S(7, "entry_form", "작업의 사건"), "stopped", trace_in_util),
    # 넷째 차례의 검토자가 보인 것 — 하던 평가의 자리 · 맨 안쪽 줄 · 재평가에서 멈춘 작업이 적을 수 없는 오류
    ("early_failure_before_an_evaluation_already_begun", S(7, "twin_rows", "처음 아홉 평가"), None, during(5, lambda: halt(tweak=failed_early_by_the_optimizer))),
    ("error_in_our_code_told_as_of_the_optimizer", S(6, "row_type", "오류의 꼴"), None,
     at_task(391, lambda r: (solver_error(r, 12), r["error"].update(origin="optimizer", traceback=[*IN_THE_OPTIMIZER, "reil_c4_h.py:717:_evaluate"])))),
    ("stop_in_our_code_told_as_of_the_optimizer", S(7, "entry_form", "작업의 사건"), None, lambda: halt(partials={PT: 3}, error=dict(SHORT_OF_MEMORY, origin="optimizer"))),
    ("error_of_the_optimizer_in_a_stop_during_the_reevaluation", S(7, "partial_type", "돌려받은 칸"), "stopped_in_reevaluation", lambda r: on_part(r, PT, ended_by_its_error)),
    ("sizes_told_as_smaller_than_the_stderr_file", S(13, "output_size", "stderr 보다 작지 않음"), None, lambda: folder(first=-4096)),
    ("run_told_as_without_a_wave_with_its_output_left", H(SPOKEN), "waves_zero", output_of_a_run_left),
    ("lengths_of_the_watch_lines_missing", {"start_match": ((13, "unreadable", "TypeError"),)}, "complete", lambda r: r["mat"].update(line_bytes=None)),
    ("watch_line_longer_than_told", H("줄지 않음", SPOKEN), "complete", lambda r: later(r["mat"]["line_bytes"], 1, 4096)),
    ("child_ended_by_a_signal_in_time", S(12, "launcher_copy", "rc"), "complete", ended_with(-9)),
    ("no_exit_code_although_the_child_ended", S(12, "launcher_copy", "rc"), None, made(folder, child_timed_out, ended_with(None))),
    ("stderr_file_larger_than_told", H(SPOKEN), "complete", lambda r: later(r["mat"], "stderr_bytes", 1100)),
    ("stderr_file_smaller_than_told", H("줄지 않음", SPOKEN), "complete", lambda r: later(r["mat"], "stderr_bytes", -1)),
    ("stderr_file_missing", {"start_match": ((13, "unreadable", "TypeError"),)}, "complete", lambda r: r["mat"].update(stderr_bytes=None)),
    ("state_text_longer_than_told", H("줄지 않음", SPOKEN), "complete", lambda r: later(r["mat"], "after_bytes", 4096)),
    ("optimizer_printed_its_radius", O(6, "printed_option"), "complete", lambda r: later(r["mat"], "printed", "Starting the optimization procedure.\nInitial trust-region radius: 1.0.\n")),
]


def ended_sooner(by):
    """900 s 를 조금 넘긴 unit 의 마지막 행을 한도의 by 초 앞에 끝났다고 적고 나머지를 모두 맞춘 기록."""
    rec = NORMAL["slow_unit_in_a_stopped_wave"]()
    rebooked(lambda r: end_moved_inside(r, by))(rec)
    return rec


def returned_after_an_uncalled_wave(by):
    """남은 시간이 없어 마지막 wave 를 부르지 못했고, 정리 마감의 by 초 앞에 돌아온 실행 (그 앞의 wave 뒤에 오래 멎어 있었다)."""
    dl = deadlines()
    return folder(uncalled=True, rest=by + 0.0107 - TIMES["clean"], dl=dict(dl, t_rec0=dl["D_clean"] - by))


def returned_sooner(by):
    """정리 마감을 넘겨 돌아온 실행을 그 마감의 by 초 앞에 돌아왔다고 적고 나머지를 모두 맞춘 기록."""
    rec = NORMAL["invalid_returned_too_late"]()
    rebooked(lambda r: dict(r["END_RECORD"]["deadlines"], t_rec0=r["END_RECORD"]["deadlines"]["D_clean"] - by))(rec)
    return rec


def end_of_the_unit(rec):
    rs = rec["STORE_A"]["phase_a"][AT("rho|A0|2")]
    return max(r["t_end"] for r in rs) - rec["SUPERVISOR_A"][-1]["t0"] - min(r["t_start_rel"] for r in rs)


def seen_by(when):
    """작업자 하나가 마감을 보았다고 적은 때를 when(감시 줄, 그 작업자) 으로."""
    def f(rec):
        ln = rec["SUPERVISOR_A"][-1]
        w = next(iter(ln["worker_deadline"]))
        ln["worker_deadline"][w]["t"] = when(ln, w)
    return f


def hidden_call(rec):
    """`fun` 을 지나온 운영체제 오류로 멈춘 부분 기록을 '불리지 않음' 으로 — 경고도 함께 지웠다."""
    on_part(rec, PT, lambda q: q.update(heard(0), n_eval=0, x_first=None, x_first_note=NO_CALL))
    on_row(rec, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 0 · 미확인"))


def broke_after_closing():
    """규칙이 unit 을 닫은 바퀴에서 예외가 난 실행 — 실행기가 스스로 무효로 적는다. 닫힌 때가 어느 tick 에도 없어 관계 하나 ('unit 이 닫힌 때') 가 어긋난다. 유효한 실행이 아니므로 거부로 둔다."""
    global audit
    kept, audit = audit, lambda rec: []                                # `folder` 의 자체 점검이 그 관계를 먼저 잡는다
    try:
        return in_the_first(closed_then_broke, hide=ALL_RHO)
    finally:
        audit = kept


def went_on(rec):
    """멈춘 때에서 돌아온 때까지의 짧은 사이에, 하던 작업과 남은 작업을 차례로 다 마쳤다고."""
    ln = rec["SUPERVISOR_A"][-1]
    room = 0.9 * (ln["t_return"] - ln["t0"] - ln["t_stop"])
    ends_soon(rec, last=lambda w, began, n: (ln["t_stop"] + room / n, room / n - 0.00025))


def made_to_fail(change):
    """change 가 지어낸 완료 행을 모두 '최적화기가 오류로 끝났다' 고 — 그런 행은 stderr 에 남기는 것이 없어 산출의 크기와 어긋나지 않는다."""
    def f(rec):
        kept = {r["task_id"] for r in rows_of(rec)[0] if r["state"] == "COMPLETED"}
        change(rec)
        for r in rows_of(rec)[0]:
            if r["state"] == "COMPLETED" and r["task_id"] not in kept:
                solver_error(r, 12)
    return f


def in_its_own_words(late, by):
    """정리 마감을 late 초 넘겨 돌아온 실행을 by 초 앞에 돌아왔다고 — 끝에 잰 것 (마지막 시각 · 기다린 시간 · UTC) 은 참 그대로 둔다. 넘긴 시간은 기록을 쓰는 데 든 것이 된다."""
    return told_otherwise(lambda: returned_after_an_uncalled_wave(-late), lambda: returned_after_an_uncalled_wave(by), ("final_snapshot", "wait_s", "end_utc", "utc"))


LAST_RHO = 1152                                                        # 줄인 표에서 마지막 ρ wave 의 첫 작업


def one_by_one(x):
    """마지막 ρ wave 에서 작업자 1 과 3 은 긴 작업 하나 뒤에 1 s 쯤의 작업을 하나씩 이어 가고, 3 의 둘째 작업에는 20 s 가 더 든다 — unit 은 첫 시작에서 900 s 를 0.02 s 넘겨 끝난다."""
    n, w = x["task_id"] - ID(LAST_RHO), x["worker"]
    if n < 0:
        return quick(x)
    return 0.04 if w in (0, 2) else {1: (858.0, 0.9), 3: (850.0, 0.94)}[w][n > w] + (20.86 if n == 7 else 0.0)


def pulled_forward(rec, by):
    """작업자 3 의 둘째 작업이 by 초 일찍 끝났고 그 뒤의 작업과 마지막 말도 그만큼 앞이었다고."""
    ln = rec["SUPERVISOR_A"][-1]
    for r in rec["STORE_A"]["phase_a"][AT("rho|A0|2")]:
        if r["worker"] == 3 and r["task_id"] >= ID(LAST_RHO) + 7:
            r["t_end"] -= by
            if r["task_id"] > ID(LAST_RHO) + 7:
                r["t_start"] -= by
                r["t_start_rel"] -= by
            r["wall"] = r["t_end"] - r["t_start"]
            r["cpu"] = min(r["cpu"], r["wall"])
    ln["worker_end"]["3"]["t"] -= by


def ended_one_by_one_sooner(by):
    rec = folder(rest=900.0231, wall=one_by_one, happens={3: ends_with_the_deadline}, tweak=lambda r: solver_error(r, 12) if r["task_id"] >= ID(LAST_RHO) + 11 and r["worker"] == 3 else None)
    rebooked(lambda r: pulled_forward(r, by))(rec)
    return rec


def without_values(rec, k=0):
    """한 wave 의 메모리 표본에 값이 하나도 없었다고 — 예외의 글도 없다."""
    for x in rec["SUPERVISOR_A"][k]["samples"]["rss"]:
        x.update(value=None, gap_since_valid=x["latency"])


def left_out(rec):
    """인계 목록에서 unit 하나를 뺀다."""
    for f in ("END_RECORD", "RUN_A"):
        rec[f]["handoff"]["units"].remove(AT("J_V|A1|0"))


def dotted(rec):
    """승인한 요청서의 자리를 '..' 을 지나는 글로 — 가리키는 파일은 같다."""
    for f in ("HEADER", "PRECHECK"):
        at = rec[f]["approval"]["approval"]["execution_request"]
        at["path"] = "docs/../" + at["path"]


def told_otherwise_at_the_same_point(rec):
    """ρ 의 작업 903 이 J_V 의 작업 7 과 같은 점에서 끝났고 라벨도 같은데, 성분 J_V 는 그 행의 값과 다르다 — ρ 의 값은 다른 성분이 정하므로 그것만 보아서는 알 수 없다."""
    one = the_row(rec, 7)
    on_row(rec, 903, lambda r: (at_point(r, one["x"]), r.update({k: one[k] for k in ("n_out_PE", "n_out_NE")})))


def rested_elsewhere(s):
    """감시가 8 s 에 4 s 멎었고, 그 뒤에 작업자 하나가 3 s 를 쉬었다."""
    return {"gap": {next(x["task_id"] for x in s.tasks if x["worker"] == 2 and s.begins[x["task_id"]] >= 20.0): 3.0}, "asleep": (8.0, 4.0)}


def silent_until(stop):
    """작업자 하나가 아무 말도 하지 않은 채 wave 가 시작한 뒤 stop 초에 메모리로 멈춘다."""
    return lambda s: {"born": {2: 99.0}, "rss": after(stop, (LIMITS["rss"] + 4096, 0.00031, None))}


def stayed_on(s):
    """네 작업자의 마지막 말을 다 읽고도 감시가 6 s 더 돈다."""
    return {"stays": max(v["t"] for v in s.run({})[0]["worker_end"].values()) - s.t0 + 6.0}


def counted_again(rec, n, tid=PT, **more):
    """부분 기록의 평가 수를 n 으로 — 세 사본과, 감시가 본 하한도 함께."""
    on_part(rec, tid, lambda q: q.update(heard(n), n_eval=n, **more))
    on_row(rec, tid, lambda q: q.__setitem__("n_eval_observed", f"≥ {n} · 미확인"))


def failed_in_linear_algebra_again(rec, n):
    """이미 선형 계산 오류로 끝난 부분 기록을, n 째 평가에서 그랬다고."""
    counted_again(rec, n, EARLY, nfev=n - 1)


def error_beside_the_counts(r):
    """외삽 라벨 둘은 수로 적혀 있는데, 라벨을 세다 난 오류도 있다고."""
    counts = {k: r[k] for k in ("n_out_PE", "n_out_NE")}
    label_failed(r)
    r.update(counts)


def error_of_a_label_never_counted(r):
    """최적화 오류로 끝난 행에 라벨을 세다 난 오류도 있다고 — 그런 행은 라벨까지 가지 않는다."""
    label_failed(r)
    e = r["label_error"]
    solver_error(r, 12)
    r["label_error"] = e


def in_a_ratio(**pieces):
    """ρ 의 행 하나 (그 값은 J_D 쪽이 정했다) 의 성분에 이것을 적는다."""
    return lambda: folder(tweak=one_row(lambda r: r["components"].update(pieces), "rho|A0|0", 7))


def told_as_infeasible(r):
    """등급과 증인을 함께 '쓸 수 없는 점' 으로 — 잔차는 0 그대로다."""
    r["feasibility_class"] = "infeasible"
    r["witness"] = witness_of(r)


def rule_broke_too(rec):
    """멈춘 줄에 비용 규칙의 구조 사건을 하나 더한다 — 까닭의 글은 그대로다."""
    ln = rec["SUPERVISOR_A"][-1]
    ln["structural"].append(dict(RULE_EVENT, t=ln["t0"] + ln["t_stop"] - 0.001))


def valid_beside_its_reasons(rec):
    """끝 기록에만, 무효의 까닭을 그대로 둔 채 유효라고 적고 모두 인계한다."""
    reasons, run, meta = rec["END_RECORD"]["validity"]["reasons"], clone(rec["RUN_A"]), clone(rec["META"])
    made_valid(rec)
    rec.update(RUN_A=run, META=meta)
    rec["END_RECORD"]["validity"]["reasons"] = reasons


def pre_ok(rec):
    """끝에서 입력이 달라진 실행을, 사전 대조의 까닭은 둔 채 통과라고 적고 유효로 고친다. launcher 의 사후 검사는 떨어진 그대로라 인계는 없다."""
    rec["END_RECORD"]["pre"]["ok"] = True
    made_valid(rec)
    rec["META"]["stage"]["complete"] = rec["META"]["handoff_allowed"] = all(rec["META"]["stage"]["terms"].values())


def runner_ok(rec):
    """사후 검사가 떨어진 실행을, 그 까닭은 둔 채 통과라고 적고 유효로 고친다."""
    rec["END_RECORD"]["runner"]["ok"] = rec["OPERATION"]["runner"]["ok"] = True
    made_valid(rec)


def allowed_anyway(rec):
    rec["META"]["stage"]["complete"] = rec["META"]["handoff_allowed"] = True


def never_checked(rec):
    """사전 대조가 떨어졌는데 실행을 시작했다고."""
    rec["PRECHECK"]["ok"] = rec["META"]["stage"]["terms"]["precheck_ok"] = rec["META"]["stage"]["complete"] = rec["META"]["handoff_allowed"] = False


def deadlines_moved(**by):
    """마감 시각의 세 표를 똑같이."""
    def f(rec):
        for n in ("HEADER", "OPERATION", "END_RECORD"):
            for k, v in by.items():
                rec[n]["deadlines"][k] += v
    return f


def measured_longer(rec, by=1.0):
    """측정 마감을 by 초 늦춰 적고, wave 마다의 남은 시간과 그 글까지 맞춘다."""
    dl = clone(rec["END_RECORD"]["deadlines"])
    for k in ("D_meas", "D_clean", "D_rec"):
        dl[k] += by
    for ln, one in zip(rec["SUPERVISOR_A"], rec["RULE_A"]["rules"]):
        ln["remaining"] = ln["limits"]["measure"] = dl["D_meas"] - (rec["END_RECORD"]["deadlines"]["D_meas"] - ln["remaining"])
        ln["deadline_rel"] = (ln["t0"] + ln["remaining"]) - ln["t0"]
        one["params"]["deadline_rel"] = ln["remaining"]
    return dl


def in_the_binding(key, value):
    """승인 결속의 네 사본에 이 값을."""
    def f(rec):
        for d in (rec["HEADER"]["approval"]["binding"], rec["PRECHECK"]["approval"]["binding"], rec["HEADER"]["consumed_binding"], rec["PRECHECK"]["consumed"]):
            if key in d:
                d[key] = clone(value)
    return f


def event_told_as(kind, message):
    """작업자가 보낸 사건의 종류와 글을, 멈춘 까닭의 글까지 이것으로."""
    def f(rec):
        e = rec["SUPERVISOR_A"][-1]["structural"][0]
        e.update(type=kind, message=message)
        stopped_by(rec, f"구조 오류: {kind} ({e.get('origin')} · {e.get('stage')}) {message}")
    return rebooked(f)


def commands(change):
    """launcher 가 띄운 명령과 자식이 적은 명령을 똑같이."""
    def f(rec):
        rec["HEADER"]["argv"] = change(rec["HEADER"]["argv"])
        rec["META"]["argv"][5:] = rec["HEADER"]["argv"]
    return f


def in_the_runner(key, value):
    """실행기의 셈 하나를 끝 기록과 운영 기록에 똑같이."""
    return both(put("END_RECORD", "runner", key, value=value), put("OPERATION", "runner", key, value=value))


def texts_told(**cells):
    """경고의 칸 몇을 이렇게."""
    return lambda r: r.update({k: v(r) if callable(v) else v for k, v in cells.items()})


def three_with_two_warnings(r):
    """첫 평가에서 함께 끝난 세 행이 경고를 둘만 냈는데 다른 글 셋을 저장했다고."""
    if beside(r, "J_V|A0|1") and r["run_id"] == 7:
        solver_error(r, 1)
        r["warnings_n_total"] = 2


def one_error(tid=391, n=12):
    return folder(tweak=lambda r: solver_error(r, n) if r["task_id"] == tid else None)


def ended_before_it_began(rec):
    def f(r):
        r.update(t_end=r["t_start"] - 0.0001)
        r["wall"] = r["t_end"] - r["t_start"]
    on_row(rec, 391, f)


def retold(old, new):
    """멈춘 까닭의 글에서 이 부분만."""
    return rebooked(lambda rec: stopped_by(rec, re.sub(old, new, rec["SUPERVISOR_A"][-1]["global_stop"])))


def told_as_seen(rec):
    """작업자가 마감을 보았다는 글로."""
    ln = rec["SUPERVISOR_A"][-1]
    stopped_by(rec, LOOP.edge_text(ln["limits"]["measure"], "작업자가 봄"))


def told_as_dead(w):
    """작업자 w 가 말없이 끝나서 멈췄다고 — 종료 코드는 그대로다."""
    return rebooked(lambda rec: stopped_by(rec, LOOP.dead_text(w, rec["SUPERVISOR_A"][-1]["exitcodes"][w])))


def told_as_a_slow_unit(rec):
    """비용으로 멈춘 실행을, 시작한 지 900 s 가 안 된 unit 이 900 s 를 넘겨 멈췄다고."""
    ln, one = rec["SUPERVISOR_A"][-1], rec["RULE_A"]["rules"][-1]
    u, now = next(iter(ln["units"])), one["ticks"][-1][0]
    rows = rec["STORE_A"]["phase_a"][u]
    first = min(r["t_start_rel"] for r in rows if r["t_start_rel"] is not None)
    text = LOOP.unit_text("in_progress", u, ln["wave"], first, now, sum(r["state"] != "COMPLETED" for r in rows))
    one["ticks"][-1][8], one["unit_reasons"], one["stop"] = "unit", {u: text}, text
    stopped_by(rec, text)


def one_more_input(rec):
    """실행기가 읽지 않는 파일 하나가 입력의 표에 더 있다고 — 시작과 끝이 같다."""
    row = {"path": rec["HEADER"]["cwd"] + "/extra.json", "expected": {"sha256": "1" * 64, "bytes": 1}, "ok": True, "sha256": "1" * 64, "bytes": 1}
    for d in (rec["IDENTITY"]["start"], rec["IDENTITY"]["end"], rec["HEADER"]["inputs_start"]):
        d["extra.json"] = clone(row)


def one_data_file_unread(rec):
    for d in (rec["PRECHECK"]["data"], rec["META"]["postcheck"]["data"]):
        del d["util_LFP.py"]


def options_read_after_all(rec):
    """끝에서 옵션을 다시 읽지 못했다는 까닭으로 무효인 실행의 끝 기록에, 옵션은 맞게 적는다."""
    rec["END_RECORD"].update(options=clone(rec["STORE_A"]["options"]), options_error=None)


def smaller_before_the_end_record(rec):
    """끝 기록을 쓰기 전에 넘겼다는 크기를 상한보다 작게."""
    p = rec["RUN_A"]["record"]["problems"]
    p[0] = re.sub("산출 [0-9]+ B", f"산출 {LIMITS['disk_new'] - 1000} B", p[0])


def unknown_state_before_the_end_record(rec):
    """끝 기록을 쓰기 전의 상태를 있을 수 없는 이름으로 적고, 끝 기록만 무효 · 인계 0 으로 맞춘다."""
    end = rec["END_RECORD"]
    end["records_before_end"]["record_state"] = "RECORD_INCOMPLETE"
    end["validity"] = {"valid": False, "reasons": ["기록 — file_set_ok True · record_state RECORD_INCOMPLETE"]}
    end["handoff"] = {"units": [], "excluded": {u: ["실행 유효성 false — 인계 0"] for u in rec["STORE_A"]["phase_a"]}}
    rec["RUN_A"]["handoff"] = clone(end["handoff"])


def code_of_a_child_that_never_ended(rec):
    rec["META"]["child"]["rc"] = -9


def another_lock(rec):
    pc = rec["PRECHECK"]["seal_lock"]
    rec["HEADER"]["identity"]["record"]["lock_sha256_now"] = pc["lock_sha256"] = pc["manifest_lock_entry"] = "1" * 64


def another_finder(rec):
    p = rec["PRECHECK"]["probe"]
    p["specs"]["scripts"]["finder"] = next(k for k in p["meta_path"] if k != p["specs"]["scripts"]["finder"])


def interpreter(i, value):
    """launcher 가 띄운 명령의 앞 다섯 가운데 하나."""
    def f(rec):
        rec["META"]["argv"][i] = value
        if i == 0:
            rec["PRECHECK"]["probe"]["executable"] = value
    return f


def another_cache(rec):
    rec["PRECHECK"]["probe"]["pycache_prefix"] = rec["META"]["pycache_prefix"] = "/tmp/other"


def another_name(rec):
    """바깥 단계의 이름을, 그 이름으로 만드는 자리까지."""
    m = rec["META"]
    new = m["pycache_prefix"].removesuffix(m["name"]) + "07_phase_b"
    m.update(name="07_phase_b", pycache_prefix=new)
    m["argv"][4] = "pycache_prefix=" + new
    rec["PRECHECK"]["probe"]["pycache_prefix"] = new


def short_head(rec):
    for when in ("start", "end"):
        rec["META"]["records"]["head_" + when]["out"] = "0" * 39


def one_more_module(rec):
    for t in (rec["PRECHECK"]["modules"], rec["META"]["postcheck"]["modules"]):
        t["scripts/extra.py"] = clone(t["scripts/reil_p0.py"])
        t["scripts/extra.py"]["path"] = rec["HEADER"]["cwd"] + "/scripts/extra.py"


def changed_input_elsewhere(rec):
    n = rec["IDENTITY"]["changed"][0]
    rec["IDENTITY"]["end"][n]["path"] = "/tmp/other/" + n


def module_changed(rec):
    """모듈 하나가 실행 뒤에 달라졌는데 사후 대조는 통과했다고."""
    rec["META"]["postcheck"]["modules"]["scripts/reil_p0.py"].update(ok=False, sha256="1" * 64)


def in_the_partial(**cells):
    """부분 기록의 칸 몇을 세 사본에 이렇게 — 값이 함수면 그 기록을 받아 정한다."""
    return lambda rec: on_part(rec, PT, lambda q: q.update({k: v(q) if callable(v) else clone(v) for k, v in cells.items()}))


def error_told_as(**cells):
    """멈춘 작업의 오류를 감시 줄의 항목과 부분 기록의 세 사본에서 똑같이 바꾸고, 멈춘 까닭의 글도 맞춘다."""
    def f(rec):
        e = entry(rec, PT)
        was = f"구조 오류: {e['type']} ({e['origin']} · {e['stage']}) {e['message']}"[:400]
        e.update(clone(cells))
        on_part(rec, PT, lambda q: q["stop_error"].update(clone(cells)))
        reword(was, f"구조 오류: {e['type']} ({e['origin']} · {e['stage']}) {e['message']}"[:400])(rec)
    return f


def ended_otherwise(**cells):
    """분류하지 못했다는 끝을 이런 끝이었다고 — 멈춘 까닭의 글까지."""
    def f(rec):
        in_the_partial(**cells)(rec)
        q = next(r for r in rows_of(rec)[0] if r["task_id"] == ID(PT))["structural_partial"]
        error_told_as(message=own_stop(q, "UnclassifiedTermination")[0])(rec)
    return f


def within_the_gap(q):
    """그 점을 간격 제약 안으로."""
    return [*q["x"][:2], q["x"][2], q["x"][2] - 0.01]


def rule_event_told_as(**cells):
    """비용 규칙의 구조 사건을 이렇게 — 멈춘 까닭의 글까지."""
    def f(rec):
        e = rec["SUPERVISOR_A"][-1]["structural"][0]
        e.update(cells)
        stopped_by(rec, f"구조 오류: {e['type']} ({e['origin']} · {e['stage']}) {e['message']}"[:400])
    return rebooked(f)


def result_not_published(rec):
    """결과 파일을 내지 못했다고 하면서 그 오류는 적지 않았다."""
    end, why = rec["END_RECORD"], "STORE_A — 게시 실패 (재시도 없음): None"
    end["store_publish"].update(ok=False, error=None)
    rec["RUN_A"]["store_publish"] = clone(end["store_publish"])
    made_invalid(rec, [why])


def made_invalid(rec, reasons):
    """유효한 실행의 기록을 이 까닭들로 무효라고 — 끝 기록 · run-a 의 출력 · launcher 의 기록을 모두 맞춘다."""
    end, m = rec["END_RECORD"], rec["META"]
    end["validity"] = {"valid": False, "reasons": list(reasons)}
    end["handoff"] = {"units": [], "excluded": {u: ["실행 유효성 false — 인계 0"] for u in rec["STORE_A"]["phase_a"]}}
    rec["RUN_A"].update(ok=False, validity=clone(end["validity"]), handoff=clone(end["handoff"]))
    m["child_result"].update(ok=False, valid=False, reasons=list(reasons))
    m["child"]["rc"] = 1
    m["stage"]["terms"].update(child_ok=False, rc_0=False)
    m["stage"]["complete"] = m["handoff_allowed"] = False


def another_lock_before(rec):
    """launcher 가 본 환경 표의 지문만 (그 표와 봉인의 목록 두 곳에 똑같이) 다르다."""
    s = rec["PRECHECK"]["seal_lock"]
    s["lock_sha256"] = s["manifest_lock_entry"] = "1" * 64


def approved_from_the_root(rec):
    """승인 블록의 요청서 자리를 저장소의 뿌리가 아니라 파일 계통의 뿌리에서 적는다."""
    for path in NESTED:
        d = functools.reduce(dict.__getitem__, path, rec)["execution_request"]
        d["path"] = "/" + d["path"]


def timed_out_without_a_word(rec):
    """한도에서 끊은 자식이 10 s 안에 끝났는지를 적지 않았다."""
    child_timed_out(rec)
    rec["META"]["child"].update(rc=None, exited_after_kill=None)


def no_frame_after(rec):
    rec["META"]["postcheck"]["frame"] = {}


def missing_after(table):
    """launcher 의 사후 대조가 떨어졌는데, 그 표에 이름 하나가 없다."""
    def f(rec):
        launcher_says_no(rec)
        t = rec["META"]["postcheck"][table]
        del t[sorted(t)[0]]
    return f


def slow_text(kind):
    """900 s 를 넘긴 것을 다 끝난 뒤에 본 unit 의 까닭을, 이 종류의 글로."""
    def f(rec):
        ln, one = rec["SUPERVISOR_A"][-1], rec["RULE_A"]["rules"][-1]
        u = next(iter(one["unit_reasons"]))
        rows = rec["STORE_A"]["phase_a"][u]
        first, low = min(r["t_start_rel"] for r in rows), max(r["t_start_rel"] + r["wall"] for r in rows)
        text = LOOP.unit_text(kind, u, ln["wave"], first, one["ticks"][-1][0], 0, low, 0)
        one["unit_reasons"], one["stop"] = {u: text}, text
        stopped_by(rec, text)
    return rebooked(f)


def problem_of_the_approval(rec):
    """승인의 문제 하나를 적고도 실행을 시작했다고."""
    p = rec["PRECHECK"]
    p["problems"], p["approval_problems"] = [*p["problems"], "승인 — 합성"], ["승인 — 합성"]


def on_wave(change, k=-1):
    """k 째 wave 의 감시 줄 · 규칙 기록 · 행을 고친다 — 거기서 계산되는 것은 `rebooked` 가 다시 적는다."""
    def f(rec):
        ln, dl = rec["SUPERVISOR_A"][WAVE(k)], rec["END_RECORD"]["deadlines"]
        one, was = next(r for r in rec["RULE_A"]["rules"] if r["params"]["wave_id"] == ln["wave"]), ln["t_return"]
        change(ln, one, [r for u in dict.fromkeys(ln["task_unit"][t] for t in sorted(ln["task_unit"], key=int)) for r in rec["STORE_A"]["phase_a"][u]])
        return dict(dl, t_rec0=dl["t_rec0"] + ln["t_return"] - was)      # 마지막 wave 가 돌아온 때를 옮겼으면 그 뒤의 시각도 함께
    return rebooked(f)


def cost_told_instead(rec):
    """900 s 를 넘긴 unit 때문에 멈춘 실행을, 투영이 마감 안인데도 비용 때문이라고."""
    one = rec["RULE_A"]["rules"][-1]
    one["ticks"][-1][8] = "cost"
    one["stop"] = LOOP.cost_text(one["ticks"][-1], one["params"])
    stopped_by(rec, one["stop"])


def error_before_the_last_tick(ln, one, rows):
    """규칙 안의 예외 뒤에도 감시가 한 바퀴를 더 돌았다고."""
    t = one["ticks"]
    t[-2], t[-1] = t[-1], t[-2]
    t[-1][0] = ln["samples"]["rss"][-1]["t_after"] + 0.00001


def closed_one_told_as_slow(rec):
    """앞에서 이미 닫은 unit 이 900 s 를 넘긴 것을 늦게 보아 멈췄다고 — 글은 행과 맞는다."""
    ln, one = rec["SUPERVISOR_A"][-1], rec["RULE_A"]["rules"][-1]
    u, now = one["closed_units"][0], one["ticks"][-1][0]
    mine = rec["STORE_A"]["phase_a"][u]
    first = min(r["t_start_rel"] for r in mine)
    one["stop"] = one["unit_reasons"][u] = LOOP.unit_text("unobserved", u, ln["wave"], first, now, 0, max(r["t_start_rel"] + r["wall"] for r in mine), 0)
    stopped_by(rec, one["stop"])


def closed_a_tick_sooner(ln, one, rows):
    """unit 하나를, 그 마지막 완료를 세기 바로 앞의 tick 에서 닫았다고 — 행은 그 앞에 이미 끝나 있었다."""
    u, at = one["closed_units"][-1], [t[0] for t in one["ticks"]]
    one["closed_at"][u] = at[at.index(one["closed_at"][u]) - 1]


def moved_end(r, ln, at):
    """행 하나의 끝을 그때 (wave 의 시작부터) 로."""
    r["t_end"] = ln["t0"] + at
    r["wall"] = r["t_end"] - r["t_start"]
    r["cpu"] = 0.97 * r["wall"]


def ended_after_the_return(ln, one, rows):
    """멈춘 뒤에 끝난 행이 wave 가 돌아온 뒤에 끝났다고."""
    moved_end(max((r for r in rows if r["state"] == "COMPLETED"), key=lambda r: r["t_end"]), ln, ln["t_return"] - ln["t0"] + 0.2)


def began_after_the_return(ln, one, rows):
    """멈출 때 하던 작업 하나를 wave 가 돌아온 뒤에 시작했다고."""
    r = next(r for r in rows if r["state"] == "STARTED_INTERRUPTED")
    r["t_start_rel"] = ln["t_return"] - ln["t0"] + 0.2
    r["elapsed_s"] = ln["t_stop"] - r["t_start_rel"]


def end_after_its_event(ln, one, rows):
    """제 작업의 구조 오류로 끝난 작업자가 끝도 알렸다고."""
    e = ln["structural"][0]
    ln["worker_end"][str(next(r["worker"] for r in rows if r["task_id"] == e["task_id"]))] = {"t": e["t"] + 0.0001}


def event_after_the_return(ln, one, rows):
    ln["structural"][1]["t"] = ln["t_return"] + 0.2


def event_before_the_wave(ln, one, rows):
    ln["structural"][0]["t"] = ln["t0"] - 0.01


def worker_after_the_return(ln, one, rows):
    assert "2" not in ln["workers"]
    ln["workers"]["2"] = {"pid": 1010, "t": ln["t_return"] + 0.2}


def last_word_after_the_return(ln, one, rows):
    ln["worker_end"]["2"]["t"] = ln["t_return"] + 0.2


def deadline_seen_too_early(ln, one, rows):
    """작업자 하나가 마지막 작업을 마감 0.51 s 앞에 끝내고, 마감이 되기 전에 마감을 보았다고."""
    w = sorted(ln["worker_deadline"])[0]
    end = ln["limits"]["measure"] - 0.51
    moved_end(max((r for r in rows if str(r["worker"]) == w and r["state"] == "COMPLETED"), key=lambda r: r["t_end"]), ln, end)
    ln["worker_deadline"][w]["t"] = ln["t0"] + end + 0.01


def deadline_before_a_finished_task(ln, one, rows):
    """마감을 본 작업자의 다음 작업이, 이미 끝난 작업이라고."""
    w = sorted(ln["worker_deadline"])[0]
    ln["worker_deadline"][w]["next_task"] = max(r["task_id"] for r in rows if str(r["worker"]) == w and r["state"] == "COMPLETED")


def last_tick_gone(ln, one, rows):
    one["ticks"].pop()
    one["n_calls"] -= 1


def gap_told_after_the_rule(rec):
    """메모리 표본이 5 s 를 넘겨 멈춘 실행을, 그 표본 없이 — 규칙을 부른 뒤에 — 공백을 확인하고 멈췄다고."""
    ln = rec["SUPERVISOR_A"][-1]
    rss = ln["samples"]["rss"]
    rss.pop()
    stopped_by(rec, f"메모리 공백 (확인 · 표본 아님) — 마지막 유효 표본 뒤 {ln['t_stop'] - rss[-1]['t_after']:.2f} s > {float(ln['limits']['rss_gap'])} s")


def regapped(disk):
    """디스크 표본의 공백 칸을 앞의 표본에서 다시."""
    for a, b in zip(disk, disk[1:]):
        b["gap_since_valid"] = b["t_after"] - a["t_after"]


def beside_the_round(x, disk, at):
    """그 때에 잰 디스크 표본 하나 — 값은 앞의 표본과 같다."""
    return dict(clone(x), t_before=at, t_after=at + 0.0007, latency=(at + 0.0007) - at)


def disk_twice_in_the_last_round(ln, one, rows):
    disk = ln["samples"]["disk"]
    at = max(disk[-1]["t_after"], one["ticks"][-1][0]) + 0.0001
    disk.append(beside_the_round(disk[-1], disk, at))
    regapped(disk)


def disk_too_early(ln, one, rows):
    """조용한 사이의 디스크 표본 둘 가운데에서 한 번 더 쟀다고."""
    disk, ticks = ln["samples"]["disk"], [t[0] for t in one["ticks"]]
    i = len(disk) // 2
    at = next(t for t in ticks if t > disk[i]["t_after"] + 1.5) + 0.0001
    disk.insert(i + 1, beside_the_round(disk[i], disk, at))
    regapped(disk)


def disk_left_out(ln, one, rows):
    """조용한 사이의 디스크 표본 하나가 빠졌다."""
    disk = ln["samples"]["disk"]
    del disk[len(disk) // 2]
    regapped(disk)


def last_disk_gone(ln, one, rows):
    ln["samples"]["disk"].pop()


def disk_twice_in_a_round(ln, one, rows):
    disk = ln["samples"]["disk"]
    disk.append(beside_the_round(disk[-1], disk, disk[-1]["t_after"] + 0.0001))
    regapped(disk)


def event_without_workers(ln, one, rows):
    ln["structural"].append(dict(WORKER_EVENT, t=ln["t_return"] - 0.0001))


def row_without_workers(ln, one, rows):
    """시작하지 못한 wave 의 첫 작업을 시작했다고."""
    rows[0].update(state="STARTED_INTERRUPTED", t_start_rel=ln["t_stop"] - 0.0001, n_eval_observed="≥ 0 · 미확인", elapsed_s=0.0001)


def back_too_soon(ln, one, rows):
    """끝내지 못한 작업자가 하나 있는 채 멈춘 wave 가 22 s 만에 돌아왔다고 — 강제로 끝내고 기다리는 5 s 가 빠졌다."""
    ln["t_return"] = ln["t0"] + ln["t_stop"] + 22.0


def counted_back(kind):
    """큐에 밀린 통지를 하나씩 읽는 사이에, 셈의 합은 그대로인데 적격 (2) 이나 뺀 것 (3) 의 수가 하나 줄었다가 돌아온다고."""
    def f(ln, one, rows):
        t = one["ticks"]
        i = next(i for i in range(1, len(t)) if t[i][3] == t[i - 1][3] + 1 and t[i][2] < 7 and t[i + 1][1] == t[i][1])
        last = max(k for k in range(i, len(t)) if t[k][1] == t[i][1])
        at = t[i] if kind == 2 else t[last]
        at[2], at[3] = at[2] + 1, at[3] - 1
    return f


def errors_in_a_pile():
    return folder(happens={0: piled_up}, wall=hasty, tweak=lambda r: solver_error(r, 12) if r["unit"] == list(TABLE[0])[0] and r["run_id"] in (2, 5) else None)


def counted_sooner(rec, by=2):
    """밀린 통지를 하나씩 읽는 규칙이, 완료를 읽을 수 있던 것보다 빨리 셌다고 (바로 앞에서 지은 기록이라야 한다)."""
    ln, rules, heard = rec["SUPERVISOR_A"][0], rec["RULE_A"]["rules"], clone(HEARD[0])
    rows = [r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u]]
    ended, done = sorted(r["t_end"] - ln["t0"] for r in rows), 0
    for call in heard["calls"]:
        done = max(call[2], min(call[2] + by, done + 1, sum(e <= call[0] for e in ended)))
        call[1:3] = [max(call[1], min(len(rows), done + 4)), done]
    rules[0] = LOOP.called_again(heard, ln, rules[0], rows)


# ---- 멈춘 wave 와 중지 없이 끝난 wave — 한쪽에만 있던 거짓을 다른 쪽에
def flawed_first(r):
    """그 wave 의 첫 작업에 걸린 시간이 시각의 차와 다르다."""
    if r["task_id"] == ID(1024):
        r["wall"] = 0.5


def started_later(by):
    """마지막 wave 를 늦게 시작했다고 — 그 wave 의 절대 시각을 모두 함께 늦추고, 남은 시간은 그만큼 짧다. by(감시 줄, 규칙 기록) → 몇 초."""
    def f(rec):
        ln, one, dl = rec["SUPERVISOR_A"][-1], rec["RULE_A"]["rules"][-1], rec["END_RECORD"]["deadlines"]
        d = by(ln, one)
        for x in (ln, *(x for k in ("workers", "worker_end", "worker_deadline") for x in ln[k].values()), *(r for u in ln["units"] for r in rec["STORE_A"]["phase_a"][u])):
            x.update({k: x[k] + d for k in ("t0", "t_return", "t", "t_start", "t_end") if k in x})
        ln["remaining"] = ln["limits"]["measure"] = one["params"]["deadline_rel"] = dl["D_meas"] - ln["t0"]
        ln["deadline_rel"], ln["t0_utc"] = (ln["t0"] + ln["remaining"]) - ln["t0"], clock(ln["t0"], dl)
        return dict(dl, t_rec0=dl["t_rec0"] + d)
    return rebooked(f, kept=())


def past_the_deadline(ln, one):
    """마지막 메모리 표본이 측정 마감을 0.1 ms 넘겨 끝나도록."""
    return ln["remaining"] - ln["samples"]["rss"][-1]["t_after"] + 0.0001


def over_the_deadline(ln, one):
    """가장 큰 비용의 투영이 측정 마감을 1 s 넘기도록."""
    return ln["remaining"] - max(t[7] for t in one["ticks"] if t[7] is not None) + 1.0


def fifth_word(ln, one, rows, kind=WORKER_EVENT["type"]):
    """네 작업자가 모두 끝을 알린 wave 에, 작업자의 번호 없는 사건이 하나 더 있었다고."""
    ln["structural"] = [dict(WORKER_EVENT, type=kind, t=ln["t_return"] - 0.2)]


def one_call_more(rec, n=1):
    """마지막 wave 에서 규칙을 그만큼 더 (음수면 덜) 불렀다고 — tick 은 그대로다."""
    for one in rules_of(rec, -1):
        one["n_calls"] += n


def closed_at_the_time(at):
    """멈춘 wave 에서 닫힌 unit 하나의 닫힌 때를 그때로 — 적힌 곳마다."""
    def f(rec):
        for one in rules_of(rec, -1):
            one["closed_at"][one["closed_units"][-1]] = at(LINE(rec, -1))
    return f


def reason_in_a_quiet_wave(rec, k=1):
    """중지 없이 끝난 wave 의 규칙 기록에만 900 s 를 넘겼다는 까닭과 '판정 불가' 를 적는다 (감시 줄은 900 s 안)."""
    ln, w = LINE(rec, k), rec["RULE_A"]["waves"][WAVE(k)]
    u = [*ln["units"]][-1]
    p = w["p5_units"][u]
    first = p["basis"]["first_start_rel"]
    for one in rules_of(rec, k):
        one["unit_reasons"] = {u: LOOP.unit_text("lower_bound", u, ln["wave"], first, None, low=first + 900.25)}
    p["verdict"], p["basis"]["why"] = "UNDETERMINED", SPLIT


def unnoticed(make):
    """비용 규칙이, 평가한 적이 없는데 오류로 끝나지도 않은 행을 '오류로 끝난 행' 처럼 표본에서 빼고 지나갔다고 적은 기록 (실행기의 규칙은 형식 오류로 멈춘다)."""
    def f():
        was = LOOP.sample_of
        LOOP.sample_of = lambda row: was(row) if row["n_eval"] else ("뺌", None)
        try:
            return make()
        finally:
            LOOP.sample_of = was
    return f


V6_REFUSE = [                                                          # v6 에서 더한 것 — 두 창이 v5 에서 든 반례 · 이 판을 쓰는 동안 우리 검토자가 든 거짓 기록과 그 이웃 · 새로 더하거나 나눈 확인 · 실행기가 낼 수 있지만 무효라 거부로 두는 실행 하나
    ("invalid_run_whose_rule_broke_after_closing_a_unit", S(13, "loop_relation", "unit 이 닫힌 때"), None, broke_after_closing),
    ("late_end_moved_one_second_inside_900_s", H("900 s 바로 아래", IN_A_STOP), None, lambda: ended_sooner(1.0)),
    ("late_end_moved_half_a_second_inside_900_s", H("900 s 바로 아래", IN_A_STOP), None, lambda: ended_sooner(0.5)),
    ("value_a_little_off_the_one_of_the_neighbouring_point", H("끝자리 좌표의 두 수"), None,
     at_task(384, lambda r: (at_point(r, [0.6000000000000001, *r["x"][1:]]), r.update(value=r["value"] * (1 + 5e-10))))),
    ("finders_erased_from_the_probe", S(14, "file_copy", "찾은 도구"), "complete", put("PRECHECK", "probe", "meta_path", value=[])),
    ("deadline_seen_after_the_worker_ended", S(13, "loop_relation", "마감을 본 작업자"), "workers_saw_the_deadline_too", seen_by(lambda ln, w: ln["worker_end"][w]["t"] + 1e-6)),
    ("deadline_seen_after_the_wave_returned", S(13, "loop_relation", "마감을 본 작업자"), "workers_saw_the_deadline_too", seen_by(lambda ln, w: ln["t_return"] + 100.0)),
    ("called_partial_told_as_not_called_with_a_system_error", S(7, "partial_no_call_error", ""), None, made(lambda: halt(partials={PT: 1}, error=dict(STOP_ERROR, type="OSError")), hidden_call)),
    ("memory_of_the_child_is_a_text", S(12, "launcher_copy", "메모리의 형"), "complete", put("META", "child_maxrss_kib", value="합성")),
    ("returned_value_in_a_stop_short_of_memory", H("메모리 오류로 끊긴 칸"), "two_different_errors", lambda r: on_part(r, 1030, lambda q: q.__setitem__("fun", 1.5))),
    ("counts_missing_in_a_stop_short_of_memory", H("메모리 오류로 끊긴 칸"), "two_different_errors", lambda r: on_part(r, 1030, lambda q: [q.pop(k) for k in WARN][0:0])),
    # 커밋 앞의 검토자가 받아들여지는 것을 보인 거짓 기록과 그 이웃 — 규칙이 세지 않은 완료 · 정리 마감 · 같은 점의 다른 글 · 오류의 이름 · 값이 없는 표본 · 하나씩 어긋난 칸
    ("tasks_told_as_finished_after_the_stop", H(IN_A_STOP, "멈출 일이 난 뒤"), "memory_stop", rebooked(made_to_fail(went_on))),
    ("tasks_told_as_finished_after_the_deadline", S(13, "loop_relation", "한 번에 한 작업"), "measurement_deadline", rebooked(made_to_fail(went_on))),
    ("tasks_told_as_finished_just_before_the_stop", H(IN_A_STOP), "memory_stop", rebooked(made_to_fail(lambda r: squeezed(r, 0.5, 0.012)))),
    ("late_return_told_as_time_spent_on_the_records", H("정리 마감"), None, lambda: in_its_own_words(3.7204, 0.1)),
    ("very_late_return_told_as_time_spent_on_the_records", H("정리 마감"), None, lambda: in_its_own_words(55.0, 2.0)),
    ("slow_unit_told_as_ended_ten_seconds_sooner", H(IN_A_STOP), None, lambda: ended_one_by_one_sooner(10.1)),
    ("one_point_written_with_a_negative_zero", S(6, "row_type", "수와 점"), None, at_task(392, lambda r: at_point(r, [SHAPE["one"]["x"][0] + 1e-6 * 7, *(-0.0 if v == 0 else v for v in r["x"][1:])]))),
    ("memory_error_kept_as_the_failure_of_a_row", H("row_type 오류의 이름"), None, at_task(391, lambda r: (solver_error(r, 12), r["error"].update(type="MemoryError")))),
    ("array_memory_error_kept_as_the_failure_of_a_row", H("row_type 오류의 이름"), None, at_task(391, lambda r: (solver_error(r, 12), r["error"].update(type="_ArrayMemoryError")))),
    ("system_error_kept_as_the_failure_of_a_label", H("row_type 오류의 이름"), None, lambda: folder(tweak=one_row(lambda r: (label_failed(r), r["label_error"].update(type="PermissionError")), "rho|A0|0", 3))),
    ("ordinary_error_in_util_told_as_a_stop", H("entry_form 오류의 이름"), None, lambda: halt(partials={PT: 3}, error=dict(IN_UTIL, type="ValueError"))),
    ("memory_never_sampled_in_a_wave", S(9, "stop_text", "감시"), "complete", rebooked(without_values)),
    ("unit_dropped_from_the_handoff_behind_a_held_row", S(8, "handoff_list", "인계"), "reevaluation_of_a_ratio_failed_on_an_edge", left_out),
    ("deadline_seen_before_the_last_task_ended", S(13, "loop_relation", "마감을 본 작업자"), "workers_saw_the_deadline_too", seen_by(lambda ln, w: ln["t0"] + ln["limits"]["measure"])),
    ("old_check_of_the_seal_told_as_credited", O(4, "identity", "전체 대조"), "complete", put("HEADER", "identity", "full_c6_check", value="CREDITED — 합성")),
    # 뒤쪽 wave 에서만 빼먹은 판정기를 드러내는 것 — 같은 어긋남이 둘째 wave 뒤에 있다 (이은 표에서는 5 째 wave 뒤)
    ("stop_entry_moved_to_the_line_before", S(4, "missing_stop", "구조 사건"), "stopped", lambda r: r["SUPERVISOR_A"][-2]["structural"].append(r["SUPERVISOR_A"][-1]["structural"].pop())),
    ("undetermined_only_in_the_rule_record_of_a_later_wave", S(9, "rule_copy", "감시 줄의 P5 = 규칙 기록의 P5"), None, made(lambda: folder(AFTER1, happens={2: seen_too_late}), p5_split)),
    ("sample_of_a_later_wave_written_as_a_float", S(9, "resources_copy", "표본의 형"), "complete", lambda r: LINE(r, 1)["samples"]["rss"][0].update(value=float(LINE(r, 1)["samples"]["rss"][0]["value"]))),
    ("later_wave_returned_before_the_watch_stopped", S(9, "stop_text", "멈춘 뒤에 돌아옴"), "complete", returned_at(1.5, 1)),
    ("strange_cell_in_the_operation_record_of_a_later_wave", S(9, "operation_copy", "waves 의 칸"), "complete", put("OPERATION", "waves", 1, "합성", value=0)),
    ("exclusion_reason_of_a_first_wave_unit_reworded", S(12, "handoff_reason"), None, made(lambda: folder(ALL_RHO, 0), left_out_because("J_V|A1|0"))),
    ("exclusion_reason_of_a_ratio_unit_reworded", S(12, "handoff_reason"), "stopped", left_out_because("rho|A0|1")),
    ("gate_reason_of_one_unit_reworded", S(10, "not_run_text", "J_Vs"), "complete", gate_reason_of_one),
    ("another_reason_for_a_unit_behind_the_gate", S(2, "not_run_reason", "J_Vs"), None, lambda: folder({"J_Vs|A0|0": PRE})),
    ("request_path_written_with_two_dots", S(14, "argv_copy", "승인한 요청서의 자리"), "complete", dotted),
    # 멈춘 wave 에서만 (앞의 일곱), 또는 중지 없이 끝난 wave 에서만 (뒤의 열) 빼먹은 판정기를 드러내는 것 — 같은 확인의 경우가 다른 쪽에만 있었다
    ("stopped_wave_called_with_59_s_left", S(4, "line_time", "부르는 조건"), None, lambda: halt(memory, rest=59.0, wall=quick)),
    ("bad_wall_time_in_a_stopped_wave_without_its_post_check", S(4, "post_checks", "P4"), None, made(lambda: halt(memory, tweak=flawed_first), lambda r: r["SUPERVISOR_A"][-1]["post_checks"].pop(0) and None)),
    ("sample_of_a_stopped_wave_written_as_a_float", S(9, "resources_copy", "표본의 형"), "memory_stop", lambda r: LINE(r, -1)["samples"]["rss"][0].update(value=float(LINE(r, -1)["samples"]["rss"][0]["value"]))),
    ("stopped_wave_returned_before_the_watch_stopped", S(9, "stop_text", "멈춘 뒤에 돌아옴"), "memory_stop", returned_at(0.5, -1)),
    ("memory_sample_of_a_stopped_wave_began_too_early", S(13, "loop_relation", "표본의 차례"), "memory_stop", lambda r: sample_begins_too_early(r, -1)),
    ("tick_with_fewer_finished_tasks_in_a_stopped_wave", S(13, "loop_relation", "tick 은 줄지 않음"), "memory_stop", lambda r: shrinking_tick(r, -1, 1)),
    ("tick_ahead_of_the_rows_in_a_stopped_wave", S(13, "loop_relation", "tick 과 행"), "memory_stop", lambda r: tick_ahead_of_the_rows(r, -1)),
    ("post_checks_written_as_a_table", S(4, "post_checks", "목록"), "invalid_bad_wall_time", lambda r: LINE(r, -1).update(post_checks={str(i): f for i, f in enumerate(LINE(r, -1)["post_checks"])})),
    ("undetermined_in_a_wave_that_ended_without_its_post_check", S(4, "post_checks", "P5"), "complete", put("SUPERVISOR_A", 1, "units", "rho|A0|0", "p5", value="UNDETERMINED")),
    ("undetermined_only_in_the_rule_record_of_a_wave_that_ended", S(9, "rule_copy", "감시 줄의 P5 = 규칙 기록의 P5"), "complete", reason_in_a_quiet_wave),
    ("time_spent_in_a_lost_task_changed", S(9, "stop_text", "중단 행의 지난 시간"), "invalid_finished_notice_lost_in_the_queue", lambda r: on_row(r, 1192, lambda q: later(q, "elapsed_s", 1.0))),
    ("last_tick_of_a_wave_that_ended_lost", S(13, "loop_relation", "규칙을 부른 수"), "complete", on_wave(last_tick_gone, 1)),
    ("sample_after_the_deadline_in_a_wave_that_ended", S(13, "loop_relation", "마감과 표본"), None,
     made(lambda: folder(rest=101.0, wall=quick, happens={3: lambda s: last_task_ends(s, -800.0)}), started_later(past_the_deadline))),
    ("projection_over_the_deadline_in_a_wave_that_ended", S(13, "loop_relation", "멈춘 종류의 차례"), None, made(lambda: folder(rest=400.0), started_later(over_the_deadline))),
    ("worker_event_beside_four_ends", H(ONE_MORE), "invalid_bad_wall_time", on_wave(fifth_word)),
    # 메모리 부족 예외를 삼킨 실행의 꼴에서 하나씩 벗어난 것
    ("row_misjudged_by_another_error", S(9, "rule_record", "까닭의 글"), "row_misjudged_for_lack_of_memory", reword("판정 함수 예외 MemoryError: ", "판정 함수 예외 KeyError: ")),
    ("misjudged_row_that_had_not_ended", S(9, "rule_record", "까닭의 글"), "row_misjudged_for_lack_of_memory", lambda r: reword(f"task {ID(1028)}: ", f"task {ID(1029)}: ")(r)),
    ("two_misjudged_rows_told_of_one", S(9, "rule_record", "까닭의 글"), "row_misjudged_for_lack_of_memory", reword("형식 오류 1 행", "형식 오류 2 행")),
    ("misjudged_row_counted_as_sound_too", S(13, "loop_relation", "tick 과 행"), "row_misjudged_for_lack_of_memory", tick_at(-1, -1, lambda t, one: t.__setitem__(slice(1, 7), [t[1] + 1, t[2] + 1, *t[3:6], t[6] - 1]))),
    ("two_rows_counted_as_misjudged", S(9, "rule_record", "까닭의 글"), "row_misjudged_for_lack_of_memory", tick_at(-1, -1, lambda t, one: t.__setitem__(slice(2, 5), [t[2] - 1, t[3], t[4] + 1]))),
    ("eligible_row_counted_back_beside_a_misjudged_row", S(13, "loop_relation", "tick 은 줄지 않음"), "row_judged_again_for_lack_of_memory", tick_at(-1, -1, lambda t, one: t.__setitem__(slice(2, 4), [t[2] - 1, t[3] + 1]))),
    ("failed_row_counted_back_beside_a_misjudged_row", S(13, "loop_relation", "tick 은 줄지 않음"), None,
     made(lambda: halt(judged_again(1026), tweak=lambda r: solver_error(r, 12) if (r["unit"], r["run_id"]) in ((AT("rho|A0|1"), 1), (AT("rho|A0|1"), 2)) else None),
          tick_at(-1, -1, lambda t, one: t.__setitem__(slice(2, 4), [t[2] + 1, t[3] - 1])))),
    ("finished_row_counted_back_beside_a_misjudged_row", S(13, "loop_relation", "tick 은 줄지 않음"), "row_judged_again_for_lack_of_memory",
     tick_at(-1, -1, lambda t, one: t.__setitem__(slice(1, 7), [t[1] - 1, t[2] - 1, *t[3:6], t[6] + 1]))),
    ("unread_last_word_of_a_worker_with_another_code", S(9, "stop_text", "감시"), "last_word_left_unread", reword("(exitcode 0)", "(exitcode 1)")),
    ("completion_not_compared_for_another_error", S(8, "handoff_list", "인계"), "completion_not_compared_before_the_end_record", reword("완료 대조 예외 MemoryError: ", "완료 대조 예외 KeyError: ")),
    ("unit_handed_over_beside_its_failed_comparison", S(8, "handoff_list", "인계"), "completion_not_compared_before_the_end_record", lambda r: r["END_RECORD"]["handoff"]["units"].insert(0, AT("J_V|A1|0"))),
    ("failed_comparison_beside_another_reason", S(8, "handoff_list", "인계"), "completion_not_compared_before_the_end_record", lambda r: r["END_RECORD"]["handoff"]["excluded"][AT("J_V|A1|0")].append("P5 UNDETERMINED")),
    ("failed_comparison_only_after_the_end_record_reworded", S(12, "run_a_copy", "handoff"), "completion_not_compared_after_the_end_record", reword("완료 대조 예외 MemoryError: ", "완료 대조 예외 KeyError: ")),
    ("number_told_by_another_type", S(9, "rule_record", "까닭의 글"), "number_told_by_its_type_in_a_slow_unit", reword(LOOP.TYPED, "<int>")),
    ("another_number_beside_the_type", S(9, "rule_record", "까닭의 글"), "number_told_by_its_type_in_a_cost_stop", reword("작업자 4 = ", "작업자 4 = 1")),
    ("evaluation_time_told_by_its_type", S(9, "rule_record", "까닭의 글"), "cost_stop", lambda r: reword(re.search(r"× c [0-9.]+ s/평가", LINE(r, -1)["global_stop"])[0], f"× c {LOOP.TYPED} s/평가")(r)),
    ("time_for_measuring_reworded_beside_the_type", S(9, "stop_text", "남은 시간"), "number_told_by_its_type_in_a_wave_not_started", reword("s ≤ 60 s — wave ", "s ≤ 61 s — wave ")),
    # 드문 실행의 꼴 (메모리가 두 번 모자람) 에서 하나씩 벗어난 것 — 그 꼴이 아니면 그대로 거부다
    ("worker_event_of_another_kind_beside_four_ends", S(13, "loop_relation", "마지막 말은 하나"), "invalid_bad_wall_time", on_wave(functools.partial(fifth_word, kind="RuntimeError"))),
    ("worker_event_of_another_kind_in_a_wave_that_ended", S(4, "missing_stop", "구조 사건"), "complete", on_wave(functools.partial(fifth_word, kind="RuntimeError"), 0)),
    ("one_more_word_before_the_wave", S(13, "loop_relation", "마지막 말은 하나"), "one_more_word_after_the_last_end", on_wave(event_before_the_wave, 0)),
    ("fifth_worker_event_beside_four_errors", S(13, "loop_relation", "마지막 말은 하나"), "four_errors_and_four_more_words", lambda r: LINE(r, -1)["structural"].append(clone(next(e for e in LINE(r, -1)["structural"] if e["task_id"] is None)))),
    ("one_call_more_than_the_ticks", S(9, "rule_record", "ticks"), "stopped", lambda r: one_call_more(r)),
    ("two_calls_without_a_tick", S(9, "rule_record", "ticks"), "rule_failed_twice", lambda r: one_call_more(r)),
    ("reason_told_beside_a_call_without_a_tick", S(9, "rule_record", "ticks"), "rule_failed_twice", lambda r: [one["errors"].append("StopRule_A 내부 예외 — MemoryError: ") for one in rules_of(r, -1)][0:0]),
    ("unit_closed_before_the_last_sample_of_a_call_without_a_tick", S(13, "loop_relation", "unit 이 닫힌 때"), "rule_failed_twice_after_closing_a_unit", closed_at_the_time(lambda ln: ln["samples"]["rss"][-1]["t_before"])),
    ("unit_closed_after_the_event_of_the_rule", S(13, "loop_relation", "unit 이 닫힌 때"), "rule_failed_twice_after_closing_a_unit", closed_at_the_time(lambda ln: ln["structural"][0]["t"] - ln["t0"] + 0.0001)),
    ("reason_of_a_slow_unit_beside_an_event_of_the_rule", S(9, "rule_record", "unit_reasons"), "rule_failed_twice_after_telling_a_slow_unit", lambda r: one_call_more(r, -1)),
    ("more_evaluations_than_maxfev_in_a_lost_task", S(13, "loop_relation", "하던 작업의 평가 수"), "invalid_finished_notice_lost_in_the_queue", lambda r: on_row(r, 1192, lambda q: q.__setitem__("n_eval_observed", "≥ 2001 · 미확인"))),
    ("watch_idle_for_eight_seconds_in_a_wave_that_ended", H("마지막 표본 뒤"), None, made(lambda: folder(happens={3: lambda s: {"leaving": 9.0}}), lambda r: later(r["SUPERVISOR_A"][-1], "t_stop", 8.0))),
    # 같은 까닭의 열여덟 — 멈춘 wave 의 것 열하나, 중지 없이 끝난 wave 의 것 일곱
    ("unknown_option_in_a_stopped_wave", {**S(11, "warnings_copy", ""), **O(6, "unknown_option", "완료 행")}, "memory_stop", lambda r: on_row(r, 1024, warned_once_more)),
    ("rho_run_on_a_zero_denominator_before_a_stop", S(2, "rho_run_without_precondition"), "memory_stop", lambda r: ran_on_zero(r, 512, "rho|A0|1")),
    ("data_unit_hidden_before_a_first_wave_stop", S(2, "not_run_reason", "J_V · J_D"), None, lambda: folder({**ALL_RHO, "J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK"}, 0, memory)),
    ("wave_number_of_a_stopped_wave_changed", S(4, "line_plan", "wave"), "memory_stop", put("SUPERVISOR_A", -1, "wave", value=9)),
    ("first_point_missing_in_a_stopped_wave", S(6, "first_call", "형"), "memory_stop", lambda r: on_row(r, 1024, set_to(x_first=None))),
    ("two_values_on_an_edge_in_a_stopped_wave", H("끝자리 좌표의 두 수"), "memory_stop", lambda r: on_row(r, 1024, on_an_edge(lambda q: q.update(fun=q["fun"] * (1 + 1e-9))))),
    ("reevaluation_error_on_an_edge_in_a_stopped_wave", H("끝자리 좌표의 재평가 오류"), "memory_stop", rebooked(lambda r: on_row(r, 1024, on_an_edge(not_reevaluated)))),
    ("pieces_in_a_stopped_wave", S(6, "row_result", "목적함수의 조각"), "first_wave_stop_midway", lambda r: on_row(r, 140, two_pieces)),
    ("reevaluation_error_in_a_stopped_wave", S(6, "row_result", "재평가의 오류"), "memory_stop", lambda r: on_row(r, 1024, failed_again)),
    ("shape_of_an_error_in_a_stopped_wave", S(6, "row_type", "오류의 꼴"), "memory_stop", lambda r: on_row(r, 1024, without_a_trace)),
    ("unknown_row_state_in_a_wave_that_ended", S(5, "row_state"), "invalid_finished_notice_lost_in_the_queue", lambda r: on_row(r, 1192, set_to(state="INTERRUPTED"))),
    ("lost_row_without_a_start_time", S(5, "row_form"), "invalid_finished_notice_lost_in_the_queue", lambda r: on_row(r, 1192, set_to(t_start_rel=None))),
    ("no_call_but_converged_in_a_wave_that_ended", S(6, "no_call_termination"), None,
     unnoticed(lambda: folder(AFTER1, tweak=lambda q: q.update(n_eval=0, x_first=None, x_first_note=NO_CALL) if q["task_id"] == ID(1040) else None))),
    ("exclusion_reason_in_a_wave_that_ended_reworded", S(12, "handoff_reason"), "invalid_finished_notice_lost_in_the_queue", left_out_because("rho|A0|2")),
    ("failure_named_like_a_stop_in_a_stopped_wave", H("row_type 오류의 이름"), None, made(lambda: halt(partials={PT: 12}, tweak=one_row(named_like("MemoryError"), "rho|A0|1", 1)))),
    ("reason_of_a_unit_in_a_wave_that_ended", S(9, "rule_record", "unit_reasons"), "complete", rules_at(0, lambda d: d["unit_reasons"].__setitem__(AT("J_V|A1|0"), f"unit 한도 — {AT('J_V|A1|0')} 미확인 (완료 관측 지연)"))),
    ("worker_event_with_a_stage_beside_four_ends", S(7, "entry_task", "번호 없는 항목의 꼴"), "invalid_bad_wall_time", on_wave(lambda ln, one, rows: (fifth_word(ln, one, rows), ln["structural"][0].update(stage="optimize"))[0])),
    ("worker_event_with_a_trace_beside_four_ends", S(7, "entry_form", "번호 없는 사건"), "invalid_bad_wall_time", on_wave(lambda ln, one, rows: (fifth_word(ln, one, rows), ln["structural"][0].update(traceback=[]))[0])),
    # 확인 하나의 반쪽만 어긋난 것 — 그 반쪽을 뺀 판정기를 드러낸다
    ("ratio_piece_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), "complete", told_otherwise_at_the_same_point),
    ("worker_rested_while_the_watch_was_awake", H(REST), None, lambda: in_the_first(rested_elsewhere)),
    ("worker_silent_long_before_the_stop", H(REST), None, lambda: halt(silent_until(12.0), done_first=(9, 9, 0, 9))),
    ("watch_went_on_after_the_last_words", H("멈출 일이 난 뒤"), None, lambda: in_the_first(stayed_on)),
    ("rule_error_beside_a_memory_stop", S(9, "stop_text", "감시"), "memory_stop", rebooked(rule_broke_too)),
    ("zero_waves_with_a_plan", S(2, "waves_zero", "모두 비었음"), "waves_zero", put("STORE_A", "planned_units", value=["J_V|A0|0"])),
    ("zero_waves_with_an_empty_unit", S(2, "waves_zero", "모두 비었음"), "waves_zero", put("STORE_A", "phase_a", value={"J_V|A0|0": []})),
    ("zero_waves_with_a_denominator", S(2, "waves_zero", "모두 비었음"), "waves_zero", put("STORE_A", "rho_denominators", value={"rho|A0|0": [1.0, 2.0]})),
    ("zero_waves_with_a_task_number_used", S(2, "waves_zero", "모두 비었음"), "waves_zero", put("STORE_A", "next_task_id", value=1)),
    ("zero_waves_written_as_a_float", S(2, "waves_zero", "wave 가 있으면 준비가 마감 안"), "waves_zero", put("END_RECORD", "waves", value=0.0)),
    ("best_row_told_as_infeasible_with_its_witness", S(6, "row_witness", "잔차 · 등급 · 활성 경계"), None, at_task(0, told_as_infeasible)),
    ("label_error_beside_the_counted_labels", S(6, "row_result", "칸의 이름"), None, at_task(640, error_beside_the_counts)),
    ("label_error_on_a_row_that_failed", S(6, "row_result", "칸의 이름"), None, at_task(391, error_of_a_label_never_counted)),
    ("more_evaluations_than_allowed", S(6, "eval_count"), None, at_task(391, lambda r: solver_error(r, MAXFEV + 1))),
    ("more_iterations_than_allowed", S(6, "row_type", "수와 점"), None, at_task(640, lambda r: r.update(nit=MAXITER + 1))),
    ("budget_told_as_spent_too_early", S(6, "row_result", "끝난 까닭"), None, at_task(640, lambda r: (out_of_budget(r), r.update(heard(100), n_eval=100, nfev=100)))),
    ("iterations_told_as_spent_too_early", S(6, "row_result", "끝난 까닭"), None, at_task(640, lambda r: r.update(status=6, message=ENDED[6][1], termination="budget"))),
    ("negative_piece_of_a_ratio", S(6, "row_type", "수와 점"), None, in_a_ratio(J_V=-0.001)),
    ("third_piece_of_a_ratio", S(6, "row_type", "수와 점"), None, in_a_ratio(J_Vs=0.001)),
    ("trace_with_seven_places", S(6, "row_type", "오류의 꼴"), None, at_task(391, lambda r: (solver_error(r, 12), r["error"].update(traceback=[r["error"]["traceback"][0]] * (7 - len(r["error"]["traceback"])) + r["error"]["traceback"])))),
    ("linear_algebra_failure_after_three_iterations", S(7, "partial_type", "돌려받은 칸"), "linear_algebra_failed_in_an_early_evaluation", lambda rec: on_part(rec, EARLY, lambda q: q.update(nit=3))),
    ("linear_algebra_failure_in_the_tenth_evaluation", S(7, "partial_type", "돌려받은 칸"), "linear_algebra_failed_in_an_early_evaluation", lambda rec: failed_in_linear_algebra_again(rec, 10)),
    ("unclassified_end_before_the_radius_could_shrink", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", lambda rec: counted_again(rec, 12, nfev=12, nit=3)),
    # 확인 안의 조건 하나하나 — 그것이 빠진 판정기라면 받거나 다르게 답할 기록
    ("input_changed_at_the_end_told_as_passed", S(12, "valid_pieces", "사전 대조"), "invalid_input_changed_at_the_end", pre_ok),
    ("failed_post_check_told_as_passed", S(12, "valid_pieces", "runner_a"), "invalid_process_left_behind", runner_ok),
    ("valid_beside_its_own_reasons", S(12, "valid_pieces", "유효성"), "invalid_returned_too_late", valid_beside_its_reasons),
    ("allowed_after_a_failed_postcheck", S(12, "launcher_copy", "인계 허용"), "launcher_postcheck_failed", allowed_anyway),
    ("module_changed_after_the_run_told_as_passed", S(14, "file_copy", "두 대조의 판정"), "complete", module_changed),
    ("launched_after_a_failed_precheck", S(12, "launcher_copy", "사전 대조"), "complete", never_checked),
    ("preparing_deadline_moved_in_all_three", S(12, "deadline_copy", "식"), "complete", deadlines_moved(D_prep=1.0)),
    ("recording_deadline_moved_in_all_three", S(12, "deadline_copy", "식"), "complete", deadlines_moved(D_rec=1.0)),
    ("measuring_deadline_moved_everywhere", S(12, "deadline_copy", "식"), "complete", rebooked(measured_longer)),
    ("approval_of_other_limits", S(12, "approval_copy", "한도"), "complete", in_the_binding("limits_a", dict(LIMITS, rss=2 * LIMITS["rss"]))),
    ("approval_of_other_times", S(12, "approval_copy", "한도"), "complete", in_the_binding("times_s", dict(TIMES, measure=99999.0))),
    ("approval_of_five_workers", S(12, "approval_copy", "한도"), "complete", in_the_binding("n_workers", 5)),
    ("approval_of_another_tick", S(12, "approval_copy", "한도"), "complete", in_the_binding("tick_s", 2.0)),
    ("approval_of_another_interval_of_the_disk", S(12, "approval_copy", "한도"), "complete", in_the_binding("disk_every_s", 10.0)),
    ("approval_of_another_run", S(12, "approval_copy", "승인의 뜻"), "complete", in_the_binding("approval_scope", "다른 실행 1 회")),
    ("approval_without_words", S(12, "approval_copy", "승인의 뜻"), "complete", in_both(*NESTED, "user_text", value=" ")),
    ("event_of_an_option_warning", O(6, "unknown_option", "멈춘 까닭과 사건"), "worker_event", event_told_as("OptimizeWarning", "합성")),
    ("event_that_tells_of_unknown_options", O(6, "unknown_option", "멈춘 까닭과 사건"), "worker_event", event_told_as("MemoryError", "Unknown solver options: initial_tr_radius")),
    ("another_command_in_both", O(4, "argv_form", "인자 열넷이 정해진 차례대로 한 번씩"), "complete", commands(lambda a: [a[0], "run-b", *a[2:]])),
    ("two_arguments_swapped_in_both", O(4, "argv_form", "인자 열넷이 정해진 차례대로 한 번씩"), "complete", commands(lambda a: [*a[:2], *a[4:6], *a[2:4], *a[6:]])),
    ("zero_waves_with_a_call", S(2, "waves_zero", "부른 수 0"), "waves_zero", in_the_runner("calls", 1)),
    ("zero_waves_with_a_watched_call", {**S(2, "waves_zero", "부른 수 0"), **O(3, "maxfev", "규칙 기록의 수")}, "waves_zero", in_the_runner("supervise_calls", 1)),
    ("zero_waves_with_a_line", S(2, "waves_zero", "부른 수 0"), "waves_zero", in_the_runner("supervisor_lines", 1)),
    ("zero_waves_with_a_stop", S(2, "waves_zero", "부른 수 0"), "waves_zero", in_the_runner("persistent_stop", "합성")),
    ("warning_texts_in_another_order", S(6, "row_type", "경고의 수"), None, at_task(640, texts_told(warnings=lambda r: r["warnings"][::-1]))),
    ("twenty_one_warning_texts", S(6, "row_type", "경고의 수"), None, at_task(640, texts_told(warnings=lambda r: sorted([*r["warnings"], *(f"RuntimeWarning: {i}" for i in range(18))]), warnings_n_distinct=21, warnings_n_total=lambda r: r["warnings_n_total"] + 18))),
    ("warnings_left_out_beside_three_texts", S(6, "row_type", "경고의 수"), None, at_task(640, texts_told(warnings_n_overflow=1, warnings_n_distinct=4, warnings_distinct_exact=False))),
    ("fewer_warnings_than_texts", S(6, "row_type", "경고의 수"), None, lambda: folder(tweak=three_with_two_warnings)),
    ("row_that_ended_before_it_began", S(4, "unit_verdict", "행의 시각"), None, made(one_error, ended_before_it_began)),
    ("first_gap_shorter_than_its_sample", S(9, "stop_text", "감시"), "complete", put("SUPERVISOR_A", 3, "samples", "disk", 0, "gap_since_valid", value=0.0)),
    ("first_gap_longer_than_the_wave", S(9, "stop_text", "감시"), "complete", lambda rec: LINE(rec, 3)["samples"]["disk"][0].update(gap_since_valid=LINE(rec, 3)["samples"]["disk"][0]["t_after"] + 0.5)),
    ("gap_told_with_another_limit", S(9, "stop_text", "감시"), "memory_gap_during_a_disk_sample", retold("> 5.0 s$", "> 4.0 s")),
    ("deadline_told_as_seen_by_workers_who_did_not", S(9, "stop_text", "감시"), "slow_unit_in_a_stopped_wave", rebooked(told_as_seen)),
    ("death_of_a_worker_who_had_said_its_last_word", H("다 읽지 못한 큐"), "slow_unit_in_a_stopped_wave", told_as_dead("2")),
    ("slow_unit_told_too_early", S(9, "rule_record", "까닭의 글"), "cost_stop", rebooked(told_as_a_slow_unit)),
    ("one_input_more_than_the_runner_reads", S(12, "identity_copy", "입력의 기대값"), "complete", one_more_input),
    ("data_file_the_launcher_never_read", S(12, "identity_copy", "launcher 가 읽은 자료 파일"), "complete", one_data_file_unread),
    ("options_read_again_beside_the_failure", S(12, "valid_pieces", "사전 대조"), None, made(lambda: folder(odd={"options": "ValueError: 합성"}), options_read_after_all)),
    ("size_before_the_end_record_told_below_the_limit", S(12, "run_a_copy", "record 의 상태"), None, made(lambda: filled("before", 4500), smaller_before_the_end_record)),
    ("unknown_state_before_the_end_record", S(12, "run_a_copy", "record 의 상태"), "complete", unknown_state_before_the_end_record),
    ("exit_code_of_a_child_that_never_ended", S(12, "launcher_copy", "rc"), None, made(lambda: folder(AFTER1, happens={2: leftover_process}), lambda rec: killed_at_the_limit(rec, gone=False), code_of_a_child_that_never_ended)),
    ("longer_limit_of_waiting", S(12, "launcher_copy", "기다린 시간"), "complete", put("META", "child", "timeout_s", value=TIMES["child_wait"] + 0.5)),
    ("another_lock_in_all_three", S(14, "file_copy", "봉인의 환경 표"), "complete", another_lock),
    ("package_found_by_another_finder", S(14, "file_copy", "모듈을 찾은 자리"), "complete", another_finder),
    *[(f"interpreter_argument_{i}_changed", S(14, "argv_copy", "해석기"), "complete", interpreter(i, v)) for i, v in enumerate(("/tmp/other/bin/python", "-E", "-b", "-W", "pycache_prefix=/tmp/other"))],
    ("another_cache_in_both", S(14, "argv_copy", "해석기"), "complete", another_cache),
    ("another_name_of_the_step", S(14, "argv_copy", "단계의 이름"), "complete", another_name),
    ("head_of_39_letters", S(14, "argv_copy", "저장소의 기록"), "complete", short_head),
    ("one_module_more", S(14, "file_copy", "이름"), "complete", one_more_module),
    ("changed_input_read_elsewhere", S(12, "identity_copy", "끝의 이름과 기대값"), "invalid_input_changed_at_the_end", changed_input_elsewhere),
    ("partial_with_a_negative_value", S(7, "partial_type", "돌려받은 칸"), "stopped_in_reevaluation", in_the_partial(fun=lambda q: -q["fun"])),
    ("task_event_from_an_unknown_place", S(7, "entry_form", "작업의 사건"), "stopped_in_the_optimizer", error_told_as(origin="other")),
    ("task_event_whose_message_is_a_number", S(7, "entry_form", "작업의 사건"), "stopped", error_told_as(message=12)),
    ("partial_in_reevaluation_with_a_warning_less", H("partial_type 경고와 평가 수"), "stopped_in_reevaluation", in_the_partial(warnings_n_total=lambda q: q["warnings_n_total"] - 1)),
    ("own_stop_in_other_words", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", error_told_as(message="미분류 termination")),
    ("own_stop_with_a_trace", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", error_told_as(traceback=["reil_c4_h.py:871:_run_local"])),
    ("unclassified_stop_beside_a_converged_end", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", ended_otherwise(termination="converged", x=within_the_gap)),
    ("unclassified_end_with_the_status_of_a_budget", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", ended_otherwise(status=5)),
    ("unclassified_end_with_the_message_of_a_budget", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", ended_otherwise(message=ENDED[5][1])),
    ("rule_event_from_another_place", S(7, "entry_task", "번호 없는 항목의 꼴"), "stop_rule_event", rule_event_told_as(origin="util")),
    ("result_not_published_without_an_error", S(12, "valid_pieces", "STORE_A 게시"), "complete", result_not_published),
    ("another_lock_before_the_run", S(14, "file_copy", "봉인의 lock"), "complete", another_lock_before),
    ("request_approved_from_the_root", S(14, "argv_copy", "승인한 요청서의 자리"), "complete", approved_from_the_root),
    ("death_of_a_worker_without_a_code", S(9, "stop_text", "감시"), None, made(lambda: halt(lambda s: dict(worker_died(s), lingers=(2,))), told_as_dead("2"))),
    ("timed_out_child_without_a_word_about_its_end", S(12, "launcher_copy", "자식의 정리"), "complete", timed_out_without_a_word),
    ("no_frame_beside_a_passed_postcheck", S(14, "file_copy", "이름"), "complete", no_frame_after),
    ("frame_file_missing_after_the_run", S(14, "file_copy", "이름"), "complete", missing_after("frame")),
    ("slow_unit_told_as_a_lower_bound_it_did_not_reach", S(9, "rule_record", "까닭의 글"), "last_task_seen_too_late", slow_text("lower_bound")),
    ("launched_beside_a_problem_of_the_approval", S(12, "launcher_copy", "사전 대조"), "complete", problem_of_the_approval),
    ("gap_told_as_longer_than_the_wave", S(9, "stop_text", "감시"), "memory_gap_during_a_disk_sample", retold(r"뒤 [0-9.]+ s", "뒤 99.00 s")),
    ("cost_told_though_the_projection_fits", S(13, "loop_relation", "멈춘 종류의 차례"), None, made(lambda: halt(done_first=(9, 9, 9, 9)), rebooked(cost_told_instead))),
    ("error_of_the_rule_before_the_last_tick", S(13, "loop_relation", "멈춘 종류의 차례"), "invalid_rule_error", on_wave(error_before_the_last_tick)),
    ("closed_unit_told_as_slow_too", S(13, "loop_relation", "unit 이 닫힌 때"), None, made(lambda: folder(ALL_RHO, 0, done_first=(40, 40, 40, 40)), rebooked(closed_one_told_as_slow))),
    ("unit_closed_before_its_last_row_was_counted", S(13, "loop_relation", "unit 이 닫힌 때"), "notices_piled_up", on_wave(closed_a_tick_sooner, 0)),
    ("slow_unit_of_a_cost_stop_left_out", S(13, "loop_relation", "unit 이 닫힌 때"), "cost_stop_when_a_unit_was_slow_too", on_wave(lambda ln, one, rows: one.update(unit_reasons={}))),
    ("row_that_ended_after_the_return", S(13, "loop_relation", "한 번에 한 작업"), "task_finished_just_after_the_stop", on_wave(ended_after_the_return)),
    ("row_that_began_after_the_return", S(13, "loop_relation", "한 번에 한 작업"), "memory_stop", on_wave(began_after_the_return)),
    ("last_word_beside_an_event", S(13, "loop_relation", "마지막 말은 하나"), "stopped", on_wave(end_after_its_event)),
    ("second_event_after_the_return", S(13, "loop_relation", "마지막 말은 하나"), "two_partials", on_wave(event_after_the_return)),
    ("event_before_the_wave", S(13, "loop_relation", "마지막 말은 하나"), "worker_event", on_wave(event_before_the_wave)),
    ("worker_that_began_after_the_return", S(13, "loop_relation", "작업자의 시작"), None, made(lambda: halt(lambda s: dict(memory(s), born={2: 60.0}), done_first=(5, 5, 0, 5)), on_wave(worker_after_the_return))),
    ("last_word_after_the_return", S(13, "loop_relation", "끝을 알린 작업자"), "slow_unit_in_a_stopped_wave", on_wave(last_word_after_the_return)),
    ("deadline_seen_before_the_deadline", S(13, "loop_relation", "마감을 본 작업자"), "workers_saw_the_deadline_too", on_wave(deadline_seen_too_early)),
    ("next_task_of_the_deadline_already_finished", S(13, "loop_relation", "마감을 본 작업자"), "workers_saw_the_deadline_too", on_wave(deadline_before_a_finished_task)),
    ("rule_not_called_beside_an_event", S(13, "loop_relation", "규칙을 부른 수"), "stopped", on_wave(last_tick_gone)),
    ("gap_told_after_the_rule", S(13, "loop_relation", "규칙을 부른 수"), "late_memory_sample", rebooked(gap_told_after_the_rule)),
    ("disk_sample_twice_in_the_last_round", S(13, "loop_relation", "디스크 표본의 때"), "complete", on_wave(disk_twice_in_the_last_round)),
    ("disk_sample_too_early", S(13, "loop_relation", "디스크 표본의 때"), "unit_over_900_s", on_wave(disk_too_early)),
    ("disk_sample_left_out", S(13, "loop_relation", "디스크 표본의 때"), "unit_over_900_s", on_wave(disk_left_out)),
    ("last_disk_sample_left_out", S(13, "loop_relation", "디스크 표본의 때"), "dead_worker_with_a_long_text", on_wave(last_disk_gone)),
    ("disk_sample_twice_in_a_round", S(13, "loop_relation", "디스크 표본의 때"), "dead_worker_with_a_long_text", on_wave(disk_twice_in_a_round)),
    ("event_in_a_wave_that_never_began", S(13, "loop_relation", "시작하지 못한 wave"), "wave_that_never_began", on_wave(event_without_workers)),
    ("row_in_a_wave_that_never_began", S(13, "loop_relation", "시작하지 못한 wave"), "wave_that_never_began", on_wave(row_without_workers)),
    ("worker_left_in_a_wave_that_never_began", S(13, "loop_relation", "종료 코드"), "wave_that_never_began", on_wave(lambda ln, one, rows: ln.update(owned_alive_after=1))),
    ("five_workers_left", S(13, "loop_relation", "종료 코드"), "invalid_process_left_behind", on_wave(lambda ln, one, rows: ln.update(owned_alive_after=5))),
    ("stopped_wave_back_too_soon", S(13, "loop_relation", "돌아오기까지 걸린 시간"), None, made(lambda: halt(lambda s: dict(memory(s), lingers=(2,))), on_wave(back_too_soon))),
    ("eligible_rows_counted_back", S(13, "loop_relation", "tick 은 줄지 않음"), None, made(errors_in_a_pile, on_wave(counted_back(2), 0))),
    ("excluded_rows_counted_back", S(13, "loop_relation", "tick 은 줄지 않음"), None, made(errors_in_a_pile, on_wave(counted_back(3), 0))),
    ("rows_counted_before_their_notices", H(LOST), None, made(lambda: folder(happens={0: piled_up}, wall=hasty), rebooked(counted_sooner))),
    ("partial_that_began_long_after_its_notice", H(REST), None, made(lambda: halt(partials={PT: 3}, done_first=(9, 1, 9, 9)), lambda rec: on_part(rec, PT, lambda q: q.update(t_start=q["t_start"] + 2.5)))),
    ("growth_beside_a_wave_that_never_began", H(SPOKEN), None, lambda: folder(AFTER1, rest=61.0082, happens={2: never_ready}, words={3: (3 * LOOP.BLOCK, 0)})),
    ("late_linear_algebra_failure_with_another_status", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", ended_otherwise(status=-1, message=NO_SOLUTION[1])),
    ("late_linear_algebra_failure_with_another_message", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", ended_otherwise(status=NO_SOLUTION[0], message="The constraints are infeasible")),
    ("nan_value_in_another_region", S(2, "valid_value"), "complete", lambda r: on_row(r, 198, lambda q: q.__setitem__("value", float("nan")))),
    ("warnings_left_in_a_partial_never_called", S(7, "partial_no_call_warnings"), "stopped_no_call_partial", lambda r: on_part(r, PT, lambda q: q.update(heard(1)))),
    # 멈춘 wave 에서 끝나지 않은 작업을 끝났다고 — 하나만이든 남은 것 모두든, 감시 고리의 관계는 다 지나가게 적을 수 있다 (B 의 끝)
    ("held_task_told_as_ended_a_minute_sooner", H(IN_A_STOP), "worker_held_by_one_task_until_a_stop", rebooked(let_go(60.0))),
    ("tasks_left_told_as_ended_in_one_round", H(IN_A_STOP), "worker_held_by_one_task_until_a_stop", all_ended_in_one_round),
    ("tasks_of_eight_seconds_told_as_never_begun", H(REST, LOST), None, made(lambda: halt(lambda s: {"rss": after(s.at - s.t0 + 7.0, (LIMITS["rss"] + 4096, 0.00031, None))}), rebooked(never_began))),
    # 처음 아홉 점과 돌려준 결과 — 시작점 4 와 64 는 간격 제약을 지켰고, 0 · 2 · 5 는 아홉 점이 모두 어겼고, 24 는 시작점은 어겼지만 넷째와 아홉째 점이, 86 은 아홉째 점만 지켰다
    ("value_lost_away_from_the_start", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=lost_elsewhere)),
    ("gap_broken_from_a_start_that_kept_it", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=over_the_gap)),
    ("gap_broken_by_a_hair_from_a_start_that_kept_it", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=broken_by_a_hair)),
    ("value_lost_at_a_point_worse_than_the_start", S(6, "row_result", "돌려준 점"), None, told_of(2, J_V=lambda r: (no_value(r), at_point(r, worst_of(r))))),
    ("gap_broken_although_the_fourth_point_kept_it", S(6, "row_result", "돌려준 점"), None, told_of(24, J_V=over_the_gap)),
    ("partial_that_lost_its_value_at_a_point_worse_than_the_start", S(7, "partial_type", "돌려받은 칸"), "partial_with_nan", lambda r: on_part(r, PT, lambda q: q.update(x=worst_of(q)))),
    ("start_without_a_value_for_one_objective_only", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, J_V=no_value)),
    ("start_without_a_value_left_by_the_ratio", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, J_V=no_value, rho=lambda r: r.update(n_nonfinite=POINTS))),
    ("start_without_a_ratio_alone", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, rho=no_value)),
    ("ratio_never_finite_while_its_parts_were", S(7, "twin_rows", "처음 아홉 점"), None, told_of(2, rho=no_value)),
    ("parts_never_finite_while_the_ratio_was", S(7, "twin_rows", "처음 아홉 점"), None, told_of(2, J_V=no_value)),
    ("one_ratio_not_finite_among_nine_evaluations", H("넘친 비"), None, told_of(4, rho=lambda r: (
        found_better(r, 0, 1.5), r.update(n_eval=POINTS, nfev=POINTS, nit=ROUNDS, n_nonfinite=1, **heard(POINTS))))),
    ("gap_broken_in_the_second_objective", S(6, "row_result", "돌려준 점"), None, told_of(4, J_D=over_the_gap)),
    ("gap_broken_in_a_finished_ratio", S(6, "row_result", "돌려준 점"), None, told_of(4, rho=over_the_gap)),
    ("gap_broken_in_a_late_run", S(6, "row_result", "돌려준 점"), None, told_of(64, J_V=over_the_gap)),
    ("gap_broken_when_the_iterations_ran_out", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=lambda r: (over_the_gap(r), out_of_rounds(r)))),
    ("gap_broken_although_only_the_ninth_point_kept_it", S(6, "row_result", "돌려준 점"), None, told_of(86, J_V=over_the_gap)),
    ("gap_broken_beside_one_lost_value", S(6, "row_result", "돌려준 점"), None, told_of(24, J_V=lambda r: (over_the_gap(r), r.update(n_nonfinite=1)))),
    ("gap_broken_in_a_wave_that_stopped", {"start_match": (6, "row_result", "돌려준 점")}, None, lambda: folder(ALL_RHO, 0, partials={300: 2}, done_first=300, tweak=one_row(over_the_gap, run=4))),
    ("value_lost_elsewhere_in_another_region", S(6, "row_result", "돌려준 점"), None, lambda: folder(tweak=one_row(lost_elsewhere, "J_V|A1|0", 4))),
    ("infinite_value_away_from_the_start", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=lambda r: (lost_elsewhere(r), infinite(r)), rho=not_finite(1))),
    ("infinite_value_at_the_start_and_no_other", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=lambda r: (no_value(r), infinite(r)), rho=not_finite(1))),
    ("point_of_no_evaluation_after_nine", S(6, "row_result", "돌려준 점"), None, told_of(4, J_V=lambda r: r.update(n_eval=POINTS, nfev=POINTS, nit=ROUNDS, **heard(POINTS)))),
    ("gap_broken_beside_both_lost_values_of_one_objective", S(7, "twin_rows", "처음 아홉 점"), None, told_of(24, J_V=lambda r: (over_the_gap(r), r.update(n_nonfinite=2)))),
    ("better_value_at_its_seventh_point", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, rho=lambda r: found_better(r, 6))),
    ("better_value_of_the_second_objective", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, rho=lambda r: found_better(r, 5, 1.5, 1.5))),
    ("equal_value_at_an_earlier_point", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, rho=lambda r: found_better(r, 2, 1.004))),
    ("better_value_at_its_third_point_beside_a_lost_one", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, J_V=not_finite(1), rho=lambda r: found_better(r, 2))),
    ("better_value_at_its_fourth_point_beside_a_lost_one", S(7, "twin_rows", "처음 아홉 점"), None, told_of(24, J_V=not_finite(1), rho=lambda r: found_better(r, 3))),
    ("values_lost_among_the_nine_by_one_objective", S(7, "twin_rows", "처음 아홉 점"), None, told_of(2, J_V=lost_among_the_nine)),
    ("values_lost_by_a_row_that_failed_later", S(7, "twin_rows", "처음 아홉 점"), None, told_of(2, J_V=lambda r: (solver_error(r, 12), r.update(n_nonfinite=11)))),
    ("values_lost_in_a_partial_alone", H("넘친 비"), None, lambda: changed_after(halt(partials={PT: 12}), lambda rec: on_part(rec, PT, not_finite(11)))),
    ("values_lost_in_a_returned_partial", H("넘친 비"), None, lambda: changed_after(halt(partials={PT: 12}, error=dict(STOP_ERROR, stage="label")), lambda rec: on_part(rec, PT, not_finite(11)))),
    ("linear_algebra_failure_that_the_other_rows_passed", S(7, "twin_rows", "처음 아홉 평가"), None,
     lambda: changed_after(halt(partials={PT: 5}, error=UNCLASSIFIED), functools.partial(failed_in_linear_algebra, tid=PT))),
    ("linear_algebra_failure_with_another_point", S(7, "partial_type", "돌려받은 칸"), "linear_algebra_failed_in_the_first_evaluation", lambda rec: on_part(rec, FIRST, lambda q: q["x"].__setitem__(0, q["x"][0] + 1e-3))),
    ("linear_algebra_failure_counted_among_the_lost_values", S(7, "partial_type", "돌려받은 칸"), "linear_algebra_failed_in_the_first_evaluation", lambda rec: on_part(rec, FIRST, not_finite(2))),
    ("infinite_value_at_the_second_of_nine_evaluations", S(7, "partial_type", "돌려받은 칸"), None,
     lambda: changed_after(folder(ALL_RHO, 0, partials={130: POINTS}, done_first=130, error=UNCLASSIFIED), lambda rec: on_part(rec, 130, ended_at(1, math.inf, POINTS)))),
    ("ratio_left_at_a_point_worse_than_the_ninth", S(7, "twin_rows", "처음 아홉 점"), None,
     lambda: changed_after(halt(partials={PT: POINTS + 1}, error=UNCLASSIFIED, tweak=one_row(lambda r: no_value(r), "J_V|A0|1", PT % 128)), lambda rec: on_part(rec, PT, ended_at(0.44, 3.5, POINTS)))),
    ("ratio_that_never_overflowed", S(7, "twin_rows", "처음 아홉 점"), None, lambda: folder(tweak=never_overflowed)),
    ("values_lost_in_a_partial_before_its_fourth_point", H("넘친 비"), None,
     lambda: changed_after(halt(partials={FOURTH: 4}, done_first=FOURTH % 128, tweak=one_row(came_back(3, math.inf, 2), "J_V|A0|1", FOURTH % 128)), lambda rec: on_part(rec, FOURTH, not_finite(2)))),
    ("rows_never_called_for_two_reasons", H("불리지 않음"), None, lambda: folder(tweak=lambda r: (never_called("A0", {7})(r), bounds_refused(r) if r["unit"] == AT("J_D|A0|1") and r["run_id"] == 7 else None))),
    ("one_point_with_two_labels", S(7, "twin_rows", "같은 점의 값"), None, lambda: folder(tweak=twins(lambda r: None, lambda r: r.update(n_out_PE=r["n_out_PE"] + 1)))),
    ("one_point_that_failed_again_in_one_row_only", S(7, "twin_rows", "같은 점의 값"), None, lambda: folder(tweak=twins(on_an_edge(lambda r: None), on_an_edge(not_reevaluated)))),
    ("value_finite_though_no_evaluation_was", S(6, "row_type", "수와 점"), None, at_task(140, lambda r: r.update(n_nonfinite=r["n_eval"]))),
    *((name, want, None, told_of(run, region, **{d: came_back(*back) for d, back in change.items()})) for name, want, region, run, change in RETURNS_THAT_CANNOT_BE),
    ("linear_algebra_failure_inside_the_nine_left_in_the_rows", H("row_type 오류의 이름"), None, lambda: folder(tweak=all_three(lambda r: in_linear_algebra(r, 4)))),
    ("linear_algebra_failure_in_the_first_evaluation_left_in_the_rows", H("row_type 오류의 이름"), None, lambda: folder(tweak=all_three(lambda r: in_linear_algebra(r, 1)))),
    ("linear_algebra_failure_in_the_ninth_evaluation_left_in_the_rows", H("row_type 오류의 이름"), None, lambda: folder(tweak=all_three(lambda r: in_linear_algebra(r, POINTS)))),
    ("linear_algebra_failure_of_the_optimizer_after_two_evaluations", H("row_type 오류의 이름"), None, lambda: folder(tweak=all_three(lambda r: in_linear_algebra(r, 2, its_own_error)))),
    ("linear_algebra_failure_before_the_first_evaluation", H("row_type 오류의 이름"), None, lambda: folder(tweak=lambda r: in_linear_algebra(r, 0) if (r["region"], r["run_id"]) == ("A0", 7) else None)),
    ("linear_algebra_failure_inside_the_nine_noted_by_a_partial", H("partial_type 오류의 이름", IN_A_STOP), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={EARLY: 5}, done_first=EARLY, error=dict(STOP_ERROR, stage="ours")), lambda rec: on_part(rec, EARLY, lambda q: (ended_by_its_error(q), q["error"].update(type="LinAlgError"))))),
    ("linear_algebra_failure_in_util_told_as_a_stop", H("entry_form 오류의 이름"), None, lambda: halt(partials={PT: 3}, error=dict(IN_UTIL, type="LinAlgError"))),
    ("values_lost_by_a_row_that_failed_right_after_the_ninth", S(7, "twin_rows", "처음 아홉 점"), None, told_of(2, J_V=lambda r: (solver_error(r, POINTS), its_own_error(r), r.update(n_nonfinite=POINTS)))),
    ("value_lost_by_a_row_that_failed_in_the_tenth_evaluation", S(7, "twin_rows", "처음 아홉 점"), None, told_of(2, J_V=lambda r: (solver_error(r, POINTS + 1), r.update(n_nonfinite=1)))),
    ("values_lost_by_one_of_the_rows_that_failed_together", S(7, "twin_rows", "처음 아홉 점"), None, lambda: folder(tweak=all_three(lambda r: (solver_error(r, 4), r.update(n_nonfinite=3 * (r["objective"] == "J_V")))))),
    ("value_lost_in_the_evaluation_that_failed", S(7, "twin_rows", "처음 아홉 점"), None, lambda: folder(tweak=all_three(lambda r: (solver_error(r, 4), r.update(n_nonfinite=4))))),
    ("one_value_too_many_lost_in_a_partial", H("넘친 비"), "stopped_just_after_a_value_was_lost", lambda rec: on_part(rec, PT, not_finite(2))),
    ("values_lost_in_an_early_partial_alone", H("넘친 비"), None, lambda: changed_after(halt(partials={PT: 5}), lambda rec: on_part(rec, PT, not_finite(2)))),
    ("better_value_at_its_own_start", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, rho=lambda r: found_better(r, 0))),
    ("better_value_at_its_third_point", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, rho=lambda r: found_better(r, 2))),
    ("better_value_at_its_fourth_point_from_outside", S(7, "twin_rows", "처음 아홉 점"), None, told_of(24, rho=lambda r: found_better(r, 3))),
    ("worse_ratio_than_its_parts_gave_at_the_start", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, J_V=own_start, J_D=own_start)),
    ("infinite_part_at_the_start_counted_nowhere", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, J_D=lambda r: r.update(n_nonfinite=1), rho=lambda r: (
        no_value(r, "J_V"), r["components"].update(J_V=float("inf")), r.update(n_nonfinite=1)))),
    # 돌려준 점이 간격 제약의 경계에 있다 (어긴 만큼이 최적화기의 폭 안이라 지킨 것이다) — 지킨 시작점의 값이 더 작으면 그것을 돌려받는다
    ("worse_value_on_the_edge_of_the_gap", S(7, "twin_rows", "처음 아홉 점"), None, told_of(4, J_V=came_back(1e-13, 1.7, 0), rho=came_back(0, 1.004, 0, 2.0055))),
    # 여덟째 점의 NaN 을 돌려받았는데, 바로 뒤의 아홉째도 NaN 이고 덜 어겼다
    ("value_lost_at_its_eighth_point_beside_a_ninth_that_broke_the_gap_less", S(6, "row_result", "돌려준 점"), None, told_of(48, J_V=came_back(7, math.nan, POINTS), rho=came_back(None, 3.0, POINTS))),
    # ρ 의 행은 아홉째 평가를 마쳤는데, 같은 점을 평가한 두 행은 아홉째 평가 안에서 실패했다
    ("failures_in_the_ninth_evaluation_that_the_ratio_finished", S(7, "twin_rows", "처음 아홉 평가"), None, lambda: folder(tweak=lambda r: (
        failed_later_in_their_own_ways(r), beside(r, "J_V|A0|1") and r["run_id"] == 7 and r["objective"] != "rho" and solver_error(r, POINTS))[0])),
]


# ---------------------------------------------------------------- 줄인 표 밖의 unit — 행 하나하나를 보는 확인마다 A2 의 행 하나와 행 3 – 10 의 행 하나를 고친 경우
def other(v):
    """형은 같고 값이 다른 것."""
    return not v if type(v) is bool else v + 1 if type(v) is int else v + 0.001 if type(v) is float else v + "′" if type(v) is str else [other(v[0]), *v[1:]]


def whole(key):
    """값은 같고 형만 정수인 것으로 — 정수 값의 좌표가 없는 행 (A2 는 모두 그렇다) 에서는 칸을 비운다."""
    def f(r):
        r[key] = [int(v) if v == int(v) else v for v in r[key]] if any(v == int(v) for v in r[key]) else None
    return f


def on_an_edge(then):
    """돌려준 점을 끝자리가 갈리는 좌표 (m_P 의 아래 끝) 로 옮기고, 거기서 then 을."""
    def f(r):
        a, b = (v[0] for v in box_of(r["region"]))
        at_point(r, [0.5 * (b + a) - 0.5 * (b - a), *r["x"][1:]])
        then(r)
    return f


def failed_again(r):
    """값은 그대로 두고 재평가의 오류만 적는다 — 그 확인 말고는 볼 것이 없다."""
    e = SHAPE["error"]["error"]
    r["reeval_error"] = dict(clone(e), stage="reeval", traceback=[*came_by("reeval", 1), *e["traceback"][1:]])


def two_pieces(r):
    r["components"] = None if r["components"] else {"J_D": 1.0, "J_V": 1.0}


def without_a_trace(r):
    label_failed(r)
    r["label_error"]["traceback"] = []


def warned_once_more(r):
    r.update(warnings=sorted([*r["warnings"], f"OptimizeWarning: {UNKNOWN_OPTION}: initial_tr_radius"]), warnings_n_total=r["warnings_n_total"] + 1, warnings_n_distinct=r["warnings_n_distinct"] + 1)


def set_to(**kw):
    return lambda r: r.update(clone(kw))


STARTS = (                                                             # 시작점의 확인 — 부분 기록에도 같은 것을 쓴다 (7 의 `partial_…`)
    ("base_type", "start_type", "x_base", whole("x_base")),
    ("moved_type", "start_type", "start_moved", lambda r: r.update(start_moved=[int(v) for v in r["start_moved"]])),
    ("any_type", "start_type", "start_moved_any", lambda r: r.update(start_moved_any=int(r["start_moved_any"]))),
    ("fixed_type", "start_type", "start_fixed", set_to(start_fixed=None)),
    ("projected_type", "start_type", "start_projected", set_to(start_projected=None)),
    ("base_value", "start_value", "x_base", both_points),
    ("moved_value", "start_value", "start_moved", lambda r: r.update(start_moved=other(r["start_moved"]))),
    ("any_value", "start_value", "start_moved_any", lambda r: r.update(start_moved_any=other(r["start_moved_any"]))),
    ("fixed_value", "start_value", "start_fixed", set_to(start_fixed=[0])),
    ("projected_value", "start_value", "start_projected", set_to(start_projected=[0])),
    ("count_type", "eval_count", "", lambda r: r.update(n_eval=float(r["n_eval"]))),
    ("first_type", "first_call", "형", whole("x_first")),
    ("first_value", "first_call", "값", nudge("x_first")),
    ("first_note", "first_call_note", "", set_to(x_first_note=NO_CALL)),
)
RESULTS = (                                                            # 완료 행의 나머지 — (번호, …)
    *((5, f"identity_{k}", "row_identity", k, lambda r, k=k: r.update({k: other(r[k])})) for k in ROW_ID),
    (6, "no_call_termination", "no_call_termination", "", set_to(n_eval=0)),
    (6, "no_call_value", "no_call_value", "", lambda r: unseen(x_first=list(r["x_base"]))(r)),
    (6, "no_call_note", "no_call_note", "", unseen(x_first_note=None)),
    (6, "no_call_error", "no_call_error", "", lambda r: (unseen()(r), r["error"].update(origin="util"))),
    (6, "no_call_warnings", "no_call_warnings", "", unseen(**heard(6))),
    (6, "error_beside_a_result", "row_result", "", lambda r: r.update(error=clone(SHAPE["error"]["error"]))),
    (6, "reevaluation_error", "row_result", "재평가의 오류", failed_again),
    (6, "reevaluation_error_on_an_edge", "row_result", "끝자리 좌표의 재평가 오류", on_an_edge(not_reevaluated)),
    (6, "pieces", "row_result", "목적함수의 조각", two_pieces),
    (6, "message", "row_result", "끝난 까닭", set_to(message="합성")),
    (6, "returned_point", "row_result", "돌려준 점", lambda r: (no_value(r), at_point(r, worst_of(r)))),
    (6, "column", "row_result", "칸의 이름", set_to(합성=0)),
    (6, "two_values", "row_result", "두 번 적힌 수", lambda r: r.update(fun=r["fun"] * (1 + 1e-9))),
    (6, "two_values_on_an_edge", "row_result", "끝자리 좌표의 두 수", on_an_edge(lambda r: r.update(fun=r["fun"] * (1 + 1e-9)))),
    (6, "numbers", "row_type", "수와 점", set_to(cpu=-1.0)),
    (6, "processor_time", "row_type", "프로세서 시간", lambda r: r.update(cpu=r["wall"] + 1.5)),
    (6, "shape_of_an_error", "row_type", "오류의 꼴", without_a_trace),
    (6, "name_of_an_error", "row_type", "오류의 이름", lambda r: (at_point(r, [r["x"][0] + 3e-4, *r["x"][1:]]), named_like("OSError", "label_error")(r))),      # 라벨은 점에서 나온다 — 다른 행과 겹치지 않는 점에서
    (6, "warnings", "row_type", "경고의 수", lambda r: r.update(warnings_n_distinct=r["warnings_n_distinct"] + 1)),
    (6, "residuals", "row_witness", "잔차 · 등급 · 활성 경계", lambda r: r["active"]["bounds"].append(["m_P", "hi"])),
    (6, "witness", "row_witness", "증인", set_to(witness="invalid:INFEASIBLE_RETURN")),
)
OPTION_CHECKS = (("options", "row_options", "", set_to(options_received=dict(OPT, initial_tr_radius="1.0"))), ("unknown_option", "unknown_option", "완료 행", warned_once_more))


FIRST_SEEN = {                                                         # 그 확인에 닿기 전에 앞의 확인이 거부하는 것 — 완료한 실행의 행에서는 번호 4 의 P4 가, 부분 기록에서는 7 의 `partial_type` 이 평가 수를 먼저 본다
    "count_type": (4, "unit_verdict", "P4"), "no_call_termination": (4, "unit_verdict", "P4"), "partial_count_type": (7, "partial_type", "수와 경고"),
}


NOT_ON_A_RATIO = ("pieces",)                                           # ρ 의 조각은 번호 2 의 `rho_value` 가 먼저 본다


def wanted(label, n, name, where):
    if name in ("row_options", "partial_options", "unknown_option"):
        return {"options_binding": (6, name, where), **({"start_match": (11, "warnings_copy", "")} if where == "완료 행" else {})}
    return {"start_match": FIRST_SEEN.get(label) or (W(f"{name} {where}") if (name, where) in HOLD else (n, name, where))}


def wide_cases():
    """[(이름, 기대, 바탕, 바꾸는 함수)] — 기대에는 자리까지 적는다. 바탕은 전체 크기의 `full_complete`, 고치는 행은 A2 에서 run 5 · 행 3 – 10 에서 run 69 다."""
    out, checks = [], [*((6, *c) for c in STARTS), *RESULTS]
    for i, (n, label, name, where, change) in enumerate([*checks, *((0, *c) for c in OPTION_CHECKS)]):
        kind = "J_D|A0" if label in NOT_ON_A_RATIO else "rho|A0"       # 한 기록이 행 3 – 10 · run 64 뒤 · 뒤쪽 wave 를 함께 본다
        for unit in (f"J_V|A2|{i % 11}", f"{kind}|{3 + (i + i // 8) % 8}"):
            to = functools.partial(in_the_row, unit, change)
            out.append((f"{'a2' if 'A2' in unit else 'later'}_{label}", wanted(label, n, name, where), "full_complete", rebooked(to) if label == "reevaluation_error_on_an_edge" else to))      # 값이 없어지면 요약도 바뀐다
    return out + [("a1_failed_early_alone", {"start_match": (7, "twin_rows", "처음 아홉 평가")}, "full_complete", rebooked(fell_early_in_the_other_region)),
                  ("a1_lost_its_values_alone", {"start_match": (7, "twin_rows", "처음 아홉 점")}, "full_complete", rebooked(functools.partial(in_the_row, "J_V|A1|5", no_value))),
                  ("a1_worse_than_the_same_point_in_the_other_region", {"start_match": (7, "twin_rows", "처음 아홉 점")}, "full_complete", rebooked(functools.partial(in_the_row, "J_V|A2|5", better_at_its_ninth_point))),
                  ("a1_worse_than_a_point_that_broke_the_gap_less", {"start_match": (7, "twin_rows", "처음 아홉 점")}, "full_complete", rebooked(lambda rec: (
                      in_the_row("J_V|A1|5", came_back(0.404, 3.5, POINTS), rec, 6), in_the_row("J_V|A2|5", came_back(8, 3.0, POINTS), rec, 6)) and None)),
                  *((f"{tag}_number_that_nothing_gives", {"start_match": (6, "row_type", "수와 점")}, "full_complete", functools.partial(in_the_row, unit, at_a_number_that_nothing_gives)) for tag, unit in (("a2", "J_V|A2|7"), ("later", "rho|A0|6"))),
                  ("a1_worse_than_its_own_start_in_the_other_region", {"start_match": (7, "twin_rows", "처음 아홉 점")}, "full_complete", rebooked(lambda rec: (
                      in_the_row("J_V|A1|0", came_back(1, 3.5, 0), rec, 59), in_the_row("J_V|A2|0", at_its_start(0.5), rec, 59)) and None)),
                  ("a2_value_never_seen", {"start_match": W("값이 없던 행")}, "full_complete", never_seen_in("J_V|A2|5", "J_V|A1|5", 5)),
                  ("later_value_never_seen", {"start_match": W("값이 없던 행")}, "full_complete", never_seen_in("rho|A0|9", "J_D|A0|9", 70)),
                  ("a2_value_at_a_point_that_failed", {"start_match": (7, "twin_rows", "오류가 난 점의 값")}, "full_complete", failed_and_found_in("A2", 5, 4, in_util(4), "J_V", 9, 3)),
                  ("later_value_at_a_point_that_failed", {"start_match": (7, "twin_rows", "오류가 난 점의 값")}, "full_complete", failed_and_found_in("A0", 9, 71, in_util(1), "rho", 70, 0)),
                  ("later_value_at_a_second_point_that_failed", {"start_match": W("둘째 평가의 오류가 난 점의 값")}, "full_complete", failed_and_found_in("A0", 6, 71, in_util(2), "J_D", 70, 1)),
                  ("a2_value_too_large_for_a_root", {"start_match": W("제곱근의 크기")}, "full_complete", functools.partial(in_the_row, "J_V|A2|6", far_too_large)),
                  ("later_part_too_small_for_a_root", {"start_match": W("제곱근의 크기")}, "full_complete", functools.partial(in_the_row, "rho|A0|7", lambda r: r["components"].update(J_D=1e-200))),
                  ("a2_infinite_beside_finite_evaluations", {"start_match": (6, "row_result", "돌려준 점")}, "full_complete", rebooked(functools.partial(in_the_row, "J_V|A2|5", lambda r: (no_value(r), r.update(fun=math.inf, value=math.inf, n_nonfinite=POINTS)))))]


def failed_and_found_in(region, row, run, failed, objective, other, k):
    """전체 크기의 기록을 처음부터 다시 짓는다 — 이 자료 행에서 그 시작점과 상자가 같은 행이 모두 함께 오류로 끝났고 (A2 면 A1 의 것도), 다른 시작점의 행 하나가 그 시작점의 k 째 점을 값과 함께 돌려받았다."""
    def tweak(r):
        if r["row"] == row and BOX_OF[r["region"]] == BOX_OF[region] and r["run_id"] == run and r["objective"] != "J_Vs":
            failed(r)
        elif (r["unit"], r["run_id"]) == (f"{objective}|{region}|{row}", other):
            at_the_same_point(r, nine_of(run, region)[k])
    return lambda rec: rec.update(folder(units=UNITS, tweak=tweak))


def at_a_number_that_nothing_gives(r):
    """돌려준 d_N 을, 상자의 아래쪽 끝에 가까운 수 가운데 축척한 좌표 어느 것에서도 나오지 않는 것으로 — 거기서는 이웃한 숫자 몇마다 하나씩만 나온다."""
    a, b = (e[3] for e in box_of(r["region"]))
    v = a + 0.0625 * (b - a)
    while ways_to(v, a, b):
        v = math.nextafter(v, b)
    at_point(r, [*r["x"][:3], v])


def at_its_start(value):
    """제 시작점을 그대로, 이 값으로 돌려받았다."""
    def f(r):
        at_point(r, r["x_base"])
        r.update(value=value, fun=value)
    return f


def better_at_its_ninth_point(r):
    """제 처음 아홉 점의 아홉째를 돌려받았고 거기서 J_V 가 0.5 였다 — A1 의 같은 run 은 그 점만 간격 제약을 지키는데 더 나쁜 값을 돌려받았다."""
    at_point(r, first_nine(r["x0"], *box_of(r["region"]))[POINTS - 1][0])
    r.update(value=0.5, fun=0.5)


def fell_early_in_the_other_region(rec):
    """A1 과 A2 는 상자와 시작점이 같아 처음 아홉 평가를 함께 한다 — 그런데 A1 의 한 행만 여섯째 평가에서 오류로 끝났다고."""
    in_the_row("J_V|A1|5", lambda r: solver_error(r, 6), rec)


def in_the_row(unit, change, rec, run=None):
    r = rec["STORE_A"]["phase_a"][unit][run or (5 if unit[4:6] in ("A1", "A2") else 69)]
    change(r)
    rec["ROWS_A"]["rows"][next(i for i, q in enumerate(rec["ROWS_A"]["rows"]) if q["task_id"] == r["task_id"])] = clone(r)


def partial_elsewhere(unit, n_eval, tweak=None):
    """이은 표에서 A2 의 행 3 (첫 wave 의 작업 133 — run 5) 이나 행 9 의 ρ (여섯째 wave 의 run 69) 가 구조 오류로 멈춘 실행 → (기록, 그 작업)."""
    if unit == "J_V|A2|3":
        return folder(ALL_RHO, 0, partials={133: n_eval}, done_first=(33, 33, 33, 33), tweak=tweak), 133
    return folder(AFTER1, 2, partials={1024 + 69: n_eval}, done_first=69, tweak=tweak), 1024 + 69


PARTIAL_CHECKS = (
    *((3, 7, f"partial_{label}", f"partial_{name}", where, change) for label, name, where, change in STARTS),
    *((3, 7, f"partial_identity_{k}", "partial_identity", k, lambda q, k=k: q.update({k: other(q[k])})) for k in ROW_ID),
    (0, 7, "partial_no_call_value", "partial_no_call_value", "", lambda q: q.update(x_first=list(q["x_base"]))),
    (0, 7, "partial_no_call_note", "partial_no_call_note", "", set_to(x_first_note=None)),
    (3, 0, "partial_options", "partial_options", "", set_to(options_received=dict(OPT, initial_tr_radius="1.0"))),
    (3, 0, "partial_unknown_option", "unknown_option", "부분 기록", warned_once_more),
    (MAXFEV, 7, "partial_one_evaluation_too_many", "partial_eval_count", "", set_to(n_eval=MAXFEV + 1)),
)


ROWS_BESIDE = (                                                        # 같은 unit 의 다른 행 — (이름, 기대, 부분 기록이 있는 작업에서 몇 칸 떨어진 행인가, 바꾸는 함수). 완료한 실행에서는 P4 가 먼저 보는 것들이다
    ("row_state", (5, "row_state", ""), 1, set_to(state="INTERRUPTED")),
    ("row_form", (5, "row_form", ""), 1, set_to(t_start_rel=None)),
)


def partial_cases():
    """부분 기록의 시작점과 옵션, 그 옆의 행 — 바탕은 이은 표에서 멈춘 실행이다."""
    out = []
    for n_eval, n, label, name, where, change in PARTIAL_CHECKS:
        for unit in ("J_V|A2|3", "rho|A0|9"):
            out.append((f"{'a2' if 'A2' in unit else 'later'}_{label}", {**(H(IN_A_STOP) if "A2" in unit else {}), **wanted(label, n, name, where)}, None, functools.partial(changed_partial, unit, n_eval, change)))
    for label, want, steps, change in ROWS_BESIDE:
        for unit in ("J_V|A2|3", "rho|A0|9"):
            out.append((f"{'a2' if 'A2' in unit else 'later'}_{label}_beside_a_partial", {"start_match": want}, None, functools.partial(changed_partial, unit, 3, change, steps)))
    for unit, tid in (("J_V|A2|3", 131), ("rho|A0|9", 1024 + 66)):      # 평가 수가 정수가 아닌 행은 P4 에도 걸려 실행이 무효다 — 그렇게 적은 기록을 다시 짓는다
        out.append((f"{'a2' if 'A2' in unit else 'later'}_evaluation_count_is_not_an_integer", S(6, "eval_count"), None, functools.partial(changed_partial, unit, 3, None, tid=tid)))
    # 유효한 실행이다 — 줄인 표의 영역 A1 에서만 나올 수 있어 여기에 둔다 (이은 표의 같은 자리는 A2 다): 첫 점과 넷째 점의 NaN 뒤에, 실수의 끝자리만큼 덜 어긴 아홉째 점의 무한대가 목록에 들었다
    return [*out, ("a1_infinite_value_left_after_nine_evaluations", H(IN_A_STOP), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={134: POINTS}, done_first=134, error=UNCLASSIFIED), lambda rec: on_part(rec, 134, ended_at(8, math.inf, 3))))]


def changed_partial(unit, n_eval, change, steps=0, tid=None):
    def one():
        if change is None:
            return dict(partial_elsewhere(unit, n_eval, lambda r: r.update(n_eval=float(r["n_eval"])) if r["task_id"] == ID(tid) else None)[0], pin=PIN_JOINED)
        rec, at = partial_elsewhere(unit, n_eval)
        assert entry(rec, at)["partial"]["unit"] == unit
        if steps:                                                      # 이은 표의 번호로 바로 고친다
            r = rec["STORE_A"]["phase_a"][unit][entry(rec, at)["partial"]["run_id"] + steps]
            change(r)
            rec["ROWS_A"]["rows"][next(i for i, q in enumerate(rec["ROWS_A"]["rows"]) if q["task_id"] == r["task_id"])] = clone(r)
        else:
            on_part(rec, at, change)
        return dict(rec, pin=PIN_JOINED)
    return on_table(JOINED, one)


def beside_a_failure(change):
    """재평가만 실패한 행의 다른 칸을 함께 바꾼다."""
    def f(rec):
        for rs in rows_of(rec):
            change(next(r for r in rs if r.get("reeval_error")))
    return f


def unwritten_check(rec):
    """디스크 표본이 한도를 넘어 멈춘 실행의 사후 검사에서 그 항목을 지운다 — 그 중지의 글이 있으면 실행기는 표본을 세지 못해도 적는다 (reil_c4a_run.py:954–970 · :1244–1246)."""
    for f in (rec["SUPERVISOR_A"][-1], rec["RULE_A"]):
        f["post_checks"] = [x for x in f["post_checks"] if x["value"]["item"] != "check_1_in_wave_sample"]
    rec["OPERATION"]["waves"][-1]["n_post_checks"] = rec["END_RECORD"]["experiment"]["post_checks"] = len(rec["RULE_A"]["post_checks"])


BESIDE_A_FAILURE = (                                                   # 재평가만 실패한 행 (끝자리 좌표) 에서 함께 바꾼 칸 — 첫 줄은 회신의 보기 그대로다
    ("five_cells", "끝난 까닭", lambda r: r.update(x=[r["x"][0], 999.0, *r["x"][2:]], fun=-1.0, nfev=99999, status=999, n_out_PE=123)),
    ("point_outside", "수와 점", lambda r: r["x"].__setitem__(1, 999.0)),
    ("negative_value", "수와 점", set_to(fun=-1.0)),
    ("one_more_evaluation", "두 번 적힌 수", lambda r: r.update(nfev=r["nfev"] + 1)),
    ("unknown_status", "끝난 까닭", set_to(status=999)),
    ("one_label", "칸의 이름", set_to(n_out_PE=123)),
    ("other_label", "칸의 이름", set_to(n_out_NE=123)),
    ("no_label", "칸의 이름", lambda r: r.pop("n_out_NE")),
    ("label_error", "칸의 이름", lambda r: r.update(label_error=dict(r["reeval_error"], stage="label"))),
    ("class", "잔차 · 등급 · 활성 경계", set_to(feasibility_class="infeasible")),
    ("witness", "증인", set_to(witness="invalid:NONFINITE")),
)
IN_WHICH = {"끝난 까닭": "row_result", "두 번 적힌 수": "row_result", "칸의 이름": "row_result", "수와 점": "row_type", "잔차 · 등급 · 활성 경계": "row_witness", "증인": "row_witness"}
FIXED_REFUSE = [                                                       # 정정 기록에서 더한 것 — 두 창이 v6 에서 든 반례와 그 이웃 · 우리가 더 찾은 같은 까닭의 자리
    # 축척한 좌표 어느 것에서도 나오지 않는 수 — 0.125 의 바로 위 숫자 (A0 의 d_N). 그 위의 숫자는 나온다 (`returned_beside_a_number_that_nothing_gives`)
    ("smallest_value_at_a_number_that_nothing_gives", S(6, "row_type", "수와 점"), None, lambda: folder(tweak=one_row(moved_to(0.12500000000000003, 0.99), run=0))),
    ("returned_number_that_nothing_gives", S(6, "row_type", "수와 점"), None, lambda: folder(tweak=one_row(moved_to(0.12500000000000003, 1.0005), run=1))),
    ("returned_number_that_nothing_gives_in_a_partial", S(7, "partial_type", "돌려받은 칸"), "stopped_in_reevaluation", lambda rec: on_part(rec, PT, lambda q: q["x"].__setitem__(3, 0.12500000000000003))),
    # 뒤에 평가한 점이 아홉의 어느 점보다 덜 어기지 않았다 — 두 어긋남이 같고 그 수가 덜 어긴 축척한 좌표에서는 나오지 않거나 (run 3 과 68 은 좌표가 하나뿐 · run 6 은 여럿이지만 아홉째의 것이 가장 덜 어겼다), 두 수가 한 칸씩 더 어긴 쪽이거나, 1e-13 만큼 더 어겼다
    ("ratio_at_the_start_that_broke_the_gap_as_much", TOGETHER, None, told_of(3, J_V=came_back(1, 3.5, 0), rho=came_back(0, 3.0, 0))),
    ("value_lost_where_the_ninth_broke_the_gap_as_much", FROM_THE_NINE, None, told_of(68, J_V=beside_the_ninth(), rho=not_finite(POINTS))),
    ("value_lost_where_the_ninth_was_already_the_closest", FROM_THE_NINE, None, told_of(6, J_V=beside_the_ninth(), rho=not_finite(POINTS))),
    ("value_lost_one_step_beyond_the_ninth", FROM_THE_NINE, None, told_of(8, J_V=beside_the_ninth(-math.inf, math.inf), rho=not_finite(POINTS))),
    ("value_lost_a_little_beyond_the_ninth", FROM_THE_NINE, None, told_of(8, J_V=beside_the_ninth(-2e-13, -1e-13), rho=not_finite(POINTS))),
    ("value_beside_the_ninth_that_was_already_the_closest", TOGETHER, None, told_of(6, J_V=beside_the_ninth(value=3.5), rho=came_back(8, 3.0, 0))),
    ("value_a_little_beyond_the_ninth_that_was_smaller", TOGETHER, None, told_of(8, J_V=beside_the_ninth(-2e-13, -1e-13, 3.5), rho=came_back(8, 3.0, 0))),
    ("equal_value_at_the_eighth_point_that_broke_the_gap_more", TOGETHER, None, told_of(2, J_V=came_back(7, 3.5, 0), rho=came_back(8, 3.5, 0))),
    ("worse_value_a_hair_beyond_the_edge_of_the_gap", TOGETHER, None, told_of(4, J_V=came_back(3e-16, 1.7, 0), rho=came_back(0, 1.004, 0, 2.0055))),
    # 끝자리가 갈리는 좌표라 뒤에서 온 것일 수도 있지만, 다시 계산한 값이 아홉에서의 값을 말한다 — v6 에 있던 둘 (A1 의 run 3) 은 이제 앞의 확인이 먼저 거부해, 축척한 좌표가 여럿인 시작점에서 하나씩 더 본다
    ("infinite_value_on_another_edge_beside_finite_ones", TOGETHER, None, told_of(67, "A1", J_V=came_back(8, math.inf, 3))),
    ("infinite_value_on_another_edge_at_the_fourth_point", TOGETHER, None, told_of(67, "A1", J_V=came_back(3, math.inf, 3))),
    # 평가 수의 위쪽 끝 · 보류한 뒤의 거부
    ("partial_of_one_evaluation_too_many", S(7, "partial_eval_count"), "stopped_in_the_last_evaluation", lambda rec: on_part(rec, PT, set_to(n_eval=MAXFEV + 1))),
    ("processor_time_held_beside_a_wrong_edge", S(6, "row_witness", "잔차 · 등급 · 활성 경계"), None, at_task(1, lambda r: (r.update(cpu=r["wall"] + 1.5), r["active"].update(g=True)))),
    # 라벨 칸 하나가 아예 없는 행
    ("row_without_one_of_its_labels", S(6, "row_result", "칸의 이름"), None, at_task(1, lambda r: r.pop("n_out_PE"))),
    # 재평가만 실패한 행이라도 나머지 칸은 끝까지 본다
    *((f"{kind}_failed_again_beside_{name}", S(6, IN_WHICH[where], where), base, beside_a_failure(change)) for kind, base in (("row", "reevaluation_failed_on_an_edge"), ("ratio", "reevaluation_of_a_ratio_failed_on_an_edge"))
      for name, where, change in BESIDE_A_FAILURE),
    ("disk_stop_without_its_check", S(9, "post_items", ""), "invalid_disk_stop", unwritten_check),
    # 값이 하나도 없던 행은 목적함수와 상관없이 길이 하나다 — 그 길에서 벗어난 기록 (v6 은 모두 받았다)
    ("ratio_found_where_a_part_never_had_a_value", H("값이 없던 행"), None, told_of(5, J_D=never(), rho=not_finite(POINTS))),
    ("two_ends_of_one_road", H("값이 없던 행"), None, told_of(4, J_V=never("J_V"), rho=never("J_V", nit=LONG + 1))),
    ("two_ends_of_one_road_in_two_data_rows", H("값이 없던 행"), None, lambda: folder(tweak=lambda r: never("J_V", nit=LONG + r["row"])(r) and None if r["region"] == "A0" and r["run_id"] == 4 and r["objective"] in ("J_V", "rho") else None)),
    ("two_points_at_the_end_of_one_road", H("값이 없던 행"), None, told_of(5, J_V=never("J_V"), rho=lambda r: (never("J_V")(r), at_point(r, [r["x"][0] + 1e-3, *r["x"][1:]])))),
    ("ratio_that_went_on_where_a_part_failed", H("값이 없던 행"), None, told_of(5, J_D=lambda r: (solver_error(r, 12), r.update(n_nonfinite=11)), rho=not_finite(11))),
    ("ratio_that_went_on_after_the_ninth", H("값이 없던 행"), None, told_of(8, J_V=lambda r: (solver_error(r, POINTS), r.update(n_nonfinite=POINTS), while_iterating(r)), rho=lambda r: (solver_error(r, POINTS + 1), r.update(n_nonfinite=POINTS)))),
    # 어느 배정도 실수의 제곱근도 아닌 값
    ("value_too_small_for_a_root", H("제곱근의 크기"), None, lambda: folder(tweak=lambda r: nearly_zero(r, 1e-200))),
    ("value_too_large_for_a_root", H("제곱근의 크기"), None, lambda: folder(tweak=one_row(far_too_large))),
    ("part_too_small_for_a_root", H("제곱근의 크기"), None, lambda: folder(tweak=one_row(lambda r: r["components"].update(J_D=1e-200), "rho|A0|0"))),
    ("value_between_two_roots", H("제곱근의 크기"), None, lambda: folder(tweak=lambda r: nearly_zero(r, 1e-160))),
    # 간격 제약을 1e-12 보다 분명히 더, 또는 덜 어겼는데 끝난 까닭이 반대다
    ("converged_beyond_the_tolerance", S(6, "row_result", "끝난 까닭"), None, told_of(2, J_V=lambda r: (at_point(r, point_of(r, 1.5e-12)), r.update(witness=witness_of(r))))),
    ("gap_broken_a_little_from_a_start_that_kept_it", FROM_THE_NINE, None, told_of(4, J_V=came_back(1.5e-12, 1.003, 0))),
    ("unclassified_end_inside_the_tolerance", S(7, "partial_type", "돌려받은 칸"), "stopped_by_an_unclassified_end", lambda rec: on_part(rec, PT, ended_at(7e-13, 3.5, 0))),
    # 간격의 폭을 쓰는 나머지 두 자리 — 같은 시작점의 행들을 함께 볼 때 · '수렴' 한 뒤 라벨을 세다 멈춘 부분 기록
    ("gap_broken_a_little_beside_a_ratio_that_kept_it", TOGETHER, None, told_of(24, J_V=came_back(1.5e-12, 3.0, 2))),
    ("partial_converged_beyond_the_tolerance", S(7, "partial_type", "돌려받은 칸"), None,
     lambda: changed_after(halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=dict(STOP_ERROR, stage="label")), lambda rec: on_part(rec, PT, lambda q: q.update(x=point_of(q, 1.5e-12))))),
    # util 이 오류를 낸 점의 값을 같은 자료 행의 다른 행이 적었다 — 처음 아홉 평가가 겹치지 않는 시작점이라 v6 은 받았고, 그 값이 분모가 되기도 한다. 이웃한 받음은 `values_beside_the_points_that_failed` 다
    # 첫 점이 적힌 시작점과도 옮기기 앞의 시작점과도 다른 run 이고, 그 뒤에 실패한 다른 시작점의 점에는 값이 없다
    ("value_at_a_start_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 18, in_util(1), ("J_V|A0|0", 9), nine_of(18)[0], 0.5), ("A0", 21, in_util(4), ("J_V|A0|0", 12), nine_of(21)[6], 3.5)))),
    # 앞에 실패한 다른 시작점의 점에는 값이 없다 · 오류의 이름이 다르다
    ("value_of_the_second_objective_at_a_fifth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(
        ("A0", 4, in_util(1), ("J_V|A0|0", 12), nine_of(4)[6], 3.5), ("A0", 11, lambda r: (solver_error(r, 5), r["error"].update(type="KeyError")), ("J_D|A0|0", 9), nine_of(11)[4], 1.0)))),
    ("ratio_at_a_ninth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 4, in_util(POINTS), ("rho|A0|0", 9), nine_of(4)[8], 3.5)))),
    ("value_at_a_third_point_that_failed_in_the_other_region", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A1", 1, in_util(3), ("J_D|A0|0", 9), nine_of(1, "A1")[2], 1.5)))),
    ("value_at_a_point_where_a_partial_failed_in_linear_algebra", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: 5}, done_first=11, error=UNCLASSIFIED, tweak=failed_and_found(("A0", 11, None, ("J_V|A0|0", 9), nine_of(11)[4], 3.5))), functools.partial(failed_in_linear_algebra, tid=11, fun=1.005, n_nonfinite=0))),
    ("value_at_a_point_where_a_partial_had_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: 4}, done_first=11, error=dict(STOP_ERROR, stage="ours"), tweak=failed_and_found(("A0", 11, None, ("J_V|A0|0", 9), nine_of(11)[3], 3.5))), lambda rec: on_part(rec, 11, ended_by_its_error))),
    # NaN 도 값이다 — 그 점의 평가가 오류로 끝나지 않았다고 말한다. run 5 의 아홉은 모두 간격 제약을 어겼고 NaN 이었으며, 뒤에 평가한 지킨 점이 run 9 의 넷째 점이다
    ("value_lost_at_a_fourth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=lost_where_it_failed)),
    # 둘째 평가의 오류는 난 점이 둘 가운데 하나다 — 첫 평가가 선형 계산 오류로 실패했으면 첫 점과 옮기기 앞의 시작점이고, 아니면 둘째 점이다
    ("value_at_a_second_point_that_failed", H("둘째 평가의 오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 4, in_util(2), ("J_V|A0|0", 9), nine_of(4)[1], 0.5)))),
    ("value_at_a_start_that_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A0", 18, lambda r: in_linear_algebra(r, 2), ("J_V|A0|0", 9), nine_of(18)[0], 0.5)))),
    ("value_at_an_unmoved_start_that_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: folder(tweak=failed_and_found(("A1", 33, lambda r: in_linear_algebra(r, 2), ("J_V|A1|0", 9), nine_of(33, "A1")[POINTS], 0.5)))),      # 적힌 시작점과 끝자리가 다르다
    ("value_at_a_start_where_a_partial_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={18: 2}, done_first=18, error=UNCLASSIFIED, tweak=failed_and_found(("A0", 18, None, ("J_V|A0|0", 9), nine_of(18)[0], 3.5))), functools.partial(failed_in_the_first_evaluation, tid=18))),
    ("value_at_a_second_point_where_a_partial_failed_in_linear_algebra", H("둘째 평가의 오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: 2}, done_first=11, error=UNCLASSIFIED, tweak=failed_and_found(("A0", 11, None, ("J_V|A0|0", 9), nine_of(11)[1], 3.5))), functools.partial(failed_in_linear_algebra, n=2, tid=11, fun=1.005, n_nonfinite=0))),      # 첫 점이 옮기기 앞의 시작점과 같다
    # 멈춘 작업의 부분 기록이 돌려받은 점과 값 — 앞의 wave 가 넘기는 J_V · J_D 의 행과 같은 점이면 그 행들과도 맞아야 한다. 이웃한 받음은 `partials_that_came_back_to_the_points_of_other_rows` 다
    ("ratio_of_a_partial_at_a_fourth_point_that_failed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: stopped_ratio(nine_of(4)[3], 1.05, beside_the_stopped_wave(4, in_util(4)))),
    ("ratio_of_a_partial_at_a_second_point_that_failed", H("둘째 평가의 오류가 난 점의 값"), None, lambda: stopped_ratio(nine_of(4)[1], 1.05, beside_the_stopped_wave(4, in_util(2)))),
    ("ratio_of_a_partial_below_its_first_part", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_V|A0|1", 0), 0.5)),
    ("ratio_of_a_partial_below_its_second_part", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_D|A0|1", 3), 1.001)),
    ("ratio_of_a_partial_above_both_of_its_parts", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("rho|A0|1", 0), 1.2)),
    ("ratio_of_a_partial_lost_where_its_parts_were_not", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(
        ("rho|A0|1", 0), math.nan, beside_the_stopped_wave(5, not_finite(POINTS), "J_V"), error=UNCLASSIFIED, lost=SHAPE["rho"]["n_eval"])),
    ("value_of_a_partial_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: SHAPE["one"]["n_eval"]}, done_first=11, error=IN_THE_LABELS), lambda rec: on_part(rec, 11, it_returned(rec["STORE_A"]["phase_a"][AT("J_V|A0|0")][9]["x"], 3.5)))),
    ("value_of_a_partial_unlike_the_second_part_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={2 * 128 + 11: SHAPE["one"]["n_eval"]}, done_first=2 * 128 + 11, error=IN_THE_LABELS), lambda rec: on_part(rec, 2 * 128 + 11, it_returned(rec["STORE_A"]["phase_a"][AT("J_D|A0|0")][9]["x"], 3.5)))),
    # 재평가의 칸까지 적고 멈췄으면 그 점에서 다시 계산한 값과 두 성분도 말한다 — 끝자리가 갈리는 좌표에서도 바로 그 점의 것이다. 이웃한 받음은 `stopped_after_the_value_was_recalculated` 다
    ("first_part_told_by_a_partial_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_V|A0|1", 0), 1.5, again=(1.5, 1.5, 2.0))),
    ("second_part_told_by_a_partial_unlike_the_value_at_the_same_point", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_D|A0|1", 3), 1.2, again=(1.2, 1.2, 2.3))),
    ("part_told_by_a_partial_on_an_edge_unlike_the_value_there", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_V|A0|1", 6), 1.006, with_the_points_of_the_partials, again=(1.5, 1.5, 2.0))),
    ("ratio_of_a_partial_unlike_its_own_parts", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(("J_D|A0|1", 3), 1.2, again=(1.2, 1.0, 2.003))),
    ("value_of_a_partial_unlike_its_own_recalculation", S(7, "twin_rows", "같은 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: SHAPE["one"]["n_eval"]}, done_first=11, error=AFTER_THE_LABELS), lambda rec: on_part(rec, 11, lambda q: it_returned(q["x"], 1.011, again=(1.5,))(q)))),
    # 다시 계산하다 util 이 오류를 냈다고 적은 점 — 같은 점을 같은 코드로 계산하므로, 값을 얻은 행이 있을 수 없다. 이웃한 정상 기록은 위의 것과 `reevaluation_failed_on_an_edge` 다
    ("recalculation_of_a_partial_failed_where_it_had_a_value", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={11: SHAPE["one"]["n_eval"]}, done_first=11, error=AFTER_THE_LABELS), lambda rec: on_part(rec, 11, lambda q: failed_when_recalculated(q["x"], 1.011)(q)))),
    ("recalculation_of_a_partial_failed_where_another_row_had_a_value", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        stopped_ratio(("J_V|A0|1", 6), 1.006, with_the_points_of_the_partials, again=(1.006, 1.006, 2.0)), lambda rec: on_part(rec, PT, not_reevaluated))),
    ("recalculation_failed_where_another_objective_had_a_value", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_beside_the_other_objective)),
    # 값을 적은 행이 없어도, 어느 행이 처음 아홉에서 오류 없이 지나온 점이면 그렇다 — 앞의 것에서는 시작점이 다른 두 행 (일곱째 평가에서 오류로 끝났다) 이 여섯째로, 뒤의 둘에서는 제 행만 지나왔다. 셋 다 끝자리가 갈리는 좌표에 놓인 점이다
    ("recalculation_of_a_partial_failed_at_a_point_that_other_rows_had_passed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        stopped_ratio(nine_of(12)[5], 1.05, beside_the_stopped_wave(12, in_util(7)), again=(1.05, 1.0, 2.1)), lambda rec: on_part(rec, PT, not_reevaluated))),
    ("recalculation_of_a_partial_failed_at_a_point_it_had_passed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: changed_after(
        folder(ALL_RHO, 0, partials={12: SHAPE["one"]["n_eval"]}, done_first=12, error=AFTER_THE_LABELS), lambda rec: on_part(rec, 12, failed_when_recalculated(nine_of(12)[5], 1.012)))),
    ("recalculation_failed_at_a_point_it_had_passed", S(7, "twin_rows", "오류가 난 점의 값"), None, lambda: folder(tweak=failed_at_a_point_it_had_passed)),
    # 비가 무한대다 — 두 성분이 유한해야 하고 (하나라도 아니면 NaN 이다), 분모가 보통의 크기면 넘칠 수 없다
    ("infinite_ratio_of_a_partial_where_a_part_was_infinite", S(7, "twin_rows", "같은 점의 값"), None, lambda: stopped_ratio(
        ("J_V|A0|1", 0), math.inf, lambda r: beside_the_stopped_wave(5, not_finite(POINTS), "J_V")(r) or beside_the_stopped_wave(0, came_back(None, math.inf, 1), "J_V")(r), error=UNCLASSIFIED, lost=SHAPE["rho"]["n_eval"])),
    ("infinite_ratio_of_a_partial_where_both_parts_were_finite", H("넘친 비"), None, lambda: stopped_ratio(
        nine_of(9)[0], math.inf, beside_the_stopped_wave(5, not_finite(POINTS), "J_V"), error=UNCLASSIFIED, lost=SHAPE["rho"]["n_eval"])),
    # 멈춘 작업이 돌려받은 점이 다른 행의 처음 아홉 가운데 하나다 — 그 비가 말하는 것보다 나쁜 값을 돌려받았거나, 거기서는 값을 얻지 못했다
    ("first_part_worse_than_the_ratio_of_a_partial_allows", TOGETHER, None, lambda: stopped_ratio(nine_of(9)[0], 1.005, tid=PT + 4)),
    ("second_part_worse_than_the_ratio_of_a_partial_allows", TOGETHER, None, lambda: stopped_ratio(nine_of(14)[0], 1.1, beside_the_stopped_wave(14, set_to(value=2.5, fun=2.5), "J_D"), tid=PT + 4)),      # 그 시작점의 ρ 는 아직 돌지 않았다
    ("ratio_worse_than_the_ratio_of_a_partial_allows", TOGETHER, None, lambda: stopped_ratio(nine_of(4)[0], 1.02)),      # 두 성분은 그 비 아래고, ρ 의 1.04 만 위다
    ("ratio_of_a_partial_at_a_start_that_lost_its_value", TOGETHER, None, lambda: stopped_ratio(nine_of(3)[0], 1.05, beside_the_stopped_wave(3, failed_after_nine_without_a_value, "J_V", "rho"), error=UNCLASSIFIED)),
    # util 안에서 멈춘 평가는 마치지 못했다 — 그 값은 셀 수 없다. 이웃한 받음은 `stopped_just_after_a_value_was_lost` 다 (우리 코드에서 멈췄으면 센 뒤였을 수 있다)
    ("value_lost_in_the_evaluation_that_stopped_inside_util", TOGETHER, None, lambda: changed_after(halt(partials={PT: 1}, error=IN_UTIL), lambda rec: on_part(rec, PT, not_finite(1)))),
    # 아홉을 마치기 앞에 돌아온 작업도, 마친 점들 가운데 가장 나은 것을 돌려받았어야 한다. 이웃한 받음은 `linear_algebra_failed_before_the_better_value` 다
    ("value_returned_early_where_the_third_was_better", TOGETHER, None, returned_early(11, 5, 1, 1.011, (9, 3, 0.75), (10, 7, 0.5))),
    # 간격을 어긴 점끼리도 그렇다 — 그렇게 돌아올 때는 벌점이 0 이라, 더 어긴 점이라도 값이 작은 쪽을 돌려준다. 이웃한 받음은 `linear_algebra_failed_where_a_closer_point_was_worse` 다
    ("value_returned_early_where_a_point_further_out_was_better", TOGETHER, None, returned_early(16, 6, 1, 3.5, (15, 5, 1.5))),
    # 아홉을 다 마쳤어도 반복을 시작하기 앞이면 그렇다. 여덟 칸을 적다가 끊겨 반복 수가 없는 부분 기록이면, 평가가 아홉보다 적을 때 그렇다 — 셋째 것은 그보다 많아 벌점을 모르므로 끊긴 칸만 보류다
    ("value_returned_before_the_first_turn_where_a_point_further_out_was_better", TOGETHER, None, returned_early(16, POINTS + 1, 1, 3.5, (15, 5, 1.5))),
    ("value_returned_early_in_cells_cut_before_the_turns", TOGETHER, None, cut_before_the_turns(16, 6, 1, 3.5, (15, 5, 1.5))),
    ("value_returned_late_in_cells_cut_before_the_turns", H("메모리 오류로 끊긴 칸"), None, cut_before_the_turns(16, MAXFEV, 4, 3.5, (15, 1, 1.5))),
    # 처음 아홉 뒤에 평가한 점이 없으므로, 끝자리가 갈리는 좌표에서도 돌려받은 값은 바로 그 점의 것이다
    ("value_returned_early_on_an_edge_unlike_the_value_there", S(7, "twin_rows", "같은 점의 값"), None, returned_early(12, 8, 6, 1.5, (11, 6, 3.5))),
    # 뒤에 평가한 점의 무한대를 돌려받았는데 유한한 값이 하나 있었다 — 그 점은 넷째 점과 똑같이 어겼다. NaN 뿐이던 목록에 처음 드는 값은 넷째의 것이거나 넷째보다 덜 어긴 점의 것이라 (아홉째가 끝자리만큼 그럴 수 있다) 이 점보다 낫거나 이 점을 들지 못하게 한다. 첫 점부터 값이 있었으면 유한한 값은 어디서 나와도 무한대를 이긴다
    ("infinite_value_that_broke_the_gap_as_much_as_the_fourth", FROM_THE_NINE, None, told_of(59, "A1", J_V=beside_the_ninth(value=math.inf, lost=MAXFEV - 1, k=3))),
    ("infinite_value_that_broke_the_gap_a_hair_more_than_the_fourth", FROM_THE_NINE, None, told_of(82, "A1", J_V=lambda r: (came_back(None, math.inf, MAXFEV - 1)(r), at_point(r, [*r["x"][:2], 1.0707635672932865, 1.4000100000000038]), r.update(witness=witness_of(r))))),
    # 유한한 값에서도 그렇다 — 평가가 꼭 열 번일 때다. 이웃한 받음은 `better_value_than_the_ninth_that_was_closer` 다 (거기서는 아홉째가 분명히 덜 어겨 먼저 들었고, 그 값이 돌려받은 것보다 나쁘다)
    ("value_that_the_ninth_beat_or_shut_out", TOGETHER, None, three_others_tell("A1", 59, 4, 3.0, POINTS + 1)),
    # 새 보류 둘을, 멈춘 wave 에서 먼저 끝난 행에서도 본다
    ("value_never_seen_before_a_stop", H("값이 없던 행"), None, lambda: halt(partials={PT: 3}, tweak=never_before_the_stop)),
    ("part_too_small_for_a_root_before_a_stop", H("제곱근의 크기"), None, lambda: halt(partials={PT: 3}, tweak=one_row(lambda r: r["components"].update(J_D=1e-200), "rho|A0|1", 4))),
]


WIDE_REFUSE, PARTIAL_REFUSE = wide_cases(), partial_cases()
BASE = {}


def build(case, table=SMALL):
    """경우 하나의 기록 → (기록, 고정값). table = 그 unit 표로 바탕까지 짓는다 (전체 크기의 바탕은 늘 77 unit 이다)."""
    name, want, base, fn = case
    TABLE[0] = table
    try:
        if base is None:
            rec = fn()
        else:
            if (base, table) not in BASE:
                BASE[base, table] = pickle.dumps((FULL if base in FULL else NORMAL)[base](), -1)
            rec = pickle.loads(BASE[base, table])
            fn(rec)
    finally:
        TABLE[0] = SMALL
    return rec, rec.pop("pin", PIN if base in FULL else dict(PIN, units=table))


def touched(case, rec, pin):
    """바탕에서 바뀐 기록의 이름 (재료의 바이트는 '재료' · 판정기의 두 고정값까지 맞춘 것은 그렇게 적는다)."""
    if case[2] is None:
        return "기록을 다시 만듦"
    old = pickle.loads(BASE[case[2], SMALL])
    return " · ".join(["재료" if n == "mat" else n for n in PARTS + ("mat",) if not eq(rec[n], old[n])] + (["고정값 둘"] if pin != PIN_SMALL else []))


def holds(want, got):
    """시험의 단언 — 적힌 항목은 적힌 대로 (거부 = 번호와 이름, 자리까지 적었으면 자리도 · 보류 = 걸린 확인 전부), 나머지 항목은 받음. 항목의 참 · 거짓 (`ok`) 은 받음일 때만 참이다."""
    return all(v[0] is (v[5] == "받음") and (v[5] == "받음" if k not in want else v[5] == "보류" and v[6] == want[k] if type(want[k][0]) is tuple else v[5] == "거부" and v[1:1 + len(want[k])] == want[k])
               for k, v in got.items())


def why(v):
    """답의 까닭 — 거부면 처음 어긋난 것, 보류면 보류한 것 전부."""
    return " + ".join(f"{n} {name}" + (f" ({where})" if where else "") for n, name, where in ([v[1:4]] if v[5] == "거부" else v[6]))


def show(got):
    return " · ".join(f"{k} {v[5]}" + (f" {why(v)}" if v[5] != "받음" else "") for k, v in got.items())


# ================================================================ 7. 출력
def apart(rs):
    """한 unit 에서 돌려준 점이 비트까지 같은 행들을 1e-9 씩 떼어 놓는다 (값은 그대로 · 꼭짓점의 행은 두고). 2026-12-08 의 반경은 1.0 이어서 여러 시작점이 한 점으로 모였고 돌려준 점도 같다 — 그대로 두면 반경 0.1 의 기록이 아니다."""
    seen = Counter()
    for r in (r for r in rs if r["x"] is not None and not cornered(r)):
        key = marshal.dumps(r["x"], 2)
        if seen[key]:
            at_point(r, [r["x"][0] + (1e-9 if r["x"][0] < 0.8 else -1e-9) * seen[key], *r["x"][1:]])
        seen[key] += 1


def copied_ends(rs):
    """그 unit 에서 시작점이 다른데 돌려준 점이 비트까지 같은 행의 수 (꼭짓점의 행은 빼고) — `twin_rows` 의 마지막 자리와 같은 것을 따로 센다."""
    seen = {}
    for r in (r for r in rs if r["x"] is not None and not cornered(r)):
        seen.setdefault(json.dumps(r["x"]), []).append(r["x_base"])
    return sum(len(v) for v in seen.values() if any(x != v[0] for x in v))


def rebuilt(new, as_it_was=False):
    """2026-12-08 실행의 행과 감시 줄 (규칙 기록 · 뒤의 용량 재측정 포함) 만 넣고 나머지를 지은 기록. new = 2b 가 더하는 칸까지 채움 — 그때는 한 점으로 모인 행을 떼어 놓는다 (as_it_was = 그대로 둔다:
    반경 1.0 의 결과를 반경 0.1 의 것이라고 적은 거짓 기록이 된다)."""
    s, hashes = REAL["STORE_A"], REAL["RUN_A"]["record"]["files"]
    pa = {u: clone(s["phase_a"][u]) for ln in REAL_LINES for u in dict.fromkeys(ln["task_unit"][k] for k in sorted(ln["task_unit"], key=int))}
    if new:
        for r in (r for rs in pa.values() for r in rs):
            r.update(clone(predict(r["x0"], *box_of(r["region"]))), options_received=dict(OPT))
            r.update(x_first=list(r["x_base"]), x_first_note=None)
        for rs in pa.values() if not as_it_was else ():
            apart(rs)
    docs = books(REAL["HEADER"]["units"], {u: d["category"] for u, d in s["not_run"].items()}, pa, clone(REAL_LINES), clone(REAL["RULE_A"]["rules"]),
                 [w["resources"]["p6"] for w in REAL["OPERATION"]["waves"]], BLANK if new else REAL, REAL["END_RECORD"]["deadlines"], hashes, new=new,
                 size=REAL["OPERATION"]["waves"][-1]["resources"]["p6"]["new"] + LINE_BYTES[-1])
    return {"mat": dict(MAT, rec_sha={n: hashes[n] for n in HASHES}, sizes=dict(SIZES), line_bytes=list(LINE_BYTES), after_bytes=AFTER_BYTES, printed=SAID_BEFORE,
                        stderr_bytes=(RUN.parent / "07_phase_a.stderr.log").stat().st_size), **docs}


JOB = {}
CASES = {tag: cases for tag, cases in (
    ("폴더의 사본으로도 보는 것", FOLDER_REFUSE), ("확인 함수를 바로 불러서만 보는 것", DIRECT_REFUSE), ("v4 에서 더한 것", MORE_REFUSE), ("v5 에서 더한 것", V5_REFUSE), ("v6 에서 더한 것", V6_REFUSE), ("정정 기록에서 더한 것", FIXED_REFUSE),
    ("줄인 표 밖의 unit 의 부분 기록 (이은 표 · A2 하나 · 여섯째 wave 의 행 9 하나)", PARTIAL_REFUSE), ("줄인 표 밖의 unit 의 완료 행 (전체 크기 · A2 하나 · 행 3 – 10 하나)", WIDE_REFUSE))}
EVERY = [c for cases in CASES.values() for c in cases]
WHOLE = {**dict.fromkeys(NORMAL, PIN_SMALL), **dict.fromkeys(FULL, PIN)}      # 정상 기록 → 고정값


def pooled(fn, args, size=1):
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        return pool.map(fn, args, chunksize=size)


def wanted_of(name):
    return {"start_match": WAITS[name]} if name in WAITS else {}


def one_normal(name):
    """→ (적을 줄, 결과, 쓴 확인) — 기대한 답 · 실행 요약의 유효 여부 · 이름이 말하는 일이 모두 맞지 않으면 멈춘다."""
    rec, used = (FULL if name in FULL else NORMAL)[name](), set()
    got = judge(rec, WHOLE[name], used=used)
    assert holds(wanted_of(name), got) and rec["RUN_A"]["validity"]["valid"] is (name != "waves_zero" and not name.startswith("invalid_")) and SHOWS[name](seen_in(rec)) is True, (name, show(got))
    return tell(name, got), got, used


def one_case(i):
    case, used = EVERY[i], set()
    rec, pin = build(case)
    got = judge(rec, pin, used=used)
    assert holds(case[1], got), (case[0], case[1], show(got))
    return f"    {case[0]}: {show(got)} [{'기록을 다시 만듦' if case[2] is None else 'STORE_A · ROWS_A' if case[2] in FULL else touched(case, rec, pin)}]", got, used


ON_JOINED = {"last_row_of_a_slow_unit_made_up": H(IN_A_STOP, LATE_NOTE, REST, SPOKEN)}      # 이은 표에서만 확인 하나가 더 걸리는 것 — 돌아온 행이 많아, 지어낸 행 하나의 몫을 여분으로 메우지 못한다


REASONS = (                                                            # 멈춘 wave 의 unit 이 인계 목록에 들 수 있는 까닭 전부 — (이름, 그 글에만 맞는 꼴). reil_c4_monitor.py:57–78 · :280–342 와 reil_c4a_run.py:812–880 의 글이다
    ("작업의 구조 오류", r"^구조 오류: \w+ \((?!worker |ours · stop_rule\))"),      # 여기 없는 까닭은 끝난 unit 을 남길 수 없다: 시작 전 마감 (작업자를 띄우지 않는다) · 디스크 한도 · 규칙 안의
    ("작업자 자신의 예외", r"^구조 오류: \w+ \(worker "),               # 예외 · 다시 보아도 어긋난 비용 표본 (이 셋은 실행이 무효라 인계가 0 이다 — reil_c4a_run.py:1244–1246 · :1316–1318 · :916–918) ·
    ("비용 규칙이 던진 예외", r"^구조 오류: \w+ \(ours · stop_rule\) "),      # 디스크 공백 · 작업자가 본 마감 (앞에서 먼저 걸리는 까닭이 있다) · 값 없는 표본 (표본 함수가 값을 비우지 않는다)
    ("작업자의 비정상 종료", r"^작업자 \d+ 비정상 종료 "),
    ("메모리 표본의 예외", r"^메모리 감시 실패 "),
    ("첫 메모리 표본의 지연", r"^메모리 첫 표본 지연 "),
    ("늦은 메모리 표본", r"^메모리 늦은 성공 표본 "),
    ("메모리 표본의 공백", r"^메모리 공백 "),
    ("메모리 상한", r"^메모리 표본 \d"),
    ("디스크 표본의 예외", r"^디스크 감시 실패 "),
    ("첫 디스크 표본의 지연", r"^디스크 첫 표본 지연 "),
    ("늦은 디스크 표본", r"^디스크 늦은 성공 표본 "),
    ("측정 마감", r"^단계 경계 — .* 진행 중 작업 중단$"),
    ("메모리 표본 뒤의 측정 마감", r"^단계 경계 — .* \(표본 수집 뒤 재검사\)"),
    ("디스크 표본 뒤의 측정 마감", r"^단계 경계 — .* \(디스크 표본 뒤 재검사\)"),
    ("비용의 투영", r"^비용 중단 "),
    ("비용 표본을 판정하다가 난 메모리 오류", r"^비용 표본 형식 오류 — task \d+: 판정 함수 예외 MemoryError: "),
    ("진행 중인 unit 의 900 s", r"^unit \S+ 900 s 초과 \(진행 중\)"),
    ("다 끝난 unit 의 900 s", r"^unit \S+ 900 s 초과 \(완료 하한\)"),
    ("늦게 본 unit 의 900 s", r"^unit \S+ 900 s 미확인 \(완료 관측 지연\)"),
)
UNIT_KIND = (("그 wave 의 첫 unit", lambda v, u: u == v.us[0]), ("그 wave 의 끝 unit", lambda v, u: u == v.us[-1]), ("규칙이 닫은 unit", lambda v, u: u in v.closed), ("A0 의 unit", lambda v, u: "|A0|" in u),
             *((f"{text} 의 unit", lambda v, u, text=key: u.startswith(text)) for text, key in (("J_V", "J_V|"), ("J_D", "J_D|"), ("ρ", "rho|"))))
HALF = (                                                               # '멈춘 wave 의 unit' 을 반만 옮긴 판정기 → 그 wave 에서 거는가. g 중지의 글 · n 몇째 wave · us 그 wave 의 unit · got 그 가운데 인계한 것 ·
    ("첫 wave 에서만", lambda v: v.n == 1 and v.got),                  # closed 그 가운데 규칙이 닫은 것 · done 그 wave 의 행이 모두 끝났는가 · all 인계 목록
    ("첫 wave 는 빼고", lambda v: v.n > 1 and v.got),
    *((f"{text} 만", lambda v, one=one: any(one(v, u) for u in v.got)) for text, one in UNIT_KIND),
    *((f"{text} 은 빼고", lambda v, one=one: any(not one(v, u) for u in v.got)) for text, one in UNIT_KIND),
    ("unit 이 모두 넘어갔을 때만", lambda v: {*v.us} == {*v.got}),
    ("끝나지 않은 행이 있을 때만", lambda v: not v.done and v.got),
    ("행이 모두 끝났을 때만", lambda v: v.done and v.got),
    *((f"까닭이 '{name}' 이면 빼고", lambda v, form=form: not re.search(form, v.g) and v.got) for name, form in REASONS),
    ("인계한 것이 없어도", lambda v: True),
    ("멈춘 실행이면 어느 wave 의 unit 이든", lambda v: v.all),
)


def half_rules(job):
    """등록한 기록 하나 (정상의 이름 · 경우의 번호) → [온전한 규칙이 거는가, 반만 옮긴 것마다 거는가]. 온전한 규칙의 답은 등록한 기대와 같아야 한다."""
    rec, want = (NORMAL[job](), wanted_of(job)) if job in NORMAL else (build(EVERY[job])[0], EVERY[job][1])
    state, rules, seen = {r["task_id"]: r["state"] for r in rows_of(rec)[0]}, iter(rec["RULE_A"]["rules"]), []
    for ln in rec["SUPERVISOR_A"]:
        one = next(rules) if ln["supervise_called"] else None
        if ln.get("global_stop") is not None:
            v = types.SimpleNamespace(g=ln["global_stop"], n=ln["wave"], us=[*ln["units"]], all=rec["RUN_A"]["handoff"]["units"], closed=one["closed_units"], done=all(state[int(t)] == "COMPLETED" for t in ln["task_unit"]))
            v.got = [u for u in v.us if u in v.all]
            seen.append([bool(v.got), *(bool(f(v)) for _, f in HALF)])
    out = [any(col) for col in zip(*seen)] or [False] * (1 + len(HALF))
    assert out[0] is ((9, "rule_record", IN_A_STOP) in want.get("start_match", ())), job
    assert not out[0] or any(sum(bool(re.search(form, ln["global_stop"] or "")) for _, form in REASONS) == 1 for ln in rec["SUPERVISOR_A"] if ln["supervise_called"]), job      # 까닭의 목록에 든 글이고, 하나에만 맞는다
    return out


def on_joined(job):
    """정상 기록 하나 (이름) 나 경우 하나 (번호) 를 이은 표로 지은 것 → 결과. 줄인 표에서와 같은 답 · 같은 확인이어야 한다."""
    name, want = (job, wanted_of(job)) if job in NORMAL else EVERY[job][:2]
    rec, pin = (on_table(JOINED, NORMAL[name]), PIN_JOINED) if job in NORMAL else build(EVERY[job], JOINED)
    got = judge(rec, pin)
    assert holds(ON_JOINED.get(name, want), got), (name, show(got))
    return got


def answers(found):
    """결과들 → "받음 a · 보류 b · 거부 c" (시작점과 옵션 가운데 하나라도 거부면 거부, 아니면 하나라도 보류면 보류)."""
    n = Counter(next((k for k in ("거부", "보류") if any(v[5] == k for v in got.values())), "받음") for got in found)
    return " · ".join(f"{k} {n[k]}" for k in ("받음", "보류", "거부"))


def both_ways(i):
    """앞에서 지난 행과 wave 를 기억하는 빠른 길 (처음 · 두 번째) 과 매번 다시 보는 길이 같은 결과를 내는가 — 까닭과 쓴 확인의 이름까지."""
    global PLAIN
    (rec, pin), got = JOB["tests"][i][1](), []
    for PLAIN in (False, False, True):
        used = set()
        got.append((judge(rec, pin, used=used), used))
    PLAIN = False
    return got[0] == got[1] == got[2]


# 줄인 unit 표 (행 0–2 · 영역 A0 · A1) 의 시험은 모두 지나고 전체 크기의 정상 기록에서만 드러나는 틀린 판정기 — (까닭, 파일, 바꿀 글, 바꾼 글 …)
WRONG = [
    ("A2 행의 예측에 A0 의 상자를 씀", "judge_model_v6", 'boxes = {r: m["box"]["boxes"][k] for r, k in BOX_OF.items()}', 'boxes = {r: m["box"]["boxes"][BOX_OF["A0"] if r == "A2" else k] for r, k in BOX_OF.items()}'),
    ("ρ 의 앞 조건을 볼 때 행 번호를 마지막 글자로 읽음", "judge_model_v6", 'kind, _, row = u.split("|")', 'kind, row = u.split("|")[0], u[-1]'),
    ("인계 목록을 행 번호의 크기로 늘어놓음 (실행기는 글자 차례)", "judge_model_v6", '    ho, broke = compared(end["handoff"], pa)\n', '    ho, broke = compared(end["handoff"], pa)\n    ready.sort(key=lambda u: (u.split("|")[:2], int(u.split("|")[2])))\n'),
    ("중지 뒤의 ρ 인지를 이름의 글자 차례로 가름", "judge_model_v6", "units.index(last) < units.index(u)", "last < u"),
    ("디스크 표본의 간격을 메모리 표본을 재기 시작한 때부터 셈", "loop_v6", 'last, k = x["t_after"], k + 1', 'last, k = x["t_before"], k + 1',
     'since = INF if last is None else x["t_after"] - last', 'since = INF if last is None else x["t_before"] - last'),
    ("긴 wave 의 첫 표본부터 감시가 돌아올 때까지 바깥 단계 실행기가 쓰는 파일을 봐주지 않음", "judge_model_v6", '*whole, ln["t_return"], later)', '*whole, ln["t0"], ln["t0"])'),
]


def wrong_judge(k):
    """틀린 판정기 하나로 작은 시험과 전체 크기의 기록을 모두 돌린다 → (줄인 표에서 깨진 단언의 수, 줄인 표 밖의 부분 기록에서 깨진 단언의 수, 전체 크기에서 거부한 기록)."""
    _, name, *pairs = WRONG[k]
    texts = {n: (Path(__file__).parent / f"{n}.py").read_text(encoding="utf-8").split(MARK_TESTS)[0] for n in ("loop_v6", "judge_model_v6")}
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert texts[name].count(old) == 1, old
        texts[name] = texts[name].replace(old, new)
    loop, space = types.ModuleType("wrong_loop"), {"__name__": "wrong", "__file__": __file__}
    exec(compile(texts["loop_v6"], "wrong_loop", "exec"), loop.__dict__)
    exec(compile(texts["judge_model_v6"], "wrong", "exec"), space)
    space["LOOP"] = loop
    broken = [not holds(want, space["judge"](*make())) for want, make, _ in JOB["tests"]]
    return sum(broken[:JOB["near"]]), sum(broken[JOB["near"]:]), [f"{name} ({got[1]} {got[2]})" for name, make in FULL.items() for got in [space["judge"](make(), PIN)["start_match"]] if got[5] != "받음"]


MARK_TESTS = "# ================================================================ 4. "


def label(k):
    return f"{'시작점' if k[0] == 'start_match' else '옵션'} {k[1]} {k[2]}" + (f" ({k[3]})" if k[3] else "")


def wrap(names, width=5):
    return "\n".join("     " + " · ".join(names[i:i + width]) for i in range(0, len(names), width))


def tell(name, got):
    n = got["start_match"][4] or {}
    return f"  {name}: {show(got)} · " + (n.get("note") or f"대조 {n['checked']:,} (관측 일치 {n['observed']:,} · 미관측 {n['unobserved']} · 부분 기록 {n['partials']}, 그 가운데 미관측 "
                                        f"{n['partials_unobserved']}) · 돌려받지 못함 {n['not_returned']} · 시작 안 함 {n['not_started']}" if n else "세지 못함")


def main():
    gc.disable()                                                        # 순환 참조를 만들지 않는다
    assert set(SHOWS) == set(NORMAL) | set(FULL) and set(WAITS) <= set(NORMAL) and len({c[0] for c in EVERY}) == len(EVERY)
    used, tests = set(), []                                             # 시험의 기록은 들고 있지 않고 쓸 때마다 다시 짓는다 (모두 들고 있으면 작업자까지 12 GiB 를 넘게 쓴다)
    found = pooled(one_normal, NORMAL)
    print(f"A. 정상 기록 {len(NORMAL)} — {answers(got for _, got, _ in found)}. 거부가 없어야 하고, 보류는 `WAITS` 에 적은 것과 걸린 확인까지 같아야 하고, 저마다 제 이름이 말하는 일이 기록에 있어야 한다 "
          f"(앞의 {len(FOLDER_ACCEPT)} 은 폴더 시험에도 쓴다 · invalid_ 와 waves_zero 는 무효인 실행의 앞뒤가 맞는 기록이다)")
    for name, (text, got, some) in zip(NORMAL, found):
        print(text)
        used |= some
        tests.append((wanted_of(name), lambda make=NORMAL[name]: (make(), PIN_SMALL), got))
    found, k = pooled(one_case, range(len(EVERY)), 2), 0
    print(f"B. 참이 아니거나 앞뒤가 어긋난 기록 {len(EVERY)} — {answers(got for _, got, _ in found)}. 적힌 항목만 참이 아니고 답 · 번호 · 이름 (보류는 걸린 확인 전부) 이 맞아야 한다 "
          "([ ] 안은 바꾼 기록 · 파일의 sha256 은 그 뒤에 맞춘다)")
    for tag, cases in CASES.items():
        print(f"  {tag} {len(cases)} — {answers(got for _, got, _ in found[k:k + len(cases)])}")
        for case, (text, got, some) in zip(cases, found[k:k + len(cases)]):
            print(text)
            used |= some
            tests.append((case[1], lambda case=case: build(case), got))
        k += len(cases)
    again = [*NORMAL, *(i for i, case in enumerate(EVERY) if case not in PARTIAL_REFUSE + WIDE_REFUSE)]
    print(f"  이은 표 — wave 일곱인 표 (`JOINED`) 로 다시 지은 정상 기록 {len(NORMAL)} 과 경우 {len(again) - len(NORMAL)}: 답은 모두 줄인 표에서와 같고 ({answers(pooled(on_joined, again, 2))}), 걸린 확인도 {len(ON_JOINED)} 을 빼고 모두 같다. "
          f"확인 하나가 더 걸리는 것 {len(ON_JOINED)}: {' · '.join(ON_JOINED)}")
    whole, n = NORMAL["complete"](), 0
    for name in PARTS:                                                  # 파일이 없거나 (읽지 못하거나) 꼴이 다르다 → 그 파일을 읽는 항목만 받지 않음 · 예외로 끝나지 않음
        for value in (None, {}, [], "글", 0):
            rec = {k: v for k, v in whole.items() if k != name} if value is None else dict(whole, **{name: value})
            got, n = judge(rec), n + 1
            assert all((got[item][5] != "받음") == (name in READS[item][1]) for item in READS), (name, value, got)
            assert type(value) is type(whole[name]) or all(v[5] == "받음" or v[1:4] == (1, "unreadable", name) and v[5] == "거부" for v in got.values()), (name, value, got)
    print(f"  읽지 못하거나 꼴이 다른 파일 {len(PARTS)} × 5 = {n} — 그 파일을 읽는 항목만 받지 않고 (없거나 객체가 아니면 1 unreadable 로 거부) 예외로 끝나지 않는다 "
          f"(옵션 항목이 읽지 않는 것 {' · '.join(p for p in PARTS if p not in READS['options_binding'][1])})")
    got = judge(build(next(c for c in FIXED_REFUSE if c[0] == "processor_time_held_beside_a_wrong_edge"))[0])["start_match"]
    assert (got[5], got[1:4], got[6]) == ("거부", (6, "row_witness", "잔차 · 등급 · 활성 경계"), ((6, "row_type", "프로세서 시간"),)), got
    print(f"  앞에서 보류하고 뒤에서 거부한 기록 (processor_time_held_beside_a_wrong_edge) — 답은 거부 {why(got)} 이고, 앞의 보류 {' · '.join(f'{n} {name} ({where})' for n, name, where in got[6])} 도 결과에 남는다")
    print("  경계를 조금 옮긴 거짓 — 모두 맞춰 고쳐도 받지 않는다")
    true, more = NORMAL["slow_unit_in_a_stopped_wave"](), []
    for by in (0.05, 0.5, 1.0, 5.0, 9.9, 12.0, 60.0):
        lie = ended_sooner(by)
        got = judge(lie, PIN_SMALL)
        assert got["start_match"][5] == "보류" and end_of_the_unit(lie) < LIMIT_S < end_of_the_unit(true)
        more.append(f"{end_of_the_unit(lie):.3f} s → {show({'': got['start_match']}).strip()}")
    print(f"    slow_unit_in_a_stopped_wave — unit 의 마지막 행이 첫 시작에서 {end_of_the_unit(true):.3f} s 에 끝난 것을 한도 안으로: " + " · ".join(more))
    late = NORMAL["invalid_returned_too_late"]()
    end, back = late["END_RECORD"]["deadlines"], late["SUPERVISOR_A"][-1]["t_return"]
    sooner = (0.5, 60.0, 600.0, 6000.0, 26000.0, end["D_clean"] - back - 60.0, end["D_clean"] - back - 0.5)      # 돌아온 바로 뒤 (0.5 s) 까지
    told = [judge(returned_sooner(by), PIN_SMALL)["start_match"] for by in sooner]
    assert all(v[5] == "보류" for v in told)
    print(f"    invalid_returned_too_late — 마지막 wave 가 돌아온 뒤 {end['t_rec0'] - back:.1f} s 에, 정리 마감을 {end['t_rec0'] - end['D_clean']:.3f} s 넘겨 기록을 시작한 실행을 마감 앞에 시작했다고: "
          + " · ".join(f"{by:.1f} s 앞 → 보류 {why(v)}" for by, v in zip(sooner, told)))
    first = next(n for n in range(1, 1281) if judge(output_of_a_run_left(NORMAL["waves_zero"](), n))["start_match"][5] != "받음")      # 한 덩어리의 위쪽 끝 (loop_v6.py 의 `BLOCK_MOST`)
    print(f"    waves_zero — 돌아온 행이 있었는데 wave 를 부른 적이 없다고 적고 산출은 그대로 둔 것: 행 {first - 1} 개 몫까지 받음 (인계는 어차피 0) · {first} 개부터 {show(judge(output_of_a_run_left(NORMAL['waves_zero'](), first)))}")
    print("  멈춘 wave 에서 끝나지 않은 작업을 끝났다고 적은 거짓 — 그 wave 의 unit 을 넘기지 않는 확인 하나에 걸린다. 나머지 확인은 다 지나가게 적을 수 있다")
    true, alone = NORMAL["worker_held_by_one_task_until_a_stop"](), ("start_match", 9, "rule_record", IN_A_STOP)
    for text, change in (("붙들고 있던 작업 하나가 멈추기 60 s 앞에 끝났다고 적은 것", rebooked(let_go(60.0))), ("붙들고 있던 작업과 그 작업자의 남은 작업이 모두 한 바퀴 앞에 끝났고 감시가 그 바퀴에 다 읽었다고 적은 것", all_ended_in_one_round)):
        lie = clone(true)
        change(lie)
        got, without = judge(lie, PIN_SMALL), judge(lie, PIN_SMALL, frozenset({alone}))
        n, ended, calls = ([f(rec) for rec in (true, lie)] for f in (lambda rec: len(rec["RUN_A"]["handoff"]["units"]), lambda rec: sum(r["state"] == "COMPLETED" for r in rows_of(rec)[0]), lambda rec: rec["RULE_A"]["rules"][-1]["n_calls"]))
        assert holds(H(IN_A_STOP), got) and all(v[5] == "받음" for v in without.values()) and n[1] > n[0] and calls[0] == calls[1]
        print(f"    worker_held_by_one_task_until_a_stop — {text}: 지어낸 완료 {ended[1] - ended[0]} · 바퀴 +0 · 인계 {n[0]} → {n[1]} · {show(got)} · 이 확인을 빼면 {show(without)}")
    jobs = [*NORMAL, *(i for i, case in enumerate(EVERY) if any(type(w[0]) is tuple for w in case[1].values()))]      # 시험이 걸린 확인을 끝까지 견주는 기록 — 정상 전부와 보류인 경우
    told = pooled(half_rules, jobs, 4)
    caught = [sum(v[0] is not v[k] for v in told) for k in range(1, 1 + len(HALF))]
    print(f"    그 확인을 반만 옮긴 판정기 {len(HALF)} — 정상 {len(NORMAL)} 과 보류인 경우 {len(jobs) - len(NORMAL)} 가운데 답이 갈리는 기록의 수 (가장 적은 것 {min(caught)}): " + " · ".join(f"{name} {k}" for (name, _), k in zip(HALF, caught)))
    assert min(caught) > 0
    print("  적힌 자리를 모두 서로 맞게 고친 거짓 — 판정기가 가릴 수 없다 (한계 · 1저자 결정 AI1)")
    pair = folder(None, 3, memory, done_first=(32, 32, 32, 31)), NORMAL["complete"]()          # 마지막 wave 에서 작업 하나만 남은 채 멈춘 실행과, 그 작업까지 끝난 실행 — 다른 행은 모두 같다
    rows, units = [{r["task_id"]: r for r in rows_of(rec)[0]} for rec in pair], [len(rec["RUN_A"]["handoff"]["units"]) for rec in pair]
    other, got = [t for t in rows[0] if rows[0][t] != rows[1][t]], [judge(rec, PIN_SMALL) for rec in pair]
    assert pair[0]["SUPERVISOR_A"][-1]["global_stop"] and not pair[1]["SUPERVISOR_A"][-1]["global_stop"] and [rows[k][other[0]]["state"] for k in (0, 1)] == ["STARTED_INTERRUPTED", "COMPLETED"]
    assert len(other) == 1 and units[1] == units[0] + 1 and all(v[5] == "받음" for g in got for v in g.values())
    print(f"    마지막 wave 에서 작업 하나만 남은 채 메모리로 멈춘 실행을, 그 작업까지 끝나 중지 없이 돌아왔다고 통째로 고쳐 적은 것: 지어낸 완료 {len(other)} · 다른 행은 그대로 · 인계 {units[0]} → {units[1]} · {show(got[1])}")
    lie = NORMAL["complete"]()
    on_row(lie, 903, lambda r: r["components"].__setitem__("J_V", 0.9))
    rows = [[r for r in rec["ROWS_A"]["rows"] if r["task_id"] == ID(903)][0] for rec in (NORMAL["complete"](), lie)]
    got = judge(lie, PIN_SMALL)
    assert all(v[5] == "받음" for v in got.values()) and rows[0]["value"] == rows[1]["value"]
    print(f"    complete — ρ 의 값을 정하지 않는 성분 (작업 903 의 J_V) 을 {rows[0]['components']['J_V']} 에서 {rows[1]['components']['J_V']} 로: {show(got)} (ρ 의 값은 {rows[1]['value']} 그대로다). 반경 1.0 의 결과를 섞은 기록은 replay_v6.py 가 본다")
    keys = sorted(used)
    print(f"C. 모형이 나눈 확인 {len(keys)} (시작점 {sum(k[0] == 'start_match' for k in keys)} · 옵션 {sum(k[0] != 'start_match' for k in keys)} · 그 가운데 어긋나면 보류인 것 {sum(k[2:] in HOLD for k in keys)}). "
          "하나씩 뺀 판정기를 무엇이 알아채는지는 field_table_v6.py --checks 가 본다")
    far = {case[0] for case in PARTIAL_REFUSE}                          # 줄인 표가 아니라 이은 표에서 멈춘 실행 — 뒤에 몰아 둔다
    small = sorted(((t, case is not None and case[0] in far) for t, case in zip(tests, [None] * len(NORMAL) + EVERY) if case is None or case[2] not in FULL), key=lambda p: p[1])
    JOB["near"], small = sum(not elsewhere for _, elsewhere in small), [t for t, _ in small]
    JOB["tests"] = small
    same_way = pooled(both_ways, range(len(small)), 4)
    print(f"  앞에서 지난 행과 wave 를 다시 보지 않는 빠른 길과 매번 다시 보는 길 — 같은 결과 {sum(same_way)} / {len(small)} (작은 기록 전부 · 까닭과 쓴 확인의 이름까지)")
    assert all(same_way)
    print("D. 77 unit 전체 크기의 기록과 틀린 판정기 — full_20261208 은 2026-12-08 실행의 행과 감시 줄에 2b 가 더하는 칸을 계산해 채우고 새 봉인의 값으로 지은 것이다 (그 실행의 반경 1.0 에서 한 점으로 모여 돌려준 점이 비트까지 같은 행은 1e-9 씩 떼어 놓았다)")
    for text, got, _ in pooled(one_normal, FULL):
        print(text)
    lie = rebuilt(True, as_it_was=True)
    got, many = judge(lie, PIN), sorted((copied_ends(rs), sum(r["x"] is not None for r in rs)) for rs in lie["STORE_A"]["phase_a"].values())
    print(f"  2026-12-08 의 결과를 한 점으로 모인 행까지 그대로 두고 반경 0.1 의 것이라고 적은 기록: {show(got)} — 시작점이 다른데 돌려준 점이 비트까지 같은 행이 unit {len(many)} 모두에 있다: 적은 곳 {many[0][0]} · 많은 곳 {many[-1][0]}, "
          f"돌아온 행의 {100 * min(n / m for n, m in many):.0f} – {100 * max(n / m for n, m in many):.0f} %")
    assert holds(H("다른 시작점의 같은 점"), got)
    for (why_not, *_), (few, more, full) in zip(WRONG, pooled(wrong_judge, range(len(WRONG)))):
        print(f"  {why_not}: 줄인 표의 시험 {JOB['near']} 가운데 깨진 것 {few} · 줄인 표 밖의 부분 기록 {len(small) - JOB['near']} 가운데 깨진 것 {more} · 전체 크기에서 받지 않은 정상 기록 {' · '.join(full)}")
        assert few == 0 and full
    print("E. 짓는 함수와 실제 기록 — 2026-12-08 실행의 행과 감시 줄만 넣고 지은 것을 원본과 견줌")
    got, real = rebuilt(False), dict(REAL, ROWS_A=load("ROWS_A.json"), SUPERVISOR_A=REAL_LINES)
    same_files = [n for n in PARTS if canon(got[n]) == canon(real[n])]
    print(f"  같은 기록 {len(same_files)} / {len(PARTS)}: {' · '.join(same_files)}")
    assert len(same_files) == len(PARTS)


if __name__ == "__main__":
    main()
