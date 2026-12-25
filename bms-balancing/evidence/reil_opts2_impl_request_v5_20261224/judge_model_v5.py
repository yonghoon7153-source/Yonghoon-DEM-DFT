"""2b 구현 요청서 v5 의 계산 근거 2 — 판정기 규칙의 모형. 구현이 아니다 (판정기 v4 와 시험은 아직 없다).

요청서 v5 §4-7 의 두 항목 (`start_match` · `options_binding`) 을 글자대로 옮긴 작은 판정기로 다섯을 본다.
  A. 정상인 기록을 거부하지 않는가 (드물지만 정상인 중지, 유효하지 않지만 앞뒤가 맞는 기록까지)
  B. 요청서의 거부 경우가 적힌 번호와 이름에서 걸리는가 · 두 창이 v2 – v4 에서 든 반례가 막히는가
  C. 확인을 하나씩 뺀 판정기를 이 경우들이 알아채는가 (칸 표와 사실 표까지 더한 결과는 field_table_v5.py)
  D. 77 unit 전체 크기의 기록 다섯을 거부하지 않는가 — 넷은 가짜 값이고, 하나는 2026-12-08 실행 (행 7,040) 의 값에 2b 가 더하는 칸을 채운 것이다 (한 점으로 모인 행은 떼어 놓음) · 줄인 unit 표가 가리는 '틀린 판정기' 여섯을 이 다섯이 알아채는가 ·
     그 실행의 결과를 그대로 반경 0.1 의 것이라고 적은 기록은 거부하는가
  E. 짓는 함수가 실제 기록과 같은가 — 2026-12-08 실행의 행과 감시 줄만 넣고 나머지를 지어 열다섯 기록과 견준다

v4 와 다른 것: 기록의 시각 · 표본 · tick · 행의 상태 · 멈춘 까닭을 손으로 채우지 않는다. 한 wave 에서 일어난 일만 정하면 loop_v5.py (감시 루프의 글을 옮긴 것) 가 만든다.
기록의 꼴은 2026-12-08 실행 기록에서 가져오고, 값은 가짜로 채운다. 표준 라이브러리만 쓰고 커밋된 파일만 읽는다.
venv · numpy · COBYQA · 시험 · 게이트 · 판정기 v3 를 부르지 않는다.
usage (저장소 뿌리에서): python3 -I -B bms-balancing/evidence/reil_opts2_impl_request_v5_20261224/judge_model_v5.py"""
import ast
import datetime
import functools
import gc
import hashlib
import importlib.util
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


LOOP = sibling("loop_v5")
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
BASIS = {"path": "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md", "opts_path": "docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v5_20261224.md"}      # 구현 기준 둘 (reil_c4a_run.py:104 · 2b 가 더하는 이름)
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
POINTS, ROUNDS = 9, 6                                                  # 최적화기가 늘 먼저 평가하는 점의 수 (cobyqa/models.py:72–84 · :660–677) · 반경이 0.1 에서 1e-06 까지 줄어드는 데 드는 반복의 최소 (framework.py:1081–1112)
KEPT, GAP = Fraction(OPT["feasibility_tol"]), Fraction(1, 10 ** 4)     # 최적화기가 제약을 지켰다고 보는 폭 · 두 어긋남의 간격 (d_P − d_N 의 하한 — 영역 A0 · A1)
SAME_POINT = 1e-9                                                      # 우리가 고른 폭 — 마지막 자리만 다른 두 점의 값이 다를 수 있는 비율 (`told_twice`)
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


# ================================================================ 3. 두 항목 (요청서 v5 §4-7) — need(이름, 자리, 맞는가). 처음 어긋난 번호와 이름이 결과다
class Bad(Exception):
    pass


PASSED = {}                                                            # `Need.once` 의 기억
PLAIN = False                                                          # 참이면 기억을 쓰지 않는다 — 두 길의 결과가 같은지를 자체 점검 C 의 끝이 본다


def print_of(*parts):
    """내용의 지문 — marshal 바이트의 sha256 (형 · 값 · 차례가 모두 같아야 같다). bytes 는 이미 만든 바이트다"""
    return hashlib.sha256(b"".join(v if type(v) is bytes else marshal.dumps(v, 2) for v in parts)).digest()


class Need:
    def __init__(self, item, skip, used):
        self.item, self.skip, self.used, self.n, self.prints = item, skip, used, 1, {}

    def once(self, what, content, look):
        """이 내용이 look() 의 확인을 모두 지난 적이 있으면 다시 보지 않는다. 규칙이 아니라 속도를 위한 것이다 — 어긋난 것은 기억하지 않으므로 까닭은 늘 새로 나온다."""
        key = (what, content, self.skip)
        if PLAIN or key not in PASSED:
            outer, self.used = self.used, set()
            try:
                got = look()
            finally:
                inner, self.used = frozenset(self.used), outer
                outer |= inner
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
        if not ok and key not in self.skip:
            raise Bad(name, where)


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
        need("missing_stop", "", ln["global_stop_returned"] is not None or not (unfinished or ln.get("structural")))
        need("unit_verdict", "이름", isinstance(ln.get("units"), dict) and set(ln["units"]) == set(us))
        for u in us:
            v = ln["units"][u]
            need("unit_verdict", "미완 표시", (v.get("p5") == "INCOMPLETE") == (u in unfinished))
            need("unit_verdict", "행의 시각", u in unfinished or v["p5"] in (p5_told(pa[u], ln["t0"])[0], "UNDETERMINED"))
            need("unit_verdict", "P4", v.get("p4_ok") is (flawed[u] == []))
        need("post_checks", "목록", isinstance(ln["post_checks"], list))
        need("post_checks", "P5", [(f["unit"], f["value"]["item"]) for f in ln["post_checks"] if f["check"] == "P5"]
             == [(u, ln["units"][u]["p5"]) for u in us if ln["units"][u]["p5"] not in ("WITHIN_900", "INCOMPLETE")])
        need("post_checks", "P4", {(f["unit"], f["task_id"]) for f in ln["post_checks"] if f["check"] == "P4"} == {(u, tid) for u in us for tid in flawed[u]})
        why = ln["global_stop"] if called else ln["reason"]
        need("row_reason", "", all(r.get("interrupt_reason") == why for u in us for r in pa[u] if r["state"] != "COMPLETED"))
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
            need("partial_type", "수와 경고", partial_counts(q))
            need("partial_type", "돌려받은 칸", partial_given(q, boxes[task[tid]["region"]]))
            rate += [warnings_a_call(q, q.get("error") or q["stop_error"])] if "warnings" in q and q["n_eval"] else []      # 끊긴 평가는 먼저 적어 둔 오류의 것이다
            need("partial_type", "경고와 평가 수", one_rate(rate))
            need("partial_type", "시작한 때", type(q["t_start"]) is float and r["t_start_rel"] <= q["t_start"] - ln["t0"] and q["t_start"] <= e["t"])
            need("entry_form", "작업의 사건", event_ok(e))
            times[tid] = times.get(tid, 0) + 1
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
    need.once("twin_rows", print_of(*(need.prints[id(r)] for r in row.values())), lambda: twin_rows(need, pa, task))
    # 8. 인계와 셈
    need.at(8)
    verdict = {u: v for ln in ls for u, v in ln["units"].items()}
    ready = sorted(u for u in order if all(r["state"] == "COMPLETED" for r in pa[u]) and verdict[u].get("p4_ok") is True and verdict[u]["p5"] == "WITHIN_900")
    ho = end["handoff"]
    need("handoff_list", "인계", ho["units"] == (ready if end["validity"]["valid"] is True else []))
    need("handoff_list", "뺀 것", set(ho["excluded"]) == set(order) - set(ho["units"]))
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
    need("row_result", "재평가의 오류", same(r, "reeval_error", None))      # 다시 계산하는 점은 최적화기가 이미 값을 얻은 그 점이다 (cobyqa/problem.py:806 · main.py:1471 · reil_c4_h.py:781 · :828)
    need("row_result", "목적함수의 조각", e or (r["components"] is None) == (x["objective"] != "rho"))
    need("row_result", "끝난 까닭", e or ended_ok(r))
    need("row_result", "칸의 이름", set(r) - {"label_error"} == FINISHED and ("label_error" not in r or not e and r["n_out_PE"] == r["n_out_NE"] == "미확인"))
    need("row_result", "두 번 적힌 수", e or same(r, "nfev", r["n_eval"]) and told_twice(r, boxes[x["region"]]))
    need("row_type", "수와 점", numbers_ok(r, e, boxes[x["region"]]))
    need("row_type", "오류의 꼴", all(r.get(k) is None or fault_ok(r[k], stage) for k, stage in (("error", "optimize"), ("label_error", "label"))))
    need("row_type", "경고의 수", warned(r))
    need("row_witness", "잔차 · 등급 · 활성 경계", e or eq([r["residuals"], r["feasibility_class"], r["active"]],
                                                  residuals_of(tuple(r["x"]), *map(tuple, boxes[x["region"]]), x["region"] != "A2")))
    need("row_witness", "증인", r.get("witness") == ("invalid:SOLVER_ERROR" if e else witness_of(r)))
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
    need(tag + "no_call_error", "", not called_by(r["stop_error" if partial else "error"]))
    # 최적화기를 부르는 동안의 경고는 평가에서 난다 (reil_c4_h.py:836–850) — 평가 없이 날 수 있는 것은 모르는 옵션의 경고뿐이고, 그것은 옵션 항목이 거부한다
    need(tag + "no_call_warnings", "", r.get("warnings_n_total", 0) <= sum(UNKNOWN_OPTION in k for k in r.get("warnings", ())))
    return False


def twin_rows(need, pa, task):
    """7 — 여러 행이 함께 적은 같은 사실. 최적화기가 처음 평가하는 아홉 점은 시작점 · 상자 · 반경으로만 정해지고 (cobyqa/models.py:33–91 · :660–677) util 은 그 점과 자료 행만 보므로 (reil_c4_h.py:712–723),
    자료 행 · 상자 · run 이 같은 J_V · J_D · ρ 의 행은 처음 아홉 평가를 함께 한다 — 그 사이에서 난 오류도 함께 겪는다. `fun` 을 부르기 전에 난 오류는 영역과 run 만 본다. 돌려준 점이 비트까지 같으면
    다시 계산한 값과 라벨도 같다."""
    fell, passed, silent, called, told, ends, same_end = {}, {}, {}, set(), {}, {}, Counter()
    for u, rs in pa.items():
        kind, region, row = u.split("|")
        for r in (r for r in rs if r["state"] != "NOT_STARTED"):
            run, whole, q = task[r["task_id"]]["run_id"], r["state"] == "COMPLETED", r.get("structural_partial", {})
            n = r["n_eval"] if whole else max(q.get("n_eval", 0), int(re.search("[0-9]+", r["n_eval_observed"])[0]))
            e, returned = (r if whole else q).get("error"), r["termination"] != "solver_error" if whole else q.get("x") is not None      # 부분 기록도 최적화기의 오류를 먼저 적었을 수 있다
            if e and n == 0:
                silent.setdefault((region, run), []).append(e)
            elif n:
                called.add((region, run))
            if kind != "J_Vs":                                        # 끝점 관문이 막는 목적함수 — 평가가 다르다 (reil_c4_h.py:547)
                at = row, BOX_OF[region], run
                passed[at] = max(passed.get(at, 0), POINTS if returned else n if e and not called_by(e) else n - 0.5)      # 지나온 자리 — n 째를 하던 중이면 그것을 시작한 자리까지다
                if e and n and (n < POINTS or n == POINTS and called_by(e)):      # 아홉째를 마친 뒤 최적화기 자신이 낸 오류만은 함께 겪지 않는다 — 그때부터는 목적함수의 값을 본다
                    fell.setdefault(at, []).append([n + (not called_by(e)) / 2, e])         # 평가 안에서 난 것은 n, 평가를 n 번 마친 뒤 (다음 것을 시작하기 전) 에 난 것은 n + 1/2
            if whole and returned:
                if not cornered(r):
                    ends.setdefault((u, marshal.dumps(r["x"], 2)), []).append(tuple(r["x_base"]))
                for k, v in {**(r["components"] if kind == "rho" else {kind: r["value"]}), "라벨": [r["n_out_PE"], r["n_out_NE"], r.get("label_error")]}.items():
                    told.setdefault((row, marshal.dumps(r["x"], 2), k), []).append(v)
    need("twin_rows", "처음 아홉 평가", all(passed[at] < v[0][0] and all(eq(w, v[0]) for w in v[1:]) for at, v in fell.items()))
    need("twin_rows", "불리지 않음", not called & set(silent) and all(eq(w, v[0]) for v in silent.values() for w in v[1:]))
    need("twin_rows", "같은 점의 값", all(eq(w, v[0]) for v in told.values() for w in v[1:]))
    # 반경이 1.0 이면 여러 시작점이 한 점으로 모여 돌려준 점도 비트까지 같다 (2026-12-08 에는 unit 마다 돌아온 행의 79 – 93 %). 시작점이 서로 다르면 그럴 까닭이 없다
    for (u, _), v in ends.items():
        same_end[u] += len(v) if len(set(v)) > 1 else 0
    need("twin_rows", "다른 시작점의 같은 점", all(n < SAME_ENDS for n in same_end.values()))


def cornered(r):
    """돌려준 점이 꼭짓점인가 — 상자의 끝과 간격 제약이 네 좌표를 모두 정하는 점에는 어디서 떠나도 비트까지 같은 자리에 닿는다."""
    return len(r["active"]["bounds"]) + bool(r["active"]["g"]) >= 4


def called_by(e):
    """그 오류가 나려면 `fun` 이 불렸어야 하는가 — util 은 `fun` 과 재평가 · 라벨에서만 불리고, 재평가와 라벨은 최적화기가 돌아온 뒤이며 (평가 없이는 돌아오지 않는다 —
    cobyqa/problem.py:1214), 추적 줄에 `fun` 이 있으면 그 안에서 난 것이다. 거꾸로는 말하지 않는다: 최적화기 자신의 오류는 불린 뒤에도 난다 (reil_c4_h.py:655–676 · :823–846)."""
    return e["origin"] == "util" or e["stage"] in ("reeval", "label") or any(t.startswith("reil_c4_h.py:") and t.endswith(":fun") for t in e["traceback"])


def numbers_ok(r, error, box):
    """행을 만드는 코드가 형과 범위를 정해 적는 칸 (reil_c4_h.py:726 · :807–878) — 값은 최적화기와 시계가 주므로 이 기록만으로는 알 수 없다. 목적함수의 값은 제곱근이거나
    제곱근 둘의 비 가운데 큰 것이라 음수가 없다 (:468–480)."""
    if not (type(r["cpu"]) is float and r["cpu"] >= 0 and type(r["n_nonfinite"]) is int and 0 <= r["n_nonfinite"] <= r["n_eval"]):
        return False
    # 계산은 한 가닥으로 하므로 (reil_c4a_launch.py:377–378 · reil_c4a_run.py:2031) 프로세서를 쓴 시간이 걸린 시간보다 길 수 없다 (reil_c4_h.py:814 · :877 · 두 시계의 어긋남과 통지를 보내는 가닥의 몫으로 1 s 를 봐준다)
    if num(r["t_start"]) and num(r["t_end"]) and r["cpu"] > r["t_end"] - r["t_start"] + LOOP.SOON:
        return False
    return error or (returned_ok(r, box) and all(type(v) is float and not v < 0 for v in (r["value"], *(r["components"] or {}).values()))
                     and (r["components"] is None or sorted(r["components"]) == ["J_D", "J_V"]) and all(r[k] == "미확인" or type(r[k]) is int and r[k] >= 0 for k in ("n_out_PE", "n_out_NE")))


def ended_ok(r):
    """돌아온 까닭 — 상태 번호 · 글 · 종류가 하나로 정해진다. 예산으로 끝났으면 그 예산을 다 썼고, '수렴' 이면 반경이 다 줄 만큼 반복했으며 값이 유한하고 간격 제약을 지켰다 (reil_c5_pilot.py:187 ·
    cobyqa/main.py:1441–1470)."""
    s = r["status"]
    return (type(s) is int and (r["termination"], r["message"]) == ENDED.get(s) and (s != 0 or shrunk(r) and num(r["fun"]) and over_by(r) <= 2 * KEPT) and (s != 5 or same(r, "nfev", MAXFEV))
            and (s != 6 or same(r, "nit", MAXITER)))


def odd_end(q):
    """분류하지 못한 끝 (`unclassified`) — 최적화기의 선형 계산이 실패했거나, 반경은 다 줄었는데 돌려줄 점의 값이 유한하지 않거나 그 점이 간격 제약을 어겼다. 나머지 끝은 모두 분류된다
    (reil_c5_pilot.py:187 · cobyqa/main.py:1441–1470). 어긴 만큼은 최적화기가 축척한 좌표에서 재므로 위아래로 절반과 두 배까지 봐준다."""
    return eq([q["status"], q["message"]], NO_SOLUTION) or eq([q["status"], q["message"]], [0, ENDED[0][1]]) and shrunk(q) and (not num(q["fun"]) or over_by(q) >= KEPT / 2)


def told_twice(r, box):
    """최적화기가 적은 값 (`fun`) 과 그 점을 다시 계산한 값 (`value`) — 같은 점의 같은 계산이라 비트까지 같다. 다만 축척을 되돌린 아래 끝이 상자의 끝과 마지막 자리에서 다른 좌표가 넷 있고
    (A0 의 m_P · d_P, A1 · A2 의 m_P · m_N), 돌려준 점이 거기에 있으면 평가한 점은 상자의 끝 자신이었을 수 있다 (cobyqa/problem.py:736–737 · :806 · :1146–1148)."""
    edge = any(v == 0.5 * (b + a) - 0.5 * (b - a) != a for v, a, b in zip(r["x"], *box))
    return eq(r["fun"], r["value"]) or edge and num(r["fun"]) and num(r["value"]) and abs(r["fun"] - r["value"]) <= SAME_POINT * r["value"]


def shrunk(r):
    return type(r["nit"]) is int and r["nit"] >= ROUNDS


def over_by(r):
    """돌려준 점이 간격 제약을 어긴 만큼 (제약이 없는 영역이면 0) — 유한하지 않은 점은 `returned_ok` 가 거부한다."""
    return max(GAP - Fraction(r["x"][2]) + Fraction(r["x"][3]), Fraction(0)) if r["region"] != "A2" and all(map(num, r["x"][2:])) else Fraction(0)


def returned_ok(r, box):
    """최적화기가 돌려준 점과 수 — 형 · 범위, 그리고 서로 정해지는 것: 점은 늘 상자로 되돌린 것이고 (cobyqa/problem.py:1130–1148), 평가 수는 하나이며 처음의 아홉에 반복마다 많아야 둘을 더한 것이고
    (models.py:660–677 · main.py:650 · :683 · :840), 돌려준 값은 평가한 값 가운데 하나라 음수가 없고 유한하지 않으면 그런 평가가 있었다 (reil_c4_h.py:829 · :853)."""
    return (all(type(v) is float for v in (r["fun"], *r["x"])) and not r["fun"] < 0 and len(r["x"]) == 4 and all(a <= v <= b for v, a, b in zip(r["x"], *box))
            and type(r["nit"]) is int and 0 <= r["nit"] <= MAXITER and same(r, "nfev", r["n_eval"]) and POINTS <= r["nfev"] <= POINTS + 2 * r["nit"]
            and (r["n_nonfinite"] < r["n_eval"] if num(r["fun"]) else r["n_nonfinite"] > 0))


