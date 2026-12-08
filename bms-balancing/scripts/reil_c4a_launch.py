"""REIL C4-A 단계 실행기 launcher_a — 단계 하나 `phase_a` · 고정 argv · 독립 사전 대조 · 실행 승인 결속 · 유한 정리 · 확인 ④ · 단계 판정
(stdlib 만 · 실행 모듈을 import 하지 않는다) — **b0 골격** (요청서 v4 §3 I5 · §7 b0 ②).

    /usr/bin/python3.11 -I bms-balancing/scripts/reil_c4a_launch.py phase_a --evidence <증거 폴더> --approval-section §N
                        --execution-request <실행 요청서> --execution-request-sha256 <sha256>
                        --sources <SOURCES_A.json> --sources-sha256 <sha256> --frame-sources <SOURCES_A_FRAME.json> --frame-sources-sha256 <sha256>

근거: 구현 요청서 v4 `docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md` §3 I5 · §4-1 · §4-2 · §8 · 환경 결속 정정 기록
`docs/REIL_C4A_V4_ENV_BINDING_CORRECTION_20261201.md` (봉인 venv = `SP/reil_env18/venv` · C6 봉인 = `reil_c6_rebuild_20261124`).
E1 단계 실행기 v6 (`scripts/reil_c4e1_launch.py` — 바꾸지 않는다) 의 형식을 따른다: 준비 (의도된 거부는 어떤 파일 · 폴더도 만들기 전 SystemExit) →
사전 대조 (실패하면 자식 0) → 시작 기록 → 자식 (새 세션 · `-I -B -X pycache_prefix=<새 빈 폴더>`) → 정리 (공통 절대 기한) → 끝 기록 → 사후 대조 →
확인 ④ → 단계 판정 → meta. **v6 와 다른 것:** 단계 하나 `phase_a` (작업 폴더 `SP/c4a` · 자료 `SP/c4e1/data` 읽기만 — U3) · 승인 문자열과 meta 의
`request` 는 실행 요청서 (`execution_request` — §4-2) 다 (이 구현 요청서가 아니다) · 실행 승인 결속 (원장 §N 의 `c4a-approval` 블록 · 요청서의
`c4a-binding` 블록 = 실제 소비값) 과 `SOURCES_A_FRAME` 대조가 없으면 자식을 띄우지 않는다 · 자식 stderr 는 증거 폴더 파일로 · 자식 대기 기한 =
launcher_a 시작 + `CHILD_WAIT_S` (산술 · 미채택) · 자식 종료 뒤 확인 ④ (같은 루트 — stdout / stderr 파일 포함 — 재측정 · 새 산출 > disk_new 면 단계
판정 false · 인계 거부) · Git · 탐침의 하위 프로세스는 주입 가능한 `run` (기본 `subprocess.run`) 으로만 부른다.

b0 골격: 모든 함수의 몸통은 `NotImplementedError("<파일>:<qualname>")` 하나다. 상수는 v6 · 요청서 v4 · 정정 기록 · 저장소 바이트에서 온 값이다
(`SOURCES_A_RELPATHS` · `FRAME_RELPATHS` 는 잠정 — 구현 c 에서 확정 · 목록 sha 는 단계 d 의 `seal-sources-a` 뒤 결과 검토를 거쳐 실행 요청서에 적힌다).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path("/home/user/Yonghoon-DEM-DFT")
BMS = REPO / "bms-balancing"
SP = Path("/tmp/claude-0/-home-user-Yonghoon-DEM-DFT/b881d255-9513-5adc-9b14-3c0be18d7ad6/scratchpad")
WORK = SP / "c4a"                                                     # §3 I5 — 작업 폴더
DATA = SP / "c4e1" / "data"                                           # §3 I5 · U3 — E1-2 의 고정 자료 (읽기만)
VENV = SP / "reil_env18" / "venv"                                     # 정정 기록 2 — C4-ENV 새 세대
PY = VENV / "bin" / "python"
SEAL = BMS / "reil_c6_rebuild_20261124"                               # 정정 기록 1
SEAL_MANIFEST_SHA256 = "44e7900e5ab280b9a1b2002f3c5c981c7c0e3141e92047bbdbcfdaae2ebcf39e"
C6_LOCK = "REIL_C6.lock.txt"
C6_LOCK_SHA256 = "d550457a0bfb782e278200b957f39e6ef9daac8fd48680e2e1888b4caff7de59"   # 새 봉인 MANIFEST 의 lock 항목 (저장소 바이트)
#: S1 (v6) — 신뢰 목록 밖에서 경로로 실행되는 저장소 파일 (REPO 기준 · 새 봉인 lock 머리줄의 env_profile sha 와 같은 바이트)
ENV_PROFILE = "degradation-degeneracy/tools/env_profile.py"
EXTRA_EXECUTED = {"bms-balancing/scripts/reil_c6_profile.py": {"bytes": 15_915,
                                                              "sha256": "408afc4bb5eb1069583b955e0eb6215bf48dd9259ad474c230549d1b3642df5d"},
                  ENV_PROFILE: {"bytes": 22_333, "sha256": "83b0d8365d039d75050d087fe980ad7b64818686b699e5d06da1c0ad63148563"}}
DATA_FILES = {"LFP_Data.xlsx": {"bytes": 10_841_377, "sha256": "fd50e09542be7adb2270963d65a6e7b5ccae1473a512f68462c2dd419d620ee1"},
              "util_LFP.py": {"bytes": 33_754, "sha256": "3c19e45ef8a64ce67cda1f623551e758d4c0f67086bbae02b978428d78de1c76"}}
P0_RESULT = BMS / "evidence" / "reil_p0_20261006" / "P0_RESULT.json"
ARRAYS = BMS / "reil_c4_arrays_20261013"
E3A_RUN = BMS / "evidence" / "reil_c4e1_20261106" / "run"
LEDGER = BMS / "docs" / "REIL_PREREQUISITES_STATUS_20261004.md"
IMPL_REQUEST = "docs/REIL_C4A_IMPL_REQUEST_v4_20261124.md"           # implementation_basis — argv · meta 의 request 로 쓰지 않는다

STEP = "phase_a"
STEP_NAME = "07_phase_a"                                              # 증거 폴더의 기록 이름 머리 (`<STEP_NAME>.meta.json` 등) · pycache 폴더 이름
RUN_SCRIPT = "scripts/reil_c4a_run.py"
#: §4-1 — run-a 의 SOURCES_A (run 모듈과 같은 잠정 집합 — c 에서 import 그래프로 확정) · launcher_a 의 SOURCES_A_FRAME (bms-balancing 기준 · 잠정 —
#: wrapper 는 c 에서 더한다)
SOURCES_A_RELPATHS = ("scripts/reil_c4a_run.py", "scripts/reil_c4_h.py", "scripts/reil_c4_hb.py", "scripts/reil_c4_monitor.py",
                      "scripts/reil_c5_pilot.py", "scripts/reil_p0.py", "scripts/reil_c4_e3a.py")
SOURCES_A_SCHEMA = "reil-c4a-sources-v1"
FRAME_RELPATHS = ("scripts/reil_c4a_launch.py", "docs/REIL_C4A_OUTER_DRAFT_v3_20261208.py.txt",
                  "docs/REIL_C4A_JUDGE_DRAFT_v3_20261208.py.txt", "docs/REIL_C4A_END_WRITER_DRAFT_v3_20261208.py.txt")
FRAME_SCHEMA = "reil-c4a-frame-sources-v1"
#: 패키지 import (`from scripts import …` — run-a 와 그 의존) 로 적재되는 것 — 탐침의 적재 선택 대조 (v6 N1)
LEAVES = ("reil_c4_h", "reil_c4_hb", "reil_c4_monitor", "reil_c5_pilot", "reil_c4_e3a")
PATHFINDER = "_frozen_importlib_external.PathFinder"
SOURCE_LOADER = "_frozen_importlib_external.SourceFileLoader"
NAMESPACE_LOADERS = (None, "_frozen_importlib_external.NamespaceLoader", "_frozen_importlib_external._NamespaceLoader")
#: 탐침 (`-c`) — v6 와 같은 코드 (앞에 `BMS = …` · `LEAVES = …` 두 줄을 붙여 쓴다 · json · sys 만 · finder 에 find_spec 만 묻는다)
PROBE = '''import json, sys
m = sys.modules.get("sitecustomize")
def name(o):
    t = o if isinstance(o, type) else type(o)
    return t.__module__ + "." + t.__qualname__
out = {"path": list(sys.path), "executable": sys.executable, "prefix": sys.prefix, "version": sys.version,
       "isolated": sys.flags.isolated, "ignore_environment": sys.flags.ignore_environment, "no_user_site": sys.flags.no_user_site,
       "safe_path": sys.flags.safe_path, "dont_write_bytecode": sys.flags.dont_write_bytecode, "pycache_prefix": sys.pycache_prefix,
       "sitecustomize": getattr(m, "__file__", None), "meta_path": [name(f) for f in sys.meta_path]}
sys.path.insert(0, BMS)
def find(fullname, path):
    for f in sys.meta_path:
        fs = getattr(f, "find_spec", None)
        s = fs(fullname, path) if fs is not None else None
        if s is not None:
            return name(f), s
    return None, None
def desc(f, s):
    if s is None:
        return {"finder": f, "found": False}
    loc = s.submodule_search_locations
    return {"finder": f, "found": True, "origin": s.origin, "loader": None if s.loader is None else name(s.loader),
            "locations": None if loc is None else [str(x) for x in loc]}
specs = {"scripts": desc(*find("scripts", None))}
locs = specs["scripts"].get("locations") or []
for leaf in LEAVES:
    specs["scripts." + leaf] = desc(*find("scripts." + leaf, list(locs)))
out["specs"] = specs
print(json.dumps(out))
'''

#: §4-2 — 실행 승인 기록 · 결속 블록 (run-a 의 같은 이름 상수와 같아야 한다)
APPROVAL_KIND = "C4A_EXECUTION"
APPROVAL_DECISION = "APPROVED"
APPROVAL_SCOPE = "C4-A phase_a 실자료 실행 1 회"
APPROVAL_KEYS = ("kind", "decision", "scope", "execution_request", "user_text")
BINDING_KEYS = ("approval_scope", "sources_a", "sources_a_frame", "inputs", "limits_a", "times_s", "n_workers", "tick_s", "disk_every_s",
                "paths")
#: 결속 블록의 소비값 — run-a (`scripts/reil_c4a_run.py`) 의 같은 이름 상수와 같은 값 (launcher_a 는 run 모듈을 import 하지 않으므로 사본 ·
#: 둘이 같은지는 대상 시험 T14 가 본다). LIMITS_A 의 rss_gap · disk_gap 은 c 에서 run-a 와 함께 정한다.
N_WORKERS = 4
TICK_S = 1.0
DISK_EVERY_S = 5.0
CHILD_WAIT_S = 28_500.0                                               # §8 — 산술 28,800 − 300 (미채택 · U2 와 함께)
TIMES_S = {"prep": 900.0, "measure": 25_800.0, "clean": 600.0, "record": 900.0, "unit": 900.0, "remaining_min": 60.0,
           "child_wait": CHILD_WAIT_S}
LIMITS_A = {"grace": 20.0, "rss": 4 * 2 ** 30, "disk_new": 2 ** 30, "disk_free": 5 * 2 ** 30}

#: v6 의 시간 · 정리 상수 (launcher 운영 정리 정책 §87 그대로)
PROBE_TIMEOUT_S = 60.0
GIT_TIMEOUT_S = 60.0
KILL_WAIT_S = 10.0
GROUP_GRACE_S = 5.0
CLEANUP_S = 20.0
POLL_S = 0.1
PROC = Path("/proc")
SECTION = re.compile(r"^§[0-9]{2,3}$")
SECRET = re.compile(r"TOKEN|SECRET|PASSW|ACCESS_KEY|CREDENTIAL|COOKIE|^GIT_CONFIG_", re.I)
GIT_KEEP = ("GIT_SSL_CAINFO",)
DROP = ("SSH_ASKPASS",)
ENV_SET_KEYS = ("MPLBACKEND", "MPLCONFIGDIR", "TMPDIR", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "GIT_TERMINAL_PROMPT")


# ---------------------------------------------------------------- 고정 argv (T14)
def build_argv(evidence, section, prefix, *, sources, sources_sha256, execution_request, execution_request_sha256, py=PY, bms=BMS, venv=VENV,
               seal=SEAL, seal_manifest_sha256=SEAL_MANIFEST_SHA256, data=DATA, arrays=ARRAYS, work=WORK) -> list:
    """자식 argv (고정 — 같은 인자 → 같은 argv): `[py, "-I", "-B", "-X", "pycache_prefix=<prefix>", <bms/RUN_SCRIPT>, "run-a", "--venv", …,
    "--seal", …, "--seal-manifest-sha256", …, "--arrays", …, "--xlsx", <data/LFP_Data.xlsx>, "--util", <data/util_LFP.py>, "--sources", …,
    "--sources-sha256", …, "--execution-request", <execution_request>, "--execution-request-sha256", …, "--approval-section", <section>,
    "--work", …, "--evidence", <evidence>, "--out", <evidence/run>]`. 승인 인자는 실행 요청서 (§4-2) 이고 `IMPL_REQUEST` 는 argv 어디에도 없다.
    바뀌는 것은 증거 폴더 · 승인 절 · pycache 폴더 · 목록 · 요청서 인자뿐이다."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:build_argv")