def own_kind(e):
    """돌려받은 바로 뒤에 우리 코드가 스스로 세우는 두 중지 가운데 무엇인가 — 아니면 None."""
    return e["type"] if (e["stage"], e["origin"]) == ("optimize", "optimizer") and e["type"] in OWN_STOPS else None


def trace_ok(places, own=False):
    """오류가 지나온 자리 — `파일:줄:함수` 가 하나에서 여섯까지다 (reil_c4_h.py:655–676). 우리가 세우는 두 중지 (own) 의 글은 다른 칸에서 정해진다 (`own_stop`)."""
    return type(places) is list and len(places) <= 6 and all(type(t) is str for t in places) and (own or places != [] and all(re.fullmatch(r"[^:/]+:(\d+|None):[^:]+", t) for t in places))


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
    """전체 중지로 가지 않은 오류 하나 — 종류와 단계가 정해져 있고, 라벨의 것은 그들 코드에서 난 것뿐이다 (reil_c4_h.py:672–676)."""
    return (set(v) == FAULT and [v["kind"], v["stage"]] == ["local", stage] and v["origin"] in ("util", "optimizer")[:2 if stage == "optimize" else 1]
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
    whole = q["n_eval"] - q["n_nonfinite"] - cut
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
    return returned_ok(q, box) and (own is not None and odd_end(q) if odd else own != "UnclassifiedTermination" and ended_ok(q))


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
    """완료 행 하나의 구조적 오류의 글 (reil_c4a_run.py:1327) — 계획과 다른 신원은 5 가 먼저 거부하므로 여기서는 나오지 않는다."""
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
        if not called:
            need("stop_text", "남은 시간", why == f"단계 경계 — 남은 측정 시간 {ln['remaining']:.3f} s ≤ 60 s — wave {k} 를 시작하지 않는다 (D_meas {rec['END_RECORD']['deadlines']['D_meas']:.3f})")
            continue
        g, lim, p6, one = ln["global_stop"], ln["limits"], o["resources"]["p6"], w["stop_rule"]
        need("operation_copy", "waves.global_stop_supervise", same(o, "global_stop_supervise", g))
        need("line_limits", "감시 줄", eq(lim, dict(LIMITS, measure=ln["remaining"])) and ln["deadline_rel"] == (t0 + lim["measure"]) - t0)
        need("resources_copy", "표본의 요약", eq(o["resources"], resources_of(ln["samples"], p6)))
        need("resources_copy", "표본의 형", all(x["value"] is None or type(x["value"]) is int for x in ln["samples"]["rss"])
             and all(x["value"] is None or [type(v) for v in x["value"]] == [int, int] for x in ln["samples"]["disk"]))
        need("post_items", "", eq(fails, post_told(ln, p6, us, pa, p5)))
        need("stop_text", "감시", stop_shown(ln, one["ticks"]))
        need("stop_text", "멈춘 뒤에 돌아옴", t0 + ln["t_stop"] <= ln["t_return"])
        need("stop_text", "중단 행의 지난 시간", all(abs(ln["t_stop"] - r["t_start_rel"] - r["elapsed_s"]) <= 1e-6 for u in us for r in pa[u] if r["state"] == "STARTED_INTERRUPTED"))
        if g is None and fails:
            need("stop_text", "사후 검사", why == first_fail(fails, k))
        # 비용 규칙 자신의 기록 — 규칙이 낸 중지는 글의 머리로 안다
        kind, par, ticks = next((v for head, v in RULE_HEADS.items() if str(g).startswith(head)), None), one["params"], one["ticks"]
        need("rule_record", "params", eq([par[key] for key in ("n_tasks", "units", "deadline_rel", "unit_limit_s", "n_workers")], [ln["n_tasks"], us, ln["remaining"], LIMIT_S, 4]))
        need("rule_record", "설명 글", len(par) == 10 and eq([par["rules"], par["tick_fields"]], [LOOP.RULE_TEXT, list(LOOP.TICK_FIELDS)]))
        need("rule_record", "stop", same(one, "stop", g if kind else None))
        need("rule_record", "ticks", one["n_calls"] == len(ticks) and [v[-1] for v in ticks if v[-1] is not None] == ([kind] if kind else []))
        need("rule_record", "unit_reasons", (g in one["unit_reasons"].values()) == (kind == "unit") and (kind is not None or one["unit_reasons"] == {}))
        need("rule_record", "errors", one["errors"] == ([g] if kind == "error" else []))
        need("rule_record", "까닭의 글", rule_says(kind, one, t0, pa))
        need("rule_record", "closed_units", set(one["closed_units"]) == set(one["closed_at"]) and all(
            p5[u][0] == "UNDETERMINED" or p5[u][0] == "WITHIN_900" and p5[u][1]["last_end_rel"] <= one["closed_at"][u] <= p5[u][1]["first_start_rel"] + LIMIT_S
            for u in one["closed_units"]))


def stop_shown(ln, ticks=()):
    """감시가 멈춘 까닭의 글이 같은 줄의 표본 · 시각 · 종료 코드와 맞는가 (reil_c4_monitor.py:57 · :237). 한도를 넘은 표본이 있으면 그것이 마지막 표본이고 까닭은 그 글이다.
    표본을 하나 넘길 때마다, 또 중지 없이 끝나기 바로 앞에 두 감시기의 공백을 다시 본다 (:314 · :333 · :341) — 그때 한도를 넘어 있었으면 공백을 확인한 글로 멈춘다. ticks = 그 wave 의 규칙 기록의 tick."""
    g, lim, valid = ln["global_stop"], ln["limits"], {"메모리": None, "디스크": None}      # 유효 표본이 아직 없음 (None) 은 0.0 초의 표본과 다르다
    top, half = {"메모리": lim["rss_gap"], "디스크": lim["disk_gap"]}, 0.005 + 1e-9      # 글의 공백은 소수 둘째 자리까지다
    order = sorted(((x, name) for name, key in (("메모리", "rss"), ("디스크", "disk")) for x in ln["samples"][key]), key=lambda v: v[0]["t_before"])

    def silent(at):
        """그때 공백이 한도를 넘어 있던 감시기가 있는가."""
        return any(t is not None and at - t > top[name] for name, t in valid.items())
    for i, (x, name) in enumerate(order):
        v, gap, now, told = x["value"], x["gap_since_valid"], x["t_after"], None
        if x["latency"] != now - x["t_before"] or now > ln["t_stop"] or not (gap == now - valid[name] if valid[name] is not None else x["latency"] <= gap <= now):
            return False                                              # 공백은 앞의 유효 표본부터, 그것이 없으면 감시를 시작한 때부터 잰다
        if x["error"] is not None:
            told = f"{name} 감시 실패 (표본 예외): {x['error']}"
        elif gap > top[name]:
            told = f"{name} {'첫 표본 지연' if valid[name] is None else '표본 없음' if v is None else '늦은 성공 표본'} — 마지막 유효 표본 뒤 {gap:.2f} s > {float(top[name])} s"
        elif v is not None:                                           # 값이 있는 제때의 표본만 공백의 기준을 옮긴다
            valid[name] = now
            if name == "메모리" and v > lim["rss"]:
                told = f"메모리 표본 {v} B > 상한 {lim['rss']} B"
            if name == "디스크" and (v[0] > lim["disk_new"] or v[1] < lim["disk_free"]):
                told = f"디스크 표본: 새 산출 {v[0]} B (상한 {lim['disk_new']}) · 여유 {v[1]} B (하한 {lim['disk_free']})"
        if told:
            return i + 1 == len(order) and g == told
        if i + 1 < len(order) and silent(now):
            return False
    if any(e.get("stage") == "stop_rule" for e in ln["structural"]) and not (g or "").startswith("구조 오류: "):
        return False                                                  # 비용 규칙의 구조 사건은 바로 그 까닭으로 멈춘다 (reil_c4_monitor.py:224 · :315)
    gone, last = {**ln["worker_end"], **ln["worker_deadline"]}, max([x["t_after"] for x, _ in order[-1:]] + [t[0] for t in ticks[-1:] if t[0] is not None], default=0.0)
    late = re.fullmatch(r"(메모리|디스크) 공백 \(확인 · 표본 아님\) — 마지막 유효 표본 뒤 ([0-9.]+) s > ([0-9.]+) s", g or "")
    if late:                                                          # 확인한 때는 적히지 않는다 — 마지막으로 적힌 때와 멈춘 때의 사이다. 메모리를 먼저 본다 (:255)
        told, since = float(late[2]), valid[late[1]] or 0.0
        return late[3] == str(float(top[late[1]])) and max(top[late[1]], last - since) - half <= told <= ln["t_stop"] - since + half and (
            late[1] == "메모리" or since + told - (valid["메모리"] or 0.0) <= top["메모리"] + half)
    edge = next((k for k in LOOP.EDGES if g == LOOP.edge_text(lim["measure"], k)), None)
    if order and silent(order[-1][0]["t_after"]) and edge not in ("메모리 표본 뒤", "디스크 표본 뒤"):      # 표본 바로 뒤에는 마감을 공백보다 먼저 본다 (:311 · :330)
        return False
    if g is None:
        return len(gone) == 4 and not silent(last)
    if edge:
        return ln["t_stop"] >= ln["deadline_rel"] and (edge != "작업자가 봄" or bool(ln["worker_deadline"]) and len(gone) == 4)
    if g.startswith("작업자 "):
        return g in [LOOP.dead_text(w, code) for w, code in ln["exitcodes"].items() if code is not None and w not in gone]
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
    if any(text not in unit_texts(u, pa[u], ended[u], now, tick[6], par["wave_id"]) for u, text in said.items()):
        return False
    if kind == "cost":
        return stop == LOOP.cost_text(tick, par)
    if kind == "unit":
        return stop == next(said[u] for u in par["units"] if u in said)
    wrong = sorted((r["task_id"], why) for rs in ended.values() for r in rs for word, why in [LOOP.sample_of(r)] if word == "형식 오류")
    return stop in [LOOP.format_text(tid, why, tick[4], par["wave_id"]) for i, (tid, why) in enumerate(wrong) if len(wrong) - i >= tick[4]]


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
    bad = {u: {r["task_id"] for r in pa[u] if r["state"] == "COMPLETED" and not row_ok(r, t0[u])[1]} for u in order}
    need("integrity_copy", "STORE_A", same(s, "row_integrity", ri))
    need("integrity_copy", "units", eq({u: {k: v for k, v in d.items() if k != "structural"} for u, d in ri["units"].items()}, {
        u: {"integrity_ok": not bad[u], "n_rows": 128, "n_planned": 128, "start": count[u],
            "legit_incomplete": [r["task_id"] for r in pa[u] if r["state"] != "COMPLETED"]} for u in order}))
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
    # 자료를 읽어 만든 것 — 모형 열하나와 반쪽 전지의 지문, P0 와 견준 수. 입력 파일과 읽는 코드가 같으므로 앞선 실행의 것과 같다 (지문 열둘은 2026-11-06 과 2026-12-08 이 서로 같다)
    need("header_copy", "읽은 자료", len(DATA_SEEN) == 2 and all(same(h, k, v) for k, v in DATA_SEEN.items()))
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
    need("deadline_copy", "준비의 끝", 0 <= dl["t_run0"] - dl["t_a0"] - h["prepare_elapsed_s"] <= LOOP.SOON)      # HEADER 를 만들고 바로 실행을 시작한다 (reil_c4a_run.py:1798 · :1952)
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
    for u, got in end["handoff"]["excluded"].items():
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
    for k, v in (("validity", val), ("handoff", ho), ("store_publish", end["store_publish"])):
        need("run_a_copy", k, same(a, k, v))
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
    # launcher 가 사전 대조에 쓴 만큼만 줄어 있어 실행기 자신의 한도 넷의 합보다 짧지 않다 (reil_c4a_launch.py:764–775 · :1104)
    life, wait, top = rows["final_snapshot"] - dl["t_a0"], child["wait_s"], child["timeout_s"]
    stuck = any(ln["supervise_called"] and ln["owned_alive_after"] for ln in ls)      # 끝내지 못한 작업자는 실행기가 끝나는 것도 늦추고, launcher 가 잰 메모리에도 들지 않는다
    need("launcher_copy", "기다린 시간", type(wait) is type(top) is float and sum(TIMES[k] for k in ("prep", "measure", "clean", "record")) <= top <= TIMES["child_wait"]
         and (wait >= top - 0.001 if child["timed_out"] is True else wait >= life - 0.001 and (stuck or wait <= life + LEFT_OVER_S)))
    # 메모리 표본은 실행기와 작업자 넷의 합이고, launcher 는 그 가운데 가장 컸던 하나를 끝에 잰다 (reil_c4_monitor.py:133 · :303 · reil_c4a_launch.py:1143)
    most = max((x["value"] for ln in ls if ln["supervise_called"] for x in ln["samples"]["rss"] if x["value"] is not None), default=0)
    need("launcher_copy", "메모리", type(meta["child_maxrss_kib"]) is int and (stuck or most <= 5 * 1024 * meta["child_maxrss_kib"] + LEFT_OVER_B))
    need("launcher_copy", "사후 대조", post["ok"] is (post["problems"] == []) and eq(meta["first_error"], (meta["errors"] or [None])[0]))
    need("launcher_copy", "용량 확인", same(c4, "limit", LIMITS["disk_new"]) and type(c4["bytes"]) is int and c4["ok"] is (c4["bytes"] <= c4["limit"] and c4["errors"] == []))
    need("launcher_copy", "인계 허용", meta["stage"]["complete"] is all(v is True for v in terms.values()) and meta["handoff_allowed"] is meta["stage"]["complete"])
    # launcher 는 자식을 띄우기 앞에서부터 잰다 — 실행기가 정말 끝난 때는 t_a0 + wait_s 보다 늦을 수 없고 정리 마감을 넘겨 돌아온 실행은 그것이 마감을 넘는다 (reil_c4a_launch.py:754–771)
    need("launcher_copy", "정리 마감", not (meta["handoff_allowed"] and a["handoff"]["units"]) or dl["t_a0"] + wait <= dl["D_clean"])


def relations(rec, need, per_wave):
    """13 — 감시 루프와 비용 규칙의 코드 때문에 성립하는 관계 (loop_v5.py 의 `RELATIONS` — 기록을 짓는 쪽도 이 목록으로 스스로를 본다). 스물셋은 어떤 실행에서도 성립하고, 여섯에는 우리가 고른
    것이 들어 있다. 부르지 않은 wave 에는 볼 것이 없다."""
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
    need("output_size", "줄지 않음", all(v[0] >= 0 for v in told) and ends[-2][0] >= err["bytes"])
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
    # 승인 절에는 bms-balancing 에서 센 자리가 적힌다. 실행기는 두 글이 아니라 두 글이 가리키는 파일을 견준다 — 같은 자리를 달리 적은 글은 여기서도 같다 (reil_c4a_launch.py:585)
    need("argv_copy", "승인한 요청서의 자리", os.path.normpath(cwd + "/" + ap["approval"]["execution_request"]["path"]) == os.path.normpath(arg["--execution-request"]))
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
    """→ {항목: (참 / 거짓, 번호, 이름, 자리, 세는 수)}. 항목마다 읽는 파일만 넘긴다. 확인 도중의 예외도 그 번호의 거짓이다."""
    out, used = {}, set() if used is None else used
    for item in items:
        need, (f, files), OKS[0] = Need(item, skip, used), READS[item], {}
        try:
            out[item] = (True, None, None, None, f({k: rec[k] for k in files}, pin, need))
        except Bad as e:
            out[item] = (False, need.n, *e.args, None)
        except Exception as e:  # noqa: BLE001 — 어떤 꼴의 기록에서도 판정기는 예외로 끝나지 않는다
            out[item] = (False, need.n, "unreadable", type(e).__name__, None)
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


def over_the_gap(r):
    """평가 수를 다 쓰고도 두 어긋남의 간격 제약 (d_P − d_N ≥ 1e-4 — 영역 A0 · A1) 을 지키는 점을 찾지 못한 행. 상자는 최적화기가 늘 지키고, 제약을 어긴 채로는 '수렴' 이 되지 않는다
    (cobyqa/problem.py:182–203 · main.py:1446–1450) — 그래서 돌려준 점이 증인이 되지 못하는 꼴은 이것뿐이다."""
    out_of_budget(r)
    low = box_of(r["region"])[0][2]
    at_point(r, [*r["x"][:2], low, low + 0.25])
    r["witness"] = "invalid:INFEASIBLE_RETURN"


# 구조 오류 하나 — 지나온 자리 (traceback) 는 단계와 평가 수에서 정해지므로 `came_by` 가 적는다
STOP_ERROR = {"kind": "structural", "origin": "ours", "stage": "optimize", "type": "MemoryError", "message": "합성", "traceback": []}
WORKER_EVENT = {"task_id": None, "kind": "structural", "origin": "worker", "type": "RuntimeError", "message": "합성"}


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
        if error["type"] == "UnclassifiedTermination":               # 반경이 다 줄었는데 돌려준 점이 간격 제약을 지키지 못한 꼴
            q.update(termination="unclassified", x=[*q["x"][:2], q["x"][2], q["x"][2] + 0.25])
    if error["type"] in OWN_STOPS:
        q["stop_error"].update(zip(("message", "traceback"), own_stop(q, error["type"])))
    if n_eval == 0:
        q.update(x_first=None, x_first_note=NO_CALL)
    return q


# ---------------------------------------------------------------- 한 wave 에서 일어난 일 — 까닭의 글 · 표본 · tick · 시각은 적지 않는다. loop_v5.py 가 만든다
# 함수마다 그 wave 의 사정 (`Scene`) 을 받아 원인만 돌려준다. at = 네 작업자가 다음 작업을 하고 있는 때 (절대 시각) · busy = {작업자: 그 작업}
def nothing_else(s):
    """네 작업이 끝나지 않는 것뿐 — 남은 시간이 짧으면 (`rest`) 측정 마감에, 아니면 900 s 에 멈춘다."""
    return {}


def after(at, value):
    """그 시각부터 표본 (또는 규칙) 이 이 값을 돌려준다."""
    return lambda k, now: value if now >= at else None


def memory(s):
    return {"rss": after(s.at - s.t0, (LIMITS["rss"] + 4096, 0.00031, None))}


def broken_queue(s):
    """멈추면서 강제로 끝낸 작업자가 쓰다 만 글이 큐에 남아, 감시가 큐를 끝까지 비우지 못했다 (reil_c4_monitor.py:264–272)."""
    return dict(memory(s), garbled=True)


def late_sample(s):
    return {"rss": after(s.at - s.t0, (880000000, 5.3172, None))}


def failed_sample(s):
    return {"rss": after(s.at - s.t0, (None, 0.00031, "PermissionError: 합성"))}


def slow_disk(s):
    """디스크 표본 하나가 5 s 를 넘게 걸림 — 그 표본은 제때의 것이지만 (한도 15 s) 그동안 메모리 표본이 비었다."""
    return {"disk": after(s.at - s.t0, (LOOP.AS_IT_IS, 5.3172, None))}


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
    return {"died": {1: (s.t0 + 2.0, -9)}}


def rule_raised(s):
    return {"rule": after(s.at - s.t0, ("raise", "ValueError", "합성"))}


def rule_error(s):
    return {"rule": after(s.at - s.t0, ("error", "ValueError", "합성"))}


def slow_evaluations(s):
    """평가 하나가 0.5 s 넘게 걸림 — 적격 표본 여덟이 모이면 투영이 남은 시간을 넘는다."""
    return {"wall": lambda x: 75.0 + 5.0 * LOOP.wobble(x["task_id"])}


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


def seen_too_late(s):
    """마지막 작업이 900 s 안에 끝났지만 그 통지를 900 s 뒤에 받는다."""
    return last_task_ends(s, -0.0113, 0.0113 + half_a_tick(s))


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
        self.at = max(ms[-1][0] for ms, _, _ in sent.values()) + 0.2 + 0.1 * LOOP.wobble(k, len(tasks))
        self.begins = {m[2]: m[3]["t"] - t0 for ms, _, _ in sent.values() for m in ms if m[1] == "start"}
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


def folder(hide=None, stop_wave=None, stop=nothing_else, partials=(), done_first=5, afterwards=False, uncalled=False, tweak=None, units=SMALL, rest=None, happens=None,
           wall=pace, changed=(), dl=None, error=STOP_ERROR, errors=None, p6=None, told=None, odd=None, first=LOOP.FIRST_SIZE, words=None):
    """실행 기록 하나 — 행과 감시 줄은 감시 루프를 옮긴 글이 만들고, 나머지는 `books` 가 거기서 짓는다.
    hide = {unit: 미실행의 까닭} (J_Vs 는 늘 미실행) · stop_wave = 작업자 넷이 각자의 다음 작업을 끝내지 못한 wave 의 번호 (그래서 전역 중지가 난다 — 뒤의 ρ 는 hide 로 준다) ·
    stop = 그 wave 에서 더 일어난 일 · done_first = 그 전에 끝난 작업의 수 (또는 작업자마다의 수 넷) · partials = {작업 번호: 부분 기록의 평가 수} — 그 작업은 구조 오류로 끝난다 (`error` · 작업마다
    다르면 `errors`) · afterwards = 그 오류가 다른 까닭으로 멈춘 바로 뒤에 온다 · uncalled = 마지막 wave 를 남은 시간이 모자라 부르지 않음 · rest = 마지막 wave 의 남은 시간 ·
    happens = {wave: 그 wave 에서 일어난 일} (작업은 모두 끝난다) · tweak(행) = 작업자가 돌려준 완료 행을 고침 · wall = 작업마다 걸리는 시간 · changed = 끝에서 달라진 입력 ·
    dl = 마감 시각 (`t_first` = 첫 wave 를 시작한 시각 · `t_rec0` = 마지막 wave 가 돌아온 시각을 따로 정할 때) ·
    p6 = {wave: 뒤에 다시 잰 것 (산출의 크기와 여유) 을 바꾸는 함수, 재지 못했으면 None} · told = {wave: 필수 증거 (P2) · 행 신원 (P3) 의 실패 항목들} · odd = `books` 의 것 ·
    first = 첫 wave 를 시작할 때의 산출 크기 · words = {wave: (그 wave 의 마지막 표본 뒤 다시 잴 때까지, 다시 잰 뒤에) 행과 무관하게 적힌 바이트}."""
    hide, dl = {**{u: GATE for u in units if u.startswith("J_Vs|")}, **(hide or {})}, dict(dl or deadlines())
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
        shown, said, size = shown + (grown - size - other) // LOOP.BLOCK, said + crash, grown + sum(spoken) + LOOP.LINE_SIZE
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
    wrong = audit(rec)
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
        return [], []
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
        ri["units"][u] = {"integrity_ok": not errs, "n_rows": len(rs), "n_planned": 128, "structural": errs, "legit_incomplete": [r["task_id"] for r in rs if r["state"] != "COMPLETED"]}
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
    return on_disk(books(SMALL, {}, {}, [], [], [], BLANK, deadlines(late=True), HASHES, shown=CELLS))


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
    return make(**kw, first=LOOP.FIRST_SIZE + LIMITS["disk_new"] + over - sizes_of(make(**kw))[where])


def rows_of(rec):
    return [r for rs in rec["STORE_A"]["phase_a"].values() for r in rs], rec["ROWS_A"]["rows"]


def on_row(rec, tid, fn, files=2):
    for rs in rows_of(rec)[:files]:
        fn(next(r for r in rs if r["task_id"] == tid))


def entry(rec, tid):
    return next(e for ln in rec["SUPERVISOR_A"] for e in ln.get("structural") or [] if e["task_id"] == tid)


def on_part(rec, tid, fn, places=3):
    """부분 기록의 세 사본 — STORE_A 의 행 · ROWS_A 의 행 · 감시 줄의 항목."""
    for rs in rows_of(rec)[:places]:
        fn(next(r for r in rs if r["task_id"] == tid)["structural_partial"])
    if places == 3:
        fn(entry(rec, tid)["partial"])


def partial_of_a_task_that_never_began(rec, tid=1151):
    """시작하지 않은 작업의 행 두 사본과 감시 줄에 돌려받은 부분 기록이 있다고 적는다."""
    one = entry(rec, PT)
    for rs in rows_of(rec):
        next(r for r in rs if r["task_id"] == tid)["structural_partial"] = clone(one["partial"])
    rec["SUPERVISOR_A"][-1]["structural"].append(dict(clone(one), task_id=tid))


def no_witness(row):
    """J_D 의 행이 모두 util 의 오류로 끝난다 — 처음 아홉 평가를 함께하는 J_V 의 행은 돌아왔으므로 그 뒤의 평가에서 난 오류다."""
    return lambda r: solver_error(r, 12) if r["unit"] == f"J_D|A0|{row}" else None


def zero_value(r):
    if r["unit"] == "J_D|A0|0" and r["run_id"] == 0:
        r.update(value=0.0, fun=0.0)


def never_called(region, ids):
    """최적화기가 `fun` 을 부르기 전에 낸 오류 — 거기까지는 상자 · 제약 · 시작점만 보므로, 그 영역과 run 의 행이 모두 같은 오류로 끝난다."""
    return lambda r: solver_error(r, 0) if r["region"] == region and r["run_id"] in ids else None


def failed_early_together(r):
    """처음 아홉 평가 안에서 난 util 의 오류 — 자료 행 · 상자 · run 이 같은 J_V · J_D · ρ 의 행 셋이 같은 평가에서 같은 오류로 끝난다 (2026-12-08 에는 그런 묶음이 946)."""
    if (r["row"], r["region"], r["run_id"]) == (1, "A0", 7):
        solver_error(r, 4)


def failed_early_by_the_optimizer(r):
    """그 셋이 넷째 평가를 마친 뒤, 다섯째를 시작하기 전에 최적화기 자신의 오류로 끝났다."""
    failed_early_together(r)
    if (r["row"], r["region"], r["run_id"]) == (1, "A0", 7):
        its_own_error(r)


def during(n, make, tid=1031):
    """멈출 때 그 작업은 n 째 평가를 하던 중이었다."""
    return lambda: changed_after(make(), lambda rec: on_row(rec, tid, lambda r: r.update(n_eval_observed=f"≥ {n} · 미확인")))


def failed_early_before_its_warnings(r):
    """그 셋이 끊긴 평가의 경고를 내기 전에 끝났다 — 같은 평가라 경고의 수도 같다."""
    failed_early_together(r)
    if (r["row"], r["region"], r["run_id"]) == (1, "A0", 7):
        r.update(heard(3))


def its_own_error(r):
    """그 행의 오류를 최적화기 자신이 낸 것으로 — 첫 모형을 세우던 자리다 (cobyqa/models.py:705–710). `fun` 도 util 도 지나지 않았다."""
    r["error"].update(origin="optimizer", message="합성", traceback=["_minimize.py:772:minimize", "_cobyqa_py.py:72:_minimize_cobyqa", "main.py:526:minimize", "framework.py:58:__init__", "models.py:706:__init__", "models.py:292:__init__"])


IN_THE_OPTIMIZER = ["reil_c4_h.py:840:_run_local", "_minimize.py:772:minimize", "_cobyqa_py.py:72:_minimize_cobyqa", "main.py:605:minimize"]      # 반복을 하던 최적화기 자신의 오류가 지나온 자리


def optimizer_failed_after_the_ninth(r):
    """아홉 평가를 마친 뒤 최적화기 자신이 낸 오류 — 거기서부터는 목적함수의 값을 보므로, 같은 아홉 점을 평가한 다른 목적함수의 행은 겪지 않는다."""
    if r["task_id"] == 391:
        solver_error(r, POINTS)
        its_own_error(r)


def ended_by_its_error(q):
    """작업 하나의 오류를 적은 바로 뒤 우리 코드가 멈춘 부분 기록 — 돌려받은 것이 없어 그 칸들은 있지만 모두 None 이다 (reil_c4_h.py:860–863)."""
    q.update({k: clone(SHAPE["error"][k]) for k in (*GIVEN, *RETURNED[-2:], *ASSESSED, "witness")})


IN_THE_SOLVER = dict(STOP_ERROR, origin="optimizer", traceback=IN_THE_OPTIMIZER)      # 최적화기 안에서 난 전체 중지 (메모리가 모자람)
WHILE_COPYING = dict(STOP_ERROR, stage="reeval", traceback=["reil_c4_h.py:781:_assess", "copy.py:146:deepcopy", "copy.py:231:_deepcopy_dict"])      # 우리 코드가 부른 표준 라이브러리 안에서 난 것 — 난 곳은 ours 인데 맨 안쪽 줄은 우리 파일이 아니다
IN_UTIL = dict(STOP_ERROR, origin="util", traceback=clone(SHAPE["error"]["error"]["traceback"]))      # util 안에서 난 전체 중지
CORNER = [1.1, 0.5, 0.5, 0.4999]                                       # 영역 A0 의 꼭짓점 하나 — 상자의 끝 셋과 간격 제약이 정한다 (2026-12-08 에 J_D|A0|4 의 세 행이 여기서 끝났다)


def at_the_corner(ids, x=CORNER, unit="J_D|A0|1"):
    """시작점이 다른 행들이 꼭짓점 하나에서 끝난다 — 네 좌표를 제약이 모두 정하므로 돌려준 점이 비트까지 같다."""
    def f(r):
        if r["unit"] == unit and r["run_id"] in ids:
            at_point(r, x)
            r.update(value=3.0, fun=3.0)
    return f


def one_place_other_counts(r):
    """시작점이 다른 여덟 행이 한 점에서 끝났고 반복 수만 저마다 다르다."""
    one_place(range(20, 28))(r)
    if r["unit"] == "J_V|A0|1" and 20 <= r["run_id"] < 28:
        r["nit"] += r["run_id"] - 20


def cut_before_its_warnings(r):
    """util 의 오류로 끊긴 마지막 평가는 경고를 내기 전에 끝났을 수 있다 — 그 행의 경고는 그 평가를 뺀 수의 몫이다."""
    if r["task_id"] == 391:
        solver_error(r, 12)
        r["warnings_n_total"] -= 16


def one_place(ids, unit="J_V|A0|1"):
    """시작점이 다른 행 몇이 비트까지 같은 결과로 끝난다."""
    def f(r):
        if r["unit"] == unit and r["run_id"] in ids:
            at_point(r, [SHAPE["one"]["x"][0] + 1e-6 * min(ids), *r["x"][1:]])
            r.update(fun=1.0 + min(ids) / 1000, value=1.0 + min(ids) / 1000)
    return f


def held_back(s, begin=11.0, held=4.6, stop=15.3):
    """작업자 하나의 통지를 보내는 실이 5 s 가 못 되게 멎은 사이에 메모리로 멈춘다 — 그 작업자의 일은 기록에 남지 않지만, 다른 통지를 다 읽은 때에서 5 s 앞부터의 것뿐이다."""
    tid = next(x["task_id"] for x in s.tasks if x["worker"] == 2 and s.begins[x["task_id"]] >= begin)
    return {"late": {tid: held}, "rss": after(stop, (LIMITS["rss"] + 4096, 0.00031, None))}


def no_value(q):
    """모든 평가가 비유한이던 행 — 돌려받은 값도 다시 계산한 값도 NaN 이라 평가 수를 다 쓰고 끝난다 (값이 유한하지 않으면 '수렴' 이 아니다 — cobyqa/main.py:1447)."""
    out_of_budget(q)
    at_point(q, [q["x"][0] + 1e-3, *q["x"][1:]])                       # 값이 있는 다른 행의 점과 같을 수 없다
    q.update(fun=float("nan"), value=float("nan"), n_nonfinite=q["n_eval"], witness="invalid:NONFINITE")
    if q["components"] is not None:                                   # ρ 의 값은 두 성분 가운데 하나라도 유한하지 않으면 NaN 이다 (reil_c4_h.py:474–480)
        q["components"]["J_D"] = float("nan")


def not_reevaluated(r):
    """돌려받은 점을 다시 계산하다가 util 이 오류를 냈다고 적은 행 — 최적화기가 값을 얻은 그 점이라 그럴 수 없다 (거부 경우에만 쓴다)."""
    e = SHAPE["error"]["error"]
    r.update(value=None, components=None, reeval_error=dict(e, stage="reeval", traceback=[*came_by("reeval", 1), *e["traceback"][1:]]), witness="invalid:REEVAL_ERROR", n_out_PE="미확인", n_out_NE="미확인")


def no_point(r):
    """유한하지 않은 점을 돌려받았다고 적은 행 — 최적화기는 상자 안의 점만 돌려준다 (거부 경우에만 쓴다)."""
    no_value(r)
    r.update(x=[float("nan"), *r["x"][1:]], residuals=None, feasibility_class="nonfinite", active=None, n_out_PE="미확인", n_out_NE="미확인")


def other_witnesses(r):
    """돌아온 점이 증인이 되지 못한 완료 행 둘 — 비유한 값 · 간격 제약을 어긴 점. 다른 까닭은 없다 (`witness_of`)."""
    if r["unit"] == "J_V|A1|0" and r["run_id"] in (1, 2):
        {1: no_value, 2: over_the_gap}[r["run_id"]](r)


def within_the_tolerance(r):
    """돌려준 점이 적힌 십진수의 경계를 실수의 끝자리만큼 넘은 행 둘 — 1.1 도 1e-4 의 간격도 실수로 정확히 쓸 수 없다. 등급은 `numerically_accepted` 이고 증인이다 (2026-12-08 의 돌아온 5,141 행 가운데 333 이 이렇다).
    셋째 행은 아래 끝 0.6 의 바로 위 숫자를 돌려받았는데 평가한 점은 0.6 자신이어서, 두 번 적힌 값의 마지막 자리가 다르다 (`told_twice`)."""
    if r["unit"] == "J_V|A0|1" and r["run_id"] in (1, 2, 3):
        at_point(r, {1: [1.1, *r["x"][1:]], 2: [*r["x"][:2], 0.2501, 0.25], 3: [0.6000000000000001, *r["x"][1:]]}[r["run_id"]])
        r["fun"] = math.nextafter(r["value"], 9.0) if r["run_id"] == 3 else r["fun"]


def returned_an_error(q):
    """옵션 경고를 받은 뒤 최적화기가 오류로 끝난 부분 기록 — 여덟 칸 가운데 `error` 하나만 있다 (reil_c4_h.py:842–859)."""
    for k in GIVEN:
        del q[k]
    q["error"] = clone(SHAPE["error"]["error"])


def bad_wall(r):
    if r["task_id"] == 1040:
        r["wall"] = 0.5


def two_bad_walls(r):
    """두 unit 의 한 행씩에 걸린 시간이 시각의 차와 다르다 — 깨진 unit 은 글자의 차례가 아니라 계획의 차례로 적힌다 (reil_c4a_run.py:1529–1532)."""
    if r["task_id"] in (130, 520):
        r["wall"] = 0.5


def no_wall(r):
    """걸린 시간이 수가 아닌 행 — 비용 규칙이 형식 오류로 멈추고 돌려받은 행의 검사 (P4) 도 떨어진다."""
    if r["task_id"] == 1040:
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
    if r["task_id"] == 1279:
        solver_error(r, 12)


def bad_count(r):
    """작업자가 돌려준 행의 평가 수가 정수가 아님 — 비용 규칙이 형식 오류로 멈춘다."""
    if r["task_id"] == 1030:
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
KEY_ERROR = dict(STOP_ERROR, type="KeyError")
OPTION_WARNING, UNCLASSIFIED = (dict(STOP_ERROR, origin="optimizer", type=k) for k in OWN_STOPS)
RULE_EVENT = {"task_id": None, "kind": "structural", "origin": "ours", "stage": "stop_rule", "type": "ValueError", "message": "합성", "t": 1.0}
quick = functools.partial(pace, c=0.0002)                             # 남은 시간이 짧아도 비용 규칙이 멈추지 않을 만큼 짧은 작업
hasty = functools.partial(pace, c=0.00025)                            # 통지를 읽는 것보다 빨리 끝나는 작업 — 넷이 1 s 에 수백 통을 보낸다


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
    "partial_with_nan": lambda: read_back(changed_after(halt(partials={PT: MAXFEV}, error=dict(STOP_ERROR, stage="label")), lambda r: on_part(r, PT, lambda q: q.update(
        {**heard(MAXFEV), "status": 5, "message": ENDED[5][1], "termination": "budget", "nit": LONG, "fun": float("nan"), "n_nonfinite": MAXFEV})))),
    "first_notice_failed": lambda: changed_after(halt(partials={PT: 1}), lambda r: on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 0 · 미확인"))),
    "stop_rule_event": lambda: halt(rule_raised),
    "two_partials": lambda: halt(partials={1029: 3, 1030: 2}),
    # v4 에서 더한 것 — 감시 · 규칙이 멈추는 나머지 까닭과 부분 기록의 다른 꼴
    "partial_without_a_count": lambda: halt(partials={PT: 0}, error=dict(STOP_ERROR, stage="ours")),
    "stopped_in_reevaluation": lambda: halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=WHILE_COPYING),
    "stopped_by_an_unclassified_end": lambda: halt(partials={PT: SHAPE["rho"]["n_eval"]}, error=UNCLASSIFIED),
    "two_different_errors": lambda: halt(partials={1029: 3, 1030: 2}, errors={1030: KEY_ERROR}),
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
    # v5 에서 더한 것 — 통지가 늦게 온 것 · 멈추는 사이에 끝난 것 · 나머지 까닭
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
        "full_without_the_rho_of_row_10": lambda: folder({"rho|A0|10": PRE}, tweak=no_witness(10), units=UNITS),
        "full_with_a_long_first_wave": lambda: folder(units=UNITS, tweak=every_row_out_of_budget, happens={0: with_the_outer_files}, wall=lambda x: pace(x) if x["objective"] == "rho" else 9.5),
        "full_20261208": lambda: rebuilt(True)}                         # 2026-12-08 실행의 행과 감시 줄에 2b 가 더하는 칸을 계산해 채우고 새 봉인의 값으로 지은 것 (한 점으로 모인 행만 `apart` 로 떼어 놓는다)