# ---------------------------------------------------------------- 대조 부품 (T05 · T14)
def measure_inputs(*, data, p0_result, seal, arrays, e3a_run) -> dict:
    """§4-3 입력의 시작 바이트 → {이름: {"sha256", "bytes"}} (일반 파일만 · 결속 블록 `inputs` 와 같은 꼴). 대상: 자료 둘 (`data/LFP_Data.xlsx` ·
    `data/util_LFP.py`) · P0 (`p0_result`) · C6 봉인 `seal/MANIFEST.json` · 배열 `arrays/MANIFEST.json` · E3a 완료 근거 (`e3a_run` 폴더의 파일
    전부 — 정확한 파일 집합). 이름 규칙은 c 에서 고정해 run-a 와 같게 한다. 읽지 못한 입력은 행에 사유를 남긴다 (대신 채우지 않는다)."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:measure_inputs")


def frame_problems(path, sha256, *, relpaths=FRAME_RELPATHS, bms=BMS) -> tuple:
    """SOURCES_A_FRAME 대조 (§4-1 — run-a 의 `load_sources_a` 와 같은 순서) → (행 {경로: {"path", "expected", "sha256", "bytes", "ok"}}, 문제
    목록). 목록 바이트 sha256 = 인자 → JSON · `schema` = `FRAME_SCHEMA` · `files` → 경로 집합 = 정확히 `relpaths` → 항목 형식 → `bms/<경로>` 의 실제
    바이트 (일반 파일 · resolve 일치) = 항목. 문제가 없으면 []. 소스와 목록을 함께 바꾸면 목록 sha 인자에서 거부된다."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:frame_problems")


def section_text(ledger_bytes, section):
    """원장 바이트에서 §N 원문 — 제목 줄 (`## §N ` 로 시작하는 줄 · 정확히 하나) 부터 다음 `## §` 로 시작하는 줄 전까지 (없으면 끝까지) 의 바이트.
    제목 줄이 없거나 둘 이상이면 None. (run-a · 판정기 v3 도 같은 규칙으로 자른다 — §4-2 4.)"""
    raise NotImplementedError("scripts/reil_c4a_launch.py:section_text")


def approval_problems(*, ledger, section, request, request_sha256, consumed, bms=BMS) -> tuple:
    """실행 승인 결속 (§4-2 · launcher 쪽 — run-a 의 `check_approval_a` 와 같은 규칙) → (기록 {"ledger_sha256", "section_sha256",
    "request_sha256", "approval", "binding"}, 문제 목록). 요청서 바이트 sha = 인자 · §N 원문의 `c4a-approval` 블록 정확히 하나 (키 = `APPROVAL_KEYS` ·
    kind = `APPROVAL_KIND` · decision = `APPROVAL_DECISION` · scope = `APPROVAL_SCOPE` · execution_request {"path" (bms 기준) = request ·
    "sha256" = 인자} · user_text 있음) · 요청서의 `c4a-binding` 블록 정확히 하나 (키 = `BINDING_KEYS` · approval_scope = `APPROVAL_SCOPE` · 나머지
    값마다 = consumed). 문제가 없으면 []."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:approval_problems")


def precheck(evidence, argv, prefix, *, env, execution_request, execution_request_sha256, section, sources, sources_sha256, frame_sources,
             frame_sources_sha256, repo, py, seal, seal_manifest_sha256, lock_sha256, work, data, data_files, p0_result, arrays, e3a_run, ledger,
             extra, limits, child_wait_s, run) -> dict:
    """자식 시작 전 대조 (하나라도 문제면 ok false — 자식을 띄우지 않는다): SOURCES_A 목록 (`SOURCES_A_SCHEMA` · `SOURCES_A_RELPATHS` ·
    bms 의 실제 바이트) · SOURCES_A_FRAME (`frame_problems`) · 목록 밖 실행 파일 (`extra` · REPO 기준) · 봉인 lock 결속 (MANIFEST → lock →
    머리줄의 env_profile sha) · 개별 모듈 가림 (`LEAVES`) · 해석기 · 플래그 · 실행 스크립트 (argv) · 탐침 (`run` 으로 · 플래그 · sys.path 가림 ·
    적재 선택 — v6 와 같은 판정) · 자료 둘 (`data_files`) · 입력 (`measure_inputs`) · 실행 승인 결속 (`approval_problems` — consumed = 실제 인자 ·
    `limits` · `TIMES_S` (child_wait = child_wait_s) · `N_WORKERS` · `TICK_S` · `DISK_EVERY_S` · paths {"work", "data", "evidence"}).
    반환 {"ok", "problems", …기록}."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:precheck")