def seen_in(rec):
    """기록 하나에서 눈에 보이는 것 — 정상 기록이 받아들여진 것만으로는, 그 기록에 제 이름이 말하는 일이 정말 들어 있는지 알 수 없다."""
    v, lines, end = types.SimpleNamespace(rec=rec), rec["SUPERVISOR_A"], rec["RUN_A"]["record"]
    v.lines, v.rows, v.ln = lines, rows_of(rec)[0], lines[-1] if lines else {}
    v.n, v.text, v.why = Counter(r["state"] for r in v.rows), v.ln.get("global_stop_returned") or "", " · ".join(rec["RUN_A"]["validity"]["reasons"])
    v.whole = set(v.n) == {"COMPLETED"}
    v.quiet = v.whole and not v.text and not v.why
    v.told = [(e["task_id"], e.get("stage"), e.get("type"), (e.get("partial") or {}).get("n_eval")) for ln in lines for e in ln.get("structural") or []]
    v.post = [(f["check"], f["value"]["item"]) for ln in lines for f in ln["post_checks"]]
    v.held = {u: x["reason"] for u, x in rec["STORE_A"]["not_run"].items()}
    v.codes = sorted(set((v.ln.get("exitcodes") or {}).values()), key=str)
    v.after = [r["task_id"] for r in v.rows if r["state"] == "COMPLETED" and v.ln.get("t_stop") and r["t_end"] - v.ln["t0"] > v.ln["t_stop"]]      # 멈춘 뒤에 끝난 행 (마지막 wave)
    v.rss, v.disk = ((v.ln.get("samples") or {}).get(k) or [] for k in ("rss", "disk"))
    v.sizes = (end["output_bytes_after"], rec["META"]["check4"]["bytes"], end["limit_violations"])
    return v


ONE_ERROR, HERE, FULL_AT = "MemoryError", "단계 경계 — 측정 마감", FIRST9 + 5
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
    "stop_rule_event": lambda v: v.told == [(None, "stop_rule", "ValueError", None)],
    "two_partials": lambda v: v.told == [(1029, "optimize", ONE_ERROR, 3), (1030, "optimize", ONE_ERROR, 2)],
    "partial_without_a_count": lambda v: v.told == [(PT, "ours", ONE_ERROR, None)],
    "stopped_in_reevaluation": lambda v: v.told == [(PT, "reeval", ONE_ERROR, SHAPE["rho"]["n_eval"])],
    "stopped_by_an_unclassified_end": lambda v: v.told == [(PT, "optimize", "UnclassifiedTermination", SHAPE["rho"]["n_eval"])],
    "two_different_errors": lambda v: len(v.told) == 2 and v.told[0][2] != v.told[1][2],
    "rule_event_before_a_partial": lambda v: [t[0] for t in v.told] == [None, PT],
    "worker_event": lambda v: v.told == [(None, None, "RuntimeError", None)],
    "wave_that_never_began": lambda v: v.ln["supervise_called"] and "전에 시작하지 못했다" in v.text and v.n["NOT_STARTED"] == 128,
    "cost_stop": lambda v: v.text.startswith("비용 중단"),
    "unit_over_900_s": lambda v: "초과 (진행 중)" in v.text and v.n["NOT_STARTED"] > 0,
    "memory_stop": lambda v: v.text.startswith("메모리 표본") and v.rss[-1]["value"] > LIMITS["rss"] and not v.after,
    "late_memory_sample": lambda v: v.text.startswith("메모리 늦은 성공 표본") and v.rss[-1]["latency"] > LIMITS["rss_gap"],
    "dead_worker": lambda v: v.text.startswith("작업자 1 비정상 종료") and -9 in v.codes,
    "dead_worker_with_a_long_text": lambda v: v.text.startswith("작업자 1 비정상 종료") and 1 in v.codes and (v.disk[-1]["value"][0] - v.disk[-2]["value"][0]) % LOOP.BLOCK == 9216 % LOOP.BLOCK,
    "slow_unit_in_a_stopped_wave": lambda v: v.whole and v.text.startswith(HERE) and ("P5", "EXCEEDED_900") in v.post,
    "rows_without_a_witness": lambda v: not v.text and {r["witness"] for r in v.rows} == {"valid", "invalid:NONFINITE", "invalid:INFEASIBLE_RETURN"},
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
    "stopped_after_an_early_failure_was_recorded": lambda v: v.told == [(1031, "ours", ONE_ERROR, 4)] and [r["structural_partial"]["termination"] for r in v.rows if "structural_partial" in r] == ["solver_error"]
        and [(r["unit"], r["warnings_n_total"]) for r in v.rows if r["state"] == "COMPLETED" and r["n_eval"] == 4] == [("J_D|A0|1", 48), ("J_V|A0|1", 48)],
    "stopped_in_util": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 3)] and "(util · optimize)" in v.text,
    "stopped_in_the_optimizer": lambda v: v.told == [(PT, "optimize", ONE_ERROR, 12)] and "(optimizer · optimize)" in v.text,
    "row_stopped_in_the_evaluation_that_failed_in_the_others": lambda v: {r["task_id"]: (r["state"], r.get("n_eval"), r.get("n_eval_observed")) for r in v.rows if r["task_id"] in (391, 519, 1031)}
        == {391: ("COMPLETED", 4, None), 519: ("COMPLETED", 4, None), 1031: ("STARTED_INTERRUPTED", None, "≥ 4 · 미확인")},
    "notices_piled_up": lambda v: v.quiet and max(ln["samples"]["rss"][-1]["t_after"] - max(r["t_end"] - ln["t0"] for u in ln["units"] for r in v.rec["STORE_A"]["phase_a"][u]) for ln in v.lines) > 5.0,
    "error_read_long_after": lambda v: v.told == [(700, "optimize", ONE_ERROR, 3)] and v.ln["t_stop"] - (v.ln["structural"][0]["t"] - v.ln["t0"]) > 5.0,
    "notices_lost_at_the_stop": lambda v: v.text.startswith("메모리 표본") and v.ln["t_stop"] - max(r["t_end"] - v.ln["t0"] for r in v.rows if r["state"] == "COMPLETED") > 5.0,
    "notices_held_back_at_the_stop": lambda v: v.text.startswith("메모리 표본") and 4.0 < v.ln["t_stop"] - max(r["t_end"] - v.ln["t0"] for r in v.rows if r["state"] == "COMPLETED" and r["worker"] == 2) < 5.0,
    "dead_worker_while_the_others_went_on": lambda v: v.text.startswith("작업자 1 비정상 종료") and v.ln["t_stop"] - 2.0 > 5.0,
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
    "full_complete": lambda v: v.quiet and len(v.rows) == 7040,
    "full_stopped_at_row_9": lambda v: v.told == [(FULL_AT, "optimize", ONE_ERROR, 3)] and len(v.lines) == 11,
    "full_without_the_rho_of_row_10": lambda v: v.quiet and "J_D None" in v.held["rho|A0|10"],
    "full_with_a_long_first_wave": lambda v: v.quiet and v.lines[0]["t_stop"] > 2 * LOOP.WATCH_EVERY,
    "full_20261208": lambda v: v.quiet and [r["termination"] for r in v.rows].count("solver_error") == 1899,
}


# ================================================================ 6. 거부 경우 — (이름, {항목: (번호, 이름)}, 바탕, 바꾸는 함수). 행은 두 파일 · 부분 기록은 세 곳을 함께 바꾼다
FAKE = "구조 오류: MemoryError (ours · optimize) 합성"
LATE = f"단계 경계 — 남은 측정 시간 12.006 s ≤ 60 s — wave 4 를 시작하지 않는다 (D_meas {deadlines()['D_meas']:.3f})"


def S(n, name):
    return {"start_match": (n, name)}


def O(n, name):
    return {"options_binding": (n, name)}


def put(*path, value):
    def f(rec):
        d = rec
        for k in path[:-1]:
            d = d[k]
        d[path[-1]] = value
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
    rs = rec["STORE_A"]["phase_a"][unit]
    ids = {r["task_id"] for r in rs}
    at = next(i for i, r in enumerate(rec["ROWS_A"]["rows"]) if r["task_id"] in ids)
    fn(rs)
    rec["ROWS_A"]["rows"][at:at + 128] = clone(rs)


def swap_pair(rs):
    for k in ("run_id", "x0"):
        rs[2][k], rs[3][k] = rs[3][k], rs[2][k]


def swap_units(rec):
    pa, rows = rec["STORE_A"]["phase_a"], rec["ROWS_A"]["rows"]
    pa["J_V|A0|0"], pa["J_V|A1|0"] = pa["J_V|A1|0"], pa["J_V|A0|0"]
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
    rec["pin"] = dict(PIN_SMALL, seal="새 MANIFEST", options="새 표")
    rec["mat"].update(seal_sha="새 MANIFEST", opt_sha="새 표", seal=dict(rec["mat"]["seal"], **{"COBYQA_OPTIONS.json": "새 표"}))
    reword(PIN["seal"], "새 MANIFEST")(rec)
    for f in ("HEADER", "STORE_A", "END_RECORD"):
        rec[f]["options"]["sealed_sha256"] = "새 표"


def add_rho(rec, uid, den):
    rec["STORE_A"]["rho_denominators"][uid] = den


def ran_on_zero(rec):
    """분모가 0 인데 ρ 가 돈 기록 — 적힌 분모도 0 으로 맞춘다."""
    on_row(rec, 256, lambda q: q.update(value=0.0, fun=0.0))
    add_rho(rec, "rho|A0|0", [1.0, 0.0])