def check4(roots, limit_bytes) -> dict:
    """확인 ④ (§3 I3 · I5) — 자식 종료 뒤 같은 루트 (증거 폴더 — run-a 출력 · stdout / stderr 파일 포함 · 겹친 루트는 한 번) 의 파일 바이트 합 →
    {"ok": 합 ≤ limit_bytes, "bytes", "limit", "roots"}. 쓰기 상한이 아니다 (측정만)."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:check4")


def postcheck(evidence, pre, prefix, child, *, env, repo, data, data_files, extra, records, sources, sources_sha256, frame_sources,
              frame_sources_sha256) -> dict:
    """자식이 끝난 뒤 대조 (v6 의 사후 대조 — 목록 둘 · 실행 파일 · 자료 다시 · pycache 폴더 파일 0 · 정리 끝 상태 empty · 기한 안 · 미종료 0 ·
    자식 단계 오류 0 · Git 기록 성공 · 단계 중 HEAD 불변) → {"ok", "problems", …}."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:postcheck")


def stage_verdict(*, precheck_ok, child_ok, rc, timed_out, postcheck_ok, check4_ok) -> dict:
    """단계 판정 = 여섯 항의 AND (v6 의 다섯 + 확인 ④) → {"rule", "terms", "complete"}."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:stage_verdict")


# ---------------------------------------------------------------- 단계 하나 (T14)
def launch_a(evidence, section, *, execution_request, execution_request_sha256, sources, sources_sha256, frame_sources, frame_sources_sha256,
             repo=REPO, py=PY, venv=VENV, seal=SEAL, seal_manifest_sha256=SEAL_MANIFEST_SHA256, lock_sha256=C6_LOCK_SHA256, work=WORK,
             data=DATA, data_files=DATA_FILES, p0_result=P0_RESULT, arrays=ARRAYS, e3a_run=E3A_RUN, ledger=LEDGER, extra=EXTRA_EXECUTED,
             limits=LIMITS_A, child_wait_s=CHILD_WAIT_S, env_base=None, popen=subprocess.Popen, run=subprocess.run, killpg=os.killpg,
             kill_wait=KILL_WAIT_S, grace=GROUP_GRACE_S, cleanup_s=CLEANUP_S, proc=PROC, read=None, clock=time.monotonic,
             sleep=time.sleep) -> int:
    """준비 → 사전 대조 → (통과할 때만) 시작 기록 → (성공할 때만) 자식 하나 (`popen` · 새 세션 · stdout / stderr = 증거 폴더 파일 · 대기 기한
    `child_wait_s` · 넘으면 그룹 SIGKILL — v6 정리 정책) → 끝 기록 → 사후 대조 → 확인 ④ (`check4([evidence], limits["disk_new"])`) → 단계 판정 →
    meta. Git 기록 · 탐침은 `run` 으로만 · 정리는 `killpg` · `proc` · `read` 로만.
    기록 이름 = `evidence/<STEP_NAME>.{precheck.json, meta.json, stdout.log, stderr.log, porcelain_start.txt, porcelain_end.txt}` · pycache 폴더
    = `work/pycache/<STEP_NAME>` (새 빈 폴더). 의도된 거부 (기록 파일 · pycache 폴더가 이미 있음 — lstat · 끊긴 링크 포함) 는 어떤 파일 · 폴더도
    만들기 전 SystemExit.
    meta 키 (적어도): "step" · "name" · "request" (= str(execution_request)) · "approval_section" · "argv" · "launched" (자식 시작 성공 뒤에만 참) ·
    "precheck_ok" · "precheck_problems" · "child" · "postcheck" · "check4" (`check4` 의 반환) · "stage" (`stage_verdict`) · "handoff_allowed"
    (= stage complete AND check4 ok — 아니면 인계 거부) · "errors" · "first_error".
    반환 0 = 단계 판정 complete · 1 = 아님 · 4 = meta 를 쓰지 못함."""
    raise NotImplementedError("scripts/reil_c4a_launch.py:launch_a")


def main(argv=None) -> int:
    raise NotImplementedError("scripts/reil_c4a_launch.py:main")


if __name__ == "__main__":
    sys.exit(main())