FOLDER_REFUSE = [                                                      # 요청서 §6-1 — 폴더의 사본으로도 보는 거부 40 (v2 의 이름 그대로 · 판정 전체 거짓 · 인계 0 까지)
    ("box_file", S(1, "box_file"), "complete", put("mat", "box_sha", value="다름")),
    ("npy_file", S(1, "npy_files"), "complete", lambda r: r["mat"].update(npy_sha=dict(r["mat"]["npy_sha"], **{"sobol_A0_their_box_seed0.npy": "다름"}))),
    ("arrays_manifest", S(1, "arrays_manifest"), "complete", put("mat", "arr_sha", value="다름")),
    ("unit_hidden_wrong_reason", S(2, "not_run_reason"), None, lambda: folder({"J_V|A1|0": GATE})),
    ("unit_hidden_data_gate", S(2, "not_run_reason"), None, lambda: folder({"J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": "NOT_RUN:JD_EMPTY_MASK"})),
    ("rho_hidden", S(2, "rho_not_run_without_cause"), None, lambda: folder({"rho|A0|1": PRE})),
    ("rho_hidden_before_the_stop", S(2, "rho_not_run_without_cause"), None,
     lambda: folder({"rho|A0|0": PRE, "rho|A0|2": PRE}, 1, partials={897: 3}, done_first=1)),
    ("supervisor_x0", S(4, "line_plan"), "complete", lambda r: nudge(1)(r["SUPERVISOR_A"][0]["task_run_x0"]["3"])),
    ("pair_swap", S(5, "row_identity"), "complete", lambda r: in_unit(r, "J_V|A1|0", swap_pair)),
    ("unit_swap", S(5, "task_order"), "complete", swap_units),
    ("row_order_in_unit", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.insert(5, rs.pop(6)))),
    ("duplicate_row", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.__setitem__(9, clone(rs[8])))),
    ("missing_row", S(5, "task_order"), "complete", lambda r: in_unit(r, "J_V|A1|0", lambda rs: rs.pop() and None)),
    ("rows_a_only", S(5, "rows_copy"), "complete", lambda r: r["ROWS_A"]["rows"][77].__setitem__("wall", 0.5)),
    ("x_base_and_x_first_changed", S(6, "start_value"), "complete", lambda r: on_row(r, 140, both_points)),
    ("x_first_only", S(6, "first_call"), "complete", lambda r: on_row(r, 140, nudge("x_first"))),
    ("moved_flag_only", S(6, "start_value"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("start_moved", [not q["start_moved"][0]] + q["start_moved"][1:]))),
    ("no_call_with_value", S(6, "no_call_value"), "complete", lambda r: on_row(r, 140, lambda q: unseen(x_first=list(q["x_base"]))(q))),
    ("no_call_without_note", S(6, "no_call_note"), "complete", lambda r: on_row(r, 140, unseen(x_first_note=None))),
    ("evaluated_without_value", S(6, "first_call"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("x_first", None))),
    ("partial_x_base_and_x_first_changed", S(7, "partial_start_value"), "stopped", lambda r: on_part(r, PT, both_points)),
    ("partial_missing_in_row", S(7, "pair"), "stopped", lambda r: on_row(r, PT, lambda q: q.pop("structural_partial") and None)),
    ("partial_missing_in_line", S(7, "pair"), "stopped", lambda r: r["SUPERVISOR_A"][-1]["structural"].clear()),
    ("partial_no_call_with_value", S(7, "partial_no_call_value"), "stopped_no_call_partial", lambda r: on_part(r, PT, lambda q: q.__setitem__("x_first", list(q["x_base"])))),
    ("unit_never_observed", S(8, "handoff_unobserved"), None, lambda: folder(tweak=never_called("A1", range(128)))),
    ("seal_manifest", {**S(1, "seal_manifest"), **O(1, "seal_manifest")}, "complete", put("mat", "seal_sha", value="다름")),
    ("options_file", O(1, "options_file"), "complete", put("mat", "opt_sha", value="다름")),
    ("planned_value", O(2, "planned"), "complete", lambda r: table(r, lambda t: t["options"]["final_tr_radius"].__setitem__("planned", "1e-05"))),
    ("documented_false", O(2, "documented"), "complete", lambda r: table(r, lambda t: t["options"]["scale"].__setitem__("documented", False))),
    ("accepted_false", O(2, "accepted"), "complete", lambda r: table(r, lambda t: t.__setitem__("accepted", False))),
    ("implementation_names", O(2, "implementation"), "complete", lambda r: table(r, lambda t: t["implementation_files_sha256"].pop(IMPL[2]) and None)),
    ("header_options", O(3, "meta"), "complete", put("HEADER", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("store_options", O(3, "meta"), "complete", put("STORE_A", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("end_options", O(3, "meta"), "complete", put("END_RECORD", "options", "passed", value=dict(OPT, initial_tr_radius="1.0"))),
    ("one_value_everywhere", O(3, "meta"), "complete", everywhere),
    ("header_generation", O(4, "identity"), "complete", put("HEADER", "identity", "options_generation", value="cobyqa-opts-v1")),
    ("store_schema_v1", O(5, "schema"), "complete", put("STORE_A", "schema", value="reil-c4a-store-a-v1")),
    ("end_schema_v1", O(5, "schema"), "complete", put("END_RECORD", "schema", value="reil-c4a-end-record-v1")),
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
    rec["SUPERVISOR_A"][0]["units"]["J_V|A1|0"]["p5"] = "INCOMPLETE"
    rec["END_RECORD"]["handoff"]["units"].remove("J_V|A1|0")
    rec["END_RECORD"]["handoff"]["excluded"]["J_V|A1|0"] = ["합성"]


def dropped_and_noted(rec):
    rec["END_RECORD"]["handoff"]["units"].remove("J_V|A1|0")
    rec["END_RECORD"]["handoff"]["excluded"]["J_V|A1|0"] = ["합성"]


def fake_stop(rec):
    """마지막 감시 줄에만 중지를 적고 뒤의 ρ 를 숨김."""
    rec["SUPERVISOR_A"][-1]["global_stop_returned"] = FAKE


def other_wave(rec):
    ls = rec["SUPERVISOR_A"]
    ls[0]["structural"].append(ls[-1]["structural"].pop())


def fewer_lines(rec):
    for d in (rec["SUPERVISOR_A"], rec["RULE_A"]["rules"], rec["RULE_A"]["waves"]):
        d.pop()
    rec["END_RECORD"]["waves"] = 3
    rec["END_RECORD"]["runner"].update(calls=3, supervise_calls=3, supervisor_lines=3)


def flag_and_count(rec):
    rec["SUPERVISOR_A"][0]["supervise_called"] = False
    rec["RULE_A"]["waves"][0].update(supervise_called=False, stop_rule=None)
    rec["RULE_A"]["rules"].pop(0)
    rec["END_RECORD"]["runner"]["supervise_calls"] -= 1


def look_started(rec):
    """부르지 않은 wave 의 표지만 참으로 (부른 횟수도 맞춤)."""
    rec["SUPERVISOR_A"][-1].update(supervise_called=True, reason=None, global_stop=LATE)
    rec["RULE_A"]["rules"].append(clone(rec["RULE_A"]["rules"][-1]))
    rec["RULE_A"]["waves"][-1].update(supervise_called=True, stop_rule=clone(rec["RULE_A"]["rules"][-1]))
    rec["END_RECORD"]["runner"]["supervise_calls"] += 1


def uncalled(rec):
    """마지막 wave 를 '부르지 않음' 으로 앞뒤가 맞게 적는다 — 행은 완료한 그대로 둔다."""
    ln = rec["SUPERVISOR_A"][-1]
    ln.update(supervise_called=False, reason=LATE, global_stop_returned=LATE)
    del ln["structural"], ln["global_stop"]
    rec["RULE_A"]["rules"].pop()
    rec["RULE_A"]["waves"][-1].update(supervise_called=False, stop_rule=None)
    rec["END_RECORD"]["runner"].update(supervise_calls=3, persistent_stop=LATE)


def stop_without_a_cause(rec):
    """돌려준 중지와 끝 기록의 지속 중지는 서로 같지만 감시의 중지도 사후 검사도 없다."""
    fake_stop(rec)
    rec["END_RECORD"]["runner"]["persistent_stop"] = FAKE


def early_stop(rec):
    rec["SUPERVISOR_A"][0].update(global_stop=FAKE, global_stop_returned=FAKE)


def extra_unit(rec):
    rec["STORE_A"]["phase_a"]["J_Vs|A0|0"] = clone(rec["STORE_A"]["phase_a"]["J_V|A0|0"])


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
        r = next(r for r in rows_of(rec)[0] if r["unit"] == "J_V|A0|2" and 1.0 in r["x_base"])
        j = r["x_base"].index(1.0)
        on_row(rec, r["task_id"], lambda q: q[key].__setitem__(j, True))
    return f


def rules_at(k, fn):
    """RULE_A 의 두 사본 (규칙 목록 · wave 목록) 에서 k 째 규칙을 함께 바꾼다."""
    return lambda rec: [fn(d) for d in (rec["RULE_A"]["rules"][k], rec["RULE_A"]["waves"][k]["stop_rule"])][0:0]


def uncounted(q):
    """부분 기록의 수와 경고 여덟 칸을 지운다."""
    for k in ("n_eval", "n_nonfinite") + WARN:
        del q[k]


ONLY_2 = {"rho|A0|2": PRE}
DIRECT_REFUSE = [                                                      # 요청서 §6-1 — 확인 함수를 바로 불러서만 보는 거부 49 (v3 의 이름 그대로 · 맨 앞은 폴더에서 옮긴 것)
    # 이런 행은 실행기의 재검증 (P4) 에도 걸려 실행이 무효가 된다 — 폴더에서는 다른 항목까지 거짓이라 여기서 본다
    ("no_call_but_converged", S(6, "no_call_termination"), None,
     lambda: folder(AFTER1, tweak=lambda q: q.update(n_eval=0, x_first=None, x_first_note=NO_CALL) if q["task_id"] == 1040 else None)),
    ("data_unit_hidden_alone", S(2, "not_run_reason"), None, lambda: folder({"J_D|A0|1": "NOT_RUN:JD_EMPTY_MASK", "rho|A0|1": PRE})),
    ("rho_run_on_a_zero_denominator", S(2, "rho_run_without_precondition"), "complete", ran_on_zero),
    ("denominator_changed", S(2, "rho_denominators"), "complete", lambda r: add_rho(r, "rho|A0|1", [1.5, 2.0])),
    ("call_flag_only", S(4, "uncalled_line"), "complete", put("SUPERVISOR_A", 0, "supervise_called", value=False)),
    ("partial_task_id_changed", S(7, "partial_identity"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("task_id", 896))),
    ("partial_count_erased", S(7, "partial_eval_bound"), "partial_without_a_count", lambda r: on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 3 · 미확인"))),
    ("rule_maxfev", {**S(13, "loop_relation"), **O(3, "maxfev")}, "complete", rules_at(1, lambda d: d["params"].__setitem__("maxfev", 1024))),
    ("record_file_changed_later", {**S(1, "record_files"), **O(1, "record_files")}, "complete", lambda r: r["mat"]["rec_sha"].__setitem__("STORE_A.json", "다름")),
    ("waves_zero_without_the_deadline", S(2, "waves_zero"), "waves_zero", put("END_RECORD", "prep_exceeded", value=False)),
    ("waves_zero_with_leftovers", S(2, "waves_zero"), "waves_zero", put("STORE_A", "not_run", "J_Vs|A0|0", value={"category": GATE, "reason": "합성"})),
    ("deadline_flag_with_waves", S(2, "waves_zero"), "complete", put("END_RECORD", "prep_exceeded", value=True)),
    ("stop_only_in_the_last_line", S(2, "stop"), None, made(lambda: folder(ONLY_2), fake_stop)),
    ("stop_in_an_earlier_line", S(2, "stop"), "complete", early_stop),
    ("stop_without_a_cause", S(2, "stop"), None, made(lambda: folder(ONLY_2), stop_without_a_cause)),
    ("stop_seen_by_the_monitor_only", S(2, "stop"), "complete", put("SUPERVISOR_A", 1, "global_stop", value=FAKE)),
    ("unknown_name_among_the_not_run", S(2, "not_run_reason"), "complete", put("STORE_A", "not_run", "J_X|A0|0", value={"category": GATE, "reason": "합성"})),
    ("rho_hidden_as_a_gate", S(2, "not_run_reason"), "stopped", put("STORE_A", "not_run", "rho|A0|2", "category", value=GATE)),
    ("denominator_for_a_rho_that_did_not_run", S(2, "rho_denominators"), "stopped", lambda r: add_rho(r, "rho|A0|2", [1.0, 2.0])),
    ("rho_value_does_not_follow_the_denominators", S(2, "rho_value"), "complete", lambda r: on_row(r, 900, lambda q: q.__setitem__("value", q["value"] + 0.001))),
    ("next_task_id_is_short", S(3, "next_task_id"), "complete", put("STORE_A", "next_task_id", value=1279)),
    ("one_line_missing", S(4, "line_count"), "complete", fewer_lines),
    ("call_flag_and_count", {**S(4, "uncalled_line"), **O(3, "rule_wave")}, "complete", flag_and_count),
    ("uncalled_wave_marked_as_called", {**S(4, "called_line"), **O(3, "rule_wave")}, "last_wave_not_started", look_started),
    ("uncalled_line_with_a_structural_list", S(4, "uncalled_line"), "last_wave_not_started", put("SUPERVISOR_A", -1, "structural", value=[])),
    ("finished_rows_in_an_uncalled_wave", S(4, "uncalled_line"), "complete", uncalled),
    ("unfinished_rows_without_a_stop", S(4, "missing_stop"), "complete", quietly_unfinished),
    ("finished_unit_marked_incomplete", S(4, "unit_verdict"), "complete", put("SUPERVISOR_A", 0, "units", "J_V|A1|0", "p5", value="INCOMPLETE")),
    ("call_count_only", {**S(4, "call_counts"), **O(3, "maxfev")}, "complete", put("END_RECORD", "runner", "supervise_calls", value=3)),
    ("rows_of_a_unit_that_did_not_run", S(5, "unit_set"), "complete", extra_unit),
    ("true_in_x_base", S(6, "start_type"), "complete", true_at_one("x_base")),
    ("true_in_x_first", S(6, "first_call"), "complete", true_at_one("x_first")),
    ("partial_x0_changed", S(7, "partial_identity"), "stopped", lambda r: on_part(r, PT, nudge("x0"))),
    ("partial_copies_differ_in_type", S(7, "pair"), "stopped", one_sided_type),
    ("entry_twice", S(7, "pair"), "stopped", entry_twice),
    ("entry_number_is_true", S(7, "entry_task"), None, made(lambda: folder(ALL_RHO, 0, partials={1: 3}, done_first=0), true_id)),
    ("entry_for_a_task_of_an_earlier_wave", S(7, "entry_task"), "stopped", entry_of(5)),
    ("partial_on_a_finished_row", S(6, "row_result"), "stopped", entry_of(1024, True)),
    ("entry_moved_to_an_earlier_line", S(4, "missing_stop"), "stopped", other_wave),
    ("entry_without_partial", S(7, "entry_partial"), "stopped", lambda r: entry(r, PT).pop("partial") and None),
    ("returned_partial_without_a_number", S(7, "entry_task"), "stopped", unnumbered),
    ("returned_partial_erased_everywhere", S(7, "structural_missing"), "stopped", erased),
    ("finished_unit_dropped_from_the_handoff", S(8, "handoff_list"), "complete", dropped_and_noted),
    ("unfinished_unit_in_the_handoff", S(8, "handoff_list"), "stopped", lambda r: r["END_RECORD"]["handoff"]["units"].append("rho|A0|1")),
    ("nothing_checked", S(8, "nothing_checked"), None, lambda: folder(ALL_RHO, 0, memory, done_first=0)),
    ("first_wave_not_started", S(8, "nothing_checked"), None, lambda: folder(ALL_RHO, uncalled=True)),
    ("all_documented_false", O(2, "all_documented"), "complete", lambda r: table(r, lambda t: t.__setitem__("all_documented", False))),
    ("options_error_without_a_field", O(3, "options_error"), "complete", lambda r: r["END_RECORD"].pop("options_error")),
    ("identity_with_problems", O(4, "identity"), "complete", put("HEADER", "identity", "problems", value=["합성"])),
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
    rec["RULE_A"]["rules"][1] = clone(rec["RULE_A"]["rules"][0])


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


def returned_at(seconds):
    """첫 wave 가 돌아온 시각을 두 기록에서 함께 — 시작한 시각에서 몇 초 뒤로."""
    def f(rec):
        for d in (rec["SUPERVISOR_A"][0], rec["OPERATION"]["waves"][0]):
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
    ("returned_partial_made_an_unnumbered_event", S(7, "entry_task"), "stopped", lone_event),
    ("returned_partial_made_a_worker_event", S(7, "structural_reason"), "stopped", as_a_worker),
    ("first_of_two_events_erased", S(7, "structural_reason"), "two_different_errors", first_erased),
    ("reason_replaced_except_in_the_rows", S(4, "row_reason"), "stopped", retold_as_a_deadline),
    ("over_900_s_called_within", S(4, "unit_verdict"), "stopped_after_all_rows_finished", within),
    ("over_900_s_called_within_and_the_check_erased", S(4, "unit_verdict"), "slow_unit_in_a_stopped_wave", both(within, put("SUPERVISOR_A", -1, "post_checks", value=[]))),
    ("over_900_s_without_its_post_check", S(4, "post_checks"), "slow_unit_in_a_stopped_wave", put("SUPERVISOR_A", -1, "post_checks", value=[])),
    ("rules_of_two_waves_swapped", {**S(9, "rule_copy"), **O(3, "rule_wave")}, "last_wave_not_started", rules_swapped),
    ("rule_of_one_wave_written_twice", O(3, "rule_wave"), "complete", rule_copied),
    ("nan_component_in_a_valid_rho_row", S(2, "valid_value"), "complete", nan_component),
    ("nan_value_in_a_denominator_unit", S(2, "valid_value"), "complete", nan_value),
    ("partial_count_is_text", S(7, "partial_type"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("n_eval", "3"))),
    ("called_with_59_s_left", S(4, "line_time"), None, lambda: folder(rest=59.0, wall=quick)),
    ("bad_wall_time_in_a_row", S(4, "unit_verdict"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("wall", 0.5))),
    ("bad_wall_time_without_its_post_check", S(4, "post_checks"), "invalid_bad_wall_time", lambda r: r["SUPERVISOR_A"][-1]["post_checks"].pop(0) and None),
    ("unknown_row_state", S(5, "row_state"), "stopped", lambda r: on_row(r, 1030, lambda q: q.__setitem__("state", "INTERRUPTED"))),
    ("started_row_without_a_start_time", S(5, "row_form"), "stopped", lambda r: on_row(r, 1030, lambda q: q.__setitem__("t_start_rel", None))),
    ("solver_error_with_a_result", S(6, "row_result"), "no_call_row", lambda r: on_row(r, 391, result_of_an_error)),
    ("witness_against_the_residuals", S(6, "row_witness"), "complete", lambda r: on_row(r, 140, lambda q: q.update(witness="invalid:INFEASIBLE_RETURN"))),
    ("class_against_the_residuals", S(6, "row_witness"), "complete",
     lambda r: on_row(r, 140, lambda q: q.__setitem__("residuals", {"box": "1/1000", "box_by_coord": ["1/1000", "0", "0", "0"], "g": "0"}))),
    ("reason_replaced_everywhere", S(9, "stop_text"), "dead_worker", retold_everywhere),
    ("sample_over_the_limit_erased", S(9, "stop_text"), "memory_stop", no_sample_over),
    ("remaining_time_reworded_everywhere", S(9, "stop_text"), "last_wave_not_started", reword("남은 측정 시간 12.006 s", "남은 측정 시간 13.006 s")),
    ("post_check_count_reworded_everywhere", S(9, "stop_text"), "invalid_process_left_behind", reword("wave 3 실패 1 건", "wave 3 실패 2 건")),
    ("process_left_behind_erased", S(9, "post_items"), "invalid_process_left_behind", put("SUPERVISOR_A", -1, "owned_alive_after", value=0)),
    ("sample_summary_changed_in_both", S(9, "resources_copy"), "complete",
     in_both(("OPERATION", "waves", 1), ("RESOURCES", "waves", 1), "resources", "rss_max", value=1)),
    ("cost_projection_changed_in_both", S(9, "rule_record"), "cost_stop", rules_at(2, lambda d: d["ticks"][-1].__setitem__(7, 60005.0))),
    ("unit_closed_before_its_last_row", S(9, "rule_record"), "complete", rules_at(0, lambda d: d["closed_at"].__setitem__("J_V|A1|0", 0.125))),
    ("gate_reason_reworded_everywhere", S(10, "not_run_text"), "complete", reword(JVS, "합성")),
    ("rho_reason_reworded_everywhere", S(10, "not_run_text"), "rho_precondition", reword("J_D None)", "J_D 2.0)")),
    ("event_erased_and_renumbered", S(10, "store_copy"), "complete", event_gone),
    ("start_count_changed_in_both", S(11, "integrity_copy"), "complete",
     in_both(("STORE_A", "row_integrity"), ("ROW_INTEGRITY_A",), "units", "J_V|A1|0", "start", "observed", value=127)),
    ("run_count_changed_in_both", S(11, "counts_copy"), "complete",
     in_both(("COUNTS", "plan_counts", "phase_a"), ("END_RECORD", "experiment"), "executed_runs", value=1279)),
    ("late_return_called_valid", S(12, "valid_pieces"), "invalid_returned_too_late", made_valid),
    ("changed_input_not_listed", S(12, "identity_copy"), "invalid_input_changed_at_the_end", put("IDENTITY", "changed", value=[])),
    ("arrays_changed_at_the_end_not_told", S(12, "arrays_copy"), "invalid_arrays_changed_at_the_end", put("IDENTITY", "changed", value=[])),
    ("seal_changed_at_the_end", O(3, "meta"), None, lambda: folder(changed=("C6_MANIFEST.json",))),
    ("seal_changed_at_the_end_not_told", {**S(12, "identity_copy"), **O(3, "meta")}, None,
     lambda: changed_after(folder(changed=("C6_MANIFEST.json",)), put("IDENTITY", "changed", value=[]))),
    ("seal_changed_at_the_end_but_the_options_as_before", O(4, "seal_copy"), None, lambda: folder(changed=("C6_MANIFEST.json",), odd={"same_options": True})),
    ("options_not_read_again_at_the_end", O(3, "meta"), None, lambda: folder(odd={"options": "ValueError: 합성"})),
    ("deadline_moved_in_all_three", S(12, "deadline_copy"), "complete", later_clean),
    ("recording_began_late_without_a_wave", S(12, "deadline_copy"), "waves_zero", later_record),
    ("no_wave_although_the_preparation_was_in_time", S(12, "prep_time"), "waves_zero", zero_waves_in_time),
    ("returned_point_moved_out_of_the_box", S(6, "row_type"), "complete", lambda r: on_row(r, 140, lambda q: q["x"].__setitem__(0, 9.0))),
    ("uncalled_line_with_samples", S(4, "uncalled_line"), "last_wave_not_started", put("SUPERVISOR_A", -1, "samples", value={"rss": [], "disk": []})),
    ("called_line_without_its_exit_codes", S(4, "called_line"), "complete", lambda r: r["SUPERVISOR_A"][0].pop("exitcodes") and None),
    ("wave_returned_before_it_began", S(4, "line_time"), "complete", returned_at(-0.5)),
    ("wave_returned_before_the_watch_stopped", S(9, "stop_text"), "complete", returned_at(1.5)),
    ("time_limit_changed_in_one_approval_copy", S(12, "approval_copy"), "complete", put("HEADER", "approval", "binding", "times_s", "measure", value=51600.0)),
    ("gate_voltage_changed", S(12, "header_copy"), "complete", put("HEADER", "p0_binding", "rows", 0, "V_first", value=2.0)),
    ("input_already_different_at_the_start", S(12, "identity_copy"), "complete", wrong_from_the_start),
    ("failed_input_check_called_equal", S(12, "identity_copy"), "invalid_input_changed_at_the_end", put("IDENTITY", "end", "scripts/reil_p0.py", "ok", value=True)),
    ("output_over_the_limit_called_complete", S(12, "run_a_copy"), "complete", put("RUN_A", "record", "output_bytes_after", value=2 * LIMITS["disk_new"])),
    ("size_check_failed_but_the_stage_is_complete", S(12, "launcher_copy"), "complete", put("META", "check4", "ok", value=False)),
    ("precheck_failed_but_the_run_was_handed_over", S(12, "launcher_copy"), "complete", put("PRECHECK", "ok", value=False)),
    ("started_row_in_a_wave_that_was_not_called", S(4, "uncalled_line"), "last_wave_not_started",
     lambda r: on_row(r, 1200, lambda q: q.update(state="STARTED_INTERRUPTED", t_start_rel=0.5))),
    ("evaluation_count_is_not_an_integer", S(6, "eval_count"), None, lambda: folder(AFTER1, tweak=bad_count)),
    ("span_of_the_long_unit_changed_in_both", S(9, "post_items"), "stopped_after_all_rows_finished",
     in_both(("SUPERVISOR_A", 0), ("RULE_A",), "post_checks", 0, "value", "span_s", value=950.0)),
    ("integrity_called_bad_in_all_three", S(11, "integrity_copy"), "complete",
     both(in_both(("STORE_A", "row_integrity"), ("ROW_INTEGRITY_A",), "ok", value=False), put("END_RECORD", "row_integrity_ok", value=False))),
    ("missing_columns_listed_for_a_good_row", S(11, "integrity_copy"), "complete",
     in_both(("STORE_A", "row_integrity"), ("ROW_INTEGRITY_A",), "units", "J_V|A1|0", "structural", value=[{"task_id": 130, "problem": "합성"}])),
]


# ---------------------------------------------------------------- v5 에서 더한 거부 — 두 창이 v4 에서 든 반례 · 관계마다 하나 · 여러 곳에 적힌 값
def later(d, k, dt):
    d[k] += dt


def rules_of(rec, k):
    """그 wave 의 규칙 기록 두 사본."""
    w = rec["RULE_A"]["waves"][k]["stop_rule"]
    return next(r for r in rec["RULE_A"]["rules"] if r["params"]["wave_id"] == rec["RULE_A"]["waves"][k]["wave"]), w


def event_appended(rec):
    rec["SUPERVISOR_A"][-1]["structural"].append(dict(RULE_EVENT, t=rec["SUPERVISOR_A"][-1]["structural"][0]["t"]))


def partial_replaced(rec, tid=1030):
    """둘째 부분 기록 (작업 1030) 의 자리에 규칙 사건을 넣고, 그 행을 '돌려받지 못함' 으로 적는다."""
    s = rec["SUPERVISOR_A"][-1]["structural"]
    i = next(i for i, e in enumerate(s) if e["task_id"] == tid)
    s[i] = dict(RULE_EVENT, t=s[i]["t"])
    hide_partial(rec, tid)
    for ri in (rec["STORE_A"]["row_integrity"], rec["ROW_INTEGRITY_A"]):
        n = ri["units"]["rho|A0|1"]["start"]
        n.update(partials=n["partials"] - 1, not_returned=n["not_returned"] + 1)


SPLIT = "루프 안 규칙의 완료 하한 초과를 t_end 가 900 s 안으로 본다 (어긋남)"


def p5_split(rec):
    """900 s 안에 끝난 unit 의 까닭을 '완료 하한 초과' 로 바꾸고, 규칙 기록의 판정에만 '판정 불가' 를 적는다 (감시 줄은 900 s 안)."""
    old = rec["SUPERVISOR_A"][-1]["global_stop"]
    first = float(re.search("첫 시작 ([0-9.]+)", old)[1])
    reword(old, LOOP.unit_text("lower_bound", "J_D|A0|2", 1, first, None, low=first + 900.25))(rec)
    p = rec["RULE_A"]["waves"][-1]["p5_units"]["J_D|A0|2"]
    p["verdict"], p["basis"]["why"] = "UNDETERMINED", SPLIT


def undetermined_except_in_the_basis(rec):
    """감시 줄 · 사후 검사 · 사본에는 '판정 불가', 규칙 기록의 판정에는 900 s 안."""
    ln, u = rec["SUPERVISOR_A"][-1], "J_D|A0|2"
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
    v = resources_of(rec["SUPERVISOR_A"][k]["samples"], rec["OPERATION"]["waves"][k]["resources"]["p6"])
    for f in ("OPERATION", "RESOURCES"):
        rec[f]["waves"][k]["resources"] = clone(v)


def sample_begins_too_early(rec):
    """메모리 표본 하나가 바로 앞 바퀴의 규칙보다 먼저 시작했다고 적는다."""
    a, b = rec["SUPERVISOR_A"][1]["samples"]["rss"][4:6]
    b["t_before"] = a["t_after"]
    b["latency"] = b["t_after"] - b["t_before"]


def disk_sample_lost(rec):
    rec["SUPERVISOR_A"][0]["samples"]["disk"].pop()
    sums(rec, 0)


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


def shrinking_tick(rec):
    ticks = rules_of(rec, 1)[0]["ticks"]
    fewer_at = next(i for i in range(1, len(ticks) - 1) if ticks[i][1] >= 40 and ticks[i][1] == ticks[i - 1][1])
    tick_at(1, fewer_at, fewer)(rec)


def tick_ahead_of_the_rows(rec):
    """첫 완료가 오기 바로 앞의 tick 에 완료 하나를 미리 센다."""
    ticks = rules_of(rec, 1)[0]["ticks"]
    i = next(i for i, t in enumerate(ticks) if t[1]) - 1
    tick_at(1, i, lambda t, one: t.__setitem__(slice(1, 7), [1, 1, 0, 0, None, t[6] - 1]))(rec)


def closed_too_late(rec):
    """첫 unit 이 닫힌 때를 바로 다음 tick 으로 미룬다."""
    ticks, at = [t[0] for t in rules_of(rec, 0)[0]["ticks"]], rules_of(rec, 0)[0]["closed_at"]["J_V|A0|0"]
    for one in rules_of(rec, 0):
        one["closed_at"]["J_V|A0|0"] = ticks[ticks.index(at) + 1]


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
            d["units"][unit]["start"][k] += v


def row_told_as_uncalled(rec):
    """평가하다가 util 에서 실패한 행을 '한 번도 불리지 않음' 으로 — 셈까지 맞췄지만, 오류의 출처와 추적 줄에는 불린 것이 남아 있다."""
    on_row(rec, next(r["task_id"] for r in rec["ROWS_A"]["rows"] if r["unit"] == "J_D|A0|1"), lambda r: r.update(n_eval=0, x_first=None, x_first_note=NO_CALL))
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
    rows = [q for u in rec["SUPERVISOR_A"][k]["units"] for q in rec["STORE_A"]["phase_a"][u]]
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
    todo = [(x, s["phase_a"][x["unit"]]) for x in plan(SMALL, {u: d["category"] for u, d in s["not_run"].items()}, MAT["npy"])[ln["wave"] - 1]]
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
    for r in sorted((r for r in rec["STORE_A"]["phase_a"]["J_V|A1|0"] if r["witness"] == "valid"), key=lambda r: r["value"])[:3]:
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
    for x in rec["SUPERVISOR_A"][k]["samples"]["disk"]:
        x["value"][0] -= by
    rec["OPERATION"]["waves"][k]["resources"]["p6"]["new"] -= by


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
    rec = halt(partials={PT: 6}, error=dict(STOP_ERROR, origin="optimizer"))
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
    ln, rs = rec["SUPERVISOR_A"][0], rec["STORE_A"]["phase_a"]["J_V|A0|1"]
    ends_soon(rec, {383}, 0)
    began = rec["STORE_A"]["phase_a"]["J_D|A0|0"][127]["t_end"] - ln["t0"] + 0.0002
    rs[3] = {"task_id": 387, "worker": 3, "state": "STARTED_INTERRUPTED", "t_start_rel": began, "n_eval_observed": "≥ 1 · 미확인", "elapsed_s": ln["t_stop"] - began, "interrupt_reason": ln["global_stop"]}


def end_moved_inside(rec, by=600.0, cpu=True):
    """900 s 를 넘긴 unit 의 마지막 끝 시각을 그 한도의 by 초 안쪽으로 옮긴다 — cpu 가 참이면 그 행의 프로세스 시간도 걸린 시간에 맞춘다."""
    rs = rec["STORE_A"]["phase_a"]["rho|A0|2"]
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
    del rec["STORE_A"]["phase_a"]["rho|A0|1"][1030 - 1024]["structural_partial"]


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
    """행 910 (ρ) 은 증인이 아니고, gone 이면 J_D 의 가장 작은 값도 없다 — 분모가 커져 그 행의 값도 달라진다."""
    def f(r):
        if r["task_id"] == 910:
            over_the_gap(r)
        if gone and r["task_id"] == 256:
            r.update(value=2.5, fun=2.5)
    return f


def value_over_the_true_denominator():
    """분모를 다른 값으로 적은 기록에, 참 분모로 나눈 값이 증인이 아닌 행 하나에만 남아 있다."""
    true = folder(tweak=old_denominator(False))
    rec = folder(tweak=old_denominator(True))
    was = next(r for r in true["STORE_A"]["phase_a"]["rho|A0|0"] if r["task_id"] == 910)
    on_row(rec, 910, lambda q: q.update(value=was["value"], fun=was["fun"]))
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
    return next(r for rs in rec["STORE_A"]["phase_a"].values() for r in rs if r["task_id"] == tid)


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
    ("rule_event_after_a_partial", S(7, "entry_task"), "stopped", event_appended),
    ("second_partial_replaced_by_a_rule_event", S(7, "entry_task"), "two_partials", partial_replaced),
    ("undetermined_only_in_the_rule_record", S(9, "rule_copy"), "last_task_seen_too_late", p5_split),
    ("undetermined_everywhere_but_the_rule_record", S(4, "post_checks"), "last_task_seen_too_late", lambda r: put("SUPERVISOR_A", -1, "units", "J_D|A0|2", "p5", value="UNDETERMINED")(r)),
    ("undetermined_with_its_post_check_but_not_in_the_basis", S(9, "rule_copy"), "last_task_seen_too_late", undetermined_except_in_the_basis),
    ("format_error_in_a_tick_without_a_finished_row", S(13, "loop_relation"), "complete", tick_at(1, 0, lambda t, one: t.__setitem__(4, 1))),
    ("nine_samples_before_the_projection", S(13, "loop_relation"), "complete", lambda r: [one["params"].__setitem__("min_samples", 9) for one in rules_of(r, 0)][0:0]),
    ("time_of_the_last_tick_moved", S(9, "rule_record"), "unit_over_900_s", tick_at(2, -1, lambda t, one: later(t, 0, 0.125))),
    ("request_sha256_in_the_two_nested_copies", S(14, "argv_copy"), "complete",
     lambda r: [r[f]["approval"]["approval"]["execution_request"].__setitem__("sha256", ZERO) for f in ("HEADER", "PRECHECK")][0:0]),
    ("second_seal_argument_in_the_launcher_record", O(4, "argv_form"), "complete", lambda r: r["META"]["argv"].extend(["--seal-manifest-sha256", OLD_SEAL])),
    ("second_seal_argument_in_both", O(4, "argv_form"), "complete", lambda r: [r[f]["argv"].extend(["--seal-manifest-sha256", OLD_SEAL]) for f in ("META", "HEADER")][0:0]),
    ("second_seal_argument_with_an_equals_sign", O(4, "argv_form"), "complete", lambda r: r["META"]["argv"].append("--seal-manifest-sha256=" + OLD_SEAL)),
    ("request_sha256_argument_in_both", {**S(14, "argv_copy")}, "complete", argument("--execution-request-sha256", ZERO)),
    ("request_sha256_argument_in_the_launcher_record", O(4, "argv_form"), "complete", argument("--execution-request-sha256", ZERO, ("META",))),
    ("sources_sha256_in_the_header", S(14, "argv_copy"), "complete", put("HEADER", "sources", "sha256", value=ZERO)),
    ("worker_four", S(13, "loop_relation"), "complete", worker_four),
    ("deadline_seen_before_a_finished_task", S(13, "loop_relation"), "complete", deadline_on_a_finished_task),
    ("run_called_valid_after_it_grew_too_large", S(12, "run_a_copy"), "invalid_too_large_after_the_end_record", valid_after_all),
    # 관계마다 하나 — 셈 · 요약 · 글은 맞춰 두어 그 관계만 어긋난다
    ("memory_sample_began_before_the_rule_of_the_round_before", S(13, "loop_relation"), "complete", sample_begins_too_early),
    ("disk_sample_lost", S(13, "loop_relation"), "complete", disk_sample_lost),
    ("tick_lost", S(13, "loop_relation"), "complete", tick_lost),
    ("sample_after_the_deadline", S(13, "loop_relation"), "measurement_deadline", sample_after_the_deadline),
    ("one_more_round_after_the_cost_stop", S(13, "loop_relation"), "cost_stop", one_more_round),
    ("tick_with_fewer_finished_tasks", S(13, "loop_relation"), "complete", shrinking_tick),
    ("tick_ahead_of_the_rows", S(13, "loop_relation"), "complete", tick_ahead_of_the_rows),
    ("unit_closed_one_tick_too_late", S(13, "loop_relation"), "complete", closed_too_late),
    ("task_before_the_worker_began", S(13, "loop_relation"), "complete", lambda r: later(r["SUPERVISOR_A"][0]["workers"]["1"], "t", 1.0)),
    ("two_tasks_of_one_worker_overlap", S(13, "loop_relation"), "complete", overlapping_tasks),
    ("worker_ended_before_its_last_task", S(13, "loop_relation"), "complete", lambda r: later(r["SUPERVISOR_A"][1]["worker_end"]["0"], "t", -0.5)),
    ("deadline_seen_before_somebody_elses_task", S(13, "loop_relation"), "workers_saw_the_deadline_too", somebody_elses_task),
    ("five_worker_events", S(13, "loop_relation"), "worker_event", five_events),
    ("exit_code_missing_without_a_process_left", S(13, "loop_relation"), "complete", put("SUPERVISOR_A", 1, "exitcodes", "2", value=None)),
    ("more_evaluations_than_maxfev", S(13, "loop_relation"), "stopped", lambda r: on_row(r, 1030, lambda q: q.__setitem__("n_eval_observed", "≥ 2001 · 미확인"))),
    ("worker_ended_after_the_last_tick", S(13, "loop_relation"), "complete", lambda r: r["SUPERVISOR_A"][1]["worker_end"]["0"].__setitem__("t", r["SUPERVISOR_A"][1]["t_return"])),
    ("worker_began_in_a_wave_that_never_began", S(13, "loop_relation"), "wave_that_never_began",
     lambda r: r["SUPERVISOR_A"][-1]["workers"].__setitem__("0", {"pid": 1012, "t": r["SUPERVISOR_A"][-1]["t0"] + 0.01})),
    ("deadline_told_as_seen_by_the_workers", S(13, "loop_relation"), "workers_saw_the_deadline_too", deadline_as_seen_by_the_workers),
    # 멈춘 까닭의 글과 시각
    ("exit_code_differs_from_the_reason", S(9, "stop_text"), "dead_worker", put("SUPERVISOR_A", -1, "exitcodes", "1", value=-15)),
    ("length_of_the_memory_gap_reworded_everywhere", S(9, "stop_text"), "memory_gap_during_a_disk_sample", reword("뒤 5.32 s", "뒤 4.32 s")),
    ("memory_gap_shorter_than_the_samples_say", S(9, "stop_text"), "memory_gap_during_a_disk_sample", reword("뒤 5.32 s", "뒤 5.12 s")),
    ("memory_gap_told_as_the_deadline", S(9, "stop_text"), "measurement_deadline", gap_told_as_the_deadline),
    ("one_more_round_after_the_sample_over_the_limit", S(9, "stop_text"), "memory_stop", round_after_the_sample_over_the_limit),
    ("disk_sample_of_the_memory_gap_lost", S(13, "loop_relation"), "memory_gap_during_a_disk_sample", disk_sample_of_the_gap_lost),
    ("tick_before_the_memory_gap_lost", S(13, "loop_relation"), "memory_gap_during_a_disk_sample", tick_before_the_gap_lost),
    ("recording_finished_before_it_began", S(12, "deadline_copy"), "complete", lambda r: r["RUN_A"]["record"].__setitem__("final_snapshot", r["END_RECORD"]["deadlines"]["t_rec0"] - 1.0)),
    ("preparation_longer_than_the_time_it_had", S(12, "deadline_copy"), "complete", put("HEADER", "prepare_elapsed_s", value=100.0)),
    # 값은 이 기록만으로 알 수 없어도 꼴과 범위는 실행기가 정하는 칸
    ("no_call_note_reworded", S(6, "no_call_note"), "no_call_row", lambda r: on_row(r, 391, lambda q: q.__setitem__("x_first_note", "다른 까닭"))),
    ("more_nonfinite_values_than_evaluations", S(6, "row_type"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("n_nonfinite", q["n_eval"] + 1))),
    ("structural_error_in_a_finished_row", S(6, "row_type"), "no_call_row", lambda r: on_row(r, 391, lambda q: q["error"].__setitem__("kind", "structural"))),
    ("warning_count_without_its_text", S(6, "row_type"), "complete", lambda r: on_row(r, 140, lambda q: q.__setitem__("warnings_n_distinct", 2))),
    ("partial_with_half_of_its_counts", S(7, "partial_type"), "stopped", lambda r: on_part(r, PT, lambda q: q.pop("n_nonfinite"))),
    ("partial_began_after_it_was_sent", S(7, "partial_type"), "stopped", lambda r: on_part(r, PT, lambda q: later(q, "t_start", 1000.0))),
    ("counts_of_another_stage", S(11, "counts_copy"), "complete", put("COUNTS", "plan_counts", "not_run_b_units", value={"JD_EMPTY_MASK": 1})),
    ("process_left_in_the_group", S(12, "launcher_copy"), "complete", put("META", "child", "group", "status", value="alive")),
    ("empty_group_with_a_living_process", S(12, "launcher_copy"), "complete", put("META", "child", "group", "alive", value=[[765, "R"]])),
    ("killed_although_it_ended_in_time", S(12, "launcher_copy"), "complete", put("META", "child", "kill", value=[{"utc": "합성", "result": "sent"}])),
    ("another_environment_profile", S(14, "file_copy"), "complete", put("HEADER", "identity", "record", "profile_sha256_now", value="0" * 64)),
    ("another_ledger", S(14, "argv_copy"), "complete", put("HEADER", "ledger", value="/home/user/other/REIL_PREREQUISITES_STATUS_20261004.md")),
    ("another_implementation_basis", S(14, "argv_copy"), "complete", put("HEADER", "implementation_basis", "opts_path", value="docs/REIL_COBYQA_OPTS_IMPL_REQUEST_v4_20261224.md")),
    ("raw_data_not_equal_to_p0", S(12, "header_copy"), "complete", put("HEADER", "p0_binding", "equal", value=False)),
    ("module_loaded_by_another_loader", S(14, "file_copy"), "complete", put("PRECHECK", "probe", "specs", "scripts.reil_c4_h", "loader", value="_frozen_importlib_external.SourcelessFileLoader")),
    ("four_threads_in_both", S(14, "argv_copy"), "complete", four_threads),
    ("commit_moved_during_the_run", S(14, "argv_copy"), "complete", put("META", "records", "head_end", "out", value="0" * 40)),
    # 여러 곳에 적힌 값을 기계로 뽑아 보다가 (copies_v5.py) 모형에서 찾은 빈칸
    ("approval_scope_in_the_two_nested_copies", S(12, "approval_copy"), "complete", in_both(*NESTED, "scope", value="다른 실행 1 회")),
    ("approval_called_rejected_in_both", S(12, "approval_copy"), "complete", in_both(*NESTED, "decision", value="REJECTED")),
    ("expected_hash_of_the_changed_input", S(12, "identity_copy"), "invalid_input_changed_at_the_end",
     lambda r: r["IDENTITY"]["end"][r["IDENTITY"]["changed"][0]]["expected"].__setitem__("sha256", ZERO)),
    ("first_sample_over_the_limit_moved_in_both", S(9, "post_items"), "invalid_disk_stop", first_over_moved),
    ("judgment_of_the_bad_row_reworded_in_all_three", S(9, "post_items"), "invalid_format_error", reword("비용 표본 형식 오류 — termination converged", "비용 표본 형식 오류 — termination budget")),
    ("detail_of_the_broken_row_changed_in_both", S(11, "integrity_copy"), "invalid_bad_wall_time", reword("≠ t_end − t_start", "= t_end − t_start", ("STORE_A", "ROW_INTEGRITY_A"))),
    # 적힌 곳을 모두 함께 바꾼 것 — 실행기의 코드가 값을 정해 둔 자리라 함께 바꿔도 맞지 않는다
    ("kind_of_the_stop_error_in_every_copy", S(7, "entry_form"), "stopped", told_as("solver_error")),
    ("worker_event_with_a_traceback", S(7, "entry_form"), "worker_event", put("SUPERVISOR_A", -1, "structural", 0, "traceback", value=["합성"])),
    ("text_of_the_rule_in_every_copy", S(9, "rule_record"), "complete", in_every_wave("rules", "cost", value="다른 규칙")),
    ("name_of_a_tick_field_in_every_copy", S(9, "rule_record"), "complete", in_every_wave("tick_fields", 0, value="now")),
    ("path_of_a_module_in_every_copy", S(14, "file_copy"), "complete", moved_file("scripts/reil_c4_h.py")),
    ("path_of_an_input_in_every_copy", S(14, "file_copy"), "complete", moved_file(INPUT_AT["E3A_ROWS.json"])),
    ("path_of_the_environment_profile_in_every_copy", S(14, "file_copy"), "complete", moved_file("degradation-degeneracy/tools/env_profile.py", "root")),
    ("sha256_of_an_input_in_every_copy", S(12, "identity_copy"), "complete", reword(INPUTS["P0_RESULT.json"]["sha256"], ZERO)),
    ("sha256_of_a_data_file_in_every_copy", S(12, "identity_copy"), "complete", reword(INPUTS["util_LFP.py"]["sha256"], ZERO)),
    ("size_of_a_data_file_in_every_copy", S(12, "identity_copy"), "complete", another_size),
    ("sha256_of_a_file_outside_the_lists_in_every_copy", S(14, "file_copy"), "complete", reword(EXTRA["bms-balancing/scripts/reil_c6_profile.py"]["sha256"], ZERO)),
    # 확인을 하나씩 빼 보다가 (field_table_v5.py --checks) 그것만 걸리는 경우가 없던 셋 — 확인은 이미 있었다
    ("rule_event_with_a_partial", S(7, "entry_task"), "stop_rule_event", lambda r: r["SUPERVISOR_A"][-1]["structural"][0].__setitem__("partial", {})),
    ("recording_began_later_in_a_run_without_waves", S(12, "deadline_copy"), "waves_zero", lambda r: [later(r[f]["deadlines"], "t_rec0", 0.001) for f in ("END_RECORD", "HEADER", "OPERATION")][0:0]),
    ("module_row_not_ok_in_the_precheck", S(14, "file_copy"), "complete", lambda r: r["PRECHECK"]["modules"]["scripts/reil_c4_h.py"].update(ok=False, sha256=ZERO)),
    # 정상 기록을 실행기의 코드와 한 줄씩 견주다가 찾은 빈칸 — 값 · 점 · 첫 호출은 오류와 끝난 까닭에도 적혀 있다
    ("called_row_told_as_not_called", S(6, "no_call_error"), "rho_precondition", row_told_as_uncalled),
    ("called_partial_told_as_not_called", S(7, "partial_no_call_error"), "first_notice_failed", partial_told_as_uncalled),
    ("counts_missing_in_a_stop_during_the_optimization", S(7, "partial_type"), "first_notice_failed", counts_forgotten),
    ("returned_value_in_a_stop_during_the_optimization", S(7, "partial_type"), "stopped", lambda r: on_part(r, PT, lambda q: q.__setitem__("fun", 1.5))),
    ("stop_in_the_reevaluation_without_the_returned_point", S(7, "partial_type"), "stopped_in_reevaluation", lambda r: on_part(r, PT, lambda q: [q.pop(k) for k in GIVEN][0:0])),
    ("stop_in_the_reevaluation_with_another_count", S(7, "partial_type"), "stopped_in_reevaluation", lambda r: on_part(r, PT, lambda q: q.__setitem__("nfev", q["nfev"] + 1))),
    ("another_text_of_the_unclassified_end", S(7, "partial_type"), "stopped_by_an_unclassified_end",
     lambda r: on_part(r, PT, lambda q: q.__setitem__("message", ENDED[6][1]))),
    ("only_the_recomputed_value_is_not_finite", S(6, "row_result"), "complete", lambda r: on_row(r, 140, lambda q: q.update(value=float("nan"), witness="invalid:NONFINITE"))),
    ("converged_without_a_finite_value", S(6, "row_result"), "complete",
     lambda r: on_row(r, 140, lambda q: q.update(value=float("nan"), fun=float("nan"), n_nonfinite=q["n_eval"], witness="invalid:NONFINITE"))),
    ("converged_against_the_constraint", S(6, "row_result"), "complete", lambda r: on_row(r, 140, converged_against_the_gap)),
    ("value_not_finite_without_such_an_evaluation", S(6, "row_type"), "rows_without_a_witness", lambda r: on_row(r, 129, lambda q: q.__setitem__("n_nonfinite", 0))),
    ("launcher_told_nothing_of_the_changed_source", S(14, "file_copy"), "invalid_input_changed_at_the_end", launcher_sees_nothing),
    # 요청서의 글과 모형과 원문을 한 줄씩 다시 견주다가 더한 것
    ("smallest_cost_told_as_the_median", S(13, "loop_relation"), "complete", smallest_cost_as_the_median),
    ("slow_unit_not_told_in_a_cost_stop", S(13, "loop_relation"), "cost_stop_when_a_unit_was_slow_too", lambda r: [one["unit_reasons"].clear() for one in rules_of(r, -1)][0:0]),
    ("point_within_the_tolerance_told_as_exact", S(6, "row_witness"), "rows_accepted_within_the_tolerance",
     lambda r: on_row(r, 385, lambda q: q.update(feasibility_class="exact_feasible", residuals=dict(q["residuals"], box="0", box_by_coord=["0"] * 4)))),
    ("error_before_the_option_warning_told_as_structural", {**S(7, "partial_type"), **O(6, "unknown_option")}, None,
     made(lambda: stopped_by_a_warning(True), lambda r: on_part(r, PT, lambda q: q["error"].__setitem__("kind", "structural")))),
    ("broken_units_in_the_order_of_their_letters", S(12, "valid_pieces"), "invalid_two_bad_wall_times", reword("['J_V|A1|0', 'J_D|A0|1']", "['J_D|A0|1', 'J_V|A1|0']")),
    ("partial_of_a_task_that_never_began", S(5, "row_form"), "stopped", partial_of_a_task_that_never_began),
    # 틀린 기록을 우리가 지어 보다가 받아들여진 것 — 일어난 일을 바꾸고 거기서 계산되는 사본은 모두 맞춘 기록이다
    ("rows_of_a_slow_unit_made_up", S(13, "loop_relation"), "unit_over_900_s", rebooked(ends_soon)),
    ("last_row_of_a_slow_unit_made_up", S(13, "loop_relation"), None, made(lambda: folder(ALL_RHO, 0, done_first=(224, 224, 224, 223)), rebooked(ends_soon))),
    ("next_unit_told_as_the_slow_one", S(13, "loop_relation"), None, made(lambda: folder(ALL_RHO, 0, done_first=(224, 224, 224, 95)), rebooked(next_unit_was_slow))),
    ("late_end_moved_inside_900_s", S(13, "loop_relation"), "slow_unit_in_a_stopped_wave", rebooked(end_moved_inside)),
    ("running_tasks_told_as_never_begun", S(13, "loop_relation"), "unit_over_900_s", rebooked(never_began)),
    ("slow_unit_told_as_a_dead_worker", S(13, "loop_relation"), "unit_over_900_s", rebooked(slow_unit_as_a_dead_worker)),
    ("error_told_as_the_deadline", S(13, "loop_relation"), "worker_event", rebooked(error_as_the_deadline, ())),
    ("error_told_as_the_deadline_without_the_clock_of_the_launcher", S(12, "launcher_copy"), "worker_event", rebooked(error_as_the_deadline)),
    ("structural_error_long_before_the_stop", S(13, "loop_relation"), None,
     made(lambda: halt(partials={PT: 3}, afterwards=True, rest=130.0), lambda r: later(r["SUPERVISOR_A"][-1]["structural"][0], "t", -100.0))),
    ("last_word_of_a_worker_dropped", S(13, "loop_relation"), "two_partials", rebooked(last_word_dropped)),
    # 1 s 를 다 기다린 바퀴가 없는 wave 에서 — 바퀴를 세어야만 드러난다
    ("running_tasks_told_as_never_begun_in_a_busy_wave", S(13, "loop_relation"), "stopped", rebooked(others_never_began)),
    ("slow_row_told_as_ended_early", S(13, "loop_relation"), None, made(one_slow_row, rebooked(slow_row_ended_early))),
    ("worker_told_as_resting_before_a_slow_task", S(13, "loop_relation"), None, made(one_slow_row, rebooked(rested_before))),
    ("last_finished_task_never_counted", S(13, "loop_relation"), None, made(NORMAL["complete"], rebooked(last_one_not_counted))),
    ("error_long_before_the_stop_in_a_busy_wave", S(13, "loop_relation"), None,
     made(lambda: halt(partials={PT: 3}, done_first=(31, 1, 31, 31)), lambda r: later(r["SUPERVISOR_A"][-1]["structural"][0], "t", -8.0))),
    ("piled_up_notices_told_as_counted_at_once", S(13, "loop_relation"), "notices_piled_up", rebooked(counted_at_once)),
    ("rows_of_a_slow_unit_spread_over_its_900_s", S(13, "loop_relation"), "unit_over_900_s", rebooked(spread_out)),
    ("last_wave_hidden_behind_a_dead_worker", S(13, "loop_relation"), None, last_wave_hidden),
    # 행을 지어내거나 숨기면 산출의 크기와 어긋난다 — 돌아온 행마다 같은 경고 덩어리가 stderr 파일에 적힌다
    ("rows_of_a_slow_unit_squeezed_into_its_last_moments", S(13, "output_size"), "unit_over_900_s", rebooked(squeezed)),
    ("rows_made_up_before_a_memory_stop", S(13, "output_size"), "memory_stop", rebooked(lambda r: squeezed(r, 0.5, 0.012))),
    ("best_rows_told_as_failed_before_the_first_evaluation", S(13, "output_size"), None, made(NORMAL["notices_piled_up"], rebooked(best_told_as_failed))),
    ("output_of_a_wave_smaller_than_before", S(13, "output_size"), "complete", rebooked(smaller_than_before)),
    ("late_return_told_as_in_time_in_the_table_of_deadlines", S(12, "deadline_copy"), "invalid_returned_too_late", returned_in_time),
    ("late_return_told_as_just_in_time", S(12, "deadline_copy"), None, lambda: returned_sooner(0.5)),
    ("late_return_after_a_wave_that_was_not_called", S(12, "launcher_copy"), None, made(lambda: returned_after_an_uncalled_wave(30.0), wait_of("invalid_returned_too_late"))),
    ("data_of_another_digest", S(12, "header_copy"), "complete", put("HEADER", "consumed", "models", "3", value=ZERO)),
    ("half_cell_of_another_digest", S(12, "header_copy"), "complete", put("HEADER", "consumed", "halfcell", value=ZERO)),
    ("another_number_of_points", S(12, "header_copy"), "complete", put("HEADER", "p0_binding", "rows", 3, "n_points", value=1000)),
    ("evaluations_not_told_but_their_warnings", S(6, "no_call_warnings"), None, lambda: folder(tweak=uncalled)),
    ("evaluations_not_told_but_their_warnings_in_a_partial", S(7, "partial_no_call_warnings"), None, uncalled_partial),
    ("option_warning_told_as_an_exception_of_the_worker", O(6, "unknown_option"), None, made(stopped_by_a_warning, rebooked(lambda r: told_by_the_worker(r, 0)))),
    ("option_warning_in_a_second_event", O(6, "unknown_option"), "two_partials", rebooked(lambda r: told_by_the_worker(r, 1))),
    ("option_warning_only_in_a_partial", O(6, "unknown_option"), "stopped", rebooked(warned_in_the_partial)),
    ("value_over_another_denominator", S(2, "rho_value"), None, value_over_the_true_denominator),
    ("objective_below_zero", S(6, "row_type"), "complete", rebooked(lambda r: r["STORE_A"]["phase_a"]["J_V|A1|0"][12].update(value=-1.0, fun=-1.0))),
    ("denominator_below_zero", S(6, "row_type"), None, lambda: folder({"rho|A0|2": PRE}, tweak=lambda r: r.update(value=-0.5, fun=-0.5) if r["task_id"] == 700 else None)),
    ("two_evaluations_not_told", S(7, "partial_eval_bound"), "stopped", lambda r: on_row(r, PT, lambda q: q.__setitem__("n_eval_observed", "≥ 1 · 미확인"))),
    ("unknown_option_in_every_row", O(6, "unknown_option"), "complete", rebooked(warned_everywhere)),
    ("stopped_by_an_option_warning", O(6, "unknown_option"), None, stopped_by_a_warning),
    ("stopped_by_an_option_warning_after_an_error", O(6, "unknown_option"), None, lambda: stopped_by_a_warning(True)),
    ("late_return_told_as_in_time", S(12, "launcher_copy"), "complete", wait_of("invalid_returned_too_late")),
    ("last_wave_told_as_not_started", S(12, "launcher_copy"), "last_wave_not_started", wait_of("complete")),
    ("time_out_of_the_launcher_not_told", S(12, "launcher_copy"), "complete", lambda r: r["META"]["child"].__setitem__("wait_s", round(r["META"]["child"]["timeout_s"] + 0.001, 3))),
    ("time_out_of_the_launcher_made_up", S(12, "launcher_copy"), "complete", lambda r: (child_timed_out(r), wait_of("complete")(r))[0:0]),
    ("waiting_limit_shortened", S(12, "launcher_copy"), "complete", put("META", "child", "timeout_s", value=20000.0)),
    ("memory_stop_made_up", S(12, "launcher_copy"), "memory_stop", put("META", "child_maxrss_kib", value=REAL["META"]["child_maxrss_kib"])),
    ("ledger_sha256_of_the_precheck_without_its_form", S(12, "approval_copy"), "complete", put("PRECHECK", "approval", "ledger_sha256", value="0")),
    ("approval_names_another_request_in_both", S(14, "argv_copy"), "complete", in_both(*NESTED, "execution_request", "path", value="docs/REIL_C4A_EXEC_REQUEST_v1_20261208.md")),
    # 새 검토자가 이 모형에서 받아들여지는 것을 보인 거짓 기록과 그 이웃 — 이야기는 바꾸고, 참인 실행이 남긴 것 (경고의 수 · 기다린 시간 · 프로세스 시간 · 산출의 크기) 은 그대로 둔 것
    ("row_never_evaluated_told_as_evaluated", S(6, "row_type"), "no_call_row", rebooked(told_as_evaluated)),
    ("partial_never_evaluated_told_as_evaluated", S(7, "partial_type"), "stopped_no_call_partial", rebooked(partial_told_as_evaluated)),
    ("option_warning_told_as_an_error_of_the_reevaluation", S(7, "partial_type"), None, lambda: told_otherwise(stopped_by_a_warning, NORMAL["stopped_in_reevaluation"], ("warnings_n_total",))),
    ("option_warning_left_in_the_trace_of_another_error", S(7, "entry_form"), "stopped_in_reevaluation", trace_of_a_warning),
    ("error_of_a_row_without_its_trace", S(6, "row_type"), "no_call_row", lambda r: on_row(r, 391, lambda q: q["error"].__setitem__("traceback", []))),
    ("spent_budget_told_as_converged", S(6, "row_type"), None,
     lambda: told_otherwise(lambda: folder(tweak=lambda r: out_of_budget(r) if r["task_id"] == 640 else None), folder, ("warnings_n_total", "n_total_sum"))),
    ("warnings_counted_without_a_text", S(6, "row_type"), "complete", rebooked(lambda r: the_row(r, 140).update(warnings=[], warnings_n_distinct=0, warnings_distinct_exact=True))),
    ("late_end_moved_inside_900_s_with_its_cpu_left", S(6, "row_type"), "slow_unit_in_a_stopped_wave", rebooked(lambda r: end_moved_inside(r, cpu=False))),
    ("late_end_moved_a_little_inside_900_s", S(13, "loop_relation"), "slow_unit_in_a_stopped_wave", rebooked(lambda r: end_moved_inside(r, 4.5))),
    ("slow_task_told_as_shorter_than_its_notices", S(13, "loop_relation"), None, made(one_slow_row, rebooked(told_as_shorter))),
    ("unread_queue_told_as_read", S(13, "loop_relation"), None, lambda: told_otherwise(NORMAL["invalid_queue_left_unread"], NORMAL["memory_stop"], ENDINGS)),
    ("queue_left_unread_although_everyone_ended_by_itself", S(13, "loop_relation"), "invalid_queue_left_unread", put("SUPERVISOR_A", -1, "exitcodes", value=dict.fromkeys("0123", 0))),
    ("worker_failed_in_a_wave_without_a_stop", S(13, "loop_relation"), "complete", put("SUPERVISOR_A", 1, "exitcodes", "2", value=1)),
    ("process_left_behind_told_as_gone", S(13, "loop_relation"), None, lambda: told_otherwise(lambda: folder(happens={3: leftover_process}), folder, ENDINGS)),
    ("process_left_behind_made_up", S(13, "loop_relation"), None, lambda: told_otherwise(folder, lambda: folder(happens={3: leftover_process}), ENDINGS)),
    ("finished_wave_told_as_never_begun", S(13, "output_size"), None,
     lambda: told_otherwise(lambda: folder(rest=61.0082, wall=quick), lambda: folder(rest=61.0082, wall=quick, happens={3: never_ready}), ("p6", "output_bytes_after", "check4", "stderr_bytes_at_end"))),
    ("median_of_a_tick_dropped", S(13, "loop_relation"), "complete", tick_at(0, 200, no_median)),
    ("preparation_told_as_shorter", S(12, "deadline_copy"), "complete", lambda r: later(r["HEADER"], "prepare_elapsed_s", -5.0)),
    ("output_at_the_end_smaller_than_after_the_last_wave", S(13, "output_size"), "complete", smaller_at_the_end),
    ("output_of_the_launcher_smaller_than_of_the_runner", S(13, "output_size"), "complete", lambda r: later(r["META"]["check4"], "bytes", -4096)),
    ("output_of_the_launcher_larger_than_what_was_written", S(13, "output_size"), "complete", lambda r: later(r["META"]["check4"], "bytes", 500000)),
    ("output_over_the_limit_told_as_under", S(13, "output_size"), "invalid_too_large_after_the_end_record", under_the_limit_after_all),
    ("output_over_the_limit_before_the_end_record_not_told", S(13, "output_size"), None, lambda: filled("after", 20000, odd={"unsaid": True})),
    # 두 번째 검토자들이 받아들여지는 것을 보인 거짓 기록과 그 이웃 — 사본은 모두 맞고, 최적화기와 util 의 코드로는 나올 수 없는 결과다
    ("reevaluation_error_on_a_point_that_has_a_value", S(6, "row_result"), None, at_task(140, not_reevaluated)),
    ("returned_after_too_few_evaluations", S(6, "row_type"), None, at_task(140, lambda r: r.update(heard(8), n_eval=8, nfev=8))),
    ("budget_spent_in_too_few_iterations", S(6, "row_type"), None, at_task(140, lambda r: (out_of_budget(r), r.update(nit=995)))),
    ("converged_before_the_radius_could_shrink", S(6, "row_result"), None, at_task(140, lambda r: r.update(heard(15), n_eval=15, nfev=15, nit=5))),
    ("converged_over_the_tolerance_of_the_constraint", S(6, "row_result"), None, at_task(384, lambda r: at_point(r, [*r["x"][:2], 0.25 + 1e-4 - 5e-11, 0.25]))),
    ("returned_point_just_outside_the_box", S(6, "row_type"), None, at_task(384, lambda r: at_point(r, [1.1 + 5e-11, *r["x"][1:]]))),
    ("returned_point_that_is_not_a_number", S(6, "row_type"), None, at_task(140, no_point)),
    ("value_far_from_the_one_of_the_neighbouring_point", S(6, "row_result"), None,
     at_task(384, lambda r: (at_point(r, [0.6000000000000001, *r["x"][1:]]), r.update(fun=r["value"] * (1 + 1e-6))))),
    ("unclassified_end_with_a_good_result", S(7, "partial_type"), "stopped_by_an_unclassified_end", lambda r: on_part(r, PT, lambda q: q["x"].__setitem__(3, 0.0))),
    ("unclassified_end_with_the_status_of_the_budget", S(7, "partial_type"), None, unclassified_budget),
    ("early_failure_in_one_objective_only", S(7, "twin_rows"), None, at_task(391, lambda r: solver_error(r, 6))),
    ("minimum_made_from_a_row_that_failed_early", S(7, "twin_rows"), None, lambda: folder(tweak=lambda r: r.update(value=0.5, fun=0.5) if r["task_id"] == 391 else failed_early_together(r))),
    ("early_failures_of_two_kinds", S(7, "twin_rows"), None, lambda: folder(tweak=lambda r: (failed_early_together(r), r["task_id"] == 391 and r["error"].update(message="다른 글"))[0])),
    ("row_never_called_alone", S(7, "twin_rows"), None, at_task(391, lambda r: solver_error(r, 0))),
    ("one_point_with_two_values", S(7, "twin_rows"), None, at_task(392, lambda r: at_point(r, [SHAPE["one"]["x"][0] + 1e-6 * 7, *r["x"][1:]]))),
    ("many_starts_with_one_result", S(7, "twin_rows"), None, lambda: folder(tweak=one_place(range(20, 20 + SAME_ENDS)))),
    # 셋째 차례의 검토자가 받아들여지는 것을 보인 거짓 기록과 그 이웃
    ("many_starts_with_one_point_and_other_counts", S(7, "twin_rows"), None, lambda: folder(tweak=one_place_other_counts)),
    ("many_starts_with_one_point_on_an_edge", S(7, "twin_rows"), None, lambda: folder(tweak=at_the_corner(range(20, 20 + SAME_ENDS), [1.0, *CORNER[1:]]))),
    ("failure_in_the_ninth_evaluation_alone", S(7, "twin_rows"), None, at_task(391, lambda r: solver_error(r, POINTS))),
    ("early_failure_told_by_a_partial_alone", S(7, "twin_rows"), None,
     lambda: changed_after(halt(partials={1031: 4}, error=dict(STOP_ERROR, stage="ours")), lambda r: on_part(r, 1031, ended_by_its_error))),
    ("value_left_in_a_partial_that_failed", S(7, "partial_type"), "stopped_after_an_early_failure_was_recorded", lambda r: on_part(r, 1031, lambda q: q.update(value=0.5))),
    ("early_failure_told_as_an_error_of_the_optimizer", S(6, "row_type"), None, at_task(391, lambda r: (solver_error(r, 6), r["error"].update(origin="optimizer")))),
    ("error_of_the_optimizer_told_as_from_util", S(6, "row_type"), None, at_task(391, lambda r: (solver_error(r, 12), r["error"].update(traceback=list(IN_THE_OPTIMIZER))))),
    ("early_failure_of_the_optimizer_alone", S(7, "twin_rows"), None, at_task(391, lambda r: (solver_error(r, 6), its_own_error(r)))),
    ("stop_in_util_told_as_ours", S(7, "entry_form"), "stopped", trace_in_util),
    # 넷째 차례의 검토자가 보인 것 — 하던 평가의 자리 · 맨 안쪽 줄 · 재평가에서 멈춘 작업이 적을 수 없는 오류
    ("early_failure_before_an_evaluation_already_begun", S(7, "twin_rows"), None, during(5, lambda: halt(tweak=failed_early_by_the_optimizer))),
    ("error_in_our_code_told_as_of_the_optimizer", S(6, "row_type"), None,
     at_task(391, lambda r: (solver_error(r, 12), r["error"].update(origin="optimizer", traceback=[*IN_THE_OPTIMIZER, "reil_c4_h.py:717:_evaluate"])))),
    ("stop_in_our_code_told_as_of_the_optimizer", S(7, "entry_form"), None, lambda: halt(partials={PT: 3}, error=dict(STOP_ERROR, origin="optimizer"))),
    ("error_of_the_optimizer_in_a_stop_during_the_reevaluation", S(7, "partial_type"), "stopped_in_reevaluation", lambda r: on_part(r, PT, ended_by_its_error)),
    ("sizes_told_as_smaller_than_the_stderr_file", S(13, "output_size"), None, lambda: folder(first=-4096)),
    ("run_told_as_without_a_wave_with_its_output_left", S(13, "output_size"), "waves_zero", output_of_a_run_left),
    ("lengths_of_the_watch_lines_missing", S(13, "unreadable"), "complete", lambda r: r["mat"].update(line_bytes=None)),
    ("watch_line_longer_than_told", S(13, "output_size"), "complete", lambda r: later(r["mat"]["line_bytes"], 1, 4096)),
    ("child_ended_by_a_signal_in_time", S(12, "launcher_copy"), "complete", ended_with(-9)),
    ("no_exit_code_although_the_child_ended", S(12, "launcher_copy"), None, made(folder, child_timed_out, ended_with(None))),
    ("stderr_file_larger_than_told", S(13, "output_size"), "complete", lambda r: later(r["mat"], "stderr_bytes", 1100)),
    ("stderr_file_smaller_than_told", S(13, "output_size"), "complete", lambda r: later(r["mat"], "stderr_bytes", -1)),
    ("stderr_file_missing", S(13, "unreadable"), "complete", lambda r: r["mat"].update(stderr_bytes=None)),
    ("state_text_longer_than_told", S(13, "output_size"), "complete", lambda r: later(r["mat"], "after_bytes", 4096)),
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
    rs = rec["STORE_A"]["phase_a"]["rho|A0|2"]
    return max(r["t_end"] for r in rs) - rec["SUPERVISOR_A"][-1]["t0"] - min(r["t_start_rel"] for r in rs)


WITHIN = (                                                             # 우리가 고른 폭 안의 거짓 — (말, 바탕, 재는 것, 짓는 것, 폭 안, 폭 밖, 폭 밖에서 걸리는 확인)
    ("unit 의 마지막 행이 첫 시작에서 끝난 때 (s)", "slow_unit_in_a_stopped_wave", end_of_the_unit, ended_sooner, 1.0, 2.0, S(13, "loop_relation")),
)
BASE = {}


def build(case):
    """경우 하나의 기록 → (기록, 고정값)."""
    name, want, base, fn = case
    if base is None:
        rec = fn()
    else:
        if base not in BASE:
            BASE[base] = pickle.dumps(NORMAL[base](), -1)
        rec = pickle.loads(BASE[base])
        fn(rec)
    return rec, rec.pop("pin", PIN_SMALL)


def touched(case, rec, pin):
    """바탕에서 바뀐 기록의 이름 (재료의 바이트는 '재료' · 판정기의 두 고정값까지 맞춘 것은 그렇게 적는다)."""
    if case[2] is None:
        return "기록을 다시 만듦"
    old = pickle.loads(BASE[case[2]])
    return " · ".join(["재료" if n == "mat" else n for n in PARTS + ("mat",) if not eq(rec[n], old[n])] + (["고정값 둘"] if pin is not PIN_SMALL else []))


def holds(want, got):
    """시험의 단언 — 적힌 항목만 거짓이고 번호와 이름이 맞고, 나머지 항목은 참."""
    return all((v[0] is False and (v[1], v[2]) == want[k]) if k in want else v[0] is True for k, v in got.items())


def show(got):
    return " · ".join(f"{k} " + ("참" if v[0] else f"거짓 {v[1]} {v[2]}" + (f" ({v[3]})" if v[3] else "")) for k, v in got.items())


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


def survives(key):
    """이 확인 하나를 뺀 판정기에서 시험의 단언이 하나도 깨지지 않는가 — 그 확인에 처음 걸린 경우만 다시 판정한다 (다른 경우의 결과는 바뀔 수 없다)."""
    skip = frozenset([key])
    return all(holds(want, judge(*make(), skip)) for want, make, got in JOB["tests"]
               if any(v[0] is False and (k, v[1], v[2], v[3]) == key for k, v in got.items()))


def leave_one_out(tests, keys):
    """tests = [(기대, 기록과 고정값을 짓는 함수, 결과)] → 하나 빼도 모두 통과하는 확인. 정상 기록은 확인을 빼도 늘 받아들여지므로 따로 보지 않는다."""
    JOB["tests"] = tests
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        return [k for k, ok in zip(keys, pool.map(survives, keys, chunksize=2)) if ok]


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
    ("A2 행의 예측에 A0 의 상자를 씀", "judge_model_v5", 'boxes = {r: m["box"]["boxes"][k] for r, k in BOX_OF.items()}', 'boxes = {r: m["box"]["boxes"][BOX_OF["A0"] if r == "A2" else k] for r, k in BOX_OF.items()}'),
    ("ρ 의 앞 조건을 볼 때 행 번호를 마지막 글자로 읽음", "judge_model_v5", 'kind, _, row = u.split("|")', 'kind, row = u.split("|")[0], u[-1]'),
    ("인계 목록을 행 번호의 크기로 늘어놓음 (실행기는 글자 차례)", "judge_model_v5", '    ho = end["handoff"]\n', '    ho = end["handoff"]\n    ready.sort(key=lambda u: (u.split("|")[:2], int(u.split("|")[2])))\n'),
    ("중지 뒤의 ρ 인지를 이름의 글자 차례로 가름", "judge_model_v5", "units.index(last) < units.index(u)", "last < u"),
    ("디스크 표본의 간격을 메모리 표본을 재기 시작한 때부터 셈", "loop_v5", 'last, k = x["t_after"], k + 1', 'last, k = x["t_before"], k + 1',
     'since = INF if last is None else x["t_after"] - last', 'since = INF if last is None else x["t_before"] - last'),
    ("긴 wave 의 첫 표본부터 감시가 돌아올 때까지 바깥 단계 실행기가 쓰는 파일을 봐주지 않음", "judge_model_v5", '*whole, ln["t_return"], later)', '*whole, ln["t0"], ln["t0"])'),
]


def wrong_judge(k):
    """틀린 판정기 하나로 줄인 표의 시험과 전체 크기의 기록을 모두 돌린다 → (줄인 표에서 깨진 단언의 수, 전체 크기에서 거부한 기록)."""
    _, name, *pairs = WRONG[k]
    texts = {n: (Path(__file__).parent / f"{n}.py").read_text(encoding="utf-8").split(MARK_TESTS)[0] for n in ("loop_v5", "judge_model_v5")}
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert texts[name].count(old) == 1, old
        texts[name] = texts[name].replace(old, new)
    loop, space = types.ModuleType("wrong_loop"), {"__name__": "wrong", "__file__": __file__}
    exec(compile(texts["loop_v5"], "wrong_loop", "exec"), loop.__dict__)
    exec(compile(texts["judge_model_v5"], "wrong", "exec"), space)
    space["LOOP"] = loop
    small = sum(not holds(want, space["judge"](*make())) for want, make, _ in JOB["tests"])
    return small, [f"{name} ({got[1]} {got[2]})" for name, make in FULL.items() for got in [space["judge"](make(), PIN)["start_match"]] if got[0] is not True]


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
    used, tests = set(), []                                             # 시험의 기록은 들고 있지 않고 쓸 때마다 다시 짓는다 (모두 들고 있으면 작업자까지 12 GiB 를 넘게 쓴다)
    assert set(SHOWS) == set(NORMAL) | set(FULL)
    print(f"A. 정상 기록 {len(NORMAL)} — 모두 받아들여야 하고, 저마다 제 이름이 말하는 일이 기록에 있어야 한다 (앞의 {len(FOLDER_ACCEPT)} 은 폴더 시험에도 쓴다 · invalid_ 와 waves_zero 는 무효인 실행의 앞뒤가 맞는 기록이다)")
    for name, make in NORMAL.items():
        rec = make()
        got = judge(rec, used=used)
        print(tell(name, got))
        assert all(v[0] for v in got.values()) and rec["RUN_A"]["validity"]["valid"] is (name != "waves_zero" and not name.startswith("invalid_")) and SHOWS[name](seen_in(rec)), name
        tests.append(({}, lambda make=make: (make(), PIN_SMALL), got))
    print("B. 거부 경우 — 적힌 항목만 거짓이고 번호와 이름이 맞아야 한다 ([ ] 안은 바꾼 기록 · 파일의 sha256 은 그 뒤에 맞춘다)")
    for tag, cases in (("폴더의 사본으로도 보는 것", FOLDER_REFUSE), ("확인 함수를 바로 불러서만 보는 것", DIRECT_REFUSE), ("v4 에서 더한 것", MORE_REFUSE), ("v5 에서 더한 것", V5_REFUSE)):
        print(f"  {tag} {len(cases)}")
        for case in cases:
            rec, pin = build(case)
            got = judge(rec, pin, used=used)
            tests.append((case[1], lambda case=case: build(case), got))
            print(f"    {case[0]}: {show(got)} [{touched(case, rec, pin)}]")
            assert holds(case[1], got), (case[0], case[1], got)
    whole, n = NORMAL["complete"](), 0
    for name in PARTS:                                                  # 파일이 없거나 (읽지 못하거나) 꼴이 다르다 → 그 파일을 읽는 항목만 거짓 · 예외 없음
        for value in (None, {}, [], "글", 0):
            rec = {k: v for k, v in whole.items() if k != name} if value is None else dict(whole, **{name: value})
            got, n = judge(rec), n + 1
            assert all(got[item][0] is (name not in READS[item][1]) for item in READS) and (value is not None or all(v[0] or v[1:3] == (1, "unreadable") for v in got.values())), (name, value, got)
    print(f"  읽지 못하거나 꼴이 다른 파일 {len(PARTS)} × 5 = {n} — 그 파일을 읽는 항목만 거짓이고 (없으면 1 unreadable) 예외로 끝나지 않는다 "
          f"(옵션 항목이 읽지 않는 것 {' · '.join(p for p in PARTS if p not in READS['options_binding'][1])})")
    print("  우리가 고른 폭 안의 거짓 — 받아들인다 (인계가 늘어난다). 폭을 넘긴 같은 거짓은 거부한다")
    for what, base, measure, tell_it, inside, outside, want in WITHIN:
        true, lie, far = NORMAL[base](), tell_it(inside), tell_it(outside)
        assert all(v[0] for v in judge(lie, PIN_SMALL).values()) and holds(want, judge(far, PIN_SMALL)), what
        more = [u for u in lie["RUN_A"]["handoff"]["units"] if u not in true["RUN_A"]["handoff"]["units"]]
        assert more and measure(true) > measure(lie) > measure(far)
        print(f"    {base} — {what}: 참 {measure(true):.3f} · {measure(lie):.3f} 으로 적으면 받아들임 (인계 +{len(more)}) · {measure(far):.3f} 으로 적으면 {show(judge(far, PIN_SMALL))}")
    late = NORMAL["invalid_returned_too_late"]()
    end, back = late["END_RECORD"]["deadlines"], late["SUPERVISOR_A"][-1]["t_return"]
    sooner = (0.5, 60.0, 600.0, 6000.0, 26000.0, end["D_clean"] - back - 60.0, end["D_clean"] - back - 0.5)      # 돌아온 바로 뒤 (0.5 s) 까지
    told = [judge(returned_sooner(by), PIN_SMALL) for by in sooner]
    assert not any(v["start_match"][0] for v in told)
    print(f"    invalid_returned_too_late — 마지막 wave 가 돌아온 뒤 {end['t_rec0'] - back:.1f} s 에, 정리 마감을 {end['t_rec0'] - end['D_clean']:.3f} s 넘겨 기록을 시작한 실행: 마감의 몇 초 앞에 시작했다고 적고 나머지를 맞춰 고쳐도 거부한다 — "
          + " · ".join(f"{by:.1f} s 앞 {v['start_match'][1]} {v['start_match'][2]} ({v['start_match'][3]})" for by, v in zip(sooner, told)))
    first = next(n for n in range(1, 1281) if not judge(output_of_a_run_left(NORMAL["waves_zero"](), n))["start_match"][0])      # 한 덩어리의 위쪽 끝 (loop_v5.py 의 `BLOCK_MOST`)
    print(f"    waves_zero — 돌아온 행이 있었는데 wave 를 부른 적이 없다고 적고 산출은 그대로 둔 것: 행 {first - 1} 개 몫까지 받아들임 (인계 +0) · {first} 개부터 {show(judge(output_of_a_run_left(NORMAL['waves_zero'](), first)))}")
    keys = sorted(used)
    left = leave_one_out(tests, keys)
    print(f"C. 확인을 하나씩 뺀 판정기 — 모형이 나눈 확인 {len(keys)} (시작점 {sum(k[0] == 'start_match' for k in keys)} · 옵션 {sum(k[0] != 'start_match' for k in keys)}) 가운데 "
          f"위의 거부 {sum(bool(want) for want, *_ in tests)} 만으로는 {len(left)} 을 알아채지 못한다. 칸 표와 사실 표를 더하면 어떻게 되는지는 field_table_v5.py 가 본다")
    print(wrap([label(k) for k in left]))
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        same_way = pool.map(both_ways, range(len(tests)), chunksize=4)
    print(f"  앞에서 지난 행과 wave 를 다시 보지 않는 빠른 길과 매번 다시 보는 길 — 같은 결과 {sum(same_way)} / {len(tests)} (까닭과 쓴 확인의 이름까지)")
    assert all(same_way)
    print("D. 77 unit 전체 크기의 기록과 틀린 판정기 — full_20261208 은 2026-12-08 실행의 행과 감시 줄에 2b 가 더하는 칸을 계산해 채우고 새 봉인의 값으로 지은 것이다 (그 실행의 반경 1.0 에서 한 점으로 모여 돌려준 점이 비트까지 같은 행은 1e-9 씩 떼어 놓았다)")
    for name, make in FULL.items():
        rec = make()
        got = judge(rec, PIN)
        print(tell(name, got))
        assert all(v[0] for v in got.values()) and SHOWS[name](seen_in(rec)), name
    lie = rebuilt(True, as_it_was=True)
    got, many = judge(lie, PIN), sorted((copied_ends(rs), sum(r["x"] is not None for r in rs)) for rs in lie["STORE_A"]["phase_a"].values())
    print(f"  2026-12-08 의 결과를 한 점으로 모인 행까지 그대로 두고 반경 0.1 의 것이라고 적은 기록: {show(got)} — 시작점이 다른데 돌려준 점이 비트까지 같은 행이 unit {len(many)} 모두에 있다: 적은 곳 {many[0][0]} · 많은 곳 {many[-1][0]}, "
          f"돌아온 행의 {100 * min(n / m for n, m in many):.0f} – {100 * max(n / m for n, m in many):.0f} %")
    assert holds(S(7, "twin_rows"), got)
    with multiprocessing.get_context("fork").Pool(WORKERS) as pool:
        for (why, *_), (small, full) in zip(WRONG, pool.map(wrong_judge, range(len(WRONG)))):
            print(f"  {why}: 줄인 표의 시험 {len(tests)} 가운데 깨진 것 {small} · 전체 크기에서 거부한 정상 기록 {' · '.join(full)}")
            assert small == 0 and full
    print("E. 짓는 함수와 실제 기록 — 2026-12-08 실행의 행과 감시 줄만 넣고 지은 것을 원본과 견줌")
    got, real = rebuilt(False), dict(REAL, ROWS_A=load("ROWS_A.json"), SUPERVISOR_A=REAL_LINES)
    same_files = [n for n in PARTS if canon(got[n]) == canon(real[n])]
    print(f"  같은 기록 {len(same_files)} / {len(PARTS)}: {' · '.join(same_files)}")
    assert len(same_files) == len(PARTS)


if __name__ == "__main__":
    main()
